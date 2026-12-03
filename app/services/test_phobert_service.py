
# ==========================================================
# KIỂM THỬ MÔ HÌNH PHOBERT
# ==========================================================

import time

from app.services.phobert_service import (

    predict_phobert,

    get_phobert_status,

    load_phobert,

    get_max_length

)


# ==========================================================
# 1. KIỂM TRA TRẠNG THÁI MÔ HÌNH
# ==========================================================

print("=" * 65)

print("KIỂM TRA MÔ HÌNH PHOBERT")

print("=" * 65)

status = get_phobert_status()

print("Mô hình:", status["model_name"])

print("File:", status["file"])

print("Tồn tại:", status["available"])

print("Dung lượng:", status["size_mb"], "MB")

print("Thiết bị:", status["device"])


# ==========================================================
# 2. TẢI MÔ HÌNH
# ==========================================================

start_load = time.perf_counter()

tokenizer, model = load_phobert()

print(
    "Thời gian tải:",
    round(time.perf_counter() - start_load, 2),
    "giây"
)

print("Số nhãn:", model.config.num_labels)

print("Hidden size:", model.config.hidden_size)

print(
    "Độ dài đầu vào:",
    get_max_length(tokenizer, model)
)


# ==========================================================
# 3. VĂN BẢN KIỂM THỬ
# ==========================================================

test_cases = [

    {
        "topic": "Chính trị - Xã hội",
        "text": "Quốc hội thảo luận chính sách phát triển kinh tế xã hội và nâng cao đời sống người dân."
    },

    {
        "topic": "Đời sống",
        "text": "Những bí quyết giúp gia đình xây dựng cuộc sống hạnh phúc và chăm sóc con cái tốt hơn."
    },

    {
        "topic": "Khoa học",
        "text": "Các nhà khoa học phát hiện một hành tinh mới nằm ngoài hệ Mặt Trời."
    },

    {
        "topic": "Kinh doanh",
        "text": "Thị trường chứng khoán tăng điểm, cổ phiếu ngân hàng thu hút nhiều nhà đầu tư."
    },

    {
        "topic": "Pháp luật",
        "text": "Cơ quan công an khởi tố bị can về hành vi lừa đảo chiếm đoạt tài sản."
    },

    {
        "topic": "Sức khỏe",
        "text": "Bác sĩ khuyến cáo người dân tiêm vaccine và kiểm tra sức khỏe định kỳ."
    },

    {
        "topic": "Thế giới",
        "text": "Các nhà lãnh đạo châu Âu tổ chức hội nghị quốc tế nhằm thảo luận quan hệ ngoại giao."
    },

    {
        "topic": "Thể thao",
        "text": "Đội tuyển bóng đá Việt Nam giành chiến thắng trong trận chung kết."
    },

    {
        "topic": "Văn hóa",
        "text": "Liên hoan phim quốc tế quy tụ nhiều nghệ sĩ và đạo diễn nổi tiếng."
    },

    {
        "topic": "Vi tính",
        "text": "Microsoft phát hành bản cập nhật Windows giúp cải thiện bảo mật máy tính."
    }

]


# ==========================================================
# 4. CHẠY KIỂM THỬ
# ==========================================================

success_count = 0

correct_count = 0

start_time = time.perf_counter()

for index, case in enumerate(test_cases, start=1):

    print("\n" + "-" * 65)

    print("VĂN BẢN", index)

    print("Nội dung:", case["text"])

    print("Chủ đề mong đợi:", case["topic"])

    try:

        result = predict_phobert(

            case["text"],

            top_k=5

        )

        print("Sau khi tách từ:")

        print(result["segmented_text"])

        print("\nDự đoán:", result["topic"])

        print(
            "Xác suất mô hình:",
            result["probability_percent"],
            "%"
        )

        print("Số token:", result["token_count"])

        print(
            "Thời gian:",
            result["processing_time"],
            "giây"
        )

        print("\nTOP 5 CHỦ ĐỀ:")

        for rank, item in enumerate(

            result["top_predictions"],

            start=1

        ):

            print(

                f'{rank}. {item["topic"]}: '

                f'{item["probability_percent"]}%'

            )

        success_count += 1

        if result["topic"] == case["topic"]:

            correct_count += 1

            print("\nKết quả: KHỚP NHÃN MONG ĐỢI")

        else:

            print("\nKết quả: KHÔNG KHỚP NHÃN")

    except Exception as error:

        print("LỖI:", str(error))


# ==========================================================
# 5. TỔNG KẾT KIỂM THỬ
# ==========================================================

elapsed_time = time.perf_counter() - start_time

print("\n" + "=" * 65)

print("TỔNG KẾT KIỂM THỬ PHOBERT")

print("=" * 65)

print("Tổng số văn bản:", len(test_cases))

print("Thành công:", success_count)

print("Thất bại:", len(test_cases) - success_count)

print(
    "Khớp nhãn mong đợi:",
    f"{correct_count}/{len(test_cases)}"
)

print(
    "Tỷ lệ khớp nhãn:",
    round(correct_count / len(test_cases) * 100, 2),
    "%"
)

print(
    "Tổng thời gian:",
    round(elapsed_time, 2),
    "giây"
)

print("Thiết bị:", status["device"])

if success_count == len(test_cases):

    print("\nTÍCH HỢP PHOBERT THÀNH CÔNG!")

else:

    print("\nCẦN KIỂM TRA LẠI PHOBERT!")

print("=" * 65)
