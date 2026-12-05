// The histogram sources page's logic, apart from React (M9 slice 8): which flaws hold a histogram from
// a source (named under it, or read from its folder), the depths and zones it offers with how many
// flaws use each, and the flaws whose histogram came from no source added here.
import type { FlawRow, HistogramSource, SourceDepth } from "../../api/client.ts";

const samePath = (a: string, b: string) => a.replace(/[\\/]+$/, "").replace(/\//g, "\\").toLowerCase() === b.replace(/[\\/]+$/, "").replace(/\//g, "\\").toLowerCase();

/** The flaws whose histogram was chosen under this source's name, or read from its folder. */
export function flawsOf(source: Pick<HistogramSource, "name" | "folder">, rows: FlawRow[]): FlawRow[] {
  return rows.filter((r) => r.histogram && (r.histogram.source_name === source.name || samePath(r.histogram.source, source.folder)));
}

/** Flaws holding a histogram from no source added here (v1's, say, or from another machine). */
export function withoutSource(sources: Pick<HistogramSource, "name" | "folder">[], rows: FlawRow[]): FlawRow[] {
  return rows.filter((r) => r.histogram && !sources.some((s) => flawsOf(s, [r]).length));
}

export type Cell = { depth: number; zone: string; offered: boolean; flaws: FlawRow[] };
export type Grid = { zones: string[]; rows: { depth: number; cells: Cell[] }[] };

/** Each depth the source offers (and any its flaws hold that it no longer does) by every zone, with the flaws using each. */
export function depthGrid(depths: SourceDepth[], flaws: FlawRow[]): Grid {
  const held = flaws.map((f) => f.histogram!).filter(Boolean);
  const zones = [...new Set([...depths.flatMap((d) => d.zones), ...held.map((h) => h.zone)])].sort();
  const allDepths = [...new Set([...depths.map((d) => d.water_depth_ft), ...held.map((h) => h.water_depth_ft)])].sort((a, b) => a - b);
  return {
    zones,
    rows: allDepths.map((depth) => {
      const offered = depths.find((d) => d.water_depth_ft === depth)?.zones ?? [];
      return {
        depth,
        cells: zones.map((zone) => ({
          depth,
          zone,
          offered: offered.includes(zone),
          flaws: flaws.filter((f) => f.histogram!.water_depth_ft === depth && f.histogram!.zone === zone),
        })),
      };
    }),
  };
}

/** "5,000 ft · A–E", or the range of depths: "3,000–9,000 ft · 4 depths · A–E". */
export function offerText(depths: SourceDepth[]): string {
  if (!depths.length) return "nothing found";
  const ft = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });
  const zones = [...new Set(depths.flatMap((d) => d.zones))].sort();
  const zoneText = zones.length > 1 ? `${zones[0]}–${zones[zones.length - 1]}` : (zones[0] ?? "");
  const first = depths[0]!.water_depth_ft;
  const last = depths[depths.length - 1]!.water_depth_ft;
  const depthText = depths.length === 1 ? `${ft.format(first)} ft` : `${ft.format(first)}–${ft.format(last)} ft · ${depths.length} depths`;
  return `${depthText} · ${zoneText}`;
}
