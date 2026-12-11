// What Go to (Ctrl+K) offers and how typing narrows it (M9 slice 9): the screens of the scan open
// now, the app's screens and a few actions, then every scan, batch, flaw batch and flaw, each with its
// lowest remaining life and the level the backend gave it. With nothing typed the list stays short
// (screens, actions, batches); typing searches everything, each group keeping its place and showing
// its best few first.
export type Level = "red" | "amber" | "ok" | null | undefined;

export type PaletteScan = { id: string; name: string; batch_name?: string | null; life?: number | null; level?: Level; stale?: boolean; assessed: boolean };
export type PaletteBatch = { id: string; name: string; count: number; life?: number | null; level?: Level };
export type PaletteFlaw = { id: string; name: string; batch_name?: string | null; where?: string | null; life?: number | null; level?: Level; state?: string };
export type Lists = { scans: PaletteScan[]; batches: PaletteBatch[]; flaws: PaletteFlaw[]; flawBatches: PaletteBatch[] };

export const GROUPS = ["This scan", "Go to", "Actions", "Scans", "Batches", "Flaw batches", "Flaws"] as const;
export type Group = (typeof GROUPS)[number];
export type Kind = "screen" | "action" | "scan" | "batch" | "flaw" | "flaw-batch";

export type Entry = {
  id: string;
  group: Group;
  kind: Kind;
  title: string;
  detail?: string;           // beside the title: its batch, what it holds
  note?: string;             // muted, after the detail: stale, not assessed
  life?: number | null;      // its lowest remaining life, years
  level?: Level;
  to?: string;               // where it goes, or
  action?: "open-package";   // what it does
  onlyWhenAsked?: boolean;   // left out until something is typed
  askedBy?: string;          // left out unless a typed word starts this word ("read" for a scan's readings)
};

/** The scan a location belongs to, if any: /scans/<id>[/assessment][?…]. */
export function scanIn(location: string): string | null {
  return /^\/scans\/([^/?#]+)/.exec(location)?.[1] ?? null;
}

export function entriesFor(location: string, lists: Lists): Entry[] {
  const entries: Entry[] = [];
  const here = lists.scans.find((s) => s.id === scanIn(location));
  if (here) {
    entries.push(
      { id: "here-assessment", group: "This scan", kind: "screen", title: "Assessment", detail: here.name, to: `/scans/${here.id}/assessment` },
      { id: "here-readings", group: "This scan", kind: "screen", title: "Readings", detail: here.name, to: `/scans/${here.id}` },
    );
  }
  const screen = (id: string, title: string, detail: string, to: string) => entries.push({ id, group: "Go to", kind: "screen", title, detail, to });
  screen("home", "Home", "how each module stands", "/");
  screen("scans", "Scans", "corrosion · the scans in no batch", "/scans");
  screen("batches", "Batches", "corrosion · every batch, opening to its scans", "/batches");
  screen("flaws", "Flaws", "fatigue · every flaw, by flaw batch", "/flaws");
  screen("presets", "Presets", "settings · corrosion presets", "/settings/presets");
  screen("fatigue-presets", "Fatigue presets", "settings", "/settings/fatigue-presets");
  screen("sources", "Histogram sources", "settings · where stress histograms come from", "/settings/sources");
  screen("settings", "Data folder", "settings · where this window keeps everything", "/settings");
  entries.push(
    { id: "open-package", group: "Actions", kind: "action", title: "Open package…", detail: "a .corr or .flaw from another machine", action: "open-package" },
    { id: "new-preset", group: "Actions", kind: "action", title: "New preset…", detail: "corrosion", to: "/settings/presets?id=new" },
    { id: "new-fatigue-preset", group: "Actions", kind: "action", title: "New fatigue preset…", to: "/settings/fatigue-presets?id=new" },
  );
  for (const s of lists.scans) {
    const note = !s.assessed ? "not assessed" : s.stale ? "stale" : undefined;
    entries.push(
      {
        id: `scan-${s.id}`, group: "Scans", kind: "scan", title: s.name, detail: s.batch_name ?? undefined, note, life: s.life, level: s.level,
        to: s.assessed ? `/scans/${s.id}/assessment` : `/scans/${s.id}`, onlyWhenAsked: true,
      },
      {
        id: `scan-${s.id}-readings`, group: "Scans", kind: "scan", title: `${s.name} · readings`, detail: s.batch_name ?? undefined, to: `/scans/${s.id}`,
        onlyWhenAsked: true, askedBy: "readings",
      },
    );
  }
  for (const b of lists.batches) {
    entries.push({ id: `batch-${b.id}`, group: "Batches", kind: "batch", title: b.name, detail: count(b.count, "scan"), life: b.life, level: b.level, to: `/batches/${b.id}` });
  }
  for (const b of lists.flawBatches) {
    entries.push({ id: `flaw-batch-${b.id}`, group: "Flaw batches", kind: "flaw-batch", title: b.name, detail: count(b.count, "flaw"), life: b.life, level: b.level, to: `/flaw-batches/${b.id}` });
  }
  for (const f of lists.flaws) {
    const detail = [f.batch_name, f.where].filter(Boolean).join(" · ") || undefined;
    entries.push({
      id: `flaw-${f.id}`, group: "Flaws", kind: "flaw", title: f.name, detail, life: f.life, level: f.level,
      note: f.state === "stale" ? "stale" : f.state === "not_ready" ? "not ready" : f.state === "never" ? "not assessed" : undefined, to: `/flaws/${f.id}`, onlyWhenAsked: true,
    });
  }
  return entries;
}

const count = (n: number, what: string) => `${n} ${what}${n === 1 ? "" : "s"}`;
const words = (text: string) => text.toLowerCase().split(/[\s·_\-/()]+/).filter(Boolean);

/** The rows shown: entries in GROUPS order, each group with its best `per` (and how many more it has). */
export type Shown = { entries: Entry[]; more: Partial<Record<Group, number>> };

/**
 * The entries in which every typed word starts a word of the title or detail (any case). Within a
 * group, best first: the title starting with what was typed, then those where more typed words are
 * whole words ("a" for JOINT-A rather than "assessment"), then the list's own order. Groups keep their
 * order; a group shows its first `per` unless it is `open`.
 */
export function narrow(entries: Entry[], query: string, per = 5, open: Group | null = null): Shown {
  const q = query.trim().toLowerCase();
  if (!q) return { entries: entries.filter((e) => !e.onlyWhenAsked), more: {} };
  const typed = words(q);
  const scored: { entry: Entry; starts: boolean; whole: number; at: number }[] = [];
  entries.forEach((entry, at) => {
    const own = words(`${entry.title} ${entry.detail ?? ""}`);
    if (!typed.every((t) => own.some((w) => w.startsWith(t)))) return;
    if (entry.askedBy && !typed.some((t) => t.length >= 2 && entry.askedBy!.startsWith(t))) return;
    scored.push({ entry, starts: entry.title.toLowerCase().startsWith(q), whole: typed.filter((t) => own.includes(t)).length, at });
  });
  const out: Entry[] = [];
  const more: Shown["more"] = {};
  for (const group of GROUPS) {
    const mine = scored
      .filter((s) => s.entry.group === group)
      .sort((a, b) => Number(b.starts) - Number(a.starts) || b.whole - a.whole || a.at - b.at)
      .map((s) => s.entry);
    const keep = group === open ? mine : mine.slice(0, per);
    out.push(...keep);
    if (mine.length > keep.length) more[group] = mine.length - keep.length;
  }
  return { entries: out, more };
}

/** A text cut where typed words start its words, to mark what matched: [text, matched][]. */
export function marks(text: string, query: string): [string, boolean][] {
  const typed = words(query);
  if (!typed.length) return [[text, false]];
  const out: [string, boolean][] = [];
  const re = /[^\s·_\-/()]+/g;
  let last = 0;
  for (let m = re.exec(text); m; m = re.exec(text)) {
    const word = m[0];
    const hit = typed.filter((t) => word.toLowerCase().startsWith(t)).sort((a, b) => b.length - a.length)[0];
    if (!hit) continue;
    if (m.index > last) out.push([text.slice(last, m.index), false]);
    out.push([word.slice(0, hit.length), true]);
    last = m.index + hit.length;
  }
  if (last < text.length) out.push([text.slice(last), false]);
  return out;
}
