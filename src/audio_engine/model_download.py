"""Download and verify the Perch 2.0 ONNX weights."""

from __future__ import annotations

import hashlib
import shutil
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

BASE_URL = "https://huggingface.co/justinchuby/Perch-onnx/resolve/main"
USER_AGENT = "wildecho-api/0.1.0 model-downloader (+https://github.com/arunrajiah/wildecho-api)"
DISK_MARGIN_BYTES = 16 * 1024 * 1024


@dataclass(frozen=True)
class ModelVariant:
    filename: str
    size_bytes: int
    sha256: str
    note: str


VARIANTS: dict[str, ModelVariant] = {
    "default": ModelVariant(
        filename="perch_v2.onnx",
        size_bytes=409_148_616,
        sha256="bf0c8467a924cb074663970ca4a0ab1e143602121930209657d0dff5d5cefa1f",
        note="Standard export. Verified to load under onnxruntime CPU.",
    ),
    "no_dft": ModelVariant(
        filename="perch_v2_no_dft.onnx",
        size_bytes=413_350_933,
        sha256="",
        note="DFT rewritten as matmul, for runtimes without a DFT kernel.",
    ),
}


class ModelDownloadError(RuntimeError):
    """The model weights could not be downloaded or verified."""


def _sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _verify(path: Path, variant: ModelVariant, skip_checksum: bool) -> None:
    actual_size = path.stat().st_size
    if actual_size != variant.size_bytes:
        print(
            f"warning: {path.name} is {actual_size} bytes, expected "
            f"{variant.size_bytes}. Upstream may have republished the file.",
            file=sys.stderr,
        )

    if skip_checksum or not variant.sha256:
        return

    actual = _sha256_of(path)
    if actual != variant.sha256:
        raise ModelDownloadError(
            f"Checksum mismatch for {path.name}: expected {variant.sha256}, got {actual}."
        )


def download_model_file(
    destination: Path,
    variant_name: str = "default",
    *,
    force: bool = False,
    skip_checksum: bool = False,
) -> Path:
    """Download one model atomically, leaving no partial file on failure."""
    try:
        variant = VARIANTS[variant_name]
    except KeyError as exc:
        raise ModelDownloadError(f"Unknown model variant: {variant_name!r}.") from exc

    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ModelDownloadError(
            f"Could not create model directory {destination.parent}: {exc}"
        ) from exc
    if destination.is_file() and not force:
        _verify(destination, variant, skip_checksum)
        return destination

    temporary = destination.with_suffix(destination.suffix + ".partial")
    required = variant.size_bytes + DISK_MARGIN_BYTES
    if force and destination.exists():
        required += destination.stat().st_size
    try:
        available = shutil.disk_usage(destination.parent).free
    except OSError as exc:
        raise ModelDownloadError(
            f"Could not check free space for {destination.parent}: {exc}"
        ) from exc
    if available < required:
        raise ModelDownloadError(
            f"Not enough disk space: {available} bytes free, at least {required} needed."
        )

    url = f"{BASE_URL}/{variant.filename}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            content_length = response.headers.get("Content-Length")
            try:
                total = int(content_length) if content_length else variant.size_bytes
            except ValueError:
                total = variant.size_bytes
            written = 0
            with temporary.open("wb") as handle:
                while chunk := response.read(1 << 20):
                    handle.write(chunk)
                    written += len(chunk)
                    if total:
                        print(
                            f"\r  {written * 100 / total:5.1f}%",
                            end="",
                            file=sys.stderr,
                            flush=True,
                        )
            print(file=sys.stderr)
        _verify(temporary, variant, skip_checksum)
        temporary.replace(destination)
    except urllib.error.HTTPError as exc:
        temporary.unlink(missing_ok=True)
        raise ModelDownloadError(f"Model download failed with HTTP {exc.code}: {url}") from exc
    except (urllib.error.URLError, TimeoutError, OSError, ModelDownloadError) as exc:
        temporary.unlink(missing_ok=True)
        if isinstance(exc, ModelDownloadError):
            raise
        raise ModelDownloadError(f"Model download failed: {exc}") from exc

    return destination
