// Catches a screen that fails to render, or a lazy screen whose code fails to load, so the window
// shows what went wrong and a way out instead of going blank. Changing `resetKey` (the address)
// clears the error, so leaving the broken screen through the sidebar works.
import { TriangleAlert } from "lucide-react";
import { Component, type ErrorInfo, type ReactNode } from "react";

import { Button } from "@/components/ui/button";

type Props = { children: ReactNode; resetKey?: string; whole?: boolean };
type State = { error: Error | null; key?: string };

export class ErrorBoundary extends Component<Props, State> {
  state: State = { error: null, key: this.props.resetKey };

  static getDerivedStateFromError(error: unknown): Partial<State> {
    return { error: error instanceof Error ? error : new Error(String(error)) };
  }

  static getDerivedStateFromProps(props: Props, state: State): Partial<State> | null {
    return props.resetKey !== state.key ? { error: null, key: props.resetKey } : null;
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error(error, info.componentStack);
  }

  render() {
    const { error } = this.state;
    if (!error) return this.props.children;
    return <Failure error={error} whole={this.props.whole} />;
  }
}

/** A chunk that fails to load (the app was updated, or the server stopped) needs a reload, not a bug report. */
function isLoadFailure(error: Error): boolean {
  return /dynamically imported module|Importing a module script failed|Failed to fetch|ChunkLoadError/i.test(error.message);
}

function Failure({ error, whole }: { error: Error; whole?: boolean }) {
  const loading = isLoadFailure(error);
  const title = loading ? "Part of Tower didn't load" : whole ? "Tower hit a problem" : "This screen hit a problem";
  return (
    <div role="alert" className={whole ? "grid h-full place-items-center p-6" : "p-6"}>
      <div className="max-w-xl space-y-3">
        <h1 className="flex items-center gap-2 text-base font-semibold">
          <TriangleAlert className="size-5 text-destructive" />
          {title}
        </h1>
        <p className="text-sm text-muted-foreground">
          {loading
            ? "Reloading usually fixes this. Your saved work is not affected."
            : "Your saved work is not affected. Reload to try again, or go back to Home."}
        </p>
        <pre className="max-h-40 overflow-auto rounded border bg-muted/50 p-2 text-xs whitespace-pre-wrap">{error.message}</pre>
        <div className="flex gap-2">
          <Button onClick={() => window.location.reload()}>Reload</Button>
          {/* A full load, not the router: after a crash the app's own state may be what's broken */}
          <Button variant="outline" onClick={() => window.location.assign("/")}>
            Home
          </Button>
        </div>
      </div>
    </div>
  );
}
