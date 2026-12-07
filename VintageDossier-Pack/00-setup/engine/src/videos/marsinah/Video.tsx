// Marsinah (1993) - Vintage Dossier documentary. Chapters are continuous desk worlds; data from scenes.json (plan.py).
import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, staticFile } from "remotion";
import { T } from "../../styles/dossier/tokens";
import { BurnFlash, clamp, FilmLayer, MapData, useSec } from "../../styles/dossier/kit";
import { Chapter, ChapterWorld, registerMap } from "./Engine";
import S from "./scenes.json";
import MJ from "../../../public/marsinah/map_jatim.json";
import MS from "../../../public/marsinah/map_sda.json";

registerMap("jatim", MJ as unknown as MapData);
registerMap("sda", MS as unknown as MapData);
const CH = S.chapters as unknown as Chapter[];
export const MARSINAH_DURATION = S.duration;

export const Marsinah: React.FC = () => {
  const { s } = useSec();
  const end = interpolate(s, [S.duration - 0.9, S.duration], [0, 1], clamp);
  const start = interpolate(s, [0, 0.5], [1, 0], clamp);
  return <AbsoluteFill style={{ background: T.color.desk }}>
    {CH.map((c) => { const a = Math.round(c.start * 30); const b = Math.round((c.start + c.dur) * 30);
      return <Sequence key={c.id} from={a} durationInFrames={b - a}><ChapterWorld c={c} /></Sequence>; })}
    {CH.slice(1).map((c) => <BurnFlash key={c.id} t={c.start} dur={0.5} />)}
    <FilmLayer vignette={0.88} />
    <AbsoluteFill style={{ background: "#000", opacity: Math.max(end, start) }} />
    <Audio src={staticFile("marsinah/mix.wav")} />
  </AbsoluteFill>;
};
