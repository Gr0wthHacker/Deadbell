import { GAME_VERSION } from "../src/core/boards";
import { replayRun } from "../src/core/replay";
import { NeonStore } from "./neon";
import { handle, turn, type Ctx } from "./service";
import { MemoryStore, type Store } from "./store";

let store: Store | null = null;
export function ctx(): Ctx {
  if (!store) {
    const url = process.env.DATABASE_URL;
    if (url) store = new NeonStore(url);
    else if (process.env.DEADBELL_MEMORY === "1" && !process.env.VERCEL) store = new MemoryStore(); // server/local.ts: nothing is kept
    else throw new Error("DATABASE_URL is not set");
  }
  return { store, replay: replayRun, now: () => Date.now(), version: GAME_VERSION };
}
const origins = () => (process.env.ALLOWED_ORIGINS ?? "").split(",").map((s) => s.trim().replace(/\/+$/, "")).filter(Boolean);
export async function serve(r: Request): Promise<Response> {
  const from = r.headers.get("origin") ?? "", ok = origins().includes(from);
  const head: Record<string, string> = { "content-type": "application/json", "cache-control": "no-store", vary: "origin", ...(ok ? { "access-control-allow-origin": from, "access-control-allow-headers": "authorization, content-type", "access-control-allow-methods": "GET, POST", "access-control-max-age": "86400" } : {}) };
  if (r.method === "OPTIONS") return new Response(null, { status: 204, headers: head });
  const text = r.method === "POST" ? await r.text() : "";
  if (text.length > 2_200_000) return new Response(JSON.stringify({ why: "Too large" }), { status: 413, headers: head });
  let body: unknown = {};
  try { body = text ? JSON.parse(text) : {}; } catch { return new Response(JSON.stringify({ why: "Not readable" }), { status: 400, headers: head }); }
  let c: Ctx; try { c = ctx(); } catch (e) { console.error(e); return new Response(JSON.stringify({ why: "The server is not set up yet" }), { status: 503, headers: head }); } // with the headers, so the game can read it
  const u = new URL(r.url), res = await handle(c, { method: r.method, path: u.pathname.replace(/^\/api/, ""), token: (r.headers.get("authorization") ?? "").replace(/^Bearer /, ""), ip: r.headers.get("x-real-ip") ?? (r.headers.get("x-forwarded-for") ?? "").split(",")[0].trim(), body });
  return new Response(JSON.stringify(res.body), { status: res.status, headers: head });
}
/** Runs daily just after midnight UTC. Closes the week on Monday, pairs the Bell War on Thursday, and clears old rows. */
export async function cron(r: Request): Promise<Response> {
  if (!process.env.CRON_SECRET || r.headers.get("authorization") !== `Bearer ${process.env.CRON_SECRET}`) return new Response("no", { status: 401 });
  const c = ctx(), done = await turn(c);
  if (c.store instanceof NeonStore) await c.store.sweep(c.now());
  return new Response(JSON.stringify(done), { headers: { "content-type": "application/json" } });
}
