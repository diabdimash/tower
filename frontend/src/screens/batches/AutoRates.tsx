// Each selected scan's own auto corrosion rate, from its readings, before it is saved (the inputs panel
// and the batch table offer it); and how a bulk change of inputs, or its refusal, is put in words, for the
// inputs panel and the column setters.
import { Check, Loader2 } from "lucide-react";
import { useEffect, useState } from "react";

import { applyAutoRates, fetchAutoRates, type BulkOutcome, type ScanRate } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { errorText } from "@/lib/errors";

const three = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });

export function outcomeText(o: BulkOutcome, n: number): string {
  if (!o.changed.length) return `Every scan has these values already: nothing to change.`;
  const same = o.unchanged.length ? ` (${o.unchanged.length} have these values already)` : "";
  const stale = o.now_stale.length ? `; ${o.now_stale.length} up-to-date answer${o.now_stale.length === 1 ? "" : "s"} become${o.now_stale.length === 1 ? "s" : ""} stale` : "";
  return `Changes ${o.changed.length} of ${n} scan${n === 1 ? "" : "s"}${same}${stale}.`;
}

/** Each scan's own auto corrosion rate, calculated on request; used only when asked. */
export function AutoRates({ scanIds, onBack, onDone }: { scanIds: string[]; onBack: () => void; onDone: (o: BulkOutcome) => void }) {
  const [rows, setRows] = useState<ScanRate[] | null>(null);
  const [failed, setFailed] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    fetchAutoRates(scanIds).then(setRows, (e: unknown) => setFailed(errorText(e)));
  }, [scanIds]);
  const usable = rows?.filter((r) => r.rate) ?? [];
  const skipped = rows?.filter((r) => !r.rate) ?? [];

  async function use() {
    setBusy(true);
    try {
      onDone((await applyAutoRates(scanIds)).outcome);
    } catch (e) {
      setFailed(errorText(e));
      setBusy(false);
    }
  }

  return (
    <Dialog
      title="Auto corrosion rate for each scan"
      onClose={onBack}
      closable={!busy}
      className="max-w-3xl"
      footer={
        <>
          <span className="mr-auto text-xs text-muted-foreground">
            {rows && `${usable.length} with a rate${skipped.length ? `, ${skipped.length} without (left as they are)` : ""}`}
          </span>
          <Button variant="ghost" onClick={onBack} disabled={busy}>
            Back
          </Button>
          <Button onClick={() => void use()} disabled={busy || usable.length === 0}>
            {busy ? <Loader2 className="animate-spin" /> : <Check />}
            Use these rates
          </Button>
        </>
      }
    >
      <p className="mb-2 text-xs text-muted-foreground">
        Each scan's rate from its thinnest valid reading and its own saved inputs (nominal wall, years in service), raised to its pipe type's floor.
        Nothing is saved until you use them; each scan then gets its own rate.
      </p>
      {failed && <p className="text-destructive">{failed}</p>}
      {!rows && !failed && (
        <p className="flex items-center gap-2 text-muted-foreground">
          <Loader2 className="size-4 animate-spin" />
          Working out each scan's rate from its readings…
        </p>
      )}
      {rows && (
        <table className="w-full text-sm">
          <thead className="text-left text-xs text-muted-foreground">
            <tr className="border-b">
              <th className="w-2/5 py-1.5 pr-2 font-medium">Scan</th>
              <th className="px-2 py-1.5 text-right font-medium">Now (mm/yr)</th>
              <th className="px-2 py-1.5 text-right font-medium">Auto (mm/yr)</th>
              <th className="py-1.5 pl-2 font-medium">From</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.scan_id} className="border-b last:border-0">
                <td className="max-w-0 truncate py-1 pr-2" title={r.name}>
                  {r.name}
                </td>
                <td className="px-2 py-1 text-right text-muted-foreground tabular-nums">{three.format(r.current_mm_per_yr)}</td>
                <td className="px-2 py-1 text-right font-medium tabular-nums">{r.rate ? three.format(r.rate.rate_mm_per_yr) : "–"}</td>
                <td className="py-1 pl-2 text-xs text-muted-foreground">
                  {r.rate
                    ? `thinnest ${three.format(r.rate.thinnest_reading_mm)} mm over ${r.rate.years_service} years${r.rate.floored ? `; raised to the floor ${three.format(r.rate.floor_mm_per_yr)}` : ""}`
                    : <span className="text-destructive">{r.why}</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </Dialog>
  );
}
