// Undo and redo, whether the edits are saved (and the saved versions of the
// readings), and the readings that conflict with a save made elsewhere.
import { AlertTriangle, Check, CloudOff, History, Loader2, Redo2, Undo2 } from "lucide-react";
import { useState } from "react";

import { fetchReadingsVersions, type Readings, type ReadingsVersion } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { cn } from "@/lib/utils";

import type { Conflict, EditSession } from "./editSession";
import { readingFormat, shownLabel } from "./ReadingsGrid";
import type { SaveStatus } from "./useEditing";

const count = new Intl.NumberFormat();
const when = new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
const plural = (n: number, one: string) => `${count.format(n)} ${one}${n === 1 ? "" : "s"}`;

type Props = {
  scanId: string;
  session: EditSession;
  status: SaveStatus;
  readings: Readings;
  onUndo: () => void;
  onRedo: () => void;
  onRetry: () => void;
  onResolve: (indexes: number[], keep: "mine" | "theirs") => void;
  onShow: (row: number, col: number) => void;
};

export function EditBar({ scanId, session, status, readings, onUndo, onRedo, onRetry, onResolve, onShow }: Props) {
  return (
    <div className="flex items-center gap-1">
      <Button variant="ghost" size="icon" title="Undo (Ctrl+Z)" disabled={!session.canUndo} onClick={onUndo}>
        <Undo2 />
      </Button>
      <Button variant="ghost" size="icon" title="Redo (Ctrl+Y)" disabled={!session.canRedo} onClick={onRedo}>
        <Redo2 />
      </Button>
      <Saved scanId={scanId} status={status} onRetry={onRetry} />
      {session.conflictCount > 0 && (
        <Conflicts conflicts={session.conflictList} readings={readings} onResolve={onResolve} onShow={onShow} />
      )}
    </div>
  );
}

function Saved({ scanId, status, onRetry }: { scanId: string; status: SaveStatus; onRetry: () => void }) {
  const [versions, setVersions] = useState<ReadingsVersion[] | "loading" | "failed">("loading");
  const label = {
    saved: <><Check className="text-emerald-600" />Saved{"version" in status && <span className="text-muted-foreground">· v{status.version}</span>}</>,
    unsaved: <><History className="text-muted-foreground" />{"count" in status && plural(status.count, "unsaved edit")}</>,
    saving: <><Loader2 className="animate-spin text-primary" />Saving…</>,
    retrying: <><CloudOff className="text-destructive" />Not saved · retrying</>,
    refused: <><CloudOff className="text-destructive" />Not saved</>,
  }[status.state];

  return (
    <Popover
      onOpenChange={(open) => {
        if (!open) return;
        setVersions("loading");
        fetchReadingsVersions(scanId).then(setVersions, () => setVersions("failed"));
      }}
    >
      <PopoverTrigger asChild>
        <Button variant="ghost" className="tabular-nums" title="Edits save as you go; each save is a new version">
          {label}
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-96">
        {(status.state === "retrying" || status.state === "refused") && (
          <div className="mb-3 rounded-md bg-destructive/10 p-2 text-destructive">
            <p>
              {plural(status.count, "edit")} not saved yet: {status.why}. They are kept here
              {status.state === "retrying" ? " and saving is retried." : "."}
            </p>
            <Button size="sm" variant="outline" className="mt-2" onClick={onRetry}>
              Save now
            </Button>
          </div>
        )}
        <p className="mb-2 font-medium">Saved versions of the readings</p>
        <p className="mb-2 text-xs text-muted-foreground">
          Every save keeps the readings before it, so assessments made earlier can still be explained.
        </p>
        {versions === "loading" && <p className="text-muted-foreground">Loading…</p>}
        {versions === "failed" && <p className="text-destructive">Couldn't load the versions.</p>}
        {Array.isArray(versions) && (
          <ol className="max-h-64 overflow-auto tabular-nums">
            {[...versions].reverse().map((v, i) => (
              <li key={v.number} className="flex items-baseline gap-2 border-b py-1 last:border-0">
                <span className="w-8 font-medium">v{v.number}</span>
                <span className="whitespace-nowrap text-muted-foreground">{when.format(new Date(v.saved_at))}</span>
                <span className="ml-auto whitespace-nowrap text-muted-foreground">
                  {v.number === 1
                    ? "as imported"
                    : v.compression
                      ? `compressed ${v.compression.from_cols} → ${v.compression.to_cols}`
                      : plural(v.changed, "reading")}
                </span>
                {i === 0 && <span className="rounded bg-accent px-1 text-xs text-accent-foreground">current</span>}
              </li>
            ))}
          </ol>
        )}
      </PopoverContent>
    </Popover>
  );
}

function Conflicts(props: {
  conflicts: Conflict[];
  readings: Readings;
  onResolve: (indexes: number[], keep: "mine" | "theirs") => void;
  onShow: (row: number, col: number) => void;
}) {
  const { conflicts, readings, onResolve, onShow } = props;
  const all = conflicts.map((c) => c.index);
  const shown = (v: number) => (Number.isNaN(v) ? "no reading" : readingFormat.format(v));
  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button variant="outline" className="border-destructive/50 text-destructive">
          <AlertTriangle />
          {plural(conflicts.length, "conflict")}
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-[26rem]">
        <p className="mb-1 font-medium">Saved elsewhere while you edited them</p>
        <p className="mb-2 text-xs text-muted-foreground">
          These readings were changed and saved somewhere else (another window) too. Your values are kept and shown,
          but not saved until you choose.
        </p>
        <div className="max-h-64 overflow-auto">
          <table className="w-full tabular-nums">
            <thead className="text-left text-xs text-muted-foreground">
              <tr>
                <th className="py-1 font-medium">Position</th>
                <th className="py-1 font-medium">Column</th>
                <th className="py-1 text-right font-medium">Yours</th>
                <th className="py-1 text-right font-medium">Saved</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {conflicts.map((c) => {
                const row = Math.floor(c.index / readings.nCols);
                const col = c.index % readings.nCols;
                return (
                  <tr key={c.index} className="border-t">
                    <td className="py-1">
                      <button className="underline-offset-2 hover:underline" onClick={() => onShow(row, col)}>
                        {shownLabel(readings.rowLabels[row] ?? "")}
                      </button>
                    </td>
                    <td className="py-1">{shownLabel(readings.columnLabels[col] ?? "")}</td>
                    <td className="py-1 text-right font-medium">{shown(c.yours)}</td>
                    <td className="py-1 text-right">{shown(c.theirs)}</td>
                    <td className="py-1 pl-2 text-right whitespace-nowrap">
                      <Button size="sm" variant="ghost" onClick={() => onResolve([c.index], "mine")}>
                        Keep mine
                      </Button>
                      <Button size="sm" variant="ghost" onClick={() => onResolve([c.index], "theirs")}>
                        Use saved
                      </Button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <div className={cn("mt-3 flex justify-end gap-2", conflicts.length < 2 && "hidden")}>
          <Button size="sm" variant="outline" onClick={() => onResolve(all, "theirs")}>
            Use all saved
          </Button>
          <Button size="sm" onClick={() => onResolve(all, "mine")}>
            Keep all mine
          </Button>
        </div>
      </PopoverContent>
    </Popover>
  );
}
