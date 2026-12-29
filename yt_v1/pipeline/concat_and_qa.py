#!/usr/bin/env python3
"""Lossless chunk concat + optional watermark overlay + ffprobe/ebur128/blank-frame QA."""
from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

import numpy as np


def run_qa(mp4: Path, scan_first_s: float = 30.0) -> None:
    print(f"=== FFPROBE: {mp4.name} ===")
    for sel, entries in [
        ("v:0", "codec_name,width,height,pix_fmt,r_frame_rate,nb_frames,bit_rate"),
        ("a:0", "codec_name,sample_rate,channels,bit_rate"),
    ]:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries", f"stream={entries}", "-of", "default=noprint_wrappers=1", str(mp4)],
            text=True,
        ).strip()
        print(out)
    fmt = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration,size,bit_rate", "-of", "default=noprint_wrappers=1", str(mp4)],
        text=True,
    ).strip()
    print(fmt)

    print("=== EBUR128 ===")
    res = subprocess.run(
        ["ffmpeg", "-i", str(mp4), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    )
    print("\n".join(res.stderr.strip().splitlines()[-12:]))

    print(f"=== BLANK-FRAME SCAN (first {scan_first_s:.0f}s @ 2 fps) ===")
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-t", str(scan_first_s), "-i", str(mp4), "-vf", "fps=2,scale=160:90,format=gray", "-f", "rawvideo", "-"]
    )
    frs = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 90, 160)
    low = [(i * 0.5, float(fr.mean()), float(fr.std())) for i, fr in enumerate(frs) if fr.mean() < 24 or fr.std() < 18]
    print(f"Scanned {len(frs)} frames | min_mean={frs.mean(axis=(1,2)).min():.1f} | min_std={frs.std(axis=(1,2)).min():.1f} | low_hits={low}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunks", nargs="+", type=Path, help="Ordered chunk MP4s to concatenate")
    ap.add_argument("--audio", type=Path, help="Mastered 48 kHz AAC/M4A track")
    ap.add_argument("--watermark", type=Path, help="Optional RGBA watermark PNG matching canvas size")
    ap.add_argument("--fade-out-s", type=float, default=1.0, help="Watermark fade-out tail (seconds)")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--qa-only", action="store_true", help="Only run QA on --out")
    args = ap.parse_args()

    if args.qa_only:
        run_qa(args.out)
        return

    assert args.chunks and args.audio, "--chunks and --audio are required unless --qa-only is set"
    args.out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=True) as cf, tempfile.NamedTemporaryFile(suffix=".mp4", delete=True) as clean_tmp:
        for c in args.chunks:
            cf.write(f"file '{c.resolve()}'\n")
        cf.flush()
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", cf.name, "-c:v", "copy", clean_tmp.name], check=True)

        if args.watermark:
            dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clean_tmp.name], text=True).strip())
            st = max(0.0, dur - args.fade_out_s)
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", clean_tmp.name,
                    "-loop", "1", "-framerate", "30", "-i", str(args.watermark),
                    "-i", str(args.audio),
                    "-filter_complex", f"[1:v]format=rgba,fade=t=out:st={st:.3f}:d={args.fade_out_s:.3f}:alpha=1[wm];[0:v][wm]overlay=0:0:shortest=1,format=yuv420p[v]",
                    "-map", "[v]", "-map", "2:a:0",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-shortest", "-movflags", "+faststart",
                    str(args.out),
                ],
                check=True,
            )
        else:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", clean_tmp.name, "-i", str(args.audio),
                    "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart",
                    str(args.out),
                ],
                check=True,
            )

    run_qa(args.out)


if __name__ == "__main__":
    main()
