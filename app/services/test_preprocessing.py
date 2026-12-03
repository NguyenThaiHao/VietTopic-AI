
# ==========================================================
# KIỂM THỬ MODULE TIỀN XỬ LÝ
# ==========================================================

import time

from app.services.preprocessing import (
    preprocess_text,
    VNCORENLP_DIR
)


test_texts = [

    "Đội tuyển Việt Nam giành chiến thắng trong trận đấu bóng đá.",

    "Bộ Y tế khuyến cáo người dân chủ động phòng chống dịch bệnh.",

    "Giá vàng trong nước tăng mạnh trong phiên giao dịch hôm nay.",

    "Các nhà khoa học phát triển công nghệ trí tuệ nhân tạo mới.",

    "Facebook cập nhật tính năng mới. Xem tại https://example.com",

    "<p>Hôm nay thời tiết rất đẹp!</p>"

]


print("=" * 65)
print("KIỂM THỬ TIỀN XỬ LÝ VĂN BẢN")
print("=" * 65)

print("VnCoreNLP:", VNCORENLP_DIR)

print("Tồn tại:", VNCORENLP_DIR.exists())

success_count = 0

start_time = time.time()


for index, text in enumerate(test_texts, start=1):

    print("\n" + "-" * 65)

    print(f"VĂN BẢN {index}")

    try:

        result = preprocess_text(text)

        print("Văn bản gốc:")

        print(result["original_text"])

        print("\nSau khi làm sạch:")

        print(result["cleaned_text"])

        print("\nSau khi tách từ:")

        print(result["segmented_text"])

        print("\nSố ký tự:", result["character_count"])

        print("Số đơn vị sau tách từ:", result["word_count"])

        print("Trạng thái: THÀNH CÔNG")

        success_count += 1

    except Exception as error:

        print("LỖI:", str(error))


elapsed_time = time.time() - start_time

print("\n" + "=" * 65)

print("TỔNG KẾT KIỂM THỬ")

print("=" * 65)

print("Tổng số văn bản:", len(test_texts))

print("Thành công:", success_count)

print("Thất bại:", len(test_texts) - success_count)

print(f"Thời gian: {elapsed_time:.2f} giây")

if success_count == len(test_texts):

    print("\nMODULE TIỀN XỬ LÝ HOẠT ĐỘNG TỐT!")

else:

    print("\nCẦN KIỂM TRA LẠI MODULE!")

print("=" * 65)
