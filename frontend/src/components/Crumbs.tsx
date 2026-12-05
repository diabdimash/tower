// Where a page sits, at the left of its header (M9): the places above it, each a link, then the page
// itself. "Scans / Real joints", "Flaws / All flaw batches".
import type { ReactNode } from "react";

export function Crumbs({ trail, current, title, go }: { trail: [label: string, to: string][]; current: ReactNode; title?: string; go: (to: string) => void }) {
  return (
    <div className="flex min-w-0 items-center gap-1.5 text-muted-foreground">
      {trail.map(([label, to]) => (
        <span key={to} className="flex shrink-0 items-center gap-1.5">
          <button type="button" className="hover:text-foreground" onClick={() => go(to)}>
            {label}
          </button>
          <span>/</span>
        </span>
      ))}
      <h1 className="truncate font-semibold text-foreground" title={title}>
        {current}
      </h1>
    </div>
  );
}
