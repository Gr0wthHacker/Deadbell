/** Walks through a live service the way a phone does: npx vite-node server/check.ts https://<address>/api
 *  It makes one test player, rides today's Daily Bell with a bot, looks at the boards and guilds, then deletes the player and its score.
 *  The service checks that a ride took as long as it lasted, so this waits a minute or two in real time. */
import { BOTS, Bot } from "../src/core/bot";
import { GAME_VERSION, HttpProvider, type KV } from "../src/core/boards";
import { newSave } from "../src/core/meta";
import { NO_INPUT, Recorder } from "../src/core/replay";
import { applyResult, pickOffer, startRun } from "../src/core/route";
import { Sim } from "../src/core/sim";

const base = (process.argv[2] ?? "").replace(/\/+$/, ""), origin = process.argv[3]; // a second argument also checks that this address may call the service
if (!/^https?:\/\//.test(base)) { console.error("Usage: npx vite-node server/check.ts https://<address>/api [https://<address of the game>]"); process.exit(2); }
let bad = 0; const step = async (name: string, f: () => Promise<string>) => { const t = Date.now(); try { console.log(`ok    ${name}: ${await f()} (${Date.now() - t} ms)`); } catch (e) { bad++; console.log(`FAIL  ${name}: ${(e as Error).message}`); } };
const need = (ok: unknown, why: string) => { if (!ok) throw new Error(why); };
const mem = new Map<string, string>(), kv: KV = { get: (k) => mem.get(k) ?? null, set: (k, v) => void mem.set(k, v) }, save = newSave(1, "Check", Date.now());
let p: HttpProvider | null = null, token = ""; const on = () => { need(p, "no account"); return p!; }, now = () => Date.now();

await step("health", async () => { const r = await fetch(base + "/health"), j = (await r.json().catch(() => null)) as { ok?: boolean; version?: string } | null; need(r.status === 200 && j?.ok, `status ${r.status}`); need(j!.version === GAME_VERSION, `the service runs version ${j!.version}, this folder is ${GAME_VERSION}`); return `version ${j!.version}`; });
if (origin) await step("may be called from the game", async () => { const r = await fetch(base + "/run/start", { method: "OPTIONS", headers: { origin, "access-control-request-method": "POST" } }); need(r.headers.get("access-control-allow-origin") === origin, `add ${origin} to ALLOWED_ORIGINS`); return origin; });
await step("the daily job is locked", async () => { const r = await fetch(base + "/cron/turn"); need(r.status === 401, `status ${r.status}, wanted 401`); return "asks for its secret"; });
await step("account", async () => { const a = await HttpProvider.signUp(base, "Check"); token = a.token; p = new HttpProvider(base, () => token, { kv }); const why = await p.sync(save); need(!why, why); return save.id; });
await step("gear change", async () => { const why = await on().change(save, { dmg: 0, hp: 0 } as never, "levelItem", save.items[0].id, 1); need(!why, why); need(save.items[0].lv === 2, "the item did not change"); return "an item went to level 2"; });
await step("ranked ride", async () => {
  const run = startRun(save, { mode: "daily", now: now() }), why = await on().begin(run); need(!why, why); const from = now(); let s = 0;
  while (!run.over) { const c = pickOffer(run, 0), sim = new Sim(c), bot = new Bot(BOTS[0], 3), rec = new Recorder(); while (!sim.over) { const b = bot.input(sim), i = sim.t < 20 ? b : { ...NO_INPUT, pick: b.pick }; // then it stands still, so that the ride is short
      rec.add(i); sim.step(i); if (rec.ticks > 36000) throw new Error("the bot got stuck"); } const r = sim.result(); s += r.seconds; applyResult(run, r, rec.text()); }
  const wait = s * 1000 - (now() - from); console.log(`      the ride lasted ${Math.round(s)} s, waiting for the clock`); if (wait > 0) await new Promise((f) => setTimeout(f, wait));
  const r = await on().submit(run, save, now()); need(r.ok, r.why); need(save.stats.runs === 1, "the record has no ride in it"); return `number ${r.rank} today`;
});
await step("the try is used", async () => { const why = await on().begin(startRun(save, { mode: "daily", now: now() })); need(/used/.test(why), why || "a second ranked ride was allowed"); return why; });
await step("board", async () => { const v = await on().board("daily"); need(v.you, "the score is not on the board"); need(v.left === 0, "tries are not counted"); return `${v.total} scores, own score ${v.you!.show}`; });
await step("replay", async () => { const v = await on().board("daily"), r = await on().replay("daily", v.key, v.you!.id); need(r?.configs.length === 1, "no replay kept"); return "kept"; });
await step("guilds", async () => { const l = await on().guilds(), why = await on().act(save, { a: "create", name: "Check Guild" }); need(/line 3/.test(why), why || "a new player could start a guild"); need((await on().guild()) === null, "in a guild already"); for (const b of ["ladder", "raid", "season"] as const) await on().board(b); return `${l.length} open, and a new player can't start one yet`; });
if (p) await step("clean up", async () => { const why = await on().remove(); need(!why, why); need(await on().sync(save), "the player is still there"); return "the test player and its score are deleted"; });
console.log(bad ? `${bad} failed` : "All good"); process.exit(bad ? 1 : 0);
