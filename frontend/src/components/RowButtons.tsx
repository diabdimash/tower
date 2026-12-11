// Two small buttons the lists and batch tables share. Pin puts a batch in the sidebar (or takes it
// off); Open opens a row, as a double click does, for those who'd rather press a button.
import { ArrowUpRight, Pin } from "lucide-react";

import { togglePin, usePins, type PinKind } from "@/lib/pins";
import { cn } from "@/lib/utils";

/** quiet: hidden until the row (with the "group" class) is hovered, unless it is pinned. */
export function PinButton({ kind, id, name, className, labelled, quiet }: { kind: PinKind; id: string; name: string; className?: string; labelled?: boolean; quiet?: boolean }) {
  const pinned = usePins(kind).includes(id);
  const title = pinned ? `Take ${name} off the sidebar` : `Pin ${name} to the sidebar`;
  return (
    <button
      type="button"
      aria-pressed={pinned}
      aria-label={title}
      title={title}
      onClick={(e) => {
        e.stopPropagation();
        togglePin(kind, id);
      }}
      onDoubleClick={(e) => e.stopPropagation()}
      className={cn(
        "inline-flex shrink-0 items-center gap-1.5 rounded-[4px] text-muted-foreground hover:bg-hover hover:text-foreground [&_svg]:size-3.5",
        labelled ? "h-8 border px-2.5 text-[13px]" : "size-6 justify-center",
        pinned && "text-link hover:text-link",
        quiet && !pinned && "opacity-0 group-hover:opacity-100 focus-visible:opacity-100",
        className,
      )}
    >
      {pinned ? <Pin className="fill-current" /> : <Pin />}
      {labelled && (pinned ? "Pinned" : "Pin")}
    </button>
  );
}

/** Open the row: faint until the row is hovered (the row needs the "group" class). */
export function OpenButton({ label, onOpen, className }: { label: string; onOpen: () => void; className?: string }) {
  return (
    <button
      type="button"
      title={label}
      aria-label={label}
      onClick={(e) => {
        e.stopPropagation();
        onOpen();
      }}
      onDoubleClick={(e) => e.stopPropagation()}
      className={cn(
        "inline-grid size-6 shrink-0 place-items-center rounded-[4px] text-muted-foreground/50 group-hover:text-muted-foreground hover:!bg-hover hover:!text-link [&_svg]:size-4",
        className,
      )}
    >
      <ArrowUpRight />
    </button>
  );
}
