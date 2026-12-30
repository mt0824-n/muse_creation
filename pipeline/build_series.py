#!/usr/bin/env python3
"""Series of 10 varied Shorts. Usage: build_series.py 1 2 ..."""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly
from faster_whisper import WhisperModel

HERE = Path(__file__).parent
REPO = HERE.parents[1]
LIB = REPO / "assets_meme_library"
FONT = REPO / "remotion_template/public/fonts/Montserrat-Black.otf"
SFX = REPO / "assets/sfx_real"
SPECS = json.loads((HERE / "specs.json").read_text())

kokoro = Kokoro(os.path.expanduser("~/.models/kokoro/kokoro-v1.0.int8.onnx"),
                os.path.expanduser("~/.models/kokoro/voices-v1.0.bin"))
whisper = WhisperModel("tiny.en", device="cpu", compute_type="int8")

def img_path(name):
    p = LIB / name
    if p.exists(): return p
    for ep in (REPO / "episodes").glob(f"*/assets/{name}"): return ep
    for ep in (REPO / "episodes").glob(f"*/*/assets/{name}"): return ep
    raise FileNotFoundError(name)

def build(spec):
    out = HERE / "output" / spec["slug"]
    out.mkdir(parents=True, exist_ok=True)
    st = spec["style"]
    segments, cursor = [], 0.0
    for i, b in enumerate(spec["beats"], 1):
        samples, _ = kokoro.create(b["vo"], voice=st.get("voice", "am_puck"),
                                   speed=st.get("speed", 1.22), lang="en-us")
        idx = np.where(np.abs(samples) > 0.01)[0]
        samples = samples[max(0, idx[0] - 720):idx[-1] + 1200].astype(np.float32)
        raw = out / f"beat{i}_raw.wav"; sf.write(raw, samples, 24000)
        wired = out / f"beat{i}_vo.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
                        f"rubberband=tempo={st.get('tempo',1.12)}:pitch={st.get('pitch',1.10)},highpass=f=110,"
                        "equalizer=f=3800:width_type=o:width=1.2:g=4,"
                        "equalizer=f=8000:width_type=o:width=1:g=3,"
                        "acompressor=threshold=-18dB:ratio=4:attack=3:release=60:makeup=4,"
                        "aexciter=amount=2:drive=4,alimiter=limit=0.85,aresample=48000",
                        str(wired)], check=True)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                            "format=duration", "-of", "csv=p=0", str(wired)]))
        seg_dur = dur + b.get("pad", 0.18)
        segments.append({**b, "seg_dur": seg_dur, "wired": wired, "start": cursor})
        cursor += seg_dur
    print(spec["slug"], f"total {cursor:.1f}s")
    parts = []
    for s in segments:
        a, sr = sf.read(s["wired"])
        if a.ndim > 1: a = a.mean(axis=1)
        need = int(s["seg_dur"] * sr)
        parts.append(np.pad(a, (0, max(0, need - len(a))))[:need])
    full = np.concatenate(parts)
    a16 = resample_poly(full, 16000, 48000).astype("float32")
    segs, _ = whisper.transcribe(a16, word_timestamps=True)
    words = [{"word": w.word.strip(), "start": float(w.start), "end": float(w.end)}
             for s in segs for w in (s.words or [])]
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= 4 or w["start"] - cur[-1]["end"] > 0.35):
            chunks.append(cur); cur = []
        cur.append(w)
        if w["word"].endswith((".", "?", "!")) and len(cur) >= 2:
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    seg_files = []
    fg = st.get("fg_size", 1080); fg_y = st.get("fg_y", 430)
    for i, s in enumerate(segments, 1):
        frames = max(1, round(s["seg_dur"] * 30))
        hfile = out / f"head{i}.txt"; hfile.write_text(s["headline"])
        z0, z1 = s.get("zoom", [1.0, 1.12]); motion = s.get("motion", "zoom")
        zexpr = f"if(lt(on,6),{z0}+({z1}-{z0})*on/6,{z1})" if motion == "snap" else f"{z0}+({z1}-{z0})*on/{frames}"
        xexpr = "x='(W-w)/2+14*sin(2*PI*t*9)':" if motion == "shake" else \
                f"x='(W-w)/2-60*t/{s['seg_dur']:.2f}+30':" if motion == "pan" else "x='(W-w)/2':"
        fc = (f"[0:v]split[a][b];"
              f"[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
              f"gblur=sigma={st.get('blur',42)},eq=brightness={st.get('bg_bright',-0.10)}:saturation={st.get('bg_sat',1.1)}[bg];"
              f"[b]scale=1400:1400:force_original_aspect_ratio=increase,crop=1400:1400,"
              f"zoompan=z='{zexpr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={fg}x{fg}:fps=30[fg];"
              f"[bg][fg]overlay={xexpr}y={fg_y},"
              f"drawtext=fontfile={FONT}:textfile={hfile}:expansion=none:fontsize={st.get('head_size',76)}:fontcolor={st['head_color']}:"
              f"borderw=10:bordercolor=black:line_spacing=10:text_align=center:x=(w-text_w)/2:y={st.get('head_y',210)},"
              f"drawtext=fontfile={FONT}:text='@peak land':fontsize=34:fontcolor=white@0.85:"
              f"borderw=5:bordercolor=black@0.7:x=70:y=1760[v];"
              f"[1:a]apad=whole_dur={s['seg_dur']:.3f}[vo];"
              f"[2:a]aresample=48000,volume=0.5[sfx];"
              f"[vo][sfx]amix=inputs=2:duration=first:normalize=0[a]")
        seg = out / f"seg{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(img_path(s["img"])),
                        "-i", str(s["wired"]), "-i", str(SFX / s.get("sfx", "ui_pop_dry.wav")),
                        "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                        "-t", f"{s['seg_dur']:.3f}", "-r", "30", "-c:v", "libx264", "-crf", "17",
                        "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                        "-ar", "48000", str(seg)], check=True)
        seg_files.append(seg)
    concat = out / "concat.txt"
    concat.write_text("".join(f"file '{p.name}'\n" for p in seg_files))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
                    "-c", "copy", str(out / "joined.mp4")], check=True)
    fc, label = [], "[0:v]"
    for j, chunk in enumerate(chunks):
        start, end = chunk[0]["start"], chunk[-1]["end"] + 0.08
        if j + 1 < len(chunks): end = min(end, chunks[j + 1][0]["start"])
        wu = [w["word"].upper() for w in chunk]
        mid = (len(wu) + 1) // 2
        text = " ".join(wu[:mid]) + ("\n" + " ".join(wu[mid:]) if len(wu) > 2 else "")
        tfile = out / f"cap_{j}.txt"; tfile.write_text(text)
        fc.append(f"{label}drawtext=fontfile={FONT}:textfile={tfile}:expansion=none:fontsize={st.get('cap_size',54)}:line_spacing=6:"
                  f"fontcolor={st.get('cap_color','white')}:borderw=9:bordercolor=black:text_align=center:"
                  f"x=(w-text_w)/2:y={st.get('cap_y',1560)}:enable='between(t,{start:.2f},{end:.2f})'[c{j}]")
        label = f"[c{j}]"
    if st.get("bgm"):
        fc.append(f"[1:a]atrim=0:{cursor:.2f},volume={st.get('bgm_vol',0.32)},afade=t=out:st={max(0,cursor-1.5):.2f}:d=1.5[bgm]")
        fc.append(f"[0:a]volume={st.get('voice_vol',1.0)}[voice]")
        fc.append("[voice][bgm]amix=inputs=2:duration=first:normalize=0[mix]")
        fc.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.80:level=disabled:attack=3:release=40[aout]")
    else:
        fc.append("[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.80:level=disabled:attack=3:release=40[aout]")
    final = out / f"{spec['slug']}.mp4"
    extra = ["-stream_loop", "-1", "-i", str(REPO / "assets/bgm" / st["bgm"])] if st.get("bgm") else []
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out / "joined.mp4")] + extra + [
                    "-filter_complex", ";".join(fc), "-map", label, "-map", "[aout]",
                    "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                    str(final)], check=True)
    # QA sheet: 6 frames
    for k, t in enumerate([cursor * f for f in (0.08, 0.25, 0.42, 0.58, 0.75, 0.92)]):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(final),
                        "-frames:v", "1", str(out / f"qa_{k}.jpg")], check=True)
    from PIL import Image
    sheet = Image.new("RGB", (3 * 270, 2 * 480), "white")
    for k in range(6):
        im = Image.open(out / f"qa_{k}.jpg").convert("RGB"); im.thumbnail((270, 480))
        sheet.paste(im, ((k % 3) * 270, (k // 3) * 480))
    sheet.save(out / "qa_sheet.jpg", quality=85)
    print("DONE", final, f"{cursor:.1f}s")

if __name__ == "__main__":
    want = [int(a) for a in sys.argv[1:]] or list(range(1, len(SPECS) + 1))
    for n in want:
        build(SPECS[n - 1])
