// Text colour, chip and icon for each remaining life level. The level comes from the backend.
import { CircleAlert, CircleCheck, TriangleAlert } from "lucide-react";

export const LEVEL_STYLE = {
  red: { ink: "text-rl-red", chip: "bg-rl-red-soft text-rl-red", Icon: CircleAlert },
  amber: { ink: "text-rl-amber", chip: "bg-rl-amber-soft text-rl-amber", Icon: TriangleAlert },
  ok: { ink: "text-rl-ok", chip: "bg-muted text-rl-ok", Icon: CircleCheck },
} as const;
