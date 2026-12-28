/** Plays real stops with each base gun alone in hand: the same streets, the same stand-in player, no guns or junk to find. Prints how often it clears, how fast it kills and how hard it is pressed.
 *  Usage: npx vite-node tools/guns.ts [streets a gun, default 60] [gun,gun or all] [average|good] [by line] */
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { HumanBot, HUMANS } from "../src/core/bot";
import { rate, might } from "../src/core/compare";
import { FLAT_STATS } from "../src/core/contract";
import { ROUTE_JOBS, WEAPON_IDS, WEAPONS, type JobId, type WeaponId } from "../src/core/data";
import { gunOf, plain } from "../src/core/parts";
import { Rng } from "../src/core/rng";
import { emptyMemory, pickZone } from "../src/core/route";
import { Sim, St } from "../src/core/sim";
interface T { w: WeaponId; i: number; who: "average" | "good" }
interface R extends T { win: boolean; hp: number; lost: number; kills: number; s: number; near: number; line: number; boss: boolean; took: number }
const LINES = [2, 5, 8, 12, 17, 23, 28], JOBS_: JobId[] = [...ROUTE_JOBS.filter((j) => j !== "quiet"), "boss"];
function play(t: T): R {
  const line = LINES[t.i % LINES.length], g = new Rng(t.i * 7919 + 11, "guns"), job = JOBS_[t.i % JOBS_.length], spec = pickZone(g, emptyMemory(), line, [], { job }); spec.line = line;
  const s = new Sim({ spec, ringer: "mara", weapons: [t.w], bell: "hand", gadget: "caltrops", finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: { ...FLAT_STATS }, foeHp: 0.95 + 0.25 * (t.i % 3), foeDmg: 1.05, ranked: true, pool: [] }), b = new HumanBot(HUMANS[t.who], t.i * 5 + 1); let near = 0, n = 0, lost = 0;
  while (!s.over && s.t < 600) { for (let i = s.picks.length - 1; i >= 0; i--) if (s.picks[i].k === "gun" || s.picks[i].k === "part") s.picks.splice(i, 1); s.step(b.input(s)); for (const e of s.ev) if (e.t === "hurt") lost += (e.n ?? 0) / s.maxHp; if (s.tick % 6 === 0) { n++; if (s.foes.some((f) => (f.st === St.hunt || f.st === St.wind) && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 6.3)) near++; } }
  const r = s.result(); return { ...t, win: r.cleared, hp: r.hp, lost, kills: r.kills, s: s.t, near: near / Math.max(1, n), line, boss: job === "boss", took: s.takedowns };
}
const mean = (a: number[]) => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length);
async function main() {
  const n = Number(process.argv[2] ?? 60), ids = !process.argv[3] || process.argv[3] === "all" ? WEAPON_IDS : (process.argv[3].split(",") as WeaponId[]), who = (process.argv[4] ?? "average") as T["who"], tasks: T[] = []; for (const w of ids) for (let i = 0; i < n; i++) tasks.push({ w, i, who });
  const dir = mkdtempSync(join(tmpdir(), "guns-")), out = join(dir, "g.mjs"), W = Number(process.env.WORKERS ?? 2); const { build } = await import("esbuild"); await build({ entryPoints: [resolve("tools/guns.ts")], bundle: true, platform: "node", format: "esm", outfile: out, external: ["esbuild"], logLevel: "error" });
  const rows = (await Promise.all(Array.from({ length: W }, (_, k) => new Promise<R[]>((ok, no) => { const p = spawn(process.execPath, [out, "--worker"], { stdio: ["pipe", "pipe", "inherit"] }); let s = ""; p.stdout.on("data", (d) => (s += d)); p.on("close", (c) => (c ? no(new Error("worker failed")) : ok(JSON.parse(s)))); p.stdin.end(JSON.stringify(tasks.filter((_, i) => i % W === k))); })))).flat(); rmSync(dir, { recursive: true });
  const old = rows.filter((r) => WEAPON_IDS.indexOf(r.w) < 8), M = (a: R[], f: (r: R) => number) => mean(a.map(f)), show = (name: string, a: R[]) => console.log(name.padEnd(12), `clear ${(M(a, (r) => +r.win) * 100).toFixed(0).padStart(3)}%  kills/min ${((M(a, (r) => r.kills) / M(a, (r) => r.s)) * 60).toFixed(1).padStart(5)}  lost ${M(a, (r) => r.lost).toFixed(2)}  lost/min ${((M(a, (r) => r.lost) / M(a, (r) => r.s)) * 60).toFixed(3)}  pressed ${(M(a, (r) => r.near) * 100).toFixed(0).padStart(2)}%  ${M(a, (r) => r.s).toFixed(0)}s  early ${(M(a.filter((r) => r.line < 10), (r) => +r.win) * 100).toFixed(0)}%  late ${(M(a.filter((r) => r.line > 10), (r) => +r.win) * 100).toFixed(0)}%  boss ${(M(a.filter((r) => r.boss), (r) => +r.win) * 100).toFixed(0)}%`);
  if (old.length) show("the first 8", old); const nw = rows.filter((r) => WEAPON_IDS.indexOf(r.w) >= 8); if (nw.length) show("the later 12", nw); for (const w of ids) { show(w, rows.filter((r) => r.w === w)); }
  console.log("rated: " + ids.map((w) => { const r = rate(gunOf(plain(w))); return `${w} ${r.damage.toFixed(0)}/${r.crowd.toFixed(0)}/${might(gunOf(plain(w))).toFixed(2)}`; }).join("  ")); void WEAPONS;
}
if (process.argv.includes("--worker")) { let s = ""; process.stdin.on("data", (d) => (s += d)); process.stdin.on("end", () => process.stdout.write(JSON.stringify((JSON.parse(s) as T[]).map(play)))); } else void main();
