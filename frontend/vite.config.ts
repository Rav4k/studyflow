import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig(({ mode }) => {
  const { API_TARGET, API_PREFIX } = loadEnv(mode, "..", "API_");
  return {
    envDir: "..",
    plugins: [react()],
    server: { proxy: { [API_PREFIX || "/api"]: API_TARGET || "http://127.0.0.1:8008" } },
  };
});
