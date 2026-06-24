# MAK Converter

Convert HEIC/HEIF images to JPEG or PNG, and HEVC/MOV videos to MP4, from the command line. EXIF metadata is preserved in image output.

## Prerequisites

- **Python 3.10+**
- No other system-level dependencies — `pillow-heif` ships its own `libheif` binaries, and `static-ffmpeg` downloads a self-contained ffmpeg binary on first run.

## Installation

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

The `mak-convert` command is then available in your activated environment.

On first use, `static-ffmpeg` will download an ffmpeg binary (~70 MB) and cache it in your home directory. Subsequent runs use the cache.

## GUI

A drag-and-drop graphical interface is included. Launch it with either:

```powershell
mak-convert-gui
```

or:

```powershell
mak-convert --gui
```

The window lets you drop files or folders onto the drop zone (or click to browse), choose an output format and video codec, pick a destination folder, and watch per-file progress as conversion runs. Clicking **Convert** while a batch is running cancels after the current file finishes.

Accepted input: `.heic`, `.heif`, `.mov`, `.hevc`. Output goes to `./converted` by default; change it with the Browse button.

## Usage

```
mak-convert SOURCE... [OPTIONS]
```

| Option | Default | Description |
|---|---|---|
| `-o, --output DIR` | same folder as source | Directory to write converted files into |
| `-f, --format jpeg\|png` | `jpeg` | Output format for HEIC images |
| `-c, --codec h264\|h265` | `h264` | Video codec for HEVC/MOV files |

**Convert a single HEIC image (JPEG alongside original):**
```powershell
mak-convert photo.heic
```

**Convert to PNG in a specific folder:**
```powershell
mak-convert photo.heic -o ./out -f png
```

**Convert a HEVC video to MP4 (H.264):**
```powershell
mak-convert clip.mov -o ./out
```

**Convert a HEVC video using H.265 (smaller file, requires a modern player):**
```powershell
mak-convert clip.mov -o ./out -c h265
```

**Batch-convert a folder (images and videos processed together):**
```powershell
mak-convert ./media/ -o ./converted
```

**Multiple files at once:**
```powershell
mak-convert a.heic b.heic clip.mov -o ./out
```

Exit code is `0` on full success, `1` if any file failed. Errors are printed to stderr and processing continues for remaining files.

## Supported formats

| Input | Output |
|---|---|
| `.heic`, `.heif` | `.jpg` (JPEG) or `.png` |
| `.mov`, `.hevc` | `.mp4` (H.264 or H.265) |

## Building a standalone exe

`build.ps1` produces a single `dist\mak_converter.exe` that requires no Python installation.

**Prerequisites:** complete the [Installation](#installation) steps first, then install PyInstaller into the same venv:

```powershell
pip install pyinstaller
```

**Build:**

```powershell
.\build.ps1
```

Output is `dist\mak_converter.exe` (~63 MB). It bundles the GUI, libheif, and ffmpeg — nothing else needs to be installed on the target machine.

> The build must run on Windows x64; the exe targets Windows 10/11 x64.

## Running Tests

Install the dev dependencies and run pytest:

```powershell
pip install -e ".[dev]"
pytest --cov=mak_converter --cov-report=term-missing
```

The test suite generates all fixtures programmatically — no sample files need to be provided.
