// Importing a joint list (the MATLAB original's spreadsheet: sheet "input",
// rows from 6, Joint #, Weld ID, a, 2c, p, Type, Zone) as a new flaw batch.
// The file, a fatigue preset for every input but the crack (or v2's defaults),
// and a histogram source and water depth (each flaw takes its row's zone).
// Before anything is made, the dialog shows the flaws it would make and every
// row refused, with why; then Import makes the flaw batch of the rest.
import { FileSpreadsheet, Loader2, Plus, Upload } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import {
  fetchFatiguePresets, fetchHistogramSources, fetchSourceDepths, importJointList, previewJointList,
  type FatiguePreset, type FlawBatch, type HistogramSource, type JointListPreview, type SourceDepth,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

import { AddSource } from "../flaws/HistogramPanel";
import { batchNameOf } from "./flawBatch";
import { LOCATION_LABEL } from "../flaws/flawText";
import { errorText } from "@/lib/errors";
import { plural } from "@/lib/format";
import { useApi } from "@/lib/use-api";

const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
const mm = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });
const select = "h-8 w-full rounded-md border border-input bg-surface px-2 text-sm";
const NO_PRESETS: FatiguePreset[] = [];

export function ImportJointList({ onClose, onImported }: { onClose: () => void; onImported: (batch: FlawBatch, text: string) => void }) {
  const [file, setFile] = useState<File | null>(null);
  const presetList = useApi(fetchFatiguePresets);
  const presets = presetList.state === "ready" ? presetList.value : NO_PRESETS;
  const [presetId, setPresetId] = useState("");
  const [sources, setSources] = useState<HistogramSource[] | null>(null);
  const [sourceId, setSourceId] = useState("");
  const [depths, setDepths] = useState<SourceDepth[] | null>(null);
  const [depth, setDepth] = useState("");
  const [name, setName] = useState("");
  const [adding, setAdding] = useState(false);
  const [preview, setPreview] = useState<JointListPreview | "reading" | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const picker = useRef<HTMLInputElement>(null);

  // Kept by hand rather than on useApi: a source added here joins the list
  useEffect(() => {
    let current = true;
    fetchHistogramSources().then((list) => {
      if (!current) return;
      setSources(list);
      if (list.length === 1) setSourceId(list[0]!.id);
    }, (e: unknown) => current && setProblem(errorText(e)));
    return () => {
      current = false;
    };
  }, []);

  // A preset with a water depth suggests it
  useEffect(() => {
    const p = presets.find((x) => x.id === presetId);
    if (p?.water_depth_ft) setDepth(String(p.water_depth_ft));
  }, [presetId, presets]);

  useEffect(() => {
    setDepths(null);
    if (!sourceId) return;
    let current = true;
    fetchSourceDepths(sourceId).then(
      (list) => {
        if (!current) return;
        setDepths(list);
        setDepth((d) => (list.some((x) => String(x.water_depth_ft) === d) ? d : list.length === 1 ? String(list[0]!.water_depth_ft) : ""));
      },
      (e: unknown) => current && setProblem(`The source couldn't be read: ${errorText(e)}`),
    );
    return () => {
      current = false;
    };
  }, [sourceId]);

  // What it would make, read again whenever the file or a choice changes
  const ask = file && sourceId && depth ? { file, sourceId, waterDepthFt: Number(depth), presetId: presetId || null } : null;
  useEffect(() => {
    setPreview(null);
    setProblem(null);
    if (!ask) return;
    let current = true;
    setPreview("reading");
    previewJointList(ask).then(
      (p) => current && setPreview(p),
      (e: unknown) => {
        if (!current) return;
        setPreview(null);
        setProblem(errorText(e));
      },
    );
    return () => {
      current = false;
    };
  }, [file, sourceId, depth, presetId]);   // eslint-disable-line react-hooks/exhaustive-deps

  async function make() {
    if (!ask) return;
    setBusy(true);
    try {
      const made = await importJointList(ask, name.trim() || batchNameOf(ask.file.name));
      onImported(made.batch, `${plural(made.flaws, "flaw")} made from ${ask.file.name}${made.refused.length ? `; ${plural(made.refused.length, "row")} left out` : ""}.`);
    } catch (e) {
      setProblem(errorText(e));
      setBusy(false);
    }
  }

  const ready = preview && preview !== "reading" ? preview : null;
  return (
    <Dialog
      title="Import a joint list"
      onClose={onClose}
      closable={!busy}
      className="max-w-3xl"
      footer={
        <>
          <span className="mr-auto text-xs text-muted-foreground">
            {ready
              ? `${plural(ready.flaws.length, "flaw")} to make${ready.refused.length ? `; ${plural(ready.refused.length, "row")} left out` : ""}`
              : "Choose the file, the source and its depth to see what it would make."}
          </span>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button onClick={() => void make()} disabled={busy || !ready || ready.flaws.length === 0}>
            {busy ? <Loader2 className="animate-spin" /> : <Upload />}
            {ready ? `Make the flaw batch of ${plural(ready.flaws.length, "flaw")}` : "Make the flaw batch"}
          </Button>
        </>
      }
    >
      <div className="flex flex-col gap-3">
        <div className="flex items-center gap-2">
          <Button variant="outline" onClick={() => picker.current?.click()}>
            <FileSpreadsheet />
            {file ? "Another file…" : "Choose the file…"}
          </Button>
          <span className="min-w-0 truncate text-sm">{file ? file.name : <span className="text-muted-foreground">A workbook (.xlsx, .xls) with an "input" sheet in the MATLAB layout</span>}</span>
          <input
            ref={picker}
            type="file"
            accept=".xlsx,.xls"
            hidden
            onChange={(e) => {
              const chosen = e.target.files?.[0];
              if (chosen) {
                setFile(chosen);
                setName(batchNameOf(chosen.name));
              }
              e.target.value = "";
            }}
          />
        </div>
        <div className="grid gap-3 md:grid-cols-2">
          <label className="flex flex-col gap-1">
            <span className="text-xs text-muted-foreground">Inputs other than the crack, from</span>
            <select className={select} value={presetId} onChange={(e) => setPresetId(e.target.value)}>
              <option value="">v2's defaults</option>
              {[...presets]
                .sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }))
                .map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
            </select>
          </label>
          <label className="flex flex-col gap-1">
            <span className="text-xs text-muted-foreground">Flaw batch name</span>
            <Input value={name} maxLength={200} onChange={(e) => setName(e.target.value)} placeholder="From the file's name" />
          </label>
          <label className="flex flex-col gap-1">
            <span className="text-xs text-muted-foreground">Histogram source</span>
            <div className="flex gap-2">
              <select className={select} value={sourceId} onChange={(e) => setSourceId(e.target.value)} disabled={!sources?.length}>
                <option value="" disabled>
                  {sources === null ? "Loading…" : sources.length ? "Choose…" : "None added on this machine yet"}
                </option>
                {sources?.map((s) => (
                  <option key={s.id} value={s.id} title={s.folder}>
                    {s.name}
                  </option>
                ))}
              </select>
              <Button variant="outline" onClick={() => setAdding(true)} title="Add a folder of histogram files under a name">
                <Plus />
                Add…
              </Button>
            </div>
          </label>
          <label className="flex flex-col gap-1">
            <span className="text-xs text-muted-foreground">Water depth (each flaw takes its row's zone)</span>
            <select className={select} value={depth} onChange={(e) => setDepth(e.target.value)} disabled={!depths?.length}>
              <option value="" disabled>
                {!sourceId ? "Choose a source first" : depths === null ? "Reading the folder…" : depths.length ? "Choose…" : "None offered"}
              </option>
              {depths?.map((d) => (
                <option key={d.water_depth_ft} value={String(d.water_depth_ft)}>
                  {depthFormat.format(d.water_depth_ft)} ft (zones {d.zones.join(", ")})
                </option>
              ))}
            </select>
          </label>
        </div>

        {problem && <p className="text-sm text-destructive">{problem}</p>}
        {preview === "reading" && (
          <p className="flex items-center gap-2 text-sm text-muted-foreground">
            <Loader2 className="size-4 animate-spin" />
            Reading the joint list…
          </p>
        )}
        {ready && (
          <>
            {ready.refused.length > 0 && (
              <section className="rounded-md border border-destructive/30 bg-destructive/5 px-3 py-2">
                <h3 className="mb-1 text-xs font-semibold text-destructive">
                  {plural(ready.refused.length, "row")} can't be {ready.refused.length === 1 ? "a flaw" : "flaws"} and will be left out
                </h3>
                <ul className="max-h-32 overflow-auto text-sm">
                  {ready.refused.map((r) => (
                    <li key={r.row} className="flex gap-2">
                      <span className="shrink-0 text-muted-foreground tabular-nums">Row {r.row}</span>
                      <span className="shrink-0 font-medium">{r.name ?? ""}</span>
                      <span className="min-w-0">{r.why}</span>
                    </li>
                  ))}
                </ul>
              </section>
            )}
            {ready.notes.map((n) => (
              <p key={n} className="text-xs text-muted-foreground">
                {n}
              </p>
            ))}
            <div className="max-h-64 overflow-auto rounded-md border">
              <table className="w-full text-sm">
                <thead className="sticky top-0 bg-surface text-left text-xs text-muted-foreground">
                  <tr className="border-b">
                    <th className="px-2 py-1 font-medium">Row</th>
                    <th className="px-2 py-1 font-medium">Joint</th>
                    <th className="px-2 py-1 font-medium">Weld</th>
                    <th className="px-2 py-1 font-medium">Location</th>
                    <th className="px-2 py-1 text-right font-medium">a</th>
                    <th className="px-2 py-1 text-right font-medium">2c</th>
                    <th className="px-2 py-1 text-right font-medium">p</th>
                    <th className="px-2 py-1 font-medium">Zone</th>
                  </tr>
                </thead>
                <tbody>
                  {ready.flaws.map((f) => (
                    <tr key={f.row} className="border-b last:border-0">
                      <td className="px-2 py-0.5 text-muted-foreground tabular-nums">{f.row}</td>
                      <td className="max-w-48 truncate px-2 py-0.5" title={f.name}>
                        {f.name}
                      </td>
                      <td className="px-2 py-0.5">{f.weld_type}</td>
                      <td className="px-2 py-0.5">{LOCATION_LABEL[f.crack_location] ?? f.crack_location}</td>
                      <td className="px-2 py-0.5 text-right tabular-nums">{mm.format(f.initial_a_mm)}</td>
                      <td className="px-2 py-0.5 text-right tabular-nums">{mm.format(f.initial_2c_mm)}</td>
                      <td className={cn("px-2 py-0.5 text-right tabular-nums", !f.embedment_p_mm && "text-muted-foreground")}>{mm.format(f.embedment_p_mm)}</td>
                      <td className="px-2 py-0.5">{f.zone}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="text-xs text-muted-foreground">
              Sheet "{ready.sheet}". Each flaw takes its crack from its row and every other input from{" "}
              {presetId ? presets.find((p) => p.id === presetId)?.name : "v2's defaults"}; its histogram is read once per zone and kept with it.
            </p>
          </>
        )}
      </div>
      {adding && (
        <AddSource
          onClose={() => setAdding(false)}
          onAdded={(s) => {
            setAdding(false);
            setSources((list) => [...(list ?? []), s].sort((a, b) => a.name.localeCompare(b.name)));
            setSourceId(s.id);
          }}
        />
      )}
    </Dialog>
  );
}
