// Home's offer to bring in v1's work (M11 slice 2): shown when v1's own data folder is on this machine
// and anything in it isn't here yet. "Not now" hides it until v1's folder holds something else new.
import { History } from "lucide-react";
import { useState } from "react";

import { fetchV1Offer } from "@/api/client";
import { Button } from "@/components/ui/button";
import { useApi } from "@/lib/use-api";

import { V1ImportDialog } from "./V1ImportDialog";
import { capital, newText } from "./v1ImportText";

const DISMISSED = "tower2.v1-offer.dismissed";

function dismissed(): string | null {
  try {
    return localStorage.getItem(DISMISSED);
  } catch {
    return null;
  }
}

export function V1Offer({ onImported }: { onImported: () => void }) {
  const offer = useApi(() => fetchV1Offer());
  const [hidden, setHidden] = useState(dismissed);
  const [open, setOpen] = useState(false);

  const o = offer.state === "ready" ? offer.value : null;
  const key = o ? `${o.folder}|${o.new}` : null;
  const show = o && o.found && o.new > 0 && hidden !== key;

  return (
    <>
      {show && (
        <section aria-label="v1's work" className="flex items-center gap-3 rounded-md border bg-surface px-4 py-3">
          <span className="grid size-8 shrink-0 place-items-center rounded-[4px] bg-foreground text-background [&_svg]:size-4">
            <History />
          </span>
          <div className="min-w-0 flex-1">
            <p className="font-medium">v1's work is on this machine</p>
            <p className="truncate text-[13px] text-muted-foreground" title={o.folder}>
              {capital(newText(o))} in v1 {o.new === 1 ? "isn't" : "aren't"} here yet. Bring {o.new === 1 ? "it" : "them"} in to carry on here;
              v1's folder stays as it is.
            </p>
          </div>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => {
              try {
                localStorage.setItem(DISMISSED, key!);
              } catch {
                /* not kept: it shows again next time */
              }
              setHidden(key);
            }}
          >
            Not now
          </Button>
          <Button size="sm" onClick={() => setOpen(true)}>
            Review…
          </Button>
        </section>
      )}
      {open && (
        <V1ImportDialog
          folder={null}
          onClose={() => setOpen(false)}
          onImported={() => {
            offer.reload();
            onImported();
          }}
        />
      )}
    </>
  );
}
