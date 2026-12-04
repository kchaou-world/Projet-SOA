"""Create the clean, source-only AïnSfax handoff archive."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "AinSfax-projet-complet.zip"
EXCLUDED_DIRS = {".git", "target", "tmp", "__pycache__"}
EXCLUDED_FILES = {ARCHIVE.name, "ainsfax-video-source.pptx", "ainsfax-silent.mp4", "narration-complete.wav"}

files = []
for path in ROOT.rglob("*"):
    if not path.is_file() or path.name in EXCLUDED_FILES:
        continue
    relative = path.relative_to(ROOT)
    if any(part in EXCLUDED_DIRS for part in relative.parts):
        continue
    files.append((path, relative.as_posix()))

with ZipFile(ARCHIVE, "w", compression=ZIP_DEFLATED, compresslevel=8) as archive:
    for path, relative in sorted(files, key=lambda item: item[1].lower()):
        archive.write(path, relative)

print(f"{ARCHIVE} ({ARCHIVE.stat().st_size:,} bytes; {len(files)} fichiers)")
