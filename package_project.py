
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from datetime import datetime

# ==========================================================
# 1. CAU HINH
# ==========================================================

PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = Path(r"E:\VIETTOPIC_FINAL")
VNCORENLP_DIR = Path(r"E:\VnCoreNLP")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ZIP_PATH = OUTPUT_DIR / "VietTopic_AI_Final.zip"

INCLUDE_DIRS = [
    "app",
    "data",
    "models",
    "notebooks",
    "results",
    "src"
]

INCLUDE_FILES = [
    ".gitignore",
    ".gitattributes",
    "README.md",
    "requirements.txt",
    "run.py",
    "test_api.py",
    "test_system.py",
    "package_project.py"
]

EXCLUDE_DIRS = {
    ".venv",
    ".git",
    ".vscode",
    "__pycache__",
    ".ipynb_checkpoints",
    ".pytest_cache",
    "uploads",
    "checkpoints",
    "wandb",
    "runs"
}

EXCLUDE_SUFFIXES = {
    ".pyc",
    ".pyo",
    ".bak",
    ".backup",
    ".old",
    ".swp",
    ".swo",
    ".tmp",
    ".log",
    ".db",
    ".sqlite",
    ".sqlite3",
    ".pem",
    ".key"
}

EXCLUDE_NAMES = {
    "kaggle.json",
    "credentials.json",
    "secrets.json",
    "training_args.bin"
}


# ==========================================================
# 2. KIEM TRA FILE
# ==========================================================

def should_exclude(file_path, root_dir):

    relative_path = file_path.relative_to(root_dir)

    if any(
        part in EXCLUDE_DIRS
        or part.startswith("checkpoint-")
        for part in relative_path.parts
    ):
        return True

    if file_path.suffix.lower() in EXCLUDE_SUFFIXES:
        return True

    if file_path.name.lower() in EXCLUDE_NAMES:
        return True

    if file_path.name.startswith(".env"):
        return True

    if file_path.name.endswith(
        ("-wal", "-shm", "-journal")
    ):
        return True

    return False


# ==========================================================
# 3. THU THAP FILE
# ==========================================================

files_to_package = []

for folder_name in INCLUDE_DIRS:

    folder = PROJECT_DIR / folder_name

    if not folder.exists():
        print(f"[WARNING] Missing: {folder_name}")
        continue

    for file_path in folder.rglob("*"):

        if file_path.is_file():

            if not should_exclude(
                file_path, PROJECT_DIR
            ):

                archive_name = (
                    Path("VietTopic-AI")
                    / file_path.relative_to(PROJECT_DIR)
                )

                files_to_package.append(
                    (file_path, archive_name)
                )


for file_name in INCLUDE_FILES:

    file_path = PROJECT_DIR / file_name

    if file_path.is_file():

        files_to_package.append(
            (
                file_path,
                Path("VietTopic-AI") / file_name
            )
        )


# ==========================================================
# 4. BO SUNG VNCORENLP
# ==========================================================

required_vncorenlp_files = [
    "VnCoreNLP-1.2.jar",
    "models/wordsegmenter/vi-vocab",
    "models/wordsegmenter/wordsegmenter.rdr"
]

for relative_name in required_vncorenlp_files:

    file_path = VNCORENLP_DIR / relative_name

    if not file_path.is_file():
        raise FileNotFoundError(file_path)

    archive_name = (
        Path("VietTopic-AI")
        / "resources"
        / "VnCoreNLP"
        / relative_name
    )

    files_to_package.append(
        (file_path, archive_name)
    )


# ==========================================================
# 5. THONG KE TRUOC KHI DONG GOI
# ==========================================================

total_files = len(files_to_package)

total_size = sum(
    file_path.stat().st_size
    for file_path, _ in files_to_package
)

print("=" * 65)
print("DONG GOI DO AN VIETTOPIC AI")
print("=" * 65)

print("Project:", PROJECT_DIR)
print("Output:", ZIP_PATH)
print("Total files:", total_files)
print(f"Original size: {total_size / 1024**2:.2f} MB")

print("\nKiem tra quyen chia se du lieu va mo hinh.")
print("File ZIP co the chua du lieu huan luyen.")

confirm = input(
    "\nNhap YES de bat dau dong goi: "
).strip()

if confirm != "YES":
    raise SystemExit("Da huy dong goi.")

if ZIP_PATH.exists():
    raise SystemExit(
        "File ZIP da ton tai. Hay doi ten hoac di chuyen file cu."
    )


# ==========================================================
# 6. TAO FILE ZIP
# ==========================================================

with ZipFile(
    ZIP_PATH,
    mode="w",
    compression=ZIP_DEFLATED,
    compresslevel=6,
    allowZip64=True
) as zip_file:

    for index, (file_path, archive_name) in enumerate(
        files_to_package,
        start=1
    ):

        zip_file.write(
            file_path,
            arcname=archive_name.as_posix()
        )

        if index % 100 == 0 or index == total_files:

            print(
                f"[{index}/{total_files}] "
                f"{index / total_files * 100:.1f}%"
            )

    setup_note = (
        "VIETTOPIC AI - HUONG DAN CAI DAT\n\n"
        "1. Cai dat Python 3.11 va Java.\n"
        "2. Tao moi truong ao .venv.\n"
        "3. Cai dat requirements.txt.\n"
        "4. Copy resources/VnCoreNLP den "
        "thu muc khong dau, vi du C:\\VnCoreNLP.\n"
        "5. Trong PowerShell, chay:\n"
        '$env:VNCORENLP_DIR = "C:\\VnCoreNLP"\n'
        "6. Chay python test_system.py.\n"
        "7. Chay python run.py.\n"
        "8. Truy cap http://127.0.0.1:5000\n\n"
        "Khong can huan luyen lai mo hinh.\n"
    )

    zip_file.writestr(
        "VietTopic-AI/HUONG_DAN_CAI_DAT.txt",
        setup_note
    )


# ==========================================================
# 7. KIEM TRA FILE ZIP
# ==========================================================

with ZipFile(ZIP_PATH, "r") as zip_file:

    bad_file = zip_file.testzip()

    if bad_file is not None:
        raise RuntimeError(
            f"ZIP integrity error: {bad_file}"
        )

    archive_count = len(zip_file.namelist())


zip_size = ZIP_PATH.stat().st_size / 1024**2

print("\n" + "=" * 65)
print("DONG GOI THANH CONG!")
print("=" * 65)

print("File ZIP:", ZIP_PATH)
print("Total files:", archive_count)
print(f"ZIP size: {zip_size:.2f} MB")
print("ZIP integrity: OK")
print("Created:", datetime.now())
print("=" * 65)
