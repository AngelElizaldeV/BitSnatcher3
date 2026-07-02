from dataclasses import dataclass
from pathlib import Path
from app.models.video_info import MediaFormat


@dataclass
class DownloadOptions:
    url: str
    output_format: str
    quality: str
    output_folder: Path
    selected_format: MediaFormat | None = None