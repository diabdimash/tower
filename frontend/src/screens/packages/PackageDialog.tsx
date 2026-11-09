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
import { addsText, batchChoices, differenceText, importedText, originText, presetText, readingsCounts, scans } from "./packageText";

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
  const title = preview ? `Open ${preview.filename}` : "Open a package";
  const busy = state.state === "sending" || state.state === "checking" || state.state === "importing";
  const doneRun = state.state === "done" ? state.run : null;
  const primary = here === 0 ? "Import" : mode === "merge" ? "Merge" : "Import copies";

  return (
    <Dialog
      title={title}
      onClose={onClose}
      closable={state.state !== "importing" && state.state !== "starting"}
      className="w-[42rem]"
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
            <Button variant="ghost" onClick={onClose} disabled={state.state === "importing" || state.state === "starting"}>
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
      <div className="flex max-h-[65vh] flex-col gap-3 overflow-auto text-sm">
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
          <p role="status" className="rounded-md bg-accent/50 px-3 py-2 font-medium">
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
  return (
    <fieldset disabled={frozen} className="flex flex-col gap-3">
      <p className="text-muted-foreground">{originText(p)}</p>
      <p>
        {scans(p.scans.length)}
        {p.scans_here === 0 ? ", all new here" : p.new_scans === 0 ? ", all here already" : `: ${p.new_scans} new here, ${p.scans_here} here already`}
        {p.batch ? `, as the batch ${p.batch.name}` : ""}.
      </p>

      {p.scans_here > 0 && (
        <div className="flex flex-col gap-2">
          {([
            ["merge", "Merge into them", "Adds what's new to the scans here; nothing here is overwritten. Sending the same package again changes nothing."],
            ["copy", "Import as copies", "New scans and a new batch, unrelated to the ones here."],
          ] as const).map(([value, label, detail]) => (
            <label key={value} className="flex cursor-pointer items-start gap-2 rounded-md border px-3 py-2 has-[:checked]:border-primary has-[:checked]:bg-accent/40">
              <input type="radio" name="mode" className="mt-1" checked={mode === value} onChange={() => onMode(value)} />
              <span>
                <span className="block font-medium">{label}</span>
                <span className="block text-muted-foreground">{detail}</span>
              </span>
            </label>
          ))}
        </div>
      )}

      {merge && p.scans_here > 0 && (
        <section className="flex flex-col gap-1">
          <h3 className="font-medium">Readings</h3>
          {counts.theirs > 0 && <p>{scans(counts.theirs)}: newer in the package; they become current here.</p>}
          {counts.ours > 0 && <p>{scans(counts.ours)}: newer here; kept.</p>}
          {counts.same > 0 && <p className="text-muted-foreground">{scans(counts.same)}: the same.</p>}
          {counts.both.length > 0 && (
            <>
              <p>{scans(counts.both.length)}: changed on both sides. This machine's stay current unless ticked; the other is kept as a version either way.</p>
              <ul className="flex flex-col gap-1 pl-1">
                {counts.both.map((s) => (
                  <li key={s.scan_id}>
                    <label className="flex cursor-pointer items-center gap-2">
                      <input type="checkbox" checked={current.has(s.scan_id)} onChange={() => onCurrent(toggled(current, s.scan_id))} />
                      Make the package's current: {s.name}
                    </label>
                  </li>
                ))}
              </ul>
            </>
          )}
          {adds && <p className="text-muted-foreground">{adds}.</p>}
        </section>
      )}

      {merge && differing.length > 0 && (
        <section className="flex flex-col gap-1">
          <h3 className="font-medium">Inputs that differ</h3>
          <p className="text-muted-foreground">Ticked scans take the package's inputs; the others keep this machine's.</p>
          <ul className="flex flex-col gap-2 pl-1">
            {differing.map((s) => (
              <li key={s.scan_id}>
                <label className="flex cursor-pointer items-start gap-2">
                  <input type="checkbox" className="mt-1" checked={inputs.has(s.scan_id)} onChange={() => onInputs(toggled(inputs, s.scan_id))} />
                  <span>
                    <span className="block">{s.name}</span>
                    {s.inputs.map((d) => (
                      <span key={d.name} className="block text-muted-foreground">
                        {differenceText(d)}
                      </span>
                    ))}
                  </span>
                </label>
              </li>
            ))}
          </ul>
        </section>
      )}

      {merge && p.batch?.here && (p.batch.missing_here > 0 || p.batch.only_here > 0 || p.batch.order_differs) && (
        <section className="flex flex-col gap-1">
          <h3 className="font-medium">The batch {p.batch.here_name}</h3>
          {batchChoices(p).map((c) => (
            <label key={c.value} className="flex cursor-pointer items-start gap-2">
              <input type="radio" name="batch" className="mt-1" checked={batch === c.value} onChange={() => onBatch(c.value)} />
              <span>
                <span className="block">{c.label}</span>
                <span className="block text-muted-foreground">{c.detail}</span>
              </span>
            </label>
          ))}
        </section>
      )}
      {merge && elsewhere.length > 0 && (
        <p className="text-muted-foreground">
          {batch === "as_package" && p.batch?.here ? "Moved into this batch: " : "Staying in their batches here: "}
          {elsewhere.map((s) => `${s.name} (${s.here_batch!.name})`).join(", ")}.
        </p>
      )}

      {!merge && (
        <p>
          Makes {scans(p.scans.length)}, unrelated to the ones here
          {p.batch ? `, in a new batch named ${p.batch.name} (or "${p.batch.name} (copy)" if a batch here has that name)` : ""}.
        </p>
      )}

      {noted.length > 0 && (
        <details className="rounded-md border px-3 py-2">
          <summary className="cursor-pointer">Notes from reading v1's package ({scans(noted.length)})</summary>
          <ul className="mt-1 flex max-h-48 flex-col gap-1 overflow-auto text-muted-foreground">
            {noted.map((s) => (
              <li key={s.scan_id}>
                <span className="text-foreground">{s.name}</span>: {s.notes.join("; ")}
              </li>
            ))}
          </ul>
        </details>
      )}

      {p.presets.length > 0 && (
        <section className="flex flex-col gap-1">
          <h3 className="font-medium">Presets</h3>
          {p.presets.map((q) => (
            <p key={q.id} className="text-muted-foreground">
              {presetText(q.status, q.name, p.filename)}
            </p>
          ))}
        </section>
      )}
    </fieldset>
  );
}
