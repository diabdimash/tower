// A flaw previewed beside the flaw list (M9 slice 7): its remaining life and how it ends, why it is
// stale or not ready, the crack drawn to scale in the wall, and its crack, histogram, preset and v1.
import { CircleAlert, X } from "lucide-react";

import type { FlawRow, RemainingLifeLimits } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { CrackSketch } from "./CrackSketch";
import { crackText } from "./flawGroups";
import { failureLabel, histogramText, LOCATION_LABEL, stateWhy, WELD_LABEL } from "./listState";

const years = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const mm = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const LEVEL_TEXT: Record<string, string> = { red: "text-rl-red", amber: "text-rl-amber", ok: "text-foreground" };

export function FlawPreview({ row, onClose, go }: { row: FlawRow; limits?: RemainingLifeLimits; onClose: () => void; go: (to: string) => void }) {
  const life = row.answer?.remaining_life_years;
  const why = row.state === "up_to_date" ? "" : stateWhy(row);
  const where = [row.batch?.name, row.weld_type && (WELD_LABEL[row.weld_type] ?? row.weld_type), row.crack_location && (LOCATION_LABEL[row.crack_location] ?? row.crack_location).toLowerCase()].filter(Boolean).join(" · ");
  const canDraw = row.initial_a_mm != null && row.initial_2c_mm != null && row.wall_thickness_mm != null;
  return (
    <aside className="sticky top-0 flex h-[calc(100vh-2rem)] w-[300px] shrink-0 flex-col gap-3 overflow-y-auto border-l bg-surface p-4" aria-label={`Preview of ${row.name}`}>
      <div className="flex items-start gap-2">
        <div className="min-w-0 flex-1">
          <p className="t-label">Preview</p>
          <p className="truncate font-medium" title={row.name}>
            {row.name}
          </p>
          <p className="text-xs text-muted-foreground">{where || "No inputs yet"}</p>
        </div>
        <Button variant="ghost" size="icon" className="size-7" title="Close the preview" onClick={onClose}>
          <X />
        </Button>
      </div>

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
        <CrackSketch
          shape={{ a: row.initial_a_mm!, twoC: row.initial_2c_mm!, p: row.embedment_p_mm ?? 0, wall: row.wall_thickness_mm!, location: row.crack_location ?? "EXT" }}
        />
      )}

      <dl className="grid grid-cols-[88px_1fr] gap-x-3 gap-y-1.5 text-[13px]">
        <dt className="t-label pt-0.5" title="Depth a, length 2c and, embedded, embedment p">
          a · 2c · p
        </dt>
        <dd className="font-mono">{row.initial_a_mm == null ? "–" : `${crackText(row)} mm`}</dd>
        {row.answer && (
          <>
            <dt className="t-label pt-0.5">At failure</dt>
            <dd className="font-mono">
              {row.answer.final_a_mm == null ? "–" : `a ${mm.format(row.answer.final_a_mm)} · 2c ${row.answer.final_2c_mm == null ? "–" : mm.format(row.answer.final_2c_mm)}`}
            </dd>
          </>
        )}
        <dt className="t-label pt-0.5">Histogram</dt>
        <dd className="min-w-0 break-words" title={row.histogram?.source}>
          {row.histogram ? histogramText(row.histogram) : <span className="text-muted-foreground">none chosen</span>}
        </dd>
        <dt className="t-label pt-0.5">Preset</dt>
        <dd>{row.preset?.name ?? <span className="text-muted-foreground">none</span>}</dd>
        {row.v1 && (
          <>
            <dt className="t-label pt-0.5">v1</dt>
            <dd className="font-mono" title={`What v1 showed: ${failureLabel(row.v1.failure_mode)}`}>
              {row.v1.remaining_life_years == null ? "–" : `${years.format(row.v1.remaining_life_years)} y`}
            </dd>
          </>
        )}
      </dl>

      <div className="mt-auto flex gap-2 pt-2">
        <Button className="flex-1" onClick={() => go(`/flaws/${row.id}`)}>
          Open
        </Button>
      </div>
    </aside>
  );
}
