// The sidebar: Go to, then one group per module, each with its list and the batches inside it
// (scans and batches are one thing, as are flaws and flaw batches), then Open package and Settings.
// Presets, fatigue presets and the rest are settings, listed under Settings while one is open.
import { BookMarked, BookOpen, CircleDot, House, Layers, Package, ScanLine, Search, Settings, Spline } from "lucide-react";
import { useEffect, useRef, type ReactNode } from "react";
import { useLocation, useSearch } from "wouter";

import { api, data } from "@/api/client";
import { openPalette } from "@/components/CommandPalette";
import { leaveTo } from "@/lib/leaving";
import { openPackage } from "@/lib/openPackage";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";

const SHOWN = 5;   // batches listed under a module before "n more"

type Counted = { id: string; name: string; n: number; created: string };

// Batches that hold something first, newest first; empty ones only behind "n more"
const byUse = (a: Counted, b: Counted) => Number(b.n > 0) - Number(a.n > 0) || b.created.localeCompare(a.created);

function useLists(location: string) {
  const lists = useApi(() =>
    Promise.all([
      data(api.GET("/api/scans")),
      data(api.GET("/api/batches")),
      data(api.GET("/api/flaws")),
      data(api.GET("/api/flaw-batches")),
    ]).then(([scans, batches, flaws, flawBatches]) => ({
      scans: scans.length,
      flaws: flaws.length,
      batches: batches.map((b): Counted => ({ id: b.id, name: b.name, n: b.n_scans, created: b.created_at })).sort(byUse),
      flawBatches: flawBatches.map((b): Counted => ({ id: b.id, name: b.name, n: b.n_flaws, created: b.created_at })).sort(byUse),
    })),
  );
  // Lists change on other screens (a batch made, a scan imported): read them again on each move
  const first = useRef(true);
  const { reload } = lists;
  useEffect(() => {
    if (first.current) {
      first.current = false;
      return;
    }
    reload();
  }, [location, reload]);
  return lists.state === "ready" ? lists.value : null;
}

export function Sidebar() {
  const [location, navigate] = useLocation();
  const search = useSearch();
  const lists = useLists(location);
  const go = (to: string) => () => void leaveTo(navigate, to);

  const batchOfScan = location.startsWith("/scans") ? new URLSearchParams(search).get("batch") : null;
  const openBatch = location.match(/^\/batches\/([^/]+)/)?.[1] ?? batchOfScan;
  const openFlawBatch = location.match(/^\/flaw-batches\/([^/]+)/)?.[1] ?? null;
  const inSettings = location.startsWith("/presets") || location.startsWith("/fatigue-presets");

  return (
    <nav aria-label="Tower" className="flex w-[232px] shrink-0 flex-col gap-0.5 border-r bg-sidebar p-2">
      <div className="flex h-9 items-center gap-2 px-1.5">
        <span className="grid size-[22px] place-items-center rounded-[2px] bg-primary font-mono text-xs font-semibold text-primary-foreground">
          T
        </span>
        <b className="font-semibold">Tower</b>
      </div>
      <Row icon={<Search />} label="Go to…" onClick={openPalette} end={<kbd className="t-kbd">Ctrl K</kbd>} />
      <Row icon={<House />} label="Home" active={location === "/"} onClick={go("/")} />

      <ModuleHead kind="corrosion" label="Corrosion" />
      <Row icon={<ScanLine />} label="Scans" count={lists?.scans} active={location.startsWith("/scans") && !openBatch} onClick={go("/scans")} />
      <Nested
        items={lists?.batches}
        open={openBatch}
        icon={<Layers />}
        to={(id) => `/batches/${id}`}
        more={(n) => `${n} more batches`}
        all="/batches"
        allLabel="All batches"
        allActive={location === "/batches"}
        go={go}
      />

      <ModuleHead kind="fatigue" label="Fatigue" />
      <Row icon={<Spline />} label="Flaws" count={lists?.flaws} active={location.startsWith("/flaws")} onClick={go("/flaws")} />
      <Nested
        items={lists?.flawBatches}
        open={openFlawBatch}
        icon={<Layers />}
        to={(id) => `/flaw-batches/${id}`}
        more={(n) => `${n} more flaw batches`}
        all="/flaw-batches"
        allLabel="All flaw batches"
        allActive={location === "/flaw-batches"}
        go={go}
      />

      <div className="flex-1" />
      <Row icon={<Package />} label="Open package…" onClick={pickPackage} />
      <Row icon={<Settings />} label="Settings" active={inSettings} onClick={go("/presets")} />
      {inSettings && (
        <>
          <Row nested icon={<BookMarked />} label="Corrosion presets" active={location.startsWith("/presets")} onClick={go("/presets")} />
          <Row nested icon={<BookOpen />} label="Fatigue presets" active={location.startsWith("/fatigue-presets")} onClick={go("/fatigue-presets")} />
        </>
      )}
    </nav>
  );
}

function Nested(props: {
  items: Counted[] | undefined;
  open: string | null;
  icon: ReactNode;
  to: (id: string) => string;
  more: (n: number) => string;
  all: string;
  allLabel: string;
  allActive: boolean;
  go: (to: string) => () => void;
}) {
  const { items, open, icon, to, more, all, allLabel, allActive, go } = props;
  if (!items) return null;
  // The open one always shows, even when it isn't among the first few
  const shown = items.slice(0, SHOWN).filter((b) => b.n > 0);
  const current = items.find((b) => b.id === open);
  if (current && !shown.includes(current)) shown.push(current);
  const rest = items.length - shown.length;
  return (
    <>
      {shown.map((b) => (
        <Row key={b.id} nested icon={icon} label={b.name} count={b.n} active={b.id === open} onClick={go(to(b.id))} />
      ))}
      {rest > 0 && <Row nested icon={<CircleDot />} label={more(rest)} active={allActive} onClick={go(all)} />}
      {rest <= 0 && items.length > 0 && <Row nested icon={<CircleDot />} label={allLabel} active={allActive} onClick={go(all)} />}
    </>
  );
}

function ModuleHead({ kind, label }: { kind: "corrosion" | "fatigue"; label: string }) {
  return (
    <div className="flex items-center gap-2 px-2 pt-3.5 pb-1">
      <span
        className={cn(
          "grid size-[18px] place-items-center rounded-[2px] text-surface [&_svg]:size-3",
          kind === "corrosion" ? "bg-mod-corrosion" : "bg-mod-fatigue",
        )}
      >
        {kind === "corrosion" ? <ScanLine /> : <Spline />}
      </span>
      <span className="t-label text-ink-2">{label}</span>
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
  onClick: () => void;
}) {
  const { icon, label, count, end, active, nested, onClick } = props;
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

function pickPackage() {
  const input = document.createElement("input");
  input.type = "file";
  input.accept = ".corr,.flaw";
  input.onchange = () => {
    const file = input.files?.[0];
    if (file) openPackage({ file });
  };
  input.click();
}
