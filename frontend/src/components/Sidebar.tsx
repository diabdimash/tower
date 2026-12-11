// The sidebar: Go to, then one group per module. Corrosion has Scans (the scans in no batch, as the
// Scans screen lists them) and Batches (every batch), with the batches pinned under it; Fatigue has
// its flaws and flaw batches, the same way. Only pinned batches are listed (lib/pins), and the one open
// while it isn't pinned, so the sidebar never grows with the data folder. Then Import and Settings.
// Presets, fatigue presets, histogram sources and the data folder are settings, with their own list.
// It folds to a rail of icons by its own button, or while a screen needs the width (lib/sidebar).
import { House, Layers, Moon, Pin, Package, PanelLeftClose, PanelLeftOpen, ScanLine, Search, Settings, Spline, Sun } from "lucide-react";
import { useRef, type ReactNode } from "react";
import { useLocation, useSearch } from "wouter";

import { api, data } from "@/api/client";
import { openPalette } from "@/components/CommandPalette";
import { leaveTo } from "@/lib/leaving";
import { pickPackage } from "@/lib/openPackage";
import { usePins } from "@/lib/pins";
import { setSidebarOpenByHand, useSidebarFolded } from "@/lib/sidebar";
import { setTheme, useTheme } from "@/lib/theme";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

type Counted = { id: string; name: string; n: number };
type Lists = { scans: number; batchCount: number; flaws: number; flawBatchCount: number; batches: Counted[]; flawBatches: Counted[] };

function useLists(location: string) {
  // Counts and names only (/api/sidebar): read on every move, so it mustn't grow with the scans' states.
  // Lists change on other screens (a batch made, a scan imported): read them again on each move
  const lists = useApi(
    () =>
      data(api.GET("/api/sidebar")).then((s): Lists => ({
        scans: s.loose_scans,
        batchCount: s.batches.length,
        flaws: s.loose_flaws,
        flawBatchCount: s.flaw_batches.length,
        batches: s.batches,
        flawBatches: s.flaw_batches,
      })),
    [location],
  );
  // The last counts stay up while they are read again, rather than blanking on every move
  const last = useRef<Lists | null>(null);
  if (lists.state === "ready") last.current = lists.value;
  return last.current;
}

export function Sidebar() {
  const [location, navigate] = useLocation();
  const search = useSearch();
  const lists = useLists(location);
  const pinnedBatches = usePins("batches");
  const pinnedFlawBatches = usePins("flawBatches");
  const go = (to: string) => () => void leaveTo(navigate, to);

  const batchOfScan = location.startsWith("/scans") ? new URLSearchParams(search).get("batch") : null;
  const openBatch = location.match(/^\/batches\/([^/]+)/)?.[1] ?? batchOfScan;
  const openFlawBatch = location.match(/^\/flaw-batches\/([^/]+)/)?.[1] ?? null;
  const inSettings = location.startsWith("/settings");
  const { folded, asked } = useSidebarFolded();
  const theme = useTheme();
  const night = (
    <button
      type="button"
      aria-label={theme === "dark" ? "Day mode" : "Night mode"}
      title={theme === "dark" ? "Day mode" : "Night mode"}
      onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
      className="grid size-7 place-items-center rounded-[4px] text-muted-foreground hover:bg-hover hover:text-foreground [&_svg]:size-4"
    >
      {theme === "dark" ? <Sun /> : <Moon />}
    </button>
  );

  if (folded)
    return (
      <nav aria-label="Tower 2" className="flex w-[52px] shrink-0 flex-col items-center gap-0.5 border-r bg-sidebar px-1.5 py-2">
        <div className="flex h-9 items-center">
          <span className="grid size-[22px] place-items-center rounded-[2px] bg-primary font-mono text-xs font-semibold text-primary-foreground">T</span>
        </div>
        <Row rail icon={<Search />} label="Go to… (Ctrl K)" onClick={openPalette} />
        <Row rail icon={<House />} label="Home" active={location === "/"} onClick={go("/")} />
        <ModuleHead rail kind="corrosion" label="Corrosion" />
        <Row rail icon={<ScanLine />} label="Scans" active={location.startsWith("/scans") && !openBatch} onClick={go("/scans")} />
        <Row rail icon={<Layers />} label="Batches" active={location.startsWith("/batches")} onClick={go("/batches")} />
        <ModuleHead rail kind="fatigue" label="Fatigue" />
        <Row rail icon={<Spline />} label="Flaws" active={location.startsWith("/flaws")} onClick={go("/flaws")} />
        <Row rail icon={<Layers />} label="Flaw batches" active={location.startsWith("/flaw-batches")} onClick={go("/flaw-batches")} />
        <div className="flex-1" />
        {night}
        <Row rail icon={<Settings />} label="Settings" active={inSettings} onClick={go("/settings")} />
        <Row rail icon={<PanelLeftOpen />} label="Show the sidebar" onClick={() => setSidebarOpenByHand(true)} />
      </nav>
    );

  return (
    <nav aria-label="Tower 2" className="flex w-[232px] shrink-0 flex-col gap-0.5 border-r bg-sidebar p-2">
      <div className="flex h-9 items-center gap-2 px-1.5">
        <span className="grid size-[22px] place-items-center rounded-[2px] bg-primary font-mono text-xs font-semibold text-primary-foreground">
          T
        </span>
        <b className="font-semibold">Tower 2</b>
        <span className="ml-auto">{night}</span>
        <button type="button" aria-label="Fold the sidebar" className="rounded-[4px] p-1 text-muted-foreground hover:bg-hover hover:text-foreground" title={asked ? "Fold the sidebar (this screen needs the width)" : "Fold the sidebar to icons"} onClick={() => setSidebarOpenByHand(false)}>
          <PanelLeftClose className="size-4" />
        </button>
      </div>
      <Row icon={<Search />} label="Go to…" onClick={openPalette} end={<kbd className="t-kbd">Ctrl K</kbd>} />
      <Row icon={<House />} label="Home" active={location === "/"} onClick={go("/")} />

      <ModuleHead kind="corrosion" label="Corrosion" />
      <Row icon={<ScanLine />} label="Scans" count={lists?.scans} active={location.startsWith("/scans") && !openBatch} onClick={go("/scans")} />
      <Row icon={<Layers />} label="Batches" count={lists?.batchCount} active={location === "/batches"} onClick={go("/batches")} />
      <Nested items={lists?.batches} pinned={pinnedBatches} open={openBatch} to={(id) => `/batches/${id}`} go={go} />

      <ModuleHead kind="fatigue" label="Fatigue" />
      <Row icon={<Spline />} label="Flaws" count={lists?.flaws} active={location.startsWith("/flaws") && !openFlawBatch} onClick={go("/flaws")} />
      <Row icon={<Layers />} label="Flaw batches" count={lists?.flawBatchCount} active={location === "/flaw-batches"} onClick={go("/flaw-batches")} />
      <Nested items={lists?.flawBatches} pinned={pinnedFlawBatches} open={openFlawBatch} to={(id) => `/flaw-batches/${id}`} go={go} />

      <div className="flex-1" />
      <Row icon={<Package />} label="Import…" onClick={pickPackage} />
      <Row icon={<Settings />} label="Settings" active={inSettings} onClick={go("/settings")} />
    </nav>
  );
}

/** Pinned batches in the order they were pinned, then the open batch if it isn't pinned (highlighted as open; it goes when left). */
function Nested(props: { items: Counted[] | undefined; pinned: string[]; open: string | null; to: (id: string) => string; go: (to: string) => () => void }) {
  const { items, pinned, open, to, go } = props;
  if (!items) return null;
  const byId = new Map(items.map((b) => [b.id, b]));
  const shown = pinned.map((id) => byId.get(id)).filter((b): b is Counted => !!b);
  const current = open && !pinned.includes(open) ? byId.get(open) : undefined;
  return (
    <>
      {shown.map((b) => (
        <Row key={b.id} nested icon={<Pin />} label={b.name} count={b.n} active={b.id === open} onClick={go(to(b.id))} />
      ))}
      {current && <Row nested icon={<Layers />} label={current.name} count={current.n} active onClick={go(to(current.id))} />}
    </>
  );
}

function ModuleHead({ kind, label, rail }: { kind: "corrosion" | "fatigue"; label: string; rail?: boolean }) {
  return (
    <div className={cn("flex items-center gap-2 pt-3.5 pb-1", rail ? "justify-center" : "px-2")} title={rail ? label : undefined}>
      <span
        className={cn(
          "grid size-[18px] place-items-center rounded-[2px] text-surface [&_svg]:size-3",
          kind === "corrosion" ? "bg-mod-corrosion" : "bg-mod-fatigue",
        )}
      >
        {kind === "corrosion" ? <ScanLine /> : <Spline />}
      </span>
      {!rail && <span className="t-label text-ink-2">{label}</span>}
    </div>
  );
}

function Row(props: {
  icon: ReactNode;
  label: string;
  count?: number;
  end?: ReactNode;
  active?: boolean;
  nested?: boolean;
  rail?: boolean;   // the folded sidebar: the icon alone, the label as its tooltip
  onClick: () => void;
}) {
  const { icon, label, count, end, active, nested, rail, onClick } = props;
  if (rail)
    return (
      <button
        type="button"
        onClick={onClick}
        aria-current={active ? "page" : undefined}
        aria-label={label}
        title={label}
        className={cn(
          "grid size-8 shrink-0 place-items-center rounded-[4px] text-ink-2 hover:bg-hover hover:text-foreground [&_svg]:size-4",
          active && "bg-surface text-foreground shadow-[0_0_0_1px_var(--border)] hover:bg-surface",
        )}
      >
        {icon}
      </button>
    );
  return (
    <button
      type="button"
      onClick={onClick}
      aria-current={active ? "page" : undefined}
      title={label}
      className={cn(
        "flex shrink-0 items-center gap-2 rounded-[4px] px-2 text-left text-ink-2 hover:bg-hover hover:text-foreground [&_svg]:size-3.5 [&_svg]:shrink-0",
        nested ? "h-7 pl-[30px] font-normal [&_svg]:text-muted-foreground" : "h-8 font-medium",
        active && "bg-surface text-foreground shadow-[0_0_0_1px_var(--border)] hover:bg-surface",
      )}
    >
      {icon}
      <span className="min-w-0 truncate">{label}</span>
      {count != null && <span className="ml-auto font-mono text-xs text-muted-foreground">{count}</span>}
      {end && <span className="ml-auto">{end}</span>}
    </button>
  );
}

