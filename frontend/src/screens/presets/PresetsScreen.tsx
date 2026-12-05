// Settings · Corrosion presets (M9 slice 8): every preset, grouped by where it came from (made here;
// imported from v1 under a riser model; migrated from v1's own sessions, folded, since no riser model
// offers them), with what each is offered under, how many values it sets, how many scans were filled
// from it and how many of those differ now. Clicking one opens it beside the list to edit or delete
// (?id= keeps it in the address); New preset makes one there.
import { ChevronDown, ChevronRight, Plus, Search, X } from "lucide-react";
import { useMemo, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { fetchPresetsOverview, type PresetUse } from "@/api/client";
import { Button } from "@/components/ui/button";
import { leaveTo } from "@/lib/leaving";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { SettingsShell } from "../settings/SettingsShell";
import { PresetPanel } from "./PresetPanel";
import { formFrom, formOf } from "./presetForm";

type Group = { key: string; title: string; note?: string; folded: boolean; uses: PresetUse[] };

export function PresetsScreen() {
  const overview = useApi(fetchPresetsOverview);
  const [location, navigate] = useLocation();
  const openId = new URLSearchParams(useSearch()).get("id");
  const [find, setFind] = useState("");
  const [notice, setNotice] = useState<string | null>(null);
  const [stamp, setStamp] = useState(0);
  const [flipped, setFlipped] = useState<Set<string>>(new Set());   // groups folded or unfolded from how they start
  const show = (id: string | null) => navigate(`${location}${id ? `?id=${id}` : ""}`, { replace: true });
  const open = (id: string | null) => void leaveTo((to) => show(to || null), id ?? "");   // the open panel asks first if it has changes not saved

  const all = overview.state === "ready" ? overview.value.presets : [];
  const models = useMemo(() => [...new Set(all.map((u) => u.preset.manufacturer).filter((m): m is string => !!m))].sort(), [all]);
  const groups = useMemo(() => groupsOf(all, find), [all, find]);
  const chosen = openId && openId !== "new" ? (all.find((u) => u.preset.id === openId) ?? null) : null;

  const done = (text: string, id: string | null) => {
    setNotice(text);
    setStamp((n) => n + 1);
    overview.reload();
    show(id);
  };

  return (
    <SettingsShell
      page="presets"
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
          <span className="font-medium">Grouped by where it came from</span>
          <span className="text-muted-foreground">·</span>
          <span className="font-mono text-xs text-muted-foreground">{all.length}</span>
          <span className="flex-1" />
          <label className="flex h-7 w-56 items-center gap-2 rounded-[4px] border bg-surface px-2 text-muted-foreground focus-within:border-ring [&_svg]:size-3.5">
            <Search />
            <input aria-label="Find a preset" value={find} onChange={(e) => setFind(e.target.value)} placeholder="Find a preset" className="min-w-0 flex-1 bg-transparent text-foreground outline-none" />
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
        {overview.state === "failed" && <p className="p-4 text-destructive">Couldn't load the presets: {overview.error.message}</p>}
        {overview.state === "ready" && all.length === 0 && <p className="p-4 text-muted-foreground">No presets yet. Make one here, or save a scan's inputs as one.</p>}
        {groups.length > 0 && (
          <table className="w-full table-fixed text-[13px]">
            <colgroup>
              <col />
              <col className="w-[130px]" />
              <col className="w-[96px]" />
              <col className="w-[72px]" />
              <col className="w-[64px]" />
              <col className="w-[64px]" />
            </colgroup>
            <thead>
              <tr className="border-b">
                <th className="t-label px-3 py-2 text-left">Preset</th>
                <th className="t-label px-2 py-2 text-left">Pipe type</th>
                <th className="t-label px-2 py-2 text-left">Joint</th>
                <th className="t-label px-2 py-2 text-right" title="How many inputs it sets">
                  Values
                </th>
                <th className="t-label px-2 py-2 text-right" title="Scans last filled from it">
                  Scans
                </th>
                <th className="t-label px-3 py-2 text-right" title="Of those, how many differ from it now">
                  Differ
                </th>
              </tr>
            </thead>
            {groups.map((g) => {
              const shown = (!g.folded || find.trim() !== "") !== flipped.has(g.key);
              return (
                <tbody key={g.key}>
                  <tr className="border-b bg-muted">
                    <td colSpan={6} className="px-3 py-1.5">
                      <button
                        type="button"
                        aria-expanded={shown}
                        onClick={() => setFlipped((u) => new Set(u.has(g.key) ? [...u].filter((k) => k !== g.key) : [...u, g.key]))}
                        className="flex items-center gap-1.5 [&_svg]:size-3.5"
                      >
                        {shown ? <ChevronDown className="text-muted-foreground" /> : <ChevronRight className="text-muted-foreground" />}
                        <b className="font-semibold">{g.title}</b>
                        <span className="font-mono text-xs text-muted-foreground">{g.uses.length}</span>
                        {g.note && <span className="ml-2 text-xs text-muted-foreground">{g.note}</span>}
                      </button>
                    </td>
                  </tr>
                  {shown &&
                    g.uses.map((u) => (
                      <tr
                        key={u.preset.id}
                        aria-selected={chosen?.preset.id === u.preset.id}
                        onClick={() => open(u.preset.id)}
                        className={cn("cursor-pointer border-b hover:bg-muted", chosen?.preset.id === u.preset.id && "bg-link-soft hover:bg-link-soft")}
                      >
                        <td className="truncate px-3 py-1.5 font-medium" title={u.preset.description ?? u.preset.name}>
                          {u.preset.name}
                        </td>
                        <td className="truncate px-2 py-1.5 text-ink-2">{u.preset.pipe_type ?? "–"}</td>
                        <td className="truncate px-2 py-1.5 text-ink-2">{u.preset.joint_type ?? "–"}</td>
                        <td className="px-2 py-1.5 text-right font-mono tabular-nums">{Object.keys(u.preset.inputs).length}</td>
                        <td className="px-2 py-1.5 text-right font-mono tabular-nums">{u.scans}</td>
                        <td className={cn("px-3 py-1.5 text-right font-mono tabular-nums", u.differ ? "text-rl-amber" : "text-muted-foreground")}>{u.differ || "–"}</td>
                      </tr>
                    ))}
                </tbody>
              );
            })}
          </table>
        )}
      </div>

      {overview.state === "ready" && (openId === "new" || chosen) && (
        <PresetPanel
          key={openId}
          start={chosen ? formOf(chosen.preset) : formFrom({})}
          editing={chosen ?? undefined}
          pipeTypes={overview.value.pipe_types}
          models={models}
          onClose={() => show(null)}
          onSaved={(p, text) => done(text, p.id)}
          onDeleted={(text) => done(text, null)}
        />
      )}
    </SettingsShell>
  );
}

/** Made here, then v1's riser model presets, then v1's migrated sessions (folded): each by name, found by typed words. */
function groupsOf(all: PresetUse[], find: string): Group[] {
  const words = find.toLowerCase().split(/\s+/).filter(Boolean);
  const kept = all
    .filter((u) => words.every((w) => `${u.preset.name} ${u.preset.manufacturer ?? ""} ${u.preset.pipe_type ?? ""} ${u.preset.joint_type ?? ""}`.toLowerCase().includes(w)))
    .sort((a, b) => a.preset.name.localeCompare(b.preset.name, undefined, { numeric: true }));
  const groups: Group[] = [
    { key: "here", title: "Made here", folded: false, uses: kept.filter((u) => !u.from_v1) },
    { key: "v1", title: "Riser models, from v1", folded: false, uses: kept.filter((u) => u.from_v1 && u.preset.manufacturer) },
    {
      key: "migrated",
      title: "Migrated from v1 sessions",
      note: "no riser model, so no scan is offered them",
      folded: true,
      uses: kept.filter((u) => u.from_v1 && !u.preset.manufacturer),
    },
  ];
  return groups.filter((g) => g.uses.length > 0);
}
