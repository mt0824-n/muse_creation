import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from "remotion";
import manifestRaw from "../public/showcase_manifest.json";
import { FontLoader } from "./components/Fonts";
import { KineticCaptions } from "./components/KineticCaptions";
import { GoogleAiScene } from "./scenes/GoogleAiScene";
import { HookScene } from "./scenes/HookScene";
import { HussStatScene } from "./scenes/HussStatScene";
import { McNibbleScene } from "./scenes/McNibbleScene";
import { PunchTributeScene } from "./scenes/PunchTributeScene";
import type { ShowcaseManifest } from "./types";

const manifest = manifestRaw as ShowcaseManifest;

export const V4Showcase: React.FC = () => {
  const { fps } = useVideoConfig();

  const f = (s: number) => Math.round(s * fps);
  const { scenes } = manifest;

  const hookFrom = 0;
  const hookDur = f(scenes.hook.end_s) - hookFrom;

  const mcFrom = f(scenes.mcnibble.start_s);
  const mcDur = f(scenes.mcnibble.end_s) - mcFrom;

  const gFrom = f(scenes.google.start_s);
  const gDur = f(scenes.google.end_s) - gFrom;

  const hFrom = f(scenes.huss.start_s);
  const hDur = f(scenes.huss.end_s) - hFrom;

  const pFrom = f(scenes.punch.start_s);
  const pDur = manifest.total_frames - pFrom;

  const aiWords = manifest.words.filter((w) => w.line_id === "04_google_ai");

  return (
    <FontLoader>
      <AbsoluteFill style={{ backgroundColor: "#090D18" }}>
        <Audio src={staticFile("showcase_audio.m4a")} />

        <Sequence from={hookFrom} durationInFrames={hookDur} name="Hook Flash Montage">
          <HookScene durationInFrames={hookDur} />
        </Sequence>

        <Sequence from={mcFrom} durationInFrames={mcDur} name="#9 McNibble Static Hold">
          <McNibbleScene
            sceneStartS={scenes.mcnibble.start_s}
            productSlamS={manifest.product_slam_s}
          />
        </Sequence>

        <Sequence from={gFrom} durationInFrames={gDur} name="#4 Google AI Typing UI">
          <GoogleAiScene
            sceneStartS={scenes.google.start_s}
            typeStartS={manifest.google_type_start_s}
            typeStepS={manifest.google_type_step_s}
            searchClickS={manifest.google_search_click_s}
            aiCardS={manifest.google_ai_card_s}
            aiWords={aiWords}
          />
        </Sequence>

        <Sequence from={hFrom} durationInFrames={hDur} name="#2 Huss Stat Race">
          <HussStatScene />
        </Sequence>

        <Sequence from={pFrom} durationInFrames={pDur} name="#1 Punch 2.5D Parallax">
          <PunchTributeScene durationInFrames={pDur} />
        </Sequence>

        <KineticCaptions words={manifest.words} />
      </AbsoluteFill>
    </FontLoader>
  );
};
