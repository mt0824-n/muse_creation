import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  Loop,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type { FullSegment, FullWord } from "./fullTypes";
import { DotGridBackdrop, PhoneClipFrame, PolaroidCard, QuoteSlip, RankBadge } from "./SharedUI";

/* ---------- 00: COLD OPEN (FAST ~14s HOOK, WORD-SYNCED, STACKING-SAFE) ---------- */
export const ColdOpenFull: React.FC<{ seg: FullSegment; segWords: FullWord[] }> = ({ seg, segWords }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p2 = (seg.parts[1]?.start_s ?? seg.start_s + 9.8) - seg.start_s;
  const wt = (sub: string, fallback: number) => {
    const hit = segWords.find((w) => w.word.toLowerCase().includes(sub));
    return hit ? Math.max(0.4, hit.start_s - seg.start_s) : fallback;
  };

  const tBillionaire = wt("billionaire", 1.8);
  const tGoogle = wt("google", 3.9);
  const tRoblox = wt("roblox", 5.8);
  const tMonkey = wt("monkey", 8.1);
  const tFlash2 = tBillionaire * 0.52;

  // Beat 1a: Rapid moving Herzog penguin clip + bold 2026 hook slam
  if (t < tFlash2) {
    const pop = spring({ frame, fps, config: { damping: 14, stiffness: 250 } });
    return (
      <AbsoluteFill style={{ backgroundColor: "#06101E", overflow: "hidden" }}>
        <OffthreadVideo
          src={staticFile("user_clips/penguin_clean.mp4")}
          muted
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
        />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(6,16,30,0.45), rgba(6,16,30,0.12) 45%, rgba(6,16,30,0.82))" }} />
        <div style={{ position: "absolute", left: 82, top: 110, transform: `scale(${0.86 + 0.14 * pop})`, transformOrigin: "left top" }}>
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 168, color: "#FFD93D", lineHeight: 0.84, textShadow: "0 10px 0 #090D16" }}>
            2026
          </div>
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 40, color: "#FFFFFF", backgroundColor: "#E63946", padding: "10px 24px", display: "inline-block", transform: "rotate(-2deg)", marginTop: 10 }}>
            BROKE THE INTERNET
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // Beat 1b: Rapid flash to Gucci Morty 2.5D aura parallax
  if (t < tBillionaire) {
    return (
      <AbsoluteFill style={{ backgroundColor: "#0A1412", overflow: "hidden" }}>
        <OffthreadVideo
          src={staticFile("media/gucci_aura_parallax.mp4")}
          muted
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
        />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(6,16,12,0.4), transparent 55%, rgba(6,16,12,0.75))" }} />
        <div style={{ position: "absolute", left: 82, top: 82, fontFamily: "BebasNeueBold, sans-serif", fontSize: 112, color: "#22C55E", textShadow: "0 8px 0 #06101E" }}>
          ENDLESS AURA
        </div>
      </AbsoluteFill>
    );
  }

  // Beat 2: McNibble real cropped clip + meme_09_burger backdrop (explicitly positioned above DotGridBackdrop!)
  if (t < tGoogle) {
    const lf = Math.max(0, Math.round((t - tBillionaire) * fps));
    const slam = spring({ frame: lf, fps, config: { damping: 14, stiffness: 240 } });
    return (
      <AbsoluteFill style={{ backgroundColor: "#140D08", overflow: "hidden" }}>
        <DotGridBackdrop topColor="#3B1D0A" botColor="#0B0F1A" />
        <Img
          src={staticFile("media/meme_09_burger.jpg")}
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: 0.32, filter: "blur(3px)" }}
        />
        <PhoneClipFrame
          src="user_clips/mcnibble_clean.mp4"
          credit="FAIR USE COMMENTARY · BIG ARCH CLIP"
          trimBeforeFrames={Math.round(2.9 * fps)}
          loopFrames={120}
          x={500}
          y={490}
          width={410}
          height={680}
          rot={-3}
          accent="#FFD93D"
          topBubble="THE McNIBBLE"
        />
        <div style={{ position: "absolute", left: 815, top: 245, maxWidth: 960, transform: `scale(${0.86 + 0.14 * slam})`, transformOrigin: "left center" }}>
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 128, color: "#FFD93D", lineHeight: 0.9, textShadow: "0 10px 0 #090D16" }}>
            “PRODUCT.”
          </div>
          <div style={{ marginTop: 18, backgroundColor: "#FBF7EC", color: "#0F172A", borderLeft: "10px solid #F59E0B", borderRadius: 10, padding: "18px 28px", fontFamily: "MontserratBlack, sans-serif", fontSize: 32, boxShadow: "0 20px 50px rgba(0,0,0,0.55)", transform: "rotate(-1.5deg)" }}>
            Billionaire CEO vs. one giant burger
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // Beat 3: Baby AI Overview
  if (t < tRoblox) {
    const lf = Math.max(0, Math.round((t - tGoogle) * fps));
    const pop = spring({ frame: lf, fps, config: { damping: 14, stiffness: 220 } });
    return (
      <AbsoluteFill style={{ backgroundColor: "#09131F", overflow: "hidden" }}>
        <Img
          src={staticFile("media/meme_04_baby_ai.jpg")}
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
        />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(6,12,24,0.38), transparent 40%, rgba(6,12,24,0.68))" }} />
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: 90,
            transform: `translateX(-50%) scale(${0.82 + 0.18 * pop})`,
            backgroundColor: "#FFFFFF",
            color: "#0F172A",
            fontFamily: "MontserratBlack, sans-serif",
            fontSize: 40,
            padding: "18px 36px",
            borderRadius: 99,
            boxShadow: "0 20px 60px rgba(0,0,0,0.48)",
            whiteSpace: "nowrap",
          }}
        >
          “hi, I was just born”
        </div>
      </AbsoluteFill>
    );
  }

  // Beat 4: Huss blocky-3D court + live basketball video + 100M+ plays slam
  if (t < tMonkey) {
    const lf = Math.max(0, Math.round((t - tRoblox) * fps));
    const pop = spring({ frame: lf, fps, config: { damping: 13, stiffness: 220 } });
    return (
      <AbsoluteFill style={{ backgroundColor: "#06090F", overflow: "hidden" }}>
        <OffthreadVideo
          src={staticFile("media/basketball_1080p_30.mp4")}
          muted
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: 0.42 }}
        />
        <DotGridBackdrop topColor="rgba(16,30,58,0.55)" botColor="rgba(7,11,20,0.82)" />
        <div style={{ position: "absolute", left: 88, top: 270, transform: `scale(${0.84 + 0.16 * pop})`, transformOrigin: "left center" }}>
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 162, color: "#39FF14", lineHeight: 0.88, textShadow: "0 10px 0 #06090F" }}>
            100M+ PLAYS
          </div>
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 30, color: "#FFFFFF", backgroundColor: "#111827", border: "3px solid #39FF14", padding: "12px 24px", borderRadius: 12, display: "inline-block", marginTop: 14 }}>
            “HUSS! HUSS! HUSS!”
          </div>
        </div>
        <PhoneClipFrame
          src="media/huss_court_parallax.mp4"
          credit="IN THIS TOWN · BLOCKY 3D PARODY"
          loopFrames={140}
          x={1390}
          y={485}
          width={390}
          height={680}
          rot={2.5}
          accent="#39FF14"
          topBubble="WINTER ARC"
        />
      </AbsoluteFill>
    );
  }

  // Beat 5: Punch #1 teaser silhouette
  if (t < p2) {
    const lf = Math.max(0, Math.round((t - tMonkey) * fps));
    const pop = spring({ frame: lf, fps, config: { damping: 14, stiffness: 190 } });
    const punchFade = interpolate(t - tMonkey, [0, 1.4], [0.22, 0.58], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <AbsoluteFill style={{ backgroundColor: "#090D16", overflow: "hidden" }}>
        <Img
          src={staticFile("media/meme_01_punch_hug.jpg")}
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: "blur(9px) brightness(0.55)", opacity: punchFade }}
        />
        <DotGridBackdrop topColor="rgba(30,41,66,0.35)" botColor="rgba(9,13,22,0.72)" />
        <div style={{ position: "absolute", top: 108, left: 0, right: 0, textAlign: "center", transform: `scale(${0.86 + 0.14 * pop})` }}>
          <div style={{ display: "inline-block", backgroundColor: "#FBBF24", color: "#0B0F1A", fontFamily: "MontserratBlack, sans-serif", fontSize: 24, letterSpacing: 3, padding: "8px 24px", borderRadius: 99, marginBottom: 14 }}>
            #1 · WAIT FOR THE ENDING
          </div>
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 120, color: "#FFFFFF", lineHeight: 0.9, textShadow: "0 10px 0 #090D16" }}>
            MADE THE INTERNET <span style={{ color: "#FBBF24" }}>CRY</span>
          </div>
        </div>
        <PolaroidCard src="media/meme_01_punch_hug.jpg" label="PUNCH · #1 OF 2026" x={960} y={640} width={450} height={275} rot={-1.5} delay={Math.round(tMonkey * fps) + 2} />
      </AbsoluteFill>
    );
  }

  // Beat 6 (p2 -> end): Fast title slam right into #10!
  const lf = Math.max(0, Math.round((t - p2) * fps));
  const titlePop = spring({ frame: lf, fps, config: { damping: 13, stiffness: 220 } });
  return (
    <AbsoluteFill style={{ backgroundColor: "#090D16", overflow: "hidden" }}>
      <Img
        src={staticFile("media/meme_01_punch_hug.jpg")}
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: "blur(12px) brightness(0.42)", opacity: 0.55 }}
      />
      <DotGridBackdrop topColor="rgba(30,41,66,0.4)" botColor="rgba(9,13,22,0.78)" />
      <PolaroidCard src="media/meme_06_viking.jpg" label="#6 VIKING ROW" x={290} y={555} rot={-8} delay={Math.round(p2 * fps) + 2} />
      <PolaroidCard src="media/meme_03_aura_kid.jpg" label="#3 GUCCI MORTY" x={1630} y={535} rot={7} delay={Math.round(p2 * fps) + 5} />
      <PolaroidCard src="media/meme_01_punch_hug.jpg" label="#1 — WAIT FOR IT" x={960} y={710} rot={-1.5} delay={Math.round(p2 * fps) + 8} />
      <div style={{ position: "absolute", top: 130, left: 0, right: 0, textAlign: "center", transform: `scale(${0.78 + 0.22 * titlePop})` }}>
        <div style={{ display: "inline-block", backgroundColor: "#E63946", color: "#FFFFFF", fontFamily: "MontserratBlack, sans-serif", fontSize: 22, letterSpacing: 3, padding: "8px 24px", borderRadius: 99, marginBottom: 14 }}>
          FULL YEAR REWIND · JAN – DEC 2026
        </div>
        <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 138, lineHeight: 0.9, color: "#FFFFFF", textShadow: "0 10px 0 #090D16" }}>
          TOP 10 VIRAL MEMES <span style={{ color: "#FFD93D" }}>OF 2026</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 01: #10 NIHILIST PENGUIN ---------- */
export const PenguinFull: React.FC<{ seg: FullSegment }> = ({ seg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p2 = (seg.parts[1]?.start_s ?? seg.start_s + 16) - seg.start_s;

  if (t < 6.0) {
    return (
      <AbsoluteFill>
        <Loop durationInFrames={Math.round(2.9 * fps)}>
          <OffthreadVideo src={staticFile("media/penguin_parallax_3s.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </Loop>
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(7,17,31,0.35), transparent 45%, rgba(7,17,31,0.75))" }} />
        <RankBadge rank="#10" title="THE NIHILIST PENGUIN" dateTag="JANUARY 2026" accent="#38BDF8" darkText />
      </AbsoluteFill>
    );
  }
  if (t < p2) {
    // Real user-uploaded Herzog clip framed cleanly in a documentary monitor card!
    return (
      <AbsoluteFill>
        <DotGridBackdrop topColor="#0D253E" botColor="#060E1A" />
        <RankBadge rank="#10" title="THE NIHILIST PENGUIN" dateTag="JANUARY 2026" accent="#38BDF8" darkText />
        <div style={{ position: "absolute", left: "50%", top: "47%", transform: "translate(-50%, -50%)", width: 1200, padding: 14, borderRadius: 20, backgroundColor: "#0B1626", border: "3px solid rgba(56,189,248,0.65)", boxShadow: "0 30px 90px rgba(0,0,0,0.7)" }}>
          <div style={{ position: "relative", width: "100%", height: 640, overflow: "hidden", borderRadius: 12, backgroundColor: "#000" }}>
            <Loop durationInFrames={Math.round(6.2 * fps)}>
              <OffthreadVideo
                src={staticFile("user_clips/penguin_clean.mp4")}
                muted
                style={{ width: "100%", height: "100%", objectFit: "cover", display: "block" }}
              />
            </Loop>
          </div>
          <div style={{ display: "flex", justifyContent: "space-between", padding: "12px 10px 2px 10px", fontFamily: "MontserratBlack, sans-serif", fontSize: 16, color: "#94A3B8" }}>
            <span>CLIP CUE · Encounters at the End of the World (2007)</span>
            <span style={{ color: "#38BDF8" }}>FAIR USE COMMENTARY</span>
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <DotGridBackdrop topColor="#112A46" botColor="#060E1A" />
      <Img src={staticFile("media/meme_10_penguin.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", opacity: 0.38 }} />
      <RankBadge rank="#10" title="THE NIHILIST PENGUIN" dateTag="1.5M+ LIKES" accent="#38BDF8" darkText />
      <QuoteSlip heading="VIRAL EDIT CAPTION #1" body="“Me clocking out at 4:59 PM”" accent="#38BDF8" left={90} top={210} width={600} rot={-2} delay={Math.round(p2 * fps) + 4} />
      <QuoteSlip heading="VIRAL EDIT CAPTION #2" body="“Checking my bank account after December”" accent="#FFD93D" left={140} top={405} width={660} rot={1.5} delay={Math.round(p2 * fps) + 42} />
      <PolaroidCard src="media/penguin_adelie_2.jpg" label="ADÉLIE PENGUIN" sublabel="Wikimedia CC BY-SA 4.0 · Akulovz" x={1440} y={450} width={450} height={310} rot={4} delay={Math.round(p2 * fps) + 12} />
      <div style={{ position: "absolute", left: 90, top: 615, backgroundColor: "rgba(9,16,30,0.88)", border: "3px solid #38BDF8", borderRadius: 16, padding: "18px 36px" }}>
        <span style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 82, color: "#38BDF8", lineHeight: 0.9 }}>1.5M+</span>
        <span style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 22, color: "#E2E8F0", marginLeft: 18 }}>LIKES ON SINGLE EDITS</span>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 02: #9 McDONALD'S CEO "McNIBBLE" ---------- */
export const McNibbleFull: React.FC<{ seg: FullSegment }> = ({ seg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const globalT = seg.start_s + t;
  const p2 = (seg.parts[1]?.start_s ?? seg.start_s + 24) - seg.start_s;
  const prodSent = seg.sentences.find((s) => s.text.toLowerCase().includes("mcnibble") || s.text.toLowerCase().includes("product"));
  const slamT = prodSent ? prodSent.start_s + 0.25 : seg.start_s + 14.0;
  const isSlam = globalT >= slamT && t < p2 && globalT < slamT + 3.2;

  if (t < 7.0) {
    // Static hero illustration + SVG red marker loop drawing onto the burger
    const cp = interpolate(t, [2.2, 3.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.22, 1, 0.36, 1) });
    return (
      <AbsoluteFill>
        <Img src={staticFile("media/meme_09_burger.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
          <ellipse cx="1285" cy="495" rx="325" ry="405" fill="none" stroke="#FF3B30" strokeWidth="14" strokeLinecap="round" strokeDasharray={2250} strokeDashoffset={2250 * (1 - cp)} transform="rotate(-4 1285 495)" />
        </svg>
        <RankBadge rank="#9" title="THE McNIBBLE" dateTag="FEB – MAR 2026" accent="#F59E0B" darkText />
        <QuoteSlip heading="CHRIS KEMPCZINSKI · BIG ARCH REEL" body="Corporate executives trying to look relatable online." accent="#EF4444" left={70} top={195} width={520} rot={-2} delay={15} />
      </AbsoluteFill>
    );
  }

  if (t < p2) {
    // Real cropped vertical Reel clip (3.0 -> 9.8s) framed sleekly with callouts & monochrome breaker!
    const trimFrames = Math.round((isSlam ? 7.7 : 2.1) * fps);
    return (
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <DotGridBackdrop topColor="#2C160A" botColor="#0D0806" />
        <Img src={staticFile("media/meme_09_burger.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: 0.14, filter: isSlam ? "grayscale(100%)" : "blur(6px)" }} />
        <RankBadge rank="#9" title="THE McNIBBLE" dateTag="FEB – MAR 2026" accent="#F59E0B" darkText />
        <PhoneClipFrame
          src="user_clips/mcnibble_clean.mp4"
          credit="FAIR USE COMMENTARY · BIG ARCH REEL"
          trimBeforeFrames={trimFrames}
          loopFrames={isSlam ? 60 : 150}
          x={520}
          y={510}
          width={440}
          height={710}
          rot={-2}
          accent={isSlam ? "#FFD93D" : "#F59E0B"}
          topBubble={isSlam ? "“THAT’S A BIG BITE”" : "HOLD ON… WATCH THIS BITE"}
        />
        <div style={{ position: "absolute", left: 860, top: 230, width: 920 }}>
          <div style={{ backgroundColor: "#FFD93D", color: "#0B0F1A", padding: "22px 46px", border: "7px solid #0B0F1A", boxShadow: "0 20px 60px rgba(0,0,0,0.65)", display: "inline-block", transform: "rotate(-2.5deg)" }}>
            <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: isSlam ? 148 : 112, lineHeight: 0.9 }}>
              {isSlam ? "“PRODUCT.”" : "THE McNIBBLE"}
            </div>
          </div>
          <div style={{ marginTop: 34, display: "flex", gap: 22, alignItems: "center" }}>
            <Img src={staticFile("media/cut_bigmac.png")} style={{ width: 220, filter: "drop-shadow(0 18px 28px rgba(0,0,0,0.6))" }} />
            <div style={{ backgroundColor: "rgba(15,23,42,0.88)", border: "2px solid #F59E0B", borderRadius: 14, padding: "18px 28px", color: "#FFFFFF", fontFamily: "MontserratBlack, sans-serif", fontSize: 24, lineHeight: 1.35 }}>
              Called a burger a <span style={{ color: "#FFD93D" }}>&ldquo;product&rdquo;</span>
              <span style={{ display: "block", fontSize: 18, color: "#94A3B8", marginTop: 6 }}>
                + microscopic hesitant bite
              </span>
            </div>
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // Part 2: 15M+ views, rival roasts, McDonald's clapback
  const lf = Math.round((t - p2) * fps);
  return (
    <AbsoluteFill>
      <DotGridBackdrop topColor="#2C160A" botColor="#0D0806" />
      <RankBadge rank="#9" title="FAST-FOOD ROAST WAR" dateTag="15M+ VIEWS" accent="#F59E0B" darkText />
      <div style={{ position: "absolute", left: 72, top: 190, backgroundColor: "rgba(9,13,22,0.9)", border: "3px solid #FFD93D", borderRadius: 18, padding: "22px 40px" }}>
        <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 112, color: "#FFD93D", lineHeight: 0.9 }}>15M+ VIEWS</div>
        <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 20, color: "#E2E8F0", letterSpacing: 2 }}>AFTER GARRON NOONE&apos;S ROAST</div>
      </div>
      <QuoteSlip heading="RIVALS IN THE COMMENTS" body="Burger King · Wendy's · KFC parodies" accent="#EF4444" left={72} top={425} width={600} rot={-1.5} delay={Math.round(p2 * fps) + 25} />
      <QuoteSlip heading="McDONALD'S SOCIAL TEAM CLAPBACK" body="“can't believe this got approved” · “take a bite of our new product”" accent="#F59E0B" left={72} top={595} width={720} rot={1.2} delay={Math.round(p2 * fps) + 95} />
      <PhoneClipFrame
        src="user_clips/mcnibble_clean.mp4"
        credit="CLIP REPLAY · MUTED COMMENTARY"
        trimBeforeFrames={Math.round(3.1 * fps)}
        x={1440}
        y={485}
        width={400}
        height={660}
        rot={3}
        accent="#EF4444"
        delay={Math.round(p2 * fps) + 6}
      />
      <Img src={staticFile("media/cut_burger_nih.png")} style={{ position: "absolute", left: 950, bottom: 170, width: 220, transform: `rotate(${Math.sin(lf * 0.08) * 4}deg)`, filter: "drop-shadow(0 18px 26px rgba(0,0,0,0.65))" }} />
    </AbsoluteFill>
  );
};

/* ---------- 03: #8 -MAXXING & MOGGING ---------- */
export const MaxxingFull: React.FC<{ seg: FullSegment }> = ({ seg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p2 = (seg.parts[1]?.start_s ?? seg.start_s + 10) - seg.start_s;
  const showDict = t >= p2 + 12.0;

  return (
    <AbsoluteFill>
      <DotGridBackdrop topColor="#22143B" botColor="#0B0815" />
      <Img src={staticFile("media/meme_08_maxxing.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", opacity: showDict ? 0.25 : 0.92 }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,8,21,0.45), rgba(11,8,21,0.2), rgba(11,8,21,0.82))" }} />
      <RankBadge rank="#8" title="-MAXXING & MOGGING" dateTag="ALL OF 2026" accent="#FACC15" darkText />

      {!showDict ? (
        <div style={{ position: "absolute", left: 80, right: 80, bottom: 165, display: "flex", gap: 36, justifyContent: "center" }}>
          <div style={{ flex: 1, maxWidth: 680, backgroundColor: "rgba(18,12,33,0.9)", border: "3px solid #FACC15", borderRadius: 18, padding: "24px 32px" }}>
            <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 54, color: "#FACC15" }}>SLEEPMAXXING</div>
            <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 22, color: "#E2E8F0" }}>Mouth tape · magnesium · blackout curtains · &ldquo;yearnmaxxing&rdquo;</div>
          </div>
          <div style={{ flex: 1, maxWidth: 680, backgroundColor: "rgba(18,12,33,0.9)", border: "3px solid #A855F7", borderRadius: 18, padding: "24px 32px" }}>
            <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 54, color: "#C084FC" }}>FRAME-MOGGING</div>
            <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 22, color: "#E2E8F0" }}>Outshining someone just by standing next to them in frame</div>
          </div>
        </div>
      ) : (
        <div style={{ position: "absolute", left: 100, right: 100, top: 210, display: "flex", gap: 48 }}>
          {[
            { src: "DICTIONARY.COM · WORD OF THE YEAR", word: "-maxxing", pos: "suffix", def: "Obsessively optimizing any habit, aesthetic, or mood.", color: "#FACC15" },
            { src: "COLLINS DICTIONARY · WORD OF THE YEAR", word: "mogging", pos: "verb · slang", def: "Outshining someone effortlessly just by standing next to them.", color: "#A855F7" },
          ].map((e, i) => {
            const p = spring({ frame: frame - Math.round((p2 + 12 + i * 2.0) * fps), fps, config: { damping: 14, stiffness: 190 } });
            return (
              <div key={e.word} style={{ flex: 1, backgroundColor: "#FBF7EC", color: "#0F172A", borderRadius: 18, padding: "36px 40px", borderTop: `12px solid ${e.color}`, boxShadow: "0 26px 70px rgba(0,0,0,0.65)", transform: `translateY(${(1 - p) * 80}px) scale(${0.92 + 0.08 * p})` }}>
                <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 16, color: "#64748B", letterSpacing: 2 }}>{e.src}</div>
                <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 104, color: "#0F172A", lineHeight: 0.95, marginTop: 10 }}>{e.word}</div>
                <div style={{ fontFamily: "sans-serif", fontStyle: "italic", fontSize: 22, color: "#475569", marginBottom: 18 }}>{e.pos}</div>
                <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 28, lineHeight: 1.35, background: `linear-gradient(transparent 58%, ${e.color}66 58%)` }}>
                  {e.def}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </AbsoluteFill>
  );
};

/* ---------- 04: #7 "HE IS 20 YEARS OLD" ---------- */
export const HeIs20Full: React.FC<{ seg: FullSegment }> = ({ seg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p2 = (seg.parts[1]?.start_s ?? seg.start_s + 17) - seg.start_s;
  const flip21 = t >= p2 + 12.0;

  return (
    <AbsoluteFill>
      <Loop durationInFrames={Math.round(4.9 * fps)}>
        <OffthreadVideo src={staticFile("media/backrooms_parallax.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover", opacity: 0.45 }} />
      </Loop>
      <DotGridBackdrop topColor="rgba(38,37,22,0.45)" botColor="rgba(10,10,6,0.85)" />
      <RankBadge rank="#7" title="HE IS 20 YEARS OLD" dateTag="SUMMER 2026" accent="#EAB308" darkText />

      <PolaroidCard src="media/backrooms_render.png" label="THE BACKROOMS" sublabel="CC BY-SA 3.0 · jeanjemini" x={1480} y={380} width={450} height={270} rot={4} delay={12} />
      <PolaroidCard src="media/backrooms_orig.jpg" label="ORIGINAL PHOTO SET" sublabel="CC0 Public Domain · Oshkosh" x={1450} y={695} width={380} height={220} rot={-4} delay={36} />

      <QuoteSlip heading="EVERY HEADLINE IN 2026" body="“A24 Backrooms director Kane Parsons — he is 20 years old.”" accent="#EAB308" left={80} top={195} width={760} rot={-1.5} delay={8} />
      {t >= p2 && (
        <QuoteSlip heading="INTERNET PARODY #1" body="“Successfully parallel parked — he is 20 years old.”" accent="#FACC15" left={105} top={385} width={740} rot={1.2} delay={Math.round(p2 * fps) + 10} />
      )}
      {t >= p2 + 4 && (
        <QuoteSlip heading="INTERNET PARODY #2" body="“Defrosted the chicken — he is 20 years old.”" accent="#FACC15" left={90} top={555} width={740} rot={-1} delay={Math.round((p2 + 4) * fps)} />
      )}

      {/* Flipping Age Badge */}
      <div style={{ position: "absolute", left: 860, top: 205, backgroundColor: flip21 ? "#E63946" : "#EAB308", color: flip21 ? "#FFFFFF" : "#0B0F1A", padding: "18px 34px", borderRadius: 16, border: "5px solid #0B0F1A", boxShadow: "0 18px 40px rgba(0,0,0,0.6)", textAlign: "center", transform: `rotate(${flip21 ? 6 : -4}deg)` }}>
        <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 16, letterSpacing: 2 }}>AGE</div>
        <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 112, lineHeight: 0.85 }}>{flip21 ? "21" : "20"}</div>
        <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 14 }}>{flip21 ? "ALREADY!" : "YEARS OLD"}</div>
      </div>
    </AbsoluteFill>
  );
};
