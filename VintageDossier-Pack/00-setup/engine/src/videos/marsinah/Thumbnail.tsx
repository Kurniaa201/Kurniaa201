// YouTube thumbnail (1280x720 still) for marsinah-1993, in the Dossier look: desk, pinned print, tape, red stamp.
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { T } from "../../styles/dossier/tokens";

const RED = "#c4302f";
const Tape: React.FC<{ text: string; x: number; y: number; size: number; red?: boolean; rot?: number }> = ({ text, x, y, size, red, rot = 0 }) =>
  <div style={{ position: "absolute", left: x, top: y, transform: `rotate(${rot}deg)`, fontFamily: T.font.mono, fontWeight: 700, fontSize: size, letterSpacing: "0.08em",
    color: red ? "#f6eee0" : T.color.tapeText, background: red ? T.color.red : T.color.tape, padding: `${size * 0.2}px ${size * 0.5}px`, whiteSpace: "nowrap", lineHeight: 1.15,
    boxShadow: "0 3px 8px rgba(0,0,0,0.6)" }}>{text}</div>;

const PrintStill: React.FC<{ src: string; aspect: number; x: number; y: number; w: number; rot: number }> = ({ src, aspect, x, y, w, rot }) => {
  const b = w * T.shape.printBorder, h = w / aspect;
  return <div style={{ position: "absolute", left: x, top: y, width: w + 2 * b, height: h + 2.3 * b, transform: `rotate(${rot}deg)`, background: T.color.paperEdge, padding: b, paddingBottom: b * 1.3,
    boxSizing: "border-box", boxShadow: "0 26px 50px rgba(0,0,0,0.7), 0 4px 10px rgba(0,0,0,0.6)" }}>
    <Img src={staticFile("paper.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.55, mixBlendMode: "multiply" }} />
    <Img src={staticFile(src)} style={{ position: "relative", width: w, height: h, objectFit: "cover", display: "block", filter: "contrast(1.12) brightness(1.04)" }} />
    <div style={{ position: "absolute", inset: b, boxShadow: "inset 0 0 50px rgba(60,40,20,0.45)" }} />
    <div style={{ position: "absolute", left: (w + 2 * b) / 2 - 11, top: b * 0.5 - 11, width: 22, height: 22, borderRadius: "50%", background: `radial-gradient(circle at 35% 35%, #e0605a, ${T.color.red} 55%, #5a0f12)`, boxShadow: "2px 4px 5px rgba(0,0,0,0.55)" }} />
  </div>;
};

const Stamp: React.FC<{ text: string; x: number; y: number; size: number; rot: number }> = ({ text, x, y, size, rot }) =>
  <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg)`, border: `${size * 0.13}px solid ${RED}`, outline: `3px solid ${RED}`, outlineOffset: size * 0.12,
    color: RED, fontFamily: T.font.mono, fontWeight: 700, fontSize: size, letterSpacing: "0.1em", padding: `${size * 0.08}px ${size * 0.4}px`, whiteSpace: "nowrap", background: "rgba(20,14,10,0.35)",
    maskImage: "radial-gradient(circle at 30% 40%, #000 55%, rgba(0,0,0,0.8) 70%, #000 88%)", textShadow: "0 0 1px rgba(90,10,10,0.6)" }}>{text}</div>;

const Frame: React.FC<{ children: React.ReactNode; spot: [number, number] }> = ({ children, spot }) => <AbsoluteFill style={{ background: T.color.desk, overflow: "hidden" }}>
  <Img src={staticFile("desk.jpg")} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: "brightness(0.85)" }} />
  <AbsoluteFill style={{ background: `radial-gradient(ellipse 45% 60% at ${spot[0]}% ${spot[1]}%, rgba(255,214,150,0.16), rgba(0,0,0,0) 70%)` }} />
  {children}
  <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 75% at 50% 50%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.8) 100%)" }} />
  <Img src={staticFile("grain0.png")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", mixBlendMode: "overlay", opacity: 0.2 }} />
</AbsoluteFill>;

const big: React.CSSProperties = { fontFamily: T.font.serif, fontWeight: 700, color: T.color.title, lineHeight: 1.02, textShadow: "0 6px 18px rgba(0,0,0,0.85)", whiteSpace: "nowrap" };

/** A: "SIAPA PEMBUNUH MARSINAH?" - portrait left, question right */
export const ThumbA: React.FC = () => <Frame spot={[24, 45]}>
  <PrintStill src="marsinah/01_marsinah.jpg" aspect={0.7753} x={58} y={92} w={440} rot={-4} />
  <Tape text="MARSINAH, 1969-1993" x={40} y={44} size={26} rot={-4} />
  <Stamp text="BELUM TERPECAHKAN" x={300} y={600} size={36} rot={-9} />
  <div style={{ position: "absolute", left: 584, top: 132 }}>
    <div style={{ ...big, fontSize: 92 }}>SIAPA</div>
    <div style={{ ...big, fontSize: 92 }}>PEMBUNUH</div>
    <div style={{ ...big, fontSize: 92 }}>MARSINAH<span style={{ color: RED }}>?</span></div>
  </div>
  <Tape text="30+ TAHUN TANPA PELAKU" x={584} y={480} size={38} red />
</Frame>;

/** B: "DIBUNUH 1993 / PAHLAWAN 2025 / PELAKU: ?" - contrast hook, portrait right */
export const ThumbB: React.FC = () => <Frame spot={[74, 45]}>
  <PrintStill src="marsinah/01_marsinah.jpg" aspect={0.7753} x={860} y={92} w={370} rot={3.5} />
  <Tape text="BURUH PABRIK, SIDOARJO" x={850} y={46} size={22} rot={3.5} />
  <div style={{ position: "absolute", left: 56, top: 120 }}>
    <div style={{ ...big, fontSize: 74 }}>DIBUNUH <span style={{ color: RED }}>1993.</span></div>
    <div style={{ ...big, fontSize: 74, marginTop: 14 }}>PAHLAWAN <span style={{ color: RED }}>2025.</span></div>
  </div>
  <div style={{ position: "absolute", left: 62, top: 390, fontFamily: T.font.mono, fontWeight: 700, fontSize: 100, letterSpacing: "0.06em", color: "#f6eee0", background: T.color.red,
    padding: "10px 34px", boxShadow: "0 6px 16px rgba(0,0,0,0.7)", transform: "rotate(-2deg)" }}>PELAKU: ?</div>
  <Stamp text="KASUS DITUTUP" x={1050} y={596} size={30} rot={-8} />
</Frame>;
