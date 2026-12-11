// One line of a "More" or "Advanced" popover menu.
import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

export function MenuItem({ children, onClick, danger, disabled }: { children: ReactNode; onClick: () => void; danger?: boolean; disabled?: boolean }) {
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={onClick}
      className={cn("flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-left hover:bg-muted disabled:opacity-50 [&_svg]:size-4", danger && "text-destructive")}
    >
      {children}
    </button>
  );
}
