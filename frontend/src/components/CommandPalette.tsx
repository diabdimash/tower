// Ctrl+K (or ⌘K) anywhere: type to find a scan or a screen, arrows to choose,
// Enter to go. Going asks the open screen first, as its own buttons do
// (lib/leaving.ts), so edits are flushed and conflicts confirmed.
import { CornerDownLeft, Search } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useLocation } from "wouter";

import { api, data, fetchBatches, fetchLatestAssessmentStates } from "@/api/client";
import { leaveTo } from "@/lib/leaving";
import { entriesFor, narrow, type Entry, type PaletteBatch, type PaletteScan } from "@/lib/palette";
import { cn } from "@/lib/utils";

/** Open the palette from elsewhere (the sidebar's search). */
export function openPalette(): void {
  window.dispatchEvent(new Event("tower:palette"));
}

export function CommandPalette() {
  const [open, setOpen] = useState(false);
  const [location, navigate] = useLocation();
  const [scans, setScans] = useState<PaletteScan[] | null>(null);
  const [batches, setBatches] = useState<PaletteBatch[]>([]);
  const [failed, setFailed] = useState(false);
  const [query, setQuery] = useState("");
  const [at, setAt] = useState(0);
  const list = useRef<HTMLUListElement>(null);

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

  // The scans as they are now, each time it opens
  useEffect(() => {
    if (!open) return;
    setQuery("");
    setAt(0);
    setFailed(false);
    let current = true;
    Promise.all([data(api.GET("/api/scans")), fetchLatestAssessmentStates(), fetchBatches()]).then(
      ([list, states, batchList]) => {
        if (!current) return;
        const names = new Map(batchList.map((b) => [b.id, b.name]));
        setBatches(batchList);
        setScans(
          list.map((s) => ({
            id: s.id, name: s.name, n_rows: s.n_rows, n_cols: s.n_cols, assessed: s.id in states,
            lowest_remaining_life_years: states[s.id]?.lowest_remaining_life_years ?? null, stale: states[s.id]?.stale ?? false,
            batch_name: s.batch_id ? (names.get(s.batch_id) ?? null) : null,
          })),
        );
      },
      () => current && setFailed(true),
    );
    return () => {
      current = false;
    };
  }, [open]);

  const shown = useMemo(() => narrow(entriesFor(scans ?? [], location, batches), query), [scans, location, batches, query]);
  const chosen = Math.min(at, Math.max(0, shown.length - 1));

  useEffect(() => {
    list.current?.querySelector(`[data-at="${chosen}"]`)?.scrollIntoView({ block: "nearest" });
  }, [chosen]);

  const go = useCallback(
    (entry: Entry | undefined) => {
      if (!entry) return;
      setOpen(false);
      void leaveTo(navigate, entry.to);
    },
    [navigate],
  );

  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-black/25 px-4 pt-[12vh]" onMouseDown={() => setOpen(false)}>
      <div
        role="dialog"
        aria-label="Go to a scan or screen"
        className="flex max-h-[70vh] w-full max-w-xl flex-col overflow-hidden rounded-xl border bg-surface shadow-2xl"
        onMouseDown={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-2 border-b px-3">
          <Search className="size-4 shrink-0 text-muted-foreground" />
          <input
            autoFocus
            value={query}
            placeholder="Find a scan, batch or screen…"
            aria-label="Find a scan or screen"
            aria-controls="palette-list"
            aria-activedescendant={shown[chosen] ? `palette-${shown[chosen].id}` : undefined}
            className="h-11 min-w-0 flex-1 bg-transparent text-sm outline-none placeholder:text-muted-foreground"
            onChange={(e) => {
              setQuery(e.target.value);
              setAt(0);
            }}
            onKeyDown={(e) => {
              if (e.key === "ArrowDown") setAt(Math.min(chosen + 1, shown.length - 1));
              else if (e.key === "ArrowUp") setAt(Math.max(chosen - 1, 0));
              else if (e.key === "Enter") go(shown[chosen]);
              else if (e.key === "Escape") setOpen(false);
              else return;
              e.preventDefault();
            }}
          />
          <kbd className="rounded border px-1.5 text-[11px] text-muted-foreground">Esc</kbd>
        </div>
        <ul ref={list} id="palette-list" role="listbox" className="min-h-0 flex-1 overflow-auto p-1">
          {failed && <li className="px-3 py-2 text-sm text-destructive">Couldn't list the scans.</li>}
          {!failed && scans === null && <li className="px-3 py-2 text-sm text-muted-foreground">Listing the scans…</li>}
          {scans !== null && shown.length === 0 && <li className="px-3 py-2 text-sm text-muted-foreground">Nothing matches “{query}”.</li>}
          {shown.map((entry, i) => (
            <li key={entry.id} role="presentation">
              {(i === 0 || shown[i - 1]?.group !== entry.group) && (
                <p className="px-2 pt-2 pb-1 text-[11px] font-semibold tracking-wide text-muted-foreground uppercase">{entry.group}</p>
              )}
              <div
                id={`palette-${entry.id}`}
                role="option"
                aria-selected={i === chosen}
                data-at={i}
                onMouseMove={() => i !== chosen && setAt(i)}
                onClick={() => go(entry)}
                className={cn("flex cursor-pointer items-center gap-3 rounded-md px-2 py-1.5 text-sm", i === chosen && "bg-accent text-accent-foreground")}
              >
                <span className="min-w-0 truncate">{entry.title}</span>
                {entry.hint && <span className="ml-auto shrink-0 truncate text-xs text-muted-foreground">{entry.hint}</span>}
                {i === chosen && <CornerDownLeft className={cn("size-3.5 shrink-0 text-muted-foreground", !entry.hint && "ml-auto")} />}
              </div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
