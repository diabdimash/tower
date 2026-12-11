// One batch on a Batches list (corrosion or fatigue): its row, and when opened its first rows in the
// batch's own order (or those a search found), then "Open batch" for the rest. What each analysis
// shows in a row comes in already worked out: its lowest, its split bar, its state, each row's chip.
import { ChevronRight } from "lucide-react";
import { Fragment, type ReactNode } from "react";

import { highlight, type Picked } from "@/components/ListParts";
import { OpenButton, PinButton } from "@/components/RowButtons";
import { LEVEL_TEXT } from "@/lib/checks";
import { count } from "@/lib/format";
import type { PinKind } from "@/lib/pins";
import { cn } from "@/lib/utils";
import { SHOWN_IN_BATCH, when, type Order } from "@/screens/scanList/lists";

const years = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const day = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" });

/** A row of an opened batch (a scan, a flaw), as the list shows it. */
export type BatchItem = { id: string; name: string; made: string; activity: string; years: number | null; level?: string | null; chip: ReactNode; path: string };

export function BatchListRows<K extends string>(props: {
  batch: { id: string; name: string; description?: string | null; created_at: string };
  path: string;                     // the batch's own screen
  what: string;                     // "batch", "flaw batch"
  pinKind: PinKind;
  noun: string;                     // its rows, plural: "scans", "flaws"
  n: number;                        // how many rows it holds
  activity: string;
  found: number | null;             // rows the search found, when found by them
  items: BatchItem[];
  lowest: { years: number; level?: string | null } | null;
  bar: ReactNode;                   // its rows split by remaining life
  state: { text: string; style: string };
  rowKind: K;
  order: Order;
  open: boolean;
  query: string;
  picked: Picked<K>;
  onToggle: () => void;
  onPick: (p: Picked<K>) => void;
  go: (to: string) => void;
}) {
  const { batch, n, open, query, picked, order, onPick, go } = props;
  const shown = props.found !== null ? props.items : props.items.slice(0, SHOWN_IN_BATCH);
  const isPicked = picked?.kind === "batch" && picked.id === batch.id;
  return (
    <Fragment>
      <tr
        aria-selected={isPicked}
        onClick={() => onPick({ kind: "batch", id: batch.id })}
        onDoubleClick={() => go(props.path)}
        className={cn("group cursor-pointer border-b hover:bg-muted", isPicked && "bg-link-soft hover:bg-link-soft")}
      >
        <td className="px-1 text-center" onClick={(ev) => ev.stopPropagation()}>
          {n > 0 && (
            <button
              type="button"
              aria-expanded={open}
              title={open ? "Close" : `Show its first ${Math.min(n, SHOWN_IN_BATCH)} ${props.noun}`}
              onClick={props.onToggle}
              className="inline-grid size-6 place-items-center rounded-[2px] text-muted-foreground hover:bg-hover hover:text-foreground"
            >
              <ChevronRight className={cn("size-4 transition-transform", open && "rotate-90")} />
            </button>
          )}
        </td>
        <td className="px-2 py-1" title={batch.description ? `${batch.name}: ${batch.description}` : batch.name}>
          <span className="flex min-w-0 items-center gap-2">
            <span className="min-w-0 truncate font-medium">{highlight(batch.name, query)}</span>
            {props.found !== null && (
              <span className="shrink-0 rounded-[3px] border px-1.5 text-[11px] text-muted-foreground">
                {count.format(props.found)} {props.found === 1 ? "match" : "matches"}
              </span>
            )}
            <span className="flex-1" />
            <PinButton quiet kind={props.pinKind} id={batch.id} name={batch.name} />
            <OpenButton label={`Open the ${props.what}`} onOpen={() => go(props.path)} />
          </span>
        </td>
        <td className="px-2 py-1.5 text-right font-mono tabular-nums">{count.format(n)}</td>
        <td className="truncate px-2 py-1.5 text-ink-2">{order === "made" ? day.format(new Date(batch.created_at)) : when(props.activity)}</td>
        <td className={cn("px-2 py-1.5 text-right font-mono font-semibold tabular-nums", LEVEL_TEXT[props.lowest?.level ?? ""] ?? "text-muted-foreground")}>
          {props.lowest ? years.format(props.lowest.years) : "–"}
        </td>
        <td className="px-2 py-1.5">{props.bar}</td>
        <td className="px-2 py-1.5">
          <span className={cn("inline-flex h-5 max-w-full items-center truncate rounded-[2px] px-1.5 text-xs whitespace-nowrap", props.state.style)}>{props.state.text}</span>
        </td>
      </tr>
      {open &&
        shown.map((r) => {
          const on = picked?.kind === props.rowKind && picked.id === r.id;
          return (
            <tr
              key={r.id}
              aria-selected={on}
              onClick={() => onPick({ kind: props.rowKind, id: r.id, batchId: batch.id })}
              onDoubleClick={() => go(r.path)}
              className={cn("cursor-pointer border-b bg-muted/40 hover:bg-muted", on && "bg-link-soft hover:bg-link-soft")}
            >
              <td />
              <td colSpan={2} className="truncate py-1.5 pr-2 pl-7 text-[12.5px]" title={r.name}>
                {highlight(r.name, query)}
              </td>
              <td className="truncate px-2 py-1.5 text-xs text-muted-foreground">{order === "made" ? day.format(new Date(r.made)) : when(r.activity)}</td>
              <td className={cn("px-2 py-1.5 text-right font-mono font-semibold tabular-nums", LEVEL_TEXT[r.level ?? ""] ?? "text-muted-foreground")}>{r.years == null ? "–" : years.format(r.years)}</td>
              <td />
              <td className="px-2 py-1.5">{r.chip}</td>
            </tr>
          );
        })}
      {open && props.found === null && n > SHOWN_IN_BATCH && (
        <tr className="border-b bg-muted/40">
          <td />
          <td colSpan={6} className="py-1.5 pl-7 text-xs text-muted-foreground">
            First {count.format(SHOWN_IN_BATCH)} of {count.format(n)} ·{" "}
            <button type="button" className="text-link hover:underline" onClick={() => go(props.path)}>
              Open {props.what} to see all {count.format(n)}
            </button>
          </td>
        </tr>
      )}
    </Fragment>
  );
}
