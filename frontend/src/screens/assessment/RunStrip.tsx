// The scan's single run under the screen's header: how far it has got,
// with cancel; then how it ended, with what can be done about it.
import { CircleAlert, CircleCheck, CircleSlash, Loader2, X } from "lucide-react";

import type { SingleRun } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import type { RunView } from "./singleRun";

type Props = {
  view: RunView;
  run: SingleRun | null;   // null for a refusal before any run
  onCancel: () => void;
  onAgain: () => void;
  onDismiss: () => void;
  action?: { label: string; onClick: () => void };
};

export function RunStrip({ view, run, onCancel, onAgain, onDismiss, action }: Props) {
  const working = view.tone === "working";
  const Icon = { working: Loader2, done: CircleCheck, problem: CircleAlert, quiet: CircleSlash }[view.tone];
  return (
    <div
      role="status"
      aria-live="polite"
      className={cn(
        "relative flex min-h-11 shrink-0 items-center gap-3 border-b px-3 py-1.5 text-sm",
        view.tone === "problem" ? "bg-destructive/5" : "bg-surface",
      )}
    >
      <Icon
        className={cn(
          "size-4 shrink-0",
          working && "animate-spin text-primary",
          view.tone === "done" && "text-emerald-600",
          view.tone === "problem" && "text-destructive",
          view.tone === "quiet" && "text-muted-foreground",
        )}
      />
      <div className="min-w-0 flex-1">
        <p className={cn("truncate font-medium tabular-nums", view.tone === "problem" && "text-destructive")}>{view.title}</p>
        {view.detail && (
          <p className="truncate text-xs text-muted-foreground" title={view.detail}>
            {view.detail}
          </p>
        )}
      </div>
      {working && (
        <Button variant="outline" size="sm" disabled={run?.stopping} onClick={onCancel}>
          Cancel
        </Button>
      )}
      {action && (
        <Button variant="outline" size="sm" onClick={action.onClick}>
          {action.label}
        </Button>
      )}
      {view.again && (
        <Button variant="outline" size="sm" onClick={onAgain}>
          {view.again}
        </Button>
      )}
      {!working && (
        <Button variant="ghost" size="icon" title="Dismiss" onClick={onDismiss}>
          <X />
        </Button>
      )}
      {working && (
        <div className="absolute inset-x-0 bottom-0 h-0.5 overflow-hidden bg-primary/15">
          {run?.state === "running" ? (
            <div className="h-full bg-primary transition-[width] duration-300" style={{ width: `${(run.fraction ?? 0) * 100}%` }} />
          ) : (
            <div className="h-full w-full animate-pulse bg-primary/50" />
          )}
        </div>
      )}
    </div>
  );
}
