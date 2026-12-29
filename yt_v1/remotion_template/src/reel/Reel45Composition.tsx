import React, { useMemo } from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  Loop,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import manifestRaw from "../../public/reel_45s_manifest.json";
import { FontLoader } from "../components/Fonts";

type ReelWord = {
  beat: string;
  role: string;
  word: string;
  start_s: number;
  end_s: number;
};

type ReelManifest = {
  fps: number;
  width: number;
  height: number;
  total_s: number;
  total_frames: number;
  score_start_s: number;
  beats: Record<string, { start_s: number; end_s: number }>;
  words: ReelWord[];
};

const M = manifestRaw as ReelManifest;

/* Safe-zone brand watermark (@peak land) with minimal golden twin-peak SVG icon */
const PeakLandWatermark: React.FC<{ opacity?: number }> = ({ opacity = 1 }) => (
  <>
    <div
      style={{
        position: "absolute",
        left: 66,
        top: 186,
        display: "flex",
        alignItems: "center",
        gap: 9,
        padding: "8px 18px",
        borderRadius: 99,
        backgroundColor: "rgba(9, 13, 22, 0.56)",
        border: "1.5px solid rgba(255, 255, 255, 0.25)",
        boxShadow: "0 8px 24px rgba(0,0,0,0.35)",
        opacity,
        zIndex: 80,
      }}
    >
      <svg width="22" height="16" viewBox="0 0 24 18" fill="none">
        <polygon points="7,16 16,3 24,16" fill="rgba(251,191,36,0.68)" />
        <polygon points="0,16 8,1 17,16" fill="#FFD93D" />
      </svg>
      <span
        style={{
          fontFamily: "MontserratBlack, sans-serif",
          fontSize: 19,
          color: "rgba(255,255,255,0.88)",
          letterSpacing: 0.5,
        }}
      >
        @peak land
      </span>
    </div>
    <div
      style={{
        position: "absolute",
        left: 72,
        top: 1326,
        fontFamily: "MontserratBlack, sans-serif",
        fontSize: 17,
        color: "rgba(255,255,255,0.32)",
        textShadow: "0 2px 8px rgba(0,0,0,0.7)",
        opacity,
        zIndex: 80,
      }}
    >
      @peak land
    </div>
  </>
);

/* Dynamic 1-3 word karaoke captions placed inside shorts-factory safe zone (y=1110..1230, x=65..890) */
const ReelCaptions: React.FC<{ hideFrom: number; hideTo: number; top?: number }> = ({ hideFrom, hideTo, top = 1120 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // Group into chunks of up to 3 words within the same beat
  const chunks = useMemo(() => {
    const activeWords = M.words.filter((w) => w.role !== "finale_voice");
    const res: ReelWord[][] = [];
    let cur: ReelWord[] = [];
    for (const w of activeWords) {
      if (cur.length === 0) {
        cur.push(w);
        continue;
      }
      const prev = cur[cur.length - 1];
      const gap = w.start_s - prev.end_s;
      if (cur.length >= 3 || w.beat !== prev.beat || gap > 0.35) {
        res.push(cur);
        cur = [w];
      } else {
        cur.push(w);
      }
    }
    if (cur.length > 0) res.push(cur);
    return res;
  }, []);

  if (t >= hideFrom && t < hideTo) return null;

  const chunk = chunks.find((c) => t >= c[0].start_s - 0.04 && t <= c[c.length - 1].end_s + 0.14);
  if (!chunk) return null;

  const chStartF = Math.round((chunk[0].start_s - 0.04) * fps);
  const pop = spring({ frame: Math.max(0, frame - chStartF), fps, config: { damping: 14, stiffness: 280 } });

  return (
    <div
      style={{
        position: "absolute",
        left: 72,
        right: 112,
        top,
        textAlign: "center",
        transform: `scale(${0.92 + 0.08 * pop})`,
        zIndex: 70,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          display: "inline-flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "8px 14px",
          fontFamily: "MontserratBlack, sans-serif",
          fontSize: 52,
          lineHeight: 1.08,
          textTransform: "uppercase",
          letterSpacing: -0.5,
        }}
      >
        {chunk.map((w, idx) => {
          const isCurrent = t >= w.start_s - 0.02 && t <= w.end_s + 0.06;
          return (
            <span
              key={`${w.beat}_${idx}_${w.start_s}`}
              style={{
                color: isCurrent ? "#FFD93D" : "#FFFFFF",
                WebkitTextStroke: "10px #090D16",
                paintOrder: "stroke fill",
                textShadow: "0 8px 22px rgba(0,0,0,0.85)",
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

/* Safe vertical blurred backdrop wrapper for 16:9 clips/stills */
const BlurredBackImg: React.FC<{ src: string; tint?: string }> = ({ src, tint = "rgba(6,10,18,0.58)" }) => (
  <>
    <Img
      src={staticFile(src)}
      style={{
        position: "absolute",
        inset: 0,
        width: "100%",
        height: "100%",
        objectFit: "cover",
        filter: "blur(26px) brightness(0.42)",
        transform: "scale(1.12)",
      }}
    />
    <AbsoluteFill style={{ backgroundColor: tint }} />
  </>
);

const SafeBadge: React.FC<{ text: string; bg?: string; color?: string; top?: number }> = ({
  text,
  bg = "#FFD93D",
  color = "#090D16",
  top = 292,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame, fps, config: { damping: 14, stiffness: 250 } });
  return (
    <div
      style={{
        position: "absolute",
        left: 68,
        top,
        padding: "10px 22px",
        borderRadius: 12,
        backgroundColor: bg,
        color,
        fontFamily: "MontserratBlack, sans-serif",
        fontSize: 22,
        letterSpacing: 1.5,
        boxShadow: "0 10px 0 rgba(0,0,0,0.55)",
        transform: `scale(${0.86 + 0.14 * p}) rotate(-1.5deg)`,
        transformOrigin: "left center",
        zIndex: 45,
      }}
    >
      {text}
    </div>
  );
};

const FINALE_CALLBACKS = [
  { kind: "video" as const, src: "media/huss_town_night_parallax.mp4", loop: 140 },
  { kind: "video" as const, src: "media/penguin_parallax_3s.mp4", loop: 86 },
  { kind: "video" as const, src: "user_clips/viking_clean.mp4", loop: 150 },
  { kind: "video" as const, src: "media/odyssey_parallax.mp4", loop: 140 },
  { kind: "img" as const, src: "media/meme_hm_raccoon.jpg", loop: 0 },
];

export const TeaserReel45: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const B = M.beats;

  const tMc = B.l2_mcnibble.start_s;
  const tMax = B.l3_max_20.start_s;
  const tBack = tMax + 1.85;
  const tVik = B.l4_viking.start_s;
  const tAi = B.l5_ai.start_s;
  const tGucci = B.l6_gucci_huss.start_s;
  const tHuss = tGucci + 2.15;
  const tScore = M.score_start_s;
  const tB1 = B.b1_and_with_that.start_s;
  const tB2 = B.b2_season_ends.start_s;
  const tB2End = B.b2_season_ends.end_s;
  const tB3 = B.b3_goodnight.start_s;
  const tMyst = B.l7_mystery.start_s;
  const tCta = B.l8_cta.start_s;

  const sparkles = useMemo(
    () => [
      { x: 14, y: 22, s: 5, sp: 0.04, ph: 0.0 },
      { x: 78, y: 18, s: 4, sp: 0.05, ph: 1.5 },
      { x: 25, y: 66, s: 6, sp: 0.036, ph: 2.3 },
      { x: 82, y: 58, s: 4, sp: 0.048, ph: 3.2 },
      { x: 18, y: 42, s: 3.5, sp: 0.044, ph: 4.1 },
      { x: 64, y: 74, s: 4, sp: 0.039, ph: 0.8 },
      { x: 46, y: 28, s: 3.5, sp: 0.042, ph: 5.0 },
      { x: 72, y: 40, s: 4, sp: 0.047, ph: 2.0 },
    ],
    []
  );

  const endFade = interpolate(t, [43.4, 45.0], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  // Build active visual scene
  let scene: React.ReactNode = null;

  if (t < tMc) {
    // HOOK: Arctic penguin clip + huge 2026 hook slam
    const pop = spring({ frame, fps, config: { damping: 14, stiffness: 260 } });
    scene = (
      <AbsoluteFill style={{ backgroundColor: "#06101E", overflow: "hidden" }}>
        <BlurredBackImg src="media/meme_10_penguin.jpg" tint="rgba(5,14,28,0.48)" />
        <div
          style={{
            position: "absolute",
            left: 64,
            right: 64,
            top: 470,
            height: 550,
            borderRadius: 28,
            overflow: "hidden",
            border: "4px solid #38BDF8",
            boxShadow: "0 28px 80px rgba(0,0,0,0.7)",
          }}
        >
          <Loop durationInFrames={180}>
            <OffthreadVideo
              src={staticFile("user_clips/penguin_clean.mp4")}
              muted
              style={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          </Loop>
        </div>
        <div style={{ position: "absolute", left: 68, top: 276, transform: `scale(${0.86 + 0.14 * pop})`, transformOrigin: "left top" }}>
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 122, color: "#FFD93D", lineHeight: 0.88, textShadow: "0 8px 0 #090D16" }}>
            2026 WASN&apos;T REAL
          </div>
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 21, color: "#38BDF8", letterSpacing: 2, marginTop: 4 }}>
            TOP 10 VIRAL MEMES · TEASER
          </div>
        </div>
      </AbsoluteFill>
    );
  } else if (t < tMax) {
    // #9 McNibble native vertical clip + floating burger cutout
    const lf = Math.max(0, Math.round((t - tMc) * fps));
    const bounce = Math.sin(lf * 0.22) * 8;
    scene = (
      <AbsoluteFill style={{ backgroundColor: "#140D08", overflow: "hidden" }}>
        <OffthreadVideo
          src={staticFile("user_clips/mcnibble_clean.mp4")}
          muted
          startFrom={Math.round(2.4 * fps)}
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
        />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(14,8,4,0.68) 0%, transparent 28%, transparent 58%, rgba(10,6,4,0.84) 100%)" }} />
        <SafeBadge text="#9 · THE McNIBBLE" bg="#FFD93D" />
        <Img
          src={staticFile("media/cut_bigmac.png")}
          style={{
            position: "absolute",
            right: 120,
            top: 295,
            width: 170,
            transform: `translateY(${bounce}px) rotate(10deg)`,
            filter: "drop-shadow(0 18px 26px rgba(0,0,0,0.65))",
          }}
        />
        <div style={{ position: "absolute", left: 68, bottom: 132, fontFamily: "MontserratBlack, sans-serif", fontSize: 16, color: "rgba(255,255,255,0.72)", letterSpacing: 1.5 }}>
          FAIR USE COMMENTARY · BIG ARCH REEL
        </div>
      </AbsoluteFill>
    );
  } else if (t < tBack) {
    // #8 -Maxxing & Mogging
    scene = (
      <AbsoluteFill style={{ backgroundColor: "#0B0815", overflow: "hidden" }}>
        <BlurredBackImg src="media/meme_08_maxxing.jpg" tint="rgba(16,8,34,0.52)" />
        <div
          style={{
            position: "absolute",
            left: 60,
            right: 60,
            top: 430,
            height: 600,
            borderRadius: 28,
            overflow: "hidden",
            border: "4px solid #A78BFA",
            boxShadow: "0 28px 80px rgba(0,0,0,0.72)",
          }}
        >
          <Img src={staticFile("media/meme_08_maxxing.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
        <SafeBadge text="#8 · -MAXXING & MOGGING" bg="#A78BFA" color="#0B0815" />
        <div style={{ position: "absolute", left: 68, top: 365, fontFamily: "MontserratBlack, sans-serif", fontSize: 22, color: "#FFFFFF", backgroundColor: "rgba(9,13,22,0.82)", padding: "8px 16px", borderRadius: 8 }}>
          2026 WORDS OF THE YEAR
        </div>
      </AbsoluteFill>
    );
  } else if (t < tVik) {
    // #7 Backrooms parallax
    scene = (
      <AbsoluteFill style={{ backgroundColor: "#141208", overflow: "hidden" }}>
        <BlurredBackImg src="media/backrooms_render.png" tint="rgba(22,19,8,0.56)" />
        <div
          style={{
            position: "absolute",
            left: 60,
            right: 60,
            top: 435,
            height: 590,
            borderRadius: 28,
            overflow: "hidden",
            border: "4px solid #EAB308",
            boxShadow: "0 28px 80px rgba(0,0,0,0.75)",
          }}
        >
          <Loop durationInFrames={140}>
            <OffthreadVideo src={staticFile("media/backrooms_parallax.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </Loop>
        </div>
        <SafeBadge text="#7 · HE IS 20 YEARS OLD" bg="#EAB308" />
      </AbsoluteFill>
    );
  } else if (t < tAi) {
    // #6 Viking Row native vertical Drive clip (credit VIA VG!)
    scene = (
      <AbsoluteFill style={{ backgroundColor: "#0D1322", overflow: "hidden" }}>
        <Loop durationInFrames={90}>
          <OffthreadVideo
            src={staticFile("user_clips/viking_clean.mp4")}
            muted
            startFrom={Math.round(6.4 * fps)}
            style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
          />
        </Loop>
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,15,28,0.62) 0%, transparent 28%, transparent 56%, rgba(10,15,28,0.82) 100%)" }} />
        <SafeBadge text="#6 · THE VIKING ROW" bg="#EF4444" color="#FFFFFF" />
        <div style={{ position: "absolute", left: 68, bottom: 132, fontFamily: "MontserratBlack, sans-serif", fontSize: 16, color: "rgba(255,255,255,0.76)", letterSpacing: 1.5 }}>
          VIA VG · FAIR USE COMMENTARY
        </div>
      </AbsoluteFill>
    );
  } else if (t < tGucci) {
    // #4 Baby AI Overview
    scene = (
      <AbsoluteFill style={{ backgroundColor: "#081420", overflow: "hidden" }}>
        <BlurredBackImg src="media/meme_04_baby_ai.jpg" tint="rgba(8,22,34,0.48)" />
        <div
          style={{
            position: "absolute",
            left: 56,
            right: 56,
            top: 465,
            height: 555,
            borderRadius: 28,
            overflow: "hidden",
            border: "4px solid #2DD4BF",
            boxShadow: "0 28px 80px rgba(0,0,0,0.7)",
          }}
        >
          <Img src={staticFile("media/meme_04_baby_ai.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
        <SafeBadge text="#4 · “HI, I WAS JUST BORN”" bg="#2DD4BF" />
        <div style={{ position: "absolute", left: 68, top: 368, backgroundColor: "#FFFFFF", color: "#0F172A", fontFamily: "MontserratBlack, sans-serif", fontSize: 22, padding: "10px 22px", borderRadius: 99, boxShadow: "0 12px 30px rgba(0,0,0,0.45)" }}>
          AI: &ldquo;Welcome to the world!&rdquo;
        </div>
      </AbsoluteFill>
    );
  } else if (t < tHuss) {
    // #3 Gucci Morty 2.5D aura parallax
    scene = (
      <AbsoluteFill style={{ backgroundColor: "#06140F", overflow: "hidden" }}>
        <BlurredBackImg src="media/meme_03_aura_kid.jpg" tint="rgba(6,22,16,0.45)" />
        <div
          style={{
            position: "absolute",
            left: 56,
            right: 56,
            top: 445,
            height: 580,
            borderRadius: 28,
            overflow: "hidden",
            border: "4px solid #22C55E",
            boxShadow: "0 28px 80px rgba(0,0,0,0.75)",
          }}
        >
          <Loop durationInFrames={140}>
            <OffthreadVideo src={staticFile("media/gucci_aura_parallax.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </Loop>
        </div>
        <SafeBadge text="#3 · GUCCI MORTY · AURA" bg="#22C55E" />
      </AbsoluteFill>
    );
  } else if (t < tScore) {
    // #2 Huss Huss Huss native vertical blocky-3D night court parallax!
    scene = (
      <AbsoluteFill style={{ backgroundColor: "#060B18", overflow: "hidden" }}>
        <Loop durationInFrames={140}>
          <OffthreadVideo
            src={staticFile("media/huss_court_parallax.mp4")}
            muted
            style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
          />
        </Loop>
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(6,11,24,0.62) 0%, transparent 28%, transparent 56%, rgba(6,11,24,0.82) 100%)" }} />
        <SafeBadge text="#2 · 106M+ PLAYS" bg="#39FF14" />
        <div style={{ position: "absolute", left: 68, top: 365, fontFamily: "BebasNeueBold, sans-serif", fontSize: 66, color: "#FFFFFF", WebkitTextStroke: "4px #090D16", paintOrder: "stroke fill", textShadow: "0 8px 20px rgba(0,0,0,0.8)" }}>
          HUSS! HUSS! HUSS!
        </div>
      </AbsoluteFill>
    );
  } else if (t < tMyst - 0.15) {
    // ACT 3: EMOTIONAL "AND WITH THAT, THE 2026 SEASON COMES TO AN END. GOODNIGHT."
    const montStart = tScore;
    const montEnd = tB2End + 0.1;
    const inMont = t < montEnd + 0.6;
    const slotDur = (montEnd - montStart) / FINALE_CALLBACKS.length;
    const idx = Math.min(FINALE_CALLBACKS.length - 1, Math.floor(Math.max(0, t - montStart) / slotDur));
    const slotT = Math.max(0, t - montStart - idx * slotDur);
    const clip = FINALE_CALLBACKS[idx];
    const opIn = interpolate(t, [montStart, montStart + 0.5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const montOp = interpolate(t, [montEnd - 0.15, montEnd + 0.55], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const b1Op = interpolate(t, [tB1 - 0.05, tB1 + 0.3, montEnd, montEnd + 0.5], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const b2Op = interpolate(t, [tB2 - 0.05, tB2 + 0.3, montEnd, montEnd + 0.5], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const gnOp = interpolate(t, [tB3 - 0.08, tB3 + 0.45], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const gnScale = interpolate(t, [tB3 - 0.08, tB3 + 0.8], [0.92, 1.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const echoOp = interpolate(t, [montEnd + 0.2, tB3 + 0.15], [0, 0.72], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

    scene = (
      <AbsoluteFill style={{ backgroundColor: "#05070E", overflow: "hidden" }}>
        {inMont && (
          <AbsoluteFill style={{ opacity: opIn * montOp }}>
            {clip.kind === "video" ? (
              <Loop durationInFrames={clip.loop}>
                <OffthreadVideo
                  src={staticFile(clip.src)}
                  muted
                  style={{
                    position: "absolute",
                    inset: 0,
                    width: "100%",
                    height: "100%",
                    objectFit: "cover",
                    filter: "brightness(0.68) contrast(1.06) saturate(0.92)",
                  }}
                />
              </Loop>
            ) : (
              <Img
                src={staticFile(clip.src)}
                style={{
                  position: "absolute",
                  inset: 0,
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                  transform: `scale(${1.0 + slotT * 0.03})`,
                  filter: "brightness(0.68) contrast(1.06) saturate(0.92)",
                }}
              />
            )}
            <AbsoluteFill
              style={{
                background: "radial-gradient(circle at 50% 45%, rgba(251,191,36,0.08), rgba(5,7,14,0.45) 56%, rgba(5,7,14,0.92) 100%)",
              }}
            />
          </AbsoluteFill>
        )}

        {/* Warm golden embers */}
        {sparkles.map((p, i) => {
          const dy = Math.sin(frame * p.sp + p.ph) * 18 - (t - tScore) * 6;
          const op = interpolate(t, [tScore, tScore + 1.0], [0, 0.65], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${p.x}%`,
                top: `${p.y}%`,
                width: p.s * 2.4,
                height: p.s * 2.4,
                borderRadius: 99,
                backgroundColor: "#FDE68A",
                opacity: op * (0.4 + 0.55 * Math.sin(frame * p.sp * 1.4 + p.ph)),
                transform: `translateY(${dy}px)`,
                boxShadow: "0 0 18px rgba(253,230,138,0.85)",
              }}
            />
          );
        })}

        {/* Elegant Cinema Finale Subtitles centered cleanly */}
        <div
          style={{
            position: "absolute",
            left: 56,
            right: 56,
            top: 820,
            textAlign: "center",
          }}
        >
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 30, color: "#FFFFFF", letterSpacing: 4, opacity: b1Op, textShadow: "0 4px 24px rgba(0,0,0,0.95)" }}>
            AND WITH THAT,
          </div>
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 82, color: "#FFFFFF", lineHeight: 0.96, letterSpacing: 2, opacity: b2Op, marginTop: 8, textShadow: "0 6px 32px rgba(0,0,0,0.95)" }}>
            THE <span style={{ color: "#FFD93D" }}>2026</span> SEASON
            <br />
            COMES TO AN END.
          </div>
        </div>

        {/* Calm midnight "Goodnight." screen */}
        {t >= montEnd - 0.1 && (
          <div
            style={{
              position: "absolute",
              left: 48,
              right: 48,
              top: 590,
              textAlign: "center",
            }}
          >
            <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 20, color: "rgba(226,232,240,0.72)", letterSpacing: 4, opacity: echoOp, marginBottom: 22 }}>
              2026 SEASON FINALE
            </div>
            <div
              style={{
                fontFamily: "BebasNeueBold, sans-serif",
                fontSize: 162,
                color: "#FDE68A",
                letterSpacing: 6,
                lineHeight: 0.92,
                opacity: gnOp,
                transform: `scale(${gnScale})`,
                textShadow: "0 0 60px rgba(251,191,36,0.48), 0 8px 34px rgba(0,0,0,0.85)",
              }}
            >
              GOODNIGHT.
            </div>
          </div>
        )}
      </AbsoluteFill>
    );
  } else {
    // ACT 4: 100% SPOILER-FREE #1 MYSTERY CLIFFHANGER + CTA!
    const lf = Math.max(0, Math.round((t - tMyst) * fps));
    const cardPop = spring({ frame: lf, fps, config: { damping: 14, stiffness: 190 } });
    const ctaPop = spring({ frame: Math.max(0, Math.round((t - tCta) * fps)), fps, config: { damping: 13, stiffness: 210 } });
    const pulse = 1 + 0.03 * Math.sin(lf * 0.14);

    scene = (
      <AbsoluteFill style={{ backgroundColor: "#070B16", overflow: "hidden" }}>
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "radial-gradient(circle at 50% 36%, rgba(251,191,36,0.22), rgba(11,17,34,0.85) 55%, #05070E 100%)",
          }}
        />
        {sparkles.map((p, i) => (
          <div
            key={i}
            style={{
              position: "absolute",
              left: `${p.x}%`,
              top: `${p.y}%`,
              width: p.s * 2,
              height: p.s * 2,
              borderRadius: 99,
              backgroundColor: "#FDE68A",
              opacity: 0.25 + 0.35 * Math.sin(frame * p.sp + p.ph),
              boxShadow: "0 0 14px rgba(253,230,138,0.65)",
            }}
          />
        ))}

        {/* Mystery Locked #1 Card (Zero images or hints of Punch!) */}
        <div
          style={{
            position: "absolute",
            left: 84,
            right: 84,
            top: 315,
            height: 590,
            borderRadius: 34,
            border: "3.5px solid rgba(255,217,61,0.72)",
            background: "linear-gradient(160deg, rgba(24,33,58,0.92), rgba(10,14,26,0.96))",
            boxShadow: "0 30px 90px rgba(0,0,0,0.75), 0 0 80px rgba(251,191,36,0.16)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            textAlign: "center",
            padding: "0 44px",
            transform: `scale(${0.88 + 0.12 * cardPop})`,
          }}
        >
          <div style={{ backgroundColor: "#E63946", color: "#FFFFFF", fontFamily: "MontserratBlack, sans-serif", fontSize: 18, letterSpacing: 3, padding: "8px 22px", borderRadius: 99, marginBottom: 22 }}>
            NO SPOILERS
          </div>
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 210, color: "#FFD93D", lineHeight: 0.86, textShadow: "0 0 60px rgba(255,217,61,0.45), 0 12px 0 #070B16", transform: `scale(${pulse})` }}>
            #1 ?
          </div>
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 26, color: "#E2E8F0", lineHeight: 1.35, marginTop: 22 }}>
            NOT A JOKE. NOT AI.
            <br />
            <span style={{ color: "#FDE68A" }}>MADE THE WHOLE INTERNET CRY.</span>
          </div>
        </div>

        {/* Full Video CTA Pill */}
        {t >= tCta - 0.15 && (
          <div
            style={{
              position: "absolute",
              left: 64,
              right: 64,
              top: 942,
              textAlign: "center",
              transform: `scale(${0.84 + 0.16 * ctaPop})`,
            }}
          >
            <div
              style={{
                display: "inline-block",
                backgroundColor: "#E63946",
                color: "#FFFFFF",
                fontFamily: "MontserratBlack, sans-serif",
                fontSize: 26,
                padding: "18px 34px",
                borderRadius: 99,
                boxShadow: "0 16px 40px rgba(230,57,70,0.55)",
              }}
            >
              WATCH FULL TOP 10 · @peak land
            </div>
          </div>
        )}
      </AbsoluteFill>
    );
  }

  const capTop = t >= tMc && t < tMax ? 1015 : t >= tMyst - 0.15 ? 1085 : 1120;

  return (
    <FontLoader>
      <AbsoluteFill style={{ backgroundColor: "#05070E", opacity: endFade }}>
        <Audio src={staticFile("reel_45s_audio.m4a")} />
        {scene}
        <ReelCaptions hideFrom={tScore} hideTo={tMyst - 0.15} top={capTop} />
        <PeakLandWatermark />
      </AbsoluteFill>
    </FontLoader>
  );
};
