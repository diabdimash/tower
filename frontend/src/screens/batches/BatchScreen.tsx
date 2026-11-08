// One batch: its scans in order, files dropped here imported into it, scans
// reordered by dragging (or moved to the top or bottom), moved to another
// batch or taken out (they stay, in no batch), and the batch renamed or
// deleted, keeping its scans unless asked. A scan's name opens its readings.
import { ArrowDownToLine, ArrowLeft, ArrowUpToLine, GripVertical, Loader2, MoreHorizontal, Pencil, Trash2, Upload, X } from "lucide-react";
import { useEffect, useMemo, useRef, useState, type DragEvent, type ReactNode } from "react";
import { useLocation } from "wouter";

import {
  ApiFailure,
  deleteBatch,
  fetchBatch,
  fetchBatchDeletion,
  fetchBatchScans,
  fetchLatestAssessmentStates,
  importIntoBatch,
  removeScans,
  renameBatch,
  reorderScans,
  type AssessmentState,
  type Batch,
  type BatchDeletion,
  type Scan,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { useWide } from "@/lib/useWide";
import { cn } from "@/lib/utils";

import { AssessmentCell } from "../AssessmentCell";
import { ACCEPT, DropHint, Uploads, useDrop, useImports } from "../imports";
import { moveBefore } from "./batchNames";
import { MoveToBatch } from "./MoveToBatch";

const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: "medium" });
const countFormat = new Intl.NumberFormat();
const ROWS = "application/x-tower-scans";   // what a row being dragged carries

type Loaded = { batch: Batch; scans: Scan[] };

export function BatchScreen({ batchId }: { batchId: string }) {
  const [, navigate] = useLocation();
  const [loaded, setLoaded] = useState<Loaded | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  const [states, setStates] = useState<Record<string, AssessmentState>>({});
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [notice, setNotice] = useState<{ text: string; bad?: boolean } | null>(null);
  const [dialog, setDialog] = useState<"rename" | "move" | "delete" | null>(null);
  const [saving, setSaving] = useState(false);
  const [menu, setMenu] = useState(false);
  const picker = useRef<HTMLInputElement>(null);

  async function load() {
    try {
      const [batch, scans] = await Promise.all([fetchBatch(batchId), fetchBatchScans(batchId)]);
      setLoaded({ batch, scans });
      setSelected((s) => new Set(scans.filter((x) => s.has(x.id)).map((x) => x.id)));
      fetchLatestAssessmentStates().then(setStates, () => undefined);
    } catch (e) {
      setFailed(e instanceof ApiFailure ? e.body.detail : String(e));
    }
  }
  useEffect(() => void load(), [batchId]);   // eslint-disable-line react-hooks/exhaustive-deps

  const imports = useImports((file) => importIntoBatch(batchId, file), () => void load());
  const drop = useDrop((files) => void imports.importFiles(files));

  const scans = loaded?.scans ?? [];
  const chosen = scans.filter((s) => selected.has(s.id));

  /** Save a change to the batch's scans, showing its result; a failure says why and reloads what is stored. */
  async function change(text: string, act: () => Promise<Scan[]>) {
    setSaving(true);
    try {
      const after = await act();
      setLoaded((l) => (l ? { batch: { ...l.batch, n_scans: after.length }, scans: after } : l));
      setNotice({ text });
    } catch (e) {
      setNotice({ text: `Not saved: ${e instanceof ApiFailure ? e.body.detail : String(e)}`, bad: true });
      void load();
    } finally {
      setSaving(false);
    }
  }

  function reorder(ids: string[], text: string) {
    if (ids.join() === scans.map((s) => s.id).join()) return;
    const byId = new Map(scans.map((s) => [s.id, s]));
    setLoaded((l) => (l ? { ...l, scans: ids.map((id) => byId.get(id)!) } : l));   // shown at once; the save follows
    void change(text, () => reorderScans(batchId, ids));
  }

  function remove() {
    const n = chosen.length;
    const ids = chosen.map((s) => s.id);
    setSelected(new Set());
    void change(`${n} scan${n === 1 ? "" : "s"} taken out of the batch; they are still in the scan list`, () => removeScans(batchId, ids));
  }

  if (failed) {
    return (
      <div className="p-6">
        <p className="text-destructive">Couldn't open the batch: {failed}</p>
        <Button variant="outline" className="mt-3" onClick={() => navigate("/batches")}>
          <ArrowLeft />
          Batches
        </Button>
      </div>
    );
  }

  return (
    <div className="relative flex min-h-full flex-col" {...drop.handlers}>
      <header className="flex h-12 shrink-0 items-center gap-2 border-b bg-surface px-3">
        <Button variant="ghost" size="icon" title="Back to batches" onClick={() => navigate("/batches")}>
          <ArrowLeft />
        </Button>
        <h1 className="min-w-24 truncate font-semibold" title={loaded?.batch.description ?? loaded?.batch.name}>
          {loaded?.batch.name ?? "Opening…"}
        </h1>
        {loaded && (
          <>
            <Button variant="ghost" size="icon" className="size-7" title="Rename" onClick={() => setDialog("rename")}>
              <Pencil className="size-3.5" />
            </Button>
            <span className="shrink-0 text-muted-foreground tabular-nums">
              {countFormat.format(scans.length)} scan{scans.length === 1 ? "" : "s"}
            </span>
          </>
        )}
        {saving && <Loader2 className="size-4 animate-spin text-muted-foreground" aria-label="Saving" />}
        <div className="ml-auto flex items-center gap-1">
          <Button variant="outline" onClick={() => picker.current?.click()} disabled={!loaded || imports.busy}>
            <Upload />
            Import files
          </Button>
          <input
            ref={picker}
            type="file"
            accept={ACCEPT}
            multiple
            hidden
            onChange={(e) => {
              void imports.importFiles(Array.from(e.target.files ?? []));
              e.target.value = "";
            }}
          />
          <Popover open={menu} onOpenChange={setMenu}>
            <PopoverTrigger asChild>
              <Button variant="ghost" size="icon" title="More" disabled={!loaded}>
                <MoreHorizontal />
              </Button>
            </PopoverTrigger>
            <PopoverContent align="end" className="w-56 p-1">
              <MenuItem
                onClick={() => {
                  setMenu(false);
                  reorder([...scans].sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true })).map((s) => s.id), "Sorted by name");
                }}
                disabled={scans.length < 2}
              >
                Sort the batch by name
              </MenuItem>
              <MenuItem
                danger
                onClick={() => {
                  setMenu(false);
                  setDialog("delete");
                }}
              >
                <Trash2 />
                Delete the batch…
              </MenuItem>
            </PopoverContent>
          </Popover>
        </div>
      </header>

      <div className="mx-auto flex w-full max-w-5xl flex-col gap-3 px-6 py-4">
        {loaded?.batch.description && <p className="text-muted-foreground">{loaded.batch.description}</p>}
        {imports.uploads.length > 0 && <Uploads uploads={imports.uploads} busy={imports.busy} onClose={imports.clear} />}
        {notice && (
          <p role="status" className={cn("flex items-center gap-2 text-sm", notice.bad ? "text-destructive" : "text-muted-foreground")}>
            {notice.text}
            <Button variant="ghost" size="icon" className="size-6" title="Dismiss" onClick={() => setNotice(null)}>
              <X />
            </Button>
          </p>
        )}

        {scans.length > 0 && chosen.length === 0 && (
          // The same height as the actions below, so choosing a row never moves the rows under the pointer
          <div className="sticky top-0 z-10 flex h-9 items-center rounded-lg border border-dashed px-3 text-xs text-muted-foreground">
            Select scans to reorder them, move them or take them out (Shift-click selects a range); drag ⠿ to reorder
          </div>
        )}
        {chosen.length > 0 && (
          <div className="sticky top-0 z-10 flex h-9 items-center gap-1 overflow-x-auto rounded-lg border bg-accent px-2 text-accent-foreground">
            <span className="shrink-0 px-1 font-medium">{chosen.length} selected</span>
            <Button variant="ghost" size="sm" onClick={() => reorder(moveBefore(scans.map((s) => s.id), [...selected], scans[0]?.id ?? null), "Moved to the top")}>
              <ArrowUpToLine />
              To the top
            </Button>
            <Button variant="ghost" size="sm" onClick={() => reorder(moveBefore(scans.map((s) => s.id), [...selected], null), "Moved to the bottom")}>
              <ArrowDownToLine />
              To the bottom
            </Button>
            <Button variant="ghost" size="sm" onClick={() => setDialog("move")}>
              Move to another batch…
            </Button>
            <Button variant="ghost" size="sm" onClick={remove}>
              Take out of the batch
            </Button>
            <Button variant="ghost" size="icon" className="ml-auto size-7" title="Clear the selection" onClick={() => setSelected(new Set())}>
              <X />
            </Button>
          </div>
        )}

        {!loaded && <p className="text-muted-foreground">Loading…</p>}
        {loaded && scans.length === 0 && (
          <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed py-16 text-center">
            <p className="font-medium">No scans in this batch yet</p>
            <p className="max-w-sm text-muted-foreground">
              Drop measurement files here (.csv, .xlsx or .xls), or move scans in from the scan list.
            </p>
            <Button variant="outline" className="mt-2" onClick={() => picker.current?.click()}>
              <Upload />
              Import files
            </Button>
          </div>
        )}
        {loaded && scans.length > 0 && (
          <ScanTable
            scans={scans}
            states={states}
            selected={selected}
            onSelect={setSelected}
            onOpen={(scan, results) => navigate(results ? `/scans/${scan.id}/assessment?view=results` : `/scans/${scan.id}`)}
            onDrop={(moving, before) => reorder(moveBefore(scans.map((s) => s.id), moving, before), "Order saved")}
          />
        )}
      </div>

      {drop.dragging && <DropHint text={`Drop measurement files to import them into ${loaded?.batch.name ?? "this batch"}`} />}

      {dialog === "rename" && loaded && (
        <Rename
          batch={loaded.batch}
          onClose={() => setDialog(null)}
          onSaved={(batch) => {
            setLoaded((l) => (l ? { ...l, batch } : l));
            setDialog(null);
          }}
        />
      )}
      {dialog === "move" && (
        <MoveToBatch
          scans={chosen}
          fromBatchId={batchId}
          onClose={() => setDialog(null)}
          onMoved={(to) => {
            setDialog(null);
            setSelected(new Set());
            setNotice({ text: `${chosen.length} scan${chosen.length === 1 ? "" : "s"} moved to ${to.name}` });
            void load();
          }}
        />
      )}
      {dialog === "delete" && loaded && (
        <DeleteBatch batch={loaded.batch} onClose={() => setDialog(null)} onDeleted={() => navigate("/batches")} />
      )}
    </div>
  );
}

function MenuItem({ children, onClick, danger, disabled }: { children: ReactNode; onClick: () => void; danger?: boolean; disabled?: boolean }) {
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={onClick}
      className={cn(
        "flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-left hover:bg-muted disabled:opacity-50 [&_svg]:size-4",
        danger && "text-destructive",
      )}
    >
      {children}
    </button>
  );
}

type TableProps = {
  scans: Scan[];
  states: Record<string, AssessmentState>;
  selected: Set<string>;
  onSelect: (selected: Set<string>) => void;
  onOpen: (scan: Scan, results: boolean) => void;
  onDrop: (moving: string[], before: string | null) => void;
};

function ScanTable({ scans, states, selected, onSelect, onOpen, onDrop }: TableProps) {
  const [over, setOver] = useState<string | "end" | null>(null);
  const wide = useWide();
  const lastClicked = useRef<number | null>(null);
  const all = scans.length > 0 && scans.every((s) => selected.has(s.id));
  const index = useMemo(() => new Map(scans.map((s, i) => [s.id, i])), [scans]);

  function toggle(i: number, shift: boolean) {
    const next = new Set(selected);
    const id = scans[i]!.id;
    if (shift && lastClicked.current !== null) {   // a range, set like the row clicked
      const [a, b] = [Math.min(lastClicked.current, i), Math.max(lastClicked.current, i)];
      const on = !selected.has(id);
      for (const s of scans.slice(a, b + 1)) (on ? next.add(s.id) : next.delete(s.id));
    } else if (next.has(id)) next.delete(id);
    else next.add(id);
    lastClicked.current = i;
    onSelect(next);
  }

  function dragStart(e: DragEvent, scan: Scan) {
    const moving = selected.has(scan.id) ? scans.filter((s) => selected.has(s.id)).map((s) => s.id) : [scan.id];
    e.dataTransfer.setData(ROWS, JSON.stringify(moving));
    e.dataTransfer.effectAllowed = "move";
  }
  const dragOver = (e: DragEvent, target: string | "end") => {
    if (!e.dataTransfer.types.includes(ROWS)) return;
    e.preventDefault();
    setOver(target);
  };
  const dropOn = (e: DragEvent, before: string | null) => {
    if (!e.dataTransfer.types.includes(ROWS)) return;
    e.preventDefault();
    setOver(null);
    onDrop(JSON.parse(e.dataTransfer.getData(ROWS)) as string[], before);
  };

  return (
    <div className="overflow-hidden rounded-lg border bg-surface" onDragLeave={(e) => e.currentTarget === e.target && setOver(null)}>
      <table className="w-full table-fixed">
        <colgroup>
          <col className="w-9" />
          <col className="w-7" />
          <col className="w-12" />
          <col />
          {wide && <col className="w-28" />}
          <col className="w-24" />
          <col className="w-40" />
          {wide && <col className="w-28" />}
        </colgroup>
        <thead className="text-left text-xs text-muted-foreground">
          <tr className="border-b">
            <th className="px-3 py-2">
              <input
                type="checkbox"
                aria-label="Select every scan"
                checked={all}
                ref={(el) => {
                  if (el) el.indeterminate = !all && selected.size > 0;
                }}
                onChange={() => onSelect(all ? new Set() : new Set(scans.map((s) => s.id)))}
              />
            </th>
            <th />
            <th className="px-1 py-2 text-right font-medium">#</th>
            <th className="px-3 py-2 font-medium">Name</th>
            {wide && <th className="px-3 py-2 text-right font-medium">Readings</th>}
            <th className="px-3 py-2 text-right font-medium">Size</th>
            <th className="px-3 py-2 font-medium">Assessment</th>
            {wide && <th className="px-3 py-2 text-right font-medium">Added</th>}
          </tr>
        </thead>
        <tbody>
          {scans.map((scan) => {
            const i = index.get(scan.id)!;
            return (
              <tr
                key={scan.id}
                draggable
                onDragStart={(e) => dragStart(e, scan)}
                onDragOver={(e) => dragOver(e, scan.id)}
                onDrop={(e) => dropOn(e, scan.id)}
                onDragEnd={() => setOver(null)}
                aria-selected={selected.has(scan.id)}
                className={cn(
                  "border-b last:border-0 hover:bg-muted/60",
                  selected.has(scan.id) && "bg-accent/60",
                  over === scan.id && "shadow-[inset_0_2px_0_var(--color-primary)]",
                )}
              >
                <td className="px-3 py-1.5">
                  <input
                    type="checkbox"
                    aria-label={`Select ${scan.name}`}
                    checked={selected.has(scan.id)}
                    onChange={() => undefined}
                    onClick={(e) => toggle(i, e.shiftKey)}
                  />
                </td>
                <td className="cursor-grab text-muted-foreground" title="Drag to reorder">
                  <GripVertical className="size-4" />
                </td>
                <td className="px-1 py-1.5 text-right text-muted-foreground tabular-nums">{i + 1}</td>
                <td className="truncate px-3 py-1.5" title={scan.name}>
                  <button type="button" className="max-w-full truncate text-left hover:underline" onClick={() => onOpen(scan, false)}>
                    {scan.name}
                  </button>
                </td>
                {wide && <td className="px-3 py-1.5 text-right tabular-nums">{countFormat.format(scan.n_rows * scan.n_cols)}</td>}
                <td className="px-3 py-1.5 text-right text-muted-foreground tabular-nums">
                  {scan.n_rows} × {scan.n_cols}
                </td>
                <td className="px-3 py-1.5">
                  <AssessmentCell state={states[scan.id]} version={scan.version} onOpen={() => onOpen(scan, true)} />
                </td>
                {wide && <td className="px-3 py-1.5 text-right text-muted-foreground">{dateFormat.format(new Date(scan.created_at))}</td>}
              </tr>
            );
          })}
          <tr onDragOver={(e) => dragOver(e, "end")} onDrop={(e) => dropOn(e, null)}>
            <td colSpan={wide ? 8 : 6} className={cn("h-3", over === "end" && "shadow-[inset_0_2px_0_var(--color-primary)]")} />
          </tr>
        </tbody>
      </table>
    </div>
  );
}

function Rename({ batch, onClose, onSaved }: { batch: Batch; onClose: () => void; onSaved: (batch: Batch) => void }) {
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

function DeleteBatch({ batch, onClose, onDeleted }: { batch: Batch; onClose: () => void; onDeleted: () => void }) {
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
