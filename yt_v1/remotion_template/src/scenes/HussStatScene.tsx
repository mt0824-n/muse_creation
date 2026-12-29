import React from "react";
import {
  AbsoluteFill,
  Easing,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export const HussStatScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const panelIn = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });

  // Odometer ticks cleanly 0 -> 36M (1.15s) -> 106M (2.6s)
  const countVal = interpolate(t, [0.3, 1.3, 2.75], [0, 36, 106], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

  const b1 = interpolate(t, [0.35, 1.15], [0, 34], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const b2 = interpolate(t, [1.25, 2.75], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });

  const chip1 = spring({ frame: frame - Math.round(1.1 * fps), fps, config: { damping: 12, stiffness: 240 } });
  const chip2 = spring({ frame: frame - Math.round(2.3 * fps), fps, config: { damping: 12, stiffness: 240 } });

  return (
    <AbsoluteFill style={{ backgroundColor: "#06090F", overflow: "hidden" }}>
      {/* Real Pexels basketball MP4 (zero zoompan!) */}
      <OffthreadVideo
        src={staticFile("media/basketball_1080p_30.mp4")}
        muted
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(90deg, rgba(6,10,20,0.88) 0%, rgba(6,10,20,0.68) 54%, rgba(6,10,20,0.25) 100%)",
        }}
      />

      {/* Top-left rank badge */}
      <div
        style={{
          position: "absolute",
          left: 80,
          top: 66,
          display: "flex",
          alignItems: "center",
          gap: 14,
        }}
      >
        <div
          style={{
            backgroundColor: "#22C55E",
            color: "#06090F",
            fontFamily: "BebasNeueBold, sans-serif",
            fontSize: 54,
            padding: "4px 20px",
            borderRadius: 8,
            boxShadow: "0 8px 0 #06090F",
          }}
        >
          #2
        </div>
        <div
          style={{
            backgroundColor: "#0F172A",
            color: "#39FF14",
            border: "3px solid #39FF14",
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 30,
            padding: "9px 22px",
            borderRadius: 8,
          }}
        >
          HUSS HUSS HUSS
        </div>
      </div>

      {/* Animated racing stat bar card */}
      <div
        style={{
          position: "absolute",
          left: 80,
          top: 205,
          width: 900,
          padding: "36px 42px",
          borderRadius: 24,
          backgroundColor: "rgba(9, 14, 26, 0.86)",
          border: "2px solid rgba(57,255,20,0.35)",
          boxShadow: "0 28px 70px rgba(0,0,0,0.65)",
          transform: `translateX(${(1 - panelIn) * -120}px)`,
        }}
      >
        <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 20, color: "#94A3B8", letterSpacing: 2.5 }}>
          VIRAL PLAY VELOCITY · NOV → DEC 2026
        </div>
        <div
          style={{
            fontFamily: "BebasNeueBold, sans-serif",
            fontSize: 138,
            lineHeight: 0.92,
            color: "#39FF14",
            fontVariantNumeric: "tabular-nums",
            marginTop: 6,
            textShadow: "0 0 28px rgba(57,255,20,0.3)",
          }}
        >
          {Math.round(countVal)}M+ PLAYS
        </div>

        {/* Bar 1: Day 6 */}
        <div style={{ marginTop: 26 }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontFamily: "MontserratBlack, sans-serif", fontSize: 22, color: "#E2E8F0", marginBottom: 8 }}>
            <span>DAY 6 (NOV 19)</span>
            <span style={{ color: "#FFD93D" }}>36M</span>
          </div>
          <div style={{ height: 28, borderRadius: 99, backgroundColor: "rgba(255,255,255,0.12)", overflow: "hidden" }}>
            <div style={{ width: `${b1}%`, height: "100%", borderRadius: 99, backgroundColor: "#FFD93D" }} />
          </div>
        </div>

        {/* Bar 2: Early Dec */}
        <div style={{ marginTop: 22 }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontFamily: "MontserratBlack, sans-serif", fontSize: 22, color: "#E2E8F0", marginBottom: 8 }}>
            <span>EARLY DEC</span>
            <span style={{ color: "#39FF14" }}>106M+</span>
          </div>
          <div style={{ height: 28, borderRadius: 99, backgroundColor: "rgba(255,255,255,0.12)", overflow: "hidden" }}>
            <div
              style={{
                width: `${b2}%`,
                height: "100%",
                borderRadius: 99,
                background: "linear-gradient(90deg, #22C55E 0%, #39FF14 100%)",
              }}
            />
          </div>
        </div>

        {/* Staggered milestone chips */}
        <div style={{ display: "flex", gap: 18, marginTop: 32 }}>
          <div
            style={{
              backgroundColor: "#FFD93D",
              color: "#06090F",
              fontFamily: "MontserratBlack, sans-serif",
              fontSize: 20,
              padding: "10px 20px",
              borderRadius: 10,
              transform: `scale(${chip1})`,
            }}
          >
            125K+ REMIX VIDEOS
          </div>
          <div
            style={{
              backgroundColor: "#2563EB",
              color: "#FFFFFF",
              fontFamily: "MontserratBlack, sans-serif",
              fontSize: 20,
              padding: "10px 20px",
              borderRadius: 10,
              transform: `scale(${chip2})`,
            }}
          >
            GOOGLE EASTER EGG
          </div>
        </div>
      </div>

      {/* Real B-roll attribution pill */}
      <div
        style={{
          position: "absolute",
          right: 48,
          top: 66,
          backgroundColor: "rgba(6,10,20,0.68)",
          color: "#E2E8F0",
          fontFamily: "MontserratBlack, sans-serif",
          fontSize: 16,
          padding: "8px 16px",
          borderRadius: 99,
          border: "1px solid rgba(255,255,255,0.22)",
        }}
      >
        ● REAL PEXELS MP4 (#35760699)
      </div>
    </AbsoluteFill>
  );
};
