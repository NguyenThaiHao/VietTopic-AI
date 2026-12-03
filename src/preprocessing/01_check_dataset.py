
from pathlib import Path

# Xác định thư mục gốc của dự án
PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_DIR / "data" / "raw" / "archive" / "Ver1.1"

TRAIN_DIR = DATA_DIR / "Train_Full" / "Train_Full"
TEST_DIR = DATA_DIR / "Test_Full" / "Test_Full"

print("=" * 60)
print("KIỂM TRA DATASET VNTC")
print("=" * 60)

# Kiểm tra đường dẫn
if not DATA_DIR.exists():
    raise FileNotFoundError(
        f"Không tìm thấy Dataset tại: {DATA_DIR}"
    )

if not TRAIN_DIR.exists():
    raise FileNotFoundError(
        f"Không tìm thấy thư mục Train: {TRAIN_DIR}"
    )

if not TEST_DIR.exists():
    raise FileNotFoundError(
        f"Không tìm thấy thư mục Test: {TEST_DIR}"
    )

# Lấy danh sách chủ đề
train_labels = sorted(
    [p.name for p in TRAIN_DIR.iterdir() if p.is_dir()]
)

test_labels = sorted(
    [p.name for p in TEST_DIR.iterdir() if p.is_dir()]
)

print("\nSố chủ đề Train:", len(train_labels))
print("Số chủ đề Test:", len(test_labels))

print("\nDanh sách chủ đề:")
for label in train_labels:
    print("-", label)

# Đếm số file văn bản
train_count = sum(
    1 for p in TRAIN_DIR.rglob("*.txt")
)

test_count = sum(
    1 for p in TEST_DIR.rglob("*.txt")
)

print("\nSố file Train:", train_count)
print("Số file Test:", test_count)

# Kiểm tra đọc thử một văn bản
sample_files = list(TRAIN_DIR.rglob("*.txt"))

if sample_files:
    sample_file = sample_files[0]

    with open(sample_file, "r", encoding="utf-16") as f:
        content = f.read()

    print("\nĐọc thử văn bản:")
    print("File:", sample_file.name)
    print(content[:500])

print("\nHOÀN TẤT KIỂM TRA DATASET!")
