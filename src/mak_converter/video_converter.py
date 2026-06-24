from pathlib import Path

import ffmpeg
import static_ffmpeg

static_ffmpeg.add_paths()

_VIDEO_EXTENSIONS = {".hevc", ".mov"}
_CODEC_MAP = {"h264": "libx264", "h265": "libx265"}


def convert_video(src: Path, dest_dir: Path, codec: str = "h264") -> Path:
    codec = codec.lower()
    if codec not in _CODEC_MAP:
        raise ValueError(f"Unsupported codec '{codec}'. Choose h264 or h265.")

    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / (src.stem + ".mp4")

    try:
        (
            ffmpeg
            .input(str(src))
            .output(str(dest), vcodec=_CODEC_MAP[codec], acodec="aac", pix_fmt="yuv420p")
            .run(quiet=True, overwrite_output=True)
        )
    except ffmpeg.Error as exc:
        stderr = exc.stderr.decode(errors="replace") if exc.stderr else str(exc)
        raise ValueError(f"Cannot convert '{src}': {stderr}") from exc

    return dest


def convert_video_folder(src_dir: Path, dest_dir: Path, codec: str = "h264") -> list[Path]:
    video_files = [
        p for p in src_dir.iterdir()
        if p.is_file() and p.suffix.lower() in _VIDEO_EXTENSIONS
    ]
    results = []
    for f in sorted(video_files):
        results.append(convert_video(f, dest_dir, codec))
    return results
