// One input on the inputs screen, and one derived value beside them.
import { CircleAlert, Dot } from "lucide-react";
import type { ReactNode } from "react";

import type { DerivedInputs } from "@/api/client";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

import type { Derived, Field } from "./inputFields";
import type { InputsDraft } from "./inputsDraft";

export function InputRow(props: {
  field: Field<string>;
  draft: InputsDraft<object>;
  choices?: string[];
  choiceLabels?: Record<string, string>;
  fromPreset: boolean; // differs from the preset the inputs were filled from
  notUsed?: string | null; // why the engine doesn't read it now (it keeps its value)
  uses?: string[]; // the checks it feeds, when not all four: marked with their series colours
  narrow?: boolean; // in the assessment's inputs column: a narrower box
  onSet: (input: string | boolean) => void;
  onCommit: () => void;
  extra?: ReactNode;
}) {
  const { field, draft, choices, choiceLabels, fromPreset, notUsed, uses, narrow, onSet, onCommit, extra } = props;
  const state = draft.stateOf(field.key);
  const id = `input-${field.key}`;
  const refused = state.state === "refused";
  const shown = draft.text(field.key);

  return (
    <div className={cn("grid items-center gap-x-3", narrow ? (extra ? "grid-cols-[minmax(0,1fr)_10rem] py-0.5" : "grid-cols-[minmax(0,1fr)_8rem] py-0.5") : "grid-cols-[minmax(0,1fr)_9.5rem] py-1")}>
      <label
        htmlFor={id}
        className={cn("flex min-w-0 items-center gap-1 text-sm", notUsed && "text-muted-foreground")}
        title={[field.help, notUsed ? `Not used: ${notUsed}` : null].filter(Boolean).join("\n") || undefined}
      >
        <span className={cn("truncate", notUsed && "line-through decoration-muted-foreground/50")}>{field.label}</span>
        {uses && uses.length > 0 && <UsedBy checks={uses} />}
        {fromPreset && (
          <span title="Changed from the preset" className="text-link">
            <Dot className="-mx-1.5 size-5" />
          </span>
        )}
      </label>
      <div className="flex items-center gap-1">
        {field.kind === "choice" ? (
          <select
            id={id}
            value={shown}
            onChange={(e) => onSet(e.target.value)}
            className="h-8 w-full min-w-0 rounded-md border border-input bg-surface px-2 outline-none focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/30"
          >
            {[...new Set([...(choices ?? []), shown])].map((c) => (
              <option key={c} value={c}>
                {choices?.includes(c) ? (choiceLabels?.[c] ?? c) : `${c} (no longer offered)`}
              </option>
            ))}
          </select>
        ) : (
          <div className="relative w-full">
            <Input
              id={id}
              inputMode="decimal"
              value={shown}
              aria-invalid={refused}
              placeholder={field.kind === "optional" ? "none" : undefined}
              onChange={(e) => onSet(e.target.value)}
              onBlur={onCommit}
              onKeyDown={(e) => e.key === "Enter" && onCommit()}
              style={field.unit ? { paddingRight: `${1.1 + field.unit.length * 0.45}rem` } : undefined}
              className={cn("text-right", state.state !== "saved" && !refused && "border-link/60", notUsed && "text-muted-foreground")}
            />
            {field.unit && (
              <span className="pointer-events-none absolute inset-y-0 right-2 flex items-center text-xs text-muted-foreground">
                {field.unit}
              </span>
            )}
          </div>
        )}
        {extra}
      </div>
      {refused && (
        <p className="col-span-2 flex items-start justify-end gap-1 pt-0.5 text-right text-xs text-destructive">
          <CircleAlert className="mt-px size-3.5 shrink-0" />
          <span>
            {state.why}. Not saved
            {state.why.startsWith("Needs") ? "" : `; still ${String(draft.savedValue(field.key) ?? "none")}`}
          </span>
        </p>
      )}
    </div>
  );
}

const SERIES: Record<string, string> = { collapse: "var(--series-1)", burst: "var(--series-2)", cf_bottom: "var(--series-3)", cf_top: "var(--series-4)" };
const CHECK_NAMES: Record<string, string> = { collapse: "collapse", burst: "burst", cf_bottom: "CF bottom", cf_top: "CF top" };

/** Dots in the checks' series colours: the checks this input feeds. */
export function UsedBy({ checks }: { checks: string[] }) {
  const names = checks.map((c) => CHECK_NAMES[c] ?? c).join(", ");
  return (
    <span className="ml-1 inline-flex shrink-0 gap-0.5" role="img" aria-label={`used by ${names}`} title={`Used by ${names}`}>
      {checks.map((c) => (
        <i key={c} className="block size-1.5 rounded-full" style={{ background: SERIES[c] }} />
      ))}
    </span>
  );
}

export function DerivedRow({ derived, values, narrow }: { derived: Derived; values: DerivedInputs; narrow?: boolean }) {
  const value = values[derived.key];
  return (
    <div className={cn("grid items-center gap-x-3 text-muted-foreground", narrow ? "grid-cols-[minmax(0,1fr)_8rem] py-0.5" : "grid-cols-[minmax(0,1fr)_9.5rem] py-1")} title={derived.help}>
      <span className="truncate text-sm">{derived.label}</span>
      <span className="pr-2 text-right tabular-nums">
        {value.toFixed(derived.digits)} <span className="text-xs">{derived.unit}</span>
      </span>
    </div>
  );
}

export function CheckRow(props: { field: Field<string>; draft: InputsDraft<object>; onSet: (on: boolean) => void }) {
  const { field, draft, onSet } = props;
  const state = draft.stateOf(field.key);
  return (
    <label className="flex items-center gap-2 py-1 text-sm">
      <input
        type="checkbox"
        className="size-4 accent-primary"
        checked={draft.value(field.key) === true}
        onChange={(e) => onSet(e.target.checked)}
      />
      {field.label}
      {state.state === "refused" && <span className="text-xs text-destructive">{state.why}</span>}
    </label>
  );
}
