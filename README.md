
# VietTopic AI

## Xây dựng mô hình phân loại chủ đề bài đăng mạng xã hội tiếng Việt ứng dụng PhoBERT và học máy

![Python](https://img.shields.io/badge/Python-3.11.9-blue)
![Flask](https://img.shields.io/badge/Backend-Flask-green)
![Database](https://img.shields.io/badge/Database-SQLite-blue)
![AI](https://img.shields.io/badge/AI-PhoBERT-orange)
![Machine Learning](https://img.shields.io/badge/Machine-Learning-red)
![Tests](https://img.shields.io/badge/Tests-60%2F60-success)

## 1. Giới thiệu đề tài

VietTopic AI là hệ thống phân loại chủ đề văn bản tiếng Việt
ứng dụng các thuật toán học máy và mô hình ngôn ngữ PhoBERT.

Hệ thống được xây dựng nhằm hỗ trợ tự động nhận diện chủ đề
của văn bản tiếng Việt, so sánh hiệu quả giữa các mô hình
và cung cấp giao diện website trực quan cho người sử dụng.

## 2. Mục tiêu

- Xây dựng quy trình xử lý dữ liệu tiếng Việt.
- Nghiên cứu phương pháp biểu diễn văn bản TF-IDF.
- Huấn luyện các mô hình học máy.
- Fine-tuning mô hình PhoBERT.
- Đánh giá và so sánh hiệu quả phân loại.
- Xây dựng website tích hợp các mô hình AI.
- Quản lý lịch sử và thống kê kết quả phân loại.

## 3. Các mô hình AI

Hệ thống tích hợp 4 mô hình:

1. Multinomial Naive Bayes.
2. Logistic Regression.
3. Linear SVM.
4. PhoBERT.

## 4. Các chủ đề phân loại

Hệ thống hỗ trợ 10 nhóm chủ đề:

| STT | Chủ đề |
|---|---|
| 1 | Chính trị - Xã hội |
| 2 | Đời sống |
| 3 | Khoa học |
| 4 | Kinh doanh |
| 5 | Pháp luật |
| 6 | Sức khỏe |
| 7 | Thế giới |
| 8 | Thể thao |
| 9 | Văn hóa |
| 10 | Vi tính |

## 5. Bộ dữ liệu

Bộ dữ liệu sử dụng trong quá trình huấn luyện và đánh giá
là Vietnamese News Text Classification (VNTC).

Nguồn dữ liệu:

https://www.kaggle.com/datasets/trankhanhquynh/vntc-10topics-1-1

Sau quá trình làm sạch, loại bỏ dữ liệu trùng lặp
và phân chia dữ liệu, tổng số văn bản là 80.448.

| Tập dữ liệu | Số lượng |
|---|---:|
| Training | 26.928 |
| Validation | 6.732 |
| Testing | 46.788 |
| Tổng cộng | 80.448 |

## 6. Quy trình xử lý

1. Thu thập dữ liệu.
2. Khám phá và phân tích dữ liệu.
3. Làm sạch dữ liệu.
4. Loại bỏ dữ liệu trùng lặp.
5. Phân chia tập Train, Validation và Test.
6. Tiền xử lý và tách từ tiếng Việt bằng VnCoreNLP.
7. Trích xuất đặc trưng TF-IDF cho mô hình học máy.
8. Huấn luyện các mô hình Machine Learning.
9. Fine-tuning mô hình PhoBERT.
10. Đánh giá và so sánh các mô hình.
11. Tích hợp mô hình vào website.
12. Kiểm thử hệ thống.

## 7. Kết quả thực nghiệm

Các mô hình được đánh giá trên cùng tập Test
gồm 46.788 văn bản VNTC đã qua xử lý.

| Mô hình | Accuracy | Precision Macro | Recall Macro | F1 Macro |
|---|---:|---:|---:|---:|
| Logistic Regression | 93.37% | 92.62% | 91.11% | 91.76% |
| Linear SVM | 93.32% | 92.63% | 90.89% | 91.59% |
| Multinomial Naive Bayes | 90.06% | 88.67% | 87.96% | 88.28% |
| PhoBERT | 91.54% | 89.94% | 87.66% | 88.08% |

Logistic Regression đạt Accuracy và F1 Macro cao nhất
trong phạm vi thực nghiệm của đề tài.

## 8. Chức năng website

- Trang tổng quan hệ thống.
- Phân loại văn bản tiếng Việt.
- Lựa chọn mô hình AI.
- Hiển thị chủ đề dự đoán.
- Hiển thị Top K kết quả phân loại.
- Hiển thị xác suất hoặc điểm quyết định.
- So sánh kết quả giữa 4 mô hình.
- Phân loại hàng loạt.
- Quản lý lịch sử phân loại.
- Tìm kiếm và lọc lịch sử.
- Xem chi tiết kết quả.
- Xóa lịch sử phân loại.
- Thống kê và trực quan hóa dữ liệu.
- Hiển thị kết quả thực nghiệm.
- Giới thiệu đề tài.

## 9. Công nghệ sử dụng

### Artificial Intelligence

- Python
- Scikit-learn
- PyTorch
- Hugging Face Transformers
- PhoBERT
- TF-IDF
- VnCoreNLP
- Joblib

### Backend

- Flask
- REST API
- SQLite

### Frontend

- HTML5
- CSS3
- JavaScript
- Chart.js

### Development Tools

- Visual Studio Code
- Jupyter Notebook
- Kaggle Notebook
- Git
- GitHub

## 10. Cấu trúc dự án

```text
VietTopic-AI/
├── app/
│   ├── database/
│   ├── routes/
│   ├── services/
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   ├── templates/
│   └── __init__.py
├── models/
│   ├── machine_learning/
│   └── phobert/
├── notebooks/
├── results/
├── src/
├── .gitignore
├── README.md
├── requirements.txt
├── run.py
├── test_api.py
└── test_system.py
```


## 11. Hướng dẫn cài đặt

### Yêu cầu môi trường

- Windows 10 hoặc Windows 11.
- Python 3.11.9.
- Git.
- Git LFS.
- Java tương thích với VnCoreNLP.
- Kết nối Internet để tải mã nguồn và thư viện.

### Bước 1: Khởi tạo Git LFS

```powershell
git lfs install
```

### Bước 2: Tải dự án từ GitHub

```powershell
git clone https://github.com/NguyenThaiHao/VietTopic-AI.git
cd VietTopic-AI
git lfs pull
```

Các mô hình Machine Learning và trọng số PhoBERT
được lưu trữ bằng Git LFS.

Người sử dụng không cần huấn luyện lại mô hình.

### Bước 3: Tạo môi trường ảo

```powershell
python -m venv .venv
```

### Bước 4: Kích hoạt môi trường ảo

```powershell
.\.venv\Scripts\Activate.ps1
```

### Bước 5: Cài đặt thư viện

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

Danh sách thư viện được xuất từ môi trường phát triển
trên Windows và sử dụng PyTorch CPU.

### Bước 6: Chuẩn bị VnCoreNLP

Kiểm tra Java:

```powershell
java -version
```

Tải tài nguyên VnCoreNLP vào thư mục C:\VnCoreNLP:

```powershell
New-Item -ItemType Directory -Force -Path C:\VnCoreNLP
python -c "import py_vncorenlp; py_vncorenlp.download_model(save_dir=r'C:\VnCoreNLP')"
```

Thiết lập đường dẫn VnCoreNLP:

```powershell
$env:VNCORENLP_DIR = "C:\VnCoreNLP"
```

Có thể thay đổi đường dẫn tùy theo vị trí lưu
VnCoreNLP trên máy tính.

Nên sử dụng đường dẫn không chứa dấu tiếng Việt.

### Bước 7: Kiểm tra mô hình AI

```powershell
git lfs ls-files --size
git lfs fsck
```

Hệ thống sử dụng 9 file mô hình được quản lý
bằng Git LFS, bao gồm các mô hình baseline,
mô hình tối ưu, TF-IDF, Label Encoder và PhoBERT.

### Bước 8: Kiểm thử hệ thống

```powershell
python test_system.py
```

Kết quả mong đợi:

- Tổng số bài kiểm thử: 60.
- Thành công: 60.
- Thất bại: 0.

### Bước 9: Khởi chạy website

```powershell
python run.py
```

Truy cập website tại:

http://127.0.0.1:5000

### Lưu ý

- Không cần huấn luyện lại các mô hình AI.
- SQLite được khởi tạo tự động khi chạy hệ thống.
- Website hỗ trợ dự đoán bằng CPU.
- Không bắt buộc sử dụng GPU.
- Bộ dữ liệu huấn luyện không được lưu trực tiếp
  trong GitHub Repository.
- Biến môi trường VNCORENLP_DIR cần được thiết lập
  lại khi mở Terminal mới nếu chưa cấu hình cố định.
- Khả năng cài đặt trên môi trường khác cần được
  kiểm tra thực tế.

## 12. Các API chính

| Method | Endpoint | Chức năng |
|---|---|---|
| GET | /api/status | Trạng thái hệ thống |
| GET | /api/models | Danh sách mô hình |
| GET | /api/topics | Danh sách chủ đề |
| POST | /api/predict | Phân loại văn bản |
| POST | /api/compare | So sánh mô hình |
| POST | /api/batch | Phân loại hàng loạt |
| GET | /api/history | Xem lịch sử |
| GET | /api/history/{id} | Chi tiết lịch sử |
| DELETE | /api/history/{id} | Xóa một kết quả |
| DELETE | /api/history | Xóa toàn bộ lịch sử |
| GET | /api/statistics | Thống kê hệ thống |
| GET | /api/metrics | Kết quả thực nghiệm |

## 13. Kiểm thử hệ thống

Chạy chương trình kiểm thử:

```powershell
python test_system.py
```

Kết quả kiểm thử tự động trong môi trường phát triển:

| Nội dung | Kết quả |
|---|---:|
| Tổng số bài kiểm thử | 60 |
| Thành công | 60 |
| Thất bại | 0 |
| Tỷ lệ thành công | 100% |
| Thời gian thực hiện | 17.86 giây |

Kiểm thử bao gồm Backend, API, mô hình AI,
SQLite, khả năng render HTML, tải CSS và JavaScript,
xử lý đầu vào và quản lý dữ liệu.

Kiểm thử tương tác trên trình duyệt được thực hiện riêng.

## 14. Hạn chế

- Bộ dữ liệu VNTC chủ yếu bao gồm văn bản tin tức.
- Chưa đánh giá độc lập đầy đủ trên dữ liệu bài đăng
  mạng xã hội thực tế.
- Văn bản ngắn, tiếng lóng và nội dung đa chủ đề
  có thể ảnh hưởng đến kết quả phân loại.
- PhoBERT yêu cầu nhiều tài nguyên hơn các mô hình học máy.
- Linear SVM sử dụng điểm quyết định thay vì xác suất
  khi chưa thực hiện hiệu chỉnh xác suất.

## 15. Hướng phát triển

- Bổ sung dữ liệu mạng xã hội tiếng Việt được gán nhãn.
- Cải thiện khả năng xử lý tiếng lóng và từ viết tắt.
- Nghiên cứu phân loại văn bản đa nhãn.
- Tối ưu tốc độ dự đoán của PhoBERT.
- Nghiên cứu triển khai hệ thống trên nền tảng đám mây.

## 16. Tài liệu tham khảo

- PhoBERT: https://github.com/VinAIResearch/PhoBERT
- VnCoreNLP: https://github.com/vncorenlp/VnCoreNLP
- Scikit-learn: https://scikit-learn.org/
- PyTorch: https://pytorch.org/
- Flask: https://flask.palletsprojects.com/
- Hugging Face: https://huggingface.co/

## 17. Video demo

Video demo website VietTopic AI có thuyết minh tiếng Việt, phụ đề đồng bộ
và nhạc nền nhẹ:

[Xem hoặc tải video MP4](demo_video/VietTopic_AI_Demo_With_Voice.mp4)

Video được ghi bằng Playwright ở độ phân giải Full HD 1920x1080. Nội dung
phân loại dùng dữ liệu VNTC có trong dự án; kết quả đánh giá được lấy từ
các chỉ số thực nghiệm của hệ thống.

Các script hỗ trợ và hướng dẫn chạy nằm trong thư mục
[demo_video](demo_video/README.txt). Để tạo lại video trên Windows:

```powershell
.\demo_video\run_demo.ps1
.\.venv\Scripts\python.exe .\demo_video\add_voiceover.py
```

Video demo gốc và bản có thuyết minh là các tệp riêng biệt; việc tạo bản có
thuyết minh không ghi đè video gốc.

---

VietTopic AI - Vietnamese Topic Classification System
