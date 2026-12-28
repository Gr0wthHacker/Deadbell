/** What lands in the street, what is picked up, and how strong the best gun gets, stop by stop. About two minutes.
 *  Usage: npx vite-node tools/loot.ts [rides per line and player, default 24] [lines, default 1,2,3,5,8,12,20,30] [out.md] [src folder, to measure an older copy]
 *  A ride goes on after a fall, so the last stops are not only seen by the lucky ones. The clear share counts the stops themselves. */
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { cpus, tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { HumanBot, HUMANS, type HumanStyle } from "../src/core/bot";
import { might, rate } from "../src/core/compare";
import { bellPool, gadgetPool, newSave, powerOf, weaponPool } from "../src/core/meta";
import { ridersAt } from "../src/core/ringers";
import { RINGER_IDS } from "../src/core/data";
import { gunOf, newKit, plain, recipesIn, type Build } from "../src/core/parts";
import * as Core from "../src/core/parts";
import { applyResult, pickOffer, startRun } from "../src/core/route";
import { Rng } from "../src/core/rng";
import { tierOfLine } from "../src/core/gear";
import { Sim } from "../src/core/sim";
import { statsAt } from "./stats";

interface Task { line: number; style: HumanStyle["name"]; i: number }
export interface Stop { line: number; style: string; i: number; stop: number; ok: boolean; junk: number; guns: number; scrap: number; other: number; gotJunk: number; gotGuns: number; parts: number; recipes: number; pair: number; x: number; dmg: number; kills: number; s: number; worth: number }
/** missing in copies from before */ const slots = "placesAt" in Core ? (line: number) => (Core as unknown as { placesAt(t: number): number }).placesAt(tierOfLine(line)) : null;
const best = (bs: Build[]) => bs.reduce((a, b) => (might(gunOf(b)) > might(gunOf(a)) ? b : a));
export function ride(t: Task): Stop[] {
  const save = newSave(t.i * 13 + 7, "b"), g = new Rng(t.i, "k"), out: Stop[] = []; save.lineOpen = t.line; save.depot.workshop = Math.min(6, Math.floor(t.line * 0.8)); save.depot.foundry = Math.min(4, Math.floor(t.line * 0.5)); save.depot.infirmary = Math.min(8, Math.floor(t.line * 0.4));
  const run = startRun(save, { mode: "line", level: t.line, now: 1e12, seed: t.i * 7717 + 3 }); run.stats = statsAt(t.line, 1); run.power = powerOf(run.stats);
  if (t.line > 1) { const w = g.shuffle([...weaponPool(save)]); run.weapons = [w[0], w[1]]; run.ringer = g.pick(ridersAt(t.line)); run.bell = g.pick(bellPool(save)); run.gadget = g.pick(gadgetPool(save)); run.pool = weaponPool(save); }
  // guns from home have the places their metal gives them
  if (slots) run.kit = { ...newKit(run.weapons), builds: run.weapons.map((a) => ({ ...plain(a), slots: slots(t.line) })) };
  const first = best(run.weapons.map((a) => ({ a, b: null, parts: [] }))), m0 = might(gunOf(first)), d0 = rate(gunOf(first)).damage; let worth = 0;
  while (!run.over) {
    const c = pickOffer(run, t.i % run.offers.length), s = new Sim(c), b = new HumanBot(HUMANS[t.style], t.i * 5 + run.stop), seen = new Set<number>(), r: Stop = { ...t, stop: run.stop + 1, ok: false, junk: 0, guns: 0, scrap: 0, other: 0, gotJunk: 0, gotGuns: 0, parts: 0, recipes: 0, pair: 0, x: 1, dmg: 1, kills: 0, s: 0, worth: 0 };
    while (!s.over && s.t < 900) {
      s.step(b.input(s)); for (const q of s.picks) if (!seen.has(q.id)) { seen.add(q.id); if (q.left) continue; if (q.two) { if (seen.has(-q.two)) continue; seen.add(-q.two); if (q.k === "part" && s.picks.some((o) => o.two === q.two && o.k === "gun")) { r.guns++; continue; } } if (q.k === "part") r.junk++; else if (q.k === "gun") r.guns++; else if (q.k === "scrap") r.scrap += q.n; else r.other++; }
      for (const e of s.ev) if (e.t === "junk") r.gotJunk++; else if (e.t === "gotgun" || e.t === "took") r.gotGuns++;
    }
    const z = s.result(), top = best([...s.kit.builds, ...s.kit.guns]); r.ok = z.cleared; r.kills = z.kills; r.s = z.seconds; r.parts = top.parts.length; r.recipes = recipesIn(top.parts).length; r.pair = top.b ? 1 : 0; r.x = Math.exp(might(gunOf(top)) - m0); r.dmg = rate(gunOf(top)).damage / d0;
    // guns at the end that beat what the ride began with by a clear step: what would be worth keeping at home
    const keep = [...s.kit.builds, ...s.kit.guns].filter((q) => might(gunOf(q)) > m0 + 0.18).length; r.worth = Math.max(0, keep - worth); worth = Math.max(worth, keep);
    out.push(r); z.cleared = true; z.hp = Math.max(0.5, z.hp); applyResult(run, z);
  }
  return out;
}
const mean = (a: number[]) => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length), q = (a: number[], p: number) => [...a].sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * p))] ?? 0;
async function main() {
  const n = Number(process.argv[2] ?? 24), lines = (process.argv[3] ?? "1,2,3,5,8,12,20,30").split(",").map(Number), file = process.argv[4], src = process.argv[5], T: Task[] = [];
  for (const line of lines) for (const style of ["average", "novice"] as const) for (let i = 0; i < n; i++) T.push({ line, style, i });
  const dir = mkdtempSync(join(tmpdir(), "loot-")), out = join(dir, "l.mjs"), W = Math.max(1, cpus().length), { build } = await import("esbuild");
  await build({ entryPoints: [resolve("tools/loot.ts")], bundle: true, platform: "node", format: "esm", outfile: out, external: ["esbuild"], logLevel: "error", ...(src ? { plugins: [{ name: "old", setup(b) { b.onResolve({ filter: /^\.\.\/src\// }, (a) => ({ path: join(resolve(src), a.path.slice(7) + ".ts") })); } }] } : {}) });
  const R = (await Promise.all(Array.from({ length: W }, (_, w) => new Promise<Stop[]>((ok, no) => { const p = spawn(process.execPath, [out, "--loot-worker"], { stdio: ["pipe", "pipe", "inherit"] }); let s = ""; p.stdout.on("data", (d) => (s += d)); p.on("close", (c) => (c ? no(new Error("worker failed")) : ok(JSON.parse(s)))); p.stdin.end(JSON.stringify(T.filter((_, i) => i % W === w))); })))).flat(); rmSync(dir, { recursive: true });
  const L = [`${n} rides per line and player, matching Power`, "", "| line | stop | junk lands / got | guns lands / got | scrap | parts on best | recipes | two in one | strength ×: middle, top tenth | damage × | clear average | clear novice |", "|---|---|---|---|---|---|---|---|---|---|---|---|"], p = (v: number) => `${Math.round(v * 100)}%`, f = (v: number, k = 1) => v.toFixed(k);
  for (const l of lines) for (const st of [1, 2, 3, 4, 0]) { const a = R.filter((r) => r.line === l && (!st || r.stop === st) && r.style === "average"), b = R.filter((r) => r.line === l && (!st || r.stop === st) && r.style === "novice"), k = (g: (r: Stop) => number) => mean(a.map(g));
    if (st) L.push(`| ${l} | ${st} | ${f(k((r) => r.junk))} / ${f(k((r) => r.gotJunk))} | ${f(k((r) => r.guns))} / ${f(k((r) => r.gotGuns))} | ${f(k((r) => r.scrap), 0)} | ${f(k((r) => r.parts))} | ${f(k((r) => r.recipes))} | ${p(k((r) => r.pair))} | ${f(q(a.map((r) => r.x), 0.5), 2)}, ${f(q(a.map((r) => r.x), 0.9), 2)} | ${f(q(a.map((r) => r.dmg), 0.5), 2)} | ${p(k((r) => +r.ok))} | ${p(mean(b.map((r) => +r.ok)))} |`);
    else L.push(`| **${l}** | all | ${f(k((r) => r.junk))} / ${f(k((r) => r.gotJunk))} | ${f(k((r) => r.guns))} / ${f(k((r) => r.gotGuns))} | ${f(k((r) => r.scrap), 0)} | | | | worth keeping a ride ${f(k((r) => r.worth) * 4)} | | **${p(k((r) => +r.ok))}** | **${p(mean(b.map((r) => +r.ok)))}** |`); }
  console.log(L.join("\n")); if (file) writeFileSync(file, L.join("\n") + "\n");
}
if (process.argv.includes("--loot-worker")) { let s = ""; process.stdin.on("data", (d) => (s += d)); process.stdin.on("end", () => process.stdout.write(JSON.stringify((JSON.parse(s) as Task[]).flatMap(ride)))); }
else if (process.argv[1]?.includes("vite-node") || process.argv.some((a) => a.endsWith("loot.ts"))) void main();
