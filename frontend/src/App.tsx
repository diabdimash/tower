// The app shell: navigation on the left, the current screen on the right, and
// a status bar saying which engine and data folder this window is working on.
// Screens: the scan list (/), one scan's grid (/scans/<id>) and its assessment (/scans/<id>/assessment),
// the batches (/batches) and one batch (/batches/<id>), and the presets (/presets);
// for fatigue, the flaw list (/flaws), one flaw (/flaws/<id>), the flaw batches (/flaw-batches) and one
// flaw batch (/flaw-batches/<id>), and the fatigue presets (/fatigue-presets). The sidebar
// groups them as Corrosion and Fatigue. Ctrl+K finds any scan or screen from anywhere.
import { BookMarked, BookOpen, FolderOpen, Layers, ScanLine, Search, Spline, Waypoints } from "lucide-react";
import { lazy, Suspense, useEffect, useState, type ReactNode } from "react";
import { Route, Switch, useLocation, useSearch } from "wouter";

import { api, data } from "@/api/client";
import { CommandPalette, openPalette } from "@/components/CommandPalette";
import { leaveTo } from "@/lib/leaving";
import { isPackage, onOpenPackage, openPackage, type PackageToOpen } from "@/lib/openPackage";
import { BatchList } from "@/screens/batches/BatchList";
import { FatiguePresetsScreen } from "@/screens/fatiguePresets/FatiguePresetsScreen";
import { FlawBatchList } from "@/screens/flawBatches/FlawBatchList";
import { FlawBatchScreen } from "@/screens/flawBatches/FlawBatchScreen";
import { FlawList } from "@/screens/flaws/FlawList";
import { FlawScreen } from "@/screens/flaws/FlawScreen";
import { PackageDialog } from "@/screens/packages/PackageDialog";
import { PresetsScreen } from "@/screens/presets/PresetsScreen";
import { ScanList } from "@/screens/ScanList";

// The grid screen brings AG Grid (most of the app's code): it loads in its own chunk, fetched once
// the shell is idle, so opening the first scan doesn't wait for it (~0.3 s on a cold start)
const loadScanScreen = () => import("@/screens/scan/ScanScreen");
const ScanScreen = lazy(() => loadScanScreen().then((m) => ({ default: m.ScanScreen })));
const BatchScreen = lazy(() => import("@/screens/batches/BatchScreen").then((m) => ({ default: m.BatchScreen })));
const AssessmentScreen = lazy(() =>
  import("@/screens/assessment/AssessmentScreen").then((m) => ({ default: m.AssessmentScreen })),
);
import { cn } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

export function App() {
  const health = useApi(() => data(api.GET("/api/health")));
  const [location, navigate] = useLocation();
  const search = useSearch();
  const inBatch = location.startsWith("/batches") || (location.startsWith("/scans") && new URLSearchParams(search).has("batch"));
  const [opening, setOpening] = useState<PackageToOpen | null>(null);
  const [imported, setImported] = useState(0);   // the screens load again after an import

  useEffect(() => onOpenPackage(setOpening), []);

  useEffect(() => {
    // The desktop app started with a package's path opens on /?package=<its id here>
    const url = new URL(window.location.href);
    const received = url.searchParams.get("package");
    if (!received) return;
    url.searchParams.delete("package");
    window.history.replaceState(null, "", url.pathname + url.search);
    setOpening({ receivedId: received });
  }, []);

  useEffect(() => {
    // A package dropped anywhere opens; screens that take dropped files handle their own drops first
    const over = (e: DragEvent) => {
      if (e.dataTransfer?.types.includes("Files")) e.preventDefault();   // never the browser opening the file
    };
    const drop = (e: DragEvent) => {
      if (e.defaultPrevented || !e.dataTransfer?.files.length) return;
      e.preventDefault();
      const found = Array.from(e.dataTransfer.files).find(isPackage);
      if (found) openPackage({ file: found });
    };
    window.addEventListener("dragover", over);
    window.addEventListener("drop", drop);
    return () => {
      window.removeEventListener("dragover", over);
      window.removeEventListener("drop", drop);
    };
  }, []);

  useEffect(() => {
    const preload = () => void loadScanScreen();
    if ("requestIdleCallback" in window) {
      const id = requestIdleCallback(preload, { timeout: 2000 });
      return () => cancelIdleCallback(id);
    }
    const id = setTimeout(preload, 500);
    return () => clearTimeout(id);
  }, []);

  return (
    <div className="flex h-full flex-col">
      <div className="flex min-h-0 flex-1">
        <nav className="flex w-52 shrink-0 flex-col gap-0.5 border-r bg-surface px-2 py-3">
          <div className="mb-3 flex items-center gap-2 px-2">
            <div className="flex size-6 items-center justify-center rounded-md bg-primary text-[11px] font-semibold text-primary-foreground">
              T
            </div>
            <span className="font-semibold tracking-tight">Tower</span>
          </div>
          <button
            type="button"
            onClick={openPalette}
            title="Find a scan or screen (Ctrl+K)"
            className="mb-2 flex h-7 items-center gap-2 rounded-md border bg-background px-2 text-muted-foreground hover:text-foreground [&_svg]:size-4"
          >
            <Search />
            <span>Go to…</span>
            <kbd className="ml-auto text-[11px]">Ctrl K</kbd>
          </button>
          <NavGroup label="Corrosion">
            <NavItem
              icon={<ScanLine />}
              label="Scans"
              active={(location === "/" || location.startsWith("/scans")) && !inBatch}
              onClick={() => void leaveTo(navigate, "/")}
            />
            <NavItem
              icon={<Layers />}
              label="Batches"
              active={inBatch}
              onClick={() => void leaveTo(navigate, "/batches")}
            />
            <NavItem
              icon={<BookMarked />}
              label="Presets"
              active={location.startsWith("/presets")}
              onClick={() => void leaveTo(navigate, "/presets")}
            />
          </NavGroup>
          <NavGroup label="Fatigue">
            <NavItem
              icon={<Spline />}
              label="Flaws"
              active={location.startsWith("/flaws")}
              onClick={() => void leaveTo(navigate, "/flaws")}
            />
            <NavItem
              icon={<Waypoints />}
              label="Flaw batches"
              active={location.startsWith("/flaw-batches")}
              onClick={() => void leaveTo(navigate, "/flaw-batches")}
            />
            <NavItem
              icon={<BookOpen />}
              label="Fatigue presets"
              active={location.startsWith("/fatigue-presets")}
              onClick={() => void leaveTo(navigate, "/fatigue-presets")}
            />
          </NavGroup>
        </nav>
        <main className="min-w-0 flex-1 overflow-auto">
          <Switch key={imported}>
            <Route path="/" component={ScanList} />
            <Route path="/batches" component={BatchList} />
            <Route path="/presets" component={PresetsScreen} />
            <Route path="/flaws" component={FlawList} />
            <Route path="/fatigue-presets" component={FatiguePresetsScreen} />
            <Route path="/flaw-batches" component={FlawBatchList} />
            <Route path="/flaw-batches/:id">{(params) => <FlawBatchScreen key={params.id} batchId={params.id} />}</Route>
            <Route path="/flaws/:id">{(params) => <FlawScreen key={params.id} flawId={params.id} />}</Route>
            <Route path="/batches/:id">
              {(params) => (
                <Suspense fallback={<p className="p-6 text-muted-foreground">Opening…</p>}>
                  <BatchScreen key={params.id} batchId={params.id} />
                </Suspense>
              )}
            </Route>
            <Route path="/scans/:id/assessment">
              {(params) => (
                <Suspense fallback={<p className="p-6 text-muted-foreground">Opening…</p>}>
                  <AssessmentScreen key={params.id} scanId={params.id} />
                </Suspense>
              )}
            </Route>
            <Route path="/scans/:id">
              {(params) => (
                <Suspense fallback={<p className="p-6 text-muted-foreground">Opening…</p>}>
                  <ScanScreen key={params.id} scanId={params.id} />
                </Suspense>
              )}
            </Route>
            <Route>
              <p className="p-6 text-muted-foreground">Nothing here.</p>
            </Route>
          </Switch>
        </main>
      </div>
      <CommandPalette />
      {opening && <PackageDialog what={opening} onClose={() => setOpening(null)} onImported={() => setImported((n) => n + 1)} />}
      <footer className="flex h-7 shrink-0 items-center gap-4 border-t bg-surface px-3 text-xs text-muted-foreground">
        {health.state === "ready" && (
          <>
            <span className="shrink-0 whitespace-nowrap">Engine {health.value.engine_version}</span>
            <span className="flex min-w-0 items-center gap-1">
              <FolderOpen className="size-3.5 shrink-0" />
              <span className="truncate" title={health.value.data_root}>
                {health.value.data_root}
              </span>
            </span>
          </>
        )}
        {health.state === "failed" && <span className="text-destructive">Backend not reachable</span>}
      </footer>
    </div>
  );
}

function NavGroup({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div role="group" aria-label={label} className="mb-2 flex flex-col gap-0.5">
      <div className="px-2 pt-1 pb-0.5 text-[11px] font-medium tracking-wide text-muted-foreground uppercase">{label}</div>
      {children}
    </div>
  );
}

function NavItem(props: { icon: ReactNode; label: string; active?: boolean; soon?: boolean; onClick?: () => void }) {
  const { icon, label, active, soon, onClick } = props;
  const Tag = onClick ? "button" : "div";
  return (
    <Tag
      type={onClick ? "button" : undefined}
      onClick={onClick}
      className={cn(
        "flex h-7 items-center gap-2 rounded-md px-2 text-left [&_svg]:size-4",
        active ? "bg-accent font-medium text-accent-foreground" : "text-muted-foreground",
        onClick && !active && "hover:text-foreground",
        soon && "opacity-60",
      )}
    >
      {icon}
      <span>{label}</span>
      {soon && <span className="ml-auto text-[11px]">soon</span>}
    </Tag>
  );
}
