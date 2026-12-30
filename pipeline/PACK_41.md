# PACK 41 — Real Texting v2 (3AM urgent + declined call)

> Martin refinement 2026-12-30: "bro text at 3am saying urgent, immediate after few seconds of not replying he make a call, but rejected and we start conversation."
> **Replaces 40 in the publish queue if Martin approves — 40 then superseded** (do not publish both; same format/story family). 35 remains abolished. Not uploaded.

## Video
- File: `output/41_real_texting_v2/41_real_texting_v2.mp4` — 35.5s, 1080×1920, 30fps, 1.7MB
- Renderer: `output/41_real_texting_v2/build_41.py` (adapted from `build_40.py`); chat/call PNGs `assets/41_chat_*.png`
- Structure: frame-1 hook bubbles "bro / URGENT / wake up" (3:02 AM) → 1.8s silence, no reply, clock ticks to 3:03 → **incoming-call screen at ~3.5s** (Jake, mobile, Decline/Accept, original synthesized ringtone) → "Call declined · 3:03 AM" system pill + "Nope." → panic spiral ("dont freak out", "its in my room / its HUGE", typing…) → payoff: "a spider. on the ceiling. right above my bed" → "name it, its ur roommate now, rent is due friday" → "im sleeping in the car" → final comment bubble "would u have answered??"
- Realism: iMessage dark-mode grey/blue bubbles, lowercase/abbreviations, status-bar clock advancing 3:02→3:06, typing indicator, "Read 3:04 AM" receipt, chat scrolls as messages pile in, header + iMessage input bar
- Voices: two Kokoro voices alternating — Jake `am_michael` pitch 0.94, Me `am_puck` pitch 1.08, natural pace
- BGM: Chase — Kevin MacLeod, suspense, not used in recent 14; BGM 100% / voice −15%, loudnorm −14 LUFS (measured I −14.5, TP −1.8 dBFS)
- Ringtone: original in-house synth (no copyrighted ringtone). SFX: Mixkit.
- No 3D. QA sheet inspected: hook/call/declined/payoff/final frames legible, call buttons clear.

## Title
bro texted URGENT at 3AM... then he CALLED 💀📱
Alt: He Called Me at 3 AM for THIS?? 😭

## Description
bro. URGENT. wake up. 😭
No reply for 10 seconds… so he CALLS. At 3 AM. I declined. Then he told me why.
Would YOU have answered?? Comment it 👇

#texting #relatable #funny #friends #3am #shorts #memes #pov

Credits: Music "Chase" Kevin MacLeod (incompetech.com), CC BY 4.0. Voices: Kokoro TTS (Apache-2.0). SFX: Mixkit. Chat/call graphics + ringtone: original, rendered/synthesized in-house. Story: original.

## Pinned comment
be honest… would u have answered the 3am call?? 💀👇

## Notes
- Pattern interrupt: full-screen call UI breaks the chat layout at ~3.5s, right after the silence beat — designed to reset the swipe decision.
- Full-bleed phone UI intentionally breaks the usual headline safe-zone layout to look like a real screenshot (same as approved 40); newest bubble sits above the input bar.
- Experiment readout: compare stayed% / APV / comments vs 40's format baseline and channel 52.4% stayed; winner ≥65% stayed + ≥80% APV → texting-dialogue becomes recurring, with call-interrupt as standard beat.
