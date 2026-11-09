// A flaw's own dialogs: renaming it, and deleting it with its assessments.
import { useState } from "react";

import { ApiFailure, deleteFlaw, renameFlaw, type FlawSheet } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";

const why = (e: unknown) => (e instanceof ApiFailure ? e.body.detail : String(e));

export function RenameFlaw({ sheet, onClose, onSaved }: { sheet: FlawSheet; onClose: () => void; onSaved: (next: FlawSheet) => void }) {
  const [name, setName] = useState(sheet.flaw.name);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  async function save() {
    setBusy(true);
    try {
      onSaved(await renameFlaw(sheet.flaw.id, name.trim()));
    } catch (e) {
      setFailed(why(e));
      setBusy(false);
    }
  }
  return (
    <Dialog
      title="Rename the flaw"
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button form="rename-flaw" type="submit" disabled={busy || !name.trim()}>
            Save
          </Button>
        </>
      }
    >
      <form
        id="rename-flaw"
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
        {failed && <p className="text-destructive">Not saved: {failed}</p>}
      </form>
    </Dialog>
  );
}

export function DeleteFlaw({ sheet, onClose, onDeleted }: { sheet: FlawSheet; onClose: () => void; onDeleted: () => void }) {
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  async function remove() {
    setBusy(true);
    setFailed(null);
    try {
      await deleteFlaw(sheet.flaw.id);
      onDeleted();
    } catch (e) {
      setFailed(why(e));
      setBusy(false);
    }
  }
  return (
    <Dialog
      title={`Delete ${sheet.flaw.name}?`}
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button variant="destructive" onClick={() => void remove()} disabled={busy}>
            Delete it
          </Button>
        </>
      }
    >
      <p>
        The flaw, its inputs, its stress histogram and every assessment of it are deleted. This can't be undone.
        {sheet.batch ? ` It leaves ${sheet.batch.name}.` : ""}
      </p>
      {failed && <p className="mt-2 text-destructive">Not deleted: {failed}</p>}
    </Dialog>
  );
}
