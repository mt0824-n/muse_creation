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
import type { WordCue } from "../types";

const QUERY = "hi, I was just born";

export const GoogleAiScene: React.FC<{
  sceneStartS: number;
  typeStartS: number;
  typeStepS: number;
  searchClickS: number;
  aiCardS: number;
  aiWords: WordCue[];
}> = ({ sceneStartS, typeStartS, typeStepS, searchClickS, aiCardS, aiWords }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const globalT = sceneStartS + frame / fps;

  // Browser window pops in cleanly
  const winPop = spring({ frame, fps, config: { damping: 16, stiffness: 200 } });

  // Typing progress synced EXACTLY to Mixkit typewriter keystrokes in audio
  const rawChars = Math.floor((globalT - typeStartS) / typeStepS) + 1;
  const typedCount = globalT < typeStartS ? 0 : Math.min(QUERY.length, Math.max(0, rawChars));
  const typedText = QUERY.slice(0, typedCount);

  // Cursor path: enters -> hovers input -> moves to Search button & clicks
  const moveToInput = interpolate(globalT, [sceneStartS + 0.15, typeStartS - 0.05], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const moveToBtn = interpolate(
    globalT,
    [typeStartS + QUERY.length * typeStepS - 0.1, searchClickS - 0.04],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.22, 1, 0.36, 1) },
  );
  const cursorX =
    moveToBtn > 0
      ? interpolate(moveToBtn, [0, 1], [620, 1280])
      : interpolate(moveToInput, [0, 1], [1500, 620]);
  const cursorY =
    moveToBtn > 0
      ? interpolate(moveToBtn, [0, 1], [305, 305])
      : interpolate(moveToInput, [0, 1], [760, 305]);

  const clickRipple = interpolate(globalT, [searchClickS, searchClickS + 0.35], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const btnPressed = globalT >= searchClickS - 0.02 && globalT <= searchClickS + 0.12;

  // AI Overview Card springs open right as af_bella starts speaking!
  const cardOpen = globalT >= aiCardS;
  const cardSpring = spring({
    frame: cardOpen ? Math.round((globalT - aiCardS) * fps) : -10,
    fps,
    config: { damping: 14, stiffness: 210 },
  });

  // Polaroid pop-in on right side
  const polaroidPop = spring({
    frame: cardOpen ? Math.round((globalT - (aiCardS + 0.35)) * fps) : -10,
    fps,
    config: { damping: 13, stiffness: 190 },
  });

  // Rotating 4-point SVG sparkle (no Unicode glyph tofu!)
  const sparkleRot = frame * 1.6;
  const caretOn = Math.floor(frame / 10) % 2 === 0;

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 25% 20%, #1C2E4A 0%, #0C1220 75%)",
        overflow: "hidden",
      }}
    >
      {/* Subtle drifting background grid */}
      <AbsoluteFill
        style={{
          backgroundImage:
            "linear-gradient(rgba(255,255,255,0.04) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.04) 1px, transparent 1px)",
          backgroundSize: "56px 56px",
          backgroundPosition: `${-frame * 0.5}px ${frame * 0.25}px`,
        }}
      />

      {/* Top-left rank badge */}
      <div
        style={{
          position: "absolute",
          left: 72,
          top: 52,
          display: "flex",
          alignItems: "center",
          gap: 14,
          zIndex: 20,
        }}
      >
        <div
          style={{
            backgroundColor: "#2563EB",
            color: "#FFFFFF",
            fontFamily: "BebasNeueBold, sans-serif",
            fontSize: 48,
            padding: "2px 18px",
            borderRadius: 8,
            boxShadow: "0 8px 0 #070B14",
          }}
        >
          #4
        </div>
        <div
          style={{
            backgroundColor: "#FFFFFF",
            color: "#0F172A",
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 26,
            padding: "8px 18px",
            borderRadius: 8,
            boxShadow: "0 8px 0 #070B14",
          }}
        >
          HI, I WAS JUST BORN
        </div>
      </div>

      {/* Browser window */}
      <div
        style={{
          position: "absolute",
          left: 110,
          top: 148,
          width: 1290,
          height: 760,
          borderRadius: 22,
          backgroundColor: "#F8FAFC",
          boxShadow: "0 34px 90px rgba(0,0,0,0.65)",
          border: "2px solid rgba(255,255,255,0.22)",
          overflow: "hidden",
          transform: `scale(${0.92 + 0.08 * winPop}) translateY(${(1 - winPop) * 35}px)`,
        }}
      >
        {/* Browser chrome bar */}
        <div
          style={{
            height: 52,
            backgroundColor: "#E2E8F0",
            display: "flex",
            alignItems: "center",
            padding: "0 22px",
            gap: 10,
          }}
        >
          <span style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#EF4444" }} />
          <span style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#F59E0B" }} />
          <span style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#10B981" }} />
          <div
            style={{
              marginLeft: 20,
              flex: 1,
              height: 30,
              borderRadius: 99,
              backgroundColor: "#FFFFFF",
              display: "flex",
              alignItems: "center",
              padding: "0 16px",
              fontFamily: "sans-serif",
              fontSize: 15,
              color: "#475569",
            }}
          >
            search.example · AI Overview Reconstruction (Illustrative UI)
          </div>
        </div>

        {/* Search bar row */}
        <div style={{ padding: "50px 58px 26px 58px", display: "flex", alignItems: "center", gap: 24 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 4, fontFamily: "MontserratBlack, sans-serif", fontSize: 40 }}>
            <span style={{ color: "#2563EB" }}>S</span>
            <span style={{ color: "#EF4444" }}>e</span>
            <span style={{ color: "#F59E0B" }}>a</span>
            <span style={{ color: "#2563EB" }}>r</span>
            <span style={{ color: "#10B981" }}>c</span>
            <span style={{ color: "#EF4444" }}>h</span>
          </div>
          <div
            style={{
              flex: 1,
              height: 76,
              borderRadius: 999,
              backgroundColor: "#FFFFFF",
              border: "2.5px solid #CBD5E1",
              boxShadow: "0 8px 24px rgba(15,23,42,0.08)",
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              padding: "0 12px 0 32px",
            }}
          >
            <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 32, color: "#0F172A" }}>
              {typedText}
              {!cardOpen && caretOn && (
                <span style={{ color: "#2563EB", marginLeft: 2 }}>|</span>
              )}
            </div>
            <div
              style={{
                backgroundColor: btnPressed ? "#1D4ED8" : "#2563EB",
                color: "#FFFFFF",
                fontFamily: "MontserratBlack, sans-serif",
                fontSize: 20,
                padding: "14px 28px",
                borderRadius: 999,
                transform: btnPressed ? "scale(0.92)" : "scale(1)",
                position: "relative",
              }}
            >
              GO
              {clickRipple > 0 && clickRipple < 1 && (
                <span
                  style={{
                    position: "absolute",
                    inset: -12 * clickRipple,
                    borderRadius: 999,
                    border: `4px solid rgba(37,99,235,${1 - clickRipple})`,
                  }}
                />
              )}
            </div>
          </div>
        </div>

        {/* AI Overview streaming reply card */}
        {cardOpen && (
          <div
            style={{
              margin: "18px 58px 0 58px",
              borderRadius: 20,
              padding: "30px 36px",
              background: "linear-gradient(135deg, #EFF6FF 0%, #F5F3FF 55%, #ECFEFF 100%)",
              border: "2px solid #BFDBFE",
              boxShadow: "0 18px 40px rgba(37,99,235,0.12)",
              transform: `translateY(${(1 - cardSpring) * 44}px) scale(${0.94 + 0.06 * cardSpring})`,
              opacity: interpolate(cardSpring, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 20 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                <svg width="36" height="36" viewBox="0 0 36 36" style={{ transform: `rotate(${sparkleRot}deg)` }}>
                  <polygon
                    points="18,1 22,14 35,18 22,22 18,35 14,22 1,18 14,14"
                    fill="#2563EB"
                  />
                </svg>
                <span style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 26, color: "#1E3A8A" }}>
                  AI Overview
                </span>
              </div>
              <div
                style={{
                  backgroundColor: "#2563EB",
                  color: "#FFFFFF",
                  fontFamily: "MontserratBlack, sans-serif",
                  fontSize: 16,
                  padding: "6px 16px",
                  borderRadius: 999,
                  letterSpacing: 1,
                }}
              >
                ● SECOND VOICE · AF_BELLA
              </div>
            </div>

            <div
              style={{
                fontFamily: "MontserratBlack, sans-serif",
                fontSize: 46,
                lineHeight: 1.32,
                color: "#0F172A",
                display: "flex",
                flexWrap: "wrap",
                gap: "8px 14px",
              }}
            >
              {aiWords.map((w, i) => {
                const shown = globalT >= w.start_s - 0.02;
                const active = globalT >= w.start_s - 0.02 && globalT <= w.end_s + 0.08;
                return (
                  <span
                    key={`${w.start_s}-${i}`}
                    style={{
                      opacity: shown ? 1 : 0.14,
                      color: active ? "#2563EB" : "#0F172A",
                      backgroundColor: active ? "#DBEAFE" : "transparent",
                      padding: active ? "0 8px" : "0 2px",
                      borderRadius: 8,
                      display: "inline-block",
                    }}
                  >
                    {w.word}
                  </span>
                );
              })}
            </div>

            <div
              style={{
                marginTop: 28,
                paddingTop: 18,
                borderTop: "2px solid rgba(37,99,235,0.15)",
                display: "flex",
                gap: 14,
              }}
            >
              {["Warm welcome", "Motor skills check", "Wifi enabled?"].map((chip) => (
                <span
                  key={chip}
                  style={{
                    backgroundColor: "#FFFFFF",
                    color: "#334155",
                    fontFamily: "sans-serif",
                    fontWeight: 700,
                    fontSize: 18,
                    padding: "8px 18px",
                    borderRadius: 999,
                    border: "1.5px solid #CBD5E1",
                  }}
                >
                  {chip}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Tilted Polaroid pop-in on right side */}
      {cardOpen && (
        <div
          style={{
            position: "absolute",
            right: 68,
            bottom: 130,
            width: 390,
            padding: "14px 14px 48px 14px",
            backgroundColor: "#F6F3EC",
            borderRadius: 8,
            boxShadow: "0 28px 70px rgba(0,0,0,0.65)",
            transform: `translateY(${(1 - polaroidPop) * 140}px) rotate(5deg) scale(${0.75 + 0.25 * polaroidPop})`,
            opacity: interpolate(polaroidPop, [0, 0.2], [0, 1], { extrapolateRight: "clamp" }),
          }}
        >
          <Img
            src={staticFile("media/meme_04_baby_ai.jpg")}
            style={{ width: "100%", height: 245, objectFit: "cover", borderRadius: 4 }}
          />
          <div
            style={{
              marginTop: 12,
              textAlign: "center",
              fontFamily: "BebasNeueBold, sans-serif",
              fontSize: 30,
              color: "#0F172A",
              letterSpacing: 1.5,
            }}
          >
            &ldquo;WELCOME TO EARTH!&rdquo;
          </div>
        </div>
      )}

      {/* Animated SVG pointer cursor */}
      {!cardOpen && (
        <svg
          width="46"
          height="46"
          viewBox="0 0 24 24"
          style={{
            position: "absolute",
            left: cursorX,
            top: cursorY,
            zIndex: 50,
            filter: "drop-shadow(0 6px 10px rgba(0,0,0,0.4))",
          }}
        >
          <path d="M3 2 L20 12 L12 14 L15 21 L12 22 L9 15 L3 20 Z" fill="#0F172A" stroke="#FFFFFF" strokeWidth="1.5" />
        </svg>
      )}
    </AbsoluteFill>
  );
};
