// Opening a .corr or .flaw package from anywhere: Import files, a drop on
// any screen, or the desktop app started with a package's path. Whoever has the
// file says so here; the app shell shows the package dialog.

const EVENT = "tower:open-package";

export type PackageToOpen = { file: File } | { receivedId: string };

export const isPackage = (file: { name: string }) => /\.(corr|flaw)$/i.test(file.name);

export function openPackage(what: PackageToOpen) {
  window.dispatchEvent(new CustomEvent<PackageToOpen>(EVENT, { detail: what }));
}

/** Calls onOpen for every package asked to be opened; gives the way to stop. */
export function onOpenPackage(onOpen: (what: PackageToOpen) => void): () => void {
  const listener = (e: Event) => onOpen((e as CustomEvent<PackageToOpen>).detail);
  window.addEventListener(EVENT, listener);
  return () => window.removeEventListener(EVENT, listener);
}

/** Files split into packages and the rest (measurement files). */
export function splitPackages(files: File[]): { packages: File[]; others: File[] } {
  return { packages: files.filter(isPackage), others: files.filter((f) => !isPackage(f)) };
}

/** A .corr or .flaw chosen from the disk, opened in the package dialog. */
export function pickPackage() {
  const input = document.createElement("input");
  input.type = "file";
  input.accept = ".corr,.flaw";
  input.onchange = () => {
    const file = input.files?.[0];
    if (file) openPackage({ file });
  };
  input.click();
}
