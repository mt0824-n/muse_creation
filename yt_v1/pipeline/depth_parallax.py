"""CPU-only 2.5D monocular depth parallax generator using Depth Anything V2 Small (Apache-2.0).

Uses the quantized INT8 ONNX model cached at:
  /home/antigravity/.models/depth-anything-v2-small/model_int8.onnx

Note: Only Depth-Anything-V2-Small is Apache-2.0 (Base/Large/Giant are CC-BY-NC-4.0).
"""

from __future__ import annotations

import math
import os
import subprocess
from pathlib import Path
from typing import Literal

import numpy as np
import onnxruntime as ort
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

MODEL_PATH = Path.home() / ".models" / "depth-anything-v2-small" / "model_int8.onnx"
DEFAULT_DEPTH_DIR = Path(os.environ.get("YT_PROJECT_DIR", str(Path(__file__).resolve().parent.parent))) / "assets" / "depth"

IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

_SESSION: ort.InferenceSession | None = None


def get_session() -> ort.InferenceSession:
    global _SESSION
    if _SESSION is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Depth Anything V2 Small model missing at {MODEL_PATH}"
            )
        _SESSION = ort.InferenceSession(
            str(MODEL_PATH), providers=["CPUExecutionProvider"]
        )
    return _SESSION


def estimate_depth(
    image_path: Path,
    out_depth_path: Path | None = None,
    max_side: int = 518,
    smooth_sigma: float = 2.5,
) -> np.ndarray:
    """Compute normalized relative inverse depth [0=far, 1=near] matching image aspect ratio.

    Caches a 16-bit grayscale PNG when `out_depth_path` is provided (or in DEFAULT_DEPTH_DIR).
    """
    if out_depth_path is None:
        DEFAULT_DEPTH_DIR.mkdir(parents=True, exist_ok=True)
        out_depth_path = DEFAULT_DEPTH_DIR / f"{image_path.stem}_depth.png"

    with Image.open(image_path) as im:
        rgb = im.convert("RGB")
        orig_w, orig_h = rgb.size

    if out_depth_path.exists() and out_depth_path.stat().st_size > 1000:
        with Image.open(out_depth_path) as dm:
            arr = np.asarray(dm, dtype=np.float32)
            if arr.max() > 1.0:
                arr /= 65535.0 if arr.max() > 255.0 else 255.0
            if dm.size == (orig_w, orig_h):
                return arr

    # Choose inference dims that are multiples of 14 while preserving aspect ratio
    scale = max_side / max(orig_w, orig_h)
    inf_w = max(14, int(round((orig_w * scale) / 14.0)) * 14)
    inf_h = max(14, int(round((orig_h * scale) / 14.0)) * 14)

    resized = rgb.resize((inf_w, inf_h), Image.Resampling.BICUBIC)
    x = np.asarray(resized, dtype=np.float32) / 255.0
    x = (x - IMAGENET_MEAN) / IMAGENET_STD
    x = np.transpose(x, (2, 0, 1))[None, ...].astype(np.float32)

    sess = get_session()
    in_name = sess.get_inputs()[0].name
    raw = sess.run(None, {in_name: x})[0].squeeze().astype(np.float32)

    # Normalize robustly (2nd–98th percentile avoids sky/pixel outliers)
    lo, hi = np.percentile(raw, [2.0, 98.0])
    denom = max(1e-5, float(hi - lo))
    norm = np.clip((raw - lo) / denom, 0.0, 1.0)

    # Upsample to original resolution and lightly smooth to suppress rubber tearing at edges
    d_img = Image.fromarray((norm * 65535.0).astype(np.uint16))
    d_full = d_img.resize((orig_w, orig_h), Image.Resampling.BICUBIC)
    depth = np.asarray(d_full, dtype=np.float32) / 65535.0
    if smooth_sigma > 0:
        depth = gaussian_filter(depth, sigma=smooth_sigma)
        depth = np.clip(depth, 0.0, 1.0)

    out_depth_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((depth * 65535.0).astype(np.uint16)).save(
        out_depth_path
    )
    return depth


def _cover_crop(img: np.ndarray, target_w: int, target_h: int) -> np.ndarray:
    h, w = img.shape[:2]
    scale = max(target_w / w, target_h / h)
    nw, nh = int(math.ceil(w * scale)), int(math.ceil(h * scale))
    if img.ndim == 3:
        pil = Image.fromarray(img).resize((nw, nh), Image.Resampling.LANCZOS)
    else:
        pil = Image.fromarray((img * 65535.0).astype(np.uint16)).resize(
            (nw, nh), Image.Resampling.BICUBIC
        )
    arr = np.asarray(pil)
    if img.ndim == 2:
        arr = arr.astype(np.float32) / 65535.0
    x0 = max(0, (nw - target_w) // 2)
    y0 = max(0, (nh - target_h) // 2)
    return arr[y0 : y0 + target_h, x0 : x0 + target_w]


def render_parallax_clip(
    image_path: Path,
    out_mp4: Path,
    duration_s: float = 4.0,
    width: int = 1920,
    height: int = 1080,
    fps: int = 30,
    motion: Literal["slider_right", "slider_left", "orbit_arc", "tilt_up"] = "slider_right",
    strength: float = 0.013,
    depth_path: Path | None = None,
    overscan: float = 1.05,
) -> dict[str, object]:
    """Render a smooth 2.5D depth-parallax dolly clip directly to H.264 MP4 via FFmpeg pipe.

    Replaces repetitive flat zoompan with lateral slider/arc parallax driven by monocular depth.
    """
    depth_raw = estimate_depth(image_path, out_depth_path=depth_path)
    with Image.open(image_path) as im:
        rgb_raw = np.asarray(im.convert("RGB"), dtype=np.uint8)

    # Overscan slightly so shifted borders never reveal mirrored/black edges
    ow = int(round(width * overscan))
    oh = int(round(height * overscan))
    rgb = _cover_crop(rgb_raw, ow, oh).astype(np.float32)
    depth = _cover_crop(depth_raw, ow, oh).astype(np.float32)
    # Center depth around mid-plane (0.45) and smooth generously to avoid edge folding/ghosting
    disp_map = gaussian_filter(depth - 0.45, sigma=18.0)

    n_frames = max(1, int(round(duration_s * fps)))
    cx0 = (ow - width) * 0.5
    cy0 = (oh - height) * 0.5
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    base_x = xx + cx0
    base_y = yy + cy0
    # Crop disp_map once at base coordinates (fast approximation with crisp foreground separation)
    d_base = map_coordinates(disp_map, [base_y, base_x], order=1, mode="nearest")
    amp_x = width * strength
    amp_y = height * strength * 0.65

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{height}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for i in range(n_frames):
            t = i / max(1, n_frames - 1)
            # Cosine ease in/out for silky slider motion
            e = 0.5 - 0.5 * math.cos(math.pi * t)
            if motion == "slider_right":
                sx = (e - 0.5) * 2.0 * amp_x
                sy = math.sin(math.pi * t) * amp_y * 0.12
            elif motion == "slider_left":
                sx = (0.5 - e) * 2.0 * amp_x
                sy = math.sin(math.pi * t) * amp_y * 0.12
            elif motion == "orbit_arc":
                ang = (e - 0.5) * math.pi * 0.85
                sx = math.sin(ang) * amp_x * 1.15
                sy = (1.0 - math.cos(ang)) * amp_y * 0.55
            else:  # tilt_up
                sx = math.sin(math.pi * t) * amp_x * 0.25
                sy = (0.5 - e) * 2.0 * amp_y

            # Foreground shifts more than background (natural camera parallax)
            src_x = np.clip(base_x + sx * d_base + sx * 0.18, 0.0, ow - 1.001)
            src_y = np.clip(base_y + sy * d_base + sy * 0.18, 0.0, oh - 1.001)

            frame = np.empty((height, width, 3), dtype=np.uint8)
            for c in range(3):
                frame[..., c] = np.clip(
                    map_coordinates(rgb[..., c], [src_y, src_x], order=1, mode="nearest"),
                    0,
                    255,
                ).astype(np.uint8)
            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg failed encoding {out_mp4} (exit {ret})")

    return {
        "out_mp4": str(out_mp4),
        "depth_png": str(depth_path or (DEFAULT_DEPTH_DIR / f"{image_path.stem}_depth.png")),
        "frames": n_frames,
        "duration_s": round(n_frames / fps, 3),
        "motion": motion,
    }


if __name__ == "__main__":
    import argparse, json

    ap = argparse.ArgumentParser(description="Generate Depth Anything V2 Small map + 2.5D parallax clip.")
    ap.add_argument("image", type=Path)
    ap.add_argument("--out", type=Path, default=None, help="Output MP4 path (omit to only build depth PNG).")
    ap.add_argument("--depth-out", type=Path, default=None)
    ap.add_argument("--duration", type=float, default=4.0)
    ap.add_argument("--motion", choices=["slider_right", "slider_left", "orbit_arc", "tilt_up"], default="slider_right")
    ap.add_argument("--strength", type=float, default=0.013)
    args = ap.parse_args()

    if args.out is None:
        d = estimate_depth(args.image, out_depth_path=args.depth_out)
        print(json.dumps({"shape": list(d.shape), "min": float(d.min()), "max": float(d.max())}))
    else:
        info = render_parallax_clip(
            args.image,
            args.out,
            duration_s=args.duration,
            motion=args.motion,
            strength=args.strength,
            depth_path=args.depth_out,
        )
        print(json.dumps(info, indent=2))
