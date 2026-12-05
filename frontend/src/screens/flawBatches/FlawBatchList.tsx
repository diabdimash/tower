// Every flaw batch in this data folder, newest first, and making a new one.
// A row opens the flaw batch.
import { FileSpreadsheet, Plus, RefreshCw, Waypoints } from "lucide-react";
import { useState } from "react";
import { useLocation } from "wouter";

import { fetchFlawBatches } from "@/api/client";
import { Crumbs } from "@/components/Crumbs";
import { Button } from "@/components/ui/button";
import { useApi } from "@/lib/use-api";

import { FlawBatchForm } from "./FlawBatchDialogs";
import { OpenPackage } from "../flaws/FlawList";
import { ImportJointList } from "./ImportJointList";

const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: "medium" });
const countFormat = new Intl.NumberFormat();

export function FlawBatchList() {
  const batches = useApi(fetchFlawBatches);
  const [, navigate] = useLocation();
  const [making, setMaking] = useState(false);
  const [importing, setImporting] = useState(false);
  const all = batches.state === "ready" ? [...batches.value].sort((a, b) => b.created_at.localeCompare(a.created_at)) : [];

  return (
    <div className="flex min-h-full flex-col gap-4 pb-6 [&>*:not(header)]:mx-4">
      <header className="sticky top-0 z-20 flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
        <Crumbs trail={[["Flaws", "/flaws"]]} current="All flaw batches" go={navigate} />
        {batches.state === "ready" && <span className="text-muted-foreground tabular-nums">{countFormat.format(all.length)}</span>}
        <div className="ml-auto flex items-center gap-1">
          <Button variant="ghost" size="icon" title="Reload" onClick={batches.reload}>
            <RefreshCw />
          </Button>
          <OpenPackage />
          <Button variant="outline" onClick={() => setImporting(true)} title="Make a flaw batch from a joint list in the MATLAB layout">
            <FileSpreadsheet />
            Import joint list…
          </Button>
          <Button onClick={() => setMaking(true)}>
            <Plus />
            New flaw batch
          </Button>
        </div>
      </header>

      {batches.state === "loading" && <p className="text-muted-foreground">Loading…</p>}
      {batches.state === "failed" && <p className="text-destructive">Couldn't load the flaw batches: {batches.error.message}</p>}
      {batches.state === "ready" &&
        (all.length === 0 ? (
          <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed py-16 text-center">
            <Waypoints className="size-6 text-muted-foreground" />
            <p className="font-medium">No flaw batches yet</p>
            <p className="max-w-sm text-muted-foreground">
              A flaw batch is a set of flaws assessed together. Import a joint list as one, or make one and add flaws to it from the flaw list.
            </p>
            <Button variant="outline" className="mt-2" onClick={() => setMaking(true)}>
              <Plus />
              New flaw batch
            </Button>
          </div>
        ) : (
          <div className="overflow-hidden rounded-lg border bg-surface">
            <table className="w-full table-fixed">
              <colgroup>
                <col />
                <col className="w-28" />
                <col className="w-32" />
              </colgroup>
              <thead className="text-left text-xs text-muted-foreground">
                <tr className="border-b">
                  <th className="px-3 py-2 font-medium">Name</th>
                  <th className="px-3 py-2 text-right font-medium">Flaws</th>
                  <th className="px-3 py-2 text-right font-medium">Made</th>
                </tr>
              </thead>
              <tbody>
                {all.map((b) => (
                  <tr key={b.id} className="cursor-pointer border-b last:border-0 hover:bg-muted/60" onClick={() => navigate(`/flaw-batches/${b.id}`)}>
                    <td className="px-3 py-1.5">
                      <a
                        href={`/flaw-batches/${b.id}`}
                        onClick={(e) => e.preventDefault()}
                        className="block truncate focus-visible:outline-2 focus-visible:outline-ring"
                        title={b.description ? `${b.name}: ${b.description}` : b.name}
                      >
                        {b.name}
                      </a>
                      {b.description && <span className="block truncate text-xs text-muted-foreground">{b.description}</span>}
                    </td>
                    <td className="px-3 py-1.5 text-right tabular-nums">{countFormat.format(b.n_flaws)}</td>
                    <td className="px-3 py-1.5 text-right text-muted-foreground">{dateFormat.format(new Date(b.created_at))}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ))}

      {making && <FlawBatchForm onClose={() => setMaking(false)} onSaved={(b) => navigate(`/flaw-batches/${b.id}`)} />}
      {importing && <ImportJointList onClose={() => setImporting(false)} onImported={(b) => navigate(`/flaw-batches/${b.id}`)} />}
    </div>
  );
}
