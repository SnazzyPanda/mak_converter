import os
import subprocess
import sys
from pathlib import Path

import ffmpeg

_POPEN_KWARGS: dict = (
    {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}
)

if getattr(sys, "frozen", False):
    # Running inside a PyInstaller bundle — locate ffmpeg.exe under _MEIPASS.
    # PyInstaller may place it in a platform subdirectory (e.g. win32/) so walk
    # the tree rather than assuming the root.
    _bundle = sys._MEIPASS  # type: ignore[attr-defined]
    _ffmpeg_name = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    for _dirpath, _dirs, _files in os.walk(_bundle):
        if _ffmpeg_name in _files:
            os.environ["PATH"] = _dirpath + os.pathsep + os.environ.get("PATH", "")
            break
    else:
        os.environ["PATH"] = _bundle + os.pathsep + os.environ.get("PATH", "")
else:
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
        stream = (
            ffmpeg
            .input(str(src))
            .output(str(dest), vcodec=_CODEC_MAP[codec], acodec="aac", pix_fmt="yuv420p")
        )
        args = ffmpeg.compile(stream, overwrite_output=True)
        result = subprocess.run(args, capture_output=True, **_POPEN_KWARGS)
        if result.returncode != 0:
            raise ffmpeg.Error("ffmpeg", result.stdout, result.stderr)
    except FileNotFoundError as exc:
        raise ValueError(
            f"Cannot convert '{src}': ffmpeg not found. "
            "Reinstall the app or ensure ffmpeg is on your PATH."
        ) from exc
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
