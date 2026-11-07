// Following the scan's single run: the newest one when the screen opens
// (rejoined if it's still going), polled while it goes, started and cancelled
// from here. The run carries on in the backend whether or not anyone follows it.
import { useCallback, useEffect, useRef, useState } from "react";

import {
  ApiFailure,
  cancelSingleRun,
  fetchSingleRun,
  fetchLatestSingleRun,
  startSingleRun,
  type SingleRun,
  type AssessOrder,
} from "@/api/client";

import { isGoing } from "./singleRun";

const POLL_MS = 300;

export function useSingleRun(scanId: string, onStored: () => void) {
  const [run, setRun] = useState<SingleRun | null>(null);
  const [followedHere, setFollowedHere] = useState(false);
  const [refused, setRefused] = useState<{ error: string; why: string } | null>(null);
  const [dismissed, setDismissed] = useState<string | null>(null);
  const stored = useRef(onStored);
  stored.current = onStored;

  useEffect(() => {
    let current = true;
    fetchLatestSingleRun(scanId).then((r) => current && setRun(r), () => undefined);
    return () => {
      current = false;
    };
  }, [scanId]);

  // Poll while it goes; say once when it has been stored
  const jobId = run?.job_id;
  const going = isGoing(run);
  useEffect(() => {
    if (!jobId || !going) return;
    let current = true;
    let timer: ReturnType<typeof setTimeout>;
    const poll = () => {
      fetchSingleRun(jobId).then(
        (next) => {
          if (!current) return;
          setRun(next);
          if (isGoing(next)) timer = setTimeout(poll, POLL_MS);
          else if (next.state === "done") stored.current();
        },
        () => current && (timer = setTimeout(poll, POLL_MS * 4)),   // the server is busy or restarting: keep trying
      );
    };
    timer = setTimeout(poll, POLL_MS);
    return () => {
      current = false;
      clearTimeout(timer);
    };
  }, [jobId, going]);

  /** Ask for the scan to be assessed as shown. */
  const start = useCallback(
    async (order: AssessOrder) => {
      setRefused(null);
      setDismissed(null);
      try {
        const started = await startSingleRun(scanId, order);
        setFollowedHere(true);
        setRun(started);
      } catch (error) {
        if (error instanceof ApiFailure && error.body.error === "AlreadyBeingAssessed") {
          // Another window started one with something else: show that one
          const latest = await fetchLatestSingleRun(scanId).catch(() => null);
          if (latest) {
            setFollowedHere(true);
            setRun(latest);
          }
        }
        setRefused({
          error: error instanceof ApiFailure ? error.body.error : "Error",
          why: error instanceof ApiFailure ? error.body.detail : (error as Error).message,
        });
      }
    },
    [scanId],
  );

  const cancel = useCallback(async () => {
    if (!run) return;
    setRun(await cancelSingleRun(run.job_id));
  }, [run]);

  /** Hide the finished run, and any refusal. */
  const dismiss = useCallback(() => {
    setRefused(null);
    if (run) setDismissed(run.job_id);
  }, [run]);

  return {
    run: run && run.job_id !== dismissed ? run : null,
    followedHere,
    refused,
    start,
    cancel,
    dismiss,
    /** A refusal the screen said itself, before asking (e.g. inputs not saved). */
    refuse: (why: string) => setRefused({ error: "NotAsked", why }),
  };
}
