import { useEffect, useState } from "react";

/** Whether the window is at least Tailwind's lg width (1024px): tables show their secondary columns then. */
export function useWide(query = "(min-width: 1024px)"): boolean {
  const [wide, setWide] = useState(() => window.matchMedia(query).matches);
  useEffect(() => {
    const media = window.matchMedia(query);
    const changed = () => setWide(media.matches);
    media.addEventListener("change", changed);
    return () => media.removeEventListener("change", changed);
  }, [query]);
  return wide;
}
