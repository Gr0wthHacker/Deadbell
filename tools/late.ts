/** Two lazy ways to play, measured, and who hurts whom.
 *  Usage: npx vite-node tools/late.ts circle|door|open|cost [lines, default 5,10,15,20] [tries, default 12]
 *  circle: runs round one block for as long as it lasts, shooting. door: stands in a doorway with a strong gun. open: the same in the open. cost: how long a step takes with 200 of them */
import { B, FLAT_STATS, type Input } from "../src/core/contract";
import { HumanBot, HUMANS } from "../src/core/bot";
import { might } from "../src/core/compare";
import { datan2, dcos, dsin, TAU } from "../src/core/dmath";
import { walk } from "../src/core/gen/build";
import { tierOfLine } from "../src/core/gear";
import { newSave, powerOf, weaponPool } from "../src/core/meta";
import { gunOf, merge, newKit, partsAt, placesAt, plain, slotsOf, type Build } from "../src/core/parts";
import { Rng } from "../src/core/rng";
import { startRun } from "../src/core/route";
import { Sim } from "../src/core/sim";
import { statsAt } from "./stats";

export function street(line: number, i: number, job = "power"): Sim {
  const save = newSave(i * 31 + 5, "b"), g = new Rng(i * 7 + line, "late"); save.lineOpen = line; const run = startRun(save, { mode: "line", level: line, now: 1e12, seed: i * 7717 + 3 }), pool = weaponPool(save).filter((w) => !["wiregun", "treadle", "spiker"].includes(w)); run.stats = statsAt(line, 1.2); run.power = powerOf(run.stats);
  const slots = placesAt(tierOfLine(line)), have = partsAt(line), all: Build[] = Array.from({ length: 40 }, () => { const b = merge({ ...plain(g.pick(pool)), slots }, { ...plain(g.pick(pool)), slots }); while (b.parts.length < slotsOf(b)) b.parts.push(g.pick(have)); return b; }).sort((a, b) => might(gunOf(b)) - might(gunOf(a)));
  run.kit = { ...newKit([]), builds: [all[0], all.find((b) => b.a !== all[0].a) ?? all[1]] }; run.weapons = run.kit.builds.map((b) => b.a); run.bell = "hand"; run.gadget = "medkit";
  const o = run.offers[0], c = { ...o } as typeof o; c.spec = { ...o.spec, job: job as never, rules: [] }; const cfg = cfgOf(run, c); return new Sim(cfg);
}
import { pickOffer } from "../src/core/route";
function cfgOf(run: ReturnType<typeof startRun>, o: (typeof run.offers)[number]) { run.offers[0] = o; return pickOffer(run, 0); }
const still = (): Input => ({ dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 });
const calm = (s: Sim): Input | null => (s.draft ? { ...still(), pick: 1 } : s.held ? { ...still(), pick: 5 } : null);
/** walks to a spot, then does its thing until it falls or four minutes are up */
export function play(s: Sim, how: "circle" | "door" | "open", most = 240) {
  const z = s.zone; let ring: { x: number; y: number }[] = [], at = { x: s.x, y: s.y };
  const free = (x: number, y: number) => !s.sol(Math.floor(x), Math.floor(y)) && s.playerField[s.cell(x, y)] < 65535;
  if (how === "door") { const d = z.props.filter((p) => p.k === "doorway").map((p) => ({ x: p.x, y: p.y })).filter((p) => free(p.x, p.y)).sort((a, b) => s.playerField[s.cell(a.x, a.y)] - s.playerField[s.cell(b.x, b.y)])[0]; if (d) at = d; }
  else if (how === "circle") { let bv = 1e9; for (const b of z.buildings) { if (b.w > 14 || b.h > 14 || b.w + b.h < 9) continue; const m = 1.5, q: { x: number; y: number }[] = []; for (const [x, y] of [[-m, -m], [b.w / 2, -m], [b.w + m, -m], [b.w + m, b.h / 2], [b.w + m, b.h + m], [b.w / 2, b.h + m], [-m, b.h + m], [-m, b.h / 2]]) { const X = b.x + x, Y = b.y + y; if (X > 1 && Y > 1 && X < s.w - 1 && Y < s.h - 1 && free(X, Y)) q.push({ x: X, y: Y }); } if (q.length < 8) continue; const v = s.playerField[s.cell(q[0].x, q[0].y)]; if (v < bv) { bv = v; ring = q; } } if (!ring.length) return null; at = ring[0]; }
  else { at = z.gathers.filter((q) => free(q.x, q.y)).sort((a, b) => b.c - a.c)[0] ?? at; }
  let field = walk(s.solid, s.w, s.h, Math.floor(at.x), Math.floor(at.y)), n = 0, t0 = -1, hurt = 0, sx = s.x, sy = s.y, wig = 0;
  while (!s.over && (t0 < 0 ? s.t < 60 : s.t - t0 < most)) {
    const q = calm(s); if (q) { s.step(q); continue; } if (t0 < 0) { s.hp = s.maxHp; }
    const o = still(), d = Math.sqrt((at.x - s.x) ** 2 + (at.y - s.y) ** 2); if (d < (how === "circle" ? 1.3 : 0.5)) { if (t0 < 0) t0 = s.t; if (how === "circle") { n++; at = ring[n % ring.length]; field = walk(s.solid, s.w, s.h, Math.floor(at.x), Math.floor(at.y), field); } }
    else { const cx = Math.floor(s.x), cy = Math.floor(s.y); let bv = field[cy * s.w + cx], ax = at.x - s.x, ay = at.y - s.y; if (d > 1.6 || !s.los(s.x, s.y, at.x, at.y)) for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) { if ((!x && !y) || s.sol(cx + x, cy + y) || (x && y && (s.sol(cx + x, cy) || s.sol(cx, cy + y)))) continue; const v = field[(cy + y) * s.w + cx + x]; if (v < bv) { bv = v; ax = cx + x + 0.5 - s.x; ay = cy + y + 0.5 - s.y; } } o.mag = 2; o.dir = Math.round((datan2(ay, ax) / TAU) * 64) & 63; }
    if (how === "circle") for (const f of s.foes) if (f.t < 0.12 && f.st === 4 && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 3 && s.dashCd <= 0) o.b |= B.dash;
    if (s.tick % 40 === 0) { if (o.mag && (s.x - sx) ** 2 + (s.y - sy) ** 2 < 0.2) wig = 8; sx = s.x; sy = s.y; } if (wig > 0) { wig--; o.dir = (s.tick * 7) & 63; o.mag = 2; }
    if (s.gadgets > 0 && s.hp < s.maxHp * 0.5) o.b |= B.gadget; s.step(o); for (const e of s.ev) if (e.t === "hurt") hurt += (e.n ?? 0) / s.maxHp;
  }
  return t0 < 0 ? null : { t: s.t - t0, kills: s.kills, hurt, alive: s.over !== "down" };
}
/** single stops, played by a stand-in: who hurts, how many of each come, and how long each lasts once it is after you */
function who(line: number, tries: number, style: "average" | "ace") {
  const by: Record<string, number> = {}, born: Record<string, number> = {}, life: Record<string, number[]> = {}, seen: Record<string, number> = {}; let won = 0, hp = 0, secs = 0, most = 0; const evs: Record<string, number> = {};
  for (let i = 0; i < tries; i++) {
    const save = newSave(i * 31 + 5, "b"), g = new Rng(i * 7 + line, style); save.lineOpen = line; const run = startRun(save, { mode: "line", level: line, now: 1e12, seed: i * 7717 + 3 }), pool = weaponPool(save), ace = style === "ace"; run.stats = statsAt(line, ace ? 1.2 : 1); run.power = powerOf(run.stats);
    const slots = placesAt(tierOfLine(line)), have = partsAt(line), all: Build[] = Array.from({ length: ace ? 60 : 6 }, () => { let b: Build = { ...plain(g.pick(pool)), slots }; if (g.f() < (ace ? 0.85 : 0.35)) b = merge(b, { ...plain(g.pick(pool)), slots }); while (b.parts.length < slotsOf(b) && (ace || g.f() < 0.5)) b.parts.push(g.pick(have)); return b; }).sort((a, b) => might(gunOf(b)) - might(gunOf(a)));
    run.kit = { ...newKit([]), builds: [all[0], all.find((b) => b.a !== all[0].a) ?? all[1]] }; run.weapons = run.kit.builds.map((b) => b.a); const s = new Sim(pickOffer(run, i % run.offers.length)), bot = new HumanBot(HUMANS[style], i * 5), at = new Map<number, number>(), ks = new Map<number, string>();
    while (!s.over && s.t < 700) { s.step(bot.input(s)); most = Math.max(most, s.foes.length); for (const e of s.ev) { evs[e.t] = (evs[e.t] ?? 0) + 1; if (e.t === "hurt") by[e.k!] = (by[e.k!] ?? 0) + (e.n ?? 0) / s.maxHp; if (e.t === "kill" && at.has(e.id!)) { (life[e.k!] ??= []).push(s.t - at.get(e.id!)!); at.delete(e.id!); } } if (s.tick % 6 === 0) for (const f of s.foes) { if (!ks.has(f.id)) { ks.set(f.id, f.k); born[f.k] = (born[f.k] ?? 0) + 1; } if ((f.st === 3 || f.st === 4) && !at.has(f.id) && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 100) { at.set(f.id, s.t); seen[f.k] = (seen[f.k] ?? 0) + 1; } } }
    won += +(s.over === "cleared"); hp += s.over === "cleared" ? s.hp / s.maxHp : 0; secs += s.t;
  }
  const sum = Object.values(by).reduce((a, b) => a + b, 0), mid = (a: number[]) => a.sort((x, y) => x - y)[a.length >> 1] ?? 0; const top = Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, v]) => `${k} ${Math.round((v / sum) * 100)}%`).join(", ");
  console.log(`line ${line} ${style}: cleared ${Math.round((won / tries) * 100)}% of ${tries}, health left ${Math.round((hp / Math.max(1, won)) * 100)}%, ${(secs / tries / 60).toFixed(1)} min, most at once ${most}, health lost a stop ${((sum / tries) * 100).toFixed(0)}%\n  hurt by ${top}\n  ${["waxer", "wether", "tether", "kettle", "stilt", "moth", "halves", "snuffer", "slab", "gob", "drifter"].filter((k) => born[k]).map((k) => `${k} ${(born[k] / tries).toFixed(1)} here, ${((seen[k] ?? 0) / tries).toFixed(1)} met, ${mid(life[k] ?? []).toFixed(1)} s, ${(((by[k] ?? 0) / tries) * 100).toFixed(1)}% hp`).join("; ")}\n  ${["led", "leadlost", "line", "lineon", "scald", "over", "trip", "flutter", "split", "snuffed", "darkrun", "deaf", "siege", "twosides", "rush"].map((k) => `${k} ${((evs[k] ?? 0) / tries).toFixed(1)}`).join(", ")}`);
}
function cost() {
  for (const warm of [true, false]) for (const line of [5, 20]) for (const seed of [1, 2]) { // the first round only warms up
    const s = new Sim({ spec: { seed: seed * 991, biome: seed > 1 ? "oldtown" : "rows", job: "power", rules: [], line, mix: 0, time: 0 }, ringer: "mara", weapons: ["repeater", "scattergun"], bell: "hand", gadget: "medkit", finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: { ...FLAT_STATS, dmg: 3 }, foeHp: 1, foeDmg: 0, ranked: false, pool: [] } as never), bot = new HumanBot(HUMANS.average, 3), ks = ["drifter", "skitter", "drifter", "slab", "gob", "drifter", "drifter", "blister"] as const; let ms = 0, k = 0, n = 0;
    for (let i = 0; i < 3000; i++) { s.hp = s.maxHp; s.jobDone = false; for (const e of s.zone.edges) if (s.foes.length < 200) { const f = s.addFoe(ks[s.nid % 8], e.x, e.y, 3); if (f) s.settle(f, e.x, e.y); } const q = calm(s) ?? bot.input(s); if (s.over) break; const a = process.cpuUsage(); s.step(q); const u = process.cpuUsage(a); if (i > 300) { ms += u.user / 1e3; k++; n += s.foes.length; } }
    if (!warm) console.log(`line ${line} seed ${seed}: ${(ms / k).toFixed(3)} ms a step with ${Math.round(n / k)} of them`);
  }
}
if (process.argv[2] && process.argv[1]?.includes("vite-node") && process.argv.some((a) => a.endsWith("late.ts")) || ["circle", "door", "open", "cost", "who"].includes(process.argv[2])) {
  const how = process.argv[2] as "circle"; if ((how as string) === "cost") cost(); else if ((how as string) === "who") for (const l of (process.argv[3] ?? "5,7,9,11,13,16,19,22").split(",").map(Number)) for (const w of (process.argv[5] ?? "average,ace").split(",")) who(l, Number(process.argv[4] ?? 12), w as "ace"); else for (const line of (process.argv[3] ?? "5,10,15,20").split(",").map(Number)) { const R = Array.from({ length: Number(process.argv[4] ?? 12) }, (_, i) => play(street(line, i), how)).filter((r) => r) as { t: number; kills: number; hurt: number; alive: boolean }[], m = (f: (r: (typeof R)[number]) => number) => R.reduce((a, r) => a + f(r), 0) / R.length, ts = R.map((r) => r.t).sort((a, b) => a - b); console.log(`${how} line ${line}: ${R.length} tries, still up after 240 s ${Math.round(m((r) => +r.alive) * 100)}%, middle ${Math.round(ts[ts.length >> 1])} s, first quarter ${Math.round(ts[ts.length >> 2])} s, kills ${Math.round(m((r) => r.kills))}, health lost a minute ${(m((r) => (r.hurt / Math.max(10, r.t)) * 60) * 100).toFixed(0)}%`); }
}
