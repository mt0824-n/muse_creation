#!/usr/bin/env python3
"""Generate per-beat Kokoro VO for the relaxing Roblox server reel and
assemble a master track with scripted micro-pauses. Writes timings.json
with actual beat start/end so meme pop-ups snap to real speech, not the
nominal beat windows."""
import json
import os
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = Path(__file__).parent
EP = json.loads((HERE / "episode.json").read_text())
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

kokoro = Kokoro(
    os.path.expanduser("~/.models/kokoro/kokoro-v1.0.int8.onnx"),
    os.path.expanduser("~/.models/kokoro/voices-v1.0.bin"),
)
VOICE = "am_puck"
SR = 24000


def synth(text: str, speed: float) -> np.ndarray:
    samples, sr = kokoro.create(text, voice=VOICE, speed=speed, lang="en-us")
    assert sr == SR
    # trim leading/trailing near-silence, keep 30ms handles
    idx = np.where(np.abs(samples) > 0.01)[0]
    if len(idx):
        a = max(0, idx[0] - int(0.03 * SR))
        b = min(len(samples), idx[-1] + int(0.05 * SR))
        samples = samples[a:b]
    return samples.astype(np.float32)


def silence(sec: float) -> np.ndarray:
    return np.zeros(int(sec * SR), dtype=np.float32)


master = []
timings = []
cursor = 0.0
for beat in EP["beats"]:
    parts = []
    if beat.get("pause_before_sec"):
        parts.append(silence(beat["pause_before_sec"]))
    if beat["beat"] == 3:
        # micro-pause before the shouted NO
        parts.append(synth("No, no,", beat["vo_speed"]))
        parts.append(silence(beat.get("pause_before_keyword_sec", 0.2)))
        parts.append(synth(
            "NO. Don't look at me. Why are you walking toward me like that? "
            "We didn't even make eye contact! Stay back or I'm reporting your Wi-Fi!",
            beat["vo_speed"]))
    elif beat["beat"] == 4:
        # deadpan, then faster pitch-lift tail
        parts.append(synth(
            "Alright. Deep breath. We're locked in. Heart rate is normal. "
            "Palms are dry. Totally composed, totally unbothered—", 1.16))
        parts.append(synth("wait, why is the floor blinking?", 1.34))
    else:
        parts.append(synth(beat["vo"], beat["vo_speed"]))

    audio = np.concatenate(parts)
    sf.write(OUT / f"beat{beat['beat']}_vo.wav", audio, SR)
    dur = len(audio) / SR
    timings.append({
        "beat": beat["beat"], "name": beat["name"],
        "nominal_start": beat["start_sec"], "nominal_end": beat["end_sec"],
        "actual_start": round(cursor, 3), "actual_end": round(cursor + dur, 3),
        "duration": round(dur, 3), "words": len(beat["vo"].split()),
        "meme_id": beat["meme_id"], "caption": beat["caption"],
    })
    print(f"beat {beat['beat']} {beat['name']}: {dur:.2f}s "
          f"(window {beat['end_sec']-beat['start_sec']:.1f}s) "
          f"start {cursor:.2f}s")
    master.append(audio)
    cursor += dur
    # tight inter-beat gap, none after last (loop cut)
    if beat["beat"] < 8:
        gap = 0.12
        master.append(silence(gap))
        cursor += gap

full = np.concatenate(master)
sf.write(OUT / "vo_master.wav", full, SR)
(OUT / "timings.json").write_text(json.dumps(
    {"voice": VOICE, "total_duration": round(len(full) / SR, 3),
     "beats": timings}, indent=2))
print(f"TOTAL {len(full)/SR:.2f}s  words {sum(t['words'] for t in timings)}  "
      f"wpm {sum(t['words'] for t in timings)/(len(full)/SR)*60:.0f}")
