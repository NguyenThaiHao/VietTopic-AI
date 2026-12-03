
# ==========================================================
# KIỂM THỬ BACKEND FLASK VÀ REST API
# ==========================================================

from pathlib import Path
from tempfile import TemporaryDirectory

from app import create_app


def run_tests(client):

    results = {}

    text = (
        "Đội tuyển bóng đá Việt Nam giành "
        "chiến thắng trong trận chung kết."
    )

    # TEST 1: TRANG CHỦ

    response = client.get("/")

    results["Trang chủ"] = response.status_code == 200

    # TEST 2: TRẠNG THÁI HỆ THỐNG

    response = client.get("/api/status")
    data = response.get_json()

    results["Trạng thái hệ thống"] = (
        response.status_code == 200
        and data["data"]["available_models"] == 4
    )

    # TEST 3: DANH SÁCH MÔ HÌNH

    response = client.get("/api/models")
    data = response.get_json()

    results["Danh sách mô hình"] = (
        response.status_code == 200
        and len(data["data"]) == 4
    )

    # TEST 4: DANH SÁCH CHỦ ĐỀ

    response = client.get("/api/topics")
    data = response.get_json()

    results["Danh sách chủ đề"] = (
        response.status_code == 200
        and len(data["data"]) == 10
    )

    # TEST 5: PHÂN LOẠI VĂN BẢN

    response = client.post(
        "/api/predict",
        json={
            "text": text,
            "model_key": "linear_svm",
            "top_k": 5
        }
    )

    data = response.get_json()
    prediction = data.get("data", {})
    prediction_id = prediction.get("history_id")

    results["Phân loại văn bản"] = (
        response.status_code == 200
        and prediction.get("success") is True
        and prediction.get("topic") == "Thể thao"
        and len(
            prediction.get("top_predictions", [])
        ) == 5
        and prediction_id is not None
    )

    print("Dự đoán:", prediction.get("topic"))

    # TEST 6: SO SÁNH 4 MÔ HÌNH

    response = client.post(
        "/api/compare",
        json={
            "text": text,
            "top_k": 5
        }
    )

    data = response.get_json()
    comparison = data.get("data", {})

    results["So sánh 4 mô hình"] = (
        response.status_code == 200
        and comparison.get("successful_models") == 4
        and comparison.get(
            "saved_history", {}
        ).get("saved_count") == 4
    )

    # TEST 7: PHÂN LOẠI HÀNG LOẠT

    response = client.post(
        "/api/batch",
        json={
            "texts": [
                "Đội tuyển Việt Nam chiến thắng.",
                "Giá vàng tăng mạnh hôm nay.",
                "Bác sĩ khuyến cáo tiêm vaccine."
            ],
            "model_key": "linear_svm"
        }
    )

    data = response.get_json()
    batch = data.get("data", {})

    results["Phân loại hàng loạt"] = (
        response.status_code == 200
        and batch.get("successful_texts") == 3
    )

    # TEST 8: XEM LỊCH SỬ

    response = client.get("/api/history")
    data = response.get_json()

    results["Xem lịch sử"] = (
        response.status_code == 200
        and data["data"]["total"] == 8
    )

    # TEST 9: XEM CHI TIẾT

    response = client.get(
        f"/api/history/{prediction_id}"
    )

    data = response.get_json()

    results["Xem chi tiết"] = (
        response.status_code == 200
        and len(
            data.get("data", {}).get(
                "top_predictions", []
            )
        ) == 5
    )

    # TEST 10: TÌM KIẾM VÀ LỌC

    response = client.get(
        "/api/history",
        query_string={
            "keyword": "bóng đá",
            "model_key": "linear_svm"
        }
    )

    data = response.get_json()

    results["Tìm kiếm và lọc"] = (
        response.status_code == 200
        and data["data"]["total"] == 2
    )

    # TEST 11: THỐNG KÊ

    response = client.get("/api/statistics")
    data = response.get_json()

    statistics = data.get("data", {})

    results["Thống kê"] = (
        response.status_code == 200
        and statistics.get("total_predictions") == 8
        and statistics.get("total_requests") == 3
    )

    # TEST 12: KẾT QUẢ THỰC NGHIỆM

    response = client.get("/api/metrics")
    data = response.get_json()

    results["Kết quả thực nghiệm"] = (
        response.status_code == 200
        and data.get("data", {}).get(
            "total_models"
        ) == 4
    )

    # TEST 13: XỬ LÝ ĐẦU VÀO KHÔNG HỢP LỆ

    invalid_cases = [
        {"text": ""},
        {"text": None},
        {"text": "   "},
        {
            "text": text,
            "model_key": "unknown_model"
        },
        {
            "text": text,
            "top_k": 20
        }
    ]

    invalid_count = 0

    for case in invalid_cases:

        response = client.post(
            "/api/predict",
            json=case
        )

        if response.status_code == 400:
            invalid_count += 1

    results["Xử lý đầu vào không hợp lệ"] = (
        invalid_count == len(invalid_cases)
    )

    # TEST 14: KHÔNG LƯU LỊCH SỬ

    response = client.post(
        "/api/predict",
        json={
            "text": text,
            "model_key": "linear_svm",
            "save_history": False
        }
    )

    predict_status = response.status_code

    response = client.get("/api/history")
    data = response.get_json()

    results["Không lưu lịch sử"] = (
        predict_status == 200
        and data["data"]["total"] == 8
    )

    # TEST 15: XÓA MỘT KẾT QUẢ

    response = client.delete(
        f"/api/history/{prediction_id}"
    )

    delete_status = response.status_code

    response = client.get(
        f"/api/history/{prediction_id}"
    )

    results["Xóa một kết quả"] = (
        delete_status == 200
        and response.status_code == 404
    )

    # TEST 16: XÓA TOÀN BỘ LỊCH SỬ

    response = client.delete(
        "/api/history",
        json={"confirm": False}
    )

    blocked = response.status_code == 400

    response = client.delete(
        "/api/history",
        json={"confirm": True}
    )

    data = response.get_json()

    results["Xóa toàn bộ lịch sử"] = (
        blocked
        and response.status_code == 200
        and data.get("data", {}).get(
            "deleted_count"
        ) == 7
    )

    # ======================================================
    # TỔNG KẾT KIỂM THỬ
    # ======================================================

    print("\n" + "=" * 65)
    print("TỔNG KẾT KIỂM THỬ BACKEND FLASK")
    print("=" * 65)

    for index, (name, passed) in enumerate(
        results.items(),
        start=1
    ):

        status = (
            "THÀNH CÔNG"
            if passed
            else "THẤT BẠI"
        )

        print(f"{index}. {name}: {status}")

    passed_count = sum(results.values())

    print("\nTổng số bài kiểm thử:", len(results))
    print("Thành công:", passed_count)
    print("Thất bại:", len(results) - passed_count)

    if passed_count == len(results):

        print(
            "\nBACKEND FLASK HOẠT ĐỘNG THÀNH CÔNG!"
        )

    else:

        print("\nCẦN KIỂM TRA LẠI BACKEND!")

    print("=" * 65)

    return passed_count == len(results)


if __name__ == "__main__":

    with TemporaryDirectory() as temp_dir:

        db_path = Path(temp_dir) / "test_api.db"

        app = create_app({
            "TESTING": True,
            "DATABASE_PATH": db_path
        })

        with app.test_client() as client:

            success = run_tests(client)

    print("\nDatabase kiểm thử đã được dọn dẹp.")
    print("Database chính không bị thay đổi.")

    raise SystemExit(0 if success else 1)
