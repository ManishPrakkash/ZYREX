---
title: Audio Engine
emoji: 🐦
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
license: mit
short_description: Species ID from audio clips, powered by Perch 2.0
---

# Audio Engine

Self-hosted species identification service adapted from the open-source
[wildecho-api](https://github.com/arunrajiah/wildecho-api). Send an audio clip
to `POST /v1/identify` and get ranked species candidates. Interactive docs at
`/docs`.

Model: Google's Perch 2.0 (Apache-2.0). Not affiliated with or endorsed by Google.
Rate limited per client IP. Clips are not stored.
