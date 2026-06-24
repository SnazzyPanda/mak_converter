from pathlib import Path

from click.testing import CliRunner

from mak_converter.cli import main


def test_cli_success(sample_heic, tmp_path):
    runner = CliRunner()
    result = runner.invoke(main, [str(sample_heic), "-o", str(tmp_path)])
    assert result.exit_code == 0
    assert any(tmp_path.glob("*.jpg"))


def test_cli_format_png(sample_heic, tmp_path):
    runner = CliRunner()
    result = runner.invoke(main, [str(sample_heic), "-o", str(tmp_path), "-f", "PNG"])
    assert result.exit_code == 0
    assert any(tmp_path.glob("*.png"))


def test_cli_missing_file(tmp_path):
    runner = CliRunner()
    result = runner.invoke(main, [str(tmp_path / "ghost.heic")])
    assert result.exit_code != 0


def test_cli_folder(sample_heic_folder, tmp_path):
    runner = CliRunner()
    result = runner.invoke(main, [str(sample_heic_folder), "-o", str(tmp_path)])
    assert result.exit_code == 0
    assert len(list(tmp_path.glob("*.jpg"))) == 3


def test_cli_invalid_file(tmp_path):
    fake = tmp_path / "bad.heic"
    fake.write_text("garbage")
    runner = CliRunner()
    result = runner.invoke(main, [str(fake), "-o", str(tmp_path)])
    assert result.exit_code != 0


def test_cli_output_alongside_source(sample_heic, tmp_path):
    import shutil
    local_copy = tmp_path / sample_heic.name
    shutil.copy(sample_heic, local_copy)
    runner = CliRunner()
    result = runner.invoke(main, [str(local_copy)])
    assert result.exit_code == 0
    assert (tmp_path / (local_copy.stem + ".jpg")).exists()


def test_cli_video_h264(sample_mov, tmp_path):
    runner = CliRunner()
    result = runner.invoke(main, [str(sample_mov), "-o", str(tmp_path)])
    assert result.exit_code == 0
    assert any(tmp_path.glob("*.mp4"))


def test_cli_video_h265(sample_mov, tmp_path):
    runner = CliRunner()
    result = runner.invoke(main, [str(sample_mov), "-o", str(tmp_path), "-c", "h265"])
    assert result.exit_code == 0
    assert any(tmp_path.glob("*.mp4"))


def test_cli_unsupported_extension(tmp_path):
    f = tmp_path / "file.avi"
    f.write_text("data")
    runner = CliRunner()
    result = runner.invoke(main, [str(f)])
    assert result.exit_code != 0


def test_cli_mixed_folder(sample_heic_folder, sample_mov_folder, tmp_path):
    import shutil
    # copy a .mov into the heic folder to create a mixed folder
    mixed = tmp_path / "mixed"
    shutil.copytree(sample_heic_folder, mixed)
    for mov in sample_mov_folder.glob("*.mov"):
        shutil.copy(mov, mixed)
    out = tmp_path / "out"
    runner = CliRunner()
    result = runner.invoke(main, [str(mixed), "-o", str(out)])
    assert result.exit_code == 0
    assert len(list(out.glob("*.jpg"))) == 3
    assert len(list(out.glob("*.mp4"))) == 2
