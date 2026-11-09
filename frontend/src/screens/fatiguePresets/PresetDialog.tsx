// Making or editing a fatigue preset: its name and description, a water depth
// it may hold, then each input with a tick for whether the preset holds it,
// and its value. Editing never changes a flaw filled from it: the flaw then
// shows where it differs. Deleting leaves those flaws' inputs as they are.
import { Loader2, Save, Trash2 } from "lucide-react";
import { useState, type ReactNode } from "react";

import { ApiFailure, createFatiguePreset, deleteFatiguePreset, updateFatiguePreset, type FatiguePreset, type FatiguePresetUse } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

import { GROUPS, type FlawField, type FlawKey } from "../flaws/flawFields";
import { toDraft, type PresetForm } from "./presetForm";

type Props = {
  title: string;
  start: PresetForm;
  editing?: FatiguePresetUse;          // an existing preset, with how many flaws were filled from it
  depthHint?: string;                  // what the water depth would be from (the flaw's histogram, say)
  onClose: () => void;
  onSaved: (preset: FatiguePreset) => void;
  onDeleted?: (text: string) => void;
};

const plural = (n: number, one: string, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;

export function PresetDialog({ title, start, editing, depthHint, onClose, onSaved, onDeleted }: Props) {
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
      onSaved(editing ? await updateFatiguePreset(editing.preset.id, out.draft) : await createFatiguePreset(out.draft));
    } catch (e) {
      if (e instanceof ApiFailure && e.body.problems?.length) {
        setProblems(Object.fromEntries(e.body.problems.map((p) => [String(p.loc[p.loc.length - 1]), p.msg])));
      } else setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
      setBusy(false);
    }
  }

  async function remove() {
    if (!editing) return;
    setBusy(true);
    try {
      const told = await deleteFatiguePreset(editing.preset.id);
      onDeleted?.(`${told.name} deleted${told.flaws_left ? `; the ${plural(told.flaws_left, "flaw")} filled from it keep their inputs` : ""}.`);
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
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
              {editing.flaws
                ? `${plural(editing.flaws, "flaw")} ${editing.flaws === 1 ? "was" : "were"} filled from it; they keep their inputs and no longer name it.`
                : "No flaw was filled from it."}
              <Button variant="destructive" size="sm" onClick={() => void remove()} disabled={busy}>
                Delete it
              </Button>
              <Button variant="ghost" size="sm" onClick={() => setDeleting(false)} disabled={busy}>
                Keep it
              </Button>
            </span>
          )}
          {!deleting && <span className="text-xs text-muted-foreground">{plural(heldCount, "input")} held</span>}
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
        <div className="grid gap-3 md:grid-cols-[2fr_3fr_1fr]">
          <Labelled label="Name" problem={problems.name}>
            <Input value={form.name} maxLength={200} onChange={(e) => set({ name: e.target.value })} autoFocus />
          </Labelled>
          <Labelled label="Description (optional)">
            <Input value={form.description} maxLength={2000} onChange={(e) => set({ description: e.target.value })} />
          </Labelled>
          <Labelled label="Water depth (optional)" problem={problems.water_depth_ft}>
            <div className="relative">
              <Input inputMode="decimal" className="pr-7 text-right" value={form.waterDepth} placeholder="none" onChange={(e) => set({ waterDepth: e.target.value })} />
              <span className="pointer-events-none absolute inset-y-0 right-2 flex items-center text-xs text-muted-foreground">ft</span>
            </div>
          </Labelled>
        </div>
        <p className="text-xs text-muted-foreground">
          With a water depth, applying the preset also chooses the flaw's histogram at that depth, from the flaw's own source and zone.
          {depthHint ? ` ${depthHint}` : ""}
        </p>
        {editing && editing.flaws > 0 && (
          <p className="text-xs text-muted-foreground">
            {plural(editing.flaws, "flaw")} {editing.flaws === 1 ? "was" : "were"} filled from it. Saving changes the preset only: each of them then shows where it differs, and
            can be filled from it again on its screen.
          </p>
        )}
        {problems.inputs && <p className="text-sm text-destructive">{problems.inputs}</p>}
        <div className="grid gap-x-8 gap-y-3 md:grid-cols-2">
          {GROUPS.map((group) => (
            <section key={group.id}>
              <h3 className="mb-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">{group.title}</h3>
              {group.id === "crack" && <p className="mb-1 text-xs text-muted-foreground">A crack's size and place are usually the flaw's own.</p>}
              {group.fields.map((field) => (
                <HeldRow
                  key={field.key}
                  field={field}
                  form={form}
                  problem={problems[field.key]}
                  onHeld={(on) => set({ held: { ...form.held, [field.key]: on } })}
                  onValue={(v) => set({ values: { ...form.values, [field.key]: v }, held: { ...form.held, [field.key]: true } })}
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

function Labelled({ label, problem, children }: { label: string; problem?: string; children: ReactNode }) {
  return (
    <label className="flex flex-col gap-1">
      <span className="text-xs text-muted-foreground">{label}</span>
      {children}
      {problem && <span className="text-xs text-destructive">{problem}</span>}
    </label>
  );
}

/** One input: whether the preset holds it, and its value (setting a value holds it). */
function HeldRow(props: { field: FlawField; form: PresetForm; problem?: string; onHeld: (on: boolean) => void; onValue: (v: string | boolean) => void }) {
  const { field, form, problem, onHeld, onValue } = props;
  const key = field.key as FlawKey;
  const held = Boolean(form.held[key]);
  const value = form.values[key];
  const id = `fatigue-preset-${key}`;
  const select = "h-8 w-full rounded-md border border-input bg-surface px-2";
  return (
    <div className="py-0.5">
      <div className={cn("grid grid-cols-[1.25rem_minmax(0,1fr)_9.5rem] items-center gap-x-2", !held && "text-muted-foreground")}>
        <input type="checkbox" aria-label={`The preset holds ${field.label}`} checked={held} onChange={(e) => onHeld(e.target.checked)} />
        <label htmlFor={id} className="flex min-w-0 items-center gap-1 text-sm" title={field.help}>
          <span className="truncate">{field.label}</span>
          {field.unit && <span className="shrink-0 text-xs">{field.unit}</span>}
        </label>
        {field.kind === "check" ? (
          <select id={id} value={value ? "on" : "off"} onChange={(e) => onValue(e.target.value === "on")} className={cn(select, !held && "opacity-60")}>
            <option value="on">Yes</option>
            <option value="off">No</option>
          </select>
        ) : field.kind === "choice" ? (
          <select id={id} value={String(value ?? "")} onChange={(e) => onValue(e.target.value)} className={cn(select, !held && "opacity-60")}>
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
          <Input
            id={id}
            inputMode="decimal"
            value={typeof value === "string" ? value : ""}
            placeholder={field.kind === "optional" ? "none" : undefined}
            aria-invalid={Boolean(problem)}
            onChange={(e) => onValue(e.target.value)}
            className={cn("text-right", !held && "opacity-60")}
          />
        )}
      </div>
      {problem && <p className="mt-0.5 pl-7 text-xs text-destructive">{problem}</p>}
    </div>
  );
}
