// Whether the scan's newest assessment still describes it: up to date, or
// stale because its readings or inputs changed since (all decided by
// the backend from fingerprints). Given onOpen, it opens the assessment.
import { CircleDashed, CircleCheck, CircleAlert } from "lucide-react";

import type { AssessmentState } from "@/api/client";
import { cn } from "@/lib/utils";

const when = new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" });

export function why(state: AssessmentState, version?: number): string {
  const reasons = [];
  if (state.readings_changed) {
    const from = state.readings_version ? `v${state.readings_version}` : "earlier readings";
    reasons.push(version ? `readings saved since (made from ${from}, now v${version})` : "readings saved since");
  }
  if (state.inputs_changed) reasons.push("inputs changed since");
  return reasons.join("; ");
}

type Props = { states: AssessmentState[] | null; version: number; onOpen?: () => void };

export function AssessmentBadge({ states, version, onOpen }: Props) {
  if (states === null) return null;
  const latest = states[0];
  const Tag = onOpen ? "button" : "span";
  const link = onOpen ? "cursor-pointer hover:underline focus-visible:outline-2 focus-visible:outline-ring" : "";
  if (!latest) {
    return (
      <Tag
        type={onOpen ? "button" : undefined}
        onClick={onOpen}
        className={cn("flex shrink-0 items-center gap-1 whitespace-nowrap text-xs text-muted-foreground", link)}
        title={onOpen ? "This scan has no assessment yet: open its inputs" : "This scan has no assessment yet"}
      >
        <CircleDashed className="size-3.5" />
        Not assessed
      </Tag>
    );
  }
  const made = `Assessed ${when.format(new Date(latest.created_at))}${latest.older_engine ? ` by engine ${latest.engine_version}` : ""}`;
  return (
    <Tag
      type={onOpen ? "button" : undefined}
      onClick={onOpen}
      className={cn(
        "flex shrink-0 items-center gap-1 whitespace-nowrap rounded-md px-1.5 py-0.5 text-xs",
        latest.stale ? "bg-warning text-warning-foreground" : "text-muted-foreground",
        link,
      )}
      title={`${latest.stale ? `${made}: ${why(latest, version)}` : made}${onOpen ? ". Open its results" : ""}`}
    >
      {latest.stale ? <CircleAlert className="size-3.5" /> : <CircleCheck className="size-3.5 text-emerald-600" />}
      {latest.stale ? "Assessment stale" : "Assessment up to date"}
    </Tag>
  );
}
