// Following a batch's run: its newest on opening, then every second while it
// is queued or running. Each time more scans finish, and when it stops, the
// screen is told so it can show their new answers.
import { useCallback, useEffect, useRef, useState } from "react";

import { cancelBatchRun, fetchBatchRun, fetchLatestBatchRun, startBatchRun, type BatchRun } from "@/api/client";

import { isGoing } from "./batchRun";

const POLL_MS = 1000;

export function useBatchRun(batchId: string, onFinishedMore: () => void) {
  const [run, setRun] = useState<BatchRun | null>(null);
  const tell = useRef(onFinishedMore);
  tell.current = onFinishedMore;
  const seen = useRef<number | null>(null);

  const take = useCallback((next: BatchRun) => {
    const finished = next.done + next.failed;
    if (seen.current !== null && (finished !== seen.current || !isGoing(next))) tell.current();
    seen.current = isGoing(next) ? finished : null;
    setRun(next);
  }, []);

  useEffect(() => {
    let current = true;
    fetchLatestBatchRun(batchId).then((r) => current && r && take(r), () => undefined);
    return () => {
      current = false;
    };
  }, [batchId, take]);

  const going = isGoing(run);
  const jobId = run?.job_id;
  useEffect(() => {
    if (!going || !jobId) return;
    let current = true;
    const timer = setInterval(() => {
      fetchBatchRun(jobId).then((r) => current && take(r), () => undefined);   // a missed poll is tried again next second
    }, POLL_MS);
    return () => {
      current = false;
      clearInterval(timer);
    };
  }, [going, jobId, take]);

  async function start(scanIds?: string[]) {
    const started = await startBatchRun(batchId, scanIds);
    seen.current = started.run.done + started.run.failed;
    setRun(started.run);
    return started;
  }

  async function cancel() {
    if (run) take(await cancelBatchRun(run.job_id));
  }

  return { run, start, cancel, going };
}
