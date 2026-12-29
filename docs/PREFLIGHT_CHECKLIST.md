# Preflight & QA Checklist

Run through all three gates before publishing any `@peak land` video or Reel.

## Gate 1 — Before Rendering
- [ ] Cold open is **`14–18s`** (long-form) or grabs attention inside the first **`2s`** (Reel/Short).
- [ ] Reel/Short total duration is **`<58s`** (target `45s` for teaser Reels).
- [ ] Teaser Reel check: **zero `#1` frames, text, name, plushie/subject, or credits** appear anywhere.
- [ ] Every user-uploaded clip was checked with `cropdetect` (no black pillarboxes/letterboxes) and **muted** under Fair Use commentary narration.
- [ ] Visible news/outlet source badges (e.g., `VIA VG`) are credited on screen.
- [ ] Every full-bleed `<Img>`/`<OffthreadVideo>` sibling to `<DotGridBackdrop>` has `position: "absolute", inset: 0`.
- [ ] Every `<Loop>` sits inside a bounded `position: relative; overflow: hidden` container with `durationInFrames < source - startFrom`.
- [ ] `cd remotion_template && npm run lint` passes with zero errors (hooks before early returns).
- [ ] Cold-open / spliced WAV lengths are exact multiples of `1,600` samples (`48 kHz / 30 fps`).
- [ ] Model licenses verified (`u2netp`, `Depth-Anything-V2-Small` INT8, `Kokoro-82M` INT8, Mixkit Free SFX, OFL fonts).

## Gate 2 — Automated Post-Render QA
Run:
```bash
python pipeline/concat_and_qa.py --qa-only --out output/<final>.mp4
```
- [ ] `ffprobe`: exact canvas (`1920×1080` or `1080×1920`), `30/1` fps, `yuv420p`, `h264`, AAC `48000 Hz` stereo, expected duration & frame count.
- [ ] `ebur128=peak=true`: Integrated loudness **`-14.0 ± 0.5 LUFS`**, True Peak **`<= -1.4 dBFS`** (no clipping!).
- [ ] Blank-frame scan (2 fps): **`low_hits=[]`** across cold open and transitions.
- [ ] Visual spot-check: extract keyframe stills across every segment (plus splice seams before/after) and inspect for:
  - No cropped faces or clipped text
  - `@peak land` watermark visible and unobtrusive in both corners (and inside `x=[65..888], y=[288..1248]` on `9:16`)
  - Captions legible and free of typos or ASS brace artifacts
  - `9:16` Reel elements clear of right-side icons and bottom description zone

## Gate 3 — Before Going Public
- [ ] Upload as **Unlisted** first and let YouTube Studio Checks complete (catches any visual Content ID claim on 3–6s reference clips).
- [ ] Paste **exact chapter timestamps** matching the final rendered runtime (verify cold-open duration shifts!).
- [ ] Paste **CC BY-SA credits** (author, license, URL) from local `credits.json` into the YouTube description.
- [ ] Cross-check title, hashtags, thumbnail hook, and pinned comment CTA.
- [ ] Verify Git repo cleanliness (`git status`): zero MP4/WAV/M4A/PNG/JPG, ONNX weights, user clips, or secrets staged.
