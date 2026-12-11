// The four corrosion checks and the three remaining life levels as every screen names and colours them.
// No imports, so the plain-TypeScript tests can load it.

export const CHECK_NAME: Record<string, string> = { collapse: "Collapse", burst: "Burst", cf_bottom: "CF bottom", cf_top: "CF top" };
export const CHECK_SHORT: Record<string, string> = { collapse: "Collapse", burst: "Burst", cf_bottom: "CF bot.", cf_top: "CF top" };
export const CHECK_SERIES: Record<string, string> = { collapse: "var(--series-1)", burst: "var(--series-2)", cf_bottom: "var(--series-3)", cf_top: "var(--series-4)" };

/** A check's name inside a sentence: "collapse", "burst", but "CF bottom" keeps its capitals. */
export function checkInSentence(check: string): string {
  return (CHECK_NAME[check] ?? check).replace(/^[A-Z](?![A-Z])/, (c) => c.toLowerCase());
}

// A level's text colour and bar fill. The level itself always comes from the backend.
export const LEVEL_TEXT: Record<string, string> = { red: "text-rl-red", amber: "text-rl-amber", ok: "text-foreground" };
export const LEVEL_BAR: Record<string, string> = { red: "bg-rl-red", amber: "bg-rl-amber", ok: "bg-rl-ok" };
