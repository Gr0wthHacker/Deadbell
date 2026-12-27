import { defineConfig } from "vite";
export default defineConfig({ base: "./", build: { modulePreload: { polyfill: false }, target: "es2022", assetsInlineLimit: 0, chunkSizeWarningLimit: 1500 }, test: { environment: "node", testTimeout: 60000 } } as any);
