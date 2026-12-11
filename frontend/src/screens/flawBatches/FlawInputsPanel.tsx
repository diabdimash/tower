// The inputs panel beside a flaw batch's table, for the flaws selected: the same panel as the
// corrosion batch's. An input they share shows its value; one they differ on says how many values
// it has and is left alone unless typed in. As on a flaw's own screen, an input another one rules
// out (p for a surface crack, the weld side the weld type doesn't use, CP in air, L for any crack but
// an external or internal surface crack)
// isn't shown while the flaws agree on what rules it out. A fatigue preset fills the inputs it holds
// (and with a water depth, chooses each flaw's histogram at that depth). Inputs come in their groups,
// each folding away, with a filter for those that differ and those changed here, and a find box.
// The footer lists what will change, each with an undo, then what Apply would do before it saves.
import { Undo2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import {
  applyFlawBulkChange, fetchFatiguePresets, fetchFlawBulkSheet, previewFlawBulkChange,
  type FatiguePreset, type FlawBulkOutcome, type FlawBulkSheet, type FlawRow,
} from "@/api/client";
import { InputsPanelShell, PanelSection, panelStatus, type PanelFilter } from "@/components/InputsPanelShell";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

import { GROUPS, type FlawField, type FlawKey } from "../flaws/flawFields";
import { mixedNote, outcomeText, ruledOut, shown, toValues, typedKeys, withPreset, type Typed } from "./flawBatch";
import { errorText, refusal } from "@/lib/errors";

const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
type Filter = PanelFilter;
type Props = { rows: FlawRow[]; onClose: () => void; onDone: (text: string) => void };

export function FlawInputsPanel({ rows, onClose, onDone }: Props) {
  const flawIds = useMemo(() => rows.map((r) => r.id), [rows]);
  // Keyed on the ids as text: the parent passes a new array on every render, with the same flaws
  const bulk = useApi(() => fetchFlawBulkSheet(flawIds), [flawIds.join(",")]);
  const sheet = bulk.state === "ready" ? bulk.value : null;
  const failed = bulk.state === "failed" ? errorText(bulk.error) : null;
  const presetList = useApi(fetchFatiguePresets);
  const presets = presetList.state === "ready" ? presetList.value : [];
  const [typed, setTyped] = useState<Typed>({});
  const [preset, setPreset] = useState<FatiguePreset | null>(null);
  const [preview, setPreview] = useState<{ outcome: FlawBulkOutcome } | { refused: Record<string, string>; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [filter, setFilter] = useState<Filter>("all");
  const [find, setFind] = useState("");
  const [folded, setFolded] = useState<Set<string>>(new Set(["paris", "analysis"]));

  const { values, problems } = useMemo(() => toValues(typed), [typed]);
  const changing = sheet ? typedKeys(typed, sheet) : [];
  const local = Object.keys(problems).length > 0;

  // What the change would do, calculated by the backend a moment after typing stops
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
    // Keyed on the values as text: a new object on every keystroke, often with the same contents
  }, [JSON.stringify(values), preset?.id, sheet, local]);   // eslint-disable-line react-hooks/exhaustive-deps

  async function apply() {
    setBusy(true);
    try {
      const outcome = await applyFlawBulkChange({ flaw_ids: flawIds, values, preset_id: preset?.id ?? null });
      onDone(`${preset ? `Filled from ${preset.name}` : "Inputs set"}: ${outcomeText(outcome, flawIds.length, true)}`);
      setTyped({});
      setPreset(null);
    } catch (e) {
      setPreview(refusal(e));
    } finally {
      setBusy(false);
    }
  }

  const refused = preview && "refused" in preview ? preview.refused : {};
  const set = (key: FlawKey, value: string | boolean) => setTyped((t) => ({ ...t, [key]: value }));
  const undo = (key: FlawKey) => setTyped(({ [key]: _, ...rest }) => rest);
  const n = flawIds.length;
  const one = n === 1;
  const differs = (k: FlawKey) => Boolean(sheet && k in sheet.mixed && !(k in typed));
  const isChanged = (k: FlawKey) => k in typed;
  // the value the flaws share for an input (typed or agreed), as text; null where they differ
  const valueOf = (k: FlawKey): string | null => {
    if (k in typed) return String(typed[k]);
    if (!sheet || !(k in sheet.agreed)) return null;
    return String(sheet.agreed[k] ?? "");
  };
  const q = find.trim().toLowerCase();
  const wanted = (f: FlawField) =>
    !ruledOut(f.key, valueOf) &&
    (filter === "all" || (filter === "differ" ? differs(f.key) : isChanged(f.key))) &&
    (!q || `${f.label} ${f.help ?? ""}`.toLowerCase().includes(q));
  const allFields = GROUPS.flatMap((g) => g.fields).filter((f) => !ruledOut(f.key, valueOf));
  const nDiffer = allFields.filter((f) => differs(f.key)).length;
  const nChanged = Object.keys(typed).length;
  const filters: [Filter, string][] = [["all", "All"], ...(!one ? ([["differ", `Differ ${nDiffer}`]] as [Filter, string][]) : []), ["changed", `Changed ${nChanged}`]];
  const labelOf = (k: FlawKey) => GROUPS.flatMap((g) => g.fields).find((f) => f.key === k)?.label ?? k;
  const moves = preview && "outcome" in preview && (preview.outcome.changed.length > 0 || preview.outcome.depth_moves.length > 0);

  return (
    <InputsPanelShell
      label={`Inputs for ${n} selected flaw${one ? "" : "s"}`}
      subject={one ? rows[0]!.name : `${n} flaws`}
      busy={busy}
      onClose={onClose}
      who={
        <>
            {sheet && <p className="mt-0.5 truncate text-xs text-muted-foreground">{presetsText(sheet.presets)}</p>}
            <select
              aria-label="Fill from a fatigue preset"
              value={preset?.id ?? ""}
              onChange={(e) => {
                const chosen = presets.find((p) => p.id === e.target.value) ?? null;
                setPreset(chosen);
                if (chosen) setTyped((t) => withPreset(t, chosen.inputs));
              }}
              className="mt-2.5 h-8 w-full rounded-md border bg-surface px-2 text-[13px]"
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
            {preset && (
              <p className="mt-2 flex items-center gap-1 rounded-md bg-link-soft px-2 py-1 text-xs">
                <span className="min-w-0 truncate">
                  Filling from <b className="font-medium">{preset.name}</b>
                  {preset.water_depth_ft ? `, histograms at ${depthFormat.format(preset.water_depth_ft)} ft` : ""}
                </span>
                <button type="button" className="ml-auto shrink-0 text-link hover:underline" onClick={() => setPreset(null)} title="Don't make it their preset or choose its depth (the values filled stay)">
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
      changes={sheet ? (Object.keys(typed) as FlawKey[]).map((k) => ({ key: k, label: labelOf(k), from: k in sheet.agreed ? text(shown(k, sheet, {})) : "mixed", to: text(typed[k]!), bad: !!problems[k] })) : []}
      each="flaw"
      onUndo={(k) => undo(k as FlawKey)}
      status={panelStatus({ local, nothing: !changing.length && !preset, preview, outcome: () => (preview && "outcome" in preview ? outcomeText(preview.outcome, n) : "") })}
      onClear={nChanged > 0 || preset ? () => (setTyped({}), setPreset(null)) : null}
      apply={{
        label: preview && "outcome" in preview && preview.outcome.changed.length > 1 ? `Apply to ${preview.outcome.changed.length}` : "Apply",
        disabled: local || !moves,
        onApply: () => void apply(),
      }}
    >
      {failed && <p className="p-4 text-destructive">Couldn't read their inputs: {failed}</p>}
      {!sheet && !failed && <p className="p-4 text-muted-foreground">Reading their inputs…</p>}
      {sheet && sheet.without_inputs.length > 0 && (
        <p className="mx-4 mt-3 rounded-md bg-muted px-2 py-1.5 text-xs text-muted-foreground">
          {one ? "It has" : `${sheet.without_inputs.length} of them have`} no inputs yet: v2's defaults show here until set.
        </p>
      )}
      {sheet &&
        GROUPS.map((group) => {
          const fields = group.fields.filter(wanted);
          if (!fields.length) return null;
          const open = !folded.has(group.id) || q !== "" || filter !== "all";
          const gDiffer = group.fields.filter((f) => !ruledOut(f.key, valueOf) && differs(f.key)).length;
          const gChanged = group.fields.filter((f) => isChanged(f.key)).length;
          return (
            <PanelSection
              key={group.id}
              title={group.title}
              open={open}
              onToggle={() => setFolded((s) => (s.has(group.id) ? new Set([...s].filter((t) => t !== group.id)) : new Set([...s, group.id])))}
              folded={fields.length}
              differ={one ? 0 : gDiffer}
              changed={gChanged}
            >
              <div className="flex flex-col py-1">
                {fields.map((f) => (
                  <Row key={f.key} field={f} sheet={sheet} typed={typed} problem={problems[f.key] ?? refused[f.key]} onSet={set} onUndo={undo} />
                ))}
              </div>
            </PanelSection>
          );
        })}
      {sheet && !GROUPS.some((g) => g.fields.some(wanted)) && (
        <p className="p-4 text-sm text-muted-foreground">
          {filter === "differ" ? "These flaws have the same value for every input." : filter === "changed" ? "Nothing changed yet: type in an input." : "No input by that name."}
        </p>
      )}
    </InputsPanelShell>
  );
}

function Row(props: { field: FlawField; sheet: FlawBulkSheet; typed: Typed; problem?: string; onSet: (k: FlawKey, v: string | boolean) => void; onUndo: (k: FlawKey) => void }) {
  const { field, sheet, typed, problem, onSet, onUndo } = props;
  const key = field.key;
  const value = shown(key, sheet, typed);
  const mixed = mixedNote(key, sheet, typed);
  const changed = key in typed;
  const id = `flaw-panel-${key}`;
  const box = "h-7 w-full rounded-[4px] border border-input bg-surface px-2 text-[13px] outline-none focus:border-link";
  const control =
    field.kind === "check" ? (
      <select id={id} value={changed || !mixed ? (value ? "on" : "off") : ""} onChange={(e) => onSet(key, e.target.value === "on")} className={box}>
        {mixed && !changed && <option value="">mixed ({mixed})</option>}
        <option value="on">Yes</option>
        <option value="off">No</option>
      </select>
    ) : field.kind === "choice" ? (
      <select id={id} value={String(value)} onChange={(e) => onSet(key, e.target.value)} className={box}>
        {mixed && !changed && <option value="">mixed ({mixed})</option>}
        {field.choices?.map((c) => (
          <option key={String(c.value)} value={String(c.value)}>
            {c.label}
          </option>
        ))}
      </select>
    ) : (
      <input
        id={id}
        inputMode="decimal"
        value={String(value)}
        aria-invalid={Boolean(problem)}
        placeholder={mixed ? `mixed (${mixed})` : field.kind === "optional" ? "none" : undefined}
        onChange={(e) => onSet(key, e.target.value)}
        className={cn(box, "text-right font-mono tabular-nums", mixed && !changed && "placeholder:font-sans placeholder:italic", problem && "border-destructive")}
      />
    );
  return (
    <div className={cn("px-4 py-[3px]", changed && "bg-link-soft/60")}>
      <div className="flex items-center gap-2">
        <label htmlFor={id} className={cn("min-w-0 flex-1 truncate text-[13px]", changed ? "text-foreground" : "text-ink-2")} title={field.help ? `${field.label}: ${field.help}` : field.label}>
          {changed && <span className="mr-1.5 inline-block size-1.5 rounded-full bg-link align-middle" />}
          {field.label}
          {field.unit && <span className="text-muted-foreground">, {field.unit}</span>}
        </label>
        <span className="w-[9.5rem] shrink-0">{control}</span>
        <span className="-mr-2 w-5 shrink-0">
          {changed && (
            <button type="button" className="grid size-5 place-items-center rounded text-muted-foreground hover:bg-hover hover:text-foreground" title="Leave as each flaw has it" onClick={() => onUndo(key)}>
              <Undo2 className="size-3" />
            </button>
          )}
        </span>
      </div>
      {problem && <p className="mt-0.5 mr-3 mb-1 ml-auto w-[9.5rem] text-xs text-destructive">{problem}</p>}
    </div>
  );
}

const text = (v: string | boolean) => (typeof v === "boolean" ? (v ? "Yes" : "No") : v || "none");

function presetsText(presets: Record<string, number>): string {
  const named = Object.entries(presets).filter(([name]) => name);
  if (!named.length) return "None of them was filled from a fatigue preset";
  return `Now: ${named.map(([name, count]) => `${name} (${count})`).join(", ")}${presets[""] ? `, no preset (${presets[""]})` : ""}`;
}

