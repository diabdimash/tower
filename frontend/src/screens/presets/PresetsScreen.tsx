// Settings · Corrosion presets: a grid of riser model (rows) by pipe configuration (columns: main tube
// Slick and Buoyant, choke/kill, booster, and any other a preset has), as v1 offered them - each cell a
// preset with its key values and how many scans use it, an empty cell a click from a new one copied
// from its neighbour. Presets without a riser model (v1's migrated sessions) are listed under the grid.
// Clicking one opens it beside the grid (?id= keeps it in the address); New preset copies the open one.
import { ChevronDown, ChevronRight, Download, Plus, Search, X } from "lucide-react";
import { useMemo, useState } from "react";
import { useLocation, useSearch } from "wouter";

import { addRiserPresets, fetchPresetsOverview, type PresetUse } from "@/api/client";
import { PipeChip } from "@/components/PipeChip";
import { Button } from "@/components/ui/button";
import { leaveTo } from "@/lib/leaving";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { SettingsShell } from "../settings/SettingsShell";
import { PresetPanel } from "./PresetPanel";
import { copyOf, formOf } from "./presetForm";
import { errorText } from "@/lib/errors";

const RISER_MODELS = ["FT-H", "HMF", "MR-6"];   // v1's, shipped (backend.domain.riser_presets)
const PIPE_ORDER = ["Main Tube", "Choke/Kill Line", "Booster Line"];
const JOINT_ORDER = ["Slick", "Buoyant"];
type Config = { pipe: string; joint: string };
const configKey = (c: Config) => `${c.pipe}|${c.joint}`;
const num = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });

export function PresetsScreen() {
  const overview = useApi(fetchPresetsOverview);
  const [location, navigate] = useLocation();
  const search = new URLSearchParams(useSearch());
  const openId = search.get("id");
  const [find, setFind] = useState("");
  const [notice, setNotice] = useState<string | null>(null);
  const [stamp, setStamp] = useState(0);
  const [othersOpen, setOthersOpen] = useState(false);
  const [adding, setAdding] = useState(false);
  const show = (query: string | null) => navigate(`${location}${query ? `?${query}` : ""}`, { replace: true });
  const open = (query: string | null) => void leaveTo((to) => show(to || null), query ?? "");   // the open panel asks first if it has changes not saved

  const all = overview.state === "ready" ? overview.value.presets : [];
  const words = find.toLowerCase().split(/\s+/).filter(Boolean);
  const found = (u: PresetUse) => words.every((w) => `${u.preset.name} ${u.preset.manufacturer ?? ""} ${u.preset.pipe_type ?? ""} ${u.preset.joint_type ?? ""}`.toLowerCase().includes(w));
  const modelled = useMemo(() => all.filter((u) => u.preset.manufacturer && u.preset.pipe_type), [all]);
  const configs = useMemo(() => configsOf(modelled), [modelled]);
  const models = useMemo(() => [...new Set(modelled.map((u) => u.preset.manufacturer!))].sort((a, b) => a.localeCompare(b, undefined, { numeric: true })), [modelled]);
  const shownModels = models.filter((m) => !words.length || modelled.some((u) => u.preset.manufacturer === m && found(u)));
  const others = all.filter((u) => !(u.preset.manufacturer && u.preset.pipe_type) && found(u));
  const missing = 12 - modelled.filter((u) => RISER_MODELS.includes(u.preset.manufacturer!)).length;

  const chosen = openId && openId !== "new" ? (all.find((u) => u.preset.id === openId) ?? null) : null;
  const making = openId === "new";
  const fromId = search.get("from");
  const copied = making ? (all.find((u) => u.preset.id === fromId) ?? null) : null;
  const offering = { manufacturer: search.get("model") ?? undefined, pipeType: search.get("pipe") ?? undefined, jointType: search.get("joint") ?? undefined };

  const done = (text: string, id: string | null) => {
    setNotice(text);
    setStamp((n) => n + 1);
    overview.reload();
    show(id ? `id=${id}` : null);
  };

  async function addV1() {
    setAdding(true);
    try {
      const added = await addRiserPresets();
      done(added.length ? `Added ${added.length} of v1's riser presets.` : "v1's riser presets are all here.", null);
    } catch (e) {
      setNotice(`Not added: ${errorText(e)}`);
    } finally {
      setAdding(false);
    }
  }

  /** A new preset: copied from the open one, or from the same pipe configuration under another model. */
  function makeNew(at?: { model: string; config: Config }) {
    const like = at ? modelled.find((u) => u.preset.pipe_type === at.config.pipe && (u.preset.joint_type ?? "") === at.config.joint) : (chosen ?? modelled[0]);
    const q = new URLSearchParams({ id: "new" });
    if (like) q.set("from", like.preset.id);
    if (!at) q.set("model", "");   // its values copied, the riser model is typed: never a second preset by the same name
    if (at) {
      q.set("model", at.model);
      q.set("pipe", at.config.pipe);
      if (at.config.joint) q.set("joint", at.config.joint);
    }
    open(q.toString());
  }

  return (
    <SettingsShell
      page="presets"
      count={overview.state === "ready" ? all.length : undefined}
      stamp={stamp}
      actions={
        <Button size="sm" onClick={() => makeNew()} disabled={overview.state !== "ready"}>
          <Plus />
          New preset
        </Button>
      }
    >
      <div className="flex min-w-0 flex-1 flex-col">
        <div className="flex h-10 shrink-0 items-center gap-2 border-b bg-surface px-4">
          <span className="font-medium">Riser models</span>
          <span className="font-mono text-xs text-muted-foreground">{models.length}</span>
          <span className="truncate text-[13px] text-muted-foreground">· a preset fills a scan's pipe, material and loads</span>
          <span className="flex-1" />
          {overview.state === "ready" && missing > 0 && (
            <Button variant="outline" size="sm" onClick={() => void addV1()} disabled={adding} title="FT-H, HMF and MR-6: main tube (Slick, Buoyant), choke/kill and booster, with v1's values">
              <Download />
              {missing === 12 ? "Add v1's riser presets" : `Add v1's missing ${missing}`}
            </Button>
          )}
          <label className="flex h-7 w-48 shrink-0 items-center gap-2 rounded-[4px] border bg-surface px-2 text-muted-foreground focus-within:border-ring [&_svg]:size-3.5">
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

        <div className="min-h-0 flex-1 overflow-auto p-4">
          {overview.state === "ready" && all.length === 0 && (
            <div className="mx-auto mt-10 max-w-md rounded-lg border bg-surface p-6 text-center">
              <p className="text-[15px] font-semibold">No presets yet</p>
              <p className="mt-1 text-[13px] text-muted-foreground">Start from v1's riser presets: FT-H, HMF and MR-6, each with a main tube (Slick and Buoyant), choke/kill and booster line.</p>
              <Button className="mt-4" onClick={() => void addV1()} disabled={adding}>
                <Download />
                Add v1's 12 riser presets
              </Button>
            </div>
          )}

          {shownModels.length > 0 && (
            <div className="grid gap-2" style={{ gridTemplateColumns: `5.5rem repeat(${configs.length}, minmax(8rem, 1fr))` }}>
              <span />
              {configs.map((c) => (
                <div key={configKey(c)} className="flex min-w-0 items-end gap-1.5 px-1 pb-0.5">
                  <PipeChip pipeType={c.pipe} />
                  <span className="flex min-w-0 flex-col leading-tight">
                    <span className="truncate text-[11px] text-muted-foreground">{c.joint || " "}</span>
                    <span className="truncate text-[13px] font-medium" title={c.pipe}>
                      {c.pipe.replace(" Line", "")}
                    </span>
                  </span>
                </div>
              ))}
              {shownModels.map((model) => {
                const ofModel = modelled.filter((u) => u.preset.manufacturer === model);
                const used = ofModel.reduce((n, u) => n + u.scans, 0);
                return [
                  <div key={model} className="flex flex-col justify-center border-r pr-2">
                    <span className="text-[15px] font-semibold">{model}</span>
                    <span className="text-xs text-muted-foreground">{used ? `${used} scan${used === 1 ? "" : "s"}` : "unused"}</span>
                  </div>,
                  ...configs.map((c) => {
                    const here = ofModel.filter((u) => u.preset.pipe_type === c.pipe && (u.preset.joint_type ?? "") === c.joint);
                    return here.length ? (
                      <div key={`${model}|${configKey(c)}`} className="grid gap-1">
                        {here.map((u) => (
                          <Cell key={u.preset.id} use={u} chosen={chosen?.preset.id === u.preset.id} faded={words.length > 0 && !found(u)} onOpen={() => open(`id=${u.preset.id}`)} />
                        ))}
                      </div>
                    ) : (
                      <button
                        key={`${model}|${configKey(c)}`}
                        type="button"
                        onClick={() => makeNew({ model, config: c })}
                        title={`Make ${model}'s ${c.pipe}${c.joint ? ` (${c.joint})` : ""} preset, copied from another model's`}
                        className="grid min-h-[5.25rem] place-items-center rounded-md border border-dashed text-xs text-muted-foreground hover:border-link hover:bg-link-soft hover:text-link"
                      >
                        <span className="inline-flex items-center gap-1">
                          <Plus className="size-3.5" />
                          Add
                        </span>
                      </button>
                    );
                  }),
                ];
              })}
            </div>
          )}

          {others.length > 0 && (
            <section className="mt-6">
              <button type="button" aria-expanded={othersOpen} onClick={() => setOthersOpen((o) => !o)} className="flex items-center gap-1.5 [&_svg]:size-3.5">
                {othersOpen || words.length ? <ChevronDown className="text-muted-foreground" /> : <ChevronRight className="text-muted-foreground" />}
                <b className="text-[13px] font-semibold">Without a riser model</b>
                <span className="font-mono text-xs text-muted-foreground">{others.length}</span>
                <span className="ml-2 text-xs text-muted-foreground">v1's migrated sessions: no scan is offered them; give one a riser model to place it in the grid</span>
              </button>
              {(othersOpen || words.length > 0) && (
                <ul className="mt-2 divide-y rounded-md border bg-surface">
                  {others.map((u) => (
                    <li key={u.preset.id}>
                      <button type="button" onClick={() => open(`id=${u.preset.id}`)} className={cn("flex w-full items-center gap-3 px-3 py-1.5 text-left text-[13px] hover:bg-muted", chosen?.preset.id === u.preset.id && "bg-link-soft")}>
                        <span className="min-w-0 flex-1 truncate font-medium">{u.preset.name}</span>
                        <span className="text-muted-foreground">{Object.keys(u.preset.inputs).length} values</span>
                        <span className="w-16 text-right text-muted-foreground tabular-nums">{u.scans ? `${u.scans} scans` : "unused"}</span>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          )}
        </div>
      </div>

      {overview.state === "ready" && (making || chosen) && (
        <PresetPanel
          key={making ? `new-${fromId}-${offering.manufacturer}-${offering.pipeType}-${offering.jointType}` : openId}
          start={chosen ? formOf(chosen.preset) : copyOf(copied?.preset ?? null, offering)}
          copiedFrom={copied}
          presets={all}
          editing={chosen ?? undefined}
          pipeTypes={overview.value.pipe_types}
          models={models}
          onCopyFrom={(id) => {
            const q = new URLSearchParams(search);
            q.set("from", id);
            show(q.toString());
          }}
          onClose={() => show(null)}
          onSaved={(p, text) => done(text, p.id)}
          onDeleted={(text) => done(text, null)}
        />
      )}
    </SettingsShell>
  );
}

/** One preset in the grid: its size, its bottom von Mises pressure, and its scans. */
function Cell({ use, chosen, faded, onOpen }: { use: PresetUse; chosen: boolean; faded: boolean; onOpen: () => void }) {
  const i = use.preset.inputs as Record<string, unknown>;
  const n = (k: string) => (typeof i[k] === "number" ? num.format(i[k] as number) : "–");
  return (
    <button
      type="button"
      onClick={onOpen}
      aria-pressed={chosen}
      title={use.preset.name}
      className={cn(
        "flex min-h-[5.25rem] flex-col items-start gap-1 rounded-md border bg-surface p-2.5 text-left shadow-[0_1px_0_var(--border)] hover:border-link/60",
        chosen && "border-link bg-link-soft ring-1 ring-link",
        faded && "opacity-40",
      )}
    >
      <span className="font-mono text-[13px] font-semibold whitespace-nowrap tabular-nums">
        {n("external_diameter_in")} × {n("nominal_wall_in")} <span className="text-[11px] font-normal text-muted-foreground">in</span>
      </span>
      <span className="text-[11px] text-muted-foreground tabular-nums">
        VM bottom <span className="text-foreground">{n("von_mises_bottom_pressure_psi")}</span> psi
      </span>
      <span className={cn("mt-auto text-[11px] tabular-nums", use.differ ? "text-rl-amber" : "text-muted-foreground")}>
        {use.scans ? `${use.scans} scan${use.scans === 1 ? "" : "s"}${use.differ ? ` · ${use.differ} differ` : ""}` : "No scans yet"}
      </span>
    </button>
  );
}

/** The pipe configurations the presets have, v1's four always, in v1's order (main tube Slick, Buoyant; choke/kill; booster). */
function configsOf(uses: PresetUse[]): Config[] {
  const seen = new Map<string, Config>();
  const add = (c: Config) => seen.set(configKey(c), c);
  add({ pipe: "Main Tube", joint: "Slick" });
  add({ pipe: "Main Tube", joint: "Buoyant" });
  add({ pipe: "Choke/Kill Line", joint: "" });
  add({ pipe: "Booster Line", joint: "" });
  for (const u of uses) add({ pipe: u.preset.pipe_type!, joint: u.preset.joint_type ?? "" });
  const rank = (list: string[], v: string) => (list.includes(v) ? list.indexOf(v) : v ? list.length : list.length + 1);
  return [...seen.values()].sort((a, b) => rank(PIPE_ORDER, a.pipe) - rank(PIPE_ORDER, b.pipe) || a.pipe.localeCompare(b.pipe) || rank(JOINT_ORDER, a.joint) - rank(JOINT_ORDER, b.joint));
}
