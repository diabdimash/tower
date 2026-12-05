// A newer Tower 2 (M11 slice 3): when the shared update file names a newer version than this one, a
// card over the top right says which, with its notes; "Show installer" selects the installer in
// Explorer. "Later" hides it until Tower 2 starts again. Asked once, when the window opens.
import { CircleArrowUp, Loader2, X } from "lucide-react";
import { useEffect, useState } from "react";

import { ApiFailure, fetchUpdate, showInstaller, type Update } from "@/api/client";
import { Button } from "@/components/ui/button";

const SHOWN = 4;   // notes before "+N more"

export function UpdateBanner() {
  const [update, setUpdate] = useState<Update | null>(null);
  const [all, setAll] = useState(false);
  const [busy, setBusy] = useState(false);
  const [why, setWhy] = useState<string | null>(null);

  useEffect(() => {
    let live = true;
    fetchUpdate().then(
      (news) => live && setUpdate(news.update ?? null),
      () => undefined,   // no news is no banner
    );
    return () => {
      live = false;
    };
  }, []);

  if (!update) return null;
  const notes = all ? update.notes : update.notes.slice(0, SHOWN);

  return (
    <aside
      role="status"
      aria-label="Update"
      className="fixed top-3 right-3 z-40 flex w-[26rem] max-w-[calc(100vw-1.5rem)] flex-col overflow-hidden rounded-lg border bg-surface shadow-lg"
    >
      <div className="flex items-start gap-3 px-4 pt-3.5 pb-2.5">
        <CircleArrowUp className="mt-0.5 size-5 shrink-0 text-link" />
        <div className="min-w-0 flex-1">
          <p className="font-semibold">Tower 2 {update.version} is available</p>
          <p className="text-xs text-muted-foreground">
            Install it over this one: your data stays as it is.{update.size_mb ? ` ${Math.round(update.size_mb)} MB.` : ""}
          </p>
        </div>
        <Button variant="ghost" size="sm" className="-mt-1 -mr-2" title="Later" aria-label="Later" onClick={() => setUpdate(null)}>
          <X />
        </Button>
      </div>
      {notes.length > 0 && (
        <ul className="flex max-h-48 flex-col gap-1 overflow-y-auto border-t px-4 py-2.5 text-[13px]">
          {notes.map((n, i) => (
            <li key={i} className="flex items-start gap-2">
              <span className="mt-1.5 size-1.5 shrink-0 rounded-full bg-ok" />
              <span className="min-w-0">{n}</span>
            </li>
          ))}
          {!all && update.notes.length > SHOWN && (
            <li>
              <button type="button" className="pl-3.5 text-xs text-link hover:underline" onClick={() => setAll(true)}>
                {update.notes.length - SHOWN} more
              </button>
            </li>
          )}
        </ul>
      )}
      {why && (
        <p role="alert" className="border-t px-4 py-2 text-xs text-destructive">
          {why}
        </p>
      )}
      <div className="flex items-center justify-end gap-2 border-t bg-muted px-4 py-2">
        <Button variant="ghost" size="sm" onClick={() => setUpdate(null)}>
          Later
        </Button>
        <Button
          size="sm"
          disabled={busy}
          title={update.installer}
          onClick={() => {
            setBusy(true);
            setWhy(null);
            showInstaller().then(
              () => setBusy(false),
              (e: unknown) => {
                setBusy(false);
                setWhy(e instanceof ApiFailure ? e.body.detail : String(e));
              },
            );
          }}
        >
          {busy && <Loader2 className="animate-spin" />}
          Show installer
        </Button>
      </div>
    </aside>
  );
}
