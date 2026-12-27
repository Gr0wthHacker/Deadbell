import { ctx } from "../../env";
import { turn } from "../../service";
/** Runs daily at 00:02 UTC. Closes the week on Monday and pairs the Bell War on Thursday. */
export async function GET(r: Request): Promise<Response> {
  if (!process.env.CRON_SECRET || r.headers.get("authorization") !== `Bearer ${process.env.CRON_SECRET}`) return new Response("no", { status: 401 });
  const c = ctx(), done = await turn(c);
  await c.store.sweep(c.now());
  return new Response(JSON.stringify(done), { headers: { "content-type": "application/json" } });
}
