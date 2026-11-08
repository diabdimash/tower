// Compress (under Advanced, from a batch's selection or a scan's grid): what
// it would do to each scan first, then a run in the background, then how it
// went. Nothing changes until Compress is pressed; each compressed scan gets a
// new readings version, its earlier ones and their assessments kept.
import { AlertTriangle, Loader2 } from "lucide-react";
import { useEffect, useState } from "react";

import { ApiFailure, fetchCompress, previewCompress, startCompress, type CompressPlan, type CompressRun } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";

import { groups, refusals, runText, scans } from "./compressText";

type Props = {
  scanIds: string[];
  /** The readings version each scan was shown as (the grid's); compress refuses if it was saved since. */
  bases?: Record<string, string>;
  onClose: () => void;
  /** Called once the run has finished, with how many scans were compressed. */
  onDone: (compressed: number) => void;
};

const POLL_MS = 500;
const why = (e: unknown) => (e instanceof ApiFailure ? e.body.detail : (e as Error).message);

export function CompressDialog({ scanIds, bases, onClose, onDone }: Props) {
  const [plans, setPlans] = useState<CompressPlan[] | null>(null);
  const [run, setRun] = useState<CompressRun | null>(null);
  const [failed, setFailed] = useState<string | null>(null);

  useEffect(() => {
    let current = true;
    previewCompress(scanIds).then((p) => current && setPlans(p), (e) => current && setFailed(why(e)));
    return () => {
      current = false;
    };
  }, [scanIds.join(",")]);   // eslint-disable-line react-hooks/exhaustive-deps -- a new array each render, the same scans

  async function go() {
    setFailed(null);
    try {
      let status = await startCompress({ scan_ids: scanIds, bases: bases ?? {} });
      setRun(status);
      while (status.state === "working") {
        await new Promise((r) => setTimeout(r, POLL_MS));
        status = await fetchCompress(status.job_id);
        setRun(status);
      }
      onDone(status.done);
    } catch (e) {
      setFailed(why(e));
    }
  }

  const ready = plans ? groups(plans) : [];
  const taking = ready.reduce((n, g) => n + g.scans.length, 0);
  const refused = plans ? refusals(plans) : [];
  const noted = (plans ?? []).filter((p) => p.compression && p.notes.length);
  const working = run?.state === "working";
  const finished = run?.state === "finished";

  return (
    <Dialog
      title={scanIds.length === 1 ? "Compress the readings" : `Compress ${scans(scanIds.length)}`}
      onClose={onClose}
      closable={!working}
      className="w-[34rem]"
      footer={
        finished ? (
          <Button onClick={onClose}>Close</Button>
        ) : (
          <>
            <Button variant="ghost" onClick={onClose} disabled={working}>
              Cancel
            </Button>
            <Button onClick={() => void go()} disabled={!taking || working || !!run}>
              {working && <Loader2 className="animate-spin" />}
              {taking && scanIds.length > 1 ? `Compress ${scans(taking)}` : "Compress"}
            </Button>
          </>
        )
      }
    >
      <div className="flex flex-col gap-3 text-sm">
        <p className="text-muted-foreground">
          Takes the readings round the pipe down to the pipe type's standard count, as v1 did: each new reading is the
          thinnest of its group.{" "}
          {scanIds.length === 1
            ? "The compressed readings are a new version; the earlier one and the assessments made from it are kept, and its answer becomes stale."
            : "Each scan gets a new readings version; earlier versions and the assessments made from them are kept, and their answers become stale."}
        </p>
        {!plans && !failed && (
          <p className="flex items-center gap-2 text-muted-foreground">
            <Loader2 className="size-4 animate-spin" />
            Looking at the scans…
          </p>
        )}
        {ready.length > 0 && (
          <ul className="flex flex-col gap-1">
            {ready.map((g) => (
              <li key={g.key} className="flex items-baseline justify-between gap-3 rounded-md bg-muted px-2 py-1">
                <span>{g.title}</span>
                <span className="shrink-0 tabular-nums text-muted-foreground">{scans(g.scans.length)}</span>
              </li>
            ))}
          </ul>
        )}
        {noted.length > 0 && (
          <details className="rounded-md border px-2 py-1">
            <summary className="cursor-pointer">Worth knowing about {scans(noted.length)}</summary>
            <ul className="mt-1 flex max-h-40 flex-col gap-1 overflow-auto text-muted-foreground">
              {noted.map((p) => (
                <li key={p.scan_id}>
                  <span className="text-foreground">{p.name}</span>: {p.notes.join("; ")}
                </li>
              ))}
            </ul>
          </details>
        )}
        {refused.length > 0 && (
          <div className="rounded-md border border-dashed px-2 py-1">
            <p className="font-medium">{taking ? "Left as they are" : scanIds.length === 1 ? "It can't be compressed" : "None of these can be compressed"}</p>
            <ul className="mt-1 flex max-h-40 flex-col gap-1 overflow-auto text-muted-foreground">
              {refused.map((r) => (
                <li key={r.why}>
                  <span className="text-foreground">{r.names.length > 3 ? scans(r.names.length) : r.names.join(", ")}</span>: {r.why}
                </li>
              ))}
            </ul>
          </div>
        )}
        {run && (
          <p role="status" className="flex items-center gap-2 font-medium">
            {working && <Loader2 className="size-4 animate-spin" />}
            {runText(run)}
          </p>
        )}
        {run && run.failures.length > 0 && (
          <ul className="flex max-h-40 flex-col gap-1 overflow-auto text-destructive">
            {run.failures.map((f) => (
              <li key={f.scan_id}>
                {f.name}: {f.error}
              </li>
            ))}
          </ul>
        )}
        {failed && (
          <p role="alert" className="flex items-start gap-2 text-destructive">
            <AlertTriangle className="mt-0.5 size-4 shrink-0" />
            {failed}
          </p>
        )}
      </div>
    </Dialog>
  );
}
