# Production Playbook — `@peak land` v4 Craft Standards

Distilled from iterating the first `@peak land` release from v1 slideshows to the final `10:07` v4 long-form video and `45s` teaser Reel.

## 1. Retention & Pacing (Why Viewers Stay)
- **Kill slow intros:** Long 45–50s intros bleed viewers before `#10`. Aim for **`14–18s`**: slam 3–4 visual flashes synced to concrete verbs, state the stakes, tease `#1`, and drop straight into the countdown.
- **Visual change every 1.5–4 seconds:** Alternate between:
  1. Cropped, muted Fair Use reference clip (`3–6s`) with subtle frame/source badge
  2. Animated graphic UI (Google Search typing box, dictionary entry pop-in, news headline ding montage, ticking stat bar)
  3. 2.5D depth-parallax still (`Depth-Anything-V2-Small`)
  4. Cutout PNG (`u2netp`) over kinetic typography / dot-grid canvas
- **Comment-bait bridge:** Insert a quick Honorable Mentions beat right before `#1` naming a runner-up fan favorite so viewers debate in the comments.
- **No dead placeholder outro boxes:** Until a channel has a back catalog, replace empty end-screen rectangles with a heartfelt viewer wish or poll card.

## 2. Voice Casting & Prosody (Kokoro-82M INT8 ONNX)
| Role | Kokoro Voice | Speed / Notes |
| --- | --- | --- |
| Hook / energetic opener | `am_michael` | `1.08–1.14` — brisk pacing, tight pauses |
| Main storytelling | `am_michael` | `1.02` — natural conversational cadence |
| Deadpan punchline | `am_michael` | `0.95` — slower drop right after a 4-frame hard mute |
| Official / dictionary / news | `bm_george` | Dry British delivery for contrast |
| AI / alternate quote | `af_bella` | Signals a quoted UI/system voice cleanly |
| Season-finale emotional stamp | `bm_lewis` | `90.6 Hz` British broadcast baritone, `speed=0.78–0.86`, subtle warmth EQ + hall reverb |

Alternative deep baritone: `am_onyx` (`86.0 Hz`).

## 3. Four-Layer Audio & SFX Architecture
1. **Bed:** Light copyright-safe instrumental bed sidechain-ducked under narration; strip back to soft piano/strings on emotional `#1` / season-finale beats.
2. **Narration:** `48 kHz` mono synthesized per sentence, normalized evenly across voice switches.
3. **4-Layer SFX Cake** (22 Mixkit Free License cues via `setup/fetch_sfx.py`):
   - Transitions: `whoosh_fast`, `swoosh_small`, `swipe_short`, `transition_snap`, `air_zoom`
   - Micro UI pops & dings (deadpan headline stacks, typing ticks)
   - Back-timed risers (align peak to cut frame using `peak_offset_ms` from `manifest.json`)
   - Punchline accents + **4-frame hard mute** (`0.13s` silence) right before comedic payoffs
4. **Master Chain:** `loudnorm` → `alimiter=limit=0.80:level=disabled:attack=3:release=40` → AAC `48 kHz` stereo (`-14.0 LUFS` ± 0.5, True Peak `<= -1.4 dBFS`).

## 4. Eliminating Boring Ken Burns Zooms (2.5D Parallax)
When no video clip exists for a still image, run `pipeline/depth_parallax.py`:
- Uses **`Depth-Anything-V2-Small` INT8 ONNX** (`Apache-2.0`).
- Recommended settings: **`sigma=18.0`**, **`strength=0.012–0.014`**, **`overscan=1.05`**.
  - Stronger displacement or smaller blur causes "ear ghosting" and stretched edges around subjects.
- Pair parallax stills with spring-animated callout pills, stat counters, or Polaroid frames rather than raw full-screen zooms.

## 5. Fast CPU Rendering Strategy
- Pre-build Remotion bundle **once** (`npm run build`).
- Render `1920×1080` long-form videos in chunks of `2,200–3,100` frames (`--muted --crf=19 --concurrency=4`) so each chunk finishes safely inside remote timeout limits.
- When fixing a single scene (e.g., tightening the cold open), pad its audio to a `1,600`-sample frame boundary, re-render **only** that chunk with matching `yuv420p` / `high@4.0` / `-video_track_timescale 15360`, and losslessly concat the rest (`-c:v copy`).

## 6. Styling Notes From Reference Reels
- **3D Blocky / Roblox Parody Segments (e.g., `#2 Huss Huss Huss`):** Combine clean high-contrast day/night street plates, dramatic court lighting, bold bottom captions synced word-by-word, pulsing beat motion, and a crisp fake-browser UI Easter egg moment.
- **9:16 Teaser Reels (`45s`):** Open with 3 fast meme flashes (`0–6s`), showcase 2–3 high-energy ranked moments without touching `#1`, drop music cleanly into `bm_lewis` (`"And with that, the <YEAR> season comes to an end. Goodnight."`), and hold a mystery `#1 ?` CTA card inside `x=[65..888], y=[288..1248]`.
