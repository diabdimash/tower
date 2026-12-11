// A pipe type as a small coloured chip, recognisable at a glance down a table (as v1's configuration
// badges): Main Tube blue, Choke/Kill amber, Booster green, anything else grey. Short, it says its
// code (MT, CK, BL) with the full name on hover; long, its name.
import { cn } from "@/lib/utils";

const KNOWN: Record<string, { code: string; colour: string }> = {
  "Main Tube": { code: "MT", colour: "var(--series-1)" },
  "Choke/Kill Line": { code: "CK", colour: "#c27a00" },
  "Booster Line": { code: "BL", colour: "var(--series-3)" },
};

export function pipeCode(pipeType: string): string {
  return KNOWN[pipeType]?.code ?? pipeType.split(/[\s/]+/).map((w) => w[0] ?? "").join("").slice(0, 3).toUpperCase();
}

export function PipeChip({ pipeType, long = false, className }: { pipeType: string | null | undefined; long?: boolean; className?: string }) {
  if (!pipeType) return null;
  const colour = KNOWN[pipeType]?.colour ?? "var(--muted-foreground)";
  return (
    <span
      className={cn("inline-flex h-5 shrink-0 items-center rounded-[3px] px-1.5 text-[11px] leading-none font-semibold whitespace-nowrap", !long && "font-mono", className)}
      style={{ color: colour, background: `color-mix(in srgb, ${colour} 13%, transparent)`, boxShadow: `inset 0 0 0 1px color-mix(in srgb, ${colour} 30%, transparent)` }}
      title={long ? undefined : pipeType}
    >
      {long ? pipeType : pipeCode(pipeType)}
    </span>
  );
}
