import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { loadFonts } from "./fonts";
loadFonts();

// Gaya "bar hitam": bar hitam di atas + teks putih serif tebal, lukisan terang di bawah.
// img: file di public/, pos: object-position, scale/origin: zoom, size: ukuran huruf, filter: CSS filter.
type V = { img: string; text: string; pos?: string; scale?: number; origin?: string; size?: number; filter?: string; bar?: number };
export const BAR: Record<string, V> = {
  a1: { img: "img/437244.jpg", text: "Contoh Judul" },
};

export const Thumbnail: React.FC<{ variant: string }> = ({ variant }) => {
  const v = BAR[variant];
  const bar = v.bar ?? 300;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <div style={{ position: "absolute", top: bar, left: 0, right: 0, bottom: 0, overflow: "hidden" }}>
        <Img src={staticFile(v.img)} style={{ width: "100%", height: "100%", objectFit: "cover",
          objectPosition: v.pos ?? "center", transform: `scale(${v.scale ?? 1})`, transformOrigin: v.origin ?? "center",
          filter: v.filter ?? "brightness(1.08) saturate(1.15) contrast(1.05)" }} />
      </div>
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: bar, background: "#000",
        display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ fontFamily: "Cormorant", fontWeight: 700, fontSize: v.size ?? 190, color: "#fff",
          lineHeight: 0.95, textAlign: "center", letterSpacing: -1, whiteSpace: "nowrap" }}>{v.text}</div>
      </div>
    </AbsoluteFill>
  );
};
