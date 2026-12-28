/** Measures guns in a bare street, twelve seconds against one tough foe and against sixteen walking in, next to what compare.ts says of them. With "write" it also sets the number that evens out each pair in src/core/pairs.ts.
 *  Usage: npx vite-node tools/fitpairs.ts [plain|pairs|junk|write] */
import { readFileSync, writeFileSync } from "node:fs";
import { might, rate } from "../src/core/compare";
import { FLAT_STATS } from "../src/core/contract";
import { WEAPON_IDS } from "../src/core/data";
import { buildZone } from "../src/core/gen/build";
import { forge, gunOf, GUN_PARTS, HYBRID, HYBRIDS, PART_IDS, plain, type Build, type PartId } from "../src/core/parts";
import { PAIRS } from "../src/core/pairs";
import { NO_INPUT } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { emptyMemory, pickZone } from "../src/core/route";
import { Sim, St } from "../src/core/sim";
const spec = { ...pickZone(new Rng(5, "arms"), emptyMemory(), 6, [], { job: "power" }), line: 6, rules: [] as [] };
export function trial(b: Build, solo: boolean, seeds = 1): number {
  let sum = 0; for (let e = 1; e <= seeds; e++) { const sp = { ...spec, seed: spec.seed + e }, s = new Sim({ spec: sp, ringer: "mara", weapons: [b.a], bell: "hand", gadget: null, finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: FLAT_STATS, foeHp: solo ? 60 : 2, foeDmg: 0, ranked: true, pool: [], kit: { builds: [b], bell: null, gadget: null, parts: [], guns: [] } }, buildZone(sp)), q = s as any; q.foes = []; q.events = []; q.haz = []; const at = s.zone.gathers[1]; s.x = s.px = at.x; s.y = s.py = at.y; let did = 0;
    for (let t = 0; t < 300; t++) { s.hp = s.maxHp; q.waveB = 0; s.stir = 0; s.xp = 0; q.iT = 9; for (let n = s.foes.filter((f) => !f.dead).length; n < (solo ? 1 : 16); n++) { const a = s.rng.f() * 6.28, R = solo ? 4 : 7, o = s.landing(s.x + Math.cos(a) * R, s.y + Math.sin(a) * R); s.addFoe("drifter", o.x, o.y, St.hunt); } const was = new Map(s.foes.map((f) => [f.id, f.hp])); s.step(NO_INPUT); const now = new Map(s.foes.map((f) => [f.id, f.hp])); for (const [id, hp] of was) did += Math.max(0, hp - Math.max(0, now.get(id) ?? 0)); if (s.held) s.draft = null; } sum += did / 10; }
  return sum / seeds;
}
const what = process.argv[2] ?? "plain", old = new Set(HYBRIDS.slice(0, 36).map((q) => q.id)), top = (b: Build) => Math.max(might(gunOf(plain(b.a))), might(gunOf(plain(b.b!))));
const list: Build[] = what === "plain" ? WEAPON_IDS.map(plain) : what === "junk" ? WEAPON_IDS.slice(8).flatMap((w) => PART_IDS.map((p) => ({ a: w, b: null, parts: [p] }))) : HYBRIDS.filter((q) => !old.has(q.id)).map((q) => ({ a: q.body, b: q.with, parts: [] }));
if (what === "write") {
  const did = Object.fromEntries(WEAPON_IDS.map((w) => [w, { one: trial(plain(w), true, 2), many: trial(plain(w), false, 2) }])), real = (o: number, m: number) => 0.4 * Math.log(Math.max(4, o)) + 0.6 * Math.log(Math.max(4, m)); let f = readFileSync("src/core/pairs.ts", "utf8");
  for (const [body, w] of PAIRS) {
    const b: Build = { a: body, b: w, parts: [] }, q = HYBRID[body < w ? `${body}+${w}` : `${w}+${body}`], base = top(b), fit = (want: number) => { let lo = 0.2, hi = 4; for (let i = 0; i < 30; i++) { q.k = (lo + hi) / 2; if (might(forge(b)) - base > Math.log(want)) hi = q.k; else lo = q.k; } return (lo + hi) / 2; };
    // rated a third stronger than the better half, then moved within the limits toward what the street says
    const lo = fit(1.22), mid = fit(1.33), hi = fit(1.46); q.k = mid; const probe: Build = { ...b, parts: [] }; (gunOf as any)(probe); const g = forge(b); void g; const o = trial(b, true), m = trial(b, false), got = real(o, m) - Math.max(real(did[body].one, did[body].many), real(did[w].one, did[w].many));
    let k = Math.max(lo, Math.min(hi, mid * Math.exp((Math.log(1.33) - got) * 0.6)));
    // no piece of junk may lift it over the ceiling of its line
    q.k = k; let lid = 0; const all = (from: number, parts: PartId[]) => { if (parts.length === GUN_PARTS) { lid = Math.max(lid, might(forge({ ...b, parts })) - base); return; } for (let i = from; i < PART_IDS.length; i++) all(i, [...parts, PART_IDS[i]]); }; all(0, []); if (Math.exp(lid) > 4.5) k = q.k = Math.max(fit(1.2), (k * 4.5) / Math.exp(lid));
    f = f.replace(new RegExp(`(\\["${body}", "${w}", .*, )[\\d.]+\\],`), `$1${k.toFixed(2)}],`); console.log(q.name.padEnd(18), `k ${k.toFixed(2)} (${lo.toFixed(2)} to ${hi.toFixed(2)})  did x${Math.exp(got).toFixed(2)} at ${mid.toFixed(2)}`);
  }
  writeFileSync("src/core/pairs.ts", f);
} else for (const b of list) { const g = gunOf(b), r = rate(g), o = trial(b, true, what === "plain" ? 3 : 1), m = trial(b, false, what === "plain" ? 3 : 1); console.log(g.name.padEnd(26), `one ${o.toFixed(0).padStart(4)} said ${r.damage.toFixed(0).padStart(4)}   many ${m.toFixed(0).padStart(4)} said ${r.crowd.toFixed(0).padStart(4)}`, b.b ? `  rated x${Math.exp(might(g) - top(b)).toFixed(2)}` : `  ${might(g).toFixed(2)} real ${(0.4 * Math.log(Math.max(1, o)) + 0.6 * Math.log(Math.max(1, m))).toFixed(2)}`); }
