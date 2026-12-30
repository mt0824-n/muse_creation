#!/usr/bin/env python3
"""40_real_texting: realistic iMessage-style two-voice dialogue Short.
Custom renderer (pipeline is single-voice headline format). PIL chat frames,
Kokoro two voices, suspense BGM 100% / voice -15%, loudnorm -14 LUFS."""
import os, subprocess, textwrap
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
font = ImageFont.truetype(F, 46)
font_s = ImageFont.truetype(F, 32)
font_name = ImageFont.truetype(FB, 44)

# (speaker, [messages shown this beat], vo_text, extra_pad, sfx)
# speaker: jake=incoming grey, me=outgoing blue, typing, end
BEATS = [
 ("jake", ["bro", "u awake?", "we need to talk."], "Bro. You awake? We need to talk.", 0.25, "bass_hit_short.wav"),
 ("me", ["???", "what happened", "are u ok"], "What? What happened? Are you okay?", 0.15, "ui_pop_dry.wav"),
 ("typing", [], "", 0.9, "typing_loop.wav"),
 ("jake", ["its about last night"], "It's about last night.", 0.3, "ui_pop_dry.wav"),
 ("me", ["bro what did i do", "i literally went home at 10"], "Bro, what did I do? I literally went home at ten.", 0.15, "ui_pop_dry.wav"),
 ("jake", ["u left something at my place"], "You left something at my place.", 0.3, "ui_pop_dry.wav"),
 ("me", ["my wallet??", "my keys???"], "My wallet? My keys?", 0.15, "ui_pop_dry.wav"),
 ("jake", ["worse."], "Worse.", 0.55, "impact_cine.wav"),
 ("me", ["JAKE.", "just say it"], "Jake. Just say it.", 0.2, "ui_pop_dry.wav"),
 ("me", ["is this about the group chat", "i was joking btw"], "Is this about the group chat? I was joking, by the way.", 0.15, "ui_pop_dry.wav"),
 ("jake", ["what group chat"], "What group chat?", 0.35, "ui_pop_dry.wav"),
 ("me", ["nvm", "forget i said anything"], "Never mind. Forget I said anything.", 0.2, "ui_pop_dry.wav"),
 ("typing", [], "", 1.0, "typing_loop.wav"),
 ("jake", ["ur couch.", "u said ud help me move it tmr", "its still in my hallway"], "Your couch. You said you'd help me move it tomorrow. It's still in my hallway.", 0.3, "bubble_pop.wav"),
 ("me", ["BRO.", "i thought someone died"], "Bro. I thought someone died.", 0.2, "ui_pop_dry.wav"),
 ("jake", ["so... 9am?", "ill buy pizza"], "So... nine A M? I'll buy pizza.", 0.2, "ui_pop_dry.wav"),
 ("me", ["make it 11", "and ur buying wings too"], "Make it eleven. And you're buying wings too.", 0.2, "ui_pop_dry.wav"),
 ("jake", ["deal", "bring ur truck"], "Deal. Bring your truck.", 0.2, "ui_pop_dry.wav"),
 ("me", ["what would u have thought??"], "What would you have thought? Comment it.", 0.5, "chime_crystal.wav"),
]

def wrap(draw, text, maxw=600):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if draw.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = word
    if cur: lines.append(cur)
    return lines

def render(messages, typing=False, path=None):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    # header
    d.rectangle([0, 0, W, 210], fill=(28, 28, 30))
    d.ellipse([440, 28, 540, 128], fill=(90, 90, 96))
    d.text((490, 78), "J", font=font_name, fill="white", anchor="mm")
    d.text((W//2, 168), "Jake  ›", font=font_s, fill=(220,220,220), anchor="mm")
    d.text((60, 78), "‹", font=ImageFont.truetype(F, 90), fill=(10,132,255), anchor="mm")
    # measure bubbles
    items = []
    for sp, text in messages:
        lines = wrap(d, text)
        bw = max(d.textlength(l, font=font) for l in lines) + 56
        bh = len(lines) * 58 + 34
        items.append((sp, lines, bw, bh))
    total = sum(bh + 16 for _,_,_,bh in items) + (90 if typing else 0) + 60
    y = 1640 - total  # scroll: newest anchored, old slide under header
    d.text((W//2, y), "Today 2:07 AM", font=font_s, fill=(142,142,147), anchor="mm")
    y += 55
    for idx, (sp, lines, bw, bh) in enumerate(items):
        if sp == "jake":
            x0, fill, tc = 48, (44,44,46), (255,255,255)
        else:
            x0, fill, tc = W - 48 - bw, (10,132,255), (255,255,255)
        d.rounded_rectangle([x0, y, x0+bw, y+bh], radius=38, fill=fill)
        # tail
        ty = y + bh - 22
        if sp == "jake": d.polygon([(x0+6, ty-26), (x0+6, ty+8), (x0-14, ty+10)], fill=fill)
        else: d.polygon([(x0+bw-6, ty-26), (x0+bw-6, ty+8), (x0+bw+14, ty+10)], fill=fill)
        for li, l in enumerate(lines):
            d.text((x0+28, y+17+li*58), l, font=font, fill=tc)
        y += bh + 16
        if sp == "me" and idx == len(items)-1 and not typing:
            d.text((W-56, y+4), "Read 2:09 AM", font=font_s, fill=(142,142,147), anchor="ra")
            y += 44
    if typing:
        bw, bh = 170, 84
        d.rounded_rectangle([48, y, 48+bw, y+bh], radius=38, fill=(44,44,46))
        for i, r in enumerate([13, 17, 13]):
            cx = 48 + 45 + i*42
            d.ellipse([cx-r, y+bh//2-r, cx+r, y+bh//2+r], fill=(160,160,165))
    # input bar
    d.rectangle([0, 1720, W, H], fill=(28,28,30))
    d.rounded_rectangle([130, 1762, 920, 1852], radius=45, outline=(90,90,96), width=3)
    d.text((168, 1807), "iMessage", font=font, fill=(142,142,147), anchor="lm")
    d.ellipse([945, 1762, 1035, 1852], fill=(10,132,255))
    d.text((990, 1807), "↑", font=font_name, fill="white", anchor="mm")
    d.text((70, 1807), "+", font=ImageFont.truetype(F, 70), fill=(160,160,165), anchor="mm")
    # redraw header + input over scrolled bubbles
    d.rectangle([0,0,W,210],fill=(28,28,30))
    d.ellipse([440,28,540,128],fill=(90,90,96))
    d.text((490,78),"J",font=font_name,fill="white",anchor="mm")
    d.text((W//2,168),"Jake  \u203a",font=font_s,fill=(220,220,220),anchor="mm")
    d.text((60,78),"\u2039",font=ImageFont.truetype(F,90),fill=(10,132,255),anchor="mm")
    d.text((W-48,78),"@peak land",font=font_s,fill=(180,180,180),anchor="rm")
    d.rectangle([0,1720,W,H],fill=(28,28,30))
    d.rounded_rectangle([130,1762,920,1852],radius=45,outline=(90,90,96),width=3)
    d.text((168,1807),"iMessage",font=font,fill=(142,142,147),anchor="lm")
    d.ellipse([945,1762,1035,1852],fill=(10,132,255))
    d.text((990,1807),"\u2191",font=font_name,fill="white",anchor="mm")
    d.text((70,1807),"+",font=ImageFont.truetype(F,70),fill=(160,160,165),anchor="mm")
    img.save(path)
    return path

kokoro = Kokoro(os.path.expanduser("~/.models/kokoro/kokoro-v1.0.int8.onnx"),
                os.path.expanduser("~/.models/kokoro/voices-v1.0.bin"))
VOICES = {"jake": ("am_michael", 1.02, 0.94), "me": ("am_puck", 1.06, 1.08)}
messages, seg_files, total = [], [], 0.0
for i, (sp, msgs, vo, pad, sfx) in enumerate(BEATS, 1):
    if sp in ("jake", "me"):
        messages += [(sp, m) for m in msgs]
    png = ASSETS / f"40_chat_{i:02d}.png"
    render(messages, typing=(sp == "typing"), path=png)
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
    else:
        wired = HERE / f"beat{i}_vo.wav"
        subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i","anullsrc=r=48000:cl=mono",
                        "-t","0.1",str(wired)], check=True)
    dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
                                         "-of","csv=p=0",str(wired)]))
    seg_dur = dur + pad
    total += seg_dur
    seg = HERE / f"seg{i}.mp4"
    fc = (f"[1:a]apad=whole_dur={seg_dur:.3f}[vo];"
          f"[2:a]aresample=48000,volume=0.35[sfx];"
          f"[vo][sfx]amix=inputs=2:duration=first:normalize=0[a]")
    subprocess.run(["ffmpeg","-y","-v","error","-loop","1","-i",str(png),
                    "-i",str(wired),"-i",str(REPO/"assets/sfx_real"/sfx),
                    "-filter_complex",fc,"-map","0:v","-map","[a]",
                    "-t",f"{seg_dur:.3f}","-r","30","-c:v","libx264","-crf","17",
                    "-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",
                    "-ar","48000",str(seg)], check=True)
    seg_files.append(seg)
    print(i, sp, f"{seg_dur:.2f}s", msgs)
print(f"TOTAL {total:.1f}s")
(HERE/"concat.txt").write_text("".join(f"file '{p.name}'\n" for p in seg_files))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(HERE/"concat.txt"),
                "-c","copy",str(HERE/"joined.mp4")], check=True)
final = HERE / "40_real_texting.mp4"
fc = (f"[1:a]atrim=0:{total:.2f},volume=1.0,afade=t=out:st={max(0,total-1.5):.2f}:d=1.5[bgm];"
      "[0:a]volume=0.85[voice];[voice][bgm]amix=inputs=2:duration=first:normalize=0[mix];"
      "[mix]loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.80:level=disabled:attack=3:release=40[aout]")
subprocess.run(["ffmpeg","-y","-v","error","-i",str(HERE/"joined.mp4"),
                "-stream_loop","-1","-i",str(REPO/"assets/bgm/scheming_weasel_faster.mp3"),
                "-filter_complex",fc,"-map","0:v","-map","[aout]",
                "-c:v","libx264","-crf","17","-preset","fast","-pix_fmt","yuv420p",
                "-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",
                str(final)], check=True)
for k, t in enumerate([total*f for f in (0.03,0.22,0.42,0.58,0.78,0.95)]):
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(t),"-i",str(final),
                    "-frames:v","1",str(HERE/f"qa_{k}.jpg")], check=True)
sheet = Image.new("RGB",(3*270,2*480),"white")
for k in range(6):
    im = Image.open(HERE/f"qa_{k}.jpg").convert("RGB"); im.thumbnail((270,480))
    sheet.paste(im,((k%3)*270,(k//3)*480))
sheet.save(HERE/"qa_sheet.jpg",quality=85)
print("DONE", final, f"{total:.1f}s")
