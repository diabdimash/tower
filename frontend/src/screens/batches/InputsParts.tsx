// The batch's Inputs view around its table: its tools on the toolbar (which columns show,
// filling from a preset, reapplying one, a sheet, auto corrosion rates), a column
// header's "n values" that sets one value on the scans chosen, and the line under the table naming
// what every scan shares. Every change is previewed (which scans it changes, which answers it makes
// stale) before it is saved, through the bulk inputs API.
import { Calculator, Check, ChevronDown, Columns3, FileSpreadsheet, ListRestart, Loader2 } from "lucide-react";
import { useEffect, useMemo, useState, type ReactNode } from "react";

import { applyBulkChange, fetchBulkSheet, previewBulkChange, type BatchRow, type BulkOutcome, type BulkSheet } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { cn } from "@/lib/utils";

import { FIELDS, LABELS, type InputKey } from "../assessment/inputFields";
import { PresetChooser } from "../assessment/PresetPicker";
import { outcomeText } from "./AutoRates";
import { toValues, type Typed } from "./bulkDraft";
import { feeds, nowText, type InputsView } from "./inputsView";
import type { Column } from "./tableState";
import { errorText, refusal } from "@/lib/errors";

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
/**
 * The Inputs view's tools, on the toolbar's right: which columns show (v1's, v1's and the other inputs
 * that differ, or every input), and filling inputs: from a preset, reapplying the presets the scans
 * have drifted from, each scan's min real value from a sheet, each scan's auto corrosion rate.
 */
export function InputsTools(props: {
  rows: BatchRow[];
  targets: Targets;
  cols: "v1" | "differ" | "all";
  differing: number;
  onCols: (cols: "v1" | "differ" | "all") => void;
  onFill: (preset: { id: string; name: string }, ids: string[]) => void;
  onSheet: () => void;
  onAutoRates: () => void;
  panelOpen?: boolean;   // the inputs panel has its own preset filling
}) {
  const { rows, targets, cols, differing, onCols, onFill, onSheet, onAutoRates, panelOpen } = props;
  const [menu, setMenu] = useState(false);
  const [colsMenu, setColsMenu] = useState(false);
  const drifted = rows.filter((r) => r.preset && r.changed_from_preset.length > 0);
  const first = drifted[0]?.preset;
  const options: ["v1" | "differ" | "all", string, string][] = [
    ["v1", "v1 columns", "Preset, ID, OD, wall, corrosion rate, min real, years and s, as v1 shows them"],
    ["differ", differing ? `v1 + ${differing} that differ` : "v1 + those that differ (none)", "v1's columns, then the other inputs whose values differ across the batch"],
    ["all", "All inputs", "Every input"],
  ];
  const now = options.find(([v]) => v === cols)!;
  return (
    <div className="ml-auto flex shrink-0 items-center gap-2">
      <Popover open={colsMenu} onOpenChange={setColsMenu}>
        <PopoverTrigger asChild>
          <Button variant="outline" size="sm" title="Which input columns show">
            <Columns3 />
            {cols === "v1" ? "v1 columns" : cols === "differ" ? `+ ${differing} differ` : "All inputs"}
            <ChevronDown />
          </Button>
        </PopoverTrigger>
        <PopoverContent align="end" className="w-80 p-1 text-sm" role="radiogroup" aria-label="Input columns">
          {options.map(([value, text, hint]) => (
            <button
              key={value}
              type="button"
              role="radio"
              aria-checked={cols === value}
              onClick={() => (setColsMenu(false), onCols(value))}
              className="flex w-full items-start gap-2.5 rounded-md px-2 py-1.5 text-left hover:bg-muted"
            >
              <Check className={cn("mt-0.5 size-4 shrink-0", now[0] !== value && "invisible")} />
              <span className="flex flex-col">
                <span>{text}</span>
                <span className="text-xs text-muted-foreground">{hint}</span>
              </span>
            </button>
          ))}
        </PopoverContent>
      </Popover>
      {!panelOpen && <PresetChooser compact note={`Fills the inputs the preset holds on ${targets.text}, and makes it their preset.`} onChoose={(p) => onFill(p, targets.ids)} />}
      <Popover open={menu} onOpenChange={setMenu}>
        <PopoverTrigger asChild>
          <Button variant="outline" size="sm">
            Fill
            <ChevronDown />
          </Button>
        </PopoverTrigger>
        <PopoverContent align="end" className="w-80 p-1 text-sm">
          <MenuButton
            icon={<FileSpreadsheet />}
            title="Min real values from a sheet…"
            note="Each scan its own: download a sheet, fill it in Excel, load it back"
            onClick={() => (setMenu(false), onSheet())}
          />
          <MenuButton icon={<Calculator />} title="Auto corrosion rate for each scan…" note={`From each one's readings, on ${targets.text}`} onClick={() => (setMenu(false), onAutoRates())} />
          <MenuButton
            icon={<ListRestart />}
            title={first ? `Reapply ${first.name}…` : "Reapply presets…"}
            note={first ? `To the ${drifted.filter((r) => r.preset!.id === first.id).length} of its scans changed since it filled them` : "No scan has changed since its preset filled it"}
            disabled={!first}
            onClick={() => {
              setMenu(false);
              if (first) onFill(first, drifted.filter((r) => r.preset!.id === first.id).map((r) => r.scan.id));
            }}
          />
        </PopoverContent>
      </Popover>
    </div>
  );
}

function MenuButton({ icon, title, note, onClick, disabled }: { icon: ReactNode; title: string; note: string; onClick: () => void; disabled?: boolean }) {
  return (
    <button type="button" disabled={disabled} onClick={onClick} className="flex w-full items-start gap-2.5 rounded-md px-2 py-1.5 text-left hover:bg-muted disabled:opacity-50 [&_svg]:mt-0.5 [&_svg]:size-4 [&_svg]:shrink-0 [&_svg]:text-muted-foreground">
      {icon}
      <span className="flex flex-col">
        <span>{title}</span>
        <span className="text-xs text-muted-foreground">{note}</span>
      </span>
    </button>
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
      setFailed(errorText(e));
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
export function SameLine({ view, total }: { view: InputsView; total: number }) {
  return (
    <p className="text-xs leading-5 text-muted-foreground">
      {view.same.length > 0 && (
        <>
          Same on all {total - view.without} with inputs, and not shown: <span className="text-foreground">{view.same.map((s) => s.text).join(", ")}</span>.{" "}
        </>
      )}
      {view.without > 0 && `${view.without} without inputs yet.`}
    </p>
  );
}
