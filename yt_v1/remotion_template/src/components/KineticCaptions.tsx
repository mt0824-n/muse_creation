import React, { useMemo } from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { WordCue } from "../types";

type CueGroup = {
  role: string;
  line_id: string;
  start_s: number;
  end_s: number;
  words: WordCue[];
};

const ROLE_BADGE: Record<string, { label: string; color: string }> = {
  ai_voice: { label: "AI VOICE", color: "#4DA3FF" },
  official_dry: { label: "NARRATOR · DRY", color: "#E2C044" },
  host_deadpan: { label: "DEADPAN", color: "#FF6B6B" },
};

export const KineticCaptions: React.FC<{ words: WordCue[] }> = ({ words }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const groups = useMemo<CueGroup[]>(() => {
    const out: CueGroup[] = [];
    let cur: WordCue[] = [];
    for (const w of words) {
      if (cur.length > 0) {
        const prev = cur[cur.length - 1];
        const gap = w.start_s - prev.end_s;
        const chars = cur.reduce((s, x) => s + x.word.length + 1, 0) + w.word.length;
        const punct = /[.?!:;]$/.test(prev.word);
        if (prev.line_id !== w.line_id || gap > 0.42 || punct || cur.length >= 6 || chars > 38) {
          out.push({
            role: cur[0].role,
            line_id: cur[0].line_id,
            start_s: cur[0].start_s,
            end_s: cur[cur.length - 1].end_s + 0.14,
            words: cur,
          });
          cur = [];
        }
      }
      cur.push(w);
    }
    if (cur.length > 0) {
      out.push({
        role: cur[0].role,
        line_id: cur[0].line_id,
        start_s: cur[0].start_s,
        end_s: cur[cur.length - 1].end_s + 0.18,
        words: cur,
      });
    }
    // Clamp strictly so two groups never overlap simultaneously
    for (let i = 0; i < out.length - 1; i++) {
      if (out[i].end_s > out[i + 1].start_s - 0.01) {
        out[i].end_s = Math.max(out[i].start_s + 0.05, out[i + 1].start_s - 0.01);
      }
    }
    return out;
  }, [words]);

  const activeGroup = groups.find((g) => t >= g.start_s - 0.02 && t <= g.end_s);
  if (!activeGroup) return null;

  // Hide bottom captions during the brief Google AI reply since the card itself streams every word!
  if (activeGroup.line_id === "04_google_ai") return null;

  const badge = ROLE_BADGE[activeGroup.role];
  const localT = t - activeGroup.start_s;
  const pop = interpolate(localT, [0, 0.08], [0.95, 1.0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Determine exact single highlighted word
  let activeIdx = 0;
  for (let i = 0; i < activeGroup.words.length; i++) {
    if (t >= activeGroup.words[i].start_s - 0.01) activeIdx = i;
  }

  return (
    <div
      style={{
        position: "absolute",
        bottom: 52,
        left: 0,
        right: 0,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        pointerEvents: "none",
        zIndex: 80,
      }}
    >
      {badge && (
        <div
          style={{
            marginBottom: 10,
            padding: "4px 14px",
            borderRadius: 999,
            backgroundColor: "rgba(10, 14, 24, 0.85)",
            border: `2px solid ${badge.color}`,
            color: badge.color,
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 16,
            letterSpacing: 2,
          }}
        >
          ● {badge.label}
        </div>
      )}
      <div
        style={{
          padding: "14px 30px",
          borderRadius: 16,
          backgroundColor: "rgba(8, 11, 20, 0.78)",
          border: "2px solid rgba(255,255,255,0.14)",
          boxShadow: "0 14px 40px rgba(0,0,0,0.45)",
          transform: `scale(${pop})`,
          display: "flex",
          gap: 14,
          flexWrap: "nowrap",
          whiteSpace: "nowrap",
        }}
      >
        {activeGroup.words.map((w, idx) => {
          const isCurrent = idx === activeIdx;
          return (
            <span
              key={`${w.start_s}-${idx}`}
              style={{
                fontFamily: "MontserratBlack, sans-serif",
                fontSize: 44,
                lineHeight: 1.08,
                textTransform: "uppercase",
                color: isCurrent ? "#FFD93D" : "#FFFFFF",
                textShadow: isCurrent
                  ? "0 3px 0 #0A0F1C, 0 0 22px rgba(255,217,61,0.45)"
                  : "0 3px 0 #0A0F1C",
                transform: isCurrent ? "translateY(-3px) scale(1.05)" : "translateY(0px) scale(1)",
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
