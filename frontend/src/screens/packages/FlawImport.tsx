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

import { flawAddsText, flawBatchChoices, flawImportedText, flawInputCells, flaws, histogramDifferenceText, histogramsTaken, settledFlaws } from "./flawPackageText";
import { DiffTable, ModeCards, PackageIcon, Section, Settled, Stats } from "./PackageParts";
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

  // What a merge of this package would do here, ticks as they stand, said beside the button
  const tickedInputs = differing.filter((f) => inputs.has(f.flaw_id));
  const inputCount = tickedInputs.reduce((n, f) => n + f.inputs.length, 0);
  const tickedHistograms = histogramsDiffer.filter((f) => histograms.has(f.flaw_id));
  const changes = [
    p.new_flaws ? `adds ${flaws(p.new_flaws)}` : null,
    inputCount ? `changes ${inputCount} input${inputCount === 1 ? "" : "s"} on ${tickedInputs.map((f) => f.name).join(", ")}` : null,
    tickedHistograms.length + taken.length ? `takes the package's histogram on ${flaws(tickedHistograms.length + taken.length)}` : null,
    adds ? adds.replace(/^Adds/, "adds") : null,
  ].filter(Boolean);
  const willDo = !merge
    ? `Adding copies makes ${flaws(p.flaws.length)}${p.batch ? " in a new flaw batch" : ""}.`
    : p.flaws_here === 0
      ? `Importing adds ${flaws(p.flaws.length)}${p.batch ? `, as the flaw batch ${p.batch.name}` : ""}.`
      : changes.length
        ? `Merging ${changes.join("; ")}.`
        : "Merging changes nothing here.";

  return (
    <Dialog
      title={p.filename}
      subtitle={`Fatigue · ${flaws(p.flaws.length)} · ${originText(p)}`}
      icon={<PackageIcon kind="fatigue" />}
      onClose={onClose}
      closable={!working}
      className="w-[46rem] max-w-[calc(100vw-2rem)]"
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
            <span className="mr-auto min-w-0 truncate text-xs text-muted-foreground" title={willDo}>
              {state.state === "failed" ? "" : willDo}
            </span>
            <Button variant="outline" onClick={onClose} disabled={working}>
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
      <fieldset disabled={state.state !== "ready"} className="flex flex-col gap-4 text-[13px]">
        <Stats
          items={[
            { n: p.flaws.length, label: p.flaws_here === 0 ? "flaws, all new here" : p.new_flaws === 0 ? "flaws, all here already" : `flaws, ${p.new_flaws} new here` },
            { n: differing.reduce((n, f) => n + f.inputs.length, 0), label: "inputs differ", warn: true },
            { n: p.flaws.filter((f) => f.here).reduce((n, f) => n + f.assessments_to_add, 0), label: "answers to add" },
            { n: histogramsDiffer.length, label: "histograms differ", warn: true },
          ]}
        />

        {p.flaws_here > 0 && (
          <ModeCards
            mode={mode}
            onMode={setMode}
            merge="Same flaws, updated where you tick below. Nothing here is removed."
            copy={`New flaws${p.batch ? ` in a new flaw batch, "${p.batch.name} (copy)" if the name is taken` : ""}. Nothing here changes.`}
          />
        )}

        {merge && differing.length > 0 && (
          <Section title="Inputs that differ · ticked ones take the package's value">
            <DiffTable
              item="Flaw"
              rows={differing.map((f) => ({ id: f.flaw_id, name: f.name, cells: f.inputs.map(flawInputCells) }))}
              ticked={inputs}
              onToggle={(id) => setInputs(toggled(inputs, id))}
            />
          </Section>
        )}

        {merge && (histogramsDiffer.length > 0 || taken.length > 0) && (
          <Section title="Stress histograms that differ · ticked ones take the package's">
            {histogramsDiffer.map((f) => (
              <label key={f.flaw_id} className="flex cursor-pointer items-start gap-2">
                <input type="checkbox" className="mt-0.5 accent-link" checked={histograms.has(f.flaw_id)} onChange={() => setHistograms(toggled(histograms, f.flaw_id))} />
                <span>
                  <span className="font-medium">{f.name}</span> <span className="text-muted-foreground">{histogramDifferenceText(f)}</span>
                </span>
              </label>
            ))}
            {taken.length > 0 && <p className="text-muted-foreground">{taken.map((f) => f.name).join(", ")}: no histogram here; {taken.length === 1 ? "takes" : "take"} the package's.</p>}
          </Section>
        )}

        {merge && p.batch?.here && (p.batch.missing_here > 0 || p.batch.only_here > 0 || p.batch.order_differs) && (
          <Section title={`The flaw batch ${p.batch.here_name}`}>
            {flawBatchChoices(p).map((c) => (
              <label key={c.value} className="flex cursor-pointer items-start gap-2">
                <input type="radio" name="batch" className="mt-0.5 accent-foreground" checked={batch === c.value} onChange={() => setBatch(c.value)} />
                <span>
                  <span className="font-medium">{c.label}</span> <span className="text-muted-foreground">{c.detail}</span>
                </span>
              </label>
            ))}
          </Section>
        )}
        {merge && elsewhere.length > 0 && (
          <p className="text-muted-foreground">
            {batch === "as_package" && p.batch?.here ? "Moved into this flaw batch: " : "Staying in their flaw batches here: "}
            {elsewhere.map((f) => `${f.name} (${f.here_batch!.name})`).join(", ")}.
          </p>
        )}

        {merge && adds && <p className="text-muted-foreground">{adds}.</p>}
        {merge && <Settled lines={settledFlaws(p)} />}

        {p.presets.some((q) => q.status !== "here") && (
          <Section title="Fatigue presets">
            {p.presets
              .filter((q) => q.status !== "here")
              .map((q) => (
                <p key={q.id} className="text-muted-foreground">
                  {presetText(q.status, q.name, p.filename)}
                </p>
              ))}
          </Section>
        )}

        {state.state === "done" && (
          <p role="status" className="rounded-md bg-ok-soft px-3 py-2 font-medium">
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
