// Moving scans into a batch, an existing one or one made here. A scan is in
// at most one batch, so those in another leave it; nothing is copied.
import { Loader2 } from "lucide-react";
import { useState } from "react";

import { ApiFailure, createBatch, fetchBatches, moveScans, type Batch, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

import { defaultBatchName } from "./batchNames";

type Props = {
  scans: Scan[];                 // in the order they go in
  fromBatchId?: string;          // the batch they are being moved out of, not offered
  onClose: () => void;
  onMoved: (batch: Batch) => void;
};

const NEW = "new";

export function MoveToBatch({ scans, fromBatchId, onClose, onMoved }: Props) {
  const batches = useApi(fetchBatches);
  const [target, setTarget] = useState<string>("");
  const [name, setName] = useState(defaultBatchName(new Date()));
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  const [find, setFind] = useState("");

  const others = batches.state === "ready" ? batches.value.filter((b) => b.id !== fromBatchId) : [];
  const words = find.toLowerCase().split(/\s+/).filter(Boolean);
  const offered = others   // newest first, narrowed by what is typed
    .filter((b) => words.every((w) => b.name.toLowerCase().includes(w)))
    .sort((a, b) => b.created_at.localeCompare(a.created_at));
  const names = new Map(batches.state === "ready" ? batches.value.map((b) => [b.id, b.name] as const) : []);
  const leaving = scans.filter((s) => s.batch_id && s.batch_id !== target);
  const chosen = target === NEW ? name.trim() !== "" : target !== "";

  async function move() {
    setBusy(true);
    setFailed(null);
    try {
      const batch = target === NEW ? await createBatch({ name }) : others.find((b) => b.id === target)!;
      await moveScans(batch.id, scans.map((s) => s.id));
      onMoved(batch);
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
      setBusy(false);
    }
  }

  const count = `${scans.length} scan${scans.length === 1 ? "" : "s"}`;
  return (
    <Dialog
      title={`Move ${count} to a batch`}
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button onClick={() => void move()} disabled={!chosen || busy}>
            {busy && <Loader2 className="animate-spin" />}
            Move {count}
          </Button>
        </>
      }
    >
      <fieldset className="flex flex-col gap-1" disabled={busy}>
        <legend className="mb-1 text-xs text-muted-foreground">Into</legend>
        {batches.state === "loading" && <p className="text-muted-foreground">Listing the batches…</p>}
        {batches.state === "failed" && <p className="text-destructive">Couldn't list the batches: {batches.error.message}</p>}
        {others.length > 8 && (
          <Input placeholder="Find a batch…" aria-label="Find a batch" value={find} onChange={(e) => setFind(e.target.value)} className="mb-1" />
        )}
        <ul className="max-h-60 overflow-y-auto overflow-x-hidden rounded-md border">
          {offered.map((b) => (
            <li key={b.id}>
              <label className={cn("flex cursor-pointer items-center gap-2 px-2.5 py-1.5 hover:bg-muted", target === b.id && "bg-accent")}>
                <input type="radio" name="batch" checked={target === b.id} onChange={() => setTarget(b.id)} />
                <span className="min-w-0 truncate" title={b.name}>
                  {b.name}
                </span>
                <span className="ml-auto shrink-0 text-xs text-muted-foreground tabular-nums">
                  {b.n_scans} scan{b.n_scans === 1 ? "" : "s"}
                </span>
              </label>
            </li>
          ))}
          <li>
            <label className={cn("flex cursor-pointer items-center gap-2 px-2.5 py-1.5 hover:bg-muted", target === NEW && "bg-accent")}>
              <input type="radio" name="batch" checked={target === NEW} onChange={() => setTarget(NEW)} />
              <span>A new batch</span>
            </label>
            {target === NEW && (
              <div className="px-2.5 pb-2">
                <Input autoFocus aria-label="New batch name" value={name} onChange={(e) => setName(e.target.value)} maxLength={200} />
              </div>
            )}
          </li>
        </ul>
      </fieldset>
      {leaving.length > 0 && target !== "" && (
        <p className="mt-3 text-xs text-muted-foreground">
          {leavingText(leaving, scans.length, names)}: a scan is in one batch at most. Readings, inputs and assessments go
          with them.
        </p>
      )}
      {failed && <p className="mt-3 text-destructive">Couldn't move them: {failed}</p>}
    </Dialog>
  );
}

/** Which batch the moved scans leave: "JOINT-7 leaves Brava", "They leave Brava", "3 of them leave other batches". */
function leavingText(leaving: Scan[], moving: number, names: Map<string, string>): string {
  const from = [...new Set(leaving.map((s) => s.batch_id!))];
  const where = from.length === 1 ? (names.get(from[0]!) ?? "their batch") : `${from.length} batches`;
  if (leaving.length === 1) return `${leaving[0]!.name} leaves ${where}`;
  return `${leaving.length === moving ? "They" : `${leaving.length} of them`} leave ${where}`;
}
