#!/usr/bin/env python3
"""Render the 45s rant reel: vertical gameplay + phrase captions +
cat meme pop-ups + VO/SFX mix (-14 LUFS)."""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE.parents[1]
OUT = HERE / "output"
FONT = REPO / "remotion_template/public/fonts/Montserrat-Black.otf"
SFX = REPO / "assets/sfx_real"

words = json.loads((OUT / "words.json").read_text())
# forced-alignment typo fixes (whisper homophones vs known script)
FIX = {"Parker": "parkour", "stressed": "stress.", "wise": "why is",
       "called": "call", "sports": "esports", "All": "Alright."}
for w in words:
    if w["word"] in FIX:
        w["word"] = FIX[w["word"]]
words = [w for w in words if w["word"] not in ("It", "right,")]

# --- caption chunks: up to 4 words, break on sentence end / long gap ---
chunks, cur = [], []
for w in words:
    if cur and (len(cur) >= 4 or w["start"] - cur[-1]["end"] > 0.35):
        chunks.append(cur); cur = []
    cur.append(w)
    if w["word"].endswith((".", "?", "!")) and len(cur) >= 2:
        chunks.append(cur); cur = []
if cur:
    chunks.append(cur)


def esc(text: str) -> str:
    return (text.replace("\\", "\\\\").replace(":", "\\:")
            .replace("'", "\\'").replace("%", "\\%"))


def wrap(text: str, width: int = 20) -> str:
    lines, line = [], ""
    for word in text.split():
        if len(line) + len(word) + 1 > width and line:
            lines.append(line); line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        lines.append(line)
    return "\n".join(lines[:3])


# --- meme pop-ups: (file, start, end, width, x, y, pre-crop or None) ---
M = HERE / "assets/memes"
memes = [
    ("orange_kitten.jpg",     0.3,  2.9, 430, "W-w-70",  "H-h-430", None),
    ("funny_kitten.jpg",      6.0,  8.7, 470, "70",      "760",     None),
    ("grumpy_cropped.jpg",   12.1, 14.9, 540, "W-w-80",  "700",     None),
    ("yawning_cat.jpg",      18.0, 20.7, 410, "70",      "560",     None),
    ("vaccination_reaction.jpg", 24.3, 27.1, 580, "(W-w)/2", "720", "crop=iw*0.55:ih:iw*0.45:0"),
    ("falling_cat.jpg",      27.1, 29.6, 820, "(W-w)/2", "980",     None),
    ("funny_kitten.jpg",     30.4, 33.3, 430, "W-w-70",  "1080+40*sin(2*PI*(t-30.4)*2.2)", None),
    ("funny_kitten.jpg",     35.3, 36.3, 500, "(W-w)/2", "700",     None),
    ("grumpy_meme_example.jpg", 36.3, 39.2, 540, "(W-w)/2", "660", "crop=iw:ih*0.82:0:ih*0.18"),
    ("yawning_cat.jpg",      41.3, 43.6, 450, "(W-w)/2", "700",     None),
    ("orange_kitten.jpg",    43.6, 45.0, 430, "W-w-70",  "H-h-430", None),
]

# --- SFX cues: (file, at_sec, volume) ---
sfx_cues = [
    ("ui_pop_dry.wav", 0.3, 0.5), ("whoosh_fast.wav", 5.8, 0.35),
    ("bass_hit_short.wav", 12.1, 0.8), ("ui_pop_dry.wav", 18.0, 0.4),
    ("swipe_short.wav", 24.3, 0.5), ("ui_pop_dry.wav", 30.4, 0.5),
    ("impact_cine.wav", 36.3, 0.7), ("ui_pop_dry.wav", 43.6, 0.5),
]

inputs = ["-i", str(OUT / "gameplay_vertical.mp4"),
          "-i", str(OUT / "vo_master_45s.wav")]
for name, *_ in memes:
    inputs += ["-loop", "1", "-i", str(M / name)]
sfx_start = 2 + len(memes)
for name, *_ in sfx_cues:
    inputs += ["-i", str(SFX / name)]

fc = []
cur = "[0:v]"
for i, (name, start, end, width, x, y, precrop) in enumerate(memes):
    src = f"[{2+i}:v]"
    chain = f"{src}"
    if precrop:
        chain += precrop + ","
    chain += (f"scale={width}:-2,format=rgba,"
              f"fade=t=in:st={start}:d=0.08:alpha=1,"
              f"fade=t=out:st={end-0.08}:d=0.08:alpha=1[m{i}]")
    fc.append(chain)
    fc.append(f"{cur}[m{i}]overlay=x='{x}':y='{y}':"
              f"enable='between(t,{start},{end})'[v{i}]")
    cur = f"[v{i}]"

# phrase captions, top-third inside safe zone
cap = cur
for j, chunk in enumerate(chunks):
    start = chunk[0]["start"]
    end = chunk[-1]["end"] + 0.08
    if j + 1 < len(chunks):
        end = min(end, chunks[j + 1][0]["start"])
    text = wrap(" ".join(w["word"] for w in chunk).upper())
    tfile = OUT / f"cap_{j}.txt"
    tfile.write_text(text)
    fc.append(
        f"{cap}drawtext=fontfile={FONT}:textfile={tfile}:fontsize=60:"
        f"fontcolor=white:borderw=9:bordercolor=black:line_spacing=8:"
        f"text_align=center:x=(w-text_w)/2:y=350:"
        f"enable='between(t,{start:.2f},{end:.2f})'[c{j}]")
    cap = f"[c{j}]"

# watermark inside safe zone
fc.append(
    f"{cap}drawtext=fontfile={FONT}:text='@peak land':fontsize=34:"
    f"fontcolor=white@0.85:borderw=5:bordercolor=black@0.7:"
    f"x=70:y=1230[vout]")

# audio: VO + delayed SFX, loudnorm + limiter
fc.append("[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vo]")
amix_in = ["[vo]"]
for i, (name, at, vol) in enumerate(sfx_cues):
    fc.append(f"[{sfx_start+i}:a]aresample=48000,volume={vol},"
              f"adelay={int(at*1000)}|{int(at*1000)}[s{i}]")
    amix_in.append(f"[s{i}]")
fc.append("".join(amix_in) +
          f"amix=inputs={len(amix_in)}:duration=first:normalize=0,"
          "loudnorm=I=-14:TP=-1.5:LRA=11,"
          "alimiter=limit=0.80:level=disabled:attack=3:release=40[aout]")

cmd = (["ffmpeg", "-y", "-v", "warning"] + inputs +
       ["-filter_complex", ";".join(fc),
        "-map", "[vout]", "-map", "[aout]",
        "-t", "45", "-r", "30",
        "-c:v", "libx264", "-crf", "19", "-preset", "medium",
        "-profile:v", "high", "-level", "4.0", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(OUT / "relaxing_roblox_server_reel.mp4")])
print("captions:", len(chunks), "memes:", len(memes), "sfx:", len(sfx_cues))
subprocess.run(cmd, check=True)
print("done")
