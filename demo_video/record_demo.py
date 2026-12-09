from __future__ import annotations

import csv
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path(r"E:\VIETTOPIC_FINAL\VietTopic_AI_Demo.mp4")
SOURCE_CSV = ROOT / "data" / "processed" / "test_raw.csv"
VNCORenLP_DIR = Path(os.environ.get("VNCORENLP_DIR", r"E:\VnCoreNLP"))
VIEWPORT = {"width": 1920, "height": 1080}
VIDEO_SIZE = {"width": 1920, "height": 1080}

sys.path.insert(0, str(ROOT))
os.environ.setdefault("VNCORENLP_DIR", str(VNCORenLP_DIR))


def load_real_examples() -> tuple[str, list[str]]:
    if not SOURCE_CSV.is_file():
        raise FileNotFoundError(f"Không tìm thấy dữ liệu VNTC: {SOURCE_CSV}")

    desired_labels = ("Vi tinh", "Kinh doanh", "Van hoa")
    selected: dict[str, str] = {}

    with SOURCE_CSV.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            label = row.get("label", "").strip()
            if label not in desired_labels or label in selected:
                continue

            text = " ".join(row.get("text", "").split())
            if 250 <= len(text) <= 1800:
                selected[label] = text

            if len(selected) == len(desired_labels):
                break

    missing = [label for label in desired_labels if label not in selected]
    if missing:
        raise RuntimeError(
            "Không tìm thấy đủ văn bản nguồn phù hợp trong test_raw.csv: "
            + ", ".join(missing)
        )

    return selected["Vi tinh"], [
        selected["Vi tinh"],
        selected["Kinh doanh"],
        selected["Van hoa"],
    ]


def wait_for_server(base_url: str, timeout: float = 30) -> None:
    deadline = time.monotonic() + timeout
    last_error: Exception | None = None

    while time.monotonic() < deadline:
        try:
            with urlopen(f"{base_url}/api/status", timeout=2) as response:
                if response.status == 200:
                    return
        except Exception as error:
            last_error = error
        time.sleep(0.25)

    raise RuntimeError(f"Website không khởi động được: {last_error}")


def verify_live_features(page, base_url: str, quick_text: str, batch_texts: list[str]) -> None:
    status_response = page.request.get(f"{base_url}/api/status")
    if not status_response.ok:
        raise RuntimeError(f"Kiểm tra trạng thái thất bại: HTTP {status_response.status}")

    status = status_response.json()["data"]
    if status["available_models"] != 4 or status["total_topics"] != 10:
        raise RuntimeError(
            "Trạng thái hệ thống không khớp: "
            f"{status['available_models']} mô hình, {status['total_topics']} chủ đề."
        )

    missing_models = [
        model["model_name"]
        for model in status["models"]
        if not model["available"]
    ]
    if missing_models:
        raise RuntimeError("Thiếu mô hình: " + ", ".join(missing_models))

    metrics_response = page.request.get(f"{base_url}/api/metrics")
    if not metrics_response.ok:
        raise RuntimeError(f"Không đọc được kết quả đánh giá: HTTP {metrics_response.status}")
    metrics = metrics_response.json()["data"]["metrics"]
    if len(metrics) != 4:
        raise RuntimeError(f"Kết quả thực nghiệm có {len(metrics)} mô hình, cần đủ 4.")

    single_response = page.request.post(
        f"{base_url}/api/predict",
        data={
            "text": quick_text,
            "model_key": "logistic_regression",
            "top_k": 5,
            "save_history": False,
        },
        timeout=120_000,
    )
    if not single_response.ok:
        raise RuntimeError(f"Phân loại nhanh thất bại: {single_response.text()}")
    single = single_response.json()["data"]
    if not single.get("success") or not single.get("topic"):
        raise RuntimeError("Mô hình không trả về chủ đề dự đoán cho văn bản thật.")

    compare_response = page.request.post(
        f"{base_url}/api/compare",
        data={"text": quick_text, "top_k": 5, "save_history": False},
        timeout=240_000,
    )
    if not compare_response.ok:
        raise RuntimeError(f"So sánh mô hình thất bại: {compare_response.text()}")
    comparison = compare_response.json()["data"]
    if comparison["successful_models"] != 4:
        errors = ", ".join(
            item.get("model_name", item.get("model_key", "mô hình"))
            for item in comparison.get("errors", [])
        )
        raise RuntimeError(
            "Không đủ 4 mô hình hoạt động trong kiểm thử thực tế. "
            f"Thành công {comparison['successful_models']}/4; lỗi: {errors}"
        )

    batch_response = page.request.post(
        f"{base_url}/api/batch",
        data={
            "texts": batch_texts,
            "model_key": "logistic_regression",
            "top_k": 3,
            "save_history": False,
        },
        timeout=120_000,
    )
    if not batch_response.ok:
        raise RuntimeError(f"Phân loại hàng loạt thất bại: {batch_response.text()}")
    batch = batch_response.json()["data"]
    if batch["successful_texts"] != len(batch_texts):
        raise RuntimeError(
            f"Phân loại hàng loạt thành công {batch['successful_texts']}/"
            f"{len(batch_texts)} văn bản."
        )

    print(
        "Kiểm thử trước khi quay: 4/4 mô hình, phân loại đơn, hàng loạt, "
        "trạng thái và kết quả đánh giá đều hoạt động."
    )


def add_caption(page, section: str, message: str) -> None:
    page.evaluate(
        """({section, message}) => {
            let bar = document.getElementById("viettopic-demo-caption");
            if (!bar) {
                bar = document.createElement("aside");
                bar.id = "viettopic-demo-caption";
                bar.innerHTML =
                    '<span class="demo-kicker"></span>' +
                    '<strong class="demo-title"></strong>' +
                    '<span class="demo-message"></span>';
                document.body.appendChild(bar);
            }
            bar.querySelector(".demo-kicker").textContent =
                "VIETTOPIC AI  ·  TRÌNH DIỄN ĐỒ ÁN";
            bar.querySelector(".demo-title").textContent = section;
            bar.querySelector(".demo-message").textContent = message;
            bar.classList.add("demo-visible");
        }""",
        {"section": section, "message": message},
    )
    page.add_style_tag(
        content="""
        #viettopic-demo-caption {
            position: fixed; z-index: 2147483647; left: 50%; bottom: 24px;
            transform: translate(-50%, 18px); width: min(1420px, 78vw);
            box-sizing: border-box; padding: 18px 26px 19px;
            border: 1px solid rgba(255,255,255,.2); border-radius: 16px;
            color: #f8fafc; background: rgba(15,23,42,.94);
            box-shadow: 0 16px 48px rgba(15,23,42,.28);
            font-family: "Be Vietnam Pro", "Segoe UI", sans-serif;
            opacity: 0; transition: opacity .55s ease, transform .55s ease;
            pointer-events: none; backdrop-filter: blur(12px);
        }
        #viettopic-demo-caption.demo-visible {
            opacity: 1; transform: translate(-50%, 0);
        }
        #viettopic-demo-caption .demo-kicker {
            display: block; margin-bottom: 5px; color: #93c5fd;
            font-size: 12px; font-weight: 700; letter-spacing: .12em;
        }
        #viettopic-demo-caption .demo-title {
            display: block; margin-bottom: 3px; font-size: 20px;
            line-height: 1.35; font-weight: 800;
        }
        #viettopic-demo-caption .demo-message {
            display: block; color: #dbeafe; font-size: 15px;
            line-height: 1.55;
        }
        """,
    )


def pause(page, seconds: float) -> None:
    page.wait_for_timeout(int(seconds * 1000))


def smooth_scroll(page, distance: int, seconds: float = 2.0) -> None:
    page.evaluate(
        """distance => window.scrollBy({
            top: distance, behavior: "smooth"
        })""",
        distance,
    )
    pause(page, seconds)


def click_navigation(page, path: str) -> None:
    page.locator(f".sidebar-menu a[href='{path}']").click()
    page.wait_for_url(f"**{path}")
    page.wait_for_load_state("domcontentloaded")


def create_cover(page, closing: bool = False) -> None:
    if closing:
        heading = "Xin trân trọng cảm ơn"
        subheading = "VietTopic AI · PhoBERT và học máy cho tiếng Việt"
        note = (
            "Kết quả đánh giá dùng tập test VNTC; chưa đại diện cho "
            "độ chính xác trên bài đăng mạng xã hội thực tế."
        )
        eyebrow = "TỔNG KẾT ĐỒ ÁN"
    else:
        heading = "VietTopic AI"
        subheading = (
            "Xây dựng mô hình phân loại chủ đề bài đăng mạng xã hội "
            "tiếng Việt ứng dụng PhoBERT và học máy"
        )
        note = "Video trình diễn hệ thống · Dữ liệu và dự đoán lấy trực tiếp từ dự án"
        eyebrow = "BÁO CÁO & BẢO VỆ ĐỒ ÁN CÔNG NGHỆ THÔNG TIN"

    page.set_content(
        f"""<!doctype html>
        <html lang="vi"><head><meta charset="utf-8">
        <style>
        * {{ box-sizing: border-box; }}
        body {{ margin: 0; width: 100vw; height: 100vh; overflow: hidden;
            color: #f8fafc; font-family: "Segoe UI", Arial, sans-serif;
            background: radial-gradient(ellipse at 70% 20%, #263c77 0, transparent 38%),
                        linear-gradient(135deg, #0b1224 0%, #111d3b 52%, #152c50 100%); }}
        .orb {{ position: absolute; width: 520px; height: 520px; right: 7%;
            top: 21%; border-radius: 50%; border: 1px solid rgba(147,197,253,.28);
            box-shadow: 0 0 100px rgba(59,130,246,.13), inset 0 0 100px rgba(59,130,246,.1); }}
        .orb:before,.orb:after {{ content: ""; position: absolute; inset: 56px;
            border: 1px solid rgba(147,197,253,.22); border-radius: 50%; }}
        .orb:after {{ inset: 128px; border-color: rgba(147,197,253,.35); }}
        .content {{ position: absolute; left: 10%; top: 50%;
            transform: translateY(-50%); width: 62%; animation: rise .9s ease both; }}
        .eyebrow {{ color: #93c5fd; font-size: 15px; font-weight: 700;
            letter-spacing: .17em; margin-bottom: 28px; }}
        h1 {{ font-size: 66px; margin: 0 0 20px; letter-spacing: -.035em; }}
        .sub {{ max-width: 1050px; font-size: 32px; line-height: 1.5;
            color: #dbeafe; font-weight: 500; }}
        .note {{ position: absolute; left: 10%; bottom: 8%; color: #bfdbfe;
            font-size: 18px; max-width: 1100px; }}
        .rule {{ width: 96px; height: 4px; background: #60a5fa;
            margin: 30px 0; border-radius: 9px; }}
        @keyframes rise {{ from {{ opacity: 0; transform: translateY(-44%); }}
            to {{ opacity: 1; transform: translateY(-50%); }} }}
        </style></head>
        <body><div class="orb"></div><main class="content">
        <div class="eyebrow">{eyebrow}</div><h1>{heading}</h1>
        <div class="rule"></div><div class="sub">{subheading}</div>
        </main><div class="note">{note}</div></body></html>"""
    )


def record_website(page, base_url: str, quick_text: str, batch_csv: Path) -> None:
    create_cover(page)
    pause(page, 9)

    page.goto(base_url, wait_until="domcontentloaded")
    page.locator("#dashboard-models .model-item").first.wait_for()
    page.locator("#total-models").wait_for()
    add_caption(
        page,
        "01 · Trang chủ và tổng quan",
        "Bốn mô hình AI, mười nhóm chủ đề và các thống kê được nạp từ hệ thống.",
    )
    pause(page, 7)

    page.locator("#quick-text").fill(quick_text)
    pause(page, 2)
    page.locator("#quick-submit").click()
    page.wait_for_function(
        """() => {
            const result = document.querySelector("#quick-result");
            const topic = document.querySelector("#result-topic");
            return result && !result.classList.contains("hidden") &&
                topic && topic.textContent.trim();
        }""",
        timeout=120_000,
    )
    quick_topic = page.locator("#result-topic").inner_text().strip()
    quick_score = page.locator("#result-score").inner_text().strip()
    add_caption(
        page,
        "02 · Phân loại nhanh",
        f"Kết quả thật: {quick_topic} · {quick_score}. Văn bản lấy từ tập test VNTC.",
    )
    pause(page, 9)

    click_navigation(page, "/predict")
    add_caption(
        page,
        "03 · Tiền xử lý và dự đoán",
        "Giao diện phân loại hiển thị văn bản gốc, làm sạch, tách từ và Top chủ đề.",
    )
    page.locator("#predict-text").fill(quick_text)
    pause(page, 2)
    page.locator("#predict-submit").click()
    page.locator("#prediction-result").wait_for(state="visible", timeout=120_000)
    page.locator("#preprocessing-section").scroll_into_view_if_needed()
    pause(page, 8)
    smooth_scroll(page, 440, 2.2)
    pause(page, 5)

    click_navigation(page, "/compare")
    add_caption(
        page,
        "04 · PhoBERT và các mô hình học máy",
        "Cùng một văn bản được xử lý lần lượt bởi Naive Bayes, Logistic Regression, Linear SVM và PhoBERT.",
    )
    page.locator("#compare-text").fill(quick_text)
    page.locator("#compare-submit").click()
    page.wait_for_function(
        """() => document.querySelectorAll(
            "#compare-model-results .compare-model-card"
        ).length === 4""",
        timeout=240_000,
    )
    page.locator("#compare-result").scroll_into_view_if_needed()
    pause(page, 8)
    smooth_scroll(page, 480, 2.4)
    pause(page, 7)
    smooth_scroll(page, 480, 2.4)
    pause(page, 5)

    click_navigation(page, "/batch")
    add_caption(
        page,
        "05 · Phân loại hàng loạt",
        "Nạp CSV UTF-8 tạo từ các văn bản thật trong test_raw.csv; hệ thống phân loại và thống kê kết quả.",
    )
    page.locator("#batch-file").set_input_files(str(batch_csv))
    page.locator("#batch-options").wait_for(state="visible")
    pause(page, 4)
    page.locator("#batch-submit").click()
    page.locator("#batch-result").wait_for(state="visible", timeout=120_000)
    page.wait_for_function(
        """() => Number(document.querySelector("#batch-success")?.textContent) > 0""",
        timeout=120_000,
    )
    total = page.locator("#batch-total").inner_text().strip()
    successful = page.locator("#batch-success").inner_text().strip()
    add_caption(
        page,
        "Kết quả xử lý CSV",
        f"Hệ thống đã xử lý {successful}/{total} văn bản thành công; biểu đồ và bảng hiển thị kết quả thực.",
    )
    pause(page, 8)
    smooth_scroll(page, 510, 2.3)
    pause(page, 6)

    click_navigation(page, "/history")
    page.locator("#history-table-body tr").first.wait_for()
    history_summary = page.locator("#history-summary").inner_text().strip()
    add_caption(
        page,
        "06 · Lịch sử phân loại",
        f"{history_summary} Có thể tra cứu, lọc và mở chi tiết từng kết quả.",
    )
    pause(page, 8)
    page.locator(".history-view-button").first.click()
    page.locator("#history-detail-modal[open]").wait_for()
    pause(page, 8)
    page.locator("#history-close-modal").click()

    click_navigation(page, "/statistics")
    page.locator("#stat-predictions").wait_for()
    page.wait_for_function(
        """() => document.querySelector("#stat-predictions")?.textContent.trim()
            && document.querySelector("#stat-predictions")?.textContent.trim() !== "—" """,
        timeout=30_000,
    )
    total_predictions = page.locator("#stat-predictions").inner_text().strip()
    add_caption(
        page,
        "07 · Thống kê và biểu đồ",
        f"{total_predictions} lượt dự đoán trong phiên demo được tổng hợp từ SQLite riêng; biểu đồ mô tả dữ liệu đã lưu.",
    )
    pause(page, 9)
    smooth_scroll(page, 560, 2.4)
    pause(page, 7)

    page.goto(f"{base_url}/metrics", wait_until="domcontentloaded")
    page.locator("#metric-table-body tr").nth(3).wait_for(timeout=30_000)
    add_caption(
        page,
        "08 · Kết quả đánh giá mô hình",
        "Các chỉ số Accuracy, Precision, Recall và F1 Macro đọc trực tiếp từ kết quả thực nghiệm VNTC.",
    )
    pause(page, 10)
    smooth_scroll(page, 560, 2.4)
    pause(page, 7)

    page.goto(f"{base_url}/about", wait_until="domcontentloaded")
    add_caption(
        page,
        "09 · Giới thiệu đề tài",
        "PhoBERT và TF-IDF được tích hợp trong website Flask, cùng lịch sử và báo cáo đánh giá.",
    )
    pause(page, 12)

    create_cover(page, closing=True)
    pause(page, 9)


def convert_video(source: Path, destination: Path) -> None:
    try:
        import imageio_ffmpeg
    except ImportError as error:
        raise RuntimeError(
            "Thiếu imageio-ffmpeg. Cài trong .venv bằng: "
            "python -m pip install imageio-ffmpeg"
        ) from error

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    command = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(source),
        "-vf",
        "scale=1920:1080:flags=lanczos,fps=30,format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-movflags",
        "+faststart",
        "-an",
        str(destination),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"FFmpeg không tạo được MP4:\n{result.stderr[-4000:]}")
    if not destination.is_file() or destination.stat().st_size < 1_000_000:
        raise RuntimeError("Tệp MP4 đầu ra không tồn tại hoặc có dung lượng bất thường.")


def main() -> None:
    try:
        from playwright.sync_api import sync_playwright
        from werkzeug.serving import make_server
        from app import create_app
    except ImportError as error:
        raise RuntimeError(
            "Thiếu thư viện cho demo. Cài trong .venv bằng: "
            "python -m pip install playwright imageio-ffmpeg; "
            "python -m playwright install chromium"
        ) from error

    quick_text, batch_texts = load_real_examples()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="viettopic-demo-") as temp_name:
        temp_dir = Path(temp_name)
        database_path = temp_dir / "demo_history.sqlite"
        batch_csv = temp_dir / "vntc_batch.csv"
        with batch_csv.open("w", encoding="utf-8-sig", newline="") as target:
            writer = csv.writer(target)
            writer.writerow(("post_id", "text"))
            for index, text in enumerate(batch_texts, start=1):
                writer.writerow((f"VNTC-{index}", text))

        app = create_app({"DATABASE_PATH": str(database_path)})
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]

        server = make_server("127.0.0.1", port, app, threaded=True)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        base_url = f"http://127.0.0.1:{port}"
        print(f"Website demo đã khởi chạy: {base_url}")

        try:
            wait_for_server(base_url)
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)

                validation_context = browser.new_context(viewport=VIEWPORT)
                validation_page = validation_context.new_page()
                verify_live_features(
                    validation_page,
                    base_url,
                    quick_text,
                    batch_texts,
                )
                validation_context.close()

                recording_context = browser.new_context(
                    viewport=VIEWPORT,
                    device_scale_factor=1,
                    record_video_dir=str(temp_dir),
                    record_video_size=VIDEO_SIZE,
                )
                recording_page = recording_context.new_page()
                started = time.monotonic()
                record_website(
                    recording_page,
                    base_url,
                    quick_text,
                    batch_csv,
                )
                duration = time.monotonic() - started

                if duration < 180:
                    create_cover(recording_page, closing=True)
                    pause(recording_page, 180 - duration + 2)
                    duration = time.monotonic() - started

                recording_page.close()
                recording_context.close()
                browser.close()

                if not 180 <= duration <= 300:
                    raise RuntimeError(
                        f"Thời lượng quay {duration:.1f} giây nằm ngoài khoảng 3–5 phút."
                    )

                recordings = sorted(
                    temp_dir.glob("*.webm"),
                    key=lambda path: path.stat().st_mtime,
                )
                if not recordings:
                    raise RuntimeError("Playwright không tạo được video WebM.")

                convert_video(recordings[-1], OUTPUT)
                print(f"Hoàn tất: {OUTPUT}")
                print(f"Độ phân giải: 1920x1080 | Thời lượng quay: {duration / 60:.2f} phút")
                print(f"Dung lượng: {OUTPUT.stat().st_size / (1024 * 1024):.1f} MB")
        finally:
            server.shutdown()
            server_thread.join(timeout=5)


if __name__ == "__main__":
    main()
