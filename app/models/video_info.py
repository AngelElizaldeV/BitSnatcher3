from dataclasses import dataclass, field


@dataclass
class MediaFormat:
    format_id: str
    ext: str
    resolution: str = "-"
    height: int | None = None
    fps: int | None = None
    vcodec: str = "none"
    acodec: str = "none"
    filesize: int | None = None


@dataclass
class VideoInfo:
    title: str
    uploader: str
    duration: int
    thumbnail: str
    item_type: str
    webpage_url: str
    formats: list[MediaFormat] = field(default_factory=list)
    entries_count: int = 0