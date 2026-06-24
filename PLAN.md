# HEIC Converter — Build Plan

A Python tool to convert HEIC files to JPEG or PNG, built in three phases: CLI → GUI → packaged `.exe`.

---

## Phase 1: CLI Tool

### Goals
- Accept one or more HEIC files (or a folder) as input
- Output JPEG or PNG
- Preserve EXIF metadata
- Print progress to the terminal

### Dependencies
- `pillow` — image processing
- `pillow-heif` — HEIC decoding via libheif
- `click` — CLI argument parsing

### Project Structure
```
mak_converter/
├── src/
│   └── mak_converter/
│       ├── __init__.py
│       ├── converter.py      # core conversion logic
│       └── cli.py            # click CLI entrypoint
├── tests/
│   ├── conftest.py
│   ├── test_converter.py
│   └── fixtures/             # small sample .heic files
├── pyproject.toml
└── PLAN.md
```

### Core API (`converter.py`)
```python
def convert_file(src: Path, dest_dir: Path, fmt: str = "JPEG") -> Path: ...
def convert_folder(src_dir: Path, dest_dir: Path, fmt: str = "JPEG") -> list[Path]: ...
```

### CLI Usage
```
heic-convert image.heic                    # JPEG alongside original
heic-convert image.heic -o ./out -f png   # PNG into ./out
heic-convert ./photos/ -o ./out           # batch folder
```

### Tests (Phase 1)
- `test_converter.py`
  - Single file conversion produces valid JPEG/PNG
  - EXIF orientation is preserved
  - Invalid file raises a clear error
  - Output filename matches input stem with new extension
- `test_cli.py`
  - CLI exits 0 on success
  - CLI exits non-zero on missing file
  - `--format` flag is respected

### Milestone
`pytest` passes, `heic-convert` works from the terminal.

---

## Phase 2: GUI (Drag & Drop)

### Goals
- Drag and drop files or folders onto the window
- Select output format (JPEG / PNG) and destination folder
- Show per-file progress and a success/error status list
- Launch from the CLI with `heic-convert --gui` or just `heic-convert-gui`

### Additional Dependencies
- `tkinterdnd2` — drag-and-drop support for tkinter (drop-in, no Qt needed)

### UI Layout
```
┌─────────────────────────────────────────┐
│  HEIC Converter                         │
│                                         │
│  ┌─────────────────────────────────┐    │
│  │  Drop files or folders here     │    │
│  │         (or click to browse)    │    │
│  └─────────────────────────────────┘    │
│                                         │
│  Format: ( ) JPEG  ( ) PNG             │
│  Output: [./converted      ] [Browse]  │
│                                         │
│  [        Convert        ]              │
│                                         │
│  ┌─────────────────────────────────┐    │
│  │ photo1.heic  ✓                  │    │
│  │ photo2.heic  ✓                  │    │
│  │ bad_file.heic  ✗ unsupported    │    │
│  └─────────────────────────────────┘    │
└─────────────────────────────────────────┘
```

### New Files
```
src/mak_converter/
├── gui.py          # tkinter window + drag-drop wiring
└── worker.py       # threaded conversion to keep UI responsive
```

### Tests (Phase 2)
- `test_worker.py`
  - Worker emits progress events for each file
  - Worker handles mixed valid/invalid files without crashing
  - Cancellation stops processing mid-batch
- GUI smoke test (optional, using `pytest-tk` or just manual QA checklist)

### Milestone
Double-clicking the script opens a working window; drag-and-drop converts files.

---

## Phase 3: Packaged `.exe`

### Goals
- Single `.exe` — no Python installation required
- Works on Windows 10/11 (x64)
- Reasonable file size (target < 30 MB)

### Additional Dependencies (dev only)
- `pyinstaller` — bundling

### PyInstaller Config (`mak_converter.spec`)
Key settings:
- `onefile = True` — single executable
- Bundle `libheif` DLLs (pillow-heif ships them; PyInstaller should detect them automatically)
- Set an application icon (`.ico` file)
- Hide the console window when launching the GUI entry point (`console = False`)

### Build Script (`build.ps1`)
```powershell
pyinstaller mak_converter.spec --clean
# output: dist/mak_converter.exe
```

### Tests (Phase 3)
- Smoke test: run `dist/mak_converter.exe --help` and assert exit 0
- Conversion test: run exe against a fixture `.heic` file, assert output exists
- (These run in CI after the build step)

### Milestone
`dist/mak_converter.exe` converts files on a clean Windows machine with no Python.

---

## Phase 4: HEVC Video Conversion

### Goals
- Accept `.hevc` / `.mov` (HEVC-encoded) files as input
- Output `.mp4` (H.264 or H.265, user's choice)
- Integrate into the existing GUI alongside image conversion
- Bundle `ffmpeg` into the `.exe` so no external install is needed

### Background
HEVC (H.265) video files recorded on Apple devices are typically `.mov` containers with HEVC encoding. `ffmpeg` is the standard cross-platform tool for this conversion; `ffmpeg-python` provides a clean Python wrapper.

### Dependencies
- `ffmpeg-python` — Python bindings for ffmpeg
- `ffmpeg` binary — bundled via `static-ffmpeg` (downloads a static Windows build at install time; PyInstaller can then include the binary)

### New Files
```
src/mak_converter/
└── video_converter.py    # HEVC → MP4 conversion logic
tests/
├── test_video_converter.py
└── fixtures/
    └── sample.mov        # small HEVC clip for tests
```

### Core API (`video_converter.py`)
```python
def convert_video(src: Path, dest_dir: Path, codec: str = "h264") -> Path: ...
def convert_video_folder(src_dir: Path, dest_dir: Path, codec: str = "h264") -> list[Path]: ...
```

`codec` options:
- `"h264"` — wider compatibility (default)
- `"h265"` — smaller files, requires modern players

### CLI Changes
```
heic-convert video.mov                        # H.264 MP4 alongside original
heic-convert video.mov -o ./out -c h265      # H.265 MP4 into ./out
heic-convert ./videos/ -o ./out              # batch folder
```
The tool auto-detects image vs. video by extension; mixed folders are handled in one pass.

### GUI Changes
- Drop zone accepts `.hevc` and `.mov` in addition to `.heic`
- Add a **Video codec** selector: `( ) H.264  ( ) H.265`
- Status list shows a video icon for video files vs. image icon for images
- Progress reporting via ffmpeg's `-progress` pipe (shows % complete per file)

### PyInstaller Changes (`mak_converter.spec`)
- Add `ffmpeg.exe` (from `static-ffmpeg`) to `binaries` list so it is included in the bundle
- `video_converter.py` locates `ffmpeg` via `sys._MEIPASS` when running as an exe

### Tests (Phase 4)
- `test_video_converter.py`
  - Single `.mov` produces a valid `.mp4`
  - H.264 and H.265 codec paths both succeed
  - Output duration matches source (within 1 second)
  - Invalid file raises a clear error
  - Folder conversion handles mixed image/video inputs
- Smoke test: run the exe against the fixture `.mov`, assert output exists

### Milestone
The GUI and CLI both accept HEVC video files and output `.mp4`; the `.exe` bundles `ffmpeg` and works on a clean Windows machine.

### Known Issues / Limitations
- **Unsupported input codecs:** MOV files from some cameras or editing apps may use DNxHD, ProRes, or other codecs. `static-ffmpeg` bundles a full-featured ffmpeg that can decode these, but it should be tested explicitly against real-world files before shipping.
- **HEVC on Windows without static-ffmpeg:** If a user attempts to play the *source* MOV outside this tool, Windows Media Player requires the Microsoft HEVC codec (paid, from the Microsoft Store). This does not affect our converter since ffmpeg handles decoding independently, but it may cause confusion in bug reports. Document this clearly in user-facing error messages and the README.
- **Mitigation:** When ffmpeg fails to decode an input file, surface the specific codec name from ffmpeg's stderr in the error message so users know exactly what is missing rather than seeing a generic failure.

---

## Test Infrastructure

- **Framework:** `pytest`
- **Coverage:** `pytest-cov` (target ≥ 90% on `converter.py` and `worker.py`)
- **Fixtures:** a minimal valid `.heic` file and a small `.mov` (HEVC) clip checked into `tests/fixtures/`
- **CI (optional):** GitHub Actions — `windows-latest` runner, run all three phase tests

---

## Dependency Summary

| Package        | Purpose                  | Phase |
|----------------|--------------------------|-------|
| `pillow`       | Image I/O                | 1+    |
| `pillow-heif`  | HEIC decoding            | 1+    |
| `click`        | CLI parsing              | 1+    |
| `tkinterdnd2`  | Drag-and-drop for tkinter| 2+    |
| `pyinstaller`  | `.exe` packaging         | 3+    |
| `ffmpeg-python`| ffmpeg Python bindings   | 4     |
| `static-ffmpeg`| Bundleable ffmpeg binary | 4     |
| `pytest`       | Test runner              | 1+    |
| `pytest-cov`   | Coverage reporting       | 1+    |

---

## Order of Work

1. [x] Set up `pyproject.toml`, virtualenv, install Phase 1 deps
2. [x] Write `converter.py` + Phase 1 tests (TDD)
3. [x] Write `cli.py`, verify end-to-end from terminal
4. [ ] Write `gui.py` + `worker.py`, wire drag-and-drop
5. [ ] Write Phase 2 worker tests
6. [ ] Create `mak_converter.spec`, write `build.ps1`
7. [ ] Smoke-test the `.exe` on a clean environment
8. [ ] Final `pytest --cov` pass, hit coverage target
9. [x] Write `video_converter.py` + Phase 4 tests (TDD)
10. [x] Extend CLI to accept `.hevc` / `.mov` inputs via `-c/--codec` flag
11. [ ] Update PyInstaller spec to bundle `ffmpeg.exe`
12. [ ] Smoke-test video conversion in the `.exe` on a clean environment
