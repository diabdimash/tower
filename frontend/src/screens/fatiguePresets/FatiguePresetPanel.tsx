// One fatigue preset beside the list (M9 slice 8), as a corrosion preset is: its name and water depth,
// the values it sets (each removable, others added from a list, in v1's groups), how many flaws were
// filled from it and how many differ now, and Save or Delete. Editing one never changes a flaw.
import { Loader2, Plus, Trash2, X } from "lucide-react";
import { useEffect, useState } from "react";

import { ApiFailure, createFatiguePreset, deleteFatiguePreset, updateFatiguePreset, type FatiguePreset, type FatiguePresetUse } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { guardLeaving, mayLeave } from "@/lib/leaving";
import { cn } from "@/lib/utils";

import { FIELDS, GROUPS, type FlawField } from "../flaws/flawFields";
import { toDraft, type PresetForm } from "./presetForm";

const selectClass = "h-8 w-full rounded-[4px] border border-input bg-surface px-2 text-[13px]";

type Props = {
  start: PresetForm;
  editing?: FatiguePresetUse;
  onClose: () => void;
  onSaved: (preset: FatiguePreset, text: string) => void;
  onDeleted: (text: string) => void;
  onShowFlaws: (presetId: string) => void;
};

export function FatiguePresetPanel({ start, editing, onClose, onSaved, onDeleted, onShowFlaws }: Props) {
  const [form, setForm] = useState<PresetForm>(start);
  const [problems, setProblems] = useState<Record<string, string>>({});
  const [failed, setFailed] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const set = (patch: Partial<PresetForm>) => setForm((f) => ({ ...f, ...patch }));
  const dirty = JSON.stringify(form) !== JSON.stringify(start);
  // Changes not saved are asked about before anything closes the panel: another preset, ×, another page
  useEffect(() => (dirty ? guardLeaving(async () => window.confirm("This preset has changes not saved. Discard them?")) : undefined), [dirty]);
  const held = FIELDS.filter((f) => form.held[f.key]);
  const anyUnheld = FIELDS.some((f) => !form.held[f.key]);

  async function save() {
    const out = toDraft(form);
    if ("problems" in out) return setProblems(out.problems);
    setProblems({});
    setBusy(true);
    setFailed(null);
    try {
      const saved = editing ? await updateFatiguePreset(editing.preset.id, out.draft) : await createFatiguePreset(out.draft);
      onSaved(saved, editing ? `${saved.name} saved.` : `${saved.name} made.`);
    } catch (e) {
      if (e instanceof ApiFailure && e.body.problems?.length) setProblems(Object.fromEntries(e.body.problems.map((p) => [String(p.loc[p.loc.length - 1]), p.msg])));
      else setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
    } finally {
      setBusy(false);
    }
  }

  async function remove() {
    if (!editing) return;
    setBusy(true);
    try {
      const told = await deleteFatiguePreset(editing.preset.id);
      onDeleted(`${told.name} deleted${editing.flaws ? `; the ${editing.flaws} flaw${editing.flaws === 1 ? "" : "s"} filled from it keep their inputs` : ""}.`);
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
      setBusy(false);
    }
  }

  return (
    <aside className="sticky top-11 flex h-[calc(100vh-2.75rem-1.75rem)] w-[340px] shrink-0 flex-col border-l bg-surface" aria-label={editing ? `Fatigue preset ${editing.preset.name}` : "New fatigue preset"}>
      <div className="flex min-h-0 flex-1 flex-col gap-3 scroll-quiet overflow-y-auto p-4">
        <div className="flex items-start gap-2">
          <div className="min-w-0 flex-1">
            <p className="t-label">{editing ? "Fatigue preset" : "New fatigue preset"}</p>
            <p className="truncate text-[15px] font-semibold">{form.name || "Unnamed"}</p>
          </div>
          <Button variant="ghost" size="icon" className="size-7" title="Close" onClick={() => void mayLeave().then((ok) => ok && onClose())} disabled={busy}>
            <X />
          </Button>
        </div>

        <label className="flex flex-col gap-1">
          <span className="t-label">Name</span>
          <Input value={form.name} onChange={(e) => set({ name: e.target.value })} autoFocus={!editing} className="h-8" />
          {problems.name && <span className="text-xs text-destructive">{problems.name}</span>}
        </label>
        <label className="flex flex-col gap-1">
          <span className="t-label">Description</span>
          <Input value={form.description} onChange={(e) => set({ description: e.target.value })} className="h-8" placeholder="Optional" />
        </label>
        <label className="flex flex-col gap-1">
          <span className="t-label">Water depth</span>
          <span className="relative">
            <Input inputMode="decimal" value={form.waterDepth} onChange={(e) => set({ waterDepth: e.target.value })} placeholder="Leaves the histogram as it is" className="h-8 pr-8 font-mono" />
            <span className="pointer-events-none absolute top-2 right-2 font-mono text-[10px] text-muted-foreground">ft</span>
          </span>
          {problems.water_depth_ft && <span className="text-xs text-destructive">{problems.water_depth_ft}</span>}
          <span className="text-xs text-muted-foreground">With a depth, filling a flaw from it also chooses the flaw's histogram at that depth, from the flaw's own source and zone.</span>
        </label>

        <div className="border-t pt-3">
          <p className="t-label mb-1">Values it sets · {held.length}</p>
          {problems.inputs && <p className="text-xs text-destructive">{problems.inputs}</p>}
          {GROUPS.map((g) => {
            const mine = g.fields.filter((f) => form.held[f.key]);
            return mine.length ? (
              <div key={g.id} className="mb-1">
                <p className="mt-1 text-[11px] text-muted-foreground">{g.title}</p>
                {mine.map((field) => (
                  <HeldRow
                    key={field.key}
                    field={field}
                    form={form}
                    problem={problems[field.key]}
                    onValue={(v) => set({ values: { ...form.values, [field.key]: v } })}
                    onDrop={() => set({ held: { ...form.held, [field.key]: false } })}
                  />
                ))}
              </div>
            ) : null;
          })}
          {anyUnheld && (
            <label className="mt-1 flex items-center gap-1.5 text-[13px] text-link">
              <Plus className="size-3.5" />
              <select
                aria-label="Add an input the preset sets"
                value=""
                onChange={(e) => e.target.value && set({ held: { ...form.held, [e.target.value]: true } })}
                className="h-7 cursor-pointer bg-transparent text-link outline-none"
              >
                <option value="">Add an input…</option>
                {GROUPS.map((g) => {
                  const left = g.fields.filter((f) => !form.held[f.key]);
                  return left.length ? (
                    <optgroup key={g.id} label={g.title}>
                      {left.map((f) => (
                        <option key={f.key} value={f.key}>
                          {f.label}
                        </option>
                      ))}
                    </optgroup>
                  ) : null;
                })}
              </select>
            </label>
          )}
          <p className="mt-1 text-xs text-muted-foreground">Inputs the preset leaves out keep each flaw's own value; v1's presets leave out the crack itself.</p>
        </div>

        {editing && (
          <div className="border-t pt-3 text-[13px]">
            <p className="t-label mb-1">Used by {editing.flaws} flaw{editing.flaws === 1 ? "" : "s"}</p>
            <p>
              {editing.flaws === 0
                ? "No flaw was filled from it."
                : editing.differ
                  ? `${editing.differ === editing.flaws ? `All ${editing.flaws}` : editing.differ} differ from it now.`
                  : "Each still has its values."}
            </p>
            {editing.flaws > 0 && (
              <Button variant="outline" size="sm" className="mt-2" onClick={() => onShowFlaws(editing.preset.id)}>
                Show the flaws
              </Button>
            )}
            <p className="mt-2 text-xs text-muted-foreground">Editing a preset never changes a flaw. Filling flaws from it again does, and makes their answers stale.</p>
            {editing.from_v1 && <p className="mt-1 text-xs text-muted-foreground">Imported from the first Tower.</p>}
          </div>
        )}
        {failed && <p className="text-[13px] text-destructive">Not saved: {failed}</p>}
      </div>

      <div className="flex items-center gap-2 border-t px-4 py-3">
        {editing && !deleting && (
          <Button variant="outline" size="sm" className="text-destructive" onClick={() => setDeleting(true)} disabled={busy}>
            <Trash2 />
            Delete preset…
          </Button>
        )}
        {deleting && editing && (
          <>
            <Button variant="destructive" size="sm" onClick={() => void remove()} disabled={busy}>
              Delete it
            </Button>
            <Button variant="ghost" size="sm" onClick={() => setDeleting(false)} disabled={busy}>
              Keep it
            </Button>
          </>
        )}
        <span className="flex-1" />
        {!deleting && (
          <Button size="sm" onClick={() => void save()} disabled={busy || (editing && !dirty)}>
            {busy && <Loader2 className="animate-spin" />}
            {editing ? (dirty ? "Save" : "Saved") : "Make the preset"}
          </Button>
        )}
      </div>
      {deleting && editing && (
        <p className="border-t bg-muted px-4 py-2 text-xs text-muted-foreground">
          {editing.flaws ? `The ${editing.flaws} flaw${editing.flaws === 1 ? "" : "s"} filled from it keep their inputs and no longer name it.` : "No flaw was filled from it."}
        </p>
      )}
    </aside>
  );
}

function HeldRow(props: { field: FlawField; form: PresetForm; problem?: string; onValue: (v: string | boolean) => void; onDrop: () => void }) {
  const { field, form, problem, onValue, onDrop } = props;
  const value = form.values[field.key];
  const id = `fpreset-${field.key}`;
  return (
    <div className="py-0.5">
      <div className="grid grid-cols-[minmax(0,1fr)_8rem_1.5rem] items-center gap-x-2">
        <label htmlFor={id} className="truncate text-[13px]" title={field.help ?? field.label}>
          {field.label}
        </label>
        {field.kind === "check" ? (
          <select id={id} value={value ? "on" : "off"} onChange={(e) => onValue(e.target.value === "on")} className={selectClass}>
            <option value="on">On</option>
            <option value="off">Off</option>
          </select>
        ) : field.kind === "choice" ? (
          <select id={id} value={String(value ?? "")} onChange={(e) => onValue(e.target.value)} className={selectClass}>
            <option value="" disabled>
              Choose…
            </option>
            {field.choices?.map((c) => (
              <option key={String(c.value)} value={String(c.value)}>
                {c.label}
              </option>
            ))}
          </select>
        ) : (
          <span className="relative">
            <Input
              id={id}
              inputMode="decimal"
              value={typeof value === "string" ? value : ""}
              placeholder={field.kind === "optional" ? "none" : undefined}
              aria-invalid={Boolean(problem)}
              onChange={(e) => onValue(e.target.value)}
              className={cn("h-8 text-right font-mono", field.unit && "pr-12")}
            />
            {field.unit && <span className="pointer-events-none absolute top-2 right-2 font-mono text-[10px] text-muted-foreground">{field.unit}</span>}
          </span>
        )}
        <button type="button" title={`Stop setting ${field.label}`} onClick={onDrop} className="grid size-6 place-items-center rounded text-muted-foreground hover:bg-hover hover:text-destructive">
          <X className="size-3.5" />
        </button>
      </div>
      {problem && <p className="mt-0.5 text-xs text-destructive">{problem}</p>}
    </div>
  );
}
