"""Generate the AïnSfax explainer with French neural narration and subtitles."""

from __future__ import annotations

import asyncio
import math
import re
import subprocess
import tempfile
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SLIDES = ROOT / "video" / "slides"
NARRATION = ROOT / "video" / "narration"
OUTPUT = ROOT / "output" / "video"
SUBTITLES = ROOT / "video" / "ainsfax-explicatif.srt"
FINAL = OUTPUT / "ainsfax-explicatif.mp4"
SILENT = OUTPUT / "ainsfax-silent.mp4"
MIX = OUTPUT / "narration-complete.wav"

VOICE = "fr-FR-YvesNeural"
RATE = "-5%"
PITCH = "-1Hz"
FPS = 24
SILENCE_BETWEEN_SLIDES = 0.55
SAMPLE_RATE = 24_000
SAMPLE_WIDTH = 2
CHANNELS = 1


def split_sentences(paragraph: str) -> list[str]:
    return [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", paragraph.strip()) if sentence.strip()]


def timestamp(seconds: float) -> str:
    milliseconds = max(0, round(seconds * 1000))
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{milliseconds:03}"


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wav_file:
        return wav_file.getnframes() / wav_file.getframerate()


async def synthesize(text: str, mp3_path: Path) -> list[dict[str, int | str]]:
    audio: list[bytes] = []
    sentence_marks: list[dict[str, int | str]] = []
    communicate = edge_tts.Communicate(
        text,
        voice=VOICE,
        rate=RATE,
        pitch=PITCH,
        boundary="SentenceBoundary",
    )
    async for part in communicate.stream():
        if part["type"] == "audio":
            audio.append(part["data"])
        elif part["type"] == "SentenceBoundary":
            sentence_marks.append(part)
    if not audio:
        raise RuntimeError(f"Aucun audio reçu pour : {text[:80]}")
    mp3_path.write_bytes(b"".join(audio))
    return sentence_marks


def convert_to_wav(ffmpeg: str, source: Path, target: Path) -> None:
    command = [
        ffmpeg, "-y", "-loglevel", "error", "-i", str(source),
        "-vn", "-ar", str(SAMPLE_RATE), "-ac", str(CHANNELS),
        "-c:a", "pcm_s16le", str(target),
    ]
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def subtitle_cues(
    sentences: list[str], marks: list[dict[str, int | str]], duration: float, slide_start: float
) -> list[tuple[float, float, str]]:
    cues: list[tuple[float, float, str]] = []
    if len(sentences) == len(marks):
        for index, (sentence, mark) in enumerate(zip(sentences, marks)):
            local_start = int(mark["offset"]) / 10_000_000
            local_end = (int(mark["offset"]) + int(mark["duration"])) / 10_000_000
            if index + 1 < len(marks):
                next_start = int(marks[index + 1]["offset"]) / 10_000_000
                local_end = min(local_end, next_start - 0.04)
            start = max(0.0, min(local_start, duration))
            end = max(start + 0.12, min(local_end, duration))
            cues.append((slide_start + start, slide_start + end, sentence))
        return cues

    # Keep usable subtitles if the speech service changes its sentence markers.
    word_counts = [max(1, len(sentence.split())) for sentence in sentences]
    total_words = sum(word_counts)
    cursor = 0
    for sentence, word_count in zip(sentences, word_counts):
        start = duration * cursor / total_words
        cursor += word_count
        end = duration * cursor / total_words
        cues.append((slide_start + start, slide_start + end, sentence))
    return cues


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def wrap_caption(text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and probe.textlength(candidate, font=font) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines or [""]


def render_caption(slide: Image.Image, caption: str | None) -> bytes:
    if not caption:
        return slide.tobytes()

    font = load_font(32)
    lines = wrap_caption(caption, font, max_width=1120)
    if len(lines) > 3:
        font = load_font(28)
        lines = wrap_caption(caption, font, max_width=1120)

    line_height = 42 if font.size >= 32 else 37
    panel_height = 24 + line_height * len(lines)
    panel_top = max(500, 720 - panel_height - 24)
    overlay = Image.new("RGBA", slide.size, (0, 0, 0, 0))
    panel = ImageDraw.Draw(overlay)
    panel.rounded_rectangle(
        (48, panel_top, 1232, panel_top + panel_height),
        radius=14,
        fill=(13, 13, 13, 232),
    )
    frame = Image.alpha_composite(slide.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(frame)
    y = panel_top + 12
    for line in lines:
        bounds = draw.textbbox((0, 0), line, font=font)
        width = bounds[2] - bounds[0]
        x = (1280 - width) / 2
        draw.text((x, y), line, font=font, fill=(244, 242, 238))
        y += line_height
    return frame.tobytes()


def build_silent_video(ffmpeg: str, slides: list[Image.Image], durations: list[float], cues: list[list[tuple[float, float, str]]]) -> int:
    timeline: list[tuple[float, float, int, float]] = []
    cursor = 0.0
    for index, duration in enumerate(durations):
        segment_end = cursor + duration
        timeline.append((cursor, segment_end, index, duration))
        cursor = segment_end
        if index < len(durations) - 1:
            timeline.append((cursor, cursor + SILENCE_BETWEEN_SLIDES, index, duration))
            cursor += SILENCE_BETWEEN_SLIDES

    total_frames = math.ceil(cursor * FPS)
    command = [
        ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s:v", "1280x720", "-r", str(FPS), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(SILENT),
    ]
    rendered: dict[tuple[int, str | None], bytes] = {}
    process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert process.stdin is not None
    region_index = 0
    cue_indices = [0] * len(slides)
    try:
        for frame_index in range(total_frames):
            frame_time = frame_index / FPS
            while region_index < len(timeline) - 1 and frame_time >= timeline[region_index][1]:
                region_index += 1
            region_start, _, slide_index, audio_duration = timeline[region_index]
            local_time = frame_time - region_start
            caption: str | None = None
            if local_time < audio_duration:
                slide_cues = cues[slide_index]
                current_cue = cue_indices[slide_index]
                while current_cue < len(slide_cues) and frame_time >= slide_cues[current_cue][1]:
                    current_cue += 1
                cue_indices[slide_index] = current_cue
                if current_cue < len(slide_cues):
                    cue_start, cue_end, cue_text = slide_cues[current_cue]
                    if cue_start <= frame_time < cue_end:
                        caption = cue_text
            cache_key = (slide_index, caption)
            frame_bytes = rendered.get(cache_key)
            if frame_bytes is None:
                frame_bytes = render_caption(slides[slide_index], caption)
                rendered[cache_key] = frame_bytes
            process.stdin.write(frame_bytes)
        process.stdin.close()
    except BaseException:
        process.kill()
        process.wait()
        raise

    error = process.stderr.read().decode("utf-8", errors="replace") if process.stderr else ""
    exit_code = process.wait()
    if exit_code != 0:
        raise RuntimeError(f"Échec de l’encodage vidéo : {error.strip()}")
    return total_frames


async def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    NARRATION.mkdir(parents=True, exist_ok=True)
    paragraphs = [item.strip().replace("\n", " ") for item in (ROOT / "video" / "voix-off.txt").read_text(encoding="utf-8").split("\n\n") if item.strip()]
    slide_paths = [SLIDES / f"slide-{index}.png" for index in range(1, 9)]
    if len(paragraphs) != len(slide_paths):
        raise ValueError("Il faut un paragraphe de narration par diapositive.")
    missing = [path for path in slide_paths if not path.exists()]
    if missing:
        raise FileNotFoundError("Diapositive manquante : " + ", ".join(map(str, missing)))

    images = [Image.open(path).convert("RGB") for path in slide_paths]
    if any(image.size != (1280, 720) for image in images):
        raise ValueError("Les diapositives doivent être au format 1280 × 720.")

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    durations: list[float] = []
    slide_cues: list[list[tuple[float, float, str]]] = []
    sentences_by_slide = [split_sentences(paragraph) for paragraph in paragraphs]

    with tempfile.TemporaryDirectory(prefix="ainsfax-ai-voice-") as temporary_directory:
        temp = Path(temporary_directory)
        for index, (paragraph, sentences) in enumerate(zip(paragraphs, sentences_by_slide), start=1):
            print(f"Synthèse vocale : diapositive {index}/8…", flush=True)
            mp3_path = temp / f"slide-{index:02}.mp3"
            marks = await synthesize(paragraph, mp3_path)
            wav_path = NARRATION / f"slide-{index:02}.wav"
            convert_to_wav(ffmpeg, mp3_path, wav_path)
            durations.append(wav_duration(wav_path))
            slide_cues.append(subtitle_cues(sentences, marks, durations[-1], 0.0))

    absolute_cues: list[list[tuple[float, float, str]]] = []
    full_cues: list[tuple[float, float, str]] = []
    slide_start = 0.0
    for index, (duration, local_cues) in enumerate(zip(durations, slide_cues)):
        shifted = [(start + slide_start, end + slide_start, text) for start, end, text in local_cues]
        absolute_cues.append(shifted)
        full_cues.extend(shifted)
        slide_start += duration
        if index < len(durations) - 1:
            slide_start += SILENCE_BETWEEN_SLIDES

    with SUBTITLES.open("w", encoding="utf-8", newline="\n") as subtitles:
        for number, (start, end, text) in enumerate(full_cues, start=1):
            subtitles.write(f"{number}\n{timestamp(start)} --> {timestamp(end)}\n{text}\n\n")

    with wave.open(str(MIX), "wb") as mixed:
        mixed.setnchannels(CHANNELS)
        mixed.setsampwidth(SAMPLE_WIDTH)
        mixed.setframerate(SAMPLE_RATE)
        silence = b"\x00" * round(SAMPLE_RATE * SILENCE_BETWEEN_SLIDES) * SAMPLE_WIDTH * CHANNELS
        for index in range(1, len(durations) + 1):
            with wave.open(str(NARRATION / f"slide-{index:02}.wav"), "rb") as source:
                if (source.getnchannels(), source.getsampwidth(), source.getframerate()) != (CHANNELS, SAMPLE_WIDTH, SAMPLE_RATE):
                    raise ValueError("Format audio inattendu dans la narration générée.")
                mixed.writeframes(source.readframes(source.getnframes()))
            if index < len(durations):
                mixed.writeframes(silence)

    frame_count = build_silent_video(ffmpeg, images, durations, absolute_cues)
    mux_command = [
        ffmpeg, "-y", "-loglevel", "error", "-i", str(SILENT), "-i", str(MIX),
        "-sub_charenc", "UTF-8", "-i", str(SUBTITLES),
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-c:s", "mov_text",
        "-metadata", "title=AïnSfax — capsule explicative",
        "-metadata", "comment=Voix française de synthèse par Edge TTS; sous-titres incrustés et sélectionnables",
        "-metadata:s:s:0", "language=fra", "-shortest", "-movflags", "+faststart", str(FINAL),
    ]
    subprocess.run(mux_command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    SILENT.unlink(missing_ok=True)
    MIX.unlink(missing_ok=True)
    duration = sum(durations) + SILENCE_BETWEEN_SLIDES * (len(durations) - 1)
    print(f"Vidéo : {FINAL}")
    print(f"Voix : {VOICE} — durée approximative : {duration / 60:.1f} min")
    print(f"Sous-titres : {SUBTITLES} ({len(full_cues)} phrases, incrustées et sélectionnables)")
    print(f"Images encodées : {frame_count} à {FPS} images/s")


if __name__ == "__main__":
    asyncio.run(main())
