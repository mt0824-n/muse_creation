import React from "react";
import {
  Img,
  Loop,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export const RankBadge: React.FC<{
  rank: string;
  title: string;
  dateTag?: string;
  accent: string;
  darkText?: boolean;
}> = ({ rank, title, dateTag, accent, darkText = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame, fps, config: { damping: 14, stiffness: 230 } });

  return (
    <div
      style={{
        position: "absolute",
        left: 64,
        top: 52,
        display: "flex",
        alignItems: "center",
        gap: 12,
        zIndex: 40,
        transform: `translateX(${(1 - p) * -60}px) scale(${0.86 + 0.14 * p})`,
      }}
    >
      <div
        style={{
          backgroundColor: accent,
          color: darkText ? "#0B0F1A" : "#FFFFFF",
          fontFamily: "BebasNeueBold, sans-serif",
          fontSize: 52,
          padding: "2px 20px",
          borderRadius: 8,
          boxShadow: "0 8px 0 #090D16",
          lineHeight: 1.05,
        }}
      >
        {rank}
      </div>
      <div
        style={{
          backgroundColor: "rgba(9, 13, 22, 0.88)",
          border: `2.5px solid ${accent}`,
          color: "#FFFFFF",
          fontFamily: "MontserratBlack, sans-serif",
          fontSize: 28,
          padding: "9px 22px",
          borderRadius: 8,
          boxShadow: "0 8px 0 rgba(0,0,0,0.65)",
          letterSpacing: 1,
        }}
      >
        {title}
      </div>
      {dateTag && (
        <div
          style={{
            backgroundColor: "rgba(255,255,255,0.12)",
            backdropFilter: "blur(6px)",
            color: "#E2E8F0",
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 16,
            padding: "7px 14px",
            borderRadius: 99,
            letterSpacing: 2,
          }}
        >
          {dateTag}
        </div>
      )}
    </div>
  );
};

export const PolaroidCard: React.FC<{
  src: string;
  label: string;
  width?: number;
  height?: number;
  x: number;
  y: number;
  rot?: number;
  delay?: number;
  sublabel?: string;
}> = ({ src, label, width = 380, height = 225, x, y, rot = -3, delay = 0, sublabel }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - delay, fps, config: { damping: 14, stiffness: 190 } });

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width,
        padding: "12px 12px 42px 12px",
        backgroundColor: "#F6F3EC",
        borderRadius: 8,
        boxShadow: "0 24px 60px rgba(0,0,0,0.58)",
        transform: `translate(-50%, -50%) translateY(${(1 - p) * 90}px) rotate(${rot + (1 - p) * -7}deg) scale(${0.76 + 0.24 * p})`,
        opacity: interpolate(p, [0, 0.2], [0, 1], { extrapolateRight: "clamp" }),
      }}
    >
      <Img
        src={staticFile(src)}
        style={{ width: "100%", height, objectFit: "cover", borderRadius: 4, display: "block" }}
      />
      <div
        style={{
          marginTop: 10,
          textAlign: "center",
          fontFamily: "BebasNeueBold, sans-serif",
          fontSize: 28,
          letterSpacing: 1.5,
          color: "#0F172A",
          lineHeight: 1.0,
        }}
      >
        {label}
      </div>
      {sublabel && (
        <div
          style={{
            marginTop: 3,
            textAlign: "center",
            fontFamily: "sans-serif",
            fontWeight: 700,
            fontSize: 13,
            color: "#475569",
          }}
        >
          {sublabel}
        </div>
      )}
    </div>
  );
};

export const PhoneClipFrame: React.FC<{
  src: string;
  credit: string;
  trimBeforeFrames?: number;
  loopFrames?: number;
  width?: number;
  height?: number;
  x: number;
  y: number;
  rot?: number;
  accent?: string;
  delay?: number;
  topBubble?: string;
}> = ({
  src,
  credit,
  trimBeforeFrames = 0,
  loopFrames = 140,
  width = 430,
  height = 735,
  x,
  y,
  rot = -2,
  accent = "#FFD93D",
  delay = 0,
  topBubble,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - delay, fps, config: { damping: 14, stiffness: 185 } });

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        transform: `translate(-50%, -50%) translateY(${(1 - p) * 100}px) rotate(${rot}deg) scale(${0.82 + 0.18 * p})`,
        opacity: interpolate(p, [0, 0.2], [0, 1], { extrapolateRight: "clamp" }),
        zIndex: 25,
      }}
    >
      <div
        style={{
          width,
          height,
          borderRadius: 34,
          padding: 10,
          backgroundColor: "#0B0F1A",
          border: `4px solid ${accent}`,
          boxShadow: "0 30px 80px rgba(0,0,0,0.72)",
          position: "relative",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            width: "100%",
            height: "100%",
            borderRadius: 24,
            overflow: "hidden",
            position: "relative",
            backgroundColor: "#000",
          }}
        >
          <Loop durationInFrames={loopFrames}>
            <OffthreadVideo
              src={staticFile(src)}
              muted
              startFrom={trimBeforeFrames}
              style={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          </Loop>
          {topBubble && (
            <div
              style={{
                position: "absolute",
                top: 22,
                left: "50%",
                transform: "translateX(-50%)",
                backgroundColor: "#FFFFFF",
                color: "#0F172A",
                fontFamily: "MontserratBlack, sans-serif",
                fontSize: 16,
                padding: "8px 16px",
                borderRadius: 12,
                whiteSpace: "nowrap",
                boxShadow: "0 6px 18px rgba(0,0,0,0.4)",
              }}
            >
              {topBubble}
            </div>
          )}
        </div>
      </div>
      <div
        style={{
          marginTop: 10,
          textAlign: "center",
          fontFamily: "MontserratBlack, sans-serif",
          fontSize: 14,
          color: "rgba(255,255,255,0.85)",
          letterSpacing: 1.5,
          textShadow: "0 2px 8px rgba(0,0,0,0.9)",
        }}
      >
        {credit}
      </div>
    </div>
  );
};

export const QuoteSlip: React.FC<{
  heading: string;
  body: string;
  accent?: string;
  left?: number;
  top?: number;
  width?: number;
  rot?: number;
  delay?: number;
}> = ({ heading, body, accent = "#E63946", left = 72, top = 210, width = 520, rot = -1.5, delay = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - delay, fps, config: { damping: 15, stiffness: 175 } });
  return (
    <div
      style={{
        position: "absolute",
        left,
        top,
        width,
        backgroundColor: "#FBF7EC",
        color: "#0F172A",
        padding: "18px 24px",
        borderRadius: 8,
        borderLeft: `10px solid ${accent}`,
        boxShadow: "0 20px 50px rgba(0,0,0,0.5)",
        transform: `translateX(${(1 - p) * -120}px) rotate(${rot}deg)`,
        opacity: interpolate(p, [0, 0.25], [0, 1], { extrapolateRight: "clamp" }),
      }}
    >
      <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 26, color: accent, letterSpacing: 2 }}>
        {heading}
      </div>
      <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 26, lineHeight: 1.25, marginTop: 4 }}>
        {body}
      </div>
    </div>
  );
};

export const DotGridBackdrop: React.FC<{ topColor: string; botColor: string }> = ({ topColor, botColor }) => {
  const frame = useCurrentFrame();
  return (
    <>
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `radial-gradient(circle at 30% 25%, ${topColor} 0%, ${botColor} 80%)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage: "radial-gradient(rgba(255,255,255,0.09) 1.5px, transparent 1.5px)",
          backgroundSize: "48px 48px",
          backgroundPosition: `${-frame * 0.45}px ${-frame * 0.22}px`,
        }}
      />
    </>
  );
};
