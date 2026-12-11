// The sidebar folds to a rail of icons: by hand, with its own button (remembered on this machine), or
// while a screen needs the width (the batch screen's inputs panel) — a screen asks with useFoldSidebar(true)
// and the fold lasts while it asks; the button opens it again until the next screen asks.
import { useEffect, useSyncExternalStore } from "react";

let asking = 0;
let openedByHand = false;
const KEPT = "tower2.sidebarFolded";
let foldedByHand = (() => {
  try {
    return localStorage.getItem(KEPT) === "1";
  } catch {
    return false;
  }
})();
const listeners = new Set<() => void>();
const changed = () => listeners.forEach((l) => l());

function subscribe(l: () => void) {
  listeners.add(l);
  return () => listeners.delete(l);
}

/** Whether the sidebar shows as a rail of icons. */
export function useSidebarFolded(): { folded: boolean; asked: boolean } {
  const asked = useSyncExternalStore(subscribe, () => asking > 0);
  const byHand = useSyncExternalStore(subscribe, () => openedByHand);
  const kept = useSyncExternalStore(subscribe, () => foldedByHand);
  return { folded: asked ? !byHand : kept, asked };
}

/** Fold the sidebar while `want` holds. */
export function useFoldSidebar(want: boolean) {
  useEffect(() => {
    if (!want) return;
    asking += 1;
    openedByHand = false;
    changed();
    return () => {
      asking -= 1;
      if (asking === 0) openedByHand = false;
      changed();
    };
  }, [want]);
}

/** The sidebar's own button: open or fold it — for now while a screen asks for it folded, else from now on. */
export function setSidebarOpenByHand(open: boolean) {
  if (asking > 0) openedByHand = open;
  else {
    foldedByHand = !open;
    try {
      localStorage.setItem(KEPT, foldedByHand ? "1" : "0");
    } catch {
      /* not kept: it still folds now */
    }
  }
  changed();
}
