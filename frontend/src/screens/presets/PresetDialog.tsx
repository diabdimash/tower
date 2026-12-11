// Making or editing a preset: what it is offered under (riser model, pipe
// type, joint type) and its name, then each input with a tick for whether the
// preset holds it, and its value. Editing never changes a scan filled from it:
// the scan then shows where it differs. Deleting leaves those scans' inputs.
import { Loader2, Save, Trash2 } from "lucide-react";
import { useState } from "react";

import { ApiFailure, createPreset, deletePreset, updatePreset, type Preset, type PresetUse } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

import { CHECKS, GROUPS, type Field, type InputKey } from "../assessment/inputFields";
import { shownName, toDraft, type PresetForm, NOT_IN_PRESETS } from "./presetForm";
import { errorText } from "@/lib/errors";

type Props = {
  title: string;
  start: PresetForm;
  editing?: PresetUse;                 // an existing preset, with how many scans were filled from it
  pipeTypes: string[];
  models: string[];                    // riser models other presets are offered under, to choose from
  mixed?: Set<string>;                 // inputs the scans it comes from differ on: can't be held
  onClose: () => void;
  onSaved: (preset: Preset) => void;
  onDeleted?: (text: string) => void;
};

export function PresetDialog({ title, start, editing, pipeTypes, models, mixed, onClose, onSaved, onDeleted }: Props) {
  const [form, setForm] = useState<PresetForm>(start);
  const [problems, setProblems] = useState<Record<string, string>>({});
  const [failed, setFailed] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const set = (patch: Partial<PresetForm>) => setForm((f) => ({ ...f, ...patch }));
  const heldCount = Object.values(form.held).filter(Boolean).length;

  async function save() {
    const out = toDraft(form);
    if ("problems" in out) {
      setProblems(out.problems);
      return;
    }
    setProblems({});
    setBusy(true);
    setFailed(null);
    try {
      onSaved(editing ? await updatePreset(editing.preset.id, out.draft) : await createPreset(out.draft));
    } catch (e) {
      if (e instanceof ApiFailure && e.body.problems?.length) {
        setProblems(Object.fromEntries(e.body.problems.map((p) => [String(p.loc[p.loc.length - 1]), p.msg])));
      } else setFailed(errorText(e));
      setBusy(false);
    }
  }

  async function remove() {
    if (!editing) return;
    setBusy(true);
    try {
      const told = await deletePreset(editing.preset.id);
      onDeleted?.(`${told.name} deleted${told.scans_left ? `; the ${told.scans_left} scan${told.scans_left === 1 ? "" : "s"} filled from it keep their inputs` : ""}.`);
    } catch (e) {
      setFailed(errorText(e));
      setBusy(false);
    }
  }

  return (
    <Dialog
      title={title}
      onClose={onClose}
      closable={!busy}
      className="max-w-4xl"
      footer={
        <>
          {editing && !deleting && (
            <Button variant="ghost" className="mr-auto text-destructive" onClick={() => setDeleting(true)} disabled={busy}>
              <Trash2 />
              Delete…
            </Button>
          )}
          {deleting && editing && (
            <span className="mr-auto flex items-center gap-2 text-sm">
              {editing.scans ? `${editing.scans} scan${editing.scans === 1 ? " was" : "s were"} filled from it; they keep their inputs and no longer name it.` : "No scan was filled from it."}
              <Button variant="destructive" size="sm" onClick={() => void remove()} disabled={busy}>
                Delete it
              </Button>
              <Button variant="ghost" size="sm" onClick={() => setDeleting(false)} disabled={busy}>
                Keep it
              </Button>
            </span>
          )}
          {!deleting && <span className="text-xs text-muted-foreground">{heldCount} input{heldCount === 1 ? "" : "s"} held</span>}
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button onClick={() => void save()} disabled={busy || deleting}>
            {busy ? <Loader2 className="animate-spin" /> : <Save />}
            {editing ? "Save" : "Make the preset"}
          </Button>
        </>
      }
    >
      <div className="flex flex-col gap-3">
        <div className="grid gap-3 md:grid-cols-4">
          <Labelled label="Riser model" problem={problems.manufacturer}>
            <Input list="preset-models" value={form.manufacturer} onChange={(e) => set({ manufacturer: e.target.value })} autoFocus={!editing} />
            <datalist id="preset-models">
              {models.map((m) => (
                <option key={m} value={m} />
              ))}
            </datalist>
          </Labelled>
          <Labelled label="Pipe type" problem={problems.pipe_type}>
            <select value={form.pipeType} onChange={(e) => set({ pipeType: e.target.value })} className="h-8 w-full rounded-md border border-input bg-surface px-2">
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
          <Labelled label="Joint type (optional)">
            <Input value={form.jointType} placeholder="e.g. Slick, Buoyant" onChange={(e) => set({ jointType: e.target.value })} />
          </Labelled>
          <Labelled label="Name" problem={problems.name}>
            <Input value={shownName(form)} onChange={(e) => set({ name: e.target.value, nameTyped: true })} placeholder="Riser model - pipe type" />
          </Labelled>
        </div>
        <Labelled label="Description (optional)">
          <Input value={form.description} onChange={(e) => set({ description: e.target.value })} />
        </Labelled>
        {editing && editing.scans > 0 && (
          <p className="text-xs text-muted-foreground">
            {editing.scans} scan{editing.scans === 1 ? " was" : "s were"} filled from it. Saving changes the preset only: each of them then shows where it differs, and the
            preset can be filled into them again from a batch's Inputs panel.
          </p>
        )}
        {problems.inputs && <p className="text-sm text-destructive">{problems.inputs}</p>}
        <div className="grid gap-x-8 gap-y-3 md:grid-cols-2">
          {[...GROUPS, { title: "Checks to run", fields: CHECKS }].map((group) => (
            <section key={group.title}>
              <h3 className="mb-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">{group.title}</h3>
              {group.fields.filter((field) => !NOT_IN_PRESETS.includes(field.key)).map((field) => (
                <HeldRow
                  key={field.key}
                  field={field}
                  form={form}
                  pipeTypes={pipeTypes}
                  mixed={mixed?.has(field.key) ?? false}
                  problem={problems[field.key]}
                  onHeld={(on) => set({ held: { ...form.held, [field.key]: on } })}
                  onValue={(v) => set({ values: { ...form.values, [field.key]: v } })}
                />
              ))}
            </section>
          ))}
        </div>
        {failed && <p className="text-destructive">Not saved: {failed}</p>}
      </div>
    </Dialog>
  );
}

function Labelled({ label, problem, children }: { label: string; problem?: string; children: React.ReactNode }) {
  return (
    <label className="flex flex-col gap-1">
      <span className="text-xs text-muted-foreground">{label}</span>
      {children}
      {problem && <span className="text-xs text-destructive">{problem}</span>}
    </label>
  );
}

function HeldRow(props: { field: Field; form: PresetForm; pipeTypes: string[]; mixed: boolean; problem?: string; onHeld: (on: boolean) => void; onValue: (v: string | boolean) => void }) {
  const { field, form, pipeTypes, mixed, problem, onHeld, onValue } = props;
  const key = field.key as InputKey;
  const held = Boolean(form.held[key]);
  const value = form.values[key];
  const id = `preset-${key}`;
  return (
    <div className="py-0.5">
      <div className={cn("grid grid-cols-[1.25rem_minmax(0,1fr)_9.5rem] items-center gap-x-2", !held && "text-muted-foreground")}>
        <input type="checkbox" aria-label={`The preset holds ${field.label}`} checked={held} disabled={mixed && !held} onChange={(e) => onHeld(e.target.checked)} />
        <label htmlFor={id} className="flex min-w-0 items-center gap-1 text-sm" title={mixed ? "The scans differ on it: type a value to hold it" : field.help}>
          <span className="truncate">{field.label}</span>
          {field.unit && <span className="shrink-0 text-xs">{field.unit}</span>}
        </label>
        {field.kind === "check" ? (
          <select id={id} value={value ? "on" : "off"} disabled={!held} onChange={(e) => onValue(e.target.value === "on")} className="h-8 w-full rounded-md border border-input bg-surface px-2 disabled:opacity-50">
            <option value="on">On</option>
            <option value="off">Off</option>
          </select>
        ) : field.kind === "choice" ? (
          <select id={id} value={String(value ?? "")} disabled={!held} onChange={(e) => onValue(e.target.value)} className="h-8 w-full rounded-md border border-input bg-surface px-2 disabled:opacity-50">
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
          <Input
            id={id}
            inputMode="decimal"
            value={typeof value === "string" ? value : ""}
            placeholder={mixed ? "the scans differ" : field.kind === "optional" ? "none" : undefined}
            aria-invalid={Boolean(problem)}
            onChange={(e) => {
              onValue(e.target.value);
              if (!held) onHeld(true);   // typing a value holds it
            }}
            className={cn(!held && "opacity-60")}
          />
        )}
      </div>
      {problem && <p className="mt-0.5 pl-7 text-xs text-destructive">{problem}</p>}
    </div>
  );
}
