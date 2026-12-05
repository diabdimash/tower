// The 3D view's geometry, apart from three.js and React: a section of the scan drawn as the pipe's
// wall, each reading a cell out from the inner wall by its thickness (the loss below nominal
// exaggerated on request), its band's colour, and the thinnest valid reading in view. Rows run along
// the pipe (x, centred on the section), columns round it (column j at angle j/nCols of a turn). Each
// cell is a flat block at its own radius, as v1 drew them. Nothing here judges a reading: valid
// readings are those the backend banded (codes 10 and up); the rest sit at the nominal wall, drawn as
// excluded.

export type PipeSizes = {
  innerRadiusMm: number;   // the internal diameter's half
  nominalMm: number;       // the nominal wall
  spacingMm: number;       // between rows, along the pipe (s)
};

export type Section = { first: number; end: number };   // rows [first, end)

export type PipeSurface = {
  positions: Float32Array;   // 4 corners a quad (a block's top, a wall between blocks, an end), xyz each
  corners: Uint8Array;       // each corner's place in its quad (0 or 1 each way), for drawing edges
  indices: Uint32Array;      // 2 triangles a quad
  quadCell: Uint32Array;     // the cell whose colour each quad takes
  quads: number;
  walls: boolean;            // whether the walls between blocks are drawn (not for very large sections)
  cellCodes: Uint8Array;     // each cell's reading class, in section order (row-major)
  radius: Float32Array;      // each cell's radius as drawn
  cells: number;
  rows: number;
  cols: number;
  spacingMm: number;
  lengthMm: number;          // the section's length
  outerRadiusMm: number;     // inner radius + nominal wall
};

const VALID = 10;   // reading classes from 10 are the bands; below are kinds of excluded reading

/** The rows a section of about lengthMm takes, centred on a row, kept inside the scan. */
export function sectionAround(nRows: number, centreRow: number, lengthMm: number, spacingMm: number): Section {
  const rows = Math.max(2, Math.min(nRows, Math.round(lengthMm / Math.max(spacingMm, 1e-9))));
  const first = Math.max(0, Math.min(nRows - rows, Math.round(centreRow - rows / 2)));
  return { first, end: first + rows };
}

/** The thinnest valid reading in the rows, as [row, col], or null. */
export function thinnestIn(values: ArrayLike<number>, codes: ArrayLike<number>, nCols: number, section: Section): [number, number] | null {
  let best = -1;
  for (let i = section.first * nCols; i < section.end * nCols; i++) {
    if ((codes[i] ?? 0) < VALID) continue;
    if (best < 0 || values[i]! < values[best]!) best = i;
  }
  return best < 0 ? null : [Math.floor(best / nCols), best % nCols];
}

/** How far out from the axis a cell is: the inner wall plus its reading, the loss scaled by `depth`; excluded at nominal. */
export function cellRadius(value: number, code: number, sizes: PipeSizes, depth: number): number {
  const nominal = sizes.innerRadiusMm + sizes.nominalMm;
  if (code < VALID || !Number.isFinite(value)) return nominal;
  const r = nominal + depth * (value - sizes.nominalMm);
  return Math.max(sizes.innerRadiusMm + 0.05 * sizes.nominalMm, r);   // never through the inner wall
}

/** Above this many cells a section is drawn without the walls between blocks: its cells are too small on screen for them to show. */
export const MAX_WALLED_CELLS = 250_000;
const WALL_EPS_MM = 0.01;

/**
 * The section as blocks, as v1 drew them: each cell flat at its own radius, a wall between neighbours
 * where they differ (coloured as the higher one, its side), and at the section's two ends the wall's
 * thickness from the inner wall out. Built in one pass with no allocation a cell.
 */
export function pipeSurface(values: ArrayLike<number>, codes: ArrayLike<number>, nCols: number, section: Section, sizes: PipeSizes, depth: number): PipeSurface {
  const rows = section.end - section.first;
  const cells = rows * nCols;
  const radius = new Float32Array(cells);
  const cellCodes = new Uint8Array(cells);
  for (let c = 0; c < cells; c++) {
    const at = section.first * nCols + c;
    const code = codes[at] ?? 0;
    cellCodes[c] = code;
    radius[c] = cellRadius(values[at] ?? NaN, code, sizes, depth);
  }
  const walls = cells <= MAX_WALLED_CELLS;
  // Room for every quad there could be: tops, a wall round and along each cell, the two end rings
  const most = cells + (walls ? 2 * cells : 0) + 2 * nCols;
  const positions = new Float32Array(most * 12);
  const corners = new Uint8Array(most * 8);
  const quadCell = new Uint32Array(most);
  const cos = new Float32Array(nCols + 1);
  const sin = new Float32Array(nCols + 1);
  for (let j = 0; j <= nCols; j++) {
    cos[j] = Math.cos((j / nCols) * 2 * Math.PI);
    sin[j] = Math.sin((j / nCols) * 2 * Math.PI);
  }
  const lengthMm = rows * sizes.spacingMm;
  const xOf = (i: number) => i * sizes.spacingMm - lengthMm / 2;
  let q = 0;
  // A quad from four (x, r, angle index) corners, in order round its edge; (u, v) for the edge lines
  const quad = (cell: number, x0: number, x1: number, r00: number, r01: number, r10: number, r11: number, j0: number, j1: number) => {
    const p = q * 12;
    const pts: [number, number, number][] = [[x0, r00, j0], [x0, r01, j1], [x1, r11, j1], [x1, r10, j0]];
    for (let k = 0; k < 4; k++) {
      const [x, r, j] = pts[k]!;
      positions[p + k * 3] = x;
      positions[p + k * 3 + 1] = r * cos[j]!;
      positions[p + k * 3 + 2] = r * sin[j]!;
    }
    corners.set([0, 0, 0, 1, 1, 1, 1, 0], q * 8);
    quadCell[q] = cell;
    q += 1;
  };
  for (let i = 0; i < rows; i++) {
    for (let j = 0; j < nCols; j++) {
      const c = i * nCols + j;
      const r = radius[c]!;
      quad(c, xOf(i), xOf(i + 1), r, r, r, r, j, j + 1);   // its top
      if (!walls) continue;
      const round = i * nCols + ((j + 1) % nCols);        // the next cell round: a wall at angle j+1
      const rr = radius[round]!;
      if (Math.abs(rr - r) > WALL_EPS_MM) quad(rr > r ? round : c, xOf(i), xOf(i + 1), r, rr, r, rr, j + 1, j + 1);
      if (i + 1 < rows) {                                  // the next cell along: a wall at row i+1
        const along = c + nCols;
        const ra = radius[along]!;
        if (Math.abs(ra - r) > WALL_EPS_MM) quad(ra > r ? along : c, xOf(i + 1), xOf(i + 1), r, r, ra, ra, j, j + 1);
      }
    }
  }
  // The ends: the wall's thickness from the inner wall to each end cell
  const rIn = sizes.innerRadiusMm;
  for (let j = 0; j < nCols; j++) {
    const first = j;
    const last = (rows - 1) * nCols + j;
    quad(first, xOf(0), xOf(0), rIn, rIn, radius[first]!, radius[first]!, j, j + 1);
    quad(last, xOf(rows), xOf(rows), rIn, rIn, radius[last]!, radius[last]!, j, j + 1);
  }
  const indices = new Uint32Array(q * 6);
  for (let k = 0; k < q; k++) {
    const v = k * 4;
    indices.set([v, v + 2, v + 1, v, v + 3, v + 2], k * 6);
  }
  return {
    positions: positions.subarray(0, q * 12), corners: corners.subarray(0, q * 8), indices, quadCell: quadCell.subarray(0, q), quads: q,
    cellCodes, radius, cells, rows, cols: nCols, walls, spacingMm: sizes.spacingMm, lengthMm, outerRadiusMm: sizes.innerRadiusMm + sizes.nominalMm,
  };
}

/**
 * The cell a ray (in the pipe's own coordinates) meets first, or null: where it crosses the cylinder
 * at the nominal outer radius, then again at that cell's own radius, so a block in a deep dent is picked right.
 * No triangle is tested, so it stays quick at hundreds of thousands of cells.
 */
export function cellUnderRay(origin: [number, number, number], dir: [number, number, number], surface: PipeSurface): number | null {
  const at = (R: number): [number, number] | null => {
    const [, oy, oz] = origin;
    const [dx, dy, dz] = dir;
    const a = dy * dy + dz * dz;
    if (a < 1e-12) return null;
    const b = 2 * (oy * dy + oz * dz);
    const c = oy * oy + oz * oz - R * R;
    const disc = b * b - 4 * a * c;
    if (disc < 0) return null;
    const t = (-b - Math.sqrt(disc)) / (2 * a);
    if (t < 0) return null;
    const x = origin[0] + t * dx;
    const row = Math.floor((x + surface.lengthMm / 2) / surface.spacingMm);
    if (row < 0 || row >= surface.rows) return null;
    let angle = Math.atan2(origin[2] + t * dz, origin[1] + t * dy);
    if (angle < 0) angle += 2 * Math.PI;
    const col = Math.min(surface.cols - 1, Math.floor((angle / (2 * Math.PI)) * surface.cols));
    return [row, col];
  };
  const first = at(surface.outerRadiusMm);
  if (!first) return null;
  const again = at(surface.radius[first[0] * surface.cols + first[1]]!) ?? first;
  return again[0] * surface.cols + again[1];
}

/** Where a cell's middle is on the surface, for a marker. */
export function cellCentre(row: number, col: number, section: Section, nCols: number, sizes: PipeSizes, radiusMm: number): [number, number, number] {
  const lengthMm = (section.end - section.first) * sizes.spacingMm;
  const theta = ((col + 0.5) / nCols) * 2 * Math.PI;
  return [(row - section.first + 0.5) * sizes.spacingMm - lengthMm / 2, radiusMm * Math.cos(theta), radiusMm * Math.sin(theta)];
}

/**
 * The spacing between rows, from the scan's own row positions where they are numbers (the median step,
 * so a gap or a repeated label doesn't skew it), else the inputs' s. The drawing then matches the
 * positions the Readings tab shows.
 */
export function rowSpacing(rowLabels: string[], fallbackMm: number): { mm: number; fromScan: boolean } {
  const at = rowLabels.map((l) => Number.parseFloat(l));
  const steps: number[] = [];
  for (let i = 1; i < at.length; i++) {
    const d = at[i]! - at[i - 1]!;
    if (Number.isFinite(d) && d > 0) steps.push(d);
  }
  if (steps.length < Math.max(1, (rowLabels.length - 1) / 2)) return { mm: fallbackMm, fromScan: false };
  steps.sort((a, b) => a - b);
  return { mm: steps[Math.floor(steps.length / 2)]!, fromScan: true };
}
