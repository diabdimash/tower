// The reading limits the view is classed against: the scan's own (from its
// inputs) or a preview to try others. A preview is never saved.
import { SlidersHorizontal } from "lucide-react";
import { useState, type FormEvent } from "react";

import type { PreviewLimits, ReadingSummary } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";

type Props = {
  summary: ReadingSummary;
  hasInputs: boolean;
  onPreview: (limits: PreviewLimits | null) => void;
};

export function Limits({ summary, hasInputs, onPreview }: Props) {
  const [open, setOpen] = useState(false);
  const { limits } = summary;
  const [nominal, setNominal] = useState("");
  const [minReal, setMinReal] = useState("");
  const [upper, setUpper] = useState("");

  function load() {
    setNominal(limits.nominal_wall_in?.toString() ?? "");
    setMinReal(limits.minimum_real_value_mm?.toString() ?? "");
    setUpper(limits.upper_reading_limit?.toString() ?? "1.2");
  }

  const parsed = {
    nominal: nominal.trim() === "" ? null : Number(nominal),
    minReal: minReal.trim() === "" ? 0 : Number(minReal),
    upper: Number(upper),
  };
  const valid =
    (parsed.nominal === null || (Number.isFinite(parsed.nominal) && parsed.nominal > 0)) &&
    Number.isFinite(parsed.minReal) && parsed.minReal >= 0 &&
    Number.isFinite(parsed.upper) && parsed.upper > 0;

  function apply(event: FormEvent) {
    event.preventDefault();
    if (!valid) return;
    onPreview({
      ...(parsed.nominal !== null ? { nominal_wall_in: parsed.nominal } : {}),
      minimum_real_value_mm: parsed.minReal,
      upper_reading_limit: parsed.upper,
    });
    setOpen(false);
  }

  return (
    <Popover
      open={open}
      onOpenChange={(next) => {
        if (next) load();
        setOpen(next);
      }}
    >
      <PopoverTrigger asChild>
        <Button variant="outline" title="Reading limits">
          <SlidersHorizontal />
          Limits
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-80">
        <form onSubmit={apply} className="flex flex-col gap-3">
          <p className="font-medium">Reading limits</p>
          <Field label="Nominal wall" unit="in" value={nominal} onChange={setNominal} placeholder="not set" />
          <Field label="Min real value" unit="mm" value={minReal} onChange={setMinReal} placeholder="none" />
          <Field label="Upper reading limit" unit="× nominal" value={upper} onChange={setUpper} />
          <p className="text-xs text-muted-foreground">
            {hasInputs
              ? "Trying other limits re-colours this view only; the scan's inputs stay as they are."
              : "This scan has no inputs yet, so these limits are only for this view."}
          </p>
          <div className="flex justify-end gap-2">
            {!summary.limits_are_the_scans && (
              <Button
                type="button"
                variant="ghost"
                onClick={() => {
                  onPreview(null);
                  setOpen(false);
                }}
              >
                Use the scan's limits
              </Button>
            )}
            <Button type="submit" disabled={!valid}>
              Apply
            </Button>
          </div>
        </form>
      </PopoverContent>
    </Popover>
  );
}

function Field(props: { label: string; unit: string; value: string; onChange: (v: string) => void; placeholder?: string }) {
  return (
    <label className="grid grid-cols-[1fr_7rem_4.5rem] items-center gap-2">
      <span>{props.label}</span>
      <Input
        inputMode="decimal"
        value={props.value}
        placeholder={props.placeholder}
        onChange={(e) => props.onChange(e.target.value)}
        aria-invalid={props.value.trim() !== "" && !Number.isFinite(Number(props.value))}
      />
      <span className="text-xs text-muted-foreground">{props.unit}</span>
    </label>
  );
}
