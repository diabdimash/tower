// Pinned batches: the sidebar lists only these under Batches and Flaw batches, so it never grows with
// the data folder. Pins are this machine's choice (kept with the window, not in the data), in the
// order pinned; a pin for a batch since deleted simply isn't shown.
import { useEffect, useState } from "react";

export type PinKind = "batches" | "flawBatches";
const KEY: Record<PinKind, string> = { batches: "tower2.pins.batches", flawBatches: "tower2.pins.flawBatches" };
const EVENT = "tower2-pins";

/** The ids with this one pinned, or unpinned if it was. */
export function toggled(pins: string[], id: string): string[] {
  return pins.includes(id) ? pins.filter((p) => p !== id) : [...pins, id];
}

export function readPins(kind: PinKind): string[] {
  try {
    const raw: unknown = JSON.parse(localStorage.getItem(KEY[kind]) ?? "[]");
    return Array.isArray(raw) ? raw.filter((x): x is string => typeof x === "string") : [];
  } catch {
    return [];
  }
}

export function togglePin(kind: PinKind, id: string) {
  localStorage.setItem(KEY[kind], JSON.stringify(toggled(readPins(kind), id)));
  window.dispatchEvent(new Event(EVENT));
}

/** The pinned ids, kept current when a pin changes anywhere in the window. */
export function usePins(kind: PinKind): string[] {
  const [pins, setPins] = useState(() => readPins(kind));
  useEffect(() => {
    const read = () => setPins(readPins(kind));
    window.addEventListener(EVENT, read);
    window.addEventListener("storage", read);
    return () => {
      window.removeEventListener(EVENT, read);
      window.removeEventListener("storage", read);
    };
  }, [kind]);
  return pins;
}
