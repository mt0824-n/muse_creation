"""v4 Upgraded Audio Engine: Multi-Voice + 5-Emotion Prosody + Real Mixkit Foley + Punchline Hard-Mutes.

Preserves v3 caches completely (uses separate output folder assets/audio_v4/).
Supports two commercial-safe TTS engines:
  1. edge_tts (multi-voice + per-sentence rate & integer pitch; NO inline <prosody> SSML tags)
  2. kokoro   (local CPU Apache-2.0 Kokoro-82M INT8 ONNX; zero rate limits / WebSocket drops)
"""

from __future__ import annotations

import asyncio
import json
import math
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = Path(os.environ.get("YT_PROJECT_DIR", str(Path(__file__).resolve().parent.parent)))
SFX_REAL_DIR = ROOT / "assets" / "sfx_real"
SFX_MANIFEST_PATH = SFX_REAL_DIR / "manifest.json"
KOKORO_MODEL = Path.home() / ".models" / "kokoro" / "kokoro-v1.0.int8.onnx"
KOKORO_VOICES = Path.home() / ".models" / "kokoro" / "voices-v1.0.bin"

SR = 48000


@dataclass(frozen=True)
class VoiceProfile:
    role: str
    edge_voice: str
    edge_rate: str
    edge_pitch: str  # Must be integer Hz string for edge-tts v7.2.8+
    kokoro_voice: str
    kokoro_speed: float
    pre_pause_ms: int = 0


# 5-emotion prosody + 3-voice casting map
PROFILES: dict[str, VoiceProfile] = {
    "host_hook": VoiceProfile(
        role="host_hook",
        edge_voice="en-US-AndrewMultilingualNeural",
        edge_rate="+7%",
        edge_pitch="+2Hz",
        kokoro_voice="am_michael",
        kokoro_speed=1.08,
    ),
    "host_story": VoiceProfile(
        role="host_story",
        edge_voice="en-US-AndrewMultilingualNeural",
        edge_rate="+1%",
        edge_pitch="+0Hz",
        kokoro_voice="am_michael",
        kokoro_speed=1.02,
    ),
    "host_deadpan": VoiceProfile(
        role="host_deadpan",
        edge_voice="en-US-AndrewMultilingualNeural",
        edge_rate="-6%",
        edge_pitch="-4Hz",
        kokoro_voice="am_michael",
        kokoro_speed=0.93,
        pre_pause_ms=300,
    ),
    "host_warm": VoiceProfile(
        role="host_warm",
        edge_voice="en-US-AndrewMultilingualNeural",
        edge_rate="-10%",
        edge_pitch="-2Hz",
        kokoro_voice="am_michael",
        kokoro_speed=0.90,
        pre_pause_ms=220,
    ),
    "ai_voice": VoiceProfile(
        role="ai_voice",
        edge_voice="en-US-EmmaMultilingualNeural",
        edge_rate="+2%",
        edge_pitch="+1Hz",
        kokoro_voice="af_bella",
        kokoro_speed=1.02,
        pre_pause_ms=140,
    ),
    "official_dry": VoiceProfile(
        role="official_dry",
        edge_voice="en-GB-RyanNeural",
        edge_rate="-4%",
        edge_pitch="-3Hz",
        kokoro_voice="bm_george",
        kokoro_speed=0.96,
        pre_pause_ms=160,
    ),
}


def run(cmd: list[str], capture: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=True, text=True, capture_output=capture)


def tts_sanitize(text: str) -> str:
    return text.replace("@blephin_", "@blephin").replace("—", ", ")


def load_real_sfx() -> tuple[dict[str, np.ndarray], dict[str, dict[str, Any]]]:
    """Load verified Mixkit real foley WAVs + manifest peak offsets."""
    manifest = json.loads(SFX_MANIFEST_PATH.read_text())
    lib: dict[str, np.ndarray] = {}
    for key, meta in manifest.items():
        wav_path = SFX_REAL_DIR / meta["file"]
        if not wav_path.exists():
            continue
        sr, data = wavfile.read(wav_path)
        arr = data.astype(np.float32)
        if np.max(np.abs(arr)) > 1.5:
            arr /= 32768.0
        if arr.ndim == 1:
            arr = np.column_stack([arr, arr])
        if sr != SR:
            g = math.gcd(sr, SR)
            arr = signal.resample_poly(arr, SR // g, sr // g, axis=0).astype(np.float32)
        lib[key] = arr
    return lib, manifest


def mix_sfx_peak_aligned(
    dst: np.ndarray,
    clip: np.ndarray,
    hit_time_s: float,
    peak_offset_ms: float = 0.0,
    gain: float = 0.6,
    layer_phone_transient: bool = False,
    click_clip: np.ndarray | None = None,
) -> None:
    """Place an SFX so its acoustic peak lands right on `hit_time_s`.

    When `layer_phone_transient=True`, adds a subtle mid-range click so sub drops
    still read clearly on small phone speakers.
    """
    start_s = hit_time_s - (peak_offset_ms / 1000.0)
    if start_s < 0.0:
        skip = int(round(-start_s * SR))
        clip = clip[skip:]
        s = 0
    else:
        s = int(round(start_s * SR))
    if s >= len(dst) or len(clip) == 0:
        return
    end = min(len(dst), s + len(clip))
    dst[s:end] += clip[: end - s] * gain
    if layer_phone_transient and click_clip is not None:
        cs = max(0, int(round(hit_time_s * SR)))
        ce = min(len(dst), cs + len(click_clip))
        if ce > cs:
            dst[cs:ce] += click_clip[: ce - cs] * (gain * 0.28)


def place_riser_before(
    dst: np.ndarray,
    riser_clip: np.ndarray,
    hit_time_s: float,
    dur_s: float = 0.72,
    gap_before_hit_ms: float = 60.0,
    gain: float = 0.45,
) -> None:
    """Trim a riser to `dur_s` and fade smoothly into `gap_before_hit_ms` before the impact."""
    n = min(len(riser_clip), max(1, int(round(dur_s * SR))))
    # Take the ramp portion ending at the peak/end of the clip
    seg = riser_clip[-n:].copy()
    fi = min(n // 2, int(0.08 * SR))
    fo = min(n // 3, int(0.03 * SR))
    if fi > 1:
        seg[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        seg[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    end_s = hit_time_s - (gap_before_hit_ms / 1000.0)
    start_s = end_s - (len(seg) / SR)
    mix_sfx_peak_aligned(dst, seg, start_s, peak_offset_ms=0.0, gain=gain)


def apply_bgm_hard_mutes(
    bgm: np.ndarray,
    mute_windows: list[tuple[float, float]],
    fade_ms: float = 12.0,
) -> np.ndarray:
    """Hard-mute BGM cleanly before punchlines (e.g. 4 frames = 133 ms at 30 fps).

    Short 12 ms linear ramps avoid digital clicks while preserving abrupt comedic silence.
    """
    out = bgm.copy()
    ramp = max(1, int(round((fade_ms / 1000.0) * SR)))
    total = len(out)
    for t0, t1 in mute_windows:
        s = max(0, int(round(t0 * SR)))
        e = min(total, int(round(t1 * SR)))
        if e <= s:
            continue
        f_down = min(ramp, s)
        if f_down > 1:
            out[s - f_down : s] *= np.linspace(1.0, 0.0, f_down, dtype=np.float32)[:, None]
        out[s:e] = 0.0
        f_up = min(ramp, total - e)
        if f_up > 1:
            out[e : e + f_up] *= np.linspace(0.0, 1.0, f_up, dtype=np.float32)[:, None]
    return out


_KOKORO = None
_WHISPER = None


def _get_kokoro():
    global _KOKORO
    if _KOKORO is None:
        from kokoro_onnx import Kokoro

        _KOKORO = Kokoro(str(KOKORO_MODEL), str(KOKORO_VOICES))
    return _KOKORO


def whisper_word_timestamps(wav_path: Path) -> list[dict[str, Any]]:
    global _WHISPER
    from faster_whisper import WhisperModel

    if _WHISPER is None:
        _WHISPER = WhisperModel("tiny.en", device="cpu", compute_type="int8")
    sr, data = wavfile.read(wav_path)
    mono = data.mean(axis=1) if data.ndim == 2 else data
    mono = mono.astype(np.float32)
    if np.max(np.abs(mono)) > 1.5:
        mono /= 32768.0
    if sr != 16000:
        g = math.gcd(sr, 16000)
        mono = signal.resample_poly(mono, 16000 // g, sr // g).astype(np.float32)
    segs, _ = _WHISPER.transcribe(mono, word_timestamps=True)
    words: list[dict[str, Any]] = []
    for seg in segs:
        for w in seg.words or []:
            words.append(
                {
                    "word": w.word.strip(),
                    "start_ms": float(round(float(w.start) * 1000.0, 2)),
                    "end_ms": float(round(float(w.end) * 1000.0, 2)),
                }
            )
    return words


def decode_and_trim(audio_path: Path, out_wav: Path) -> tuple[np.ndarray, float]:
    raw_wav = out_wav.with_suffix(".raw.wav")
    run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(audio_path),
            "-ar",
            str(SR),
            "-ac",
            "2",
            "-c:a",
            "pcm_f32le",
            str(raw_wav),
        ]
    )
    sr, data = wavfile.read(raw_wav)
    raw_wav.unlink(missing_ok=True)
    if data.ndim == 1:
        data = np.column_stack([data, data])
    mono = np.max(np.abs(data), axis=1)
    idx = np.where(mono > 0.008)[0]
    if len(idx) == 0:
        wavfile.write(out_wav, SR, data.astype(np.float32))
        return data.astype(np.float32), 0.0
    start = max(0, int(idx[0]) - int(0.01 * sr))
    end = min(len(data), int(idx[-1]) + int(0.04 * sr))
    trimmed = data[start:end].astype(np.float32)
    wavfile.write(out_wav, SR, trimmed)
    return trimmed, (start / sr) * 1000.0


async def synthesize_line_edge(
    text: str,
    profile: VoiceProfile,
    out_wav: Path,
    max_attempts: int = 6,
) -> tuple[np.ndarray, list[dict[str, Any]]]:
    """Synthesize a line with edge-tts v7.x per-call rate & integer pitch (NO inline SSML)."""
    import edge_tts

    mp3 = out_wav.with_suffix(".mp3")
    spoken = tts_sanitize(text)
    last_err: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            comm = edge_tts.Communicate(
                spoken,
                profile.edge_voice,
                rate=profile.edge_rate,
                pitch=profile.edge_pitch,
                boundary="WordBoundary",
                connect_timeout=10,
                receive_timeout=25,
                max_retries=1,
                retry_delay=2.0,
            )
            audio = bytearray()
            raw_words: list[dict[str, Any]] = []
            async for chunk in comm.stream():
                if chunk.get("type") == "audio":
                    audio.extend(chunk["data"])
                elif chunk.get("type") == "WordBoundary":
                    ws = chunk["offset"] / 10_000.0
                    wd = chunk["duration"] / 10_000.0
                    raw_words.append({"word": chunk["text"], "start_ms": ws, "end_ms": ws + wd})
            if not audio:
                raise RuntimeError("Empty audio returned")
            mp3.write_bytes(bytes(audio))
            arr, trim_ms = decode_and_trim(mp3, out_wav)
            if raw_words:
                words = [
                    {
                        "word": w["word"],
                        "start_ms": round(max(0.0, w["start_ms"] - trim_ms), 2),
                        "end_ms": round(max(40.0, w["end_ms"] - trim_ms), 2),
                    }
                    for w in raw_words
                ]
            else:
                words = whisper_word_timestamps(out_wav)
            await asyncio.sleep(0.9)
            return arr, words
        except Exception as exc:
            last_err = exc
            await asyncio.sleep(min(12.0, 2.0 * attempt))
    raise RuntimeError(f"edge-tts failed ({profile.role}): {last_err}")


def synthesize_line_kokoro(
    text: str,
    profile: VoiceProfile,
    out_wav: Path,
) -> tuple[np.ndarray, list[dict[str, Any]]]:
    """Synthesize a line offline on CPU with Apache-2.0 Kokoro-82M INT8 ONNX."""
    kokoro = _get_kokoro()
    samples, sr = kokoro.create(
        tts_sanitize(text),
        voice=profile.kokoro_voice,
        speed=profile.kokoro_speed,
        lang="en-gb" if profile.kokoro_voice.startswith("b") else "en-us",
    )
    tmp_wav = out_wav.with_suffix(".kokoro.wav")
    wavfile.write(tmp_wav, sr, np.clip(samples, -1.0, 1.0).astype(np.float32))
    arr, _ = decode_and_trim(tmp_wav, out_wav)
    tmp_wav.unlink(missing_ok=True)
    words = whisper_word_timestamps(out_wav)
    return arr, words


async def synthesize_line(
    text: str,
    role: str,
    out_wav: Path,
    backend: Literal["edge", "kokoro"] = "kokoro",
) -> tuple[np.ndarray, list[dict[str, Any]]]:
    profile = PROFILES[role]
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    if backend == "kokoro":
        return synthesize_line_kokoro(text, profile, out_wav)
    return await synthesize_line_edge(text, profile, out_wav)


def sidechain_and_loudnorm(
    vo_wav: Path,
    bgm_wav: Path,
    sfx_wav: Path,
    out_master_wav: Path,
    bgm_vol: float = 0.80,
    sfx_vol: float = 0.65,
) -> dict[str, Any]:
    """Mix VO + ducked BGM (`asplit=2` + `sidechaincompress`) + SFX, two-pass loudnorm -14 LUFS."""
    pre = out_master_wav.with_suffix(".pre.wav")
    run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(vo_wav),
            "-i",
            str(bgm_wav),
            "-i",
            str(sfx_wav),
            "-filter_complex",
            f"[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asplit=2[vo_key][vo_mix];"
            f"[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,volume={bgm_vol}[bgm];"
            f"[2:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,volume={sfx_vol}[sfx];"
            "[bgm][vo_key]sidechaincompress=threshold=0.025:ratio=6:attack=20:release=450[ducked];"
            "[ducked][vo_mix][sfx]amix=inputs=3:duration=first:normalize=0[mix]",
            "-map",
            "[mix]",
            "-ar",
            str(SR),
            "-ac",
            "2",
            "-c:a",
            "pcm_f32le",
            str(pre),
        ]
    )
    proc = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(pre),
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr, re.S)
    if not match:
        raise RuntimeError(f"Could not parse loudnorm stats:\n{proc.stderr[-600:]}")
    stats = json.loads(match.group(0))
    filt = (
        "loudnorm=I=-14:TP=-1.5:LRA=11:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true"
    )
    run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(pre),
            "-af",
            filt,
            "-ar",
            str(SR),
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(out_master_wav),
        ]
    )
    pre.unlink(missing_ok=True)
    return stats
