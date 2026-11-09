// One flaw (/flaws/<id>). For now its name, flaw batch, preset and histogram;
// the input panels, histogram choice and results follow (M8 slices 4 and 5).
import { ArrowLeft } from "lucide-react";
import { useLocation } from "wouter";

import { fetchFlaw } from "@/api/client";
import { Button } from "@/components/ui/button";
import { useApi } from "@/lib/use-api";

import { histogramText, weldText } from "./listState";

export function FlawScreen({ flawId }: { flawId: string }) {
  const sheet = useApi(() => fetchFlaw(flawId));
  const [, navigate] = useLocation();
  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-4 px-6 py-5">
      <header className="flex items-center gap-2">
        <Button variant="ghost" size="icon" title="Back to the flaws" onClick={() => navigate("/flaws")}>
          <ArrowLeft />
        </Button>
        <h1 className="truncate text-base font-semibold tracking-tight">{sheet.state === "ready" ? sheet.value.flaw.name : "Flaw"}</h1>
      </header>
      {sheet.state === "loading" && <p className="text-muted-foreground">Loading…</p>}
      {sheet.state === "failed" && <p className="text-destructive">Couldn't open the flaw: {sheet.error.message}</p>}
      {sheet.state === "ready" && (
        <>
          <dl className="grid grid-cols-[max-content_1fr] gap-x-6 gap-y-1.5 rounded-lg border bg-surface px-4 py-3">
            <dt className="text-muted-foreground">Flaw batch</dt>
            <dd>{sheet.value.batch?.name ?? "None"}</dd>
            <dt className="text-muted-foreground">Preset</dt>
            <dd>{sheet.value.preset?.name ?? "None"}</dd>
            <dt className="text-muted-foreground">Weld</dt>
            <dd>{sheet.value.is_set ? weldText(sheet.value.inputs) : "No inputs yet"}</dd>
            <dt className="text-muted-foreground">Histogram</dt>
            <dd>{sheet.value.flaw.histogram ? histogramText(sheet.value.flaw.histogram) : "None chosen"}</dd>
          </dl>
          <p className="text-muted-foreground">Setting its inputs and histogram, and assessing it, come with the flaw screen.</p>
        </>
      )}
    </div>
  );
}
