/** Plays many zones with human-like bots and prints how hard the game is. Takes about a minute.
 *  Usage: npx vite-node tools/balance.ts [zones per cell, default 18; use 80 for steady numbers, about 3 minutes] [only: zones|boss|jobs|line|equal|night|crowd|arms, joined with commas] [lines, default 1,6,14,26] */
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { cpus, tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { FLAT_STATS, type ZoneConfig } from "../src/core/contract";
import { BELL_IDS, GADGET_IDS, LEVEL_XP, RINGER_IDS, ROUTE_JOBS, WEAPON_IDS, type JobId } from "../src/core/data";
import { HumanBot, HUMANS, type HumanStyle } from "../src/core/bot";
import { FINDS } from "../src/core/finds";
import { Sim } from "../src/core/sim";
import { bellPool, foeDmg, foeHp, gadgetPool, newSave, powerOf, recommendedPower, weaponPool } from "../src/core/meta";
import { ridersAt } from "../src/core/ringers";
import { applyResult, emptyMemory, pickOffer, pickZone, startRun } from "../src/core/route";
import { Rng } from "../src/core/rng";
import { statsAt } from "./stats";

type Style = HumanStyle["name"];
interface Task { kind: "zones" | "boss" | "line" | "equal" | "week" | "night" | "arms"; style: Style; line: number; ratio: number; i: number }
interface Row extends Task { job: string; win: boolean; died: boolean; hp: number; s: number; kills: number; stops: number; lv: number; peal: number; score: number; mats: number[]; crowd: number[]; power: number; hits: number; stir: number; fight: number; arms: string[]; finds: string[]; by: Record<string, number> }
const BOSS = ["the Haulback", "the Choir", "the Lamplighter", "the Sexton"]; // same order as Sim
const STOP_K = [0.88, 0.96, 1.04, 1.1];

/** What someone on this line would plausibly carry. */
function kit(g: Rng, line: number) {
  const s = newSave(1, "b"); s.lineOpen = line; s.depot.workshop = Math.min(6, Math.floor(line * 0.8)); s.depot.foundry = Math.min(4, Math.floor(line * 0.5));
  const w = g.shuffle([...weaponPool(s)]), pool = weaponPool(s);
  return { ringer: g.pick(ridersAt(line)), weapons: [w[0], w[1]], bell: g.pick(bellPool(s)), gadget: g.pick(gadgetPool(s)), pool };
}
function findsFor(g: Rng, n: number, weapons: ZoneConfig["weapons"], bell: ZoneConfig["bell"], gadget: ZoneConfig["gadget"]) {
  const out: string[] = []; while (out.length < n) { const f = g.pick(FINDS); if (out.filter((q) => q === f.id).length < f.max && (!f.when || f.when({ weapons, bell, gadget }))) out.push(f.id); } return out;
}
export function zoneCfg(t: Task): ZoneConfig {
  const arms = t.kind === "arms"; if (arms) { const c = zoneCfg({ ...t, kind: "zones", i: Math.floor(t.i / WEAPON_IDS.length) }); c.weapons = [WEAPON_IDS[t.i % WEAPON_IDS.length], c.weapons[1] === WEAPON_IDS[t.i % WEAPON_IDS.length] ? c.weapons[0] : c.weapons[1]]; const h = new Rng(t.i, "arms"); c.bell = h.pick(BELL_IDS); c.gadget = h.pick(GADGET_IDS); c.ringer = h.pick(RINGER_IDS); c.pool = c.weapons; c.finds = findsFor(h, c.finds.length + 3, c.weapons, c.bell, c.gadget); return c; }
  const g = new Rng(t.i * 7919 + t.line * 101 + 5, "bal"), boss = t.kind === "boss", night = t.kind === "night", stop = boss ? 3 : night || t.kind === "equal" ? 0 : t.i % 3, n = [0, 4, 8, 12][stop], lv = [0, 3, 6, 9][stop], k = night || t.kind === "equal" ? 1 : STOP_K[stop];
  const job: JobId | undefined = boss ? "boss" : night ? "endless" : undefined, spec = pickZone(g, emptyMemory(), Math.max(t.line, boss ? 2 : 1), [], { job: job ?? jobFor(t) }); spec.line = t.line; if (night) spec.rules = spec.rules.filter((r) => r !== "lasttram");
  if (t.kind === "equal") { const w = g.shuffle([...WEAPON_IDS]); return { spec, ringer: g.pick(RINGER_IDS), weapons: [w[0], w[1]], bell: g.pick(["hand", "tin", "musicbox", "siren", "flare"] as const), gadget: g.pick(GADGET_IDS), finds: [], level: 0, xp: 0, rerolls: 1, hp: 1, stats: { ...FLAT_STATS }, foeHp: 1, foeDmg: 1, ranked: true, pool: WEAPON_IDS }; }
  const q = kit(g, t.line);
  return { spec, ...q, finds: findsFor(g, n, q.weapons, q.bell, q.gadget), level: lv, xp: lv ? LEVEL_XP[lv - 1] : 0, rerolls: 0, hp: stop ? 0.92 : 1, stats: statsAt(t.line, t.ratio), foeHp: foeHp(t.line) * k, foeDmg: foeDmg(t.line) * k, ranked: false };
}
const AT: Partial<Record<JobId, number>> = { escort: 2, nest: 2, vault: 3, still: 3, hunt: 4, hold: 2, lamps: 3, cart: 4, pit: 5, quiet: 6 };
function jobFor(t: Task): JobId { const js = ROUTE_JOBS.filter((j) => (AT[j] ?? 1) <= t.line); return js[Math.floor(t.i / 3 + (t.i % 3) * 3) % js.length]; }
function play(cfg: ZoneConfig, style: Style, seed: number, crowd: number[], by: Record<string, number>, cap: number) {
  const s = new Sim(cfg), b = new HumanBot(HUMANS[style], seed); let hits = 0, wake = 0, fight = 0;
  while (!s.over && s.t < cap) { s.step(b.input(s)); for (const e of s.ev) if (e.t === "boss") wake = s.t; else if (e.t === "bossdown") fight = s.t - wake; else if (e.t === "hurt") { hits++; by[e.k!] = (by[e.k!] ?? 0) + (e.n ?? 0) / s.maxHp; } if (s.tick % 30 === 0) { let c = 0; for (const f of s.foes) if ((f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 81) c++; crowd.push(c); } }
  return { r: s.result(), hits, fight, stir: s.stirMax, over: s.over };
}
export function runTask(t: Task): Row {
  const row: Row = { ...t, job: "", win: false, died: false, hp: 0, s: 0, kills: 0, stops: 0, lv: 0, peal: 0, score: 0, mats: [], crowd: [], power: 0, hits: 0, stir: 0, fight: 0, arms: [], finds: [], by: {} };
  if (t.kind === "line" || t.kind === "week") {
    const save = newSave(t.i * 13 + 7, "b"); save.lineOpen = t.line; save.depot.workshop = Math.min(6, Math.floor(t.line * 0.8)); save.depot.infirmary = Math.min(8, Math.floor(t.line * 0.4));
    const week = t.kind === "week", run = startRun(save, week ? { mode: "weekly", now: 1e12 + t.i * 7 * 864e5 } : { mode: "line", level: t.line, now: 1e12, seed: t.i * 7717 + 3 }); if (!week) { run.stats = statsAt(t.line, t.ratio); run.power = powerOf(run.stats); } if (t.line > 1 && !week) { const q = kit(new Rng(t.i, "k"), t.line); run.weapons = q.weapons; run.bell = q.bell; run.gadget = q.gadget; run.pool = q.pool; }
    while (!run.over) { const c = pickOffer(run, t.i % run.offers.length), p = play(c, t.style, t.i * 5 + run.stop, row.crowd, row.by, 900); row.s += p.r.seconds; row.kills += p.r.kills; row.lv = p.r.finds.length; row.hp = p.r.hp; row.job = c.spec.job; if (p.r.cleared) row.stops++; applyResult(run, p.r); }
    row.win = run.over === "cleared"; row.died = !row.win; return row;
  }
  const c = zoneCfg(t), p = play(c, t.style, t.i + 1, row.crowd, row.by, t.kind === "night" ? 1500 : 900);
  return { ...row, job: t.kind === "boss" ? BOSS[c.spec.seed % 4] : c.spec.job, win: p.r.cleared, died: p.r.died, hp: p.r.hp, s: p.r.seconds, kills: p.r.kills, hits: p.hits, stir: p.stir, fight: p.fight, arms: [c.weapons[0], c.bell, c.gadget ?? "", c.ringer, c.spec.mix + "", ...c.spec.rules], finds: c.finds, lv: p.r.level - c.level, peal: p.r.bestPeal, score: p.r.score, mats: [p.r.scrap, p.r.bronze, p.r.meds] };
}
const mean = (a: number[]) => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length), pct = (v: number) => `${Math.round(v * 100)}%`.padStart(4), q = (a: number[], p: number) => a[Math.floor(a.length * p)] ?? 0;
async function main() {
  const n = Number(process.argv[2] ?? 18), only = (process.argv[3] ?? "zones,jobs,line,equal,night,crowd").split(","), lines = (process.argv[4] ?? "1,6,14,26").split(",").map(Number), has = (k: string) => only.includes(k), T: Task[] = [], t0 = Date.now();
  const add = (kind: Task["kind"], style: Style, line: number, ratio: number, count: number) => { for (let i = 0; i < count; i++) T.push({ kind, style, line, ratio, i }); };
  if (has("zones")) for (const l of lines) { for (const r of [0.7, 1, 1.4]) add("zones", "average", l, r, n); add("zones", "novice", l, 1, n); add("zones", "good", l, 1, n); add("boss", "average", l, 1, n); }
  else if (has("boss")) for (const l of lines) add("boss", "average", l, 1, n);
  if (has("line")) for (const l of lines) add("line", "average", l, 1, Math.ceil(n * 0.7));
  if (has("equal")) { add("equal", "average", 6, 1, n); add("week", "average", 9, 1, Math.ceil(n / 2)); }
  if (has("night")) for (const l of [5, 19]) add("night", "average", l, 1, Math.ceil(n / 3));
  if (has("arms")) for (const l of lines) add("arms", "average", l, 1, n * WEAPON_IDS.length);
  const dir = mkdtempSync(join(tmpdir(), "bal-")), out = join(dir, "b.mjs"), W = Math.max(1, cpus().length);
  const { build } = await import("esbuild"); await build({ entryPoints: [resolve("tools/balance.ts")], bundle: true, platform: "node", format: "esm", outfile: out, external: ["esbuild"], logLevel: "error" });
  const rows = (await Promise.all(Array.from({ length: W }, (_, w) => new Promise<Row[]>((ok, no) => { const p = spawn(process.execPath, [out, "--worker"], { stdio: ["pipe", "pipe", "inherit"] }); let s = ""; p.stdout.on("data", (d) => (s += d)); p.on("close", (c) => (c ? no(new Error("worker failed")) : ok(JSON.parse(s)))); p.stdin.end(JSON.stringify(T.filter((_, i) => i % W === w))); })))).flat(); rmSync(dir, { recursive: true });
  const line = (name: string, a: Row[]) => { const w = a.filter((r) => r.win); console.log(name.padEnd(34), String(a.length).padStart(4), `clear ${pct(w.length / a.length)}  health left ${pct(mean(w.map((r) => r.hp)))}  deaths ${String(a.filter((r) => r.died).length).padStart(3)}  timed out ${a.filter((r) => !r.died && !r.win).length}  ${String(Math.round(mean(a.map((r) => r.s)))).padStart(4)}s  kills ${String(Math.round(mean(a.map((r) => r.kills)))).padStart(4)}  hits ${mean(a.map((r) => r.hits)).toFixed(0).padStart(3)}  stir ${mean(a.map((r) => r.stir)).toFixed(1)}  finds +${mean(a.map((r) => r.lv)).toFixed(1)}  peal ${mean(a.map((r) => r.peal)).toFixed(0)}  score ${mean(a.map((r) => r.score)).toFixed(0)}  scrap/bronze/meds ${[0, 1, 2].map((k) => mean(a.map((r) => r.mats[k])).toFixed(0)).join("/")}`); };
  const seen = new Set<string>(); for (const t of T) { const k = `${t.kind}|${t.style}|${t.line}|${t.ratio}`; if (seen.has(k) || t.kind === "night" || t.kind === "line" || t.kind === "week" || t.kind === "arms") continue; seen.add(k); line(`${t.kind.padEnd(6)} line ${String(t.line).padEnd(2)} ${t.style.padEnd(8)} ${t.kind === "equal" ? "equal kit" : `Power x${t.ratio}`}`, rows.filter((r) => `${r.kind}|${r.style}|${r.line}|${r.ratio}` === k)); }
  for (const l of [...lines, 0]) { const a = rows.filter((r) => (l ? r.kind === "line" && r.line === l : r.kind === "week")); if (a.length) console.log((l ? `whole line ${l}, average at x1:` : "Weekly Line, equal kit, average:").padEnd(34), String(a.length).padStart(4), `clear ${pct(mean(a.map((r) => +r.win)))}  mean stops cleared ${mean(a.map((r) => r.stops)).toFixed(1)}  reached stop 2/3/4: ${[1, 2, 3].map((k) => pct(mean(a.map((r) => +(r.stops >= k))))).join(" ")}  ${Math.round(mean(a.map((r) => r.s)) / 60)} min  finds at the end ${mean(a.filter((r) => r.stops > 3).map((r) => r.lv)).toFixed(0)}`); }
  for (const l of [5, 19]) { const a = rows.filter((r) => r.kind === "night" && r.line === l).map((r) => r.s / 60).sort((x, y) => x - y); if (a.length) console.log(`Long Night, line ${l}, average`.padEnd(34), String(a.length).padStart(4), `lasts ${mean(a).toFixed(1)} min, middle half ${q(a, 0.25).toFixed(1)} to ${q(a, 0.75).toFixed(1)}`); }
  if (has("boss") || (has("jobs") && has("zones"))) { const a = rows.filter((r) => r.kind === "zones" && r.style === "average" && r.ratio === 1 && r.line > 1); for (const j of new Set(a.map((r) => r.job))) line(`  ${j}, average, x1, lines over 1`, a.filter((r) => r.job === j)); const b = rows.filter((r) => r.kind === "boss"); for (const j of BOSS) line(`  ${j}, average, x1`, b.filter((r) => r.job === j)); }
  for (const [k, a] of [["zones", rows.filter((r) => r.kind === "zones" && r.style === "average" && r.ratio === 1)], ["the boss", rows.filter((r) => r.kind === "boss")]] as const) if (a.length) { const by: Record<string, number> = {}; for (const r of a) for (const h in r.by) by[h] = (by[h] ?? 0) + r.by[h] / a.length; console.log(`health lost per run in ${k}: ` + Object.entries(by).sort((x, y) => y[1] - x[1]).map(([h, v]) => `${h} ${pct(v).trim()}`).join(", ")); }
  { const b = rows.filter((r) => r.kind === "boss" && r.win); for (const j of BOSS) { const f = b.filter((r) => r.job === j).map((r) => r.fight).sort((x, y) => x - y); if (f.length) console.log(`  fight with ${j}: ${mean(f).toFixed(0)}s, middle half ${q(f, 0.25).toFixed(0)} to ${q(f, 0.75).toFixed(0)}`); } }
  if (has("arms")) { // each choice against the mean of the same zones
    const a = rows.filter((r) => r.kind === "arms"), m = mean(a.map((r) => +r.win)), ms = mean(a.map((r) => r.score)); console.log(`arms: ${a.length} zones, clear ${pct(m)}, score ${ms.toFixed(0)}`);
    const show = (keys: string[], has: (r: Row, k: string) => boolean) => keys.map((k) => { const y = a.filter((r) => has(r, k)), v = mean(y.map((r) => +r.win)) - m; return { v, s: `${k} ${v >= 0 ? "+" : ""}${(v * 100).toFixed(0)} (score ${((mean(y.map((r) => r.score)) / ms - 1) * 100).toFixed(0)}%, ${mean(y.map((r) => r.s)).toFixed(0)}s, n ${y.length})` }; }).sort((x, y) => y.v - x.v).map((x) => x.s).join("\n  ");
    for (const [i, keys] of [[0, WEAPON_IDS], [1, BELL_IDS], [2, GADGET_IDS], [3, RINGER_IDS]] as const) console.log("  " + show([...keys], (r, k) => r.arms[i] === k)); console.log("  " + show([...new Set(a.flatMap((r) => r.arms.slice(4)))], (r, k) => r.arms.slice(4).includes(k))); console.log("finds:\n  " + show(FINDS.map((f) => f.id), (r, k) => r.finds.includes(k)));
  }
  if (has("crowd")) { const c = rows.filter((r) => r.kind === "zones" && r.style === "average").flatMap((r) => r.crowd).sort((a, b) => a - b); if (c.length) console.log(`foes within 9 m: median ${q(c, 0.5)}, p75 ${q(c, 0.75)}, p90 ${q(c, 0.9)}, p95 ${q(c, 0.95)}`); }
  console.log(`${T.length} runs in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
if (process.argv.includes("--worker")) { let s = ""; process.stdin.on("data", (d) => (s += d)); process.stdin.on("end", () => process.stdout.write(JSON.stringify((JSON.parse(s) as Task[]).map(runTask)))); }
else if (!process.env.NO_MAIN) void main();
