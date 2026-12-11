// Vite builds the frontend into dist/, which FastAPI serves (api/static.py).
// In development `npm run dev` serves it with hot reload and forwards /api to
// the backend started with `python -m api` (port 8081).
import { fileURLToPath } from "node:url";

import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
  server: {
    port: 5173,
    strictPort: true,
    // changeOrigin off: the API checks a request's Origin against its Host (api/guard.py), so the
    // Host must stay the page's own (localhost:5173)
    proxy: { "/api": { target: "http://127.0.0.1:8081", changeOrigin: false } },
  },
  build: { outDir: "dist", emptyOutDir: true, sourcemap: false },
});
