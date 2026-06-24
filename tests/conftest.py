from pathlib import Path

import pytest
import ffmpeg
import static_ffmpeg
from PIL import Image
import pillow_heif

static_ffmpeg.add_paths()


@pytest.fixture(scope="session")
def sample_heic(tmp_path_factory) -> Path:
    img = Image.new("RGB", (64, 64), color=(100, 149, 237))
    path = tmp_path_factory.mktemp("fixtures") / "sample.heic"
    heif_file = pillow_heif.from_pillow(img)
    heif_file.save(str(path))
    return path


@pytest.fixture(scope="session")
def sample_heic_folder(tmp_path_factory, sample_heic) -> Path:
    folder = tmp_path_factory.mktemp("folder")
    for name in ("a.heic", "b.heic", "c.heic"):
        img = Image.new("RGB", (32, 32), color=(255, 0, 0))
        heif_file = pillow_heif.from_pillow(img)
        heif_file.save(str(folder / name))
    # Non-HEIC file — should be ignored by convert_folder
    (folder / "notes.txt").write_text("not an image")
    return folder


def _make_test_mov(path: Path) -> None:
    (
        ffmpeg
        .input("testsrc=duration=1:size=64x64:rate=1", format="lavfi")
        .output(str(path), vcodec="libx264", pix_fmt="yuv420p")
        .run(quiet=True, overwrite_output=True)
    )


@pytest.fixture(scope="session")
def sample_mov(tmp_path_factory) -> Path:
    path = tmp_path_factory.mktemp("video_fixtures") / "sample.mov"
    _make_test_mov(path)
    return path


@pytest.fixture(scope="session")
def sample_mov_folder(tmp_path_factory) -> Path:
    folder = tmp_path_factory.mktemp("video_folder")
    for name in ("v1.mov", "v2.mov"):
        _make_test_mov(folder / name)
    (folder / "notes.txt").write_text("not a video")
    return folder
