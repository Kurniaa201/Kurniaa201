import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, Easing } from "remotion";
import timeline from "./timeline.json";
import { loadFonts } from "./fonts";
loadFonts();

type Scene = { start: number; end: number; img: string; fit?: "cover" | "contain";
  s0: number; s1: number; x0: number; x1: number; y0: number; y1: number };
type Word = { w: string; s: number; e: number };
type Line = { start: number; end: number; words: Word[] };
type Chapter = { start: number; end: number; num: string; title: string };
const T = timeline as unknown as { fps: number; durationInFrames: number; voice: string; music: string;
  musicVolume: number; xfade: number; scenes: Scene[]; lines: Line[]; chapters: Chapter[] };

const GOLD = "#E9C46A";

const SceneView: React.FC<{ sc: Scene; t: number }> = ({ sc, t }) => {
  const p = Math.min(1, Math.max(0, (t - sc.start) / Math.max(0.1, sc.end - sc.start + T.xfade)));
  const e = Easing.inOut(Easing.sin)(p);
  const s = sc.s0 + (sc.s1 - sc.s0) * e;
  const x = sc.x0 + (sc.x1 - sc.x0) * e;
  const y = sc.y0 + (sc.y1 - sc.y0) * e;
  const op = interpolate(t, [sc.start - T.xfade, sc.start, sc.end, sc.end + T.xfade], [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const src = staticFile(sc.img);
  const tf = `scale(${s}) translate(${x}%, ${y}%)`;
  return (
    <AbsoluteFill style={{ opacity: op }}>
      {sc.fit === "contain" ? (
        <>
          <Img src={src} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover",
            filter: "blur(40px) brightness(0.8) saturate(1.15)", transform: "scale(1.15)" }} />
          <AbsoluteFill style={{ transform: tf }}>
            <Img src={src} style={{ width: "100%", height: "100%", objectFit: "contain",
              filter: "drop-shadow(0 10px 40px rgba(0,0,0,0.6))" }} />
          </AbsoluteFill>
        </>
      ) : (
        <Img src={src} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", transform: tf }} />
      )}
    </AbsoluteFill>
  );
};

const Subtitle: React.FC<{ t: number }> = ({ t }) => {
  const line = T.lines.find((l) => t >= l.start && t < l.end);
  if (!line) return null;
  const op = interpolate(t, [line.start, line.start + 0.12, line.end - 0.12, line.end], [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 84 }}>
      <div style={{ opacity: op, fontFamily: "Cormorant", fontWeight: 700, fontSize: 60, lineHeight: 1.1,
        whiteSpace: "nowrap", color: "#fff", padding: "6px 26px", borderRadius: 10,
        background: "rgba(0,0,0,0.28)",
        textShadow: "0 0 3px #000, 0 2px 6px rgba(0,0,0,0.95), 0 0 18px rgba(0,0,0,0.7)" }}>
        {line.words.map((w, i) => {
          const active = t >= w.s && t < (line.words[i + 1]?.s ?? line.end);
          return (
            <span key={i} style={{ color: active ? GOLD : "#fff" }}>{w.w}{i < line.words.length - 1 ? " " : ""}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const ChapterCard: React.FC<{ t: number }> = ({ t }) => {
  const c = T.chapters.find((c) => t >= c.start && t < c.end);
  if (!c) return null;
  const k = interpolate(t, [c.start, c.start + 0.8, c.end - 0.8, c.end], [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lw = interpolate(t, [c.start + 0.2, c.start + 1.4], [0, 360], { extrapolateLeft: "clamp", extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill style={{ opacity: k, justifyContent: "center", alignItems: "center",
      background: "radial-gradient(ellipse at center, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.35) 55%, rgba(0,0,0,0) 85%)" }}>
      <div style={{ textAlign: "center", marginTop: -90 }}>
        <div style={{ fontFamily: "Cinzel", fontWeight: 700, fontSize: c.num.length > 4 ? 54 : 110, color: GOLD,
          letterSpacing: 8, textShadow: "0 4px 20px rgba(0,0,0,0.8)" }}>{c.num}</div>
        <div style={{ width: lw, height: 3, background: GOLD, margin: "18px auto 26px", boxShadow: "0 0 10px rgba(0,0,0,0.6)" }} />
        <div style={{ fontFamily: "Cormorant", fontWeight: 700, fontSize: 72, color: "#fff", maxWidth: 1500,
          textShadow: "0 3px 16px rgba(0,0,0,0.9)" }}>{c.title}</div>
      </div>
    </AbsoluteFill>
  );
};

export const StoicVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / T.fps;
  const vis = T.scenes.filter((s) => t >= s.start - T.xfade && t <= s.end + T.xfade);
  return (
    <AbsoluteFill style={{ background: "#111" }}>
      {vis.map((sc) => <SceneView key={sc.start} sc={sc} t={t} />)}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(0,0,0,0.35) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(to top, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0) 28%)" }} />
      <ChapterCard t={t} />
      <Subtitle t={t} />
      <Audio src={staticFile(T.voice)} />
      {T.music ? <Audio src={staticFile(T.music)} volume={T.musicVolume} /> : null}
    </AbsoluteFill>
  );
};
