import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Proxies /api to Django so there are no CORS issues in development
export default defineConfig({
  plugins: [react()],
  server: { port: 3000, proxy: { "/api": "http://localhost:8000" } },
});
