"""Build 45.0s 9:16 Teaser Reel Audio (1080x1920 @ 30fps = 1350 frames).
STRICTLY SPOILER-FREE for #1.
Centers on the emotional deep-voice British broadcast sign-off (bm_lewis, 90.6 Hz):
  'And with that, the 2026 season comes to an end. Goodnight.'
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from scipy import signal

ROOT = Path("/home/antigravity/top10_memes_2026")
sys.path.insert(0, str(ROOT))

import audio_v4
from build_finale_outro_audio import make_cinematic_finale_score, resample_to_48k_stereo, trim_silence
from full_v4_audio import align_verbatim_words

OUT_DIR = ROOT / "assets" / "audio_reel_45s"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PUBLIC_DIR = ROOT / "remotion_v4" / "public"
SR = 48000
TARGET_S = 45.0
TARGET_FRAMES = 1350
TOTAL_SAMP = TARGET_S * SR  # 2,160,000 samples exact
TOTAL_SAMP = int(TOTAL_SAMP)

KOKORO_MODEL = "/home/antigravity/.models/kokoro/kokoro-v1.0.int8.onnx"
KOKORO_VOICES = "/home/antigravity/.models/kokoro/voices-v1.0.bin"


def make_hype_pulse_bed(dur_s: float) -> np.ndarray:
    """Clean, subtle original royalty-free pulse bed for the fast opening showcase (0..22s)."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float32) / SR
    bpm = 122.0
    beat_s = 60.0 / bpm
    beat_phase = (t % beat_s) / beat_s
    # Soft sub-kick pulse + gentle airy pluck pad (no Content ID)
    kick = np.sin(2 * np.pi * (46.0 + 95.0 * np.exp(-beat_phase * 22.0)) * beat_phase * beat_s) * np.exp(-beat_phase * 11.0) * 0.24
    chords = [(0.0, [220.0, 261.63, 329.63]), (4.0, [174.61, 220.0, 261.63]), (8.0, [196.0, 246.94, 293.66]), (12.0, [130.81, 196.0, 261.63])]
    pad_l = np.zeros(n, dtype=np.float32)
    pad_r = np.zeros(n, dtype=np.float32)
    for off, freqs in chords:
        for rep in (0.0, 16.0):
            st = off + rep
            if st >= dur_s:
                continue
            s0 = int(round(st * SR))
            ln = min(int(round(4.1 * SR)), n - s0)
            tc = np.arange(ln, dtype=np.float32) / SR
            env = np.minimum(1.0, tc / 0.18) * np.exp(-np.maximum(0.0, tc - 3.6) * 4.0)
            side = 0.55 + 0.45 * np.clip(beat_phase[s0:s0+ln] * 2.5, 0.0, 1.0)
            for fi, fr in enumerate(freqs):
                pad_l[s0:s0+ln] += np.sin(2 * np.pi * fr * (1 - 0.002 * (fi + 1)) * tc) * env * side * 0.055
                pad_r[s0:s0+ln] += np.sin(2 * np.pi * fr * (1 + 0.002 * (fi + 1)) * tc) * env * side * 0.055
    sos = signal.butter(3, 1900, btype="low", fs=SR, output="sos")
    pad_l = signal.sosfiltfilt(sos, pad_l).astype(np.float32)
    pad_r = signal.sosfiltfilt(sos, pad_r).astype(np.float32)
    st = np.stack([kick + pad_l, kick + pad_r], axis=1)
    fo = int(0.8 * SR)
    st[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    pk = float(np.max(np.abs(st))) + 1e-6
    return (st / pk * 0.48).astype(np.float32)


def make_soft_outro_pad(dur_s: float) -> np.ndarray:
    """Gentle warm hanging chord bed under #1 mystery cliffhanger (32..45s)."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float32) / SR
    left = np.zeros(n, dtype=np.float32)
    right = np.zeros(n, dtype=np.float32)
    freqs = [65.41, 130.81, 196.00, 261.63, 293.66, 329.63]  # Cadd9 emotional resolve
    for fi, fr in enumerate(freqs):
        det = 0.0025 * (1 if fi % 2 == 0 else -1)
        left += np.sin(2 * np.pi * fr * (1 - det) * t) * (0.07 if fi == 0 else 0.042)
        right += np.sin(2 * np.pi * fr * (1 + det) * t) * (0.07 if fi == 0 else 0.042)
    # Soft heartbeat thump every 1.1s for suspense on #1 reveal tease
    hb_p = (t % 1.15)
    hb = np.sin(2 * np.pi * 52.0 * hb_p) * np.exp(-hb_p * 18.0) * 0.14
    left += hb
    right += hb
    sos = signal.butter(3, 1400, btype="low", fs=SR, output="sos")
    left = signal.sosfiltfilt(sos, left).astype(np.float32)
    right = signal.sosfiltfilt(sos, right).astype(np.float32)
    st = np.stack([left, right], axis=1)
    fi = int(1.0 * SR)
    fo = int(1.8 * SR)
    st[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    st[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    pk = float(np.max(np.abs(st))) + 1e-6
    return (st / pk * 0.36).astype(np.float32)


def whisper_words_for_wav(wav_path: Path) -> list[dict[str, Any]]:
    from faster_whisper import WhisperModel
    if not hasattr(whisper_words_for_wav, "_model"):
        whisper_words_for_wav._model = WhisperModel("tiny.en", device="cpu", compute_type="int8")
    data, sr_in = sf.read(str(wav_path), dtype="float32")
    if data.ndim == 2:
        data = data.mean(axis=1)
    if sr_in != 16000:
        data = signal.resample_poly(data, 16000, sr_in).astype(np.float32)
    segs, _ = whisper_words_for_wav._model.transcribe(data, word_timestamps=True, vad_filter=False)
    out = []
    for seg in segs:
        for w in (seg.words or []):
            out.append({"word": w.word.strip(), "start_ms": float(w.start * 1000.0), "end_ms": float(w.end * 1000.0)})
    return out


def synth_host(kokoro: Kokoro, key: str, text: str, speed: float = 1.12) -> tuple[np.ndarray, list[dict[str, Any]]]:
    wp = OUT_DIR / f"{key}.wav"
    jp = OUT_DIR / f"{key}.words.json"
    if wp.exists() and jp.exists():
        arr, sr = sf.read(str(wp))
        return resample_to_48k_stereo(arr, sr), json.loads(jp.read_text())
    samples, sr = kokoro.create(text, voice="am_michael", speed=speed, lang="en-us")
    st = trim_silence(resample_to_48k_stereo(samples, sr), thresh=0.008, pad_ms=45.0)
    sf.write(str(wp), st, SR)
    raw_w = whisper_words_for_wav(wp)
    aligned = align_verbatim_words(text, raw_w, (len(st) / SR) * 1000.0)
    jp.write_text(json.dumps(aligned))
    return st, aligned


def main() -> None:
    kokoro = Kokoro(KOKORO_MODEL, KOKORO_VOICES)
    sfx_lib, sfx_meta = audio_v4.load_real_sfx()

    # Strictly spoiler-free #1 script!
    lines = [
        ("l1_hook", "2026 wasn't even a real year.", 1.14),
        ("l2_mcnibble", "A billionaire CEO looked terrified of his own burger.", 1.12),
        ("l3_max_20", "Maxxing hit the dictionary, and a director was only twenty.", 1.14),
        ("l4_viking", "Fans rowed a Viking ship right through Times Square.", 1.14),
        ("l5_ai", "Google's AI congratulated a literal newborn baby.", 1.13),
        ("l6_gucci_huss", "Gucci Morty stole aura, and a Roblox kid hit 106 million plays.", 1.13),
        ("l7_mystery", "And number one? Not a joke, not AI—and the ending made everyone cry.", 1.02),
        ("l8_cta", "Watch the full Top 10 on Peak Land.", 1.04),
    ]

    synthed: dict[str, tuple[np.ndarray, list[dict[str, Any]]]] = {}
    for k, txt, spd in lines:
        arr, al = synth_host(kokoro, k, txt, speed=spd)
        synthed[k] = (arr, al)
        print(f"  {k}: dur={len(arr)/SR:.2f}s | {txt}")

    # Load our already-crafted deep British broadcast baritone finale (bm_lewis, 90.6 Hz + warmth EQ + hall reverb)
    fin_dir = ROOT / "assets" / "audio_v4" / "finale"
    def load_fx(name: str) -> tuple[np.ndarray, list[dict[str, Any]]]:
        p = fin_dir / f"{name}_fx.wav"
        arr, sr = sf.read(str(p))
        st = resample_to_48k_stereo(arr, sr)
        raw_p = fin_dir / f"{name}_raw.wav"
        return st, whisper_words_for_wav(raw_p)

    b1_arr, b1_w = load_fx("b1_and_with_that")
    b2_arr, b2_w = load_fx("b2_season_ends")
    b3_arr, b3_w = load_fx("b3_goodnight")

    # Timeline (exact 45.00s):
    vo_track = np.zeros((TOTAL_SAMP, 2), dtype=np.float32)
    bgm_track = np.zeros((TOTAL_SAMP, 2), dtype=np.float32)
    sfx_track = np.zeros((TOTAL_SAMP, 2), dtype=np.float32)
    all_words: list[dict[str, Any]] = []
    beats: dict[str, dict[str, float]] = {}

    def place_vo(key: str, text: str, arr: np.ndarray, words: list[dict[str, Any]], start_s: float, role: str, gain: float = 0.92) -> float:
        s0 = int(round(start_s * SR))
        s1 = min(TOTAL_SAMP, s0 + len(arr))
        vo_track[s0:s1] += arr[: s1 - s0] * gain
        end_s = start_s + (s1 - s0) / SR
        beats[key] = {"start_s": round(start_s, 3), "end_s": round(end_s, 3)}
        # Re-align verbatim text just to be 100% spotless
        clean_w = align_verbatim_words(text, words, (len(arr) / SR) * 1000.0)
        for w in clean_w:
            all_words.append({
                "beat": key,
                "role": role,
                "word": w["word"],
                "start_s": round(start_s + float(w["start_ms"]) / 1000.0, 3),
                "end_s": round(start_s + float(w["end_ms"]) / 1000.0, 3),
            })
        return end_s

    cur = 0.12
    for key, txt, _ in lines[:6]:
        arr, wl = synthed[key]
        cur = place_vo(key, txt, arr, wl, cur, "host_hook", gain=0.92)
        cur += 0.24

    print(f"Showcase ends at {cur:.2f}s (target ~21.5s)")
    # Emotional Breath + Season-End Drop!
    score_start_s = max(21.2, cur + 0.15)
    t_b1 = score_start_s + 0.55
    t_b2 = place_vo("b1_and_with_that", "And with that,", b1_arr, b1_w, t_b1, "finale_voice", gain=0.95) - 0.14
    t_b2_end = place_vo("b2_season_ends", "the 2026 season comes to an end.", b2_arr, b2_w, t_b2, "finale_voice", gain=0.96)
    t_b3 = t_b2_end + 0.52  # dramatic breath!
    t_b3_end = place_vo("b3_goodnight", "Goodnight.", b3_arr, b3_w, t_b3, "finale_voice", gain=0.90)

    # Spoiler-free #1 mystery cliffhanger + CTA ending cleanly by ~44.0s!
    t_m = max(t_b3_end + 0.85, 34.4)
    arr_m, wl_m = synthed["l7_mystery"]
    t_m_end = place_vo("l7_mystery", lines[6][1], arr_m, wl_m, t_m, "host_warm", gain=0.92)
    t_c = t_m_end + 0.28
    arr_c, wl_c = synthed["l8_cta"]
    t_c_end = place_vo("l8_cta", lines[7][1], arr_c, wl_c, t_c, "host_hook", gain=0.95)
    print(f"Finale: score={score_start_s:.2f}s, b1={t_b1:.2f}s, b2={t_b2:.2f}s, b3={t_b3:.2f}s..{t_b3_end:.2f}s | Mystery={t_m:.2f}s | CTA end={t_c_end:.2f}s")
    assert t_c_end <= 44.5, f"Reel overflowed 45s: {t_c_end:.2f}s"

    # --- Layer BGM ---
    def place_bgm(arr: np.ndarray, start_s: float, gain: float = 1.0):
        s0 = int(round(start_s * SR))
        s1 = min(TOTAL_SAMP, s0 + len(arr))
        if s0 < TOTAL_SAMP and s1 > s0:
            bgm_track[s0:s1] += arr[: s1 - s0] * gain

    hype_bed = make_hype_pulse_bed(score_start_s - 0.1)
    place_bgm(hype_bed, 0.0, gain=0.68)

    fin_score = make_cinematic_finale_score(14.35)
    place_bgm(fin_score, score_start_s, gain=0.95)

    outro_pad = make_soft_outro_pad(TARGET_S - (t_b3_end - 0.4))
    place_bgm(outro_pad, t_b3_end - 0.4, gain=0.68)

    # --- Layer Mixkit SFX ---
    def sfx(name: str, ts: float, gain: float, click: bool = False):
        audio_v4.mix_sfx_peak_aligned(
            sfx_track, sfx_lib[name], ts,
            peak_offset_ms=sfx_meta[name]["peak_offset_ms"],
            gain=gain, layer_phone_transient=click, click_clip=sfx_lib["ui_click"],
        )

    sfx("whoosh_fast", 0.06, 0.44)
    sfx("camera_shutter", beats["l2_mcnibble"]["start_s"] - 0.02, 0.36)
    sfx("swipe_short", beats["l3_max_20"]["start_s"] - 0.02, 0.38)
    sfx("bass_hit_short", beats["l4_viking"]["start_s"] + 0.04, 0.44, click=True)
    sfx("ui_pop_dry", beats["l5_ai"]["start_s"] + 0.02, 0.38)
    sfx("sparkle", beats["l6_gucci_huss"]["start_s"] + 0.05, 0.34)
    sfx("bass_hit_short", beats["l6_gucci_huss"]["start_s"] + 2.2, 0.42, click=True)
    # Riser sweeping right into the emotional season-end drop!
    audio_v4.place_riser_before(sfx_track, sfx_lib["riser_sweep"], hit_time_s=score_start_s + 0.15, dur_s=0.95, gain=0.30)
    sfx("chime_crystal", t_b3 - 0.05, 0.30)
    sfx("impact_cine", t_m - 0.04, 0.40, click=True)
    sfx("ui_pop_dry", t_c - 0.02, 0.40)

    # Save stems & run two-pass sidechain + loudnorm=I=-14:TP=-1.5!
    vo_w = OUT_DIR / "reel_vo.wav"
    bgm_w = OUT_DIR / "reel_bgm.wav"
    sfx_w = OUT_DIR / "reel_sfx.wav"
    master_w = OUT_DIR / "reel_master.wav"
    sf.write(str(vo_w), np.clip(vo_track, -1.0, 1.0), SR)
    sf.write(str(bgm_w), np.clip(bgm_track, -1.0, 1.0), SR)
    sf.write(str(sfx_w), np.clip(sfx_track, -1.0, 1.0), SR)

    audio_v4.sidechain_and_loudnorm(vo_w, bgm_w, sfx_w, master_w, bgm_vol=0.78, sfx_vol=0.62)
    out_m4a = PUBLIC_DIR / "reel_45s_audio.m4a"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(master_w),
            "-af", "alimiter=limit=0.80:level=disabled:attack=3:release=40",
            "-t", f"{TARGET_S:.3f}",
            "-c:a", "aac", "-b:a", "224k", "-ar", str(SR), "-ac", "2",
            str(out_m4a),
        ],
        check=True,
    )

    manifest = {
        "fps": 30,
        "width": 1080,
        "height": 1920,
        "total_s": TARGET_S,
        "total_frames": TARGET_FRAMES,
        "score_start_s": round(score_start_s, 3),
        "beats": beats,
        "words": all_words,
    }
    (PUBLIC_DIR / "reel_45s_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"DONE reel_45s_audio.m4a ({TARGET_S}s / {TARGET_FRAMES} frames, {len(all_words)} words)")


if __name__ == "__main__":
    main()
