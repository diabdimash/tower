// One corrosion preset beside the presets list (M9 slice 8): what it is offered under, the values it
// sets (only those, each removable, others added from a list), how many scans were filled from it and
// how many differ now, and Save or Delete. Editing a preset never changes a scan; deleting one leaves
// the inputs of the scans filled from it.
import { Loader2, Plus, Trash2, X } from "lucide-react";
import { useEffect, useState } from "react";

import { ApiFailure, createPreset, deletePreset, updatePreset, type Preset, type PresetUse } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { guardLeaving, mayLeave } from "@/lib/leaving";
import { cn } from "@/lib/utils";

import { CHECKS, GROUPS, type Field, type InputKey } from "../assessment/inputFields";
import { shownName, toDraft, type PresetForm } from "./presetForm";

const FIELDS_IN_ORDER: Field[] = [...GROUPS.flatMap((g) => g.fields), ...CHECKS];
const selectClass = "h-8 w-full rounded-[4px] border border-input bg-surface px-2 text-[13px]";

type Props = {
  start: PresetForm;
  editing?: PresetUse;          // an existing preset; none for a new one
  pipeTypes: string[];
  models: string[];
  onClose: () => void;
  onSaved: (preset: Preset, text: string) => void;
  onDeleted: (text: string) => void;
};

export function PresetPanel({ start, editing, pipeTypes, models, onClose, onSaved, onDeleted }: Props) {
  const [form, setForm] = useState<PresetForm>(start);
  const [problems, setProblems] = useState<Record<string, string>>({});
  const [failed, setFailed] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const set = (patch: Partial<PresetForm>) => setForm((f) => ({ ...f, ...patch }));
  const dirty = JSON.stringify(form) !== JSON.stringify(start);
  // Changes not saved are asked about before anything closes the panel: another preset, ×, another page
  useEffect(() => (dirty ? guardLeaving(async () => window.confirm("This preset has changes not saved. Discard them?")) : undefined), [dirty]);
  const held = FIELDS_IN_ORDER.filter((f) => form.held[f.key]);
  const unheld = FIELDS_IN_ORDER.filter((f) => !form.held[f.key]);

  async function save() {
    const out = toDraft(form);
    if ("problems" in out) return setProblems(out.problems);
    setProblems({});
    setBusy(true);
    setFailed(null);
    try {
      const saved = editing ? await updatePreset(editing.preset.id, out.draft) : await createPreset(out.draft);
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
      const told = await deletePreset(editing.preset.id);
      onDeleted(`${told.name} deleted${told.scans_left ? `; the ${told.scans_left} scan${told.scans_left === 1 ? "" : "s"} filled from it keep their inputs` : ""}.`);
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
      setBusy(false);
    }
  }

  return (
    <aside className="sticky top-11 flex h-[calc(100vh-2.75rem-1.75rem)] w-[340px] shrink-0 flex-col border-l bg-surface" aria-label={editing ? `Preset ${editing.preset.name}` : "New preset"}>
      <div className="flex min-h-0 flex-1 flex-col gap-3 scroll-quiet overflow-y-auto p-4">
        <div className="flex items-start gap-2">
          <div className="min-w-0 flex-1">
            <p className="t-label">{editing ? "Preset" : "New preset"}</p>
            <p className="truncate text-[15px] font-semibold" title={shownName(form)}>
              {shownName(form) || "Unnamed"}
            </p>
          </div>
          <Button variant="ghost" size="icon" className="size-7" title="Close" onClick={() => void mayLeave().then((ok) => ok && onClose())} disabled={busy}>
            <X />
          </Button>
        </div>

        <div className="grid grid-cols-2 gap-2">
          <Labelled label="Riser model" problem={problems.manufacturer}>
            <Input list="preset-models" value={form.manufacturer} onChange={(e) => set({ manufacturer: e.target.value })} autoFocus={!editing} className="h-8" />
            <datalist id="preset-models">
              {models.map((m) => (
                <option key={m} value={m} />
              ))}
            </datalist>
          </Labelled>
          <Labelled label="Pipe type" problem={problems.pipe_type}>
            <select value={form.pipeType} onChange={(e) => set({ pipeType: e.target.value })} className={selectClass}>
              <option value="" disabled>
                Choose…
              </option>
              {pipeTypes.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </Labelled>
          <Labelled label="Joint type">
            <Input value={form.jointType} placeholder="Any" onChange={(e) => set({ jointType: e.target.value })} className="h-8" />
          </Labelled>
          <Labelled label="Name" problem={problems.name}>
            <Input value={shownName(form)} onChange={(e) => set({ name: e.target.value, nameTyped: true })} placeholder="Model - pipe type" className="h-8" />
          </Labelled>
        </div>
        <p className="text-xs text-muted-foreground">Scans of this riser model and pipe type are offered this preset first.</p>

        <div className="border-t pt-3">
          <p className="t-label mb-1">Values it sets · {held.length}</p>
          {problems.inputs && <p className="text-xs text-destructive">{problems.inputs}</p>}
          {held.map((field) => (
            <HeldRow
              key={field.key}
              field={field}
              form={form}
              pipeTypes={pipeTypes}
              problem={problems[field.key]}
              onValue={(v) => set({ values: { ...form.values, [field.key]: v } })}
              onDrop={() => set({ held: { ...form.held, [field.key]: false } })}
            />
          ))}
          {unheld.length > 0 && (
            <label className="mt-1 flex items-center gap-1.5 text-[13px] text-link">
              <Plus className="size-3.5" />
              <select
                aria-label="Add an input the preset sets"
                value=""
                onChange={(e) => e.target.value && set({ held: { ...form.held, [e.target.value]: true } })}
                className="h-7 cursor-pointer bg-transparent text-link outline-none"
              >
                <option value="">Add an input…</option>
                {[...GROUPS, { title: "Checks to run", fields: CHECKS }].map((g) => {
                  const left = g.fields.filter((f) => !form.held[f.key]);
                  return left.length ? (
                    <optgroup key={g.title} label={g.title}>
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
          <p className="mt-1 text-xs text-muted-foreground">Inputs the preset leaves out keep each scan's own value.</p>
        </div>

        {editing && (
          <div className="border-t pt-3 text-[13px]">
            <p className="t-label mb-1">Used by {editing.scans} scan{editing.scans === 1 ? "" : "s"}</p>
            <p>
              {editing.scans === 0
                ? "No scan was filled from it."
                : editing.differ
                  ? `${editing.differ === editing.scans ? `All ${editing.scans}` : editing.differ} differ from it now.`
                  : "Each still has its values."}
            </p>
            <p className="mt-1 text-xs text-muted-foreground">
              Editing a preset never changes a scan. Filling scans from it again, in a batch's Inputs, does, and makes their answers stale.
            </p>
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
          {editing.scans ? `The ${editing.scans} scan${editing.scans === 1 ? "" : "s"} filled from it keep their inputs and no longer name it.` : "No scan was filled from it."}
        </p>
      )}
    </aside>
  );
}

function Labelled({ label, problem, children }: { label: string; problem?: string; children: React.ReactNode }) {
  return (
    <label className="flex min-w-0 flex-col gap-1">
      <span className="t-label">{label}</span>
      {children}
      {problem && <span className="text-xs text-destructive">{problem}</span>}
    </label>
  );
}

function HeldRow(props: { field: Field; form: PresetForm; pipeTypes: string[]; problem?: string; onValue: (v: string | boolean) => void; onDrop: () => void }) {
  const { field, form, pipeTypes, problem, onValue, onDrop } = props;
  const key = field.key as InputKey;
  const value = form.values[key];
  const id = `preset-${key}`;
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
            {pipeTypes.map((p) => (
              <option key={p} value={p}>
                {p}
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
