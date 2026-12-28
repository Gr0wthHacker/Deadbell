/** The thirty lines: streets, bosses, rules and enemies as the table says, no street twice in a ride, saves of any age, marks paid once, and help after falls. */
import { describe, expect, it } from "vitest";
import { isWall } from "../src/core/climb";
import type { ZoneResult } from "../src/core/contract";
import { BOSS_IDS, FOE_IDS, FOE_LINE, RINGER_IDS, WEAPON_IDS, type FoeId } from "../src/core/data";
import { buildZone } from "../src/core/gen/build";
import { FIRST, LAYOUT, LAYOUTS, MOODS } from "../src/core/levels";
import { bossAt, bossesBy, bossOf, districtOf, DISTRICTS, JOB_AT, LINES, lineOf, metOn, mixOf, RULE_AT } from "../src/core/lines";
import { GUN_AT } from "../src/core/loot";
import { hasMark, markCount, markPay, marksHeld, openMarks, payMarks, readMarks, targetOf, wayDone, wayOf } from "../src/core/marks";
import { exportSave, importSave, loadSave, newSave, type Save } from "../src/core/meta";
import { modesOf } from "../src/core/modes";
import { Rng } from "../src/core/rng";
import { applyResult, bank, configFor, pickOffer, startRun, type Run } from "../src/core/route";
import { Sim } from "../src/core/sim";
import { brings } from "../src/ui/screens/map";
import { fakeZone } from "./meta_fake";

const NOW = Date.UTC(2026, 11, 28, 12);
const save = (line: number, id = 5): Save => { const s = newSave(id, "Test"); s.lineOpen = line; s.stats.runs = 10; s.director.last.push({ biome: "rows", job: "power", rules: [], mix: 0, time: 1, layout: "yards", mood: "plain" }); return s; };
const start = (line: number, seed: number, s = save(line)) => startRun(s, { mode: "line", level: line, now: NOW, seed });
/** rides a whole line, taking a card by seed, and hands back every card seen */
function whole(line: number, seed: number, s = save(line), cards = 2): { run: Run; seen: Run["offers"][] } { s.depot.mast = cards > 2 ? 3 : 0; const run = start(line, seed, s), seen: Run["offers"][] = [], g = new Rng(seed, "pick"); while (!run.over) { seen.push(run.offers); applyResult(run, fakeZone(pickOffer(run, g.int(0, run.offers.length - 1)))); } return { run, seen }; }

describe("the table", () => {
  it("has thirty lines with a name, a short line, a street of its home and known goals", () => {
    expect(LINES.map((l) => l.n)).toEqual(Array.from({ length: 30 }, (_, i) => i + 1)); expect(new Set(LINES.map((l) => l.name)).size).toBe(30);
    for (const l of LINES) { expect(l.line.length, l.name).toBeLessThanOrEqual(46); expect(LAYOUT[l.first].biome, l.name).toBe(l.home); expect(LAYOUT[l.first].at, l.name).toBeLessThanOrEqual(l.n); for (const j of l.jobs) expect(JOB_AT[j]!, `${l.name} ${j}`).toBeLessThanOrEqual(l.n); if (l.rule) expect(RULE_AT[l.rule]).toBeLessThanOrEqual(l.n); if (l.mood) expect(MOODS[l.mood].at).toBeLessThanOrEqual(l.n); expect(FOE_LINE[l.foe] ?? 1, l.name).toBeLessThanOrEqual(l.n); expect(BOSS_IDS).toContain(l.boss); }
  });
  it("opens every street on the line that begins there, all but the four of the start", () => { const open = LAYOUTS.filter((l) => l.at === 1).map((l) => l.id).sort(); expect(open).toEqual(["canal", "clearings", "square", "yards"]); for (const l of LAYOUTS) if (l.at > 1) expect(lineOf(l.at).first).toBe(l.id); });
  it("has something new on every line", () => { for (let l = 2; l <= 30; l++) { const b = brings(l), fresh = b.filter((q) => !(q[3] === lineOf(l).boss && metOn(q[3]!) !== l)); expect(b.length, `line ${l}`).toBeGreaterThan(0); if (l < 30) expect(fresh.length, `line ${l}`).toBeGreaterThan(0); } });
  it("splits into five districts, the last four ending at a hard line", () => { let n = 0; for (const d of DISTRICTS) { expect(d.from).toBe(n + 1); n = d.to; for (let l = d.from; l <= d.to; l++) expect(districtOf(l).id).toBe(d.id); } expect(n).toBe(30); for (const d of DISTRICTS.slice(1)) expect(isWall(d.to), d.name).toBe(true); });
  it("lets guns keep the order the workshop gives them in", () => { const order = [...WEAPON_IDS].sort((a, b) => GUN_AT[a] - GUN_AT[b] || WEAPON_IDS.indexOf(a) - WEAPON_IDS.indexOf(b)); expect(order.slice(4)).toEqual(["arcrod", "whip", "tramdoor", "sawcaster", "thumper", "burner", "icebox", "wiregun", "treadle", "kegler", "harpoon", "hose", "gramophone", "tarpot", "flock", "spiker"]); });
});

describe("a ride", () => {
  it("begins on its own street, ends with its boss at home, never repeats a street, and shows its rule, mood and enemy", () => {
    for (const L of LINES) for (let k = 0; k < 40; k++) {
      const { run, seen } = whole(L.n, k * 977 + 13, save(L.n, k), k % 3 ? 2 : 3), at = `${L.name} ${k}`, ids = run.played.map((p) => p.offer.spec.layout!), all = seen.flat().map((o) => o.spec);
      expect(new Set(ids).size, at).toBe(4); expect(seen[0].some((o) => o.spec.layout === L.first), at).toBe(true); const own = seen[0].find((o) => o.spec.layout === L.first)!.spec;
      if (L.rule) expect(own.rules, at).toContain(L.rule); if (L.mood) expect(own.mood, at).toBe(L.mood);
      for (const z of all) { expect(LAYOUT[z.layout!].at, at).toBeLessThanOrEqual(L.n); expect(LAYOUT[z.layout!].biome, at).toBe(z.biome); expect(z.foe).toBe(L.foe); for (const r of z.rules) expect(RULE_AT[r], at).toBeLessThanOrEqual(L.n); expect(z.biome === "galleria" && z.rules.some((r) => r === "downpour" || r === "whiteout" || r === "fog"), at).toBe(false); expect(z.rules.includes("lasttram") && (z.job === "boss" || z.job === "vault"), at).toBe(false); expect(new Set(z.rules).size).toBe(z.rules.length); }
      for (const o of seen) { expect(new Set(o.map((q) => q.spec.layout)).size, at).toBe(o.length); expect(new Set(o.map((q) => q.spec.job)).size, at).toBe(o.length); }
      const end = seen[3]; expect(end.length).toBe(1); expect(end[0].spec.job).toBe("boss"); expect(bossOf(end[0].spec)).toBe(L.boss);
      if (LAYOUTS.filter((l) => l.biome === L.home && l.at <= L.n).length > 1) expect(end[0].spec.biome === L.home || L.n < 3, at).toBe(true);
    }
  });
  it("is mostly at home where home has enough streets, with somewhere else for contrast", () => { for (const L of LINES.filter((l) => LAYOUTS.filter((q) => q.biome === l.home && q.at <= l.n).length > 3)) { let home = 0, all = 0; for (let k = 0; k < 40; k++) { const c = whole(L.n, k * 31 + 7, save(L.n, k)).seen.flat(), h = c.filter((o) => o.spec.biome === L.home).length; home += h; all += c.length; expect(c.length - h, L.name).toBeGreaterThan(0); } expect(home / all, L.name).toBeGreaterThan(0.5); } });
  it("deals other streets, goals and moods the next time", () => { for (const l of [1, 7, 15, 24, 30]) { const s = save(l), keys = new Set<string>(); for (let k = 0; k < 12; k++) { const { run, seen } = whole(l, k * 7 + 1, s); keys.add(seen.flat().map((o) => `${o.spec.layout}${o.spec.job}`).join()); s.director = run.memory; } expect(keys.size, `line ${l}`).toBe(12); } });
  it("leans on its own goals and brings its own enemy", () => {
    for (const L of LINES) { let lean = 0, all = 0; for (let k = 0; k < 30; k++) for (const o of whole(L.n, k * 57 + 3, save(L.n, k)).seen.slice(0, 3).flat()) { all++; if (L.jobs.includes(o.spec.job)) lean++; } const pool = Object.values(JOB_AT).filter((a) => a! <= L.n).length; if (pool > 4) expect(lean / all, L.name).toBeGreaterThan((L.jobs.length / pool) * 1.2); }
    for (const l of [5, 9, 13, 16, 22]) { const L = lineOf(l), r = start(l, 11); let n = 0, m = 0; for (const o of r.offers) { n += buildZone(o.spec).foes.filter((f) => f.k === L.foe).length; const { foe: _, ...plain } = o.spec; m += buildZone(plain).foes.filter((f) => f.k === L.foe).length; } expect(n, L.name).toBeGreaterThan(Math.max(3, m)); }
  });
  it("puts the line's boss in the street", () => { for (const l of [1, 6, 11, 16, 23]) { const { run } = whole(l, 5); const z = run.played[3].offer; const s = new Sim(configFor({ ...run, stop: 3 }, z)); expect(s.foes.some((f) => f.k === lineOf(l).boss), lineOf(l).name).toBe(true); } });
  it("every line's streets can be built", () => { for (const L of LINES) { const r = start(L.n, L.n * 3 + 1); for (const o of r.offers) expect(() => buildZone(o.spec), L.name).not.toThrow(); } });
});

describe("elsewhere", () => {
  it("only bosses met by that line come, and all ten in the depths", () => { expect(bossesBy(1)).toEqual(["haulback"]); expect(bossesBy(40).length).toBe(10); for (let l = 1; l <= 30; l++) for (let k = 0; k < 20; k++) expect(metOn(bossAt(l, k * 7919))).toBeLessThanOrEqual(l); const got = new Set(Array.from({ length: 300 }, (_, k) => bossAt(33, k))); expect(got.size).toBe(10); });
  it("weekly, depths and side rides name theirs, the same for everyone on a board", () => {
    const s = save(31); for (const o of [{ mode: "bosses" }, { mode: "deep", level: 33 }] as const) { const r = startRun(s, { ...o, now: NOW }); while (r.stop < r.stops - 1 && !r.over) applyResult(r, fakeZone(pickOffer(r, 0))); expect(BOSS_IDS).toContain(r.offers[0].spec.boss); }
    const a = startRun(save(9, 1), { mode: "weekly", now: NOW }), b = startRun(save(31, 2), { mode: "weekly", now: NOW }); for (const r of [a, b]) while (r.stop < 3) applyResult(r, fakeZone(pickOffer(r, 0))); expect(a.offers).toEqual(b.offers); expect(metOn(a.offers[0].spec.boss!)).toBeLessThanOrEqual(a.level);
  });
  it("a crowd without an enemy of its own is as it was", () => { for (let m = 0; m < 8; m++) { const plain = mixOf({ mix: m }); expect(mixOf({ mix: m, foe: "drifter" })).toBe(plain); expect(mixOf({ mix: m, foe: "slab" }).w.slab!).toBeGreaterThan(plain.w.slab ?? 0); } });
});

describe("saves", () => {
  it("a ride from before the lines had names goes on to its end", () => {
    const s = save(12), r: any = JSON.parse(JSON.stringify(start(12, 4))); delete r.dealt; for (const o of r.offers) { delete o.spec.foe; delete o.spec.boss; delete o.spec.layout; } while (!r.over) applyResult(r, fakeZone(pickOffer(r, 0))); expect(r.over).toBe("cleared"); expect(new Set(r.played.map((p: any) => p.offer.spec.layout ?? FIRST[p.offer.spec.biome as "rows"])).size).toBe(4); expect(bank(s, r).opened[0]).toBe("Line 13 is open");
    const old = { seed: 6 } as any; expect(bossOf(old)).toBe("lamplighter");
  });
  it("keep their lines, get marks for what they have done, unpaid, and swap a contract no open line can finish", () => {
    const o: any = save(9); o.linesDone = { 1: 60000, 2: 9000, 8: 20000 }; delete o.lineMarks; delete o.met; o.contracts = [{ id: "place_port", n: 1 }, { id: "peal18", n: 0 }, { id: "rule_scarce", n: 0 }]; const s = loadSave(JSON.stringify(o))!;
    expect(s.lineOpen).toBe(9); expect(s.linesDone).toEqual(o.linesDone); expect([1, 2, 3, 8].map((l) => s.lineMarks[l] ?? 0)).toEqual([5, 1, 0, 1]); expect(s.scrap).toBe(o.scrap); expect(s.met).toEqual([]); expect(s.contracts.length).toBe(3); expect(s.contracts.map((c) => c.id)).toContain("peal18"); expect(s.contracts.map((c) => c.id)).not.toContain("place_port"); expect(s.contracts.map((c) => c.id)).not.toContain("rule_scarce");
    const owned = [...s.ringersOwned]; for (const r of owned) expect(RINGER_IDS).toContain(r);
  });
  it("carry marks and who was met, and drop nonsense", () => { const s = loadSave(JSON.stringify(save(9)))!; s.lineMarks = { 1: 7, 2: 3 }; s.linesDone = { 1: 5, 2: 5 }; s.met = ["kettle", "hush"]; expect(importSave(exportSave(s))).toEqual(s); const b = loadSave(JSON.stringify({ ...s, lineMarks: { 1: 99, 2: "x", 44: 7 }, met: ["kettle", "zed", 4] }))!; expect(b.lineMarks).toEqual({ 1: 3, 2: 1 }); expect(b.met).toEqual(["kettle"]); expect(readMarks(null, {})).toEqual({}); });
});

describe("marks", () => {
  const good = (line: number): Partial<ZoneResult> => ({ score: 90000, rung: 0, stirMax: 1, seconds: 60, rescued: 9, hazardKills: 9999, bestPeal: 999, takedowns: 99, hordes: 99, hp: 1, killsBy: { [lineOf(line).foe]: 999 } as Partial<Record<FoeId, number>> });
  const ride = (s: Save, line: number, over: (i: number) => Partial<ZoneResult>, seed = 3) => { const r = start(line, seed, s); let i = 0; while (!r.over) applyResult(r, { ...fakeZone(pickOffer(r, 0)), ...over(i++) }); return bank(s, r); };
  it("pay once each, on any ride", () => {
    for (const l of [1, 9, 14, 22, 30]) { const s = save(31), p = ride(s, l, () => good(l)); expect(p.won!.got, `line ${l}`).toEqual([0, 1, 2]); expect(markCount(s, l)).toBe(3); expect(p.won!.pay.scrap).toBe(markPay(l, 2).scrap); expect(p.won!.pay.parts).toEqual([markPay(l, 1).part]); const again = ride(s, l, () => good(l), 4); expect(again.won).toBeUndefined(); expect(markCount(s, l)).toBe(3); }
    const s = save(31), a = ride(s, 9, () => ({ score: 100, seconds: 900 })); expect(a.won!.got).toEqual([0]); expect(openMarks(s)).toEqual([9]); const b = ride(s, 9, () => ({ score: 100, seconds: 60 })); expect(b.won!.got).toEqual([1]); expect(hasMark(s, 9, 2)).toBe(false); const c = ride(s, 9, () => ({ score: 60000, seconds: 900 })); expect(c.won!.got).toEqual([2]); expect(marksHeld(s)).toBe(3);
  });
  it("need the whole line", () => { const s = save(5), r = start(5, 3, s); applyResult(r, { ...fakeZone(pickOffer(r, 0)), ...good(5) }); applyResult(r, { ...fakeZone(pickOffer(r, 0), "lose"), score: 90000 }); expect(bank(s, r).won).toBeUndefined(); expect(s.lineMarks).toEqual({}); expect(payMarks(s, { ...r, over: "home" })).toBeNull(); });
  it("ask something short that can be done and missed", () => { for (const L of LINES) { const w = wayOf(L.n); expect(w.text.length, w.text).toBeLessThanOrEqual(38); expect(wayDone(L.n, []).ok).toBe(false); expect(wayDone(L.n, [1, 2, 3, 4].map(() => ({ ...fakeZone({ finds: [] } as any), ...good(L.n) }))).ok, w.text).toBe(true); expect(targetOf(L.n)).toBeGreaterThan(20000); } });
  it("add little: all thirty together are under 5% of the scrap a regular player brings home on the way to line 30", () => { let all = 0; for (let l = 1; l <= 30; l++) all += markPay(l, 2).scrap; expect(all).toBeLessThan(0.05 * 249000); }); // 249,000 to 271,000 in tools/power_sim.ts, over 260 to 284 rides
});

describe("after falls in a row", () => {
  const fall = (s: Save, line: number, seed = 3) => { const r = start(line, seed, s); applyResult(r, fakeZone(pickOffer(r, 0), "lose")); bank(s, r); };
  it("the depot sends a box from the third try on, and stops after the win", () => {
    const s = save(8); expect(start(8, 1, s).help).toBeUndefined(); fall(s, 8); expect(start(8, 1, s).help).toBeUndefined(); fall(s, 8); expect(start(8, 1, s).help).toBe(1); expect(start(3, 1, s).help).toBeUndefined(); fall(s, 8); expect(start(8, 1, s).help).toBe(2); fall(s, 8); expect(start(8, 1, s).help).toBe(2);
    { const r = start(3, 9, s); while (!r.over) applyResult(r, fakeZone(pickOffer(r, 0))); bank(s, r); expect(modesOf(s).falls).toBe(4); } // an easier line in between changes nothing
    const r = start(8, 2, s), c = pickOffer(r, 0); expect(c.help).toBe(2); expect(startRun(s, { mode: "daily", now: NOW }).help).toBeUndefined(); applyResult(r, fakeZone(c)); expect(pickOffer(r, 0).help).toBeUndefined(); applyResult(r, fakeZone(configFor(r, r.current!))); while (!r.over) applyResult(r, fakeZone(pickOffer(r, 0))); bank(s, r); expect(s.lineOpen).toBe(9); expect(start(9, 1, s).help).toBeUndefined(); expect(start(8, 1, s).help).toBeUndefined();
  });
  it("it holds two things and gives one", () => { const s = save(12); for (const n of [1, 2]) { const r = start(12, 7, s), c = pickOffer(r, 0), a = new Sim(c), b = new Sim({ ...c, help: n }); const more = b.picks.length - a.picks.length; expect(more).toBeGreaterThanOrEqual(1); expect(more).toBeLessThanOrEqual(2); const two = b.picks.filter((p) => p.two); expect(two.length).toBe(2); expect(two[0].two).toBe(two[1].two); expect(two.some((p) => !!p.gun)).toBe(n === 2); for (const p of two) expect(Math.hypot(p.x - b.x, p.y - b.y)).toBeLessThan(6); } });
  it("a fall says who struck and how close it was", () => { const s = save(2), r = start(2, 5, s), sim = new Sim(pickOffer(r, 0)); const f = sim.foes.find((q) => q.k === "drifter")!; for (let k = 0; k < 40 && sim.hp > 0; k++) { sim.iT = 0; sim.damage(30, f, "drifter"); } sim.over = "down"; const q = sim.result(); expect(q.by).toBe("drifter"); expect(q.near).toBeGreaterThanOrEqual(0); expect(q.near!).toBeLessThan(1); expect(FOE_IDS).toContain(q.by); });
});
