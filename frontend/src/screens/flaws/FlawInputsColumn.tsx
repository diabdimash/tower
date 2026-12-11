// A flaw's inputs down the left of its assessment page: how many changed since the newest answer, the
// fatigue preset, the stress histogram with its bins drawn small, then the inputs. Values that belong
// together share a row (a, 2c and p; OD and B; the weld's materials as a table).
//
// An input that another rules out is hidden but keeps its value, as in v1. The rules are the backend's:
// p only for an embedded crack, only the weld side the weld type uses, CP only in seawater, and L only
// for an external or internal surface crack (the only ones whose Mk comes from the weld geometry).
// The custom Paris law and the analysis settings are folded. An input changed since the answer shows
// the value it was assessed with. Inputs save as they're typed.
import { ChevronDown, CircleAlert, X } from "lucide-react";
import type { ReactNode } from "react";

import type { FatigueResults, FlawSheet } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

import { CheckRow, InputRow } from "../assessment/InputRows";
import type { useInputsSheet } from "../assessment/useInputs";
import { SaveAsPreset } from "../fatiguePresets/SaveAsPreset";
import { FlawDrawing } from "../home/FlawDrawing";
import { FatiguePresetPicker } from "./FatiguePresetPicker";
import {
  choiceValue,
  GROUPS,
  groupNotUsed,
  LABELS,
  notUsed,
  type FlawField,
  type FlawInputs,
  type FlawKey,
} from "./flawFields";
import { GROWING_CSS } from "./GrowingFlaw";
import { HistogramPanel } from "./HistogramPanel";
import { crackSketch } from "./sketchGeometry";

type Inputs = ReturnType<typeof useInputsSheet<FlawInputs, FlawSheet>>;
const plain = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });

type Props = {
  flawId: string;
  inputs: Inputs;
  newest: FatigueResults | null; // the newest answer, for what changed since
  note: string | null;
  onNote: (note: string | null) => void;
};

const group = (id: string) => GROUPS.find((g) => g.id === id)!;
const field = (key: FlawKey) =>
  GROUPS.flatMap((g) => g.fields).find((f) => f.key === key)!;

/** The weld sides' materials as one table: a row a property, a column a side. */
const MATERIAL_ROWS: {
  label: string;
  unit?: string;
  pp: FlawKey;
  pf: FlawKey;
}[] = [
  { label: "Yield σy", unit: "MPa", pp: "pp_yield_mpa", pf: "pf_yield_mpa" },
  {
    label: "Ultimate σu",
    unit: "MPa",
    pp: "pp_ultimate_mpa",
    pf: "pf_ultimate_mpa",
  },
  {
    label: "Modulus E",
    unit: "MPa",
    pp: "pp_elastic_modulus_mpa",
    pf: "pf_elastic_modulus_mpa",
  },
  { label: "Poisson ν", pp: "pp_poisson_ratio", pf: "pf_poisson_ratio" },
  { label: "CTOD δmat", unit: "mm", pp: "pp_ctod_mm", pf: "pf_ctod_mm" },
  { label: "ktm", pp: "scf_pp_ktm", pf: "scf_pf_ktm" },
  { label: "ktb", pp: "scf_pp_ktb", pf: "scf_pf_ktb" },
  { label: "ksr", pp: "scf_pp_ksr", pf: "scf_pf_ksr" },
  { label: "Pm/σy", pp: "ref_membrane_ratio_pp", pf: "ref_membrane_ratio_pf" },
];

export function FlawInputsColumn({
  flawId,
  inputs,
  newest,
  note,
  onNote,
}: Props) {
  const { sheet, draft, set, commit, flush } = inputs;
  if (!sheet || !draft)
    return <p className="p-4 text-muted-foreground">Opening the inputs…</p>;
  const changedFromPreset = new Set(sheet.changed_from_preset);
  const sinceAnswer = new Set(newest?.changed?.inputs ?? []);
  const assessedWith = newest?.assessment.inputs as
    Record<string, unknown> | undefined;
  const since =
    (newest?.changed?.inputs.length ?? 0) +
    (newest?.changed?.histogram ? 1 : 0);
  // The drawing shows what the boxes show, so a wrong value is seen
  const number = (key: FlawKey) => {
    const text = draft.text(key).trim();
    return text === "" ? NaN : Number(text);
  };
  const before = (f: FlawField) =>
    sinceAnswer.has(f.key)
      ? `assessed with ${shown(assessedWith?.[f.key], f.choices)}`
      : null;

  const shows = (key: FlawKey) => !notUsed(sheet.fields, key);
  /** One input as a row: its name, then its box; nothing when another input rules it out. */
  const row = (f: FlawField) =>
    !shows(f.key) ? null : (
      <div key={f.key}>
        {f.kind === "check" ? (
          <CheckRow field={f} draft={draft} onSet={(on) => set(f.key, on)} />
        ) : (
          <InputRow
            field={f}
            draft={draft}
            narrow
            choices={f.choices?.map((c) => String(c.value))}
            choiceLabels={
              f.choices &&
              Object.fromEntries(
                f.choices.map((c) => [String(c.value), c.label]),
              )
            }
            fromPreset={changedFromPreset.has(f.key)}
            onSet={(input) =>
              set(
                f.key,
                f.kind === "choice" && typeof input === "string"
                  ? choiceValue(f, input)
                  : input,
              )
            }
            onCommit={commit}
          />
        )}
        {before(f) && (
          <p className="-mt-0.5 mb-0.5 text-right text-[11px] text-rl-amber">
            {before(f)}
          </p>
        )}
      </div>
    );

  /** One input as a box in a row of boxes: no name of its own (the row or column says it). */
  const cell = (key: FlawKey, label: string) => {
    const f = field(key);
    const state = draft.stateOf(key);
    const refused = state.state === "refused";
    const was = before(f);
    return (
      <Input
        aria-label={label}
        inputMode="decimal"
        value={draft.text(key)}
        placeholder={f.kind === "optional" ? "none" : undefined}
        aria-invalid={refused}
        title={[
          label,
          f.help,
          refused ? state.why : null,
          changedFromPreset.has(key) ? "Changed from the preset" : null,
          was,
        ]
          .filter(Boolean)
          .join("\n")}
        onChange={(e) => set(key, e.target.value)}
        onBlur={commit}
        onKeyDown={(e) => e.key === "Enter" && commit()}
        className={cn(
          "h-7 px-2 text-right font-mono text-[13px]",
          state.state !== "saved" && !refused && "border-link/60",
          changedFromPreset.has(key) && "border-link",
          was && "border-rl-amber",
        )}
      />
    );
  };
  const refusals = (keys: FlawKey[]) =>
    keys.map((key) => {
      const s = draft.stateOf(key);
      return s.state === "refused" ? (
        <p
          key={key}
          className="flex items-start justify-end gap-1 pt-0.5 text-right text-xs text-destructive"
        >
          <CircleAlert className="mt-px size-3.5 shrink-0" />
          {LABELS[key]}: {s.why}. Not saved
        </p>
      ) : null;
    });
  const changedNotes = (keys: FlawKey[]) =>
    keys.map((key) => {
      const was = before(field(key));
      return was ? (
        <p key={key} className="text-right text-[11px] text-rl-amber">
          {LABELS[key]} {was}
        </p>
      ) : null;
    });

  /** Boxes side by side under their names: a, 2c, p; OD, B. */
  const boxes = (all: { key: FlawKey; name: string; unit?: string }[]) => {
    const items = all.filter((i) => shows(i.key));
    return items.length === 0 ? null : (
      <div className="mt-1">
        <div
          className="grid gap-2"
          style={{
            gridTemplateColumns: `repeat(${items.length}, minmax(0, 1fr))`,
          }}
        >
          {items.map((i) => (
            <label key={i.key} className="flex min-w-0 flex-col gap-0.5">
              <span
                className="truncate text-xs text-ink-2"
                title={field(i.key).help}
              >
                <i>{i.name}</i>
                {i.unit && (
                  <span className="text-muted-foreground">, {i.unit}</span>
                )}
              </span>
              {cell(i.key, LABELS[i.key])}
            </label>
          ))}
        </div>
        {refusals(items.map((i) => i.key))}
        {changedNotes(items.map((i) => i.key))}
      </div>
    );
  };

  const crack = {
    a: number("initial_a_mm"),
    twoC: number("initial_2c_mm"),
    p: number("embedment_p_mm"),
    wall: number("wall_thickness_mm"),
    location: String(draft.value("crack_location") ?? "EXT"),
  };
  const drawable =
    [crack.a, crack.twoC, crack.wall].every(
      (v) => Number.isFinite(v) && v > 0,
    ) &&
    Number.isFinite(crack.p) &&
    crack.p >= 0;
  const crackProblems = crackSketch(crack).problems; // what can't be right about the crack, said before anything runs
  // the weld side(s) the weld type uses; both while the rules aren't known
  const sides = (
    [
      { id: "pp", title: "pipe-pipe (B)", short: "Pipe-pipe B" },
      { id: "pf", title: "pipe-flange (A, C)", short: "Flange A, C" },
    ] as const
  ).filter((side) => !groupNotUsed(sheet.fields, group(side.id)));

  return (
    <div className="flex flex-col">
      <style>{GROWING_CSS}</style>
      <div className="flex h-10 items-center gap-2 border-b px-4">
        <b className="font-semibold">Inputs</b>
        <span className="flex-1" />
        {since > 0 && (
          <span
            className="text-xs text-rl-amber"
            title={[
              ...(newest?.changed?.inputs ?? []).map(
                (k) => LABELS[k as FlawKey] ?? k,
              ),
              newest?.changed?.histogram ? "the stress histogram" : null,
            ]
              .filter(Boolean)
              .join(", ")}
          >
            {since} changed since assessed
          </span>
        )}
      </div>

      {note && (
        <div
          role="status"
          className="flex items-start gap-2 border-b bg-warning px-4 py-2 text-xs text-warning-foreground"
        >
          <CircleAlert className="mt-px size-3.5 shrink-0" />
          <span className="flex-1">{note}</span>
          <Button
            variant="ghost"
            size="icon"
            className="size-5"
            title="Dismiss"
            onClick={() => onNote(null)}
          >
            <X />
          </Button>
        </div>
      )}
      {!sheet.is_set && (
        <div className="flex flex-col gap-2 border-b bg-link-soft px-4 py-2.5 text-xs">
          <span>
            This flaw has no inputs yet: these are the defaults. Change any, or
            fill them from a preset, and they're saved as the flaw's.
          </span>
          <Button
            size="sm"
            variant="outline"
            className="self-start"
            onClick={() => void inputs.keepDefaults()}
          >
            Keep the defaults
          </Button>
        </div>
      )}

      <section className="flex flex-col gap-2 border-b px-4 py-3">
        <h2 className="t-label">Fatigue preset</h2>
        <FatiguePresetPicker
          sheet={sheet}
          compact
          onChoose={async (presetId) => {
            const next = await inputs.fillFromPreset(presetId);
            onNote(next.note ?? null);
          }}
          extra={
            <SaveAsPreset
              values={async () =>
                (await flush())
                  ? ((inputs.saved()?.inputs as
                      Record<string, unknown> | undefined) ?? null)
                  : null
              }
              waterDepthFt={sheet.flaw.histogram?.water_depth_ft ?? null}
              size="sm"
            />
          }
        />
      </section>

      <HistogramPanel
        flawId={flawId}
        sheet={sheet}
        onSheet={inputs.replace}
        bare
      />

      <Section title="The crack">
        {row(field("weld_type"))}
        {row(field("crack_location"))}
        {boxes([
          { key: "initial_a_mm", name: "a", unit: "mm" },
          { key: "initial_2c_mm", name: "2c", unit: "mm" },
          { key: "embedment_p_mm", name: "p", unit: "mm" },
        ])}
        {drawable && !crackProblems.length && (
          <div className="mx-auto mt-1 w-full max-w-[190px]">
            <FlawDrawing shape={crack} />
          </div>
        )}
        {crackProblems.map((p) => (
          <p
            key={p}
            className="mt-1 flex items-start gap-1 text-xs text-destructive"
          >
            <CircleAlert className="mt-px size-3.5 shrink-0" />
            {p}
          </p>
        ))}
      </Section>

      <Section title="Pipe">
        {boxes([
          { key: "outer_diameter_mm", name: "OD", unit: "mm" },
          { key: "wall_thickness_mm", name: "B", unit: "mm" },
        ])}
      </Section>

      <Section
        title={
          sides.length === 1
            ? `Weld materials · ${sides[0]!.title}`
            : "Weld materials"
        }
      >
        <table className="mt-1 w-full text-[13px]">
          {sides.length > 1 && (
            <thead>
              <tr>
                <th />
                {sides.map((side) => (
                  <th
                    key={side.id}
                    className="t-label w-[84px] pb-1 pl-1 text-right text-[10px]"
                  >
                    {side.short}
                  </th>
                ))}
              </tr>
            </thead>
          )}
          <tbody>
            {MATERIAL_ROWS.map((m) => (
              <tr key={m.label}>
                <th
                  className="py-0.5 pr-1 text-left font-normal whitespace-nowrap text-ink-2"
                  title={field(m.pp).label}
                >
                  {m.label}
                  {m.unit && (
                    <span className="text-muted-foreground">, {m.unit}</span>
                  )}
                </th>
                {sides.map((side) => (
                  <td
                    key={side.id}
                    className={cn(
                      "py-0.5 pl-1",
                      sides.length === 1 ? "w-[8rem]" : "w-[84px]",
                    )}
                  >
                    {cell(m[side.id], LABELS[m[side.id]])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        {refusals(
          MATERIAL_ROWS.flatMap((m) => sides.map((side) => m[side.id])),
        )}
        {changedNotes(
          MATERIAL_ROWS.flatMap((m) => sides.map((side) => m[side.id])),
        )}
      </Section>

      <Section title="Weld geometry">
        {boxes([
          { key: "weld_attachment_length_mm", name: "L", unit: "mm" },
          { key: "weld_hi_low_mm", name: "hi-lo", unit: "mm" },
          { key: "weld_wt_tolerance_percent", name: "B tol.", unit: "%" },
        ])}
      </Section>

      <Section title="Environment">
        {group("environment").fields.map(row)}
      </Section>

      <Section title="Loading">
        {boxes([
          { key: "design_yield_mpa", name: "design σy", unit: "MPa" },
          { key: "primary_bending_mpa", name: "Pb₀", unit: "MPa" },
        ])}
        {boxes([
          { key: "km_misalignment", name: "km" },
          { key: "ref_bending_ratio", name: "Pb/σy, all welds" },
        ])}
      </Section>

      {(["paris", "analysis"] as const).map((id) => {
        const g = group(id);
        const given = g.fields.filter(
          (f) => f.kind === "optional" && draft.value(f.key) != null,
        ).length;
        const open = g.fields.some(
          (f) =>
            sinceAnswer.has(f.key) || draft.stateOf(f.key).state === "refused",
        );
        const gist =
          id === "paris"
            ? given
              ? `${given} given`
              : "BS7910's"
            : `${String(draft.value("max_years") ?? "–")} yr · BS7910 ${String(draft.value("bs7910_version") ?? "–")}`;
        return (
          <details
            key={id}
            className="group border-b px-4 py-2.5"
            open={open || undefined}
          >
            <summary className="flex cursor-pointer list-none items-center gap-2 [&::-webkit-details-marker]:hidden">
              <span className="t-label">{g.title}</span>
              <span className="text-xs text-muted-foreground">{gist}</span>
              <span className="flex-1" />
              <ChevronDown className="size-3.5 text-muted-foreground transition-transform group-open:rotate-180" />
            </summary>
            <div className="mt-2">{g.fields.map(row)}</div>
          </details>
        );
      })}
    </div>
  );
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="border-b px-4 py-2.5">
      <h2 className="t-label">{title}</h2>
      <div className="mt-0.5">{children}</div>
    </section>
  );
}

function shown(
  value: unknown,
  choices?: { value: string | number; label: string }[],
): string {
  if (value == null) return "none";
  const choice = choices?.find((c) => String(c.value) === String(value));
  if (choice) return choice.label;
  if (typeof value === "boolean") return value ? "on" : "off";
  return typeof value === "number" ? plain.format(value) : String(value);
}
