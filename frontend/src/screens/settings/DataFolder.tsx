// Settings · Data folder (M9 slice 8): the folder this window works on, what it holds, bringing in
// v1's work (M11 slice 2) from v1's own folder or another, and the versions reading it. The folder is
// chosen when Tower starts (ADR 0004), not here.
import { Check, Copy, FolderOpen, History } from "lucide-react";
import { useState } from "react";

import { api, data, fetchV1Offer } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { folderPicker } from "@/lib/desktop";
import { useApi } from "@/lib/use-api";
import { V1ImportDialog } from "@/screens/v1import/V1ImportDialog";
import { capital, newText } from "@/screens/v1import/v1ImportText";

import { SettingsShell } from "./SettingsShell";

const count = new Intl.NumberFormat("en-GB");

export function DataFolder() {
  const health = useApi(() => data(api.GET("/api/health")));
  const home = useApi(() => data(api.GET("/api/home")));
  const [copied, setCopied] = useState(false);
  const v1 = useApi(() => fetchV1Offer());
  const [bringing, setBringing] = useState<{ folder: string | null } | null>(null);
  const [typed, setTyped] = useState("");
  const pick = folderPicker();
  const root = health.state === "ready" ? health.value.data_root : null;
  const h = home.state === "ready" ? home.value : null;
  const held: [string, number | undefined][] = h
    ? [
        ["Scans", h.corrosion.summary.scans],
        ["Batches", h.corrosion.groups.filter((g) => g.id).length + h.corrosion.empty_batches],
        ["Flaws", h.fatigue.summary.flaws],
        ["Flaw batches", h.fatigue.groups.filter((g) => g.id).length + h.fatigue.empty_batches],
      ]
    : [];

  return (
    <SettingsShell page="data">
      <div className="flex max-w-3xl flex-1 flex-col gap-5 p-6">
        <section className="flex flex-col gap-2">
          <p className="t-label">This window works on</p>
          <div className="flex items-center gap-2 rounded-md border bg-surface px-3 py-2.5">
            <code className="min-w-0 flex-1 truncate font-mono text-[13px]" title={root ?? undefined}>
              {root ?? (health.state === "failed" ? "Couldn't ask the backend" : "…")}
            </code>
            <Button
              variant="ghost"
              size="sm"
              disabled={!root}
              title="Copy the folder's path"
              onClick={() => {
                if (!root) return;
                void navigator.clipboard?.writeText(root).then(() => {
                  setCopied(true);
                  setTimeout(() => setCopied(false), 1500);
                });
              }}
            >
              {copied ? <Check /> : <Copy />}
              {copied ? "Copied" : "Copy path"}
            </Button>
          </div>
          <p className="text-xs leading-5 text-muted-foreground">
            Everything Tower makes is kept here: the scans and their readings, inputs and answers, the flaws and theirs, the batches and the presets. Tower never writes into a
            folder of the first Tower's data; scans and flaws come over from it by import. Another folder is chosen when Tower starts: TOWER2_DATA_ROOT if set, otherwise
            Tower2 in this user's app data.
          </p>
        </section>

        <section className="flex flex-col gap-2">
          <p className="t-label">What it holds</p>
          <dl className="grid grid-cols-4 overflow-hidden rounded-md border bg-surface">
            {(held.length ? held : (["Scans", "Batches", "Flaws", "Flaw batches"].map((l) => [l, undefined]) as [string, number | undefined][])).map(([label, n], i) => (
              <div key={label} className={i ? "border-l px-3 py-2.5" : "px-3 py-2.5"}>
                <dt className="t-label">{label}</dt>
                <dd className="font-mono text-xl font-semibold tabular-nums">{n === undefined ? "–" : count.format(n)}</dd>
              </div>
            ))}
          </dl>
        </section>

        <section className="flex flex-col gap-2">
          <p className="t-label">v1's work</p>
          <div className="flex items-center gap-3 rounded-md border bg-surface px-3 py-2.5">
            <History className="size-4 shrink-0 text-muted-foreground" />
            <div className="min-w-0 flex-1">
              <p className="truncate font-mono text-[13px]" title={v1.state === "ready" ? v1.value.folder : undefined}>
                {v1.state === "ready" ? v1.value.folder : v1.state === "failed" ? "Couldn't ask the backend" : "…"}
              </p>
              <p className="text-xs text-muted-foreground">
                {v1.state !== "ready"
                  ? "v1's data folder on this machine"
                  : !v1.value.found
                    ? `v1's data folder on this machine: ${v1.value.why_not}`
                    : v1.value.new
                      ? `${capital(newText(v1.value))} not here yet`
                      : "Everything in it is here"}
              </p>
            </div>
            <Button variant="outline" size="sm" disabled={v1.state !== "ready" || !v1.value.found} onClick={() => setBringing({ folder: null })}>
              Bring in…
            </Button>
          </div>
          {pick ? (
            <div>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => {
                  void pick().then((f) => f && setBringing({ folder: f }));
                }}
              >
                <FolderOpen />
                Another v1 folder…
              </Button>
            </div>
          ) : (
            <form
              className="flex items-center gap-2"
              onSubmit={(e) => {
                e.preventDefault();
                if (typed.trim()) setBringing({ folder: typed.trim() });
              }}
            >
              <Input className="h-8 flex-1 font-mono text-[13px]" placeholder="Another v1 data folder's path" value={typed} onChange={(e) => setTyped(e.target.value)} />
              <Button variant="outline" size="sm" type="submit" disabled={!typed.trim()}>
                Look in it…
              </Button>
            </form>
          )}
          <p className="text-xs leading-5 text-muted-foreground">
            Scans, batches, presets, flaws, flaw batches and fatigue presets come across from a v1 data folder, which is only read. Bringing one in again later picks up
            only what is new since.
          </p>
        </section>

        <section className="flex flex-col gap-2">
          <p className="t-label">Reading it</p>
          <dl className="grid grid-cols-[160px_1fr] gap-y-1.5 text-[13px]">
            <dt className="text-muted-foreground">Tower 2</dt>
            <dd className="font-mono">{health.state === "ready" ? health.value.app_version : "–"}</dd>
            <dt className="text-muted-foreground">Engine</dt>
            <dd className="font-mono">{health.state === "ready" ? health.value.engine_version : "–"}</dd>
            <dt className="text-muted-foreground">Data format</dt>
            <dd className="font-mono">{health.state === "ready" ? `version ${health.value.schema_version}` : "–"}</dd>
          </dl>
          <p className="text-xs text-muted-foreground">An answer made by another engine version is marked "older engine" until it is assessed again.</p>
        </section>
      </div>
      {bringing && (
        <V1ImportDialog
          folder={bringing.folder}
          onClose={() => setBringing(null)}
          onImported={() => {
            v1.reload();
            home.reload();
          }}
        />
      )}
    </SettingsShell>
  );
}
