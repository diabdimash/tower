// The auto corrosion rate, on request: worked out from the scan's thinnest
// valid reading with the saved inputs, shown with its working, and used only
// when the engineer says so.
import { Calculator } from "lucide-react";
import { useState } from "react";

import { ApiFailure, fetchAutoCorrosionRate, type AutoCorrosionRate } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";

export function AutoRate(props: { scanId: string; beforeAsking: () => Promise<boolean>; onUse: (rate: number) => void }) {
  const { scanId, beforeAsking, onUse } = props;
  const [open, setOpen] = useState(false);
  const [rate, setRate] = useState<AutoCorrosionRate | { why: string } | null>(null);

  async function ask(next: boolean) {
    setOpen(next);
    if (!next) return;
    setRate(null);
    if (!(await beforeAsking())) {
      setRate({ why: "the inputs typed so far aren't saved yet" });
      return;
    }
    fetchAutoCorrosionRate(scanId).then(setRate, (e: unknown) =>
      setRate({ why: e instanceof ApiFailure ? e.body.detail : String(e) }),
    );
  }

  return (
    <Popover open={open} onOpenChange={(next) => void ask(next)}>
      <PopoverTrigger asChild>
        <Button variant="ghost" size="icon" title="Work out the corrosion rate from the scan">
          <Calculator />
        </Button>
      </PopoverTrigger>
      <PopoverContent align="end" className="w-80">
        <p className="mb-2 font-medium">Auto corrosion rate</p>
        {rate === null && <p className="text-muted-foreground">Working it out…</p>}
        {rate && "why" in rate && <p className="text-destructive">No rate: {rate.why}.</p>}
        {rate && "rate_mm_per_yr" in rate && (
          <>
            <table className="mb-2 w-full text-sm tabular-nums">
              <tbody>
                <Line label="Nominal wall" value={`${rate.nominal_wall_mm.toFixed(3)} mm`} />
                <Line label="Thinnest valid reading" value={`${rate.thinnest_reading_mm.toFixed(3)} mm`} />
                <Line label="Years in service" value={`${rate.years_service}`} />
                <Line label="Loss per year" value={`${rate.calculated_mm_per_yr.toFixed(3)} mm/yr`} />
                <Line label="Floor for the pipe type" value={`${rate.floor_mm_per_yr.toFixed(3)} mm/yr`} />
              </tbody>
            </table>
            <p className="mb-3 text-xs text-muted-foreground">
              From {rate.valid_readings.toLocaleString()} valid readings
              {rate.floored ? "; below the floor, so the floor is used." : "."}
            </p>
            <Button
              className="w-full"
              onClick={() => {
                onUse(rate.rate_mm_per_yr);
                setOpen(false);
              }}
            >
              Use {rate.rate_mm_per_yr.toFixed(3)} mm/yr
            </Button>
          </>
        )}
      </PopoverContent>
    </Popover>
  );
}

function Line({ label, value }: { label: string; value: string }) {
  return (
    <tr className="border-b last:border-0">
      <td className="py-1 text-muted-foreground">{label}</td>
      <td className="py-1 text-right">{value}</td>
    </tr>
  );
}
