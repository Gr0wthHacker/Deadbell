/** The verdict on a gun: even with itself, turned round when the two change places, and true to what the guns do in the simulation. */
import { describe, expect, it } from "vitest";
import { goodFor, might, powers, rate, stats, telling, verdict, weakest } from "../src/core/compare";
import { FLAT_STATS } from "../src/core/contract";
import { WEAPON_IDS, type WeaponId } from "../src/core/data";
import { buildZone } from "../src/core/gen/build";
import { gunOf, HYBRIDS, merge, PART_IDS, plain, type Build } from "../src/core/parts";
import { NO_INPUT } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { emptyMemory, pickZone } from "../src/core/route";
import { Sim, St } from "../src/core/sim";

const G = (a: WeaponId, ...parts: Build["parts"]) => gunOf({ a, b: null, parts });
const some = (n: number, seed: number): Build[] => { const g = new Rng(seed, "cmp"); return Array.from({ length: n }, () => { const b = g.f() < 0.5 ? merge(plain(g.pick([...WEAPON_IDS])), plain(g.pick([...WEAPON_IDS]))) : plain(g.pick([...WEAPON_IDS])); b.parts = Array.from({ length: g.int(0, 3) }, () => g.pick([...PART_IDS])); return b; }); };
/** damage a second: one tough foe walking in, or sixteen */
const spec = { ...pickZone(new Rng(5, "arms"), emptyMemory(), 6, [], { job: "power" }), line: 6, rules: [] };
function trial(b: Build, solo: boolean): number {
  const sp = { ...spec, seed: spec.seed + 1 }, s = new Sim({ spec: sp, ringer: "mara", weapons: [b.a], bell: "hand", gadget: null, finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: FLAT_STATS, foeHp: solo ? 60 : 2, foeDmg: 0, ranked: true, pool: [], kit: { builds: [b], bell: null, gadget: null, parts: [], guns: [] } }, buildZone(sp)), q = s as any; q.foes = []; q.events = []; q.haz = []; const at = s.zone.gathers[1]; s.x = s.px = at.x; s.y = s.py = at.y; let did = 0;
  for (let t = 0; t < 300; t++) { s.hp = s.maxHp; q.waveB = 0; s.stir = 0; s.xp = 0; q.iT = 9; for (let n = s.foes.filter((f) => !f.dead).length; n < (solo ? 1 : 16); n++) { const a = s.rng.f() * 6.28, R = solo ? 4 : 7, o = s.landing(s.x + Math.cos(a) * R, s.y + Math.sin(a) * R); s.addFoe("drifter", o.x, o.y, St.hunt); } const was = new Map(s.foes.map((f) => [f.id, f.hp])); s.step(NO_INPUT); const now = new Map(s.foes.map((f) => [f.id, f.hp])); for (const [id, hp] of was) did += Math.max(0, hp - Math.max(0, now.get(id) ?? 0)); if (s.held) s.draft = null; } return did / 10;
}
const order = (v: number[]) => { const o: number[] = []; v.map((x, i) => [x, i]).sort((a, b) => a[0] - b[0]).forEach(([, i], n) => { o[i] = n; }); return o; };
const agree = (a: number[], b: number[]) => { const x = order(a), y = order(b), n = a.length; return 1 - (6 * x.reduce((s, v, i) => s + (v - y[i]) ** 2, 0)) / (n * (n * n - 1)); };

describe("the verdict", () => {
  it("is even for the same gun, and for the same gun with something that changes no fight", () => { for (const w of WEAPON_IDS) { expect(verdict(G(w), G(w)).word).toBe("About even"); expect(verdict(G(w, "piggy"), G(w)).word).toBe("About even"); } });
  it("turns round with the guns", () => { const back = { Better: "Worse", Worse: "Better", "About even": "About even", Different: "Different" } as const, all = [...WEAPON_IDS.map(plain), ...some(40, 3)].map(gunOf); let bad = 0; for (const a of all) for (const b of all) if (verdict(b, a).word !== back[verdict(a, b).word]) bad++; expect(bad / (all.length * all.length)).toBeLessThan(0.06); });
  it("says which way a gun is different", () => { const v = verdict(G("thumper"), G("nailer")); expect(v.word).toBe("Different"); expect(v.why).toMatch(/, but loud$/); expect(verdict(G("crossbow"), G("repeater"))).toEqual({ word: "Better", why: "Nearly silent" }); });
  it("puts the new gun in place of the weaker one", () => { expect(weakest([G("nailer"), gunOf({ a: "nailer", b: "sawcaster", parts: [] })])).toBe(0); expect(weakest([gunOf({ a: "nailer", b: "sawcaster", parts: [] }), G("nailer")])).toBe(1); expect(weakest([G("nailer"), G("nailer")])).toBe(0); });
  it("likes junk that adds damage, and a pillow only for its quiet", () => { expect(verdict(G("nailer", "anvil", "battery"), G("nailer")).word).toBe("Better"); const v = verdict(G("repeater", "pillow"), G("repeater")); expect(v).toEqual({ word: "Better", why: "Quieter" }); });
  it("never gives a number that can't be shown", () => { for (const b of [...HYBRIDS.map((q) => ({ a: q.body, b: q.with, parts: [] }) as Build), ...some(300, 8)]) { const g = gunOf(b), r = rate(g); expect(Number.isFinite(r.damage) && r.damage > 0 && Number.isFinite(r.crowd) && r.crowd > 0, g.name).toBe(true); for (const s of stats(g, G("nailer"))) { expect(s.bar).toBeGreaterThan(0); expect(s.bar).toBeLessThanOrEqual(1); expect(s.change).toBeTruthy(); } expect(goodFor(g).length).toBeGreaterThan(8); expect(new Set(powers(g)).size).toBe(powers(g).length); } });
  it("shows the four things that differ most", () => { const t = telling(stats(G("crossbow"), G("nailer")), 4); expect(t.length).toBe(4); expect(t.map((s) => s.id)).toContain("quiet"); });
});
it("says why a gun with much the same damage is better or worse to have", () => { const v = verdict(gunOf({ a: "treadle", b: "nailer", parts: [] }), G("spiker")); expect(v.why.length).toBeGreaterThan(5); for (const a of WEAPON_IDS) for (const b of WEAPON_IDS) { const q = verdict(G(a), G(b)), x = rate(G(a)), y = rate(G(b)); if (q.why.toLowerCase().includes("hits harder")) expect(Math.max(x.damage / y.damage, x.crowd / y.crowd), `${a} ${b}`).toBeGreaterThan(1.15); } });
describe("next to the simulation", () => {
  // honey, soap, clocks and the like send the one foe away from the gun: that is worth something, but not damage
  const away = ["honey", "soap", "clock", "glue", "foghorn"], list = [...WEAPON_IDS.map(plain), ...HYBRIDS.map((q) => ({ a: q.body, b: q.with, parts: [] }) as Build), ...some(40, 21)].filter((b) => !b.parts.some((p) => away.includes(p)) && !(b.a === "scattergun" && b.b === null && b.parts.length)), one = list.map((b) => trial(b, true)), many = list.map((b) => trial(b, false)), r = list.map((b) => rate(gunOf(b)));
  it("ranks the guns as they do against one", () => { expect(agree(one, r.map((q) => q.damage))).toBeGreaterThan(0.75); });
  it("ranks the guns as they do against a crowd", () => { expect(agree(many, r.map((q) => q.crowd))).toBeGreaterThan(0.75); });
  it("seldom calls a gun better that does less", () => { let said = 0, wrong = 0; /* worth is measured with a player who walks, see tools/builds.ts, so it counts on both sides here */ const did = one.map((v, i) => 0.4 * Math.log(Math.max(1, v)) + 0.6 * Math.log(Math.max(1, many[i])) + r[i].worth); for (let i = 0; i < list.length; i++) for (let j = 0; j < list.length; j++) if (i !== j && verdict(gunOf(list[i]), gunOf(list[j])).word === "Better" && might(gunOf(list[i])) - might(gunOf(list[j])) > 0.3) { said++; if (did[i] < did[j] - 0.18) wrong++; } expect(said).toBeGreaterThan(400); /* a gun may also be better for its quiet or its reach: those are not judged here */ expect(wrong / said).toBeLessThan(0.1); /* the damage in it, without what is worth beside damage */ expect(agree(did.map((v, i) => v - r[i].worth), list.map((b) => might(gunOf(b)) - rate(gunOf(b)).hold - rate(gunOf(b)).worth))).toBeGreaterThan(0.8); });
});
