#!/usr/bin/env python3
"""Download the Perch 2.0 ONNX weights into ``models/``.

Usage:
    python scripts/download_model.py
    python scripts/download_model.py --force
    python scripts/download_model.py --variant no_dft
    python scripts/download_model.py --skip-checksum
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from audio_engine.model_download import (  # noqa: E402
    VARIANTS,
    ModelDownloadError,
    download_model_file,
)

MODELS_DIR = REPO_ROOT / "models"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--variant",
        choices=sorted(VARIANTS),
        default="default",
        help="Which ONNX export to fetch (default: %(default)s).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=MODELS_DIR,
        help=f"Where to put the weights (default: {MODELS_DIR}).",
    )
    parser.add_argument("--force", action="store_true", help="Re-download even if present.")
    parser.add_argument(
        "--skip-checksum",
        action="store_true",
        help="Do not verify the sha256. Use only if upstream has legitimately republished.",
    )
    args = parser.parse_args()

    variant = VARIANTS[args.variant]
    destination = args.output_dir / variant.filename
    existed = destination.is_file() and not args.force

    print(f"Perch 2.0 ONNX weights ({args.variant}): {variant.note}", file=sys.stderr)
    print(
        "License: Apache-2.0, copyright Google LLC. Not covered by this repo's MIT license.",
        file=sys.stderr,
    )

    try:
        download_model_file(
            destination,
            args.variant,
            force=args.force,
            skip_checksum=args.skip_checksum,
        )
    except ModelDownloadError as exc:
        parser.exit(1, f"error: {exc}\n")

    if existed:
        print(f"\n{destination} already exists and passed verification.", file=sys.stderr)
    else:
        print(
            f"\nDone. Weights at {destination}\nThis path is gitignored; do not commit it.",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
