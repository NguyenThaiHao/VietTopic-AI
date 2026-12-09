VIETTOPIC AI - VIDEO DEMO

Chạy trên Windows từ thư mục gốc của dự án:
  .\demo_video\run_demo.ps1

Script sẽ:
- Chọn văn bản thật từ data\processed\test_raw.csv.
- Khởi chạy website Flask trên một cổng localhost ngẫu nhiên.
- Dùng SQLite tạm trong thư mục hệ thống; không ghi vào database dự án.
- Kiểm tra API phân loại đơn, hàng loạt, so sánh đủ bốn mô hình và kết quả đánh giá.
- Dùng Playwright thao tác, quay ở 1920x1080, chèn chú thích tiếng Việt và xuất MP4 bằng FFmpeg.
- Tự dừng website và dọn dữ liệu demo tạm sau khi hoàn tất.

Video đầu ra:
  E:\VIETTOPIC_FINAL\VietTopic_AI_Demo.mp4

Yêu cầu: môi trường .venv của dự án, Chromium Playwright và imageio-ffmpeg.
Nếu chưa cài trong .venv:
  .\.venv\Scripts\python.exe -m pip install playwright imageio-ffmpeg
  .\.venv\Scripts\python.exe -m playwright install chromium

Ghi chú nội dung: văn bản demo được lấy từ tập test VNTC đã có trong dự án.
Các chỉ số trên trang Kết quả thực nghiệm là số liệu của VNTC; chúng không
được diễn giải thành độ chính xác đã xác nhận trên mạng xã hội thực tế.
