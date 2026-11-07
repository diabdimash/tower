// One scan's assessment screen. For now its inputs: grouped as the engineer
// thinks of them, saved as they're typed, each refused value said at its box,
// with the values the engine derives from them and the scan beside them.
import { ArrowLeft, Check, CircleAlert, CloudOff, Grid3x3, Loader2 } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { useLocation } from "wouter";

import { api, data, fetchAssessmentStates, type AssessmentState, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";

import { AssessmentBadge } from "../scan/AssessmentBadge";
import { AutoRate } from "./AutoRate";
import { CHECKS, GROUPS, type InputKey } from "./inputFields";
import { CheckRow, DerivedRow, InputRow } from "./InputRows";
import { PresetPicker } from "./PresetPicker";
import { useInputs, type InputsStatus } from "./useInputs";

export function AssessmentScreen({ scanId }: { scanId: string }) {
  const [, navigate] = useLocation();
  const [scan, setScan] = useState<Scan | null>(null);
  const [states, setStates] = useState<AssessmentState[] | null>(null);
  const inputs = useInputs(scanId);
  const { sheet, draft, status, set, commit, flush } = inputs;

  useEffect(() => {
    data(api.GET("/api/scans/{scan_id}", { params: { path: { scan_id: scanId } } })).then(setScan, () => undefined);
  }, [scanId]);

  // Whether the newest assessment still describes the scan, checked again as the inputs are saved
  useEffect(() => {
    let current = true;
    fetchAssessmentStates(scanId).then((s) => current && setStates(s), () => current && setStates(null));
    return () => {
      current = false;
    };
  }, [scanId, sheet?.inputs]);

  const leaveTo = useCallback(
    async (path: string) => {
      if (!(await flush()) && !window.confirm("Some inputs couldn't be saved yet. Leave anyway?")) return;
      const refused = draft?.refusedCount ?? 0;
      if (refused > 0 && !window.confirm(`${refused} typed input${refused === 1 ? " was" : "s were"} refused and not saved. Leave anyway?`)) {
        return;
      }
      navigate(path);
    },
    [flush, navigate, draft],
  );

  if (inputs.failed) return <p className="p-6 text-destructive">Couldn't open the inputs: {inputs.failed}</p>;

  const changedFromPreset = new Set(sheet?.changed_from_preset ?? []);
  return (
    <div className="flex h-full flex-col">
      <header className="flex h-12 shrink-0 items-center gap-2 border-b bg-surface px-3">
        <Button variant="ghost" size="icon" title="Back to scans" onClick={() => void leaveTo("/")}>
          <ArrowLeft />
        </Button>
        <h1 className="min-w-24 truncate font-semibold" title={scan?.name}>
          {scan?.name ?? "Opening…"}
        </h1>
        {scan && <span className="shrink-0 text-muted-foreground tabular-nums max-lg:hidden">Readings v{scan.version}</span>}
        {scan && <AssessmentBadge states={states} version={scan.version} />}
        <div className="ml-auto flex items-center gap-2">
          {status && <SaveStatus status={status} onRetry={inputs.retry} />}
          <Button variant="outline" title="The scan's readings" onClick={() => void leaveTo(`/scans/${scanId}`)}>
            <Grid3x3 />
            Readings
          </Button>
        </div>
      </header>

      {sheet && draft && (
        <>
          <div className="flex h-11 shrink-0 items-center gap-3 border-b bg-surface px-3">
            <PresetPicker sheet={sheet} onChoose={inputs.fillFromPreset} />
          </div>
          <div className="min-h-0 flex-1 overflow-auto">
            {!sheet.is_set && (
              <div className="mx-4 mt-4 flex items-center gap-3 rounded-lg border border-primary/30 bg-accent px-3 py-2 text-sm text-accent-foreground">
                <CircleAlert className="size-4 shrink-0" />
                <span>
                  This scan has no inputs yet: these are the defaults. Change any, or fill them from a preset, and they're
                  saved as the scan's.
                </span>
                <Button size="sm" variant="outline" className="ml-auto" onClick={() => void inputs.keepDefaults()}>
                  Keep the defaults
                </Button>
              </div>
            )}
            <div className="grid gap-4 p-4 [grid-template-columns:repeat(auto-fill,minmax(22rem,1fr))]">
              {GROUPS.map((group) => (
                <section key={group.title} className="rounded-lg border bg-surface px-3 py-2">
                  <h2 className="mb-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">{group.title}</h2>
                  {group.fields.map((field) => (
                    <InputRow
                      key={field.key}
                      field={field}
                      draft={draft}
                      choices={field.key === "pipe_type" ? sheet.pipe_types : undefined}
                      fromPreset={changedFromPreset.has(field.key)}
                      onSet={(input) => set(field.key, input)}
                      onCommit={commit}
                      extra={
                        field.key === "corrosion_rate_lml_mm_per_yr" ? (
                          <AutoRate
                            scanId={scanId}
                            beforeAsking={flush}
                            onUse={(rate) => {
                              set(field.key, String(rate));
                              commit();
                            }}
                          />
                        ) : undefined
                      }
                    />
                  ))}
                  {group.derived && (
                    <div className="mt-1 border-t pt-1">
                      {group.derived.map((d) => (
                        <DerivedRow key={d.key} derived={d} values={sheet.derived} />
                      ))}
                    </div>
                  )}
                </section>
              ))}
              <section className="rounded-lg border bg-surface px-3 py-2">
                <h2 className="mb-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">Checks to run</h2>
                {CHECKS.map((field) => (
                  <CheckRow key={field.key} field={field} draft={draft} onSet={(on) => set(field.key as InputKey, on)} />
                ))}
              </section>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

function SaveStatus({ status, onRetry }: { status: InputsStatus; onRetry: () => void }) {
  const plural = (n: number, what: string) => `${n} ${what}${n === 1 ? "" : "s"}`;
  switch (status.state) {
    case "saved":
      return (
        <span className="flex items-center gap-1.5 text-sm text-muted-foreground [&_svg]:size-4">
          <Check className="text-emerald-600" />
          {status.isSet ? "Inputs saved" : "Defaults, not saved yet"}
        </span>
      );
    case "unsaved":
    case "saving":
      return (
        <span className="flex items-center gap-1.5 text-sm text-muted-foreground [&_svg]:size-4">
          <Loader2 className="animate-spin text-primary" />
          Saving {plural(status.count, "input")}…
        </span>
      );
    case "refused":
      return (
        <span className="flex items-center gap-1.5 text-sm text-destructive [&_svg]:size-4">
          <CircleAlert />
          {plural(status.count, "input")} not saved
        </span>
      );
    case "retrying":
      return (
        <Button variant="ghost" className="text-destructive" title={status.why} onClick={onRetry}>
          <CloudOff />
          {plural(status.count, "input")} not saved · retrying
        </Button>
      );
  }
}
