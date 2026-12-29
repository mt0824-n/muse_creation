import React from "react";
import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const Polaroid: React.FC<{
  src: string;
  label: string;
  x: number;
  y: number;
  rot: number;
  delayFrames: number;
}> = ({ src, label, x, y, rot, delayFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({
    frame: frame - delayFrames,
    fps,
    config: { damping: 14, stiffness: 190 },
  });
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: 390,
        padding: "14px 14px 48px 14px",
        backgroundColor: "#F6F3EC",
        borderRadius: 6,
        boxShadow: "0 24px 60px rgba(0,0,0,0.55)",
        transform: `translate(-50%, -50%) translateY(${(1 - p) * 90}px) rotate(${rot + (1 - p) * -10}deg) scale(${0.75 + p * 0.25})`,
        opacity: interpolate(p, [0, 0.25], [0, 1], { extrapolateRight: "clamp" }),
      }}
    >
      <Img src={staticFile(src)} style={{ width: "100%", height: 220, objectFit: "cover", borderRadius: 2 }} />
      <div
        style={{
          marginTop: 10,
          textAlign: "center",
          fontFamily: "BebasNeueBold, sans-serif",
          fontSize: 30,
          letterSpacing: 1.5,
          color: "#111624",
        }}
      >
        {label}
      </div>
    </div>
  );
};

export const HookScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // Shot 1: 0.0 -> 1.6s  | 2.5D parallax penguin + bold 2026 stamp
  if (t < 1.6) {
    const slam = spring({ frame, fps, config: { damping: 12, stiffness: 260 } });
    return (
      <AbsoluteFill style={{ backgroundColor: "#0B1020" }}>
        <OffthreadVideo
          src={staticFile("media/penguin_parallax_3s.mp4")}
          muted
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
        <AbsoluteFill
          style={{
            background: "linear-gradient(180deg, rgba(10,14,24,0.3) 0%, rgba(10,14,24,0.05) 45%, rgba(10,14,24,0.75) 100%)",
          }}
        />
        <div
          style={{
            position: "absolute",
            left: 110,
            top: 90,
            transform: `scale(${0.6 + 0.4 * slam}) rotate(${(1 - slam) * -6}deg)`,
            opacity: interpolate(frame, [0, 4], [0, 1], { extrapolateRight: "clamp" }),
          }}
        >
          <div
            style={{
              fontFamily: "BebasNeueBold, sans-serif",
              fontSize: 168,
              lineHeight: 0.88,
              color: "#FFD93D",
              textShadow: "0 10px 0 #0B1020, 0 20px 50px rgba(0,0,0,0.65)",
            }}
          >
            2026
          </div>
          <div
            style={{
              fontFamily: "MontserratBlack, sans-serif",
              fontSize: 38,
              color: "#FFFFFF",
              backgroundColor: "#E63946",
              padding: "8px 20px",
              display: "inline-block",
              transform: "rotate(-2deg)",
              boxShadow: "0 10px 24px rgba(0,0,0,0.5)",
            }}
          >
            BROKE THE INTERNET
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // Shot 2: 1.6 -> 3.0s  | Whip-slide static burger + popping cutout sticker
  if (t < 3.0) {
    const lf = frame - Math.round(1.6 * fps);
    const slideX = interpolate(lf, [0, 7], [220, 0], { extrapolateRight: "clamp" });
    const pop = spring({ frame: lf - 4, fps, config: { damping: 11, stiffness: 280 } });
    return (
      <AbsoluteFill style={{ backgroundColor: "#1E120A", overflow: "hidden" }}>
        <div style={{ width: "100%", height: "100%", transform: `translateX(${slideX}px)` }}>
          <Img src={staticFile("media/meme_09_burger.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
        <Img
          src={staticFile("media/cut_bigmac.png")}
          style={{
            position: "absolute",
            right: 90,
            top: 90,
            width: 310,
            transform: `scale(${pop}) rotate(${8 - pop * 6}deg)`,
            filter: "drop-shadow(0 20px 30px rgba(0,0,0,0.6))",
          }}
        />
        <div
          style={{
            position: "absolute",
            left: 80,
            top: 84,
            backgroundColor: "#FFD93D",
            color: "#111624",
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 34,
            padding: "10px 22px",
            transform: `rotate(-3deg) scale(${spring({ frame: lf, fps, config: { damping: 12, stiffness: 260 } })})`,
            boxShadow: "0 10px 0 #111624",
          }}
        >
          #9 · THE McNIBBLE
        </div>
      </AbsoluteFill>
    );
  }

  // Shot 3: 3.0 -> 4.4s  | Baby AI scene + floating search bar
  if (t < 4.4) {
    const lf = frame - Math.round(3.0 * fps);
    const typed = "hi, I was just born".slice(0, Math.min(19, Math.floor(lf * 0.9)));
    const pop = spring({ frame: lf, fps, config: { damping: 14, stiffness: 240 } });
    return (
      <AbsoluteFill style={{ backgroundColor: "#0F172A" }}>
        <Img src={staticFile("media/meme_04_baby_ai.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        <AbsoluteFill style={{ backgroundColor: "rgba(10,16,32,0.28)" }} />
        <div
          style={{
            position: "absolute",
            top: 100,
            left: "50%",
            transform: `translateX(-50%) scale(${0.8 + 0.2 * pop})`,
            width: 820,
            padding: "22px 34px",
            borderRadius: 999,
            backgroundColor: "#FFFFFF",
            color: "#111827",
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 38,
            boxShadow: "0 24px 60px rgba(0,0,0,0.45)",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          <span>{typed}<span style={{ color: "#2563EB" }}>|</span></span>
          <span style={{ fontSize: 28, color: "#4285F4" }}>SEARCH</span>
        </div>
      </AbsoluteFill>
    );
  }

  // Shot 4: 4.4 -> 5.8s  | Real Pexels basketball MP4 + bold stat hit
  if (t < 5.8) {
    const lf = frame - Math.round(4.4 * fps);
    const slam = spring({ frame: lf, fps, config: { damping: 13, stiffness: 260 } });
    return (
      <AbsoluteFill style={{ backgroundColor: "#000" }}>
        <OffthreadVideo
          src={staticFile("media/basketball_1080p_30.mp4")}
          muted
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.45), rgba(0,0,0,0.25), rgba(0,0,0,0.7))" }} />
        <div
          style={{
            position: "absolute",
            left: 100,
            top: 120,
            transform: `scale(${0.7 + 0.3 * slam})`,
          }}
        >
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 138, color: "#39FF14", lineHeight: 0.9, textShadow: "0 10px 0 #0A0F1C" }}>
            106M+ PLAYS
          </div>
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 30, color: "#FFFFFF", letterSpacing: 3 }}>
            REAL FOOTAGE · V4 PIPELINE
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // Shot 5: 5.8 -> end | Atmospheric title card + staggered Polaroid fan
  const lf = frame - Math.round(5.8 * fps);
  const titlePop = spring({ frame: lf, fps, config: { damping: 14, stiffness: 200 } });
  const exitFade = interpolate(frame, [durationInFrames - 8, durationInFrames], [1, 0.2], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 50% 42%, #1E2942 0%, #090D18 72%)",
        opacity: exitFade,
        overflow: "hidden",
      }}
    >
      {/* Subtle animated dot grid */}
      <AbsoluteFill
        style={{
          backgroundImage: "radial-gradient(rgba(255,255,255,0.12) 1.5px, transparent 1.5px)",
          backgroundSize: "48px 48px",
          backgroundPosition: `${-lf * 1.1}px ${-lf * 0.4}px`,
          opacity: 0.45,
        }}
      />
      <Polaroid src="media/meme_06_viking.jpg" label="#6 VIKING ROW" x={320} y={530} rot={-8} delayFrames={Math.round(5.8 * fps) + 2} />
      <Polaroid src="media/meme_03_aura_kid.jpg" label="#3 GUCCI AURA" x={1600} y={520} rot={7} delayFrames={Math.round(5.8 * fps) + 8} />
      <Polaroid src="media/meme_01_punch_hug.jpg" label="#1 PUNCH" x={960} y={760} rot={-2} delayFrames={Math.round(5.8 * fps) + 14} />

      <div
        style={{
          position: "absolute",
          top: 135,
          left: 0,
          right: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          transform: `scale(${0.75 + 0.25 * titlePop})`,
        }}
      >
        <div
          style={{
            padding: "8px 24px",
            borderRadius: 999,
            backgroundColor: "#E63946",
            color: "#FFFFFF",
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 22,
            letterSpacing: 3,
            marginBottom: 14,
            boxShadow: "0 8px 24px rgba(230,57,70,0.45)",
          }}
        >
          V4 SHOWCASE REEL · ZERO FLAT ZOOMPAN
        </div>
        <div
          style={{
            fontFamily: "BebasNeueBold, sans-serif",
            fontSize: 138,
            lineHeight: 0.9,
            color: "#FFFFFF",
            letterSpacing: 3,
            textShadow: "0 10px 0 #090D18, 0 24px 60px rgba(0,0,0,0.65)",
          }}
        >
          TOP 10 MEMES <span style={{ color: "#FFD93D" }}>OF 2026</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};
