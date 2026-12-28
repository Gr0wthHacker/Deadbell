/** How builds fare in a crowd that keeps coming: the same street, a stand-in who walks, dodges and runs dry like a person, foes at a steady rate, and no falling. What is lost a minute says how strong a build is, better than damage does.
 *  This is what WORTH and PAIRED in src/core/compare.ts and the numbers of the pairs are fitted to. A build is written gun, gun+gun or gun+gun:junk,junk.
 *  Usage: npx vite-node tools/builds.ts all|guns|gun+gun:junk,junk/gun/... [seeds, default 4] [line, default 15] [foes a second, default 1.3]   WORKERS=2 */
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { HumanBot, HUMANS } from "../src/core/bot";
import { might } from "../src/core/compare";
import { WEAPON_IDS, type FoeId } from "../src/core/data";
import { tierOfLine } from "../src/core/gear";
import { newSave } from "../src/core/meta";
import { gunOf, HYBRIDS, newKit, placesAt, plain, type Build } from "../src/core/parts";
import { Rng } from "../src/core/rng";
import { pickOffer, startRun } from "../src/core/route";
import { Sim, St } from "../src/core/sim";
import { statsAt } from "./stats";

interface Task { b: string; line: number; who: "average" | "ace"; i: number; flow: number } interface Row extends Task { lost: number; hits: number; kills: number; s: number; near: number }
export const read = (s: string): Build => { const [g, j] = s.split(":"), [a, b] = g.split("+"); return { a, b: b ?? null, parts: j ? j.split(",") : [] } as Build; };
const MIX: [FoeId, number][] = [["drifter", 10], ["skitter", 3], ["blister", 0.7], ["gob", 0.9], ["slab", 0.5], ["low", 0.6], ["listener", 0.6], ["mender", 0.3]], RATIO = { average: 1, ace: 1.2 };
export function pit(t: Task, secs = 60): Row {
  const save = newSave(t.i * 31 + 5, "b"); save.lineOpen = t.line; const run = startRun(save, { mode: "line", level: t.line, now: 1e12, seed: t.i * 7717 + 3 }), slots = placesAt(tierOfLine(t.line)), me = { ...read(t.b), slots }, two = { ...plain(me.a === "nailer" ? "repeater" : "nailer"), slots }; run.stats = statsAt(t.line, RATIO[t.who]); run.ringer = "mara";
  const c = pickOffer(run, 0); c.spec = { ...c.spec, job: "power", rules: [], stop: 2 }; delete c.spec.layout; c.kit = { ...newKit([]), builds: [me, two] }; c.weapons = [me.a, two.a]; c.gadget = null;
  const s = new Sim(c), q = s as any, bot = new HumanBot(HUMANS[t.who], t.i * 5 + 1), g = new Rng(t.i + 77, "pit"), at = s.zone.gathers[t.i % s.zone.gathers.length], out: Row = { ...t, lost: 0, hits: 0, kills: 0, s: 0, near: 0 }; q.foes = []; q.haz = []; q.events = []; s.x = s.px = at.x; s.y = s.py = at.y; let n = 0;
  while (s.t < secs && !s.over) {
    q.waveB = q.hordeB = q.toll = q.owed = 0; s.stir = Math.min(s.stir, 1); s.bellCharges = 0; s.picks.length = 0; let a = 0; for (const f of s.foes) if (!f.dead) { a++; if (f.st === St.sleep || f.st === St.idle || f.st === St.march) f.st = St.hunt; if ((f.x - s.x) ** 2 + (f.y - s.y) ** 2 > 260) f.dead = true; }
    if (g.f() < (t.flow / 30) * Math.min(1, 0.3 + s.t / 25) && a < 60) { const b = g.f() * 6.28, o = s.landing(s.x + Math.cos(b) * 9, s.y + Math.sin(b) * 9); if ((o.x - s.x) ** 2 + (o.y - s.y) ** 2 > 36) s.addFoe(g.weighted(MIX, (m) => m[1])[0], o.x, o.y, St.hunt); }
    s.step(bot.input(s)); s.draft = null; for (const e of s.ev) if (e.t === "hurt") { out.lost += (e.n ?? 0) / s.maxHp; out.hits++; } if (s.hp < s.maxHp * 0.95) s.hp = s.maxHp * 0.95; if (s.tick % 6 === 0) { n++; if (s.foes.some((f) => (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 6.3)) out.near++; }
  }
  out.s = s.t; out.kills = s.kills; out.near /= Math.max(1, n); return out;
}
const mean = (a: number[]) => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length);
async function main() {
  const what = process.argv[2] ?? "guns", seeds = Number(process.argv[3] ?? 4), line = Number(process.argv[4] ?? 15), flow = Number(process.argv[5] ?? 1.3), L = what === "guns" ? [...WEAPON_IDS] : what === "all" ? [...WEAPON_IDS, ...HYBRIDS.map((q) => `${q.body}+${q.with}`)] : what.split("/"), T: Task[] = []; for (let i = 0; i < seeds; i++) for (const who of ["average", "ace"] as const) for (const b of L) T.push({ b, line, who, i, flow: flow * (who === "ace" ? 1.15 : 1) });
  const dir = mkdtempSync(join(tmpdir(), "builds-")), out = join(dir, "b.mjs"), W = Number(process.env.WORKERS ?? 2), { build } = await import("esbuild"); await build({ entryPoints: [resolve("tools/builds.ts")], bundle: true, platform: "node", format: "esm", outfile: out, external: ["esbuild"], logLevel: "error" });
  const R = (await Promise.all(Array.from({ length: W }, (_, w) => new Promise<Row[]>((ok, no) => { const p = spawn(process.execPath, [out, "--builds-worker"], { stdio: ["pipe", "pipe", "inherit"] }); let s = ""; p.stdout.on("data", (d) => (s += d)); p.on("close", (c) => (c ? no(new Error("worker failed")) : ok(JSON.parse(s)))); p.stdin.end(JSON.stringify(T.filter((_, i) => i % W === w))); })))).flat(); rmSync(dir, { recursive: true, force: true });
  // each street is as hard for all: what counts is how a build does next to the others there. The root keeps one bad street from deciding it
  const v = (r: Row) => -Math.sqrt((r.lost / Math.max(1, r.s)) * 60), street = new Map<string, number[]>(); for (const r of R) { const k = r.i + r.who; street.set(k, [...(street.get(k) ?? []), v(r)]); } const all = mean([...street.values()].map(mean));
  const rows = L.map((b) => { const a = R.filter((r) => r.b === b); return { b, x: mean(a.map((r) => v(r) - mean(street.get(r.i + r.who)!))) + all, a }; }).sort((p, q) => q.x - p.x); console.log(`${seeds * 2} streets each on line ${line}. A step of 0.6 is worth about half again the damage`);
  for (const { b, x, a } of rows) { const g = gunOf(read(b)); console.log(`${g.name.padEnd(30)} ${b.padEnd(26)} ${x.toFixed(2)}  lost a minute ${((mean(a.map((r) => r.lost)) / mean(a.map((r) => r.s))) * 60).toFixed(2)}  put down ${((mean(a.map((r) => r.kills)) / mean(a.map((r) => r.s))) * 60).toFixed(0)}  close by ${Math.round(mean(a.map((r) => r.near)) * 100)}%  rated ${might(g).toFixed(2)}`); }
}
if (process.argv.includes("--builds-worker")) { let s = ""; process.stdin.on("data", (d) => (s += d)); process.stdin.on("end", () => process.stdout.write(JSON.stringify((JSON.parse(s) as Task[]).map((t) => pit(t))))); } else if (process.argv[1]?.includes("vite-node") || process.argv.some((a) => a.endsWith("builds.ts"))) void main();
