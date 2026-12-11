// A flaw batch screen's data: the flaw batch and its flaws, loaded again after each change, and their
// histogram sources read again (when it opens, and when asked), nothing applied.
import { useCallback, useEffect, useRef, useState } from "react";

import { checkFlawSources, fetchFlawBatch, fetchFlawBatchRows, type FlawBatch, type FlawRow, type FlawSourceCheck } from "@/api/client";
import { errorText } from "@/lib/errors";

export function useFlawBatch(batchId: string) {
  const [batch, setBatch] = useState<FlawBatch | null>(null);
  const [rows, setRows] = useState<FlawRow[] | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  const load = useCallback(async () => {
    try {
      const [b, r] = await Promise.all([fetchFlawBatch(batchId), fetchFlawBatchRows(batchId)]);
      setBatch(b);
      setRows(r);
    } catch (e) {
      setFailed(errorText(e));
    }
  }, [batchId]);
  useEffect(() => void load(), [load]);
  return { batch, setBatch, rows, failed, load };
}

/** Each flaw's histogram source, read again: checked once the flaws are first loaded, and again on checkSources(). */
export function useSourceChecks(rows: FlawRow[] | null) {
  const [sources, setSources] = useState<FlawSourceCheck[] | "checking" | null>(null);
  const checkSources = useCallback(async (ids: string[]) => {
    if (!ids.length) return setSources([]);
    setSources("checking");
    try {
      setSources(await checkFlawSources(ids));
    } catch {
      setSources(null);
    }
  }, []);
  const checked = useRef(false);
  useEffect(() => {
    if (rows && !checked.current) {
      checked.current = true;
      void checkSources(rows.filter((r) => r.histogram).map((r) => r.id));
    }
  }, [rows, checkSources]);
  return { sources, checkSources };
}
