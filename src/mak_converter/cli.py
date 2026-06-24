import sys
from pathlib import Path

import click

from mak_converter.converter import convert_file
from mak_converter.video_converter import convert_video, _VIDEO_EXTENSIONS

_IMAGE_EXTENSIONS = {".heic", ".heif"}


@click.command()
@click.argument("sources", nargs=-1, required=False, metavar="SOURCE...")
@click.option("--gui", is_flag=True, help="Open the graphical user interface.")
@click.option("-o", "--output", default=None, help="Destination directory (default: same as source).")
@click.option(
    "-f", "--format", "fmt",
    default="JPEG",
    type=click.Choice(["JPEG", "PNG"], case_sensitive=False),
    show_default=True,
    help="Output format for HEIC images.",
)
@click.option(
    "-c", "--codec",
    default="h264",
    type=click.Choice(["h264", "h265"], case_sensitive=False),
    show_default=True,
    help="Video codec for HEVC/MOV files.",
)
def main(sources: tuple[str, ...], output: str | None, fmt: str, codec: str, gui: bool) -> None:
    """Convert HEIC images and HEVC videos.

    SOURCE can be a .heic/.heif image, a .mov/.hevc video, or a directory.
    Mixed directories are processed in one pass.
    """
    if gui:
        from mak_converter.gui import run_gui
        run_gui()
        return

    if not sources:
        raise click.UsageError("Missing argument 'SOURCE...'.")

    errors = 0

    for source_str in sources:
        src = Path(source_str)

        if src.is_dir():
            dest_dir = Path(output) if output else src
            for f in sorted(src.iterdir()):
                if not f.is_file():
                    continue
                ext = f.suffix.lower()
                if ext in _IMAGE_EXTENSIONS:
                    errors += _convert_image(f, dest_dir, fmt)
                elif ext in _VIDEO_EXTENSIONS:
                    errors += _convert_video(f, dest_dir, codec)

        elif src.is_file():
            dest_dir = Path(output) if output else src.parent
            ext = src.suffix.lower()
            if ext in _IMAGE_EXTENSIONS:
                errors += _convert_image(src, dest_dir, fmt)
            elif ext in _VIDEO_EXTENSIONS:
                errors += _convert_video(src, dest_dir, codec)
            else:
                click.echo(
                    f"  error '{src.name}': unsupported type"
                    " (expected .heic, .heif, .mov, or .hevc)",
                    err=True,
                )
                errors += 1

        else:
            click.echo(f"  error: '{source_str}' not found", err=True)
            errors += 1

    if errors:
        sys.exit(1)


def _convert_image(src: Path, dest_dir: Path, fmt: str) -> int:
    try:
        out = convert_file(src, dest_dir, fmt)
        click.echo(f"  {src.name} -> {out.name}")
        return 0
    except Exception as exc:
        click.echo(f"  error {src.name}: {exc}", err=True)
        return 1


def _convert_video(src: Path, dest_dir: Path, codec: str) -> int:
    try:
        out = convert_video(src, dest_dir, codec)
        click.echo(f"  {src.name} -> {out.name}")
        return 0
    except Exception as exc:
        click.echo(f"  error {src.name}: {exc}", err=True)
        return 1
