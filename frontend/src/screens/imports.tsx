// Importing measurement files, one at a time, into the scan list or a batch:
// the files waiting, being read, added or refused (with why), and a drop zone
// covering the screen while files are dragged over it.
import { AlertCircle, CheckCircle2, Loader2, X } from "lucide-react";
import { useState, type DragEvent } from "react";

import { ApiFailure, type Scan } from "@/api/client";
import { Button } from "@/components/ui/button";
import { openPackage, splitPackages } from "@/lib/openPackage";
import { cn } from "@/lib/utils";

export const ACCEPT = ".csv,.xlsx,.xls,.corr,.flaw";   // .corr, .flaw: a package, opened in its own dialog

export type Upload = { name: string } & (
  | { state: "waiting" | "importing" }
  | { state: "added"; scan: Scan }
  | { state: "failed"; why: string }
);

/** Import files with importOne, one after another (each is a workbook read on the backend, and the list fills in order). */
export function useImports(importOne: (file: File) => Promise<Scan>, onDone: () => void) {
  const [uploads, setUploads] = useState<Upload[]>([]);
  const busy = uploads.some((u) => u.state === "waiting" || u.state === "importing");

  async function importFiles(all: File[]) {
    const { packages, others: files } = splitPackages(all);
    if (packages[0]) openPackage({ file: packages[0] });   // one package at a time
    if (files.length === 0 || busy) return;
    setUploads(files.map((f) => ({ name: f.name, state: "waiting" })));
    for (const [i, file] of files.entries()) {
      const set = (u: Upload) => setUploads((all) => all.map((x, j) => (j === i ? u : x)));
      set({ name: file.name, state: "importing" });
      try {
        set({ name: file.name, state: "added", scan: await importOne(file) });
      } catch (error) {
        set({ name: file.name, state: "failed", why: error instanceof ApiFailure ? error.body.detail : String(error) });
      }
    }
    onDone();
  }

  return { uploads, busy, importFiles, clear: () => setUploads([]) };
}

/** Handlers for a screen that takes dropped files, and whether files are over it now. */
export function useDrop(onFiles: (files: File[]) => void) {
  const [dragging, setDragging] = useState(false);
  return {
    dragging,
    handlers: {
      onDragOver: (e: DragEvent) => {
        if (!e.dataTransfer.types.includes("Files")) return;   // a row being reordered, not files
        e.preventDefault();
        setDragging(true);
      },
      onDragLeave: (e: DragEvent) => e.currentTarget === e.target && setDragging(false),
      onDrop: (e: DragEvent) => {
        if (!e.dataTransfer.types.includes("Files")) return;
        e.preventDefault();
        setDragging(false);
        onFiles(Array.from(e.dataTransfer.files));
      },
    },
  };
}

export function DropHint({ text }: { text: string }) {
  return (
    <div className="pointer-events-none absolute inset-2 flex items-center justify-center rounded-xl border-2 border-dashed border-primary bg-primary/5">
      <p className="font-medium text-primary">{text}</p>
    </div>
  );
}

export function Uploads({ uploads, busy, onClose }: { uploads: Upload[]; busy: boolean; onClose: () => void }) {
  const added = uploads.filter((u) => u.state === "added").length;
  const failed = uploads.filter((u) => u.state === "failed").length;
  return (
    <section className="rounded-lg border bg-surface">
      <div className="flex items-center gap-2 border-b px-3 py-2">
        <span className="font-medium">
          {busy ? `Importing ${uploads.length} file${uploads.length > 1 ? "s" : ""}…` : `${added} added`}
          {!busy && failed > 0 && <span className="text-destructive">, {failed} couldn't be read</span>}
        </span>
        {!busy && (
          <Button variant="ghost" size="icon" className="ml-auto size-6" title="Dismiss" onClick={onClose}>
            <X />
          </Button>
        )}
      </div>
      <ul className="max-h-56 overflow-auto py-1">
        {uploads.map((u, i) => (
          <li key={i} className="flex items-start gap-2 px-3 py-1">
            <UploadIcon state={u.state} />
            <span className="truncate">{u.name}</span>
            {u.state === "added" && (
              <span className="ml-auto shrink-0 text-muted-foreground tabular-nums">
                {u.scan.n_rows} × {u.scan.n_cols}
              </span>
            )}
            {u.state === "failed" && <span className="ml-auto min-w-0 text-right text-destructive">{u.why}</span>}
          </li>
        ))}
      </ul>
    </section>
  );
}

function UploadIcon({ state }: { state: Upload["state"] }) {
  const base = "mt-0.5 size-4 shrink-0";
  if (state === "importing") return <Loader2 className={cn(base, "animate-spin text-primary")} />;
  if (state === "added") return <CheckCircle2 className={cn(base, "text-emerald-600")} />;
  if (state === "failed") return <AlertCircle className={cn(base, "text-destructive")} />;
  return <span className={cn(base, "rounded-full border")} />;
}
