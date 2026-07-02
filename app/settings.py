from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

BIN_DIR = ROOT_DIR / "bin"
DOWNLOADS_DIR = ROOT_DIR / "downloads"

FFMPEG_PATH = BIN_DIR / "ffmpeg.exe"
FFPROBE_PATH = BIN_DIR / "ffprobe.exe"


def ffmpeg_exists():
    return FFMPEG_PATH.exists() and FFPROBE_PATH.exists()