// The 3D view's geometry, apart from three.js and React: a section of the scan drawn as the pipe's
// wall, each reading a cell out from the inner wall by its thickness (the loss below nominal
// exaggerated on request), its band's colour, and the thinnest valid reading in view. Rows run along
// the pipe (x, centred on the section), columns round it (column j at angle j/nCols of a turn). The
// surface is closed: a cell's corners take the mean radius of the cells meeting there, so steps
// between readings show as slopes rather than gaps. Nothing here judges a reading: valid readings are
// those the backend banded (codes 10 and up); the rest sit at the nominal wall, drawn as excluded.

export type PipeSizes = {
  innerRadiusMm: number;   // the internal diameter's half
  nominalMm: number;       // the nominal wall
  spacingMm: number;       // between rows, along the pipe (s)
};

export type Section = { first: number; end: number };   // rows [first, end)

export type PipeSurface = {
  positions: Float32Array;   // 4 corners a cell, xyz each
  corners: Uint8Array;       // each corner's place in its cell (0 or 1, along then round), for drawing cell edges
  indices: Uint32Array;      // 2 triangles a cell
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

/** The section's outer surface: a closed sheet of cells round the pipe and along it (one pass, no allocation a cell). */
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
  // Each corner's radius once: the mean of the cells meeting there (two at the section's ends)
  const cornerR = new Float32Array((rows + 1) * nCols);
  for (let ci = 0; ci <= rows; ci++) {
    for (let cj = 0; cj < nCols; cj++) {
      const left = (cj - 1 + nCols) % nCols;
      let sum = 0;
      let n = 0;
      if (ci > 0) {
        sum += radius[(ci - 1) * nCols + left]! + radius[(ci - 1) * nCols + cj]!;
        n += 2;
      }
      if (ci < rows) {
        sum += radius[ci * nCols + left]! + radius[ci * nCols + cj]!;
        n += 2;
      }
      cornerR[ci * nCols + cj] = sum / n;
    }
  }
  const cos = new Float32Array(nCols + 1);
  const sin = new Float32Array(nCols + 1);
  for (let j = 0; j <= nCols; j++) {
    cos[j] = Math.cos((j / nCols) * 2 * Math.PI);
    sin[j] = Math.sin((j / nCols) * 2 * Math.PI);
  }
  const lengthMm = rows * sizes.spacingMm;
  const positions = new Float32Array(cells * 12);
  const corners = new Uint8Array(cells * 8);
  const indices = new Uint32Array(cells * 6);
  const DI = [0, 0, 1, 1];   // the quad's corners: (i, j), (i, j+1), (i+1, j+1), (i+1, j)
  const DJ = [0, 1, 1, 0];
  for (let i = 0; i < rows; i++) {
    for (let j = 0; j < nCols; j++) {
      const c = i * nCols + j;
      for (let k = 0; k < 4; k++) {
        const ci = i + DI[k]!;
        const cj = j + DJ[k]!;
        const r = cornerR[ci * nCols + (cj % nCols)]!;
        const p = c * 12 + k * 3;
        positions[p] = ci * sizes.spacingMm - lengthMm / 2;
        positions[p + 1] = r * cos[cj]!;
        positions[p + 2] = r * sin[cj]!;
        corners[c * 8 + k * 2] = DI[k]!;
        corners[c * 8 + k * 2 + 1] = DJ[k]!;
      }
      const v = c * 4;
      const t = c * 6;
      indices[t] = v;
      indices[t + 1] = v + 2;
      indices[t + 2] = v + 1;
      indices[t + 3] = v;
      indices[t + 4] = v + 3;
      indices[t + 5] = v + 2;
    }
  }
  return { positions, corners, indices, cellCodes, radius, cells, rows, cols: nCols, spacingMm: sizes.spacingMm, lengthMm, outerRadiusMm: sizes.innerRadiusMm + sizes.nominalMm };
}

/**
 * The cell a ray (in the pipe's own coordinates) meets first, or null: where it crosses the cylinder
 * at the nominal outer radius, then again at that cell's own radius, so a deep dent is picked right.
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
