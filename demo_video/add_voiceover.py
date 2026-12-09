from __future__ import annotations

import asyncio
import csv
import hashlib
import json
import math
import re
import shutil
import subprocess
import tempfile
import textwrap
import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from edge_tts import Communicate
from edge_tts.exceptions import NoAudioReceived


SOURCE_VIDEO = Path(r"E:\VIETTOPIC_FINAL\VietTopic_AI_Demo.mp4")
OUTPUT_VIDEO = Path(r"E:\VIETTOPIC_FINAL\VietTopic_AI_Demo_With_Voice.mp4")
METRICS_CSV = (
    Path(__file__).resolve().parents[1]
    / "results"
    / "metrics"
    / "final_4_models_comparison.csv"
)
VOICE = "vi-VN-NamMinhNeural"
SAMPLE_RATE = 48_000
VOICE_CACHE_DIR = Path(tempfile.gettempdir()) / "viettopic_ai_voice_cache"


@dataclass(frozen=True)
class Scene:
    start: float
    end: float
    narration: str


def vietnamese_number(number: int) -> str:
    digits = (
        "không",
        "một",
        "hai",
        "ba",
        "bốn",
        "năm",
        "sáu",
        "bảy",
        "tám",
        "chín",
    )

    def under_thousand(value: int) -> str:
        hundreds, remainder = divmod(value, 100)
        parts: list[str] = []
        if hundreds:
            parts.extend((digits[hundreds], "trăm"))
            if remainder and remainder < 10:
                parts.append("lẻ")
        if remainder >= 20:
            tens, ones = divmod(remainder, 10)
            parts.extend((digits[tens], "mươi"))
            if ones:
                parts.append("mốt" if ones == 1 else "lăm" if ones == 5 else digits[ones])
        elif remainder == 10:
            parts.append("mười")
        elif remainder > 0:
            parts.append("mười" if remainder < 20 and hundreds and remainder == 10 else digits[remainder])
        return " ".join(parts)

    if number < 0:
        return "âm " + vietnamese_number(-number)
    if number < 1000:
        return under_thousand(number)
    thousands, remainder = divmod(number, 1000)
    parts = [under_thousand(thousands), "nghìn"]
    if remainder:
        if remainder < 100:
            parts.append("không trăm")
        parts.append(under_thousand(remainder))
    return " ".join(parts)


def read_evaluation_metrics() -> tuple[int, str, str]:
    if not METRICS_CSV.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp chỉ số thực nghiệm: {METRICS_CSV}")

    with METRICS_CSV.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))

    row = next(
        (item for item in rows if item.get("Model") == "Logistic Regression"),
        None,
    )
    if row is None:
        raise RuntimeError("Không có dòng Logistic Regression trong kết quả VNTC.")

    samples = int(row["Samples"])
    accuracy = round(float(row["Accuracy"]) * 100, 2)
    f1_macro = round(float(row["F1_Macro"]) * 100, 2)
    accuracy_whole, accuracy_fraction = f"{accuracy:.2f}".split(".")
    f1_whole, f1_fraction = f"{f1_macro:.2f}".split(".")

    return (
        samples,
        f"{vietnamese_number(int(accuracy_whole))} phẩy "
        f"{' '.join('không' if digit == '0' else vietnamese_number(int(digit)) for digit in accuracy_fraction)}",
        f"{vietnamese_number(int(f1_whole))} phẩy "
        f"{' '.join('không' if digit == '0' else vietnamese_number(int(digit)) for digit in f1_fraction)}",
    )


def make_scenes(samples: int, accuracy: str, f1_macro: str) -> list[Scene]:
    return [
        Scene(
            2.7,
            18.1,
            "Xin kính chào quý thầy cô và hội đồng. Đây là VietTopic AI, "
            "đề tài xây dựng mô hình phân loại chủ đề bài đăng mạng xã hội "
            "tiếng Việt ứng dụng PhoBERT và học máy.",
        ),
        Scene(
            19.3,
            29.5,
            "Trang tổng quan cho biết trạng thái hệ thống, bốn mô hình và "
            "mười nhóm chủ đề. Ô phân loại nhanh nhận văn bản thật từ tập test VNTC.",
        ),
        Scene(
            30.5,
            48.5,
            "Trang phân loại thể hiện văn bản gốc, bước làm sạch và kết quả "
            "tách từ tiếng Việt bằng VnCoreNLP. Kết quả gồm chủ đề dự đoán, "
            "điểm ước lượng, thời gian xử lý và năm chủ đề ứng viên.",
        ),
        Scene(
            50.8,
            88.5,
            "Cùng một văn bản được xử lý bởi Multinomial Naive Bayes, "
            "Logistic Regression, Linear SVM và PhoBERT. Trong mẫu VNTC này, "
            "cả bốn mô hình cùng dự đoán chủ đề Vi tính. Logistic Regression "
            "ước lượng xác suất chín mươi ba phẩy bốn bốn phần trăm; PhoBERT "
            "là chín mươi tám phẩy năm tám phần trăm. Linear SVM hiển thị điểm "
            "quyết định, không phải xác suất. PhoBERT là mô hình ngôn ngữ "
            "tiền huấn luyện cho tiếng Việt, sau đó được tinh chỉnh cho bài "
            "toán phân loại. Điểm dự đoán và mức đồng thuận không bảo đảm "
            "kết quả luôn đúng.",
        ),
        Scene(
            90.2,
            108.5,
            "Phân loại hàng loạt nhận tệp CSV, cho xem trước dữ liệu và chọn "
            "cột văn bản. Kết quả hiển thị số dòng xử lý thành công, phân bố "
            "chủ đề và chi tiết từng văn bản; các mẫu lấy từ tập test VNTC.",
        ),
        Scene(
            110.2,
            128.5,
            "Lịch sử phiên demo lưu nội dung, mô hình, chủ đề, điểm dự đoán, "
            "thời điểm và chế độ xử lý. Người dùng có thể tìm kiếm, lọc và "
            "mở chi tiết từng lượt phân loại.",
        ),
        Scene(
            130.2,
            148.5,
            "Trang thống kê tổng hợp các lượt dự đoán đã lưu trong SQLite: "
            "phân bố chủ đề, mức sử dụng từng mô hình, hoạt động theo ngày "
            "và hình thức phân loại. Đây là số liệu vận hành, không phải "
            "độ chính xác.",
        ),
        Scene(
            150.2,
            164.5,
            "Trên tập test VNTC, Logistic Regression "
            f"đạt Accuracy {accuracy} phần trăm, F1 Macro {f1_macro} phần trăm. "
            "Chỉ số này chưa xác nhận hiệu năng trên mạng xã hội.",
        ),
        Scene(
            165.8,
            174.8,
            "Website kết hợp tiền xử lý tiếng Việt, TF-IDF, học máy, PhoBERT, "
            "lịch sử và báo cáo đánh giá.",
        ),
        Scene(
            176.0,
            183.7,
            "VietTopic AI hỗ trợ phân loại và so sánh mô hình. Xin trân trọng "
            "cảm ơn quý thầy cô và hội đồng.",
        ),
    ]


def probe_duration(ffmpeg: str, media_path: Path) -> float:
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(media_path)],
        capture_output=True,
        text=True,
    )
    match = re.search(
        r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)",
        result.stderr,
    )
    if not match:
        raise RuntimeError(f"Không đọc được thời lượng media: {media_path}")
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def ass_timestamp(seconds: float) -> str:
    centiseconds = max(0, round(seconds * 100))
    hours, centiseconds = divmod(centiseconds, 360_000)
    minutes, centiseconds = divmod(centiseconds, 6_000)
    whole_seconds, centiseconds = divmod(centiseconds, 100)
    return f"{hours}:{minutes:02}:{whole_seconds:02}.{centiseconds:02}"


async def render_scene_audio(
    scene: Scene,
    destination: Path,
) -> tuple[float, list[tuple[float, float, str]]]:
    communicator = Communicate(
        text=scene.narration,
        voice=VOICE,
        rate="+0%",
        pitch="+0Hz",
        boundary="SentenceBoundary",
        max_retries=2,
        retry_delay=3,
    )
    audio = bytearray()
    boundaries: list[tuple[float, float, str]] = []

    async for message in communicator.stream():
        if message["type"] == "audio":
            audio.extend(message["data"])
        elif message["type"] == "SentenceBoundary":
            start = message["offset"] / 10_000_000
            duration = message["duration"] / 10_000_000
            boundaries.append((start, start + duration, message["text"]))

    if not audio:
        raise RuntimeError("Edge-TTS không trả về dữ liệu âm thanh.")
    destination.write_bytes(audio)
    return len(audio), boundaries


async def create_narration(
    scenes: list[Scene],
    ffmpeg: str,
) -> tuple[list[Path], list[list[tuple[float, float, str]]]]:
    audio_files: list[Path] = []
    all_boundaries: list[list[tuple[float, float, str]]] = []
    VOICE_CACHE_DIR.mkdir(parents=True, exist_ok=True)

    for index, scene in enumerate(scenes, start=1):
        cache_key = hashlib.sha256(
            f"{VOICE}\0{scene.narration}".encode("utf-8")
        ).hexdigest()
        destination = VOICE_CACHE_DIR / f"{cache_key}.mp3"
        boundary_file = VOICE_CACHE_DIR / f"{cache_key}.json"
        if destination.is_file() and boundary_file.is_file():
            boundaries = json.loads(boundary_file.read_text(encoding="utf-8"))
            print(f"Dùng lại giọng đọc đã tạo cho cảnh {index:02}.")
        else:
            print(f"Đang tạo giọng đọc cảnh {index:02}...")
            for attempt in range(1, 4):
                try:
                    _, boundaries = await render_scene_audio(scene, destination)
                    break
                except NoAudioReceived as error:
                    if attempt == 3:
                        raise
                    delay = 15 * attempt
                    print(
                        f"Edge-TTS tạm ngắt ở cảnh {index:02}; "
                        f"thử lại sau {delay}s ({error})."
                    )
                    await asyncio.sleep(delay)
            boundary_file.write_text(
                json.dumps(boundaries, ensure_ascii=False),
                encoding="utf-8",
            )
        duration = probe_duration(ffmpeg, destination)
        available = scene.end - scene.start
        if duration > available - 0.25:
            raise RuntimeError(
                f"Lời đọc cảnh {index} dài {duration:.1f}s, "
                f"nhưng cảnh chỉ có {available:.1f}s. "
                "Hãy rút gọn lời thoại trước khi ghép."
            )
        audio_files.append(destination)
        all_boundaries.append(boundaries)
        print(f"Giọng đọc cảnh {index:02}: {duration:.1f}s / {available:.1f}s")
        if index < len(scenes):
            await asyncio.sleep(5)

    return audio_files, all_boundaries


def write_subtitles(
    scenes: list[Scene],
    boundaries: list[list[tuple[float, float, str]]],
    destination: Path,
) -> None:
    content = [
        "[Script Info]",
        "Title: VietTopic AI - Thuyet minh tieng Viet",
        "ScriptType: v4.00+",
        "PlayResX: 1920",
        "PlayResY: 1080",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Narration,Arial,34,&H00FFFFFF,&H0000FFFF,&H00131F33,"
        "&H960B1220,0,0,0,0,100,100,0,0,3,1,0,2,120,120,205,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, "
        "MarginV, Effect, Text",
    ]
    for scene, sentence_boundaries in zip(scenes, boundaries):
        for offset_start, offset_end, sentence in sentence_boundaries:
            start = scene.start + offset_start
            end = min(scene.end, scene.start + offset_end + 0.15)
            if end <= start:
                end = min(scene.end, start + 1.0)
            lines = textwrap.wrap(sentence.strip(), width=48)
            text = r"\N".join(lines).replace("{", r"\{").replace("}", r"\}")
            content.append(
                f"Dialogue: 0,{ass_timestamp(start)},{ass_timestamp(end)},"
                f"Narration,,0,0,0,,{text}"
            )
    destination.write_text("\n".join(content), encoding="utf-8")


def midi_frequency(note: int) -> float:
    return 440.0 * (2.0 ** ((note - 69) / 12.0))


def create_instrumental_bed(destination: Path, duration: float) -> None:
    chords = (
        (48, 52, 55, 60),
        (45, 48, 52, 57),
        (41, 45, 48, 53),
        (43, 47, 50, 55),
    )
    sample_count = math.ceil(duration * SAMPLE_RATE)
    chunk_size = SAMPLE_RATE

    with wave.open(str(destination), "wb") as target:
        target.setnchannels(2)
        target.setsampwidth(2)
        target.setframerate(SAMPLE_RATE)

        for chunk_start in range(0, sample_count, chunk_size):
            count = min(chunk_size, sample_count - chunk_start)
            times = (
                np.arange(chunk_start, chunk_start + count, dtype=np.float64)
                / SAMPLE_RATE
            )
            cycle_time = np.mod(times, 64.0)
            chord_index = np.floor(cycle_time / 16.0).astype(np.int32)
            position = np.mod(cycle_time, 16.0)
            blend = np.clip((position - 13.0) / 3.0, 0.0, 1.0)
            blend = blend * blend * (3.0 - 2.0 * blend)

            samples = np.zeros(count, dtype=np.float64)
            for chord_number, chord in enumerate(chords):
                mask = chord_index == chord_number
                if not np.any(mask):
                    continue
                next_chord = chords[(chord_number + 1) % len(chords)]
                local_times = times[mask]
                local_blend = blend[mask]
                current = np.zeros(local_times.size, dtype=np.float64)
                following = np.zeros(local_times.size, dtype=np.float64)
                for note_index, note in enumerate(chord):
                    frequency = midi_frequency(note)
                    phase = note_index * 0.47
                    current += 0.007 * np.sin(2 * np.pi * frequency * local_times + phase)
                    current += 0.0014 * np.sin(4 * np.pi * frequency * local_times + phase)
                    next_frequency = midi_frequency(next_chord[note_index])
                    following += 0.007 * np.sin(
                        2 * np.pi * next_frequency * local_times + phase
                    )
                    following += 0.0014 * np.sin(
                        4 * np.pi * next_frequency * local_times + phase
                    )
                samples[mask] = (
                    current * (1.0 - local_blend) + following * local_blend
                )

            # A very soft, slow arpeggio gives the pad a gentle instrumental pulse.
            beat = np.floor(times / 4.0).astype(np.int32)
            beat_position = np.mod(times, 4.0)
            note_index = np.mod(beat, 4)
            melody = np.zeros(count, dtype=np.float64)
            for chord_number, chord in enumerate(chords):
                mask = (chord_index == chord_number) & (beat_position < 2.8)
                for tone_index in range(4):
                    note_mask = mask & (note_index == tone_index)
                    if not np.any(note_mask):
                        continue
                    local_time = beat_position[note_mask]
                    frequency = midi_frequency(chord[tone_index] + 12)
                    envelope = np.exp(-1.6 * local_time)
                    melody[note_mask] += (
                        0.0035
                        * envelope
                        * np.sin(2 * np.pi * frequency * local_time)
                    )

            samples += melody
            fade_in = np.clip(times / 2.0, 0.0, 1.0)
            fade_out = np.clip((duration - times) / 4.0, 0.0, 1.0)
            samples *= np.minimum(fade_in, fade_out)
            samples = np.clip(samples * 1.35, -0.85, 0.85)

            stereo = np.column_stack((samples, samples * 0.97))
            target.writeframes((stereo * 32767).astype("<i2").tobytes())


def escape_filter_path(path: Path) -> str:
    return path.resolve().as_posix().replace(":", r"\:").replace("'", r"\'")


def mux_video(
    ffmpeg: str,
    scenes: list[Scene],
    voice_files: list[Path],
    music_file: Path,
    subtitle_file: Path,
    duration: float,
) -> None:
    args = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(SOURCE_VIDEO),
    ]
    for voice_file in voice_files:
        args.extend(("-i", str(voice_file)))
    args.extend(("-i", str(music_file)))

    filters: list[str] = []
    voice_labels = []
    for index, scene in enumerate(scenes):
        label = f"voice{index}"
        voice_labels.append(f"[{label}]")
        delay_ms = round(scene.start * 1000)
        filters.append(
            f"[{index + 1}:a]adelay=delays={delay_ms}:all=1[{label}]"
        )

    voice_inputs = "".join(voice_labels)
    filters.append(
        f"{voice_inputs}amix=inputs={len(voice_files)}:duration=longest:"
        "dropout_transition=0:normalize=0[voice]"
    )
    music_input = len(voice_files) + 1
    filters.append(
        f"[{music_input}:a]volume=0.42,"
        f"afade=t=in:st=0:d=2,"
        f"afade=t=out:st={max(0, duration - 5):.3f}:d=5,"
        f"atrim=duration={duration:.3f}[music]"
    )
    filters.append(
        f"[voice][music]amix=inputs=2:duration=longest:"
        f"dropout_transition=1:normalize=0,"
        f"loudnorm=I=-17:TP=-1.5:LRA=11,"
        f"atrim=duration={duration:.3f}[audio]"
    )

    subtitle_filter = f"ass=filename='{escape_filter_path(subtitle_file)}'"

    args.extend(
        (
            "-filter_complex",
            ";".join(filters),
            "-map",
            "0:v:0",
            "-map",
            "[audio]",
            "-vf",
            subtitle_filter,
            "-t",
            f"{duration:.3f}",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-movflags",
            "+faststart",
            str(OUTPUT_VIDEO),
        )
    )
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"FFmpeg không thể ghép video:\n{result.stderr[-5000:]}")


def verify_output(ffmpeg: str, source_duration: float) -> None:
    probe = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(OUTPUT_VIDEO)],
        capture_output=True,
        text=True,
    )
    metadata = probe.stderr
    duration_match = re.search(
        r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)",
        metadata,
    )
    if not duration_match:
        raise RuntimeError("Không xác định được thời lượng video đã xuất.")
    hours, minutes, seconds = duration_match.groups()
    output_duration = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    if abs(output_duration - source_duration) > 0.2:
        raise RuntimeError(
            f"Thời lượng đầu ra {output_duration:.2f}s lệch video gốc "
            f"{source_duration:.2f}s."
        )
    video_stream = re.search(r"Video: [^\n]*?(\d{3,5})x(\d{3,5})", metadata)
    if not video_stream or video_stream.groups() != ("1920", "1080"):
        raise RuntimeError("Video đầu ra không giữ độ phân giải 1920x1080.")
    if "Audio:" not in metadata or "aac" not in metadata.lower():
        raise RuntimeError("Video đầu ra không có luồng âm thanh AAC.")

    volume = subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-i",
            str(OUTPUT_VIDEO),
            "-af",
            "volumedetect",
            "-f",
            "null",
            "NUL",
        ],
        capture_output=True,
        text=True,
    )
    volume_info = volume.stderr
    mean = re.search(r"mean_volume:\s*([-\d.]+) dB", volume_info)
    maximum = re.search(r"max_volume:\s*([-\d.]+) dB", volume_info)
    if not mean or not maximum or float(mean.group(1)) <= -60:
        raise RuntimeError("Luồng âm thanh đầu ra quá nhỏ hoặc im lặng.")

    print(
        f"Đã xác minh MP4: 1920x1080, {output_duration:.2f}s, AAC stereo; "
        f"âm lượng trung bình {mean.group(1)} dB, đỉnh {maximum.group(1)} dB."
    )


def main() -> None:
    if not SOURCE_VIDEO.is_file():
        raise FileNotFoundError(f"Không tìm thấy video gốc: {SOURCE_VIDEO}")
    if OUTPUT_VIDEO.exists() and OUTPUT_VIDEO.resolve() == SOURCE_VIDEO.resolve():
        raise RuntimeError("Tệp đầu ra không được ghi đè video gốc.")

    try:
        import imageio_ffmpeg
    except ImportError as error:
        raise RuntimeError(
            "Thiếu FFmpeg trong môi trường dự án; cài imageio-ffmpeg."
        ) from error

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    source_duration = probe_duration(ffmpeg, SOURCE_VIDEO)
    samples, spoken_accuracy, spoken_f1 = read_evaluation_metrics()
    scenes = make_scenes(samples, spoken_accuracy, spoken_f1)
    OUTPUT_VIDEO.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="viettopic-voice-") as temp_name:
        temp_dir = Path(temp_name)
        voice_files, boundaries = asyncio.run(
            create_narration(scenes, ffmpeg)
        )
        subtitles = temp_dir / "captions_vi.ass"
        write_subtitles(scenes, boundaries, subtitles)

        music = temp_dir / "ambient_instrumental.wav"
        create_instrumental_bed(music, source_duration)
        mux_video(
            ffmpeg,
            scenes,
            voice_files,
            music,
            subtitles,
            source_duration,
        )
        verify_output(ffmpeg, source_duration)

    shutil.rmtree(VOICE_CACHE_DIR, ignore_errors=False)
    print(f"Hoàn tất: {OUTPUT_VIDEO}")
    print(f"Dung lượng: {OUTPUT_VIDEO.stat().st_size / (1024 * 1024):.1f} MB")
    print(f"Giọng đọc: {VOICE} (nam, giọng tiếng Việt tổng quát)")
    print("Phụ đề tiếng Việt đã được chèn trực tiếp vào hình ảnh.")


if __name__ == "__main__":
    main()
