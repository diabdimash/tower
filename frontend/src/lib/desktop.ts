// What the desktop window offers the page (api/desktop.py's WindowBridge, as
// window.pywebview.api). In a browser there is none of it, and callers offer
// another way (typing a folder's path, say).
type Bridge = { choose_folder?: () => Promise<string | null> };

const bridge = (): Bridge | undefined => (globalThis as { pywebview?: { api?: Bridge } }).pywebview?.api;

/** The system's Browse dialog for a folder, where the window has one; null in a browser. */
export function folderPicker(): (() => Promise<string | null>) | null {
  const api = bridge();
  return api?.choose_folder ? () => api.choose_folder!() : null;
}
