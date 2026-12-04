// Filling a flaw's inputs from a fatigue preset, and which preset they were
// last filled from with the values that differ from it now. A preset with a
// water depth also chooses the histogram at that depth; when it can't, the
// sheet's note says why.
import { Check, ListRestart } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";

import { ApiFailure, fetchFatiguePresets, type FatiguePreset, type FlawSheet } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";

import { LABELS, type FlawKey } from "./flawFields";

const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });

/** compact: in the assessment page's inputs column, the preset said above its buttons (and `extra` beside them). */
export function FatiguePresetPicker(props: { sheet: FlawSheet; onChoose: (presetId: string) => Promise<unknown>; compact?: boolean; extra?: ReactNode }) {
  const { sheet, onChoose, compact, extra } = props;
  const changed = sheet.changed_from_preset.map((k) => LABELS[k as FlawKey] ?? k);
  if (compact) {
    return (
      <div className="flex flex-col gap-2 text-[13px]">
        <p className="text-muted-foreground">
          {sheet.preset ? (
            <>
              Filled from <span className="font-medium text-foreground">{sheet.preset.name}</span>
              {changed.length > 0 ? ` · ${changed.length} changed since: ${changed.join(", ")}` : " · unchanged"}
            </>
          ) : (
            "No preset"
          )}
        </p>
        <div className="flex items-center gap-2">
          <Chooser onChoose={onChoose} size="sm" />
          {extra}
        </div>
      </div>
    );
  }
  return (
    <div className="flex min-w-0 items-center gap-2 text-sm">
      <Chooser onChoose={onChoose} />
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

function Chooser({ onChoose, size }: { onChoose: (presetId: string) => Promise<unknown>; size?: "sm" }) {
  const [open, setOpen] = useState(false);
  const [presets, setPresets] = useState<FatiguePreset[] | "failed" | null>(null);
  const [chosen, setChosen] = useState("");
  const [failed, setFailed] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (open && presets === null) fetchFatiguePresets().then(setPresets, () => setPresets("failed"));
  }, [open, presets]);

  const list = Array.isArray(presets) ? [...presets].sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true })) : [];
  const preset = list.find((p) => p.id === chosen);

  async function use(p: FatiguePreset) {
    setBusy(true);
    setFailed(null);
    try {
      await onChoose(p.id);
      setOpen(false);
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <Button variant="outline" size={size}>
          <ListRestart />
          Fill from preset
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-80">
        <p className="mb-2 font-medium">Fill the inputs from a fatigue preset</p>
        <p className="mb-3 text-xs text-muted-foreground">
          The inputs the preset holds are replaced; the rest stay as they are. A preset with a water depth also chooses the histogram at that
          depth, from the flaw's source and zone.
        </p>
        {presets === null && <p className="text-muted-foreground">Loading…</p>}
        {presets === "failed" && <p className="text-destructive">Couldn't load the fatigue presets.</p>}
        {Array.isArray(presets) && list.length === 0 && <p className="text-muted-foreground">No fatigue presets yet.</p>}
        {list.length > 0 && (
          <div className="grid gap-2">
            <select
              aria-label="Fatigue preset"
              className="h-8 w-full rounded-md border border-input bg-surface px-2 text-sm"
              value={chosen}
              onChange={(e) => setChosen(e.target.value)}
            >
              <option value="" disabled>
                Choose…
              </option>
              {list.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </select>
            {preset && (
              <p className="text-xs text-muted-foreground">
                {preset.description ? `${preset.description}. ` : ""}
                Holds {Object.keys(preset.inputs).length} input{Object.keys(preset.inputs).length === 1 ? "" : "s"}
                {preset.water_depth_ft ? ` and a water depth of ${depthFormat.format(preset.water_depth_ft)} ft` : ""}.
              </p>
            )}
            {preset && (
              <Button className="mt-1" disabled={busy} onClick={() => void use(preset)}>
                <Check />
                Use {preset.name}
              </Button>
            )}
            {failed && <p className="text-xs text-destructive">Not filled: {failed}</p>}
          </div>
        )}
      </PopoverContent>
    </Popover>
  );
}
