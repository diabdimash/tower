// One fatigue preset beside the cards (laid out as the corrosion preset panel): a
// new one copied from another (or empty), its name, water depth and description, the values it sets in
// v1's groups (each removable, the group's others added by their chips; a custom Paris law and the
// analysis settings folded), how many flaws were filled from it and how many differ now, and Save or
// Delete. Editing one never changes a flaw.
import { ChevronDown, Copy, Loader2, Plus, Trash2, X } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";

import { ApiFailure, createFatiguePreset, deleteFatiguePreset, updateFatiguePreset, type FatiguePreset, type FatiguePresetUse } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { guardLeaving, mayLeave } from "@/lib/leaving";
import { cn } from "@/lib/utils";

import { FIELDS, GROUPS, type FlawField, type FlawKey } from "../flaws/flawFields";
import { toDraft, type PresetForm } from "./presetForm";
import { errorText } from "@/lib/errors";

const selectClass = "h-8 w-full rounded-[4px] border border-input bg-surface px-2 text-[13px]";

type Props = {
  start: PresetForm;
  editing?: FatiguePresetUse;
  onClose: () => void;
  onSaved: (preset: FatiguePreset, text: string) => void;
  onDeleted: (text: string) => void;
  onShowFlaws: (presetId: string) => void;
  presets: FatiguePresetUse[];               // to copy a new one from
  copiedFrom: FatiguePresetUse | null;
  onCopyFrom: (presetId: string) => void;
};

export function FatiguePresetPanel({ start, editing, onClose, onSaved, onDeleted, onShowFlaws, presets, copiedFrom, onCopyFrom }: Props) {
  const [form, setForm] = useState<PresetForm>(start);
  const [problems, setProblems] = useState<Record<string, string>>({});
  const [failed, setFailed] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [rareOpen, setRareOpen] = useState(false);
  const set = (patch: Partial<PresetForm>) => setForm((f) => ({ ...f, ...patch }));
  const dirty = JSON.stringify(form) !== JSON.stringify(start);
  // Changes not saved are asked about before anything closes the panel: another preset, ×, another page
  useEffect(() => (dirty ? guardLeaving(async () => window.confirm("This preset has changes not saved. Discard them?")) : undefined), [dirty]);
  const held = FIELDS.filter((f) => form.held[f.key]);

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
      else setFailed(errorText(e));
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
      setFailed(errorText(e));
      setBusy(false);
    }
  }

  const hold = (keys: FlawKey[], on: boolean) => set({ held: { ...form.held, ...Object.fromEntries(keys.map((k) => [k, on])) } });
  const row = (field: FlawField) => (
    <ValueRow
      key={field.key}
      field={field}
      form={form}
      problem={problems[field.key]}
      onValue={(v) => set({ values: { ...form.values, [field.key]: v } })}
      onDrop={() => hold([field.key], false)}
    />
  );
  const chips = (fields: FlawField[]) => {
    const left = fields.filter((f) => !form.held[f.key]);
    return left.length ? (
      <div className="mt-1.5 flex flex-wrap gap-1">
        {left.map((f) => (
          <button
            key={f.key}
            type="button"
            onClick={() => hold([f.key], true)}
            title={`Set ${f.label} too`}
            className="inline-flex items-center gap-1 rounded-full border border-dashed px-2 text-[11px] leading-5 text-muted-foreground hover:border-link hover:text-link"
          >
            <Plus className="size-3" />
            {f.label}
          </button>
        ))}
      </div>
    ) : null;
  };
  const rare = GROUPS.filter((g) => RARE.includes(g.id));
  const rareHeld = rare.flatMap((g) => g.fields).filter((f) => form.held[f.key]).length;

  return (
    <aside className="sticky top-11 flex h-[calc(100vh-2.75rem-1.75rem)] w-[380px] shrink-0 flex-col border-l bg-surface" aria-label={editing ? `Fatigue preset ${editing.preset.name}` : "New fatigue preset"}>
      <div className="flex min-h-0 flex-1 flex-col scroll-quiet overflow-y-auto">
        <div className="flex items-start gap-2 px-4 pt-4">
          <div className="min-w-0 flex-1">
            <p className="t-label">{editing ? "Fatigue preset" : "New fatigue preset"}</p>
            <p className="truncate text-[15px] font-semibold" title={form.name}>
              {form.name || "Unnamed"}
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
              <option value="">Nothing: start empty</option>
              {presets.map((u) => (
                <option key={u.preset.id} value={u.preset.id}>
                  {u.preset.name}
                </option>
              ))}
            </select>
          </label>
        )}

        <div className="mx-4 mt-3 grid grid-cols-[1fr_7.5rem] gap-2 rounded-md border bg-muted p-2.5">
          <Labelled label="Name" problem={problems.name}>
            <Input value={form.name} onChange={(e) => set({ name: e.target.value })} autoFocus={!editing} className="h-8 bg-surface" />
          </Labelled>
          <Labelled label="Water depth, ft" problem={problems.water_depth_ft}>
            <Input
              inputMode="decimal"
              value={form.waterDepth}
              onChange={(e) => set({ waterDepth: e.target.value })}
              placeholder="the flaw's"
              title="With a depth, filling a flaw from it also chooses the flaw's histogram at that depth, from the flaw's own source and zone"
              className="h-8 bg-surface text-right font-mono"
            />
          </Labelled>
          <div className="col-span-2">
            <Labelled label="Description">
              <Input value={form.description} onChange={(e) => set({ description: e.target.value })} className="h-8 bg-surface" placeholder="Optional" />
            </Labelled>
          </div>
        </div>

        <div className="mt-3 flex items-baseline gap-2 border-t px-4 pt-3">
          <p className="t-label shrink-0 whitespace-nowrap">Values it sets</p>
          <span className="font-mono text-xs text-muted-foreground">{held.length}</span>
          <span className="ml-auto truncate text-[11px] text-muted-foreground" title="The inputs it leaves out, and the crack itself, keep each flaw's own values">
            the rest stay each flaw's own
          </span>
        </div>
        {problems.inputs && <p className="px-4 text-xs text-destructive">{problems.inputs}</p>}

        {GROUPS.filter((g) => g.id !== "crack" && !RARE.includes(g.id)).map((g) => (
          <Section key={g.id} title={g.title}>
            {g.fields.filter((f) => form.held[f.key]).map(row)}
            {chips(g.fields)}
          </Section>
        ))}

        <section className="border-t px-4 py-2.5">
          <button type="button" aria-expanded={rareOpen} onClick={() => setRareOpen((o) => !o)} className="flex w-full items-center gap-2 text-left">
            <span className="t-label">Rarely set</span>
            <span className="text-[11px] text-muted-foreground">custom Paris law, analysis{rareHeld ? ` · ${rareHeld} set` : ""}</span>
            <ChevronDown className={cn("ml-auto size-3.5 text-muted-foreground transition-transform", rareOpen && "rotate-180")} />
          </button>
          {rareOpen &&
            rare.map((g) => (
              <div key={g.id} className="mt-2">
                <p className="text-[11px] text-muted-foreground">{g.title}</p>
                {g.fields.filter((f) => form.held[f.key]).map(row)}
                {chips(g.fields)}
              </div>
            ))}
        </section>

        {editing && (
          <div className="border-t px-4 py-3 text-[13px]">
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
        {failed && <p className="px-4 pb-3 text-[13px] text-destructive">Not saved: {failed}</p>}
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

const RARE = ["paris", "analysis"];   // folded: a custom Paris law and the analysis settings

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
function ValueRow(props: { field: FlawField; form: PresetForm; problem?: string; onValue: (v: string | boolean) => void; onDrop: () => void }) {
  const { field, form, problem, onValue, onDrop } = props;
  const value = form.values[field.key];
  const id = `fpreset-${field.key}`;
  return (
    <div className="py-0.5">
      <div className="grid grid-cols-[minmax(0,1fr)_6.5rem_3.25rem_1.25rem] items-center gap-x-1.5">
        <label htmlFor={id} className="truncate text-[13px]" title={field.help ? `${field.label}: ${field.help}` : field.label}>
          {field.label}
        </label>
        {field.kind === "check" ? (
          <select id={id} value={value ? "on" : "off"} onChange={(e) => onValue(e.target.value === "on")} className={cn(selectClass, "col-span-2")}>
            <option value="on">Yes</option>
            <option value="off">No</option>
          </select>
        ) : field.kind === "choice" ? (
          <select id={id} value={String(value ?? "")} onChange={(e) => onValue(e.target.value)} className={cn(selectClass, "col-span-2")}>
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
          <>
            <Input
              id={id}
              inputMode="decimal"
              value={typeof value === "string" ? value : ""}
              placeholder={field.kind === "optional" ? "none" : undefined}
              aria-invalid={Boolean(problem)}
              onChange={(e) => onValue(e.target.value)}
              className="h-8 px-2 text-right font-mono tabular-nums"
            />
            <span className="truncate font-mono text-[11px] text-muted-foreground">{field.unit ?? ""}</span>
          </>
        )}
        <button type="button" title={`Stop setting ${field.label}`} onClick={onDrop} className="grid size-5 place-items-center rounded text-muted-foreground hover:bg-hover hover:text-destructive">
          <X className="size-3.5" />
        </button>
      </div>
      {problem && <p className="mt-0.5 text-xs text-destructive">{problem}</p>}
    </div>
  );
}
