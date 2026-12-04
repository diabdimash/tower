// The batch's Inputs view around its table (M9 slice 6): the preset line above (which preset the
// scans were filled from, how many differ from it, reapplying it or filling from another), a column
// header's "n values" that sets one value on the scans chosen, and the line under the table naming
// what every scan shares. Every change is previewed (which scans it changes, which answers it makes
// stale) before it is saved, through the bulk inputs API.
import { Calculator, Check, ListRestart, Loader2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import { ApiFailure, applyBulkChange, fetchBulkSheet, previewBulkChange, type BatchRow, type BulkOutcome, type BulkSheet } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { cn } from "@/lib/utils";

import { FIELDS, LABELS, type InputKey } from "../assessment/inputFields";
import { PresetChooser } from "../assessment/PresetPicker";
import { outcomeText, refusal } from "./BulkInputs";
import { toValues, type Typed } from "./bulkDraft";
import { feeds, nowText, type InputsView } from "./inputsView";
import type { Column } from "./tableState";

export type Targets = { ids: string[]; rows: BatchRow[]; text: string };   // "6 selected scans", "the 12 shown"
type Done = (outcome: BulkOutcome, what: string) => void;

type Preview = { outcome: BulkOutcome } | { refused: Record<string, string>; text: string } | null;

/** What a change would do, asked of the backend a moment after it stops changing; nothing saved. */
function usePreview(scanIds: string[], values: Record<string, unknown> | null, presetId: string | null): Preview {
  const [preview, setPreview] = useState<Preview>(null);
  const key = JSON.stringify([scanIds, values, presetId]);
  useEffect(() => {
    setPreview(null);
    if (!values) return;
    let current = true;
    const timer = setTimeout(() => {
      previewBulkChange({ scan_ids: scanIds, values, preset_id: presetId }).then(
        (outcome) => current && setPreview({ outcome }),
        (e: unknown) => current && setPreview(refusal(e)),
      );
    }, 250);
    return () => {
      current = false;
      clearTimeout(timer);
    };
  }, [key]);   // eslint-disable-line react-hooks/exhaustive-deps
  return preview;
}

/** A column header's "3 values": set one value for the scans chosen, or (the corrosion rate) each scan's own auto rate. */
export function SetColumn({ col, targets, onDone, onAutoRates }: { col: Column; targets: Targets; onDone: Done; onAutoRates: () => void }) {
  const [open, setOpen] = useState(false);
  const keys = col.keys ?? [];
  const differs = col.spread !== "same";
  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <button
          type="button"
          title={`Set ${col.hint ?? col.label} on ${targets.text}`}
          className={cn("font-sans text-[11px] font-normal normal-case tracking-normal hover:text-link hover:underline", differs ? "text-link" : "text-muted-foreground")}
        >
          {col.spread}
        </button>
      </PopoverTrigger>
      <PopoverContent align="end" className="w-80 p-3 text-sm">
        {open && <SetForm col={col} keys={keys} targets={targets} onClose={() => setOpen(false)} onDone={onDone} onAutoRates={() => (setOpen(false), onAutoRates())} />}
      </PopoverContent>
    </Popover>
  );
}

function SetForm({ col, keys, targets, onClose, onDone, onAutoRates }: { col: Column; keys: InputKey[]; targets: Targets; onClose: () => void; onDone: Done; onAutoRates: () => void }) {
  const [typed, setTyped] = useState<Typed>({});
  const [sheet, setSheet] = useState<BulkSheet | null>(null);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  const n = targets.ids.length;
  const needsSheet = keys.includes("pipe_type");
  useEffect(() => {
    if (needsSheet) fetchBulkSheet(targets.ids).then(setSheet, () => undefined);
  }, [needsSheet, targets.ids]);
  const { values, problems } = useMemo(() => toValues(typed), [typed]);
  const local = Object.keys(problems).length > 0;
  const preview = usePreview(targets.ids, Object.keys(values).length && !local ? values : null, null);
  const refused = preview && "refused" in preview ? preview.refused : {};
  const rate = keys.includes("corrosion_rate_lml_mm_per_yr");

  async function apply() {
    setBusy(true);
    try {
      onDone(await applyBulkChange({ scan_ids: targets.ids, values, preset_id: null }), `${col.hint ?? col.label} set`);
      onClose();
    } catch (e) {
      setFailed(refusal(e).text);
      setBusy(false);
    }
  }

  return (
    <form
      className="flex flex-col gap-2"
      onSubmit={(e) => {
        e.preventDefault();
        if (preview && "outcome" in preview && preview.outcome.changed.length) void apply();
      }}
    >
      <p>
        <b className="font-medium">{col.hint ?? col.label}</b> <span className="text-muted-foreground">· {targets.text}</span>
      </p>
      {keys.length === 1 && (
        <p className="text-xs text-muted-foreground">
          Now {nowText(targets.rows, keys[0]!).replace(/^All/, "all")} {feeds(keys[0]!)}
        </p>
      )}
      <p className="t-label mt-1">{`Set one value for ${n === 1 ? "it" : `all ${n}`}`}</p>
      {keys.length > 1 && <p className="-mt-1 text-[11px] text-muted-foreground">An input left empty stays as each scan has it.</p>}
      {keys.map((key) => {
        const field = FIELDS.find((f) => f.key === key)!;
        const value = typed[key];
        const problem = problems[key] ?? refused[key];
        const label = keys.length > 1 && (
          <span className="flex items-baseline justify-between text-xs">
            <span>{LABELS[key]}</span>
            <span className="text-muted-foreground">{nowText(targets.rows, key).replace(/\.$/, "")}</span>
          </span>
        );
        const set = (v: string | boolean | undefined) => setTyped(({ [key]: _, ...rest }) => (v === undefined || v === "" ? rest : { ...rest, [key]: v }));
        return (
          <label key={key} className="flex flex-col gap-0.5">
            {label}
            {field.kind === "check" || field.kind === "choice" ? (
              <select
                value={value === undefined ? "" : String(value === true ? "on" : value === false ? "off" : value)}
                onChange={(e) => set(e.target.value === "" ? undefined : field.kind === "check" ? e.target.value === "on" : e.target.value)}
                className="h-8 rounded-md border border-input bg-surface px-2"
              >
                <option value="">As each has it</option>
                {field.kind === "check" ? (
                  <>
                    <option value="on">On</option>
                    <option value="off">Off</option>
                  </>
                ) : (
                  (sheet?.pipe_types ?? []).map((p) => (
                    <option key={p} value={p}>
                      {p}
                    </option>
                  ))
                )}
              </select>
            ) : (
              <span className="relative">
                <Input
                  autoFocus={key === keys[0]}
                  inputMode="decimal"
                  value={typeof value === "string" ? value : ""}
                  aria-invalid={Boolean(problem)}
                  placeholder={field.kind === "optional" ? "empty for none" : undefined}
                  onChange={(e) => set(e.target.value)}
                  className="pr-14 font-mono"
                />
                {field.unit && <span className="pointer-events-none absolute top-2 right-2 font-mono text-[11px] text-muted-foreground">{field.unit}</span>}
              </span>
            )}
            {problem && <span className="text-xs text-destructive">{problem}</span>}
          </label>
        );
      })}
      {rate && (
        <Button type="button" variant="outline" size="sm" className="justify-start" onClick={onAutoRates}>
          <Calculator />
          Use each scan's own auto rate…
        </Button>
      )}
      {rate && <p className="text-[11px] text-muted-foreground">The auto rate is the nominal wall less the thinnest valid reading, over the years in service, never below the pipe type's floor.</p>}
      <p className={cn("min-h-4 text-xs", (preview && "refused" in preview) || failed ? "text-destructive" : "text-muted-foreground")}>
        {failed ?? (!Object.keys(values).length || local ? "" : !preview ? "Working out what that changes…" : "refused" in preview ? preview.text : outcomeText(preview.outcome, n))}
      </p>
      <div className="flex justify-end gap-2">
        <Button type="button" variant="ghost" size="sm" onClick={onClose} disabled={busy}>
          Cancel
        </Button>
        <Button type="submit" size="sm" disabled={busy || !preview || "refused" in preview || preview.outcome.changed.length === 0}>
          {busy ? <Loader2 className="animate-spin" /> : <Check />}
          Set for {n}
        </Button>
      </div>
    </form>
  );
}

/** Above the table: the preset the scans were filled from, how many differ from it, reapplying it or filling from another. */
export function PresetLine({ rows, targets, onFill }: { rows: BatchRow[]; targets: Targets; onFill: (preset: { id: string; name: string }, ids: string[]) => void }) {
  const byPreset = new Map<string, { name: string; rows: BatchRow[] }>();
  for (const r of rows) {
    const id = r.preset?.id ?? "";
    byPreset.set(id, { name: r.preset?.name ?? "no preset", rows: [...(byPreset.get(id)?.rows ?? []), r] });
  }
  const only = byPreset.size === 1 ? [...byPreset.entries()][0]! : null;
  const differ = rows.filter((r) => r.preset && r.changed_from_preset.length > 0);
  return (
    <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-[13px]">
      <span className="t-label">Preset</span>
      {only && only[0] ? (
        <>
          <span className="rounded-[4px] border bg-surface px-1.5 py-0.5">{only[1].name}</span>
          <span className="text-muted-foreground">
            on all {rows.length}
            {differ.length ? ` · ${differ.length === rows.length ? `all ${rows.length}` : differ.length} differ from it` : " · none differs from it"}
          </span>
        </>
      ) : (
        <span className="text-muted-foreground">
          {[...byPreset.values()]
            .sort((a, b) => b.rows.length - a.rows.length)
            .map((p) => `${p.name} (${p.rows.length})`)
            .join(", ")}
        </span>
      )}
      {differ.length > 0 && (
        <Button
          variant="ghost"
          size="sm"
          title="Fill each scan that differs from its preset from that preset again"
          onClick={() => {
            // Each preset reapplied to its own scans; with one preset that is one change
            const first = differ[0]!.preset!;
            onFill(first, differ.filter((r) => r.preset!.id === first.id).map((r) => r.scan.id));
          }}
        >
          <ListRestart />
          {byPreset.size === 1 ? "Reapply to all…" : `Reapply ${differ[0]!.preset!.name}…`}
        </Button>
      )}
      <PresetChooser compact note={`Fills the inputs the preset holds on ${targets.text}, and makes it their preset.`} onChoose={(p) => onFill(p, targets.ids)} />
    </div>
  );
}

/** Before a preset fills scans: what it changes, then Apply. */
export function FillFromPreset({ preset, ids, onClose, onDone }: { preset: { id: string; name: string }; ids: string[]; onClose: () => void; onDone: Done }) {
  const preview = usePreview(ids, {}, preset.id);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  const n = ids.length;
  async function apply() {
    setBusy(true);
    try {
      onDone(await applyBulkChange({ scan_ids: ids, values: {}, preset_id: preset.id }), `Filled from ${preset.name}`);
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
      setBusy(false);
    }
  }
  return (
    <Dialog
      title={`Fill ${n} scan${n === 1 ? "" : "s"} from ${preset.name}?`}
      onClose={onClose}
      closable={!busy}
      className="max-w-md"
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button onClick={() => void apply()} disabled={busy || !preview || "refused" in preview || preview.outcome.changed.length === 0}>
            {busy ? <Loader2 className="animate-spin" /> : <Check />}
            Fill {n}
          </Button>
        </>
      }
    >
      <p className="text-sm">Every input the preset holds is set on {n === 1 ? "the scan" : `each of the ${n}`}, and it becomes {n === 1 ? "its" : "their"} preset. Inputs the preset doesn't hold stay as they are.</p>
      <p className={cn("mt-2 text-sm", (preview && "refused" in preview) || failed ? "text-destructive" : "text-muted-foreground")}>
        {failed ?? (!preview ? "Working out what that changes…" : "refused" in preview ? preview.text : outcomeText(preview.outcome, n))}
      </p>
    </Dialog>
  );
}

/** Under the table: what every scan with inputs shares and the table leaves out, and a way to show every input. */
export function SameLine({ view, all, total, onAll }: { view: InputsView; all: boolean; total: number; onAll: (all: boolean) => void }) {
  return (
    <p className="text-xs leading-5 text-muted-foreground">
      {!all && view.same.length > 0 && (
        <>
          Same on all {total - view.without} with inputs, and not shown: <span className="text-foreground">{view.same.map((s) => s.text).join(", ")}</span>.{" "}
        </>
      )}
      {view.without > 0 && `${view.without} without inputs yet. `}
      <button type="button" className="text-link hover:underline" onClick={() => onAll(!all)}>
        {all ? "Show only the inputs that differ" : "Show every input"}
      </button>
    </p>
  );
}
