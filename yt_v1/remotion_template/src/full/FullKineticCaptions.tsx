import React, { useMemo } from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { FullWord } from "./fullTypes";

type CueGroup = {
  segment_id: string;
  part_index: number;
  role: string;
  start_s: number;
  end_s: number;
  words: FullWord[];
};

const ROLE_TAG: Record<string, { label: string; color: string }> = {
  official_dry: { label: "QUOTE · DRY", color: "#E2C044" },
  host_deadpan: { label: "DEADPAN", color: "#FF6B6B" },
};

export const FullKineticCaptions: React.FC<{ words: FullWord[] }> = ({ words }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const groups = useMemo<CueGroup[]>(() => {
    const out: CueGroup[] = [];
    let cur: FullWord[] = [];
    for (const w of words) {
      if (w.role === "ai_voice") {
        // AI Overview streams visually inside its own card in #4
        if (cur.length > 0) {
          out.push({
            segment_id: cur[0].segment_id,
            part_index: cur[0].part_index,
            role: cur[0].role,
            start_s: cur[0].start_s,
            end_s: cur[cur.length - 1].end_s + 0.12,
            words: cur,
          });
          cur = [];
        }
        continue;
      }
      if (cur.length > 0) {
        const prev = cur[cur.length - 1];
        const gap = w.start_s - prev.end_s;
        const chars = cur.reduce((s, x) => s + x.word.length + 1, 0) + w.word.length;
        const punct = /[.?!:;]$/.test(prev.word);
        if (
          prev.segment_id !== w.segment_id ||
          prev.part_index !== w.part_index ||
          prev.sentence_index !== w.sentence_index ||
          gap > 0.42 ||
          punct ||
          cur.length >= 6 ||
          chars > 38
        ) {
          out.push({
            segment_id: cur[0].segment_id,
            part_index: cur[0].part_index,
            role: cur[0].role,
            start_s: cur[0].start_s,
            end_s: cur[cur.length - 1].end_s + 0.12,
            words: cur,
          });
          cur = [];
        }
      }
      cur.push(w);
    }
    if (cur.length > 0) {
      out.push({
        segment_id: cur[0].segment_id,
        part_index: cur[0].part_index,
        role: cur[0].role,
        start_s: cur[0].start_s,
        end_s: cur[cur.length - 1].end_s + 0.16,
        words: cur,
      });
    }
    for (let i = 0; i < out.length - 1; i++) {
      if (out[i].end_s > out[i + 1].start_s - 0.01) {
        out[i].end_s = Math.max(out[i].start_s + 0.04, out[i + 1].start_s - 0.01);
      }
    }
    return out;
  }, [words]);

  const g = groups.find((x) => t >= x.start_s - 0.02 && t <= x.end_s);
  if (!g) return null;

  let activeIdx = 0;
  for (let i = 0; i < g.words.length; i++) {
    if (t >= g.words[i].start_s - 0.01) activeIdx = i;
  }

  const pop = interpolate(t - g.start_s, [0, 0.07], [0.96, 1.0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const tag = ROLE_TAG[g.role];

  return (
    <div
      style={{
        position: "absolute",
        bottom: 42,
        left: 0,
        right: 0,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        pointerEvents: "none",
        zIndex: 90,
      }}
    >
      {tag && (
        <div
          style={{
            marginBottom: 8,
            padding: "3px 14px",
            borderRadius: 99,
            backgroundColor: "rgba(9, 13, 22, 0.86)",
            border: `2px solid ${tag.color}`,
            color: tag.color,
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 13,
            letterSpacing: 2,
          }}
        >
          ● {tag.label}
        </div>
      )}
      <div
        style={{
          padding: "12px 26px",
          borderRadius: 16,
          backgroundColor: "rgba(8, 11, 20, 0.80)",
          border: "2px solid rgba(255,255,255,0.14)",
          boxShadow: "0 14px 40px rgba(0,0,0,0.48)",
          transform: `scale(${pop})`,
          display: "flex",
          gap: 13,
          whiteSpace: "nowrap",
        }}
      >
        {g.words.map((w, idx) => {
          const isCur = idx === activeIdx;
          return (
            <span
              key={`${w.start_s}-${idx}`}
              style={{
                fontFamily: "MontserratBlack, sans-serif",
                fontSize: 40,
                lineHeight: 1.06,
                textTransform: "uppercase",
                color: isCur ? "#FFD93D" : "#FFFFFF",
                textShadow: isCur
                  ? "0 3px 0 #0A0F1C, 0 0 20px rgba(255,217,61,0.4)"
                  : "0 3px 0 #0A0F1C",
                transform: isCur ? "translateY(-2px) scale(1.05)" : "none",
                display: "inline-block",
              }}
            >
              {w.word}
            </span>
          );
        })}
      </div>
    </div>
  );
};
