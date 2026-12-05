// A scan's three pages as tabs under its header: Assessment, Readings (M9 slices 4 and 5) and the
// 3D view of its wall.
import { cn } from "@/lib/utils";

type Tab = "assessment" | "readings" | "3d";

export function ScanTabs(props: { current: Tab; version: number | null; onAssessment: () => void; onReadings: () => void; on3d: () => void }) {
  const { current, version, onAssessment, onReadings, on3d } = props;
  const tab = (name: Tab, label: string, go: () => void) =>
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
      {tab("3d", "3D view", on3d)}
      {version !== null && <span className="pb-2 text-xs text-muted-foreground">readings v{version}</span>}
    </nav>
  );
}
