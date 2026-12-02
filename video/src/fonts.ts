import { continueRender, delayRender, staticFile } from "remotion";
const faces: [string, string, string][] = [
  ["Cormorant", "fonts/cormorant-garamond-latin-600-normal.woff2", "600"],
  ["Cormorant", "fonts/cormorant-garamond-latin-700-normal.woff2", "700"],
  ["Cinzel", "fonts/cinzel-latin-600-normal.woff2", "600"],
  ["Cinzel", "fonts/cinzel-latin-700-normal.woff2", "700"],
];
let loaded = false;
export const loadFonts = () => {
  if (loaded || typeof document === "undefined") return;
  loaded = true;
  const h = delayRender("fonts", { timeoutInMilliseconds: 120000 });
  Promise.all(faces.map(([fam, f, w]) => {
    const ff = new FontFace(fam, `url(${staticFile(f)})`, { weight: w });
    return ff.load().then((x) => (document as any).fonts.add(x));
  })).then(() => continueRender(h)).catch(() => continueRender(h));
};
