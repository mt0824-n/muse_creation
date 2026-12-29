# Reference Style Study — Roblox Rant Reel (studied 2026-12-28)

References supplied by Martin (analysis only; do not copy scripts, audio, or frames):
- https://youtube.com/shorts/wKGhSQF2Lpw — RealityRants, "You CANT comment", 5.5s
- https://youtube.com/shorts/cd45dWYAF0E — OgoyoRants, "Use THIS Sound If You Want FREE VIEWS", 33.2s
- https://youtube.com/shorts/mdEI3PsJe88 — RealityRants, "ONLY 2% OF PEOPLE CAN COMMENT", 10.3s

## Format DNA
- 9:16 vertical, 30fps. Full-bleed, constantly moving Roblox obby/parkour gameplay
  (third-person avatar running/jumping/falling) as retention background. Gameplay is
  unrelated to the script; it never stops moving and the camera keeps swinging.
- Captions: short phrase chunks (3-7 words), top-third of frame, bold rounded sans,
  white with thick black outline/shadow, key words in CAPS, 1-2 emojis per chunk.
  Chunks change roughly every 0.8-1.5s, synced to speech. A small persistent
  "SUBSCRIBE" watermark sits above the captions.
- Meme inserts: square cat/meme/reaction images pop in centre-frame for ~0.7-2s on
  emotional beats (smug cat = flex, sad cat = pain, sunglasses cat = payoff).
  Hard cuts, slight scale pop; no borders, no transitions. Roughly one insert per
  2-4 seconds in the 33s example; denser in the 5-10s examples.
- Proof inserts: screenshots (subscriber count, view counts, video grid) shown as
  evidence cards on claim lines.
- No intro/outro, no music bed prominence: voice starts at frame 0, ends on the
  hook/CTA line; loop-friendly abrupt ending.

## Voice
- Young American male, energetic "rant" delivery, very fast: measured ~260-320 wpm
  across the three references (33s example ~260 wpm). Short breathless sentences,
  upward inflection on hooks, hard emphasis on CAPS words, near-zero pauses
  (0.1-0.3s between sentences).
- Do NOT clone the reference voice. Closest in-house match: Kokoro `am_puck`
  speed 1.30 (~262 wpm) or `am_michael` speed 1.35 (~268 wpm), tested 2026-12-28
  in `output/voice_tests/`. Fallback: edge-tts en-US-AndrewMultilingualNeural
  at about +35% rate.

## Script structure (original scripts only)
1. Hook claim in first 2s ("I made a short saying...", "I'm a pretty decent...").
2. Escalation / proof (numbers, screenshots).
3. Relatable pain beat (sad cat insert).
4. Twist / retry ("so we're doing it again, but this time...").
5. Open-loop CTA ending that invites comments and loops.
- 5-10s version: ~25-50 words. 30-35s version: ~140-150 words.
- AVOID deceptive engagement bait copied from references ("only I can comment",
  "I'll give you my channel", "use this sound for free views"): high risk of
  YouTube deceptive-practices / engagement-bait enforcement. Use honest hooks:
  a real challenge, question, prediction, or payoff the video actually delivers.

## Build recipe in this repo
Inputs needed from Martin per episode:
- 1 long moving gameplay clip (vertical 1080x1920 preferred, >= episode length,
  muted; longer is fine, we trim/loop), rights-cleared or his own recording.
- Cat meme / reaction images (square-ish, named by beat if possible).
- Script draft (or topic + hook; we tighten to word budget).
- Optional proof screenshots.

Pipeline:
1. TTS with Kokoro am_puck 1.30 (or am_michael 1.35), sentence-split.
2. faster-whisper word timestamps (numpy array input per AGENTS.md guardrail 4).
3. Remotion 9:16 composition: gameplay full-bleed (absolute inset 0), caption
   chunks top-third inside safe zone x=[65..888], y=[288..1248], meme inserts
   centre-frame pop-ins on beat words, SUBSCRIBE/@peak land watermark.
4. Mix: voice -14 LUFS, alimiter, light Mixkit whoosh/pop on insert cuts.
5. QA: lint, blank-frame scan, safe-zone spot checks (docs/PREFLIGHT_CHECKLIST.md).
