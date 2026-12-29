"""Build the 45-second v4 showcase soundtrack: multi-voice Kokoro-82M + real Mixkit SFX + 4-frame hard-mutes."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.io import wavfile

ROOT = Path("/home/antigravity/top10_memes_2026")
sys.path.insert(0, str(ROOT))

import audio_v4
from build_audio import make_bgm_bed

OUT_DIR = ROOT / "assets" / "v4_showcase"
PUBLIC_DIR = ROOT / "remotion_v4" / "public"
SR = audio_v4.SR
TARGET_DUR_S = 45.0

LINES = [
    {
        "id": "00_hook",
        "scene": "hook",
        "role": "host_hook",
        "text": "2026 broke the internet. A billionaire panicked over a burger, Google thought a newborn could type, and one tiny monkey made everyone cry.",
        "lead_s": 0.25,
        "gap_after_s": 0.45,
    },
    {
        "id": "01_mcnibble_setup",
        "scene": "mcnibble",
        "role": "official_dry",
        "text": "Exhibit A: corporate executives trying to look relatable online. Instead of eating it like a normal human...",
        "lead_s": 0.15,
        "gap_after_s": 0.32,  # holds dead air before punchline
    },
    {
        "id": "02_mcnibble_punch",
        "scene": "mcnibble_punch",
        "role": "host_deadpan",
        "text": "He called it a... product.",
        "lead_s": 0.10,
        "gap_after_s": 0.55,
    },
    {
        "id": "03_google_setup",
        "scene": "google",
        "role": "host_story",
        "text": "Then the internet convinced Google's AI it was talking to a newborn.",
        "lead_s": 0.15,
        "gap_after_s": 0.35,
    },
    {
        "id": "04_google_ai",
        "scene": "google_ai",
        "role": "ai_voice",
        "text": "Welcome to the world! It is amazing you can already type so well!",
        "lead_s": 0.12,
        "gap_after_s": 0.50,
    },
    {
        "id": "05_huss_stat",
        "scene": "huss",
        "role": "host_hook",
        "text": "By December, one Roblox basketball sound crossed 106 million plays.",
        "lead_s": 0.18,
        "gap_after_s": 0.55,
    },
    {
        "id": "06_punch_tribute",
        "scene": "punch",
        "role": "host_warm",
        "text": "Yet the biggest meme of 2026 wasn't brainrot. It was a tiny monkey who just needed a hug.",
        "lead_s": 0.45,
        "gap_after_s": 1.20,
    },
]


def slice_sfx(clip: np.ndarray, start_ms: float, dur_ms: float) -> np.ndarray:
    s = max(0, int(round((start_ms / 1000.0) * SR)))
    n = max(1, int(round((dur_ms / 1000.0) * SR)))
    seg = clip[s : s + n].copy()
    fi = min(len(seg) // 4, int(0.015 * SR))
    fo = min(len(seg) // 3, int(0.040 * SR))
    if fi > 1:
        seg[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        seg[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return seg


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    sfx_lib, sfx_meta = audio_v4.load_real_sfx()

    vo_chunks: list[np.ndarray] = []
    timings: list[dict[str, Any]] = []
    all_words: list[dict[str, Any]] = []
    cursor_s = 0.0

    for item in LINES:
        wav_path = OUT_DIR / f"{item['id']}.wav"
        wjson_path = OUT_DIR / f"{item['id']}.words.json"
        profile = audio_v4.PROFILES[item["role"]]
        if wav_path.exists() and wjson_path.exists():
            sr, data = wavfile.read(wav_path)
            assert sr == SR
            arr = data.astype(np.float32)
            words = json.loads(wjson_path.read_text())
        else:
            print(f"Synthesizing {item['id']} ({profile.role} / {profile.kokoro_voice})...")
            arr, words = audio_v4.synthesize_line_kokoro(item["text"], profile, wav_path)
            wjson_path.write_text(json.dumps(words, indent=2))

        lead_n = int(round(item["lead_s"] * SR))
        gap_n = int(round(item["gap_after_s"] * SR))
        vo_chunks.append(np.zeros((lead_n, 2), dtype=np.float32))
        speech_start_s = cursor_s + item["lead_s"]
        vo_chunks.append(arr)
        speech_end_s = speech_start_s + len(arr) / SR
        vo_chunks.append(np.zeros((gap_n, 2), dtype=np.float32))
        end_s = speech_end_s + item["gap_after_s"]

        for w in words:
            all_words.append(
                {
                    "line_id": item["id"],
                    "scene": item["scene"],
                    "role": item["role"],
                    "word": w["word"],
                    "start_s": round(speech_start_s + float(w["start_ms"]) / 1000.0, 3),
                    "end_s": round(speech_start_s + float(w["end_ms"]) / 1000.0, 3),
                }
            )

        timings.append(
            {
                **item,
                "start_s": round(cursor_s, 3),
                "speech_start_s": round(speech_start_s, 3),
                "speech_end_s": round(speech_end_s, 3),
                "end_s": round(end_s, 3),
                "duration_s": round(end_s - cursor_s, 3),
            }
        )
        cursor_s = end_s

    total_s = max(TARGET_DUR_S, round(cursor_s, 3))
    print(f"Natural speech timeline: {cursor_s:.2f}s -> showcase canvas: {total_s:.2f}s")
    if cursor_s < total_s:
        vo_chunks.append(np.zeros((int(round((total_s - cursor_s) * SR)), 2), dtype=np.float32))
    full_vo = np.vstack(vo_chunks).astype(np.float32)
    total_samples = len(full_vo)
    total_s = total_samples / SR

    tmap = {x["id"]: x for x in timings}
    # Compute 5 macro scene boundaries
    scenes = {
        "hook":     {"start_s": 0.0, "end_s": tmap["01_mcnibble_setup"]["start_s"]},
        "mcnibble": {"start_s": tmap["01_mcnibble_setup"]["start_s"], "end_s": tmap["03_google_setup"]["start_s"]},
        "google":   {"start_s": tmap["03_google_setup"]["start_s"], "end_s": tmap["05_huss_stat"]["start_s"]},
        "huss":     {"start_s": tmap["05_huss_stat"]["start_s"], "end_s": tmap["06_punch_tribute"]["start_s"]},
        "punch":    {"start_s": tmap["06_punch_tribute"]["start_s"], "end_s": total_s},
    }

    # Find exact "product" word timestamp for the comedic slam
    product_word = next(
        (w for w in all_words if w["line_id"] == "02_mcnibble_punch" and "product" in w["word"].lower()),
        None,
    )
    product_t = product_word["start_s"] if product_word else tmap["02_mcnibble_punch"]["speech_start_s"] + 0.9

    # Build mood-matched BGM track segmented per scene
    bgm = np.zeros((total_samples, 2), dtype=np.float32)
    scene_moods = [
        ("hook", "hype", 1.0, 201),
        ("mcnibble", "pulse", 0.72, 202),
        ("google", "bouncy", 0.75, 203),
        ("huss", "hype", 0.95, 204),
        ("punch", "piano", 0.85, 205),
    ]
    for sname, mood, gain, seed in scene_moods:
        s0, s1 = scenes[sname]["start_s"], scenes[sname]["end_s"]
        dur = max(0.5, s1 - s0)
        bed = make_bgm_bed(mood, dur, seed=seed)
        fi = min(len(bed) // 4, int(0.18 * SR))
        fo = min(len(bed) // 3, int((1.0 if sname == "punch" else 0.16) * SR))
        if fi > 1:
            bed[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
        if fo > 1:
            bed[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
        i0 = int(round(s0 * SR))
        i1 = min(total_samples, i0 + len(bed))
        bgm[i0:i1] += bed[: i1 - i0] * gain

    # Apply dramatic 4-frame + punchline HARD-MUTE before "product" and brief strip before Punch tribute!
    mute_pre_product = (product_t - 0.36, product_t + 0.02)  # dead silence leading into "PRODUCT"
    mute_four_frame_punch = (tmap["02_mcnibble_punch"]["start_s"] - (4.0 / 30.0), tmap["02_mcnibble_punch"]["start_s"])
    mute_pre_tribute = (scenes["punch"]["start_s"] - 0.20, scenes["punch"]["start_s"] + 0.05)
    bgm = audio_v4.apply_bgm_hard_mutes(
        bgm, [mute_four_frame_punch, mute_pre_product, mute_pre_tribute], fade_ms=10.0
    )

    # Layer peak-aligned real Mixkit foley SFX
    sfx = np.zeros((total_samples, 2), dtype=np.float32)

    def hit(name: str, t_s: float, gain: float = 0.55, phone_click: bool = False) -> None:
        audio_v4.mix_sfx_peak_aligned(
            sfx,
            sfx_lib[name],
            t_s,
            peak_offset_ms=sfx_meta[name]["peak_offset_ms"],
            gain=gain,
            layer_phone_transient=phone_click,
            click_clip=sfx_lib["ui_click"],
        )

    # Hook: rapid flash cuts + riser into title slam
    hit("whoosh_fast", 0.12, 0.45)
    hit("camera_shutter", 1.55, 0.38)
    hit("swipe_short", 2.95, 0.42)
    hit("camera_shutter", 4.35, 0.38)
    audio_v4.place_riser_before(sfx, sfx_lib["riser_sweep"], hit_time_s=scenes["mcnibble"]["start_s"], dur_s=0.72, gain=0.38)
    hit("impact_cine", scenes["mcnibble"]["start_s"], 0.52, phone_click=True)

    # #9 McNibble: paper slide, red marker circle draw, crisp bite crunch, dead-air bass drop on "PRODUCT"
    m0 = scenes["mcnibble"]["start_s"]
    hit("paper_move", m0 + 0.85, 0.42)
    hit("marker_line", m0 + 2.10, 0.48)
    crunch_short = slice_sfx(sfx_lib["crunch_bite"], 1420.0, 420.0)
    audio_v4.mix_sfx_peak_aligned(sfx, crunch_short, m0 + 3.55, peak_offset_ms=170.0, gain=0.45)
    hit("flip_whoosh", tmap["02_mcnibble_punch"]["start_s"], 0.34)
    hit("bass_hit_short", product_t + 0.04, 0.68, phone_click=True)

    # #4 Google Search UI: swipe in, alternating typewriter keys for "hi, I was just born", click, AI sparkle pop
    g0 = scenes["google"]["start_s"]
    hit("swoosh_small", g0, 0.46)
    typing_query = "hi, I was just born"
    type_start_s = g0 + 0.70
    type_step_s = 0.095
    for idx, ch in enumerate(typing_query):
        if ch == " ":
            continue
        kname = "typekey_hard" if idx % 2 == 0 else "typekey_soft"
        audio_v4.mix_sfx_peak_aligned(
            sfx,
            sfx_lib[kname],
            type_start_s + idx * type_step_s,
            peak_offset_ms=sfx_meta[kname]["peak_offset_ms"],
            gain=0.26,
        )
    search_click_s = type_start_s + len(typing_query) * type_step_s + 0.25
    hit("ui_click", search_click_s, 0.48)
    ai_card_s = tmap["04_google_ai"]["speech_start_s"] - 0.14
    hit("ui_pop_dry", ai_card_s, 0.46)
    hit("sparkle", ai_card_s + 0.10, 0.36)

    # #2 Huss stat bar: snap transition + rising bubble pops on 36M & 106M milestones
    h0 = scenes["huss"]["start_s"]
    hit("transition_snap", h0, 0.50)
    hit("bubble_pop", h0 + 1.15, 0.40)
    hit("bubble_pop", h0 + 2.35, 0.48)

    # #1 Punch tribute: gentle crystal chime after brief quiet breath
    p0 = scenes["punch"]["start_s"]
    hit("chime_crystal", p0 + 0.08, 0.34)

    vo_wav = OUT_DIR / "vo.wav"
    bgm_wav = OUT_DIR / "bgm.wav"
    sfx_wav = OUT_DIR / "sfx.wav"
    master_wav = OUT_DIR / "master_showcase_v4.wav"
    wavfile.write(vo_wav, SR, np.clip(full_vo, -1.0, 1.0).astype(np.float32))
    wavfile.write(bgm_wav, SR, np.clip(bgm, -1.0, 1.0).astype(np.float32))
    wavfile.write(sfx_wav, SR, np.clip(sfx, -1.0, 1.0).astype(np.float32))

    audio_v4.sidechain_and_loudnorm(vo_wav, bgm_wav, sfx_wav, master_wav, bgm_vol=0.72, sfx_vol=0.68)

    # Copy compressed AAC/M4A into Remotion public/ for smooth browser/render loading
    master_m4a = PUBLIC_DIR / "showcase_audio.m4a"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(master_wav),
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
            str(master_m4a),
        ],
        check=True,
    )

    # Check final EBU R128 loudness
    res = subprocess.run(
        ["ffmpeg", "-i", str(master_wav), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    tail = [l.strip() for l in res.stderr.splitlines() if "I:" in l or "Peak:" in l or "LRA:" in l][-3:]
    print("Master audio ebur128:", " | ".join(tail))

    manifest = {
        "fps": 30,
        "width": 1920,
        "height": 1080,
        "total_s": round(total_s, 3),
        "total_frames": int(round(total_s * 30)),
        "product_slam_s": round(product_t, 3),
        "google_type_start_s": round(type_start_s, 3),
        "google_type_step_s": type_step_s,
        "google_search_click_s": round(search_click_s, 3),
        "google_ai_card_s": round(ai_card_s, 3),
        "scenes": scenes,
        "lines": timings,
        "words": all_words,
        "mute_windows": [
            {"start_s": round(mute_four_frame_punch[0], 3), "end_s": round(mute_four_frame_punch[1], 3)},
            {"start_s": round(mute_pre_product[0], 3), "end_s": round(mute_pre_product[1], 3)},
            {"start_s": round(mute_pre_tribute[0], 3), "end_s": round(mute_pre_tribute[1], 3)},
        ],
    }
    (PUBLIC_DIR / "showcase_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps({k: manifest[k] for k in ("total_s", "total_frames", "product_slam_s", "scenes")}, indent=2))


if __name__ == "__main__":
    main()
