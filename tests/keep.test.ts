/** What comes home and stays: guns, junk and people. */
import { describe, expect, it } from "vitest";
import { applyChange } from "../src/core/boards";
import { verdict } from "../src/core/compare";
import type { ZoneResult } from "../src/core/contract";
import { buildOf, type Item } from "../src/core/gear";
import { benchNews, benchSeen, canWeldHome, pryCost, worseGuns } from "../src/core/homebench";
import { Act, bestWear, exportSave, importSave, item, JUNK_ROOM, loadSave, newSave, NO_HALL, power, type Save } from "../src/core/meta";
import { AT, copyKit, gunOf, newKit, plain, unsaved, weld, type Kit } from "../src/core/parts";
import { newPerson, PEOPLE_ROOM, TRADE_IDS, type TradeId } from "../src/core/people";
import { Rng } from "../src/core/rng";
import { applyResult, bank, configFor, pickOffer, rideHome, startRun, type Run } from "../src/core/route";
import { Sim } from "../src/core/sim";
import { moveSave } from "../server/move";
import { fakeZone } from "./meta_fake";
import { playLive, setup } from "./play_kit";

const NOW = Date.UTC(2026, 11, 28, 12), fresh = () => newSave(77, "Keeper");
/** one stop, with what happened to the kit in it */
function stop(run: Run, f: (k: Kit) => void = () => {}, over: Partial<ZoneResult> = {}) {
  const c = pickOffer(run, 0), k = copyKit(c.kit ?? newKit(c.weapons)); f(k);
  applyResult(run, { ...fakeZone(c), rescued: 0, kit: k, weapons: k.builds.map((b) => gunOf(b).id), ...over }); return c;
}
const change = (s: Save, name: string, ...args: (string | number)[]) => applyChange(s, NO_HALL, name, args, NOW);
const saw = () => ({ ...plain("sawcaster"), parts: ["spring" as const] });

describe("guns from the street", () => {
  it("go a whole ride, come home, get better on the bench and ride again", () => {
    let s = fresh(); const run = startRun(s, { mode: "line", now: NOW }); expect(run.kit!.builds.map((b) => b.own)).toEqual([1, 4]);
    stop(run, (k) => { k.guns.push(saw()); k.parts.push("saw", "battery"); }); stop(run); stop(run); expect(run.kit!.guns).toEqual([saw()]); stop(run); expect(run.over).toBe("cleared");
    const h = bank(s, run); expect(h.guns).toHaveLength(1); expect(h.guns[0]).toMatchObject({ name: "Tin Bouncing Sawcaster", isNew: true }); expect(h.junk).toEqual(["saw", "battery"]); expect(s.junk).toEqual(["saw", "battery"]); expect(h.lost).toEqual({ guns: [], junk: 0 });
    s = importSave(exportSave(s))!; const g = s.items.find((i) => i.found)!; expect(g).toMatchObject({ kind: "sawcaster", found: 1, weld: { b: null, parts: ["spring"] } }); expect(s.items).toHaveLength(9);
    s.scrap = 5000; const p0 = power(s); expect(change(s, "equip", g.id, "tool2")).toBe(""); expect(item(s, "tool2")!.id).toBe(g.id); expect(change(s, "levelItem", g.id, 5)).toBe(""); expect(power(s)).toBeGreaterThan(p0);
    expect(canWeldHome(s, g.id, { part: 0 }).why).toMatch(/no place/); g.tier = 1; const p1 = power(s), w = canWeldHome(s, g.id, { part: 0 }); expect(w).toMatchObject({ ok: true, name: "Copper Pinball Sawcaster" }); expect(w.gain).toBeGreaterThan(0); expect(change(s, "weldHome", g.id, "part:0")).toBe(""); expect(power(s) - p1).toBe(w.gain); expect(s.junk).toEqual(["battery"]);
    const again = startRun(s, { mode: "line", now: NOW }), c = configFor(again, again.offers[0]); expect(c.kit!.builds[1]).toMatchObject({ a: "sawcaster", b: null, parts: ["spring", "saw"], own: g.id }); expect(new Sim(c).result().kit!.builds[1].own).toBe(g.id);
    stop(again, (k) => { k.builds[1].parts.push("battery"); }); rideHome(again); const h2 = bank(s, again); expect(h2.guns).toHaveLength(1); expect(h2.guns[0].item.id).toBe(g.id); expect(h2.guns[0].isNew).toBe(false); expect(s.items.find((i) => i.id === g.id)!.weld!.parts).toEqual(["spring", "saw", "battery"]);
  });
  it("a fall or an early end costs only what was found since the last finished stop", () => {
    const s = fresh(); s.junk = ["glue"]; const run = startRun(s, { mode: "line", now: NOW }); stop(run, (k) => { k.guns.push(saw()); k.parts.push("saw"); k.builds[0].parts.push("nails"); });
    const live = JSON.parse(JSON.stringify(run)) as Run, c = pickOffer(live, 0), k = copyKit(c.kit!); expect(c.keeps).toBe(true); expect(unsaved(k, c.kit)).toEqual({ guns: [], parts: [] });
    k.guns.push(plain("thumper")); k.parts.push("saw", "battery"); k.builds[1].parts.push("spring"); expect(unsaved(k, c.kit).guns.map((b) => b.a)).toEqual(["crossbow", "thumper"]); expect(unsaved(k, c.kit).parts).toEqual(["saw", "battery"]);
    applyResult(live, { ...fakeZone(c), cleared: false, died: true, hp: 0, rescued: 1, kit: k, weapons: [] }); expect(live.over).toBe("down"); const h = bank(s, live);
    expect(h.lost).toEqual({ guns: ["Bouncing Crossbow", "Thumper"], junk: 2 }); expect(h.guns.map((g) => [g.name, g.isNew])).toEqual([["Tin Spiky Nailer", false], ["Tin Bouncing Sawcaster", true]]); expect(s.junk).toEqual(["glue", "saw"]); expect(h.people).toEqual([]); expect(item(s, "tool2")!.weld?.parts ?? []).toEqual([]);
  });
  it("a fall at the first stop takes everything found and nothing from home", () => {
    const s = fresh(), was = JSON.stringify(s.items), run = startRun(s, { mode: "line", now: NOW }); stop(run, (k) => { k.guns.push(saw()); k.parts.push("saw"); k.builds[0].parts.push("nails"); }, { cleared: false, died: true, hp: 0 }); const h = bank(s, run);
    expect(h.lost).toEqual({ guns: ["Spiky Nailer", "Bouncing Sawcaster"], junk: 1 }); expect(h.guns).toEqual([]); expect(JSON.stringify(s.items)).toBe(was); expect(s.junk).toEqual([]);
  });
  it("your own gun left in the street is at home when you get there", () => {
    const s = fresh(), run = startRun(s, { mode: "single", now: NOW }); stop(run, (k) => { k.builds[0] = saw(); }); const h = bank(s, run); expect(h.guns.map((g) => g.name)).toEqual(["Tin Bouncing Sawcaster"]); expect(item(s, "tool")).toMatchObject({ id: 1, kind: "nailer" });
  });
  it("two of your own welded on the way are one gun afterwards, and a found one goes into yours", () => {
    const s = fresh(), run = startRun(s, { mode: "single", now: NOW }); stop(run, (k) => { k.guns.push(saw()); expect(weld(k, "hand", null, AT.hand, AT.hand + 1).ok).toBe(true); }); s.items[3].lv = 7; const h = bank(s, run);
    expect(h.guns).toHaveLength(2); expect(s.items.find((i) => i.id === 4)).toBeUndefined(); expect(item(s, "tool")).toMatchObject({ id: 1, kind: "nailer", lv: 7, weld: { b: "crossbow" } }); expect(s.equipped.tool2).toBeNull();
    const t = fresh(), r2 = startRun(t, { mode: "single", now: NOW }); stop(r2, (k) => { k.guns.push(saw()); weld(k, "hand", null, 1, AT.spare); }); bank(t, r2); expect(t.items.find((i) => i.id === 4)).toMatchObject({ kind: "sawcaster", weld: { b: "crossbow", parts: ["spring"] } }); expect(t.items.filter((i) => i.found)).toEqual([]);
  });
  it("what happened at home in the meantime stands", () => {
    const s = fresh(), run = startRun(s, { mode: "single", now: NOW }); stop(run, (k) => { k.builds[0].parts.push("nails"); }); s.junk = ["petrol"]; expect(change(s, "weldHome", 1, "part:0")).toBe(""); const h = bank(s, run); expect(h.guns).toEqual([]); expect(item(s, "tool")!.weld!.parts).toEqual(["petrol"]);
  });
  it("a loaner in an empty hand goes back unless something was made of it", () => {
    const s = fresh(); s.equipped.tool2 = null; const run = startRun(s, { mode: "single", now: NOW }); expect(run.kit!.builds[1].own).toBe(0); stop(run); expect(bank(s, run).guns).toEqual([]);
    const r2 = startRun(s, { mode: "single", now: NOW }); stop(r2, (k) => { k.builds[1].parts.push("glue"); }); expect(bank(s, r2).guns).toHaveLength(1);
  });
  it("found guns come a little under your own, at the tier of the line", () => {
    const s = fresh(); s.lineOpen = 14; for (const i of s.items) { i.tier = 2; i.lv = 20; } const run = startRun(s, { mode: "single", level: 14, now: NOW }); stop(run, (k) => { k.guns.push(plain("thumper")); }); const g = bank(s, run).guns[0].item; expect(g.tier).toBe(2); expect(g.lv).toBeGreaterThanOrEqual(17); expect(g.lv).toBeLessThan(20);
  });
  it("a full box pays for the rest", () => { const s = fresh(); s.junk = Array(JUNK_ROOM - 1).fill("glue"); const run = startRun(s, { mode: "single", now: NOW }), base = fresh(), r0 = startRun(base, { mode: "single", now: NOW }); stop(run, (k) => { k.parts.push("saw", "saw", "saw"); }); stop(r0); const h = bank(s, run), h0 = bank(base, r0); expect(s.junk).toHaveLength(JUNK_ROOM); expect(h.scrap - h0.scrap).toBe(4); });
});

describe("equal gear", () => {
  it("nothing from home reaches it and nothing found there comes home", () => {
    const rich = fresh(); rich.items[0].weld = { b: "sawcaster", parts: ["saw", "saw"] }; rich.junk = ["saw"]; rich.people = [newPerson(new Rng(1, "p"), 1, 5, [])]; rich.crew = [1];
    for (const mode of ["daily", "weekly"] as const) {
      const a = startRun(rich, { mode, now: NOW }), b = startRun(fresh(), { mode, now: NOW }); expect(a.kit).toBeUndefined(); expect(a.crew).toBeUndefined(); expect(configFor(a, a.offers[0])).toEqual(configFor(b, b.offers[0]));
      const n = rich.items.length; for (let i = 0; i < a.stops; i++) stop(a, (k) => { k.guns = [saw()]; k.parts = ["saw"]; }); const h = bank(rich, a); expect(h.guns).toEqual([]); expect(h.junk).toEqual([]); expect(rich.items.length).toBe(n); expect(rich.junk).toEqual(["saw"]);
    }
  });
});

describe("the bench at home", () => {
  it("fits any gun in either hand, and trades places", () => {
    const s = fresh(); expect(change(s, "equip", 1, "tool2")).toBe(""); expect([item(s, "tool")!.id, item(s, "tool2")!.id]).toEqual([4, 1]); expect(item(s, "tool")!.slot).toBe("tool"); expect(change(s, "equip", 3, "tool")).not.toBe("");
    s.items.push({ id: 9, slot: "tool", tier: 1, lv: 9, refine: 0, set: "lamplit", kind: "burner", spent: 0 }, { id: 10, slot: "tool", tier: 1, lv: 8, refine: 0, set: "lamplit", kind: "burner", spent: 0 }); for (const w of bestWear(s)) expect(change(s, "equip", w.id, w.slot)).toBe(""); expect([s.equipped.tool, s.equipped.tool2].sort()).toEqual([10, 9].sort()); expect(bestWear(s)).toEqual([]);
  });
  it("joins two guns into the better of both, and takes junk off for scrap", () => {
    const s = fresh(); s.items.push({ id: 9, slot: "tool", tier: 1, lv: 12, refine: 0, set: "lamplit", kind: "sawcaster", spent: 40, weld: { b: null, parts: ["saw", "glue"] } }); s.junk = ["nails"]; s.nextItem = 10;
    expect(change(s, "weldHome", "part:0", 1)).toBe(""); expect(change(s, "weldHome", 1, 9)).toBe(""); const g = item(s, "tool")!; expect(g).toMatchObject({ id: 1, tier: 1, lv: 12, kind: "nailer", weld: { b: "sawcaster", parts: ["nails", "saw", "glue"] } }); expect(s.items.some((i) => i.id === 9)).toBe(false); expect(change(s, "weldHome", 1, 4)).toMatch(/already two guns/);
    s.scrap = 0; expect(change(s, "pry", 1, 1)).toMatch(/more scrap/); s.scrap = pryCost(g); expect(change(s, "pry", 1, 1)).toBe(""); expect(s.scrap).toBe(0); expect(s.junk).toEqual(["saw"]); expect(change(s, "pry", 1, 7)).not.toBe("");
    for (const bad of [["weldHome", "part:0", "part:0"], ["weldHome", 1, 1], ["weldHome", 999, 1], ["weldHome", 1, "part:9"], ["weldHome", 3, 1], ["weldHome", 1], ["weldHome", "x", "y"]] as const) { const c: Save = JSON.parse(JSON.stringify(s)); expect(change(c, bad[0], ...(bad.slice(1) as (string | number)[]))).not.toBe(""); expect(c).toEqual(s); }
  });
  it("is worth a little Power, and never strengthens the stats twice", () => {
    const s = fresh(), p = power(s), w: Save = JSON.parse(JSON.stringify(s)); w.items[0].weld = { b: "sawcaster", parts: ["saw", "spring", "saw"] }; expect(power(w)).toBeGreaterThan(p); expect(power(w)).toBeLessThan(p * 1.13);
    const a = startRun(s, { mode: "single", now: NOW }), b = startRun(w, { mode: "single", now: NOW }); expect({ ...b.stats, arms: undefined }).toEqual({ ...a.stats, arms: undefined }); expect(b.power).toBe(power(w));
  });
  it("tells what is new once, and clears out only what is worse", () => {
    const s = fresh(); s.scrap = 0; benchSeen(s); expect(benchNews(s)).toBe(0); s.junk.push("saw", "saw"); expect(benchNews(s)).toBe(2); s.scrap = 500; expect(benchNews(s)).toBe(4); expect(change(s, "benchSeen")).toBe(""); expect(benchNews(s)).toBe(0);
    s.items[0].lv = 9; s.items[0].weld = { b: "sawcaster", parts: [] }; const add = (id: number, kind: string, lv: number, weld?: Item["weld"]) => s.items.push({ id, slot: "tool", tier: 0, lv, refine: 0, set: "lamplit", kind, spent: 0, found: 1, ...(weld ? { weld } : {}) }); add(20, "nailer", 2); add(21, "nailer", 10); add(22, "sawcaster", 1, { b: "burner", parts: ["saw", "spring"] });
    expect(verdict(gunOf(buildOf(s.items.at(-1)!)), gunOf(buildOf(s.items[0]))).word).not.toBe("Worse"); expect(worseGuns(s).map((i) => i.id)).toEqual([20]); expect(change(s, "scrapWorse")).toBe(""); expect(s.items.map((i) => i.id)).not.toContain(20); expect(change(s, "scrapWorse")).not.toBe("");
  });
  it("scrapping a gun or moving its levels puts its junk back in the box", () => { const s = fresh(); s.items.push({ id: 9, slot: "tool", tier: 0, lv: 5, refine: 0, set: "lamplit", kind: "burner", spent: 0, weld: { b: null, parts: ["saw", "glue"] } }); expect(Act.move(s, 9, 1)).toBe(""); expect(s.junk).toEqual(["saw", "glue"]); expect(item(s, "tool")!.lv).toBe(5); });
});

describe("people", () => {
  const with1 = (trade: TradeId, lv = 5): Save => { const s = fresh(); s.people = [{ ...newPerson(new Rng(3, "p"), 1, 5, []), trade, lv }]; s.nextPerson = 2; s.crew = [1]; return s; };
  it("get on the tram, stay, ride along, get hurt and recover", () => {
    const s = fresh(), run = startRun(s, { mode: "line", now: NOW }); expect(run.crew).toBeUndefined(); stop(run, () => {}, { rescued: 2 }); stop(run, () => {}, { rescued: 2, cleared: false }); const h = bank(s, run); expect(h.people).toHaveLength(2); expect(s.people.map((p) => p.id)).toEqual([1, 2]); expect(s.people[0].trade).not.toBe(s.people[1].trade);
    expect(change(s, "mate", 9)).not.toBe(""); expect(change(s, "mate", 1)).toBe(""); const r2 = startRun(s, { mode: "line", now: NOW }); expect(pickOffer(r2, 0).crew!.map((m) => m.id)).toEqual([1]); r2.current = null; r2.picked = [];
    stop(r2); stop(r2, () => {}, { crewDown: [1] }); expect(configFor(r2, r2.offers[0]).crew).toBeUndefined(); rideHome(r2); const h2 = bank(s, r2); expect(h2.crew[0].person).toMatchObject({ id: 1, hurt: true, rides: 1, xp: 2 }); expect(change(s, "mate", 1)).toMatch(/hurt/);
    const r3 = startRun(s, { mode: "single", now: NOW }); expect(r3.crew).toBeUndefined(); stop(r3); bank(s, r3); expect(s.people[0].hurt).toBe(false); expect(startRun(s, { mode: "single", now: NOW }).crew![0].id).toBe(1);
    for (let i = 0; i < 12; i++) { const r = startRun(s, { mode: "single", now: NOW }); stop(r, () => {}, { rescued: 2 }); bank(s, r); } expect(s.people).toHaveLength(PEOPLE_ROOM); expect(new Set(s.people.map((p) => p.trade)).size).toBe(5); expect(s.people[0].lv).toBeGreaterThan(1); { const q = loadSave(JSON.stringify(s))!; expect([q.people, q.crew, q.nextPerson, q.junk, q.items]).toEqual([s.people, s.crew, s.nextPerson, s.junk, s.items]); }
  });
  const cfg = (trade: TradeId | null, seed = 5) => setup(seed, "power", [], { ringer: "mara", weapons: ["repeater", "crossbow"], ...(trade ? { crew: [{ id: 1, name: "Ada", look: "survivor_a", trade, lv: 5 }] } : {}) }, 4, "oldtown");
  it("follow, keep still streets asleep, and are found again by the record", () => {
    for (const t of TRADE_IDS) { const live = playLive(cfg(t), 1, 60, 60), again = playLive(cfg(t), 1, 60, 60); expect(live.hash).toBe(again.hash); expect(JSON.stringify(live.result)).toBe(JSON.stringify(again.result)); }
    const quiet = (t: TradeId | null, seed = 5) => { const s = new Sim(cfg(t, seed)); let near = 0; for (let i = 0; i < 360; i++) { s.step({ dir: 0, mag: i < 120 ? 1 : 0, b: 32, aim: 0, dist: 0, pick: 0 }); near = Math.max(near, s.crew[0] ? Math.hypot(s.crew[0].x - s.x, s.crew[0].y - s.y) : 0); } return { heard: s.noiseSum - s.takedowns * 2.5 /* a takedown rustles */, awake: s.foes.filter((f) => f.st === 3).length, near }; };
    // one street alone is luck: whoever wanders by may wake. Over four, company wakes no more than one extra each
    const S = [5, 6, 7, 8], a = S.map((n) => quiet(null, n)), woke = (l: { awake: number }[]) => l.reduce((x, y) => x + y.awake, 0); for (const t of TRADE_IDS) { const b = S.map((n) => quiet(t, n)); b.forEach((q, i) => { expect(q.heard).toBeCloseTo(a[i].heard, 6); expect(q.near).toBeLessThan(6); }); expect(woke(b), t).toBeLessThanOrEqual(woke(a) + 4); }
  });
  it("each trade does its own thing", () => {
    const at = (t: TradeId) => { const s = new Sim(cfg(t)); s.foes.length = 0; s.events.length = 0; return s; }, idle = { dir: 0, mag: 0 as const, b: 32, aim: 0, dist: 0, pick: 0 }, run = (s: Sim, secs: number, each = () => {}) => { const ev: string[] = []; for (let i = 0; i < secs * 30 && !s.over; i++) { each(); s.step(idle); ev.push(...s.ev.map((e) => e.t)); } return ev; };
    const med = at("medic"); med.hp = 40; run(med, 12, () => { med.foes.length = 0; }); expect(med.hp).toBeGreaterThan(43); expect(med.hp).toBeLessThan(55);
    const look = at("lookout"); run(look, 4); expect(look.spots.some((q) => q.k === "loot")).toBe(true);
    const gun = at("gunner"); (gun as any).addFoe("slab", gun.x + 5, gun.y, 3); gun.hp = gun.maxHp = 1e6; expect(run(gun, 8)).toContain("allyfire");
    const bell = at("bellhop"); bell.hp = bell.maxHp = 1e6; for (let i = 0; i < 8; i++) (bell as any).addFoe("drifter", bell.x + 3 + (i % 3) * 0.6, bell.y - 1 + i * 0.3, 3); expect(run(bell, 8)).toContain("matebell");
    const haul = at("hauler"); haul.kit.parts = Array(6).fill("saw"); for (let i = 0; i < 6; i++) haul.dropPart(haul.x, haul.y, "glue"); run(haul, 3, () => { haul.foes.length = 0; }); expect(haul.kit.sack!.parts).toEqual(["glue", "glue", "glue", "glue"]); expect(haul.kit.parts).toHaveLength(6);
    haul.crew[0].hp = 0; run(haul, 0.2); expect(haul.kit.sack).toBeUndefined(); expect(haul.picks.filter((q) => q.part === "glue").length).toBeGreaterThan(3); expect(haul.result().crewDown).toEqual([1]);
  });
  it("a hauler's load comes home", () => { const s = with1("hauler"), run = startRun(s, { mode: "single", now: NOW }); stop(run, (k) => { k.sack = { parts: ["glue"], guns: [saw()] }; }); const h = bank(s, run); expect(h.guns).toHaveLength(1); expect(s.junk).toEqual(["glue"]); });
});

describe("old saves and old rides", () => {
  it("load, and broken welds and people do no harm", () => {
    const o = JSON.parse(JSON.stringify(fresh())); for (const k of ["junk", "bench", "people", "crew", "nextPerson"]) delete o[k]; const s = loadSave(JSON.stringify(o))!; expect([s.junk, s.people, s.crew, s.nextPerson]).toEqual([[], [], [], 1]);
    o.items[0].weld = { b: "nothing", parts: ["saw", 7, "x", "saw", "saw", "saw"] }; o.items[2].weld = { b: null, parts: ["saw"] }; o.junk = ["saw", null, "zz"]; o.people = [null, { id: 1 }, { id: 2, trade: "medic", lv: 99 }]; o.mate = 1;
    const b = loadSave(JSON.stringify(o))!; expect(b.items[0].weld).toEqual({ b: null, parts: ["saw", "saw", "saw"] }); expect(b.items[2].weld).toBeUndefined(); expect(b.junk).toEqual(["saw"]); expect(b.people).toHaveLength(1); expect(b.people[0].lv).toBe(10); expect(b.crew).toEqual([]);
  });
  it("a ride saved half way before guns came home still pays, and never copies your own", () => {
    const s = fresh(), run = startRun(s, { mode: "single", now: NOW }); delete run.took; delete run.kit; stop(run, (k) => { k.guns.push(saw()); }); const h = bank(s, JSON.parse(JSON.stringify(run))); expect(h.guns.map((g) => g.name)).toEqual(["Tin Bouncing Sawcaster"]); expect(s.items.filter((i) => i.kind === "nailer" && i.found)).toEqual([]);
  });
  it("an honest save moves online whole", () => {
    const s = fresh(); s.created = NOW - 864e5; for (let i = 0; i < 6; i++) { const run = startRun(s, { mode: "line", now: NOW }); while (!run.over) stop(run, (k) => { if (run.stop === 0) { k.guns = [saw()]; k.parts = ["glue"]; } }, { rescued: 1 }); bank(s, run); } s.crew = [1]; expect(change(s, "weldHome", 1, "part:0")).toBe("");
    const m = moveSave(s, newSave(5, "New"), NOW)!; expect(m.trimmed).toBe(false); expect(m.save.items.filter((i) => i.weld).length).toBe(7); expect(m.save.junk).toEqual(s.junk); expect(m.save.people.map((p) => p.lv)).toEqual(s.people.map((p) => p.lv));
  });
});
