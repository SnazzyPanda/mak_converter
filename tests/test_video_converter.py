from pathlib import Path

import pytest

from mak_converter.video_converter import convert_video, convert_video_folder


def test_single_mov_h264(sample_mov, tmp_path):
    out = convert_video(sample_mov, tmp_path, codec="h264")
    assert out.exists()
    assert out.suffix == ".mp4"


def test_single_mov_h265(sample_mov, tmp_path):
    out = convert_video(sample_mov, tmp_path, codec="h265")
    assert out.exists()
    assert out.suffix == ".mp4"


def test_output_filename(sample_mov, tmp_path):
    out = convert_video(sample_mov, tmp_path)
    assert out.stem == sample_mov.stem
    assert out.suffix == ".mp4"


def test_dest_dir_created(sample_mov, tmp_path):
    nested = tmp_path / "deep" / "nested"
    out = convert_video(sample_mov, nested)
    assert out.exists()


def test_invalid_codec_raises(sample_mov, tmp_path):
    with pytest.raises(ValueError, match="Unsupported codec"):
        convert_video(sample_mov, tmp_path, codec="av1")


def test_invalid_file_raises(tmp_path):
    fake = tmp_path / "fake.mov"
    fake.write_text("not a video")
    with pytest.raises(ValueError, match="Cannot convert"):
        convert_video(fake, tmp_path)


def test_convert_video_folder(sample_mov_folder, tmp_path):
    results = convert_video_folder(sample_mov_folder, tmp_path)
    assert len(results) == 2
    for p in results:
        assert p.exists()
        assert p.suffix == ".mp4"


def test_convert_video_folder_ignores_non_video(sample_mov_folder, tmp_path):
    results = convert_video_folder(sample_mov_folder, tmp_path)
    names = {r.name for r in results}
    assert "notes.txt" not in names
