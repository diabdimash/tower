// Every batch in this data folder, newest first, and making a new one. A row
// opens the batch.
import { Layers, Loader2, Plus, RefreshCw } from "lucide-react";
import { useState } from "react";
import { useLocation } from "wouter";

import { ApiFailure, createBatch, fetchBatches, type Batch } from "@/api/client";
import { Crumbs } from "@/components/Crumbs";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { useApi } from "@/lib/use-api";

import { defaultBatchName } from "./batchNames";

const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: "medium" });
const countFormat = new Intl.NumberFormat();

export function BatchList() {
  const batches = useApi(fetchBatches);
  const [, navigate] = useLocation();
  const [making, setMaking] = useState(false);

  return (
    <div className="flex min-h-full flex-col gap-4 pb-6 [&>*:not(header)]:mx-4">
      <header className="sticky top-0 z-20 flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
        <Crumbs trail={[["Scans", "/scans"]]} current="All batches" go={navigate} />
        {batches.state === "ready" && <span className="text-muted-foreground tabular-nums">{countFormat.format(batches.value.length)}</span>}
        <div className="ml-auto flex items-center gap-1">
          <Button variant="ghost" size="icon" title="Reload" onClick={batches.reload}>
            <RefreshCw />
          </Button>
          <Button onClick={() => setMaking(true)}>
            <Plus />
            New batch
          </Button>
        </div>
      </header>

      {batches.state === "loading" && <p className="text-muted-foreground">Loading…</p>}
      {batches.state === "failed" && <p className="text-destructive">Couldn't load the batches: {batches.error.message}</p>}
      {batches.state === "ready" &&
        (batches.value.length === 0 ? (
          <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed py-16 text-center">
            <Layers className="size-6 text-muted-foreground" />
            <p className="font-medium">No batches yet</p>
            <p className="max-w-sm text-muted-foreground">
              A batch is a set of scans assessed together. Make one, then drop measurement files on it or move scans into it from
              the scan list.
            </p>
            <Button variant="outline" className="mt-2" onClick={() => setMaking(true)}>
              <Plus />
              New batch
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
                  <th className="px-3 py-2 text-right font-medium">Scans</th>
                  <th className="px-3 py-2 text-right font-medium">Made</th>
                </tr>
              </thead>
              <tbody>
                {newestFirst(batches.value).map((b) => (
                  <tr key={b.id} className="cursor-pointer border-b last:border-0 hover:bg-muted/60" onClick={() => navigate(`/batches/${b.id}`)}>
                    <td className="px-3 py-1.5">
                      <a
                        href={`/batches/${b.id}`}
                        onClick={(e) => e.preventDefault()}
                        className="block truncate focus-visible:outline-2 focus-visible:outline-ring"
                        title={b.description ? `${b.name}: ${b.description}` : b.name}
                      >
                        {b.name}
                      </a>
                      {b.description && <span className="block truncate text-xs text-muted-foreground">{b.description}</span>}
                    </td>
                    <td className="px-3 py-1.5 text-right tabular-nums">{countFormat.format(b.n_scans)}</td>
                    <td className="px-3 py-1.5 text-right text-muted-foreground">{dateFormat.format(new Date(b.created_at))}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ))}

      {making && <NewBatch onClose={() => setMaking(false)} onMade={(b) => navigate(`/batches/${b.id}`)} />}
    </div>
  );
}

function newestFirst(batches: Batch[]): Batch[] {
  return [...batches].sort((a, b) => b.created_at.localeCompare(a.created_at));
}

export function NewBatch({ onClose, onMade }: { onClose: () => void; onMade: (batch: Batch) => void }) {
  const [name, setName] = useState(defaultBatchName(new Date()));
  const [description, setDescription] = useState("");
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);

  async function make() {
    setBusy(true);
    setFailed(null);
    try {
      onMade(await createBatch({ name, description: description.trim() || null }));
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
      setBusy(false);
    }
  }

  return (
    <Dialog
      title="New batch"
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button form="new-batch" type="submit" disabled={busy || !name.trim()}>
            {busy && <Loader2 className="animate-spin" />}
            Make the batch
          </Button>
        </>
      }
    >
      <form
        id="new-batch"
        className="flex flex-col gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          void make();
        }}
      >
        <label className="flex flex-col gap-1">
          <span className="text-xs text-muted-foreground">Name</span>
          <Input autoFocus value={name} maxLength={200} onChange={(e) => setName(e.target.value)} />
        </label>
        <label className="flex flex-col gap-1">
          <span className="text-xs text-muted-foreground">Description (optional)</span>
          <Input value={description} maxLength={2000} onChange={(e) => setDescription(e.target.value)} />
        </label>
        {failed && <p className="text-destructive">Couldn't make it: {failed}</p>}
      </form>
    </Dialog>
  );
}
