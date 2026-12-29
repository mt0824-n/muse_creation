"""Full ~9-10 min v4 Episode Audio Engine: 3-voice offline Kokoro-82M + forced verbatim alignment + real Mixkit SFX + hard-mutes."""

from __future__ import annotations

import difflib
import json
import re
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
from script_data import SEGMENTS

OUT_DIR = ROOT / "assets" / "audio_v4"
PUBLIC_DIR = ROOT / "remotion_v4" / "public"
SR = audio_v4.SR

# Explicit per-sentence / per-segment role overrides for authentic emotional contrast
PART_DEFAULT_ROLE: dict[tuple[str, int], str] = {
    ("00_cold_open", 0): "host_hook",
    ("00_cold_open", 1): "host_hook",
    ("01_num10_penguin", 0): "official_dry",
    ("01_num10_penguin", 1): "host_story",
    ("02_num09_mcnibble", 0): "host_story",
    ("02_num09_mcnibble", 1): "host_story",
    ("03_num08_maxxing_mogging", 0): "host_story",
    ("03_num08_maxxing_mogging", 1): "official_dry",
    ("04_num07_he_is_20", 0): "host_story",
    ("04_num07_he_is_20", 1): "host_story",
    ("05_num06_viking_row", 0): "host_hook",
    ("05_num06_viking_row", 1): "host_hook",
    ("06_num05_beggars", 0): "host_story",
    ("06_num05_beggars", 1): "host_story",
    ("07_num04_just_born", 0): "host_story",
    ("07_num04_just_born", 1): "host_story",
    ("08_num03_gucci_morty", 0): "host_story",
    ("08_num03_gucci_morty", 1): "host_story",
    ("09_num02_huss", 0): "host_deadpan",
    ("09_num02_huss", 1): "host_hook",
    ("10_honorable_mentions", 0): "host_story",
    ("11_num01_punch", 0): "host_warm",
    ("11_num01_punch", 1): "host_warm",
    ("11_num01_punch", 2): "host_warm",
    ("12_outro", 0): "host_story",
}


def pick_role_for_sentence(seg_id: str, part_idx: int, sent: str) -> str:
    low = sent.lower()
    if seg_id == "02_num09_mcnibble" and ("mcnibble" in low or "product" in low or "honestly, both" in low):
        return "host_deadpan"
    if seg_id == "04_num07_he_is_20" and ("he is 20 years old" in low or "turned 21" in low or "funniest part" in low):
        return "host_deadpan"
    if seg_id == "06_num05_beggars" and "somebody get these beggars" in low:
        return "official_dry"
    if seg_id == "07_num04_just_born" and "congratulating the baby" in low:
        return "host_story"
    if seg_id == "08_num03_gucci_morty" and ("no joke" in low or "no punchline" in low or "that's it" in low):
        return "host_deadpan"
    if seg_id == "09_num02_huss" and ("in this town" in low or "huss, huss, huss" in low):
        return "host_deadpan"
    if seg_id == "10_honorable_mentions" and "roast me" in low:
        return "host_hook"
    return PART_DEFAULT_ROLE.get((seg_id, part_idx), "host_story")


def split_sentences(text: str) -> list[str]:
    # Split cleanly while preserving short punchy beats like "That's it. No joke. No punchline."
    raw = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks = [s.strip() for s in raw if s.strip()]
    return chunks or [text.strip()]


def norm_tok(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def align_verbatim_words(script_text: str, whisper_words: list[dict[str, Any]], total_dur_ms: float) -> list[dict[str, Any]]:
    """Map faster-whisper timestamps onto EXACT verbatim script tokens (zero homophone/split typos)."""
    script_tokens = [t for t in script_text.strip().split() if t]
    if not script_tokens:
        return []
    if not whisper_words:
        step = total_dur_ms / len(script_tokens)
        return [
            {"word": tok, "start_ms": float(round(i * step, 1)), "end_ms": float(round((i + 1) * step, 1))}
            for i, tok in enumerate(script_tokens)
        ]

    s_norm = [norm_tok(t) for t in script_tokens]
    w_norm = [norm_tok(w["word"]) for w in whisper_words]
    matcher = difflib.SequenceMatcher(a=s_norm, b=w_norm, autojunk=False)

    starts: list[float | None] = [None] * len(script_tokens)
    ends: list[float | None] = [None] * len(script_tokens)

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                starts[i1 + k] = float(whisper_words[j1 + k]["start_ms"])
                ends[i1 + k] = float(whisper_words[j1 + k]["end_ms"])
        elif tag == "replace" and i2 > i1 and j2 > j1:
            t0 = float(whisper_words[j1]["start_ms"])
            t1 = float(whisper_words[j2 - 1]["end_ms"])
            step = max(20.0, (t1 - t0) / (i2 - i1))
            for k in range(i2 - i1):
                starts[i1 + k] = t0 + k * step
                ends[i1 + k] = t0 + (k + 1) * step

    # Interpolate any remaining unmatched tokens smoothly between known neighbors
    known = [i for i, v in enumerate(starts) if v is not None]
    if not known:
        step = total_dur_ms / len(script_tokens)
        return [
            {"word": tok, "start_ms": float(round(i * step, 1)), "end_ms": float(round((i + 1) * step, 1))}
            for i, tok in enumerate(script_tokens)
        ]

    out: list[dict[str, Any]] = []
    for i, tok in enumerate(script_tokens):
        if starts[i] is None or ends[i] is None:
            left = max([k for k in known if k < i], default=None)
            right = min([k for k in known if k > i], default=None)
            if left is not None and right is not None:
                lt = ends[left] or 0.0
                rt = starts[right] or total_dur_ms
                frac = (i - left) / (right - left)
                st = lt + (rt - lt) * max(0.0, frac - 0.15)
                en = lt + (rt - lt) * min(1.0, frac + 0.15)
            elif left is not None:
                lt = ends[left] or 0.0
                rem = max(1, len(script_tokens) - left - 1)
                step = max(40.0, (total_dur_ms - lt) / rem)
                st = lt + (i - left - 1) * step
                en = st + step
            else:
                rt = starts[right] if right is not None else total_dur_ms
                assert right is not None
                step = max(40.0, rt / max(1, right))
                st = i * step
                en = st + step
            starts[i] = float(max(0.0, st))
            ends[i] = float(max(starts[i] + 40.0, en))

        st_v = float(starts[i])
        en_v = float(max(st_v + 40.0, ends[i]))
        out.append({"word": tok, "start_ms": round(st_v, 1), "end_ms": round(en_v, 1)})
    return out


def slice_sfx(clip: np.ndarray, start_ms: float, dur_ms: float) -> np.ndarray:
    s = max(0, int(round((start_ms / 1000.0) * SR)))
    n = max(1, int(round((dur_ms / 1000.0) * SR)))
    seg = clip[s : s + n].copy()
    fi = min(len(seg) // 4, int(0.015 * SR))
    fo = min(len(seg) // 3, int(0.04 * SR))
    if fi > 1:
        seg[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        seg[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return seg


def format_chapter(sec: float) -> str:
    s = max(0, int(round(sec)))
    m, r = divmod(s, 60)
    return f"{m}:{r:02d}"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    sfx_lib, sfx_meta = audio_v4.load_real_sfx()

    vo_chunks: list[np.ndarray] = []
    bgm_chunks: list[np.ndarray] = []
    all_words: list[dict[str, Any]] = []
    seg_manifests: list[dict[str, Any]] = []
    sfx_cues: list[tuple[str, float, float, bool]] = []
    riser_cues: list[float] = []
    mute_windows: list[tuple[float, float]] = []

    cursor_s = 0.0
    for s_idx, seg in enumerate(SEGMENTS):
        seg_id = seg["id"]
        print(f"[{s_idx+1}/{len(SEGMENTS)}] {seg_id}...")
        seg_start_s = cursor_s
        lead_s = seg["lead_pause_ms"] / 1000.0
        tail_s = seg["tail_pause_ms"] / 1000.0

        seg_vo_parts: list[np.ndarray] = [np.zeros((int(round(lead_s * SR)), 2), dtype=np.float32)]
        local_s = lead_s
        part_timings: list[dict[str, Any]] = []
        sent_timings: list[dict[str, Any]] = []

        # Inject a bonus second-voice AI Overview line into #4 right after @chudlife31 types the prompt!
        for p_idx, part_text in enumerate(seg["narration_parts"]):
            part_start_local = local_s
            sents = split_sentences(part_text)
            for si, sent in enumerate(sents):
                role = pick_role_for_sentence(seg_id, p_idx, sent)
                profile = audio_v4.PROFILES[role]
                # Pre-pause for deadpan comic beat
                if role == "host_deadpan" and si > 0:
                    pre_p = 0.24
                    seg_vo_parts.append(np.zeros((int(round(pre_p * SR)), 2), dtype=np.float32))
                    local_s += pre_p

                wav_p = OUT_DIR / f"{seg_id}_p{p_idx}_s{si}_{role}.wav"
                wjson_p = OUT_DIR / f"{seg_id}_p{p_idx}_s{si}_{role}.words.json"
                if wav_p.exists() and wjson_p.exists():
                    sr, data = wavfile.read(wav_p)
                    assert sr == SR
                    arr = data.astype(np.float32)
                    aligned = json.loads(wjson_p.read_text())
                else:
                    arr, raw_w = audio_v4.synthesize_line_kokoro(sent, profile, wav_p)
                    dur_ms = (len(arr) / SR) * 1000.0
                    aligned = align_verbatim_words(sent, raw_w, dur_ms)
                    wjson_p.write_text(json.dumps(aligned))

                sent_global_st = seg_start_s + local_s
                dur_s = len(arr) / SR
                for w in aligned:
                    all_words.append(
                        {
                            "segment_id": seg_id,
                            "part_index": p_idx,
                            "sentence_index": si,
                            "role": role,
                            "word": w["word"],
                            "start_s": round(sent_global_st + float(w["start_ms"]) / 1000.0, 3),
                            "end_s": round(sent_global_st + float(w["end_ms"]) / 1000.0, 3),
                        }
                    )
                sent_timings.append(
                    {
                        "part_index": p_idx,
                        "sentence_index": si,
                        "role": role,
                        "text": sent,
                        "start_s": round(sent_global_st, 3),
                        "end_s": round(sent_global_st + dur_s, 3),
                    }
                )
                seg_vo_parts.append(arr)
                local_s += dur_s

                if si < len(sents) - 1:
                    gap_s = 0.16 if role != "host_deadpan" else 0.28
                    seg_vo_parts.append(np.zeros((int(round(gap_s * SR)), 2), dtype=np.float32))
                    local_s += gap_s

            # Extra beat: insert af_bella speaking the AI Overview greeting inside #4!
            if seg_id == "07_num04_just_born" and p_idx == 0:
                ai_gap = 0.25
                seg_vo_parts.append(np.zeros((int(round(ai_gap * SR)), 2), dtype=np.float32))
                local_s += ai_gap
                ai_text = "Welcome to the world! It is amazing you can already type so well!"
                ai_wav = OUT_DIR / "07_num04_just_born_ai_reply_af_bella.wav"
                ai_wjson = OUT_DIR / "07_num04_just_born_ai_reply_af_bella.words.json"
                if ai_wav.exists() and ai_wjson.exists():
                    sr, data = wavfile.read(ai_wav)
                    arr = data.astype(np.float32)
                    aligned = json.loads(ai_wjson.read_text())
                else:
                    arr, raw_w = audio_v4.synthesize_line_kokoro(ai_text, audio_v4.PROFILES["ai_voice"], ai_wav)
                    aligned = align_verbatim_words(ai_text, raw_w, (len(arr) / SR) * 1000.0)
                    ai_wjson.write_text(json.dumps(aligned))
                ai_st = seg_start_s + local_s
                for w in aligned:
                    all_words.append(
                        {
                            "segment_id": seg_id,
                            "part_index": p_idx,
                            "sentence_index": 99,
                            "role": "ai_voice",
                            "word": w["word"],
                            "start_s": round(ai_st + float(w["start_ms"]) / 1000.0, 3),
                            "end_s": round(ai_st + float(w["end_ms"]) / 1000.0, 3),
                        }
                    )
                sent_timings.append(
                    {
                        "part_index": p_idx,
                        "sentence_index": 99,
                        "role": "ai_voice",
                        "text": ai_text,
                        "start_s": round(ai_st, 3),
                        "end_s": round(ai_st + len(arr) / SR, 3),
                    }
                )
                seg_vo_parts.append(arr)
                local_s += len(arr) / SR

            part_timings.append(
                {
                    "part_index": p_idx,
                    "start_s": round(seg_start_s + part_start_local, 3),
                    "end_s": round(seg_start_s + local_s, 3),
                    "duration_s": round(local_s - part_start_local, 3),
                }
            )
            if p_idx < len(seg["narration_parts"]) - 1:
                pg = 0.28
                seg_vo_parts.append(np.zeros((int(round(pg * SR)), 2), dtype=np.float32))
                local_s += pg

        seg_vo_parts.append(np.zeros((int(round(tail_s * SR)), 2), dtype=np.float32))
        local_s += tail_s
        seg_vo = np.vstack(seg_vo_parts).astype(np.float32)
        if seg_id == "00_cold_open":
            spf = SR // 30
            rem = len(seg_vo) % spf
            if rem != 0:
                pad_n = spf - rem
                seg_vo = np.vstack([seg_vo, np.zeros((pad_n, 2), dtype=np.float32)])
                local_s += pad_n / SR
        seg_dur_s = len(seg_vo) / SR

        # Build mood-matched BGM bed for this segment
        gain_map = {"organ": 0.65, "piano": 0.78, "piano_outro": 0.78, "hype": 0.88, "drums": 0.85, "trap": 0.82, "brass": 0.78}
        seg_bgm = make_bgm_bed(seg["mood"], seg_dur_s, seed=300 + s_idx)
        if len(seg_bgm) > len(seg_vo):
            seg_bgm = seg_bgm[: len(seg_vo)]
        elif len(seg_bgm) < len(seg_vo):
            seg_bgm = np.vstack([seg_bgm, np.zeros((len(seg_vo) - len(seg_bgm), 2), dtype=np.float32)])
        fi = min(len(seg_bgm) // 4, int(0.18 * SR))
        fo = min(len(seg_bgm) // 3, int((1.2 if seg_id == "12_outro" else 0.16) * SR))
        if fi > 1:
            seg_bgm[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
        if fo > 1:
            seg_bgm[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
        seg_bgm *= gain_map.get(seg["mood"], 0.70)

        # Schedule back-timed risers & real SFX accents per segment
        if s_idx > 0 and seg_id != "11_num01_punch":
            riser_cues.append(seg_start_s)
            sfx_cues.append(("impact_cine", seg_start_s + 0.02, 0.44, True))
        if seg_id == "00_cold_open":
            seg0_words = [w for w in all_words if w["segment_id"] == "00_cold_open"]
            def _wt(sub: str, fallback: float) -> float:
                hit = next((w["start_s"] for w in seg0_words if sub in w["word"].lower()), None)
                return hit if hit is not None else fallback
            sfx_cues.extend([
                ("whoosh_fast", seg_start_s + 0.06, 0.44, False),
                ("camera_shutter", _wt("billionaire", 1.8), 0.36, False),
                ("ui_pop_dry", _wt("google", 3.8), 0.40, False),
                ("bass_hit_short", _wt("roblox", 5.8), 0.46, True),
                ("chime_crystal", _wt("monkey", 8.2), 0.36, False),
                ("impact_cine", part_timings[1]["start_s"] if len(part_timings) > 1 else seg_start_s + 9.5, 0.46, True),
            ])
        elif seg_id == "01_num10_penguin":
            sfx_cues.append(("paper_move", seg_start_s + 6.0, 0.36, False))
        elif seg_id == "02_num09_mcnibble":
            # Find sentence mentioning "product" or "McNibble" for hard mute!
            p_sent = next((x for x in sent_timings if "mcnibble" in x["text"].lower() or "product" in x["text"].lower()), None)
            sfx_cues.append(("marker_line", seg_start_s + 8.0, 0.44, False))
            if p_sent:
                mute_windows.append((p_sent["start_s"] - (4.0 / 30.0), p_sent["start_s"] + 0.04))
                sfx_cues.append(("bass_hit_short", p_sent["start_s"] + 0.2, 0.56, True))
            sfx_cues.append(("paper_move", part_timings[1]["start_s"] + 0.5, 0.38, False))
        elif seg_id == "03_num08_maxxing_mogging":
            sfx_cues.extend([
                ("ui_pop_dry", part_timings[1]["start_s"] + 0.5, 0.38, False),
                ("bubble_pop", part_timings[1]["start_s"] + 12.0, 0.36, False),
            ])
        elif seg_id == "04_num07_he_is_20":
            sfx_cues.extend([
                ("clock_tick", seg_start_s + 5.0, 0.34, False),
                ("clock_tick", seg_start_s + 9.0, 0.34, False),
                ("chime_crystal", part_timings[1]["start_s"] + 11.0, 0.32, False),
            ])
            f_sent = next((x for x in sent_timings if "turned 21" in x["text"].lower()), None)
            if f_sent:
                mute_windows.append((f_sent["start_s"] - (4.0 / 30.0), f_sent["start_s"] + 0.03))
                sfx_cues.append(("bass_hit_short", f_sent["start_s"] + 0.05, 0.46, True))
        elif seg_id == "05_num06_viking_row":
            sfx_cues.extend([
                ("bass_hit_short", seg_start_s + 5.0, 0.50, True),
                ("whoosh_fast", part_timings[1]["start_s"] + 0.4, 0.38, False),
            ])
        elif seg_id == "06_num05_beggars":
            b_sent = next((x for x in sent_timings if "somebody get these beggars" in x["text"].lower()), None)
            if b_sent:
                mute_windows.append((b_sent["start_s"] - (4.0 / 30.0), b_sent["start_s"] + 0.02))
                sfx_cues.append(("impact_cine", b_sent["start_s"], 0.48, True))
        elif seg_id == "07_num04_just_born":
            ai_s = next((x for x in sent_timings if x["role"] == "ai_voice"), None)
            if ai_s:
                t_start = max(seg_start_s + 4.5, ai_s["start_s"] - 2.3)
                q = "hi, I was just born"
                for k, ch in enumerate(q):
                    if ch != " ":
                        sfx_cues.append(("typekey_hard" if k % 2 == 0 else "typekey_soft", t_start + k * 0.095, 0.24, False))
                sfx_cues.append(("ui_click", t_start + len(q) * 0.095 + 0.2, 0.44, False))
                sfx_cues.append(("ui_pop_dry", ai_s["start_s"] - 0.14, 0.44, False))
                sfx_cues.append(("sparkle", ai_s["start_s"] - 0.02, 0.34, False))
        elif seg_id == "08_num03_gucci_morty":
            dead_s = next((x for x in sent_timings if "that's it" in x["text"].lower()), None)
            if dead_s:
                mute_windows.append((dead_s["start_s"] - (4.0 / 30.0), dead_s["start_s"] + 0.04))
            sfx_cues.append(("sparkle", seg_start_s + 3.0, 0.34, False))
            sfx_cues.append(("bubble_pop", part_timings[1]["start_s"] + 10.0, 0.36, False))
        elif seg_id == "09_num02_huss":
            h_sent = next((x for x in sent_timings if "in this town" in x["text"].lower()), None)
            if h_sent:
                mute_windows.append((h_sent["start_s"] - (4.0 / 30.0), h_sent["start_s"] + 0.05))
                sfx_cues.append(("bass_hit_short", h_sent["start_s"] + 0.02, 0.54, True))
            # Rhythmic bass thumps mirroring "huss, huss, huss" beat energy in part 2
            p2 = part_timings[1]["start_s"]
            for k in range(3):
                sfx_cues.append(("bass_hit_short", p2 + 0.4 + k * 0.55, 0.36, True))
            sfx_cues.append(("bubble_pop", p2 + 4.0, 0.38, False))
            sfx_cues.append(("bubble_pop", p2 + 8.5, 0.42, False))
        elif seg_id == "11_num01_punch":
            mute_windows.append((seg_start_s - 0.25, seg_start_s + 0.05))
            sfx_cues.append(("chime_crystal", seg_start_s + 0.12, 0.34, False))

        vo_chunks.append(seg_vo)
        bgm_chunks.append(seg_bgm)
        seg_manifests.append(
            {
                "id": seg_id,
                "chapter": seg["chapter"],
                "rank_label": seg["rank_label"],
                "title": seg["title"],
                "subtitle": seg["subtitle"],
                "date_tag": seg["date_tag"],
                "accent": seg["accent"],
                "accent_alt": seg["accent_alt"],
                "mood": seg["mood"],
                "start_s": round(seg_start_s, 3),
                "end_s": round(seg_start_s + seg_dur_s, 3),
                "duration_s": round(seg_dur_s, 3),
                "parts": part_timings,
                "sentences": sent_timings,
            }
        )
        cursor_s += seg_dur_s

    full_vo = np.vstack(vo_chunks).astype(np.float32)
    full_bgm = np.vstack(bgm_chunks).astype(np.float32)
    full_bgm = audio_v4.apply_bgm_hard_mutes(full_bgm, mute_windows, fade_ms=10.0)

    full_sfx = np.zeros_like(full_vo, dtype=np.float32)
    for rt in riser_cues:
        audio_v4.place_riser_before(full_sfx, sfx_lib["riser_sweep"], hit_time_s=rt, dur_s=0.72, gain=0.34)
    for name, ts, gain, phone_click in sfx_cues:
        audio_v4.mix_sfx_peak_aligned(
            full_sfx,
            sfx_lib[name],
            ts,
            peak_offset_ms=sfx_meta[name]["peak_offset_ms"],
            gain=gain,
            layer_phone_transient=phone_click,
            click_clip=sfx_lib["ui_click"],
        )

    # Extra crisp nibble crunch right on #9 tiny bite
    mc = next(s for s in seg_manifests if s["id"] == "02_num09_mcnibble")
    crunch_short = slice_sfx(sfx_lib["crunch_bite"], 1420.0, 420.0)
    audio_v4.mix_sfx_peak_aligned(full_sfx, crunch_short, mc["start_s"] + 13.5, peak_offset_ms=170.0, gain=0.40)

    vo_wav = OUT_DIR / "full_v4_vo.wav"
    bgm_wav = OUT_DIR / "full_v4_bgm.wav"
    sfx_wav = OUT_DIR / "full_v4_sfx.wav"
    master_wav = OUT_DIR / "full_v4_master.wav"
    wavfile.write(vo_wav, SR, np.clip(full_vo, -1.0, 1.0).astype(np.float32))
    wavfile.write(bgm_wav, SR, np.clip(full_bgm, -1.0, 1.0).astype(np.float32))
    wavfile.write(sfx_wav, SR, np.clip(full_sfx, -1.0, 1.0).astype(np.float32))

    audio_v4.sidechain_and_loudnorm(vo_wav, bgm_wav, sfx_wav, master_wav, bgm_vol=0.72, sfx_vol=0.65)
    master_m4a = PUBLIC_DIR / "full_v4_audio.m4a"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(master_wav),
            "-c:a", "aac", "-b:a", "224k", "-ar", "48000", "-ac", "2",
            str(master_m4a),
        ],
        check=True,
    )

    total_s = len(full_vo) / SR
    chapters = [f"{format_chapter(s['start_s'])} {s['chapter']}" for s in seg_manifests]
    (ROOT / "output" / "youtube_chapters_v4.txt").write_text("\n".join(chapters) + "\n")

    manifest = {
        "fps": 30,
        "width": 1920,
        "height": 1080,
        "total_s": round(total_s, 3),
        "total_frames": int(round(total_s * 30)),
        "segments": seg_manifests,
        "words": all_words,
        "mute_windows": [{"start_s": round(a, 3), "end_s": round(b, 3)} for a, b in mute_windows],
        "chapters": chapters,
    }
    (PUBLIC_DIR / "full_v4_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"DONE full v4 audio: {total_s:.2f}s ({manifest['total_frames']} frames), {len(all_words)} verbatim-aligned words")
    print("\n".join(chapters))


if __name__ == "__main__":
    main()
