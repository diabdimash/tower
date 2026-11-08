// Saving edits as they are made: a short pause after the last edit, then the
// unsaved readings go to the server as one save (one readings version, ADR
// 0008). One save at a time; a failed one is retried with growing waits, and
// nothing typed is lost meanwhile (editSession.ts keeps it).
import { useCallback, useEffect, useMemo, useReducer, useRef, useState } from "react";

import { ApiFailure, fetchReadings, saveReadingsEdit, type Readings, type Scan } from "@/api/client";

import { EditSession, type Change } from "./editSession";

const SAVE_AFTER_MS = 300; // groups quick runs (Delete, arrow, Delete...); typing a value takes longer
const RETRY_MS = [1000, 3000, 10000, 30000];

export type SaveStatus =
  | { state: "saved"; version: number }
  | { state: "unsaved"; count: number }
  | { state: "saving"; count: number }
  | { state: "retrying"; count: number; why: string }
  | { state: "refused"; count: number; why: string };

type Callbacks = {
  /** Readings whose shown value changed: re-draw them. */
  onChanged: (indexes: number[]) => void;
  /** A new version was saved, or readings saved elsewhere arrived: re-class the grid, re-check assessments. */
  onSaved: (scan: Scan) => void;
};

export function useEditing(scanId: string, readings: Readings | null, scan: Scan | null, callbacks: Callbacks) {
  const [, bump] = useReducer((n: number) => n + 1, 0);
  const [problem, setProblem] = useState<{ why: string; retrying: boolean } | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const inFlight = useRef<Promise<void> | null>(null);
  const failures = useRef(0);
  const latest = useRef(callbacks);
  latest.current = callbacks;

  const session = useMemo(
    () => (readings && scan ? new EditSession(readings.values, readings.nCols, scan.fingerprint, scan.version) : null),
    [readings, scan?.id],
  );

  const save = useCallback(async (): Promise<void> => {
    if (!session) return;
    const batch = session.takeBatch();
    if (!batch) return;
    bump();
    try {
      const outcome = await saveReadingsEdit(scanId, batch);
      const settled = session.settle(outcome);
      failures.current = 0;
      setProblem(null);
      if (settled.reload) {
        const fresh = await fetchReadings(scanId);
        session.rebase(fresh.values, fresh.fingerprint, outcome.scan.version);
        latest.current.onChanged(Array.from({ length: session.values.length }, (_, i) => i));
      } else if (settled.changed.length > 0) {
        latest.current.onChanged(settled.changed);
      }
      latest.current.onChanged(batch.cells.map((c) => c.row * session.nCols + c.col)); // unsaved marks go
      if (outcome.outcome !== "unchanged" || settled.changed.length > 0) latest.current.onSaved(outcome.scan);
    } catch (error) {
      session.failed();
      const status = error instanceof ApiFailure ? error.status : 0;
      const why = error instanceof ApiFailure ? error.body.detail : "the app's server didn't answer";
      // A refusal (bad request, unknown version) won't change by retrying; a busy or unreachable server might
      const reshaped = error instanceof ApiFailure && error.body.error === "ReadingsReshaped";   // compressed since: never saveable
      const retrying = !reshaped && !(status >= 400 && status < 500 && status !== 409);
      setProblem({ why, retrying });
      if (retrying) {
        const wait = RETRY_MS[Math.min(failures.current, RETRY_MS.length - 1)];
        failures.current += 1;
        clearTimeout(timer.current);
        timer.current = setTimeout(() => void run(), wait);
      }
    } finally {
      bump();
    }
    if (session.unsavedCount > 0 && failures.current === 0) schedule(0);
  }, [session, scanId]);

  const run = useCallback((): Promise<void> => {
    if (inFlight.current) return inFlight.current;
    const p = save().finally(() => {
      inFlight.current = null;
    });
    inFlight.current = p;
    return p;
  }, [save]);

  const schedule = useCallback(
    (delay = SAVE_AFTER_MS) => {
      clearTimeout(timer.current);
      timer.current = setTimeout(() => void run(), delay);
    },
    [run],
  );

  const changed = useCallback(
    (indexes: number[]) => {
      if (indexes.length === 0) return;
      latest.current.onChanged(indexes);
      bump();
      schedule();
    },
    [schedule],
  );

  const edit = useCallback((changes: Change[]) => session && changed(session.edit(changes)), [session, changed]);
  const undo = useCallback(() => session && changed(session.undo()), [session, changed]);
  const redo = useCallback(() => session && changed(session.redo()), [session, changed]);
  const resolve = useCallback(
    (indexes: number[], keep: "mine" | "theirs") => session && changed(session.resolve(indexes, keep)),
    [session, changed],
  );

  /** Save everything typed so far, now; false if it couldn't be (it stays unsaved, not lost). */
  const flush = useCallback(async (): Promise<boolean> => {
    if (!session) return true;
    clearTimeout(timer.current);
    for (let attempt = 0; attempt < 5 && (session.unsavedCount > 0 || session.isSending); attempt++) {
      await (inFlight.current ?? run());
    }
    return session.unsavedCount === 0 && !session.isSending;
  }, [session, run]);

  // Leaving the scan: send what's left as it goes, and warn before closing the window on unsaved work
  useEffect(() => {
    if (!session) return;
    const warn = (event: BeforeUnloadEvent) => {
      if (session.unsavedCount > 0 || session.conflictCount > 0) event.preventDefault();
    };
    window.addEventListener("beforeunload", warn);
    return () => {
      window.removeEventListener("beforeunload", warn);
      clearTimeout(timer.current);
      const batch = session.takeBatch();
      if (batch) void saveReadingsEdit(scanId, batch, true).catch(() => undefined);
    };
  }, [session, scanId]);

  let status: SaveStatus | null = null;
  if (session) {
    const count = session.unsavedCount;
    if (problem && count > 0) status = { state: problem.retrying ? "retrying" : "refused", count, why: problem.why };
    else if (session.isSending) status = { state: "saving", count };
    else if (count > 0) status = { state: "unsaved", count };
    else status = { state: "saved", version: session.version };
  }

  const retry = useCallback(() => {
    failures.current = 0;
    setProblem(null);
    void run();
  }, [run]);

  return { session, status, edit, undo, redo, resolve, flush, retry };
}
