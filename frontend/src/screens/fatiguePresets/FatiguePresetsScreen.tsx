// Every fatigue preset (/fatigue-presets), with what it holds, its water depth,
// and how many flaws were last filled from it (and how many of those differ
// from it now), opening the flaw list on those flaws. A row opens the preset to
// edit or delete; "New preset" makes one from v2's defaults.
import { Plus, Search, X } from "lucide-react";
import { useMemo, useState } from "react";
import { useLocation } from "wouter";

import { fetchFatiguePresetsOverview, type FatiguePresetUse } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useApi } from "@/lib/use-api";

import { PresetDialog } from "./PresetDialog";
import { formFrom, formOf } from "./presetForm";

const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });

export function FatiguePresetsScreen() {
  const overview = useApi(fetchFatiguePresetsOverview);
  const [, navigate] = useLocation();
  const [find, setFind] = useState("");
  const [open, setOpen] = useState<FatiguePresetUse | "new" | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const all = overview.state === "ready" ? overview.value : [];
  const shown = useMemo(() => {
    const words = find.toLowerCase().split(/\s+/).filter(Boolean);
    return all
      .filter((u) => words.every((w) => `${u.preset.name} ${u.preset.description ?? ""}`.toLowerCase().includes(w)))
      .sort((a, b) => a.preset.name.localeCompare(b.preset.name, undefined, { numeric: true }));
  }, [all, find]);

  const done = (text: string) => {
    setOpen(null);
    setNotice(text);
    overview.reload();
  };

  return (
    <div className="mx-auto flex min-h-full max-w-5xl flex-col gap-4 px-6 py-5">
      <header className="flex items-center gap-3">
        <h1 className="text-base font-semibold tracking-tight">Fatigue presets</h1>
        {overview.state === "ready" && <span className="text-muted-foreground tabular-nums">{all.length}</span>}
        <label className="relative ml-4 w-64">
          <Search className="pointer-events-none absolute top-2 left-2 size-4 text-muted-foreground" />
          <Input aria-label="Find a fatigue preset" placeholder="Find a preset…" value={find} onChange={(e) => setFind(e.target.value)} className="pl-8" />
        </label>
        <Button className="ml-auto" onClick={() => setOpen("new")} disabled={overview.state !== "ready"}>
          <Plus />
          New preset
        </Button>
      </header>
      <p className="text-xs text-muted-foreground">
        A fatigue preset fills the inputs it holds when chosen on a flaw's inputs; with a water depth, it also chooses the flaw's histogram at that depth. Editing one changes
        no flaw: those filled from it then show where they differ, and can be filled from it again.
      </p>
      {notice && (
        <p role="status" className="flex items-center gap-2 text-sm text-muted-foreground">
          {notice}
          <Button variant="ghost" size="icon" className="size-6" title="Dismiss" onClick={() => setNotice(null)}>
            <X />
          </Button>
        </p>
      )}
      {overview.state === "loading" && <p className="text-muted-foreground">Loading…</p>}
      {overview.state === "failed" && <p className="text-destructive">Couldn't load the fatigue presets: {overview.error.message}</p>}
      {overview.state === "ready" && all.length === 0 && <p className="text-muted-foreground">No fatigue presets yet. Make one here, or save a flaw's inputs as one.</p>}
      {shown.length > 0 && (
        <div className="overflow-hidden rounded-lg border bg-surface">
          <table className="w-full table-fixed text-sm">
            <colgroup>
              <col />
              <col className="w-24" />
              <col className="w-28" />
              <col className="w-48" />
            </colgroup>
            <thead className="text-left text-xs text-muted-foreground">
              <tr className="border-b">
                <th className="px-3 py-2 font-medium">Name</th>
                <th className="px-3 py-2 text-right font-medium">Holds</th>
                <th className="px-3 py-2 text-right font-medium">Water depth</th>
                <th className="px-3 py-2 text-right font-medium">Flaws filled from it</th>
              </tr>
            </thead>
            <tbody>
              {shown.map((u) => (
                <tr key={u.preset.id} className="cursor-pointer border-b last:border-0 hover:bg-muted/60" onClick={() => setOpen(u)}>
                  <td className="px-3 py-1.5" title={u.preset.description ?? u.preset.name}>
                    <span className="flex min-w-0 items-center gap-2">
                      <span className="max-w-[60%] shrink-0 truncate">{u.preset.name}</span>
                      {u.from_v1 && <span className="shrink-0 rounded bg-muted px-1.5 py-0.5 text-[11px] text-muted-foreground">from v1</span>}
                      {u.preset.description && <span className="min-w-0 truncate text-xs text-muted-foreground">{u.preset.description}</span>}
                    </span>
                  </td>
                  <td className="px-3 py-1.5 text-right text-muted-foreground tabular-nums">{Object.keys(u.preset.inputs).length} inputs</td>
                  <td className="px-3 py-1.5 text-right text-muted-foreground tabular-nums">
                    {u.preset.water_depth_ft == null ? "–" : `${depthFormat.format(u.preset.water_depth_ft)} ft`}
                  </td>
                  <td className="px-3 py-1.5 text-right tabular-nums">
                    {u.flaws ? (
                      <a
                        href={`/flaws?preset=${u.preset.id}`}
                        title="Show these flaws in the flaw list"
                        className="hover:underline"
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          navigate(`/flaws?preset=${u.preset.id}`);
                        }}
                      >
                        {u.flaws} flaw{u.flaws === 1 ? "" : "s"}
                        {u.differ > 0 && <span className="text-muted-foreground"> · {u.differ} differ now</span>}
                      </a>
                    ) : (
                      <span className="text-muted-foreground">no flaws</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {open && (
        <PresetDialog
          title={open === "new" ? "New fatigue preset" : `Edit ${open.preset.name}`}
          start={open === "new" ? formFrom({}) : formOf(open.preset)}
          editing={open === "new" ? undefined : open}
          onClose={() => setOpen(null)}
          onSaved={(p) => done(open === "new" ? `${p.name} made.` : `${p.name} saved.`)}
          onDeleted={done}
        />
      )}
    </div>
  );
}
