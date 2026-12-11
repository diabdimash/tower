// The batch screen's dialogs: at most one is open, named by Open, and each reports back through the
// screen's callbacks (inputs set, scans moved, a run started).
import { Loader2, Play } from "lucide-react";
import { useState } from "react";

import type { Batch, BatchOverview, BulkOutcome, SheetRead } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { errorText } from "@/lib/errors";

import { CompressDialog } from "../compress/CompressDialog";
import { ShareDialog } from "../share/ShareDialog";
import { FIELDS, LABELS, type InputKey } from "../assessment/inputFields";
import { AutoRates } from "./AutoRates";
import { DeleteBatch, Rename } from "./BatchDialogs";
import { planText } from "./batchRun";
import { InputSheet } from "./InputSheet";
import { FillFromPreset } from "./InputsParts";
import { MoveToBatch } from "./MoveToBatch";

type Row = BatchOverview["rows"][number];

export type Open =
  | { kind: "rename" | "move" | "delete" | "compress" | "share" | "share-selection" | "sheet" }
  | { kind: "assess"; ids?: string[] }                                  // Assess, before it starts: these, or all that need it
  | { kind: "rates"; ids: string[] }                                    // each scan's own auto rate, for these
  | { kind: "pasted"; key: InputKey; read: SheetRead }                  // a column pasted into the table
  | { kind: "fill"; preset: { id: string; name: string }; ids: string[] };

export function BatchScreenDialogs(props: {
  open: Open;
  overview: BatchOverview;
  chosen: Row[];
  onClose: () => void;
  onInputsSet: (outcome: BulkOutcome, what: string) => void;
  onRenamed: (batch: Batch) => void;
  onMoved: (to: Batch) => void;
  onCompressed: (n: number) => void;
  onAssess: (ids?: string[]) => Promise<void>;
  onDeleted: () => void;
}) {
  const { open, overview, chosen, onClose, onInputsSet } = props;
  const batch = overview.batch;
  const done = (outcome: BulkOutcome, what: string) => {
    onClose();
    onInputsSet(outcome, what);
  };
  switch (open.kind) {
    case "rename":
      return <Rename batch={batch} onClose={onClose} onSaved={props.onRenamed} />;
    case "move":
      return <MoveToBatch scans={chosen.map((r) => r.scan)} fromBatchId={batch.id} onClose={onClose} onMoved={props.onMoved} />;
    case "delete":
      return <DeleteBatch batch={batch} onClose={onClose} onDeleted={props.onDeleted} />;
    case "compress":
      return <CompressDialog scanIds={chosen.map((r) => r.scan.id)} onClose={onClose} onDone={props.onCompressed} />;
    case "rates":
      return <AutoRates scanIds={open.ids} onBack={onClose} onDone={(outcome) => done(outcome, "Auto corrosion rates used")} />;
    case "sheet":
      return <InputSheet batchId={batch.id} batchName={batch.name} inputKey="minimum_real_value_mm" label="Min real value" unit="mm" onClose={onClose} onDone={done} />;
    case "pasted":
      return (
        <InputSheet
          batchId={batch.id}
          batchName={batch.name}
          inputKey={open.key}
          label={LABELS[open.key]}
          unit={FIELDS.find((f) => f.key === open.key)?.unit ?? ""}
          initial={open.read}
          onClose={onClose}
          onDone={done}
        />
      );
    case "fill":
      return <FillFromPreset preset={open.preset} ids={open.ids} onClose={onClose} onDone={done} />;
    case "assess":
      return <AssessDialog overview={overview} ids={open.ids} onClose={onClose} onStart={() => props.onAssess(open.ids)} />;
    case "share":
    case "share-selection":
      return (
        <ShareDialog
          what={open.kind === "share" ? { batch_id: batch.id } : { scan_ids: chosen.map((r) => r.scan.id) }}
          sharing={
            open.kind === "share"
              ? { batchName: batch.name, scanName: null, count: overview.rows.length, selection: false }
              : { batchName: batch.name, scanName: chosen.length === 1 ? chosen[0]!.scan.name : null, count: chosen.length, selection: true }
          }
          onClose={onClose}
        />
      );
  }
}

/** Before Assess starts: which scans it takes and why, and which it leaves out. */
function AssessDialog({ overview, ids, onClose, onStart }: { overview: BatchOverview; ids?: string[]; onClose: () => void; onStart: () => Promise<void> }) {
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  const plan = planText(overview.summary);
  const chosen = ids ? overview.rows.filter((r) => ids.includes(r.scan.id)) : [];
  const withoutInputs = chosen.filter((r) => !r.inputs).length;
  const upToDate = chosen.filter((r) => r.state === "up_to_date").length;
  const taking = ids ? chosen.length - withoutInputs : overview.summary.needs_assessing;

  async function start() {
    setBusy(true);
    setFailed(null);
    try {
      await onStart();
    } catch (e) {
      setFailed(errorText(e));
      setBusy(false);
    }
  }

  return (
    <Dialog
      title={ids ? `Assess ${chosen.length} selected scan${chosen.length === 1 ? "" : "s"}?` : `Assess ${overview.batch.name}?`}
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button onClick={() => void start()} disabled={busy || taking === 0}>
            {busy ? <Loader2 className="animate-spin" /> : <Play />}
            Assess {taking} scan{taking === 1 ? "" : "s"}
          </Button>
        </>
      }
    >
      <div className="flex flex-col gap-2">
        {ids ? (
          <p>
            Each of the {taking} with inputs is assessed again with the readings and inputs it has now
            {upToDate ? `, including ${upToDate} whose answer is up to date` : ""}.
          </p>
        ) : (
          <p>{plan.title}.</p>
        )}
        <p className="text-xs text-muted-foreground">
          Each scan is assessed with the readings and inputs it has when you press Assess; an edit made while the run goes makes that scan stale afterwards. The run carries on if you leave this
          screen. Batch runs go one at a time.
        </p>
        {ids && withoutInputs > 0 && (
          <p className="text-xs">
            {withoutInputs} without inputs {withoutInputs === 1 ? "is" : "are"} left out.
          </p>
        )}
        {!ids && plan.leftOut && <p className="text-xs">{plan.leftOut}</p>}
        {failed && <p className="text-destructive">Couldn't start it: {failed}</p>}
      </div>
    </Dialog>
  );
}
