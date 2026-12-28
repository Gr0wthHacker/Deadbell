/** The books balance: whatever a player owns or could pick up goes somewhere, and every time it goes there is a word for it. In the street, at the tram, at home and in a save. */
import { describe, expect, it } from "vitest";
import { applyChange } from "../src/core/boards";
import { B, type Input } from "../src/core/contract";
import { buildOf } from "../src/core/gear";
import { canWeldHome } from "../src/core/homebench";
import { exportSave, importSave, JUNK_ROOM, loadSave, newSave, NO_HALL, type Save } from "../src/core/meta";
import { AT, copyKit, gunOf, junkIn, newKit, plain, tryWeld, unsaved, weld, type Build, type Kit, type PartId } from "../src/core/parts";
import { newPerson, PEOPLE_ROOM } from "../src/core/people";
import { NO_INPUT, Recorder, replayZone } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { applyResult, bank, pickOffer, startRun, type Run } from "../src/core/route";
import { Sim, type Good, type Pick } from "../src/core/sim";
import type { ZoneConfig, ZoneResult } from "../src/core/contract";
import { audit, books, play, ride, walled, Wild, type Loss } from "../tools/ledger";
import { fakeZone } from "./meta_fake";
import { setup } from "./play_kit";

const NOW = Date.UTC(2026, 11, 28, 12), act = (pick: number, aim = 0, dist = 0): Input => ({ ...NO_INPUT, pick, aim, dist }), six = Array<PartId>(6).fill("saw");
const calm = (s: Sim, n = 1, inp: Input = NO_INPUT) => { const ev: { t: string; k?: string; n?: number }[] = []; for (let i = 0; i < n && !s.over; i++) { s.foes.length = 0; s.step(i ? NO_INPUT : inp); ev.push(...s.ev.map((e) => ({ ...e }))); } return ev; };
/** a quiet street with this in hand and in the bag */
const street = (k: Partial<Kit> = {}, over: Partial<ZoneConfig> = {}, line = 3) => { const s = new Sim(setup(77, "power", [], { gadget: "firebomb", bell: "hand", ...over }, line)); (s as any).events = []; s.street.list.length = 0; calm(s, 5); s.picks.length = 0; Object.assign(s.kit, copyKit({ ...newKit(["nailer", "crossbow"]), ...k })); s.sync(); s.ammo = s.guns.map((g) => g.mag); return s; };
const lay = (s: Sim, q: Partial<Pick>) => { const p: Pick = { id: s.nid++, k: q.gun ? "gun" : q.part ? "part" : "scrap", x: s.x, y: s.y, n: 1, t: 1, ...q }; s.picks.push(p); return p; };
const bench = (s: Sim) => calm(s, 1, act(7, 1)), bag = (s: Sim) => calm(s, 1, act(7, 1, 1));
/** at the stop with the tram in: the next step takes it */
const atTram = (s: Sim) => { s.exitOpen = s.jobDone = true; s.x = s.px = s.zone.exit.x; s.y = s.py = s.zone.exit.y; s.tramHere = true; s.tramAt = s.t; s.leaveAt = s.t + 17; };
const lots = { heal: 12, refill: 10, toll: 18 } as const, table = (s: Sim, ...kinds: (keyof typeof lots)[]) => { s.trader = { x: s.x, y: s.y, p: 0, used: false, away: true, goods: [] }; s.deal = kinds.map((kind): Good => ({ kind, cost: lots[kind], name: "", line: "", sold: false })); };

describe("on the bench", () => {
  it("a new piece on a bell or a gadget gives the old one back", () => {
    for (const [at, key] of [[AT.bell, "bell"], [AT.gadget, "gadget"]] as const) { const s = street({ parts: ["dice", "nails"] }); bench(s); calm(s, 1, act(1, at, AT.part)); expect(s.kit[key]).toBe("dice"); expect(tryWeld(s.kit, "hand", "firebomb", at, AT.part).back).toEqual(["dice"]); calm(s, 1, act(1, at, AT.part)); expect(s.kit[key]).toBe("nails"); expect(s.kit.parts).toEqual(["dice"]); }
  });
  it("two guns with more junk than the new one holds give back the rest, on the ground when the bag is full", () => {
    const two = (): Build[] => [{ ...plain("nailer"), parts: ["saw", "dice"] }, { ...plain("crossbow"), parts: ["spring", "soap"] }];
    const s = street({ builds: two() }); expect(tryWeld(s.kit, "hand", null, 1, 0).back).toEqual(["spring", "soap"]); bench(s); calm(s, 1, act(1, 0, 1)); expect(s.kit.builds[0].parts).toEqual(["saw", "dice"]); expect(s.kit.parts).toEqual(["spring", "soap"]);
    const t = street({ builds: two(), parts: [...six].slice(1) }); bench(t); calm(t, 1, act(1, 0, 1)); expect(t.kit.parts).toHaveLength(6); expect(t.picks.map((q) => q.part)).toEqual(["soap"]);
  });
  it("a gun of your own taken apart goes home with what was welded to it", () => {
    for (const from of ["bench", "bag"]) { const s = street({ guns: [{ ...plain("burner"), own: 9, parts: ["dice"] }] }); if (from === "bench") bench(s); else bag(s); const ev = calm(s, 1, act(3, AT.spare)); expect(ev.map((e) => e.t)).toContain("senthome"); expect(s.kit.guns).toEqual([]); expect(s.kit.sent).toEqual([{ ...plain("burner"), own: 9, parts: ["dice"] }]); expect(copyKit(s.kit).sent).toEqual(s.kit.sent); }
  });
});
describe("off the ground", () => {
  it("a hauler takes the gun of a pair and the other one is shut, not both", () => {
    const s = street({ guns: [plain("burner"), plain("thumper")] }); s.crew = [{ pid: 1, id: 999, k: "survivor_a", x: s.x, y: s.y, px: s.x, py: s.y, face: 0, hp: 90, max: 90, found: true, safe: false, dead: false, cd: 3, sp: 0, hurtT: 9, mate: "hauler", lv: 1, name: "Ada" }]; s.kit.sack = { parts: [], guns: [] };
    lay(s, { gun: plain("repeater"), two: 500 }); lay(s, { part: "dice", two: 500, x: s.x + 1.7 }); calm(s, 2); const ev = calm(s, 1, act(7, 255)); expect(s.kit.sack.guns).toHaveLength(1); expect(s.picks).toEqual([]); expect(ev.map((e) => e.t)).toEqual(expect.arrayContaining(["shut", "stowed"]));
  });
  it("two guns on the ground can't trade places in the bag, and nothing breaks", () => {
    const s = street(); lay(s, { gun: plain("repeater"), two: 7 }); lay(s, { gun: plain("burner"), two: 7, x: s.x + 1 }); lay(s, { gun: plain("thumper"), x: s.x - 1 }); calm(s, 2); bag(s); for (const [a, b] of [[12, 13], [13, 12], [12, 14], [14, 13]]) calm(s, 1, act(1, a, b)); expect(s.picks.map((q) => q.gun!.a)).toEqual(["repeater", "burner", "thumper"]);
  });
  it("one of two that has no room to lie in the open lies where it can be reached", () => { const s = street(), f = s.playerField; let c = -1; for (let i = 0; i < f.length && c < 0; i++) if (f[i] === 65535 && i % s.w > 3 && i % s.w < s.w - 4 && Math.floor(i / s.w) > 3 && Math.floor(i / s.w) < s.h - 4) c = i; s.either((c % s.w) + 0.5, Math.floor(c / s.w) + 0.5, { part: "dice" }, { part: "saw" }); expect(s.picks.length).toBeGreaterThan(0); expect(walled(s)).toEqual([]); });
});
describe("a choice or a trade with a full bag", () => {
  const full = () => ({ guns: [plain("burner"), plain("thumper")] });
  it("says which gun was put down", () => { const s = street(full()); s.draft = [{ kind: "weapon", id: "repeater" }]; const ev = calm(s, 1, act(1)); expect(ev.find((e) => e.t === "leftgun")?.k).toBe(gunOf(plain("nailer")).name); expect(s.kit.builds[0].a).toBe("repeater"); expect(s.picks.map((q) => q.gun?.a)).toEqual(["nailer"]); });
  it("gives a hauler the gun first", () => { const s = street(full()); s.crew = [{ pid: 1, id: 999, k: "survivor_a", x: s.x, y: s.y, px: s.x, py: s.y, face: 0, hp: 90, max: 90, found: true, safe: false, dead: false, cd: 3, sp: 0, hurtT: 9, mate: "hauler", lv: 1, name: "Ada" }]; s.kit.sack = { parts: [], guns: [] }; s.draft = [{ kind: "weapon", id: "repeater" }]; const ev = calm(s, 1, act(1)); expect(ev.map((e) => e.t)).toContain("stowed"); expect(s.kit.builds.map((b) => b.a)).toEqual(["nailer", "crossbow"]); expect(s.kit.sack!.guns.map((b) => b.a)).toEqual(["repeater"]); });
  it("offers no gun on the step of the tram, where the old one would stay behind", () => {
    let seen = 0; for (let k = 0; k < 60; k++) for (const tram of [false, true]) { const s = street(full(), { pool: ["repeater", "sawcaster"] }); s.rng = new Rng(k, "draft"); s.tramHere = tram; (s as any).offer(); const gun = s.draft!.some((o) => o.kind === "weapon"); if (tram) expect(gun).toBe(false); else seen += +gun; } expect(seen).toBeGreaterThan(3);
  });
  it("a gun from a choice holds as much junk as one off the street", () => { const s = street({}, {}, 20); s.draft = [{ kind: "weapon", id: "repeater" }]; calm(s, 1, act(1)); expect(s.kit.guns[0].slots).toBe(3); });
  it("nobody pays for what does nothing", () => {
    const s = street(); s.scrap = 90; s.hp = s.maxHp; s.toll = 1; s.bellCharges = s.bellMax(); table(s, "heal", "refill", "toll"); for (const k of [1, 2, 3]) expect(calm(s, 1, act(k)).map((e) => e.t)).toContain("noneed"); expect(s.scrap).toBe(90); s.hp = 5; s.toll = 0; s.bellCharges = 0; for (const k of [1, 2, 3]) calm(s, 1, act(k)); expect(s.scrap).toBe(90 - 40);
    const t = street({}, { gadget: "medkit" }), had = t.gadgets; t.hp = t.maxHp; expect(calm(t, 1, { ...NO_INPUT, b: B.gadget }).map((e) => e.t)).toContain("noneed"); expect(t.gadgets).toBe(had);
  });
});
describe("when the tram takes you", () => {
  it("what was on its way into your hands comes along, and what was put down stays", () => {
    const s = street({ parts: ["saw"] }); atTram(s); lay(s, { x: s.x + 2, n: 7, t: 0 }); lay(s, { k: "bronze", x: s.x + 2, n: 2, t: 0 }); lay(s, { part: "dice", x: s.x - 2, t: 0 }); lay(s, { part: "soap", x: s.x - 1, t: 1, left: true }); lay(s, { gun: plain("burner") }); lay(s, { x: s.x + 9, n: 50 }); calm(s); expect(s.over).toBe("cleared"); const r = s.result(); expect([r.scrap, r.bronze]).toEqual([7, 2]); expect(r.kit!.parts).toEqual(["saw", "dice"]); expect(r.kit!.guns).toEqual([]);
    const t = street({ parts: [...six] }); atTram(t); lay(t, { part: "dice", x: t.x + 1, t: 0 }); calm(t); expect(t.result().kit!.parts).toEqual(six);
  });
  it("your own gun left in the street is sent after you, welds and all", () => { const s = street(); atTram(s); lay(s, { gun: { ...plain("burner"), own: 4, parts: ["dice"] } }); lay(s, { gun: { ...plain("thumper"), own: 0 } }); calm(s); expect(s.result().kit!.sent).toEqual([{ ...plain("burner"), own: 4, parts: ["dice"] }]); });
  it("a level reached in that moment waits for the next stop", () => { const s = street(); s.over = "cleared"; const lv = s.level; s.addXp(5000); expect(s.level).toBe(lv); expect(s.result().xp).toBeGreaterThanOrEqual(5000); });
});
describe("a side ride", () => {
  const side = (m: "watch" | "bosses" | "junk", line = 12) => { const c = setup(9, m === "watch" ? "hold" : m === "bosses" ? "boss" : "endless", [], {}, line); c.spec.play = m; return new Sim(c); };
  it("that is won can't be lost in its last second", () => { const s = side("junk"); s.md!.out = 1; s.damage(1e6, null, "boom"); expect(s.hp).toBeGreaterThan(0); for (let i = 0; i < 60 && !s.over; i++) s.step(NO_INPUT); expect(s.over).toBe("cleared"); });
  it("keeps everything that was not built on a night watch", () => { const s = side("watch"), w = s.md!.watch!; let n = w.tray.length; for (let k = 1; k < 5; k++) { w.st = "fight"; w.wave = k - 1; w.sent = 3; w.t = 14; w.n = 0; w.ids = []; w.hp = 100; s.foes.length = 0; s.step(NO_INPUT); expect(w.tray.length).toBeGreaterThan(n); n = w.tray.length; expect(s.gadgets).toBe(n); } expect(n).toBeGreaterThan(12);
    s.gadgets += 2; s.step(NO_INPUT); expect(w.tray.length).toBe(n + 2); });
  it("never offers what it would take away again", () => { const s = side("bosses"); for (let k = 0; k < 80; k++) { s.draft = null; (s as any).offer(); expect(s.draft!.some((o: { id: string }) => o.id === "spares")).toBe(false); } });
});

// ------------------------------------------------------------------ home
function stop(run: Run, f: (k: Kit) => void = () => {}, over: Partial<ZoneResult> = {}) { const c = pickOffer(run, 0), k = copyKit(c.kit!); f(k); applyResult(run, { ...fakeZone(c), rescued: 0, kit: k, weapons: k.builds.map((b) => gunOf(b).id), ...over }); }
const fresh = () => newSave(77, "Keeper"), single = (s: Save) => startRun(s, { mode: "single", now: NOW }), change = (s: Save, name: string, ...args: (string | number)[]) => applyChange(s, NO_HALL, name, args, NOW);
describe("coming home", () => {
  it("brings the junk on the bell and the gadget, and a gun that was sent ahead", () => {
    const s = fresh(), run = single(s); stop(run, (k) => { k.bell = "dice"; k.gadget = "soap"; k.parts.push("saw"); const b = k.builds.pop()!; b.parts.push("nails"); k.sent = [b]; }); const h = bank(s, run); expect([...s.junk].sort()).toEqual(["dice", "saw", "soap"]); expect(h.junk).toHaveLength(3); expect(buildOf(s.items.find((i) => i.id === 4)!).parts).toEqual(["nails"]);
    expect(unsaved({ ...newKit([]), bell: "dice" }, newKit([])).parts).toEqual(["dice"]);
  });
  it("keeps what the ride put on a gun that was changed or scrapped at home meanwhile", () => {
    const s = fresh(), run = single(s); stop(run, (k) => { k.builds[0].parts.push("dice"); weld(Object.assign(k, { guns: [plain("thumper")] }), "hand", null, 1, AT.spare); }); s.items.find((i) => i.id === 1)!.weld = { b: null, parts: ["soap"] }; s.items = s.items.filter((i) => i.id !== 4); s.equipped.tool2 = null;
    const h = bank(s, run); expect(s.junk).toEqual(["dice"]); expect(buildOf(s.items.find((i) => i.id === 1)!).parts).toEqual(["soap"]); expect(h.guns.map((g) => g.item.kind)).toEqual(["thumper"]); expect(s.items.some((i) => i.kind === "thumper" && i.found)).toBe(true);
    const t = fresh(); t.items[0].weld = { b: null, parts: ["dice"] }; const r2 = single(t); stop(r2, (k) => { k.parts.push(k.builds[0].parts.pop()!); }); t.items[0].weld!.parts = ["dice", "soap"]; bank(t, r2); expect(t.junk).toEqual([]); // pried off on the ride, still on it at home: never two of it
  });
  it("counts the junk that was sold and the people who found no bed", () => {
    const s = fresh(); s.junk = Array(JUNK_ROOM - 1).fill("saw"); const g = new Rng(1, "p"); while (s.people.length < PEOPLE_ROOM - 1) s.people.push(newPerson(g, s.nextPerson++, 1, s.people)); const run = single(s); stop(run, (k) => k.parts.push("dice", "soap", "nails"), { rescued: 3 }); const h = bank(s, run); expect(h.sold).toBe(2); expect(h.people).toHaveLength(1); expect(h.noBed).toBe(2); expect(s.junk).toHaveLength(JUNK_ROOM);
  });
  it("moves padding along with the levels, and says what a new gun has no place for", () => {
    const s = fresh(); s.items.push({ id: 50, slot: "coat", tier: 1, lv: 1, refine: 0, set: "lamplit", kind: "", spent: 0 }); s.items.find((i) => i.id === 3)!.pad = true; expect(change(s, "move", 3, 50)).toBe(""); expect(s.items.find((i) => i.id === 50)!.pad).toBe(true);
    const t = fresh(), a = t.items[0], b = t.items[3]; a.weld = { b: null, parts: ["saw"] }; a.tier = b.tier = 1; a.weld.parts.push("dice"); b.weld = { b: null, parts: ["soap", "nails"] }; expect(canWeldHome(t, 1, 4).back).toEqual(["nails"]); change(t, "weldHome", 1, 4); expect(t.junk).toEqual(["nails"]);
  });
});

describe("a save", () => {
  const rich = (): Save => { const s = fresh(), run = single(s); stop(run, (k) => { k.parts.push("saw", "dice"); k.guns.push({ ...plain("thumper"), parts: ["nails"] }); }); bank(s, run); s.people.push(newPerson(new Rng(3, "p"), 1, 4, [])); s.nextPerson = 2; s.crew = [1]; s.lineOpen = 12; s.scrap = 900; return s; };
  it("reads back as it was written", () => { const s = loadSave(JSON.stringify(rich()))!; expect(JSON.parse(JSON.stringify(importSave(exportSave(s))))).toEqual(JSON.parse(JSON.stringify(s))); });
  it("with any field missing still loads, rides, and keeps its guns and junk", () => {
    const o = JSON.parse(JSON.stringify(rich())); for (const k of Object.keys(o)) { if (["v", "id"].includes(k)) continue; const c = { ...o }; delete c[k]; const s = loadSave(JSON.stringify(c)); expect(s, k).not.toBeNull(); if (k !== "items") expect(s!.items, k).toHaveLength(o.items.length); if (k !== "junk") expect(s!.junk, k).toEqual(o.junk); if (k !== "people") expect(s!.people, k).toHaveLength(1); const r = single(s!); expect(r.offers.length, k).toBeGreaterThan(0); expect(JSON.stringify(s), k).not.toContain("null,null"); }
    for (const v of [1, 2]) { const c = { ...o, v }; for (const k of ["junk", "people", "book", "land", "shop", "modes", "bench", "mate", "nextPerson", "ranked", "lineMarks", "told"]) delete c[k]; const s = loadSave(JSON.stringify(c))!; expect(s.items.length).toBe(o.items.length); expect(startRun(s, { mode: "line", now: NOW }).kit!.builds).toHaveLength(2); }
  });
  it("of a ride between stops goes on the same", () => { const s = rich(), run = startRun(s, { mode: "line", now: NOW }); stop(run, (k) => { k.parts.push("saw"); k.bell = "dice"; k.sent = [{ ...plain("burner"), own: 9 }]; k.sack = { parts: ["soap"], guns: [plain("whip")] }; }); const back = JSON.parse(JSON.stringify(run)) as Run; expect(pickOffer(back, 0)).toEqual(pickOffer(run, 0)); expect(junkIn(back.kit!).sort()).toEqual(["dice", "saw", "soap"]); });
});

describe("the ledger", () => {
  it("sees a loss that nobody spoke of", () => { const s = street({ parts: ["dice"], guns: [plain("burner")] }), a = books(s); s.ev.length = 0; s.kit.parts.pop(); expect(audit(s, a, books(s))[0]).toMatch(/^junk/); s.kit.guns.pop(); expect(audit(s, a, books(s))[0]).toMatch(/^gun/); });
  it("balances through whole stops while anything at all is pressed, and plays back", () => {
    const loss: Loss[] = [], say = (l: Loss) => { loss.push(l); }; for (const [seed, job, line] of [[5, "power", 9], [12, "boss", 16], [21, "gather", 4]] as const) { const cfg = setup(seed, job, [], { kit: { builds: [plain("repeater"), { ...plain("nailer"), own: 7 }], bell: "saw", gadget: null, parts: ["dice", "soap", "nails", "spring"], guns: [plain("burner")] }, stats: { ...setup(1, "power", []).stats, dmg: 6, hp: 6 } }, line), s = new Sim(cfg), w = new Wild(seed, 0.25), r = new Recorder(); play(s, { input: (q) => { const i = w.input(q); r.add(i); return i; } }, `${job} ${line}`, say, false, 100); if (s.over) expect(replayZone(cfg, r.text())).toEqual(s.result()); }
    expect(loss.filter((l) => !l.what.startsWith("never ends"))).toEqual([]);
  }, 60000);
  it("balances from the first stop to the rack at home", () => { const loss: Loss[] = []; ride("single", 6, 1, true, (l) => { loss.push(l); }, 200); expect(loss.filter((l) => !l.what.startsWith("never ends"))).toEqual([]); }, 60000);
});
