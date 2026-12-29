# muse_creation — Shorts/Reels factory for @peak land

Everything needed to create new 9:16 Shorts on a fresh VM: pipeline code,
meme asset library, BGM library, SFX, fonts, episode specs and docs.

## Quick start (new VM)
```bash
bash setup/env-setup.sh
~/.venv/bin/python pipeline/build_series.py 1
```
Outputs land in `pipeline/output/<slug>/`.

## Structure
- `pipeline/` — build_series.py (parameterised builder) + specs.json (10-reel series) + upload queue
- `assets/memes/` — 55 open-source reaction images (Wikimedia Commons) + REGISTRY.md/credits.json
- `assets/bgm/` — 19 Kevin MacLeod tracks (CC BY 4.0) + CREDITS.md
- `assets/sfx/` — 22 Mixkit SFX (Free License)
- `assets/fonts/` — Montserrat Black, Bebas Neue (OFL)
- `episodes/` — earlier episode build scripts, specs and supplied assets
- `docs/` — creation pipeline, technology structure
- `setup/` — environment setup script

## House rules
- B wired voice: Kokoro am_puck speed 1.22, rubberband tempo 1.12 pitch 1.10, presence EQ, 4:1 compression.
- 1080x1920 30fps, audio-driven timing, word-synced captions, headline, @peak land watermark, loudnorm -14 LUFS, QA sheet per reel.
- BGM mix: BGM 100%, voice -15%. Trivia = playful, motivation = epic, calm = soft.
- Post US audience: 8:00 am HKT = 7 pm ET previous evening.
- Paste BGM + image credits into every description. Differentiate each reel; avoid template clones.

## yt_v1/ — original YT_V1- factory (merged 2026-12-29)
Remotion template (long-form + reel compositions), pipeline modules
(audio, captions, depth parallax, watermark, QA), configs, examples,
agent skill and house rules. Node 24 + `npm ci` in yt_v1/remotion_template.
