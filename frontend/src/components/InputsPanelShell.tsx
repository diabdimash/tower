// The inputs panel beside a batch table (corrosion's scans, fatigue's flaws): who is chosen, a filter
// and a find box, the inputs in foldable sections, then the changes and what Apply would do. What the
// inputs are, how they are checked and what Apply sends stay with each analysis.
import { Check, ChevronRight, Loader2, Search, Undo2, X } from "lucide-react";
import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export type PanelFilter = "all" | "differ" | "changed";

/** One change waiting for Apply: what it is, what they have now, what it becomes. */
export type PanelChange = { key: string; label: string; from: string; to: string; bad: boolean };

export function InputsPanelShell(props: {
  label: string;                    // the panel's accessible name: "Inputs for 3 selected scans"
  subject: string;                  // who, beside the title: one's name, or "3 scans"
  busy: boolean;
  onClose: () => void;
  who: ReactNode;                   // under the title: what they hold now and what fills them
  filters: [PanelFilter, string][];
  filter: PanelFilter;
  onFilter: (f: PanelFilter) => void;
  find: string;
  onFind: (q: string) => void;
  children: ReactNode;              // the inputs
  changes: PanelChange[];
  each: string;                     // "scan", "flaw": "Leave as each scan has it"
  onUndo: (key: string) => void;
  status: { text: string; bad: boolean };
  onClear: (() => void) | null;     // null when there is nothing to clear
  apply: { label: string; disabled: boolean; onApply: () => void };
}) {
  const { busy, filter } = props;
  return (
    <aside aria-label={props.label} className="flex h-full w-[24rem] shrink-0 flex-col border-l bg-surface">
      {/* Who: those chosen, and what fills them */}
      <div className="shrink-0 px-4 pt-3 pb-2.5">
        <div className="flex items-center gap-2">
          <h2 className="text-[15px] font-semibold">Inputs</h2>
          <span className="min-w-0 truncate text-[13px] text-muted-foreground tabular-nums">{props.subject}</span>
          <Button variant="ghost" size="icon" className="ml-auto size-7" title="Close (the rows stay selected)" onClick={props.onClose} disabled={busy}>
            <X />
          </Button>
        </div>
        {props.who}
      </div>

      {/* Which: a filter and a find box */}
      <div className="flex shrink-0 items-center gap-2 border-y bg-muted px-4 py-1.5">
        <div role="radiogroup" aria-label="Inputs shown" className="flex shrink-0 gap-0.5 text-xs">
          {props.filters.map(([value, label]) => (
            <button
              key={value}
              type="button"
              role="radio"
              aria-checked={filter === value}
              onClick={() => props.onFilter(value)}
              className={cn("rounded-[4px] px-2 py-1 whitespace-nowrap text-muted-foreground tabular-nums hover:text-foreground", filter === value && "bg-surface font-medium text-foreground shadow-[0_0_0_1px_var(--border)]")}
            >
              {label}
            </button>
          ))}
        </div>
        <label className="relative ml-auto min-w-0 flex-1">
          <Search className="pointer-events-none absolute top-1.5 left-2 size-3.5 text-muted-foreground" />
          <input value={props.find} onChange={(e) => props.onFind(e.target.value)} placeholder="Find an input" aria-label="Find an input" className="h-7 w-full rounded-[4px] border bg-surface pr-2 pl-7 text-xs outline-none focus:border-link" />
        </label>
      </div>

      <div className="min-h-0 flex-1 overflow-y-auto">{props.children}</div>

      {/* What: the changes, then what Apply would do */}
      <div className="shrink-0 border-t bg-muted px-4 py-2.5">
        {props.changes.length > 0 && (
          <ul className="mb-2 flex max-h-28 flex-col gap-0.5 overflow-y-auto text-xs">
            {props.changes.map((c) => (
              <li key={c.key} className="flex items-center gap-1.5">
                <span className="min-w-0 truncate text-ink-2">{c.label}</span>
                <span className="ml-auto shrink-0 font-mono text-muted-foreground tabular-nums">{c.from}</span>
                <span className="shrink-0 text-muted-foreground">→</span>
                <b className={cn("shrink-0 font-mono font-medium tabular-nums", c.bad ? "text-destructive" : "text-link")}>{c.to}</b>
                <button type="button" className="shrink-0 rounded p-0.5 text-muted-foreground hover:bg-hover hover:text-foreground" title={`Leave as each ${props.each} has it`} onClick={() => props.onUndo(c.key)}>
                  <Undo2 className="size-3" />
                </button>
              </li>
            ))}
          </ul>
        )}
        <div className="flex items-center gap-2">
          <p className={cn("min-w-0 flex-1 text-xs", props.status.bad ? "text-destructive" : "text-muted-foreground")}>{props.status.text}</p>
          {props.onClear && (
            <Button variant="ghost" size="sm" onClick={props.onClear} disabled={busy}>
              Clear
            </Button>
          )}
          <Button size="sm" onClick={props.apply.onApply} disabled={busy || props.apply.disabled}>
            {busy ? <Loader2 className="animate-spin" /> : <Check />}
            {props.apply.label}
          </Button>
        </div>
      </div>
    </aside>
  );
}

/** A foldable group of inputs, saying how many differ and how many are changed while folded or not. */
export function PanelSection(props: { title: string; open: boolean; onToggle: () => void; folded: number; differ: number; changed: number; children: ReactNode }) {
  return (
    <section>
      <button
        type="button"
        aria-expanded={props.open}
        onClick={props.onToggle}
        className="sticky top-0 z-10 flex h-9 w-full items-center gap-1.5 border-b bg-surface/95 px-4 text-left backdrop-blur-sm hover:bg-hover"
      >
        <ChevronRight className={cn("size-3.5 text-muted-foreground transition-transform", props.open && "rotate-90")} />
        <span className="text-[13px] font-semibold">{props.title}</span>
        {!props.open && <span className="text-xs text-muted-foreground tabular-nums">{props.folded}</span>}
        <span className="ml-auto flex items-center gap-1">
          {props.differ > 0 && <Pill tone="differ">{props.differ} differ</Pill>}
          {props.changed > 0 && <Pill tone="changed">{props.changed} changed</Pill>}
        </span>
      </button>
      {props.open && props.children}
    </section>
  );
}

export function Pill({ tone, children }: { tone: "differ" | "changed"; children: ReactNode }) {
  return <span className={cn("rounded-full px-1.5 text-[11px] leading-5 tabular-nums", tone === "differ" ? "bg-warning text-warning-foreground" : "bg-link-soft text-link")}>{children}</span>;
}

/** The status line under the changes: why nothing can apply yet, or what Apply would do; red while refused. */
export function panelStatus(p: { local: boolean; nothing: boolean; preview: object | null; outcome: () => string }): { text: string; bad: boolean } {
  const refused = !!p.preview && "refused" in p.preview;
  const text = p.local
    ? "A value typed can't be an input: see it above."
    : p.nothing
      ? "No changes yet"
      : !p.preview
        ? "Working out what that changes…"
        : refused
          ? (p.preview as { text: string }).text
          : p.outcome();
  return { text, bad: refused };
}
