import { useCallback, useEffect, useState, type DependencyList } from "react";

import { ApiFailure } from "@/api/client";

export type Loaded<T> =
  | { state: "loading" }
  | { state: "failed"; error: ApiFailure | Error }
  | { state: "ready"; value: T };

/**
 * Load on mount, again whenever a dependency changes, and on reload(); the result is one of loading,
 * failed or ready. An answer that comes back after the dependencies moved on is dropped.
 */
export function useApi<T>(load: () => Promise<T>, deps: DependencyList = []): Loaded<T> & { reload: () => void } {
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
  }, [attempt, ...deps]); // eslint-disable-line react-hooks/exhaustive-deps -- load is read through deps

  const reload = useCallback(() => setAttempt((n) => n + 1), []);
  return { ...result, reload };
}
