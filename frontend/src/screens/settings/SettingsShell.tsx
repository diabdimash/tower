// Settings (M9 slice 8): what belongs to this machine and its data folder rather than to a scan or
// flaw — the data folder, corrosion presets, fatigue presets and histogram sources — each a page with
// the settings' own list down its left. Each page fills the rest: usually a list and, beside it, the
// one chosen.
import { useEffect, useState, type ReactNode } from "react";
import { useLocation } from "wouter";

import { fetchFatiguePresets, fetchHistogramSources, fetchPresets } from "@/api/client";
import { leaveTo } from "@/lib/leaving";
import { cn } from "@/lib/utils";

export type SettingsPage = "data" | "presets" | "fatigue-presets" | "sources";

export const SETTINGS_PATH: Record<SettingsPage, string> = {
  data: "/settings",
  presets: "/settings/presets",
  "fatigue-presets": "/settings/fatigue-presets",
  sources: "/settings/sources",
};

const TITLE: Record<SettingsPage, string> = {
  data: "Data folder",
  presets: "Corrosion presets",
  "fatigue-presets": "Fatigue presets",
  sources: "Histogram sources",
};

type Props = {
  page: SettingsPage;
  count?: ReactNode;      // beside the title: how many, or whose
  actions?: ReactNode;    // the page's buttons, at the right of the header
  children: ReactNode;
  stamp?: number;         // changes when the page saved something, so the list's counts are read again
};

export function SettingsShell({ page, count, actions, children, stamp = 0 }: Props) {
  const [, navigate] = useLocation();
  const counts = useCounts(stamp);
  const item = (to: SettingsPage, label: string, n?: number) => (
    <button
      type="button"
      aria-current={page === to ? "page" : undefined}
      onClick={() => void leaveTo(navigate, SETTINGS_PATH[to])}
      className={cn(
        "flex h-8 items-center gap-2 rounded-[4px] px-2 text-left text-[13px]",
        page === to ? "border bg-surface font-medium shadow-[0_1px_0_var(--border)]" : "text-ink-2 hover:bg-hover",
      )}
    >
      <span className="flex-1 truncate">{label}</span>
      {n !== undefined && <span className="font-mono text-xs text-muted-foreground">{n}</span>}
    </button>
  );
  return (
    <div className="flex min-h-full flex-col">
      <header className="sticky top-0 z-20 flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
        <span className="text-muted-foreground">Settings</span>
        <span className="text-muted-foreground">/</span>
        <b className="font-semibold">{TITLE[page]}</b>
        {count !== undefined && <span className="text-muted-foreground tabular-nums">{count}</span>}
        <span className="flex-1" />
        {actions}
      </header>
      <div className="flex min-h-0 flex-1">
        <nav aria-label="Settings" className="flex w-[200px] shrink-0 flex-col gap-0.5 border-r bg-surface p-2">
          {item("data", "Data folder")}
          <p className="t-label mt-3 mb-1 px-2">Corrosion</p>
          {item("presets", "Presets", counts.presets)}
          <p className="t-label mt-3 mb-1 px-2">Fatigue</p>
          {item("fatigue-presets", "Fatigue presets", counts.fatiguePresets)}
          {item("sources", "Histogram sources", counts.sources)}
        </nav>
        <div className="flex min-w-0 flex-1">{children}</div>
      </div>
    </div>
  );
}

/** How many of each the settings' list says; read again when a page saves something. */
function useCounts(stamp: number): Counts {
  const [counts, setCounts] = useState<Counts>({});
  useEffect(() => {
    let current = true;
    void Promise.allSettled([fetchPresets(), fetchFatiguePresets(), fetchHistogramSources()]).then(([p, f, s]) => {
      const n = (r: PromiseSettledResult<unknown[]>) => (r.status === "fulfilled" ? r.value.length : undefined);
      if (current) setCounts({ presets: n(p), fatiguePresets: n(f), sources: n(s) });
    });
    return () => {
      current = false;
    };
  }, [stamp]);
  return counts;
}

type Counts = { presets?: number; fatiguePresets?: number; sources?: number };
