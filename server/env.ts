import { replayRun } from "../src/core/replay";
import { NeonStore } from "./neon";
import { handle, type Ctx } from "./service";

let store: NeonStore | null = null;
export function ctx(): Ctx & { store: NeonStore } {
  const url = process.env.DATABASE_URL;
  if (!url) throw new Error("DATABASE_URL is not set");
  store ??= new NeonStore(url);
  return { store, replay: replayRun, now: () => Date.now(), version: process.env.GAME_VERSION ?? "1" };
}
const origins = () => (process.env.ALLOWED_ORIGINS ?? "").split(",").map((s) => s.trim()).filter(Boolean);
export async function serve(r: Request): Promise<Response> {
  const from = r.headers.get("origin") ?? "", ok = origins().includes(from);
  const head: Record<string, string> = { "content-type": "application/json", "cache-control": "no-store", vary: "origin", ...(ok ? { "access-control-allow-origin": from, "access-control-allow-headers": "authorization, content-type", "access-control-allow-methods": "GET, POST", "access-control-max-age": "86400" } : {}) };
  if (r.method === "OPTIONS") return new Response(null, { status: 204, headers: head });
  const text = r.method === "POST" ? await r.text() : "";
  if (text.length > 900_000) return new Response(JSON.stringify({ why: "Too large" }), { status: 413, headers: head });
  let body: unknown = {};
  try { body = text ? JSON.parse(text) : {}; } catch { return new Response(JSON.stringify({ why: "Not readable" }), { status: 400, headers: head }); }
  const u = new URL(r.url), res = await handle(ctx(), { method: r.method, path: u.pathname.replace(/^\/api/, ""), token: (r.headers.get("authorization") ?? "").replace(/^Bearer /, ""), ip: (r.headers.get("x-forwarded-for") ?? "").split(",")[0].trim(), body });
  return new Response(JSON.stringify(res.body), { status: res.status, headers: head });
}
