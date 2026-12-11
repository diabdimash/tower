// Saving inputs as they are typed: a short pause after the last keystroke (or
// leaving the box), then the changed values go to the server as one change.
// One save at a time; a failed one is retried with growing waits, and nothing
// typed is lost meanwhile (inputsDraft.ts keeps it). useInputsSheet is the
// same for any inputs sheet (a flaw's fatigue inputs too); useInputs is a scan's.
import { useCallback, useEffect, useMemo, useReducer, useRef, useState } from "react";

import { ApiFailure, applyPreset, changeInputs, fetchInputSheet, problemsByInput, type ScanInputs } from "@/api/client";

import { KINDS, type FieldKind } from "./inputFields";
import { InputsDraft, type Value } from "./inputsDraft";
import { errorText } from "@/lib/errors";

const SAVE_AFTER_MS = 500;
const RETRY_MS = [1000, 3000, 10000, 30000];

export type InputsStatus =
  | { state: "saved"; isSet: boolean }
  | { state: "unsaved" | "saving"; count: number }
  | { state: "retrying"; count: number; why: string }
  | { state: "refused"; count: number };

/** How a sheet of inputs is read, saved and filled from a preset. */
export type SheetIO<S> = {
  fetch: () => Promise<S>;
  change: (change: { values: Record<string, Value> }, keepalive?: boolean) => Promise<S>;
  preset: (presetId: string) => Promise<S>;
};

type Sheet<I> = { inputs: I; is_set: boolean };

/** A scan's assessment inputs. */
export function useInputs(scanId: string) {
  const io = useMemo<SheetIO<ScanInputs>>(
    () => ({
      fetch: () => fetchInputSheet(scanId),
      change: (change, keepalive) => changeInputs(scanId, change, keepalive),
      preset: (presetId) => applyPreset(scanId, presetId),
    }),
    [scanId],
  );
  return useInputsSheet<ScanInputs["inputs"], ScanInputs>(scanId, io, KINDS);
}

/** Any sheet of inputs, `id` naming whose; `io` is read when used, so it may be made each render. */
export function useInputsSheet<I extends object, S extends Sheet<I>>(id: string, io: SheetIO<S>, kinds: Record<string, FieldKind>) {
  const ioNow = useRef(io);
  ioNow.current = io;
  const [, bump] = useReducer((n: number) => n + 1, 0);
  const [sheet, setSheetState] = useState<S | null>(null);
  const latest = useRef<S | null>(null);   // as last saved, before React has re-rendered with it
  const setSheet = useCallback((next: S) => {
    latest.current = next;
    setSheetState(next);
  }, []);
  const [failed, setFailed] = useState<string | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const inFlight = useRef<Promise<void> | null>(null);
  const failures = useRef(0);

  useEffect(() => {
    let current = true;
    setFailed(null);
    setSheetState(null);   // another sheet: nothing of the last one's shows, or makes its draft
    latest.current = null;
    ioNow.current.fetch().then(
      (s) => current && setSheet(s),
      (e: unknown) => current && setFailed(errorText(e)),
    );
    return () => {
      current = false;
    };
  }, [id]);   // eslint-disable-line react-hooks/exhaustive-deps

  // One draft per sheet opened: a new id is a new draft
  const draftOf = useRef<{ id: string; draft: InputsDraft<I> } | null>(null);
  const draft = useMemo(() => {
    if (!sheet) return null;
    if (draftOf.current?.id !== id) draftOf.current = { id, draft: new InputsDraft<I>(sheet.inputs, kinds) };
    return draftOf.current.draft;
  }, [sheet === null, id]);   // eslint-disable-line react-hooks/exhaustive-deps

  const save = useCallback(async (): Promise<void> => {
    if (!draft) return;
    const change = draft.takeChange();
    if (!change) return;
    bump();
    try {
      const next = await ioNow.current.change(change);
      draft.settle(next.inputs);
      setSheet(next);
      failures.current = 0;
      setProblem(null);
    } catch (error) {
      if (error instanceof ApiFailure && error.status === 422) {
        draft.rejected(problemsByInput(error));
      } else {
        draft.failed();
        const status = error instanceof ApiFailure ? error.status : 0;
        setProblem(error instanceof ApiFailure ? error.body.detail : "the app's server didn't answer");
        if (!(status >= 400 && status < 500 && status !== 409)) {
          const wait = RETRY_MS[Math.min(failures.current, RETRY_MS.length - 1)];
          failures.current += 1;
          clearTimeout(timer.current);
          timer.current = setTimeout(() => void run(), wait);
        }
      }
    } finally {
      bump();
    }
    if (draft.unsavedCount > 0 && failures.current === 0) schedule(0);
  }, [draft]);   // eslint-disable-line react-hooks/exhaustive-deps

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

  /** Typed text, a choice (a number for a numeric one) or a check; saved after the pause. */
  const set = useCallback(
    (key: string, input: string | number | boolean) => {
      if (!draft) return;
      draft.set(key, input);
      bump();
      schedule(typeof input !== "string" || kinds[key] === "choice" ? 0 : SAVE_AFTER_MS);
    },
    [draft, schedule],   // eslint-disable-line react-hooks/exhaustive-deps
  );

  /** Leaving a box: save it now rather than after the pause. */
  const commit = useCallback(() => {
    if (draft && draft.unsavedCount > 0) schedule(0);
  }, [draft, schedule]);

  /** Save everything typed so far, now; false if it couldn't be (it stays unsaved, not lost). */
  const flush = useCallback(async (): Promise<boolean> => {
    if (!draft) return true;
    clearTimeout(timer.current);
    for (let attempt = 0; attempt < 5 && (draft.unsavedCount > 0 || draft.isSending); attempt++) {
      await (inFlight.current ?? run());
    }
    return draft.unsavedCount === 0 && !draft.isSending;
  }, [draft, run]);

  /** Fill the inputs from a preset, once what's typed is saved; refused values in boxes are dropped. */
  const fillFromPreset = useCallback(
    async (presetId: string) => {
      if (!draft || !(await flush())) throw new Error("the inputs typed so far aren't saved yet");
      const next = await ioNow.current.preset(presetId);
      draft.discard();
      draft.rebase(next.inputs);
      setSheet(next);
      return next;
    },
    [draft, flush],   // eslint-disable-line react-hooks/exhaustive-deps
  );

  /** A sheet another action returned (for example, choosing a histogram): shown, and typed values kept over it. */
  const replace = useCallback(
    (next: S) => {
      draft?.rebase(next.inputs);
      setSheet(next);
    },
    [draft, setSheet],
  );

  /** Save every input as shown, for a scan with no inputs yet whose defaults are wanted as they are. */
  const keepDefaults = useCallback(async () => {
    if (!draft || !sheet) return;
    const next = await ioNow.current.change({ values: { ...(sheet.inputs as Record<string, Value>) } });
    draft.rebase(next.inputs);
    setSheet(next);
  }, [draft, sheet]);   // eslint-disable-line react-hooks/exhaustive-deps

  // Leaving the screen: send what's left as it goes, and warn before closing the window on unsaved work
  useEffect(() => {
    if (!draft) return;
    const warn = (event: BeforeUnloadEvent) => {
      if (draft.unsavedCount > 0 || draft.refusedCount > 0) event.preventDefault();
    };
    window.addEventListener("beforeunload", warn);
    return () => {
      window.removeEventListener("beforeunload", warn);
      clearTimeout(timer.current);
      const change = draft.takeChange();
      if (change) void ioNow.current.change(change, true).catch(() => undefined);
    };
  }, [draft]);

  /** Fetch the inputs as saved now (changed elsewhere), keeping nothing typed here: call after flush(). */
  const reload = useCallback(async () => {
    if (!draft) return;
    const next = await ioNow.current.fetch();
    draft.discard();
    draft.rebase(next.inputs);
    setSheet(next);
  }, [draft, setSheet]);

  const retry = useCallback(() => {
    failures.current = 0;
    setProblem(null);
    void run();
  }, [run]);

  let status: InputsStatus | null = null;
  if (draft && sheet) {
    const count = draft.unsavedCount;
    if (problem && count > 0) status = { state: "retrying", count, why: problem };
    else if (draft.isSending) status = { state: "saving", count };
    else if (count > 0) status = { state: "unsaved", count };
    else if (draft.refusedCount > 0) status = { state: "refused", count: draft.refusedCount };
    else status = { state: "saved", isSet: sheet.is_set };
  }

  /** The sheet as last saved: after flush(), what the server has. */
  const saved = useCallback(() => latest.current, []);

  return { sheet, saved, failed, draft, status, set, commit, flush, fillFromPreset, keepDefaults, reload, retry, replace };
}
