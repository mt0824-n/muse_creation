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

/* ---------- 05: #6 THE VIKING ROW (with Drive clip VIKING.mp4) ---------- */
export const VikingRowFull: React.FC<{ seg: FullSegment }> = ({ seg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p2 = (seg.parts[1]?.start_s ?? seg.start_s + 18) - seg.start_s;
  const routeProg = interpolate(t, [p2, p2 + 3.2], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const beatPulse = 0.5 + 0.5 * Math.sin(t * Math.PI * 2.2);

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <DotGridBackdrop topColor="#2B0E18" botColor="#0B152B" />
      <Img
        src={staticFile(t < p2 ? "media/stadium_real.jpg" : "media/viking_ship.jpg")}
        style={{ width: "100%", height: "100%", objectFit: "cover", opacity: 0.28 }}
      />
      <RankBadge rank="#6" title="THE VIKING ROW" dateTag="SUMMER 2026" accent="#EF4444" />

      {/* Real cropped vertical clip from Drive: Haaland roar -> Oslo Royal Palace Viking Row -> Times Square! */}
      <PhoneClipFrame
        src="user_clips/viking_clean.mp4"
        credit="VIA VG · FAIR USE COMMENTARY"
        trimBeforeFrames={t < p2 ? 0 : Math.round(4.6 * fps)}
        x={470}
        y={505}
        width={420}
        height={720}
        rot={-2}
        accent="#EF4444"
        topBubble={t < p2 ? "NORWAY · WORLD CUP 2026" : "OSLO → NYC · 48 HRS"}
      />

      {t < p2 ? (
        <div style={{ position: "absolute", left: 790, top: 205, width: 1020 }}>
          <div style={{ backgroundColor: "rgba(11,21,43,0.9)", border: "3px solid #EF4444", borderRadius: 20, padding: "32px 42px", boxShadow: "0 24px 60px rgba(0,0,0,0.55)" }}>
            <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 18, color: "#93C5FD", letterSpacing: 2.5 }}>
              FIRST MEN&apos;S WORLD CUP IN 28 YEARS
            </div>
            <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 112, color: "#FFFFFF", lineHeight: 0.9, marginTop: 8 }}>
              ERLING HAALAND &amp; <span style={{ color: "#EF4444" }}>NORWAY</span>
            </div>
            <div style={{ marginTop: 24, display: "flex", gap: 18, alignItems: "center" }}>
              {["BOOM", "—", "ROW!", "BOOM", "—", "ROW!"].map((tok, i) => (
                <span
                  key={i}
                  style={{
                    fontFamily: "BebasNeueBold, sans-serif",
                    fontSize: tok === "—" ? 42 : 58,
                    color: tok === "ROW!" ? "#FFD93D" : "#FFFFFF",
                    transform: `scale(${tok === "ROW!" ? 1 + beatPulse * 0.12 : 1})`,
                    display: "inline-block",
                  }}
                >
                  {tok}
                </span>
              ))}
            </div>
          </div>
          <PolaroidCard src="media/meme_06_viking.jpg" label="IMAGINARY LONGSHIP" x={500} y={530} width={520} height={240} rot={2.5} delay={25} />
        </div>
      ) : (
        <div style={{ position: "absolute", left: 790, top: 195, width: 1040 }}>
          {/* Animated Oslo -> Boston route map SVG */}
          <div style={{ backgroundColor: "rgba(9,17,34,0.92)", border: "3px solid #60A5FA", borderRadius: 22, padding: "24px 30px", boxShadow: "0 24px 60px rgba(0,0,0,0.6)" }}>
            <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 18, color: "#FFD93D", letterSpacing: 2.5, marginBottom: 8 }}>
              PITCH → REAL LIFE IN 48 HOURS
            </div>
            <svg width="960" height="310" viewBox="0 0 960 310">
              {/* Stylized continents */}
              <path d="M40 80 L230 60 L290 120 L250 220 L180 260 L90 230 Z" fill="#1E293B" stroke="#334155" strokeWidth="3" />
              <path d="M640 50 L870 40 L910 130 L860 220 L700 240 L630 150 Z" fill="#1E293B" stroke="#334155" strokeWidth="3" />
              {/* Route arc */}
              <path d="M 745 110 Q 490 5 225 145" fill="none" stroke="#38BDF8" strokeWidth="6" strokeDasharray="12 10" />
              <path d="M 745 110 Q 490 5 225 145" fill="none" stroke="#FFD93D" strokeWidth="8" strokeLinecap="round" strokeDasharray={640} strokeDashoffset={640 * (1 - routeProg)} />
              {/* Oslo pin */}
              <circle cx="745" cy="110" r="14" fill="#EF4444" stroke="#FFFFFF" strokeWidth="4" />
              <text x="745" y="152" textAnchor="middle" fill="#FFFFFF" fontFamily="MontserratBlack, sans-serif" fontSize="22">OSLO</text>
              {/* Boston pin */}
              <circle cx="225" cy="145" r="14" fill="#39FF14" stroke="#FFFFFF" strokeWidth="4" />
              <text x="225" y="188" textAnchor="middle" fill="#FFFFFF" fontFamily="MontserratBlack, sans-serif" fontSize="22">BOSTON</text>
            </svg>
          </div>
          <div style={{ display: "flex", gap: 22, marginTop: 24 }}>
            <div style={{ flex: 1, backgroundColor: "#EF4444", color: "#FFFFFF", borderRadius: 14, padding: "20px 26px", fontFamily: "MontserratBlack, sans-serif", fontSize: 22 }}>
              Subways · Escalators · Beaches
            </div>
            <div style={{ flex: 1, backgroundColor: "#FFD93D", color: "#0B0F1A", borderRadius: 14, padding: "20px 26px", fontFamily: "MontserratBlack, sans-serif", fontSize: 22 }}>
              Top Group Halloween Costume
            </div>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

/* ---------- 06: #5 ROBERT PATTINSON ---------- */
export const BeggarsFull: React.FC<{ seg: FullSegment }> = ({ seg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p2 = (seg.parts[1]?.start_s ?? seg.start_s + 11) - seg.start_s;
  const qSent = seg.sentences.find((s) => s.text.toLowerCase().includes("somebody get these beggars"));
  const slamT = qSent ? qSent.start_s - seg.start_s : p2 + 1.0;

  return (
    <AbsoluteFill>
      <Loop durationInFrames={Math.round(5 * fps)}>
        <OffthreadVideo src={staticFile("media/odyssey_parallax.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </Loop>
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(16,10,6,0.72) 0%, rgba(16,10,6,0.35) 55%, rgba(16,10,6,0.78) 100%)" }} />
      <RankBadge rank="#5" title="GET THESE BEGGARS OUT" dateTag="AUGUST 2026" accent="#F97316" darkText />

      <PolaroidCard
        src="media/pattinson_2025.jpg"
        label="ROBERT PATTINSON"
        sublabel="Berlinale 2025 · CC BY-SA 4.0 Harald Krichel"
        x={1510}
        y={470}
        width={400}
        height={470}
        rot={3.5}
        delay={18}
      />

      {t >= slamT && (
        <div style={{ position: "absolute", left: 74, top: 205, width: 1080, backgroundColor: "#F97316", color: "#0B0F1A", padding: "26px 40px", border: "7px solid #0B0F1A", boxShadow: "0 24px 60px rgba(0,0,0,0.7)", transform: "rotate(-2deg)" }}>
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 82, lineHeight: 0.94 }}>
            &ldquo;SOMEBODY GET THESE BEGGARS OUT OF HERE!&rdquo;
          </div>
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 18, marginTop: 10, letterSpacing: 2 }}>
            ANTINOUS · CHRISTOPHER NOLAN&apos;S THE ODYSSEY
          </div>
        </div>
      )}

      {t >= p2 + 3 && (
        <div style={{ position: "absolute", left: 74, top: 530, width: 1080, height: 220 }}>
          <QuoteSlip heading="SELF-CHECKOUT / STREAMING" body="“Want to upgrade to ad-free for $19.99?”" accent="#FFD93D" left={0} top={0} width={520} rot={-1.5} delay={Math.round((p2 + 3) * fps)} />
          <QuoteSlip heading="YOUR FRIEND" body="“Can I get a bite of your fries?”" accent="#F97316" left={555} top={0} width={500} rot={1.5} delay={Math.round((p2 + 6) * fps)} />
        </div>
      )}
    </AbsoluteFill>
  );
};

/* ---------- 07: #4 "HI, I WAS JUST BORN" ---------- */
export const JustBornFull: React.FC<{ seg: FullSegment; segWords: FullWord[] }> = ({ seg, segWords }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const globalT = seg.start_s + frame / fps;
  const p2 = seg.parts[1]?.start_s ?? seg.start_s + 22;
  const aiSent = seg.sentences.find((s) => s.role === "ai_voice");
  const aiStart = aiSent ? aiSent.start_s : seg.start_s + 12.0;
  const aiWords = segWords.filter((w) => w.role === "ai_voice");

  const QUERY = "hi, I was just born";
  const typeStart = Math.max(seg.start_s + 4.5, aiStart - 2.3);
  const typeStep = 0.095;
  const clickT = typeStart + QUERY.length * typeStep + 0.2;
  const typedCount = globalT < typeStart ? 0 : Math.min(QUERY.length, Math.floor((globalT - typeStart) / typeStep) + 1);
  const cardOpen = globalT >= aiStart - 0.14;
  const cardSpring = spring({ frame: cardOpen ? Math.round((globalT - (aiStart - 0.14)) * fps) : -10, fps, config: { damping: 14, stiffness: 205 } });

  if (globalT >= p2) {
    return (
      <AbsoluteFill>
        <DotGridBackdrop topColor="#0F343D" botColor="#061316" />
        <RankBadge rank="#4" title="HI, I WAS JUST BORN" dateTag="AUG – NOV 2026" accent="#2DD4BF" darkText />
        <div style={{ position: "absolute", left: 82, top: 200, backgroundColor: "rgba(9,20,24,0.92)", border: "3px solid #2DD4BF", borderRadius: 20, padding: "32px 46px" }}>
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 124, color: "#2DD4BF", lineHeight: 0.9 }}>1.3M+ VIEWS</div>
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 22, color: "#E2E8F0", letterSpacing: 2 }}>SPANISH-LANGUAGE TIKTOK WAVE (OCT 2026)</div>
        </div>
        <QuoteSlip heading="PREDECESSOR · 2025" body="Sequel to the “Where Is Mama?” AI trend" accent="#60A5FA" left={82} top={455} width={680} rot={-1.5} delay={Math.round((p2 - seg.start_s) * fps) + 8} />
        <PolaroidCard src="media/meme_04_baby_ai.jpg" label="NEWBORN WI-FI ACCESS" x={1420} y={480} width={520} height={330} rot={3} delay={Math.round((p2 - seg.start_s) * fps) + 12} />
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill>
      <DotGridBackdrop topColor="#172A46" botColor="#0A101E" />
      <RankBadge rank="#4" title="HI, I WAS JUST BORN" dateTag="AUG – NOV 2026" accent="#2DD4BF" darkText />
      <div style={{ position: "absolute", left: 96, top: 150, width: 1280, height: 735, borderRadius: 22, backgroundColor: "#F8FAFC", boxShadow: "0 32px 84px rgba(0,0,0,0.65)", overflow: "hidden" }}>
        <div style={{ height: 50, backgroundColor: "#E2E8F0", display: "flex", alignItems: "center", padding: "0 20px", gap: 10 }}>
          <span style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#EF4444" }} />
          <span style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#F59E0B" }} />
          <span style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#10B981" }} />
          <div style={{ marginLeft: 18, flex: 1, height: 28, borderRadius: 99, backgroundColor: "#FFFFFF", padding: "0 16px", display: "flex", alignItems: "center", fontFamily: "sans-serif", fontSize: 14, color: "#475569" }}>
            search.example · AI Overview Reconstruction
          </div>
        </div>
        <div style={{ padding: "46px 52px 24px 52px", display: "flex", alignItems: "center", gap: 22 }}>
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 38 }}>
            <span style={{ color: "#2563EB" }}>S</span>
            <span style={{ color: "#EF4444" }}>e</span>
            <span style={{ color: "#F59E0B" }}>a</span>
            <span style={{ color: "#2563EB" }}>r</span>
            <span style={{ color: "#10B981" }}>c</span>
            <span style={{ color: "#EF4444" }}>h</span>
          </div>
          <div style={{ flex: 1, height: 74, borderRadius: 99, backgroundColor: "#FFFFFF", border: "2.5px solid #CBD5E1", display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 12px 0 30px" }}>
            <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 32, color: "#0F172A" }}>
              {QUERY.slice(0, typedCount)}
              {!cardOpen && Math.floor(frame / 10) % 2 === 0 && <span style={{ color: "#2563EB" }}>|</span>}
            </div>
            <div style={{ backgroundColor: globalT >= clickT - 0.02 && globalT <= clickT + 0.1 ? "#1D4ED8" : "#2563EB", color: "#FFFFFF", fontFamily: "MontserratBlack, sans-serif", fontSize: 20, padding: "14px 28px", borderRadius: 99 }}>
              GO
            </div>
          </div>
        </div>
        {cardOpen && (
          <div style={{ margin: "16px 52px", borderRadius: 20, padding: "28px 34px", background: "linear-gradient(135deg, #EFF6FF, #F5F3FF)", border: "2px solid #BFDBFE", transform: `translateY(${(1 - cardSpring) * 40}px) scale(${0.94 + 0.06 * cardSpring})` }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 16 }}>
              <svg width="34" height="34" viewBox="0 0 36 36" style={{ transform: `rotate(${frame * 1.5}deg)` }}>
                <polygon points="18,1 22,14 35,18 22,22 18,35 14,22 1,18 14,14" fill="#2563EB" />
              </svg>
              <span style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 26, color: "#1E3A8A" }}>AI Overview</span>
            </div>
            <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 44, lineHeight: 1.32, color: "#0F172A", display: "flex", flexWrap: "wrap", gap: "8px 14px" }}>
              {aiWords.map((w, i) => {
                const shown = globalT >= w.start_s - 0.02;
                const active = globalT >= w.start_s - 0.02 && globalT <= w.end_s + 0.08;
                return (
                  <span key={i} style={{ opacity: shown ? 1 : 0.14, color: active ? "#2563EB" : "#0F172A", backgroundColor: active ? "#DBEAFE" : "transparent", padding: active ? "0 8px" : "0 2px", borderRadius: 8 }}>
                    {w.word}
                  </span>
                );
              })}
            </div>
          </div>
        )}
      </div>
      <PolaroidCard src="media/meme_04_baby_ai.jpg" label="“WELCOME TO EARTH!”" x={1605} y={540} width={380} height={240} rot={4} delay={Math.round((aiStart - seg.start_s) * fps)} />
    </AbsoluteFill>
  );
};

/* ---------- 08: #3 GUCCI MORTY ---------- */
export const GucciMortyFull: React.FC<{ seg: FullSegment }> = ({ seg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p2 = (seg.parts[1]?.start_s ?? seg.start_s + 18) - seg.start_s;
  const deadS = seg.sentences.find((s) => s.text.toLowerCase().includes("that's it"));
  const isDead = deadS ? seg.start_s + t >= deadS.start_s && seg.start_s + t < deadS.end_s + 2.5 : false;

  return (
    <AbsoluteFill>
      <Loop durationInFrames={Math.round(5 * fps)}>
        <OffthreadVideo src={staticFile("media/gucci_aura_parallax.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover", filter: isDead ? "grayscale(100%) contrast(1.15) brightness(0.62)" : "none" }} />
      </Loop>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(9,23,17,0.38), transparent 45%, rgba(9,23,17,0.82))" }} />
      <RankBadge rank="#3" title="GUCCI MORTY" dateTag="AUG – SEP 2026" accent="#22C55E" darkText />

      {isDead && (
        <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center" }}>
          <div style={{ backgroundColor: "#FFD93D", color: "#0B0F1A", padding: "22px 48px", border: "7px solid #0B0F1A", transform: "rotate(-3deg)", boxShadow: "0 24px 60px rgba(0,0,0,0.75)" }}>
            <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 108, lineHeight: 0.92 }}>NO JOKE. NO PUNCHLINE.</div>
          </div>
        </AbsoluteFill>
      )}

      {t >= p2 && (
        <div style={{ position: "absolute", left: 78, top: 205, width: 650, height: 420 }}>
          <div style={{ backgroundColor: "rgba(9,23,17,0.92)", border: "3px solid #22C55E", borderRadius: 18, padding: "22px 38px", display: "inline-block" }}>
            <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 106, color: "#4ADE80", lineHeight: 0.9 }}>#2 INDEX</div>
            <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 18, color: "#E2E8F0", letterSpacing: 2 }}>MEME.COM 2026 ANNUAL INDEX</div>
          </div>
          <QuoteSlip heading="@BLEPHIN_ · AUG 16, 2026" body="IRL Cosplays · Fish-Tank Edits · Endless Aura" accent="#22C55E" left={0} top={200} width={600} rot={-1.5} delay={Math.round(p2 * fps) + 12} />
        </div>
      )}
    </AbsoluteFill>
  );
};

/* ---------- 09: #2 "HUSS HUSS HUSS" — BLOCKY 3D "IN THIS TOWN" REEL STYLE ---------- */
export const HussFull: React.FC<{ seg: FullSegment }> = ({ seg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p2 = (seg.parts[1]?.start_s ?? seg.start_s + 22) - seg.start_s;

  // Part 1: Authentic 9:16 "In This Town" blocky-3D storytime aesthetic matching the 3 user examples!
  if (t < p2) {
    // Alternate elevated night town -> sunny daytime town hall -> night royal-blue basketball court
    const shotIdx = t < 6.0 ? 0 : t < 11.5 ? 1 : 2;
    const videoSrc =
      shotIdx === 0
        ? "media/huss_town_night_parallax.mp4"
        : shotIdx === 1
          ? "media/huss_town_day_parallax.mp4"
          : "media/huss_court_parallax.mp4";
    const bgStill =
      shotIdx === 0
        ? "media/huss_town_night.jpg"
        : shotIdx === 1
          ? "media/huss_town_day.jpg"
          : "media/huss_court_night.jpg";

    // Rhythmic 1-2 word bold outlined caption pop matching the 3 share.google references!
    const hussBeat =
      t < 3.0 ? { text: "IN THIS", color: "#EF4444" }
      : t < 6.0 ? { text: "TOWN...", color: "#FFFFFF" }
      : t < 8.8 ? { text: "EVERYBODY", color: "#FFFFFF" }
      : t < 11.5 ? { text: "PARTIES", color: "#FFD93D" }
      : t < 14.5 ? { text: "EXCEPT ME", color: "#FFFFFF" }
      : Math.floor((t - 14.5) / 0.55) % 2 === 0
        ? { text: "HUSS!", color: "#FFD93D" }
        : { text: "HUSS HUSS", color: "#FFFFFF" };

    // Micro punch-bounce shake on each "HUSS!" rhythm hit
    const isHussHit = t >= 14.5;
    const beatFrac = ((t - 14.5) % 0.55) / 0.55;
    const shakeY = isHussHit ? Math.sin(beatFrac * Math.PI) * -12 : 0;
    const popScale = isHussHit ? 1.0 + (1 - beatFrac) * 0.14 : 1.0;

    return (
      <AbsoluteFill style={{ backgroundColor: "#070C18", overflow: "hidden" }}>
        {/* Blurred atmospheric night backdrop */}
        <Img
          src={staticFile(bgStill)}
          style={{ width: "100%", height: "100%", objectFit: "cover", filter: "blur(24px) brightness(0.32)" }}
        />
        <RankBadge rank="#2" title="HUSS HUSS HUSS" dateTag="NOV – DEC 2026" accent="#F43F5E" />

        {/* Centered 9:16 Blocky-3D "In This Town" Reels Frame */}
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: "46%",
            transform: `translate(-50%, -50%) translateY(${shakeY * 0.4}px)`,
            width: 470,
            height: 820,
            borderRadius: 34,
            padding: 10,
            backgroundColor: "#080D1A",
            border: "5px solid #FFD93D",
            boxShadow: "0 30px 90px rgba(0,0,0,0.8)",
          }}
        >
          <div style={{ width: "100%", height: "100%", borderRadius: 24, overflow: "hidden", position: "relative" }}>
            <Loop durationInFrames={Math.round(5 * fps)}>
              <OffthreadVideo
                src={staticFile(videoSrc)}
                muted
                style={{ width: "100%", height: "100%", objectFit: "cover" }}
              />
            </Loop>
            {/* TikTok-style top comment reply speech bubble */}
            <div
              style={{
                position: "absolute",
                top: 26,
                left: "50%",
                transform: "translateX(-50%)",
                backgroundColor: "#FFFFFF",
                color: "#0F172A",
                padding: "10px 20px",
                borderRadius: 14,
                fontFamily: "MontserratBlack, sans-serif",
                fontSize: 16,
                whiteSpace: "nowrap",
                boxShadow: "0 8px 22px rgba(0,0,0,0.45)",
              }}
            >
              {shotIdx === 1 ? "MORE HUSS TOWN PLEASE" : "WINTER ARC · @LARPNIVERSE"}
            </div>
            {/* Big bold 1-2 word outlined caption centered lower-middle (exact ref style!) */}
            <div
              style={{
                position: "absolute",
                left: 0,
                right: 0,
                bottom: 185,
                textAlign: "center",
                fontFamily: "MontserratBlack, sans-serif",
                fontSize: 64,
                color: hussBeat.color,
                WebkitTextStroke: "4px #000000",
                paintOrder: "stroke fill",
                textShadow: "0 6px 0 #000000",
                transform: `scale(${popScale})`,
                letterSpacing: 1,
              }}
            >
              {hussBeat.text}
            </div>
          </div>
        </div>

        {/* Left / Right context cards flanking the 9:16 phone */}
        <QuoteSlip
          heading="NOV 13, 2026 · 75s STORY"
          body="“In this town, everybody goes out partying except me.”"
          accent="#F43F5E"
          left={64}
          top={280}
          width={560}
          rot={-2}
          delay={12}
        />
        <div style={{ position: "absolute", right: 64, top: 300, width: 520, backgroundColor: "rgba(9,16,32,0.88)", border: "3px solid #38BDF8", borderRadius: 18, padding: "24px 30px" }}>
          <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 54, color: "#FFD93D", lineHeight: 0.95 }}>
            DEADPAN + PHONK
          </div>
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 20, color: "#E2E8F0", marginTop: 10, lineHeight: 1.35 }}>
            Blocky 3D town streets · Royal-blue night court · Aggressive rhythmic exhales
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // Part 2: Real Pexels basketball MP4 + racing 36M -> 106M+ stats + ROCKING Google Easter Egg!
  const lf = t - p2;
  const countVal = interpolate(lf, [0.4, 2.5, 5.0], [0, 36, 106], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.22, 1, 0.36, 1) });
  const bar1 = interpolate(lf, [0.4, 2.0], [0, 34], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const bar2 = interpolate(lf, [2.0, 5.0], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const rockDeg = lf >= 9.0 ? Math.sin((lf - 9.0) * 5.2) * 3.0 : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#06090F" }}>
      <Loop durationInFrames={Math.round(6.2 * fps)}>
        <OffthreadVideo src={staticFile("media/basketball_1080p_30.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </Loop>
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(6,10,20,0.88) 0%, rgba(6,10,20,0.68) 56%, rgba(6,10,20,0.35) 100%)" }} />
      <RankBadge rank="#2" title="HUSS HUSS HUSS" dateTag="106M+ PLAYS" accent="#39FF14" darkText />

      {/* Racing bar chart */}
      <div style={{ position: "absolute", left: 72, top: 185, width: 880, padding: "34px 40px", borderRadius: 22, backgroundColor: "rgba(9,14,26,0.88)", border: "2px solid rgba(57,255,20,0.4)" }}>
        <div style={{ fontFamily: "BebasNeueBold, sans-serif", fontSize: 132, color: "#39FF14", lineHeight: 0.9, fontVariantNumeric: "tabular-nums" }}>
          {Math.round(countVal)}M+ PLAYS
        </div>
        <div style={{ marginTop: 22 }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontFamily: "MontserratBlack, sans-serif", fontSize: 20, color: "#E2E8F0", marginBottom: 6 }}>
            <span>DAY 6</span><span style={{ color: "#FFD93D" }}>36M</span>
          </div>
          <div style={{ height: 26, borderRadius: 99, backgroundColor: "rgba(255,255,255,0.12)" }}>
            <div style={{ width: `${bar1}%`, height: "100%", borderRadius: 99, backgroundColor: "#FFD93D" }} />
          </div>
        </div>
        <div style={{ marginTop: 18 }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontFamily: "MontserratBlack, sans-serif", fontSize: 20, color: "#E2E8F0", marginBottom: 6 }}>
            <span>EARLY DEC 2026</span><span style={{ color: "#39FF14" }}>106M+</span>
          </div>
          <div style={{ height: 26, borderRadius: 99, backgroundColor: "rgba(255,255,255,0.12)" }}>
            <div style={{ width: `${bar2}%`, height: "100%", borderRadius: 99, background: "linear-gradient(90deg, #22C55E, #39FF14)" }} />
          </div>
        </div>
        <div style={{ display: "flex", gap: 14, marginTop: 26, flexWrap: "wrap" }}>
          <span style={{ backgroundColor: "#FFD93D", color: "#06090F", fontFamily: "MontserratBlack, sans-serif", fontSize: 18, padding: "8px 16px", borderRadius: 8 }}>125K+ REMIXES</span>
          <span style={{ backgroundColor: "#EF4444", color: "#FFFFFF", fontFamily: "MontserratBlack, sans-serif", fontSize: 18, padding: "8px 16px", borderRadius: 8 }}>NBA · NFL · MAN CITY</span>
        </div>
      </div>

      {/* Rocking Google Easter Egg card! */}
      {lf >= 8.5 && (
        <div style={{ position: "absolute", right: 74, top: 270, width: 720, backgroundColor: "#FFFFFF", color: "#0F172A", borderRadius: 20, padding: "28px 34px", boxShadow: "0 26px 70px rgba(0,0,0,0.7)", transform: `rotate(${rockDeg}deg)` }}>
          <div style={{ fontFamily: "MontserratBlack, sans-serif", fontSize: 14, color: "#2563EB", letterSpacing: 2, marginBottom: 10 }}>GOOGLE SEARCH EASTER EGG</div>
          <div style={{ border: "2.5px solid #CBD5E1", borderRadius: 99, padding: "14px 26px", fontFamily: "MontserratBlack, sans-serif", fontSize: 32 }}>
            huss huss huss
          </div>
          <div style={{ marginTop: 14, fontFamily: "sans-serif", fontWeight: 700, fontSize: 18, color: "#475569" }}>
            Rocks your entire browser page side to side!
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
