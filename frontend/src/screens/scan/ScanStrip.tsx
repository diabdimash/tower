// The whole scan above its grid: the thinnest band in each block, a frame round the rows
// the grid shows now (click or drag to move it), and the newest assessment's lowest windows boxed.
import { useEffect, useRef, useState } from "react";

import { THEME_EVENT } from "@/lib/theme";

import { drawThinnest } from "./thinnestMap";

export type StripWindow = { first: number; end: number; title: string };

type Props = {
  classes: Uint8Array;
  rows: number;
  cols: number;
  shown: { first: number; last: number } | null;   // the rows on screen in the grid
  windows: StripWindow[];
  windowsNote: string | null;
  startLabel: string;
  endLabel: string;
  onJump: (row: number) => void;                   // a row to bring to the middle of the grid
};

export function ScanStrip({ classes, rows, cols, shown, windows, windowsNote, startLabel, endLabel, onJump }: Props) {
  const box = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const [width, setWidth] = useState(0);
  const dragging = useRef(false);

  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const resized = new ResizeObserver(() => setWidth(Math.round(el.clientWidth)));
    resized.observe(el);
    return () => resized.disconnect();
  }, []);
  useEffect(() => {
    const draw = () => canvas.current && width > 0 && drawThinnest(canvas.current, classes, rows, cols);
    draw();
    window.addEventListener(THEME_EVENT, draw);   // its colours are the theme's
    return () => window.removeEventListener(THEME_EVENT, draw);
  }, [classes, rows, cols, width]);

  const pct = (row: number) => `${(row / rows) * 100}%`;
  const rowAt = (clientX: number) => {
    const r = box.current!.getBoundingClientRect();
    return Math.max(0, Math.min(rows - 1, Math.floor(((clientX - r.left) / r.width) * rows)));
  };
  return (
    <div className="shrink-0 border-b bg-surface px-4 pt-2 pb-1.5">
      <div className="mb-1 flex items-baseline gap-3">
        <span className="t-label">Whole scan, thinnest of each block</span>
        <span className="flex-1" />
        <span className="text-[11px] text-muted-foreground">click or drag to move the grid{windowsNote ? ` · ${windowsNote}` : ""}</span>
      </div>
      <div
        ref={box}
        className="relative h-14 cursor-pointer touch-none select-none"
        onPointerDown={(e) => {
          dragging.current = true;
          e.currentTarget.setPointerCapture(e.pointerId);
          onJump(rowAt(e.clientX));
        }}
        onPointerMove={(e) => dragging.current && onJump(rowAt(e.clientX))}
        onPointerUp={() => (dragging.current = false)}
        role="img"
        aria-label="The whole scan: the thinnest band in each block, the rows shown framed"
      >
        <canvas ref={canvas} width={Math.max(1, width)} height={56} className="block h-14 w-full rounded-[2px]" />
        {windows.map((w) => (
          <span key={w.first} title={w.title} className="absolute inset-y-0 border-2 border-rl-red" style={{ left: pct(w.first), width: `max(4px, ${((w.end - w.first) / rows) * 100}%)` }} />
        ))}
        {shown && (
          <span
            className="pointer-events-none absolute -inset-y-0.5 border-2 border-foreground bg-foreground/10"
            style={{ left: pct(shown.first), width: `max(4px, ${((shown.last - shown.first + 1) / rows) * 100}%)` }}
          />
        )}
      </div>
      <div className="mt-0.5 flex font-mono text-[10px] text-muted-foreground">
        <span>{startLabel}</span>
        <span className="flex-1" />
        <span>{endLabel}</span>
      </div>
    </div>
  );
}
