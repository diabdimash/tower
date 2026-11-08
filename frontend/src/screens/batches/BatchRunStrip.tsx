// Under the batch's header: its run, while it waits or goes (with progress
// and Cancel), and once it has stopped (how it went), until dismissed.
import { CircleAlert, CircleCheck, Loader2, Square, X } from "lucide-react";

import type { BatchRun } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { runFraction, runText } from "./batchRun";

type Props = { run: BatchRun; batchName: string; onCancel: () => void; onDismiss: () => void };

export function BatchRunStrip({ run, batchName, onCancel, onDismiss }: Props) {
  const { text, detail } = runText(run, batchName);
  const going = run.state === "queued" || run.state === "running";
  const bad = run.state === "interrupted" || (run.state === "done" && run.failed > 0);
  const Icon = going ? Loader2 : bad ? CircleAlert : run.state === "done" ? CircleCheck : CircleAlert;
  return (
    <div role="status" className={cn("relative shrink-0 border-b px-3 py-2", going ? "bg-accent text-accent-foreground" : bad ? "bg-warning text-warning-foreground" : "bg-surface")}>
      <div className="flex items-center gap-2">
        <Icon className={cn("size-4 shrink-0", going && "animate-spin")} />
        <span className="shrink-0 font-medium whitespace-nowrap tabular-nums">{text}</span>
        {detail && <span className="min-w-0 flex-1 truncate text-xs opacity-80" title={detail}>{detail}</span>}
        {!detail && <span className="flex-1" />}
        {going ? (
          <Button variant="outline" size="sm" onClick={onCancel} disabled={run.stopping} title="Scans not started aren't; those running stop at their next window">
            <Square />
            {run.stopping ? "Stopping…" : "Cancel"}
          </Button>
        ) : (
          <Button variant="ghost" size="icon" className="size-7" title="Dismiss" onClick={onDismiss}>
            <X />
          </Button>
        )}
      </div>
      {run.state === "running" && (
        <div className="absolute inset-x-0 bottom-0 h-0.5 bg-primary/15" aria-hidden>
          <div className="h-full bg-primary transition-[width] duration-700" style={{ width: `${runFraction(run) * 100}%` }} />
        </div>
      )}
    </div>
  );
}
