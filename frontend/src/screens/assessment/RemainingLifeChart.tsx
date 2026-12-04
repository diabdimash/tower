// Each check's remaining life along the scan, one strip per check (small
// multiples: four lines on one plot can't be told apart), sharing the
// position axis and crosshair. The levels the backend judges remaining life
// by are shaded behind, and each check's lowest is marked with its value. A
// CF check's sensitivity study, when asked for, is a second, dashed line in
// its strip (each window's critical remaining life, as v1 draws it).
import { LineChart } from "echarts/charts";
import {
  AxisPointerComponent,
  DataZoomComponent,
  GridComponent,
  LegendComponent,
  MarkAreaComponent,
  MarkPointComponent,
  TitleComponent,
  TooltipComponent,
} from "echarts/components";
import * as echarts from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";
import { useEffect, useRef } from "react";

import type { CheckName, RemainingLifeLimits } from "@/api/client";

import { onSchemeChange, tokens } from "./chartColors";
import type { chartRows } from "./results";

echarts.use([
  LineChart, GridComponent, LegendComponent, TooltipComponent, DataZoomComponent, MarkAreaComponent, MarkPointComponent,
  TitleComponent, AxisPointerComponent, CanvasRenderer,
]);

type Rows = ReturnType<typeof chartRows>;

const STRIP = 110;    // plot height of each check, px
const ALONE = 200;    // a check drawn on its own (its tab) gets more room
const stripOf = (rows: unknown[]) => (rows.length === 1 ? ALONE : STRIP);
const TITLE = 34;     // above each plot: the check's name
const AXIS = 44;      // below the last: the position axis and its name
const SLIDER = 34;    // a zoom slider once there are many windows
const MANY = 80;

const oneDp = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

/** Each check in its own series colour, in a fixed order (collapse, burst, CF bottom, CF top). */
function checkColour(t: ReturnType<typeof tokens>, check: string): string {
  return ({ collapse: t.series, burst: t.series2, cf_bottom: t.series3, cf_top: t.series4 } as Record<string, string>)[check] ?? t.series;
}

export const sensitivityName = (label: string) => `${label} sensitivity study`;

function option(rows: Rows, limits: RemainingLifeLimits): echarts.EChartsCoreOption {
  const t = tokens();
  const font = "Geist Variable, Segoe UI, system-ui, sans-serif";
  const positions = rows.flatMap((r) => r.points.map((p) => p.position)).filter((p): p is number => p !== null);
  const many = Math.max(0, ...rows.map((r) => r.points.length)) > MANY;
  const xMin = Math.min(0, ...positions);   // from the scan's start
  const xMax = Math.max(...positions);
  const strip = stripOf(rows);
  const top = (i: number) => i * (strip + TITLE) + TITLE;
  const last = rows.length - 1;
  return {
    animation: false,
    textStyle: { fontFamily: font },
    title: rows.map((r, i) => ({
      text: r.label,
      left: 0,
      top: top(i) - TITLE + 6,
      textStyle: { fontSize: 12, fontWeight: 600, color: t.text },
    })),
    // two lines in a strip: say which is which
    legend: rows.flatMap((r, i) =>
      r.sensitivity
        ? [{
            data: [r.label, sensitivityName(r.label)],
            top: top(i) - TITLE + 4,
            right: 64,
            selectedMode: false,
            itemWidth: 22,
            itemHeight: 8,
            textStyle: { color: t.muted, fontSize: 11 },
          }]
        : []),
    grid: rows.map((_, i) => ({ left: 44, right: 64, top: top(i), height: strip })),
    xAxis: rows.map((_, i) => ({
      type: "value",
      gridIndex: i,
      min: xMin,
      max: xMax,
      name: i === last ? "Position along the scan (mm)" : undefined,
      nameLocation: "middle",
      nameGap: 28,
      nameTextStyle: { color: t.muted, fontSize: 11 },
      axisLabel: { show: i === last, showMaxLabel: false, color: t.muted, fontSize: 11 },
      axisLine: { lineStyle: { color: t.grid } },
      axisTick: { show: i === last, lineStyle: { color: t.grid } },
      splitLine: { show: false },
    })),
    yAxis: rows.map((_, i) => ({
      type: "value",
      gridIndex: i,
      min: 0,
      max: yMax(rows, limits),
      splitNumber: 3,
      axisLabel: { color: t.muted, fontSize: 11 },
      splitLine: { lineStyle: { color: t.grid } },
    })),
    axisPointer: { link: [{ xAxisIndex: "all" }], lineStyle: { color: t.muted } },
    tooltip: {
      trigger: "axis",
      backgroundColor: t.surface,
      borderColor: t.grid,
      textStyle: { color: t.text, fontSize: 12 },
      formatter: (params: unknown) => {
        // the crosshair is shared, so every check at this position is listed
        const all = (params as { data: [number, number | null, number]; seriesName: string; seriesIndex: number }[])
          .slice()
          .sort((a, b) => a.seriesIndex - b.seriesIndex);
        const first = all[0];
        if (!first) return "";
        const [position, , window] = first.data;
        const lines = all.map(({ seriesName, data: [, years] }) => `${seriesName}&nbsp;&nbsp;<b>${years === null ? "–" : `${oneDp.format(years)} years`}</b>`);
        return [`Window ${window} · ${oneDp.format(position)} mm`, ...lines].join("<br/>");
      },
    },
    dataZoom: many
      ? [
          // a slider only: zooming on the wheel would stop the page scrolling over the chart
          {
            type: "slider", xAxisIndex: rows.map((_, i) => i), bottom: 6, height: 18,
            borderColor: t.grid, textStyle: { color: t.muted, fontSize: 11 }, labelFormatter: (v: number) => oneDp.format(v),
          },
        ]
      : [],
    series: rows.flatMap((r, i) => {
      const low = r.answer?.remaining_life_years;
      const at = r.answer?.position_mm;
      const sensitivity = r.sensitivity
        ? [{
            type: "line",
            name: sensitivityName(r.label),
            xAxisIndex: i,
            yAxisIndex: i,
            data: r.points.filter((p) => p.position !== null).map((p) => [p.position, p.sensitivity, p.window]),
            color: t.ink2,
            lineStyle: { width: 1.5, type: [2, 3] },
            showSymbol: false,
            connectNulls: false,
            z: 1,
          }]
        : [];
      return [{
        type: "line",
        name: r.label,
        xAxisIndex: i,
        yAxisIndex: i,
        data: r.points.filter((p) => p.position !== null).map((p) => [p.position, p.years, p.window]),
        color: checkColour(t, r.check),
        lineStyle: { width: 2 },
        showSymbol: r.points.length <= MANY,
        symbolSize: 6,
        emphasis: { scale: 1.4 },
        connectNulls: false,
        markArea: {
          silent: true,
          data: [
            [
              { yAxis: 0, itemStyle: { color: t.red }, label: { show: true, position: "right", color: t.redInk, fontSize: 10, formatter: `below ${limits.red_below}` } },
              { yAxis: limits.red_below },
            ],
            [
              { yAxis: limits.red_below, itemStyle: { color: t.amber }, label: { show: true, position: "right", color: t.amberInk, fontSize: 10, formatter: `below ${limits.amber_below}` } },
              { yAxis: limits.amber_below },
            ],
          ],
        },
        markPoint:
          low === null || low === undefined || at === null || at === undefined
            ? undefined
            : {
                symbol: "circle",
                symbolSize: 10,
                itemStyle: { color: checkColour(t, r.check), borderColor: t.surface, borderWidth: 2 },
                // under the lowest point, where the line never is (above it when that would leave the plot)
                label: { show: true, position: low < 0.2 * yMax(rows, limits) ? "top" : "bottom", distance: 6, color: t.text, fontSize: 11, fontWeight: 600, formatter: `${oneDp.format(low)} y` },
                data: [{ coord: [at, low], name: "lowest" }],
              },
      }, ...sensitivity];
    }),
  };
}

function yMax(rows: Rows, limits: RemainingLifeLimits): number {
  const most = Math.max(limits.amber_below, ...rows.flatMap((r) => r.points.flatMap((p) => [p.years ?? 0, p.sensitivity ?? 0])));
  return Math.ceil((most * 1.1) / 10) * 10;
}

/** Every check on one plot (the Overview), each in its colour, the levels shaded behind and each lowest marked. */
function combinedOption(rows: Rows, limits: RemainingLifeLimits): echarts.EChartsCoreOption {
  const one = option(rows.map((r) => ({ ...r, sensitivity: false })), limits) as {
    series: { xAxisIndex: number; yAxisIndex: number; markArea?: unknown }[];
    xAxis: object[];
    yAxis: object[];
    grid: object[];
    [k: string]: unknown;
  };
  const t = tokens();
  const last = rows.length - 1;
  return {
    ...one,
    title: [],
    legend: [{ data: rows.map((r) => r.label), top: 0, right: 64, itemWidth: 16, itemHeight: 3, textStyle: { color: t.muted, fontSize: 11 } }],
    grid: [{ left: 44, right: 64, top: 26, height: COMBINED }],
    xAxis: [{ ...one.xAxis[last], gridIndex: 0 }],
    yAxis: [{ ...one.yAxis[0], gridIndex: 0, splitNumber: 4 }],
    dataZoom: (one.dataZoom as object[] | undefined)?.map((z) => ({ ...z, xAxisIndex: [0] })) ?? [],
    // the lowests often fall at one window: their dots only, the tabs name the values
    series: one.series.map((s, i) => {
      const point = (s as { markPoint?: { label?: object } }).markPoint;
      return { ...s, xAxisIndex: 0, yAxisIndex: 0, markArea: i === 0 ? s.markArea : undefined, markPoint: point ? { ...point, label: { show: false } } : undefined };
    }),
  };
}

const COMBINED = 240;

export function chartHeight(rows: Rows, combined = false): number {
  if (combined) return 26 + COMBINED + AXIS + (Math.max(0, ...rows.map((r) => r.points.length)) > MANY ? SLIDER : 0);
  const many = Math.max(0, ...rows.map((r) => r.points.length)) > MANY;
  return rows.length * (stripOf(rows) + TITLE) + AXIS + (many ? SLIDER : 0);
}

/** The check with the lowest remaining life at a window (the first, on a tie). */
function lowestAt(rows: Rows, window: number): string {
  let best = rows[0]!;
  let years = Infinity;
  for (const r of rows) {
    const y = r.points.find((p) => p.window === window)?.years;
    if (y !== null && y !== undefined && y < years) [best, years] = [r, y];
  }
  return best.check;
}

/** The window nearest a position along the scan. */
function nearest(points: Rows[number]["points"], position: number): number | null {
  let best: { window: number; distance: number } | null = null;
  for (const p of points) {
    if (p.position === null) continue;
    const distance = Math.abs(p.position - position);
    if (!best || distance < best.distance) best = { window: p.window, distance };
  }
  return best?.window ?? null;
}

type Props = { rows: Rows; limits: RemainingLifeLimits; onPick?: (check: CheckName, window: number) => void; combined?: boolean };

export default function RemainingLifeChart({ rows, limits, onPick, combined = false }: Props) {
  const box = useRef<HTMLDivElement>(null);
  const pick = useRef(onPick);
  pick.current = onPick;
  useEffect(() => {
    const el = box.current;
    if (!el || rows.length === 0) return;
    const chart = echarts.init(el, undefined, { renderer: "canvas" });
    const draw = () => chart.setOption(combined ? combinedOption(rows, limits) : option(rows, limits), { notMerge: true });
    draw();
    // A click anywhere in a check's strip opens the window nearest it (points may be too many to show)
    const zr = chart.getZr();
    // one plot holds every check when combined: a click picks the window nearest it on the lowest check there
    const stripAt = (x: number, y: number) => (combined ? (chart.containPixel({ gridIndex: 0 }, [x, y]) ? 0 : -1) : rows.findIndex((_, i) => chart.containPixel({ gridIndex: i }, [x, y])));
    zr.on("click", (e: { offsetX: number; offsetY: number }) => {
      const i = stripAt(e.offsetX, e.offsetY);
      const row = rows[i];
      if (!row || !pick.current) return;
      const [position] = chart.convertFromPixel({ gridIndex: i }, [e.offsetX, e.offsetY]) as number[];   // [x, y] in that strip
      const window = position === undefined ? null : nearest(row.points, position);
      if (window === null) return;
      const check = combined ? lowestAt(rows, window) : row.check;
      pick.current(check as CheckName, window);
    });
    zr.on("mousemove", (e: { offsetX: number; offsetY: number }) => {
      zr.setCursorStyle(pick.current && stripAt(e.offsetX, e.offsetY) >= 0 ? "pointer" : "default");
    });
    const resized = new ResizeObserver(() => chart.resize());
    resized.observe(el);
    const stopWatching = onSchemeChange(draw);
    return () => {
      stopWatching();
      resized.disconnect();
      chart.dispose();
    };
  }, [rows, limits, combined]);
  if (rows.length === 0) return <p className="text-sm text-muted-foreground">No check was run.</p>;
  return (
    <div
      ref={box}
      role="img"
      aria-label="Remaining life along the scan, per check; choose a position to open that window"
      style={{ height: chartHeight(rows, combined) }}
    />
  );
}
