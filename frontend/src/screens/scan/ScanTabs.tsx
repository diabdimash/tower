// A scan's two pages, Assessment and Readings, as tabs under its header (M9 slices 4 and 5); the
// 3D view is planned as a third.
import { cn } from "@/lib/utils";

export function ScanTabs({ current, version, onAssessment, onReadings }: { current: "assessment" | "readings"; version: number | null; onAssessment: () => void; onReadings: () => void }) {
  const tab = (name: "assessment" | "readings", label: string, go: () => void) =>
    current === name ? (
      <span aria-current="page" className="-mb-px border-b-2 border-foreground pb-2 font-medium">
        {label}
      </span>
    ) : (
      <button type="button" className="-mb-px border-b-2 border-transparent pb-2 font-medium text-muted-foreground hover:text-foreground" onClick={go}>
        {label}
      </button>
    );
  return (
    <nav aria-label="Scan" className={cn("flex h-10 shrink-0 items-end gap-5 border-b bg-surface px-4 text-[13px]")}>
      {tab("assessment", "Assessment", onAssessment)}
      {tab("readings", "Readings", onReadings)}
      {version !== null && <span className="pb-2 text-xs text-muted-foreground">readings v{version}</span>}
      <span className="pb-2 text-muted-foreground opacity-60" title="Planned">
        3D view <span className="text-xs">planned</span>
      </span>
    </nav>
  );
}
