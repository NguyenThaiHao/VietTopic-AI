
# ==========================================================
# REST API - HỆ THỐNG PHÂN LOẠI CHỦ ĐỀ TIẾNG VIỆT
# ==========================================================

import csv
import math

from pathlib import Path

from flask import (
    Blueprint,
    jsonify,
    request,
    current_app
)

from app.services.prediction_service import (

    predict,

    compare_models,

    predict_batch,

    get_system_status,

    AVAILABLE_MODELS,

    TOPICS

)

from app.database.repository import (

    save_prediction,

    save_multiple_predictions,

    get_history,

    get_prediction_detail,

    delete_prediction,

    clear_history,

    get_statistics

)


api_bp = Blueprint("api", __name__)

PROJECT_DIR = Path(__file__).resolve().parents[2]


# ==========================================================
# 1. HÀM HỖ TRỢ
# ==========================================================

def success_response(data, status=200):

    return jsonify({

        "success": True,

        "data": data

    }), status


def error_response(message, status=400):

    return jsonify({

        "success": False,

        "error": message

    }), status


def get_json_data():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        raise ValueError(
            "Dữ liệu gửi lên phải có định dạng JSON."
        )

    return data


def get_db_path():

    return current_app.config.get("DATABASE_PATH")


def get_top_k(data):

    value = data.get("top_k", 5)

    if type(value) is not int or not 1 <= value <= 10:

        raise ValueError(
            "Top K phải là số nguyên từ 1 đến 10."
        )

    return value


def should_save(data):

    value = data.get("save_history", True)

    if not isinstance(value, bool):

        raise ValueError(
            "save_history phải là true hoặc false."
        )

    return value


@api_bp.errorhandler(ValueError)
def handle_value_error(error):

    return error_response(str(error), 400)


# ==========================================================
# 2. TRẠNG THÁI HỆ THỐNG
# ==========================================================

@api_bp.route("/status", methods=["GET"])
def system_status():

    return success_response(
        get_system_status()
    )


# ==========================================================
# 3. DANH SÁCH MÔ HÌNH
# ==========================================================

@api_bp.route("/models", methods=["GET"])
def list_models():

    models = [

        {

            "model_key": key,

            **value

        }

        for key, value in AVAILABLE_MODELS.items()

    ]

    return success_response(models)


# ==========================================================
# 4. DANH SÁCH CHỦ ĐỀ
# ==========================================================

@api_bp.route("/topics", methods=["GET"])
def list_topics():

    return success_response([

        {

            "label_id": index,

            "topic": topic

        }

        for index, topic in enumerate(TOPICS)

    ])


# ==========================================================
# 5. PHÂN LOẠI VĂN BẢN
# ==========================================================

@api_bp.route("/predict", methods=["POST"])
def predict_text():

    data = get_json_data()

    text = data.get("text")

    model_key = data.get(
        "model_key",
        "logistic_regression"
    )

    if not isinstance(model_key, str):

        raise ValueError("Mô hình không hợp lệ.")

    top_k = get_top_k(data)

    save_history = should_save(data)

    result = predict(

        text=text,

        model_key=model_key,

        top_k=top_k

    )

    if save_history:

        prediction_id = save_prediction(

            result,

            prediction_mode="single",

            db_path=get_db_path()

        )

        result["history_id"] = prediction_id

    return success_response(result)


# ==========================================================
# 6. SO SÁNH 4 MÔ HÌNH
# ==========================================================

@api_bp.route("/compare", methods=["POST"])
def compare_prediction():

    data = get_json_data()

    text = data.get("text")

    top_k = get_top_k(data)

    save_history = should_save(data)

    result = compare_models(

        text=text,

        top_k=top_k

    )

    if result["successful_models"] == 0:

        current_app.logger.error(
            "Không có mô hình nào dự đoán thành công."
        )

        return error_response(
            "Không thể thực hiện dự đoán.",
            500
        )

    if save_history:

        saved = save_multiple_predictions(

            result["results"],

            prediction_mode="compare",

            db_path=get_db_path()

        )

        result["saved_history"] = saved

    # Không trả thông tin lỗi nội bộ ra ngoài

    for item in result["errors"]:

        current_app.logger.warning(item["error"])

        item["error"] = "Mô hình không thể xử lý văn bản."

    return success_response(result)


# ==========================================================
# 7. PHÂN LOẠI HÀNG LOẠT
# ==========================================================

@api_bp.route("/batch", methods=["POST"])
def batch_prediction():

    data = get_json_data()

    texts = data.get("texts")

    model_key = data.get(
        "model_key",
        "linear_svm"
    )

    if not isinstance(model_key, str):

        raise ValueError("Mô hình không hợp lệ.")

    top_k = get_top_k(data)

    save_history = should_save(data)

    result = predict_batch(

        texts=texts,

        model_key=model_key,

        top_k=top_k

    )

    if save_history and result["successful_texts"] > 0:

        saved = save_multiple_predictions(

            result["results"],

            prediction_mode="batch",

            db_path=get_db_path()

        )

        result["saved_history"] = saved

    for item in result["results"]:

        if not item["success"]:

            current_app.logger.warning(
                item.get("error")
            )

            item["error"] = (
                "Văn bản không hợp lệ hoặc không thể xử lý."
            )

    return success_response(result)


# ==========================================================
# 8. LỊCH SỬ PHÂN LOẠI
# ==========================================================

@api_bp.route("/history", methods=["GET"])
def history():

    page = request.args.get("page", 1, type=int)

    page_size = request.args.get(
        "page_size",
        20,
        type=int
    )

    keyword = request.args.get("keyword")

    model_key = request.args.get("model_key")

    topic = request.args.get("topic")

    result = get_history(

        page=page,

        page_size=page_size,

        keyword=keyword,

        model_key=model_key,

        topic=topic,

        db_path=get_db_path()

    )

    return success_response(result)


# ==========================================================
# 9. XEM CHI TIẾT LỊCH SỬ
# ==========================================================

@api_bp.route(
    "/history/<int:prediction_id>",
    methods=["GET"]
)
def history_detail(prediction_id):

    result = get_prediction_detail(

        prediction_id,

        db_path=get_db_path()

    )

    if result is None:

        return error_response(
            "Không tìm thấy kết quả.",
            404
        )

    return success_response(result)


# ==========================================================
# 10. XÓA MỘT KẾT QUẢ
# ==========================================================

@api_bp.route(
    "/history/<int:prediction_id>",
    methods=["DELETE"]
)
def remove_history(prediction_id):

    deleted = delete_prediction(

        prediction_id,

        db_path=get_db_path()

    )

    if not deleted:

        return error_response(
            "Không tìm thấy kết quả cần xóa.",
            404
        )

    return success_response({

        "message": "Xóa kết quả thành công."

    })


# ==========================================================
# 11. XÓA TOÀN BỘ LỊCH SỬ
# ==========================================================

@api_bp.route("/history", methods=["DELETE"])
def remove_all_history():

    data = get_json_data()

    if data.get("confirm") is not True:

        return error_response(
            "Cần xác nhận trước khi xóa lịch sử."
        )

    deleted_count = clear_history(

        db_path=get_db_path()

    )

    return success_response({

        "message": "Đã xóa toàn bộ lịch sử.",

        "deleted_count": deleted_count

    })


# ==========================================================
# 12. THỐNG KÊ DASHBOARD
# ==========================================================

@api_bp.route("/statistics", methods=["GET"])
def statistics():

    result = get_statistics(

        db_path=get_db_path()

    )

    return success_response(result)


# ==========================================================
# 13. KẾT QUẢ THỰC NGHIỆM
# ==========================================================

@api_bp.route("/metrics", methods=["GET"])
def experiment_metrics():

    metrics_path = (

        PROJECT_DIR

        / "results"

        / "metrics"

        / "final_4_models_comparison.csv"

    )

    if not metrics_path.exists():

        return error_response(
            "Không tìm thấy kết quả thực nghiệm.",
            404
        )

    records = []

    with open(
        metrics_path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            record = {}

            for key, value in row.items():

                if value is None or value.strip() == "":

                    record[key] = None

                    continue

                try:

                    number = float(value)

                    record[key] = (
                        number
                        if math.isfinite(number)
                        else None
                    )

                except ValueError:

                    record[key] = value

            records.append(record)

    return success_response({

        "dataset": "VNTC",

        "source": metrics_path.name,

        "total_models": len(records),

        "metrics": records

    })
