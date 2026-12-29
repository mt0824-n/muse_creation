# Technology structure

## Stack (all $0, CPU-only)
| Layer | Tool | Notes |
|---|---|---|
| TTS | Kokoro-82M INT8 ONNX (`kokoro-onnx`) | voice `am_puck`, speed 1.22; models in `~/.models/kokoro/` |
| Voice chain | FFmpeg rubberband + EQ + compressor + exciter | "B wired mild": tempo 1.12, pitch 1.10, +4dB@3.8kHz, +3dB@8kHz, comp -18dB/4:1, limiter 0.85 |
| Captions | faster-whisper `tiny.en` | word timestamps on concatenated VO, chunks <=4 words, 2-line wrap |
| Video | FFmpeg zoompan/overlay/drawtext | blurred-fill background, square fg 1080x1080, headline, watermark |
| Audio mix | FFmpeg amix + loudnorm | SFX per beat, BGM 100% / voice -15%, loudnorm I=-14 TP=-1.5, alimiter 0.80 |
| QA | FFmpeg frame grabs + Pillow contact sheet | 6 frames per reel |
| Optional | Remotion 4 (in YT_V1- repo) | long-form / sticker-card variants |

## Beat spec format (specs.json)
```json
{"slug": "01_class_types", "title": "...",
 "style": {"head_color": "#FFD93D", "head_y": 190, "cap_y": 1580,
           "tempo": 1.12, "pitch": 1.10, "bgm": "merry_go.mp3"},
 "beats": [{"img": "02_blank_wojak.jpg", "vo": "voiceover line",
            "headline": "LINE1\nLINE2", "motion": "zoom|shake|pan|snap",
            "sfx": "ui_pop_dry.wav", "pad": 0.18}]}
```
Timing is audio-driven: beat duration = TTS duration + pad. No drift.

## Asset sourcing (open-source only)
- Images: Wikimedia Commons via MediaWiki imageinfo API, descriptive User-Agent,
  CC0/CC BY/CC BY-SA/public domain only; credits in `assets/memes/credits.json`.
- BGM: Kevin MacLeod incompetech.com, CC BY 4.0; credits in `assets/bgm/CREDITS.md`.
- SFX: Mixkit Free License.
- Classic memes (Wojak variants supplied by Martin, Donkey, streamer screenshots)
  are NOT open-source — supplied per episode in `episodes/*/assets/`.

## Known pitfalls
- drawtext: use `expansion=none` (stray % breaks render), textfile for headlines/captions.
- Fade before scale eval-frame or FFmpeg errors "Frame size or format changed".
- BGM at 7% is inaudible (-41 LUFS); house mix is BGM 100% / voice -15%.
- Landscape gameplay: centre-crop blurs; record vertical 1080x1920 when possible.
- edge-tts endpoint may be blocked by proxy SSL — Kokoro is the reliable path.
