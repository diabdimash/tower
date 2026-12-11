// One corrosion preset beside the presets grid: what it is offered under (riser model, pipe, joint,
// name), the values it sets in the inputs screen's groups - pipe and material, loads, the von Mises
// table, and (folded) what is usually the job's - each removable, the others a click away, then how
// many scans use it, and Save or Delete. A new preset starts as a copy of another. Editing a preset
// never changes a scan; deleting one leaves the inputs of the scans filled from it.
import { ChevronDown, Copy, Loader2, Plus, Trash2, X } from "lucide-react";
import { type ReactNode, useEffect, useState } from "react";

import { ApiFailure, createPreset, deletePreset, updatePreset, type Preset, type PresetUse } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { guardLeaving, mayLeave } from "@/lib/leaving";
import { cn } from "@/lib/utils";

import { FIELDS, type Field, type InputKey } from "../assessment/inputFields";
import { NOT_IN_PRESETS, shownName, toDraft, type FormValue, type PresetForm } from "./presetForm";
import { errorText } from "@/lib/errors";

const byKey = new Map(FIELDS.map((f) => [f.key, f] as const));
const VM_ROWS: { label: string; unit: string; top: InputKey; bottom: InputKey }[] = [
  { label: "Tension", unit: "kips", top: "von_mises_top_tension_kips", bottom: "von_mises_bottom_tension_kips" },
  { label: "Bending", unit: "ft·kips", top: "von_mises_top_bending_ft_kips", bottom: "von_mises_bottom_bending_ft_kips" },
  { label: "Pressure", unit: "psi", top: "von_mises_top_pressure_psi", bottom: "von_mises_bottom_pressure_psi" },
];
const VM_KEYS = VM_ROWS.flatMap((r) => [r.top, r.bottom]);
const SECTIONS: { title: string; keys: InputKey[]; job?: boolean }[] = [
  { title: "Pipe and material", keys: ["external_diameter_in", "nominal_wall_in", "yield_capacity_psi", "allowable_stress_psi", "weld_efficiency_ec", "s_mm"] },
  { title: "Loads", keys: ["collapse_pressure_psi", "axial_tension_kips", "bending_my_ft_kips", "rsfa"] },
];
const PLACED = new Set<InputKey>([...SECTIONS.flatMap((s) => s.keys), ...VM_KEYS, ...NOT_IN_PRESETS]);
// What is usually the job's, not the riser's: hydrostatics, windows, valid readings, the checks
const JOB_KEYS: InputKey[] = FIELDS.map((f) => f.key).filter((k) => !PLACED.has(k));
const selectClass = "h-8 w-full rounded-[4px] border border-input bg-surface px-2 text-[13px]";
const num = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });

type Props = {
  start: PresetForm;
  editing?: PresetUse;           // an existing preset; none for a new one
  copiedFrom: PresetUse | null;  // a new preset: the one its values were copied from
  presets: PresetUse[];
  pipeTypes: string[];
  models: string[];
  onCopyFrom: (presetId: string) => void;
  onClose: () => void;
  onSaved: (preset: Preset, text: string) => void;
  onDeleted: (text: string) => void;
};

export function PresetPanel({ start, editing, copiedFrom, presets, pipeTypes, models, onCopyFrom, onClose, onSaved, onDeleted }: Props) {
  const [form, setForm] = useState<PresetForm>(start);
  const [problems, setProblems] = useState<Record<string, string>>({});
  const [failed, setFailed] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [jobOpen, setJobOpen] = useState(JOB_KEYS.some((k) => start.held[k]));
  const set = (patch: Partial<PresetForm>) => setForm((f) => ({ ...f, ...patch }));
  const setValue = (key: InputKey, v: FormValue) => setForm((f) => ({ ...f, values: { ...f.values, [key]: v } }));
  const hold = (keys: InputKey[], on: boolean) => setForm((f) => ({ ...f, held: { ...f.held, ...Object.fromEntries(keys.map((k) => [k, on])) } }));
  const dirty = JSON.stringify(form) !== JSON.stringify(start);
  // Changes not saved are asked about before anything closes the panel: another preset, ×, another page
  useEffect(() => (dirty && editing ? guardLeaving(async () => window.confirm("This preset has changes not saved. Discard them?")) : undefined), [dirty, editing]);
  const nHeld = Object.entries(form.held).filter(([k, on]) => on && !NOT_IN_PRESETS.includes(k as InputKey)).length;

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
      else setFailed(errorText(e));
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
      setFailed(errorText(e));
      setBusy(false);
    }
  }

  const od = Number(form.values.external_diameter_in);
  const wall = Number(form.values.nominal_wall_in);
  const idText = form.held.external_diameter_in && form.held.nominal_wall_in && od > 0 && wall > 0 ? `${num.format(Math.max(0, od - 2 * wall))} in` : null;
  const row = (key: InputKey) => (
    <ValueRow key={key} field={byKey.get(key)!} value={form.values[key]} problem={problems[key]} onValue={(v) => setValue(key, v)} onDrop={() => hold([key], false)} />
  );
  const chips = (keys: InputKey[]) => {
    const left = keys.filter((k) => !form.held[k]);
    return left.length ? (
      <div className="mt-1.5 flex flex-wrap gap-1">
        {left.map((k) => (
          <button key={k} type="button" onClick={() => hold([k], true)} title={`Set ${byKey.get(k)!.label} too`} className="inline-flex items-center gap-1 rounded-full border border-dashed px-2 text-[11px] leading-5 text-muted-foreground hover:border-link hover:text-link">
            <Plus className="size-3" />
            {byKey.get(k)!.label}
          </button>
        ))}
      </div>
    ) : null;
  };

  return (
    <aside className="sticky top-11 flex h-[calc(100vh-2.75rem-1.75rem)] w-[380px] shrink-0 flex-col border-l bg-surface" aria-label={editing ? `Preset ${editing.preset.name}` : "New preset"}>
      <div className="flex min-h-0 flex-1 flex-col scroll-quiet overflow-y-auto">
        <div className="flex items-start gap-2 px-4 pt-4">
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

        {!editing && (
          <label className="mx-4 mt-3 flex items-center gap-2 rounded-md bg-link-soft px-2.5 py-2 text-[13px]">
            <Copy className="size-3.5 shrink-0 text-link" />
            <span className="shrink-0">Copied from</span>
            <select aria-label="Copy the values of" value={copiedFrom?.preset.id ?? ""} onChange={(e) => onCopyFrom(e.target.value)} className="h-7 min-w-0 flex-1 rounded-[4px] border bg-surface px-1.5 text-[13px]">
              {!copiedFrom && <option value="">Nothing: start empty</option>}
              {presets.map((u) => (
                <option key={u.preset.id} value={u.preset.id}>
                  {u.preset.name}
                </option>
              ))}
            </select>
          </label>
        )}

        {/* What it is offered under */}
        <div className="mx-4 mt-3 grid grid-cols-[1fr_1.35fr_0.9fr] gap-2 rounded-md border bg-muted p-2.5">
          <Labelled label="Riser model" problem={problems.manufacturer}>
            <Input list="preset-models" value={form.manufacturer} onChange={(e) => set({ manufacturer: e.target.value })} autoFocus={!editing} className="h-8 bg-surface" />
            <datalist id="preset-models">
              {models.map((m) => (
                <option key={m} value={m} />
              ))}
            </datalist>
          </Labelled>
          <Labelled label="Pipe" problem={problems.pipe_type}>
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
          <Labelled label="Joint">
            <Input value={form.jointType} placeholder="Any" onChange={(e) => set({ jointType: e.target.value })} className="h-8 bg-surface" />
          </Labelled>
          <div className="col-span-3">
            <Labelled label="Name" problem={problems.name}>
              <Input value={shownName(form)} onChange={(e) => set({ name: e.target.value, nameTyped: true })} placeholder="Model - pipe (joint)" className="h-8 bg-surface" />
            </Labelled>
          </div>
        </div>

        <div className="mt-3 flex items-baseline gap-2 border-t px-4 pt-3">
          <p className="t-label">Values it sets</p>
          <span className="font-mono text-xs text-muted-foreground">{nHeld}</span>
          <span className="ml-auto text-[11px] text-muted-foreground">the rest keep each scan's own</span>
        </div>
        {problems.inputs && <p className="px-4 text-xs text-destructive">{problems.inputs}</p>}

        {SECTIONS.map((s) => (
          <Section key={s.title} title={s.title}>
            {s.keys.filter((k) => form.held[k]).map(row)}
            {s.title === "Pipe and material" && idText && (
              <p className="flex justify-between py-1 pr-[1.75rem] text-[13px] text-muted-foreground" title="Worked out: external diameter - 2 × nominal wall">
                <span>Internal diameter</span>
                <span className="font-mono tabular-nums">{idText}</span>
              </p>
            )}
            {chips(s.keys)}
          </Section>
        ))}

        <Section title="Von Mises loads">
          <div className="grid grid-cols-[minmax(0,1fr)_5.75rem_5.75rem_1.25rem] items-center gap-x-1.5 gap-y-1">
            <span />
            <span className="t-label text-right">Top</span>
            <span className="t-label text-right">Bottom</span>
            <span />
            {VM_ROWS.map((r) => {
              const on = form.held[r.top] || form.held[r.bottom];
              return on ? (
                <VmRow key={r.label} label={r.label} unit={r.unit}>
                  {[r.top, r.bottom].map((k) => (
                    <NumberBox key={k} id={`preset-${k}`} value={form.values[k]} problem={problems[k]} onValue={(v) => (form.held[k] ? setValue(k, v) : (hold([k], true), setValue(k, v)))} />
                  ))}
                  <DropButton label={`${r.label} (top and bottom)`} onDrop={() => hold([r.top, r.bottom], false)} />
                </VmRow>
              ) : null;
            })}
          </div>
          {chips(VM_ROWS.filter((r) => !form.held[r.top] && !form.held[r.bottom]).map((r) => r.top))}
          {[...VM_KEYS].some((k) => problems[k]) && <p className="mt-1 text-xs text-destructive">{VM_KEYS.map((k) => problems[k]).find(Boolean)}</p>}
        </Section>

        <section className="border-t px-4 py-2.5">
          <button type="button" aria-expanded={jobOpen} onClick={() => setJobOpen((o) => !o)} className="flex w-full items-center gap-2 text-left">
            <span className="t-label">Usually the job's</span>
            <span className="text-[11px] text-muted-foreground">hydrostatics, windows, valid readings, checks</span>
            <ChevronDown className={cn("ml-auto size-3.5 text-muted-foreground transition-transform", jobOpen && "rotate-180")} />
          </button>
          {jobOpen && (
            <div className="mt-1.5">
              {JOB_KEYS.filter((k) => form.held[k]).map(row)}
              {chips(JOB_KEYS)}
            </div>
          )}
        </section>

        {editing && (
          <div className="border-t px-4 py-3 text-[13px]">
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
        {failed && <p className="px-4 pb-3 text-[13px] text-destructive">Not saved: {failed}</p>}
      </div>

      <div className="flex items-center gap-2 border-t px-4 py-3">
        {editing && !deleting && (
          <Button variant="outline" size="sm" className="text-destructive" onClick={() => setDeleting(true)} disabled={busy}>
            <Trash2 />
            Delete…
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
        {!deleting && editing && dirty && (
          <Button variant="ghost" size="sm" onClick={() => setForm(start)} disabled={busy}>
            Undo changes
          </Button>
        )}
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

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="border-t px-4 py-2.5 first-of-type:border-t-0">
      <p className="t-label mb-1">{title}</p>
      {children}
    </section>
  );
}

function Labelled({ label, problem, children }: { label: string; problem?: string; children: ReactNode }) {
  return (
    <label className="flex min-w-0 flex-col gap-1">
      <span className="text-[11px] text-muted-foreground">{label}</span>
      {children}
      {problem && <span className="text-xs text-destructive">{problem}</span>}
    </label>
  );
}

/** A value: its name, the box, its unit beside it (never over the number), and the × to stop setting it. */
function ValueRow(props: { field: Field; value: FormValue | undefined; problem?: string; onValue: (v: FormValue) => void; onDrop: () => void }) {
  const { field, value, problem, onValue, onDrop } = props;
  const id = `preset-${field.key}`;
  return (
    <div className="py-0.5">
      <div className="grid grid-cols-[minmax(0,1fr)_6.5rem_3.25rem_1.25rem] items-center gap-x-1.5">
        <label htmlFor={id} className="truncate text-[13px]" title={field.help ? `${field.label}: ${field.help}` : field.label}>
          {field.label}
        </label>
        {field.kind === "check" ? (
          <select id={id} value={value ? "on" : "off"} onChange={(e) => onValue(e.target.value === "on")} className={selectClass}>
            <option value="on">Run</option>
            <option value="off">Don't run</option>
          </select>
        ) : (
          <NumberBox id={id} value={value} problem={problem} optional={field.kind === "optional"} onValue={onValue} />
        )}
        <span className="truncate font-mono text-[11px] text-muted-foreground">{field.unit ?? ""}</span>
        <DropButton label={field.label} onDrop={onDrop} />
      </div>
      {problem && <p className="mt-0.5 text-xs text-destructive">{problem}</p>}
    </div>
  );
}

function VmRow({ label, unit, children }: { label: string; unit: string; children: ReactNode }) {
  return (
    <>
      <span className="truncate text-[13px]">
        {label} <span className="font-mono text-[11px] text-muted-foreground">{unit}</span>
      </span>
      {children}
    </>
  );
}

function NumberBox(props: { id: string; value: FormValue | undefined; problem?: string; optional?: boolean; onValue: (v: FormValue) => void }) {
  return (
    <Input
      id={props.id}
      inputMode="decimal"
      value={typeof props.value === "string" ? props.value : ""}
      placeholder={props.optional ? "none" : undefined}
      aria-invalid={Boolean(props.problem)}
      onChange={(e) => props.onValue(e.target.value)}
      className="h-8 px-2 text-right font-mono tabular-nums"
    />
  );
}

function DropButton({ label, onDrop }: { label: string; onDrop: () => void }) {
  return (
    <button type="button" title={`Stop setting ${label}`} onClick={onDrop} className="grid size-5 place-items-center rounded text-muted-foreground hover:bg-hover hover:text-destructive">
      <X className="size-3.5" />
    </button>
  );
}
