// A crack's growth played as its assessment found it (Home design): the whole life in 60
// steps of 0.1 s, evenly in years, then a hold at failure, then again; pausable. Home's Fatigue card
// and a flaw's page play it the same way; on a flaw's page the charts follow the year it plays.
import { useEffect, useState } from "react";

import type { GrowthHistory } from "@/api/client";

export const FRAMES = 60;   // the whole life plays in 60 steps of 0.1 s, evenly in years
const HOLD = 15;            // then holds at failure for 1.5 s

export type Growth = { years: number[]; a: number[]; twoC: number[]; steps: number[]; fronts: { year: number; i: number }[] };

/** A growth history ready to play, or null when it has no life to play (a single step). */
export function growthOf(g: GrowthHistory): Growth | null {
  return g.years.length > 1 ? { years: g.years, a: g.a_mm, twoC: g.two_c_mm, steps: frameSteps(g.years), fronts: yearFronts(g.years) } : null;
}

/** The growth history's step at each frame: evenly spaced in years, so the bar and the year move steadily. */
export function frameSteps(yearsList: number[]): number[] {
  const life = yearsList[yearsList.length - 1] ?? 0;
  const steps: number[] = [];
  let i = 0;
  for (let f = 0; f <= FRAMES; f++) {
    const y = (life * f) / FRAMES;
    while (i < yearsList.length - 1 && yearsList[i]! < y) i++;
    steps.push(i);
  }
  return steps;
}

/** The history's step at each whole year (every few years for a long life, at most 60 fronts). */
export function yearFronts(yearsList: number[]): { year: number; i: number }[] {
  const life = yearsList[yearsList.length - 1] ?? 0;
  const every = Math.max(1, Math.ceil(life / 60));
  const fronts: { year: number; i: number }[] = [];
  let i = 0;
  for (let y = every; y < life; y += every) {
    while (i < yearsList.length - 1 && yearsList[i]! < y) i++;
    fronts.push({ year: y, i });
  }
  return fronts;
}

export type Player = { f: number; playing: boolean };

/** Plays a crack's growth in about 6 s, holds at failure, then repeats; pausable, and a frame can be picked. */
export function useGrowthPlayer(on: boolean): [Player, () => void, (f: number) => void] {
  const [s, setS] = useState({ t: 0, playing: true });
  useEffect(() => {
    if (!s.playing || !on) return;
    const timer = setInterval(() => setS((p) => ({ ...p, t: p.t + 1 > FRAMES + HOLD ? 0 : p.t + 1 })), 100);
    return () => clearInterval(timer);
  }, [s.playing, on]);
  return [
    { f: Math.min(s.t, FRAMES), playing: s.playing },
    () => setS((p) => ({ ...p, playing: !p.playing })),
    (f: number) => setS({ t: Math.max(0, Math.min(FRAMES, Math.round(f))), playing: false }),
  ];
}

/** Pause as two plain bars (lucide's rounded pair reads as "00" this small). */
export function PauseBars() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2.5} strokeLinecap="round" aria-hidden="true">
      <path d="M8 5v14M16 5v14" />
    </svg>
  );
}
