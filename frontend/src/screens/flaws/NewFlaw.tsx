// Making a flaw by hand: its name, and the flaw batch it goes last in, if any.
// It starts with no inputs or histogram; its screen sets them.
import { useState } from "react";

import { ApiFailure, createFlaw, type FlawBatch } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";

type Props = {
  batches: FlawBatch[];
  batchId: string | null;   // the list's flaw batch filter, chosen to start with
  count: number;
  onClose: () => void;
  onMade: (flawId: string) => void;
};

export function NewFlaw({ batches, batchId, count, onClose, onMade }: Props) {
  const [name, setName] = useState(`Flaw ${count + 1}`);
  const [batch, setBatch] = useState(batchId && batches.some((b) => b.id === batchId) ? batchId : "");
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);

  async function make() {
    setBusy(true);
    setFailed(null);
    try {
      const sheet = await createFlaw(name.trim(), batch || null);
      onMade(sheet.flaw.id);
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
      setBusy(false);
    }
  }

  return (
    <Dialog
      title="New flaw"
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button form="new-flaw" type="submit" disabled={busy || !name.trim()}>
            Make it
          </Button>
        </>
      }
    >
      <form
        id="new-flaw"
        className="flex flex-col gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          void make();
        }}
      >
        <label className="flex flex-col gap-1">
          <span className="text-xs text-muted-foreground">Name</span>
          <Input autoFocus value={name} maxLength={200} onChange={(e) => setName(e.target.value)} onFocus={(e) => e.target.select()} />
        </label>
        <label className="flex flex-col gap-1">
          <span className="text-xs text-muted-foreground">Flaw batch</span>
          <select value={batch} onChange={(e) => setBatch(e.target.value)} className="h-8 rounded-md border bg-surface px-2 text-sm">
            <option value="">None: assessed on its own</option>
            {[...batches]
              .sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }))
              .map((b) => (
                <option key={b.id} value={b.id}>
                  {b.name}
                </option>
              ))}
          </select>
        </label>
        <p className="text-xs text-muted-foreground">It starts with no inputs and no stress histogram; set them on its screen.</p>
        {failed && <p className="text-destructive">Not made: {failed}</p>}
      </form>
    </Dialog>
  );
}
