// What a window's detail says: which window is open (kept in the address),
// its results labelled with units, and the engine's year-by-year tables with
// their columns named and formatted (v1 showed raw keys, every number to 3
// places, years as "3.000").
import type { AlongScan, CheckName } from "../../api/client.ts";

const CHECK_NAMES: CheckName[] = ["collapse", "burst", "cf_bottom", "cf_top"];

export type OpenWindow = { check: CheckName; window: number };

/** "collapse-20" -> the window; anything else -> null. */
export function parseWindow(param: string | null): OpenWindow | null {
  if (!param) return null;
  const at = param.lastIndexOf("-");
  const check = param.slice(0, at) as CheckName;
  const window = Number(param.slice(at + 1));
  return at > 0 && CHECK_NAMES.includes(check) && Number.isInteger(window) && window > 0 ? { check, window } : null;
}

export function formatWindow(open: OpenWindow): string {
  return `${open.check}-${open.window}`;
}

/** The windows before and after this one, in the check's order along the scan. */
export function neighbours(along: AlongScan | undefined, window: number): { previous: number | null; next: number | null } {
  const nums = along?.window_num ?? [];
  const i = nums.indexOf(window);
  return { previous: i > 0 ? (nums[i - 1] ?? null) : null, next: i >= 0 && i < nums.length - 1 ? (nums[i + 1] ?? null) : null };
}

/** The check's windows, lowest remaining life first (window order on a tie), those without one last. */
export function lowestFirst(along: AlongScan) {
  return along.window_num
    .map((window, i) => ({
      window,
      position: along.position_mm[i] ?? null,
      years: along.remaining_life_years[i] ?? null,
      level: along.level[i] ?? null,
    }))
    .sort((a, b) => (a.years ?? Infinity) - (b.years ?? Infinity) || a.window - b.window);
}

type Format = "int" | "1" | "3" | "text";
export type Column = { key: string; label: string; unit?: string; format: Format };

const fmt1 = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const fmt3 = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
const fmtInt = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });

export function cell(value: unknown, format: Format): string {
  if (value === null || value === undefined) return "–";
  if (typeof value === "number") {
    if (!Number.isFinite(value)) return "–";
    return format === "int" ? fmtInt.format(value) : format === "1" ? fmt1.format(value) : fmt3.format(value);
  }
  if (typeof value === "boolean") return value ? "yes" : "no";
  return String(value);
}

const c = (key: string, label: string, format: Format, unit?: string): Column => ({ key, label, format, unit });
const YEAR = c("year", "Year", "int");
const CF_COLUMNS = [
  YEAR, c("fca_ml", "FCA ml", "3", "mm"), c("tc", "tc", "3", "mm"), c("din_corr", "Din corr", "3", "mm"), c("df", "Df", "3", "mm"),
  c("c_groove_length", "Groove length c", "3", "mm"), c("d", "Groove depth d", "3", "mm"), c("rt", "Rt", "3"), c("ai", "Ai", "3"),
  c("aio", "Aio", "3"), c("lamda_i", "λi", "3"), c("maximum_stress", "Max stress", "1", "MPa"), c("safety_factor", "Safety factor", "3"),
];

export type TableSpec = { key: string; title: string; note?: string; columns: Column[] };

// Each check's tables, as the engine names them, in the order shown
export const TABLES: Record<CheckName, TableSpec[]> = {
  collapse: [
    { key: "year_progression", title: "Year by year", columns: [YEAR, c("mawpr", "MAWPr", "1", "psi"), c("safety_factor", "Safety factor", "3")] },
    {
      key: "point_details",
      title: "Points",
      note: "The engine keeps years 0 to 4 and any year with a safety factor of 1 or less.",
      columns: [
        YEAR, c("k", "Point k", "int"), c("si_position_mm", "Position si", "1", "mm"), c("ti_selected_mm", "Thickness ti", "3", "mm"),
        c("allowable_collapse_psi", "Allowable collapse", "1", "psi"),
      ],
    },
  ],
  burst: [
    {
      key: "year_summaries",
      title: "Year by year",
      columns: [
        YEAR, c("rsf_min", "RSF min", "3"), c("rsfa_limit", "RSFa limit", "3"), c("rsf_rsfa_ratio", "RSF / RSFa", "3"),
        c("rsf_rsfa_limit_ratio", "RSF / RSFa limit", "3"), c("lambda_max", "λ max", "3"), c("mawp", "MAWP", "1", "psi"),
      ],
    },
    {
      key: "subsection_details",
      title: "Subsections",
      note: "The engine keeps one year, the one the window fails in (or its last), and its first 100 subsections.",
      columns: [
        YEAR, c("i", "Subsection i", "int"), c("ref_point_start", "Ref. start", "int"), c("ref_point_end", "Ref. end", "int"),
        c("reference_point_num", "Ref. point", "int"), c("ssi", "SSi", "3", "mm"), c("sei", "SEi", "3", "mm"), c("si_2", "si/2", "3", "mm"),
        c("lamda_i", "λi", "3"), c("area_j", "Aj", "3", "mm²"), c("area_0", "A0", "3", "mm²"), c("area_i", "Ai", "3", "mm²"),
        c("di", "Di", "3"), c("mti", "Mti", "3"), c("rsfi", "RSFi", "3"), c("rsfr", "RSFr", "3"), c("rt", "Rt", "3"),
        c("ti", "ti", "3", "mm"), c("tc", "tc", "3", "mm"), c("fca", "FCA", "3", "mm"), c("fca_ml", "FCA ml", "3", "mm"),
        c("mawpi", "MAWPi", "1", "psi"), c("lim_flaw_check", "Limiting flaw check", "3"), c("flag", "Flag", "text"),
      ],
    },
  ],
  cf_bottom: [{ key: "year_results", title: "Year by year", columns: CF_COLUMNS }],
  cf_top: [{ key: "year_results", title: "Year by year", columns: CF_COLUMNS }],
};

/** The spec's columns the rows have, then any the engine gives that it doesn't name (as the engine names them). */
export function columnsFor(spec: TableSpec, rows: Record<string, unknown>[]): Column[] {
  const present = new Set(rows.flatMap((r) => Object.keys(r)));
  const named = spec.columns.filter((col) => present.has(col.key));
  const known = new Set(spec.columns.map((col) => col.key));
  const others = [...present].filter((k) => !known.has(k)).map((k) => c(k, k, "3"));
  return [...named, ...others];
}

export function header(col: Column): string {
  return col.unit ? `${col.label} (${col.unit})` : col.label;
}

/** The sensitivity study's rows grouped by iteration: each iteration's loss and remaining life, its peak stress and last safety factor. */
export function iterations(rows: Record<string, unknown>[]) {
  const groups = new Map<number, Record<string, unknown>[]>();
  for (const row of rows) {
    const n = typeof row.iteration === "number" ? row.iteration : 0;
    groups.set(n, [...(groups.get(n) ?? []), row]);
  }
  return [...groups.entries()]
    .sort(([a], [b]) => a - b)
    .map(([n, years]) => {
      const num = (r: Record<string, unknown> | undefined, k: string) => (typeof r?.[k] === "number" ? (r[k] as number) : null);
      const stresses = years.map((r) => num(r, "maximum_stress")).filter((v): v is number => v !== null);
      return {
        iteration: n + 1,
        loss_mm: num(years[0], "loss_mm"),
        remaining_life: num(years[0], "remaining_life"),
        max_stress: stresses.length ? Math.max(...stresses) : null,
        final_safety_factor: num(years[years.length - 1], "safety_factor"),
        years,
      };
    });
}

type Shown = { label: string; key: string; unit?: string; format: Format };
const s = (key: string, label: string, format: Format, unit?: string): Shown => ({ key, label, format, unit });
const BASE: Shown[] = [s("loss", "Metal loss", "3", "mm"), s("tr", "Reference thickness tr", "3", "mm"), s("estimated_corr_rate", "Est. corrosion rate", "3", "mm/yr")];
const CF: Shown[] = [
  s("safety_factor", "Safety factor", "3"), s("max_stress_mpa", "Max stress", "1", "MPa"), s("sigma_circ_mpa", "σ circumferential", "1", "MPa"),
  s("utilization_factor", "Utilisation", "3"), s("theta", "θ", "1", "°"), s("groove_depth", "Groove depth", "3", "mm"),
];
const WINDOW_VALUES: Record<CheckName, Shown[]> = {
  collapse: [
    s("safety_factor", "Safety factor", "3"), s("mawpr_psi", "MAWPr", "1", "psi"),
    s("weakest_allowable_psi", "Weakest point's allowable", "1", "psi"), s("weakest_point_mm", "Weakest point at", "1", "mm"), ...BASE,
  ],
  burst: [
    s("rsf_min", "RSF min", "3"), s("rsfa_limit", "RSFa limit", "3"), s("mawp_psi", "MAWP", "1", "psi"), s("lambda_max", "λ max", "3"),
    s("rsf_min_from_mm", "Lowest RSF from", "1", "mm"), s("rsf_min_to_mm", "Lowest RSF to", "1", "mm"), ...BASE,
  ],
  cf_bottom: [...CF, ...BASE],
  cf_top: [...CF, ...BASE],
};

/** A window's results, labelled with units; those it lacks are left out. */
export function windowValues(check: CheckName, values: Record<string, unknown>): { label: string; text: string }[] {
  return WINDOW_VALUES[check].flatMap(({ key, label, unit, format }) => {
    const v = values[key];
    return typeof v === "number" && Number.isFinite(v) ? [{ label, text: unit ? `${cell(v, format)} ${unit}` : cell(v, format) }] : [];
  });
}
