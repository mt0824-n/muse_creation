#!/usr/bin/env python3
"""V2 reel: B wired-mild voice, sticker meme cards, script synced to gameplay."""
import json
import os
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
EP = HERE.parent
REPO = HERE.parents[1]
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)
FONT_PATH = REPO / "remotion_template/public/fonts/Montserrat-Black.otf"
SFX = REPO / "assets/sfx_real"
MEMES = REPO / "episodes/relaxing_roblox_server/assets/memes"

BEATS = [
    "There are five types of Roblox players. You are one of them. Number five starts arguments in every server, so stay till the end.",
    "Number one, the Bacon. Joined yesterday. Walks into walls. Asks how to jump while jumping. We were all the Bacon. Protect him at all costs.",
    "Number two, the Flexer. Avatar costs more than your house. Joins the server just to stand still so you can admire the drip. Sir, this is an obby.",
    "Number three, the Statue. Has not moved in forty minutes. Is he eating? Is he asleep? Is he a decoration? Nobody knows. He pays rent in silence.",
    "Number four, the Chat Warrior. Types faster than he plays. Loses once, writes a novel. Wins once, types E Z like he just won the Olympics.",
    "And number five, the Tryhard. Speedruns everything. Knows every shortcut. Says GG while destroying your childhood. So be honest, which number are you? Comment it. And if you said number one, welcome home, Bacon.",
]

# ---------- 1. VO: Kokoro am_puck, then B wired-mild chain ----------
kokoro = Kokoro(os.path.expanduser("~/.models/kokoro/kokoro-v1.0.int8.onnx"),
                os.path.expanduser("~/.models/kokoro/voices-v1.0.bin"))
SR = 24000
parts, cursor, timings = [], 0.0, []
for i, text in enumerate(BEATS, 1):
    samples, sr = kokoro.create(text, voice="am_puck", speed=1.14, lang="en-us")
    idx = np.where(np.abs(samples) > 0.01)[0]
    samples = samples[max(0, idx[0] - 720):idx[-1] + 1200].astype(np.float32)
    dur = len(samples) / SR
    timings.append({"beat": i, "start": round(cursor, 2),
                    "end": round(cursor + dur, 2), "words": len(text.split())})
    print(f"beat {i}: {dur:.2f}s start {cursor:.2f}")
    parts.append(samples)
    cursor += dur
    if i < len(BEATS):
        parts.append(np.zeros(int(0.10 * SR), dtype=np.float32))
        cursor += 0.10
raw = np.concatenate(parts)
sf.write(OUT / "vo_raw.wav", raw, SR)
raw_dur = len(raw) / SR
print(f"raw VO {raw_dur:.2f}s, words {sum(t['words'] for t in timings)}")

# wired B: rubberband tempo so total = 45.0s, pitch +10%, presence EQ, compression
tempo = raw_dur / 45.0
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT / "vo_raw.wav"),
                "-af", (f"rubberband=tempo={tempo:.4f}:pitch=1.10,"
                        "highpass=f=110,"
                        "equalizer=f=3800:width_type=o:width=1.2:g=4,"
                        "equalizer=f=8000:width_type=o:width=1:g=3,"
                        "acompressor=threshold=-18dB:ratio=4:attack=3:release=60:makeup=4,"
                        "aexciter=amount=2:drive=4,alimiter=limit=0.85"),
                str(OUT / "vo_wired.wav")], check=True)
for t in timings:
    t["start"] = round(t["start"] / tempo, 2)
    t["end"] = round(t["end"] / tempo, 2)
json.dump({"tempo": tempo, "beats": timings}, open(OUT / "timings.json", "w"), indent=2)
print("wired tempo", round(tempo, 3), timings)

# ---------- 2. word timestamps for captions ----------
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
a, sr = sf.read(OUT / "vo_wired.wav")
if a.ndim > 1:
    a = a.mean(axis=1)
a = resample_poly(a, 16000, sr).astype("float32")
model = WhisperModel("tiny.en", device="cpu", compute_type="int8")
segs, _ = model.transcribe(a, word_timestamps=True)
words = [{"word": w.word.strip(), "start": round(float(w.start), 3),
          "end": round(float(w.end), 3)}
         for s in segs for w in (s.words or [])]
json.dump(words, open(OUT / "words.json", "w"), indent=1)
print(len(words), "caption words")

# gameplay_clear.mp4 pre-staged (clear layout)
print("gameplay staged")

# ---------- 4. sticker meme cards ----------
CARDS = [
    ("orange_kitten.jpg", "WHICH ONE ARE YOU?", "#FFD93D", -4),
    ("funny_kitten.jpg", "#1 THE BACON", "#69F0AE", 3),
    ("grumpy_cropped.jpg", "#2 THE FLEXER", "#FF6BFF", -3),
    ("yawning_cat.jpg", "#3 THE STATUE", "#40C4FF", 4),
    ("grumpy_meme_example.jpg", "#4 CHAT WARRIOR", "#FF5252", -4),
    ("vaccination_reaction.jpg", "#5 THE TRYHARD", "#FFD93D", 3),
    ("orange_kitten.jpg", "COMMENT YOUR NUMBER", "#69F0AE", -3),
]
card_paths = []
for i, (name, label, colour, rot) in enumerate(CARDS):
    img = Image.open(MEMES / name).convert("RGB")
    if name == "grumpy_meme_example.jpg":
        img = img.crop((0, int(img.height * 0.18), img.width, img.height))
    if name == "vaccination_reaction.jpg":
        img = img.crop((int(img.width * 0.45), 0, img.width, img.height))
    w = 620
    img = img.resize((w, int(img.height * w / img.width)))
    if img.height > 720:
        img = img.crop((0, 0, w, 720))
    border, label_h = 16, 92
    card = Image.new("RGBA", (w + border * 2, img.height + border * 2 + label_h),
                     (255, 255, 255, 255))
    card.paste(img, (border, border))
    d = ImageDraw.Draw(card)
    d.rectangle([0, card.height - label_h, card.width, card.height], fill=colour)
    font = ImageFont.truetype(str(FONT_PATH), 54)
    tw = d.textlength(label, font=font)
    if tw > card.width - 30:
        font = ImageFont.truetype(str(FONT_PATH), int(54 * (card.width - 30) / tw))
        tw = d.textlength(label, font=font)
    d.text(((card.width - tw) / 2, card.height - label_h + 16), label,
           font=font, fill=(10, 10, 16, 255))
    card = card.rotate(rot, expand=True, resample=Image.BICUBIC)
    p = OUT / f"card_{i}.png"
    card.save(p)
    card_paths.append(p)
print("cards done")

# ---------- 5. render ----------
# meme windows snapped to beat timings / gameplay events
b = {t["beat"]: t for t in timings}
windows = [
    (0, b[1]["start"] + 0.3, b[1]["end"] - 0.3, "W-w-60", "1010"),
    (1, b[2]["start"] + 0.3, b[2]["end"] - 0.3, "60", "820"),
    (2, b[3]["start"] + 0.3, b[3]["end"] - 0.3, "W-w-60", "760"),
    (3, b[4]["start"] + 0.3, b[4]["end"] - 0.3, "60", "860"),
    (4, b[5]["start"] + 0.3, b[5]["end"] - 0.3, "W-w-60", "780"),
    (5, b[6]["start"] + 0.3, b[6]["start"] + 4.6, "(W-w)/2", "700"),
    (6, b[6]["end"] - 3.4, 45.0, "(W-w)/2", "900"),
]
sfx_cues = [("ui_pop_dry.wav", windows[i][1], 0.5) for i in range(7)]

# caption chunks
chunks, cur = [], []
for w in words:
    if cur and (len(cur) >= 4 or w["start"] - cur[-1]["end"] > 0.35):
        chunks.append(cur); cur = []
    cur.append(w)
    if w["word"].endswith((".", "?", "!")) and len(cur) >= 2:
        chunks.append(cur); cur = []
if cur:
    chunks.append(cur)


def wrap(text, width=20):
    lines, line = [], ""
    for word in text.split():
        if len(line) + len(word) + 1 > width and line:
            lines.append(line); line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        lines.append(line)
    return "\n".join(lines[:3])


inputs = ["-i", str(OUT / "gameplay_clear.mp4"), "-i", str(OUT / "vo_wired.wav")]
for p in card_paths:
    inputs += ["-loop", "1", "-i", str(p)]
sfx_start = 2 + len(card_paths)
for name, *_ in sfx_cues:
    inputs += ["-i", str(SFX / name)]

fc, cur_label = [], "[0:v]"
for i, (card_i, start, end, x, y) in enumerate(windows):
    # pop-in scale: 0.65 -> 1.06 -> 1.0 over first 0.22s
    fc.append(
        f"[{2+card_i}:v]format=rgba,fade=t=out:st={end-0.08:.2f}:d=0.08:alpha=1,"
        f"scale=w='iw*if(lt(t-{start:.2f},0.22),0.65+0.41*(t-{start:.2f})/0.22,1)':"
        f"h='ih*if(lt(t-{start:.2f},0.22),0.65+0.41*(t-{start:.2f})/0.22,1)':eval=frame[m{i}]")
    fc.append(f"{cur_label}[m{i}]overlay=x='{x}':y='{y}':"
              f"enable='between(t,{start:.2f},{end:.2f})'[v{i}]")
    cur_label = f"[v{i}]"

for j, chunk in enumerate(chunks):
    start, end = chunk[0]["start"], chunk[-1]["end"] + 0.08
    if j + 1 < len(chunks):
        end = min(end, chunks[j + 1][0]["start"])
    tfile = OUT / f"cap_{j}.txt"
    tfile.write_text(wrap(" ".join(w["word"] for w in chunk).upper()))
    fc.append(
        f"{cur_label}drawtext=fontfile={FONT_PATH}:textfile={tfile}:fontsize=62:"
        f"fontcolor=white:borderw=9:bordercolor=black:line_spacing=8:"
        f"text_align=center:x=(w-text_w)/2:y=380:"
        f"enable='between(t,{start:.2f},{end:.2f})'[c{j}]")
    cur_label = f"[c{j}]"

# hook headline first 2.2s + watermark
hook = OUT / "hook.txt"; hook.write_text("WHICH ONE ARE YOU?")
fc.append(
    f"{cur_label}drawtext=fontfile={FONT_PATH}:textfile={hook}:fontsize=72:"
    f"fontcolor=#FFD93D:borderw=11:bordercolor=black:"
    f"x=(w-text_w)/2:y=170:enable='between(t,0,2.2)'[hook]")
fc.append(
    f"[hook]drawtext=fontfile={FONT_PATH}:text='@peak land':fontsize=34:"
    f"fontcolor=white@0.85:borderw=5:bordercolor=black@0.7:x=70:y=1660[vout]")

fc.append("[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vo]")
amix = ["[vo]"]
for i, (name, at, vol) in enumerate(sfx_cues):
    fc.append(f"[{sfx_start+i}:a]aresample=48000,volume={vol},"
              f"adelay={int(at*1000)}|{int(at*1000)}[s{i}]")
    amix.append(f"[s{i}]")
fc.append("".join(amix) + f"amix=inputs={len(amix)}:duration=first:normalize=0,"
          "loudnorm=I=-14:TP=-1.5:LRA=11,"
          "alimiter=limit=0.80:level=disabled:attack=3:release=40[aout]")

cmd = (["ffmpeg", "-y", "-v", "warning"] + inputs +
       ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
        "-t", "45", "-r", "30", "-c:v", "libx264", "-crf", "16",
        "-preset", "fast", "-profile:v", "high", "-level", "4.0",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(OUT / "five_player_types_reel.mp4")])
print("rendering, captions", len(chunks))
subprocess.run(cmd, check=True)
print("done")
