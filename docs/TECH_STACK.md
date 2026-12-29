# Technology layer (exact)

Binaries are NOT committed (too large, platform-specific). `setup/env-setup.sh`
installs everything below on a fresh Ubuntu VM.

## System
- Ubuntu 24.04, Python 3.12, venv at `~/.venv`
- FFmpeg 9.1 (apt) — all video/audio rendering. Filters used:
  - video: `zoompan`, `overlay` (shake/pan via x/y expressions), `drawtext`
    (headline/captions/watermark, `expansion=none`, textfile), `gblur`+`eq`
    (blurred-fill background), `scale/crop`, `fade`, `gradients` (procedural bg)
  - audio: `rubberband` (tempo/pitch), `equalizer`, `acompressor`, `aexciter`,
    `alimiter`, `loudnorm` (I=-14 TP=-1.5), `amix`, `adelay`, `atrim/afade`

## Python packages (pinned from working VM)
- kokoro-onnx 0.7.0 + onnxruntime 1.32.0 — TTS, voice am_puck
- faster-whisper 1.2.1 — word-level caption timing (tiny.en)
- soundfile 0.14.0, numpy 2.5.5, scipy 1.18.1, pillow 13.0.0

## Models (downloaded by setup, ~116 MB, Apache-2.0)
- `~/.models/kokoro/kokoro-v1.0.int8.onnx` (89 MB)
- `~/.models/kokoro/voices-v1.0.bin` (27 MB)

## Voice chain "B wired mild"
Kokoro am_puck speed 1.22 -> rubberband tempo 1.12 pitch 1.10 ->
highpass 110Hz -> EQ +4dB@3.8kHz +3dB@8kHz -> compressor -18dB 4:1
attack 3 release 60 makeup 4 -> exciter amount 2 drive 4 -> limiter 0.85.
Result ~280 wpm. edge-tts is NOT used (endpoint blocked by some proxies).

## Render recipe per reel
1080x1920 30fps H.264 CRF16 + AAC, audio-driven beat timing,
blurred-fill bg + 1080x1080 fg, headline top, captions bottom,
@peak land watermark, Mixkit SFX per beat, BGM 100% / voice -15%,
loudnorm -14 LUFS, QA contact sheet (6 frames).

## Optional layer (in mt0824-n/YT_V1- repo)
Remotion 4 + React for long-form/sticker-card variants, rembg u2netp
background removal, Depth-Anything-V2-Small parallax. Not required for Shorts.

## Full system layer (from YT_V1- setup, now in setup/env-setup.sh)
- apt: ffmpeg, espeak-ng (Kokoro phonemizer), fonts-montserrat,
  fonts-bebas-neue, curl, jq
- venv $HOME/.venv: edge-tts, faster-whisper, rembg[cpu], kokoro-onnx,
  soundfile, pillow, numpy, scipy, requests, pydantic,
  google-api-python-client, google-auth-oauthlib (YouTube upload API)
- Commercial-safe CPU models: u2netp (MIT, NEVER bria-rmbg CC BY-NC),
  Depth-Anything-V2-Small INT8 (Apache-2.0, NEVER Base/Large CC BY-NC),
  Kokoro-82M INT8 (Apache-2.0)
