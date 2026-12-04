// One inputs panel for the scans selected in a batch: an input they share
// shows its value, one they differ on says how many values it has and is left
// alone unless typed in. A preset fills the inputs it holds. Before Apply, the
// panel says which scans the change would alter and which answers it would
// make stale; Apply saves only what was typed, on every scan or (if a value is
// refused for any) none. Each scan's own auto corrosion rate is offered too.
import { Calculator, Check, Dot, ListRestart, Loader2, Undo2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import {
  ApiFailure,
  applyAutoRates,
  applyBulkChange,
  fetchAutoRates,
  fetchBulkSheet,
  previewBulkChange,
  type BulkOutcome,
  type BulkSheet,
  type Preset,
  type ScanRate,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

import { CHECKS, GROUPS, type Field, type InputKey } from "../assessment/inputFields";
import { PresetChooser } from "../assessment/PresetPicker";
import { SaveAsPreset } from "../presets/SaveAsPreset";
import { mixedNote, shown, toValues, typedKeys, withPreset, type Typed } from "./bulkDraft";

const three = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });

type Props = { scanIds: string[]; onClose: () => void; onDone: (outcome: BulkOutcome, what: string) => void };

export function BulkInputs({ scanIds, onClose, onDone }: Props) {
  const [sheet, setSheet] = useState<BulkSheet | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  const [typed, setTyped] = useState<Typed>({});
  const [preset, setPreset] = useState<Preset | null>(null);
  const [preview, setPreview] = useState<{ outcome: BulkOutcome } | { refused: Record<string, string>; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [rates, setRates] = useState(false);

  useEffect(() => {
    fetchBulkSheet(scanIds).then(setSheet, (e: unknown) => setFailed(e instanceof ApiFailure ? e.body.detail : String(e)));
  }, [scanIds]);

  const { values, problems } = useMemo(() => toValues(typed), [typed]);
  const changing = sheet ? typedKeys(typed, sheet) : [];
  const local = Object.keys(problems).length > 0;

  // What the change would do, worked out by the backend a moment after typing stops
  useEffect(() => {
    setPreview(null);
    if (!sheet || local || (!changing.length && !preset)) return;
    let current = true;
    const timer = setTimeout(() => {
      previewBulkChange({ scan_ids: scanIds, values, preset_id: preset?.id ?? null }).then(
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
      const outcome = await applyBulkChange({ scan_ids: scanIds, values, preset_id: preset?.id ?? null });
      onDone(outcome, preset ? `Filled from ${preset.name}` : "Inputs set");
    } catch (e) {
      setPreview(refusal(e));
      setBusy(false);
    }
  }

  const refused = preview && "refused" in preview ? preview.refused : {};
  const set = (key: InputKey, value: string | boolean) => setTyped((t) => ({ ...t, [key]: value }));
  const undo = (key: InputKey) => setTyped(({ [key]: _, ...rest }) => rest);
  const n = scanIds.length;

  if (rates) return <AutoRates scanIds={scanIds} onBack={() => setRates(false)} onDone={(o) => onDone(o, "Auto corrosion rates used")} />;

  return (
    <Dialog
      title={`Inputs for ${n} scan${n === 1 ? "" : "s"}`}
      onClose={onClose}
      closable={!busy}
      className="max-w-4xl"
      footer={
        <>
          <span className={cn("mr-auto min-w-0 text-xs", preview && "refused" in preview ? "text-destructive" : "text-muted-foreground")}>
            {local
              ? "Some values typed can't be inputs: see them above."
              : !changing.length && !preset
                ? "Type in an input to set it on every scan; inputs left alone stay as each scan has them."
                : !preview
                  ? "Working out what that changes…"
                  : "refused" in preview
                    ? preview.text
                    : outcomeText(preview.outcome, n)}
          </span>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button onClick={() => void apply()} disabled={busy || local || !preview || "refused" in preview || preview.outcome.changed.length === 0}>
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
            <PresetChooser
              onChoose={(p) => {
                setPreset(p);
                setTyped((t) => withPreset(t, p));
              }}
              note="Fills the inputs the preset holds, on every scan chosen, and makes it their preset. Change any of them after, if you need to."
            />
            {preset ? (
              <span className="flex items-center gap-1">
                Filling from <b>{preset.name}</b>
                <Button variant="ghost" size="sm" onClick={() => setPreset(null)} title="Don't make it their preset (the values filled stay typed)">
                  <ListRestart />
                  Not as their preset
                </Button>
              </span>
            ) : (
              <span className="text-muted-foreground">{presetsText(sheet.presets)}</span>
            )}
            <SaveAsPreset
              values={() => ({ ...sheet.agreed, ...values })}
              mixed={new Set(Object.keys(sheet.mixed).filter((k) => !(k in values)))}
            />
            <Button variant="outline" className="ml-auto" onClick={() => setRates(true)}>
              <Calculator />
              Auto corrosion rate for each…
            </Button>
          </div>
          {sheet.without_inputs.length > 0 && (
            <p className="text-xs text-muted-foreground">
              {sheet.without_inputs.length} of them have no inputs yet: they take the defaults for anything not typed here.
            </p>
          )}
          <div className="grid gap-x-8 gap-y-3 md:grid-cols-2">
            {GROUPS.map((group) => (
              <section key={group.title}>
                <h3 className="mb-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">{group.title}</h3>
                {group.fields.map((field) => (
                  <Row key={field.key} field={field} sheet={sheet} typed={typed} problem={problems[field.key] ?? refused[field.key]} onSet={set} onUndo={undo} />
                ))}
              </section>
            ))}
            <section>
              <h3 className="mb-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">Checks to run</h3>
              {CHECKS.map((field) => (
                <Row key={field.key} field={field} sheet={sheet} typed={typed} problem={refused[field.key]} onSet={set} onUndo={undo} />
              ))}
            </section>
          </div>
        </div>
      )}
    </Dialog>
  );
}

function Row(props: { field: Field; sheet: BulkSheet; typed: Typed; problem?: string; onSet: (k: InputKey, v: string | boolean) => void; onUndo: (k: InputKey) => void }) {
  const { field, sheet, typed, problem, onSet, onUndo } = props;
  const key = field.key;
  const value = shown(key, sheet, typed);
  const mixed = mixedNote(key, sheet, typed);
  const isTyped = key in typed;
  const id = `bulk-${key}`;
  const control =
    field.kind === "check" ? (
      <select
        id={id}
        value={isTyped || !mixed ? (value ? "on" : "off") : ""}
        onChange={(e) => onSet(key, e.target.value === "on")}
        className="h-8 w-full rounded-md border border-input bg-surface px-2"
      >
        {mixed && !isTyped && <option value="">mixed ({mixed})</option>}
        <option value="on">On</option>
        <option value="off">Off</option>
      </select>
    ) : field.kind === "choice" ? (
      <select id={id} value={String(value)} onChange={(e) => onSet(key, e.target.value)} className="h-8 w-full rounded-md border border-input bg-surface px-2">
        {mixed && !isTyped && <option value="">mixed ({mixed})</option>}
        {[...new Set([...sheet.pipe_types, ...(value ? [String(value)] : [])])].map((p) => (
          <option key={p} value={p}>
            {p}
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
        className={cn(mixed && !isTyped && "placeholder:italic")}
      />
    );
  return (
    <div className="py-0.5">
      <div className="grid grid-cols-[minmax(0,1fr)_9.5rem_1.75rem] items-center gap-x-2">
        <label htmlFor={id} className="flex min-w-0 items-center gap-1 text-sm" title={field.help}>
          <span className="truncate">{field.label}</span>
          {field.unit && <span className="shrink-0 text-xs text-muted-foreground">{field.unit}</span>}
          {isTyped && <Dot className="-mx-1 size-5 shrink-0 text-link" aria-label="typed" />}
        </label>
        {control}
        {isTyped ? (
          <Button variant="ghost" size="icon" className="size-7" title="Leave as each scan has it" onClick={() => onUndo(key)}>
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

/** Before an Apply: "Changes 12 of 20 scans (8 have these values already); 5 answers become stale". */
export function outcomeText(o: BulkOutcome, n: number): string {
  if (!o.changed.length) return `Every scan has these values already: nothing to change.`;
  const same = o.unchanged.length ? ` (${o.unchanged.length} have these values already)` : "";
  const stale = o.now_stale.length ? `; ${o.now_stale.length} up-to-date answer${o.now_stale.length === 1 ? "" : "s"} become${o.now_stale.length === 1 ? "s" : ""} stale` : "";
  return `Changes ${o.changed.length} of ${n} scan${n === 1 ? "" : "s"}${same}${stale}.`;
}

function presetsText(presets: Record<string, number>): string {
  const named = Object.entries(presets).filter(([name]) => name);
  if (!named.length) return "None of them was filled from a preset";
  return `Now: ${named.map(([name, count]) => `${name} (${count})`).join(", ")}${presets[""] ? `, no preset (${presets[""]})` : ""}`;
}

export function refusal(e: unknown): { refused: Record<string, string>; text: string } {
  if (e instanceof ApiFailure && e.body.problems?.length) {
    const refused: Record<string, string> = {};   // an input refused for scans with different values gets each reason
    for (const p of e.body.problems) {
      const key = String(p.loc[p.loc.length - 1]);
      refused[key] = refused[key] ? `${refused[key]}; ${p.msg}` : p.msg;
    }
    return { refused, text: `Not possible: ${e.body.problems.length === 1 ? e.body.problems[0]!.msg : "see the inputs marked above"}. Nothing would be saved.` };
  }
  return { refused: {}, text: e instanceof ApiFailure ? e.body.detail : String(e) };
}

/** Each scan's own auto corrosion rate, worked out on request; used only when asked. */
export function AutoRates({ scanIds, onBack, onDone }: { scanIds: string[]; onBack: () => void; onDone: (o: BulkOutcome) => void }) {
  const [rows, setRows] = useState<ScanRate[] | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    fetchAutoRates(scanIds).then(setRows, (e: unknown) => setFailed(e instanceof ApiFailure ? e.body.detail : String(e)));
  }, [scanIds]);
  const usable = rows?.filter((r) => r.rate) ?? [];
  const skipped = rows?.filter((r) => !r.rate) ?? [];

  async function use() {
    setBusy(true);
    try {
      onDone((await applyAutoRates(scanIds)).outcome);
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
      setBusy(false);
    }
  }

  return (
    <Dialog
      title="Auto corrosion rate for each scan"
      onClose={onBack}
      closable={!busy}
      className="max-w-3xl"
      footer={
        <>
          <span className="mr-auto text-xs text-muted-foreground">
            {rows && `${usable.length} with a rate${skipped.length ? `, ${skipped.length} without (left as they are)` : ""}`}
          </span>
          <Button variant="ghost" onClick={onBack} disabled={busy}>
            Back
          </Button>
          <Button onClick={() => void use()} disabled={busy || usable.length === 0}>
            {busy ? <Loader2 className="animate-spin" /> : <Check />}
            Use these rates
          </Button>
        </>
      }
    >
      <p className="mb-2 text-xs text-muted-foreground">
        Each scan's rate from its thinnest valid reading and its own saved inputs (nominal wall, years in service), raised to its pipe type's floor.
        Nothing is saved until you use them; each scan then gets its own rate.
      </p>
      {failed && <p className="text-destructive">{failed}</p>}
      {!rows && !failed && (
        <p className="flex items-center gap-2 text-muted-foreground">
          <Loader2 className="size-4 animate-spin" />
          Working out each scan's rate from its readings…
        </p>
      )}
      {rows && (
        <table className="w-full text-sm">
          <thead className="text-left text-xs text-muted-foreground">
            <tr className="border-b">
              <th className="w-2/5 py-1.5 pr-2 font-medium">Scan</th>
              <th className="px-2 py-1.5 text-right font-medium">Now (mm/yr)</th>
              <th className="px-2 py-1.5 text-right font-medium">Auto (mm/yr)</th>
              <th className="py-1.5 pl-2 font-medium">From</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.scan_id} className="border-b last:border-0">
                <td className="max-w-0 truncate py-1 pr-2" title={r.name}>
                  {r.name}
                </td>
                <td className="px-2 py-1 text-right text-muted-foreground tabular-nums">{three.format(r.current_mm_per_yr)}</td>
                <td className="px-2 py-1 text-right font-medium tabular-nums">{r.rate ? three.format(r.rate.rate_mm_per_yr) : "–"}</td>
                <td className="py-1 pl-2 text-xs text-muted-foreground">
                  {r.rate
                    ? `thinnest ${three.format(r.rate.thinnest_reading_mm)} mm over ${r.rate.years_service} years${r.rate.floored ? `; raised to the floor ${three.format(r.rate.floor_mm_per_yr)}` : ""}`
                    : <span className="text-destructive">{r.why}</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </Dialog>
  );
}
