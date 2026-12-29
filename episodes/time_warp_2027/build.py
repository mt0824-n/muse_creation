#!/usr/bin/env python3
"""AI One Simple Task — audio-driven 7-beat Short from Martin's manifest.
edge-tts endpoint is blocked on this VM (proxy SSL), so Kokoro am_puck +
wired chain substitutes for en-US-AndrewNeural +8%."""
import json
import os
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = Path(__file__).parent
REPO = HERE.parents[1]
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)
FONT = REPO / "remotion_template/public/fonts/Montserrat-Black.otf"
SFX = REPO / "assets/sfx_real"

BEATS = [
    ("06_cj_2026_7.jpg", "Bro, how are we literally about to enter 2027?", "2026 TO 2027"+chr(10)+"ALREADY?!", 1.0, 1.15, "bass_hit_short.wav", 0.20, "snap"),
    ("02_blank_wojak.jpg", "I swear I just blinked in March 2020 after they said it's just two weeks inside.", 'JUST 2 WEEKS'+chr(10)+'INSIDE', 1.0, 1.10, "ui_click.wav", 0.15, "zoom"),
    ("08_mindblown_cat.jpg", "Hold on, stop scrolling and actually do the math.", "WAIT..."+chr(10)+"DO THE MATH", 1.0, 1.14, "riser_sweep.wav", 0.15, "shake"),
    ("07_shocked_cat.jpg", "2020 is SEVEN YEARS AGO. Not two. Not three. SEVEN.", "2020 WAS"+chr(10)+"7 YEARS AGO", 1.08, 1.18, "impact_cine.wav", 0.35, "shake"),
    ("05_heart_pain.jpg", "My brain still thinks 2019 was last Tuesday, and my chest actually hurts right now.", "2019 ="+chr(10)+"LAST TUESDAY", 1.0, 1.12, "bass_hit_short.wav", 0.15, "zoom"),
    ("04_capybara_fire.jpg", "Meanwhile, 2021 to 2026 was just one giant blur of sipping boba while everything caught fire.", "2021-2026"+chr(10)+"IN ONE IMAGE", 1.05, 1.12, "bubble_pop.wav", 0.15, "pan"),
    ("03_sad_emoji.jpg", "And somehow I still haven't finished the goals I wrote down in 2021.", "MY 2021"+chr(10)+"RESOLUTIONS:", 1.12, 1.02, "chime_crystal.wav", 0.20, "zoom"),
    ("01_withered_wojak.jpg", "Kids born in 2020 are literally in elementary school now. We are cooked.", "2020 KIDS"+chr(10)+"ARE 7 NOW", 1.0, 1.14, "swipe_short.wav", 0.25, "zoom"),
    ("09_chef_cat.jpg", "Anyway, forget the last seven years. 2027 is MY year, let me cook. Comment what year your brain is still stuck in.", "2027 IS MY YEAR"+chr(10)+"STUCK IN WHAT YEAR?", 1.02, 1.12, "sparkle.wav", 0.30, "snap"),
]

kokoro = Kokoro(os.path.expanduser("~/.models/kokoro/kokoro-v1.0.int8.onnx"),
                os.path.expanduser("~/.models/kokoro/voices-v1.0.bin"))
SR = 24000
segments = []
cursor = 0.0
for i, (img, text, headline, z0, z1, sfx, pad, motion) in enumerate(BEATS, 1):
    samples, _ = kokoro.create(text, voice="am_puck", speed=1.22, lang="en-us")
    idx = np.where(np.abs(samples) > 0.01)[0]
    samples = samples[max(0, idx[0] - 720):idx[-1] + 1200].astype(np.float32)
    raw = OUT / f"beat{i}_raw.wav"
    sf.write(raw, samples, SR)
    wired = OUT / f"beat{i}_vo.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
                    "rubberband=tempo=1.12:pitch=1.10,highpass=f=110,"
                    "equalizer=f=3800:width_type=o:width=1.2:g=4,"
                    "equalizer=f=8000:width_type=o:width=1:g=3,"
                    "acompressor=threshold=-18dB:ratio=4:attack=3:release=60:makeup=4,"
                    "aexciter=amount=2:drive=4,alimiter=limit=0.85,aresample=48000",
                    str(wired)], check=True)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(wired)]))
    seg_dur = dur + pad
    print(f"beat {i}: vo {dur:.2f}s + pad {pad} = {seg_dur:.2f}s @ {cursor:.2f}")
    segments.append((img, headline, z0, z1, sfx, seg_dur, wired, motion, cursor))
    cursor += seg_dur
print(f"total {cursor:.2f}s")

# captions from whisper on concatenated VO
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
parts = []
for *_, seg_dur, wired, motion, start in segments:
    a, sr = sf.read(wired)
    if a.ndim > 1:
        a = a.mean(axis=1)
    need = int(seg_dur * sr)
    parts.append(np.pad(a, (0, max(0, need - len(a))))[:need])
full = np.concatenate(parts)
sf.write(OUT / "vo_full.wav", full, 48000)
a16 = resample_poly(full, 16000, 48000).astype("float32")
model = WhisperModel("tiny.en", device="cpu", compute_type="int8")
segs, _ = model.transcribe(a16, word_timestamps=True)
words = [{"word": w.word.strip(), "start": float(w.start), "end": float(w.end)}
         for s in segs for w in (s.words or [])]
json.dump(words, open(OUT / "words.json", "w"), indent=1)
print(len(words), "caption words")

chunks, cur = [], []
for w in words:
    if cur and (len(cur) >= 4 or w["start"] - cur[-1]["end"] > 0.35):
        chunks.append(cur); cur = []
    cur.append(w)
    if w["word"].endswith((".", "?", "!")) and len(cur) >= 2:
        chunks.append(cur); cur = []
if cur:
    chunks.append(cur)

# render beat segments
seg_files = []
for i, (img, headline, z0, z1, sfx, seg_dur, wired, motion, start) in enumerate(segments, 1):
    frames = max(1, round(seg_dur * 30))
    hfile = OUT / f"head{i}.txt"; hfile.write_text(headline)
    if motion == "snap":
        zexpr = f"if(lt(on,6),{z0}+({z1}-{z0})*on/6,{z1})"
    else:
        zexpr = f"{z0}+({z1}-{z0})*on/{frames}"
    shake = "x='(W-w)/2+14*sin(2*PI*t*9)':" if motion == "shake" else "x='(W-w)/2':"
    if motion == "pan":
        shake = f"x='(W-w)/2-60*t/{seg_dur:.2f}+30':"
    fc = (
        f"[0:v]split[a][b];"
        f"[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        f"gblur=sigma=42,eq=brightness=-0.10:saturation=1.1[bg];"
        f"[b]scale=1400:1400:force_original_aspect_ratio=increase,"
        f"crop=1400:1400:{'0' if img in ('05_mind_blown_cat.jpg','08_mindblown_cat.jpg') else '(in_w-1400)/2'}:0,"
        f"zoompan=z='{zexpr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s=1080x1080:fps=30[fg];"
        f"[bg][fg]overlay={shake}y=430,"
        f"drawtext=fontfile={FONT}:textfile={hfile}:fontsize=76:fontcolor=#FF9F1C:"
        f"borderw=10:bordercolor=black:line_spacing=10:text_align=center:"
        f"x=(w-text_w)/2:y=210,"
        f"drawtext=fontfile={FONT}:text='@peak land':fontsize=34:fontcolor=white@0.85:"
        f"borderw=5:bordercolor=black@0.7:x=70:y=1760[v];"
        f"[1:a]apad=whole_dur={seg_dur:.3f}[vo];"
        f"[2:a]aresample=48000,volume=0.55[sfx];"
        f"[vo][sfx]amix=inputs=2:duration=first:normalize=0[a]"
    )
    seg = OUT / f"seg{i}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i",
                    str(HERE / "assets" / img), "-i", str(wired),
                    "-i", str(SFX / sfx), "-filter_complex", fc,
                    "-map", "[v]", "-map", "[a]", "-t", f"{seg_dur:.3f}",
                    "-r", "30", "-c:v", "libx264", "-crf", "17", "-preset", "fast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", str(seg)], check=True)
    seg_files.append(seg)
    print("segment", i, "done")

concat = OUT / "concat.txt"
concat.write_text("".join(f"file '{p.name}'\n" for p in seg_files))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                "-i", str(concat), "-c", "copy", str(OUT / "joined.mp4")], check=True)

# captions pass + loudnorm
fc, cur_label = [], "[0:v]"
for j, chunk in enumerate(chunks):
    start, end = chunk[0]["start"], chunk[-1]["end"] + 0.08
    if j + 1 < len(chunks):
        end = min(end, chunks[j + 1][0]["start"])
    words_up = [w["word"].upper().replace("BOBO","BOBA") for w in chunk]
    mid = (len(words_up) + 1) // 2
    text = " ".join(words_up[:mid]) + ("\n" + " ".join(words_up[mid:]) if len(words_up) > 2 else "")
    tfile = OUT / f"cap_{j}.txt"; tfile.write_text(text)
    fc.append(
        f"{cur_label}drawtext=fontfile={FONT}:textfile={tfile}:fontsize=54:line_spacing=6:"
        f"fontcolor=white:borderw=9:bordercolor=black:text_align=center:"
        f"x=(w-text_w)/2:y=1560:enable='between(t,{start:.2f},{end:.2f})'[c{j}]")
    cur_label = f"[c{j}]"
fc.append("[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,"
          "alimiter=limit=0.80:level=disabled:attack=3:release=40[aout]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT / "joined.mp4"),
                "-filter_complex", ";".join(fc), "-map", cur_label,
                "-map", "[aout]", "-c:v", "libx264", "-crf", "17",
                "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                str(OUT / "time_warp_2027.mp4")], check=True)
print("done")
