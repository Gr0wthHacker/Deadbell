// @vitest-environment jsdom
/** The junk press: honest odds, a gun for every pull, no way to earn scrap with it, and the same gun for the same junk. */
import { describe, expect, it } from "vitest";
import { applyChange } from "../src/core/boards";
import { WEAPON_IDS, type WeaponId } from "../src/core/data";
import { buildOf, isTool, salvageValue } from "../src/core/gear";
import { homeOdds, pressLevels, spare } from "../src/core/homebench";
import { loadSave, newSave, NO_HALL } from "../src/core/meta";
import { AT, JUNK_SCRAP, PART_IDS, plain, type PartId } from "../src/core/parts";
import { KIN, oddsOf, PRESS, pull, streetPool } from "../src/core/press";
import { NO_INPUT, Recorder, replayZone } from "../src/core/replay";
import { B, type Input } from "../src/core/contract";
import { Rng } from "../src/core/rng";
import { Sim } from "../src/core/sim";
import { Bench } from "../src/play/bench";
import { setup } from "./play_kit";

const none = new Set<WeaponId>(), rich = (junk: PartId[], line = 9, seed = 5) => { const s = newSave(seed, "p"); s.lineOpen = line; s.junk = [...junk]; return s; }, act = (pick: number, aim = 0, dist = 0): Input => ({ ...NO_INPUT, pick, aim, dist });
describe("the odds", () => {
  it("add up to one, for every kind of junk on every line", () => { const g = new Rng(1, "o"); for (let i = 0; i < 400; i++) { const o = oddsOf(Array.from({ length: g.int(1, 5) }, () => g.pick(PART_IDS)), streetPool(g.int(1, 30), []), none), sum = [...o.guns, ...o.beyond].reduce((n, q) => n + q.p, 0); expect(sum).toBeCloseTo(1, 9); expect(o.beyond.reduce((n, q) => n + q.p, 0)).toBeCloseTo(o.ahead, 9); expect(o.guns.length + o.beyond.length).toBe(WEAPON_IDS.length); expect(o.ahead).toBeLessThanOrEqual(0.16); } });
  it("are what comes out", () => { const o = oddsOf(["nails", "nails", "saw", "petrol", "disco"], streetPool(8, []), new Set(["nailer"] as WeaponId[])), g = new Rng(3, "r"), n: Partial<Record<WeaponId, number>> = {}, N = 40000; let ahead = 0, stay = 0; for (let i = 0; i < N; i++) { const r = pull(g, o); n[r.w] = (n[r.w] ?? 0) + 1; if (r.ahead) ahead++; if (r.part) stay++; } for (const q of o.guns) expect(Math.abs((n[q.w] ?? 0) / N - q.p), q.w).toBeLessThan(0.012); expect(Math.abs(ahead / N - o.ahead)).toBeLessThan(0.01); expect(Math.abs(stay / N - o.stay!.p)).toBeLessThan(0.012); });
  it("lean toward what goes in, and every gun has at least two kinds of junk that lean to it", () => { const pool = streetPool(30, []), base = 1 / pool.length; for (const p of PART_IDS) { const o = oddsOf(Array<PartId>(PRESS).fill(p), pool, none); expect(new Set(o.guns.slice(0, 2).map((q) => q.w)), p).toEqual(new Set(KIN[p])); expect(o.guns[0].p).toBeGreaterThan(base * 4); expect(o.guns[0].p).toBeLessThan(0.4); } for (const w of WEAPON_IDS) expect(PART_IDS.filter((p) => KIN[p].includes(w)).length, w).toBeGreaterThanOrEqual(2); });
  it("keep a rare piece on the gun more often than a plain one", () => { const f = (p: PartId) => oddsOf([p, "saw", "saw", "saw", "saw"], WEAPON_IDS, none).stay!; expect(f("disco").part).toBe("disco"); expect(f("disco").p).toBeGreaterThan(f("anvil").p); expect(f("anvil").p).toBeGreaterThan(f("nails").p); });
});
describe("at home", () => {
  it("five pieces become one plain gun that is kept, and only those five go", () => {
    for (let i = 0; i < 120; i++) { const g = new Rng(i, "h"), s = rich(Array.from({ length: g.int(5, 20) }, () => g.pick(PART_IDS)), g.int(1, 31), i), at = spare(s), had = s.items.length, junk = s.junk.length, scrap = s.scrap, lv = pressLevels(s, at.map((k) => s.junk[k])); expect(applyChange(s, NO_HALL, "pressGun", [at.join()])).toBe(""); expect(s.items.length).toBe(had + 1); expect(s.junk.length).toBe(junk - PRESS); expect(s.scrap).toBe(scrap); const it2 = s.items.at(-1)!; expect(isTool(it2) && buildOf(it2).b).toBeNull(); expect(it2.lv).toBeGreaterThanOrEqual(lv[0]); expect(it2.lv).toBeLessThanOrEqual(lv[1]); const back = loadSave(JSON.stringify(s))!; expect(back.items.at(-1)).toEqual(it2); }
  });
  it("takes nothing when it can't give a gun", () => { for (const at of ["", "0,1,2,3", "0,0,1,2,3", "0,1,2,3,9", "0,1,2,3,x", "0,1,2,3,-1", "0,1,2,3,1.5", "0,1,2,3,4,5"]) { const s = rich(["saw", "nails", "soap", "glue", "dice", "ivy"]), was = JSON.stringify(s); expect(applyChange(s, NO_HALL, "pressGun", [at]), at).not.toBe(""); expect(JSON.stringify(s)).toBe(was); } });
  it("gives the same gun when asked again from the same save", () => { const one = () => { const s = rich(["saw", "nails", "soap", "glue", "dice"], 12); applyChange(s, NO_HALL, "pressGun", ["0,1,2,3,4"]); return JSON.stringify(s.items); }; expect(one()).toBe(one()); });
  it("never pays: a gun from it scraps for less than its junk sells for, on any line", () => { for (const line of [1, 9, 20, 31]) { const s = rich(Array<PartId>(5).fill("saw"), line), was = s.scrap; applyChange(s, NO_HALL, "pressGun", ["0,1,2,3,4"]); const it2 = s.items.at(-1)!; expect(salvageValue(it2) + buildOf(it2).parts.length * JUNK_SCRAP).toBeLessThan(PRESS * JUNK_SCRAP); applyChange(s, NO_HALL, "salvage", [it2.id]); expect(s.scrap - was).toBeLessThan(PRESS * JUNK_SCRAP); } });
  it("fills up with what is missed least", () => { const s = rich(["disco", "saw", "saw", "saw", "anvil", "soap", "nails"]); expect(spare(s).map((i) => s.junk[i])).not.toContain("disco"); expect(spare(s, [0]).length).toBe(PRESS - 1); expect(homeOdds(s, ["saw"]).guns.length).toBeGreaterThan(3); });
});
describe("in the street", () => {
  const rig = (parts: PartId[], guns = 0) => { const s = new Sim(setup(77, "power", [], {}, 3)); s.foes.length = 0; s.picks.length = 0; s.kit.builds.splice(0, 9, plain("nailer"), plain("crossbow")); s.kit.guns.splice(0, 9, ...Array.from({ length: guns }, () => plain("burner"))); s.kit.parts.splice(0, 9, ...parts); (s as any).sync(); s.ammo = s.guns.map((g) => g.mag); s.step(act(7, 1)); return s; };
  it("presses the pieces that were picked, into the bag", () => { const s = rig(["disco", "saw", "nails", "soap", "glue", "dice"]); s.step(act(4, 0b111110)); expect(s.kit.guns.length).toBe(1); expect(s.kit.guns[0].b).toBeNull(); expect(s.kit.parts).toEqual(["disco"]); expect(s.ev.some((e) => e.t === "pressed" && e.n === AT.spare)).toBe(true); });
  it("takes nothing with too few, too many or no room", () => { for (const [p, g, aim] of [[["saw", "nails", "soap", "glue"], 0, 15], [["saw", "nails", "soap", "glue", "dice", "saw"], 0, 63], [["saw", "nails", "soap", "glue", "dice"], 2, 31], [["saw", "nails", "soap", "glue", "dice"], 0, 0]] as [PartId[], number, number][]) { const s = rig(p, g), was = JSON.stringify(s.kit); s.step(act(4, aim)); expect(JSON.stringify(s.kit)).toBe(was); } });
  it("plays back exactly", () => { const cfg = setup(31, "power", [], { kit: { builds: [plain("nailer"), plain("crossbow")], bell: null, gadget: null, parts: ["saw", "dice", "soap", "glue", "nails"], guns: [] } }, 3), s = new Sim(cfg), r = new Recorder(), go = (i: Input) => { r.add(i); s.step(i); }; go(act(7, 1)); go(act(4, 31)); go(act(5)); for (let i = 0; i < 40; i++) go({ ...NO_INPUT, dir: 8, mag: 1 }); go({ ...NO_INPUT, b: B.quit }); expect(s.kit.guns.length).toBe(1); expect(replayZone(cfg, r.text())).toEqual(s.result()); });
  it("shows the odds, wants all five, and says what came out", () => {
    const s = rig(["disco", "saw", "nails", "soap", "glue", "dice"]); document.documentElement.classList.add("still"); let b!: Bench; b = new Bench(s, (p, a, d) => { s.step(act(p, a, d)); b.update(s.ev); }); const btn = (t: RegExp) => [...b.el.querySelectorAll("button")].find((e) => t.test(e.textContent ?? ""))!, junk = () => [...b.el.querySelectorAll<HTMLElement>(".wt.part:not(.empty)")];
    btn(/Make a gun from 5/).click(); expect(btn(/Pick 5 more/).disabled).toBe(true); for (let i = 1; i < 6; i++) junk()[i].click(); expect(b.el.querySelectorAll(".jp-odds li").length).toBeGreaterThan(3); expect(b.el.textContent).toContain("%"); btn(/Pull the lever/).click(); expect(s.kit.guns.length).toBe(1); expect(b.el.textContent).toContain("It is in your bag"); expect(s.kit.parts).toEqual(["disco"]);
    const f = rig(["saw", "saw", "saw", "saw", "saw"], 2), c = new Bench(f, () => {}); expect([...c.el.querySelectorAll("button")].find((e) => /no room/.test(e.textContent!))!.disabled).toBe(true);
  });
});
