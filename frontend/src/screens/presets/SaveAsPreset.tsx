// "Save as preset…": a new preset from inputs on screen (one scan's, or what
// many scans share), holding the usual riser inputs unless others are ticked.
import { BookmarkPlus } from "lucide-react";
import { useState } from "react";

import { fetchPresetsOverview, type PresetsOverview } from "@/api/client";
import { Button } from "@/components/ui/button";

import { PresetDialog } from "./PresetDialog";
import { formFrom } from "./presetForm";

type Props = {
  values: () => Record<string, unknown>;   // the inputs to start from, read when asked
  mixed?: Set<string>;                    // inputs the scans differ on
  onSaved?: (text: string) => void;
};

export function SaveAsPreset({ values, mixed, onSaved }: Props) {
  const [open, setOpen] = useState<{ overview: PresetsOverview; start: Record<string, unknown> } | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  const [made, setMade] = useState<string | null>(null);

  async function ask() {
    setFailed(null);
    try {
      setOpen({ overview: await fetchPresetsOverview(), start: values() });
    } catch (e) {
      setFailed(String(e));
    }
  }

  const models = open ? [...new Set(open.overview.presets.map((u) => u.preset.manufacturer).filter((m): m is string => !!m))].sort() : [];
  return (
    <>
      <Button variant="outline" onClick={() => void ask()} title={failed ?? "Make a preset from these inputs"}>
        <BookmarkPlus />
        Save as preset…
      </Button>
      {made && <span className="text-xs text-muted-foreground">Made {made}</span>}
      {failed && <span className="text-xs text-destructive">Couldn't list the presets: {failed}</span>}
      {open && (
        <PresetDialog
          title="Save as a new preset"
          start={formFrom(open.start)}
          pipeTypes={open.overview.pipe_types}
          models={models}
          mixed={mixed}
          onClose={() => setOpen(null)}
          onSaved={(p) => {
            setOpen(null);
            setMade(p.name);
            onSaved?.(`Preset ${p.name} made: choose it to fill scans' inputs.`);
          }}
        />
      )}
    </>
  );
}
