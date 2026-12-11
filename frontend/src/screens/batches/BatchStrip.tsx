// On a scan's screens when it was opened from a batch: the batch, the scan's
// place in the table's order ("scan 12 of 37"), previous and next in that
// order, and back to the table as it was. Going anywhere asks the screen
// first (its leave check), as every way of leaving does.
import { ArrowLeft, ChevronLeft, ChevronRight, Layers } from "lucide-react";
import { useEffect, useState } from "react";

import { fetchBatchOverview, fetchBatchQuality, type BatchOverview } from "@/api/client";
import { Button } from "@/components/ui/button";
import { backToBatch, keepOrder, keptOrder, place, screenPath, withWalk, type ScanScreenKind, type Walk } from "@/lib/batchWalk";

import { columnsFor, parseTable, visibleRows, withValidSort, type Show } from "./tableState";

type Props = { scanId: string; walk: Walk; kind: ScanScreenKind; onGo: (path: string) => void };

/** How the strip says which scans the table was narrowed to. */
function shownText(show: Show, limits: BatchOverview["limits"]): string {
  const said: Record<Show, string> = {
    red: `those below ${limits.red_below} years`,
    amber: `those below ${limits.amber_below} years`,
    ok: `those at ${limits.amber_below} years or more`,
    up_to_date: "those up to date",
    stale: "the stale ones",
    older_engine: "those by an older engine",
    failed: "the failed ones",
    not_assessed: "those never assessed",
    no_inputs: "those without inputs",
  };
  return said[show];
}

export function BatchStrip({ scanId, walk, kind, onGo }: Props) {
  const [found, setFound] = useState<{ overview: BatchOverview; order: string[] } | "failed" | null>(null);

  useEffect(() => {
    let current = true;
    (async () => {
      const overview = await fetchBatchOverview(walk.batchId);
      const inBatch = new Set(overview.rows.map((r) => r.scan.id));
      let order = keptOrder(walk)?.filter((id) => inBatch.has(id)) ?? null;
      if (!order) {   // opened from a link: the table's order is calculated again, as the table does
        const asked = parseTable(walk.table);
        const columns = columnsFor(asked.view, overview, asked.cols);
        const table = withValidSort(asked, columns);
        const needsQuality = table.sort !== null && columns.some((c) => c.key === table.sort && (c.format === "pct" || c.format === "int"));
        const quality = needsQuality ? Object.fromEntries((await fetchBatchQuality(walk.batchId)).map((q) => [q.scan_id, q.summary])) : {};
        order = visibleRows(overview.rows, table, columns, quality).map((r) => r.scan.id);
        keepOrder(walk, order);
      }
      if (current) setFound({ overview, order });
    })().catch(() => current && setFound("failed"));
    return () => {
      current = false;
    };
  }, [walk.batchId, walk.table]);   // eslint-disable-line react-hooks/exhaustive-deps

  if (found === null || found === "failed") {
    return (
      <div className="flex h-9 shrink-0 items-center gap-2 border-b bg-surface px-3 text-sm text-muted-foreground">
        <Layers className="size-4" />
        {found === "failed" ? "Couldn't read the batch this scan was opened from" : "…"}
        <Button variant="ghost" size="sm" className="ml-auto" onClick={() => onGo(backToBatch(walk))}>
          <ArrowLeft />
          Back to the batch
        </Button>
      </div>
    );
  }

  const { overview, order } = found;
  const where = place(order, scanId);
  const assessed = (id: string) => overview.rows.find((r) => r.scan.id === id)?.assessment != null;
  const go = (id: string) => onGo(withWalk(screenPath(id, kind, assessed(id)), walk));
  const table = parseTable(walk.table);
  const narrowed = [table.show && shownText(table.show, overview.limits), table.q.trim() && `those matching "${table.q.trim()}"`].filter(Boolean).join(", ");
  return (
    <nav aria-label="This scan's batch" className="flex h-9 shrink-0 items-center gap-2 border-b bg-surface px-3 text-sm">
      <Button variant="ghost" size="sm" onClick={() => onGo(backToBatch(walk))} title="Back to the batch's table, as it was">
        <ArrowLeft />
        <Layers />
        <span className="max-w-64 truncate">{overview.batch.name}</span>
      </Button>
      {!where && <span className="text-muted-foreground">not among the scans the table showed now</span>}
      <div className="ml-auto flex items-center gap-1">
        <Button variant="outline" size="icon" className="size-8" aria-label="Previous scan" disabled={!where?.previous} onClick={() => where?.previous && go(where.previous)} title="The previous scan in the table">
          <ChevronLeft />
        </Button>
        {where && (
          <span
            className="min-w-20 px-1.5 text-center text-muted-foreground tabular-nums"
            title={[narrowed && `Only ${narrowed}`, table.sort && "In the table's order"].filter(Boolean).join("; ") || "In the table's order"}
          >
            scan {where.index + 1} of {where.total}
            {narrowed && "*"}
          </span>
        )}
        <Button variant="outline" size="icon" className="size-8" aria-label="Next scan" disabled={!where?.next} onClick={() => where?.next && go(where.next)} title="The next scan in the table">
          <ChevronRight />
        </Button>
      </div>
    </nav>
  );
}
