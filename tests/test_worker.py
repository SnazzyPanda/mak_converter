import threading
from pathlib import Path

import pytest

from mak_converter.worker import ConversionWorker, FileStatus, ProgressEvent

_TIMEOUT = 15.0


def test_progress_events_emitted(sample_heic: Path, tmp_path: Path) -> None:
    events: list[ProgressEvent] = []
    done = threading.Event()

    worker = ConversionWorker(
        files=[sample_heic],
        dest_dir=tmp_path / "out",
        on_progress=events.append,
        on_done=done.set,
    )
    worker.start()
    assert done.wait(timeout=_TIMEOUT), "Worker did not finish in time"

    statuses = [e.status for e in events if e.src == sample_heic]
    assert FileStatus.CONVERTING in statuses
    assert FileStatus.DONE in statuses


def test_mixed_valid_invalid_files(sample_heic: Path, tmp_path: Path) -> None:
    bad_file = tmp_path / "notes.txt"
    bad_file.write_text("not an image")

    events: list[ProgressEvent] = []
    done = threading.Event()

    worker = ConversionWorker(
        files=[sample_heic, bad_file],
        dest_dir=tmp_path / "out",
        on_progress=events.append,
        on_done=done.set,
    )
    worker.start()
    assert done.wait(timeout=_TIMEOUT), "Worker did not finish in time"

    terminal = {e.src: e for e in events if e.status in (FileStatus.DONE, FileStatus.ERROR)}
    assert terminal[sample_heic].status == FileStatus.DONE
    assert terminal[bad_file].status == FileStatus.ERROR


def test_cancellation_stops_processing(sample_heic: Path, tmp_path: Path) -> None:
    done = threading.Event()
    processed: list[Path] = []

    def on_progress(event: ProgressEvent) -> None:
        if event.status == FileStatus.DONE:
            processed.append(event.src)

    # Repeat the same file many times so cancel has something to skip
    files = [sample_heic] * 20

    worker = ConversionWorker(
        files=files,
        dest_dir=tmp_path / "out",
        on_progress=on_progress,
        on_done=done.set,
    )
    worker.start()
    worker.cancel()

    assert done.wait(timeout=_TIMEOUT), "Worker did not finish after cancel"
    assert len(processed) < len(files), "Cancellation had no effect — all files were processed"
