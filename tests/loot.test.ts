/** What the street hands out: few pieces, strong ones late, one of two to take, and no gun beyond the ceiling of its line. The rates themselves are measured with tools/loot.ts. */
import { describe, expect, it } from "vitest";
import { HumanBot, HUMANS } from "../src/core/bot";
import { might } from "../src/core/compare";
import { FLAT_STATS } from "../src/core/contract";
import type { WeaponId } from "../src/core/data";
import { tierOfLine } from "../src/core/gear";
import { ceilingAt, foundSlots, GUN_AT, planOf, rollGun, rollPair, rollPart, softAt } from "../src/core/loot";
import { AT, gunOf, HYBRIDS, merge, newKit, PART_IDS, PARTS, placesAt, plain, slotsOf, tryWeld, TIER_OF, type Build, type PartId } from "../src/core/parts";
import { NO_INPUT } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { emptyMemory, pickZone } from "../src/core/route";
import { Sim } from "../src/core/sim";

const street = (line: number, i: number) => { const spec = { ...pickZone(new Rng(i, "loot"), emptyMemory(), line, [], { job: "power" }), line, stop: 1 }; return new Sim({ spec, ringer: "mara", weapons: ["nailer", "crossbow"], bell: "hand", gadget: null, finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: FLAT_STATS, foeHp: 1, foeDmg: 0.2, ranked: false, pool: [] }); };
const quiet = (line = 3) => { const s = street(line, 4), q = s as any; s.foes.length = 0; s.picks.length = 0; q.events = []; q.waveB = 0; return { s, q }; };

describe("the guns", () => {
  it("never pass the ceiling of their line, whatever is joined to what", () => {
    for (const line of [1, 5, 6, 30]) {
      const ws = (Object.keys(GUN_AT) as WeaponId[]).filter((w) => GUN_AT[w] <= line), ps = PART_IDS.filter((p) => PARTS[p].at <= line), slots = placesAt(tierOfLine(line)); let top = 0, name = "";
      const fill = (b: Build, m0: number, from: number, parts: PartId[]) => { if (parts.length === slotsOf(b)) { const g = gunOf({ ...b, parts }), v = Math.exp(might(g) - m0); if (v > top) { top = v; name = g.name; } return; } for (let i = from; i < ps.length; i++) fill(b, m0, i, [...parts, ps[i]]); };
      for (const a of ws) for (const b of ws) if (a <= b) fill(merge({ ...plain(a), slots }, { ...plain(b), slots }), Math.max(might(gunOf(plain(a))), might(gunOf(plain(b)))), 0, []);
      expect(top, `${name} on line ${line}`).toBeLessThanOrEqual(ceilingAt(line)); expect(top).toBeGreaterThan(1.8);
    }
  }, 60000);
  it("are a clear step up for two in one, and not a leap", () => { for (const q of HYBRIDS) { const v = Math.exp(might(gunOf({ a: q.body, b: q.with, parts: [] })) - Math.max(might(gunOf(plain(q.body))), might(gunOf(plain(q.with))))); expect(v, q.name).toBeGreaterThan(1.18); expect(v, q.name).toBeLessThan(1.5); } });
  it("hold one piece on tin, two on copper, three on iron, and one more for two in one", () => {
    expect([0, 1, 2, 5].map(placesAt)).toEqual([1, 2, 3, 3]); expect(slotsOf(plain("nailer"))).toBe(1); expect(slotsOf(merge(plain("nailer"), plain("crossbow")))).toBe(2); expect(slotsOf(merge({ ...plain("nailer"), slots: 3 }, plain("crossbow")))).toBe(3);
    const k = newKit(["nailer", "crossbow"]); k.builds[0].parts = ["saw"]; k.parts = ["nails"]; expect(tryWeld(k, "hand", null, AT.hand, AT.part)).toMatchObject({ ok: false, why: "It has no place left for junk. It holds one" }); expect(tryWeld(k, "hand", null, AT.hand + 1, AT.part).ok).toBe(true);
    const old: Build = { a: "nailer", b: null, parts: ["saw", "nails", "spring"] }; expect(slotsOf(old)).toBe(3); // welded before places were counted: nothing falls off
  });
  it("gain less from the same piece each time", () => { for (const p of ["anvil", "nails", "dice", "flywheel", "scope"] as PartId[]) { const m = [0, 1, 2, 3].map((n) => might(gunOf({ a: "repeater", b: null, parts: Array<PartId>(n).fill(p) }))); expect(m[1], p).toBeGreaterThan(m[0]); expect(m[2] - m[1], p).toBeLessThan((m[1] - m[0]) * 0.8); expect(m[3] - m[2], p).toBeLessThan(m[2] - m[1]); expect(m[3]).toBeGreaterThanOrEqual(m[2]); } });
  it("found in the street fit the line", () => { const g = new Rng(9, "g"); for (const line of [1, 4, 12, 30]) for (let i = 0; i < 300; i++) { const b = rollGun(g, line, new Set(), i % 2 > 0); expect(GUN_AT[b.a]).toBeLessThanOrEqual(line); expect(b.parts.length).toBeLessThanOrEqual(slotsOf(b)); expect(b.slots).toBe(foundSlots(line)); if (line < 3) expect(b.b).toBeNull(); } });
});
describe("the junk", () => {
  it("is plain at first, and rare only late or from a leader", () => {
    const g = new Rng(3, "p"), roll = (line: number, from: "street" | "chest" | "lead") => Array.from({ length: 600 }, () => TIER_OF[rollPart(g, line, from)]); for (const from of ["street", "chest"] as const) { expect(new Set(roll(1, from))).toEqual(new Set(["plain"])); expect(roll(8, from)).not.toContain("rare"); expect(roll(20, from)).toContain("rare"); }
    expect(roll(3, "lead")).toContain("rare"); expect(roll(3, "lead").filter((t) => t === "rare").length).toBeLessThan(120); const street = roll(30, "street"); expect(street.filter((t) => t === "rare").length).toBeLessThan(street.filter((t) => t === "good").length); for (let i = 0; i < 200; i++) { const [a, b] = rollPair(g, 6, "chest", ["saw", "nails"]); expect(a).not.toBe(b); expect(Math.max(PARTS[a].at, PARTS[b].at)).toBeLessThanOrEqual(6); }
  });
  it("lands a few pieces a stop, and more on later lines", () => {
    expect(planOf(1).most).toBe(2); for (let l = 2; l <= 30; l++) { expect(planOf(l).most).toBeGreaterThanOrEqual(planOf(l - 1).most); expect(softAt(l, 0)).toBeLessThanOrEqual(1); }
    for (const line of [1, 5]) for (let i = 1; i < 4; i++) { const s = street(line, i), b = new HumanBot(HUMANS.average, i), seen = new Set<number>(), twos = new Set<number>(); let junk = 0, guns = 0; while (!s.over && s.t < 240) { s.step(b.input(s)); for (const q of s.picks) if (!seen.has(q.id)) { seen.add(q.id); if (q.left || (q.two && twos.has(q.two))) continue; if (q.two) twos.add(q.two); if (q.k === "part") junk++; else if (q.k === "gun") guns++; } } expect(junk, `line ${line}, ${i}`).toBeLessThanOrEqual(planOf(line).most * 2 + 2); expect(guns).toBeLessThanOrEqual(5); }
  }, 60000);
});
describe("one of two", () => {
  it("goes in the bag when walked onto, and the other is gone", () => {
    const { s, q } = quiet(); q.either(s.x + 2, s.y, { part: "saw" }, { part: "nails" }); if (s.picks.length < 2) q.either(s.x, s.y, { part: "saw" }, { part: "nails" }); expect(s.picks.length).toBe(2); const [a, b] = s.picks; expect(a.two).toBe(b.two); expect((a.x - b.x) ** 2 + (a.y - b.y) ** 2).toBeGreaterThan(4);
    for (let i = 0; i < 20; i++) { s.foes.length = 0; s.step(NO_INPUT); } expect(s.picks.filter((p) => p.two).length).toBe(2); // standing between them takes neither
    s.x = b.x; s.y = b.y; let shut = 0; for (let i = 0; i < 15; i++) { s.foes.length = 0; s.step(NO_INPUT); shut += s.ev.filter((e) => e.t === "shut").length; } expect(s.kit.parts).toEqual(["nails"]); expect(s.picks.some((p) => p.two)).toBe(false); expect(shut).toBe(1);
  });
  it("stays where it is while the bag is full", () => { const { s, q } = quiet(); s.kit.parts = Array<PartId>(6).fill("saw"); q.either(s.x, s.y, { part: "saw" }, { part: "nails" }); const a = s.picks[0]; s.x = a.x; s.y = a.y; for (let i = 0; i < 15; i++) { s.foes.length = 0; s.step(NO_INPUT); } expect(s.picks.filter((p) => p.two).length).toBe(2); });
  it("works for a gun and a piece of junk: the gun waits for a press", () => { const { s, q } = quiet(); q.either(s.x, s.y, { gun: plain("repeater") }, { part: "saw" }); const g = s.picks.find((p) => p.k === "gun")!; s.x = g.x; s.y = g.y; for (let i = 0; i < 15; i++) { s.foes.length = 0; s.step(NO_INPUT); } expect(s.picks.filter((p) => p.two).length).toBe(2); expect(s.floor).toBe(g); s.step({ ...NO_INPUT, pick: 7, aim: 254 }); expect(s.kit.builds.some((b) => b.a === "repeater")).toBe(true); expect(s.picks.some((p) => p.k === "part")).toBe(false); });
  it("is sold by name at the trader's", () => { const { q } = quiet(6), d = q.stock(); expect(d.length).toBe(4); const j = d.find((x: any) => x.kind === "junk"); expect(PARTS[j.part as PartId].name).toBe(j.name); expect(j.cost).toBeGreaterThan(12); });
});
