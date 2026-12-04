// A flaw's inputs down the left of its assessment page (M9 slice 7), as a scan's are: how many
// changed since the newest answer, the fatigue preset, the stress histogram with its bins drawn
// small, then the inputs in v1's groups, each changed since the answer saying what it was assessed
// with, and the crack drawn to scale under its own inputs. Inputs are saved as they're typed.
import { CircleAlert, X } from "lucide-react";

import type { FatigueResults, FlawSheet } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { CheckRow, InputRow } from "../assessment/InputRows";
import type { useInputsSheet } from "../assessment/useInputs";
import { SaveAsPreset } from "../fatiguePresets/SaveAsPreset";
import { CrackSketch } from "./CrackSketch";
import { FatiguePresetPicker } from "./FatiguePresetPicker";
import { choiceValue, GROUPS, groupNotUsed, LABELS, notUsed, type FlawGroup, type FlawInputs, type FlawKey } from "./flawFields";
import { HistogramPanel } from "./HistogramPanel";

type Inputs = ReturnType<typeof useInputsSheet<FlawInputs, FlawSheet>>;
const plain = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });

type Props = {
  flawId: string;
  inputs: Inputs;
  newest: FatigueResults | null;   // the newest answer, for what changed since
  note: string | null;
  onNote: (note: string | null) => void;
};

export function FlawInputsColumn({ flawId, inputs, newest, note, onNote }: Props) {
  const { sheet, draft, set, commit, flush } = inputs;
  if (!sheet || !draft) return <p className="p-4 text-muted-foreground">Opening the inputs…</p>;
  const changedFromPreset = new Set(sheet.changed_from_preset);
  const sinceAnswer = new Set(newest?.changed?.inputs ?? []);
  const assessedWith = newest?.assessment.inputs as Record<string, unknown> | undefined;
  const since = (newest?.changed?.inputs.length ?? 0) + (newest?.changed?.histogram ? 1 : 0);
  // The sketch draws what the boxes show, refused values too, so a wrong one is seen
  const number = (key: FlawKey) => {
    const text = draft.text(key).trim();
    return text === "" ? NaN : Number(text);
  };

  const group = (g: FlawGroup) => {
    const off = groupNotUsed(sheet.fields, g);
    return (
      <section key={g.id} className={cn("border-b px-4 py-3", off && "bg-muted/50")}>
        <h2 className={cn("t-label", off && "opacity-60")}>{g.title}</h2>
        {off && <p className="text-xs text-muted-foreground">Not used: {off}. Its values are kept.</p>}
        <div className="mt-1">
          {g.fields.map((field) => {
            const before = sinceAnswer.has(field.key) ? assessedWith?.[field.key] : undefined;
            return (
              <div key={field.key}>
                {field.kind === "check" ? (
                  <CheckRow field={field} draft={draft} onSet={(on) => set(field.key, on)} />
                ) : (
                  <InputRow
                    field={field}
                    draft={draft}
                    narrow
                    choices={field.choices?.map((c) => String(c.value))}
                    choiceLabels={field.choices && Object.fromEntries(field.choices.map((c) => [String(c.value), c.label]))}
                    fromPreset={changedFromPreset.has(field.key)}
                    notUsed={off ? null : notUsed(sheet.fields, field.key)}
                    onSet={(input) => set(field.key, field.kind === "choice" && typeof input === "string" ? choiceValue(field, input) : input)}
                    onCommit={commit}
                  />
                )}
                {sinceAnswer.has(field.key) && (
                  <p className="-mt-0.5 mb-0.5 text-right text-[11px] text-rl-amber">assessed with {shown(before, field.choices)}</p>
                )}
              </div>
            );
          })}
        </div>
        {g.id === "crack" && (
          <div className="mt-2">
            <CrackSketch
              shape={{ a: number("initial_a_mm"), twoC: number("initial_2c_mm"), p: number("embedment_p_mm"), wall: number("wall_thickness_mm"), location: String(draft.value("crack_location") ?? "EXT") }}
            />
          </div>
        )}
      </section>
    );
  };

  return (
    <div className="flex flex-col">
      <div className="flex h-10 items-center gap-2 border-b px-4">
        <b className="font-semibold">Inputs</b>
        <span className="flex-1" />
        {since > 0 && (
          <span
            className="text-xs text-rl-amber"
            title={[...(newest?.changed?.inputs ?? []).map((k) => LABELS[k as FlawKey] ?? k), newest?.changed?.histogram ? "the stress histogram" : null].filter(Boolean).join(", ")}
          >
            {since} changed since assessed
          </span>
        )}
      </div>

      {note && (
        <div role="status" className="flex items-start gap-2 border-b bg-warning px-4 py-2 text-xs text-warning-foreground">
          <CircleAlert className="mt-px size-3.5 shrink-0" />
          <span className="flex-1">{note}</span>
          <Button variant="ghost" size="icon" className="size-5" title="Dismiss" onClick={() => onNote(null)}>
            <X />
          </Button>
        </div>
      )}
      {!sheet.is_set && (
        <div className="flex flex-col gap-2 border-b bg-link-soft px-4 py-2.5 text-xs">
          <span>This flaw has no inputs yet: these are the defaults. Change any, or fill them from a preset, and they're saved as the flaw's.</span>
          <Button size="sm" variant="outline" className="self-start" onClick={() => void inputs.keepDefaults()}>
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
              values={async () => ((await flush()) ? ((inputs.saved()?.inputs as Record<string, unknown> | undefined) ?? null) : null)}
              waterDepthFt={sheet.flaw.histogram?.water_depth_ft ?? null}
              size="sm"
            />
          }
        />
      </section>

      <HistogramPanel flawId={flawId} sheet={sheet} onSheet={inputs.replace} bare />

      {GROUPS.map(group)}
    </div>
  );
}

function shown(value: unknown, choices?: { value: string | number; label: string }[]): string {
  if (value == null) return "none";
  const choice = choices?.find((c) => String(c.value) === String(value));
  if (choice) return choice.label;
  if (typeof value === "boolean") return value ? "on" : "off";
  return typeof value === "number" ? plain.format(value) : String(value);
}
