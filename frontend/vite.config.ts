import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  // GitHub Pages serves the site from /exhume/.
  base: "/exhume/",
  plugins: [react()],
});
