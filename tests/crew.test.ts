/** Up to three people ride along: room for them, who comes, what they add, and how they keep out of the way. */
import { describe, expect, it } from "vitest";
import { crewed } from "../src/core/climb";
import { askAlong, crewOf, crewSlots, loadSave, newSave, type Save } from "../src/core/meta";
import { newKit, plain } from "../src/core/parts";
import { crewRoom, HAULER, lookOf, LOOK_IDS, newPerson, SAME_TRADE, type Mate, type TradeId } from "../src/core/people";
import { Rng } from "../src/core/rng";
import { applyResult, bank, configFor, crewNow, liftRun, pickOffer, rideHome, startRun, swapCrew, type Run } from "../src/core/route";
import { Sim } from "../src/core/sim";
import { fakeZone } from "./meta_fake";
import { playLive, setup } from "./play_kit";

const NOW = 1e12;
const home = (bunk = 7, trades: TradeId[] = ["gunner", "medic", "hauler", "lookout"]): Save => { const s = newSave(4, "Crew", NOW), g = new Rng(3, "p"); s.depot.bunkhouse = bunk; s.lineOpen = 12; trades.forEach((trade, i) => s.people.push({ ...newPerson(g, i + 1, 5, s.people), trade })); s.nextPerson = trades.length + 1; return s; };
const stop = (run: Run, over = {}) => { applyResult(run, { ...fakeZone(pickOffer(run, 0)), ...over } as never); };
const mate = (id: number, trade: TradeId, lv = 5): Mate => ({ id, name: ["Ada", "Hugo", "Kit"][id - 1], look: LOOK_IDS[id], trade, lv });
const street = (crew: Mate[], line = 6) => new Sim(setup(5, "power", [], { ringer: "mara", weapons: ["repeater", "crossbow"], crew }, line, "oldtown"));
const still = { dir: 0, mag: 0 as const, b: 0, aim: 0, dist: 0, pick: 0 };

describe("room for a crew", () => {
  it("grows with the Bunkhouse: a second at level 4, a third at level 7", () => { expect([0, 1, 3, 4, 6, 7, 10].map(crewRoom)).toEqual([1, 1, 1, 2, 2, 3, 3]); expect(crewSlots(home(4))).toBe(2); });
  it("one place changes hands, a full crew asks who stays home, and a hurt one gives way", () => {
    const a = home(0); expect([askAlong(a, 1), askAlong(a, 2)]).toEqual(["", ""]); expect(a.crew).toEqual([2]);
    const b = home(4); askAlong(b, 1); askAlong(b, 2); expect(askAlong(b, 3)).toBe("Two can ride with you. Leave someone home first"); expect(askAlong(b, -1)).toBe(""); expect(askAlong(b, 3)).toBe(""); expect(b.crew).toEqual([2, 3]);
    b.people[1].hurt = true; expect(crewOf(b).map((p) => p.id)).toEqual([3]); expect(askAlong(b, 2)).toMatch(/hurt/); expect(askAlong(b, 4)).toBe(""); expect(b.crew).toEqual([3, 4]); expect(askAlong(b, 0)).toBe(""); expect(b.crew).toEqual([]);
  });
  it("a save and a ride from when one person rode along keep them", () => {
    const o = JSON.parse(JSON.stringify(home())); delete o.crew; o.mate = 2; for (const p of o.people) p.look = "survivor_a"; const s = loadSave(JSON.stringify(o))!; expect(s.crew).toEqual([2]); expect(s.people).toHaveLength(4); for (const p of s.people) expect(p.look).toBe(lookOf(p.name, p.id));
    const run = startRun(home(), { mode: "line", now: NOW }) as Run & { mate?: unknown; mateDown?: boolean }; run.mate = { id: 2, name: "Hugo", look: "survivor_a", trade: "medic", lv: 3 }; liftRun(run); expect(crewNow(run).map((m) => m.id)).toEqual([2]); expect(run.mate).toBeUndefined();
    run.crew = undefined; run.mate = { id: 2, name: "Hugo", look: "survivor_a", trade: "medic", lv: 3 }; run.mateDown = true; liftRun(run); expect(crewNow(run)).toEqual([]);
  });
});

describe("a ride with a crew", () => {
  it("takes all three, each learns or rests on their own, and people get on and off between stops", () => {
    const s = home(); for (const i of [1, 2, 3]) askAlong(s, i); const run = startRun(s, { mode: "line", now: NOW }); expect(swapCrew(run, s, 4)).not.toBe(""); expect(configFor(run, run.offers[0]).crew!.map((m) => m.id)).toEqual([1, 2, 3]);
    stop(run); stop(run, { crewDown: [2] }); expect(crewNow(run).map((m) => m.id)).toEqual([1, 3]); expect(swapCrew(run, s, 2)).toMatch(/hurt/); expect(swapCrew(run, s, 4)).toBe(""); expect(swapCrew(run, s, -1)).toBe(""); expect(crewNow(run).map((m) => m.id)).toEqual([3, 4]);
    stop(run); rideHome(run); const h = bank(s, run), by = new Map(h.crew.map((c) => [c.person.id, c.person])); expect([...by.keys()].sort()).toEqual([1, 2, 3, 4]); expect([1, 2, 3, 4].map((i) => by.get(i)!.xp)).toEqual([2, 2, 3, 1]); expect(s.people.slice(0, 4).map((p) => p.hurt)).toEqual([false, true, false, false]);
  });
  it("nobody rides along where the kit is equal, or on a Quiet round", () => { const s = home(); askAlong(s, 1); askAlong(s, 2); for (const mode of ["daily", "weekly", "quiet"] as const) expect(configFor(startRun(s, { mode, now: NOW }), startRun(s, { mode, now: NOW }).offers[0]).crew).toBeUndefined(); });
  it("the dead push back a little for the second and the third, more at a wall", () => { expect(crewed(8, 1)).toEqual({ hp: 1, dmg: 1 }); expect(crewed(8, 3).hp).toBeGreaterThan(crewed(9, 3).hp); expect(crewed(9, 3).hp).toBeGreaterThan(crewed(9, 2).hp); expect(crewed(1, 3)).toEqual({ hp: 1, dmg: 1 }); });
});

describe("in the street", () => {
  it("three keep up, keep apart, stay out of the way of your aim, and play back the same", () => {
    const cfg = setup(5, "power", [], { ringer: "mara", weapons: ["repeater", "crossbow"], crew: [mate(1, "gunner"), mate(2, "medic"), mate(3, "hauler")] }, 6, "oldtown"), a = playLive(cfg, 1, 60, 60), b = playLive(cfg, 1, 60, 60); expect(a.hash).toBe(b.hash);
    const s = street([mate(1, "gunner"), mate(2, "medic"), mate(3, "hauler")]); expect(s.crew).toHaveLength(3); let front = 0, tight = 0, far = 0, n = 0;
    for (let i = 0; i < 900; i++) { s.foes.length = 0; s.hp = s.maxHp; s.step({ dir: (i >> 6) % 8 * 8, mag: (i % 200 < 120 ? 1 : 0) as 0 | 1, b: 0, aim: 0, dist: 0, pick: 0 }); if (i < 90) continue; for (const q of s.crew) { n++; const d = Math.hypot(q.x - s.x, q.y - s.y), off = Math.abs(((Math.atan2(q.y - s.y, q.x - s.x) - s.face + Math.PI * 3) % (Math.PI * 2)) - Math.PI); if (off < 0.35 && d < 5) front++; if (d > 9) far++; for (const o of s.crew) if (o !== q && Math.hypot(o.x - q.x, o.y - q.y) < 0.3) tight++; } }
    expect(front / n).toBeLessThan(0.12); expect(tight / n).toBeLessThan(0.05); expect(far / n).toBeLessThan(0.05);
  });
  it("a second of the same trade adds less, and a hauler who falls drops only what nobody else can carry", () => {
    const s = street([mate(1, "hauler"), mate(2, "hauler")]), one = HAULER.junk(5); expect(s.load).toEqual({ junk: one + Math.round(one * SAME_TRADE), guns: 2 });
    s.kit.sack = { parts: Array(one + 2).fill("saw"), guns: [plain("whip"), plain("burner")] }; s.foes.length = 0; s.crew[0].hp = 0; s.step(still); expect(s.kit.sack!.guns).toHaveLength(1); const kept = s.kit.sack!.parts.length; expect(kept).toBe(s.load.junk); expect(s.picks.filter((q) => q.part === "saw")).toHaveLength(one + 2 - kept); expect(s.result().crewDown).toEqual([1]);
    s.foes.length = 0; s.crew[1].hp = 0; s.step(still); expect(s.kit.sack).toBeUndefined();
  });
  it("what a hauler loaded stays on the tram when they stay behind", () => { const c = setup(5, "power", [], { crew: [mate(1, "medic")], kit: { ...newKit(["nailer", "crossbow"]), sack: { parts: ["glue"], guns: [] } } }, 6, "oldtown"), s = new Sim(c); expect(s.kit.sack!.parts).toEqual(["glue"]); expect(s.load.junk).toBe(0); });
  it("two people met on one stop never look alike", () => { for (let seed = 1; seed < 20; seed++) { const s = new Sim(setup(seed, "escort", [], {}, 5, "oldtown")), k = s.allies.filter((a) => a.k.startsWith("survivor")).map((a) => a.k); expect(new Set(k).size).toBe(k.length); } });
});
