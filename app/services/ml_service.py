
# ==========================================================
# MODULE PHÂN LOẠI CHỦ ĐỀ BẰNG MACHINE LEARNING
# ==========================================================

import json
import time
import joblib
import numpy as np

from pathlib import Path
from functools import lru_cache

from app.services.preprocessing import preprocess_text


# ==========================================================
# 1. CẤU HÌNH ĐƯỜNG DẪN
# ==========================================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

MODEL_DIR = PROJECT_DIR / "models" / "machine_learning"

MODEL_CONFIG = {

    "naive_bayes": {
        "name": "Multinomial Naive Bayes",
        "file": "multinomial_nb_best.joblib"
    },

    "logistic_regression": {
        "name": "Logistic Regression",
        "file": "logistic_regression_best.joblib"
    },

    "linear_svm": {
        "name": "Linear SVM",
        "file": "linear_svm_best.joblib"
    }

}


# ==========================================================
# 2. TẢI TF-IDF VÀ BỘ MÃ HÓA NHÃN
# ==========================================================

@lru_cache(maxsize=1)
def load_resources():

    vectorizer = joblib.load(
        MODEL_DIR / "tfidf_vectorizer.joblib"
    )

    label_encoder = joblib.load(
        MODEL_DIR / "label_encoder.joblib"
    )

    with open(
        MODEL_DIR / "label_mapping.json",
        "r",
        encoding="utf-8-sig"
    ) as file:

        label_mapping = json.load(file)

    vietnamese_labels = label_mapping["vietnamese_labels"]

    return vectorizer, label_encoder, vietnamese_labels


# ==========================================================
# 3. TẢI MÔ HÌNH
# ==========================================================

@lru_cache(maxsize=3)
def load_model(model_key):

    if model_key not in MODEL_CONFIG:

        raise ValueError(
            f"Mô hình không hợp lệ: {model_key}"
        )

    model_path = MODEL_DIR / MODEL_CONFIG[model_key]["file"]

    if not model_path.exists():

        raise FileNotFoundError(
            f"Không tìm thấy mô hình: {model_path}"
        )

    model = joblib.load(model_path)

    return model


# ==========================================================
# 4. CHUYỂN ĐỔI NHÃN SANG TIẾNG VIỆT
# ==========================================================

def decode_label(label_id):

    _, label_encoder, vietnamese_labels = load_resources()

    original_label = str(
        label_encoder.inverse_transform(
            [int(label_id)]
        )[0]
    )

    vietnamese_label = vietnamese_labels.get(
        original_label,
        original_label
    )

    return original_label, vietnamese_label


# ==========================================================
# 5. PHÂN LOẠI VĂN BẢN
# ==========================================================

def predict_ml(text, model_key="linear_svm", top_k=5):

    start_time = time.perf_counter()

    # Tiền xử lý văn bản

    processed = preprocess_text(text)

    segmented_text = processed["segmented_text"]

    # Tải tài nguyên

    vectorizer, label_encoder, _ = load_resources()

    model = load_model(model_key)

    # Trích xuất đặc trưng TF-IDF

    features = vectorizer.transform(
        [segmented_text]
    )

    if features.nnz == 0:

        raise ValueError(
            "Văn bản không chứa đặc trưng "
            "phù hợp với từ vựng huấn luyện."
        )

    # Dự đoán chủ đề

    predicted_id = int(
        model.predict(features)[0]
    )

    original_label, vietnamese_label = decode_label(
        predicted_id
    )

    # Kiểm tra loại điểm của mô hình

    if hasattr(model, "predict_proba"):

        scores = model.predict_proba(features)[0]

        score_type = "probability"

    elif hasattr(model, "decision_function"):

        scores = model.decision_function(features)[0]

        score_type = "decision_score"

    else:

        raise ValueError(
            "Mô hình không hỗ trợ điểm phân loại."
        )

    scores = np.asarray(scores)

    classes = np.asarray(model.classes_)

    top_indices = np.argsort(scores)[::-1][:top_k]

    top_predictions = []

    for index in top_indices:

        class_id = int(classes[index])

        raw_label, vi_label = decode_label(class_id)

        score = float(scores[index])

        top_predictions.append({

            "label_id": class_id,

            "label": raw_label,

            "topic": vi_label,

            "score": score,

            "score_type": score_type,

            "probability_percent": (
                round(score * 100, 2)
                if score_type == "probability"
                else None
            )

        })

    predicted_index = np.where(
        classes == predicted_id
    )[0][0]

    predicted_score = float(
        scores[predicted_index]
    )

    elapsed_time = (
        time.perf_counter() - start_time
    )

    # Kết quả trả về website

    return {

        "success": True,

        "model_key": model_key,

        "model_name": MODEL_CONFIG[model_key]["name"],

        "label_id": predicted_id,

        "label": original_label,

        "topic": vietnamese_label,

        "score": predicted_score,

        "score_type": score_type,

        "probability_percent": (
            round(predicted_score * 100, 2)
            if score_type == "probability"
            else None
        ),

        "top_predictions": top_predictions,

        "original_text": processed["original_text"],

        "cleaned_text": processed["cleaned_text"],

        "segmented_text": segmented_text,

        "character_count": processed["character_count"],

        "word_count": processed["word_count"],

        "processing_time": round(elapsed_time, 4)

    }


# ==========================================================
# 6. SO SÁNH 3 MÔ HÌNH MACHINE LEARNING
# ==========================================================

def compare_ml_models(text):

    results = []

    for model_key in MODEL_CONFIG:

        result = predict_ml(
            text=text,
            model_key=model_key
        )

        results.append(result)

    return results


# ==========================================================
# 7. KIỂM TRA TRẠNG THÁI MÔ HÌNH
# ==========================================================

def get_ml_model_status():

    results = []

    for model_key, config in MODEL_CONFIG.items():

        model_path = MODEL_DIR / config["file"]

        results.append({

            "model_key": model_key,

            "model_name": config["name"],

            "file": config["file"],

            "available": model_path.exists(),

            "size_mb": (
                round(
                    model_path.stat().st_size / (1024 ** 2),
                    2
                )
                if model_path.exists()
                else 0
            )

        })

    return results
