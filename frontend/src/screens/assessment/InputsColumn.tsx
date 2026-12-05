// The inputs down the left of the one-page assessment (M9 slice 4): the checks to run as a switch,
// the preset and what differs from it, the readings and their quality (folded, with the limits that
// decide which readings count), then the inputs by what they feed, each marked with the checks it
// feeds when not all four, and last, folded, the inputs only reported and those no check reads.
// Every input saves as it is typed, as before (useInputs).
import { AlertTriangle, ChevronDown, ListRestart } from "lucide-react";
import { useEffect, useState } from "react";

import { fetchReadingSummary, type ReadingSummary, type ScanInputs } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

import { SaveAsPreset } from "../presets/SaveAsPreset";
import { AutoRate } from "./AutoRate";
import { CHECKS, LABELS, type InputKey } from "./inputFields";
import { BOTH_ENDS, CHECK_ORDER, derived, field, READING_LIMITS, REPORTED, REPORTED_DERIVED, SIDE_GROUPS, UNUSED, USES, VON_MISES, WHY_REPORTED, WHY_UNUSED } from "./inputLayout";
import { DerivedRow, InputRow, UsedBy } from "./InputRows";
import type { InputsDraft } from "./inputsDraft";
import { PresetChooser } from "./PresetPicker";

type Props = {
  scanId: string;
  scanFingerprint: string | null;
  sheet: ScanInputs;
  draft: InputsDraft<object>;
  set: (key: InputKey, input: string | boolean) => void;
  commit: () => void;
  flush: () => Promise<boolean>;
  fillFromPreset: (presetId: string) => Promise<unknown>;
  keepDefaults: () => Promise<unknown>;
  go: (to: string) => void;
};

const count = new Intl.NumberFormat("en-US");
const one = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const CHECK_LABEL: Record<string, string> = { collapse: "Collapse", burst: "Burst", cf_bottom: "CF bottom", cf_top: "CF top" };
const SERIES: Record<string, string> = { collapse: "var(--series-1)", burst: "var(--series-2)", cf_bottom: "var(--series-3)", cf_top: "var(--series-4)" };

export function InputsColumn(props: Props) {
  const { scanId, sheet, draft, set, commit, flush, go } = props;
  const changed = new Set(sheet.changed_from_preset);
  const row = (key: InputKey, extra?: React.ReactNode, notUsed?: string | null) => (
    <InputRow
      key={key}
      field={field(key)}
      draft={draft}
      choices={key === "pipe_type" ? sheet.pipe_types : undefined}
      fromPreset={changed.has(key)}
      uses={USES[key]}
      narrow
      notUsed={notUsed}
      onSet={(input) => set(key, input)}
      onCommit={commit}
      extra={extra}
    />
  );

  return (
    <form aria-label="Inputs" onSubmit={(e) => e.preventDefault()} className="flex flex-col">
      {!sheet.is_set && (
        <div className="flex flex-col gap-2 border-b bg-link-soft px-4 py-3 text-xs">
          <span>This scan has no inputs yet: these are the defaults. Change any, or fill them from a preset, and they're saved as the scan's.</span>
          <Button size="sm" variant="outline" className="self-start" onClick={() => void props.keepDefaults()}>
            Keep the defaults
          </Button>
        </div>
      )}

      <Section title="Checks to run">
        <div role="group" aria-label="Checks to run" className="grid h-[26px] grid-cols-[1fr_.8fr_1.15fr_.95fr] overflow-hidden rounded-[4px] border border-line-strong">
          {CHECK_ORDER.map((c, i) => {
            const key = `run_${c}` as InputKey;
            const on = draft.value(key) === true;
            return (
              <button
                key={c}
                type="button"
                aria-pressed={on}
                onClick={() => set(key, !on)}
                className={cn("flex items-center justify-center gap-1.5 px-1 text-xs font-medium whitespace-nowrap", i > 0 && "border-l border-line-strong", on ? "bg-muted text-foreground" : "text-muted-foreground")}
              >
                <i className="block h-[3px] w-2 rounded-full" style={{ background: on ? SERIES[c] : "var(--line-strong)" }} />
                {CHECK_LABEL[c]}
              </button>
            );
          })}
        </div>
        <label className="mt-2 flex items-center gap-2 text-xs text-ink-2">
          <input type="checkbox" className="size-3.5 accent-primary" checked={draft.value("run_cf_sensitivity") === true} onChange={(e) => set("run_cf_sensitivity", e.target.checked)} />
          Also run the CF sensitivity study
        </label>
        {CHECKS.some((c) => draft.stateOf(c.key).state === "refused") && <p className="mt-1 text-xs text-destructive">A check couldn't be saved; try again.</p>}
      </Section>

      <Section title="Preset" end={<button type="button" className="text-xs text-link hover:underline" onClick={() => go("/settings/presets")}>Manage presets</button>} raised>
        <div className="truncate font-medium" title={sheet.preset?.name}>
          {sheet.preset ? sheet.preset.name : <span className="font-normal text-muted-foreground">No preset</span>}
        </div>
        {sheet.preset && (
          <div className={cn("mt-1 text-xs", changed.size ? "text-warning-foreground" : "text-muted-foreground")}>
            {changed.size ? `${changed.size} of its values differ here: ${[...changed].map((k) => LABELS[k as InputKey] ?? k).join(", ")}` : "Every value is the preset's"}
          </div>
        )}
        <div className="mt-2 flex flex-wrap gap-1.5">
          {sheet.preset && changed.size > 0 && (
            <Button size="sm" variant="outline" onClick={() => void props.fillFromPreset(sheet.preset!.id)} title="Put the preset's values back">
              <ListRestart />
              Reapply
            </Button>
          )}
          <PresetChooser compact onChoose={async (p) => void (await props.fillFromPreset(p.id))} note="The inputs the preset holds are replaced; the rest stay as they are." />
          <SaveAsPreset values={() => sheet.inputs} />
        </div>
      </Section>

      <Readings scanId={scanId} fingerprint={props.scanFingerprint} sheet={sheet} row={row} go={go} />

      <p className="px-4 pt-2.5 text-[11px] leading-4 text-muted-foreground">Coloured dots mark inputs only some checks use; the rest feed all four.</p>
      {SIDE_GROUPS.map((g) => (
        <Section key={g.title} title={g.title}>
          {g.fields.map((key) =>
            row(
              key,
              key === "corrosion_rate_lml_mm_per_yr" ? (
                <AutoRate
                  scanId={scanId}
                  beforeAsking={flush}
                  onUse={(rate) => {
                    set(key, String(rate));
                    commit();
                  }}
                />
              ) : undefined,
            ),
          )}
          {g.title === "Loads" && <VonMises draft={draft} changed={changed} set={set} commit={commit} />}
          {g.derived?.map((d) => <DerivedRow key={d} derived={derived(d)} values={sheet.derived} narrow />)}
        </Section>
      ))}

      <details className="group border-b px-4 py-2.5">
        <summary className="flex cursor-pointer list-none items-center gap-2 [&::-webkit-details-marker]:hidden">
          <span className="t-label">Other inputs · {REPORTED.length + UNUSED.length}</span>
          <span className="flex-1" />
          <ChevronDown className="size-3.5 text-muted-foreground transition-transform group-open:rotate-180" />
        </summary>
        <div className="mt-2">
          <div className="t-label mb-1 text-[10px]">Reported only</div>
          {REPORTED.map((key) => (
            <div key={key}>
              {row(key)}
              <p className="-mt-0.5 mb-1 text-right text-[11px] text-muted-foreground">{WHY_REPORTED[key]}</p>
            </div>
          ))}
          {REPORTED_DERIVED.map((d) => (
            <DerivedRow key={d} derived={derived(d)} values={sheet.derived} narrow />
          ))}
          <div className="t-label mt-3 mb-1 text-[10px]">Not used in this assessment</div>
          {UNUSED.map((key) => row(key, undefined, WHY_UNUSED))}
        </div>
      </details>
    </form>
  );
}

function Section({ title, end, raised, children }: { title: string; end?: React.ReactNode; raised?: boolean; children: React.ReactNode }) {
  return (
    <section className={cn("border-b px-4 py-2.5", raised && "bg-muted")}>
      <div className="mb-1 flex items-center">
        <h3 className="t-label">{title}</h3>
        <span className="flex-1" />
        {end}
      </div>
      {children}
    </section>
  );
}

/** The von Mises loads as a table of top and bottom, with My below acting at both ends. */
function VonMises({ draft, changed, set, commit }: { draft: InputsDraft<object>; changed: Set<string>; set: Props["set"]; commit: () => void }) {
  const cell = (key: InputKey, label: string) => {
    const state = draft.stateOf(key);
    return (
      <Input
        aria-label={label}
        inputMode="decimal"
        value={draft.text(key)}
        aria-invalid={state.state === "refused"}
        title={state.state === "refused" ? state.why : changed.has(key) ? "Changed from the preset" : undefined}
        onChange={(e) => set(key, e.target.value)}
        onBlur={commit}
        onKeyDown={(e) => e.key === "Enter" && commit()}
        className={cn("h-7 text-right font-mono text-[13px]", state.state !== "saved" && state.state !== "refused" && "border-link/60", changed.has(key) && "border-link")}
      />
    );
  };
  return (
    <div className="mt-1">
      <table className="w-full text-[13px]">
        <thead>
          <tr>
            <th />
            <th className="t-label w-[72px] pb-1 text-right text-[10px]">Top</th>
            <th className="t-label w-[72px] pb-1 text-right text-[10px]">Bottom</th>
          </tr>
        </thead>
        <tbody>
          {VON_MISES.map((v) => (
            <tr key={v.label}>
              <th className="py-0.5 pr-1 text-left font-normal whitespace-nowrap text-ink-2">
                {v.label}, {v.unit}
                <UsedBy checks={[...new Set([...(USES[v.top] ?? []), ...(USES[v.bottom] ?? [])])]} />
              </th>
              <td className="py-0.5 pl-1">{cell(v.top, `Top ${v.label.toLowerCase()}`)}</td>
              <td className="py-0.5 pl-1">{cell(v.bottom, `Bottom ${v.label.toLowerCase()}`)}</td>
            </tr>
          ))}
          <tr>
            <th className="py-0.5 pr-1 text-left font-normal whitespace-nowrap text-ink-2">
              My, ft·kips <UsedBy checks={USES[BOTH_ENDS] ?? []} />
            </th>
            <td colSpan={2} className="py-0.5 pl-1">
              {cell(BOTH_ENDS, "Bending moment My, both ends")}
            </td>
          </tr>
        </tbody>
      </table>
      <p className="mt-1 text-[11px] leading-4 text-muted-foreground">Top loads feed CF top, bottom loads CF bottom. Burst takes the bottom pressure.</p>
    </div>
  );
}

/** The readings and how they stand against the limits that decide which count, folded by default. */
function Readings(props: { scanId: string; fingerprint: string | null; sheet: ScanInputs; row: (key: InputKey) => React.ReactNode; go: (to: string) => void }) {
  const { scanId, fingerprint, sheet, row, go } = props;
  const [summary, setSummary] = useState<ReadingSummary | null>(null);
  const limits = `${sheet.inputs.minimum_real_value_mm ?? ""}|${sheet.inputs.upper_reading_limit}|${sheet.inputs.nominal_wall_in}`;
  useEffect(() => {
    const stop = new AbortController();
    fetchReadingSummary(scanId, null, stop.signal).then(setSummary, () => undefined);
    return () => stop.abort();
  }, [scanId, fingerprint, limits]);

  const ex = summary?.excluded;
  const empty = ex?.no_reading ?? 0;
  const biggest = summary ? Math.max(1, ...summary.bands.map((b) => b.count)) : 1;
  return (
    <details className="group border-b px-4 py-2.5">
      <summary className="flex cursor-pointer list-none items-center gap-2 [&::-webkit-details-marker]:hidden">
        <span className="t-label">Readings</span>
        {summary ? (
          <>
            <span className={cn("font-mono text-[13px] font-medium", summary.low_valid_share ? "text-rl-red" : "text-ok")}>{one.format(summary.valid_pct)}%</span>
            <span className="truncate text-xs text-muted-foreground">valid · {count.format(empty)} empty</span>
          </>
        ) : (
          <span className="text-xs text-muted-foreground">…</span>
        )}
        <span className="flex-1" />
        <ChevronDown className="size-3.5 shrink-0 text-muted-foreground transition-transform group-open:rotate-180" />
      </summary>
      <div className="mt-2">
        {summary && (
          <>
            <div className="flex items-baseline gap-1.5">
              <span className={cn("font-mono text-xl font-medium", summary.low_valid_share ? "text-rl-red" : "text-ok")}>{one.format(summary.valid_pct)}%</span>
              <span className="text-xs">valid</span>
              <span className="flex-1" />
              <span className="font-mono text-xs text-muted-foreground">
                {count.format(summary.valid)} of {count.format(summary.total)}
              </span>
            </div>
            {summary.low_valid_share && (
              <p className="mt-1 flex items-center gap-1.5 text-xs text-rl-red">
                <AlertTriangle className="size-3.5" />
                Under half the readings count: treat this scan with care.
              </p>
            )}
            <div className="t-label mt-3 mb-1 text-[10px]">Not counted</div>
            <Count label="No reading" n={ex!.no_reading} />
            <Count label="Negative" n={ex!.negative} />
          </>
        )}
        {READING_LIMITS.map((key) => (
          <div key={key}>
            {row(key)}
            {summary && (
              <p className="-mt-0.5 mb-1 text-right text-[11px] text-muted-foreground">
                {key === "upper_reading_limit"
                  ? `excludes ${count.format(summary.excluded.above_limit)}${summary.upper_limit_mm != null ? ` above ${summary.upper_limit_mm.toFixed(2)} mm` : ""}`
                  : summary.limits.minimum_real_value_mm == null
                    ? "not set"
                    : `excludes ${count.format(summary.excluded.below_min_real)}`}
              </p>
            )}
          </div>
        ))}
        {summary && summary.bands.length > 0 && (
          <>
            <div className="t-label mt-3 mb-1 text-[10px]">Valid readings by wall left, % of nominal</div>
            {summary.bands.map((b) => (
              <div key={b.code} className="grid h-[18px] grid-cols-[76px_1fr_52px] items-center gap-2 text-xs text-ink-2">
                <span>{b.name}</span>
                <span className="h-1.5 overflow-hidden rounded-[2px] bg-hover">
                  <span className="block h-full" style={{ width: b.count ? `max(2px, ${(b.count / biggest) * 100}%)` : 0, background: `var(--band-${b.code - 10})` }} />
                </span>
                <b className="text-right font-mono font-medium text-foreground">{count.format(b.count)}</b>
              </div>
            ))}
            {summary.valid_min_mm != null && (
              <p className="mt-1.5 text-[11px] text-muted-foreground">
                Thinnest {summary.valid_min_mm.toFixed(1)} mm{summary.nominal_mm ? `, ${one.format((summary.valid_min_mm / summary.nominal_mm) * 100)}% of nominal` : ""}.
              </p>
            )}
          </>
        )}
        <Button size="sm" variant="outline" className="mt-2" onClick={() => go(`/scans/${scanId}`)}>
          Edit readings
        </Button>
      </div>
    </details>
  );
}

function Count({ label, n }: { label: string; n: number }) {
  return (
    <div className="flex h-6 items-center justify-between text-[13px] text-ink-2">
      <span>{label}</span>
      <b className="font-mono font-medium text-foreground">{count.format(n)}</b>
    </div>
  );
}
