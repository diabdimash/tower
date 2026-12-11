// A fatigue answer's charts: the FAD with the crack's path, the crack's growth, and the largest ΔK by year.
// Growth is two strips sharing the year axis (depth a over length 2c) rather than two scales on one chart.
// Drawn like the crack card: thin lines, mono numbers, italic symbols, dashed references. The stress
// histogram is drawn beside the inputs, not here. Loaded in its own chunk, with ECharts.
import { LineChart, ScatterChart } from "echarts/charts";
import { AxisPointerComponent, GridComponent, LegendComponent, MarkLineComponent, TitleComponent, TooltipComponent } from "echarts/components";
import * as echarts from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";
import { useEffect, useMemo, useRef, type ReactNode } from "react";

import type { GrowthHistory } from "@/api/client";

import { onSchemeChange, tokens } from "../assessment/chartColors";
import { chartData } from "./answers";
import { Card } from "./ChartCard";

echarts.use([
  LineChart, ScatterChart, GridComponent, LegendComponent, TooltipComponent, MarkLineComponent, TitleComponent,
  AxisPointerComponent, CanvasRenderer,
]);

type T = ReturnType<typeof tokens>;
type Option = echarts.EChartsCoreOption;
const SANS = "Geist Variable, Segoe UI, system-ui, sans-serif";
const MONO = "Geist Mono Variable, Consolas, ui-monospace, monospace";
const n1 = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
const n2 = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 2 });
const n3 = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });

/** An axis as the drawing's dimensions: mono numbers, its symbol in italic, a recessive grid. */
const axis = (t: T, name: string, extra: object = {}) => ({
  name,
  nameLocation: "middle",
  nameGap: 26,
  nameTextStyle: { color: t.ink2, fontSize: 11, fontStyle: "italic", fontFamily: SANS },
  axisLabel: { color: t.muted, fontSize: 10, fontFamily: MONO },
  axisLine: { lineStyle: { color: t.ink2, width: 0.75 } },
  axisTick: { lineStyle: { color: t.ink2, width: 0.75 }, length: 3 },
  splitLine: { lineStyle: { color: t.grid, width: 0.5 } },
  ...extra,
});
const tooltip = (t: T, extra: object) => ({
  backgroundColor: t.surface,
  borderColor: t.grid,
  textStyle: { color: t.text, fontSize: 12 },
  ...extra,
});
const reference = (t: T, label: string, at: { xAxis?: number; yAxis?: number }) => ({
  silent: true,
  symbol: "none",
  lineStyle: { color: t.muted, type: [4, 3], width: 0.75 },
  label: { color: t.muted, fontSize: 10, fontFamily: MONO, formatter: label },
  data: [at],
});

function Chart({ option, height, label }: { option: (t: T) => Option; height: number; label: string }) {
  const box = useRef<HTMLDivElement>(null);
  const chart = useRef<echarts.ECharts | null>(null);
  const made = useRef(option);
  made.current = option;
  const draw = () => chart.current?.setOption({ animation: false, textStyle: { fontFamily: SANS }, ...made.current(tokens()) }, { notMerge: true });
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
  useEffect(draw, [option]);   // eslint-disable-line react-hooks/exhaustive-deps
  return <div ref={box} role="img" aria-label={label} style={{ height }} />;
}

type Props = {
  growth: GrowthHistory;
  wallMm: number;
  finalLr: number | null;
  finalKr: number | null;
  thresholdDeltaK: number | null;
  lead?: ReactNode;          // a card before the charts (the crack in the wall, on the flaw's page)
};

export default function FatigueCharts({ growth, wallMm, finalLr, finalKr, thresholdDeltaK, lead }: Props) {
  const d = useMemo(() => chartData(growth), [growth]);
  const years = Math.max(0, ...d.depth.map((p) => p[0]));

  const crack = useMemo(
    () =>
      (t: T): Option => ({
        grid: [
          { left: 48, right: 12, top: 10, height: 104 },
          { left: 48, right: 12, top: 146, height: 104 },
        ],
        xAxis: [0, 1].map((i) =>
          axis(t, i === 1 ? "years" : "", {
            type: "value", gridIndex: i, min: 0, max: years || undefined,
            axisLabel: { show: i === 1, color: t.muted, fontSize: 10, fontFamily: MONO, formatter: (v: number) => n1.format(v) },
            splitLine: { show: false },
          }),
        ),
        yAxis: [0, 1].map((i) => axis(t, i === 0 ? "a, mm" : "2c, mm", { type: "value", gridIndex: i, scale: true, splitNumber: 3, nameGap: 34 })),
        axisPointer: { link: [{ xAxisIndex: "all" }], lineStyle: { color: t.muted, width: 0.75 } },
        tooltip: tooltip(t, {
          trigger: "axis",
          formatter: (ps: { seriesName: string; data: [number, number] }[]) => {
            const lines = ps;
            return lines.length ? [`Year ${n2.format(lines[0]!.data[0])}`, ...lines.map((p) => `${p.seriesName}&nbsp;&nbsp;<b>${n3.format(p.data[1])} mm</b>`)].join("<br/>") : "";
          },
        }),
        series: [
          {
            type: "line", name: "Depth a", xAxisIndex: 0, yAxisIndex: 0, data: d.depth, color: t.series, showSymbol: false, lineStyle: { width: 1.5 },
            markLine: wallMm > 0 && Math.max(...d.depth.map((p) => p[1])) > wallMm * 0.5 ? reference(t, "B", { yAxis: wallMm }) : undefined,
          },
          { type: "line", name: "Length 2c", xAxisIndex: 1, yAxisIndex: 1, data: d.length, color: t.series, showSymbol: false, lineStyle: { width: 1.5 } },
        ],
      }),
    [d, years, wallMm],
  );
  const fad = useMemo(
    () =>
      (t: T): Option => {
        const lrMax = Math.max(1.2, ...d.fadCurve.map((p) => p[0]), ...d.designPath.map((p) => p[0]), ...d.cyclicPath.map((p) => p[0]));
        const final = finalLr !== null && finalKr !== null ? [[finalLr, finalKr]] : [];
        return {
          legend: { top: 0, right: 0, itemWidth: 14, itemHeight: 6, itemGap: 10, textStyle: { color: t.muted, fontSize: 11 }, data: ["FAD boundary", "Design load", "Histogram stresses"] },
          grid: { left: 40, right: 12, top: 26, bottom: 34 },
          xAxis: axis(t, "Lr", { type: "value", min: 0, max: Math.ceil(lrMax * 10) / 10 }),
          yAxis: axis(t, "Kr", { type: "value", min: 0, max: 1.2, nameGap: 28 }),
          tooltip: tooltip(t, {
            trigger: "item",
            formatter: (p: { seriesName: string; data: [number, number] }) => `${p.seriesName}<br/>Lr <b>${n3.format(p.data[0])}</b> · Kr <b>${n3.format(p.data[1])}</b>`,
          }),
          series: [
            { type: "line", name: "FAD boundary", data: d.fadCurve, color: t.text, showSymbol: false, lineStyle: { width: 1.25 }, z: 1 },
            { type: "line", name: "Design load", data: d.designPath, color: t.series, showSymbol: false, lineStyle: { width: 1.5 }, z: 2 },
            { type: "scatter", name: "Histogram stresses", data: d.cyclicPath, color: t.series2, symbolSize: 3, itemStyle: { opacity: 0.7 }, z: 2 },
            { type: "scatter", name: "Final", data: final, color: t.surface, symbolSize: 9, itemStyle: { borderColor: t.text, borderWidth: 1.25 }, z: 3 },
          ],
        };
      },
    [d, finalLr, finalKr],
  );
  const deltaK = useMemo(
    () =>
      (t: T): Option => ({
        grid: { left: 48, right: 12, top: 12, bottom: 34 },
        xAxis: axis(t, "years", { type: "value", min: 0, max: years || undefined, axisLabel: { color: t.muted, fontSize: 10, fontFamily: MONO, formatter: (v: number) => n1.format(v) }, splitLine: { show: false } }),
        yAxis: axis(t, "ΔK, MPa√mm", { type: "value", scale: true, nameGap: 36 }),
        tooltip: tooltip(t, {
          trigger: "axis",
          formatter: (ps: { seriesName: string; data: [number, number] }[]) => {
            const p = ps.find((x) => x.seriesName === "ΔK");
            return p ? `Year ${n2.format(p.data[0])}<br/>Largest ΔK <b>${n1.format(p.data[1])} MPa√mm</b>` : "";
          },
        }),
        series: [
          {
            type: "line", name: "ΔK", data: d.deltaK, color: t.series, showSymbol: false, lineStyle: { width: 1.5 },
            markLine: thresholdDeltaK ? reference(t, "ΔKth", { yAxis: thresholdDeltaK }) : undefined,
          },
        ],
      }),
    [d, years, thresholdDeltaK],
  );

  return (
    <div className="grid gap-3 [grid-template-columns:repeat(auto-fill,minmax(26rem,1fr))]">
      {lead}
      <Card title="Failure assessment diagram" note="the crack's path; it fails where it reaches the boundary">
        <Chart option={fad} height={280} label="The FAD boundary with the crack's path and its final point" />
      </Card>
      <Card title="Crack growth" note="depth over length, by year">
        <Chart option={crack} height={286} label="The crack's depth a and length 2c by year" />
      </Card>
      <Card title="ΔK by year" note="the largest in each year, from the histogram's highest stress ranges">
        <Chart option={deltaK} height={250} label="The stress intensity range ΔK by year" />
      </Card>
    </div>
  );
}
