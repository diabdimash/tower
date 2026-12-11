// A card on a flaw's answer: a title, a short note after it, and what it shows.
import type { ReactNode } from "react";

export function Card({ title, note, end, children }: { title: string; note?: string; end?: ReactNode; children: ReactNode }) {
  return (
    <section className="min-w-0 rounded-md border bg-surface px-4 py-3">
      <div className="mb-1 flex items-baseline gap-2">
        <h3 className="shrink-0 text-[13px] font-semibold">{title}</h3>
        {note && (
          <p className="min-w-0 truncate text-xs text-muted-foreground" title={note}>
            {note}
          </p>
        )}
        <span className="flex-1" />
        {end}
      </div>
      {children}
    </section>
  );
}
