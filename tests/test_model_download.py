"""Atomic, verified model downloads, including small ephemeral filesystems."""

from __future__ import annotations

import asyncio
import hashlib
from pathlib import Path
from types import SimpleNamespace

import pytest

from audio_engine import model_download


class _Response:
    def __init__(self, payload: bytes) -> None:
        self.payload = payload
        self.read_count = 0
        self.headers = {"Content-Length": str(len(payload))}

    def __enter__(self) -> _Response:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self, size: int) -> bytes:
        self.read_count += 1
        return self.payload if self.read_count == 1 else b""


def _small_variant(payload: bytes) -> model_download.ModelVariant:
    return model_download.ModelVariant(
        filename="test.onnx",
        size_bytes=len(payload),
        sha256=hashlib.sha256(payload).hexdigest(),
        note="test model",
    )


def test_download_model_file_verifies_and_atomically_installs(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    payload = b"small model fixture"
    monkeypatch.setitem(model_download.VARIANTS, "test", _small_variant(payload))
    monkeypatch.setattr(
        model_download.urllib.request,
        "urlopen",
        lambda request, timeout: _Response(payload),
    )
    destination = tmp_path / "models" / "perch.onnx"

    result = model_download.download_model_file(destination, "test")

    assert result == destination
    assert destination.read_bytes() == payload
    assert not destination.with_suffix(".onnx.partial").exists()


def test_download_model_file_rejects_insufficient_ephemeral_space(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(model_download.VARIANTS, "test", _small_variant(b"model"))
    monkeypatch.setattr(
        model_download.shutil,
        "disk_usage",
        lambda path: SimpleNamespace(total=100, used=100, free=0),
    )
    monkeypatch.setattr(
        model_download.urllib.request,
        "urlopen",
        lambda request, timeout: pytest.fail("must reject before downloading"),
    )

    with pytest.raises(model_download.ModelDownloadError, match="Not enough disk space"):
        model_download.download_model_file(tmp_path / "model.onnx", "test")


def test_download_model_file_removes_partial_file_on_bad_checksum(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    payload = b"not the expected model"
    monkeypatch.setitem(
        model_download.VARIANTS,
        "test",
        model_download.ModelVariant(
            filename="test.onnx",
            size_bytes=len(payload),
            sha256="0" * 64,
            note="test model",
        ),
    )
    monkeypatch.setattr(
        model_download.urllib.request,
        "urlopen",
        lambda request, timeout: _Response(payload),
    )
    destination = tmp_path / "model.onnx"

    with pytest.raises(model_download.ModelDownloadError, match="Checksum mismatch"):
        model_download.download_model_file(destination, "test")

    assert not destination.exists()
    assert not destination.with_suffix(".onnx.partial").exists()


def test_app_startup_downloads_missing_model_when_enabled(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from audio_engine import main
    from audio_engine.config import Settings

    model_path = tmp_path / "perch_v2.onnx"
    settings = Settings(
        auto_download_model=True,
        model_path=model_path,
        feedback_enabled=False,
    )
    loaded: list[Path] = []

    def fake_download(destination: Path) -> Path:
        destination.write_bytes(b"model")
        return destination

    async def no_feedback_store(settings: Settings) -> None:
        return None

    monkeypatch.setattr(main, "get_settings", lambda: settings)
    monkeypatch.setattr(main, "_load_taxonomy_into_state", lambda active: None)
    monkeypatch.setattr(main, "_init_feedback_store", no_feedback_store)
    monkeypatch.setattr(main, "download_model_file", fake_download)
    monkeypatch.setattr(main, "load_model", lambda active: loaded.append(active.model_path))

    async def run_lifespan() -> None:
        async with main.lifespan(None):
            pass

    asyncio.run(run_lifespan())

    assert model_path.read_bytes() == b"model"
    assert loaded == [model_path]
