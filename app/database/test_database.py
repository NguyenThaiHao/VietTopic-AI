
# ==========================================================
# KIỂM THỬ CƠ SỞ DỮ LIỆU SQLITE
# ==========================================================

from pathlib import Path
from tempfile import TemporaryDirectory

from app.database.db import (
    init_database,
    check_database,
    database_session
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

from app.services.prediction_service import (
    predict,
    compare_models
)


def run_tests(db_path):

    test_results = {}

    # ======================================================
    # TEST 1: KHỞI TẠO DATABASE
    # ======================================================

    print("\nTEST 1: KHỞI TẠO DATABASE")

    init_database(db_path)

    status = check_database(db_path)

    test_results["Khởi tạo database"] = (

        status["exists"]

        and status["integrity"] == "ok"

        and status["foreign_key_errors"] == 0

        and len(status["tables"]) == 2

    )

    print(status)


    # ======================================================
    # TEST 2: LƯU KẾT QUẢ DỰ ĐOÁN
    # ======================================================

    print("\nTEST 2: LƯU KẾT QUẢ DỰ ĐOÁN")

    text = (
        "Đội tuyển bóng đá Việt Nam giành "
        "chiến thắng trong trận chung kết."
    )

    result = predict(

        text=text,

        model_key="linear_svm"

    )

    prediction_id = save_prediction(

        result,

        db_path=db_path

    )

    test_results["Lưu kết quả"] = prediction_id > 0

    print("ID kết quả:", prediction_id)

    print("Chủ đề:", result["topic"])


    # ======================================================
    # TEST 3: XEM LỊCH SỬ
    # ======================================================

    print("\nTEST 3: XEM LỊCH SỬ")

    history = get_history(db_path=db_path)

    test_results["Xem lịch sử"] = (

        history["total"] == 1

    )

    print("Số kết quả:", history["total"])


    # ======================================================
    # TEST 4: XEM CHI TIẾT TOP 5
    # ======================================================

    print("\nTEST 4: XEM CHI TIẾT")

    detail = get_prediction_detail(

        prediction_id,

        db_path=db_path

    )

    test_results["Xem chi tiết"] = (

        detail is not None

        and len(detail["top_predictions"]) == 5

        and detail["topic"] == result["topic"]

    )

    print("Chủ đề:", detail["topic"])

    print(
        "Số chủ đề Top K:",
        len(detail["top_predictions"])
    )


    # ======================================================
    # TEST 5: LƯU KẾT QUẢ SO SÁNH 4 MÔ HÌNH
    # ======================================================

    print("\nTEST 5: LƯU KẾT QUẢ SO SÁNH")

    comparison = compare_models(text)

    saved = save_multiple_predictions(

        comparison["results"],

        prediction_mode="compare",

        db_path=db_path

    )

    test_results["Lưu nhiều kết quả"] = (

        comparison["success"]

        and saved["saved_count"] == 4

    )

    print("Số mô hình đã lưu:", saved["saved_count"])


    # ======================================================
    # TEST 6: TÌM KIẾM VÀ LỌC
    # ======================================================

    print("\nTEST 6: TÌM KIẾM VÀ LỌC")

    filtered = get_history(

        keyword="bóng đá",

        model_key="linear_svm",

        db_path=db_path

    )

    test_results["Tìm kiếm và lọc"] = (

        filtered["total"] == 2

    )

    print("Số kết quả tìm được:", filtered["total"])


    # ======================================================
    # TEST 7: THỐNG KÊ
    # ======================================================

    print("\nTEST 7: THỐNG KÊ")

    statistics = get_statistics(db_path=db_path)

    test_results["Thống kê"] = (

        statistics["total_predictions"] == 5

        and statistics["total_requests"] == 2

        and statistics["total_models"] == 4

    )

    print(
        "Tổng kết quả:",
        statistics["total_predictions"]
    )

    print(
        "Tổng yêu cầu:",
        statistics["total_requests"]
    )

    print(
        "Số mô hình:",
        statistics["total_models"]
    )

    print(
        "Thống kê chủ đề:",
        statistics["topic_statistics"]
    )


    # ======================================================
    # TEST 8: XÓA MỘT KẾT QUẢ
    # ======================================================

    print("\nTEST 8: XÓA MỘT KẾT QUẢ")

    deleted = delete_prediction(

        prediction_id,

        db_path=db_path

    )

    detail_after_delete = get_prediction_detail(

        prediction_id,

        db_path=db_path

    )

    with database_session(db_path) as connection:

        remaining_details = connection.execute(

            "SELECT COUNT(*) FROM prediction_details "
            "WHERE prediction_id = ?",

            (prediction_id,)

        ).fetchone()[0]

    test_results["Xóa kết quả"] = (

        deleted

        and detail_after_delete is None

        and remaining_details == 0

    )

    print("Xóa thành công:", deleted)

    print("Chi tiết còn lại:", remaining_details)


    # ======================================================
    # TEST 9: XÓA LỊCH SỬ KIỂM THỬ
    # ======================================================

    print("\nTEST 9: XÓA LỊCH SỬ KIỂM THỬ")

    deleted_count = clear_history(db_path=db_path)

    final_statistics = get_statistics(db_path=db_path)

    final_status = check_database(db_path)

    test_results["Xóa lịch sử"] = (

        deleted_count == 4

        and final_statistics["total_predictions"] == 0

        and final_status["foreign_key_errors"] == 0

    )

    print("Số kết quả đã xóa:", deleted_count)

    print(
        "Số kết quả còn lại:",
        final_statistics["total_predictions"]
    )


    # ======================================================
    # TỔNG KẾT
    # ======================================================

    print("\n" + "=" * 65)

    print("TỔNG KẾT KIỂM THỬ CƠ SỞ DỮ LIỆU")

    print("=" * 65)

    for name, passed in test_results.items():

        print(

            name,

            ":",

            "THÀNH CÔNG" if passed else "THẤT BẠI"

        )

    passed_count = sum(test_results.values())

    print("\nTổng số bài kiểm thử:", len(test_results))

    print("Thành công:", passed_count)

    print(
        "Thất bại:",
        len(test_results) - passed_count
    )

    if passed_count == len(test_results):

        print("\nDATABASE SẴN SÀNG TÍCH HỢP WEBSITE!")

    else:

        print("\nCẦN KIỂM TRA LẠI DATABASE!")

    print("=" * 65)

    return passed_count == len(test_results)


if __name__ == "__main__":

    with TemporaryDirectory() as temp_dir:

        test_db_path = Path(temp_dir) / "test_database.db"

        print("Sử dụng database kiểm thử tạm thời:")

        print(test_db_path)

        success = run_tests(test_db_path)

    print("\nDatabase kiểm thử tạm thời đã được dọn dẹp.")

    print("Database chính không bị thay đổi.")

    raise SystemExit(0 if success else 1)
