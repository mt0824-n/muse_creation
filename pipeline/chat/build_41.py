#!/usr/bin/env python3
"""41_real_texting_v2: Martin refinement of 40.
3:02 AM urgent texts -> silence/no reply -> incoming call (pattern interrupt)
-> call declined -> realistic two-voice texting panic spiral -> spider payoff.
Custom PIL renderer adapted from output/40_real_texting/build_40.py.
Kokoro two voices, BGM Chase (Kevin MacLeod CC BY 4.0, not in recent 14)
100% / voice -15%, loudnorm -14 LUFS, limiter TP<=-1.4. No 3D."""
import os, subprocess
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
REPO = HERE.parents[3]
ASSETS = HERE.parents[1] / "assets"
ASSETS.mkdir(exist_ok=True)
W, H = 1080, 1920
F = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
font = ImageFont.truetype(F, 46)
font_s = ImageFont.truetype(F, 32)
font_xs = ImageFont.truetype(F, 30)
font_name = ImageFont.truetype(FB, 44)
font_clock = ImageFont.truetype(FB, 34)

# (speaker, [messages], vo_text, pad_or_fixed_dur, sfx, clock)
# speaker: jake / me / typing / silence / call / declined(system+me vo)
BEATS = [
 ("jake", ["bro", "URGENT", "wake up"], "Bro. Urgent. Wake up.", 0.25, "bass_hit_short.wav", "3:02"),
 ("silence", [], "", 1.8, "clock_tick.wav", "3:03"),          # no reply...
 ("call", [], "", 3.1, "ringtone.wav", "3:03"),               # pattern interrupt ~5s
 ("declined", ["Call declined · 3:03 AM"], "Nope.", 0.35, "impact_cine.wav", "3:03"),
 ("jake", ["bro??", "u just declined my call"], "Bro? You just declined my call.", 0.2, "ui_pop_dry.wav", "3:03"),
 ("me", ["its 3am", "what could possibly be urgent"], "It's three A M. What could possibly be urgent?", 0.15, "ui_pop_dry.wav", "3:04"),
 ("jake", ["dont freak out"], "Don't freak out.", 0.5, "ui_pop_dry.wav", "3:04"),
 ("me", ["too late", "im freaking out", "is someone hurt??"], "Too late. I'm freaking out. Is someone hurt?", 0.15, "ui_pop_dry.wav", "3:04"),
 ("typing", [], "", 0.9, "typing_loop.wav", "3:04"),
 ("jake", ["its in my room", "its HUGE"], "It's in my room. It's huge.", 0.35, "ui_pop_dry.wav", "3:04"),
 ("me", ["what is", "JAKE WHAT IS IN UR ROOM"], "What is? Jake, what is in your room?", 0.15, "ui_pop_dry.wav", "3:05"),
 ("jake", ["a spider.", "on the ceiling", "right above my bed"], "A spider. On the ceiling. Right above my bed.", 0.3, "bubble_pop.wav", "3:05"),
 ("me", ["...", "u called me at 3am", "for a spider"], "You called me at three A M... for a spider.", 0.2, "ui_pop_dry.wav", "3:05"),
 ("jake", ["its looking at me bro", "i can hear it breathing"], "It's looking at me, bro. I can hear it breathing.", 0.25, "ui_pop_dry.wav", "3:05"),
 ("me", ["name it", "its ur roommate now", "rent is due friday"], "Name it. It's your roommate now. Rent is due Friday.", 0.2, "ui_pop_dry.wav", "3:06"),
 ("jake", ["ur useless", "im sleeping in the car"], "You're useless. I'm sleeping in the car.", 0.25, "ui_pop_dry.wav", "3:06"),
 ("me", ["would u have answered??"], "Would you have answered? Comment it.", 0.55, "chime_crystal.wav", "3:06"),
]

def wrap(draw, text, maxw=600):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if draw.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = word
    if cur: lines.append(cur)
    return lines

def status_bar(d, clock, dark=False):
    c = (255, 255, 255)
    d.text((64, 42), clock, font=font_clock, fill=c, anchor="lm")
    # signal bars
    for i in range(4):
        x = 842 + i * 22
        d.rounded_rectangle([x, 58 - i * 9, x + 13, 60], radius=4, fill=c)
    # battery
    d.rounded_rectangle([952, 30, 1022, 58], radius=9, outline=(170,170,175), width=3)
    d.rounded_rectangle([956, 34, 1002, 54], radius=6, fill=c)
    d.rectangle([1025, 38, 1031, 50], fill=(170,170,175))

def header(d, clock):
    d.rectangle([0, 0, W, 232], fill=(28, 28, 30))
    status_bar(d, clock)
    d.ellipse([440, 62, 540, 162], fill=(90, 90, 96))
    d.text((490, 112), "J", font=font_name, fill="white", anchor="mm")
    d.text((W//2, 198), "Jake  ›", font=font_s, fill=(220,220,220), anchor="mm")
    d.text((60, 112), "‹", font=ImageFont.truetype(F, 90), fill=(10,132,255), anchor="mm")
    d.text((W-48, 112), "@peak land", font=font_s, fill=(180,180,180), anchor="rm")

def input_bar(d):
    d.rectangle([0, 1720, W, H], fill=(28, 28, 30))
    d.rounded_rectangle([130, 1762, 920, 1852], radius=45, outline=(90,90,96), width=3)
    d.text((168, 1807), "iMessage", font=font, fill=(142,142,147), anchor="lm")
    d.ellipse([945, 1762, 1035, 1852], fill=(10,132,255))
    d.text((990, 1807), "↑", font=font_name, fill="white", anchor="mm")
    d.text((70, 1807), "+", font=ImageFont.truetype(F, 70), fill=(160,160,165), anchor="mm")

def render_chat(messages, typing=False, clock="3:02", path=None):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    items = []
    for sp, text in messages:
        if sp == "system":
            items.append((sp, [text], d.textlength(text, font=font_xs) + 64, 66))
        else:
            lines = wrap(d, text)
            bw = max(d.textlength(l, font=font) for l in lines) + 56
            bh = len(lines) * 58 + 34
            items.append((sp, lines, bw, bh))
    total = sum(bh + 16 for _,_,_,bh in items) + (90 if typing else 0) + 60
    y = 1640 - total
    d.text((W//2, y), "Today 3:02 AM", font=font_s, fill=(142,142,147), anchor="mm")
    y += 55
    for idx, (sp, lines, bw, bh) in enumerate(items):
        if sp == "system":
            x0 = (W - bw) // 2
            d.rounded_rectangle([x0, y, x0+bw, y+bh], radius=33, fill=(44,44,46))
            d.text((W//2, y+bh//2), lines[0], font=font_xs, fill=(200,200,205), anchor="mm")
            y += bh + 16
            continue
        if sp == "jake":
            x0, fill = 48, (44,44,46)
        else:
            x0, fill = W - 48 - bw, (10,132,255)
        d.rounded_rectangle([x0, y, x0+bw, y+bh], radius=38, fill=fill)
        ty = y + bh - 22
        if sp == "jake": d.polygon([(x0+6, ty-26), (x0+6, ty+8), (x0-14, ty+10)], fill=fill)
        else: d.polygon([(x0+bw-6, ty-26), (x0+bw-6, ty+8), (x0+bw+14, ty+10)], fill=fill)
        for li, l in enumerate(lines):
            d.text((x0+28, y+17+li*58), l, font=font, fill=(255,255,255))
        y += bh + 16
        if sp == "me" and idx == len(items)-1 and not typing:
            d.text((W-56, y+4), "Read 3:04 AM", font=font_s, fill=(142,142,147), anchor="ra")
            y += 44
    if typing:
        bw, bh = 170, 84
        d.rounded_rectangle([48, y, 48+bw, y+bh], radius=38, fill=(44,44,46))
        for i, r in enumerate([13, 17, 13]):
            cx = 48 + 45 + i*42
            d.ellipse([cx-r, y+bh//2-r, cx+r, y+bh//2+r], fill=(160,160,165))
    header(d, clock)      # redraw over scrolled bubbles
    input_bar(d)
    img.save(path)
    return path

def render_call(clock="3:03", path=None):
    img = Image.new("RGB", (W, H), (18, 20, 28))
    d = ImageDraw.Draw(img)
    # subtle vertical glow bands (flat, no 3D)
    for i in range(24):
        c = (18 + i, 20 + i, 28 + i * 2)
        d.rectangle([0, i * 80, W, i * 80 + 80], fill=c)
    status_bar(d, clock)
    d.text((W-48, 112), "@peak land", font=font_s, fill=(180,180,180), anchor="rm")
    # avatar + name
    d.ellipse([W//2-130, 300, W//2+130, 560], fill=(90, 90, 96))
    d.text((W//2, 430), "J", font=ImageFont.truetype(FB, 130), fill="white", anchor="mm")
    d.text((W//2, 650), "Jake", font=ImageFont.truetype(FB, 96), fill="white", anchor="mm")
    d.text((W//2, 735), "mobile", font=ImageFont.truetype(F, 48), fill=(190,190,198), anchor="mm")
    # remind / message mini buttons
    for cx, glyph, label in [(300, "◷", "Remind Me"), (780, "✉", "Message")]:
        d.ellipse([cx-52, 1080, cx+52, 1184], fill=(52,54,64))
        d.text((cx, 1132), glyph, font=ImageFont.truetype(FD, 54), fill="white", anchor="mm")
        d.text((cx, 1225), label, font=font_xs, fill=(220,220,225), anchor="mm")
    # decline / accept
    phone = ImageFont.truetype(FD, 84)
    for cx, fill, label, rot in [(300, (255,59,48), "Decline", True), (780, (48,209,88), "Accept", False)]:
        d.ellipse([cx-92, 1400, cx+92, 1584], fill=fill)
        if rot:  # declined handset: draw glyph then rotate patch 135deg
            patch = Image.new("RGBA", (184, 184), (0,0,0,0))
            pd = ImageDraw.Draw(patch)
            pd.text((92, 92), "☎", font=phone, fill="white", anchor="mm")
            patch = patch.rotate(135, resample=Image.BICUBIC, center=(92,92))
            img.paste(patch, (cx-92, 1400), patch)
            d = ImageDraw.Draw(img)
        else:
            d.text((cx, 1492), "☎", font=phone, fill="white", anchor="mm")
        d.text((cx, 1645), label, font=ImageFont.truetype(F, 42), fill="white", anchor="mm")
    img.save(path)
    return path

def make_ringtone(path, dur=3.1, sr=48000):
    """Original marimba-style ringtone synth (no copyrighted ringtone)."""
    t = np.arange(int(dur * sr)) / sr
    y = np.zeros_like(t)
    notes = [(0.0, 1318.5), (0.22, 1568.0), (0.44, 2093.0), (0.66, 1568.0),
             (1.05, 1318.5), (1.27, 1568.0), (1.49, 2093.0), (1.71, 2637.0),
             (2.10, 2093.0), (2.32, 1568.0), (2.54, 1318.5)]
    for start, f in notes:
        seg = t - start
        m = (seg >= 0) & (seg < 0.55)
        env = np.exp(-seg[m] * 9)
        y[m] += env * (0.55 * np.sin(2*np.pi*f*seg[m]) + 0.18 * np.sin(2*np.pi*f*2*seg[m]))
    y = (y / max(1e-6, np.abs(y).max()) * 0.85).astype(np.float32)
    sf.write(path, y, sr)

make_ringtone(HERE / "ringtone.wav")

kokoro = Kokoro(os.path.expanduser("~/.models/kokoro/kokoro-v1.0.int8.onnx"),
                os.path.expanduser("~/.models/kokoro/voices-v1.0.bin"))
VOICES = {"jake": ("am_michael", 1.02, 0.94), "me": ("am_puck", 1.06, 1.08),
          "declined": ("am_puck", 1.06, 1.08)}
messages, seg_files, total = [], [], 0.0
for i, (sp, msgs, vo, pad, sfx, clock) in enumerate(BEATS, 1):
    if sp in ("jake", "me"):
        messages += [(sp, m) for m in msgs]
    elif sp == "declined":
        messages += [("system", m) for m in msgs]
    png = ASSETS / f"41_chat_{i:02d}.png"
    if sp == "call":
        render_call(clock=clock, path=png)
    else:
        render_chat(messages, typing=(sp == "typing"), clock=clock, path=png)
    if vo:
        voice, tempo, pitch = VOICES[sp]
        samples, _ = kokoro.create(vo, voice=voice, speed=1.0, lang="en-us")
        idx = np.where(np.abs(samples) > 0.01)[0]
        samples = samples[max(0, idx[0]-720):idx[-1]+1200].astype(np.float32)
        raw = HERE / f"beat{i}_raw.wav"; sf.write(raw, samples, 24000)
        wired = HERE / f"beat{i}_vo.wav"
        subprocess.run(["ffmpeg","-y","-v","error","-i",str(raw),"-af",
            f"rubberband=tempo={tempo}:pitch={pitch},highpass=f=90,"
            "acompressor=threshold=-18dB:ratio=4:attack=3:release=60:makeup=4,"
            "alimiter=limit=0.85,aresample=48000", str(wired)], check=True)
        dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
                                             "-of","csv=p=0",str(wired)]))
        seg_dur = dur + pad
    else:
        wired = HERE / f"beat{i}_vo.wav"
        subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i","anullsrc=r=48000:cl=mono",
                        "-t","0.1",str(wired)], check=True)
        seg_dur = pad  # fixed hold: silence / typing / ringing call
    total += seg_dur
    sfx_path = (HERE / sfx) if sfx == "ringtone.wav" else (REPO / "assets/sfx_real" / sfx)
    sfx_vol = 0.9 if sfx == "ringtone.wav" else 0.35
    seg = HERE / f"seg{i}.mp4"
    fc = (f"[1:a]apad=whole_dur={seg_dur:.3f}[vo];"
          f"[2:a]aresample=48000,volume={sfx_vol}[sfx];"
          f"[vo][sfx]amix=inputs=2:duration=first:normalize=0[a]")
    subprocess.run(["ffmpeg","-y","-v","error","-loop","1","-i",str(png),
                    "-i",str(wired),"-i",str(sfx_path),
                    "-filter_complex",fc,"-map","0:v","-map","[a]",
                    "-t",f"{seg_dur:.3f}","-r","30","-c:v","libx264","-crf","17",
                    "-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",
                    "-ar","48000",str(seg)], check=True)
    seg_files.append(seg)
    print(i, sp, f"{seg_dur:.2f}s", f"cum={total:.2f}", msgs)
print(f"TOTAL {total:.1f}s")
(HERE/"concat.txt").write_text("".join(f"file '{p.name}'\n" for p in seg_files))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(HERE/"concat.txt"),
                "-c","copy",str(HERE/"joined.mp4")], check=True)
final = HERE / "41_real_texting_v2.mp4"
fc = (f"[1:a]atrim=0:{total:.2f},volume=1.0,afade=t=out:st={max(0,total-1.5):.2f}:d=1.5[bgm];"
      "[0:a]volume=0.85[voice];[voice][bgm]amix=inputs=2:duration=first:normalize=0[mix];"
      "[mix]loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.80:level=disabled:attack=3:release=40[aout]")
subprocess.run(["ffmpeg","-y","-v","error","-i",str(HERE/"joined.mp4"),
                "-stream_loop","-1","-i",str(REPO/"assets/bgm/chase.mp3"),
                "-filter_complex",fc,"-map","0:v","-map","[aout]",
                "-c:v","libx264","-crf","17","-preset","fast","-pix_fmt","yuv420p",
                "-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",
                str(final)], check=True)
# QA: hook, silence, call, declined, mid panic, payoff, joke, final
qa_times = [0.6, 3.4, 5.6, 8.6, total*0.48, total*0.68, total*0.85, total-0.8]
for k, t in enumerate(qa_times):
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(t),"-i",str(final),
                    "-frames:v","1",str(HERE/f"qa_{k}.jpg")], check=True)
sheet = Image.new("RGB",(4*270,2*480),"white")
for k in range(8):
    im = Image.open(HERE/f"qa_{k}.jpg").convert("RGB"); im.thumbnail((270,480))
    sheet.paste(im,((k%4)*270,(k//4)*480))
sheet.save(HERE/"qa_sheet.jpg",quality=88)
print("DONE", final, f"{total:.1f}s", "qa_times", [round(t,1) for t in qa_times])
