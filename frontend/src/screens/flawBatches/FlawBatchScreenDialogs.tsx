// The flaw batch screen's dialogs: at most one is open, named by FlawDialog.
import type { FlawBatch, FlawRow } from "@/api/client";

import { NewFlaw } from "../flaws/NewFlaw";
import { ShareDialog } from "../share/ShareDialog";
import { AddFlaws, DeleteFlawBatch, FlawBatchForm } from "./FlawBatchDialogs";

export type FlawDialog = "rename" | "delete" | "add" | "new" | "share" | "share-selection";

export function FlawBatchScreenDialogs(props: {
  dialog: FlawDialog;
  batch: FlawBatch;
  rows: FlawRow[] | null;
  chosen: FlawRow[];
  onClose: () => void;
  onRenamed: (batch: FlawBatch) => void;
  onAdded: (count: number) => void;
  onMade: () => void;
  onDeleted: () => void;
}) {
  const { dialog, batch, rows, chosen, onClose } = props;
  const all = rows ?? [];
  switch (dialog) {
    case "rename":
      return <FlawBatchForm batch={batch} onClose={onClose} onSaved={props.onRenamed} />;
    case "delete":
      return <DeleteFlawBatch batch={batch} onClose={onClose} onDeleted={props.onDeleted} />;
    case "add":
      return <AddFlaws batch={batch} onClose={onClose} onAdded={props.onAdded} />;
    case "new":
      return <NewFlaw batches={[batch]} batchId={batch.id} count={all.length} onClose={onClose} onMade={props.onMade} />;
    case "share":
      return rows ? (
        <ShareDialog
          what={{ batch_id: batch.id }}
          sharing={{ batchName: batch.name, scanName: rows.length === 1 ? rows[0]!.name : null, count: rows.length, selection: false, kind: "flaw" }}
          onClose={onClose}
        />
      ) : null;
    case "share-selection":
      return chosen.length > 0 ? (
        <ShareDialog
          what={{ flaw_ids: chosen.map((r) => r.id) }}
          sharing={{ batchName: batch.name, scanName: chosen.length === 1 ? chosen[0]!.name : null, count: chosen.length, selection: true, kind: "flaw" }}
          onClose={onClose}
        />
      ) : null;
  }
}
