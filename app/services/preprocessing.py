
# ==========================================================
# MODULE TIỀN XỬ LÝ VĂN BẢN TIẾNG VIỆT
# ==========================================================

import re
import html
import os
import unicodedata
import threading

from pathlib import Path
from functools import lru_cache

import py_vncorenlp


# ==========================================================
# 1. CẤU HÌNH ĐƯỜNG DẪN
# ==========================================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

VNCORENLP_DIR = Path(
    os.environ.get(
        "VNCORENLP_DIR",
        r"E:\VnCoreNLP"
    )
).expanduser().resolve()

_segmenter = None

_segmenter_lock = threading.RLock()


# ==========================================================
# 2. LÀM SẠCH VĂN BẢN
# ==========================================================

def clean_text(text):

    if text is None:
        return ""

    text = str(text)

    # Chuẩn hóa Unicode tiếng Việt
    text = unicodedata.normalize("NFC", text)

    # Giải mã ký tự HTML
    text = html.unescape(text)

    # Loại bỏ thẻ HTML
    text = re.sub(r"<[^>]+>", " ", text)

    # Loại bỏ URL
    text = re.sub(
        r"https?://\S+|www\.\S+",
        " ",
        text
    )

    # Loại bỏ ký tự ẩn
    text = re.sub(
        r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]",
        "",
        text
    )

    # Loại bỏ ký tự điều khiển
    text = re.sub(
        r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]",
        " ",
        text
    )

    # Chuẩn hóa khoảng trắng
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ==========================================================
# 3. KHỞI TẠO VNCORENLP
# ==========================================================

def get_segmenter():

    global _segmenter

    with _segmenter_lock:

        if _segmenter is not None:
            return _segmenter

        if not VNCORENLP_DIR.exists():

            raise FileNotFoundError(
                f"Không tìm thấy VnCoreNLP: {VNCORENLP_DIR}"
            )

        current_dir = os.getcwd()

        try:

            _segmenter = py_vncorenlp.VnCoreNLP(
                annotators=["wseg"],
                save_dir=str(VNCORENLP_DIR),
                max_heap_size="-Xmx2g"
            )

        finally:

            os.chdir(current_dir)

        return _segmenter


# ==========================================================
# 4. TÁCH TỪ TIẾNG VIỆT
# ==========================================================

@lru_cache(maxsize=128)
def word_segment(text):

    if not text.strip():
        return ""

    with _segmenter_lock:

        segmenter = get_segmenter()

        segmented_sentences = segmenter.word_segment(text)

    segmented_text = " ".join(segmented_sentences)

    return segmented_text.strip()


# ==========================================================
# 5. QUY TRÌNH TIỀN XỬ LÝ HOÀN CHỈNH
# ==========================================================

def preprocess_text(text):

    if text is None:
        raise ValueError("Văn bản không được để trống.")

    original_text = str(text)

    cleaned_text = clean_text(original_text)

    if not cleaned_text:

        raise ValueError(
            "Văn bản không hợp lệ sau khi làm sạch."
        )

    segmented_text = word_segment(cleaned_text)

    if not segmented_text:

        raise ValueError(
            "Không thể tách từ văn bản."
        )

    return {

        "original_text": original_text,

        "cleaned_text": cleaned_text,

        "segmented_text": segmented_text,

        "character_count": len(cleaned_text),

        "word_count": len(segmented_text.split())

    }


# ==========================================================
# 6. TIỀN XỬ LÝ CHO MACHINE LEARNING
# ==========================================================

def preprocess_for_ml(text):

    result = preprocess_text(text)

    return result["segmented_text"]


# ==========================================================
# 7. TIỀN XỬ LÝ CHO PHOBERT
# ==========================================================

def preprocess_for_phobert(text):

    result = preprocess_text(text)

    return result["segmented_text"]
