// ECharts paints on a canvas, which takes plain colours: the theme's tokens
// (index.css), resolved for the theme the page is showing now.
import { THEME_EVENT } from "@/lib/theme";

export function tokens() {
  const css = getComputedStyle(document.documentElement);
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 1;
  const ctx = canvas.getContext("2d", { willReadFrequently: true })!;
  const rgb = (name: string, alpha = 1) => {
    ctx.clearRect(0, 0, 1, 1);
    ctx.fillStyle = css.getPropertyValue(name).trim() || "#888";
    ctx.fillRect(0, 0, 1, 1);
    const [r, g, b] = ctx.getImageData(0, 0, 1, 1).data;
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  };
  return {
    text: rgb("--foreground"),
    muted: rgb("--muted-foreground"),
    grid: rgb("--border"),
    surface: rgb("--surface"),
    background: rgb("--background"),
    series: rgb("--series-1"),
    series2: rgb("--series-2"),
    series3: rgb("--series-3"),
    series4: rgb("--series-4"),
    ink2: rgb("--ink-2"),
    red: rgb("--rl-red-soft"),
    amber: rgb("--rl-amber-soft"),
    redInk: rgb("--rl-red"),
    amberInk: rgb("--rl-amber"),
    // reading classes (engine/corrosion/bands.py): the seven bands, excluded, and valid but not banded
    bands: [0, 1, 2, 3, 4, 5, 6].map((i) => rgb(`--band-${i}`)),
    excluded: rgb("--excluded"),
    unbanded: rgb("--muted"),
  };
}

/** Redraw when the system switches between light and dark. */
export function onSchemeChange(redraw: () => void): () => void {
  // the theme module applies the system's switch, and the sun and moon button's, then says so
  window.addEventListener(THEME_EVENT, redraw);
  return () => window.removeEventListener(THEME_EVENT, redraw);
}
