// Opening a .flaw (M8 slice 10): the package dialog once a .flaw is checked.
// As for a .corr, it says which flaws are new and which are here already, and
// for a merge which stress histograms differ (the package's ticked to apply),
// which inputs differ (the same), what it adds and what happens to the flaw
// batch. Nothing is imported until the button is pressed; then the import
// runs in the background and the dialog says what it did.
import { AlertTriangle, Loader2 } from "lucide-react";
import { useMemo, useState } from "react";
import { useLocation } from "wouter";

import { ApiFailure, fetchFlawImport, startFlawImport, type FlawImportOrder, type FlawImportRun, type FlawPackagePreview } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";

import { flawAddsText, flawBatchChoices, flawDifferenceText, flawImportedText, flaws, histogramDifferenceText, histogramsTaken } from "./flawPackageText";
import { originText, presetText } from "./packageText";

type State =
  | { state: "ready" }
  | { state: "starting" }   // the import compares the package again first
  | { state: "importing"; run: FlawImportRun }
  | { state: "done"; run: FlawImportRun; text: string }
  | { state: "failed"; why: string };

const POLL_MS = 500;
const why = (e: unknown) => (e instanceof ApiFailure ? e.body.detail : (e as Error).message);

type Props = { receivedId: string; preview: FlawPackagePreview; onClose: () => void; onImported: () => void };

const toggled = (set: Set<string>, id: string) => {
  const next = new Set(set);
  if (next.has(id)) next.delete(id);
  else next.add(id);
  return next;
};

export function FlawImportDialog({ receivedId, preview: p, onClose, onImported }: Props) {
  const [state, setState] = useState<State>({ state: "ready" });
  const [mode, setMode] = useState<"merge" | "copy">("merge");
  const [inputs, setInputs] = useState(() => new Set(p.flaws.filter((f) => f.here && f.inputs.length).map((f) => f.flaw_id)));
  const [histograms, setHistograms] = useState(() => new Set(p.flaws.filter((f) => f.histogram_differs).map((f) => f.flaw_id)));
  const [batch, setBatch] = useState<NonNullable<FlawImportOrder["batch"]>>("keep_order");
  const [, navigate] = useLocation();

  const order: FlawImportOrder = useMemo(
    () => ({ mode, inputs_from_package: [...inputs], histograms_from_package: [...histograms], batch }),
    [mode, inputs, histograms, batch],
  );

  async function go() {
    setState({ state: "starting" });
    try {
      let run = await startFlawImport(receivedId, order);
      while (run.state === "working") {
        setState({ state: "importing", run });
        await new Promise((r) => setTimeout(r, POLL_MS));
        run = await fetchFlawImport(run.job_id);
      }
      setState({ state: "done", run, text: flawImportedText(run, p, order) });
      onImported();
    } catch (e) {
      setState({ state: "failed", why: why(e) });
    }
  }

  const working = state.state === "starting" || state.state === "importing";
  const doneRun = state.state === "done" ? state.run : null;
  const merge = mode === "merge" || p.flaws_here === 0;
  const differing = p.flaws.filter((f) => f.here && f.inputs.length);
  const histogramsDiffer = p.flaws.filter((f) => f.histogram_differs);
  const taken = histogramsTaken(p.flaws);
  const elsewhere = p.flaws.filter((f) => f.here_batch && f.here_batch.id !== p.batch?.id);
  const adds = flawAddsText(p.flaws);
  const primary = p.flaws_here === 0 ? "Import" : mode === "merge" ? "Merge" : "Import copies";
  const opened = doneRun?.batch_id ? `/flaw-batches/${doneRun.batch_id}` : doneRun?.flaw_ids.length === 1 ? `/flaws/${doneRun.flaw_ids[0]}` : null;

  return (
    <Dialog
      title={`Open ${p.filename}`}
      onClose={onClose}
      closable={!working}
      className="w-[42rem]"
      footer={
        doneRun ? (
          <>
            {opened && (
              <Button variant="outline" onClick={() => { onClose(); navigate(opened); }}>
                {doneRun.batch_id ? "Open the flaw batch" : "Open the flaw"}
              </Button>
            )}
            <Button onClick={onClose}>Close</Button>
          </>
        ) : (
          <>
            <Button variant="ghost" onClick={onClose} disabled={working}>
              {state.state === "failed" ? "Close" : "Cancel"}
            </Button>
            {state.state !== "failed" && (
              <Button onClick={() => void go()} disabled={state.state !== "ready"}>
                {working && <Loader2 className="animate-spin" />}
                {state.state === "importing" ? `Importing ${state.run.done} of ${state.run.total}` : state.state === "starting" ? "Starting…" : primary}
              </Button>
            )}
          </>
        )
      }
    >
      <fieldset disabled={state.state !== "ready"} className="flex max-h-[65vh] flex-col gap-3 overflow-auto text-sm">
        <p className="text-muted-foreground">{originText(p)}</p>
        <p>
          A fatigue package of {flaws(p.flaws.length)}
          {p.flaws_here === 0 ? ", all new here" : p.new_flaws === 0 ? ", all here already" : `: ${p.new_flaws} new here, ${p.flaws_here} here already`}
          {p.batch ? `, as the flaw batch ${p.batch.name}` : ""}.
        </p>

        {p.flaws_here > 0 && (
          <div className="flex flex-col gap-2">
            {([
              ["merge", "Merge into them", "Adds what's new to the flaws here; nothing here is overwritten but what you tick. Opening the same package again changes nothing."],
              ["copy", "Import as copies", "New flaws and a new flaw batch, unrelated to the ones here."],
            ] as const).map(([value, label, detail]) => (
              <label key={value} className="flex cursor-pointer items-start gap-2 rounded-md border px-3 py-2 has-[:checked]:border-primary has-[:checked]:bg-accent/40">
                <input type="radio" name="mode" className="mt-1" checked={mode === value} onChange={() => setMode(value)} />
                <span>
                  <span className="block font-medium">{label}</span>
                  <span className="block text-muted-foreground">{detail}</span>
                </span>
              </label>
            ))}
          </div>
        )}

        {merge && p.flaws_here > 0 && (
          <section className="flex flex-col gap-1">
            <h3 className="font-medium">Stress histograms</h3>
            {histogramsDiffer.length === 0 && taken.length === 0 && <p className="text-muted-foreground">The same on every flaw here.</p>}
            {histogramsDiffer.length > 0 && (
              <>
                <p className="text-muted-foreground">Ticked flaws take the package's histogram; the others keep this machine's.</p>
                <ul className="flex flex-col gap-2 pl-1">
                  {histogramsDiffer.map((f) => (
                    <li key={f.flaw_id}>
                      <label className="flex cursor-pointer items-start gap-2">
                        <input type="checkbox" className="mt-1" checked={histograms.has(f.flaw_id)} onChange={() => setHistograms(toggled(histograms, f.flaw_id))} />
                        <span>
                          <span className="block">{f.name}</span>
                          <span className="block text-muted-foreground">{histogramDifferenceText(f)}</span>
                        </span>
                      </label>
                    </li>
                  ))}
                </ul>
              </>
            )}
            {taken.length > 0 && <p>{taken.map((f) => f.name).join(", ")}: no histogram here; {taken.length === 1 ? "takes" : "take"} the package's.</p>}
            {adds && <p className="text-muted-foreground">{adds}.</p>}
          </section>
        )}

        {merge && differing.length > 0 && (
          <section className="flex flex-col gap-1">
            <h3 className="font-medium">Inputs that differ</h3>
            <p className="text-muted-foreground">Ticked flaws take the package's inputs; the others keep this machine's.</p>
            <ul className="flex flex-col gap-2 pl-1">
              {differing.map((f) => (
                <li key={f.flaw_id}>
                  <label className="flex cursor-pointer items-start gap-2">
                    <input type="checkbox" className="mt-1" checked={inputs.has(f.flaw_id)} onChange={() => setInputs(toggled(inputs, f.flaw_id))} />
                    <span>
                      <span className="block">{f.name}</span>
                      {f.inputs.map((d) => (
                        <span key={d.name} className="block text-muted-foreground">
                          {flawDifferenceText(d)}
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
            <h3 className="font-medium">The flaw batch {p.batch.here_name}</h3>
            {flawBatchChoices(p).map((c) => (
              <label key={c.value} className="flex cursor-pointer items-start gap-2">
                <input type="radio" name="batch" className="mt-1" checked={batch === c.value} onChange={() => setBatch(c.value)} />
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
            {batch === "as_package" && p.batch?.here ? "Moved into this flaw batch: " : "Staying in their flaw batches here: "}
            {elsewhere.map((f) => `${f.name} (${f.here_batch!.name})`).join(", ")}.
          </p>
        )}

        {!merge && (
          <p>
            Makes {flaws(p.flaws.length)}, unrelated to the ones here
            {p.batch ? `, in a new flaw batch named ${p.batch.name} (or "${p.batch.name} (copy)" if a flaw batch here has that name)` : ""}.
          </p>
        )}

        {p.presets.length > 0 && (
          <section className="flex flex-col gap-1">
            <h3 className="font-medium">Fatigue presets</h3>
            {p.presets.map((q) => (
              <p key={q.id} className="text-muted-foreground">
                {presetText(q.status, q.name, p.filename)}
              </p>
            ))}
          </section>
        )}

        {state.state === "done" && (
          <p role="status" className="rounded-md bg-accent/50 px-3 py-2 font-medium">
            {state.text}
          </p>
        )}
        {doneRun && doneRun.failures.length > 0 && (
          <ul className="flex flex-col gap-1 text-destructive">
            {doneRun.failures.map((f) => (
              <li key={f.flaw_id}>
                {f.name}: {f.error}
              </li>
            ))}
          </ul>
        )}
        {state.state === "failed" && (
          <p role="alert" className="flex items-start gap-2 text-destructive">
            <AlertTriangle className="mt-0.5 size-4 shrink-0" />
            {state.why}
          </p>
        )}
      </fieldset>
    </Dialog>
  );
}
