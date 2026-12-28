/** The ten Ringers: what each big move and trait does, who joins when, and the one free ride with the two that are sold. */
import { describe, expect, it } from "vitest";
import { B } from "../src/core/contract";
import { JOIN, RINGER_IDS, RINGERS, SOLD_RINGERS, type RingerId } from "../src/core/data";
import { applyChange } from "../src/core/boards";
import { Act, loadSave, newSave, NO_HALL, type Save } from "../src/core/meta";
import { NO_INPUT, replayZone } from "../src/core/replay";
import { canTry, EARNED, nextRider, PLAYS, sidesWon, wayTo } from "../src/core/ringers";
import { applyResult, bank, makeOffers, pickOffer, startRun, type Mode } from "../src/core/route";
import { Sim, St, type FoeE } from "../src/core/sim";
import { DECOYS, GRAVES, PUPS, TOLL, tollSecs, TRAIT } from "../src/core/tolls";
import { fakeZone } from "./meta_fake";
import { playLive, setup } from "./play_kit";

const NOW = Date.UTC(2026, 11, 28, 12);
/** an open street with nobody in it, on the busiest crossing */
const street = (ringer: RingerId, over = {}) => { const s = new Sim(setup(5, "power", [], { ringer, weapons: ["nailer", "crossbow"], gadget: "firebomb", ...over }, 8, "oldtown")); s.foes = []; s.haz = []; s.events = []; s.street.list = []; s.picks = []; s.allies = []; const g = s.zone.gathers[0]; const o = s.landing(g.x, g.y); s.x = s.px = o.x; s.y = s.py = o.y; s.hp = s.maxHp = 1e4; (s as any).hordeDue = 1e9; s.waveB = -1e9; s.xp = -1e5; return s; };
const put = (s: Sim, n: number, r: number, k: FoeE["k"] = "drifter", st = St.hunt) => Array.from({ length: n }, (_, i) => { const a = (i / n) * 6.283, o = s.landing(s.x + Math.cos(a) * r, s.y + Math.sin(a) * r); return s.addFoe(k, o.x, o.y, st)!; });
const run = (s: Sim, secs: number, seen: string[] = []) => { for (let i = 0; i < secs * 30 && !s.over; i++) { s.step({ ...NO_INPUT, b: B.hold, pick: s.draft ? 5 : 0 }); for (const e of s.ev) seen.push(e.t); } return seen; };
const ring = (s: Sim, dist = 0) => { s.step({ ...NO_INPUT }); s.toll = 1; s.step({ ...NO_INPUT, pick: 7, dist, b: B.hold }); return s.ev.map((e) => e.t); };

describe("big moves", () => {
  for (const id of RINGER_IDS) it(`${RINGERS[id].name}: ${PLAYS[id].big} goes off, does harm or hides, and ends`, () => {
    const s = street(id), fs = put(s, 24, 4), hp = fs.reduce((n, f) => n + f.hp, 0), first = ring(s); expect(first).toContain("toll"); expect(s.toll).toBeLessThan(1); expect(s.tollT > 0).toBe(tollSecs(id) > 0);
    const seen = run(s, 9); if (tollSecs(id)) expect(seen).toContain("tollend"); expect(s.graves.length + s.express.length + s.beam.length + s.decoys.length + s.stopT).toBe(0); expect(s.pups.length).toBe(id === "cass" ? 1 : 0);
    if (id !== "wren" && id !== "tilda") expect(fs.reduce((n, f) => n + Math.max(0, f.dead ? 0 : f.hp), 0)).toBeLessThan(hp * 0.8);
  });
  it("Express runs the way it is aimed", () => { const s = street("juno"), a = s.landing(s.x + 6, s.y), b = s.landing(s.x - 6, s.y), f = s.addFoe("drifter", a.x, a.y, St.sleep)!, g = s.addFoe("drifter", b.x, b.y, St.sleep)!; ring(s, 1); run(s, 2); expect(f.dead).toBe(true); expect(g.dead).toBe(false); });
  it("Open Ground swallows small ones and holds big ones", () => { const s = street("bram"), fs = put(s, 10, 3), big = put(s, 1, 3.4, "slab")[0], seen = [...ring(s), ...run(s, 1.5)]; expect(seen).toContain("swallow"); expect(fs.filter((f) => f.dead).length).toBeGreaterThan(2); expect(big.dead).toBe(false); });
  it("Stop the Clock: they stand still, blows wait, then land together", () => {
    const s = street("tilda"), fs = put(s, 8, 6); ring(s); const at = fs.map((f) => [f.x, f.y, f.hp]); s.hurtFoe(fs[0], 1e5, "shot", 0); s.hurtFoe(fs[1], 3, "shot", 0); s.hurtFoe(fs[1], 4, "shot", 0); run(s, 3.5);
    expect(fs.map((f) => [f.x, f.y, f.hp])).toEqual(at); expect(s.kills).toBe(0); const seen = run(s, 0.7); expect(seen).toContain("startclock"); expect(fs[0].dead).toBe(true); expect(fs[1].hp).toBeCloseTo(at[1][2] - 7 * TOLL.tilda.more, 3); expect(fs.every((f) => !f.held)).toBe(true);
  });
  it("Harbor Light blinds everyone it passes, twice round", () => { const s = street("hollis"); put(s, 12, 5); const seen = [...ring(s), ...run(s, 3.4)]; expect(seen.filter((t) => t === "blind").length).toBeGreaterThan(8); });
  it("Final Trick: Vesper is somewhere else, and three doubles draw them", () => { const s = street("vesper"), x = s.x, y = s.y; put(s, 14, 5); const first = ring(s); expect(first).toContain("vanish"); expect(Math.hypot(s.x - x, s.y - y)).toBeGreaterThan(2.5); expect(s.solid[s.cell(s.x, s.y)]).toBe(0); expect(s.decoys.length).toBe(3); expect(run(s, 3).filter((t) => t === "cards")).toHaveLength(3); });
  it("Everyone Out: twelve toys and Button", () => { const s = street("cass"); put(s, 10, 5); ring(s); expect(s.pups).toHaveLength(13); expect(run(s, 3)).toContain("bite"); });
});

describe("traits", () => {
  const dash = (s: Sim) => s.step({ ...NO_INPUT, b: B.dash | B.hold, mag: 2, dir: 0 });
  it("Juno: a near miss and a takedown ready the dash. Nobody else's is", () => {
    for (const id of ["juno", "mara"] as RingerId[]) { const s = street(id), f = put(s, 1, 2)[0]; dash(s); expect(s.dashCd).toBeGreaterThan(1); s.damage(5, f, "drifter"); expect(s.dashCd <= 0).toBe(id === "juno"); s.dashCd = 2; s.dashT = 0; s.iT = 0; f.st = St.idle; f.x = s.x + 0.8; f.y = s.y; run(s, 0.3); expect(f.dead).toBe(true); expect(s.dashCd <= 0).toBe(id === "juno"); }
    const s = street("juno"), f = put(s, 1, 2)[0]; dash(s); run(s, 0.6); const cd = s.dashCd; s.iT = 0.3; s.damage(5, f, "drifter"); expect(s.dashCd).toBe(cd); // only a dash counts
  });
  it("Bram hits harder up close, Hollis in the light", () => {
    const hit = (id: RingerId, r: number, lit = false) => { const s = street(id); s.lampsOn = s.lampsOn.map(() => false); const f = put(s, 1, r, "slab", St.lure)[0]; if (lit) s.fire(f.x, f.y + 1.5, 1, 5, 1); const hp = f.hp; s.hurtFoe(f, 10, "blast", null); return hp - f.hp; };
    expect(hit("bram", 2) / hit("mara", 2)).toBeCloseTo(1 + TRAIT.bram.hit); expect(hit("bram", 7)).toBeCloseTo(hit("mara", 7)); expect(hit("hollis", 5, true) / hit("mara", 5, true)).toBeCloseTo(1 + TRAIT.hollis.lit); expect(hit("hollis", 5)).toBeCloseTo(hit("mara", 5));
    expect(RINGERS.bram.trait).toContain(`${Math.round(TRAIT.bram.hit * 100)}%`); expect(RINGERS.hollis.trait).toContain(`${Math.round(TRAIT.hollis.lit * 100)}%`);
  });
  it("Bram carries at a run", () => { const v = (id: RingerId) => { const s = street(id); s.carry = true; const x = s.x, y = s.y; for (let i = 0; i < 12; i++) s.step({ ...NO_INPUT, mag: 2, dir: 0 }); return Math.hypot(s.x - x, s.y - y); }; expect(v("bram")).toBeGreaterThan(v("mara") * 1.15); });
  it("Tilda has one more gadget", () => { expect(street("tilda").gadgets).toBe(street("mara").gadgets + 1); });
  it("Vesper's dash leaves a double that draws and bursts", () => { const s = street("vesper"); put(s, 6, 5); dash(s); expect(s.decoys).toHaveLength(1); const seen = run(s, 2); expect(seen).toContain("cards"); expect(s.decoys).toHaveLength(0); });
  it("Button fetches scrap, but never a gun", () => { const s = street("cass"), o = s.landing(s.x + 5, s.y), g = s.landing(s.x, s.y + 5); s.picks = [{ id: 9001, k: "scrap", x: o.x, y: o.y, n: 3, t: 1 }, { id: 9002, k: "gun", x: g.x, y: g.y, n: 1, t: 1, gun: { a: "nailer", b: null, parts: [] } }]; const seen = run(s, 5); expect(seen).toContain("fetch"); expect(s.scrap).toBeGreaterThan(2); expect(s.picks.some((q) => q.k === "gun")).toBe(true); });
});

describe("whole rides", () => {
  it("replay the same with every Ringer, and nothing piles up", () => {
    for (const [i, ringer] of RINGER_IDS.entries()) { const c = setup(40 + i, "gather", [], { ringer, weapons: ["scattergun", "nailer"] }, 9), a = playLive(c, 1, Infinity, 110), b = replayZone(c, a.inputs); expect(b).toEqual(a.result); }
  }, 120000);
  it("lists stay short under constant use", () => { for (const id of ["cass", "vesper", "bram"] as RingerId[]) { const s = street(id); put(s, 30, 6); for (let i = 0; i < 300; i++) { s.toll = 1; s.tollT = 0; s.dashCd = 0; s.step({ ...NO_INPUT, b: i % 2 ? B.dash : B.hold, pick: s.draft ? 5 : i % 2 ? 0 : 7, mag: 2, dir: i % 64 }); expect(s.pups.length).toBeLessThanOrEqual(PUPS); expect(s.decoys.length).toBeLessThanOrEqual(DECOYS); expect(s.graves.length).toBeLessThanOrEqual(GRAVES); expect(s.attrs.length).toBeLessThan(40); } } });
});

describe("who joins", () => {
  const ride = (s: Save, mode: Mode = "line", o = {}, zones = 4, extra = {}) => { const r = startRun(s, { mode, now: NOW, ...o }); while (!r.over && zones-- > 0) applyResult(r, { ...fakeZone(pickOffer(r, 0)), ...extra }); if (!r.over) r.over = "home"; return { r, h: bank(s, r) }; };
  it("eight are earned and two are sold", () => { expect(EARNED).toHaveLength(8); expect(SOLD_RINGERS).toEqual(["vesper", "cass"]); });
  it("lines bring theirs when the line opens", () => { const s = newSave(1, "a"); s.lineOpen = 13; const { h } = ride(s, "line", { level: 13 }); expect(s.lineOpen).toBe(14); expect(s.ringersOwned).toContain("juno"); expect(h.opened).toContain("Juno joins the depot"); });
  it("Bram comes at fifteen people, Tilda after twelve side rides", () => {
    const s = newSave(1, "a"); s.rescued = 13; let h = ride(s, "single", {}, 1, { rescued: 1 }).h; expect(wayTo(s, "bram").now).toBe("14 of 15 people home"); expect(h.opened.join()).not.toContain("Bram"); h = ride(s, "single", {}, 1, { rescued: 1 }).h; expect(h.opened).toContain("Bram joins the depot"); expect(Act.ringer(s, "bram")).toBe("");
    const t = newSave(2, "b"); t.lineOpen = 10; t.modes.best.junk = { score: 1, secs: 1, tries: 20, wins: 11 }; expect(Act.ringer(t, "tilda")).toBe("Joins after 12 side rides won"); h = ride(t, "watch", {}, 1).h; expect(sidesWon(t)).toBe(12); expect(h.opened).toContain("Tilda joins the depot");
  });
  it("old saves get everyone they have already earned, keep who they had, and never one that is sold", () => {
    const s = newSave(1, "a") as any; s.lineOpen = 31; s.ringersOwned = ["mara", "wren"]; s.rescued = 3; s.nextPerson = 16; delete s.modes; delete s.tried; delete s.trial; let l = loadSave(JSON.stringify(s))!; expect(l.ringersOwned).toEqual(["mara", "wren", "odell", "ash", "juno", "bram", "hollis"]);
    s.modes = { best: { quiet: { score: 1, secs: 9, tries: 12, wins: 7 }, junk: { score: 1, secs: 9, tries: 12, wins: 5 } } }; s.ringersOwned.push("vesper"); s.ringer = "vesper"; l = loadSave(JSON.stringify(s))!; expect(l.ringersOwned).toContain("tilda"); expect(l.ringersOwned).toContain("vesper"); expect(l.ringersOwned).not.toContain("cass"); expect(l.ringer).toBe("vesper"); expect(startRun(l, { mode: "night", now: NOW }).ringer).toBe("vesper");
    s.ringersOwned = ["mara"]; s.lineOpen = 1; s.ringer = "cass"; expect(loadSave(JSON.stringify(s))!.ringer).toBe("mara");
  });
  it("one free ride with each of the two, on a line ride, and then no more", () => {
    const s = newSave(1, "a"); s.lineOpen = 5; expect(Act.ringer(s, "vesper")).toBe("Not on sale yet"); expect(applyChange(s, NO_HALL, "trial", ["ash"])).not.toBe(""); expect(applyChange(s, NO_HALL, "trial", ["vesper"])).toBe(""); expect(nextRider(s)).toBe("vesper");
    for (const mode of ["single", "daily", "weekly", "night", "deep"] as Mode[]) expect(startRun(s, { mode, now: NOW }).trial).toBeUndefined();
    const { r, h } = ride(s, "line", { level: 5 }); expect(r.ringer).toBe("vesper"); expect(r.board).toBeNull(); expect(h.items.length).toBeGreaterThan(0); expect(s.lineOpen).toBe(6); expect(s.ringer).toBe("mara"); expect(s.trial).toBeNull(); expect(canTry(s, "vesper")).toBe(false); expect(applyChange(s, NO_HALL, "trial", ["vesper"])).toBe("That free ride is used"); expect(canTry(s, "cass")).toBe(true); expect(s.ringersOwned).not.toContain("vesper"); expect(h.opened.join()).not.toMatch(/Vesper|Cass/);
    expect(loadSave(JSON.stringify(s))!.tried).toEqual(["vesper"]);
  });
  it("on the equal boards everyone rides as the same one, owned or not", () => { const a = newSave(1, "a"), b = newSave(2, "b"); b.ringersOwned = [...RINGER_IDS]; b.ringer = "cass"; const met = new Set<string>(); for (let d = 0; d < 60; d++) { const x = startRun(a, { mode: "daily", now: NOW + d * 864e5 }), y = startRun(b, { mode: "daily", now: NOW + d * 864e5 }); expect(x.ringer).toBe(y.ringer); met.add(x.ringer); } expect(met.size).toBe(10); void makeOffers; });
  it("every way in has words", () => { const s = newSave(1, "a"); for (const id of RINGER_IDS) { const w = wayTo(s, id); expect(w.text.length).toBeGreaterThan(5); expect("cents" in JOIN[id]).toBe(w.cents !== undefined); expect([RINGERS[id].line, RINGERS[id].trait, ...Object.values(PLAYS[id])].join(" ")).not.toMatch(/\b(he|she|his|her|hers|him)\b/i); } });
});
