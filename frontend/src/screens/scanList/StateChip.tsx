// A scan's state on the lists, as a chip.
import type { Schemas } from "@/api/client";
import { cn } from "@/lib/utils";

type Row = Schemas["BatchRow"];

export const STATE: Record<Row["state"], [string, string]> = {
  up_to_date: ["Up to date", "bg-ok-soft text-ok"],
  stale: ["Stale", "bg-warning text-warning-foreground"],
  older_engine: ["Older engine", "bg-warning text-warning-foreground"],
  failed: ["Failed", "bg-rl-red-soft text-rl-red"],
  not_assessed: ["Not assessed", "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]"],
  no_inputs: ["No inputs", "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]"],
};

export function StateChip({ state }: { state: Row["state"] }) {
  const [text, style] = STATE[state];
  return <span className={cn("inline-flex h-5 items-center rounded-[2px] px-1.5 text-xs whitespace-nowrap", style)}>{text}</span>;
}
