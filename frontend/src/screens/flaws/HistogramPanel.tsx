// A flaw's stress histogram: which it holds (depth, zone, source, bins), the
// source read again when the flaw opens and any difference said, never
// applied on its own; and choosing one: a source added on this machine under
// a name, a depth its files offer, a zone.
import { Check, CircleAlert, FolderOpen, Loader2, Plus, RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";

import {
  addHistogramSource, ApiFailure, checkHistogramSource, chooseHistogram, fetchHistogramSources, fetchSourceDepths, takeSourceHistogram,
  type FlawSheet, type HistogramSource, type SourceCheck, type SourceDepth, type StressHistogram,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { folderPicker } from "@/lib/desktop";

const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
const countFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });
const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: "medium" });
const why = (e: unknown) => (e instanceof ApiFailure ? e.body.detail : String(e));
const selectClass = "h-8 w-full rounded-md border border-input bg-surface px-2 text-sm outline-none focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/30";

const sourceOf = (h: StressHistogram) => h.source_name || h.source.split(/[\\/]/).filter(Boolean).pop() || h.source;

export function HistogramPanel({ flawId, sheet, onSheet }: { flawId: string; sheet: FlawSheet; onSheet: (next: FlawSheet) => void }) {
  const held = sheet.flaw.histogram ?? null;
  const [choosing, setChoosing] = useState(false);
  const [check, setCheck] = useState<SourceCheck | "checking" | null>(null);
  const [taking, setTaking] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);

  // The source is read again whenever the flaw opens or its histogram changes; nothing is changed by it
  useEffect(() => {
    if (!held) {
      setCheck(null);
      return;
    }
    let current = true;
    setCheck("checking");
    checkHistogramSource(flawId).then(
      (c) => current && setCheck(c),
      (e: unknown) => current && setCheck({ state: "unreachable", reason: why(e) }),
    );
    return () => {
      current = false;
    };
  }, [flawId, held?.fingerprint]);   // eslint-disable-line react-hooks/exhaustive-deps

  async function takeCurrent() {
    setTaking(true);
    setFailed(null);
    try {
      onSheet(await takeSourceHistogram(flawId));
    } catch (e) {
      setFailed(why(e));
    } finally {
      setTaking(false);
    }
  }

  return (
    <section className="rounded-lg border bg-surface px-3 py-2">
      <div className="mb-1 flex items-center gap-2">
        <h2 className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">Stress histogram</h2>
        <Button variant="outline" size="sm" className="ml-auto" onClick={() => setChoosing(true)}>
          {held ? "Change…" : "Choose…"}
        </Button>
      </div>
      {!held ? (
        <p className="py-2 text-sm text-muted-foreground">None chosen yet: the flaw can't be assessed without one.</p>
      ) : (
        <dl className="grid grid-cols-[max-content_1fr] gap-x-4 gap-y-1 py-1 text-sm">
          <dt className="text-muted-foreground">Water depth</dt>
          <dd className="tabular-nums">{depthFormat.format(held.water_depth_ft)} ft</dd>
          <dt className="text-muted-foreground">Zone</dt>
          <dd>{held.zone}</dd>
          <dt className="text-muted-foreground">Source</dt>
          <dd className="min-w-0 truncate" title={held.source}>
            {sourceOf(held)}
          </dd>
          <dt className="text-muted-foreground">Bins</dt>
          <dd className="tabular-nums">
            {held.bins} · {countFormat.format(held.cycles_per_year)} cycles a year
          </dd>
          <dt className="text-muted-foreground">Read</dt>
          <dd>{dateFormat.format(new Date(held.captured_at))}</dd>
        </dl>
      )}
      {held && <SourceNotice check={check} taking={taking} onTake={() => void takeCurrent()} />}
      {failed && <p className="text-xs text-destructive">Not changed: {failed}</p>}
      {choosing && <ChooseHistogram flawId={flawId} held={held} onClose={() => setChoosing(false)} onChosen={(next) => (onSheet(next), setChoosing(false))} />}
    </section>
  );
}

function SourceNotice({ check, taking, onTake }: { check: SourceCheck | "checking" | null; taking: boolean; onTake: () => void }) {
  if (check === null) return null;
  if (check === "checking") {
    return (
      <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
        <Loader2 className="size-3.5 animate-spin" />
        Reading its source again…
      </p>
    );
  }
  if (check.state === "same") {
    return (
      <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
        <Check className="size-3.5 text-emerald-600" />
        Its source still gives these bins
      </p>
    );
  }
  if (check.state === "unreachable") {
    return (
      <p className="flex items-start gap-1.5 text-xs text-muted-foreground" title={check.reason ?? undefined}>
        <CircleAlert className="mt-px size-3.5 shrink-0" />
        <span>Its source couldn't be read{check.reason ? `: ${check.reason}` : ""}. The flaw keeps the bins it holds.</span>
      </p>
    );
  }
  if (check.state !== "differs") return null;
  const now = check.source_histogram;
  return (
    <div role="status" className="mt-1 flex flex-col gap-2 rounded-md bg-warning px-2.5 py-2 text-xs text-warning-foreground">
      <p>
        Its source now gives other bins for this depth and zone
        {now ? ` (${now.bins} bins, ${countFormat.format(now.cycles_per_year)} cycles a year)` : ""}. The flaw keeps the ones it holds until
        you take these.
      </p>
      <Button size="sm" variant="outline" className="self-start" disabled={taking} onClick={onTake}>
        {taking ? <Loader2 className="animate-spin" /> : <RefreshCw />}
        Use the source's current histogram
      </Button>
    </div>
  );
}

type Props = { flawId: string; held: StressHistogram | null; onClose: () => void; onChosen: (next: FlawSheet) => void };

function ChooseHistogram({ flawId, held, onClose, onChosen }: Props) {
  const [sources, setSources] = useState<HistogramSource[] | null>(null);
  const [sourceId, setSourceId] = useState("");
  const [depths, setDepths] = useState<SourceDepth[] | "loading" | null>(null);
  const [depth, setDepth] = useState("");
  const [zone, setZone] = useState("");
  const [adding, setAdding] = useState(false);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);

  useEffect(() => {
    fetchHistogramSources().then(
      (list) => {
        setSources(list);
        const mine = held && list.find((s) => s.name === held.source_name || s.folder === held.source);
        setSourceId(mine?.id ?? list[0]?.id ?? "");
      },
      (e: unknown) => setFailed(why(e)),
    );
  }, []);   // eslint-disable-line react-hooks/exhaustive-deps

  // A source's depths are read from its folder when it is chosen
  useEffect(() => {
    if (!sourceId) return setDepths(null);
    let current = true;
    setDepths("loading");
    setFailed(null);
    fetchSourceDepths(sourceId).then(
      (list) => {
        if (!current) return;
        setDepths(list);
        const same = held && list.find((d) => d.water_depth_ft === held.water_depth_ft);
        setDepth(same ? String(same.water_depth_ft) : list.length === 1 ? String(list[0]!.water_depth_ft) : "");
      },
      (e: unknown) => {
        if (!current) return;
        setDepths(null);
        setFailed(`The source couldn't be read: ${why(e)}`);
      },
    );
    return () => {
      current = false;
    };
  }, [sourceId]);   // eslint-disable-line react-hooks/exhaustive-deps

  const offered = Array.isArray(depths) ? depths : [];
  const zones = offered.find((d) => String(d.water_depth_ft) === depth)?.zones ?? [];
  useEffect(() => {
    setZone((z) => (zones.includes(z) ? z : held && zones.includes(held.zone) ? held.zone : zones.length === 1 ? zones[0]! : ""));
  }, [depth, depths]);   // eslint-disable-line react-hooks/exhaustive-deps

  async function choose() {
    setBusy(true);
    setFailed(null);
    try {
      onChosen(await chooseHistogram(flawId, { source_id: sourceId, water_depth_ft: Number(depth), zone: zone as "A" }));
    } catch (e) {
      setFailed(why(e));
      setBusy(false);
    }
  }

  return (
    <Dialog
      title="Choose the stress histogram"
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button onClick={() => void choose()} disabled={busy || !sourceId || !depth || !zone}>
            {busy && <Loader2 className="animate-spin" />}
            Use it
          </Button>
        </>
      }
    >
      <div className="flex flex-col gap-3">
        <label className="flex flex-col gap-1">
          <span className="text-xs text-muted-foreground">Source</span>
          <div className="flex gap-2">
            <select className={selectClass} value={sourceId} onChange={(e) => setSourceId(e.target.value)} disabled={!sources?.length}>
              {sources === null && <option value="">Loading…</option>}
              {sources?.length === 0 && <option value="">None added on this machine yet</option>}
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
          {sources?.find((s) => s.id === sourceId) && (
            <span className="truncate text-xs text-muted-foreground" title={sources.find((s) => s.id === sourceId)!.folder}>
              {sources.find((s) => s.id === sourceId)!.folder}
            </span>
          )}
        </label>
        <div className="grid grid-cols-2 gap-3">
          <label className="flex flex-col gap-1">
            <span className="text-xs text-muted-foreground">Water depth</span>
            <select className={selectClass} value={depth} onChange={(e) => setDepth(e.target.value)} disabled={!offered.length}>
              <option value="" disabled>
                {depths === "loading" ? "Reading the folder…" : offered.length ? "Choose…" : "None offered"}
              </option>
              {offered.map((d) => (
                <option key={d.water_depth_ft} value={String(d.water_depth_ft)}>
                  {depthFormat.format(d.water_depth_ft)} ft
                </option>
              ))}
            </select>
          </label>
          <label className="flex flex-col gap-1">
            <span className="text-xs text-muted-foreground">Zone</span>
            <select className={selectClass} value={zone} onChange={(e) => setZone(e.target.value)} disabled={!zones.length}>
              <option value="" disabled>
                {zones.length ? "Choose…" : "–"}
              </option>
              {zones.map((z) => (
                <option key={z} value={z}>
                  Zone {z}
                </option>
              ))}
            </select>
          </label>
        </div>
        <p className="text-xs text-muted-foreground">The bins are read now and kept with the flaw; the source is only read again to say if it has changed.</p>
        {failed && <p className="text-sm text-destructive">{failed}</p>}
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

/** A folder of histogram files, added once on this machine under a name. */
export function AddSource({ onClose, onAdded }: { onClose: () => void; onAdded: (s: HistogramSource) => void }) {
  const [folder, setFolder] = useState("");
  const [name, setName] = useState("");
  const [named, setNamed] = useState(false);   // typed by hand: a new folder doesn't rename it
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<string | null>(null);
  const browse = folderPicker();

  function takeFolder(path: string) {
    setFolder(path);
    if (!named) setName(path.split(/[\\/]/).filter(Boolean).pop() ?? "");
  }

  async function add() {
    setBusy(true);
    setFailed(null);
    try {
      onAdded(await addHistogramSource(name.trim(), folder.trim()));
    } catch (e) {
      setFailed(why(e));
      setBusy(false);
    }
  }

  return (
    <Dialog
      title="Add a histogram source"
      onClose={onClose}
      closable={!busy}
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button form="add-source" type="submit" disabled={busy || !name.trim() || !folder.trim()}>
            Add it
          </Button>
        </>
      }
    >
      <form
        id="add-source"
        className="flex flex-col gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          void add();
        }}
      >
        <label className="flex flex-col gap-1">
          <span className="text-xs text-muted-foreground">Folder</span>
          <div className="flex gap-2">
            <Input
              autoFocus={!browse}
              value={folder}
              placeholder={browse ? "Browse, or paste its path" : "Paste the folder's path"}
              onChange={(e) => takeFolder(e.target.value)}
            />
            {browse && (
              <Button
                type="button"
                variant="outline"
                onClick={() => void browse().then((path) => path && takeFolder(path), (e: unknown) => setFailed(why(e)))}
              >
                <FolderOpen />
                Browse…
              </Button>
            )}
          </div>
          <span className="text-xs text-muted-foreground">The folder holding the VIV and wave-motion histogram files.</span>
        </label>
        <label className="flex flex-col gap-1">
          <span className="text-xs text-muted-foreground">Name</span>
          <Input
            value={name}
            maxLength={200}
            onChange={(e) => {
              setName(e.target.value);
              setNamed(true);
            }}
          />
        </label>
        {failed && <p className="text-sm text-destructive">Not added: {failed}</p>}
      </form>
    </Dialog>
  );
}
