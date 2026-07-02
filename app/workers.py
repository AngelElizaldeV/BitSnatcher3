from PyQt6.QtCore import QThread, pyqtSignal
from yt_dlp import YoutubeDL
from app.settings import FFMPEG_PATH
from app.models.download_options import DownloadOptions
from app.services.ytdlp_service import download, parse_video_info
import requests
from PyQt6.QtGui import QPixmap


class AnalyzeWorker(QThread):
    success = pyqtSignal(object)
    error = pyqtSignal(str)

    def __init__(self, url: str):
        super().__init__()
        self.url = url

    def run(self):
        try:
            options = {
                "quiet": True,
                "skip_download": True,
                "extract_flat": "in_playlist",
                "ffmpeg_location": str(FFMPEG_PATH),
            }

            with YoutubeDL(options) as ydl:
                info = ydl.extract_info(self.url, download=False)

            video_info = parse_video_info(info)
            self.success.emit(video_info)

        except Exception as e:
            self.error.emit(str(e))


class DownloadWorker(QThread):
    progress = pyqtSignal(int, str)
    success = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, options: DownloadOptions):
        super().__init__()
        self.options = options

    def run(self):
        try:
            def hook(d):
                if d["status"] == "downloading":
                    total = d.get("total_bytes") or d.get("total_bytes_estimate")
                    downloaded = d.get("downloaded_bytes", 0)

                    if total:
                        percent_value = int(downloaded * 100 / total)
                    else:
                        percent_value = 0

                    speed = d.get("_speed_str", "")
                    self.progress.emit(percent_value, speed)

                elif d["status"] == "finished":
                    self.progress.emit(100, "Procesando...")

            download(self.options, hook)

            self.success.emit("Descarga finalizada")

        except Exception as e:
            self.error.emit(str(e))

class ThumbnailWorker(QThread):
    success = pyqtSignal(QPixmap)
    error = pyqtSignal(str)

    def __init__(self, thumbnail_url: str):
        super().__init__()
        self.thumbnail_url = thumbnail_url

    def run(self):
        try:
            if not self.thumbnail_url:
                self.error.emit("No hay miniatura disponible")
                return

            response = requests.get(self.thumbnail_url, timeout=10)
            response.raise_for_status()

            pixmap = QPixmap()
            pixmap.loadFromData(response.content)

            self.success.emit(pixmap)

        except Exception as e:
            self.error.emit(str(e))