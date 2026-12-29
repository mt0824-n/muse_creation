import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export const McNibbleScene: React.FC<{
  sceneStartS: number;
  productSlamS: number;
}> = ({ sceneStartS, productSlamS }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const globalT = sceneStartS + frame / fps;
  const localT = frame / fps;

  // Badge pops in right at scene open
  const badgePop = spring({ frame, fps, config: { damping: 13, stiffness: 230 } });

  // SVG red marker circle draws progressively around the burger (synced to marker_line SFX ~ +2.1s)
  const circleProg = interpolate(localT, [1.95, 2.75], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const ellipsePerimeter = 2250;

  // Curved arrow + callout tag
  const arrowProg = interpolate(localT, [2.6, 3.1], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const tagPop = spring({
    frame: frame - Math.round(2.75 * fps),
    fps,
    config: { damping: 12, stiffness: 250 },
  });

  // Paper slip card slides in (synced to paper_move SFX ~ +0.85s)
  const cardSlide = spring({
    frame: frame - Math.round(0.85 * fps),
    fps,
    config: { damping: 15, stiffness: 170 },
  });

  // Bite sticker pops right on crunch SFX (~ +3.55s)
  const bitePop = spring({
    frame: frame - Math.round(3.45 * fps),
    fps,
    config: { damping: 11, stiffness: 270 },
  });

  // Dramatic Editorial Breaker right on "PRODUCT" after the 4-frame hard mute!
  const isSlam = globalT >= productSlamS - 0.04;
  const slamFrame = Math.round((globalT - (productSlamS - 0.04)) * fps);
  const slamSpring = spring({
    frame: isSlam ? slamFrame : -10,
    fps,
    config: { damping: 10, stiffness: 320 },
  });

  const bgFilter = isSlam ? "grayscale(88%) contrast(1.2) brightness(0.62)" : "none";

  return (
    <AbsoluteFill style={{ backgroundColor: "#1B110A", overflow: "hidden" }}>
      {/* 100% STATIC CAMERA HOLD (0% zoompan!) */}
      <Img
        src={staticFile("media/meme_09_burger.jpg")}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          filter: bgFilter,
        }}
      />

      {/* Hand-drawn SVG red marker loop + curved arrow pointing right at the burger */}
      <svg
        width="1920"
        height="1080"
        viewBox="0 0 1920 1080"
        style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
      >
        <defs>
          <filter id="markerGlow" x="-20%" y="-20%" width="140%" height="140%">
            <feDropShadow dx="0" dy="4" stdDeviation="6" floodColor="#000000" floodOpacity="0.65" />
          </filter>
        </defs>
        <ellipse
          cx="1285"
          cy="495"
          rx="325"
          ry="405"
          fill="none"
          stroke={isSlam ? "#FFD93D" : "#FF3B30"}
          strokeWidth="14"
          strokeLinecap="round"
          strokeDasharray={ellipsePerimeter}
          strokeDashoffset={ellipsePerimeter * (1 - circleProg)}
          transform="rotate(-4 1285 495)"
          filter="url(#markerGlow)"
        />
        {/* Arrow curving from upper center into the top bun */}
        <path
          d="M 885 160 Q 1030 95 1135 210"
          fill="none"
          stroke="#FFD93D"
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray="360"
          strokeDashoffset={360 * (1 - arrowProg)}
          filter="url(#markerGlow)"
        />
        {arrowProg > 0.8 && (
          <polygon points="1152,226 1110,214 1138,184" fill="#FFD93D" filter="url(#markerGlow)" />
        )}
      </svg>

      {/* Top-left rank badge */}
      <div
        style={{
          position: "absolute",
          left: 72,
          top: 66,
          display: "flex",
          alignItems: "center",
          gap: 14,
          transform: `scale(${0.7 + 0.3 * badgePop}) translateX(${(1 - badgePop) * -60}px)`,
        }}
      >
        <div
          style={{
            backgroundColor: "#E63946",
            color: "#FFFFFF",
            fontFamily: "BebasNeueBold, sans-serif",
            fontSize: 54,
            padding: "4px 20px",
            borderRadius: 8,
            boxShadow: "0 8px 0 #0B0F1A",
          }}
        >
          #9
        </div>
        <div
          style={{
            backgroundColor: "#FFD93D",
            color: "#0B0F1A",
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 32,
            padding: "10px 22px",
            borderRadius: 8,
            boxShadow: "0 8px 0 #0B0F1A",
          }}
        >
          THE McNIBBLE
        </div>
      </div>

      {/* Paper Exhibit slip card */}
      <div
        style={{
          position: "absolute",
          left: 72,
          top: 175,
          width: 440,
          backgroundColor: "#FBF7EC",
          color: "#151922",
          padding: "16px 22px",
          borderRadius: 6,
          borderLeft: "10px solid #E63946",
          boxShadow: "0 20px 44px rgba(0,0,0,0.5)",
          transform: `translateX(${(1 - cardSlide) * -520}px) rotate(-2deg)`,
        }}
      >
        <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 28, color: "#E63946", letterSpacing: 2 }}>
          EXHIBIT A · FEB 2026
        </div>
        <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 22, lineHeight: 1.25 }}>
          Static Hold + SVG Callout
          <span style={{ display: "block", fontSize: 16, color: "#4B5563", marginTop: 4 }}>
            0% camera zoom — motion draws the eye
          </span>
        </div>
      </div>

      {/* Callout tag on arrow */}
      {localT >= 2.75 && (
        <div
          style={{
            position: "absolute",
            left: 690,
            top: 90,
            backgroundColor: "#FFD93D",
            color: "#0B0F1A",
            padding: "8px 18px",
            borderRadius: 6,
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 22,
            boxShadow: "0 8px 0 #0B0F1A",
            transform: `scale(${tagPop}) rotate(-3deg)`,
          }}
        >
          0.02% BITE ZONE
        </div>
      )}

      {/* Real CC cutout sticker popping on crunch foley */}
      {localT >= 3.45 && (
        <div
          style={{
            position: "absolute",
            right: 52,
            bottom: 130,
            transform: `scale(${bitePop}) rotate(6deg)`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
          }}
        >
          <Img
            src={staticFile("media/cut_burger_nih.png")}
            style={{ width: 220, filter: "drop-shadow(0 18px 28px rgba(0,0,0,0.65))" }}
          />
          <div
            style={{
              marginTop: -12,
              backgroundColor: "#0B0F1A",
              color: "#FFD93D",
              fontFamily: "MontserratBlack, sans-serif",
              fontSize: 16,
              padding: "4px 12px",
              borderRadius: 6,
            }}
          >
            *CRUNCH* (REAL SFX)
          </div>
        </div>
      )}

      {/* Editorial Breaker Slam right on "PRODUCT" after 4-frame hard mute */}
      {isSlam && (
        <AbsoluteFill
          style={{
            display: "flex",
            flexDirection: "row",
            alignItems: "center",
            justifyContent: "flex-end",
            paddingRight: 85,
            paddingBottom: 100,
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              backgroundColor: "#FFD93D",
              color: "#0B0F1A",
              padding: "22px 58px",
              border: "8px solid #0B0F1A",
              boxShadow: "0 24px 70px rgba(0,0,0,0.75)",
              transform: `rotate(-4deg) scale(${0.5 + 0.5 * slamSpring})`,
              position: "relative",
            }}
          >
            <div
              style={{
                fontFamily: "BebasNeueBold, sans-serif",
                fontSize: 148,
                lineHeight: 0.9,
                letterSpacing: 4,
              }}
            >
              &ldquo;PRODUCT.&rdquo;
            </div>
            <div
              style={{
                position: "absolute",
                right: -34,
                top: -28,
                backgroundColor: "#E63946",
                color: "#FFFFFF",
                fontFamily: "MontserratBlack, sans-serif",
                fontSize: 22,
                padding: "6px 16px",
                border: "4px solid #0B0F1A",
                transform: "rotate(12deg)",
              }}
            >
              HARD MUTE HIT
            </div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
