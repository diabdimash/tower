// A flaw previewed beside the flaw list: its remaining life and how it ends, why it is
// stale or not ready, the crack drawn to scale in the wall, and its crack, histogram, preset and v1.
import { CircleAlert, Share2, X } from "lucide-react";
import { useState } from "react";

import type { FlawRow, RemainingLifeLimits } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { FlawDrawing } from "../home/FlawDrawing";
import { PreviewActions } from "../scanList/ScanPreview";
import { ShareDialog } from "../share/ShareDialog";
import { GROWING_CSS } from "./GrowingFlaw";
import { crackText, failureLabel, histogramText, LOCATION_LABEL, stateWhy, WELD_LABEL } from "./flawText";
import { LEVEL_TEXT } from "@/lib/checks";

const years = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const mm = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export function FlawPreview({ row, onClose, go }: { row: FlawRow; limits?: RemainingLifeLimits; onClose: () => void; go: (to: string) => void }) {
  const life = row.answer?.remaining_life_years;
  const why = row.state === "up_to_date" ? "" : stateWhy(row);
  const where = [row.weld_type && (WELD_LABEL[row.weld_type] ?? row.weld_type), row.crack_location && (LOCATION_LABEL[row.crack_location] ?? row.crack_location).toLowerCase()].filter(Boolean).join(" · ");
  const canDraw = row.initial_a_mm != null && row.initial_2c_mm != null && row.wall_thickness_mm != null;
  const [sharing, setSharing] = useState(false);
  return (
    <aside className="sticky top-0 flex h-[calc(100vh-1.75rem)] w-[388px] shrink-0 flex-col gap-4 overflow-y-auto border-l bg-surface p-5" aria-label={`Preview of ${row.name}`}>
      <header className="flex flex-col gap-2">
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          <span className="min-w-0 flex-1 truncate">
            {row.batch ? (
              <>
                Flaw in{" "}
                <button type="button" className="text-link hover:underline" title="Open the flaw batch" onClick={() => go(`/flaw-batches/${row.batch!.id}`)}>
                  {row.batch.name}
                </button>
              </>
            ) : (
              "Flaw on its own"
            )}
          </span>
          <Button variant="ghost" size="icon" className="-my-1 -mr-1 size-7" title="Close the preview" onClick={onClose}>
            <X />
          </Button>
        </div>
        <h2 className="text-base leading-snug font-semibold break-words" title={row.name}>
          {row.name}
        </h2>
        <p className="text-[13px] text-ink-2">{where || "No inputs yet"}</p>
      </header>

      {row.answer ? (
        <p className="flex items-baseline gap-2">
          <span className={cn("font-mono text-3xl font-semibold tabular-nums", LEVEL_TEXT[row.level ?? ""] ?? "text-foreground", row.state !== "up_to_date" && "opacity-75")}>
            {life == null ? "–" : years.format(life)}
          </span>
          <span className="text-muted-foreground">years</span>
          <span className="text-sm">{failureLabel(row.answer.failure_mode)}</span>
        </p>
      ) : (
        <p className="text-muted-foreground">{row.state === "not_ready" ? "Not ready to assess" : "Not assessed yet"}</p>
      )}

      {why && (
        <p className="flex gap-2 rounded-[4px] bg-warning px-3 py-2 text-xs text-warning-foreground">
          <CircleAlert className="mt-px size-3.5 shrink-0" />
          {why}
        </p>
      )}

      {canDraw && (
        <div className="mx-auto w-full max-w-[300px]">
          <style>{GROWING_CSS}</style>
          <FlawDrawing
            shape={{ a: row.initial_a_mm!, twoC: row.initial_2c_mm!, p: row.embedment_p_mm ?? 0, wall: row.wall_thickness_mm!, location: row.crack_location ?? "EXT" }}
            now={row.answer?.final_a_mm != null && row.answer.final_2c_mm != null ? { a: row.answer.final_a_mm, twoC: row.answer.final_2c_mm } : undefined}
            failed={row.answer?.final_a_mm != null}
          />
        </div>
      )}

      <dl className="grid grid-cols-[76px_1fr] gap-x-3 gap-y-2 text-[13px]">
        <dt className="text-muted-foreground" title="Depth a, length 2c and, embedded, embedment p">
          Crack
        </dt>
        <dd className="font-mono">{row.initial_a_mm == null ? "–" : `${crackText(row)} mm`}<span className="ml-1.5 font-sans text-xs text-muted-foreground">a · 2c · p</span></dd>
        {row.answer && (
          <>
            <dt className="text-muted-foreground">At failure</dt>
            <dd className="font-mono">
              {row.answer.final_a_mm == null ? "–" : `a ${mm.format(row.answer.final_a_mm)} · 2c ${row.answer.final_2c_mm == null ? "–" : mm.format(row.answer.final_2c_mm)}`}
            </dd>
          </>
        )}
        <dt className="text-muted-foreground">Histogram</dt>
        <dd className="min-w-0 break-words" title={row.histogram?.source}>
          {row.histogram ? histogramText(row.histogram) : <span className="text-muted-foreground">none chosen</span>}
        </dd>
        <dt className="text-muted-foreground">Preset</dt>
        <dd>{row.preset?.name ?? <span className="text-muted-foreground">none</span>}</dd>
        {row.v1 && (
          <>
            <dt className="text-muted-foreground">v1 showed</dt>
            <dd className="font-mono" title={`What v1 showed: ${failureLabel(row.v1.failure_mode)}`}>
              {row.v1.remaining_life_years == null ? "–" : `${years.format(row.v1.remaining_life_years)} y`}
            </dd>
          </>
        )}
      </dl>

      <PreviewActions
        primary={
          <Button size="sm" className="w-full" onClick={() => go(`/flaws/${row.id}`)}>
            Open flaw
          </Button>
        }
      >
        <Button variant="outline" size="sm" title="Export the flaw as a .flaw package, to import on another machine" onClick={() => setSharing(true)}>
          <Share2 />
          Export…
        </Button>
      </PreviewActions>
      {sharing && (
        <ShareDialog what={{ flaw_ids: [row.id] }} sharing={{ batchName: null, scanName: row.name, count: 1, selection: true, kind: "flaw" }} onClose={() => setSharing(false)} />
      )}
    </aside>
  );
}
