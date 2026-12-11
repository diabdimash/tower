// The 3D view's geometry, apart from three.js and React: a section of the scan drawn as the pipe's
// wall, each reading a block as thick as the reading (the loss below nominal exaggerated on request),
// in its band's colour, and the thinnest valid reading in view. Rows run along the pipe (x, centred on
// the section), columns round it (column j at angle j/nCols of a turn). Each cell is a block, as v1
// drew them, with an outer face and an inner face; the loss is drawn on the outside (the bore stays
// round, as v1 drew it) or on the inside (the outside stays round, for internal loss). Nothing here
// judges a reading: valid readings are those the backend banded (codes 10 and up); the rest are drawn
// at the nominal wall, as excluded.

export type PipeSizes = {
  innerRadiusMm: number;   // the internal diameter's half
  nominalMm: number;       // the nominal wall
  spacingMm: number;       // between rows, along the pipe (s)
};

/** Which face shows the loss: the outer (the bore stays round) or the inner (the outside stays round). */
export type Side = "outside" | "inside";

export type Section = { first: number; end: number };   // rows [first, end)

export type PipeSurface = {
  positions: Float32Array;   // 4 corners a quad (a block's face, a wall between blocks, an end), xyz each
  corners: Uint8Array;       // each corner's place in its quad (0 or 1 each way), for drawing edges
  indices: Uint32Array;      // 2 triangles a quad
  quadCell: Uint32Array;     // the cell whose colour each quad takes
  quads: number;
  full: boolean;             // blocks with both faces and walls; false for very large sections (the loss's face only)
  side: Side;
  cellCodes: Uint8Array;     // each cell's reading class, in section order (row-major)
  inner: Float32Array;       // each cell's inner and outer radius as drawn
  outer: Float32Array;
  radius: Float32Array;      // the face that shows the loss: outer or inner
  cells: number;
  rows: number;
  cols: number;
  spacingMm: number;
  lengthMm: number;          // the section's length
  innerRadiusMm: number;     // the nominal bore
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

/**
 * A cell's inner and outer radius as drawn: as thick as its reading, the loss scaled by `depth` and
 * never under 5% of the wall; excluded readings at the nominal wall. The loss is taken off the side asked for.
 */
export function cellRadii(value: number, code: number, sizes: PipeSizes, depth: number, side: Side): [number, number] {
  const rIn = sizes.innerRadiusMm;
  const rOut = rIn + sizes.nominalMm;
  const drawn = code < VALID || !Number.isFinite(value) ? sizes.nominalMm : Math.max(0.05 * sizes.nominalMm, sizes.nominalMm + depth * (value - sizes.nominalMm));
  return side === "outside" ? [rIn, rIn + drawn] : [rOut - drawn, rOut];
}

/** Above this many cells a section is drawn as the loss's face only: its cells are too small on screen for walls to show. */
export const MAX_FULL_CELLS = 250_000;
const WALL_EPS_MM = 0.01;

/**
 * The section as blocks, as v1 drew them: each cell with an outer and an inner face, a wall between
 * neighbours where they differ (coloured as the one standing proud, its side), and at the section's two
 * ends the wall's thickness. Built in one pass with no allocation a cell.
 */
export function pipeSurface(values: ArrayLike<number>, codes: ArrayLike<number>, nCols: number, section: Section, sizes: PipeSizes, depth: number, side: Side = "outside"): PipeSurface {
  const rows = section.end - section.first;
  const cells = rows * nCols;
  const inner = new Float32Array(cells);
  const outer = new Float32Array(cells);
  const cellCodes = new Uint8Array(cells);
  for (let c = 0; c < cells; c++) {
    const at = section.first * nCols + c;
    const code = codes[at] ?? 0;
    cellCodes[c] = code;
    const [ri, ro] = cellRadii(values[at] ?? NaN, code, sizes, depth, side);
    inner[c] = ri;
    outer[c] = ro;
  }
  const radius = side === "outside" ? outer : inner;
  const full = cells <= MAX_FULL_CELLS;
  // Room for every quad there could be: two faces and two walls a cell (walls on one side only, as the
  // other is round), and the ends
  const most = (full ? 4 * cells : cells) + 2 * nCols;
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
  // The cell standing proud of the other on the loss's face: further out outside, further in inside
  const proud = (a: number, b: number) => (side === "outside" ? (radius[a]! >= radius[b]! ? a : b) : radius[a]! <= radius[b]! ? a : b);
  for (let i = 0; i < rows; i++) {
    for (let j = 0; j < nCols; j++) {
      const c = i * nCols + j;
      const r = radius[c]!;
      quad(c, xOf(i), xOf(i + 1), r, r, r, r, j, j + 1);   // the loss's face
      if (!full) continue;
      const other = side === "outside" ? inner[c]! : outer[c]!;
      quad(c, xOf(i), xOf(i + 1), other, other, other, other, j, j + 1);   // the round face
      const round = i * nCols + ((j + 1) % nCols);         // the next cell round: a wall at angle j+1
      const rr = radius[round]!;
      if (Math.abs(rr - r) > WALL_EPS_MM) quad(proud(c, round), xOf(i), xOf(i + 1), r, rr, r, rr, j + 1, j + 1);
      if (i + 1 < rows) {                                   // the next cell along: a wall at row i+1
        const along = c + nCols;
        const ra = radius[along]!;
        if (Math.abs(ra - r) > WALL_EPS_MM) quad(proud(c, along), xOf(i + 1), xOf(i + 1), r, r, ra, ra, j, j + 1);
      }
    }
  }
  // The ends: the wall's thickness, inner face to outer
  for (let j = 0; j < nCols; j++) {
    const first = j;
    const last = (rows - 1) * nCols + j;
    quad(first, xOf(0), xOf(0), inner[first]!, inner[first]!, outer[first]!, outer[first]!, j, j + 1);
    quad(last, xOf(rows), xOf(rows), inner[last]!, inner[last]!, outer[last]!, outer[last]!, j, j + 1);
  }
  const indices = new Uint32Array(q * 6);
  for (let k = 0; k < q; k++) {
    const v = k * 4;
    indices.set([v, v + 2, v + 1, v, v + 3, v + 2], k * 6);
  }
  return {
    positions: positions.subarray(0, q * 12), corners: corners.subarray(0, q * 8), indices, quadCell: quadCell.subarray(0, q), quads: q,
    full, side, cellCodes, inner, outer, radius, cells, rows, cols: nCols, spacingMm: sizes.spacingMm, lengthMm,
    innerRadiusMm: sizes.innerRadiusMm, outerRadiusMm: sizes.innerRadiusMm + sizes.nominalMm,
  };
}

/**
 * The cell a ray (in the pipe's own coordinates) meets first, and which face it meets, or null. From
 * outside the pipe: where it crosses the outer wall, or (in through an open end) the bore from inside.
 * From inside the bore: where it meets the bore. Each found at the nominal radius, then again at that
 * cell's own, so a block in a deep dent is picked right. No triangle is tested, so it stays quick at
 * hundreds of thousands of cells.
 */
export function cellUnderRay(origin: [number, number, number], dir: [number, number, number], surface: PipeSurface): number | null {
  const [, oy, oz] = origin;
  const [dx, dy, dz] = dir;
  const a = dy * dy + dz * dz;
  if (a < 1e-12) return null;
  const roots = (R: number): [number, number] | null => {
    const b = 2 * (oy * dy + oz * dz);
    const c = oy * oy + oz * oz - R * R;
    const disc = b * b - 4 * a * c;
    if (disc < 0) return null;
    const s = Math.sqrt(disc);
    return [(-b - s) / (2 * a), (-b + s) / (2 * a)];
  };
  const cellAt = (t: number): number | null => {
    if (t < 0) return null;
    const row = Math.floor((origin[0] + t * dx + surface.lengthMm / 2) / surface.spacingMm);
    if (row < 0 || row >= surface.rows) return null;
    let angle = Math.atan2(oz + t * dz, oy + t * dy);
    if (angle < 0) angle += 2 * Math.PI;
    return row * surface.cols + Math.min(surface.cols - 1, Math.floor((angle / (2 * Math.PI)) * surface.cols));
  };
  // The outer face from outside: the near crossing, again at the cell's own radius
  const fromOutside = (): number | null => {
    const near = roots(surface.outerRadiusMm);
    const cell = near ? cellAt(near[0]) : null;
    if (cell === null) return null;
    const again = roots(surface.outer[cell]!);
    return (again && cellAt(again[0])) ?? cell;
  };
  // The bore from inside: the far crossing, again at the cell's own radius
  const fromInside = (): number | null => {
    const far = roots(surface.innerRadiusMm);
    const cell = far ? cellAt(far[1]) : null;
    if (cell === null) return null;
    const again = roots(surface.inner[cell]!);
    return (again && cellAt(again[1])) ?? cell;
  };
  const inBore = oy * oy + oz * oz < surface.innerRadiusMm * surface.innerRadiusMm;
  return inBore ? fromInside() : (fromOutside() ?? fromInside());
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
