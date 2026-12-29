/** How far down people get, and what a ride there pays. Whole rides, stop after stop, on one offer or the next, with the gear someone has who has just finished line 30, or better.
 *  Usage: npx vite-node tools/deep.ts [rides per depth and player, default 16] [depths, default 1,3,5,8,12,20, 0 is line 30] [players, default average,ace] [gear next to what line 30 asks for, default the player's own: 1 and 1.2]
 *  EACH=1 tries every condition alone, and none, on single stops of the first depth given, and says how many are finished and with how much health.
 *  ODDS=rise,ward rides with these conditions and no others. ROWS=file adds each ride to a file and the table counts all that is there. FROM=n starts at ride n. TRY='{"hp":1.1}' rides on other numbers than DEEP in deep.ts. W=workers */
import { spawn } from "node:child_process";
import { appendFileSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { HumanBot, HUMANS } from "../src/core/bot";
import { might } from "../src/core/compare";
import { DEEP, ODD_IDS, type OddId } from "../src/core/deep";
import { bellPool, gadgetPool, newSave, powerOf, weaponPool } from "../src/core/meta";
import { gunOf, merge, newKit, partsAt, plain, slotsOf, type Build } from "../src/core/parts";
import { ridersAt } from "../src/core/ringers";
import { Rng } from "../src/core/rng";
import { applyResult, bank, makeOffers, pickOffer, startRun } from "../src/core/route";
import { Sim } from "../src/core/sim";
import { statsAt } from "./stats";

export const PLAYERS = { average: { style: "average", ratio: 1, tries: 3, pair: 0.35, fill: 0.5 }, ace: { style: "ace", ratio: 1.2, tries: 30, pair: 0.85, fill: 1 } } as const;
export type Who = keyof typeof PLAYERS; export interface Task { depth: number; who: Who; i: number; gear?: number; odds?: OddId[] }
export interface Row extends Task { won: boolean; stops: number; at: string; s: number; pay: { scrap: number; bronze: number; cores: number; marks: number; xp: number }; street: number; stuck: string; hits: Record<string, number>; had: string[]; i: number }
export function ride(t: Task): Row {
  const p = PLAYERS[t.who], save = newSave(t.i * 31 + 5, "b"), g = new Rng(t.i * 7 + t.depth, t.who); save.lineOpen = 31; save.deepest = Math.max(0, t.depth - 1); for (const k of ["workshop", "foundry", "infirmary"] as const) save.depot[k] = { workshop: 10, foundry: 4, infirmary: 8 }[k];
  const run = startRun(save, t.depth ? { mode: "deep", level: 30 + t.depth, pact: t.i % 3, now: 1e12, seed: t.i * 7717 + 3 } : { mode: "line", level: 30, now: 1e12, seed: t.i * 7717 + 3 }), pool = weaponPool(save); if (t.odds && run.pact) { run.pact.odds = t.odds; if (t.odds.includes("hunter")) run.pact.hunter ??= "sexton"; else delete run.pact.hunter; run.offers = makeOffers(run); }
  run.stats = statsAt(30, t.gear ?? p.ratio); run.power = powerOf(run.stats); run.ringer = g.pick(ridersAt(30)); run.bell = g.pick(bellPool(save)); run.gadget = g.pick(gadgetPool(save));
  const have = partsAt(30), one = (): Build => { const a = { ...plain(g.pick(pool)), slots: 3 }; let b: Build = a; if (g.f() < p.pair) b = merge(a, { ...plain(g.pick(pool)), slots: 3 }); while (b.parts.length < slotsOf(b) && g.f() < p.fill) b.parts.push(g.pick(have)); return b; }, all = Array.from({ length: p.tries * 2 }, one).sort((a, b) => might(gunOf(b)) - might(gunOf(a))), two = [all[0], all.find((b) => b.a !== all[0].a) ?? all[1]];
  run.kit = { ...newKit([]), builds: two }; run.took = two.map((b) => ({ ...b })); run.weapons = two.map((b) => b.a);
  const row: Row = { ...t, won: false, stops: 0, at: "", s: 0, pay: { scrap: 0, bronze: 0, cores: 0, marks: 0, xp: 0 }, street: 0, stuck: "", hits: {}, had: run.pact?.odds ?? [] };
  while (!run.over) {
    const c = pickOffer(run, t.i % run.offers.length), s = new Sim(c), b = new HumanBot(HUMANS[p.style], t.i * 5 + run.stop); while (!s.over && s.t < 900) { s.step(b.input(s)); for (const e of s.ev) if (e.t === "hurt") row.hits[e.k!] = (row.hits[e.k!] ?? 0) + (e.n ?? 0) / s.maxHp; }
    const r = s.result(); row.s += r.seconds; row.street += r.scrap; if (!s.over) row.stuck = `${c.spec.job} on ${c.spec.layout} ${c.spec.odds?.join("+")}`; if (r.cleared) row.stops++; else row.at = c.spec.job; applyResult(run, r);
  }
  row.won = run.over === "cleared"; const h = bank(save, run); row.pay = { scrap: h.scrap, bronze: h.bronze, cores: h.cores, marks: h.marks, xp: h.xp }; return row;
}
if (process.env.TRY) Object.assign(DEEP, JSON.parse(process.env.TRY));
const mean = (a: number[]) => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length), pct = (v: number) => `${Math.round(v * 100)}%`;
async function main() {
  if (process.env.EACH) return each();
  const n = Number(process.argv[2] ?? 16), depths = (process.argv[3] ?? "1,3,5,8,12,20").split(",").map(Number), who = (process.argv[4] ?? "average,ace").split(",") as Who[], gear = process.argv[5] ? Number(process.argv[5]) : undefined, odds = process.env.ODDS?.split(",").filter((o): o is OddId => ODD_IDS.includes(o as OddId)), from = Number(process.env.FROM ?? 0), T: Task[] = [];
  for (let i = from; i < from + n; i++) for (const depth of depths) for (const w of who) T.push({ depth, who: w, i, ...(gear ? { gear } : {}), ...(odds ? { odds } : {}) });
  const dir = mkdtempSync(join(tmpdir(), "deep-")), out = join(dir, "d.mjs"), W = Number(process.env.W ?? 2), { build } = await import("esbuild"); await build({ entryPoints: [resolve("tools/deep.ts")], bundle: true, platform: "node", format: "esm", outfile: out, external: ["esbuild"], logLevel: "error" });
  let R = (await Promise.all(Array.from({ length: W }, (_, w) => new Promise<Row[]>((ok, no) => { const p = spawn(process.execPath, [out, "--deep-worker"], { stdio: ["pipe", "pipe", "inherit"] }); let s = ""; p.stdout.on("data", (d) => (s += d)); p.on("close", (c) => (c ? no(new Error("worker failed")) : ok(JSON.parse(s)))); p.stdin.end(JSON.stringify(T.filter((_, i) => i % W === w))); })))).flat(); rmSync(dir, { recursive: true, force: true }); if (process.env.ROWS) R = readFileSync(process.env.ROWS, "utf8").split("\n").filter(Boolean).map((q) => JSON.parse(q) as Row);
  console.log("| depth | player, gear | rides | whole ride | each stop | minutes | scrap a ride | scrap an hour | in the street, an hour | bronze | cores | marks | falls at |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|");
  for (const d of [...new Set(R.map((r) => r.depth))].sort((a, b) => a - b)) for (const w of [...new Set(R.filter((r) => r.depth === d).map((r) => `${r.who} ${r.gear ?? PLAYERS[r.who].ratio}`))]) { const a = R.filter((r) => r.depth === d && `${r.who} ${r.gear ?? PLAYERS[r.who].ratio}` === w), done = a.reduce((x, r) => x + r.stops, 0), tried = a.reduce((x, r) => x + r.stops + (r.won ? 0 : 1), 0), hours = a.reduce((x, r) => x + r.s + 60, 0) / 3600, sum = (f: (r: Row) => number) => a.reduce((x, r) => x + f(r), 0), jb: Record<string, number> = {}; for (const r of a) if (!r.won) jb[r.at] = (jb[r.at] ?? 0) + 1;
    console.log(`| ${d || "line 30"} | ${w} | ${a.length} | **${pct(mean(a.map((r) => +r.won)))}** | ${pct(done / tried)} | ${(sum((r) => r.s) / a.length / 60).toFixed(1)} | ${Math.round(sum((r) => r.pay.scrap) / a.length)} | ${Math.round(sum((r) => r.pay.scrap) / hours)} | ${Math.round(sum((r) => r.street) / hours)} | ${Math.round(sum((r) => r.pay.bronze) / a.length)} | ${(sum((r) => r.pay.cores) / a.length).toFixed(1)} | ${Math.round(sum((r) => r.pay.marks) / a.length)} | ${Object.entries(jb).sort((x, y) => y[1] - x[1]).slice(0, 4).map(([k, v]) => `${k} ${v}`).join(", ")} |`); }
  const by = new Map<string, number[]>(); for (const r of R) for (const o of r.had) by.set(o, [...(by.get(o) ?? []), r.stops / 4]); if (by.size) console.log(`\nshare of a ride done, by condition: ${[...by].sort((a, b) => mean(b[1]) - mean(a[1])).map(([k, v]) => `${k} ${pct(mean(v))} of ${v.length}`).join(", ")}`);
  const stuck = R.filter((r) => r.stuck); if (stuck.length) console.log(`Not done in 15 minutes: ${stuck.map((r) => `depth ${r.depth} ${r.who} ${r.i}: ${r.stuck}`).join("; ")}`); const all: Record<string, number> = {}; for (const r of R) for (const k in r.hits) all[k] = (all[k] ?? 0) + r.hits[k]; const sum = Object.values(all).reduce((x, y) => x + y, 0); console.log(`hurt by ${Object.entries(all).sort((x, y) => y[1] - x[1]).slice(0, 12).map(([k, v]) => `${k} ${pct(v / sum)}`).join(", ")}`);
}
/** what one condition does by itself */
export function stop(t: Task): { odd: string; won: boolean; hp: number; s: number; kills: number } {
  const p = PLAYERS[t.who], save = newSave(t.i * 31 + 5, "b"), g = new Rng(t.i * 7, t.who); save.lineOpen = 31; save.depot.workshop = 10; const r = startRun(save, { mode: "deep", level: 30 + t.depth, now: 1e12, seed: t.i * 7717 + 3 }), odds = t.odds!; r.pact!.odds = odds; if (odds.includes("hunter")) r.pact!.hunter = (["sexton", "haulback", "lamplighter", "understudy"] as const)[t.i % 4]; else delete r.pact!.hunter; r.stop = 1; r.offers = makeOffers(r);
  r.stats = statsAt(30, t.gear ?? p.ratio); const pool = weaponPool(save), have = partsAt(30), all = Array.from({ length: 12 }, (): Build => { const b = merge({ ...plain(g.pick(pool)), slots: 3 }, { ...plain(g.pick(pool)), slots: 3 }); while (b.parts.length < slotsOf(b)) b.parts.push(g.pick(have)); return b; }).sort((a, b) => might(gunOf(b)) - might(gunOf(a))); r.kit = { ...newKit([]), builds: all.slice(0, 2) }; r.weapons = r.kit.builds.map((b) => b.a);
  const s = new Sim(pickOffer(r, t.i % r.offers.length)), b = new HumanBot(HUMANS[p.style], t.i * 5); while (!s.over && s.t < 900) s.step(b.input(s)); return { odd: odds[0] ?? "none", won: s.over === "cleared", hp: s.hp / s.maxHp, s: s.t, kills: s.kills };
}
async function each() {
  const n = Number(process.argv[2] ?? 16), depth = Number((process.argv[3] ?? "3").split(",")[0]), who = ((process.argv[4] ?? "ace").split(",")[0]) as Who, only = process.env.ODDS?.split(",") as OddId[] | undefined, T: Task[] = []; for (let i = 0; i < n; i++) for (const o of only ?? ([null, ...ODD_IDS] as (OddId | null)[])) T.push({ depth, who, i, odds: o ? [o] : [] });
  const dir = mkdtempSync(join(tmpdir(), "deep-")), out = join(dir, "d.mjs"), W = Number(process.env.W ?? 2), { build } = await import("esbuild"); await build({ entryPoints: [resolve("tools/deep.ts")], bundle: true, platform: "node", format: "esm", outfile: out, external: ["esbuild"], logLevel: "error" });
  const R = (await Promise.all(Array.from({ length: W }, (_, w) => new Promise<ReturnType<typeof stop>[]>((ok, no) => { const p = spawn(process.execPath, [out, "--deep-each"], { stdio: ["pipe", "pipe", "inherit"] }); let s = ""; p.stdout.on("data", (d) => (s += d)); p.on("close", (c) => (c ? no(new Error("worker failed")) : ok(JSON.parse(s)))); p.stdin.end(JSON.stringify(T.filter((_, i) => i % W === w))); })))).flat(); rmSync(dir, { recursive: true, force: true });
  console.log("| condition alone | stops | finished | health left | minutes | put down |\n|---|---|---|---|---|---|"); for (const o of new Set(R.map((r) => r.odd))) { const a = R.filter((r) => r.odd === o); console.log(`| ${o} | ${a.length} | ${pct(mean(a.map((r) => +r.won)))} | ${pct(mean(a.filter((r) => r.won).map((r) => r.hp)))} | ${(mean(a.map((r) => r.s)) / 60).toFixed(1)} | ${Math.round(mean(a.map((r) => r.kills)))} |`); }
}
if (process.argv.includes("--deep-each")) { let s = ""; process.stdin.on("data", (d) => (s += d)); process.stdin.on("end", () => process.stdout.write(JSON.stringify((JSON.parse(s) as Task[]).map(stop)))); }
else if (process.argv.includes("--deep-worker")) { let s = ""; process.stdin.on("data", (d) => (s += d)); process.stdin.on("end", () => process.stdout.write(JSON.stringify((JSON.parse(s) as Task[]).map((t) => { const r = ride(t); if (process.env.ROWS) appendFileSync(process.env.ROWS, JSON.stringify(r) + "\n"); return r; })))); }
else if (process.argv[1]?.includes("vite-node") || process.argv.some((a) => a.endsWith("tools/deep.ts"))) void main();
