from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from uuid import uuid4

from app.models.download_options import DownloadOptions
from app.models.video_info import VideoInfo


class DownloadStatus(Enum):
    PENDING = "Pendiente"
    ANALYZING = "Analizando"
    DOWNLOADING = "Descargando"
    PAUSED = "Pausada"
    COMPLETED = "Finalizada"
    FAILED = "Fallida"
    CANCELLED = "Cancelada"


@dataclass
class DownloadSession:
    options: DownloadOptions
    video_info: VideoInfo | None = None

    id: str = field(default_factory=lambda: str(uuid4()))
    status: DownloadStatus = DownloadStatus.PENDING

    progress: int = 0
    speed: str = ""
    error_message: str = ""

    created_at: datetime = field(default_factory=datetime.now)
    started_at: datetime | None = None
    finished_at: datetime | None = None

    def start(self):
        self.status = DownloadStatus.DOWNLOADING
        self.started_at = datetime.now()
        self.progress = 0
        self.error_message = ""

    def complete(self):
        self.status = DownloadStatus.COMPLETED
        self.progress = 100
        self.finished_at = datetime.now()

    def fail(self, message: str):
        self.status = DownloadStatus.FAILED
        self.error_message = message
        self.finished_at = datetime.now()

    def pause(self):
        self.status = DownloadStatus.PAUSED

    def cancel(self):
        self.status = DownloadStatus.CANCELLED
        self.finished_at = datetime.now()

    def update_progress(self, progress: int, speed: str = ""):
        self.progress = progress
        self.speed = speed