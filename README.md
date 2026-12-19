# Audio Engine

Audio Engine is a self-hosted service that analyzes animal sounds and returns
ranked species suggestions. It uses Google's Perch 2.0 model and can run locally
without sending uploaded recordings to a third-party inference service.

This project is adapted from the open-source
[wildecho-api](https://github.com/arunrajiah/wildecho-api). Its original
copyright and license notices, along with third-party attributions, remain in
[LICENSE](LICENSE) and [NOTICE](NOTICE). The service retains the upstream
`WILDECHO_` environment-variable prefix for compatibility.

## What it can do

- Upload audio from the browser at `http://localhost:8000/ui`.
- Submit audio files or video files that contain an audio track.
- Return ranked species candidates and clip metadata through a REST API.
- Run inference on the machine hosting the service.

Supported audio formats include WAV, MP3, M4A, AAC, MP4/WebM with audio, OGG,
OPUS and FLAC. Video frames are not analyzed. The server uses `ffmpeg` and
`ffprobe` to decode uploads.


## Requirements

- Python 3.11 or newer for a local Python install.
- `ffmpeg` and `ffprobe` available on `PATH`, or configured in `.env`.
- Perch 2.0 ONNX weights, downloaded separately (about 390 MB).
- Docker Desktop for the container setup.

## Run locally on Windows

From the repository folder in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
python scripts\download_model.py
python -m uvicorn audio_engine.main:app --host 127.0.0.1 --port 8000
```

If you already have a `.env`, keep it and update only the settings you need.
Set `WILDECHO_FFMPEG_PATH` and `WILDECHO_FFPROBE_PATH` to the executable paths
if the tools are not on `PATH`. Restart the server after changing `.env`.

## Run with Docker

Docker includes the audio decoder. Download the model on the host, then build
and start the service:

```powershell
python scripts\download_model.py
docker compose up --build
```

The model is mounted into the container and is not included in the Docker image.

## Deploy to Render

The repository includes a free-tier Render Blueprint in [`render.yaml`](render.yaml).
Push the repository to a Git provider, then in the Render dashboard choose
**New** > **Blueprint** and select the repository. This free preview does not
download the model or require a persistent disk, allowing the UI and health
endpoints to run without model inference.

Render Free has 512 MB RAM, while this app is expected to need about 1.2 GB to
load and run Perch 2.0. `/v1/health` therefore reports `model_loaded: false`,
and `/v1/identify` returns 503. Feedback is disabled, and Render's ephemeral
filesystem does not preserve local data across restarts. Free services can spin
down when idle, so the first request after inactivity may take longer. For
identification, use a host with enough memory and persistent storage.

## Deploy to Vercel Hobby (experimental)

Vercel's Python runtime supports FastAPI. The repository includes an entrypoint
and configuration for Vercel Hobby. Push this branch to GitHub, then in Vercel
choose **Add New** > **Project**, import the repository, and deploy on the Hobby
plan. The Vercel build installs the optional `vercel` dependency set, which
provides FFmpeg and ffprobe binaries. The project is installed as a wheel so its
taxonomy and UI assets are packaged with the app. Their GPLv3 notice is in
[NOTICE](NOTICE).

On a new function instance, the app downloads and verifies the roughly 390 MB
model into temporary storage. The weights are not persisted between instances,
so cold starts can be slow. Hobby functions have 2 GB RAM, while this app is
expected to need about 1.2 GB for inference; successful model loading is not
guaranteed. Check `/v1/health` and proceed only when `model_loaded` is `true`.

Vercel Hobby limits request bodies to 4.5 MB; this deployment caps each uploaded
file at 4 MiB to leave room for multipart overhead. Larger audio and video
uploads will be rejected. Feedback storage is disabled because function
filesystem writes are temporary. See Vercel's
[function limits](https://vercel.com/docs/functions/limitations) and
[Hobby plan](https://vercel.com/docs/plans/hobby) for current quotas and limits.

The endpoint is public and does not provide authentication. Rate limiting is
enabled, but review [SECURITY.md](SECURITY.md) before sharing the service
publicly.

## Try it

Open the upload page at [http://localhost:8000/ui](http://localhost:8000/ui),
then choose an audio file or a video that contains audio. The API's interactive
documentation is at [http://localhost:8000/docs](http://localhost:8000/docs).

To test the API directly with the bundled sample:

```powershell
curl.exe -sS -X POST http://localhost:8000/v1/identify `
  -F "file=@tests/fixtures/european_nightjar_xc1008591.mp3"
```

Useful endpoints:

| Method | Path | Purpose |
| --- | --- | --- |
| `POST` | `/v1/identify` | Identify species in an uploaded recording |
| `GET` | `/v1/health` | Check whether the model and taxonomy are ready |
| `GET` | `/v1/about` | View model provenance, coverage and limitations |
| `GET` | `/docs` | Interactive API documentation |

## Configuration and privacy

Copy `.env.example` to `.env` to configure the service. `.env` is local
configuration and must not be committed. The example enables rate limiting;
keep it enabled for public deployments. Feedback is stored locally and is only
recorded when a client submits it. Uploaded identification clips are processed
for inference and are not retained by the identify endpoint.

Before publishing, check that `.env`, downloaded model weights, and local
feedback storage remain excluded from Git. The repository's `.gitignore`
contains rules for these files.

## Accuracy limitations

Perch 2.0 is strongest on birds. Insects, frogs and mammals have less complete
coverage, and there is no bat coverage. Confidence is a ranking score, not a
probability that a prediction is correct. Treat predictions as suggestions and
verify important identifications with a reliable reference or expert. Do not
rely on this service alone for conservation, regulatory, legal or safety
decisions.

## Development

Install the development dependencies and run the checks from the repository
root:

```powershell
python -m pip install -e ".[dev]"
python -m ruff check .
python -m ruff format --check .
python -m mypy src scripts
python -m pytest
```

Tests requiring the real model are marked `model` and excluded by default. Run
them after downloading the weights with:

```powershell
python -m pytest -m model
```

## Attribution and licenses

This codebase is a modified fork of
[wildecho-api](https://github.com/arunrajiah/wildecho-api). The original
MIT license and copyright notice are retained. The Perch 2.0 model is licensed
separately under Apache-2.0 and is not included in this repository. The taxonomy
also contains derived data with separate licenses. See [NOTICE](NOTICE) for
full attribution and terms before redistributing this project or its assets.
