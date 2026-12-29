import React, { useMemo } from "react";
import {
  AbsoluteFill,
  Img,
  Loop,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type { FullSegment } from "./fullTypes";
import { DotGridBackdrop, PolaroidCard, QuoteSlip, RankBadge } from "./SharedUI";

/* ---------- 10: HONORABLE MENTIONS ---------- */
export const HonorableMentionsFull: React.FC<{ seg: FullSegment }> = ({ seg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const split = seg.duration_s * 0.45;

  return (
    <AbsoluteFill>
      <DotGridBackdrop topColor="#1E183A" botColor="#0B0917" />
      <RankBadge rank="HM" title="HONORABLE MENTIONS" dateTag="JULY & SEPT 2026" accent="#A78BFA" darkText />

      {/* Left: Jimothy the Raccoon */}
      <div style={{ position: "absolute", left: 78, top: 155, width: 840, height: 730, borderRadius: 22, overflow: "hidden", border: "3px solid #34D399", backgroundColor: "#0F172A", boxShadow: "0 26px 70px rgba(0,0,0,0.6)" }}>
        <Img src={staticFile("media/seattle_skyline.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", opacity: 0.35 }} />
        <Img src={staticFile("media/meme_hm_raccoon.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: t < split ? 1 : 0.72 }} />
        <Img src={staticFile("media/cut_raccoon.png")} style={{ position: "absolute", right: 24, bottom: 24, width: 220, filter: "drop-shadow(0 16px 24px rgba(0,0,0,0.7))" }} />
        <div style={{ position: "absolute", left: 26, top: 26, backgroundColor: "#34D399", color: "#0B0F1A", fontFamily: "MontserratBlack, sans-serif", fontSize: 18, padding: "6px 16px", borderRadius: 99 }}>
          JULY MEME OF THE MONTH
        </div>
        <div style={{ position: "absolute", left: 28, bottom: 32, fontFamily: "BebasNeueBold, sans-serif", fontSize: 78, color: "#FFFFFF", textShadow: "0 6px 0 #0B0F1A", lineHeight: 0.92 }}>
          JIMOTHY THE RACCOON
        </div>
      </div>

      {/* Right: Malfoid */}
      <div style={{ position: "absolute", right: 78, top: 155, width: 840, height: 730, borderRadius: 22, border: "3px solid #A78BFA", background: "linear-gradient(150deg, #1E1338 0%, #0D0B18 100%)", boxShadow: "0 26px 70px rgba(0,0,0,0.6)", display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", padding: 48, textAlign: "center" }}>
        <div style={{ backgroundColor: "#A78BFA", color: "#0B0F1A", fontFamily: "MontserratBlack, sans-serif", fontSize: 18, padding: "8px 20px", borderRadius: 99, marginBottom: 24 }}>
          SEPT 2026 · KYM COMMUNITY POLL #1
        </div>
        <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 132, color: "#FFFFFF", lineHeight: 0.88 }}>
          MALFOID
        </div>
        <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 26, color: "#CBD5E1", marginTop: 22, lineHeight: 1.35 }}>
          Anime-style gender-swapped Draco Malfoy fan art wave
        </div>
        <div style={{ marginTop: 34, backgroundColor: "#FFD93D", color: "#0B0F1A", fontFamily: "MontserratBlack, sans-serif", fontSize: 22, padding: "12px 26px", borderRadius: 12, transform: "rotate(-2deg)" }}>
          DID SHE GET ROBBED? COMMENT BELOW!
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 11: #1 PUNCH THE MONKEY ---------- */
const seeded = (seed: number) => {
  const x = Math.sin(seed * 9301 + 49297) * 233280;
  return x - Math.floor(x);
};

export const PunchFull: React.FC<{ seg: FullSegment }> = ({ seg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p2 = (seg.parts[1]?.start_s ?? seg.start_s + 20) - seg.start_s;
  const p3 = (seg.parts[2]?.start_s ?? seg.start_s + 45) - seg.start_s;

  const motes = useMemo(
    () =>
      Array.from({ length: 24 }, (_, i) => ({
        x0: seeded(i * 3 + 1) * 1920,
        y0: seeded(i * 3 + 2) * 1080,
        r: 2.5 + seeded(i * 3 + 3) * 4.5,
        speed: 0.35 + seeded(i * 5 + 4) * 0.5,
        phase: seeded(i * 7 + 5) * Math.PI * 2,
      })),
    [],
  );

  const fadeIn = interpolate(frame, [0, 16], [0, 1], { extrapolateRight: "clamp" });

  // Part 1: Serene 2.5D orbit parallax of Punch hugging plush orangutan
  if (t < p2) {
    return (
      <AbsoluteFill style={{ opacity: fadeIn, backgroundColor: "#0E0C0A" }}>
        <Loop durationInFrames={Math.round(7.9 * fps)}>
          <OffthreadVideo src={staticFile("media/punch_parallax_8s.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </Loop>
        <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, rgba(255,215,130,0.05), rgba(12,10,8,0.62))" }} />
        <svg width="1920" height="1080" style={{ position: "absolute", inset: 0 }}>
          {motes.map((m, i) => (
            <circle
              key={i}
              cx={(m.x0 + frame * m.speed) % 1920}
              cy={(m.y0 - frame * m.speed * 0.5 + 1080) % 1080}
              r={m.r}
              fill="#FFE8A3"
              opacity={0.28 + 0.3 * Math.sin(frame * 0.04 + m.phase)}
            />
          ))}
        </svg>
        <RankBadge rank="#1" title="PUNCH THE MONKEY" dateTag="MEME OF 2026" accent="#FBBF24" darkText />
      </AbsoluteFill>
    );
  }

  // Part 2: 2026 Timeline + real CC BY-SA 4.0 Japanese macaque photos
  if (t < p3) {
    const lf = t - p2;
    const milestones = [
      { date: "FEB 2026", label: "Viral Breakout", sub: "Ichikawa City Zoo" },
      { date: "SPRING", label: "#KeepGoingPunch", sub: "IKEA Orangutan Plush" },
      { date: "OCT 2026", label: "Halloween Costumes", sub: "Global Fan Love" },
      { date: "DEC 11", label: "Global Tributes", sub: "Searches Doubled" },
    ];
    return (
      <AbsoluteFill>
        <DotGridBackdrop topColor="#2B2111" botColor="#0D0A06" />
        <RankBadge rank="#1" title="PUNCH THE MONKEY" dateTag="FEB – DEC 2026" accent="#FBBF24" darkText />

        <PolaroidCard src="media/macaque_juv.jpg" label="JAPANESE MACAQUE" sublabel="CC BY-SA 4.0 · Frank Schulenburg" x={370} y={405} width={420} height={270} rot={-3} delay={Math.round(p2 * fps) + 4} />
        <PolaroidCard src="media/macaque_head.jpg" label="MACACA FUSCATA" sublabel="CC BY-SA 4.0 · Frank Schulenburg" x={1540} y={405} width={420} height={270} rot={3} delay={Math.round(p2 * fps) + 18} />

        {/* Horizontal 2026 timeline */}
        <div style={{ position: "absolute", left: 100, right: 100, top: 615 }}>
          <div style={{ height: 6, backgroundColor: "rgba(251,191,36,0.3)", borderRadius: 99, position: "relative" }}>
            <div style={{ height: "100%", width: `${Math.min(100, (lf / 18) * 100)}%`, backgroundColor: "#FBBF24", borderRadius: 99 }} />
          </div>
          <div style={{ display: "flex", justifyContent: "space-between", marginTop: -18 }}>
            {milestones.map((m, i) => {
              const p = spring({ frame: frame - Math.round((p2 + i * 3.2) * fps), fps, config: { damping: 14, stiffness: 190 } });
              return (
                <div key={m.date} style={{ width: 340, textAlign: "center", transform: `scale(${0.75 + 0.25 * p})`, opacity: interpolate(p, [0, 0.2], [0, 1], { extrapolateRight: "clamp" }) }}>
                  <div style={{ width: 30, height: 30, borderRadius: 99, backgroundColor: "#FBBF24", border: "5px solid #0D0A06", margin: "0 auto 12px auto" }} />
                  <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 38, color: "#FBBF24" }}>{m.date}</div>
                  <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 22, color: "#FFF8EB" }}>{m.label}</div>
                  <div style={{ fontFamily: "sans-serif", fontSize: 16, color: "#CBD5E1" }}>{m.sub}</div>
                </div>
              );
            })}
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // Part 3: Peaceful tribute card over 2.5D parallax tribute scene
  const lf = t - p3;
  const plaqueOp = interpolate(lf, [0.5, 2.0], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#0A0806" }}>
      <Loop durationInFrames={Math.round(6.9 * fps)}>
        <OffthreadVideo src={staticFile("media/tribute_parallax.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </Loop>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, rgba(255,215,130,0.06), rgba(10,8,6,0.72))" }} />
      <svg width="1920" height="1080" style={{ position: "absolute", inset: 0 }}>
        {motes.map((m, i) => (
          <circle
            key={i}
            cx={(m.x0 + frame * m.speed * 0.65) % 1920}
            cy={(m.y0 - frame * m.speed * 0.35 + 1080) % 1080}
            r={m.r}
            fill="#FFE8A3"
            opacity={0.28 + 0.32 * Math.sin(frame * 0.035 + m.phase)}
          />
        ))}
      </svg>
      <div style={{ position: "absolute", left: 88, top: 82, opacity: plaqueOp }}>
        <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 118, color: "#FFF8EB", lineHeight: 0.88, textShadow: "0 8px 34px rgba(0,0,0,0.75)" }}>
          PUNCH
        </div>
        <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 28, color: "#FBBF24", letterSpacing: 4, marginTop: 6 }}>
          2025 – DECEMBER 11, 2026
        </div>
        <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 18, color: "rgba(255,248,235,0.8)", letterSpacing: 2, marginTop: 4 }}>
          ICHIKAWA CITY ZOO · THANK YOU FOR THE HUG
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 12: OUTRO, 2027 WISH & CINEMATIC SEASON-END FINALE ---------- */
const FINALE_MONTAGE = [
  "media/meme_10_penguin.jpg",
  "media/meme_09_burger.jpg",
  "media/meme_08_maxxing.jpg",
  "media/meme_07_backrooms.jpg",
  "media/meme_06_viking.jpg",
  "media/meme_05_odyssey.jpg",
  "media/meme_04_baby_ai.jpg",
  "media/meme_03_aura_kid.jpg",
  "media/huss_court_night.jpg",
  "media/meme_hm_raccoon.jpg",
  "media/meme_01_punch_hug.jpg",
];

export const OutroFull: React.FC<{ seg: FullSegment }> = ({ seg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const fm = seg.finale;
  const p1End = fm?.p1_end_s ?? 17.5;
  const tB1 = fm?.t_b1_s ?? 18.55;
  const tB2 = fm?.t_b2_s ?? 20.11;
  const tB2End = fm?.t_b2_end_s ?? 24.42;
  const tB3 = fm?.t_b3_s ?? 25.42;
  const totalS = fm?.total_outro_s ?? seg.duration_s;

  const cardPop = spring({ frame: frame - 4, fps, config: { damping: 16, stiffness: 150 } });
  const subPulse = 1 + 0.035 * Math.sin(frame * 0.16);
  const sparkles = useMemo(
    () => [
      { x: 9, y: 20, s: 5, sp: 0.04, ph: 0.0 },
      { x: 18, y: 76, s: 4, sp: 0.05, ph: 1.4 },
      { x: 84, y: 22, s: 6, sp: 0.035, ph: 2.2 },
      { x: 92, y: 68, s: 4, sp: 0.055, ph: 3.1 },
      { x: 12, y: 48, s: 3, sp: 0.045, ph: 4.0 },
      { x: 88, y: 45, s: 3.5, sp: 0.042, ph: 0.9 },
      { x: 50, y: 12, s: 4, sp: 0.038, ph: 5.0 },
      { x: 31, y: 86, s: 3.5, sp: 0.048, ph: 2.7 },
      { x: 71, y: 84, s: 4, sp: 0.04, ph: 1.9 },
    ],
    []
  );

  // Part 1: Wish card + Subscribe + Credits (fades down right before the dramatic pause!)
  if (t < p1End + 0.05) {
    const p1FadeOut = interpolate(t, [p1End - 0.7, p1End], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <AbsoluteFill style={{ opacity: p1FadeOut, backgroundColor: "#090D16" }}>
        <DotGridBackdrop topColor="#1B2A4A" botColor="#090D16" />
        <div style={{ position: "absolute", top: 74, left: 0, right: 0, textAlign: "center" }}>
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 112, color: "#FFFFFF", lineHeight: 0.9 }}>
            THAT WAS <span style={{ color: "#FFD93D" }}>2026</span>
          </div>
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 24, color: "#94A3B8", marginTop: 8, letterSpacing: 1 }}>
            WHICH MEME DID I MISS? DROP IT IN THE COMMENTS!
          </div>
        </div>

        {/* Warm New Year 2027 Wish Card */}
        <div
          style={{
            position: "absolute",
            left: 220,
            right: 220,
            top: 268,
            height: 412,
            borderRadius: 28,
            border: "2.5px solid rgba(251,191,36,0.58)",
            background: "linear-gradient(145deg, rgba(30,41,72,0.92), rgba(14,20,38,0.95))",
            boxShadow: "0 30px 90px rgba(0,0,0,0.58), 0 0 90px rgba(251,191,36,0.14)",
            overflow: "hidden",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            textAlign: "center",
            padding: "0 76px",
            transform: `translateY(${(1 - cardPop) * 36}px) scale(${0.92 + 0.08 * cardPop})`,
            opacity: interpolate(cardPop, [0, 0.25], [0, 1], { extrapolateRight: "clamp" }),
          }}
        >
          <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 24%, rgba(251,191,36,0.18), transparent 62%)" }} />
          {sparkles.map((p, idx) => {
            const driftY = Math.sin(frame * p.sp + p.ph) * 10;
            const tw = 0.35 + 0.6 * (0.5 + 0.5 * Math.sin(frame * p.sp * 1.6 + p.ph));
            return (
              <div
                key={idx}
                style={{
                  position: "absolute",
                  left: `${p.x}%`,
                  top: `${p.y}%`,
                  width: p.s * 2,
                  height: p.s * 2,
                  borderRadius: 99,
                  backgroundColor: "#FDE68A",
                  opacity: tw,
                  transform: `translateY(${driftY}px)`,
                  boxShadow: "0 0 12px rgba(253,230,138,0.85)",
                }}
              />
            );
          })}
          <div style={{ position: "relative", display: "inline-block", backgroundColor: "rgba(251,191,36,0.14)", border: "1.5px solid rgba(251,191,36,0.55)", color: "#FCD34D", fontFamily: "MontserratBlack, sans-serif", fontSize: 16, letterSpacing: 3, padding: "8px 22px", borderRadius: 99, marginBottom: 18 }}>
            A WISH FROM @peak land
          </div>
          <div style={{ position: "relative", fontFamily: "BebasNeueBold, sans-serif", fontSize: 92, color: "#FFFFFF", lineHeight: 0.92, letterSpacing: 2, textShadow: "0 6px 24px rgba(0,0,0,0.45)" }}>
            HAPPY NEW YEAR <span style={{ color: "#FFD93D" }}>2027</span>
          </div>
          <div style={{ position: "relative", fontFamily: "MontserratBlack, sans-serif", fontSize: 26, color: "#E2E8F0", lineHeight: 1.5, maxWidth: 1080, marginTop: 18 }}>
            Wishing you big laughs, calm days, and a kinder year ahead.
            <br />
            Thank you for spending 2026 with us — see you in 2027!
          </div>
          <div style={{ position: "relative", marginTop: 22, paddingTop: 16, borderTop: "1px solid rgba(255,255,255,0.16)", fontFamily: "MontserratBlack, sans-serif", fontSize: 15, color: "#94A3B8", letterSpacing: 3 }}>
            GOOD HEALTH  ·  GOOD MEMES  ·  GREAT MEMORIES
          </div>
        </div>

        <div style={{ position: "absolute", bottom: 185, left: "50%", transform: `translateX(-50%) scale(${subPulse})`, backgroundColor: "#E63946", color: "#FFFFFF", fontFamily: "MontserratBlack, sans-serif", fontSize: 30, padding: "15px 46px", borderRadius: 99, boxShadow: "0 16px 42px rgba(230,57,70,0.5)" }}>
          SUBSCRIBE FOR 2027
        </div>
        <QuoteSlip heading="CREDITS" body="Wikimedia CC BY-SA & PD · Pexels · Mixkit SFX · Kokoro-82M" accent="#38BDF8" left={60} top={740} width={520} rot={0} delay={10} />
      </AbsoluteFill>
    );
  }

  // Part 2: Cinematic Season-End Montage & "And with that, the 2026 season comes to an end. Goodnight."
  const masterFadeOut = interpolate(t, [totalS - 2.1, totalS - 0.15], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const montStart = tB1 - 0.45;
  const montEnd = tB2End;
  const montDur = montEnd - montStart;
  const inMontage = t >= montStart && t < montEnd + 0.8;
  const slotDur = montDur / FINALE_MONTAGE.length;
  const rawIdx = Math.floor(Math.max(0, t - montStart) / slotDur);
  const currIdx = Math.min(FINALE_MONTAGE.length - 1, rawIdx);
  const prevIdx = Math.max(0, currIdx - 1);
  const slotT = Math.max(0, t - montStart - currIdx * slotDur);
  const xfade = currIdx === 0 ? interpolate(t - montStart, [0, 0.35], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : interpolate(slotT, [0, 0.18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const montOverallOpacity = interpolate(t, [montStart, montStart + 0.4, montEnd - 0.1, montEnd + 0.8], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const driftScale = 1.0 + interpolate(slotT, [0, slotDur], [0, 0.055], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  // Closing tribute background warmth & golden bokeh embers
  const closeBgOp = interpolate(t, [montEnd - 0.4, montEnd + 0.8], [0, 0.38], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const b1Op = interpolate(t, [tB1 - 0.05, tB1 + 0.28, tB2End + 0.15, tB2End + 0.8], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const b2Op = interpolate(t, [tB2 - 0.05, tB2 + 0.32, tB2End + 0.15, tB2End + 0.8], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const echoOp = interpolate(t, [tB2End + 0.45, tB3 + 0.2], [0, 0.55], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const goodnightOp = interpolate(t, [tB3 - 0.08, tB3 + 0.45], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const goodnightScale = interpolate(t, [tB3 - 0.08, tB3 + 0.7], [0.94, 1.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const signoffOp = interpolate(t, [tB3 + 0.75, tB3 + 1.5], [0, 0.88], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#05070D", opacity: masterFadeOut, overflow: "hidden" }}>
      {/* Soft warm tribute backdrop for closing "Goodnight." */}
      <Img
        src={staticFile("media/meme_01_tribute.jpg")}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: "cover",
          filter: "blur(5px) brightness(0.62)",
          opacity: closeBgOp,
        }}
      />

      {/* Nostalgic 2026 rapid flashback montage */}
      {inMontage && (
        <AbsoluteFill style={{ opacity: montOverallOpacity }}>
          {currIdx > 0 && (
            <Img
              src={staticFile(FINALE_MONTAGE[prevIdx])}
              style={{
                position: "absolute",
                inset: 0,
                width: "100%",
                height: "100%",
                objectFit: "cover",
                filter: "brightness(0.68) contrast(1.06) saturate(0.92)",
              }}
            />
          )}
          <Img
            src={staticFile(FINALE_MONTAGE[currIdx])}
            style={{
              position: "absolute",
              inset: 0,
              width: "100%",
              height: "100%",
              objectFit: "cover",
              opacity: xfade,
              transform: `scale(${driftScale})`,
              filter: "brightness(0.70) contrast(1.06) saturate(0.95)",
            }}
          />
          {/* Warm cinema vignette + film tint */}
          <AbsoluteFill
            style={{
              background: "radial-gradient(circle at 50% 48%, rgba(251,191,36,0.06), rgba(5,7,13,0.42) 58%, rgba(5,7,13,0.88) 100%)",
            }}
          />
        </AbsoluteFill>
      )}

      {/* Subtle floating golden bokeh embers throughout closing beat */}
      {sparkles.map((p, idx) => {
        const dy = Math.sin(frame * p.sp * 0.8 + p.ph) * 18 - (t - p1End) * 4;
        const op = interpolate(t, [p1End + 0.4, p1End + 1.4], [0, 0.55], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        return (
          <div
            key={idx}
            style={{
              position: "absolute",
              left: `${p.x}%`,
              top: `${p.y}%`,
              width: p.s * 2.2,
              height: p.s * 2.2,
              borderRadius: 99,
              backgroundColor: "#FDE68A",
              opacity: op * (0.45 + 0.45 * Math.sin(frame * p.sp + p.ph)),
              transform: `translateY(${dy}px)`,
              boxShadow: "0 0 18px rgba(253,230,138,0.85)",
            }}
          />
        );
      })}

      {/* Cinema letterbox bars */}
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 86, backgroundColor: "#04060B" }} />
      <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: 86, backgroundColor: "#04060B" }} />

      {/* Centered Cinema Subtitle during Montage */}
      {(b1Op > 0.01 || b2Op > 0.01) && (
        <div
          style={{
            position: "absolute",
            left: 120,
            right: 120,
            bottom: 132,
            textAlign: "center",
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              fontFamily: "MontserratBlack, sans-serif",
              fontSize: 28,
              color: "rgba(255,255,255,0.92)",
              letterSpacing: 3,
              opacity: b1Op,
              textShadow: "0 4px 26px rgba(0,0,0,0.95)",
              marginBottom: 8,
            }}
          >
            AND WITH THAT,
          </div>
          <div
            style={{
              fontFamily: "BebasNeueBold, sans-serif",
              fontSize: 82,
              color: "#FFFFFF",
              letterSpacing: 3,
              lineHeight: 0.96,
              opacity: b2Op,
              textShadow: "0 6px 34px rgba(0,0,0,0.95)",
            }}
          >
            THE <span style={{ color: "#FFD93D" }}>2026</span> SEASON COMES TO AN END.
          </div>
        </div>
      )}

      {/* Calm Closing "Goodnight." Sign-Off Screen */}
      {t >= montEnd + 0.1 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            textAlign: "center",
            padding: "0 120px",
          }}
        >
          <div
            style={{
              fontFamily: "MontserratBlack, sans-serif",
              fontSize: 20,
              color: "rgba(226,232,240,0.78)",
              letterSpacing: 5,
              opacity: echoOp,
              marginBottom: 22,
            }}
          >
            AND WITH THAT, THE 2026 SEASON COMES TO AN END.
          </div>
          <div
            style={{
              fontFamily: "BebasNeueBold, sans-serif",
              fontSize: 162,
              color: "#FDE68A",
              letterSpacing: 6,
              lineHeight: 0.92,
              opacity: goodnightOp,
              transform: `scale(${goodnightScale})`,
              textShadow: "0 0 60px rgba(251,191,36,0.45), 0 8px 36px rgba(0,0,0,0.85)",
            }}
          >
            GOODNIGHT.
          </div>
          <div
            style={{
              fontFamily: "MontserratBlack, sans-serif",
              fontSize: 20,
              color: "rgba(255,255,255,0.78)",
              letterSpacing: 5,
              marginTop: 28,
              opacity: signoffOp,
              borderTop: "1px solid rgba(251,191,36,0.4)",
              paddingTop: 18,
            }}
          >
            @peak land  ·  SEE YOU IN 2027
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
