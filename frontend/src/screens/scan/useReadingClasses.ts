import { useEffect, useState } from "react";

import { ApiFailure, fetchReadingClasses, fetchReadingSummary, type PreviewLimits, type ReadingSummary } from "@/api/client";

export type Classes = { summary: ReadingSummary; codes: Uint8Array };

/**
 * The scan's reading summary and per-reading classes, reloaded whenever the
 * preview limits change or new readings are saved (savedFingerprint: undefined until the first save).
 */
export function useReadingClasses(scanId: string, preview: PreviewLimits | null, savedFingerprint: string | undefined) {
  const [classes, setClasses] = useState<Classes | null>(null);
  const [failed, setFailed] = useState<string | null>(null);

  useEffect(() => {
    const abort = new AbortController();
    setFailed(null);
    Promise.all([
      fetchReadingSummary(scanId, preview, abort.signal),
      fetchReadingClasses(scanId, preview, abort.signal),
    ]).then(
      ([summary, codes]) => setClasses({ summary, codes }),
      (error: unknown) => {
        if (!abort.signal.aborted) setFailed(error instanceof ApiFailure ? error.body.detail : String(error));
      },
    );
    return () => abort.abort();
  }, [scanId, preview, savedFingerprint]);

  return { classes, failed };
}
