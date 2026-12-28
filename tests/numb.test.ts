/** Nobody can be held for good: stuns, ice and shoves wear off on the same foe, and health from a gun has its measure. */
import { describe, expect, it } from "vitest";
import { SIP } from "../src/core/arms";
import { B, FLAT_STATS } from "../src/core/contract";
import type { WeaponId } from "../src/core/data";
import { buildZone } from "../src/core/gen/build";
import { daze, NUMB, shoved, stepNumb, takes } from "../src/core/numb";
import { gunOf, plain, type Build } from "../src/core/parts";
import { NO_INPUT } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { emptyMemory, pickZone } from "../src/core/route";
import { Sim, St, type FoeE } from "../src/core/sim";
import { charge } from "../src/play/charge";

const spec = { ...pickZone(new Rng(5, "arms"), emptyMemory(), 6, [], { job: "power" }), line: 6, rules: [] as [] }, zone = buildZone(spec);
function street(b: Build | WeaponId, foeHp = 400) {
  const g = typeof b === "string" ? plain(b) : b, s = new Sim({ spec, ringer: "mara", weapons: [g.a], bell: "hand", gadget: null, finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: { ...FLAT_STATS }, foeHp, foeDmg: 0, ranked: true, pool: [], kit: { builds: [g], bell: null, gadget: null, parts: [], guns: [] } }, structuredClone(zone)), q = s as any;
  q.foes = []; q.events = []; q.haz = []; q.allies = []; q.picks = []; q.hordeDue = 1e9; s.solid.fill(0); s.zone.rails.length = 0; s.x = s.px = 22; s.y = s.py = 22; q.refreshField(true); return s;
}
const foe = (s: Sim, dx: number, k: FoeE["k"] = "drifter") => { const f = s.addFoe(k, s.x + dx, s.y, St.hunt)!; f.x = s.x + dx; f.y = s.y; (s as any).hashFoes(); return f; };
const step = (s: Sim) => { (s as any).waveB = 0; s.ammo[0] = 40; s.xp = -1e6; s.hp = s.maxHp; s.step({ ...NO_INPUT, b: B.fire, aim: 0, dist: 20 }); };

describe("holding", () => {
  it("takes in full the first time, less each time after, and wears off", () => {
    const f = foe(street("nailer"), 3); expect(daze(f, 1)).toBe(1); const got: number[] = []; for (let i = 0; i < 5; i++) { f.stun = 0; got.push(daze(f, 1)); } for (let i = 1; i < got.length; i++) expect(got[i]).toBeLessThan(got[i - 1]); expect(got[0]).toBeLessThan(0.6);
    f.stun = 0; for (let i = 0; i < 30 * 30; i++) stepNumb(f); expect(takes(f)).toBe(1);
  });
  it("braces a boss sooner", () => { const s = street("nailer"), a = foe(s, 3), b = foe(s, 5, "haulback"); daze(a, 1); daze(b, 1); expect(takes(b)).toBeLessThan(takes(a)); expect(NUMB.boss).toBeGreaterThan(NUMB.hold); });
  it("no gun keeps anyone still or away for good", () => {
    for (const b of ["whip", "arcrod", "icebox", "hose", "tramdoor", "gramophone", { a: "hose", b: "hose", parts: ["soap", "spring"] }, { a: "nailer", b: "icebox", parts: ["frost", "balloon", "glue"] }, { a: "arcrod", b: "arcrod", parts: ["battery", "frost", "balloon"] }] as (Build | WeaponId)[]) {
      const s = street(b), f = foe(s, 3); let still = 0, near = false; for (let i = 0; i < 30 * 26; i++) { if (f.frz > 0) f.frz = Math.min(f.frz, 2.4); step(s); if (i > 30 * 8) { still += f.stun > 0 ? 1 : 0; near ||= Math.hypot(f.x - s.x, f.y - s.y) < 1.6; } if (near && i > 30 * 20) break; } expect(f.dead).toBe(false);
      const name = typeof b === "string" ? b : gunOf(b).name; expect(near, `${name} never let it come close`).toBe(true); expect(still / (30 * 18), name).toBeLessThan(0.62);
    }
  });
  it("a shove counts as one however many pellets it has", () => { const s = street("scattergun"), f = foe(s, 2); f.give = 1; for (let i = 0; i < 8; i++) shoved(f, 1.6); expect(f.give).toBe(1); stepNumb(f); const one = f.give; expect(one).toBeGreaterThan(0.5); for (let i = 0; i < 6; i++) { shoved(f, 13); stepNumb(f); } expect(f.give).toBeLessThan(0.15); for (let i = 0; i < 300; i++) stepNumb(f); expect(f.give).toBe(1); });
});
it("the icebox stays on the one it has begun on, sets it within two seconds in a crowd, and then takes another", () => {
  const s = street("icebox"), all = [3, 3.3, 3.6, 3.9].map((d, i) => { const f = s.addFoe("drifter", s.x + d * Math.cos(i * 0.7 - 1), s.y + d * Math.sin(i * 0.7 - 1), St.hunt)!; f.sp = 0; return f; }); const set: number[] = [], ids = new Set<number>(); for (let i = 0; i < 30 * 6; i++) { (s as any).waveB = 0; s.ammo[0] = 40; s.xp = -1e6; s.step({ ...NO_INPUT }); for (const f of all) { f.sp = 0; if (f.frz > 0 && !ids.has(f.id)) { ids.add(f.id); set.push(i / 30); } } } expect(set[0]).toBeLessThan(2); expect(ids.size).toBeGreaterThan(1);
});
it("health from whoever drops has its measure", () => {
  const s = street({ a: "nailer", b: null, parts: ["fangs", "dice", "fangs"] }), w = s.weapon; s.hp = 1; for (let i = 0; i < 60; i++) { const f = foe(s, 3); f.by = w; f.byT = s.t; f.hp = 0.1; s.hurtFoe(f, 5, "shot", 0); } expect((s.hp - 1) / s.maxHp).toBeLessThan((SIP.most + 0.01) / 100); expect(s.arm.sips).toBeLessThan(0.01);
});
it("the charge bar follows the Spike Driver and the Gramophone, and only those", () => {
  const s = street("spiker"), seen: number[] = []; for (let i = 0; i < 30; i++) { s.step({ ...NO_INPUT, b: B.hold }); seen.push(charge(s)); } expect(seen[0]).toBeGreaterThanOrEqual(0); expect(seen.at(-1)).toBe(1); for (let i = 1; i < seen.length; i++) expect(seen[i]).toBeGreaterThanOrEqual(seen[i - 1]);
  const g = street("gramophone"); foe(g, 3); for (let i = 0; i < 100; i++) step(g); expect(charge(g)).toBeGreaterThan(0.8); expect(charge(street("nailer"))).toBe(-1); const j = street({ a: "repeater", b: "gramophone", parts: [] }); foe(j, 5); for (let i = 0; i < 60; i++) step(j); expect(charge(j)).toBeGreaterThan(0.3); s.reload = 1; expect(charge(s)).toBe(-1);
});
