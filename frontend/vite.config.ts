import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  // Relative base so assets and project.json resolve both locally and on
  // GitHub Pages (served from /exhume/).
  base: "./",
  plugins: [react()],
});
