// Above the grid when it shows an assessment window's readings (opened from
// the window's detail): which window, of which assessment, its rows, and a
// way back to it. If the readings have been saved since that assessment, it
// says the grid shows them as they are now, not as they were assessed.
import { ArrowLeft, CircleAlert, Loader2, X } from "lucide-react";
import { useEffect, useState } from "react";

import { ApiFailure, fetchAssessmentResults, fetchWindow, type AssessmentResults, type WindowView } from "@/api/client";
import { Button } from "@/components/ui/button";

import { CHECK_LABELS } from "../assessment/results";
import type { OpenWindow } from "../assessment/windows";

const when = new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" });
const one = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const three = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });

export type FoundWindow = { first: number; end: number; thinnest: { row: number; col: number } | null };

type Props = {
  assessmentId: string;
  open: OpenWindow;
  currentVersion: number | undefined;
  onFound: (found: FoundWindow | null) => void;
  onBack: () => void;
  onClose: () => void;
};

type Loaded = { results: AssessmentResults; view: WindowView } | { failed: string };

export function WindowBar({ assessmentId, open, currentVersion, onFound, onBack, onClose }: Props) {
  const [loaded, setLoaded] = useState<Loaded | null>(null);

  useEffect(() => {
    let current = true;
    setLoaded(null);
    Promise.all([fetchAssessmentResults(assessmentId), fetchWindow(assessmentId, open.check, open.window)]).then(
      ([results, view]) => {
        if (!current) return;
        setLoaded({ results, view });
        const r = view.readings;
        onFound({ first: r.first_row, end: r.first_row + r.values.length, thinnest: r.thinnest ? { row: r.first_row + r.thinnest.row, col: r.thinnest.col } : null });
      },
      (e: unknown) => {
        if (!current) return;
        setLoaded({ failed: e instanceof ApiFailure ? e.body.detail : e instanceof Error ? e.message : String(e) });
        onFound(null);
      },
    );
    return () => {
      current = false;
    };
  }, [assessmentId, open.check, open.window]);   // onFound is the screen's state setter, which never changes

  const label = `${CHECK_LABELS[open.check] ?? open.check} window ${open.window}`;
  return (
    <div role="status" className="flex min-h-11 shrink-0 flex-wrap items-center gap-x-3 gap-y-1 border-b bg-accent px-3 py-1.5 text-sm text-accent-foreground">
      {!loaded ? (
        <span className="flex items-center gap-2">
          <Loader2 className="size-4 animate-spin" />
          Finding the readings of {label}…
        </span>
      ) : "failed" in loaded ? (
        <span className="flex items-center gap-2 text-destructive">
          <CircleAlert className="size-4 shrink-0" />
          Can't show {label}'s readings: {loaded.failed}
        </span>
      ) : (
        <>
          <span className="font-medium">
            {label} <span className="font-normal">of {loaded.view.window_count}</span>
          </span>
          <span className="tabular-nums">
            rows {one.format(loaded.view.readings.axial_mm[0] ?? 0)} to{" "}
            {one.format(loaded.view.readings.axial_mm[loaded.view.readings.axial_mm.length - 1] ?? 0)} mm, outlined
            {loaded.view.readings.thinnest && <> · thinnest {three.format(loaded.view.readings.thinnest.mm)} mm, selected</>}
          </span>
          <span className="text-xs opacity-80">assessed {when.format(new Date(loaded.results.state.created_at))}</span>
          {loaded.results.state.readings_changed && (
            <span className="flex items-center gap-1.5 rounded-md bg-warning px-2 py-0.5 text-xs text-warning-foreground">
              <CircleAlert className="size-3.5" />
              Readings saved since: it was assessed on v{loaded.results.state.readings_version ?? "?"}; these are v{currentVersion ?? "?"}
            </span>
          )}
        </>
      )}
      <div className="ml-auto flex items-center gap-1">
        <Button variant="outline" size="sm" onClick={onBack}>
          <ArrowLeft />
          Back to the window
        </Button>
        <Button variant="ghost" size="icon" title="Stop showing the window" onClick={onClose}>
          <X />
        </Button>
      </div>
    </div>
  );
}
