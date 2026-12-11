// The batch screen's header: its name and count, Assess, Add scans, the exports, the More menu, and
// the summary whose counts filter the table.
import { Loader2, MoreHorizontal, Pencil, Play, Share2, Trash2, Upload } from "lucide-react";
import { useState } from "react";

import type { BatchOverview } from "@/api/client";
import { Crumbs } from "@/components/Crumbs";
import { MenuItem } from "@/components/MenuItem";
import { PinButton } from "@/components/RowButtons";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { plural } from "@/lib/format";

import { BatchExport } from "./BatchExport";
import { planText } from "./batchRun";
import { BatchSummary } from "./BatchSummary";
import type { Open } from "./BatchScreenDialogs";
import type { TableState } from "./tableState";

export function BatchHeader(props: {
  overview: BatchOverview | null;
  saving: boolean;
  going: boolean;            // a run of this batch is going
  importing: boolean;
  table: TableState;
  onTable: (next: TableState) => void;
  onOpen: (open: Open) => void;
  onAddScans: () => void;
  onSortByName: () => void;
  onOpenScan: (scanId: string) => void;
  go: (to: string) => void;
}) {
  const { overview, saving, going, table, onOpen } = props;
  const [menu, setMenu] = useState(false);
  const batch = overview?.batch;
  const rows = overview?.rows ?? [];
  return (
    <header className="z-20 shrink-0 border-b bg-surface">
      <div className="flex h-14 items-center gap-2 px-5 pt-2 text-[15px]">
        <Crumbs trail={[["Batches", "/batches"]]} current={batch?.name ?? "Opening…"} title={batch?.description ?? batch?.name} go={props.go} />
        {batch && (
          <>
            <Button variant="ghost" size="icon" className="size-7" title="Rename" onClick={() => onOpen({ kind: "rename" })}>
              <Pencil className="size-3.5" />
            </Button>
            <PinButton kind="batches" id={batch.id} name={batch.name} className="size-7" />
            <span className="min-w-0 truncate text-[13px] text-muted-foreground tabular-nums" title={batch.description ?? undefined}>
              {plural(rows.length, "scan")}
              {batch.description ? ` · ${batch.description}` : ""}
            </span>
          </>
        )}
        {saving && <Loader2 className="size-4 animate-spin text-muted-foreground" aria-label="Saving" />}
        <div className="ml-auto flex items-center gap-1">
          {overview && (
            <Button
              onClick={() => onOpen({ kind: "assess" })}
              disabled={going || overview.summary.needs_assessing === 0}
              title={going ? "A run of this batch is going" : planText(overview.summary).title}
            >
              {going ? <Loader2 className="animate-spin" /> : <Play />}
              {going ? "Assessing…" : overview.summary.needs_assessing ? `Assess ${overview.summary.needs_assessing}` : "Assess"}
            </Button>
          )}
          <Button variant="outline" onClick={props.onAddScans} disabled={!overview || props.importing}>
            <Upload />
            Add scans
          </Button>
          {batch && <BatchExport batch={batch} disabled={!overview || rows.length === 0} />}
          <Button variant="outline" disabled={!batch || !overview || rows.length === 0} title="Export the batch as a .corr package, to import on another machine" onClick={() => onOpen({ kind: "share" })}>
            <Share2 />
            Export…
          </Button>
          <Popover open={menu} onOpenChange={setMenu}>
            <PopoverTrigger asChild>
              <Button variant="ghost" size="icon" title="More" disabled={!overview}>
                <MoreHorizontal />
              </Button>
            </PopoverTrigger>
            <PopoverContent align="end" className="w-64 p-1">
              <MenuItem
                onClick={() => {
                  setMenu(false);
                  props.onSortByName();
                }}
                disabled={rows.length < 2}
              >
                Sort the batch by name
              </MenuItem>
              <MenuItem
                danger
                onClick={() => {
                  setMenu(false);
                  onOpen({ kind: "delete" });
                }}
              >
                <Trash2 />
                Delete the batch…
              </MenuItem>
            </PopoverContent>
          </Popover>
        </div>
      </div>
      {overview && rows.length > 0 && (
        <div className="px-5 pt-3 pb-4">
          <BatchSummary
            summary={overview.summary}
            limits={overview.limits}
            show={table.show}
            onShow={(show) => props.onTable({ ...table, show })}
            onOpenLowest={() => overview.summary.lowest && props.onOpenScan(overview.summary.lowest.scan_id)}
          />
        </div>
      )}
    </header>
  );
}
