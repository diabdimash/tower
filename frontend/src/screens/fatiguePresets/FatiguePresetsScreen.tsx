// Settings · Fatigue presets (laid out as the corrosion presets): every fatigue
// preset as a card in a column a environment (what picks BS7910's Paris law: marine at −850 or −1100
// mV, marine free corrosion, air), with its pipe, yield and water depth, how many values it sets, and
// how many flaws were last filled from it and how many of those differ now. Clicking one opens it
// beside the cards to edit or delete (?id= keeps it in the address). A new preset copies another's
// values (?from=) or starts empty in a column's environment (?env=); a preset's flaws open in the
// flaw list.
import { Plus, Search, X } from "lucide-react";
import { useMemo, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { fetchFatiguePresetsOverview, type FatiguePresetUse } from "@/api/client";
import { Button } from "@/components/ui/button";
import { leaveTo } from "@/lib/leaving";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { SettingsShell } from "../settings/SettingsShell";
import { FatiguePresetPanel } from "./FatiguePresetPanel";
import { copyOf, ENVIRONMENTS, environmentOf, formOf } from "./presetForm";

const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
const num = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 2 });

export function FatiguePresetsScreen() {
  const overview = useApi(fetchFatiguePresetsOverview);
  const [location, navigate] = useLocation();
  const params = new URLSearchParams(useSearch());
  const openId = params.get("id");
  const fromId = params.get("from") ?? "";
  const envKey = params.get("env") ?? "";
  const [find, setFind] = useState("");
  const [notice, setNotice] = useState<string | null>(null);
  const [stamp, setStamp] = useState(0);
  const show = (query: string | null) => navigate(`${location}${query ? `?${query}` : ""}`, { replace: true });
  const open = (query: string | null) => void leaveTo((to) => show(to || null), query ?? "");   // the open panel asks first if it has changes not saved
  const openNew = (from: string, env: string) => open(new URLSearchParams({ id: "new", ...(from ? { from } : {}), ...(env ? { env } : {}) }).toString());

  const all = overview.state === "ready" ? overview.value : [];
  const columns = useMemo(() => {
    const words = find.toLowerCase().split(/\s+/).filter(Boolean);
    const kept = all
      .filter((u) => words.every((w) => `${u.preset.name} ${u.preset.description ?? ""}`.toLowerCase().includes(w)))
      .sort((a, b) => a.preset.name.localeCompare(b.preset.name, undefined, { numeric: true }));
    const cols = ENVIRONMENTS.map((e) => ({ key: e.key, label: e.label, uses: kept.filter((u) => environmentOf(u.preset.inputs) === e.key) }));
    const loose = kept.filter((u) => environmentOf(u.preset.inputs) === "");
    return loose.length ? [...cols, { key: "", label: "Environment not set", uses: loose }] : cols;
  }, [all, find]);
  const chosen = openId && openId !== "new" ? (all.find((u) => u.preset.id === openId) ?? null) : null;
  const copied = all.find((u) => u.preset.id === fromId) ?? null;

  const done = (text: string, id: string | null) => {
    setNotice(text);
    setStamp((n) => n + 1);
    overview.reload();
    show(id ? `id=${id}` : null);
  };

  return (
    <SettingsShell
      page="fatigue-presets"
      count={overview.state === "ready" ? all.length : undefined}
      stamp={stamp}
      actions={
        <Button size="sm" onClick={() => openNew(fromId || (all[0]?.preset.id ?? ""), "")} disabled={overview.state !== "ready"}>
          <Plus />
          New preset
        </Button>
      }
    >
      <div className="flex min-w-0 flex-1 flex-col">
        <div className="flex h-10 shrink-0 items-center gap-2 border-b bg-surface px-4">
          <b className="shrink-0 text-[13px] font-semibold">Environments</b>
          <span className="truncate text-xs text-muted-foreground">· a preset fills a flaw's pipe, materials and loads; with a water depth, its histogram too</span>
          <span className="flex-1" />
          <label className="flex h-7 w-48 shrink-0 items-center gap-2 rounded-[4px] border bg-surface px-2 text-muted-foreground focus-within:border-ring [&_svg]:size-3.5">
            <Search />
            <input aria-label="Find a fatigue preset" value={find} onChange={(e) => setFind(e.target.value)} placeholder="Find a preset" className="min-w-0 flex-1 bg-transparent text-foreground outline-none" />
          </label>
        </div>
        {notice && (
          <p role="status" className="flex items-center gap-2 border-b bg-ok-soft px-4 py-1.5 text-[13px]">
            {notice}
            <Button variant="ghost" size="icon" className="ml-auto size-6" title="Dismiss" onClick={() => setNotice(null)}>
              <X />
            </Button>
          </p>
        )}
        {overview.state === "loading" && <p className="p-4 text-muted-foreground">Loading…</p>}
        {overview.state === "failed" && <p className="p-4 text-destructive">Couldn't load the fatigue presets: {overview.error.message}</p>}
        {overview.state === "ready" && (
          <div className="grid items-start gap-3 overflow-x-auto p-4" style={{ gridTemplateColumns: `repeat(${columns.length}, minmax(11rem, 1fr))` }}>
            {columns.map((c) => (
              <section key={c.key} aria-label={c.label} className="flex min-w-0 flex-col gap-2">
                <p className="flex items-baseline gap-1.5 px-0.5 text-[13px]">
                  <span className="truncate font-medium">{c.label}</span>
                  <span className="font-mono text-xs text-muted-foreground">{c.uses.length}</span>
                </p>
                {c.uses.map((u) => (
                  <PresetCard key={u.preset.id} use={u} selected={chosen?.preset.id === u.preset.id} onOpen={() => open(`id=${u.preset.id}`)} />
                ))}
                {c.key && (
                  <button
                    type="button"
                    onClick={() => openNew("", c.key)}
                    className="flex h-12 items-center justify-center gap-1.5 rounded-md border border-dashed text-[13px] text-muted-foreground hover:border-link hover:text-link"
                    title={`A new preset in ${c.label}`}
                  >
                    <Plus className="size-3.5" />
                    Add
                  </button>
                )}
              </section>
            ))}
          </div>
        )}
      </div>

      {overview.state === "ready" && (openId === "new" || chosen) && (
        <FatiguePresetPanel
          key={`${openId}-${fromId}-${envKey}`}
          start={chosen ? formOf(chosen.preset) : copyOf(copied?.preset ?? null, envKey)}
          editing={chosen ?? undefined}
          presets={all}
          copiedFrom={copied}
          onCopyFrom={(id) => openNew(id, envKey)}
          onClose={() => show(null)}
          onSaved={(p, text) => done(text, p.id)}
          onDeleted={(text) => done(text, null)}
          onShowFlaws={(id) => void leaveTo(navigate, `/flaws?preset=${id}`)}
        />
      )}
    </SettingsShell>
  );
}

/** One preset: its name and description, its pipe and yield, its water depth, and its flaws. */
function PresetCard({ use: u, selected, onOpen }: { use: FatiguePresetUse; selected: boolean; onOpen: () => void }) {
  const ins = u.preset.inputs as Record<string, unknown>;
  const n = (k: string) => (typeof ins[k] === "number" ? (ins[k] as number) : null);
  const od = n("outer_diameter_mm");
  const wall = n("wall_thickness_mm");
  const yieldMpa = n("pp_yield_mpa");
  const values = Object.keys(ins).length;
  return (
    <button
      type="button"
      aria-pressed={selected}
      onClick={onOpen}
      title={u.preset.description ?? u.preset.name}
      className={cn("flex min-w-0 flex-col gap-1 rounded-md border bg-surface px-3 py-2.5 text-left hover:border-line-strong", selected && "border-link ring-1 ring-link/40")}
    >
      <span className="truncate text-[13px] font-semibold">{u.preset.name}</span>
      <span className="font-mono text-[13px] tabular-nums">
        {od != null && wall != null ? (
          <>
            {num.format(od)} × {num.format(wall)} <span className="text-[11px] text-muted-foreground">mm</span>
          </>
        ) : (
          <span className="text-muted-foreground">pipe: the flaw's</span>
        )}
      </span>
      <span className="truncate text-xs text-ink-2">
        {[yieldMpa != null ? `σy ${num.format(yieldMpa)} MPa` : null, u.preset.water_depth_ft != null ? `${depthFormat.format(u.preset.water_depth_ft)} ft` : null].filter(Boolean).join(" · ") || "–"}
      </span>
      <span className="truncate text-xs text-muted-foreground">
        {values} value{values === 1 ? "" : "s"} · {u.flaws ? `${u.flaws} flaw${u.flaws === 1 ? "" : "s"}` : "no flaws yet"}
        {u.differ > 0 && <span className="text-rl-amber"> · {u.differ} differ</span>}
        {u.from_v1 && " · v1"}
      </span>
    </button>
  );
}
