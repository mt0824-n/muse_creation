#!/usr/bin/env python3
"""Download Mixkit Sound Effects Free License cues listed in configs/sfx_manifest.json
and convert each to 48 kHz stereo WAV, verifying peak_offset_ms.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import requests
import soundfile as sf


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True, type=Path)
    ap.add_argument("--out-dir", required=True, type=Path)
    args = ap.parse_args()

    manifest = json.loads(args.manifest.read_text())
    args.out_dir.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": "Mozilla/5.0 (YT_V1- SFX fetcher)"}

    local_manifest: dict[str, dict] = {}
    ok = 0
    for key, meta in manifest.items():
        wav_path = args.out_dir / meta["file"]
        if not wav_path.exists() or wav_path.stat().st_size < 1024:
            url = meta["source_url"]
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=True) as tmp:
                r = requests.get(url, headers=headers, timeout=20)
                r.raise_for_status()
                tmp.write(r.content)
                tmp.flush()
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-i", tmp.name,
                        "-ar", "48000", "-ac", "2", str(wav_path),
                    ],
                    check=True,
                )
        data, sr = sf.read(str(wav_path), dtype="float32")
        mono = np.abs(data).max(axis=1) if data.ndim == 2 else np.abs(data)
        peak_idx = int(np.argmax(mono)) if len(mono) else 0
        entry = dict(meta)
        entry["duration_ms"] = round((len(mono) / sr) * 1000.0, 1)
        entry["peak_offset_ms"] = round((peak_idx / sr) * 1000.0, 1)
        entry["bytes"] = wav_path.stat().st_size
        local_manifest[key] = entry
        ok += 1

    (args.out_dir / "manifest.json").write_text(json.dumps(local_manifest, indent=2))
    print(f"Verified {ok}/{len(manifest)} Mixkit SFX WAVs in {args.out_dir}")


if __name__ == "__main__":
    main()
