/** How hard each line is, for an average player and for a skilled one who keeps their best guns, welds and Power. Whole rides, stop after stop, as a player would.
 *  Usage: npx vite-node tools/lines.ts [rides per line and player, default 24] [lines, default all 30, or 9-13] [players, default average,ace] [out.md]
 *  ROWS=file adds each ride to a file as it ends and the table counts all that is there (0 rides: only the table), so a long table can be made in parts. FROM=n starts at ride n. TRY='{"pts":[[1,{...}],...],"wall":{"8":{...}}}' rides on other numbers than climb.ts. W=workers */
import { spawn } from "node:child_process";
import { appendFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { cpus, tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { HumanBot, HUMANS } from "../src/core/bot";
import { might } from "../src/core/compare";
import { tierOfLine } from "../src/core/gear";
import { bellPool, gadgetPool, newSave, powerOf, weaponPool } from "../src/core/meta";
import { gunOf, hybridOf, merge, newKit, partsAt, placesAt, plain, slotsOf, type Build } from "../src/core/parts";
import { ridersAt } from "../src/core/ringers";
import { Rng } from "../src/core/rng";
import { applyResult, pickOffer, startRun } from "../src/core/route";
import { Sim } from "../src/core/sim";
import { PTS, WALL } from "../src/core/climb";
import { lineOf } from "../src/core/lines";
import { St } from "../src/core/sim";
import { statsAt } from "./stats";

/** ratio: Power next to what the line asks for. tries: guns looked through for the two in hand, so how good a welder they are. pair: chance a gun is two in one */
export const PLAYERS = { average: { style: "average", ratio: 1.0, tries: 3, pair: 0.35, fill: 0.5 }, ace: { style: "ace", ratio: 1.2, tries: 30, pair: 0.85, fill: 1 } } as const;
type Who = keyof typeof PLAYERS; interface Task { line: number; who: Who; i: number }
interface Row { line: number; who: Who; i: number; won: boolean; stops: number; at: string; layout: string; s: number; hp: number[]; x: number; ringer: string; guns: string[]; /** put down, seconds with nobody after them, the longest stop, and of those cut off by the clock */ kills: number; calm: number; bold: number; long: number; stuck: string; hits: Record<string, number> }
/** a gun someone could have made by this line */
function weldOne(g: Rng, line: number, pool: ReturnType<typeof weaponPool>, p: (typeof PLAYERS)[Who]): Build {
  const slots = placesAt(tierOfLine(line)), a = { ...plain(g.pick(pool)), slots }; let b: Build = a; if (line > 1 && g.f() < p.pair) b = merge(a, { ...plain(g.pick(pool)), slots });
  const have = partsAt(line), n = line < 2 ? 0 : slotsOf(b); while (b.parts.length < n && g.f() < p.fill) b.parts.push(g.pick(have)); return b;
}
export function ride(t: Task): Row {
  const p = PLAYERS[t.who], save = newSave(t.i * 31 + 5, "b"), g = new Rng(t.i * 7 + t.line, t.who); save.lineOpen = t.line; save.depot.workshop = Math.min(10, Math.floor(t.line * 0.8)); save.depot.foundry = Math.min(4, Math.floor(t.line * 0.5)); save.depot.infirmary = Math.min(8, Math.floor(t.line * 0.4));
  const run = startRun(save, { mode: "line", level: t.line, now: 1e12, seed: t.i * 7717 + 3 }), pool = weaponPool(save); run.stats = statsAt(t.line, p.ratio); run.power = powerOf(run.stats); run.pool = pool; run.ringer = g.pick(ridersAt(t.line)); run.bell = g.pick(bellPool(save)); run.gadget = g.pick(gadgetPool(save));
  const all = Array.from({ length: p.tries * 2 }, () => weldOne(g, t.line, pool, p)).sort((a, b) => might(gunOf(b)) - might(gunOf(a))), two = [all[0], all.find((b) => b.a !== all[0].a) ?? all[1]]; run.kit = { ...newKit([]), builds: two }; run.weapons = two.map((b) => b.a);
  const row: Row = { ...t, won: false, stops: 0, at: "", layout: "", s: 0, hp: [], x: Math.exp(might(gunOf(two[0])) - might(gunOf(plain("repeater")))), ringer: run.ringer, guns: two.map((b) => hybridOf(b)?.name ?? gunOf(plain(b.a)).name), kills: 0, calm: 0, bold: 0, long: 0, stuck: "", hits: {} };
  while (!run.over) {
    const c = pickOffer(run, t.i % run.offers.length), s = new Sim(c), b = new HumanBot(HUMANS[p.style], t.i * 5 + run.stop); while (!s.over && s.t < 900) { s.step(b.input(s)); if (s.tick % 30 === 0) row.bold += s.late.bold; if (s.tick % 15 === 0 && !s.foes.some((f) => (f.st === St.hunt || f.st === St.wind) && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 170)) row.calm += 0.5; for (const e of s.ev) if (e.t === "hurt") row.hits[e.k!] = (row.hits[e.k!] ?? 0) + (e.n ?? 0) / s.maxHp; }
    const r = s.result(); row.s += r.seconds; row.kills += r.kills; row.long = Math.max(row.long, s.t); if (!s.over) row.stuck = `${c.spec.job} on ${c.spec.layout}`; row.hp.push(r.cleared ? r.hp : 0); if (r.cleared) row.stops++; else { row.at = c.spec.job; row.layout = c.spec.layout ?? ""; } applyResult(run, r);
  }
  row.won = run.over === "cleared"; return row;
}
if (process.env.TRY) { const t = JSON.parse(process.env.TRY); if (t.pts) PTS.splice(0, 99, ...t.pts); if (t.wall) Object.assign(WALL, t.wall); }
const mean = (a: number[]) => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length), pct = (v: number) => `${Math.round(v * 100)}%`;
async function main() {
  const n = Number(process.argv[2] ?? 24), lines = process.argv[3] && process.argv[3] !== "all" ? process.argv[3].split(",").flatMap((q) => { const [a, b = a] = q.split("-").map(Number); return Array.from({ length: b - a + 1 }, (_, i) => a + i); }) : Array.from({ length: 30 }, (_, i) => i + 1), who = (process.argv[4] ?? "average,ace").split(",") as Who[], T: Task[] = []; const from = Number(process.env.FROM ?? 0); for (let i = from; i < from + n; i++) for (const line of lines) for (const w of who) T.push({ line, who: w, i });
  const dir = mkdtempSync(join(tmpdir(), "lines-")), out = join(dir, "l.mjs"), W = Number(process.env.W ?? Math.max(1, cpus().length)), { build } = await import("esbuild"); await build({ entryPoints: [resolve("tools/lines.ts")], bundle: true, platform: "node", format: "esm", outfile: out, external: ["esbuild"], logLevel: "error" });
  const R = (await Promise.all(Array.from({ length: W }, (_, w) => new Promise<Row[]>((ok, no) => { const p = spawn(process.execPath, [out, "--lines-worker"], { stdio: ["pipe", "pipe", "inherit"] }); let s = ""; p.stdout.on("data", (d) => (s += d)); p.on("close", (c) => (c ? no(new Error("worker failed")) : ok(JSON.parse(s)))); p.stdin.end(JSON.stringify(T.filter((_, i) => i % W === w))); })))).flat(); rmSync(dir, { recursive: true, force: true }); if (process.env.ROWS) { const f = process.env.ROWS; R.length = 0; for (const q of readFileSync(f, "utf8").split("\n")) if (q) { const r = JSON.parse(q) as Row; if (lines.includes(r.line)) R.push(r); } }
  const L = [`${n} rides per line and player`, "", `| line | ${who.map((w) => `${w}: whole line, each stop, health left, minutes, longest stop, kills a minute, calm, gun`).join(" | ")} |`, `|---|${who.map(() => "---|").join("")}`];
  const cell = (a: Row[]) => { const tried = a.reduce((x, r) => x + r.stops + (r.won ? 0 : 1), 0), done = a.reduce((x, r) => x + r.stops, 0); return `**${pct(mean(a.map((r) => +r.won)))}**, ${pct(done / tried)}, ${pct(mean(a.flatMap((r) => r.hp.filter((h) => h > 0))))}, ${(a.reduce((x, r) => x + r.s, 0) / tried / 60).toFixed(1)}, ${(Math.max(0, ...a.map((r) => r.long)) / 60).toFixed(1)}, ${Math.round((a.reduce((x, r) => x + r.kills, 0) / a.reduce((x, r) => x + r.s, 0)) * 60)}, ${pct(a.reduce((x, r) => x + r.calm, 0) / a.reduce((x, r) => x + r.s, 0))}, ×${mean(a.map((r) => r.x)).toFixed(1)}`; };
  for (const l of lines) L.push(`| ${l} ${lineOf(l).name} | ${who.map((w) => cell(R.filter((r) => r.line === l && r.who === w))).join(" | ")} |`); L.push(`| all | ${who.map((w) => cell(R.filter((r) => r.who === w))).join(" | ")} |`, "");
  const stuck = R.filter((r) => r.stuck); if (stuck.length) L.push(`Not done in 15 minutes: ${stuck.map((r) => `line ${r.line} ${r.who} ${r.i}: ${r.stuck}`).join("; ")}`); for (const w of who) { const a = R.filter((r) => r.who === w), by: Record<string, number> = {}, jb: Record<string, number> = {}; for (const r of a) { for (const k in r.hits) by[k] = (by[k] ?? 0) + r.hits[k]; if (!r.won) jb[r.at] = (jb[r.at] ?? 0) + 1; } const top = (o: Record<string, number>, u = (v: number) => v.toFixed(0)) => Object.entries(o).sort((x, y) => y[1] - x[1]).slice(0, 9).map(([k, v]) => `${k} ${u(v)}`).join(", "); const sum = Object.values(by).reduce((x, y) => x + y, 0); L.push(`${w}: winning loudly ${mean(a.map((r) => r.bold / r.s)).toFixed(2)}, hurt by ${top(by, (v) => pct(v / sum))}. Falls at ${top(jb)}`);
    const guns = new Map<string, number[]>(); for (const r of a) for (const q of r.guns.slice(0, 1)) guns.set(q, [...(guns.get(q) ?? []), +r.won]); L.push(`  Ringers: ${[...new Set(a.map((r) => r.ringer))].map((q) => { const v = a.filter((r) => r.ringer === q); return `${q} ${pct(mean(v.map((r) => +r.won)))} of ${v.length}`; }).join(", ")}\n  first gun: ${[...guns].filter(([, v]) => v.length >= 5).sort((x, y) => mean(y[1]) - mean(x[1])).slice(0, 8).map(([k, v]) => `${k} ${pct(mean(v))} of ${v.length}`).join(", ")}`); }
  console.log(L.join("\n")); if (process.argv[5]) writeFileSync(process.argv[5], L.join("\n") + "\n");
}
if (process.argv.includes("--lines-worker")) { let s = ""; process.stdin.on("data", (d) => (s += d)); process.stdin.on("end", () => process.stdout.write(JSON.stringify((JSON.parse(s) as Task[]).map((t) => { const r = ride(t); if (process.env.ROWS) appendFileSync(process.env.ROWS, JSON.stringify(r) + "\n"); return r; })))); }
else if (process.argv[1]?.includes("vite-node") || process.argv.some((a) => a.endsWith("lines.ts"))) void main();
