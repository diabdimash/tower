// The inputs panel beside the batch's table, for the rows selected. What the scans share shows as a
// value; where they differ, their values show as chips with how many scans have each (a click on one
// sets it on all of them). Inputs come in their groups, each folding away, with a filter for the ones
// that differ and the ones changed here and a find box. The footer lists what will change, each with
// an undo, then what Apply would do (scans changed, answers made stale) before it saves anything.
import { Calculator, Undo2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import { applyBulkChange, fetchBulkSheet, previewBulkChange, type BatchRow, type BulkOutcome, type BulkSheet, type Preset } from "@/api/client";
import { PipeChip } from "@/components/PipeChip";
import { InputsPanelShell, PanelSection, panelStatus, type PanelFilter } from "@/components/InputsPanelShell";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { CHECKS, GROUPS, LABELS, type Field, type InputKey } from "../assessment/inputFields";
import { format } from "../assessment/inputsDraft";
import { PresetSteps } from "../assessment/PresetPicker";
import { SaveAsPreset } from "../presets/SaveAsPreset";
import { AutoRates, outcomeText } from "./AutoRates";
import { shown, toValues, typedKeys, withPreset, type Typed } from "./bulkDraft";
import { errorText, refusal } from "@/lib/errors";

type Props = { rows: BatchRow[]; onClose: () => void; onDone: (outcome: BulkOutcome, what: string) => void };
type Filter = PanelFilter;

const SECTIONS = [...GROUPS.map((g) => ({ title: g.title, fields: g.fields })), { title: "Checks to run", fields: CHECKS }];

/** The values the scans have for an input, most common first: [shown text, how many]. */
function valuesOf(rows: BatchRow[], key: InputKey): [string, number][] {
  const counts = new Map<string, number>();
  for (const r of rows) {
    if (!r.inputs) continue;
    const v = r.inputs[key];
    const text = typeof v === "boolean" ? (v ? "On" : "Off") : format((v ?? null) as string | number | null) || "none";
    counts.set(text, (counts.get(text) ?? 0) + 1);
  }
  return [...counts].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], undefined, { numeric: true }));
}

export function InputsPanel({ rows, onClose, onDone }: Props) {
  const scanIds = useMemo(() => rows.map((r) => r.scan.id), [rows]);
  const idsKey = scanIds.join(",");
  const [sheet, setSheet] = useState<BulkSheet | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  const [typed, setTyped] = useState<Typed>({});
  const [preset, setPreset] = useState<Preset | null>(null);
  const [preview, setPreview] = useState<{ outcome: BulkOutcome } | { refused: Record<string, string>; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [rates, setRates] = useState(false);
  const [filter, setFilter] = useState<Filter>("all");
  const [find, setFind] = useState("");
  const [folded, setFolded] = useState<Set<string>>(new Set());

  useEffect(() => {
    let current = true;
    setFailed(null);
    fetchBulkSheet(scanIds).then(
      (s) => current && setSheet(s),
      (e: unknown) => current && setFailed(errorText(e)),
    );
    return () => {
      current = false;
    };
  }, [idsKey]);   // eslint-disable-line react-hooks/exhaustive-deps

  const { values, problems } = useMemo(() => toValues(typed), [typed]);
  const changing = sheet ? typedKeys(typed, sheet) : [];
  const local = Object.keys(problems).length > 0;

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
  }, [JSON.stringify(values), preset?.id, sheet, local, idsKey]);   // eslint-disable-line react-hooks/exhaustive-deps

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
  const spread = useMemo(() => Object.fromEntries(SECTIONS.flatMap((s) => s.fields).map((f) => [f.key, valuesOf(rows, f.key)])) as Record<InputKey, [string, number][]>, [rows]);
  const differs = (key: InputKey) => (sheet ? key in sheet.mixed : spread[key].length > 1);
  const isChanged = (key: InputKey) => key in typed;
  const nDiffer = SECTIONS.flatMap((s) => s.fields).filter((f) => differs(f.key)).length;
  const nChanged = Object.keys(typed).length;
  const q = find.trim().toLowerCase();
  const wanted = (f: Field) => (filter === "all" || (filter === "differ" ? differs(f.key) : isChanged(f.key))) && (!q || f.label.toLowerCase().includes(q));
  const n = rows.length;
  const pipeCounts = valuesOf(rows, "pipe_type");

  const one = n === 1;
  const filters: [Filter, string][] = one
    ? [
        ["all", "All"],
        ["changed", `Changed${nChanged ? ` ${nChanged}` : ""}`],
      ]
    : [
        ["all", "All"],
        ["differ", `Differ${nDiffer ? ` ${nDiffer}` : ""}`],
        ["changed", `Changed${nChanged ? ` ${nChanged}` : ""}`],
      ];

  if (rates) return <AutoRates scanIds={scanIds} onBack={() => setRates(false)} onDone={(o) => onDone(o, "Auto corrosion rates used")} />;

  return (
    <InputsPanelShell
      label={`Inputs for ${n} selected scan${one ? "" : "s"}`}
      subject={one ? rows[0]!.scan.name : `${n} scans`}
      busy={busy}
      onClose={onClose}
      who={
        <>
            <div className="mt-1 flex min-w-0 items-center gap-1.5 text-xs text-muted-foreground">
              {pipeCounts.map(([p, c]) => (
                <span key={p} className="inline-flex shrink-0 items-center gap-1">
                  <PipeChip pipeType={p} />
                  {!one && <span className="tabular-nums">×{c}</span>}
                </span>
              ))}
              {sheet && (
                <span className="min-w-0 truncate" title={presetsTitle(sheet.presets)}>
                  {presetsText(sheet.presets)}
                </span>
              )}
            </div>
            {/* As v1: riser model, then pipe, then joint; the preset's values fill in as soon as it is one */}
            <div className="mt-2.5">
              <PresetSteps
                current={sharedPreset(sheet?.presets)}
                onChoose={(p) => {
                  setPreset(p);
                  // only what the preset actually changes: a value every scan already has isn't a change
                  setTyped((t) => {
                    const filled = withPreset(t, p);
                    if (!sheet) return filled;
                    const real = new Set(typedKeys(filled, sheet));
                    return Object.fromEntries(Object.entries(filled).filter(([k]) => real.has(k as InputKey))) as Typed;
                  });
                }}
              />
            </div>
            <div className="mt-2 grid grid-cols-2 gap-1.5 [&_button]:w-full [&_button]:justify-center [&_button]:px-2">
              {sheet ? <SaveAsPreset compact label="Save as preset…" values={() => ({ ...sheet.agreed, ...values })} mixed={new Set(Object.keys(sheet.mixed).filter((k) => !(k in values)))} /> : <span />}
              <Button variant="outline" size="sm" title="Each selected scan's own auto corrosion rate, from its readings" onClick={() => setRates(true)}>
                <Calculator />
                Auto rate…
              </Button>
            </div>
            {preset && (
              <p className="mt-2 flex items-center gap-1 rounded-md bg-link-soft px-2 py-1 text-xs">
                Filling from <b className="min-w-0 truncate font-medium">{preset.name}</b>
                <button type="button" className="ml-auto shrink-0 text-link hover:underline" onClick={() => setPreset(null)} title="Don't make it their preset (the values filled stay)">
                  Not as their preset
                </button>
              </p>
            )}
        </>
      }
      filters={filters}
      filter={filter}
      onFilter={setFilter}
      find={find}
      onFind={setFind}
      changes={sheet ? (Object.keys(typed) as InputKey[]).map((k) => ({ key: k, label: LABELS[k], from: key(k, sheet) ?? "mixed", to: text(typed[k]!), bad: !!problems[k] })) : []}
      each="scan"
      onUndo={(k) => undo(k as InputKey)}
      status={panelStatus({ local, nothing: !changing.length && !preset, preview, outcome: () => (preview && "outcome" in preview ? outcomeText(preview.outcome, n) : "") })}
      onClear={nChanged > 0 || preset ? () => (setTyped({}), setPreset(null)) : null}
      apply={{
        label: preview && "outcome" in preview && preview.outcome.changed.length > 1 ? `Apply to ${preview.outcome.changed.length}` : "Apply",
        disabled: local || !preview || "refused" in preview || preview.outcome.changed.length === 0,
        onApply: () => void apply(),
      }}
    >
      {failed && <p className="p-4 text-destructive">Couldn't read their inputs: {failed}</p>}
      {!sheet && !failed && <p className="p-4 text-muted-foreground">Reading their inputs…</p>}
      {sheet && sheet.without_inputs.length > 0 && (
        <p className="mx-4 mt-3 rounded-md bg-muted px-2 py-1.5 text-xs text-muted-foreground">
          {one ? "It has" : `${sheet.without_inputs.length} of them have`} no inputs yet: the defaults show here until set.
        </p>
      )}
      {sheet &&
        SECTIONS.map((section) => {
          const fields = section.fields.filter(wanted);
          if (!fields.length) return null;
          const open = !folded.has(section.title) || q !== "" || filter !== "all";
          const sDiffer = section.fields.filter((f) => differs(f.key)).length;
          const sChanged = section.fields.filter((f) => isChanged(f.key)).length;
          const checks = section.fields === CHECKS;
          return (
            <PanelSection
              key={section.title}
              title={section.title}
              open={open}
              onToggle={() => setFolded((s) => (s.has(section.title) ? new Set([...s].filter((t) => t !== section.title)) : new Set([...s, section.title])))}
              folded={section.fields.length}
              differ={one ? 0 : sDiffer}
              changed={sChanged}
            >
              {checks ? (
                  <div className="grid grid-cols-2 gap-1.5 px-4 py-2.5">
                    {fields.map((f) => (
                      <CheckToggle key={f.key} field={f} sheet={sheet} typed={typed} spread={spread[f.key]} n={n} onSet={set} onUndo={undo} />
                    ))}
                  </div>
                ) : (
                  <div className="flex flex-col py-1">
                    {fields.map((f) => (
                      <FieldRow key={f.key} field={f} sheet={sheet} typed={typed} spread={spread[f.key]} problem={problems[f.key] ?? refused[f.key]} onSet={set} onUndo={undo} />
                    ))}
                  </div>
                )}
            </PanelSection>
          );
        })}
      {sheet && SECTIONS.every((s) => !s.fields.some(wanted)) && (
        <p className="p-4 text-sm text-muted-foreground">
          {filter === "differ" ? "These scans have the same value for every input." : filter === "changed" ? "Nothing changed yet: type in an input, or click one of the values where they differ." : "No input by that name."}
        </p>
      )}
    </InputsPanelShell>
  );
}

const text = (v: string | boolean) => (typeof v === "boolean" ? (v ? "On" : "Off") : v.trim() || "none");
/** The value every scan shares, as text, or null where they differ. */
function key(k: InputKey, sheet: BulkSheet): string | null {
  if (k in sheet.mixed) return null;
  const v = sheet.agreed[k];
  return typeof v === "boolean" ? (v ? "On" : "Off") : format((v ?? null) as string | number | null) || "none";
}

// A field as an inspector has it: quiet until hovered or typed in, with its unit inside
const FIELD =
  "h-7 w-full rounded-[4px] border border-transparent bg-background text-right font-mono text-[12.5px] tabular-nums outline-none hover:border-line-strong focus:border-link focus:bg-surface focus:ring-2 focus:ring-link/15";

function FieldRow(props: { field: Field; sheet: BulkSheet; typed: Typed; spread: [string, number][]; problem?: string; onSet: (k: InputKey, v: string | boolean) => void; onUndo: (k: InputKey) => void }) {
  const { field, sheet, typed, spread, problem, onSet, onUndo } = props;
  const k = field.key;
  const changed = k in typed;
  const mixed = k in sheet.mixed;
  const value = shown(k, sheet, typed);
  const id = `panel-${k}`;
  const unitRoom = field.unit ? { paddingRight: `calc(${field.unit.length}ch + 0.9rem)`, paddingLeft: "0.5rem" } : { paddingInline: "0.5rem" };
  const control =
    field.kind === "choice" ? (
      <select id={id} value={String(value)} onChange={(e) => onSet(k, e.target.value)} className={cn(FIELD, "pr-1 pl-1.5 text-left font-sans text-[13px]", changed && "border-link/50 bg-surface")}>
        {mixed && !changed && <option value="">Mixed</option>}
        {[...new Set([...sheet.pipe_types, ...(value ? [String(value)] : [])])].map((p) => (
          <option key={p} value={p}>
            {p}
          </option>
        ))}
      </select>
    ) : (
      <span className="relative block">
        <input
          id={id}
          inputMode="decimal"
          value={String(value)}
          aria-invalid={Boolean(problem)}
          placeholder={mixed ? "mixed" : field.kind === "optional" ? "none" : undefined}
          onChange={(e) => onSet(k, e.target.value)}
          style={unitRoom}
          className={cn(FIELD, mixed && !changed && "bg-warning/50 placeholder:font-sans placeholder:text-warning-foreground", changed && "border-link/50 bg-surface", problem && "border-destructive")}
        />
        {field.unit && <span className="pointer-events-none absolute top-1/2 right-2 -translate-y-1/2 font-mono text-[10.5px] text-muted-foreground">{field.unit}</span>}
      </span>
    );
  return (
    <div className={cn("group px-4 py-[3px]", changed && "bg-link-soft/60")}>
      <div className="flex items-center gap-2">
        <label htmlFor={id} className={cn("min-w-0 flex-1 truncate text-[13px]", changed ? "text-foreground" : "text-ink-2")} title={field.help ? `${field.label}: ${field.help}` : field.label}>
          {changed && <span className="mr-1.5 inline-block size-1.5 rounded-full bg-link align-middle" />}
          {field.label}
        </label>
        <span className="w-[9.5rem] shrink-0">{control}</span>
        <span className="-mr-2 w-5 shrink-0">
          {changed && (
            <button type="button" className="grid size-5 place-items-center rounded text-muted-foreground hover:bg-hover hover:text-foreground" title="Leave as each scan has it" onClick={() => onUndo(k)}>
              <Undo2 className="size-3" />
            </button>
          )}
        </span>
      </div>
      {mixed && !changed && spread.length > 1 && (
        // The values they have, each a click away from being everyone's: in the input's own column
        <div className="mt-1 mb-1 flex gap-2">
          <span className="flex-1" />
          <span className="flex w-[9.5rem] shrink-0 flex-wrap gap-1">
          {spread.slice(0, 5).map(([v, c]) => (
            <button
              key={v}
              type="button"
              onClick={() => onSet(k, v === "none" ? "" : v)}
              title={`Set ${v} on all of them (${c} ${c === 1 ? "has" : "have"} it now)`}
              className="inline-flex max-w-full items-center gap-1 truncate rounded-full border bg-surface px-1.5 font-mono text-[11px] leading-5 tabular-nums hover:border-link hover:bg-link-soft hover:text-link"
            >
              {v}
              <span className="text-muted-foreground">×{c}</span>
            </button>
          ))}
          {spread.length > 5 && <span className="self-center text-[11px] text-muted-foreground">+{spread.length - 5}</span>}
          </span>
          <span className="-mr-2 w-5 shrink-0" />
        </div>
      )}
      {problem && <p className="mt-0.5 mr-3 mb-1 ml-auto w-[9.5rem] text-xs text-destructive">{problem}</p>}
    </div>
  );
}

function CheckToggle(props: { field: Field; sheet: BulkSheet; typed: Typed; spread: [string, number][]; n: number; onSet: (k: InputKey, v: boolean) => void; onUndo: (k: InputKey) => void }) {
  const { field, sheet, typed, spread, n, onSet, onUndo } = props;
  const k = field.key;
  const changed = k in typed;
  const mixed = k in sheet.mixed && !changed;
  const on = changed ? typed[k] === true : !mixed && sheet.agreed[k] === true;
  const nOn = spread.find(([v]) => v === "On")?.[1] ?? 0;
  return (
    <button
      type="button"
      role="switch"
      aria-checked={mixed ? "mixed" : on}
      onClick={() => {
        // Back to what they all have is no change at all
        if (!(k in sheet.mixed) && !on === (sheet.agreed[k] === true)) onUndo(k);
        else onSet(k, !on);
      }}
      title={mixed ? `On for ${nOn} of ${n}: click to turn it on for all` : on ? "On: click to turn it off" : "Off: click to turn it on"}
      className={cn("flex h-8 items-center gap-2 rounded-md border px-2.5 text-left text-[13px] hover:bg-hover", changed && "border-link/50 bg-link-soft/60", mixed && "border-dashed")}
    >
      {/* A small switch: on, off, or part on */}
      <span className={cn("relative h-4 w-7 shrink-0 rounded-full transition-colors", on ? "bg-ok" : mixed ? "bg-warning-foreground/40" : "bg-line-strong")}>
        <span className={cn("absolute top-0.5 size-3 rounded-full bg-white shadow-sm transition-all", on ? "left-3.5" : mixed ? "left-2" : "left-0.5")} />
      </span>
      <span className="min-w-0 flex-1 truncate">{field.label.replace(" study", "")}</span>
      {mixed && (
        <span className="font-mono text-[11px] text-warning-foreground tabular-nums">
          {nOn}/{n}
        </span>
      )}
    </button>
  );
}

/** The preset every chosen scan has, if they share one. */
function sharedPreset(presets: Record<string, number> | undefined): string | null {
  const names = Object.keys(presets ?? {});
  return names.length === 1 && names[0] ? names[0] : null;
}

function presetsText(presets: Record<string, number>): string {
  const named = Object.entries(presets).filter(([name]) => name);
  if (!named.length) return "No preset";
  const short = [...new Set(named.map(([name]) => name.split(" - ")[0]))];
  return `${short.join(", ")}${presets[""] ? ", some without" : ""}`;
}

function presetsTitle(presets: Record<string, number>): string {
  return Object.entries(presets)
    .map(([name, count]) => `${name || "No preset"} (${count})`)
    .join("\n");
}
