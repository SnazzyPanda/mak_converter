from pathlib import Path

import pytest
from PIL import Image

from mak_converter.converter import convert_file, convert_folder


def test_single_file_jpeg(sample_heic, tmp_path):
    out = convert_file(sample_heic, tmp_path, fmt="JPEG")
    assert out.exists()
    img = Image.open(out)
    assert img.format == "JPEG"


def test_single_file_png(sample_heic, tmp_path):
    out = convert_file(sample_heic, tmp_path, fmt="PNG")
    assert out.exists()
    img = Image.open(out)
    assert img.format == "PNG"


def test_output_filename_jpeg(sample_heic, tmp_path):
    out = convert_file(sample_heic, tmp_path, fmt="JPEG")
    assert out.stem == sample_heic.stem
    assert out.suffix == ".jpg"


def test_output_filename_png(sample_heic, tmp_path):
    out = convert_file(sample_heic, tmp_path, fmt="PNG")
    assert out.stem == sample_heic.stem
    assert out.suffix == ".png"


def test_dest_dir_created(sample_heic, tmp_path):
    nested = tmp_path / "deep" / "nested"
    out = convert_file(sample_heic, nested, fmt="JPEG")
    assert out.exists()


def test_invalid_file_raises(tmp_path):
    fake = tmp_path / "fake.heic"
    fake.write_text("this is not a HEIC file")
    with pytest.raises(ValueError, match="Cannot open"):
        convert_file(fake, tmp_path)


def test_unsupported_format_raises(sample_heic, tmp_path):
    with pytest.raises(ValueError, match="Unsupported format"):
        convert_file(sample_heic, tmp_path, fmt="WEBP")


def test_convert_folder_returns_all(sample_heic_folder, tmp_path):
    results = convert_folder(sample_heic_folder, tmp_path)
    assert len(results) == 3
    for p in results:
        assert p.exists()
        assert p.suffix == ".jpg"


def test_convert_folder_ignores_non_heic(sample_heic_folder, tmp_path):
    results = convert_folder(sample_heic_folder, tmp_path)
    names = {r.name for r in results}
    assert "notes.txt" not in names


def test_convert_folder_png(sample_heic_folder, tmp_path):
    results = convert_folder(sample_heic_folder, tmp_path, fmt="PNG")
    assert all(p.suffix == ".png" for p in results)
