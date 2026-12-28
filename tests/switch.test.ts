/** Someone else takes over between two stops: what comes along, what changes, who learns from it, and that it plays back the same. */
import { expect, test } from "vitest";
import { RINGER_IDS } from "../src/core/data";
import { retrace } from "../src/core/boards";
import { computeStats, newSave, NO_HALL } from "../src/core/meta";
import { applyResult, bank, canSwitch, pickOffer, riderAt, startRun, switchRinger, type Run } from "../src/core/route";
import { fakeZone } from "./meta_fake";
const now = Date.UTC(2026, 11, 28), copy = <T>(x: T): T => JSON.parse(JSON.stringify(x));
function save() { const s = newSave(7, "Test"); s.lineOpen = 9; s.ringersOwned = ["mara", "wren", "bram"]; s.ringerXp.mara = 90000; return s; }
function win(run: Run, hp = 0.4): void { const c = pickOffer(run, 0); applyResult(run, { ...fakeZone(c), hp }, "win"); }

test("guns, finds and wounds stay, and only what the Ringer brings changes", () => {
  const s = save(), run = startRun(s, { mode: "line", level: 6, now }); win(run); const was = copy(run);
  expect(switchRinger(run, s, NO_HALL, "wren")).toBe("");
  expect(run.ringer).toBe("wren"); for (const k of ["hp", "weapons", "kit", "finds", "lv", "offers", "bell", "gadget"] as const) expect(run[k]).toEqual(was[k]);
  const b = computeStats(s, NO_HALL, "wren"); for (const k of Object.keys(b) as (keyof typeof b)[]) expect(run.stats[k]).toBeCloseTo(b[k]!, 6);
  expect(run.power).toBeLessThan(was.power); // she has learned less than Mara
  switchRinger(run, s, NO_HALL, "mara"); expect(run.stats.dmg).toBeCloseTo(was.stats.dmg, 6); expect(run.moves!.length).toBe(1);
});
test("supplies packed for the ride are not lost", () => {
  const s = save(), run = startRun(s, { mode: "line", level: 6, now }); run.stats.dmg *= 1.1; const a = computeStats(s, NO_HALL, "mara"), b = computeStats(s, NO_HALL, "bram");
  switchRinger(run, s, NO_HALL, "bram"); expect(run.stats.dmg / b.dmg).toBeCloseTo(1.1, 6); expect(run.stats.resist).toBeCloseTo(b.resist, 6); expect(a.dmg).toBeGreaterThan(b.dmg);
});
test("not for the locked, not on equal boards, not in a fight", () => {
  const s = save(), run = startRun(s, { mode: "line", level: 6, now }); expect(switchRinger(run, s, NO_HALL, "vesper")).toMatch(/not at the depot/); expect(run.ringer).toBe("mara");
  pickOffer(run, 0); expect(canSwitch(run)).toBe(false); expect(switchRinger(run, s, NO_HALL, "wren")).not.toBe("");
  for (const mode of ["daily", "weekly"] as const) { const r = startRun(s, { mode, now }); expect(canSwitch(r)).toBe(false); }
});
test("each stop teaches whoever rode it, and a weak last rider pays nothing extra", () => {
  const go = (swap: boolean) => { const s = save(), run = startRun(s, { mode: "line", level: 6, now }); win(run); win(run); if (swap) switchRinger(run, s, NO_HALL, "wren"); win(run); win(run); const x = { ...s.ringerXp }, h = bank(s, run); return { h, run, got: Object.fromEntries(RINGER_IDS.map((r) => [r, s.ringerXp[r] - x[r]])) as Record<string, number> }; };
  const a = go(false), b = go(true); expect(b.h.scrap).toBe(a.h.scrap); expect(a.got.wren).toBe(0); expect(b.got.mara).toBeGreaterThan(0); expect(b.got.wren).toBeGreaterThan(0); expect(b.got.mara).toBeLessThan(a.got.mara);
  expect([0, 1, 2, 3].map((i) => riderAt(b.run, i))).toEqual(["mara", "mara", "wren", "wren"]);
});
test("a ride with a change in it plays back with the right Ringer at every stop", () => {
  const s = save(), run = startRun(s, { mode: "line", level: 6, now }), start = copy(run); win(run); switchRinger(run, s, NO_HALL, "wren"); win(run); switchRinger(run, s, NO_HALL, "bram"); win(run); win(run);
  expect(retrace(start, run)!.configs.map((c) => c.ringer)).toEqual(["mara", "wren", "bram", "bram"]);
});
