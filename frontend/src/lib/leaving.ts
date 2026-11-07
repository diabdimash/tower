// Leaving a screen by any way (its own buttons, the command palette, a link)
// asks the screen first: the grid flushes its edits and warns of conflicts,
// the inputs flush what was typed. One screen is open at a time, so there is
// one check; a screen sets it while mounted and clears it as it goes.
type Check = () => Promise<boolean>;   // true: go ahead

let check: Check | null = null;

/** Set the open screen's check; returns the function that clears it (for an effect's cleanup). */
export function guardLeaving(next: Check): () => void {
  check = next;
  return () => {
    if (check === next) check = null;
  };
}

/** Whether the open screen lets the app leave it. */
export async function mayLeave(): Promise<boolean> {
  return check ? check() : true;
}

/** Navigate once the open screen agrees. */
export async function leaveTo(navigate: (to: string) => void, to: string): Promise<boolean> {
  if (!(await mayLeave())) return false;
  navigate(to);
  return true;
}
