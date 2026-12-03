
# ==========================================================
# KIỂM THỬ 3 MÔ HÌNH MACHINE LEARNING
# ==========================================================

import time

from app.services.ml_service import (
    predict_ml,
    get_ml_model_status,
    MODEL_CONFIG
)


# ==========================================================
# 1. KIỂM TRA FILE MÔ HÌNH
# ==========================================================

print("=" * 65)
print("KIỂM TRA MÔ HÌNH MACHINE LEARNING")
print("=" * 65)

for model in get_ml_model_status():

    print("\nMô hình:", model["model_name"])

    print("File:", model["file"])

    print("Tồn tại:", model["available"])

    print("Dung lượng:", model["size_mb"], "MB")


# ==========================================================
# 2. VĂN BẢN KIỂM THỬ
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
# 3. CHẠY KIỂM THỬ
# ==========================================================

start_time = time.perf_counter()

summary = []

for model_key, config in MODEL_CONFIG.items():

    print("\n" + "=" * 65)

    print("MÔ HÌNH:", config["name"])

    print("=" * 65)

    correct = 0

    success = 0

    for index, case in enumerate(test_cases, start=1):

        print("\nVăn bản", index)

        print("Nội dung:", case["text"])

        print("Chủ đề mong đợi:", case["topic"])

        try:

            result = predict_ml(
                case["text"],
                model_key=model_key
            )

            print("Dự đoán:", result["topic"])

            if result["score_type"] == "probability":

                print(
                    "Xác suất mô hình:",
                    result["probability_percent"],
                    "%"
                )

            else:

                print(
                    "Điểm quyết định SVM:",
                    round(result["score"], 4)
                )

            print(
                "Thời gian:",
                result["processing_time"],
                "giây"
            )

            success += 1

            if result["topic"] == case["topic"]:

                correct += 1

                print("Kết quả: KHỚP NHÃN MONG ĐỢI")

            else:

                print("Kết quả: KHÔNG KHỚP NHÃN")

        except Exception as error:

            print("LỖI:", str(error))

    summary.append({

        "model": config["name"],

        "success": success,

        "correct": correct,

        "total": len(test_cases)

    })


# ==========================================================
# 4. TỔNG KẾT KIỂM THỬ
# ==========================================================

print("\n" + "=" * 65)

print("TỔNG KẾT KIỂM THỬ MACHINE LEARNING")

print("=" * 65)

for item in summary:

    print("\nMô hình:", item["model"])

    print(
        "Chạy thành công:",
        f'{item["success"]}/{item["total"]}'
    )

    print(
        "Khớp nhãn mong đợi:",
        f'{item["correct"]}/{item["total"]}'
    )

total_success = sum(
    item["success"] for item in summary
)

total_tests = len(MODEL_CONFIG) * len(test_cases)

print("\nTổng lượt kiểm thử:", total_tests)

print("Thành công:", total_success)

print("Thất bại:", total_tests - total_success)

print(
    "Tổng thời gian:",
    round(time.perf_counter() - start_time, 2),
    "giây"
)

if total_success == total_tests:

    print("\nTÍCH HỢP MACHINE LEARNING THÀNH CÔNG!")

else:

    print("\nCẦN KIỂM TRA LẠI MÔ HÌNH!")

print("=" * 65)
