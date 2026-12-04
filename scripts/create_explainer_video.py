"""Build a narrated MP4 from AïnSfax slide exports and French WAV narration."""

from pathlib import Path
import subprocess
import wave

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SLIDES = ROOT / "video" / "slides"
AUDIO = ROOT / "video" / "narration"
OUTPUT = ROOT / "output" / "video"
OUTPUT.mkdir(parents=True, exist_ok=True)
SILENT = OUTPUT / "ainsfax-silent.mp4"
FINAL = OUTPUT / "ainsfax-explicatif.mp4"
MIX = OUTPUT / "narration-complete.wav"
SUBTITLES = ROOT / "video" / "ainsfax-explicatif.srt"
FPS = 24

captions = [
    "AïnSfax est un prototype pédagogique. Les lieux et mesures sont fictifs.",
    "Un signalement devient une estimation de perte et un dossier suivi.",
    "Le navigateur appelle REST. REST orchestre SOAP et JPA.",
    "XSD valide le catalogue. XPath filtre. WSDL et JAXB décrivent SOAP.",
    "Jersey expose le CRUD. Hibernate persiste dans H2 ou MySQL.",
    "Le tableau reprend la palette papier, encre et gris du portfolio.",
    "Services web, Java RMI et CORBA relient des processus distribués.",
    "Démarrer SOAP, déployer Tomcat, puis rejouer le CRUD et Postman.",
]


def timestamp(seconds: float) -> str:
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{milliseconds:03}"


def main() -> None:
    audio_paths = [AUDIO / f"slide-{i:02}.wav" for i in range(1, 9)]
    slide_paths = [SLIDES / f"slide-{i}.png" for i in range(1, 9)]
    missing = [path for path in slide_paths + audio_paths if not path.exists()]
    if missing:
        raise FileNotFoundError("Ressource manquante : " + ", ".join(str(path) for path in missing))

    images = [Image.open(path).convert("RGB") for path in slide_paths]
    size = images[0].size
    if size != (1280, 720) or any(image.size != size for image in images):
        raise ValueError("Les diapositives doivent être au format identique 1280 × 720.")

    durations = []
    audio_format = None
    audio_frames = []
    for path in audio_paths:
        with wave.open(str(path), "rb") as wav:
            current_format = (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getcomptype())
            if audio_format is None:
                audio_format = current_format
            elif current_format != audio_format:
                raise ValueError("Toutes les voix off WAV doivent utiliser le même format.")
            frames = wav.readframes(wav.getnframes())
            duration = len(frames) / (wav.getframerate() * wav.getnchannels() * wav.getsampwidth())
            durations.append(duration + 1.1)
            audio_frames.append(frames)

    channels, sample_width, sample_rate, compression = audio_format
    silence_samples = int(1.1 * sample_rate)
    silence = b"\x00" * silence_samples * channels * sample_width
    with wave.open(str(MIX), "wb") as mixed:
        mixed.setnchannels(channels)
        mixed.setsampwidth(sample_width)
        mixed.setframerate(sample_rate)
        mixed.setcomptype(compression, "not compressed")
        for frames, duration in zip(audio_frames, durations):
            mixed.writeframes(frames)
            mixed.writeframes(silence)

    writer = cv2.VideoWriter(str(SILENT), cv2.VideoWriter_fourcc(*"mp4v"), FPS, size)
    if not writer.isOpened():
        raise RuntimeError("OpenCV ne peut pas créer le flux vidéo MP4.")
    try:
        for image, duration in zip(images, durations):
            frame = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)
            count = round(duration * FPS)
            for _ in range(count):
                writer.write(frame)
    finally:
        writer.release()

    cue_start = 0.0
    with SUBTITLES.open("w", encoding="utf-8-sig", newline="\n") as subtitles:
        for number, (caption, duration) in enumerate(zip(captions, durations), start=1):
            cue_end = cue_start + duration - 0.15
            subtitles.write(f"{number}\n{timestamp(cue_start)} --> {timestamp(cue_end)}\n{caption}\n\n")
            cue_start += duration

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    command = [
        ffmpeg, "-y", "-i", str(SILENT), "-i", str(MIX), "-sub_charenc", "UTF-8", "-i", str(SUBTITLES),
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "22",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-c:s", "mov_text",
        "-metadata:s:s:0", "language=fra",
        "-shortest", "-movflags", "+faststart", str(FINAL),
    ]
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    capture = cv2.VideoCapture(str(FINAL))
    if not capture.isOpened():
        raise RuntimeError("Le MP4 généré ne peut pas être relu.")
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
    capture.release()
    if frame_count < 8 * FPS:
        raise RuntimeError("Le MP4 généré paraît incomplet.")
    SILENT.unlink(missing_ok=True)
    MIX.unlink(missing_ok=True)
    print(f"Vidéo : {FINAL} ({frame_count} images, environ {frame_count / FPS:.0f} secondes)")
    print(f"Sous-titres : {SUBTITLES}")


if __name__ == "__main__":
    main()
