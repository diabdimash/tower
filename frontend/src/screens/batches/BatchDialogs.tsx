// The batch's own dialogs: renaming it, and deleting it (keeping its scans
// unless asked, saying first what deleting them would take).
import { Loader2 } from "lucide-react";
import { useEffect, useState } from "react";

import { ApiFailure, deleteBatch, fetchBatchDeletion, renameBatch, type Batch, type BatchDeletion } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";

const countFormat = new Intl.NumberFormat();

export function Rename({ batch, onClose, onSaved }: { batch: Batch; onClose: () => void; onSaved: (batch: Batch) => void }) {
  const [name, setName] = useState(batch.name);
  const [description, setDescription] = useState(batch.description ?? "");
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  async function save() {
    setBusy(true);
    try {
      onSaved(await renameBatch(batch.id, { name, description: description.trim() || null }));
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
      setBusy(false);
    }
  }
  return (
    <Dialog
      title="Rename the batch"
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button form="rename-batch" type="submit" disabled={busy || !name.trim()}>
            Save
          </Button>
        </>
      }
    >
      <form
        id="rename-batch"
        className="flex flex-col gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          void save();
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
        {failed && <p className="text-destructive">Not saved: {failed}</p>}
      </form>
    </Dialog>
  );
}

export function DeleteBatch({ batch, onClose, onDeleted }: { batch: Batch; onClose: () => void; onDeleted: () => void }) {
  const [told, setTold] = useState<BatchDeletion | null>(null);
  const [withScans, setWithScans] = useState(false);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  useEffect(() => {
    fetchBatchDeletion(batch.id).then(setTold, (e: unknown) => setFailed(e instanceof ApiFailure ? e.body.detail : String(e)));
  }, [batch.id]);

  async function remove() {
    setBusy(true);
    setFailed(null);
    try {
      await deleteBatch(batch.id, withScans);
      onDeleted();
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
      setBusy(false);
    }
  }

  const n = told?.scans ?? batch.n_scans;
  const scansText = `${countFormat.format(n)} scan${n === 1 ? "" : "s"}`;
  return (
    <Dialog
      title={`Delete ${batch.name}?`}
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button variant="destructive" onClick={() => void remove()} disabled={busy || (withScans && !told)}>
            {busy && <Loader2 className="animate-spin" />}
            {withScans ? `Delete the batch and its ${scansText}` : "Delete the batch"}
          </Button>
        </>
      }
    >
      <fieldset className="flex flex-col gap-2" disabled={busy}>
        <legend className="mb-1">It holds {scansText}.</legend>
        <label className="flex items-start gap-2">
          <input type="radio" name="scans" className="mt-1" checked={!withScans} onChange={() => setWithScans(false)} />
          <span>
            Keep its scans
            <span className="block text-xs text-muted-foreground">They stay in the scan list, in no batch, with their readings and assessments.</span>
          </span>
        </label>
        {n > 0 && (
          <label className="flex items-start gap-2">
            <input type="radio" name="scans" className="mt-1" checked={withScans} onChange={() => setWithScans(true)} />
            <span>
              Delete its scans too
              <span className="block text-xs text-muted-foreground">
                {told
                  ? `${scansText}, with ${countFormat.format(told.readings_versions)} readings version${told.readings_versions === 1 ? "" : "s"} and ${countFormat.format(told.assessments)} assessment${told.assessments === 1 ? "" : "s"}. This can't be undone.`
                  : "Counting what that would take…"}
              </span>
            </span>
          </label>
        )}
      </fieldset>
      {failed && <p className="mt-3 text-destructive">Couldn't delete it: {failed}</p>}
    </Dialog>
  );
}
