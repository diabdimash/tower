// A remaining life's level (decided by the backend), as a tag with an icon,
// so it never rests on colour alone.
import { CircleAlert, CircleCheck, TriangleAlert } from "lucide-react";

import type { CheckAnswer, RemainingLifeLimits } from "@/api/client";
import { cn } from "@/lib/utils";

import { levelText } from "./results";

export const LEVEL_STYLE = {
  red: { ink: "text-rl-red", chip: "bg-rl-red-soft text-rl-red", Icon: CircleAlert },
  amber: { ink: "text-rl-amber", chip: "bg-rl-amber-soft text-rl-amber", Icon: TriangleAlert },
  ok: { ink: "text-rl-ok", chip: "bg-muted text-rl-ok", Icon: CircleCheck },
} as const;

export function Level({ level, limits, small }: { level: CheckAnswer["level"]; limits: RemainingLifeLimits; small?: boolean }) {
  if (!level) return null;
  const { chip, Icon } = LEVEL_STYLE[level];
  return (
    <span className={cn("inline-flex shrink-0 items-center gap-1 rounded-md px-1.5 py-0.5 whitespace-nowrap", small ? "text-[11px]" : "text-xs", chip)}>
      <Icon className="size-3.5" />
      {levelText(level, limits)}
    </span>
  );
}
