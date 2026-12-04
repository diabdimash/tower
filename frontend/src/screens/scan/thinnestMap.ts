// A scan's reading classes drawn small (the scan list's preview, the Readings strip): each block of
// pixels takes the thinnest band of the readings in it, excluded where none is valid. Along the scan
// runs across, round the pipe down, as the grid's rows and columns.

export function drawThinnest(el: HTMLCanvasElement | null, classes: Uint8Array, rows: number, cols: number) {
  const ctx = el?.getContext("2d");
  if (!el || !ctx) return;
  const style = getComputedStyle(el);
  const colour = (name: string) => style.getPropertyValue(name).trim() || "#ccc";
  const bands = Array.from({ length: 7 }, (_, i) => colour(`--band-${i}`));
  const W = el.width;
  const H = el.height;
  const across = Math.min(W, rows);
  const down = Math.min(H, cols);
  const cw = W / across;
  const ch = H / down;
  ctx.fillStyle = colour("--excluded");
  ctx.fillRect(0, 0, W, H);
  for (let x = 0; x < across; x++) {
    const r0 = Math.floor((x * rows) / across);
    const r1 = Math.max(r0 + 1, Math.floor(((x + 1) * rows) / across));
    for (let y = 0; y < down; y++) {
      const c0 = Math.floor((y * cols) / down);
      const c1 = Math.max(c0 + 1, Math.floor(((y + 1) * cols) / down));
      let thinnest = 99;
      for (let r = r0; r < r1; r++) for (let c = c0; c < c1; c++) {
        const k = classes[r * cols + c]!;
        if (k >= 10 && k < thinnest) thinnest = k;
      }
      if (thinnest === 99) continue;
      ctx.fillStyle = bands[thinnest - 10]!;
      ctx.fillRect(Math.floor(x * cw), Math.floor(y * ch), Math.ceil(cw), Math.ceil(ch));
    }
  }
}
