// What the desktop window offers the page (api/desktop.py's WindowBridge, as
// window.pywebview.api). In a browser there is none of it, and callers offer
// another way (for example, typing a folder's path).
import { mayLeave } from "@/lib/leaving";

type Bridge = {
  choose_folder?: () => Promise<string | null>;
  close_window?: () => Promise<void>;
  stay_open?: () => Promise<void>;
};

const bridge = (): Bridge | undefined => (globalThis as { pywebview?: { api?: Bridge } }).pywebview?.api;

/** The system's Browse dialog for a folder, where the window has one; null in a browser. */
export function folderPicker(): (() => Promise<string | null>) | null {
  const api = bridge();
  return api?.choose_folder ? () => api.choose_folder!() : null;
}

/**
 * Closing the window with X asks the open screen first, as leaving it does: the window calls
 * window.__towerClose and closes only when this says so. In a browser the tab's own warning applies.
 */
export function answerWindowClose(): void {
  (globalThis as { __towerClose?: () => Promise<void> }).__towerClose = async () => {
    const api = bridge();
    let agreed = true;
    try {
      agreed = await mayLeave();
    } finally {
      await (agreed ? api?.close_window?.() : api?.stay_open?.());
    }
  };
}
