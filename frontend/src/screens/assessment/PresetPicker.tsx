// Filling the inputs from a preset, chosen as v1 did: riser model, then pipe
// type, then (for a main tube) joint type. Presets without a riser model (v1's
// "Migrated" ones) aren't offered, as in v1.
import { Check, ListRestart } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import { fetchPresets, type Preset, type ScanInputs } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";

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
export function PresetChooser(props: { onChoose: (preset: Preset) => Promise<void> | void; note: string; compact?: boolean }) {
  const { onChoose, note, compact } = props;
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
            {compact ? "Choose a preset…" : "Fill from preset"}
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
