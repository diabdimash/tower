// Parts the Scans, Flaws, Batches and Flaw batches lists share: the order toggle, a search's words
// marked in a name, and what is previewed, kept in the address.
import { Fragment } from "react";

import { cn } from "@/lib/utils";
import { ORDERS, type Order } from "@/screens/scanList/lists";

export function OrderToggle({ order, onChange }: { order: Order; onChange: (o: Order) => void }) {
  return (
    <div role="group" aria-label="Order" className="flex h-8 overflow-hidden rounded-[4px] border text-xs">
      {ORDERS.map(([o, label]) => (
        <button key={o} type="button" aria-pressed={order === o} onClick={() => onChange(o)} className={cn("px-3 whitespace-nowrap", order === o ? "bg-muted font-medium text-foreground" : "text-muted-foreground hover:text-foreground")}>
          {label}
        </button>
      ))}
    </div>
  );
}

/** The search's words marked in a name. */
export function highlight(name: string, query: string) {
  const ws = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
  if (!ws.length) return name;
  const lower = name.toLowerCase();
  const marks = new Array<boolean>(name.length).fill(false);
  for (const w of ws) {
    let i = lower.indexOf(w);
    while (i >= 0) {
      for (let k = i; k < i + w.length; k++) marks[k] = true;
      i = lower.indexOf(w, i + w.length);
    }
  }
  const parts: { text: string; on: boolean }[] = [];
  for (let i = 0; i < name.length; i++) {
    const last = parts[parts.length - 1];
    if (last && last.on === marks[i]) last.text += name[i];
    else parts.push({ text: name[i]!, on: marks[i]! });
  }
  return parts.map((p, i) => (p.on ? <mark key={i} className="rounded-[2px] bg-warning px-px text-inherit">{p.text}</mark> : <Fragment key={i}>{p.text}</Fragment>));
}

/** What a Batches list previews: a batch, or one of its rows (a scan, a flaw). */
export type Picked<K extends string> = { kind: "batch"; id: string } | { kind: K; id: string; batchId: string } | null;

/** What is previewed, from the address: batch:<id> or <kind>:<batch id>:<row id>. */
export function parsePicked<K extends string>(raw: string | null, rowKind: K): Picked<K> {
  const [kind, a, b] = (raw ?? "").split(":");
  if (kind === "batch" && a) return { kind: "batch", id: a };
  if (kind === rowKind && a && b) return { kind: rowKind, batchId: a, id: b };
  return null;
}
