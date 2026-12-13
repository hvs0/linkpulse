import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// During development, Vite forwards API and redirect paths to the FastAPI server on port 8000.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://localhost:8000",
      "/s": "http://localhost:8000",
    },
  },
});
