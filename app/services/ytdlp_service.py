from yt_dlp import YoutubeDL

from app.models.download_options import DownloadOptions
from app.settings import FFMPEG_PATH
from app.models.video_info import VideoInfo, MediaFormat


def build_ytdlp_options(options: DownloadOptions, progress_hook=None):
    output_format = options.output_format.upper()
    quality = options.quality

    ydl_options = {
    "outtmpl": str(options.output_folder / "%(title)s.%(ext)s"),
    "ffmpeg_location": str(FFMPEG_PATH),
    "quiet": True,
    "progress_hooks": [progress_hook] if progress_hook else [],

    "continuedl": True,
    "retries": 10,
    "fragment_retries": 10,
    "file_access_retries": 10,

    "ignoreerrors": True,
    "noabort_on_error": True,
    "skip_unavailable_fragments": True,
    "extractor_retries": 5,

    "windowsfilenames": True,
    "keepvideo": False,
    "overwrites": True,
}

    if output_format == "MP3":
        kbps = quality.replace(" kbps", "")

        ydl_options.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": kbps,
            }],
        })

    else:
        selected_format = options.selected_format

        if selected_format:
            ydl_options.update({
                "format": f"{selected_format.format_id}+ba/b",
                "merge_output_format": "mp4",
            })
        else:
            height = quality.replace("p", "")

            ydl_options.update({
                "format": f"bv*[height<={height}]+ba/b[height<={height}]/b",
                "merge_output_format": "mp4",
            })

    return ydl_options


def download(options: DownloadOptions, progress_hook=None):
    ydl_options = build_ytdlp_options(options, progress_hook)

    with YoutubeDL(ydl_options) as ydl:
        ydl.download([options.url])

def parse_video_info(raw_info: dict) -> VideoInfo:
    item_type = raw_info.get("_type", "video")

    formats = []
    for fmt in raw_info.get("formats", []):
        formats.append(
            MediaFormat(
                format_id=str(fmt.get("format_id", "")),
                ext=fmt.get("ext", "-"),
                resolution=fmt.get("resolution") or fmt.get("format_note") or "-",
                height=fmt.get("height"),
                fps=fmt.get("fps"),
                vcodec=fmt.get("vcodec", "none"),
                acodec=fmt.get("acodec", "none"),
                filesize=fmt.get("filesize") or fmt.get("filesize_approx"),
            )
        )

    return VideoInfo(
        title=raw_info.get("title", "Sin título"),
        uploader=raw_info.get("uploader") or raw_info.get("channel") or "Canal desconocido",
        duration=raw_info.get("duration") or 0,
        thumbnail=raw_info.get("thumbnail") or "",
        item_type=item_type,
        webpage_url=raw_info.get("webpage_url") or raw_info.get("url") or "",
        formats=formats,
        entries_count=len(raw_info.get("entries", []) or []),
    )