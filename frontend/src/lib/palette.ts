// What the command palette (Ctrl+K) offers and how typing narrows it: the
// screens of the scan open now, then every batch, then every scan. Each scan
// opens its readings, and names its batch; its assessment inputs and results
// are offered once something is typed, so the list stays one line per scan
// until asked.
export type PaletteScan = {
  id: string;
  name: string;
  n_rows: number;
  n_cols: number;
  lowest_remaining_life_years?: number | null;
  stale?: boolean;
  assessed: boolean;
  batch_name?: string | null;
};

export type PaletteBatch = { id: string; name: string; n_scans: number };

export type Entry = {
  id: string;
  group: "This scan" | "Go to" | "Batches" | "Scans";
  title: string;
  hint?: string;
  to: string;
  onlyWhenAsked?: boolean;   // left out until something is typed
};

const one = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

/** The scan a location belongs to, if any: /scans/<id>[/assessment][?…]. */
export function scanIn(location: string): string | null {
  return /^\/scans\/([^/?#]+)/.exec(location)?.[1] ?? null;
}

export function entriesFor(scans: PaletteScan[], location: string, batches: PaletteBatch[] = []): Entry[] {
  const entries: Entry[] = [];
  const hereId = scanIn(location);
  const here = scans.find((s) => s.id === hereId);
  if (here) {
    const base = `/scans/${here.id}`;
    entries.push(
      { id: "here-readings", group: "This scan", title: "Readings", hint: here.name, to: base },
      { id: "here-inputs", group: "This scan", title: "Assessment inputs", hint: here.name, to: `${base}/assessment` },
      { id: "here-results", group: "This scan", title: "Assessment results", hint: here.name, to: `${base}/assessment?view=results` },
    );
  }
  entries.push({ id: "home", group: "Go to", title: "Home", hint: "how each module stands", to: "/" });
  entries.push({ id: "scans", group: "Go to", title: "Scans", hint: "every scan", to: "/scans" });
  entries.push({ id: "batches", group: "Go to", title: "Batches", hint: "every batch", to: "/batches" });
  entries.push({ id: "presets", group: "Go to", title: "Presets", hint: "settings · make and edit presets", to: "/settings/presets" });
  entries.push({ id: "flaws", group: "Go to", title: "Flaws", hint: "fatigue · every flaw", to: "/flaws" });
  entries.push({ id: "flaw-batches", group: "Go to", title: "Flaw batches", hint: "fatigue · every flaw batch", to: "/flaw-batches" });
  entries.push({ id: "fatigue-presets", group: "Go to", title: "Fatigue presets", hint: "settings · make and edit fatigue presets", to: "/settings/fatigue-presets" });
  entries.push({ id: "sources", group: "Go to", title: "Histogram sources", hint: "settings · the folders stress histograms come from", to: "/settings/sources" });
  entries.push({ id: "settings", group: "Go to", title: "Settings", hint: "the data folder", to: "/settings" });
  for (const batch of batches) {
    entries.push({
      id: `batch-${batch.id}`, group: "Batches", title: batch.name, hint: `batch · ${batch.n_scans} scan${batch.n_scans === 1 ? "" : "s"}`,
      to: `/batches/${batch.id}`,
    });
  }
  for (const scan of scans) {
    const base = `/scans/${scan.id}`;
    const life = scan.lowest_remaining_life_years;
    const answer = !scan.assessed ? "not assessed" : `${life === null || life === undefined ? "assessed" : `${one.format(life)} y`}${scan.stale ? " · stale" : ""}`;
    entries.push(
      {
        id: `${scan.id}-readings`, group: "Scans", title: scan.name,
        hint: `readings · ${scan.n_rows} × ${scan.n_cols} · ${answer}${scan.batch_name ? ` · in ${scan.batch_name}` : ""}`, to: base,
      },
      { id: `${scan.id}-inputs`, group: "Scans", title: `${scan.name} · assessment inputs`, to: `${base}/assessment`, onlyWhenAsked: true },
      {
        id: `${scan.id}-results`, group: "Scans", title: `${scan.name} · assessment results`, hint: answer,
        to: `${base}/assessment?view=results`, onlyWhenAsked: true,
      },
    );
  }
  return entries;
}

const words = (text: string) => text.toLowerCase().split(/[\s·_\-/()]+/).filter(Boolean);

/**
 * The entries in which every typed word starts a word of the title or hint
 * (any case), best first: the title starting with what was typed, then those
 * where more typed words are whole words ("a" for JOINT-A rather than
 * "assessment"), each in the list's own order.
 */
export function narrow(entries: Entry[], query: string, limit = 60): Entry[] {
  const q = query.trim().toLowerCase();
  if (!q) return entries.filter((e) => !e.onlyWhenAsked).slice(0, limit);
  const typed = words(q);
  const scored: { entry: Entry; starts: boolean; whole: number; at: number }[] = [];
  entries.forEach((entry, at) => {
    const own = words(`${entry.title} ${entry.hint ?? ""}`);
    if (!typed.every((t) => own.some((w) => w.startsWith(t)))) return;
    const whole = typed.filter((t) => own.includes(t)).length;
    scored.push({ entry, starts: entry.title.toLowerCase().startsWith(q), whole, at });
  });
  return scored
    .sort((a, b) => Number(b.starts) - Number(a.starts) || b.whole - a.whole || a.at - b.at)
    .slice(0, limit)
    .map((s) => s.entry);
}
