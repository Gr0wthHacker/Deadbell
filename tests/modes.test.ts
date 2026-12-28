import { describe, expect, it } from "vitest";
import { Bot, GHOST, HUMANS, HumanBot } from "../src/core/bot";
import { bank, applyResult, pickOffer, startRun, dayKey, type Mode } from "../src/core/route";
import { FULL, fullLeft, MODE_IDS, MODES, modesOf, needsOf, offerMode, putAway, readModes, type ModeId } from "../src/core/modes";
import { newSave, loadSave, recommendedPower, type Save } from "../src/core/meta";
import { applyChange } from "../src/core/boards";
import { NO_HALL } from "../src/core/meta";
import { Sim } from "../src/core/sim";
import { B, type ZoneResult } from "../src/core/contract";

const NOW = Date.UTC(2026, 11, 28, 12);
const save = (line: number, id = 5): Save => { const s = newSave(id, "Test"); s.lineOpen = line; s.stats.runs = 10; return s; };
const zone = (m: ModeId, line = 10, runs = 10) => { const s = save(line); s.stats.runs = runs; const r = startRun(s, { mode: m, now: NOW }); return { s, r, sim: new Sim(pickOffer(r, 0)) }; };
/** a result as the street would give it */
const fake = (sim: Sim, cleared: boolean, goal: number): ZoneResult => ({ ...sim.result(), cleared, died: !cleared, goal: cleared ? 1 : goal, score: 1000, seconds: 120 });
const play = (m: ModeId, cleared: boolean, goal = 0.5, s = save(10), now = NOW) => { const r = startRun(s, { mode: m, now }), sim = new Sim(pickOffer(r, 0)); applyResult(r, fake(sim, cleared, goal)); return { s, h: bank(s, r) }; };

describe("side rides", () => {
  it("each one ends by itself, can be won and lost, and plays back the same", () => {
    for (const m of MODE_IDS) {
      const { sim } = zone(m), b = m === "quiet" ? new Bot(GHOST, 3) : new HumanBot(HUMANS.good, 3), rec: any[] = []; while (!sim.over && sim.t < 420) { const i = { ...b.input(sim) }; rec.push(i); sim.step(i); }
      expect(sim.over, m).not.toBe(""); const again = zone(m).sim; for (const i of rec) again.step(i); expect(again.hash(), m).toBe(sim.hash()); expect(again.result().goal).toBe(sim.result().goal);
      const idle = zone(m).sim; while (!idle.over && idle.t < 700) idle.step({ dir: 0, mag: 0, b: B.hold, aim: 0, dist: 0, pick: idle.held ? 5 : 0 }); if (m !== "bosses" && m !== "quiet") expect(idle.over, m + " idle").toBe("down");
    }
  }, 240000);
  it("a quiet round has no guns, and a junk run starts from a bare nailer and gives your own guns back", () => {
    const q = zone("quiet").sim; for (let i = 0; i < 120; i++) q.step({ dir: 0, mag: 0, b: B.fire, aim: 0, dist: 40, pick: 0 }); expect(q.shots.length).toBe(0);
    const j = zone("junk").sim; expect(j.weapons).toEqual(["nailer"]); expect(j.kit.builds[0].parts.length).toBe(0); const r = j.result(); expect(r.weapons).toEqual(j.cfg.weapons); expect(r.kit).toEqual(j.cfg.kit);
    j.foes = []; j.rng.f(); let shots = 0; for (let i = 0; i < 900 && !j.ev.some((e) => e.t === "fellapart"); i++) { j.foes = []; j.step({ dir: 0, mag: 0, b: B.fire, aim: 0, dist: 40, pick: 0 }); shots += j.ev.filter((e) => e.t === "fire").length; } expect(shots).toBe(84); expect(j.weapons.length).toBe(1);
  });
  it("opens one at a time, each at a line of its own", () => { const at = MODE_IDS.map((m) => MODES[m].at); expect(new Set(at).size).toBe(at.length); expect([...at].sort((a, b) => a - b)).toEqual(at); });
  it("pays in full twice a day, then less, and starts again the next day", () => {
    const s = save(10); const a = play("watch", true, 1, s), b = play("watch", true, 1, s), c = play("watch", true, 1, s); expect(a.h.mode!.full && b.h.mode!.full).toBe(true); expect(c.h.mode!.full).toBe(false); expect(c.h.mode!.bronze).toBeLessThanOrEqual(Math.ceil(a.h.mode!.bronze / 3)); expect(a.h.mode!.bronze).toBeGreaterThan(10); expect(fullLeft(s, dayKey(NOW))).toBe(0); expect(fullLeft(s, dayKey(NOW + 864e5))).toBe(FULL);
    expect(play("cavein", true, 1, s, NOW + 864e5).h.mode!.padded).toBe(true);
  });
  it("pays what the ticket says", () => {
    const j = save(10); applyChange(j, NO_HALL, "mode", ["want", "soap"], NOW); const p = play("junk", true, 1, j); expect(p.h.mode!.parts).toBe(2); expect(j.junk.length).toBe(2); expect(j.junk[0]).toBe(p.h.mode!.part);
    expect(play("quiet", true).s.people.length).toBe(1); expect(play("bosses", true).s.cores).toBe(1); const c = play("cavein", true); expect(c.s.items.at(-1)!.pad).toBe(true); expect(["coat", "boots"]).toContain(c.s.items.at(-1)!.slot);
    const f = play("watch", false, 0.6); expect(f.h.mode!.bronze).toBeGreaterThan(0); expect(fullLeft(f.s, dayKey(NOW))).toBe(FULL);
  });
  it("is offered at home after two falls on the open line, never after one, and can be put away", () => {
    const s = save(4), day = dayKey(NOW), fall = () => { const r = startRun(s, { mode: "line", now: NOW }), sim = new Sim(pickOffer(r, 0)); applyResult(r, fake(sim, false, 0)); bank(s, r); }; modesOf(s).told = ["junk", "watch"];
    expect(offerMode(s, day, ["watch"])).toBeNull(); fall(); expect(offerMode(s, day, ["watch"])).toBeNull(); fall(); const c = offerMode(s, day, ["bosses", "watch"])!; expect(c.kind).toBe("stuck"); expect(c.id).toBe("watch"); expect(c.head).toBe("Stuck on line 4?");
    putAway(s, day, c.id); expect(offerMode(s, day, ["watch"])).toBeNull(); expect(offerMode(s, dayKey(NOW + 864e5), ["watch"])).not.toBeNull();
    const t = save(4); expect(offerMode(t, day, [])!.kind).toBe("new"); modesOf(t).falls = 1; modesOf(t).line = 4; expect(offerMode(t, day, [])).toBeNull();
    expect(needsOf({ boss: true, coreShort: true, people: 1, padded: true, bronzeShort: false, room: true })[0]).toBe("bosses");
  });
  it("loads old and broken saves", () => { const s = save(6), o = JSON.parse(JSON.stringify(s)); delete o.modes; expect(loadSave(JSON.stringify(o))!.modes.falls).toBe(0); o.modes = { n: "x", told: 4, best: { junk: 3 }, want: "nothing" }; expect(loadSave(JSON.stringify(o))!.modes).toEqual(readModes({})); });
  it("follows the player's strength, but never far below the open line", () => { const s = save(12), r = startRun(s, { mode: "watch", now: NOW }); expect(r.level).toBe(8); expect(r.equal).toBe(false); expect(recommendedPower(r.level)).toBeGreaterThan(r.power); });
  it("a second try at a line is another street, and a fall still pays", () => {
    let same = 0; for (let k = 0; k < 30; k++) { const s = save(1 + (k % 12), 100 + k), a = startRun(s, { mode: "line" as Mode, now: NOW }), sim = new Sim(pickOffer(a, 0)); sim.scrap = 40; sim.kills = 30; const first = a.picked.length && a.current!.spec; applyResult(a, fake(sim, false, 0)); const h = bank(s, a); expect(h.xp).toBeGreaterThan(0); expect(h.scrap).toBeGreaterThan(20); const b = startRun(s, { mode: "line", now: NOW }); expect(b.seed).not.toBe(a.seed); if (first && b.offers.some((o) => o.spec.layout === first.layout)) same++; } expect(same).toBe(0);
  });
});
