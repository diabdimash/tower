import { useCallback, useEffect, useState } from "react";

import { ApiFailure } from "@/api/client";

export type Loaded<T> =
  | { state: "loading" }
  | { state: "failed"; error: ApiFailure | Error }
  | { state: "ready"; value: T };

/** Load once on mount (and again on reload()); the result is one of loading, failed or ready. */
export function useApi<T>(load: () => Promise<T>): Loaded<T> & { reload: () => void } {
  const [result, setResult] = useState<Loaded<T>>({ state: "loading" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let current = true;
    setResult({ state: "loading" });
    load().then(
      (value) => current && setResult({ state: "ready", value }),
      (error: unknown) =>
        current && setResult({ state: "failed", error: error instanceof Error ? error : new Error(String(error)) }),
    );
    return () => {
      current = false;
    };
  }, [attempt]); // load is fixed per call site; reload() is what loads again

  const reload = useCallback(() => setAttempt((n) => n + 1), []);
  return { ...result, reload };
}
