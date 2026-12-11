// Saving a file the app wrote, through Save As where the window has one (the
// File System Access API: Chromium, and Edge's WebView2 in the desktop
// window): the folder and name are chosen first, before any work starts, and
// the file goes there. Where there is no Save As it is downloaded instead.

type Writable = { write(data: Blob): Promise<void>; close(): Promise<void> };
export type FileHandle = { name: string; createWritable(): Promise<Writable> };
export type FileKind = { description: string; mime: string; extension: string };
type PickerOptions = { suggestedName: string; types: { description: string; accept: Record<string, string[]> }[] };
export type Picker = (options: PickerOptions) => Promise<FileHandle>;

/** Where the file goes: the one chosen in Save As, or the browser's downloads. */
export type SaveTarget = { kind: "file"; handle: FileHandle } | { kind: "download" };

export const XLSX: FileKind = {
  description: "Excel workbook",
  mime: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
  extension: ".xlsx",
};

export const CORR: FileKind = { description: "Tower package", mime: "application/zip", extension: ".corr" };
export const FLAW: FileKind = { description: "Tower fatigue package", mime: "application/zip", extension: ".flaw" };

const windowPicker = (): Picker | undefined =>
  (globalThis as { showSaveFilePicker?: Picker }).showSaveFilePicker?.bind(globalThis);

/**
 * Ask where to save, while the click that asked is still fresh (the window
 * allows Save As only then). null: the user cancelled, so do nothing.
 */
export async function chooseSaveTarget(name: string, kind: FileKind, picker: Picker | undefined = windowPicker()): Promise<SaveTarget | null> {
  if (!picker) return { kind: "download" };
  try {
    const handle = await picker({ suggestedName: name, types: [{ description: kind.description, accept: { [kind.mime]: [kind.extension] } }] });
    return { kind: "file", handle };
  } catch (error) {
    if ((error as { name?: string })?.name === "AbortError") return null;
    return { kind: "download" };   // Save As refused (for example, no fresh click): downloaded instead
  }
}

/** Put the file at url where the target says; gives the name it was saved under. */
export async function saveTo(target: SaveTarget, url: string, downloadName: string, fetcher: typeof fetch = fetch): Promise<string> {
  if (target.kind === "download") {
    download(url, downloadName);
    return downloadName;
  }
  const response = await fetcher(url);
  if (!response.ok) throw new Error(`the file couldn't be read (${response.status})`);
  const blob = await response.blob();
  const writable = await target.handle.createWritable();
  await writable.write(blob);
  await writable.close();
  return target.handle.name;
}

function download(url: string, name: string) {
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  document.body.appendChild(link);
  link.click();
  link.remove();
}
