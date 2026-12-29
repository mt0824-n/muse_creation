#!/usr/bin/env python3
"""Generate a 2x-supersampled transparent dual-corner watermark PNG (landscape 16:9 or vertical 9:16).
Example:
  python pipeline/make_watermark.py --handle "@peak land" --mode landscape --out assets/watermark_16x9.png
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def find_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    raise FileNotFoundError(f"None of these fonts exist: {candidates}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--handle", default="@peak land", help="Channel watermark text")
    ap.add_argument("--mode", choices=["landscape", "vertical"], default="landscape")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--accent", default="#FFD93D", help="Hex color for peak icon")
    args = ap.parse_args()

    base_w, base_h = (1920, 1080) if args.mode == "landscape" else (1080, 1920)
    S = 2
    W, H = base_w * S, base_h * S
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ac = args.accent.lstrip("#")
    ar, ag, ab = int(ac[0:2], 16), int(ac[2:4], 16), int(ac[4:6], 16)

    font_main = find_font(
        [
            "/usr/share/fonts/opentype/montserrat/Montserrat-Black.otf",
            "remotion_template/public/fonts/Montserrat-Black.otf",
        ],
        20 * S if args.mode == "landscape" else 19 * S,
    )
    font_sub = find_font(
        [
            "/usr/share/fonts/opentype/montserrat/Montserrat-Bold.otf",
            "/usr/share/fonts/opentype/montserrat/Montserrat-Black.otf",
        ],
        17 * S,
    )

    label = args.handle
    bbox = draw.textbbox((0, 0), label, font=font_main)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    icon_w, gap, pad_x, pad_y = 24 * S, 9 * S, 18 * S, 10 * S
    pw = pad_x + icon_w + gap + tw + pad_x
    ph = max(th, 18 * S) + pad_y * 2

    if args.mode == "landscape":
        px, py = W - 48 * S - pw, 42 * S
    else:
        # 9:16 Reels/Shorts/TikTok safe zone (clears top UI + right buttons)
        px, py = 66 * S, 186 * S

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([px, py + 3 * S, px + pw, py + ph + 3 * S], radius=ph // 2, fill=(0, 0, 0, 95))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(6 * S)))
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle(
        [px, py, px + pw, py + ph],
        radius=ph // 2,
        fill=(9, 13, 22, 132),
        outline=(255, 255, 255, 64),
        width=int(1.5 * S),
    )

    ix, iy = px + pad_x, py + ph // 2 + 7 * S
    draw.polygon([(ix + 7 * S, iy), (ix + 16 * S, iy - 13 * S), (ix + 24 * S, iy)], fill=(ar, ag, ab, 155))
    draw.polygon([(ix, iy), (ix + 8 * S, iy - 15 * S), (ix + 17 * S, iy)], fill=(ar, ag, ab, 215))

    draw.text((ix + icon_w + gap, py + (ph - th) // 2 - bbox[1]), label, font=font_main, fill=(255, 255, 255, 200))

    # Secondary anti-crop corner stamp
    sb = draw.textbbox((0, 0), label, font=font_sub)
    sw, sh_h = sb[2] - sb[0], sb[3] - sb[1]
    if args.mode == "landscape":
        sx, sy = W - 44 * S - sw, H - 34 * S - sh_h - sb[1]
    else:
        sx, sy = 72 * S, 1326 * S - sb[1]
    draw.text((sx + 1 * S, sy + 2 * S), label, font=font_sub, fill=(0, 0, 0, 88))
    draw.text((sx, sy), label, font=font_sub, fill=(255, 255, 255, 86))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    img.resize((base_w, base_h), Image.Resampling.LANCZOS).save(args.out)
    print(f"Saved {args.mode} watermark -> {args.out} ({base_w}x{base_h} RGBA)")


if __name__ == "__main__":
    main()
