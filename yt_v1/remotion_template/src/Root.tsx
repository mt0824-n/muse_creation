import { Composition } from "remotion";
import fullManifestRaw from "../public/full_v4_manifest.json";
import reelManifestRaw from "../public/reel_45s_manifest.json";
import manifestRaw from "../public/showcase_manifest.json";
import { FullTop10V4 } from "./full/FullV4Composition";
import type { FullManifest } from "./full/fullTypes";
import { TeaserReel45 } from "./reel/Reel45Composition";
import { V4Showcase } from "./ShowcaseComposition";
import type { ShowcaseManifest } from "./types";

const manifest = manifestRaw as ShowcaseManifest;
const fullManifest = fullManifestRaw as FullManifest;
const reelManifest = reelManifestRaw as { fps: number; width: number; height: number; total_frames: number };

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="FullTop10V4"
        component={FullTop10V4}
        durationInFrames={fullManifest.total_frames}
        fps={fullManifest.fps}
        width={fullManifest.width}
        height={fullManifest.height}
      />
      <Composition
        id="TeaserReel45"
        component={TeaserReel45}
        durationInFrames={reelManifest.total_frames}
        fps={reelManifest.fps}
        width={reelManifest.width}
        height={reelManifest.height}
      />
      <Composition
        id="V4Showcase"
        component={V4Showcase}
        durationInFrames={manifest.total_frames}
        fps={manifest.fps}
        width={manifest.width}
        height={manifest.height}
      />
    </>
  );
};
