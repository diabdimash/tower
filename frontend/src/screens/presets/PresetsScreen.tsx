// Every preset, by the riser model it is offered under (those without one,
// like v1's "Migrated" presets, aren't offered and are listed last), with how
// many scans were filled from it and how many differ from it now. A row opens
// the preset to edit or delete; "New preset" makes one.
import { Plus, Search, X } from "lucide-react";
import { useMemo, useState } from "react";

import { fetchPresetsOverview, type PresetUse } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useApi } from "@/lib/use-api";

import { PresetDialog } from "./PresetDialog";
import { formFrom, formOf } from "./presetForm";

const NOT_OFFERED = "Not offered (no riser model)";

export function PresetsScreen() {
  const overview = useApi(fetchPresetsOverview);
  const [find, setFind] = useState("");
  const [open, setOpen] = useState<PresetUse | "new" | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const all = overview.state === "ready" ? overview.value.presets : [];
  const models = useMemo(() => [...new Set(all.map((u) => u.preset.manufacturer).filter((m): m is string => !!m))].sort(), [all]);
  const groups = useMemo(() => {
    const words = find.toLowerCase().split(/\s+/).filter(Boolean);
    const kept = all.filter((u) => words.every((w) => `${u.preset.name} ${u.preset.manufacturer ?? ""} ${u.preset.pipe_type ?? ""}`.toLowerCase().includes(w)));
    const by = new Map<string, PresetUse[]>();
    for (const u of kept) {
      const g = u.preset.manufacturer || NOT_OFFERED;
      by.set(g, [...(by.get(g) ?? []), u]);
    }
    return [...by.entries()].sort(([a], [b]) => (a === NOT_OFFERED ? 1 : b === NOT_OFFERED ? -1 : a.localeCompare(b)));
  }, [all, find]);

  const done = (text: string) => {
    setOpen(null);
    setNotice(text);
    overview.reload();
  };

  return (
    <div className="mx-auto flex min-h-full max-w-5xl flex-col gap-4 px-6 py-5">
      <header className="flex items-center gap-3">
        <h1 className="text-base font-semibold tracking-tight">Presets</h1>
        {overview.state === "ready" && <span className="text-muted-foreground tabular-nums">{all.length}</span>}
        <label className="relative ml-4 w-64">
          <Search className="pointer-events-none absolute top-2 left-2 size-4 text-muted-foreground" />
          <Input aria-label="Find a preset" placeholder="Find a preset…" value={find} onChange={(e) => setFind(e.target.value)} className="pl-8" />
        </label>
        <Button className="ml-auto" onClick={() => setOpen("new")} disabled={overview.state !== "ready"}>
          <Plus />
          New preset
        </Button>
      </header>
      <p className="text-xs text-muted-foreground">
        A preset fills the inputs it holds when chosen on a scan's inputs, or for many scans in a batch's Inputs panel. Editing one changes no scan: those filled from it then
        show where they differ, and can be filled from it again.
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
      {overview.state === "failed" && <p className="text-destructive">Couldn't load the presets: {overview.error.message}</p>}
      {overview.state === "ready" && all.length === 0 && <p className="text-muted-foreground">No presets yet. Make one here, or save a scan's inputs as one.</p>}
      {groups.map(([group, uses]) => (
        <section key={group} className="overflow-hidden rounded-lg border bg-surface">
          <h2 className="border-b bg-muted/40 px-3 py-1.5 text-xs font-semibold tracking-wide text-muted-foreground uppercase">
            {group} · {uses.length}
          </h2>
          <table className="w-full table-fixed text-sm">
            <colgroup>
              <col />
              <col className="w-36" />
              <col className="w-28" />
              <col className="w-24" />
              <col className="w-44" />
            </colgroup>
            <tbody>
              {uses.map((u) => (
                <tr key={u.preset.id} className="cursor-pointer border-b last:border-0 hover:bg-muted/60" onClick={() => setOpen(u)}>
                  <td className="px-3 py-1.5" title={u.preset.description ?? u.preset.name}>
                    <span className="flex min-w-0 items-center gap-2">
                      <span className="min-w-0 truncate">{u.preset.name}</span>
                      {u.from_v1 && <span className="shrink-0 rounded bg-muted px-1.5 py-0.5 text-[11px] text-muted-foreground">from v1</span>}
                    </span>
                  </td>
                  <td className="px-3 py-1.5 text-muted-foreground">{u.preset.pipe_type ?? "–"}</td>
                  <td className="px-3 py-1.5 text-muted-foreground">{u.preset.joint_type ?? "–"}</td>
                  <td className="px-3 py-1.5 text-right text-muted-foreground tabular-nums">{Object.keys(u.preset.inputs).length} inputs</td>
                  <td className="px-3 py-1.5 text-right tabular-nums">
                    {u.scans ? (
                      <>
                        {u.scans} scan{u.scans === 1 ? "" : "s"}
                        {u.differ > 0 && <span className="text-muted-foreground"> · {u.differ} differ now</span>}
                      </>
                    ) : (
                      <span className="text-muted-foreground">no scans</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      ))}
      {open && overview.state === "ready" && (
        <PresetDialog
          title={open === "new" ? "New preset" : `Edit ${open.preset.name}`}
          start={open === "new" ? formFrom({}) : formOf(open.preset)}
          editing={open === "new" ? undefined : open}
          pipeTypes={overview.value.pipe_types}
          models={models}
          onClose={() => setOpen(null)}
          onSaved={(p) => done(open === "new" ? `${p.name} made.` : `${p.name} saved.`)}
          onDeleted={done}
        />
      )}
    </div>
  );
}
