// A batch's scans or flaws as one bar split by remaining-life level, with the backend's limits in its words.
import type { Schemas } from "@/api/client";
import { plural } from "@/lib/format";
import { cn } from "@/lib/utils";

export type Limits = Schemas["RemainingLifeLimits"];

/** How the levels read in a header's hover: "red below 20 y, amber 20–50 y, green 50 y or more". */
export function levelsText(limits: Limits): string {
  return `red below ${limits.red_below} y, amber ${limits.red_below}–${limits.amber_below} y, green ${limits.amber_below} y or more`;
}

/** The parts of a split by remaining-life level, each with the words its hover gives. */
export function levelParts(red: number, amber: number, ok: number, rest: number, noun: [string, string], limits: Limits): [number, string, string][] {
  const of = (k: number) => plural(k, noun[0], noun[1]);
  return [
    [red, "bg-rl-red", `${of(red)} below ${limits.red_below} y`],
    [amber, "bg-rl-amber", `${of(amber)} at ${limits.red_below}–${limits.amber_below} y`],
    [ok, "bg-rl-ok", `${of(ok)} at ${limits.amber_below} y or more`],
    [rest, "bg-line-strong", `${of(rest)} without an answer`],
  ];
}

/** Hovering the bar, or a part, says the counts. */
export function SplitBar(props: { red: number; amber: number; ok: number; total: number; noun: [string, string]; limits: Limits; className?: string }) {
  const { red, amber, ok, total, noun, limits, className } = props;
  const parts = levelParts(red, amber, ok, total - red - amber - ok, noun, limits);
  const all = parts.filter(([n]) => n > 0).map(([, , text]) => text).join("\n");
  return (
    <span className={cn("flex gap-0.5 overflow-hidden rounded-[2px]", className)} role="img" aria-label={all} title={`By remaining life:\n${all}`}>
      {parts.map(([n, colour, text]) => n > 0 && <span key={colour} className={cn("h-full", colour)} style={{ flex: `${n} 1 0`, minWidth: 3 }} title={text} />)}
    </span>
  );
}
