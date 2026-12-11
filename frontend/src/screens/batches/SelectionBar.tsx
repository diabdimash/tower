// Above the batch table: what a click does when nothing is selected, else the actions on the rows selected.
// The same height either way, so choosing a row never moves the rows under the pointer.
import { ArrowDownToLine, ArrowUpToLine, Calculator, ChevronDown, Play, Share2, Shrink, SlidersHorizontal, X } from "lucide-react";
import { useState } from "react";

import { MenuItem } from "@/components/MenuItem";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";

import type { Open } from "./BatchScreenDialogs";

export function SelectionBar(props: {
  chosen: string[];          // the selected scans' ids
  inputsView: boolean;
  inOwnOrder: boolean;
  panel: boolean;
  going: boolean;
  onPanel: () => void;
  onOpen: (open: Open) => void;
  onTop: () => void;
  onBottom: () => void;
  onRemove: () => void;
  onClear: () => void;
}) {
  const { chosen, inputsView, onOpen } = props;
  const [advanced, setAdvanced] = useState(false);
  if (chosen.length === 0) {
    return (
      <div className="sticky top-0 z-10 flex h-9 items-center rounded-lg border border-dashed px-3 text-xs text-muted-foreground">
        {inputsView
          ? "Click a value to change it (on selected rows, it goes to all of them); paste a column copied from Excel into a cell to fill down. Double-click a row to open its scan."
          : `Click rows to select them (Shift-click a range), double-click to open a scan${props.inOwnOrder ? "; drag ⠿ to reorder" : ""}`}
      </div>
    );
  }
  return (
    <div className="sticky top-0 z-10 flex h-9 items-center gap-1 overflow-x-auto rounded-lg border bg-accent px-2 text-accent-foreground">
      <span className="shrink-0 px-1 font-medium">{chosen.length} selected</span>
      <Button variant="ghost" size="sm" aria-pressed={props.panel} onClick={props.onPanel} title="Set inputs on the selected scans together, in a panel beside the table">
        <SlidersHorizontal />
        Inputs…
      </Button>
      {inputsView && (
        <Button variant="ghost" size="sm" title="Each selected scan's own auto corrosion rate, from its readings" onClick={() => onOpen({ kind: "rates", ids: chosen })}>
          <Calculator />
          Auto corrosion rate…
        </Button>
      )}
      <Button variant="ghost" size="sm" disabled={props.going} onClick={() => onOpen({ kind: "assess", ids: chosen })}>
        <Play />
        Assess
      </Button>
      <Button variant="ghost" size="icon" className="size-8" title="To the top of the batch" aria-label="To the top" onClick={props.onTop}>
        <ArrowUpToLine />
      </Button>
      <Button variant="ghost" size="icon" className="size-8" title="To the bottom of the batch" aria-label="To the bottom" onClick={props.onBottom}>
        <ArrowDownToLine />
      </Button>
      <Button variant="ghost" size="sm" onClick={() => onOpen({ kind: "move" })}>
        Move to another batch…
      </Button>
      <Button variant="ghost" size="sm" title="Export the selected scans as a .corr package, to import on another machine" onClick={() => onOpen({ kind: "share-selection" })}>
        <Share2 />
        Export…
      </Button>
      <Button variant="ghost" size="sm" onClick={props.onRemove}>
        Take out of the batch
      </Button>
      <Popover open={advanced} onOpenChange={setAdvanced}>
        <PopoverTrigger asChild>
          <Button variant="ghost" size="sm" title="Less common actions on the selected scans">
            Advanced
            <ChevronDown />
          </Button>
        </PopoverTrigger>
        <PopoverContent align="start" className="w-72 p-1">
          <MenuItem
            onClick={() => {
              setAdvanced(false);
              onOpen({ kind: "compress" });
            }}
          >
            <Shrink />
            <span>
              <span className="block">Compress readings…</span>
              <span className="block text-xs text-muted-foreground">To the pipe type's standard count round the pipe, as v1</span>
            </span>
          </MenuItem>
        </PopoverContent>
      </Popover>
      <Button variant="ghost" size="icon" className="ml-auto size-7" title="Clear the selection" onClick={props.onClear}>
        <X />
      </Button>
    </div>
  );
}
