import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from "remotion";
import manifestRaw from "../../public/full_v4_manifest.json";
import { FontLoader } from "../components/Fonts";
import { FullKineticCaptions } from "./FullKineticCaptions";
import type { FullManifest } from "./fullTypes";
import { ColdOpenFull, HeIs20Full, MaxxingFull, McNibbleFull, PenguinFull } from "./Segs00to04";
import { BeggarsFull, GucciMortyFull, HussFull, JustBornFull, VikingRowFull } from "./Segs05to09";
import { HonorableMentionsFull, OutroFull, PunchFull } from "./Segs10to12";

const manifest = manifestRaw as FullManifest;

export const FullTop10V4: React.FC = () => {
  const { fps } = useVideoConfig();
  const f = (s: number) => Math.round(s * fps);

  return (
    <FontLoader>
      <AbsoluteFill style={{ backgroundColor: "#090D16" }}>
        <Audio src={staticFile("full_v4_audio.m4a")} />

        {manifest.segments.map((seg, idx) => {
          const from = f(seg.start_s);
          const end = idx === manifest.segments.length - 1 ? manifest.total_frames : f(seg.end_s);
          const dur = Math.max(1, end - from);
          const segWords = manifest.words.filter((w) => w.segment_id === seg.id);

          let view: React.ReactNode = null;
          switch (seg.id) {
            case "00_cold_open": view = <ColdOpenFull seg={seg} segWords={segWords} />; break;
            case "01_num10_penguin": view = <PenguinFull seg={seg} />; break;
            case "02_num09_mcnibble": view = <McNibbleFull seg={seg} />; break;
            case "03_num08_maxxing_mogging": view = <MaxxingFull seg={seg} />; break;
            case "04_num07_he_is_20": view = <HeIs20Full seg={seg} />; break;
            case "05_num06_viking_row": view = <VikingRowFull seg={seg} />; break;
            case "06_num05_beggars": view = <BeggarsFull seg={seg} />; break;
            case "07_num04_just_born": view = <JustBornFull seg={seg} segWords={segWords} />; break;
            case "08_num03_gucci_morty": view = <GucciMortyFull seg={seg} />; break;
            case "09_num02_huss": view = <HussFull seg={seg} />; break;
            case "10_honorable_mentions": view = <HonorableMentionsFull seg={seg} />; break;
            case "11_num01_punch": view = <PunchFull seg={seg} />; break;
            case "12_outro": view = <OutroFull seg={seg} />; break;
          }

          return (
            <Sequence key={seg.id} from={from} durationInFrames={dur} name={seg.chapter}>
              {view}
            </Sequence>
          );
        })}

        <FullKineticCaptions words={manifest.words} />
      </AbsoluteFill>
    </FontLoader>
  );
};
