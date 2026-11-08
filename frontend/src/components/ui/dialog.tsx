// A modal dialog: a titled panel over the screen, closed by Esc, the overlay
// or its own buttons; focus starts in it and returns where it was.
import { X } from "lucide-react";
import { useEffect, useId, useRef, type ReactNode } from "react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

type Props = {
  title: string;
  onClose: () => void;
  children: ReactNode;
  footer?: ReactNode;
  className?: string;
  closable?: boolean;   // false while it is busy: Esc and the overlay do nothing
};

const open: symbol[] = [];   // the dialogs showing, the top one last

export function Dialog({ title, onClose, children, footer, className, closable = true }: Props) {
  const panel = useRef<HTMLDivElement>(null);
  const titleId = useId();
  const close = useRef(onClose);
  close.current = onClose;
  const canClose = useRef(closable);
  canClose.current = closable;

  useEffect(() => {
    const before = document.activeElement as HTMLElement | null;
    const first = panel.current?.querySelector<HTMLElement>("[autofocus], input, select, textarea, button:not([data-close])");
    (first ?? panel.current)?.focus();
    const me = Symbol(title);
    open.push(me);
    const onKey = (e: KeyboardEvent) => {
      // Only the dialog on top answers Esc: one opened from another closes alone
      if (e.key === "Escape" && open[open.length - 1] === me && canClose.current) {
        e.stopPropagation();
        close.current();
      }
    };
    window.addEventListener("keydown", onKey, true);
    return () => {
      window.removeEventListener("keydown", onKey, true);
      open.splice(open.indexOf(me), 1);
      before?.focus?.();
    };
  }, []);   // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-black/30 px-4 pt-[14vh]" onMouseDown={() => canClose.current && onClose()}>
      <div
        ref={panel}
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        tabIndex={-1}
        className={cn("flex max-h-[76vh] w-full max-w-md flex-col overflow-hidden rounded-xl border bg-surface shadow-2xl outline-none", className)}
        onMouseDown={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-2 border-b px-4 py-2.5">
          <h2 id={titleId} className="font-semibold">
            {title}
          </h2>
          <Button variant="ghost" size="icon" className="ml-auto size-7" title="Close" data-close onClick={onClose} disabled={!closable}>
            <X />
          </Button>
        </div>
        <div className="min-h-0 flex-1 overflow-auto px-4 py-3">{children}</div>
        {footer && <div className="flex items-center justify-end gap-2 border-t px-4 py-2.5">{footer}</div>}
      </div>
    </div>
  );
}
