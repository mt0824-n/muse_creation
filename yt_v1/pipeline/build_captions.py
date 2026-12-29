"""Generate styled 16:9 .ass kinetic word-highlighted captions + uploadable .srt."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

ROOT = Path(os.environ.get("YT_PROJECT_DIR", str(Path(__file__).resolve().parent.parent)))
OUTPUT_DIR = ROOT / "output"


def ass_escape(text: str) -> str:
    """Strip ASS control characters '{' and '\\' per pipeline invariants."""
    return text.replace("{", "").replace("}", "").replace("\\", "").strip()


def fmt_ass(ms: float) -> str:
    ms = max(0, int(round(ms)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, cs_ms = divmod(rem, 1000)
    return f"{h}:{m:02d}:{s:02d}.{cs_ms // 10:02d}"


def fmt_srt(ms: float) -> str:
    ms = max(0, int(round(ms)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, milli = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{milli:03d}"


def group_words_into_cues(words: list[dict[str, Any]], max_words: int = 6, max_chars: int = 38) -> list[list[dict[str, Any]]]:
    """Chunk words into readable 16:9 documentary caption lines (break on pauses/punctuation)."""
    groups: list[list[dict[str, Any]]] = []
    cur: list[dict[str, Any]] = []
    for i, w in enumerate(words):
        if cur:
            prev = cur[-1]
            same_seg = prev["segment_id"] == w["segment_id"] and prev["part_index"] == w["part_index"]
            gap_ms = w["start_ms"] - prev["end_ms"]
            cur_len = sum(len(x["word"]) + 1 for x in cur) + len(w["word"])
            ends_punct = bool(re.search(r"[.?!:;]$", prev["word"]))
            if (not same_seg) or gap_ms > 380 or ends_punct or len(cur) >= max_words or cur_len > max_chars:
                groups.append(cur)
                cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    return groups


def build_ass_content(groups: list[list[dict[str, Any]]]) -> str:
    header = """[Script Info]
Title: Top 10 Viral Memes of 2026
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: DocCap,Montserrat Black,46,&H00FFFFFF,&H003DD9FF,&H000A0F1C,&H96000000,-1,0,0,0,100,100,0.5,0,1,4,2,2,140,140,42,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events: list[tuple[int, int, str]] = []
    for gi, g in enumerate(groups):
        if not g:
            continue
        next_group_st = groups[gi + 1][0]["start_ms"] if gi + 1 < len(groups) else None
        for active_idx, active_w in enumerate(g):
            st = int(round(active_w["start_ms"] / 10.0)) * 10
            if active_idx + 1 < len(g):
                en = int(round(g[active_idx + 1]["start_ms"] / 10.0)) * 10
            else:
                en = int(round((active_w["end_ms"] + 90) / 10.0)) * 10
                if next_group_st is not None:
                    en = min(en, int(round(next_group_st / 10.0)) * 10 - 10)
            en = max(st + 20, en)
            parts: list[str] = []
            for j, token in enumerate(g):
                txt = ass_escape(token["word"]).upper()
                if not txt:
                    continue
                if j == active_idx:
                    parts.append(r"{\c&H003DD9FF&}" + txt + r"{\c&H00FFFFFF&}")
                else:
                    parts.append(txt)
            if parts:
                events.append((st, en, " ".join(parts)))

    # Strict monotonic clamp at 10 ms ASS centisecond granularity (zero overlaps)
    events.sort(key=lambda e: e[0])
    clamped: list[tuple[int, int, str]] = []
    for st, en, text in events:
        if clamped:
            pst, pen, ptext = clamped[-1]
            if st < pen:
                new_pen = max(pst + 10, st)
                clamped[-1] = (pst, new_pen, ptext)
                if st < new_pen:
                    st = new_pen
        en = max(st + 10, en)
        clamped.append((st, en, text))

    lines = [
        f"Dialogue: 0,{fmt_ass(st)},{fmt_ass(en)},DocCap,,0,0,0,,{text}"
        for st, en, text in clamped
    ]
    return header + "\n".join(lines) + "\n"


def build_srt_content(groups: list[list[dict[str, Any]]]) -> str:
    blocks: list[str] = []
    for idx, g in enumerate(groups, start=1):
        st = g[0]["start_ms"]
        en = max(st + 350, g[-1]["end_ms"] + 100)
        text = " ".join(w["word"].strip() for w in g)
        blocks.append(f"{idx}\n{fmt_srt(st)} --> {fmt_srt(en)}\n{text}")
    return "\n\n".join(blocks) + "\n"


def main() -> None:
    words = json.loads((OUTPUT_DIR / "words.json").read_text())
    groups = group_words_into_cues(words, max_words=6, max_chars=40)
    (OUTPUT_DIR / "captions.ass").write_text(build_ass_content(groups))
    (OUTPUT_DIR / "captions.srt").write_text(build_srt_content(groups))
    print(f"Wrote {len(groups)} caption cues to captions.ass and captions.srt.")


if __name__ == "__main__":
    main()
