// "Save as preset…" on a flaw's inputs: a new fatigue preset from them,
// holding every input but the crack itself unless others are ticked.
import { BookmarkPlus } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";

import { PresetDialog } from "./PresetDialog";
import { formFrom } from "./presetForm";

const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });

type Props = {
  values: () => Promise<Record<string, unknown> | null>;   // the inputs to start from, saved first; null if they couldn't be
  waterDepthFt: number | null;                             // the flaw's histogram's, offered as a hint
};

export function SaveAsPreset({ values, waterDepthFt, size }: Props & { size?: "sm" }) {
  const [start, setStart] = useState<Record<string, unknown> | null>(null);
  const [made, setMade] = useState<string | null>(null);
  const [failed, setFailed] = useState<string | null>(null);

  async function ask() {
    setFailed(null);
    const now = await values();
    if (now) setStart(now);
    else setFailed("The inputs typed so far couldn't be saved yet");
  }

  return (
    <>
      <Button variant="outline" size={size} onClick={() => void ask()} title={failed ?? "Make a fatigue preset from these inputs"}>
        <BookmarkPlus />
        Save as preset…
      </Button>
      {made && <span className="shrink-0 text-xs whitespace-nowrap text-muted-foreground">Made {made}</span>}
      {failed && <span className="text-xs text-destructive">{failed}</span>}
      {start && (
        <PresetDialog
          title="Save as a new fatigue preset"
          start={formFrom(start)}
          depthHint={waterDepthFt ? `This flaw's histogram is at ${depthFormat.format(waterDepthFt)} ft.` : undefined}
          onClose={() => setStart(null)}
          onSaved={(p) => {
            setStart(null);
            setMade(p.name);
          }}
        />
      )}
    </>
  );
}
