/** The function Vercel runs: Node's request in, Node's answer out. */
import type { IncomingMessage, ServerResponse } from "node:http";
import { cron, serve } from "./env";

const LIMIT = 1_000_000;
export default async function entry(q: IncomingMessage, s: ServerResponse): Promise<void> {
  let r: Response;
  try {
    const parts: Buffer[] = []; let size = 0;
    if (q.method === "POST") for await (const p of q) { size += (p as Buffer).length; if (size > LIMIT) break; parts.push(p as Buffer); }
    const headers = new Headers(); for (const [k, v] of Object.entries(q.headers)) if (typeof v === "string") headers.set(k, v);
    const url = new URL(q.url ?? "/", "https://deadbell"), req = new Request(url, { method: q.method, headers, body: q.method === "POST" ? Buffer.concat(parts) : undefined });
    r = size > LIMIT ? new Response(JSON.stringify({ why: "Too large" }), { status: 413, headers: { "content-type": "application/json" } }) : url.pathname === "/api/cron/turn" ? await cron(req) : await serve(req);
  } catch (e) { console.error(e); r = new Response(JSON.stringify({ why: "Something went wrong" }), { status: 500, headers: { "content-type": "application/json" } }); }
  s.statusCode = r.status; r.headers.forEach((v, k) => s.setHeader(k, v)); s.end(r.status === 204 ? undefined : await r.text());
}
