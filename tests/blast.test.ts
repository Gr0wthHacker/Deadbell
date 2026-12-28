/** What a player sets off, and what it does to the player. First the list of everything that can, then the point blank rule, the marks on the ground, throws, and padded clothes. */
import { describe, expect, it } from "vitest";
import { blastOf, hurts, powers } from "../src/core/compare";
import { AIM, B, FAR, FLAT_STATS, type Input, type Stats } from "../src/core/contract";
import { GADGETS, WEAPON_IDS, type GadgetId, type WeaponId } from "../src/core/data";

import { itemName, makeDrop, PAD_MAX, padCost, padding, type Item } from "../src/core/gear";
import { buildZone } from "../src/core/gen/build";
import { Act, computeStats, loadSave, newSave, padded, power } from "../src/core/meta";
import { gunOf, HYBRIDS, PART_IDS, plain, type Build, type PartId } from "../src/core/parts";
import { NO_INPUT } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { emptyMemory, pickZone } from "../src/core/route";
import { OWN, Sim, St } from "../src/core/sim";

const spec = { ...pickZone(new Rng(5, "arms"), emptyMemory(), 6, [], { job: "power" }), line: 6, rules: [] }, zone = buildZone(spec);
/** an empty street with one gun in hand, and room to every side */
function street(b: Build = plain("thumper"), o: { stats?: Partial<Stats>; gadget?: GadgetId; bell?: PartId; junk?: PartId } = {}) {
  const s = new Sim({ spec, ringer: "mara", weapons: [b.a], bell: "hand", gadget: o.gadget ?? null, finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: { ...FLAT_STATS, ...o.stats }, foeHp: 50, foeDmg: 1, ranked: true, pool: [], kit: { builds: [b], bell: o.bell ?? null, gadget: o.junk ?? null, parts: [], guns: [] } }, structuredClone(zone)), q = s as any;
  q.foes = []; q.events = []; q.haz = []; q.allies = []; q.picks = []; q.hordeDue = 1e9; s.solid.fill(0); s.zone.rails.length = 0; s.x = s.px = 22; s.y = s.py = 22; return s;
}
/** steps on with nobody new coming. Gives the health lost, by cause */
function lost(s: Sim, secs: number, inp: (i: number) => Input = () => NO_INPUT): Record<string, number> { const by: Record<string, number> = {}; for (let i = 0; i < secs * 30; i++) { (s as any).waveB = 0; s.step(inp(i)); for (const e of s.ev) if (e.t === "hurt") by[e.k!] = (by[e.k!] ?? 0) + e.n!; if (s.held) { s.draft = null; } } return by; }
const at = (a: number, d: number, b: number): Input => ({ ...NO_INPUT, b, aim: ((Math.round((a / 6.283185) * AIM) % AIM) + AIM) % AIM, dist: Math.max(1, Math.round(d * FAR)) });
const dummy = (s: Sim, d: number, k: "drifter" | "blister" | "slab" = "drifter") => { const f = s.addFoe(k, s.x + d, s.y, St.stun)!; f.stun = 99; f.x = s.x + d; f.y = s.y; return f; };
const all = (): Build[] => [...WEAPON_IDS.map(plain), ...HYBRIDS.map((h) => ({ a: h.body, b: h.with, parts: [] }) as Build)];

describe("everything a player sets off", () => {
  it("no gun, pair or piece of junk hurts whoever fires it at someone in their face", () => {
    const bad: string[] = [];
    for (const b of [...all(), ...PART_IDS.flatMap((p) => (["thumper", "nailer"] as WeaponId[]).map((a) => ({ a, b: null, parts: [p] }) as Build))]) for (const d of [0.9, 2, 3.6]) {
      const s = street(b); dummy(s, d); const by = lost(s, 2.4, (i) => (i < 40 ? at(0, d / s.weapon.range, B.fire) : NO_INPUT)); // a clock takes 2.6 s, and that one is left lying
      const v = Object.values(by).reduce((x, y) => x + y, 0); if (v > 0) bad.push(`${gunOf(b).name} at ${d} m: ${JSON.stringify(by)}`);
    }
    expect(bad).toEqual([]);
  }, 60000);
  it("drums, cars and Blisters still do, less with every meter", () => {
    for (const [by, most] of [["drum", 26], ["car", 26], ["acid", 15], ["mine", OWN.mine], ["thumper", 0]] as const) { const hit = (d: number) => { const s = street(), was = s.hp; s.blast(s.x + d, s.y, 5, 10, by); return was - s.hp; }; if (by === "acid") expect(hit(0)).toBeGreaterThanOrEqual(most); else expect(hit(0), by).toBeCloseTo(most, 0); expect(hit(4), by).toBeLessThanOrEqual(hit(1)); expect(hit(5.4), by).toBe(0); }
  });
  it("a Blister swells first, so there is time to step away", () => {
    const s = street(); const f = dummy(s, 1, "blister"); s.hurtFoe(f, 1e9, "blast", 0); expect(s.swells.length).toBe(1); expect(lost(s, OWN.swell - 0.1)).toEqual({}); expect(lost(s, 0.4).acid).toBeGreaterThan(8);
    const r = street(), g = dummy(r, 1, "blister"); r.hurtFoe(g, 1e9, "blast", 0); expect(lost(r, 1.5, () => ({ ...NO_INPUT, dir: 32, mag: 2 }))).toEqual({});
  });
  it("a fresh fire of your own leaves a moment to step out, then burns", () => {
    const s = street(plain("nailer"), { gadget: "firebomb" }), by = (n: number) => lost(s, n); s.fire(s.x, s.y, 2.6, 6, 26); expect(by(OWN.spare - 0.1)).toEqual({}); expect(by(1).fire).toBeGreaterThan(4);
    const r = street(); r.fire(r.x, r.y, 2.6, 6, 26, true); expect(lost(r, 0.6).fire).toBeGreaterThan(1); // the street's own fire waits for nobody
    const q = street(); q.fire(q.x, q.y, 1, 6, 26); lost(q, 0.6, () => ({ ...NO_INPUT, dir: 0, mag: 2 })); q.x = q.fires[0].x; q.y = q.fires[0].y; expect(lost(q, 0.3).fire).toBeGreaterThan(1); // walking back in counts at once
  });
  it("a mine and a clock left lying hurt whoever stands by them", () => {
    const s = street(plain("nailer"), { gadget: "mine" }); s.traps.push({ id: 1, k: "mine", x: s.x + 1, y: s.y, r: 2.2, until: 99, t: 5, cells: [] }); for (let i = 0; i < 4; i++) dummy(s, 1); expect(lost(s, 0.3).boom).toBeGreaterThan(5);
    const c = street(plain("nailer")); c.clocks.push({ x: c.x + 1, y: c.y, at: 0.2, attr: 0 }); expect(lost(c, 0.4).boom).toBeGreaterThan(3); const f = street(plain("nailer")); f.clocks.push({ x: f.x + 4, y: f.y, at: 0.2, attr: 0 }); expect(lost(f, 0.4)).toEqual({});
  });
  it("no gadget, bell or junk on one hurts at the moment it lands at your feet", () => {
    const bad: string[] = []; for (const junk of [undefined, ...PART_IDS]) for (const gadget of ["firebomb", "caltrops", "smoke"] as GadgetId[]) { const s = street(plain("nailer"), { gadget, junk, bell: junk }), by = lost(s, 1, (i) => (i === 0 ? at(0, 0.05, B.gadget) : i === 1 ? at(0, 0.05, B.bell) : NO_INPUT)); if (Object.keys(by).length) bad.push(`${junk} ${gadget} ${JSON.stringify(by)}`); } expect(bad).toEqual([]);
  }, 60000);
});

describe("point blank", () => {
  it("a charge does not go off with the shooter inside: it hits hard and shoves them out", () => {
    const s = street(), f = dummy(s, 1.2), near = dummy(s, 2), hp = f.hp; const seen: string[] = []; for (let i = 0; i < 20; i++) { s.step(i ? { ...NO_INPUT, b: B.hold } : at(0, 1.2 / 13, B.fire)); for (const e of s.ev) seen.push(e.t); }
    expect(seen).toContain("thud"); expect(seen).not.toContain("blast"); expect(hp - f.hp).toBeGreaterThan(70); expect(f.x - s.x).toBeGreaterThan(3.3); expect(near.x - s.x).toBeGreaterThan(3); expect(s.hp).toBe(s.maxHp);
  });
  it("it goes off from just outside, and a slab's front does not stop it", () => {
    const s = street(); dummy(s, 4); const seen: string[] = []; for (let i = 0; i < 20; i++) { s.step(i ? { ...NO_INPUT, b: B.hold } : at(0, 4 / 13, B.fire)); for (const e of s.ev) seen.push(e.t); } expect(seen).toContain("blast");
    const q = street(), f = dummy(q, 1.4, "slab"), hp = f.hp; f.face = Math.PI; for (let i = 0; i < 15; i++) q.step(i ? { ...NO_INPUT, b: B.hold } : at(0, 1.4 / 13, B.fire)); expect(hp - f.hp).toBeGreaterThan(60);
  });
  it("auto-fire on someone in your face never blows you up either", () => { for (const b of all().filter((q) => gunOf(q).kind === "lob")) { const s = street(b); dummy(s, 1.5).st = St.hunt; expect(lost(s, 4), gunOf(b).name).toEqual(gunOf(b).stove ? expect.anything() : {}); } });
});

describe("the mark on the ground", () => {
  it("is where the shot really comes down, and red only when it would not go off", () => {
    for (const d of [1, 2, 3, 3.6, 6, 12]) { const s = street(), m = s.lands(0.3, d)!; expect(m.r).toBeCloseTo(3); expect(m.bad).toBe(d < 3.3 ? "you" : ""); let hit: { t: string; x?: number; y?: number } | null = null; for (let i = 0; i < 40 && !hit; i++) { s.step(i ? { ...NO_INPUT, b: B.hold } : at(0.3, d / 13, B.fire)); hit = s.ev.find((e) => e.t === "blast" || e.t === "thud") ?? null; } expect(hit!.t).toBe(d < 3.3 ? "thud" : "blast"); expect(Math.hypot(hit!.x! - m.x, hit!.y! - m.y)).toBeLessThan(0.7); }
  });
  it("is red for a drum that would take you with it", () => { const s = street(); (s as any).haz = [{ i: 0, k: "drum", x: s.x + 4.5, y: s.y, r: 0, hp: 18, st: 0, t: 0, charge: 0, v: 0, uses: 1, vx: 0, vy: 0, cells: [] }]; expect(s.lands(0, 6)!.bad).toBe("drum"); expect(s.lands(3.14, 6)!.bad).toBe(""); s.haz[0].x = s.x + 9; expect(s.lands(0, 8)!.bad).toBe(""); });
  it("small pops are shown and never red, plain guns show nothing", () => { const s = street({ a: "nailer", b: "thumper", parts: [] }); dummy(s, 1); (s as any).hashFoes(); expect(s.lands(0, 5)).toMatchObject({ k: "pop", bad: "" }); expect(street(plain("nailer")).lands(0, 5)).toBeNull(); });
});

describe("throws", () => {
  it("a tapped firebomb never lands on your own feet", () => { const s = street(plain("nailer"), { gadget: "firebomb" }); dummy(s, 0.8); (s as any).hashFoes(); const p = s.autoGadget("firebomb"); expect(Math.hypot(p.x - s.x, p.y - s.y)).toBeGreaterThan(2.9); expect(s.clearOf("firebomb")).toBeLessThan(GADGETS.firebomb.throwR); });
  it("says on the card what can still hurt you, and how wide it is", () => {
    expect(hurts(gunOf(plain("thumper")))).toBe(""); expect(hurts(gunOf({ a: "thumper", b: "burner", parts: [] }))).toBe("Fire can hurt you"); expect(hurts(gunOf({ a: "nailer", b: null, parts: ["clock"] }))).toBe("Blast can hurt you");
    expect(powers(gunOf(plain("thumper")))).toEqual(expect.arrayContaining(["Blast 3 m", "Only knocks up close"])); expect(blastOf(gunOf({ a: "nailer", b: "thumper", parts: [] }))).toBe(1.5);
  });
});

describe("padded clothes", () => {
  const P = (slot: "coat" | "boots", pad = true): Item => ({ id: 1, slot, tier: 0, lv: 1, refine: 0, set: "ironside", kind: "", spent: 0, ...(pad ? { pad } : {}) });
  it("take the worst out of blasts, acid and fire, and nothing off a bite", () => {
    const pads = padding(P("coat"), P("boots")); expect(pads.blast).toBeCloseTo(0.5); expect(pads.blast).toBeLessThanOrEqual(PAD_MAX); expect(pads.run).toBeCloseTo(0.94);
    for (const how of ["boom", "acid", "fire", "slam"]) { const hit = (blast: number) => { const s = street(plain("nailer"), { stats: { blast } }), was = s.hp; s.damage(20, null, how); return was - s.hp; }; expect(hit(0.5) / hit(0), how).toBeCloseTo(how === "slam" ? 1 : 0.5); expect(hit(0.9) / hit(0), how).toBeCloseTo(how === "slam" ? 1 : 0.4); }
  });
  it("are found, made and taken out again, and cost speed but no Power", () => {
    let n = 0; for (let i = 0; i < 400; i++) { const d = makeDrop(i * 31, "p", 8, i % 2 ? "coat" : "boots", 0, i, ["nailer"], ["hand"]).item; if (d.pad) { n++; expect(itemName(d)).toMatch(/padded (coat|boots)$/); } } expect(n / 400).toBeGreaterThan(0.12); expect(n / 400).toBeLessThan(0.28); expect(makeDrop(5, "p", 8, "charm", 0, 1, ["nailer"], ["hand"]).item.pad).toBeUndefined();
    const s = newSave(3, "Pat"); const coat = s.items.find((i) => i.slot === "coat") ?? (s.items.push({ ...P("coat", false), id: 900 }), s.equipped.coat = 900, s.items[s.items.length - 1]); s.scrap = 1000; expect(Act.pad(s, coat.id)).toBe("Build the Workshop first"); s.depot.workshop = 1; const was = computeStats(s), p0 = power(s), purse = s.scrap; expect(was.blast).toBeUndefined();
    expect(Act.pad(s, coat.id)).toBe(""); expect(s.scrap).toBe(purse - padCost(coat)); expect(Act.pad(s, coat.id)).not.toBe(""); const now = computeStats(s); expect(now.blast).toBeCloseTo(0.35); expect(now.resist).toBe(was.resist); expect(now.run / was.run).toBeCloseTo(0.96); expect(now.step).toBeGreaterThan(1); expect(power(s)).toBe(p0); expect(padded(s)).toEqual({ coat: true, boots: false });
    const back = loadSave(JSON.stringify(s))!; expect(padded(back).coat).toBe(true); expect(Act.unpad(s, coat.id)).toBe(""); expect(computeStats(s).blast).toBeUndefined(); expect(FLAT_STATS.blast).toBeUndefined(); // boards with equal gear have none
  });
});
