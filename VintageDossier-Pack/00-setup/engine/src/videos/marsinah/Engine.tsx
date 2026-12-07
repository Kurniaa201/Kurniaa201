// Data-driven Dossier world renderer: a chapter = one continuous desk world, elements at fixed world positions,
// camera glides between them. All times in a chapter are chapter-relative seconds (Sequence resets the frame).
import React from "react";
import { Easing, Img, interpolate, spring, staticFile } from "remotion";
import { T } from "../../styles/dossier/tokens";
import {
  clamp, CountryFocus, Gate, K, MapBase, MapData, mapXY, MapText, PenPath, printBox, PulseMarker, RouteLine,
  StringLine, TypeLabel, useProg, useSec, WorldCam, WorldDesk, WPrint, wobblyEllipse,
} from "../../styles/dossier/kit";

export type Lab = { text: string; t: number; cps: number; size?: number; x: number; y: number; red?: boolean; bare?: boolean; color?: string };
export type Circle = { cx: number; cy: number; rx: number; ry: number; t: number; dur: number; seed?: number };
export type Mark = { kind: "under" | "strike"; x: number; y: number; w: number; t: number; dur: number };
export type El =
  | { k: "date"; x: number; y: number; t: number; day?: string; dayT?: number; from: number; to: number; t2: number; size?: number }
  | { k: "print"; src: string; aspect: number; w: number; keys: K[]; t0: number; from?: [number, number, number]; labels?: Lab[]; circles?: Circle[]; marks?: Mark[] }
  | { k: "card"; x: number; y: number; w: number; h: number; rot?: number; t0: number; from?: [number, number, number]; lines: Lab[]; marks?: Mark[]; circles?: Circle[]; dark?: boolean; pin?: boolean; s?: number; keys?: K[] }
  | { k: "num"; x: number; y: number; pts: [number, number][]; prefix?: string; suffix?: string; size?: number; red?: boolean }
  | { k: "tally"; x: number; y: number; n: number; hi: number; t: number; dur: number; cols: number; cell?: number }
  | { k: "stamp"; text: string; t: number; x: number; y: number; rot?: number; size?: number }
  | { k: "label"; lab: Lab }
  | { k: "string"; a: [number, number]; b: [number, number]; t: number; dur: number; sag?: number }
  | { k: "pen"; circle?: Circle; mark?: Mark }
  | { k: "pin"; x: number; y: number; t: number }
  | { k: "map"; map: string; x: number; y: number; s: number; focus?: { name: string; t: number; rgb: string }[];
      markers?: { lon: number; lat: number; t: number }[]; routes?: { pts: [number, number][]; t: number; dur: number; curve?: number }[];
      texts?: { lon: number; lat: number; text: string; size?: number; t?: number }[]; labels?: (Lab & { lon: number; lat: number })[] };
export type Chapter = { id: string; start: number; dur: number; desk: [number, number]; cam: K[]; shakes: number[]; els: El[] };

const fmt = (v: number) => Math.round(v).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");

const Label: React.FC<{ l: Lab }> = ({ l }) => <TypeLabel text={l.text} t={l.t} cps={l.cps} size={l.size ?? 26} bar={!l.bare}
  style={{ left: l.x, top: l.y, ...(l.red ? { background: T.color.red, color: "#f6eee0" } : {}), ...(l.bare ? { color: l.color ?? T.color.ink } : {}) }} />;

const MarkLine: React.FC<{ m: Mark }> = ({ m }) => {
  const y = m.kind === "strike" ? m.y : m.y + 6;
  const d = m.kind === "strike" ? `M${m.x - 8},${y + 3} Q${m.x + m.w / 2},${y - 5} ${m.x + m.w + 8},${y - 2}` : `M${m.x},${y} Q${m.x + m.w * 0.55},${y + 7} ${m.x + m.w},${y + 1}`;
  return <PenPath d={d} t={m.t} dur={m.dur} width={m.kind === "strike" ? 7 : 5} />;
};
const Ink: React.FC<{ circles?: Circle[]; marks?: Mark[] }> = ({ circles = [], marks = [] }) => circles.length + marks.length === 0 ? null :
  <svg width={10} height={10} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
    {circles.map((c, i) => <PenPath key={`c${i}`} d={wobblyEllipse(c.cx, c.cy, c.rx, c.ry, c.seed ?? i + 1)} t={c.t} dur={c.dur} width={5} />)}
    {marks.map((m, i) => <MarkLine key={`m${i}`} m={m} />)}
  </svg>;

const DateCard: React.FC<{ e: Extract<El, { k: "date" }> }> = ({ e }) => {
  const { s } = useSec(); const size = e.size ?? 190; if (s < (e.dayT ?? e.t) - 0.05) return null;
  const rule = useProg(e.t, 0.45); const dot = interpolate(s, [e.t2, e.t2 + 0.12], [0, 1], clamp); const yOp = interpolate(s, [e.t - 0.05, e.t + 0.12], [0, 1], clamp);
  const land = interpolate(s, [e.t2, e.t2 + 0.25], [1.08, 1], clamp); const v = Math.round(interpolate(s, [e.t, e.t2], [e.from, e.to], { ...clamp, easing: Easing.out(Easing.quad) }));
  const half = size * 1.45;
  return <div style={{ position: "absolute", left: e.x - 1000, top: e.y - size * 0.7, width: 2000, height: size * 1.6 }}>
    {e.day ? <TypeLabel text={e.day} t={e.dayT ?? e.t} cps={16} size={size * 0.18} bar={false} style={{ color: T.color.title, left: 1000 - e.day.length * 0.68 * size * 0.18 / 2, top: -size * 0.12 }} /> : null}
    <div style={{ position: "absolute", left: 0, width: 2000, top: size * 0.18, textAlign: "center", fontFamily: T.font.serif, fontWeight: 700, fontSize: size, lineHeight: 1.1, color: T.color.title, opacity: yOp, textShadow: "0 6px 30px rgba(0,0,0,0.6)" }}>
      <span style={{ display: "inline-block", transform: `scale(${s >= e.t2 ? land : 1})` }}>{v}</span><span style={{ color: T.color.red, opacity: dot }}>.</span>
    </div>
    <div style={{ position: "absolute", top: size * 1.42, left: 1000 - half - 260 * rule, width: 260 * rule, height: 2, background: "rgba(239,230,210,0.55)" }} />
    <div style={{ position: "absolute", top: size * 1.42, left: 1000 + half, width: 260 * rule, height: 2, background: "rgba(239,230,210,0.55)" }} />
  </div>;
};

const PaperCard: React.FC<{ e: Extract<El, { k: "card" }> }> = ({ e }) => {
  const { f, fr, s } = useSec(); if (f < fr(e.t0)) return null;
  const from = e.from ?? [0, -70, 6];
  const p = Math.min(1, interpolate(f - fr(e.t0), [0, 14], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) }));
  const sp = p; const lift = 1 - sp;
  const kx = e.keys ? interpolate(s, e.keys.map((k) => k.t), e.keys.map((k) => k.x), clamp) : e.x;
  const ky = e.keys ? interpolate(s, e.keys.map((k) => k.t), e.keys.map((k) => k.y), clamp) : e.y;
  const ks = e.keys ? interpolate(s, e.keys.map((k) => k.t), e.keys.map((k) => k.s ?? 1), clamp) : (e.s ?? 1);
  const kr = e.keys ? interpolate(s, e.keys.map((k) => k.t), e.keys.map((k) => k.r ?? 0), clamp) : (e.rot ?? 0);
  const x = kx + lift * from[0], y = ky + lift * from[1], r = kr + lift * from[2], sc = ks * (1 + 0.22 * lift);
  return <div style={{ position: "absolute", left: x - e.w / 2, top: y - e.h / 2, width: e.w, height: e.h, transform: `rotate(${r}deg) scale(${sc})`, opacity: Math.min(1, sp * 2.5),
    background: e.dark ? T.color.tape : T.color.paper, boxShadow: `0 ${16 + 40 * lift}px ${36 + 50 * lift}px rgba(0,0,0,0.55), 0 3px 8px rgba(0,0,0,0.5)` }}>
    {!e.dark ? <Img src={staticFile("paper.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.6, mixBlendMode: "multiply" }} /> : null}
    {!e.dark ? <div style={{ position: "absolute", inset: 0, boxShadow: "inset 0 0 50px rgba(90,60,30,0.35)" }} /> : null}
    {e.pin ? <div style={{ position: "absolute", left: e.w / 2 - 9, top: 4, width: 18, height: 18, borderRadius: "50%", background: `radial-gradient(circle at 35% 35%, #e0605a, ${T.color.red} 55%, #5a0f12)`, boxShadow: "2px 4px 5px rgba(0,0,0,0.55)" }} /> : null}
    {e.lines.map((l, i) => <Label key={i} l={{ ...l, bare: l.bare ?? !e.dark, color: e.dark ? T.color.tapeText : l.color }} />)}
    <Ink circles={e.circles} marks={e.marks} />
  </div>;
};

const NumCard: React.FC<{ e: Extract<El, { k: "num" }> }> = ({ e }) => {
  const { s } = useSec(); const t = e.pts[0][0]; const t2 = e.pts[e.pts.length - 1][0]; if (s < t - 0.05) return null; const size = e.size ?? 170;
  const v = e.pts.length === 1 ? e.pts[0][1] : interpolate(s, e.pts.map((p) => p[0]), e.pts.map((p) => p[1]), { ...clamp, easing: Easing.out(Easing.quad) });
  const land = interpolate(s, [t2, t2 + 0.25], [1.07, 1], clamp); const op = interpolate(s, [t - 0.05, t + 0.15], [0, 1], clamp);
  return <div style={{ position: "absolute", left: e.x - 1200, top: e.y - size * 0.6, width: 2400, textAlign: "center", fontFamily: T.font.serif, fontWeight: 700, fontSize: size, color: e.red ? "#d8524f" : T.color.title, opacity: op, textShadow: "0 6px 30px rgba(0,0,0,0.6)" }}>
    <span style={{ display: "inline-block", transform: `scale(${s >= t2 ? land : 1})` }}>{e.prefix ?? ""}{fmt(v)}{e.suffix ?? ""}</span>
  </div>;
};

const Tally: React.FC<{ e: Extract<El, { k: "tally" }> }> = ({ e }) => {
  const { s } = useSec(); if (s < e.t) return null; const cell = e.cell ?? 34; const rows = Math.ceil(e.n / e.cols);
  const shown = Math.floor(interpolate(s, [e.t, e.t + e.dur], [0, e.n], clamp));
  return <svg width={e.cols * cell} height={rows * cell * 1.5} style={{ position: "absolute", left: e.x - e.cols * cell / 2, top: e.y - rows * cell * 0.75, overflow: "visible" }}>
    {Array.from({ length: shown }, (_, i) => { const cx = (i % e.cols) * cell + cell / 2, cy = Math.floor(i / e.cols) * cell * 1.5 + cell * 0.2; const hi = i < e.hi;
      return <line key={i} x1={cx - 3 + (i % 3)} y1={cy} x2={cx + 2 - (i % 2)} y2={cy + cell * 1.05} stroke={hi ? T.color.red : "rgba(239,230,210,0.75)"} strokeWidth={5} strokeLinecap="round" />; })}
  </svg>;
};

const PinDot: React.FC<{ x: number; y: number; t: number }> = ({ x, y, t }) => {
  const { f, fr } = useSec(); const p = interpolate(f - fr(t), [0, 6], [0, 1], clamp); if (p <= 0) return null;
  return <div style={{ position: "absolute", left: x - 12, top: y - 12, width: 24, height: 24, borderRadius: "50%", transform: `scale(${2 - p})`, opacity: p, background: `radial-gradient(circle at 35% 35%, #e0605a, ${T.color.red} 55%, #5a0f12)`, boxShadow: "3px 6px 6px rgba(0,0,0,0.6)" }} />;
};

/** rubber stamp readable on the dark desk as well as on paper (normal blend, inked texture) */
const DeskStamp: React.FC<{ e: Extract<El, { k: "stamp" }> }> = ({ e }) => {
  const { f, fr, fps } = useSec(); if (f < fr(e.t)) return null;
  const p = spring({ frame: f - fr(e.t), fps, config: { damping: 14, stiffness: 420, mass: 0.5 } });
  const sc = interpolate(p, [0, 1], [2.2, 1]); const op = interpolate(p, [0, 0.4], [0, 0.9], clamp); const size = e.size ?? 64;
  return <div style={{ position: "absolute", left: e.x, top: e.y, transform: `translate(-50%,-50%) rotate(${e.rot ?? -8}deg) scale(${sc})`, opacity: op, border: `7px solid #c4302f`, outline: `2px solid #c4302f`, outlineOffset: 6,
    color: "#c4302f", fontFamily: T.font.mono, fontWeight: 700, fontSize: size, letterSpacing: "0.12em", padding: "6px 24px", whiteSpace: "nowrap",
    maskImage: "radial-gradient(circle at 30% 40%, #000 50%, rgba(0,0,0,0.7) 68%, #000 85%)", textShadow: "0 0 1px rgba(90,10,10,0.6)" }}>{e.text}</div>;
};

const MAPS: Record<string, MapData> = {};
export const registerMap = (id: string, m: MapData) => { MAPS[id] = m; };
const routeD = (m: MapData, pts: [number, number][], curve = 0.18) => {
  const P = pts.map(([lo, la]) => mapXY(m, lo, la)); let d = `M${P[0][0]},${P[0][1]}`;
  for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i]; const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2; const nx = -(b[1] - a[1]) * curve, ny = (b[0] - a[0]) * curve; d += ` Q${mx + nx},${my + ny} ${b[0]},${b[1]}`; }
  return d;
};
const MapSheet: React.FC<{ e: Extract<El, { k: "map" }> }> = ({ e }) => {
  const m = MAPS[e.map]; const focusNames = new Set((e.focus ?? []).map((f) => f.name));
  return <MapBase map={m} x={e.x} y={e.y} s={e.s} land={(n) => focusNames.has(n) ? "rgba(226,210,168,0.6)" : "rgba(214,196,150,0.45)"}
    svg={<>
      {(e.focus ?? []).map((f, i) => <CountryFocus key={i} d={m.shapes[f.name]} t={f.t} rgb={f.rgb} id={`f${i}${e.map}`} />)}
      {(e.texts ?? []).map((tx, i) => { const [x, y] = mapXY(m, tx.lon, tx.lat); return <MapText key={i} x={x} y={y} text={tx.text} size={tx.size ?? 40} />; })}
      {(e.routes ?? []).map((r, i) => <RouteLine key={i} d={routeD(m, r.pts, r.curve)} t={r.t} dur={r.dur} width={9} />)}
      {(e.markers ?? []).map((mk, i) => { const [x, y] = mapXY(m, mk.lon, mk.lat); return <PulseMarker key={i} x={x} y={y} t={mk.t} r={15} />; })}
    </>}>
    {(e.labels ?? []).map((l, i) => { const [x, y] = mapXY(m, l.lon, l.lat); return <Label key={i} l={{ ...l, x: x + l.x, y: y + l.y }} />; })}
  </MapBase>;
};

const Element: React.FC<{ e: El }> = ({ e }) => {
  switch (e.k) {
    case "date": return <DateCard e={e} />;
    case "print": return <WPrint src={e.src} aspect={e.aspect} w={e.w} keys={e.keys} t0={e.t0} from={e.from}>
      {(e.labels ?? []).map((l, i) => <Label key={i} l={l} />)}
      <Ink circles={(e.circles ?? []).map((c) => ({ ...c, cx: c.cx + printBox(e.w, e.aspect).b, cy: c.cy + printBox(e.w, e.aspect).b }))} marks={e.marks} />
    </WPrint>;
    case "card": return <PaperCard e={e} />;
    case "num": return <NumCard e={e} />;
    case "tally": return <Tally e={e} />;
    case "stamp": return <DeskStamp e={e} />;
    case "label": return <Label l={e.lab} />;
    case "pin": return <PinDot x={e.x} y={e.y} t={e.t} />;
    case "string": return <svg width={10} height={10} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}><StringLine a={e.a} b={e.b} t={e.t} dur={e.dur} sag={e.sag} /></svg>;
    case "pen": return <Ink circles={e.circle ? [e.circle] : []} marks={e.mark ? [e.mark] : []} />;
    case "map": return <MapSheet e={e} />;
  }
};

export const ChapterWorld: React.FC<{ c: Chapter }> = ({ c }) => {
  // cull: elements that have not started yet render nothing anyway; keep order = z-order
  return <Gate shakes={c.shakes}>
    <WorldCam keys={c.cam}>
      <WorldDesk w={c.desk[0]} h={c.desk[1]} />
      {c.els.map((e, i) => <Element key={i} e={e} />)}
    </WorldCam>
  </Gate>;
};
