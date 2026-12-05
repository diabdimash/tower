// Settings · Data folder (M9 slice 8): the folder this window works on, what it holds, and the engine
// and data format reading it. The folder is chosen when Tower starts (ADR 0004), not here.
import { Check, Copy } from "lucide-react";
import { useState } from "react";

import { api, data } from "@/api/client";
import { Button } from "@/components/ui/button";
import { useApi } from "@/lib/use-api";

import { SettingsShell } from "./SettingsShell";

const count = new Intl.NumberFormat("en-GB");

export function DataFolder() {
  const health = useApi(() => data(api.GET("/api/health")));
  const home = useApi(() => data(api.GET("/api/home")));
  const [copied, setCopied] = useState(false);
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
    </SettingsShell>
  );
}
