// Opening a .corr or .flaw package from anywhere (M7 slice 6, M8 slice 10): Import files, a drop on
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
