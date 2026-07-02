from dataclasses import dataclass


@dataclass
class AppSettings:
    download_folder: str = "downloads"
    default_format: str = "MP4"
    default_mp4_quality: str = "1080p"
    default_mp3_quality: str = "192 kbps"
    remember_last_folder: bool = True