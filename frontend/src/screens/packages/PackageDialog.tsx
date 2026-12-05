// Opening a .corr package (M7 slice 6, ADR 0009). The package is sent and
// checked, then the dialog says what importing it would do here: which scans
// are new and which are here already, and - for a merge - how their readings
// stand, which inputs differ (the package's ticked to apply), which readings
// changed on both sides (this machine's kept unless the package's are ticked),
// and what happens to the batch. Nothing is imported until the button is
// pressed; then the import runs in the background and the dialog says what it did.
// A .flaw is sent and checked the same way, then shown by FlawImportDialog.
import { AlertTriangle, Loader2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { useLocation } from "wouter";

import {
  ApiFailure, fetchImport, fetchReceived, receivePackage, startImport,
  type FlawPackagePreview, type ImportOrder, type ImportRun, type PackagePreview,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import type { PackageToOpen } from "@/lib/openPackage";

import { FlawImportDialog } from "./FlawImport";
import { addsText, batchChoices, importedText, inputCells, originText, presetText, readingsCounts, scans, settledScans } from "./packageText";
import { DiffTable, ModeCards, PackageIcon, Section, Settled, Stats } from "./PackageParts";

type State =
  | { state: "sending" }
  | { state: "checking"; progress?: number | null; stage?: string | null }
  | { state: "failed"; why: string }
  | { state: "ready"; receivedId: string; preview: PackagePreview }
  | { state: "flaw"; receivedId: string; flawPreview: FlawPackagePreview }   // a .flaw: FlawImportDialog takes it from here
  | { state: "starting"; receivedId: string; preview: PackagePreview }   // the import compares the package again first
  | { state: "importing"; receivedId: string; preview: PackagePreview; run: ImportRun }
  | { state: "done"; preview: PackagePreview; run: ImportRun; text: string };

const POLL_MS = 500;
const why = (e: unknown) => (e instanceof ApiFailure ? e.body.detail : (e as Error).message);
const wait = () => new Promise((r) => setTimeout(r, POLL_MS));

type Props = { what: PackageToOpen; onClose: () => void; onImported: () => void };

export function PackageDialog({ what, onClose, onImported }: Props) {
  const [state, setState] = useState<State>({ state: "file" in what ? "sending" : "checking" });
  const [mode, setMode] = useState<"merge" | "copy">("merge");
  const [inputs, setInputs] = useState<Set<string> | null>(null);   // null until the preview is in: then every scan whose inputs differ
  const [current, setCurrent] = useState<Set<string>>(new Set());
  const [batch, setBatch] = useState<NonNullable<ImportOrder["batch"]>>("keep_order");
  const [, navigate] = useLocation();

  useEffect(() => {
    let live = true;
    (async () => {
      try {
        let received = "file" in what ? await receivePackage(what.file) : await fetchReceived(what.receivedId);
        while (live && received.state === "working") {
          setState({ state: "checking", progress: received.progress, stage: received.stage });
          await wait();
          received = await fetchReceived(received.id);
        }
        if (!live) return;
        if (received.state === "ready" && received.kind === "flaw" && received.flaw_preview) setState({ state: "flaw", receivedId: received.id, flawPreview: received.flaw_preview });
        else if (received.state === "failed" || !received.preview) setState({ state: "failed", why: received.error ?? "the package couldn't be opened" });
        else {
          setInputs(new Set(received.preview.scans.filter((s) => s.inputs.length).map((s) => s.scan_id)));
          setState({ state: "ready", receivedId: received.id, preview: received.preview });
        }
      } catch (e) {
        if (live) setState({ state: "failed", why: why(e) });
      }
    })();
    return () => {
      live = false;
    };
  }, [what]);

  const order: ImportOrder = useMemo(
    () => ({ mode, inputs_from_package: inputs ? [...inputs] : null, current_from_package: [...current], batch }),
    [mode, inputs, current, batch],
  );

  async function go() {
    if (state.state !== "ready") return;
    const { receivedId, preview } = state;
    setState({ state: "starting", receivedId, preview });
    try {
      let run = await startImport(receivedId, order);
      while (run.state === "working") {
        setState({ state: "importing", receivedId, preview, run });
        await wait();
        run = await fetchImport(run.job_id);
      }
      setState({ state: "done", preview, run, text: importedText(run, preview, order) });
      onImported();
    } catch (e) {
      setState({ state: "failed", why: why(e) });
    }
  }

  if (state.state === "flaw") return <FlawImportDialog receivedId={state.receivedId} preview={state.flawPreview} onClose={onClose} onImported={onImported} />;

  const preview = "preview" in state ? state.preview : null;
  const here = preview?.scans_here ?? 0;
  const title = preview ? preview.filename : "Open a package";
  const busy = state.state === "sending" || state.state === "checking" || state.state === "importing";
  const doneRun = state.state === "done" ? state.run : null;
  const primary = here === 0 ? "Import" : mode === "merge" ? "Merge" : "Import copies";

  return (
    <Dialog
      title={title}
      subtitle={preview ? `Corrosion · ${scans(preview.scans.length)} · ${originText(preview)}` : undefined}
      icon={<PackageIcon kind="corrosion" />}
      onClose={onClose}
      closable={state.state !== "importing" && state.state !== "starting"}
      className="w-[46rem] max-w-[calc(100vw-2rem)]"
      footer={
        doneRun ? (
          <>
            {doneRun.batch_id && (
              <Button variant="outline" onClick={() => { onClose(); navigate(`/batches/${doneRun.batch_id}`); }}>
                Open the batch
              </Button>
            )}
            <Button onClick={onClose}>Close</Button>
          </>
        ) : (
          <>
            {preview && state.state !== "failed" && (
              <span className="mr-auto min-w-0 truncate text-xs text-muted-foreground" title={willDo(preview, order)}>
                {willDo(preview, order)}
              </span>
            )}
            <Button variant="outline" onClick={onClose} disabled={state.state === "importing" || state.state === "starting"}>
              {state.state === "failed" ? "Close" : "Cancel"}
            </Button>
            {state.state !== "failed" && (
              <Button onClick={() => void go()} disabled={state.state !== "ready"}>
                {(state.state === "importing" || state.state === "starting") && <Loader2 className="animate-spin" />}
                {state.state === "importing" ? `Importing ${state.run.done} of ${state.run.total}` : state.state === "starting" ? "Starting…" : primary}
              </Button>
            )}
          </>
        )
      }
    >
      <div className="flex flex-col gap-3 text-sm">
        {busy && !preview && (
          <p className="flex items-center gap-2 text-muted-foreground">
            <Loader2 className="size-4 animate-spin" />
            {state.state === "sending"
              ? "Sending the package…"
              : `${state.state === "checking" && state.stage ? state.stage : "Checking the package"}${state.state === "checking" && state.progress != null ? ` ${Math.floor(state.progress * 100)}%` : "…"}`}
          </p>
        )}
        {state.state === "failed" && (
          <p role="alert" className="flex items-start gap-2 text-destructive">
            <AlertTriangle className="mt-0.5 size-4 shrink-0" />
            {state.why}
          </p>
        )}
        {preview && (
          <Preview
            preview={preview}
            frozen={state.state !== "ready"}
            mode={mode}
            onMode={setMode}
            inputs={inputs ?? new Set()}
            onInputs={setInputs}
            current={current}
            onCurrent={setCurrent}
            batch={batch}
            onBatch={setBatch}
          />
        )}
        {state.state === "done" && (
          <p role="status" className="rounded-md bg-ok-soft px-3 py-2 font-medium">
            {state.text}
          </p>
        )}
        {doneRun && doneRun.failures.length > 0 && (
          <ul className="flex flex-col gap-1 text-destructive">
            {doneRun.failures.map((f) => (
              <li key={f.scan_id}>
                {f.name}: {f.error}
              </li>
            ))}
          </ul>
        )}
      </div>
    </Dialog>
  );
}

type PreviewProps = {
  preview: PackagePreview;
  frozen: boolean;
  mode: "merge" | "copy";
  onMode: (m: "merge" | "copy") => void;
  inputs: Set<string>;
  onInputs: (s: Set<string>) => void;
  current: Set<string>;
  onCurrent: (s: Set<string>) => void;
  batch: NonNullable<ImportOrder["batch"]>;
  onBatch: (b: NonNullable<ImportOrder["batch"]>) => void;
};

const toggled = (set: Set<string>, id: string) => {
  const next = new Set(set);
  if (next.has(id)) next.delete(id);
  else next.add(id);
  return next;
};

function Preview({ preview: p, frozen, mode, onMode, inputs, onInputs, current, onCurrent, batch, onBatch }: PreviewProps) {
  const counts = readingsCounts(p.scans);
  const differing = p.scans.filter((s) => s.here && s.inputs.length);
  const elsewhere = p.scans.filter((s) => s.here_batch && s.here_batch.id !== p.batch?.id);
  const adds = addsText(p.scans);
  const noted = p.scans.filter((s) => s.notes.length);
  const merge = mode === "merge" || p.scans_here === 0;
  const here = p.scans.filter((s) => s.here);
  return (
    <fieldset disabled={frozen} className="flex flex-col gap-4 text-[13px]">
      <Stats
        items={[
          { n: p.scans.length, label: p.scans_here === 0 ? "scans, all new here" : p.new_scans === 0 ? "scans, all here already" : `scans, ${p.new_scans} new here` },
          { n: differing.reduce((n, s) => n + s.inputs.length, 0), label: "inputs differ", warn: true },
          { n: here.reduce((n, s) => n + s.assessments_to_add, 0), label: "answers to add" },
          { n: counts.both.length, label: "readings changed on both sides", warn: true },
        ]}
      />

      {p.scans_here > 0 && (
        <ModeCards
          mode={mode}
          onMode={onMode}
          merge="Same scans, updated where you tick below. Nothing here is overwritten or removed."
          copy={`New scans${p.batch ? ` in a new batch, "${p.batch.name} (copy)" if the name is taken` : ""}. Nothing here changes.`}
        />
      )}

      {merge && p.scans_here > 0 && (counts.theirs > 0 || counts.ours > 0 || counts.both.length > 0) && (
        <Section title="Readings">
          {counts.theirs > 0 && <p>{scans(counts.theirs)}: newer in the package; they become current here.</p>}
          {counts.ours > 0 && <p>{scans(counts.ours)}: newer here; kept.</p>}
          {counts.both.length > 0 && (
            <>
              <p>{scans(counts.both.length)}: changed on both sides. This machine's stay current unless ticked; the other is kept as a version either way.</p>
              {counts.both.map((s) => (
                <label key={s.scan_id} className="flex cursor-pointer items-center gap-2">
                  <input type="checkbox" className="accent-link" checked={current.has(s.scan_id)} onChange={() => onCurrent(toggled(current, s.scan_id))} />
                  Make the package's current: <span className="font-medium">{s.name}</span>
                </label>
              ))}
            </>
          )}
        </Section>
      )}

      {merge && differing.length > 0 && (
        <Section title="Inputs that differ · ticked ones take the package's value">
          <DiffTable
            item="Scan"
            rows={differing.map((s) => ({ id: s.scan_id, name: s.name, cells: s.inputs.map(inputCells) }))}
            ticked={inputs}
            onToggle={(id) => onInputs(toggled(inputs, id))}
          />
        </Section>
      )}

      {merge && p.batch?.here && (p.batch.missing_here > 0 || p.batch.only_here > 0 || p.batch.order_differs) && (
        <Section title={`The batch ${p.batch.here_name}`}>
          {batchChoices(p).map((c) => (
            <label key={c.value} className="flex cursor-pointer items-start gap-2">
              <input type="radio" name="batch" className="mt-0.5 accent-foreground" checked={batch === c.value} onChange={() => onBatch(c.value)} />
              <span>
                <span className="font-medium">{c.label}</span> <span className="text-muted-foreground">{c.detail}</span>
              </span>
            </label>
          ))}
        </Section>
      )}
      {merge && elsewhere.length > 0 && (
        <p className="text-muted-foreground">
          {batch === "as_package" && p.batch?.here ? "Moved into this batch: " : "Staying in their batches here: "}
          {elsewhere.map((s) => `${s.name} (${s.here_batch!.name})`).join(", ")}.
        </p>
      )}

      {merge && adds && <p className="text-muted-foreground">{adds}.</p>}
      {merge && <Settled lines={settledScans(p)} />}

      {noted.length > 0 && (
        <details className="rounded-md border px-3 py-2">
          <summary className="cursor-pointer">Notes from reading v1's package ({scans(noted.length)})</summary>
          <ul className="mt-1 flex flex-col gap-1 text-muted-foreground">
            {noted.map((s) => (
              <li key={s.scan_id}>
                <span className="text-foreground">{s.name}</span>: {s.notes.join("; ")}
              </li>
            ))}
          </ul>
        </details>
      )}

      {p.presets.some((q) => q.status !== "here") && (
        <Section title="Presets">
          {p.presets
            .filter((q) => q.status !== "here")
            .map((q) => (
              <p key={q.id} className="text-muted-foreground">
                {presetText(q.status, q.name, p.filename)}
              </p>
            ))}
        </Section>
      )}
    </fieldset>
  );
}

/** What a merge would do here, ticks as they stand, said beside the button. */
function willDo(p: PackagePreview, order: ImportOrder): string {
  if (order.mode === "copy" && p.scans_here > 0) return `Adding copies makes ${scans(p.scans.length)}${p.batch ? " in a new batch" : ""}.`;
  if (p.scans_here === 0) return `Importing adds ${scans(p.scans.length)}${p.batch ? `, as the batch ${p.batch.name}` : ""}.`;
  const ticked = p.scans.filter((s) => s.here && s.inputs.length && (order.inputs_from_package ?? []).includes(s.scan_id));
  const n = ticked.reduce((k, s) => k + s.inputs.length, 0);
  const counts = readingsCounts(p.scans);
  const current = counts.theirs + counts.both.filter((s) => order.current_from_package?.includes(s.scan_id)).length;
  const parts = [
    p.new_scans ? `adds ${scans(p.new_scans)}` : null,
    n ? `changes ${n} input${n === 1 ? "" : "s"} on ${ticked.map((s) => s.name).join(", ")}` : null,
    current ? `makes the package's readings current on ${scans(current)}` : null,
    addsText(p.scans)?.replace(/^Adds/, "adds") ?? null,
  ].filter(Boolean);
  return parts.length ? `Merging ${parts.join("; ")}.` : "Merging changes nothing here.";
}
