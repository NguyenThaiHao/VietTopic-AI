
# ==========================================================
# KIỂM THỬ MODULE DỰ ĐOÁN THỐNG NHẤT
# ==========================================================

from app.services.prediction_service import (

    predict,

    compare_models,

    predict_batch,

    get_system_status

)


# ==========================================================
# TEST 1: KIỂM TRA TRẠNG THÁI HỆ THỐNG
# ==========================================================

print("=" * 65)
print("TEST 1: TRẠNG THÁI HỆ THỐNG")
print("=" * 65)

status = get_system_status()

print("Tổng số mô hình:", status["total_models"])

print("File mô hình hiện có:", status["available_models"])

print("Số chủ đề:", status["total_topics"])

for model in status["models"]:

    print(

        model["model_name"],

        "- Tồn tại:", model["available"]

    )

test_1 = status["available_models"] == 4


# ==========================================================
# TEST 2: DỰ ĐOÁN MỘT VĂN BẢN
# ==========================================================

print("\n" + "=" * 65)
print("TEST 2: PHÂN LOẠI VĂN BẢN")
print("=" * 65)

text = (
    "Đội tuyển bóng đá Việt Nam giành "
    "chiến thắng trong trận chung kết."
)

test_2 = False

try:

    result = predict(
        text=text,
        model_key="linear_svm"
    )

    print("Nội dung:", text)

    print("Mô hình:", result["model_name"])

    print("Chủ đề:", result["topic"])

    print("Thời gian:", result["processing_time"])

    print("\nTOP 5 CHỦ ĐỀ:")

    for index, item in enumerate(
        result["top_predictions"],
        start=1
    ):

        print(

            f'{index}. {item["topic"]}: '

            f'{item["score"]:.4f}'

        )

    test_2 = result["success"]

except Exception as error:

    print("LỖI:", error)


# ==========================================================
# TEST 3: SO SÁNH 4 MÔ HÌNH
# ==========================================================

print("\n" + "=" * 65)
print("TEST 3: SO SÁNH 4 MÔ HÌNH")
print("=" * 65)

comparison = compare_models(text)

for item in comparison["results"]:

    print("\nMô hình:", item["model_name"])

    print("Chủ đề:", item["topic"])

    if item["score_type"] == "probability":

        print(
            "Xác suất:",
            item["probability_percent"],
            "%"
        )

    else:

        print(
            "Điểm quyết định:",
            round(item["score"], 4)
        )

    print(
        "Thời gian:",
        item["processing_time"],
        "giây"
    )

for error in comparison["errors"]:

    print("\nLỖI:", error)

print("\nMô hình chạy thành công:")

print(
    comparison["successful_models"],
    "/",
    comparison["total_models"]
)

print(
    "Chủ đề đồng thuận:",
    comparison["consensus_topic"]
)

print(
    "Mức đồng thuận:",
    comparison["consensus_percent"],
    "%"
)

test_3 = comparison["success"]


# ==========================================================
# TEST 4: PHÂN LOẠI HÀNG LOẠT
# ==========================================================

print("\n" + "=" * 65)
print("TEST 4: PHÂN LOẠI HÀNG LOẠT")
print("=" * 65)

batch_texts = [

    "Đội tuyển Việt Nam chiến thắng trong trận bóng đá.",

    "Giá vàng tăng mạnh trong phiên giao dịch hôm nay.",

    "Bác sĩ khuyến cáo người dân kiểm tra sức khỏe định kỳ.",

    "Microsoft phát hành bản cập nhật Windows mới.",

    "Công an điều tra vụ án lừa đảo chiếm đoạt tài sản."

]

batch_result = predict_batch(

    texts=batch_texts,

    model_key="linear_svm"

)

for item in batch_result["results"]:

    print("\nVăn bản:", item["original_text"])

    if item["success"]:

        print("Chủ đề:", item["topic"])

    else:

        print("LỖI:", item["error"])

print(
    "\nSố văn bản thành công:",
    batch_result["successful_texts"]
)

print(
    "Số văn bản thất bại:",
    batch_result["failed_texts"]
)

print(
    "Thống kê chủ đề:",
    batch_result["topic_statistics"]
)

test_4 = batch_result["success"]


# ==========================================================
# TEST 5: KIỂM TRA DỮ LIỆU KHÔNG HỢP LỆ
# ==========================================================

print("\n" + "=" * 65)
print("TEST 5: KIỂM TRA XỬ LÝ LỖI")
print("=" * 65)

invalid_cases = [

    ("Văn bản trống", "", "linear_svm"),

    ("Văn bản chỉ có khoảng trắng", "   ", "linear_svm"),

    ("Dữ liệu None", None, "linear_svm"),

    ("Mô hình không tồn tại", text, "unknown_model"),

    ("Văn bản quá dài", "a" * 20001, "linear_svm")

]

handled_errors = 0

for name, invalid_text, model_key in invalid_cases:

    try:

        predict(invalid_text, model_key)

        print(name, "- KHÔNG ĐẠT")

    except ValueError as error:

        handled_errors += 1

        print(name, "- ĐẠT")

        print("Thông báo:", str(error))

test_5 = handled_errors == len(invalid_cases)


# ==========================================================
# TỔNG KẾT
# ==========================================================

test_results = {

    "Kiểm tra trạng thái hệ thống": test_1,

    "Phân loại văn bản": test_2,

    "So sánh 4 mô hình": test_3,

    "Phân loại hàng loạt": test_4,

    "Xử lý dữ liệu không hợp lệ": test_5

}

print("\n" + "=" * 65)
print("TỔNG KẾT KIỂM THỬ HỆ THỐNG AI")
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

print("Thất bại:", len(test_results) - passed_count)

if passed_count == len(test_results):

    print("\nHỆ THỐNG AI SẴN SÀNG TÍCH HỢP WEBSITE!")

else:

    print("\nCẦN KIỂM TRA LẠI HỆ THỐNG!")

print("=" * 65)
