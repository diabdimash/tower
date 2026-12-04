// An answer's four charts: the crack's growth (a and 2c by year, two strips
// sharing the year axis rather than two scales on one), the FAD with the
// crack's path, ΔK by year, and the stress histogram it was assessed against.
// Loaded in its own chunk, with ECharts, when results are first shown.
import { BarChart, LineChart, ScatterChart } from "echarts/charts";
import { AxisPointerComponent, GridComponent, LegendComponent, MarkLineComponent, TitleComponent, TooltipComponent } from "echarts/components";
import * as echarts from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";
import { useEffect, useRef, type ReactNode } from "react";

import type { GrowthHistory, HistogramBins } from "@/api/client";

import { onSchemeChange, tokens } from "../assessment/chartColors";
import { chartData } from "./answers";

echarts.use([
  LineChart, ScatterChart, BarChart, GridComponent, LegendComponent, TooltipComponent, MarkLineComponent, TitleComponent,
  AxisPointerComponent, CanvasRenderer,
]);

type T = ReturnType<typeof tokens>;
const FONT = "Inter Variable, ui-sans-serif, system-ui, sans-serif";
const n1 = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
const n2 = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 2 });
const n3 = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });
const count = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });

const axis = (t: T, name: string, extra: object = {}) => ({
  name,
  nameLocation: "middle",
  nameGap: 30,
  nameTextStyle: { color: t.muted, fontSize: 11 },
  axisLabel: { color: t.muted, fontSize: 11 },
  axisLine: { lineStyle: { color: t.grid } },
  axisTick: { lineStyle: { color: t.grid } },
  splitLine: { lineStyle: { color: t.grid } },
  ...extra,
});
const tooltip = (t: T, extra: object) => ({
  backgroundColor: t.surface,
  borderColor: t.grid,
  textStyle: { color: t.text, fontSize: 12 },
  ...extra,
});

function Chart({ option, height, label }: { option: (t: T) => echarts.EChartsCoreOption; height: number; label: string }) {
  const box = useRef<HTMLDivElement>(null);
  const chart = useRef<echarts.ECharts | null>(null);
  const make = useRef(option);
  make.current = option;
  const draw = () => chart.current?.setOption({ animation: false, textStyle: { fontFamily: FONT }, ...make.current(tokens()) }, { notMerge: true });
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    chart.current = echarts.init(el, undefined, { renderer: "canvas" });
    draw();
    const resized = new ResizeObserver(() => chart.current?.resize());
    resized.observe(el);
    const stop = onSchemeChange(draw);
    return () => {
      stop();
      resized.disconnect();
      chart.current?.dispose();
      chart.current = null;
    };
  }, []);   // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(draw);   // the props it draws may have changed
  return <div ref={box} role="img" aria-label={label} style={{ height }} />;
}

export function Card({ title, note, children }: { title: string; note?: string; children: ReactNode }) {
  return (
    <section className="min-w-0 rounded-md border bg-surface px-4 py-3">
      <h3 className="text-[13px] font-semibold">{title}</h3>
      {note && <p className="text-xs text-muted-foreground">{note}</p>}
      {children}
    </section>
  );
}

type Props = {
  growth: GrowthHistory;
  bins: HistogramBins | null;
  wallMm: number;
  finalLr: number | null;
  finalKr: number | null;
  thresholdDeltaK: number | null;
  lead?: ReactNode;          // a card before the charts (the crack in the wall, on the flaw's page)
  histogram?: boolean;       // false where the histogram is drawn beside the inputs
};

export default function FatigueCharts({ growth, bins, wallMm, finalLr, finalKr, thresholdDeltaK, lead, histogram: withHistogram = true }: Props) {
  const d = chartData(growth);
  const years = Math.max(0, ...d.depth.map((p) => p[0]));

  const crack = (t: T): echarts.EChartsCoreOption => ({
    title: [
      { text: "Depth a (mm)", left: 0, top: 0, textStyle: { fontSize: 11, fontWeight: 500, color: t.muted } },
      { text: "Length 2c (mm)", left: 0, top: 138, textStyle: { fontSize: 11, fontWeight: 500, color: t.muted } },
    ],
    grid: [
      { left: 44, right: 16, top: 20, height: 96 },
      { left: 44, right: 16, top: 158, height: 96 },
    ],
    xAxis: [0, 1].map((i) => axis(t, i === 1 ? "Years" : "", { type: "value", gridIndex: i, min: 0, max: years || undefined, axisLabel: { show: i === 1, color: t.muted, fontSize: 11, formatter: (v: number) => n1.format(v) }, splitLine: { show: false } })),
    yAxis: [0, 1].map((i) => axis(t, "", { type: "value", gridIndex: i, scale: true, splitNumber: 3 })),
    axisPointer: { link: [{ xAxisIndex: "all" }], lineStyle: { color: t.muted } },
    tooltip: tooltip(t, {
      trigger: "axis",
      formatter: (ps: { seriesName: string; data: [number, number] }[]) =>
        ps.length ? [`Year ${n2.format(ps[0]!.data[0])}`, ...ps.map((p) => `${p.seriesName}&nbsp;&nbsp;<b>${n3.format(p.data[1])} mm</b>`)].join("<br/>") : "",
    }),
    series: [
      {
        type: "line", name: "Depth a", xAxisIndex: 0, yAxisIndex: 0, data: d.depth, color: t.series, showSymbol: false, lineStyle: { width: 2 },
        markLine: wallMm > 0 && Math.max(...d.depth.map((p) => p[1])) > wallMm * 0.5
          ? { silent: true, symbol: "none", lineStyle: { color: t.muted, type: "dashed" }, label: { color: t.muted, fontSize: 10, formatter: "wall" }, data: [{ yAxis: wallMm }] }
          : undefined,
      },
      { type: "line", name: "Length 2c", xAxisIndex: 1, yAxisIndex: 1, data: d.length, color: t.series, showSymbol: false, lineStyle: { width: 2 } },
    ],
  });

  const fad = (t: T): echarts.EChartsCoreOption => {
    const lrMax = Math.max(1.2, ...d.fadCurve.map((p) => p[0]), ...d.designPath.map((p) => p[0]), ...d.cyclicPath.map((p) => p[0]));
    const final = finalLr !== null && finalKr !== null ? [[finalLr, finalKr]] : [];
    return {
      legend: { top: 0, right: 0, itemWidth: 14, itemHeight: 8, textStyle: { color: t.muted, fontSize: 11 }, data: ["FAD boundary", "Design load", "Histogram stresses", "Final"] },
      grid: { left: 44, right: 16, top: 28, bottom: 40 },
      xAxis: axis(t, "Lr", { type: "value", min: 0, max: Math.ceil(lrMax * 10) / 10 }),
      yAxis: axis(t, "Kr", { type: "value", min: 0, max: 1.2, nameGap: 32 }),
      tooltip: tooltip(t, {
        trigger: "item",
        formatter: (p: { seriesName: string; data: [number, number] }) => `${p.seriesName}<br/>Lr <b>${n3.format(p.data[0])}</b> · Kr <b>${n3.format(p.data[1])}</b>`,
      }),
      series: [
        { type: "line", name: "FAD boundary", data: d.fadCurve, color: t.text, showSymbol: false, lineStyle: { width: 2 }, z: 1 },
        { type: "scatter", name: "Design load", data: d.designPath, color: t.series, symbolSize: 5, z: 2 },
        { type: "scatter", name: "Histogram stresses", data: d.cyclicPath, color: t.series2, symbolSize: 4, z: 2 },
        { type: "scatter", name: "Final", data: final, color: t.text, symbolSize: 11, itemStyle: { borderColor: t.surface, borderWidth: 2 }, z: 3 },
      ],
    };
  };

  const deltaK = (t: T): echarts.EChartsCoreOption => ({
    grid: { left: 52, right: 16, top: 16, bottom: 40 },
    xAxis: axis(t, "Years", { type: "value", min: 0, max: years || undefined, axisLabel: { color: t.muted, fontSize: 11, formatter: (v: number) => n1.format(v) }, splitLine: { show: false } }),
    yAxis: axis(t, "ΔK (MPa√mm)", { type: "value", scale: true, nameGap: 40 }),
    tooltip: tooltip(t, {
      trigger: "axis",
      formatter: (ps: { data: [number, number] }[]) => (ps[0] ? `Year ${n2.format(ps[0].data[0])}<br/>Largest ΔK <b>${n1.format(ps[0].data[1])} MPa√mm</b>` : ""),
    }),
    series: [
      {
        type: "line", name: "ΔK", data: d.deltaK, color: t.series, showSymbol: d.deltaK.length <= 60, symbolSize: 5, lineStyle: { width: 2 },
        markLine: thresholdDeltaK
          ? { silent: true, symbol: "none", lineStyle: { color: t.muted, type: "dashed" }, label: { color: t.muted, fontSize: 10, formatter: "ΔK threshold" }, data: [{ yAxis: thresholdDeltaK }] }
          : undefined,
      },
    ],
  });

  const histogram = (t: T): echarts.EChartsCoreOption => {
    const kept = bins ? bins.stress_ranges_mpa.map((s, i) => [s, bins.cycle_counts[i] ?? 0] as const).filter(([, c]) => c > 0) : [];
    return {
      grid: { left: 52, right: 16, top: 16, bottom: 40 },
      xAxis: axis(t, "Stress range (MPa)", { type: "category", data: kept.map(([s]) => n1.format(s)), axisLabel: { color: t.muted, fontSize: 11, hideOverlap: true }, splitLine: { show: false } }),
      yAxis: axis(t, "Cycles a year", { type: "log", nameGap: 40, axisLabel: { color: t.muted, fontSize: 11, formatter: (v: number) => (v >= 1000 ? `1e${Math.round(Math.log10(v))}` : count.format(v)) } }),
      tooltip: tooltip(t, {
        trigger: "axis",
        axisPointer: { type: "shadow" },
        formatter: (ps: { name: string; data: number }[]) => (ps[0] ? `${ps[0].name} MPa<br/><b>${count.format(ps[0].data)}</b> cycles a year` : ""),
      }),
      series: [{ type: "bar", data: kept.map(([, c]) => c), color: t.series, barCategoryGap: "20%", itemStyle: { borderRadius: [2, 2, 0, 0] } }],
    };
  };

  return (
    <div className="grid gap-4 [grid-template-columns:repeat(auto-fill,minmax(24rem,1fr))]">
      {lead}
      <Card title="Failure assessment diagram" note="The crack's path at the design load and at each histogram stress; failure where it reaches the boundary">
        <Chart option={fad} height={290} label="The FAD boundary with the crack's path and its final point" />
      </Card>
      <Card title="Crack growth">
        <Chart option={crack} height={290} label="The crack's depth a and length 2c by year" />
      </Card>
      <Card title="ΔK by year" note="Its peak through time: the largest ΔK in each year (or shorter stretch, for a short life), from the histogram's highest stress ranges">
        <Chart option={deltaK} height={260} label="The stress intensity range ΔK by year" />
      </Card>
      {withHistogram && (
        <Card title="Stress histogram" note={bins ? undefined : "Its bins couldn't be read"}>
          <Chart option={histogram} height={260} label="The stress histogram assessed against: cycles a year by stress range" />
        </Card>
      )}
    </div>
  );
}
