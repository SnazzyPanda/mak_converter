from pathlib import Path

from PIL import Image, UnidentifiedImageError
from pillow_heif import register_heif_opener

register_heif_opener()

_EXTENSIONS = {".heic", ".heif"}
_FORMAT_EXT = {"JPEG": ".jpg", "PNG": ".png"}


def convert_file(src: Path, dest_dir: Path, fmt: str = "JPEG") -> Path:
    fmt = fmt.upper()
    if fmt not in _FORMAT_EXT:
        raise ValueError(f"Unsupported format '{fmt}'. Choose JPEG or PNG.")

    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / (src.stem + _FORMAT_EXT[fmt])

    try:
        img = Image.open(src)
    except (UnidentifiedImageError, Exception) as exc:
        raise ValueError(f"Cannot open '{src}': {exc}") from exc

    save_kwargs: dict = {"format": fmt}
    exif = img.info.get("exif")
    if exif:
        save_kwargs["exif"] = exif

    if fmt == "JPEG" and img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    img.save(dest, **save_kwargs)
    return dest


def convert_folder(src_dir: Path, dest_dir: Path, fmt: str = "JPEG") -> list[Path]:
    heic_files = [
        p for p in src_dir.iterdir()
        if p.is_file() and p.suffix.lower() in _EXTENSIONS
    ]
    results = []
    for f in sorted(heic_files):
        results.append(convert_file(f, dest_dir, fmt))
    return results
