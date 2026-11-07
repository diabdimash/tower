// Every scan in this data folder. A first, read-only version: opening a scan
// and importing files come in M4 slices 4 and 5.
import { RefreshCw, ScanLine } from "lucide-react";

import { api, data, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";
import { useApi } from "@/lib/use-api";

const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: "medium" });
const countFormat = new Intl.NumberFormat();

export function ScanList() {
  const scans = useApi(() => data(api.GET("/api/scans")));

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-4 px-6 py-5">
      <header className="flex items-center gap-3">
        <h1 className="text-base font-semibold tracking-tight">Scans</h1>
        {scans.state === "ready" && (
          <span className="text-muted-foreground">{countFormat.format(scans.value.length)}</span>
        )}
        <Button variant="ghost" size="icon" className="ml-auto" title="Reload" onClick={scans.reload}>
          <RefreshCw />
        </Button>
      </header>

      {scans.state === "loading" && <p className="text-muted-foreground">Loading…</p>}
      {scans.state === "failed" && (
        <p className="text-destructive">Couldn't load the scans: {scans.error.message}</p>
      )}
      {scans.state === "ready" && (scans.value.length === 0 ? <Empty /> : <Table scans={scans.value} />)}
    </div>
  );
}

function Table({ scans }: { scans: Scan[] }) {
  return (
    <div className="overflow-hidden rounded-lg border bg-surface">
      <table className="w-full table-fixed">
        <colgroup>
          <col />
          <col className="w-28" />
          <col className="w-28" />
          <col className="w-32" />
        </colgroup>
        <thead className="text-left text-xs text-muted-foreground">
          <tr className="border-b">
            <th className="px-3 py-2 font-medium">Name</th>
            <th className="px-3 py-2 text-right font-medium">Readings</th>
            <th className="px-3 py-2 text-right font-medium">Size</th>
            <th className="px-3 py-2 text-right font-medium">Added</th>
          </tr>
        </thead>
        <tbody>
          {scans.map((scan) => (
            <tr key={scan.id} className="border-b last:border-0 hover:bg-muted/60">
              <td className="truncate px-3 py-1.5" title={scan.name}>
                {scan.name}
              </td>
              <td className="px-3 py-1.5 text-right tabular-nums">{countFormat.format(scan.n_rows * scan.n_cols)}</td>
              <td className="px-3 py-1.5 text-right text-muted-foreground tabular-nums">
                {scan.n_rows} × {scan.n_cols}
              </td>
              <td className="px-3 py-1.5 text-right text-muted-foreground">
                {dateFormat.format(new Date(scan.created_at))}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Empty() {
  return (
    <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed py-16 text-center">
      <ScanLine className="size-6 text-muted-foreground" />
      <p className="font-medium">No scans yet</p>
      <p className="max-w-sm text-muted-foreground">Importing measurement files and v1 data arrives in the next slices.</p>
    </div>
  );
}
