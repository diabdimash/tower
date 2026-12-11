// A window's readings in thickness bands (rows along the scan, across;
// around the pipe, down), its axial profile above sharing the along axis,
// and its circumferential profile beside it sharing the around axis. The
// profiles are the thinnest valid reading at each position, so they cross at
// the window's thinnest reading, which is ringed.
import { HeatmapChart, LineChart, ScatterChart } from "echarts/charts";
import { GridComponent, MarkLineComponent, TooltipComponent, VisualMapPiecewiseComponent } from "echarts/components";
import * as echarts from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";
import { useEffect, useRef } from "react";

import type { WindowView } from "@/api/client";

import { onSchemeChange, tokens } from "./chartColors";

echarts.use([HeatmapChart, LineChart, ScatterChart, GridComponent, TooltipComponent, MarkLineComponent, VisualMapPiecewiseComponent, CanvasRenderer]);

const ABOVE = 96;    // the axial profile's plot height, px
const SIDE = 120;    // the circumferential profile's plot width
const LEFT = 64;
const GAP = 14;
const BOTTOM = 44;

const one = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const three = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });

export function mapHeight(view: WindowView): number {
  const around = view.readings.circumferential_mm.length;
  return 8 + ABOVE + GAP + Math.min(560, Math.max(240, around * 4)) + BOTTOM;
}

/** Where the check governs, as positions along the window (row indices), and the mean it takes, drawn on its profile. */
export type Marks = {
  colour: string;   // the check's series colour, as a CSS colour
  span?: { from: number; to: number; label: string } | null;
  mean?: { on: "axial" | "circumferential"; mm: number; label: string } | null;
  selected?: [number, number] | null;
};

function option(view: WindowView, height: number, marks: Marks | null): echarts.EChartsCoreOption {
  const t = tokens();
  const r = view.readings;
  const along = r.axial_mm.map((v) => one.format(v));
  const around = r.circumferential_mm.map((v) => one.format(v));
  const mapTop = 8 + ABOVE + GAP;
  const mapHeight = height - mapTop - BOTTOM;
  const colour = (code: number) =>
    code >= 10 ? t.bands[code - 10] : code === 9 ? t.unbanded : code >= 1 && code <= 3 ? t.excluded : "rgba(0,0,0,0)";
  const codes = [...new Set(r.classes.flat())];
  const cells = r.classes.flatMap((row, i) => row.map((code, j) => [i, j, code, r.values[i]?.[j] ?? null]));
  const thin = r.thinnest;
  const axis = { lineStyle: { color: t.grid } };
  const label = { color: t.muted, fontSize: 11 };
  const name = { color: t.muted, fontSize: 11 };
  return {
    animation: false,
    textStyle: { fontFamily: "Geist Variable, Segoe UI, system-ui, sans-serif" },
    grid: [
      { left: LEFT, right: SIDE + GAP + 8, top: mapTop, height: mapHeight },
      { left: LEFT, right: SIDE + GAP + 8, top: 8, height: ABOVE },
      { right: 8, width: SIDE, top: mapTop, height: mapHeight },
    ],
    xAxis: [
      { type: "category", gridIndex: 0, data: along, name: "Along the scan (mm)", nameLocation: "middle", nameGap: 28, nameTextStyle: name, axisLabel: label, axisLine: axis, axisTick: { show: false } },
      { type: "category", gridIndex: 1, data: along, axisLabel: { show: false }, axisTick: { show: false }, axisLine: axis },
      { type: "value", gridIndex: 2, scale: true, splitNumber: 2, name: "mm", nameTextStyle: name, axisLabel: label, splitLine: { lineStyle: { color: t.grid } } },
    ],
    yAxis: [
      { type: "category", gridIndex: 0, data: around, inverse: true, name: "Around the pipe (mm)", nameLocation: "middle", nameGap: 48, nameTextStyle: name, axisLabel: label, axisLine: axis, axisTick: { show: false } },
      { type: "value", gridIndex: 1, scale: true, splitNumber: 2, name: "mm", nameTextStyle: name, axisLabel: label, splitLine: { lineStyle: { color: t.grid } } },
      { type: "category", gridIndex: 2, data: around, inverse: true, axisLabel: { show: false }, axisTick: { show: false }, axisLine: axis },
    ],
    visualMap: {
      type: "piecewise",
      show: false,
      dimension: 2,
      seriesIndex: 0,
      pieces: codes.map((code) => ({ value: code, color: colour(code) })),
    },
    tooltip: {
      trigger: "item",
      backgroundColor: t.surface,
      borderColor: t.grid,
      textStyle: { color: t.text, fontSize: 12 },
      formatter: (p: { seriesIndex: number; data: unknown }) => {
        if (p.seriesIndex === 0 || p.seriesIndex === 1) {
          const [i, j] = p.data as [number, number];
          const value = r.values[i]?.[j] ?? null;
          const code = r.classes[i]?.[j] ?? 0;
          const where = `Row ${r.row_labels[i] ?? i} · column ${r.column_labels[j] ?? j}`;
          const what = value === null ? "no reading" : `<b>${three.format(value)} mm</b> · ${r.class_names[code] ?? ""}`;
          return `${where}<br/>${what}${p.seriesIndex === 1 ? "<br/>The window's thinnest valid reading" : ""}`;
        }
        if (p.seriesIndex === 2) {
          const [i, v] = p.data as [number, number | null];
          return `Thinnest around the pipe at ${along[i]} mm<br/><b>${v === null ? "–" : `${three.format(v)} mm`}</b>`;
        }
        const [v, j] = p.data as [number | null, number];
        return `Thinnest along the window at ${around[j]} mm around<br/><b>${v === null ? "–" : `${three.format(v)} mm`}</b>`;
      },
    },
    series: [
      {
        type: "heatmap", xAxisIndex: 0, yAxisIndex: 0, data: cells, progressive: 0, emphasis: { itemStyle: { borderColor: t.text, borderWidth: 1 } },
        markArea: marks?.span
          ? {
              silent: true,
              itemStyle: { color: "rgba(0,0,0,0)", borderColor: colourOf(marks.colour), borderWidth: 2.5 },
              label: { show: true, position: "insideTop", color: t.text, fontSize: 10, backgroundColor: t.surface, padding: [1, 4], formatter: marks.span.label },
              data: [[{ xAxis: marks.span.from }, { xAxis: marks.span.to }]],
            }
          : undefined,
      },
      {
        type: "scatter", xAxisIndex: 0, yAxisIndex: 0, data: thin ? [[thin.row, thin.col]] : [], symbol: "circle", symbolSize: 12, z: 5,
        itemStyle: { color: "rgba(0,0,0,0)", borderColor: t.text, borderWidth: 2 },
      },
      ...(marks?.selected
        ? [{ type: "scatter", xAxisIndex: 0, yAxisIndex: 0, data: [marks.selected], symbol: "rect", symbolSize: 11, z: 6, silent: true,
             itemStyle: { color: "rgba(0,0,0,0)", borderColor: colourOf("var(--link)"), borderWidth: 2.5 } }]
        : []),
      {
        type: "line", xAxisIndex: 1, yAxisIndex: 1, data: view.axial_profile.map((v, i) => [i, v]), color: t.series, lineStyle: { width: 2 },
        symbolSize: 4, connectNulls: false,
        markLine: {
          silent: true, symbol: "none", label: { show: false },
          data: [
            ...(thin ? [{ xAxis: thin.row, lineStyle: { color: t.muted, type: "dashed" } }] : []),
            ...(marks?.mean?.on === "axial" ? [{ yAxis: marks.mean.mm, lineStyle: { color: colourOf(marks.colour), type: "dashed", width: 1.5 }, label: { show: true, position: "insideEndTop", color: t.text, fontSize: 10, formatter: marks.mean.label } }] : []),
          ],
        },
      },
      {
        type: "line", xAxisIndex: 2, yAxisIndex: 2, data: view.circumferential_profile.map((v, j) => [v, j]), color: t.series, lineStyle: { width: 2 },
        symbolSize: 4, connectNulls: false,
        markLine: {
          silent: true, symbol: "none", label: { show: false },
          data: [
            ...(thin ? [{ yAxis: thin.col, lineStyle: { color: t.muted, type: "dashed" } }] : []),
            ...(marks?.mean?.on === "circumferential" ? [{ xAxis: marks.mean.mm, lineStyle: { color: colourOf(marks.colour), type: "dashed", width: 1.5 }, label: { show: true, position: "end", color: t.text, fontSize: 10, formatter: marks.mean.label } }] : []),
          ],
        },
      },
    ],
  };
}

/** A CSS colour (for example, a token) as the canvas takes it. */
function colourOf(css: string): string {
  const probe = document.createElement("span");
  probe.style.color = css;
  document.body.appendChild(probe);
  const value = getComputedStyle(probe).color;
  probe.remove();
  return value;
}

export default function WindowMap({ view, marks = null, onPick }: { view: WindowView; marks?: Marks | null; onPick?: (row: number, col: number) => void }) {
  const box = useRef<HTMLDivElement>(null);
  const pick = useRef(onPick);
  pick.current = onPick;
  const height = mapHeight(view);
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const chart = echarts.init(el, undefined, { renderer: "canvas" });
    const draw = () => chart.setOption(option(view, height, marks), { notMerge: true });
    draw();
    // a reading clicked is picked (to edit it)
    chart.on("click", (p: { seriesIndex?: number; data?: unknown }) => {
      if (p.seriesIndex !== 0 || !pick.current) return;
      const [i, j] = p.data as [number, number];
      pick.current(i, j);
    });
    const resized = new ResizeObserver(() => chart.resize());
    resized.observe(el);
    const stopWatching = onSchemeChange(draw);
    return () => {
      stopWatching();
      resized.disconnect();
      chart.dispose();
    };
  }, [view, height, marks]);
  return (
    <div
      ref={box}
      role="img"
      aria-label="The window's readings in thickness bands, with its axial and circumferential profiles"
      style={{ height }}
    />
  );
}
