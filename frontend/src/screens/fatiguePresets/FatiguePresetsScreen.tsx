// Settings · Fatigue presets (M9 slice 8): every fatigue preset, made here or imported from v1, with
// how many values it sets, its water depth, and how many flaws were last filled from it and how many
// of those differ now. Clicking one opens it beside the list to edit or delete (?id= keeps it in the
// address); New preset makes one there; a preset's flaws open in the flaw list.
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
import { formFrom, formOf } from "./presetForm";

const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });

export function FatiguePresetsScreen() {
  const overview = useApi(fetchFatiguePresetsOverview);
  const [location, navigate] = useLocation();
  const openId = new URLSearchParams(useSearch()).get("id");
  const [find, setFind] = useState("");
  const [notice, setNotice] = useState<string | null>(null);
  const [stamp, setStamp] = useState(0);
  const show = (id: string | null) => navigate(`${location}${id ? `?id=${id}` : ""}`, { replace: true });
  const open = (id: string | null) => void leaveTo((to) => show(to || null), id ?? "");   // the open panel asks first if it has changes not saved

  const all = overview.state === "ready" ? overview.value : [];
  const groups = useMemo(() => {
    const words = find.toLowerCase().split(/\s+/).filter(Boolean);
    const kept = all
      .filter((u) => words.every((w) => `${u.preset.name} ${u.preset.description ?? ""}`.toLowerCase().includes(w)))
      .sort((a, b) => a.preset.name.localeCompare(b.preset.name, undefined, { numeric: true }));
    return [
      { title: "Made here", uses: kept.filter((u) => !u.from_v1) },
      { title: "From v1", uses: kept.filter((u) => u.from_v1) },
    ].filter((g) => g.uses.length > 0);
  }, [all, find]);
  const chosen = openId && openId !== "new" ? (all.find((u) => u.preset.id === openId) ?? null) : null;

  const done = (text: string, id: string | null) => {
    setNotice(text);
    setStamp((n) => n + 1);
    overview.reload();
    show(id);
  };

  return (
    <SettingsShell
      page="fatigue-presets"
      count={overview.state === "ready" ? all.length : undefined}
      stamp={stamp}
      actions={
        <Button size="sm" onClick={() => open("new")} disabled={overview.state !== "ready"}>
          <Plus />
          New preset
        </Button>
      }
    >
      <div className="flex min-w-0 flex-1 flex-col">
        <div className="flex h-10 shrink-0 items-center gap-2 border-b bg-surface px-4">
          <span className="truncate text-xs text-muted-foreground">Filling a flaw from a fatigue preset sets the values it holds; with a water depth, it chooses the flaw's histogram too.</span>
          <span className="flex-1" />
          <label className="flex h-7 w-56 shrink-0 items-center gap-2 rounded-[4px] border bg-surface px-2 text-muted-foreground focus-within:border-ring [&_svg]:size-3.5">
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
        {overview.state === "ready" && all.length === 0 && <p className="p-4 text-muted-foreground">No fatigue presets yet. Make one here, or save a flaw's inputs as one.</p>}
        {groups.length > 0 && (
          <table className="w-full table-fixed text-[13px]">
            <colgroup>
              <col />
              <col className="w-[72px]" />
              <col className="w-[104px]" />
              <col className="w-[64px]" />
              <col className="w-[64px]" />
            </colgroup>
            <thead>
              <tr className="border-b">
                <th className="t-label px-3 py-2 text-left">Preset</th>
                <th className="t-label px-2 py-2 text-right">Values</th>
                <th className="t-label px-2 py-2 text-right">Water depth</th>
                <th className="t-label px-2 py-2 text-right" title="Flaws last filled from it">
                  Flaws
                </th>
                <th className="t-label px-3 py-2 text-right" title="Of those, how many differ from it now">
                  Differ
                </th>
              </tr>
            </thead>
            {groups.map((g) => (
              <tbody key={g.title}>
                <tr className="border-b bg-muted">
                  <td colSpan={5} className="px-3 py-1.5">
                    <b className="font-semibold">{g.title}</b> <span className="font-mono text-xs text-muted-foreground">{g.uses.length}</span>
                  </td>
                </tr>
                {g.uses.map((u: FatiguePresetUse) => (
                  <tr
                    key={u.preset.id}
                    aria-selected={chosen?.preset.id === u.preset.id}
                    onClick={() => open(u.preset.id)}
                    className={cn("cursor-pointer border-b hover:bg-muted", chosen?.preset.id === u.preset.id && "bg-link-soft hover:bg-link-soft")}
                  >
                    <td className="truncate px-3 py-1.5" title={u.preset.description ?? u.preset.name}>
                      <span className="font-medium">{u.preset.name}</span>
                      {u.preset.description && <span className="ml-2 text-xs text-muted-foreground">{u.preset.description}</span>}
                    </td>
                    <td className="px-2 py-1.5 text-right font-mono tabular-nums">{Object.keys(u.preset.inputs).length}</td>
                    <td className="px-2 py-1.5 text-right font-mono tabular-nums">{u.preset.water_depth_ft == null ? "–" : `${depthFormat.format(u.preset.water_depth_ft)} ft`}</td>
                    <td className="px-2 py-1.5 text-right font-mono tabular-nums">{u.flaws}</td>
                    <td className={cn("px-3 py-1.5 text-right font-mono tabular-nums", u.differ ? "text-rl-amber" : "text-muted-foreground")}>{u.differ || "–"}</td>
                  </tr>
                ))}
              </tbody>
            ))}
          </table>
        )}
      </div>

      {overview.state === "ready" && (openId === "new" || chosen) && (
        <FatiguePresetPanel
          key={openId}
          start={chosen ? formOf(chosen.preset) : formFrom({})}
          editing={chosen ?? undefined}
          onClose={() => show(null)}
          onSaved={(p, text) => done(text, p.id)}
          onDeleted={(text) => done(text, null)}
          onShowFlaws={(id) => void leaveTo(navigate, `/flaws?preset=${id}`)}
        />
      )}
    </SettingsShell>
  );
}
