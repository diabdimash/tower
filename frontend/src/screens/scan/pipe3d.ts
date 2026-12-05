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
  indices: Uint32Array;      // 2 triangles a cell
  cellCodes: Uint8Array;     // each cell's reading class, in section order (row-major)
  cells: number;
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

/** The section's outer surface: a closed sheet of cells round the pipe and along it. */
export function pipeSurface(values: ArrayLike<number>, codes: ArrayLike<number>, nCols: number, section: Section, sizes: PipeSizes, depth: number): PipeSurface {
  const rows = section.end - section.first;
  const cells = rows * nCols;
  const radius = new Float32Array(cells);
  const cellCodes = new Uint8Array(cells);
  for (let i = 0; i < rows; i++) {
    for (let j = 0; j < nCols; j++) {
      const at = (section.first + i) * nCols + j;
      cellCodes[i * nCols + j] = codes[at] ?? 0;
      radius[i * nCols + j] = cellRadius(values[at] ?? NaN, codes[at] ?? 0, sizes, depth);
    }
  }
  // A corner's radius: the mean of the cells meeting there (two at the section's ends)
  const corner = (ci: number, cj: number) => {
    let sum = 0;
    let n = 0;
    for (const i of [ci - 1, ci]) {
      if (i < 0 || i >= rows) continue;
      for (const j of [cj - 1, cj]) {
        sum += radius[i * nCols + ((j + nCols) % nCols)]!;
        n += 1;
      }
    }
    return sum / n;
  };
  const lengthMm = rows * sizes.spacingMm;
  const positions = new Float32Array(cells * 12);
  const indices = new Uint32Array(cells * 6);
  for (let i = 0; i < rows; i++) {
    for (let j = 0; j < nCols; j++) {
      const c = i * nCols + j;
      const quad: [number, number][] = [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]];
      quad.forEach(([ci, cj], k) => {
        const r = corner(ci, cj);
        const theta = (cj / nCols) * 2 * Math.PI;
        positions.set([ci * sizes.spacingMm - lengthMm / 2, r * Math.cos(theta), r * Math.sin(theta)], c * 12 + k * 3);
      });
      indices.set([c * 4, c * 4 + 2, c * 4 + 1, c * 4, c * 4 + 3, c * 4 + 2], c * 6);
    }
  }
  return { positions, indices, cellCodes, cells, lengthMm, outerRadiusMm: sizes.innerRadiusMm + sizes.nominalMm };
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
