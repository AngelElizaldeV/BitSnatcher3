from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtGui import QPixmap
from yt_dlp import YoutubeDL
import requests

from app.settings import FFMPEG_PATH
from app.models.download_options import DownloadOptions
from app.services.ytdlp_service import download, parse_video_info


class DownloadCancelledError(Exception):
    """Excepción interna para cancelar desde el hook de yt-dlp."""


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

        except Exception as error:
            self.error.emit(str(error))


class DownloadWorker(QThread):
    progress = pyqtSignal(int, str)
    success = pyqtSignal(str)
    error = pyqtSignal(str)
    cancelled = pyqtSignal()

    def __init__(self, options: DownloadOptions):
        super().__init__()
        self.options = options
        self._cancel_requested = False

    def request_cancel(self):
        self._cancel_requested = True
        self.requestInterruption()

    def is_cancel_requested(self) -> bool:
        return (
            self._cancel_requested
            or self.isInterruptionRequested()
        )

    def run(self):
        try:
            def hook(data):
                if self.is_cancel_requested():
                    raise DownloadCancelledError(
                        "Descarga cancelada por el usuario."
                    )

                status = data.get("status")

                if status == "downloading":
                    total = (
                        data.get("total_bytes")
                        or data.get("total_bytes_estimate")
                    )
                    downloaded = data.get("downloaded_bytes", 0)

                    percent_value = (
                        int(downloaded * 100 / total)
                        if total
                        else 0
                    )

                    speed = data.get("_speed_str", "")
                    self.progress.emit(percent_value, speed)

                elif status == "finished":
                    self.progress.emit(100, "Procesando...")

            download(self.options, hook)

            if self.is_cancel_requested():
                self.cancelled.emit()
                return

            self.success.emit("Descarga finalizada")

        except Exception as error:
            if (
                self.is_cancel_requested()
                or isinstance(error, DownloadCancelledError)
            ):
                self.cancelled.emit()
            else:
                self.error.emit(str(error))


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

            response = requests.get(
                self.thumbnail_url,
                timeout=10,
            )
            response.raise_for_status()

            pixmap = QPixmap()
            pixmap.loadFromData(response.content)

            self.success.emit(pixmap)

        except Exception as error:
            self.error.emit(str(error))