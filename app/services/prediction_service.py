
# ==========================================================
# MODULE DỰ ĐOÁN THỐNG NHẤT CHO 4 MÔ HÌNH AI
# ==========================================================

import time
from collections import Counter

from app.services.ml_service import (
    predict_ml,
    get_ml_model_status
)

from app.services.phobert_service import (
    predict_phobert,
    get_phobert_status
)


# ==========================================================
# 1. DANH SÁCH MÔ HÌNH
# ==========================================================

AVAILABLE_MODELS = {

    "naive_bayes": {
        "name": "Multinomial Naive Bayes",
        "type": "Machine Learning",
        "description": "Phân loại văn bản dựa trên xác suất Bayes."
    },

    "logistic_regression": {
        "name": "Logistic Regression",
        "type": "Machine Learning",
        "description": "Phân loại văn bản bằng hồi quy Logistic."
    },

    "linear_svm": {
        "name": "Linear SVM",
        "type": "Machine Learning",
        "description": "Phân loại bằng máy vector hỗ trợ tuyến tính."
    },

    "phobert": {
        "name": "PhoBERT",
        "type": "Deep Learning",
        "description": "Mô hình ngôn ngữ được huấn luyện cho tiếng Việt."
    }

}


# ==========================================================
# 2. DANH SÁCH 10 CHỦ ĐỀ
# ==========================================================

TOPICS = [

    "Chính trị - Xã hội",
    "Đời sống",
    "Khoa học",
    "Kinh doanh",
    "Pháp luật",
    "Sức khỏe",
    "Thế giới",
    "Thể thao",
    "Văn hóa",
    "Vi tính"

]

MAX_CHARACTERS = 20000

MAX_BATCH_SIZE = 100


# ==========================================================
# 3. KIỂM TRA VĂN BẢN ĐẦU VÀO
# ==========================================================

def validate_text(text):

    if not isinstance(text, str):

        raise ValueError(
            "Dữ liệu đầu vào phải là văn bản."
        )

    text = text.strip()

    if not text:

        raise ValueError(
            "Vui lòng nhập nội dung cần phân loại."
        )

    if len(text) > MAX_CHARACTERS:

        raise ValueError(
            f"Văn bản không được vượt quá "
            f"{MAX_CHARACTERS:,} ký tự."
        )

    return text


# ==========================================================
# 4. DỰ ĐOÁN BẰNG MỘT MÔ HÌNH
# ==========================================================

def predict(text, model_key="linear_svm", top_k=5):

    text = validate_text(text)

    if model_key not in AVAILABLE_MODELS:

        raise ValueError(
            f"Mô hình không hợp lệ: {model_key}"
        )

    top_k = max(1, min(int(top_k), len(TOPICS)))

    if model_key == "phobert":

        result = predict_phobert(
            text=text,
            top_k=top_k
        )

    else:

        result = predict_ml(
            text=text,
            model_key=model_key,
            top_k=top_k
        )

    result["model_type"] = (
        AVAILABLE_MODELS[model_key]["type"]
    )

    return result


# ==========================================================
# 5. SO SÁNH CẢ 4 MÔ HÌNH
# ==========================================================

def compare_models(text, top_k=5):

    text = validate_text(text)

    start_time = time.perf_counter()

    results = []

    errors = []

    for model_key in AVAILABLE_MODELS:

        try:

            result = predict(
                text=text,
                model_key=model_key,
                top_k=top_k
            )

            results.append(result)

        except Exception as error:

            errors.append({

                "model_key": model_key,

                "model_name": (
                    AVAILABLE_MODELS[model_key]["name"]
                ),

                "error": str(error)

            })

    # Thống kê mức độ đồng thuận giữa các mô hình

    votes = Counter(
        item["topic"] for item in results
    )

    consensus_topic = None

    consensus_count = 0

    tied_topics = []

    if votes:

        consensus_count = max(votes.values())

        tied_topics = [

            topic

            for topic, count in votes.items()

            if count == consensus_count

        ]

        if len(tied_topics) == 1:

            consensus_topic = tied_topics[0]

    return {

        "success": len(results) == len(AVAILABLE_MODELS),

        "partial_success": 0 < len(results) < len(AVAILABLE_MODELS),

        "original_text": text,

        "total_models": len(AVAILABLE_MODELS),

        "successful_models": len(results),

        "failed_models": len(errors),

        "results": results,

        "errors": errors,

        "consensus_topic": consensus_topic,

        "consensus_count": consensus_count,

        "consensus_percent": (

            round(
                consensus_count / len(results) * 100,
                2
            )

            if results else 0

        ),

        "tied_topics": tied_topics if len(tied_topics) > 1 else [],

        "topic_votes": dict(votes),

        "processing_time": round(
            time.perf_counter() - start_time,
            4
        )

    }


# ==========================================================
# 6. PHÂN LOẠI HÀNG LOẠT
# ==========================================================

def predict_batch(
    texts,
    model_key="linear_svm",
    top_k=5
):

    if not isinstance(texts, (list, tuple)):

        raise ValueError(
            "Dữ liệu phải là danh sách văn bản."
        )

    if not texts:

        raise ValueError(
            "Danh sách văn bản đang trống."
        )

    if len(texts) > MAX_BATCH_SIZE:

        raise ValueError(
            f"Mỗi lượt chỉ xử lý tối đa "
            f"{MAX_BATCH_SIZE} văn bản."
        )

    if model_key not in AVAILABLE_MODELS:

        raise ValueError("Mô hình không hợp lệ.")

    start_time = time.perf_counter()

    results = []

    success_count = 0

    failed_count = 0

    for index, text in enumerate(texts, start=1):

        try:

            result = predict(

                text=text,

                model_key=model_key,

                top_k=top_k

            )

            result["index"] = index

            results.append(result)

            success_count += 1

        except Exception as error:

            results.append({

                "index": index,

                "success": False,

                "original_text": str(text),

                "error": str(error)

            })

            failed_count += 1

    topic_statistics = Counter(

        item["topic"]

        for item in results

        if item["success"]

    )

    return {

        "success": failed_count == 0,

        "partial_success": (
            success_count > 0 and failed_count > 0
        ),

        "model_key": model_key,

        "model_name": AVAILABLE_MODELS[model_key]["name"],

        "total_texts": len(texts),

        "successful_texts": success_count,

        "failed_texts": failed_count,

        "results": results,

        "topic_statistics": dict(topic_statistics),

        "processing_time": round(
            time.perf_counter() - start_time,
            4
        )

    }


# ==========================================================
# 7. KIỂM TRA TRẠNG THÁI HỆ THỐNG
# ==========================================================

def get_system_status():

    models = get_ml_model_status()

    models.append(
        get_phobert_status()
    )

    available_count = sum(

        1 for item in models

        if item["available"]

    )

    return {

        "total_models": len(models),

        "available_models": available_count,

        "unavailable_models": (
            len(models) - available_count
        ),

        "total_topics": len(TOPICS),

        "topics": TOPICS,

        "models": models,

        "max_characters": MAX_CHARACTERS,

        "max_batch_size": MAX_BATCH_SIZE

    }
