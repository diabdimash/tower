// "Import…" on the lists: a package from another machine, opened in the package dialog.
import { FolderOpen } from "lucide-react";
import { useRef } from "react";

import { Button } from "@/components/ui/button";
import { openPackage } from "@/lib/openPackage";

/** "Import…": a .flaw (or .corr) from another machine, in the package dialog. */
export function OpenPackage({ size }: { size?: "sm" }) {
  const picker = useRef<HTMLInputElement>(null);
  return (
    <>
      <Button variant="outline" size={size} title="Import a .flaw package exported on another machine" onClick={() => picker.current?.click()}>
        <FolderOpen />
        Import…
      </Button>
      <input
        ref={picker}
        type="file"
        accept=".flaw,.corr"
        hidden
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) openPackage({ file });
          e.target.value = "";
        }}
      />
    </>
  );
}
