// One inputs panel for the flaws selected in a flaw batch, as corrosion's is
// for scans: an input they share shows its value, one they differ on says how
// many values it has and is left alone unless typed in. A fatigue preset fills
// the inputs it holds (and with a water depth, chooses each flaw's histogram at
// that depth). Before Apply the panel says what the change would do; Apply
// saves only what was typed, on every flaw or (if a value is refused for any)
// none.
import { Check, Dot, ListRestart, Loader2, Undo2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import {
  ApiFailure, applyFlawBulkChange, fetchFatiguePresets, fetchFlawBulkSheet, previewFlawBulkChange,
  type FatiguePreset, type FlawBulkOutcome, type FlawBulkSheet,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

import { GROUPS, type FlawField, type FlawKey } from "../flaws/flawFields";
import { mixedNote, outcomeText, shown, toValues, typedKeys, withPreset, type Typed } from "./flawBatch";

const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });

type Props = { flawIds: string[]; onClose: () => void; onDone: (text: string) => void };

export function FlawBulkInputs({ flawIds, onClose, onDone }: Props) {
  const [sheet, setSheet] = useState<FlawBulkSheet | null>(null);
  const [presets, setPresets] = useState<FatiguePreset[]>([]);
  const [failed, setFailed] = useState<string | null>(null);
  const [typed, setTyped] = useState<Typed>({});
  const [preset, setPreset] = useState<FatiguePreset | null>(null);
  const [preview, setPreview] = useState<{ outcome: FlawBulkOutcome } | { refused: Record<string, string>; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    fetchFlawBulkSheet(flawIds).then(setSheet, (e: unknown) => setFailed(why(e)));
    fetchFatiguePresets().then(setPresets, () => undefined);
  }, [flawIds]);

  const { values, problems } = useMemo(() => toValues(typed), [typed]);
  const changing = sheet ? typedKeys(typed, sheet) : [];
  const local = Object.keys(problems).length > 0;

  // What the change would do, worked out by the backend a moment after typing stops
  useEffect(() => {
    setPreview(null);
    if (!sheet || local || (!changing.length && !preset)) return;
    let current = true;
    const timer = setTimeout(() => {
      previewFlawBulkChange({ flaw_ids: flawIds, values, preset_id: preset?.id ?? null }).then(
        (outcome) => current && setPreview({ outcome }),
        (e: unknown) => current && setPreview(refusal(e)),
      );
    }, 300);
    return () => {
      current = false;
      clearTimeout(timer);
    };
  }, [JSON.stringify(values), preset?.id, sheet, local]);   // eslint-disable-line react-hooks/exhaustive-deps

  async function apply() {
    setBusy(true);
    try {
      const outcome = await applyFlawBulkChange({ flaw_ids: flawIds, values, preset_id: preset?.id ?? null });
      onDone(`${preset ? `Filled from ${preset.name}` : "Inputs set"}: ${outcomeText(outcome, flawIds.length, true)}`);
    } catch (e) {
      setPreview(refusal(e));
      setBusy(false);
    }
  }

  const refused = preview && "refused" in preview ? preview.refused : {};
  const set = (key: FlawKey, value: string | boolean) => setTyped((t) => ({ ...t, [key]: value }));
  const undo = (key: FlawKey) => setTyped(({ [key]: _, ...rest }) => rest);
  const n = flawIds.length;
  const moves = preview && "outcome" in preview && (preview.outcome.changed.length > 0 || preview.outcome.depth_moves.length > 0);

  return (
    <Dialog
      title={`Inputs for ${n} flaw${n === 1 ? "" : "s"}`}
      onClose={onClose}
      closable={!busy}
      className="max-w-4xl"
      footer={
        <>
          <span className={cn("mr-auto min-w-0 text-xs", preview && "refused" in preview ? "text-destructive" : "text-muted-foreground")}>
            {local
              ? "Some values typed can't be inputs: see them above."
              : !changing.length && !preset
                ? "Type in an input to set it on every flaw; inputs left alone stay as each flaw has them."
                : !preview
                  ? "Working out what that changes…"
                  : "refused" in preview
                    ? preview.text
                    : outcomeText(preview.outcome, n)}
          </span>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button onClick={() => void apply()} disabled={busy || local || !moves}>
            {busy ? <Loader2 className="animate-spin" /> : <Check />}
            Apply
          </Button>
        </>
      }
    >
      {failed && <p className="text-destructive">Couldn't read their inputs: {failed}</p>}
      {!sheet && !failed && <p className="text-muted-foreground">Reading their inputs…</p>}
      {sheet && (
        <div className="flex flex-col gap-3">
          <div className="flex flex-wrap items-center gap-2 text-sm">
            <select
              aria-label="Fill from a fatigue preset"
              value={preset?.id ?? ""}
              onChange={(e) => {
                const chosen = presets.find((p) => p.id === e.target.value) ?? null;
                setPreset(chosen);
                if (chosen) setTyped((t) => withPreset(t, chosen.inputs));
              }}
              className="h-8 max-w-72 rounded-md border bg-surface px-2"
            >
              <option value="">{presets.length ? "Fill from a fatigue preset…" : "No fatigue presets yet"}</option>
              {[...presets]
                .sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }))
                .map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                    {p.water_depth_ft ? ` (${depthFormat.format(p.water_depth_ft)} ft)` : ""}
                  </option>
                ))}
            </select>
            {preset ? (
              <span className="flex items-center gap-1">
                Filling from <b>{preset.name}</b>
                {preset.water_depth_ft ? `, and the histograms at ${depthFormat.format(preset.water_depth_ft)} ft` : ""}
                <Button variant="ghost" size="sm" onClick={() => setPreset(null)} title="Don't make it their preset or choose its depth (the values filled stay typed)">
                  <ListRestart />
                  Not as their preset
                </Button>
              </span>
            ) : (
              <span className="text-muted-foreground">{presetsText(sheet.presets)}</span>
            )}
          </div>
          {sheet.without_inputs.length > 0 && (
            <p className="text-xs text-muted-foreground">
              {sheet.without_inputs.length} of them have no inputs yet: they take v2's defaults for anything not typed here.
            </p>
          )}
          <div className="grid gap-x-8 gap-y-3 md:grid-cols-2">
            {GROUPS.map((group) => (
              <section key={group.id}>
                <h3 className="mb-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">{group.title}</h3>
                {group.fields.map((field) => (
                  <Row key={field.key} field={field} sheet={sheet} typed={typed} problem={problems[field.key] ?? refused[field.key]} onSet={set} onUndo={undo} />
                ))}
              </section>
            ))}
          </div>
        </div>
      )}
    </Dialog>
  );
}

function Row(props: { field: FlawField; sheet: FlawBulkSheet; typed: Typed; problem?: string; onSet: (k: FlawKey, v: string | boolean) => void; onUndo: (k: FlawKey) => void }) {
  const { field, sheet, typed, problem, onSet, onUndo } = props;
  const key = field.key;
  const value = shown(key, sheet, typed);
  const mixed = mixedNote(key, sheet, typed);
  const isTyped = key in typed;
  const id = `flaw-bulk-${key}`;
  const select = "h-8 w-full rounded-md border border-input bg-surface px-2";
  const control =
    field.kind === "check" ? (
      <select id={id} value={isTyped || !mixed ? (value ? "on" : "off") : ""} onChange={(e) => onSet(key, e.target.value === "on")} className={select}>
        {mixed && !isTyped && <option value="">mixed ({mixed})</option>}
        <option value="on">Yes</option>
        <option value="off">No</option>
      </select>
    ) : field.kind === "choice" ? (
      <select id={id} value={String(value)} onChange={(e) => onSet(key, e.target.value)} className={select}>
        {mixed && !isTyped && <option value="">mixed ({mixed})</option>}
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
        value={String(value)}
        aria-invalid={Boolean(problem)}
        placeholder={mixed ? `mixed (${mixed})` : field.kind === "optional" ? "none" : undefined}
        onChange={(e) => onSet(key, e.target.value)}
        className={cn("text-right", mixed && !isTyped && "placeholder:italic")}
      />
    );
  return (
    <div className="py-0.5">
      <div className="grid grid-cols-[minmax(0,1fr)_9.5rem_1.75rem] items-center gap-x-2">
        <label htmlFor={id} className="flex min-w-0 items-center gap-1 text-sm" title={field.help}>
          <span className="truncate">{field.label}</span>
          {field.unit && <span className="shrink-0 text-xs text-muted-foreground">{field.unit}</span>}
          {isTyped && <Dot className="-mx-1 size-5 shrink-0 text-primary" aria-label="typed" />}
        </label>
        {control}
        {isTyped ? (
          <Button variant="ghost" size="icon" className="size-7" title="Leave as each flaw has it" onClick={() => onUndo(key)}>
            <Undo2 className="size-3.5" />
          </Button>
        ) : (
          <span />
        )}
      </div>
      {problem && <p className="mt-0.5 text-xs text-destructive">{problem}</p>}
    </div>
  );
}

const why = (e: unknown) => (e instanceof ApiFailure ? e.body.detail : String(e));

function presetsText(presets: Record<string, number>): string {
  const named = Object.entries(presets).filter(([name]) => name);
  if (!named.length) return "None of them was filled from a fatigue preset";
  return `Now: ${named.map(([name, count]) => `${name} (${count})`).join(", ")}${presets[""] ? `, no preset (${presets[""]})` : ""}`;
}

function refusal(e: unknown): { refused: Record<string, string>; text: string } {
  if (e instanceof ApiFailure && e.body.problems?.length) {
    const refused: Record<string, string> = {};   // an input refused for flaws with different values gets each reason
    for (const p of e.body.problems) {
      const key = String(p.loc[p.loc.length - 1]);
      refused[key] = refused[key] ? `${refused[key]}; ${p.msg}` : p.msg;
    }
    return { refused, text: `Not possible: ${e.body.problems.length === 1 ? e.body.problems[0]!.msg : "see the inputs marked above"}. Nothing would be saved.` };
  }
  return { refused: {}, text: why(e) };
}
