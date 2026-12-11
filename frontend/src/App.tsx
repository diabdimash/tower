// The app shell: navigation on the left, the current screen on the right, and
// a status bar saying which engine and data folder this window is working on, and a newer version when
// there is one.
// Screens: the scan list (/), one scan's grid (/scans/<id>) and its assessment (/scans/<id>/assessment),
// the batches (/batches) and one batch (/batches/<id>), and the settings (/settings/…: the data folder,
// for fatigue, the flaw list (/flaws), one flaw (/flaws/<id>), the flaw batches (/flaw-batches) and one
// flaw batch (/flaw-batches/<id>); the presets, fatigue presets and histogram sources are settings. The sidebar
// groups them as Corrosion and Fatigue. Ctrl+K finds any scan or screen from anywhere.
import { FolderOpen } from "lucide-react";
import { lazy, Suspense, useEffect, useState } from "react";
import { Redirect, Route, Switch, useLocation } from "wouter";

import { api, data } from "@/api/client";
import { CommandPalette } from "@/components/CommandPalette";
import { ErrorBoundary } from "@/components/ErrorBoundary";
import { Sidebar } from "@/components/Sidebar";
import { UpdateBanner } from "@/components/UpdateBanner";
import { isPackage, onOpenPackage, openPackage, type PackageToOpen } from "@/lib/openPackage";
import { BatchList } from "@/screens/batches/BatchList";
import { FatiguePresetsScreen } from "@/screens/fatiguePresets/FatiguePresetsScreen";
import { FlawBatchList } from "@/screens/flawBatches/FlawBatchList";
import { FlawBatchScreen } from "@/screens/flawBatches/FlawBatchScreen";
import { FlawList } from "@/screens/flaws/FlawList";
import { FlawScreen } from "@/screens/flaws/FlawScreen";
import { PackageDialog } from "@/screens/packages/PackageDialog";
import { PresetsScreen } from "@/screens/presets/PresetsScreen";
import { DataFolder } from "@/screens/settings/DataFolder";
import { HistogramSources } from "@/screens/settings/HistogramSources";
import { Home } from "@/screens/home/Home";
import { ScanList } from "@/screens/ScanList";

// The grid screen brings AG Grid (most of the app's code): it loads in its own chunk, fetched once
// the shell is idle, so opening the first scan doesn't wait for it (~0.3 s on a cold start)
const loadScanScreen = () => import("@/screens/scan/ScanScreen");
const ScanScreen = lazy(() => loadScanScreen().then((m) => ({ default: m.ScanScreen })));
const BatchScreen = lazy(() => import("@/screens/batches/BatchScreen").then((m) => ({ default: m.BatchScreen })));
const AssessmentScreen = lazy(() =>
  import("@/screens/assessment/AssessmentScreen").then((m) => ({ default: m.AssessmentScreen })),
);
// The 3D view brings three.js: its own chunk, fetched only when the tab is opened
const Pipe3DScreen = lazy(() => import("@/screens/scan/Pipe3DScreen").then((m) => ({ default: m.Pipe3DScreen })));
import { useApi } from "@/lib/use-api";

export function App() {
  const [location] = useLocation();   // a crashed screen clears when you go elsewhere
  const health = useApi(() => data(api.GET("/api/health")));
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
        <Sidebar />
        <main className="min-w-0 flex-1 overflow-auto">
          <ErrorBoundary resetKey={location}>
            <Switch key={imported}>
              <Route path="/" component={Home} />
              <Route path="/scans" component={ScanList} />
              <Route path="/batches" component={BatchList} />
              <Route path="/settings" component={DataFolder} />
              <Route path="/settings/presets" component={PresetsScreen} />
              <Route path="/settings/fatigue-presets" component={FatiguePresetsScreen} />
              <Route path="/settings/sources" component={HistogramSources} />
              <Route path="/presets">
                <Redirect to={`/settings/presets${window.location.search}`} replace />
              </Route>
              <Route path="/fatigue-presets">
                <Redirect to={`/settings/fatigue-presets${window.location.search}`} replace />
              </Route>
              <Route path="/flaws" component={FlawList} />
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
              <Route path="/scans/:id/3d">
                {(params) => (
                  <Suspense fallback={<p className="p-6 text-muted-foreground">Opening…</p>}>
                    <Pipe3DScreen key={params.id} scanId={params.id} />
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
          </ErrorBoundary>
        </main>
      </div>
      <CommandPalette />
      <UpdateBanner />
      {opening && <PackageDialog what={opening} onClose={() => setOpening(null)} onImported={() => setImported((n) => n + 1)} />}
      <footer className="flex h-7 shrink-0 items-center gap-4 border-t bg-surface px-3 text-xs text-muted-foreground">
        {health.state === "ready" && (
          <>
            <span className="shrink-0 whitespace-nowrap" title="Tower 2's version, and the engine's own">
              Tower 2 {health.value.app_version} · engine {health.value.engine_version}
            </span>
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
