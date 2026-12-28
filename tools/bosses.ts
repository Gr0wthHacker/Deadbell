/** How the ten bosses go, for an average player and for a skilled one with a strong weld: only the last stop, from the moment it wakes.
 *  Usage: npx vite-node tools/bosses.ts [fights, default 24] [bosses, default all] [players, default average,ace] [lines, default the first it is met on] [workers, default 3] */
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { HumanBot, HUMANS } from "../src/core/bot";
import { might } from "../src/core/compare";
import { BOSS_IDS, type FoeId } from "../src/core/data";
import { FINDS } from "../src/core/finds";
import { tierOfLine } from "../src/core/gear";
import { LINES } from "../src/core/lines";
import { bellPool, gadgetPool, newSave, powerOf, weaponPool } from "../src/core/meta";
import { gunOf, merge, newKit, partsAt, placesAt, plain, slotsOf, type Build } from "../src/core/parts";
import { ridersAt } from "../src/core/ringers";
import { Rng } from "../src/core/rng";
import { makeOffers, pickOffer, startRun } from "../src/core/route";
import { Sim } from "../src/core/sim";
import { statsAt } from "./stats";
const P = { average: { style: "average", ratio: 1, tries: 3, pair: 0.35, fill: 0.5 }, ace: { style: "ace", ratio: 1.2, tries: 30, pair: 0.85, fill: 1 }, novice: { style: "novice", ratio: 0.9, tries: 1, pair: 0.1, fill: 0.3 } } as const;
type Who = keyof typeof P; interface Task { k: FoeId; line: number; who: Who; i: number }
interface Row extends Task { won: boolean; s: number; hp: number; left: number; open: number; x: number; hits: Record<string, number>; ev: Record<string, number>; end: string; layout: string; big: number }
function weldOne(g: Rng, line: number, pool: ReturnType<typeof weaponPool>, p: (typeof P)[Who]): Build { const slots = placesAt(tierOfLine(line)), a = { ...plain(g.pick(pool)), slots }; let b: Build = a; if (line > 1 && g.f() < p.pair) b = merge(a, { ...plain(g.pick(pool)), slots }); const have = partsAt(line), n = line < 2 ? 0 : slotsOf(b); while (b.parts.length < n && g.f() < p.fill) b.parts.push(g.pick(have)); return b; }
const EV = ["parcelhit", "parcelkick", "horsedown", "bonk", "surface", "copy", "act", "ownlane", "trams", "seen", "quieted", "stagger", "phase", "openup", "dodge", "snag", "hush4", "pitfall", "bagged", "heard", "unheard"];
export function fight(t: Task): Row {
  const p = P[t.who], save = newSave(t.i * 31 + 5, "b"), g = new Rng(t.i * 7 + t.line, t.who); save.lineOpen = t.line; save.depot.workshop = Math.min(10, Math.floor(t.line * 0.8)); save.depot.foundry = Math.min(4, Math.floor(t.line * 0.5)); save.depot.infirmary = Math.min(8, Math.floor(t.line * 0.4));
  const run = startRun(save, { mode: "line", level: t.line, now: 1e12, seed: t.i * 7717 + 3 }), pool = weaponPool(save); run.stats = statsAt(t.line, p.ratio); run.power = powerOf(run.stats); run.pool = pool; run.ringer = g.pick(ridersAt(t.line)); run.bell = g.pick(bellPool(save)); run.gadget = g.pick(gadgetPool(save));
  const all = Array.from({ length: p.tries * 2 }, () => weldOne(g, t.line, pool, p)).sort((a, b) => might(gunOf(b)) - might(gunOf(a))), two = [all[0], all.find((b) => b.a !== all[0].a) ?? all[1]]; run.kit = { ...newKit([]), builds: two }; run.weapons = two.map((b) => b.a);
  const n = Math.min(9, 3 + Math.floor(t.line / 4)); while (run.finds.length < n) { const f = g.pick(FINDS); if (run.finds.filter((q) => q === f.id).length < f.max) run.finds.push(f.id); } run.lv = n; run.hp = t.who === "ace" ? 0.95 : 0.8; run.stop = run.stops - 1; run.offers = makeOffers(run); run.offers[0].spec.boss = t.k;
  const c = pickOffer(run, 0), s = new Sim(c), b = new HumanBot(HUMANS[p.style], t.i * 5 + 2), row: Row = { ...t, won: false, s: 0, hp: 0, left: 1, open: 0, x: Math.exp(might(gunOf(two[0])) - might(gunOf(plain("repeater")))), hits: {}, ev: {}, end: "", layout: c.spec.layout ?? "", big: 0 }; let at = -1, op = 0, n2 = 0;
  while (!s.over && s.t < 700) {
    s.step(b.input(s)); const f = s.foes.find((q) => q.d.boss); if (f) row.left = f.hp / f.max; if (f && at >= 0) { n2++; if (f.vuln > 0 || f.stun > 0) op++; }
    for (const e of s.ev) { if (e.t === "boss" && at < 0) at = s.t; if (e.t === "hurt" && ["slam", "tram", "haulback"].includes(e.k!)) row.big = Math.max(row.big, (e.n ?? 0) / s.maxHp); if (at >= 0 && e.t === "hurt") row.hits[e.k!] = (row.hits[e.k!] ?? 0) + (e.n ?? 0) / s.maxHp; if (e.t === "blow" || e.t === "blowhit") { const q = `${e.t === "blow" ? "new" : "hit"} ${e.k}`; row.ev[q] = (row.ev[q] ?? 0) + 1; } if (EV.includes(e.t)) row.ev[e.t] = (row.ev[e.t] ?? 0) + 1; if (e.t === "bossdown") { row.won = true; row.left = 0; } } if (row.won) break;
  }
  row.s = at < 0 ? 0 : s.t - at; row.hp = Math.max(0, s.hp / s.maxHp); row.open = op / Math.max(1, n2); row.end = row.won ? "won" : s.over || "time"; return row;
}
const mean = (a: number[]) => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length), med = (a: number[]) => [...a].sort((x, y) => x - y)[a.length >> 1] ?? 0, pct = (v: number) => `${Math.round(v * 100)}%`;
async function main() {
  const A = process.argv.slice(2), n = Number(A[0] ?? 24), ks = (!A[1] || A[1] === "all" ? BOSS_IDS : A[1].split(",")) as FoeId[], who = (A[2] ?? "average,ace").split(",") as Who[], T: Task[] = []; const lines = (k: FoeId) => (A[3] && A[3] !== "first" ? (A[3] === "all" ? LINES.filter((l) => l.boss === k).map((l) => l.n) : A[3].split(",").map(Number)) : [LINES.find((l) => l.boss === k)!.n]);
  for (const k of ks) for (const line of lines(k)) for (const w of who) for (let i = 0; i < n; i++) T.push({ k, line, who: w, i }); const dir = mkdtempSync(join(tmpdir(), "bosses-")), out = join(dir, "l.mjs"), W = Number(A[4] ?? 3), { build } = await import("esbuild"); await build({ entryPoints: [resolve("tools/bosses.ts")], bundle: true, platform: "node", format: "esm", outfile: out, external: ["esbuild"], logLevel: "error" });
  const R = (await Promise.all(Array.from({ length: W }, (_, w) => new Promise<Row[]>((ok, no) => { const p = spawn("nice", ["-n", "5", process.execPath, out, "--bosses-worker"], { stdio: ["pipe", "pipe", "inherit"] }); let s = ""; p.stdout.on("data", (d) => (s += d)); p.on("close", (c) => (c ? no(new Error("worker failed")) : ok(JSON.parse(s)))); p.stdin.end(JSON.stringify(T.filter((_, i) => i % W === w))); })))).flat(); rmSync(dir, { recursive: true, force: true });
  console.log("| boss | line | player | won | seconds (middle, 1 in 10) | health left | it had left | open | gun | worst hit | hurt by | tricks a fight |\n|---|---|---|---|---|---|---|---|---|---|---|---|");
  for (const k of ks) for (const l of lines(k)) for (const w of who) {
    const a = R.filter((r) => r.k === k && r.line === l && r.who === w), W_ = a.filter((r) => r.won), by: Record<string, number> = {}, ev: Record<string, number> = {}; for (const r of a) { for (const q in r.hits) by[q] = (by[q] ?? 0) + r.hits[q]; for (const q in r.ev) ev[q] = (ev[q] ?? 0) + r.ev[q]; } const sum = Object.values(by).reduce((x, y) => x + y, 0), ts = W_.map((r) => r.s).sort((x, y) => x - y);
    console.log(`| ${k} | ${l} | ${w} | ${pct(W_.length / a.length)} | ${med(ts).toFixed(0)}, ${(ts[Math.floor(ts.length / 10)] ?? 0).toFixed(0)} | ${pct(mean(W_.map((r) => r.hp)))} | ${pct(mean(a.filter((r) => !r.won).map((r) => r.left)))} | ${pct(mean(a.map((r) => r.open)))} | x${mean(a.map((r) => r.x)).toFixed(1)} | ${pct(Math.max(...a.map((r) => r.big)))} | ${Object.entries(by).sort((x, y) => y[1] - x[1]).slice(0, 5).map(([q, v]) => `${q} ${pct(v / sum)}`).join(", ")} | ${Object.entries(ev).map(([q, v]) => `${q} ${(v / a.length).toFixed(1)}`).join(", ")}${a.some((r) => r.end === "time") ? `, out of time ${a.filter((r) => r.end === "time").length}` : ""} |`);
  }
}
if (process.argv.includes("--bosses-worker")) { let s = ""; process.stdin.on("data", (d) => (s += d)); process.stdin.on("end", () => process.stdout.write(JSON.stringify((JSON.parse(s) as Task[]).map(fight)))); } else if (process.argv[1]?.includes("vite-node") || process.argv.some((a) => a.endsWith("bosses.ts"))) void main();
