/** Plays event days with human-like bots and writes the targets into src/core/par.ts. About three minutes.
 *  Usage: npx vite-node tools/par.ts [days, default 90] [write]. Without "write" it only prints. */
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { cpus, tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { BOTS, Bot, HumanBot, HUMANS } from "../src/core/bot";
import type { JobId } from "../src/core/data";
import { BRACKETS, BRACKET_IDS, type BracketId } from "../src/core/guild";
import { capStats, newSave } from "../src/core/meta";
import { eventZones, loudness, PAR, worth, type ParTable } from "../src/core/par";
import { applyResult, configFor, dayKey, pickOffer, runScore, startRun, weekKey } from "../src/core/route";
import { Sim } from "../src/core/sim";
import { statsAt } from "./stats";

const FROM = Date.UTC(2027, 0, 4), DAY = 864e5;
interface Task { b: "daily" | "weekly" | "night"; who: "average" | "good" | "careful"; i: number; bracket?: BracketId }
interface Out extends Task { key: string; value: number; noise: number; cleared: boolean; zones: { job: JobId; score: number; noise: number; k: number; cleared: boolean }[] }
function play(t: Task): Out {
  const save = newSave(1, "par"), now = FROM + t.i * DAY * (t.b === "daily" ? 1 : 7), run = startRun(save, { mode: t.b, now }), key = `${t.b}|${t.b === "daily" ? dayKey(now) : weekKey(now)}`;
  if (t.b === "night") { // the middle of the bracket
    const B = BRACKETS[t.bracket!], p = (Math.max(B.from, 1300) + B.top) / 2; run.level = B.level; run.seed += t.i; const w = [["nailer", "crossbow"], ["repeater", "scattergun"], ["arcrod", "burner"], ["sawcaster", "thumper"], ["whip", "harpoon"], ["tramdoor", "treadle"], ["icebox", "flock"], ["wiregun", "gramophone"], ["hose", "kegler"], ["tarpot", "spiker"]][t.i % 10] as typeof run.weapons; run.weapons = w; run.stats = capStats(statsAt(B.level, 2.5), p); run.power = p;
  }
  const zones: Out["zones"] = []; let noise = 0;
  while (!run.over) {
    const o = run.offers[0]; if (t.b === "night") { o.spec.line = run.level; o.spec.seed += t.i * 7; }
    const c = t.b === "night" ? configFor(run, o) : pickOffer(run, 0); if (t.b === "night") run.current = o;
    const s = new Sim(c), bot = t.who === "careful" ? new Bot(BOTS[0], t.i + 3) : new HumanBot(HUMANS[t.who], t.i * 5 + run.stop + 1); while (!s.over && s.t < 1500) s.step(bot.input(s));
    const r = s.result(); noise += r.noise; zones.push({ job: c.spec.job, score: r.score, noise: r.noise, k: worth([{ ...c.spec, job: "power" }]) / PAR.job.power!.score, cleared: r.cleared }); applyResult(run, r); if (t.b === "night") return { ...t, key, value: r.seconds, noise, cleared: true, zones };
  }
  return { ...t, key, value: runScore(run), noise, cleared: run.over === "cleared", zones };
}
const mean = (a: number[]) => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length), q = (a: number[], p: number) => [...a].sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * p))] ?? 0, r2 = (v: number) => Math.round(v * 100) / 100;
async function main() {
  const n = Number(process.argv[2] ?? 90), T: Task[] = [];
  for (let i = 0; i < n; i++) { for (const who of ["average", "good", "careful"] as const) T.push({ b: "daily", who, i }); if (i % 2 === 0) for (const who of ["average", "good"] as const) T.push({ b: "weekly", who, i }); }
  for (const bracket of BRACKET_IDS) for (let i = 0; i < n / 3; i++) for (const who of ["average", "good"] as const) T.push({ b: "night", who, i, bracket });
  const dir = mkdtempSync(join(tmpdir(), "par-")), out = join(dir, "p.mjs"), W = Math.max(1, cpus().length);
  const { build } = await import("esbuild"); await build({ entryPoints: [resolve("tools/par.ts")], bundle: true, platform: "node", format: "esm", outfile: out, external: ["esbuild"], logLevel: "error" });
  const R = (await Promise.all(Array.from({ length: W }, (_, w) => new Promise<Out[]>((ok, no) => { const p = spawn(process.execPath, [out, "--par-worker"], { stdio: ["pipe", "pipe", "inherit"] }); let s = ""; p.stdout.on("data", (d) => (s += d)); p.on("close", (c) => (c ? no(new Error("worker failed")) : ok(JSON.parse(s)))); p.stdin.end(JSON.stringify(T.filter((_, i) => i % W === w))); })))).flat(); rmSync(dir, { recursive: true });
  const of = (b: Task["b"], who: Task["who"], bracket?: BracketId) => R.filter((r) => r.b === b && r.who === who && r.bracket === bracket);
  const job: ParTable["job"] = {}, seen = R.filter((r) => r.b !== "night").flatMap((r) => r.zones.map((z) => ({ ...z, who: r.who })));
  for (const j of ["power", "cell", "gather", "escort", "nest", "vault", "still", "hunt", "boss", "hold", "lamps", "cart", "pit", "quiet"] as JobId[]) { const a = seen.filter((z) => z.job === j && z.cleared && z.who === "average"), c = seen.filter((z) => z.job === j && z.cleared && z.who === "careful"); job[j] = { score: Math.round(q(a.map((z) => z.score / z.k), 0.5) / 100) * 100, noise: Math.round((c.length > 3 ? q(c.map((z) => z.noise), 0.5) : q(a.map((z) => z.noise), 0.5)) / 10) * 10 }; }
  PAR.job = job;
  // low: 7 average tries in 10 reach it. middle: 4 in 10. top: 1 average try in 12, and 3 good ones in 10
  const tiers = (a: number[], g: number[]) => [Math.max(q(a, 0.92), q(g, 0.7)), q(a, 0.6), q(a, 0.3)], share = (b: "daily" | "weekly", who: Task["who"]) => of(b, who).map((r) => r.value / worth(eventZones(b, r.key)));
  const h = [...of("daily", "careful"), ...of("daily", "average")].filter((r) => r.cleared).map((r) => ({ who: r.who, v: r.noise / loudness(eventZones("daily", r.key)) })), hc = h.filter((x) => x.who === "careful").map((x) => x.v), ha = h.filter((x) => x.who === "average").map((x) => x.v);
  const table: ParTable = { job, daily: tiers(share("daily", "average"), share("daily", "good")).map(r2), weekly: tiers(share("weekly", "average"), share("weekly", "good")).map(r2), hush: [q(hc, 0.25), q(hc, 0.65), q(ha, 0.6)].map(r2),
    night: Object.fromEntries(BRACKET_IDS.map((b) => [b, tiers(of("night", "average", b).map((r) => r.value), of("night", "good", b).map((r) => r.value)).map((v) => Math.round(v / 10) * 10)])) as ParTable["night"], deep: PAR.deep };
  console.log(JSON.stringify(table, null, 1));
  for (const b of ["daily", "weekly"] as const) for (const who of ["average", "good"] as const) { const a = of(b, who), z = a.flatMap((r) => r.zones); console.log(`${b}, ${who}: whole run cleared ${(mean(a.map((r) => +r.cleared)) * 100).toFixed(0)}%, each zone ${(mean(z.map((x) => +x.cleared)) * 100).toFixed(0)}%, score ${mean(a.map((r) => r.value)).toFixed(0)}, reaches low/middle/top ${[2, 1, 0].map((i) => (mean(share(b, who).map((v) => +(v >= table[b][i]))) * 100).toFixed(0) + "%").join(" ")}`); }
  console.log(`daily, careful: cleared ${(mean(of("daily", "careful").map((r) => +r.cleared)) * 100).toFixed(0)}%, noise ${mean(of("daily", "careful").map((r) => r.noise)).toFixed(0)} against ${mean(of("daily", "average").map((r) => r.noise)).toFixed(0)}`);
  if (process.argv.includes("write")) { const f = resolve("src/core/par.ts"), s = readFileSync(f, "utf8"), body = Object.entries(table).map(([k, v]) => `  ${k}: ${JSON.stringify(v).replace(/"([a-z]+)":/g, "$1: ").replace(/,/g, ", ")},`).join("\n"); writeFileSync(f, s.replace(/\/\/ table: start[\s\S]*\/\/ table: end/, `// table: start\nexport const PAR: ParTable = {\n${body}\n};\n// table: end`)); console.log("written"); }
}
if (process.argv.includes("--par-worker")) { let s = ""; process.stdin.on("data", (d) => (s += d)); process.stdin.on("end", () => process.stdout.write(JSON.stringify((JSON.parse(s) as Task[]).map(play)))); }
else void main();
