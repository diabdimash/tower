// A batch screen's data: the batch with its rows, loaded again after each change, and its scans'
// readings quality, read only when that view is shown and read again after anything that changes it.
import { useCallback, useEffect, useState } from "react";

import { fetchBatchOverview, fetchBatchQuality, type BatchOverview, type ScanQuality } from "@/api/client";
import { errorText } from "@/lib/errors";

export function useBatchOverview(batchId: string) {
  const [overview, setOverview] = useState<BatchOverview | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  const load = useCallback(async () => {
    try {
      setOverview(await fetchBatchOverview(batchId));
    } catch (e) {
      setFailed(errorText(e));
    }
  }, [batchId]);
  useEffect(() => void load(), [load]);
  // setOverview shows a change at once (a new order, a new name) before load() brings the stored one
  return { overview, setOverview, failed, load };
}

export type Quality = Record<string, ScanQuality["summary"]>;

export function useBatchQuality(batchId: string, wanted: boolean) {
  const [quality, setQuality] = useState<Quality | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  useEffect(() => {
    if (!wanted || quality) return;
    let current = true;
    setFailed(null);
    fetchBatchQuality(batchId).then(
      (list) => current && setQuality(Object.fromEntries(list.map((q) => [q.scan_id, q.summary]))),
      (e: unknown) => current && setFailed(errorText(e)),
    );
    return () => {
      current = false;
    };
  }, [wanted, quality, batchId]);
  const reset = useCallback(() => setQuality(null), []);   // the readings or limits changed: read again when shown
  return { quality, failed, reset };
}
