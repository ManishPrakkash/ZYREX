#!/usr/bin/env python3
"""Ensure the optional FFmpeg package has deployable binaries before Vercel bundles it."""

from __future__ import annotations

import subprocess

import ffmpeg  # type: ignore[import-untyped]


def main() -> None:
    if ffmpeg.FFMPEG_PATH is None or ffmpeg.FFPROBE_PATH is None:
        ffmpeg.init()
    if ffmpeg.FFMPEG_PATH is None or ffmpeg.FFPROBE_PATH is None:
        raise SystemExit("Could not prepare FFmpeg binaries for the Vercel function.")
    for binary in (ffmpeg.FFMPEG_PATH, ffmpeg.FFPROBE_PATH):
        subprocess.run(
            [str(binary), "-version"],
            check=True,
            capture_output=True,
            timeout=15,
        )
    print(f"Vercel FFmpeg ready: {ffmpeg.FFMPEG_PATH}")
    print(f"Vercel ffprobe ready: {ffmpeg.FFPROBE_PATH}")


if __name__ == "__main__":
    main()
