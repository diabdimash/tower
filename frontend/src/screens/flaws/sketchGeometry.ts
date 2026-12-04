// The crack sketch's geometry, apart from React: a length of the wall seen
// from the side, the crack drawn in it to scale, and what about the crack
// can't be right, said before anything runs. As the engine reads them (BS7910
// as ported from MATLAB): a surface crack is a half-ellipse a deep and 2c long
// at its surface; an embedded crack's a is its full height, its near edge p
// from the surface.

export type CrackShape = {
  a: number;            // mm
  twoC: number;         // mm
  p: number;            // mm
  wall: number;         // mm (B)
  location: string;     // EXT, INT, EMB, PLT, EPL
  final?: { a: number; twoC: number };   // the crack when it fails, drawn round the same centre
};

export type Sketch = {
  width: number;
  height: number;
  wall: { x: number; y: number; w: number; h: number };
  crack: { cx: number; cy: number; rx: number; ry: number } | null;   // an ellipse, cut to the wall
  final: { cx: number; cy: number; rx: number; ry: number } | null;   // the crack when it fails, if given
  top: string;          // what the wall's upper face is
  bottom: string;
  embedded: boolean;
  problems: string[];   // why this crack can't be assessed as it is
  aOverB: number | null;
  aOver2c: number | null;
};

export const SKETCH_WIDTH = 320;
const PAD_X = 16;
const PAD_Y = 22;

const EMBEDDED = new Set(["EMB", "EPL"]);
const PLATE = new Set(["PLT", "EPL"]);
const fmt = (mm: number) => new Intl.NumberFormat("en-GB", { maximumFractionDigits: 2 }).format(mm);

export function crackSketch(shape: CrackShape): Sketch {
  const { a, twoC, p, wall, location } = shape;
  const embedded = EMBEDDED.has(location);
  const plate = PLATE.has(location);
  const ok = (v: number) => Number.isFinite(v) && v > 0;

  const problems: string[] = [];
  if (!ok(wall)) problems.push("The wall needs a thickness");
  if (!ok(a)) problems.push("The crack needs a depth a");
  if (!ok(twoC)) problems.push("The crack needs a length 2c");
  if (ok(wall) && ok(a)) {
    if (embedded) {
      if (!(p > 0)) problems.push("An embedded crack needs its embedment p");
      else if (a + 2 * p >= wall) {
        problems.push(`a + 2p (${fmt(a + 2 * p)} mm) must be less than the wall (${fmt(wall)} mm): BS7910's limit for an embedded crack`);
      }
    } else if (a >= wall) {
      problems.push(`The crack (a = ${fmt(a)} mm) is as deep as the wall (${fmt(wall)} mm) or deeper`);
    }
  }

  // A length of wall half again the crack's, and at least three walls wide; the same scale both ways
  const finalTwoC = shape.final && ok(shape.final.twoC) ? shape.final.twoC : 0;
  const span = Math.max(ok(twoC) ? Math.max(twoC, finalTwoC) * 1.5 : 0, ok(wall) ? wall * 3 : 0, 1);
  const scale = (SKETCH_WIDTH - 2 * PAD_X) / span;
  const h = ok(wall) ? wall * scale : 0;
  const box = { x: PAD_X, y: PAD_Y, w: SKETCH_WIDTH - 2 * PAD_X, h };
  const cx = PAD_X + box.w / 2;

  let crack: Sketch["crack"] = null;
  if (ok(a) && ok(twoC) && ok(wall)) {
    const rx = (twoC / 2) * scale;
    if (embedded) crack = { cx, cy: box.y + (Math.max(p, 0) + a / 2) * scale, rx, ry: (a / 2) * scale };
    else if (location === "INT") crack = { cx, cy: box.y + h, rx, ry: a * scale };
    else crack = { cx, cy: box.y, rx, ry: a * scale };
  }

  // Grown from where it started: an embedded crack about its centre, a surface crack from its face
  let final: Sketch["final"] = null;
  if (crack && shape.final && ok(shape.final.a) && ok(shape.final.twoC)) {
    const rx = (shape.final.twoC / 2) * scale;
    if (embedded) final = { cx, cy: crack.cy, rx, ry: (shape.final.a / 2) * scale };
    else final = { cx, cy: crack.cy, rx, ry: shape.final.a * scale };
  }

  return {
    width: SKETCH_WIDTH,
    height: h + 2 * PAD_Y,
    wall: box,
    crack,
    final,
    top: plate ? "Surface" : "Outside",
    bottom: plate ? "Back face" : "Inside",
    embedded,
    problems,
    aOverB: ok(a) && ok(wall) ? a / wall : null,
    aOver2c: ok(a) && ok(twoC) ? a / twoC : null,
  };
}
