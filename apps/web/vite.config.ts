import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Workspace packages (@openfelt/ui, @openfelt/shared) are consumed as source via
// pnpm symlinks; exclude them from prebundling so Vite transpiles their TS/TSX.
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, host: true },
  resolve: { dedupe: ["react", "react-dom"] },
  optimizeDeps: { exclude: ["@openfelt/ui", "@openfelt/shared"] },
});
