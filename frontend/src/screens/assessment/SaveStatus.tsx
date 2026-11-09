// How the inputs on screen stand against what is saved: saved (or still the
// defaults), saving, refused, or not reaching the server and retrying.
import { Check, CircleAlert, CloudOff, Loader2 } from "lucide-react";

import { Button } from "@/components/ui/button";

import type { InputsStatus } from "./useInputs";

export function SaveStatus({ status, onRetry }: { status: InputsStatus; onRetry: () => void }) {
  const plural = (n: number, what: string) => `${n} ${what}${n === 1 ? "" : "s"}`;
  switch (status.state) {
    case "saved":
      return (
        <span
          className="flex items-center gap-1.5 whitespace-nowrap text-sm text-muted-foreground [&_svg]:size-4"
          title={status.isSet ? "Inputs saved" : "Defaults, not saved yet"}
        >
          <Check className="text-emerald-600" />
          <span className="max-lg:hidden">{status.isSet ? "Inputs saved" : "Defaults, not saved yet"}</span>
        </span>
      );
    case "unsaved":
    case "saving":
      return (
        <span className="flex items-center gap-1.5 whitespace-nowrap text-sm text-muted-foreground [&_svg]:size-4">
          <Loader2 className="animate-spin text-primary" />
          Saving {plural(status.count, "input")}…
        </span>
      );
    case "refused":
      return (
        <span className="flex items-center gap-1.5 whitespace-nowrap text-sm text-destructive [&_svg]:size-4">
          <CircleAlert />
          {plural(status.count, "input")} not saved
        </span>
      );
    case "retrying":
      return (
        <Button variant="ghost" className="text-destructive" title={status.why} onClick={onRetry}>
          <CloudOff />
          {plural(status.count, "input")} not saved · retrying
        </Button>
      );
  }
}
