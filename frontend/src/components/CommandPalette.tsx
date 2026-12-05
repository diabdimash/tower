// Go to (Ctrl+K or ⌘K, M9 slice 9): type to find a scan, batch, flaw, flaw batch, screen or action,
// arrows to choose, Enter to go. Each scan, batch and flaw shows its lowest remaining life in its
// level's colour, from the backend's overviews; what matched is marked. Going asks the open screen
// first, as its own buttons do (lib/leaving.ts), so edits are flushed and conflicts confirmed.
import { ArrowRight, Crosshair, Layers, ListPlus, Package, ScanLine } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { useLocation } from "wouter";

import { api, data, fetchBatches, fetchFlawBatches } from "@/api/client";
import { leaveTo } from "@/lib/leaving";
import { openPackage } from "@/lib/openPackage";
import { entriesFor, marks, narrow, type Entry, type Group, type Kind, type Lists } from "@/lib/palette";
import { cn } from "@/lib/utils";

/** Open Go to from elsewhere (the sidebar's search). */
export function openPalette(): void {
  window.dispatchEvent(new Event("tower:palette"));
}

const years = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const LEVEL_TEXT: Record<string, string> = { red: "text-rl-red", amber: "text-rl-amber", ok: "text-foreground" };
const ICON: Record<Kind, ReactNode> = {
  screen: <ArrowRight />,
  action: <ListPlus />,
  scan: <ScanLine />,
  batch: <Layers />,
  "flaw-batch": <Layers />,
  flaw: <Crosshair />,
};
// Where a crack is, in a few words (engine/fatigue/types.py's locations)
const WHERE: Record<string, string> = { EXT: "external", INT: "internal", EMB: "embedded", PLT: "plate surface", EPL: "embedded in plate" };

export function CommandPalette() {
  const [open, setOpen] = useState(false);
  const [location, navigate] = useLocation();
  const [lists, setLists] = useState<Lists | null>(null);
  const [failed, setFailed] = useState(false);
  const [query, setQuery] = useState("");
  const [at, setAt] = useState(0);
  const [opened, setOpened] = useState<Group | null>(null);   // a group shown whole
  const list = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOpen((o) => !o);
      }
    };
    const onAsk = () => setOpen(true);
    window.addEventListener("keydown", onKey, true);
    window.addEventListener("tower:palette", onAsk);
    return () => {
      window.removeEventListener("keydown", onKey, true);
      window.removeEventListener("tower:palette", onAsk);
    };
  }, []);

  // Everything as it is now, each time it opens
  useEffect(() => {
    if (!open) return;
    setQuery("");
    setAt(0);
    setOpened(null);
    setFailed(false);
    let current = true;
    Promise.all([data(api.GET("/api/scans/overview")), data(api.GET("/api/flaws/overview")), fetchBatches(), fetchFlawBatches()]).then(
      ([scans, flaws, batches, flawBatches]) => current && setLists(withEmpty(listsOf(scans, flaws), batches, flawBatches)),
      () => current && setFailed(true),
    );
    return () => {
      current = false;
    };
  }, [open]);

  const shown = useMemo(() => narrow(entriesFor(location, lists ?? { scans: [], batches: [], flaws: [], flawBatches: [] }), query, 5, opened), [lists, location, query, opened]);
  const entries = shown.entries;
  const chosen = Math.min(at, Math.max(0, entries.length - 1));

  useEffect(() => {
    list.current?.querySelector(`[data-at="${chosen}"]`)?.scrollIntoView({ block: "nearest" });
  }, [chosen]);

  const go = useCallback(
    (entry: Entry | undefined) => {
      if (!entry) return;
      setOpen(false);
      if (entry.action === "open-package") pickPackage();
      else if (entry.to) void leaveTo(navigate, entry.to);
    },
    [navigate],
  );

  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-black/25 px-4 pt-[11vh]" onMouseDown={() => setOpen(false)}>
      <div
        role="dialog"
        aria-label="Go to"
        className="flex max-h-[72vh] w-full max-w-[640px] flex-col overflow-hidden rounded-md border bg-surface shadow-2xl"
        onMouseDown={(e) => e.stopPropagation()}
      >
        <div className="flex h-11 shrink-0 items-center gap-2 border-b px-3.5">
          <SearchIcon />
          <input
            autoFocus
            value={query}
            placeholder="Find a scan, batch, flaw, screen or action…"
            aria-label="Go to"
            aria-controls="palette-list"
            aria-activedescendant={entries[chosen] ? `palette-${entries[chosen].id}` : undefined}
            className="min-w-0 flex-1 bg-transparent text-sm outline-none placeholder:text-muted-foreground"
            onChange={(e) => {
              setQuery(e.target.value);
              setAt(0);
              setOpened(null);
            }}
            onKeyDown={(e) => {
              if (e.key === "ArrowDown") setAt(Math.min(chosen + 1, entries.length - 1));
              else if (e.key === "ArrowUp") setAt(Math.max(chosen - 1, 0));
              else if (e.key === "Enter") go(entries[chosen]);
              else if (e.key === "Escape") setOpen(false);
              else return;
              e.preventDefault();
            }}
          />
          <kbd className="t-kbd">Esc</kbd>
        </div>
        <div ref={list} id="palette-list" role="listbox" className="scroll-quiet min-h-0 flex-1 overflow-y-auto py-1">
          {failed && <p className="px-3.5 py-2 text-sm text-destructive">Couldn't list the scans and flaws.</p>}
          {!failed && lists === null && <p className="px-3.5 py-2 text-sm text-muted-foreground">Listing the scans and flaws…</p>}
          {lists !== null && entries.length === 0 && <p className="px-3.5 py-2 text-sm text-muted-foreground">Nothing matches “{query}”.</p>}
          {entries.map((entry, i) => {
            const first = i === 0 || entries[i - 1]?.group !== entry.group;
            const last = entries[i + 1]?.group !== entry.group;
            const more = last ? shown.more[entry.group] : undefined;
            return (
              <div key={entry.id} role="presentation">
                {first && <p className="t-label px-3.5 pt-2.5 pb-1">{entry.group}</p>}
                <div
                  id={`palette-${entry.id}`}
                  role="option"
                  aria-selected={i === chosen}
                  data-at={i}
                  onMouseMove={() => i !== chosen && setAt(i)}
                  onClick={() => go(entry)}
                  className={cn("flex h-9 cursor-pointer items-center gap-3 px-3.5 text-[13px]", i === chosen && "bg-hover")}
                >
                  <span className="shrink-0 text-muted-foreground [&_svg]:size-3.5">{entry.action === "open-package" ? <Package /> : ICON[entry.kind]}</span>
                  <span className="min-w-0 shrink truncate font-medium">
                    <Marked text={entry.title} query={query} />
                  </span>
                  {(entry.detail || entry.note) && (
                    <span className="min-w-0 flex-1 truncate text-xs text-muted-foreground">
                      {entry.detail && <Marked text={entry.detail} query={query} />}
                      {entry.note && <span className="ml-1.5">{entry.detail ? "· " : ""}{entry.note}</span>}
                    </span>
                  )}
                  {!entry.detail && !entry.note && <span className="flex-1" />}
                  {entry.life != null && (
                    <span className={cn("shrink-0 font-mono text-xs tabular-nums", LEVEL_TEXT[entry.level ?? ""] ?? "text-muted-foreground")}>{years.format(entry.life)} y</span>
                  )}
                </div>
                {more && (
                  <button
                    type="button"
                    onClick={() => setOpened(entry.group)}
                    className="h-7 w-full px-3.5 pl-[42px] text-left text-xs text-muted-foreground hover:bg-hover hover:text-foreground"
                  >
                    {more} more {entry.group.toLowerCase()}
                  </button>
                )}
              </div>
            );
          })}
        </div>
        <div className="flex h-9 shrink-0 items-center gap-3 border-t px-3.5 text-xs text-muted-foreground">
          <span className="flex items-center gap-1">
            <kbd className="t-kbd">↑</kbd>
            <kbd className="t-kbd">↓</kbd>
            move
          </span>
          <span className="flex items-center gap-1">
            <kbd className="t-kbd">Enter</kbd>
            open
          </span>
          <span className="flex-1" />
          <span>Searches scans, batches, flaws, presets and actions</span>
        </div>
      </div>
    </div>
  );
}

function Marked({ text, query }: { text: string; query: string }) {
  return (
    <>
      {marks(text, query).map(([part, hit], i) =>
        hit ? (
          <mark key={i} className="rounded-[2px] bg-link-soft px-px text-inherit">
            {part}
          </mark>
        ) : (
          <span key={i}>{part}</span>
        ),
      )}
    </>
  );
}

function SearchIcon() {
  return (
    <svg viewBox="0 0 24 24" className="size-4 shrink-0 fill-none stroke-muted-foreground" strokeWidth={2} aria-hidden>
      <circle cx="11" cy="11" r="7" />
      <path d="m20 20-3.5-3.5" />
    </svg>
  );
}

type ScansOverview = Awaited<ReturnType<typeof fetchScansOverview>>;
type FlawsOverview = Awaited<ReturnType<typeof fetchFlawsOverview>>;
const fetchScansOverview = () => data(api.GET("/api/scans/overview"));
const fetchFlawsOverview = () => data(api.GET("/api/flaws/overview"));

/** What Go to searches, from the scans' and flaws' overviews (levels and lowest lives from the backend). */
function listsOf(scans: ScansOverview, flaws: FlawsOverview): Lists {
  return {
    scans: scans.groups.flatMap((g) =>
      g.rows.map((r) => ({
        id: r.scan.id, name: r.scan.name, batch_name: g.batch?.name ?? null, life: r.lowest_remaining_life_years, level: r.lowest_level,
        stale: r.state === "stale" || r.state === "older_engine", assessed: r.assessment != null,
      })),
    ),
    batches: scans.groups.flatMap((g) =>
      g.batch ? [{ id: g.batch.id, name: g.batch.name, count: g.rows.length, life: g.summary.lowest?.remaining_life_years, level: g.summary.lowest?.level }] : [],
    ),
    flawBatches: flaws.groups.flatMap((g) =>
      g.batch ? [{ id: g.batch.id, name: g.batch.name, count: g.rows.length, life: g.summary.lowest?.remaining_life_years, level: g.summary.lowest?.level }] : [],
    ),
    flaws: flaws.groups.flatMap((g) =>
      g.rows.map((r) => ({
        id: r.id, name: r.name, batch_name: g.batch?.name ?? null, where: r.crack_location ? (WHERE[r.crack_location] ?? null) : null,
        life: r.answer?.remaining_life_years, level: r.level, state: r.state,
      })),
    ),
  };
}

/** Batches and flaw batches with nothing in them yet, which the overviews leave out, found too. */
function withEmpty(lists: Lists, batches: { id: string; name: string }[], flawBatches: { id: string; name: string }[]): Lists {
  const missing = (have: Lists["batches"], all: { id: string; name: string }[]) => all.filter((b) => !have.some((h) => h.id === b.id)).map((b) => ({ id: b.id, name: b.name, count: 0 }));
  return { ...lists, batches: [...lists.batches, ...missing(lists.batches, batches)], flawBatches: [...lists.flawBatches, ...missing(lists.flawBatches, flawBatches)] };
}

function pickPackage() {
  const input = document.createElement("input");
  input.type = "file";
  input.accept = ".corr,.flaw";
  input.onchange = () => {
    const file = input.files?.[0];
    if (file) openPackage({ file });
  };
  input.click();
}
