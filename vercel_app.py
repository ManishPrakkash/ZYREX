"""Vercel entrypoint with settings for its ephemeral Python functions."""

from __future__ import annotations

import os

import ffmpeg

if ffmpeg.FFMPEG_PATH is None or ffmpeg.FFPROBE_PATH is None:
    raise RuntimeError("The Vercel deployment is missing the packaged FFmpeg binaries.")

os.environ.setdefault("WILDECHO_AUTO_DOWNLOAD_MODEL", "true")
os.environ.setdefault("WILDECHO_MODEL_PATH", "/tmp/audio-engine/perch_v2.onnx")
os.environ.setdefault("WILDECHO_FFMPEG_PATH", str(ffmpeg.FFMPEG_PATH))
os.environ.setdefault("WILDECHO_FFPROBE_PATH", str(ffmpeg.FFPROBE_PATH))
os.environ.setdefault("WILDECHO_MAX_UPLOAD_BYTES", str(4 * 1024 * 1024))
os.environ.setdefault("WILDECHO_ONNX_INTRA_OP_THREADS", "1")
os.environ.setdefault("WILDECHO_ONNX_MEMORY_ARENA", "false")
os.environ.setdefault("WILDECHO_MAX_CONCURRENT_INFERENCES", "1")
os.environ.setdefault("WILDECHO_FEEDBACK_ENABLED", "false")
os.environ.setdefault("WILDECHO_LOG_FORMAT", "json")

from audio_engine.main import app

__all__ = ["app"]
