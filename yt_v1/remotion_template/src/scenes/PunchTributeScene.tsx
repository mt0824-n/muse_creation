import React, { useMemo } from "react";
import {
  AbsoluteFill,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Deterministic seeded dust motes (never Math.random())
const seeded = (seed: number) => {
  const x = Math.sin(seed * 9301 + 49297) * 233280;
  return x - Math.floor(x);
};

export const PunchTributeScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const motes = useMemo(
    () =>
      Array.from({ length: 24 }, (_, i) => ({
        x0: seeded(i * 3 + 1) * 1920,
        y0: seeded(i * 3 + 2) * 1080,
        r: 2.5 + seeded(i * 3 + 3) * 5.0,
        speed: 0.35 + seeded(i * 5 + 4) * 0.55,
        phase: seeded(i * 7 + 5) * Math.PI * 2,
      })),
    [],
  );

  // Slow fade in from quiet breath, gentle warm fade to black at very end
  const fadeIn = interpolate(frame, [0, 14], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [durationInFrames - 28, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const titleOpacity = interpolate(frame, [10, 32], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const dateOpacity = interpolate(frame, [Math.round(fps * 2.2), Math.round(fps * 3.1)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Stretch 8.0s tuned 2.5D orbit_arc clip seamlessly across ~9.1s duration
  const playbackRate = 7.9 / (durationInFrames / fps);

  return (
    <AbsoluteFill style={{ backgroundColor: "#0E0C0A", opacity: fadeIn * fadeOut, overflow: "hidden" }}>
      <OffthreadVideo
        src={staticFile("media/punch_parallax_8s.mp4")}
        muted
        playbackRate={Math.min(1, Math.max(0.75, playbackRate))}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />

      {/* Warm golden cinematic vignette */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(circle at 52% 46%, rgba(255,215,130,0.06) 0%, rgba(16,12,8,0.42) 80%, rgba(10,8,6,0.72) 100%)",
        }}
      />

      {/* Seeded golden dust motes drifting across depth */}
      <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        {motes.map((m, idx) => {
          const x = (m.x0 + frame * m.speed * 0.9 + Math.sin(frame * 0.02 + m.phase) * 18) % 1920;
          const y = (m.y0 - frame * m.speed * 0.55 + 1080) % 1080;
          const op = 0.25 + 0.35 * (0.5 + 0.5 * Math.sin(frame * 0.04 + m.phase));
          return <circle key={idx} cx={x} cy={y} r={m.r} fill="#FFE8A3" opacity={op} />;
        })}
      </svg>

      {/* Clean non-overlapping top-left tribute header */}
      <div
        style={{
          position: "absolute",
          left: 84,
          top: 72,
          opacity: titleOpacity,
        }}
      >
        <div
          style={{
            display: "inline-block",
            backgroundColor: "rgba(18, 14, 10, 0.72)",
            border: "2px solid rgba(255,217,125,0.6)",
            color: "#FFD97D",
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 20,
            letterSpacing: 3,
            padding: "6px 18px",
            borderRadius: 99,
            marginBottom: 12,
          }}
        >
          #1 · 2.5D DEPTH PARALLAX (APACHE-2.0)
        </div>
        <div
          style={{
            fontFamily: "BebasNeueBold, sans-serif",
            fontSize: 108,
            lineHeight: 0.9,
            color: "#FFF8EB",
            letterSpacing: 2.5,
            textShadow: "0 8px 34px rgba(0,0,0,0.68)",
          }}
        >
          PUNCH THE MONKEY
        </div>
      </div>

      {/* Gentle tribute date plaque */}
      <div
        style={{
          position: "absolute",
          right: 84,
          bottom: 185,
          opacity: dateOpacity,
          textAlign: "right",
        }}
      >
        <div
          style={{
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 22,
            letterSpacing: 4,
            color: "#FFD97D",
            textShadow: "0 4px 16px rgba(0,0,0,0.75)",
          }}
        >
          2025 – DEC 11, 2026
        </div>
        <div
          style={{
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 17,
            letterSpacing: 2,
            color: "rgba(255,248,235,0.82)",
            marginTop: 4,
          }}
        >
          ICHIKAWA CITY ZOO
        </div>
      </div>
    </AbsoluteFill>
  );
};
