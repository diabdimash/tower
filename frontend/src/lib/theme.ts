// Day or night: the system's choice until one is picked with the sun and moon button, then that one,
// remembered on this machine. The root element carries "dark" or "light" (index.css keys its tokens on
// them); charts and the 3D view redraw on THEME_EVENT as on the system's own switch.
import { useSyncExternalStore } from "react";

export type Theme = "light" | "dark";
const KEPT = "tower2.theme";
export const THEME_EVENT = "tower2-theme";
const system = () => window.matchMedia("(prefers-color-scheme: dark)");

function picked(): Theme | null {
  try {
    const v = localStorage.getItem(KEPT);
    return v === "light" || v === "dark" ? v : null;
  } catch {
    return null;
  }
}

export function currentTheme(): Theme {
  return picked() ?? (system().matches ? "dark" : "light");
}

function apply() {
  const theme = currentTheme();
  document.documentElement.classList.toggle("dark", theme === "dark");
  document.documentElement.classList.toggle("light", theme === "light");
  document.documentElement.style.colorScheme = theme;
  window.dispatchEvent(new Event(THEME_EVENT));
}

/** Called once at start: the picked theme on the page, and the system's followed while none is picked. */
export function startTheme(): void {
  apply();
  system().addEventListener("change", () => picked() === null && apply());
}

export function setTheme(theme: Theme): void {
  try {
    localStorage.setItem(KEPT, theme);
  } catch {
    /* kept for this run only */
  }
  apply();
}

function subscribe(onChange: () => void) {
  window.addEventListener(THEME_EVENT, onChange);
  return () => window.removeEventListener(THEME_EVENT, onChange);
}

export function useTheme(): Theme {
  return useSyncExternalStore(subscribe, currentTheme);
}
