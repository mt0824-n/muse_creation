"""Build upgraded 12_outro audio ending with deep British broadcast sign-off:
'And with that, the 2026 season comes to an end. Goodnight.'
100% original royalty-free cinematic score (stereo 48 kHz) — zero Content ID.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from scipy import signal
from scipy.io import wavfile

ROOT = Path("/home/antigravity/top10_memes_2026")
OUT_DIR = ROOT / "assets" / "audio_v4" / "finale"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PUBLIC_DIR = ROOT / "remotion_v4" / "public"
SR = 48000
SPF = SR // 30  # 1600 samples per frame at 30 fps

KOKORO_MODEL = "/home/antigravity/.models/kokoro/kokoro-v1.0.int8.onnx"
KOKORO_VOICES = "/home/antigravity/.models/kokoro/voices-v1.0.bin"


def resample_to_48k_stereo(x: np.ndarray, sr_in: int) -> np.ndarray:
    x = np.asarray(x, dtype=np.float32)
    if x.ndim == 2:
        x = x.mean(axis=1)
    if sr_in != SR:
        x = signal.resample_poly(x, SR, sr_in).astype(np.float32)
    return np.stack([x, x], axis=1)


def trim_silence(x: np.ndarray, thresh: float = 0.008, pad_ms: float = 55.0) -> np.ndarray:
    mono = np.abs(x).max(axis=1) if x.ndim == 2 else np.abs(x)
    idx = np.where(mono > thresh)[0]
    if len(idx) == 0:
        return x
    pad = int(SR * pad_ms / 1000.0)
    a = max(0, int(idx[0]) - pad)
    b = min(len(x), int(idx[-1]) + pad)
    return x[a:b]


def synth_broadcast_fx(in_wav: Path, out_wav: Path, warmth: bool = True) -> np.ndarray:
    """Apply rich broadcast chest-warmth EQ, gentle compression, and subtle cinematic hall tail."""
    if warmth:
        af = (
            "highpass=f=55,"
            "equalizer=f=110:t=q:w=1.0:g=4.0,"
            "equalizer=f=240:t=q:w=1.2:g=1.5,"
            "equalizer=f=3200:t=q:w=1.2:g=2.2,"
            "equalizer=f=6800:t=q:w=1.0:g=1.2,"
            "acompressor=threshold=-20dB:ratio=3.2:attack=8:release=140:makeup=3.5,"
            "aecho=0.88:0.86:48|92|155:0.16|0.11|0.06,"
            "alimiter=limit=0.90"
        )
    else:
        af = "highpass=f=60,alimiter=limit=0.92"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(in_wav), "-af", af, "-ar", str(SR), "-ac", "2", str(out_wav)],
        check=True,
    )
    sr, data = wavfile.read(out_wav)
    if data.dtype == np.int16:
        arr = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        arr = data.astype(np.float32) / 2147483648.0
    else:
        arr = data.astype(np.float32)
    return arr


def piano_note(freq: float, dur_s: float, vel: float = 0.25) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float32) / SR
    # Warm acoustic-style felt piano harmonic blend + soft hammer click
    env = np.minimum(1.0, t / 0.012) * np.exp(-t * (1.25 + 0.002 * freq))
    w = (
        1.00 * np.sin(2 * np.pi * freq * t)
        + 0.36 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 1.8)
        + 0.14 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t * 2.6)
        + 0.06 * np.sin(2 * np.pi * 4 * freq * t) * np.exp(-t * 3.4)
    )
    return (w * env * vel).astype(np.float32)


def make_cinematic_finale_score(dur_s: float) -> np.ndarray:
    """Original royalty-free emotional piano + warm bowed string swell + stereo hall reverb."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float32) / SR
    left = np.zeros(n, dtype=np.float32)
    right = np.zeros(n, dtype=np.float32)

    # Emotional nostalgia progression: Am -> F -> C -> G -> Cadd9 (hanging finale resolve)
    chords = [
        (0.00, 2.55, [110.00, 164.81, 220.00, 261.63, 329.63]),  # Am
        (2.45, 2.55, [87.31,  130.81, 174.61, 220.00, 261.63]),  # F
        (4.90, 2.55, [130.81, 196.00, 261.63, 329.63, 392.00]),  # C
        (7.35, 2.55, [98.00,  146.83, 196.00, 246.94, 293.66]),  # G
        (9.75, 4.60, [65.41,  130.81, 196.00, 261.63, 293.66, 329.63]),  # Cadd9 resolve
    ]

    for start_s, clen, freqs in chords:
        s0 = int(round(start_s * SR))
        ln = min(int(round(clen * SR)), n - s0)
        if ln <= 0:
            continue
        tc = np.arange(ln, dtype=np.float32) / SR
        # Lush string/pad envelope (swells warmly across the chord)
        pad_env = np.minimum(1.0, tc / 0.70) * np.exp(-np.maximum(0.0, tc - clen * 0.65) * 1.4)
        for fi, fr in enumerate(freqs):
            # Subtle detuned stereo chorusing for cinematic width
            det = 0.0028 * (1 if fi % 2 == 0 else -1)
            sl = (
                0.55 * np.sin(2 * np.pi * (fr * (1 - det)) * tc)
                + 0.25 * np.sin(2 * np.pi * (2 * fr * (1 - det)) * tc)
                + 0.08 * np.sin(2 * np.pi * (3 * fr) * tc)
            ) * pad_env
            sr_w = (
                0.55 * np.sin(2 * np.pi * (fr * (1 + det)) * tc)
                + 0.25 * np.sin(2 * np.pi * (2 * fr * (1 + det)) * tc)
                + 0.08 * np.sin(2 * np.pi * (3 * fr) * tc)
            ) * pad_env
            gain = 0.048 if fi > 0 else 0.072  # warm bass anchor
            left[s0:s0 + ln] += sl * gain
            right[s0:s0 + ln] += sr_w * gain

        # Arpeggiated gentle felt piano notes over each chord
        arp_notes = freqs[1:] if len(freqs) >= 5 else freqs
        for ai, fr in enumerate(arp_notes):
            ps = s0 + int(round(ai * 0.26 * SR))
            if ps >= n:
                break
            pn_dur = min(3.8, (n - ps) / SR)
            pn = piano_note(fr * (2.0 if ai >= 2 else 1.0), pn_dur, vel=0.115 if ai < 2 else 0.085)
            pan = 0.35 + 0.3 * (ai / max(1, len(arp_notes) - 1))
            left[ps:ps + len(pn)] += pn * (1.0 - pan * 0.45)
            right[ps:ps + len(pn)] += pn * (0.55 + pan * 0.45)

    # Lowpass soften strings slightly for warmth
    sos = signal.butter(3, 2400, btype="low", fs=SR, output="sos")
    left = signal.sosfiltfilt(sos, left).astype(np.float32)
    right = signal.sosfiltfilt(sos, right).astype(np.float32)

    # Add gentle stereo shimmer reverb tail
    stereo = np.stack([left, right], axis=1)
    for delay_ms, g in [(115, 0.24), (240, 0.16), (390, 0.10), (570, 0.06)]:
        d = int(SR * delay_ms / 1000.0)
        if d < n:
            stereo[d:, 0] += right[:-d] * g
            stereo[d:, 1] += left[:-d] * g

    # Master swell curve: gentle fade in -> warm peak around 6-9s -> lingering fade out
    fade_in = int(0.8 * SR)
    stereo[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    fade_out = int(2.6 * SR)
    stereo[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]
    pk = float(np.max(np.abs(stereo))) + 1e-6
    return (stereo / pk * 0.56).astype(np.float32)


def main() -> None:
    kokoro = Kokoro(KOKORO_MODEL, KOKORO_VOICES)

    # 1) Synthesize the 3 dramatic finale beats in bm_lewis (90.6 Hz British broadcast baritone)
    beats = [
        ("b1_and_with_that", "And with that,", 0.86, "en-gb"),
        ("b2_season_ends", "the 2026 season comes to an end.", 0.84, "en-gb"),
        ("b3_goodnight", "Goodnight.", 0.78, "en-gb"),
    ]
    beat_arrays: dict[str, np.ndarray] = {}
    for key, text, spd, lang in beats:
        raw_p = OUT_DIR / f"{key}_raw.wav"
        fx_p = OUT_DIR / f"{key}_fx.wav"
        samples, sr = kokoro.create(text, voice="bm_lewis", speed=spd, lang=lang)
        st = trim_silence(resample_to_48k_stereo(samples, sr), thresh=0.006, pad_ms=65.0)
        # Pad 350ms trailing silence so reverb tail breathes cleanly
        st = np.vstack([st, np.zeros((int(0.35 * SR), 2), dtype=np.float32)])
        sf.write(str(raw_p), st, SR)
        arr = synth_broadcast_fx(raw_p, fx_p, warmth=True)
        beat_arrays[key] = arr
        print(f"{key}: '{text}' dur={len(arr)/SR:.2f}s peak={np.max(np.abs(arr)):.3f}")

    # 2) Load existing full_v4_master.wav (which is ALREADY loudnormed to -14.2 LUFS!)
    #    Keep 0..574.266667s (17,228 frames) untouched!
    manifest = json.loads((PUBLIC_DIR / "full_v4_manifest.json").read_text())
    s12 = manifest["segments"][-1]
    assert s12["id"] == "12_outro"
    cut_f = round(s12["start_s"] * 30)  # 17228
    cut_s = cut_f / 30.0  # 574.266667s
    cut_samp = cut_f * SPF

    # Decode existing master WAV cleanly
    sr_m, master_raw = wavfile.read(str(ROOT / "assets" / "audio_v4" / "full_v4_master.wav"))
    assert sr_m == SR
    master = master_raw.astype(np.float32)
    if master_raw.dtype == np.int16:
        master /= 32768.0
    elif master_raw.dtype == np.int32:
        master /= 2147483648.0

    # Part 1 of 12_outro (existing host outro speech + piano bed): keep 17.50s (ends ~0.8s after "next one.")
    p1_dur_s = 17.50
    p1_samp = int(round(p1_dur_s * SR))
    outro_p1 = master[cut_samp : cut_samp + p1_samp].copy()
    # Gentle fade-out on last 0.65s of existing piano outro so the drop feels intentional!
    fo = int(0.65 * SR)
    outro_p1[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]

    # 3) Build Finale Score & Place bm_lewis Beats
    # Timeline relative to start of 12_outro:
    #   0.00 - 17.50s: existing wish card & host narration ("next one." finishes ~16.76s)
    #   17.50 - 18.00s: brief dramatic silence + soft riser
    #   18.00 - 32.35s: original cinematic finale score (14.35s long)
    score_start_s = 17.90
    score_dur_s = 14.35
    score = make_cinematic_finale_score(score_dur_s)

    # Voice timing relative to 12_outro start:
    t_b1 = 18.55
    t_b2 = t_b1 + (len(beat_arrays["b1_and_with_that"]) / SR) - 0.12  # tight natural phrasing
    t_b3 = t_b2 + (len(beat_arrays["b2_season_ends"]) / SR) + 0.65    # emotional pause before "Goodnight."

    total_outro_s_raw = max(score_start_s + score_dur_s, t_b3 + len(beat_arrays["b3_goodnight"]) / SR + 2.4)
    # Round up to exact integer 30fps frame boundary!
    total_outro_frames = int(np.ceil(total_outro_s_raw * 30.0))
    total_outro_samp = total_outro_frames * SPF
    total_outro_s = total_outro_frames / 30.0

    vo_track = np.zeros((total_outro_samp, 2), dtype=np.float32)
    bgm_track = np.zeros((total_outro_samp, 2), dtype=np.float32)
    bgm_track[: len(outro_p1)] = outro_p1

    sc_s = int(round(score_start_s * SR))
    sc_e = min(total_outro_samp, sc_s + len(score))
    bgm_track[sc_s:sc_e] += score[: sc_e - sc_s]

    def place(dst, arr, t_sec, gain=1.0):
        st = int(round(t_sec * SR))
        en = min(len(dst), st + len(arr))
        if st < len(dst):
            dst[st:en] += arr[: en - st] * gain

    # Mix back-timed riser subtly right before the finale chord swells!
    riser_p = ROOT / "assets" / "sfx_real" / "riser_sweep.wav"
    if riser_p.exists():
        rs_arr, rs_sr = sf.read(str(riser_p))
        rs_st = resample_to_48k_stereo(rs_arr, rs_sr)
        rs_len = int(1.1 * SR)
        rs_cut = rs_st[-rs_len:] if len(rs_st) > rs_len else rs_st
        rs_cut *= np.linspace(0.0, 1.0, len(rs_cut), dtype=np.float32)[:, None]
        place(bgm_track, rs_cut, score_start_s - len(rs_cut) / SR + 0.15, gain=0.14)

    place(vo_track, beat_arrays["b1_and_with_that"], t_b1, gain=0.88)
    place(vo_track, beat_arrays["b2_season_ends"], t_b2, gain=0.90)
    place(vo_track, beat_arrays["b3_goodnight"], t_b3, gain=0.84)

    # Gentle duck of the score while bm_lewis speaks (keeps voice crystal clear, lets chords bloom in pauses!)
    vo_env = np.abs(vo_track).max(axis=1)
    win = int(0.18 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    smooth_env = np.convolve(vo_env, kernel, mode="same")
    duck = np.clip(1.0 - smooth_env * 2.2, 0.44, 1.0)[:, None]
    # Only duck during score window, not during outro_p1 (already mixed/ducked!)
    duck[:sc_s] = 1.0
    mixed_outro = vo_track + bgm_track * duck

    # Match outro finale loudness cleanly with limiter (no clipping, matches -14.2 LUFS body)
    outro_wav = OUT_DIR / "outro_finale_raw.wav"
    outro_norm_wav = OUT_DIR / "outro_finale_norm.wav"
    sf.write(str(outro_wav), np.clip(mixed_outro, -1.0, 1.0), SR)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(outro_wav),
            "-af", "alimiter=limit=0.80:level=disabled:attack=3:release=40",
            "-ar", str(SR), "-ac", "2", str(outro_norm_wav),
        ],
        check=True,
    )

    # Concatenate untouched body master (0..574.267s) + new outro finale WAV cleanly with 20ms crossfade!
    body = master[:cut_samp].copy()
    sr_o, out_i = wavfile.read(str(outro_norm_wav))
    out_arr = out_i.astype(np.float32)
    if out_i.dtype == np.int16:
        out_arr /= 32768.0
    elif out_i.dtype == np.int32:
        out_arr /= 2147483648.0

    # Ensure exact sample count
    out_arr = out_arr[:total_outro_samp]
    xf = int(0.02 * SR)
    body[-xf:] *= np.linspace(1.0, 0.0, xf, dtype=np.float32)[:, None]
    out_arr[:xf] *= np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
    full_new = np.vstack([body[:-xf], body[-xf:] + out_arr[:xf], out_arr[xf:]])

    final_wav = OUT_DIR / "full_v4_finale_master.wav"
    sf.write(str(final_wav), np.clip(full_new, -1.0, 1.0), SR)
    final_m4a = PUBLIC_DIR / "full_v4_audio.m4a"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(final_wav),
            "-af", "alimiter=limit=0.80:level=disabled:attack=3:release=40",
            "-c:a", "aac", "-b:a", "224k", "-ar", str(SR), "-ac", "2",
            str(final_m4a),
        ],
        check=True,
    )

    # Save exact finale timing metadata for Remotion OutroFull
    finale_meta = {
        "cut_f": cut_f,
        "cut_s": round(cut_s, 3),
        "total_outro_frames": total_outro_frames,
        "total_outro_s": round(total_outro_s, 3),
        "new_total_frames": cut_f + total_outro_frames,
        "new_total_s": round(cut_s + total_outro_s, 3),
        "p1_end_s": p1_dur_s,
        "score_start_s": score_start_s,
        "t_b1_s": round(t_b1, 3),
        "t_b1_end_s": round(t_b1 + len(beat_arrays["b1_and_with_that"]) / SR - 0.35, 3),
        "t_b2_s": round(t_b2, 3),
        "t_b2_end_s": round(t_b2 + len(beat_arrays["b2_season_ends"]) / SR - 0.35, 3),
        "t_b3_s": round(t_b3, 3),
        "t_b3_end_s": round(t_b3 + len(beat_arrays["b3_goodnight"]) / SR - 0.35, 3),
    }
    (OUT_DIR / "finale_meta.json").write_text(json.dumps(finale_meta, indent=2))
    print("FINALE META:", json.dumps(finale_meta, indent=2))

    # Update manifest total_frames, total_s, and 12_outro duration_s/end_s (keep all earlier segments untouched!)
    manifest["total_frames"] = finale_meta["new_total_frames"]
    manifest["total_s"] = finale_meta["new_total_s"]
    s12["end_s"] = finale_meta["new_total_s"]
    s12["duration_s"] = finale_meta["total_outro_s"]
    s12["finale"] = finale_meta
    (PUBLIC_DIR / "full_v4_manifest.json").write_text(json.dumps(manifest, indent=2))
    print("Updated full_v4_manifest.json and full_v4_audio.m4a")


if __name__ == "__main__":
    main()
