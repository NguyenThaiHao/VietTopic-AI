
# ==========================================================
# MODULE PHÂN LOẠI CHỦ ĐỀ BẰNG PHOBERT
# ==========================================================

import json
import time
import threading

import torch
import numpy as np

from pathlib import Path
from functools import lru_cache

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

from app.services.preprocessing import preprocess_text
from app.services.ml_service import decode_label, load_resources


# ==========================================================
# 1. CẤU HÌNH
# ==========================================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

PHOBERT_DIR = PROJECT_DIR / "models" / "phobert"

DEVICE = torch.device("cpu")

MAX_LENGTH = 256

_model_lock = threading.RLock()


# ==========================================================
# 2. TẢI MÔ HÌNH PHOBERT
# ==========================================================

@lru_cache(maxsize=1)
def load_phobert():

    required_files = [

        "config.json",
        "model.safetensors",
        "vocab.txt",
        "bpe.codes",
        "tokenizer_config.json",
        "label_mapping.json"

    ]

    for filename in required_files:

        path = PHOBERT_DIR / filename

        if not path.exists():

            raise FileNotFoundError(
                f"Thiếu file PhoBERT: {path}"
            )

    print("Đang tải tokenizer PhoBERT...")

    tokenizer = AutoTokenizer.from_pretrained(

        str(PHOBERT_DIR),

        local_files_only=True,

        use_fast=False

    )

    print("Đang tải mô hình PhoBERT...")

    model = AutoModelForSequenceClassification.from_pretrained(

        str(PHOBERT_DIR),

        local_files_only=True

    )

    model.to(DEVICE)

    model.eval()

    _, label_encoder, _ = load_resources()

    if model.config.num_labels != len(label_encoder.classes_):

        raise ValueError(
            "Số nhãn PhoBERT không khớp với bộ mã hóa nhãn."
        )

    # Kiểm tra thứ tự nhãn

    with open(
        PHOBERT_DIR / "label_mapping.json",
        "r",
        encoding="utf-8-sig"
    ) as file:

        phobert_mapping = json.load(file)

    expected_mapping = {

        str(label): index

        for index, label in enumerate(
            label_encoder.classes_
        )

    }

    actual_mapping = phobert_mapping.get("label2id")

    if actual_mapping is None:

        raise ValueError(
            "Không tìm thấy label2id trong label_mapping.json"
        )

    actual_mapping = {

        str(label): int(index)

        for label, index in actual_mapping.items()

    }

    if actual_mapping != expected_mapping:

        raise ValueError(
            "Thứ tự nhãn PhoBERT và Machine Learning không khớp."
        )

    print("Tải PhoBERT thành công!")

    print("Thiết bị:", DEVICE)

    print("Số nhãn:", model.config.num_labels)

    return tokenizer, model


# ==========================================================
# 3. XÁC ĐỊNH ĐỘ DÀI ĐẦU VÀO
# ==========================================================

def get_max_length(tokenizer, model):

    limits = [MAX_LENGTH]

    tokenizer_limit = getattr(
        tokenizer,
        "model_max_length",
        None
    )

    if isinstance(tokenizer_limit, int):

        if 0 < tokenizer_limit < 100000:

            limits.append(tokenizer_limit)

    position_limit = getattr(
        model.config,
        "max_position_embeddings",
        None
    )

    if isinstance(position_limit, int):

        padding_id = model.config.pad_token_id

        if padding_id is None:

            padding_id = 1

        limits.append(
            position_limit - padding_id - 1
        )

    # Ưu tiên cấu hình triển khai đã lưu từ Kaggle

    deployment_path = PHOBERT_DIR / "deployment_config.json"

    if deployment_path.exists():

        with open(
            deployment_path,
            "r",
            encoding="utf-8-sig"
        ) as file:

            deployment_config = json.load(file)

        for key in [
            "max_length",
            "max_seq_length",
            "MAX_LENGTH"
        ]:

            value = deployment_config.get(key)

            if isinstance(value, int) and value > 0:

                limits.append(value)

                break

    return min(limits)


# ==========================================================
# 4. DỰ ĐOÁN CHỦ ĐỀ
# ==========================================================

def predict_phobert(text, top_k=5):

    start_time = time.perf_counter()

    processed = preprocess_text(text)

    segmented_text = processed["segmented_text"]

    with _model_lock:

        tokenizer, model = load_phobert()

        max_length = get_max_length(
            tokenizer,
            model
        )

        inputs = tokenizer(

            segmented_text,

            return_tensors="pt",

            truncation=True,

            max_length=max_length,

            padding=False

        )

        inputs = {

            key: value.to(DEVICE)

            for key, value in inputs.items()

        }

        # Dự đoán không tính gradient

        with torch.inference_mode():

            outputs = model(**inputs)

            probabilities = torch.softmax(

                outputs.logits,

                dim=-1

            )[0]

        scores = probabilities.cpu().numpy()

    predicted_id = int(np.argmax(scores))

    original_label, vietnamese_label = decode_label(
        predicted_id
    )

    top_k = max(1, min(int(top_k), len(scores)))

    top_indices = np.argsort(scores)[::-1][:top_k]

    top_predictions = []

    for index in top_indices:

        raw_label, vi_label = decode_label(
            int(index)
        )

        score = float(scores[index])

        top_predictions.append({

            "label_id": int(index),

            "label": raw_label,

            "topic": vi_label,

            "score": score,

            "score_type": "probability",

            "probability_percent": round(
                score * 100,
                2
            )

        })

    predicted_score = float(scores[predicted_id])

    elapsed_time = time.perf_counter() - start_time

    return {

        "success": True,

        "model_key": "phobert",

        "model_name": "PhoBERT",

        "label_id": predicted_id,

        "label": original_label,

        "topic": vietnamese_label,

        "score": predicted_score,

        "score_type": "probability",

        "probability_percent": round(
            predicted_score * 100,
            2
        ),

        "top_predictions": top_predictions,

        "original_text": processed["original_text"],

        "cleaned_text": processed["cleaned_text"],

        "segmented_text": segmented_text,

        "character_count": processed["character_count"],

        "word_count": processed["word_count"],

        "token_count": int(
            inputs["input_ids"].shape[1]
        ),

        "max_length": max_length,

        "device": str(DEVICE),

        "processing_time": round(
            elapsed_time,
            4
        )

    }


# ==========================================================
# 5. KIỂM TRA TRẠNG THÁI PHOBERT
# ==========================================================

def get_phobert_status():

    model_path = PHOBERT_DIR / "model.safetensors"

    return {

        "model_key": "phobert",

        "model_name": "PhoBERT",

        "available": model_path.exists(),

        "file": "model.safetensors",

        "device": str(DEVICE),

        "size_mb": (

            round(
                model_path.stat().st_size / (1024 ** 2),
                2
            )

            if model_path.exists()

            else 0

        )

    }
