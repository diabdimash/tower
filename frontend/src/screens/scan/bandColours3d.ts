// The 3D view's colours: the same thickness bands as the grid (one set of bands for screen, export
// and 3D, M4), drawn strong rather than as the grid's pale cell backgrounds, from red where the wall
// is thinnest through amber and yellow to green at nominal and teal above it, as v1's viewer ran from
// red to green. Excluded readings are grey, missing ones darker grey.
export const BAND_3D: Record<number, string> = {
  10: "#9f1d1d",   // below 60% of nominal
  11: "#e0442b",   // 60-82%
  12: "#f08c21",   // 82-88%
  13: "#f2c230",   // 88-94%
  14: "#a9c83c",   // 94-99.5%
  15: "#3f9e57",   // 99.5-105%
  16: "#1f8a8a",   // 105-200%
};
export const EXCLUDED_3D = "#a8a49b";
export const NO_READING_3D = "#6e6b65";

export function colour3d(code: number): string {
  return BAND_3D[code] ?? (code === 0 ? NO_READING_3D : EXCLUDED_3D);
}
