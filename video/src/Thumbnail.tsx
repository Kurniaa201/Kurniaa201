import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { loadFonts } from "./fonts";
loadFonts();

// Gaya "bar hitam": bar hitam di atas + teks putih serif tebal, lukisan terang di bawah.
// img: file di public/, pos: object-position, scale/origin: zoom, size: ukuran huruf, filter: CSS filter.
type V = { img: string; text: string; pos?: string; scale?: number; origin?: string; size?: number; filter?: string; bar?: number };
export const BAR: Record<string, V> = {
  // Video 9 — Mengapa Orang yang PENDIAM Justru Paling Ditakuti
  pd1: { img: "img/437836.jpg", text: "Pendiam Paling Ditakuti", pos: "center 14%", size: 168 },
  dk1: { img: "img/437836.jpg", text: "Diam Adalah Kekuatan", pos: "center 14%", size: 168 },
  pd2: { img: "img/436490.jpg", text: "Pendiam Paling Ditakuti", pos: "center 12%", size: 168 },
  dk2: { img: "img/436490.jpg", text: "Diam Adalah Kekuatan", pos: "center 12%", size: 168 },
  pd3: { img: "img/436955.jpg", text: "Pendiam Paling Ditakuti", pos: "center 20%", size: 168 },
  dk3: { img: "img/436955.jpg", text: "Diam Adalah Kekuatan", pos: "center 20%", size: 168 },
  pd4: { img: "img/437510.jpg", text: "Pendiam Paling Ditakuti", pos: "center 18%", size: 168 },
  dk4: { img: "img/437510.jpg", text: "Diam Adalah Kekuatan", pos: "center 18%", size: 168 },
  pd5: { img: "img/436033.jpg", text: "Pendiam Paling Ditakuti", pos: "center 10%", size: 168 },
  dk5: { img: "img/436033.jpg", text: "Diam Adalah Kekuatan", pos: "center 10%", size: 168 },
  // Video 8 — 5 Cara Bersikap Saat Anda DIREMEHKAN
  sd1: { img: "img/435868.jpg", text: "Saat Anda Diremehkan", pos: "center 35%", size: 168 },
  tj1: { img: "img/435868.jpg", text: "Tenang Itu Jawaban", pos: "center 35%", size: 176 },
  sd2: { img: "img/437887.jpg", text: "Saat Anda Diremehkan", pos: "center 25%", size: 168 },
  tj2: { img: "img/437887.jpg", text: "Tenang Itu Jawaban", pos: "center 25%", size: 176 },
  sd3: { img: "img/435981.jpg", text: "Saat Anda Diremehkan", pos: "center 8%", size: 168 },
  tj3: { img: "img/435981.jpg", text: "Tenang Itu Jawaban", pos: "center 8%", size: 176 },
  sd4: { img: "img/437817.jpg", text: "Saat Anda Diremehkan", pos: "center 55%", size: 168 },
  tj4: { img: "img/437817.jpg", text: "Tenang Itu Jawaban", pos: "center 55%", size: 176 },
  sd5: { img: "img/436884.jpg", text: "Saat Anda Diremehkan", pos: "center 40%", size: 168 },
  tj5: { img: "img/436884.jpg", text: "Tenang Itu Jawaban", pos: "center 40%", size: 176 },
  // Video 7 — BERHENTI Memikirkan Pendapat Orang Lain
  bb1: { img: "img/435691.jpg", text: "Biarkan Mereka Bicara", pos: "center 40%", size: 168 },
  bm1: { img: "img/435691.jpg", text: "Berhenti Memikirkan Mereka", pos: "center 40%", size: 138 },
  bb2: { img: "img/438011.jpg", text: "Biarkan Mereka Bicara", pos: "center 30%", size: 168 },
  bm2: { img: "img/438011.jpg", text: "Berhenti Memikirkan Mereka", pos: "center 30%", size: 138 },
  bb3: { img: "img/437812.jpg", text: "Biarkan Mereka Bicara", pos: "center 45%", size: 168 },
  bm3: { img: "img/437812.jpg", text: "Berhenti Memikirkan Mereka", pos: "center 45%", size: 138 },
  bb4: { img: "img/437588.jpg", text: "Biarkan Mereka Bicara", pos: "center 60%", scale: 1.8, origin: "55% 92%", size: 168 },
  bm4: { img: "img/437588.jpg", text: "Berhenti Memikirkan Mereka", pos: "center 60%", scale: 1.8, origin: "55% 92%", size: 138 },
  bb5: { img: "img/437925.jpg", text: "Biarkan Mereka Bicara", pos: "center 35%", size: 168 },
  bm5: { img: "img/437925.jpg", text: "Berhenti Memikirkan Mereka", pos: "center 35%", size: 138 },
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
