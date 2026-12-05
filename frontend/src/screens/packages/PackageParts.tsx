// The pieces both package dialogs are built from (M9 slice 9): the package's module mark, a strip of
// counts, merge or copy as two cards, a table of what differs with a tick per scan or flaw, and the
// list of what a merge settles without asking.
import { Package } from "lucide-react";
import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

export function PackageIcon({ kind }: { kind: "corrosion" | "fatigue" }) {
  return (
    <span className={cn("grid size-8 shrink-0 place-items-center rounded-[4px] text-white [&_svg]:size-4", kind === "corrosion" ? "bg-mod-corrosion" : "bg-mod-fatigue")}>
      <Package />
    </span>
  );
}

export type Stat = { n: number; label: string; warn?: boolean };

export function Stats({ items }: { items: Stat[] }) {
  return (
    <dl className="grid overflow-hidden rounded-md border" style={{ gridTemplateColumns: `repeat(${items.length}, minmax(0, 1fr))` }}>
      {items.map((s, i) => (
        <div key={s.label} className={cn("px-3 py-2", i && "border-l")}>
          <dt className="sr-only">{s.label}</dt>
          <dd className={cn("font-mono text-lg font-semibold tabular-nums", s.warn && s.n > 0 ? "text-rl-amber" : "text-foreground")}>{s.n}</dd>
          <dd className="text-xs text-muted-foreground">{s.label}</dd>
        </div>
      ))}
    </dl>
  );
}

export function ModeCards({ mode, onMode, merge, copy }: { mode: "merge" | "copy"; onMode: (m: "merge" | "copy") => void; merge: string; copy: string }) {
  const card = (value: "merge" | "copy", label: string, detail: string) => (
    <label
      key={value}
      className={cn("flex cursor-pointer items-start gap-2.5 rounded-md border px-3 py-2.5", mode === value ? "border-foreground shadow-[inset_0_0_0_1px_var(--foreground)]" : "hover:bg-hover")}
    >
      <input type="radio" name="mode" className="mt-0.5 accent-foreground" checked={mode === value} onChange={() => onMode(value)} />
      <span>
        <span className="block font-medium">{label}</span>
        <span className="block text-xs text-muted-foreground">{detail}</span>
      </span>
    </label>
  );
  return (
    <div className="grid grid-cols-2 gap-2">
      {card("merge", "Merge into what's here", merge)}
      {card("copy", "Add as copies", copy)}
    </div>
  );
}

export function Section({ title, children }: { title: ReactNode; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-1.5">
      <h3 className="t-label">{title}</h3>
      {children}
    </section>
  );
}

export type DiffItem = { id: string; name: string; cells: { label: string; here: string; package: string }[] };

/** What differs, one row per value, with one tick per scan or flaw: ticked ones take the package's. */
export function DiffTable({ item, rows, ticked, onToggle }: { item: string; rows: DiffItem[]; ticked: Set<string>; onToggle: (id: string) => void }) {
  return (
    <table className="w-full table-fixed overflow-hidden rounded-md border text-[13px]">
      <colgroup>
        <col className="w-9" />
        <col className="w-[28%]" />
        <col />
        <col className="w-[18%]" />
        <col className="w-[20%]" />
      </colgroup>
      <thead>
        <tr className="border-b bg-muted">
          <th />
          <th className="t-label px-2 py-1.5 text-left">{item}</th>
          <th className="t-label px-2 py-1.5 text-left">Input</th>
          <th className="t-label px-2 py-1.5 text-right">Here</th>
          <th className="t-label px-2 py-1.5 text-right">In package</th>
        </tr>
      </thead>
      <tbody>
        {rows.flatMap((r) =>
          r.cells.map((c, i) => (
            <tr key={`${r.id}-${c.label}`} className={cn("border-b last:border-0", i > 0 && "border-dashed")}>
              {i === 0 && (
                <td rowSpan={r.cells.length} className="border-r px-2 py-1.5 text-center align-top">
                  <input type="checkbox" aria-label={`${r.name} takes the package's values`} checked={ticked.has(r.id)} onChange={() => onToggle(r.id)} className="mt-0.5 accent-link" />
                </td>
              )}
              {i === 0 && (
                <td rowSpan={r.cells.length} className="truncate border-r px-2 py-1.5 align-top font-medium" title={r.name}>
                  {r.name}
                </td>
              )}
              <td className="truncate px-2 py-1.5">{c.label}</td>
              <td className={cn("px-2 py-1.5 text-right font-mono tabular-nums", ticked.has(r.id) && "text-muted-foreground line-through decoration-muted-foreground/50")}>{c.here}</td>
              <td className={cn("px-2 py-1.5 text-right font-mono tabular-nums", ticked.has(r.id) ? "font-semibold" : "text-muted-foreground")}>{c.package}</td>
            </tr>
          )),
        )}
      </tbody>
    </table>
  );
}

export function Settled({ lines }: { lines: string[] }) {
  if (!lines.length) return null;
  return (
    <Section title="Nothing to decide">
      <ul className="flex flex-col gap-1 text-[13px]">
        {lines.map((l) => (
          <li key={l} className="flex items-start gap-2">
            <span className="mt-1.5 size-1.5 shrink-0 rounded-full bg-ok" />
            {l}
          </li>
        ))}
      </ul>
    </Section>
  );
}
