// A flaw's state on the lists and screens, as a chip.
import type { FlawRow } from "@/api/client";
import { cn } from "@/lib/utils";

import { STATE_LABEL } from "./flawText";

const CHIP: Record<FlawRow["state"], string> = {
  up_to_date: "bg-ok-soft text-ok",
  stale: "bg-warning text-warning-foreground",
  older_engine: "bg-warning text-warning-foreground",
  never: "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]",
  not_ready: "text-muted-foreground shadow-[inset_0_0_0_1px_var(--border)] border-dashed",
};

export function FlawStateChip({ state }: { state: FlawRow["state"] }) {
  return <span className={cn("inline-flex h-5 items-center rounded-[2px] px-1.5 text-xs whitespace-nowrap", CHIP[state])}>{STATE_LABEL[state]}</span>;
}
