// Numbers as every screen writes them: one locale, so a count or a thickness reads the same everywhere.
// No imports, so the plain-TypeScript tests can load it.

export const LOCALE = "en-GB";

export const count = new Intl.NumberFormat(LOCALE, { maximumFractionDigits: 0 });

/** "1 scan", "1,204 scans"; `many` where the plural isn't just an added s ("1 study", "2 studies"). */
export function plural(n: number, one: string, many = `${one}s`): string {
  return `${count.format(n)} ${n === 1 ? one : many}`;
}
