// A flaw batch's dialogs: making or renaming one (a name and a description),
// deleting it (keeping its flaws unless asked, saying first what deleting
// them would take), and adding flaws to it from the flaw list (a flaw in
// another flaw batch moves out of it).
import { Loader2, Search } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import {
  ApiFailure, createFlawBatch, deleteFlawBatch, fetchFlawBatchDeletion, fetchFlaws, moveFlaws, renameFlawBatch,
  type FlawBatch, type FlawBatchDeletion, type FlawRow,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";

import { defaultBatchName } from "../batches/batchNames";

const countFormat = new Intl.NumberFormat();
const why = (e: unknown) => (e instanceof ApiFailure ? e.body.detail : String(e));
const plural = (n: number, one: string) => `${countFormat.format(n)} ${one}${n === 1 ? "" : "s"}`;

/** New (no batch given) or rename. */
export function FlawBatchForm({ batch, onClose, onSaved }: { batch?: FlawBatch; onClose: () => void; onSaved: (b: FlawBatch) => void }) {
  const [name, setName] = useState(batch?.name ?? defaultBatchName(new Date()).replace(/^Batch/, "Flaw batch"));
  const [description, setDescription] = useState(batch?.description ?? "");
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  async function save() {
    setBusy(true);
    try {
      const desc = description.trim() || null;
      onSaved(batch ? await renameFlawBatch(batch.id, name.trim(), desc) : await createFlawBatch(name.trim(), desc));
    } catch (e) {
      setFailed(why(e));
      setBusy(false);
    }
  }
  return (
    <Dialog
      title={batch ? "Rename the flaw batch" : "New flaw batch"}
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button form="flaw-batch-form" type="submit" disabled={busy || !name.trim()}>
            {batch ? "Save" : "Make it"}
          </Button>
        </>
      }
    >
      <form
        id="flaw-batch-form"
        className="flex flex-col gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          void save();
        }}
      >
        <label className="flex flex-col gap-1">
          <span className="text-xs text-muted-foreground">Name</span>
          <Input autoFocus value={name} maxLength={200} onChange={(e) => setName(e.target.value)} onFocus={(e) => !batch && e.target.select()} />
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

export function DeleteFlawBatch({ batch, onClose, onDeleted }: { batch: FlawBatch; onClose: () => void; onDeleted: () => void }) {
  const [told, setTold] = useState<FlawBatchDeletion | null>(null);
  const [withFlaws, setWithFlaws] = useState(false);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  useEffect(() => {
    fetchFlawBatchDeletion(batch.id).then(setTold, (e: unknown) => setFailed(why(e)));
  }, [batch.id]);

  async function remove() {
    setBusy(true);
    setFailed(null);
    try {
      await deleteFlawBatch(batch.id, withFlaws);
      onDeleted();
    } catch (e) {
      setFailed(why(e));
      setBusy(false);
    }
  }

  const n = told?.flaws ?? batch.n_flaws;
  const flawsText = plural(n, "flaw");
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
          <Button variant="destructive" onClick={() => void remove()} disabled={busy || (withFlaws && !told)}>
            {busy && <Loader2 className="animate-spin" />}
            {withFlaws ? `Delete the flaw batch and its ${flawsText}` : "Delete the flaw batch"}
          </Button>
        </>
      }
    >
      <fieldset className="flex flex-col gap-2" disabled={busy}>
        <legend className="mb-1">It holds {flawsText}.</legend>
        <label className="flex items-start gap-2">
          <input type="radio" name="flaws" className="mt-1" checked={!withFlaws} onChange={() => setWithFlaws(false)} />
          <span>
            Keep its flaws
            <span className="block text-xs text-muted-foreground">They stay in the flaw list, in no flaw batch, with their inputs and answers.</span>
          </span>
        </label>
        {n > 0 && (
          <label className="flex items-start gap-2">
            <input type="radio" name="flaws" className="mt-1" checked={withFlaws} onChange={() => setWithFlaws(true)} />
            <span>
              Delete its flaws too
              <span className="block text-xs text-muted-foreground">
                {told ? `${flawsText}, with ${plural(told.assessments, "assessment")}. This can't be undone.` : "Counting what that would take…"}
              </span>
            </span>
          </label>
        )}
      </fieldset>
      {failed && <p className="mt-3 text-destructive">Couldn't delete it: {failed}</p>}
    </Dialog>
  );
}

/** Flaws from the flaw list to add, last; one in another flaw batch moves out of it. */
export function AddFlaws({ batch, onClose, onAdded }: { batch: FlawBatch; onClose: () => void; onAdded: (count: number) => void }) {
  const [flaws, setFlaws] = useState<FlawRow[] | null>(null);
  const [find, setFind] = useState("");
  const [chosen, setChosen] = useState<Set<string>>(new Set());
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  useEffect(() => {
    fetchFlaws().then((rows) => setFlaws(rows.filter((r) => r.batch?.id !== batch.id)), (e: unknown) => setFailed(why(e)));
  }, [batch.id]);

  const shown = useMemo(() => {
    const words = find.toLowerCase().split(/\s+/).filter(Boolean);
    return (flaws ?? []).filter((r) => words.every((w) => `${r.name} ${r.batch?.name ?? ""}`.toLowerCase().includes(w)));
  }, [flaws, find]);
  const moving = (flaws ?? []).filter((r) => chosen.has(r.id) && r.batch).length;

  async function add() {
    setBusy(true);
    try {
      const ids = (flaws ?? []).filter((r) => chosen.has(r.id)).map((r) => r.id);
      await moveFlaws(batch.id, ids);
      onAdded(ids.length);
    } catch (e) {
      setFailed(why(e));
      setBusy(false);
    }
  }

  const toggle = (id: string) => setChosen((c) => (c.has(id) ? new Set([...c].filter((x) => x !== id)) : new Set([...c, id])));
  return (
    <Dialog
      title={`Add flaws to ${batch.name}`}
      onClose={onClose}
      closable={!busy}
      className="max-w-2xl"
      footer={
        <>
          <span className="mr-auto text-xs text-muted-foreground">
            {moving ? `${plural(moving, "flaw")} of those chosen ${moving === 1 ? "moves" : "move"} out of another flaw batch.` : "A flaw is in at most one flaw batch."}
          </span>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button onClick={() => void add()} disabled={busy || chosen.size === 0}>
            Add {chosen.size ? plural(chosen.size, "flaw") : ""}
          </Button>
        </>
      }
    >
      <label className="relative mb-2 block">
        <Search className="pointer-events-none absolute top-2 left-2 size-4 text-muted-foreground" />
        <Input autoFocus aria-label="Find flaws" placeholder="Find by name or flaw batch" value={find} onChange={(e) => setFind(e.target.value)} className="pl-8" />
      </label>
      {flaws === null && !failed && <p className="text-muted-foreground">Loading…</p>}
      {flaws?.length === 0 && <p className="text-muted-foreground">Every flaw is in this flaw batch already.</p>}
      <div className="max-h-80 overflow-auto rounded-md border">
        {shown.map((r) => (
          <label key={r.id} className="flex cursor-pointer items-center gap-2 border-b px-2 py-1 text-sm last:border-0 hover:bg-muted/60">
            <input type="checkbox" checked={chosen.has(r.id)} onChange={() => toggle(r.id)} />
            <span className="min-w-0 flex-1 truncate">{r.name}</span>
            <span className="shrink-0 text-xs text-muted-foreground">{r.batch ? `in ${r.batch.name}` : "in no flaw batch"}</span>
          </label>
        ))}
      </div>
      {failed && <p className="mt-2 text-destructive">{failed}</p>}
    </Dialog>
  );
}
