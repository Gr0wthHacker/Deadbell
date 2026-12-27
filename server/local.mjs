/** Runs the built service on this computer with an in-memory store: node server/build.mjs && node server/local.mjs */
import http from "node:http";
process.env.DEADBELL_MEMORY ??= "1"; process.env.CRON_SECRET ??= "local"; process.env.ALLOWED_ORIGINS ??= "http://localhost:5173,http://localhost:4173";
const { default: entry } = await import("./.vercel/output/functions/api.func/index.mjs"), port = Number(process.env.PORT ?? 8787);
http.createServer((q, s) => void entry(q, s)).listen(port, "127.0.0.1", () => console.log(`http://localhost:${port}/api`));
