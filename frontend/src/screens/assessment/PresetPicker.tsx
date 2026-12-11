// Filling the inputs from a preset, chosen as v1 did: riser model, then pipe
// type, then (for a main tube) joint type. Presets without a riser model (v1's
// "Migrated" ones) aren't offered, as in v1.
import { Check, ListRestart } from "lucide-react";
import { type ReactNode, useEffect, useMemo, useState } from "react";

import { fetchPresets, type Preset, type ScanInputs } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { useApi } from "@/lib/use-api";

import { SaveAsPreset } from "../presets/SaveAsPreset";
import { LABELS, type InputKey } from "./inputFields";

const selectClass =
  "h-8 w-full rounded-md border border-input bg-surface px-2 outline-none focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/30";

export function PresetPicker(props: { sheet: ScanInputs; onChoose: (presetId: string) => Promise<unknown> }) {
  const { sheet, onChoose } = props;
  const changed = sheet.changed_from_preset.map((k) => LABELS[k as InputKey] ?? k);
  return (
    <div className="flex min-w-0 items-center gap-2 text-sm">
      <PresetChooser
        onChoose={async (preset) => void (await onChoose(preset.id))}
        note="The inputs the preset holds are replaced (geometry, material, loads, corrosion rate, years); the rest stay as they are."
      />
      <SaveAsPreset values={() => sheet.inputs} />
      {sheet.preset ? (
        <span className="min-w-0 truncate text-muted-foreground" title={changed.join(", ")}>
          Filled from <span className="font-medium text-foreground">{sheet.preset.name}</span>
          {changed.length > 0 ? ` · ${changed.length} changed since: ${changed.join(", ")}` : " · unchanged"}
        </span>
      ) : (
        <span className="text-muted-foreground">No preset</span>
      )}
    </div>
  );
}

/** "Fill from preset": riser model, then pipe type, then joint type, as v1 offered them. */
export function PresetChooser(props: { onChoose: (preset: Preset) => Promise<void> | void; note: string; compact?: boolean; label?: string }) {
  const { onChoose, note, compact, label } = props;
  const [open, setOpen] = useState(false);
  const [presets, setPresets] = useState<Preset[] | "failed" | null>(null);
  const [model, setModel] = useState("");
  const [pipeType, setPipeType] = useState("");
  const [jointType, setJointType] = useState("");
  const [busy, setBusy] = useState<string | null>(null);

  useEffect(() => {
    if (open && presets === null) fetchPresets().then(setPresets, () => setPresets("failed"));
  }, [open, presets]);

  const offered = useMemo(() => (Array.isArray(presets) ? presets.filter((p) => p.manufacturer) : []), [presets]);
  const models = unique(offered.map((p) => p.manufacturer!));
  const ofModel = offered.filter((p) => p.manufacturer === model);
  const pipeTypes = unique(ofModel.map((p) => p.pipe_type ?? ""));
  const ofType = ofModel.filter((p) => (p.pipe_type ?? "") === pipeType);
  const jointTypes = unique(ofType.map((p) => p.joint_type ?? ""));
  const chosen = ofType.length === 1 ? ofType[0] : ofType.find((p) => (p.joint_type ?? "") === jointType);

  // Each choice narrows the next; a single option is taken
  useEffect(() => setPipeType(pipeTypes.length === 1 ? (pipeTypes[0] ?? "") : ""), [model, presets]);
  useEffect(() => setJointType(jointTypes.length === 1 ? (jointTypes[0] ?? "") : ""), [model, pipeType, presets]);

  async function choose(preset: Preset) {
    setBusy(null);
    try {
      await onChoose(preset);
      setOpen(false);
    } catch (error) {
      setBusy(error instanceof Error ? error.message : String(error));
    }
  }

  return (
    <Popover open={open} onOpenChange={setOpen}>
        <PopoverTrigger asChild>
          <Button variant="outline" size={compact ? "sm" : "default"}>
            <ListRestart />
            {label ?? (compact ? "Choose a preset…" : "Fill from preset")}
          </Button>
        </PopoverTrigger>
        <PopoverContent className="w-80">
          <p className="mb-2 font-medium">Fill the inputs from a preset</p>
          <p className="mb-3 text-xs text-muted-foreground">{note}</p>
          {presets === null && <p className="text-muted-foreground">Loading…</p>}
          {presets === "failed" && <p className="text-destructive">Couldn't load the presets.</p>}
          {Array.isArray(presets) && models.length === 0 && <p className="text-muted-foreground">No presets yet.</p>}
          {models.length > 0 && (
            <div className="grid gap-2">
              <Choice label="Riser model" value={model} options={models} onChange={setModel} />
              {model && pipeTypes.length > 1 && (
                <Choice label="Pipe type" value={pipeType} options={pipeTypes} onChange={setPipeType} />
              )}
              {pipeType && jointTypes.length > 1 && (
                <Choice label="Joint type" value={jointType} options={jointTypes} onChange={setJointType} />
              )}
              {chosen && (
                <Button className="mt-1" onClick={() => void choose(chosen)}>
                  <Check />
                  Use {chosen.name}
                </Button>
              )}
              {busy && <p className="text-xs text-destructive">Not filled: {busy}</p>}
            </div>
          )}
        </PopoverContent>
    </Popover>
  );
}

/**
 * The preset as three choices in a row, as v1's inputs had them: riser model, pipe, joint.
 * Once they settle on one preset it is chosen at once (no extra click); a choice with one
 * option is taken, a main tube's joint starts at Slick (as v1), and changing the model keeps
 * the pipe and joint where the new model has them. Starts from the preset named, if any.
 */
type StepsProps = {
  current?: string | null;
  onChoose: (preset: Preset) => Promise<void> | void;
  disabled?: boolean;
  /** One scan's: its pipe type, shown as the Pipe and set by it when no preset is chosen. */
  pipeType?: string;
  pipeTypes?: string[];
  onPipe?: (pipeType: string) => void;
};

export function PresetSteps(props: StepsProps) {
  const { current, onChoose, disabled, pipeType = "", pipeTypes = [], onPipe } = props;
  const loaded = useApi(fetchPresets);
  const presets = loaded.state === "ready" ? loaded.value : loaded.state === "failed" ? "failed" : null;
  const [pick, setPick] = useState({ model: "", pipe: "", joint: "" });
  const [problem, setProblem] = useState<string | null>(null);
  const offered = useMemo(() => (Array.isArray(presets) ? presets.filter((p) => p.manufacturer) : []), [presets]);

  // Start from the scans' own preset, when they share one
  useEffect(() => {
    const p = offered.find((x) => x.name === current);
    setPick(p ? { model: p.manufacturer!, pipe: p.pipe_type ?? "", joint: p.joint_type ?? "" } : (was) => ({ model: was.model, pipe: onPipe ? pipeType : "", joint: "" }));
  }, [offered, current, pipeType]);   // eslint-disable-line react-hooks/exhaustive-deps

  const ofModel = (m: string) => offered.filter((p) => p.manufacturer === m);
  const ofPipe = (m: string, t: string) => ofModel(m).filter((p) => (p.pipe_type ?? "") === t);
  const pipesOf = (m: string) => unique(ofModel(m).map((p) => p.pipe_type ?? ""));
  const jointsOf = (m: string, t: string) => unique(ofPipe(m, t).map((p) => p.joint_type ?? ""));
  const keepOr = (want: string, options: string[], preferred?: string) =>
    options.includes(want) ? want : options.length === 1 ? options[0]! : preferred && options.includes(preferred) ? preferred : "";

  function settle(model: string, pipe: string, joint: string) {
    if (!model) {   // no riser model yet: the pipe is only the scan's pipe type
      setPick({ model, pipe, joint: "" });
      if (onPipe && pipe && pipe !== pipeType) onPipe(pipe);
      return;
    }
    const next = { model, pipe: keepOr(pipe, pipesOf(model)), joint: "" };
    next.joint = next.pipe ? keepOr(joint, jointsOf(model, next.pipe), "Slick") : "";
    setPick(next);
    const matches = ofPipe(next.model, next.pipe);
    const chosen = matches.length === 1 ? matches[0] : matches.find((p) => (p.joint_type ?? "") === next.joint);
    if (chosen && next.pipe) {
      setProblem(null);
      Promise.resolve(onChoose(chosen)).catch((e) => setProblem(e instanceof Error ? e.message : String(e)));
    } else if (onPipe && next.pipe && next.pipe !== pipeType) onPipe(next.pipe);
  }

  if (presets === "failed") return <p className="text-xs text-destructive">Couldn't load the presets.</p>;
  const models = unique(offered.map((p) => p.manufacturer!));
  const pipes = pick.model ? pipesOf(pick.model) : onPipe ? unique([...pipeTypes, pipeType].filter(Boolean)) : [];
  const joints = pick.model && pick.pipe ? jointsOf(pick.model, pick.pipe) : [];
  const step = "h-8 w-full min-w-0 truncate rounded-md border border-input bg-surface pr-1 pl-1.5 text-[13px] outline-none focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/30 disabled:opacity-50";
  return (
    <div>
      <div className="grid grid-cols-[0.8fr_1.3fr_0.9fr] gap-1.5">
        <Step label="Riser model">
          <select className={step} value={pick.model} disabled={disabled || !models.length} onChange={(e) => settle(e.target.value, pick.pipe, pick.joint)}>
            <option value="" disabled>{presets === null ? "Loading…" : models.length ? "Choose…" : "None yet"}</option>
            {models.map((m) => <option key={m} value={m}>{m}</option>)}
          </select>
        </Step>
        <Step label="Pipe">
          <select className={step} value={pick.pipe} disabled={disabled || (!pick.model && !onPipe)} title={onPipe ? "The scan's pipe type" : undefined} onChange={(e) => settle(pick.model, e.target.value, pick.joint)}>
            <option value="" disabled>Choose…</option>
            {pipes.map((t) => <option key={t} value={t}>{t || "(none)"}</option>)}
          </select>
        </Step>
        <Step label="Joint">
          <select className={step} value={pick.joint} disabled={disabled || joints.length < 2} onChange={(e) => settle(pick.model, pick.pipe, e.target.value)}>
            <option value="">{joints.length < 2 ? "–" : "Choose…"}</option>
            {joints.filter(Boolean).map((j) => <option key={j} value={j}>{j}</option>)}
          </select>
        </Step>
      </div>
      {problem && <p className="mt-1 text-xs text-destructive">Not filled: {problem}</p>}
    </div>
  );
}

function Step(props: { label: string; children: ReactNode }) {
  return (
    <label className="grid min-w-0 gap-0.5 text-[11px] text-muted-foreground">
      {props.label}
      {props.children}
    </label>
  );
}

function Choice(props: { label: string; value: string; options: string[]; onChange: (v: string) => void }) {
  return (
    <label className="grid gap-1 text-xs text-muted-foreground">
      {props.label}
      <select className={selectClass + " text-sm text-foreground"} value={props.value} onChange={(e) => props.onChange(e.target.value)}>
        <option value="" disabled>
          Choose…
        </option>
        {props.options.map((o) => (
          <option key={o} value={o}>
            {o || "(none)"}
          </option>
        ))}
      </select>
    </label>
  );
}

function unique(values: string[]): string[] {
  return [...new Set(values)].sort();
}
