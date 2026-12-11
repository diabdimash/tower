// One input for a whole batch through a spreadsheet: the min real value of 130 scans at
// once. Download the batch's sheet (a row per scan with the value it has now), fill it in Excel, load
// it back; or paste two columns (scan name, value) copied from any sheet. What was read is shown
// against what each scan has now, with what couldn't be used, before anything is saved; then each
// scan gets its own value in one change (all or, if any is refused, none). A column pasted into the
// table opens here too, straight on what was read (`initial`), for any number input.
import { Check, Download, FileUp, Loader2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { applyEachChange, inputSheetUrl, previewEachChange, readInputSheet, type BulkOutcome, type SheetRead } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { chooseSaveTarget, saveTo, XLSX } from "@/lib/saveFile";
import { cn } from "@/lib/utils";
import { problemsText } from "@/lib/errors";

const three = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });

type Props = {
  batchId: string;
  batchName: string;
  inputKey: string;   // minimum_real_value_mm
  label: string;      // "Min real value"
  unit: string;       // "mm"
  initial?: SheetRead;  // values pasted down a column of the table: shown at once, nothing to download
  onClose: () => void;
  onDone: (outcome: BulkOutcome, what: string) => void;
};

export function InputSheet({ batchId, batchName, inputKey, label, unit, initial, onClose, onDone }: Props) {
  const [read, setRead] = useState<SheetRead | null>(initial ?? null);
  const [outcome, setOutcome] = useState<BulkOutcome | null>(null);   // the preview of what setting them does
  const [busy, setBusy] = useState<"download" | "read" | "apply" | null>(null);
  const [saved, setSaved] = useState<string | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  const [pasted, setPasted] = useState("");
  const picker = useRef<HTMLInputElement>(null);
  const lower = label.toLowerCase();
  const change = read && read.values.length ? { key: inputKey, values: read.values.map((v) => ({ scan_id: v.scan_id, value: v.value })) } : null;

  useEffect(() => {   // what setting them would do, or what the rules refuse
    setOutcome(null);
    if (!change) return;
    previewEachChange(change).then(setOutcome, (e: unknown) => setFailed(problemsText(e)));
  }, [read]);   // eslint-disable-line react-hooks/exhaustive-deps

  async function download() {
    const name = `${batchName.replace(/[\\/:*?"<>|]+/g, " ").trim() || "batch"} ${lower}.xlsx`;
    const target = await chooseSaveTarget(name, XLSX);
    if (!target) return;
    setBusy("download");
    setFailed(null);
    try {
      setSaved(await saveTo(target, inputSheetUrl(batchId, inputKey), name));
    } catch (e) {
      setFailed(problemsText(e));
    } finally {
      setBusy(null);
    }
  }

  async function readFile(file: File) {
    setBusy("read");
    setFailed(null);
    try {
      setRead(await readInputSheet(batchId, inputKey, file));
    } catch (e) {
      setFailed(problemsText(e));
    } finally {
      setBusy(null);
    }
  }

  async function apply() {
    if (!change) return;
    setBusy("apply");
    try {
      onDone(await applyEachChange(change), `${label} set for ${outcomeCount(change.values.length)}`);
    } catch (e) {
      setFailed(problemsText(e));
      setBusy(null);
    }
  }

  const changing = read?.values.filter((v) => v.current !== v.value) ?? [];
  return (
    <Dialog
      title={initial ? `Paste ${initial.values.length} ${initial.values.length === 1 ? "value" : "values"} into ${label}?` : `${label} for each scan`}
      subtitle={initial ? `${batchName}: down the ${lower} column, in the order the table shows` : `${batchName}: each scan its own ${lower}, from a sheet`}
      onClose={onClose}
      closable={busy !== "apply"}
      className="max-w-3xl"
      footer={
        read ? (
          <>
            <span className="mr-auto text-xs text-muted-foreground">
              {outcome && `${outcome.changed.length} ${outcome.changed.length === 1 ? "scan changes" : "scans change"}${outcome.unchanged.length ? `, ${outcome.unchanged.length} already have it` : ""}${outcome.now_stale.length ? `; ${outcome.now_stale.length} answer${outcome.now_stale.length === 1 ? "" : "s"} will need assessing again` : ""}`}
            </span>
            <Button variant="ghost" onClick={() => (initial ? onClose() : (setRead(null), setFailed(null)))} disabled={busy === "apply"}>
              {initial ? "Cancel" : "Back"}
            </Button>
            <Button onClick={() => void apply()} disabled={busy !== null || !outcome || outcome.changed.length === 0}>
              {busy === "apply" ? <Loader2 className="animate-spin" /> : <Check />}
              Set {outcome ? outcome.changed.length : ""} {outcome?.changed.length === 1 ? "value" : "values"}
            </Button>
          </>
        ) : (
          <Button variant="ghost" onClick={onClose}>
            Cancel
          </Button>
        )
      }
    >
      {failed && <p className="mb-3 rounded-md bg-rl-red-soft px-3 py-2 text-sm text-rl-red">{failed}</p>}
      {!read ? (
        <div className="flex flex-col gap-4 text-sm">
          <ol className="flex flex-col gap-4">
            <li className="flex gap-3">
              <Step n={1} />
              <div className="flex flex-1 flex-col gap-2">
                <p>
                  Download the batch's sheet: a row per scan, with the {lower} it has now in a shaded column.
                </p>
                <div className="flex items-center gap-3">
                  <Button variant="outline" size="sm" onClick={() => void download()} disabled={busy !== null}>
                    {busy === "download" ? <Loader2 className="animate-spin" /> : <Download />}
                    Download sheet (.xlsx)
                  </Button>
                  {saved && <span className="text-xs text-ok">Saved {saved}</span>}
                </div>
              </div>
            </li>
            <li className="flex gap-3">
              <Step n={2} />
              <p className="flex-1">Fill in the {lower} column in Excel and save it. Rows left blank keep the value they have.</p>
            </li>
            <li className="flex gap-3">
              <Step n={3} />
              <div className="flex flex-1 flex-col gap-2">
                <p>Load it back. You'll see each scan's value now and new before anything is saved.</p>
                <div>
                  <Button size="sm" onClick={() => picker.current?.click()} disabled={busy !== null}>
                    {busy === "read" ? <Loader2 className="animate-spin" /> : <FileUp />}
                    Load filled sheet…
                  </Button>
                  <input
                    ref={picker}
                    type="file"
                    hidden
                    accept=".xlsx,.csv,.tsv,.txt"
                    onChange={(e) => {
                      const file = e.target.files?.[0];
                      e.target.value = "";
                      if (file) void readFile(file);
                    }}
                  />
                </div>
              </div>
            </li>
          </ol>
          <div className="flex flex-col gap-2 border-t pt-4">
            <p className="text-xs text-muted-foreground">
              Or paste two columns copied from any sheet: the scan's name, then its {lower} ({unit}). A header row is fine.
            </p>
            <textarea
              value={pasted}
              onChange={(e) => setPasted(e.target.value)}
              rows={5}
              spellCheck={false}
              placeholder={"AMS-114-SCAN1-BR\t3.5\nAMS-114-SCAN2-BR\t4.0"}
              className="w-full resize-y rounded-md border bg-surface px-2.5 py-2 font-mono text-xs outline-none focus-visible:ring-2 focus-visible:ring-ring"
            />
            <div>
              <Button variant="outline" size="sm" disabled={busy !== null || !pasted.trim()} onClick={() => void readFile(new File([pasted], "pasted.tsv", { type: "text/tab-separated-values" }))}>
                Read pasted values
              </Button>
            </div>
          </div>
        </div>
      ) : (
        <div className="flex flex-col gap-3 text-sm">
          <p>
            <b className="font-medium">{read.values.length}</b> {read.values.length === 1 ? "value" : "values"} read
            {changing.length !== read.values.length && <span className="text-muted-foreground">, {changing.length} different from now</span>}
            {read.blank > 0 && <span className="text-muted-foreground">; {read.blank} left blank (kept as they are)</span>}
            {read.missing.length > 0 && <span className="text-muted-foreground">; {read.missing.length} of the batch's scans aren't in it (kept as they are)</span>}.
          </p>
          {read.problems.length > 0 && (
            <div className="rounded-md bg-warning px-3 py-2 text-xs text-warning-foreground">
              <p className="mb-1 font-medium">
                {read.problems.length} {read.problems.length === 1 ? "row" : "rows"} not used
              </p>
              <ul className="list-disc pl-4">
                {read.problems.slice(0, 8).map((p) => (
                  <li key={p}>{p}</li>
                ))}
                {read.problems.length > 8 && <li>and {read.problems.length - 8} more</li>}
              </ul>
            </div>
          )}
          {read.values.length > 0 ? (
            <div className="max-h-[48vh] overflow-y-auto rounded-md border">
              <table className="w-full table-fixed text-sm">
                <thead className="sticky top-0 bg-surface text-left text-xs text-muted-foreground">
                  <tr className="border-b">
                    <th className="px-3 py-1.5 font-medium">Scan</th>
                    <th className="w-28 px-3 py-1.5 text-right font-medium">Now ({unit})</th>
                    <th className="w-28 px-3 py-1.5 text-right font-medium">New ({unit})</th>
                  </tr>
                </thead>
                <tbody>
                  {read.values.map((v) => {
                    const same = v.current === v.value;
                    return (
                      <tr key={v.scan_id} className="border-b last:border-0">
                        <td className="truncate px-3 py-1" title={v.name}>
                          {v.name}
                        </td>
                        <td className="px-3 py-1 text-right font-mono text-muted-foreground tabular-nums">{v.current == null ? "none" : three.format(v.current)}</td>
                        <td className={cn("px-3 py-1 text-right font-mono tabular-nums", same ? "text-muted-foreground" : "font-medium")}>{three.format(v.value)}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="text-muted-foreground">Nothing in it could be matched to this batch's scans.</p>
          )}
          {!outcome && change && !failed && (
            <p className="flex items-center gap-2 text-xs text-muted-foreground">
              <Loader2 className="size-3.5 animate-spin" />
              Checking the values against the inputs' rules…
            </p>
          )}
        </div>
      )}
    </Dialog>
  );
}

const outcomeCount = (n: number) => `${n} scan${n === 1 ? "" : "s"}`;

function Step({ n }: { n: number }) {
  return <span className="grid size-5 shrink-0 place-items-center rounded-full bg-muted font-mono text-[11px] text-ink-2">{n}</span>;
}
