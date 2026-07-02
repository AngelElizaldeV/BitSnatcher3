from app.models.video_info import VideoInfo, MediaFormat


def is_video_format(fmt: MediaFormat) -> bool:
    return fmt.vcodec != "none" and fmt.height is not None


def build_video_options(info: VideoInfo) -> list[MediaFormat]:
    formats = [
        fmt for fmt in info.formats
        if is_video_format(fmt)
    ]

    formats.sort(
        key=lambda f: (
            f.height or 0,
            f.fps or 0,
            "av01" not in f.vcodec,
            "vp9" not in f.vcodec,
        ),
        reverse=True
    )

    clean_formats = []
    seen = set()

    for fmt in formats:
        key = (fmt.height, fmt.fps, fmt.vcodec)

        if key in seen:
            continue

        seen.add(key)
        clean_formats.append(fmt)

    return clean_formats


def format_video_label(fmt: MediaFormat) -> str:
    height = f"{fmt.height}p" if fmt.height else "Video"
    fps = f" • {fmt.fps} FPS" if fmt.fps else ""
    codec = fmt.vcodec.upper()

    if "avc1" in fmt.vcodec:
        codec = "H.264"
    elif "av01" in fmt.vcodec:
        codec = "AV1"
    elif "vp9" in fmt.vcodec:
        codec = "VP9"

    return f"{height}{fps} • {codec} • {fmt.ext.upper()}"