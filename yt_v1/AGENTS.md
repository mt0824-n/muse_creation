# AGENTS.md — `@peak land` Video Factory Instructions

You are working inside `YT_V1-`, the reusable **$0-budget, CPU-only** video factory for **`@peak land`** (verbatim capitalization with space). Follow these rules whenever a user asks you to create a new long-form YouTube video (`16:9`), teaser Reel / YouTube Short / TikTok (`9:16`), or showcase preview.

---

## 1. Environment Bootstrap & Portable Paths

1. On a fresh cloud VM, run **`bash setup/env-setup.sh`** first (idempotent; skips steps already satisfied).
2. Always use **`$HOME/.venv/bin/python`** (or ensure it is first on `PATH`).
3. Keep heavy working media (`assets/inbox/`, `assets/media/`, `output/`, `remotion_template/public/media/`, `remotion_template/bundle*`) **out of Git**. `.gitignore` blocks them; never force-add binaries, model weights, or copyrighted clips.
4. Set `YT_PROJECT_DIR` if running scripts from a separate episode directory (default: repo root).
5. Always verify model licenses before downloading or switching models:
   - **Background removal:** `rembg` **`u2netp`** (`4.4M`, MIT). **NEVER** use default `bria-rmbg` (`CC BY-NC 4.0`).
   - **Monocular depth:** **`Depth-Anything-V2-Small` INT8 ONNX** (`26M`, Apache-2.0). **NEVER** use Base/Large/Giant (`CC BY-NC 4.0`).
   - **Offline multi-voice TTS:** **`Kokoro-82M` INT8 ONNX** (`115M`, Apache-2.0).
   - **Cloud TTS fallback:** `edge-tts` (no inline `<prosody>` SSML tags — pass `rate` and integer `pitch` per sentence).
   - **SFX:** Mixkit Sound Effects Free License via `setup/fetch_sfx.py` + `configs/sfx_manifest.json`.
   - **Fonts:** `Montserrat-Black.otf`, `Montserrat-Bold.otf`, `BebasNeue-Bold.otf` (OFL).

---

## 2. Production Standards by Format

### Long-Form YouTube (`16:9`, `1920×1080`, 30 fps)
- **Fast Cold Open (`14–18s`, never 45–50s):** Flash 3–4 visual hooks synced to narration words, tease `#1`, and launch straight into `#10`. Zero filler greetings.
- **Exact Audio-Frame Alignment:** At `48 kHz` / `30 fps`, every video frame is exactly **`1,600` audio samples**. Pad cold-open and spliced segment WAVs to an exact multiple of `1,600` samples so chunk splices produce `0`-frame drift.
- **Visual Variety (No Dull Zoom Spam):** Replace repetitive Ken Burns zooms with a mix of: cropped Fair Use reference clips (3–6s), 2.5D depth parallax stills, dynamic pop-in UI cards (search bars, dictionaries, news headlines, counter bars), animated cutouts (`u2netp`), and kinetic captions.
- **Ending & Watermark:** If the channel does not yet have a next video/playlist, replace placeholder end-screen boxes with a warm viewer wish/CTA card. Apply the dual-corner **`@peak land`** watermark via `pipeline/make_watermark.py --mode landscape`.

### Teaser Reel / YouTube Short / TikTok (`9:16`, `1080×1920`, 30 fps)
- **Duration Cap:** Target **`45s`**, hard cap **`<58s`** (avoids 60s+ global Content ID blocks on Shorts).
- **Safe Zones:** Keep all primary hooks, badges, captions, and CTAs strictly inside **`x=[65..888]`**, **`y=[288..1248]`** so platform side buttons, top headers, and bottom caption bars never cover text.
- **Spoiler-Free Teasers:** When cutting a teaser Reel for a Top 10 video, **never** show `#1`'s image, plushie/subject, name, tribute text, or `#1`-specific credits anywhere in frames or audio. End on a mystery badge (`#1 ?` / "Watch the full countdown").
- **Watermark:** Generate with `pipeline/make_watermark.py --mode vertical` (anchors inside safe zones).

### Signature Season-Finale Deep Voice ("And with that, the `<YEAR>` season comes to an end")
- Use Kokoro **`bm_lewis`** (~`90.6 Hz` British broadcast baritone, `speed=0.78–0.86`; alternative: `am_onyx` ~`86.0 Hz`), never clone a copyrighted viral soundtrack or real person's audio.
- Apply gentle broadcast warmth EQ + subtle hall reverb over an original royalty-free piano/strings swell, keeping final loudness aligned to `-14.0 LUFS`.
- Reference implementation: `examples/top10_memes_2026/build_finale_outro_audio.py`.

---

## 3. Clip Ingestion & Fair Use Rules

- **Google Drive source clips:** When connected to `gdrive`, inspect the user's folder (e.g., `TOP10`). Never run `gdrive mutate` commands (upload, update, delete) unless the user explicitly asks. If `gdrive` returns `403 RATE_LIMIT_EXCEEDED`, wait ~62 seconds and retry once.
- **Clean Aspect Ratio:** Run `ffmpeg -vf cropdetect` on vertical-in-horizontal or letterboxed uploads to strip black sidebars before staging into `remotion_template/public/media/`.
- **Transformative Commentary:** Keep copyrighted reference clips short (typically 3–6 seconds), **mute their original audio** under narration (rely on our TTS + Mixkit foley), frame them inside commentary layouts/cards, and credit visible outlet badges (e.g., `VIA VG`) cleanly on screen.
- **CC BY-SA Assets:** Track exact author, license, and source URL in a local `credits.json` (see `examples/top10_memes_2026/cc_credits_example.json`) and paste attributions into the YouTube description.

---

## 4. Battle-Tested Bug Guardrails (Read Before Editing Code)

1. **CSS Stacking Bug (causes black screens at frame 0/9/19):**
   - `<DotGridBackdrop>` uses `position: absolute; inset: 0;`. Any sibling `<Img>` or `<OffthreadVideo>` with `position: static` and `opacity: 1` paints **behind** the backdrop!
   - **Rule:** Always set `position: "absolute", inset: 0` on every full-bleed background media layer.
2. **Remotion `<Loop>` Containment & Trim Bounds:**
   - `<Loop>` wraps children in `<AbsoluteFill>`; its parent **must** have `position: relative; width: ...; height: ...; overflow: hidden;` or clips escape their card.
   - Always keep `durationInFrames < sourceDuration - startFrom`. Be aware `<Loop>` uses the global frame modulo `durationInFrames`; if you need a clip to start at a specific local frame inside a scene, offset with `<Sequence from={...}>` or trim the clip file beforehand.
3. **React Rules of Hooks:**
   - Inside Remotion caption or scene components, call `useMemo` / hooks **unconditionally** before any early `return null`. Always run `npm run lint` (`eslint src && tsc`) after editing TSX.
4. **`faster-whisper` + `av` `metadata_errors` Crash:**
   - Passing a WAV file path string directly to `WhisperModel.transcribe()` can raise `TypeError: open() got an unexpected keyword argument 'metadata_errors'`.
   - **Rule:** Load WAV via `soundfile`, resample to `16 kHz` mono `float32` via `scipy.signal.resample_poly`, and pass the numpy array directly. Use `difflib.SequenceMatcher` forced verbatim alignment against the known script to strip Whisper homophone typos.
5. **`Depth-Anything-V2-Small` Tuning & Pillow 13:**
   - Use **`sigma=18.0`**, **`strength=0.012–0.014`**, **`overscan=1.05`** to avoid foreground edge/ear ghosting.
   - Omit deprecated `mode="I;16"` in `Image.fromarray()`.
6. **True-Peak Overshoot After `loudnorm` / Short Splices:**
   - Always follow loudness normalization with **`alimiter=limit=0.80:level=disabled:attack=3:release=40`** before AAC encoding, then verify via `ebur128=peak=true` (`I ≈ -14.0 LUFS`, `TP <= -1.4 dBFS`).
7. **Remotion Chunked Rendering & Lossless Splicing:**
   - Pre-build the bundle once (`npm run build`), then render chunks of ~`2,200–3,100` frames with `--muted --crf=19 --concurrency=4` so no single command hits a 10-min timeout.
   - When re-rendering and splicing a single segment back onto an existing FFmpeg-encoded MP4 (`time_base=1/15360`), match encoding params: `-profile:v high -level 4.0 -pix_fmt yuv420p -video_track_timescale 15360`.
   - Always mux final audio with `-shortest -movflags +faststart`.

---

## 5. GitHub & Credentials Hygiene

- Never commit `.env*`, tokens, OAuth JSONs, `/opt/antigravity/tokens/*`, rendered MP4/WAV/M4A/PNG/JPG, ONNX weights, or copyrighted user clips.
- Do not print or copy token files.
- If `gh repo view` / `gh repo clone` hits GraphQL integration errors on a private repo, use REST (`gh api repos/<owner>/<repo>`) and HTTPS `git`.
- Before handing off any finished render, complete [`docs/PREFLIGHT_CHECKLIST.md`](./docs/PREFLIGHT_CHECKLIST.md) (including 2 fps blank-frame scan and visual spot-check screenshots).
