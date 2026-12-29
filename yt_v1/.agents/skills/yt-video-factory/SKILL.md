---
name: yt-video-factory
description: Builds, verifies, and exports $0-budget CPU-only @peak land YouTube long-form videos (16:9), spoiler-free teaser Reels (9:16, 45s), and YouTube Shorts (<58s) using Remotion 4, FFmpeg, Kokoro-82M INT8 ONNX, Depth-Anything-V2-Small INT8, rembg u2netp, and Mixkit Free SFX.
---

# YT Video Factory (`@peak land`)

Use this skill when building, updating, or QA-ing a long-form YouTube video (`16:9`), teaser Reel (`9:16`), or YouTube Short (`<58s`) inside the `YT_V1-` repository.

## Mandatory Prerequisites
1. Confirm `$HOME/.venv/bin/python` and `remotion_template/node_modules` exist. If not, run `bash setup/env-setup.sh`.
2. Read `AGENTS.md` for all non-negotiable bug guardrails and license pins.
3. Verify commercial-safe models only:
   - `rembg`: `u2netp` (MIT — never `bria-rmbg`)
   - Depth: `Depth-Anything-V2-Small` INT8 ONNX (Apache-2.0 — never Base/Large)
   - TTS: `Kokoro-82M` INT8 ONNX (Apache-2.0) or `edge-tts` (rate/integer pitch only; no inline SSML `<prosody>`)
   - SFX: 22 Mixkit Free License cues from `configs/sfx_manifest.json` (`48 kHz` stereo WAV)

## Standard Production Flow

### Step 1 — Plan & Script (`configs/episode_template.json`)
- **Long 16:9:** `1920×1080`, `30 fps`, fast **`14–18s`** word-synced cold open, ranked segments (~8–11 min), warm wish/CTA outro (or end-screen slots when channel has playlists).
- **Reel / Short 9:16:** `1080×1920`, `30 fps`, **`45s` target / `<58s` hard cap**, safe zone `x=[65..888]`, `y=[288..1248]`. Hide `#1` completely in teaser Reels.

### Step 2 — Stage & Clean Visual Assets
- Store working assets under `assets/` and `remotion_template/public/media/` (both gitignored).
- Run `ffmpeg -vf cropdetect` on uploaded clips to strip letterboxing/pillarboxing.
- Mute Fair Use reference video clips under narration; keep clips 3–6s and display source attribution cleanly on screen.
- Generate 2.5D parallax plates with `pipeline/depth_parallax.py` (`sigma=18.0`, `strength=0.012–0.014`, `overscan=1.05`, no `mode="I;16"`).
- Record CC BY-SA author/license/URL entries in `credits.json`.

### Step 3 — Synthesize Multi-Voice Audio & Mix (`48 kHz` Stereo)
- Cast distinct Kokoro voices (`am_michael` host, `bm_george` dry official, `af_bella` AI/alt, **`bm_lewis`** `90.6 Hz` deep broadcast baritone for emotional season-finale callbacks).
- Layer 4-tier Mixkit foley (whooshes, micro pops, back-timed risers, bass hits) with 4-frame punchline hard mutes.
- Pad cold-open/spliced WAVs to exact multiples of `1,600` samples (`48000 / 30`).
- Force-align word timings by loading WAV with `soundfile` → `16 kHz` mono `float32` numpy array → `faster-whisper` + `difflib.SequenceMatcher` against verbatim script.
- Master with `loudnorm` + `alimiter=limit=0.80:level=disabled:attack=3:release=40` targeting `-14.0 LUFS` and `TP <= -1.4 dBFS`.

### Step 4 — Build & Render Remotion Composition
- Ensure every full-bleed background `<Img>`/`<OffthreadVideo>` sibling to `<DotGridBackdrop>` has `position: "absolute", inset: 0`.
- Bound every `<Loop>` inside a `position: relative; overflow: hidden` container with explicit width/height and `durationInFrames < source - startFrom`.
- Call `useMemo` unconditionally before any early `return null`.
- Run `cd remotion_template && npm run lint && npm run build`.
- Render CPU chunks of `2,200–3,100` frames (`--muted --crf=19 --concurrency=4`).

### Step 5 — Watermark, Concat & Automated QA
- Generate `@peak land` dual-corner PNG via `pipeline/make_watermark.py --mode landscape|vertical`.
- Run `pipeline/concat_and_qa.py` to losslessly join chunks, overlay watermark (with 1s tail fade-out), and emit `ffprobe`, `ebur128`, and 2 fps blank-frame scan (`low_hits` must be `[]`).
- Extract 6–16 keyframe PNG/JPG spot checks and visually confirm zero clipping, zero black frames, readable safe-zone text, and zero `#1` spoilers in Reels.

### Step 6 — Delivery & Upload Prep
- Emit YouTube chapters, description + CC credits, titles, and hashtags.
- Recommend **Unlisted** upload first so YouTube Studio Checks catches any Content ID music/clip claim before going Public.
- Only upload/mutate Google Drive files when explicitly requested by the user.
