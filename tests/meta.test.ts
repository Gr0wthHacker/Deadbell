import { describe, expect, it } from "vitest";
import { Act, bestUpgrade, capStats, computeStats, CONTRACTS, exportSave, foeDmg, foeHp, importSave, levelFromXp, loadSave, newSave, NO_HALL, payFactor, power, powerOf, powerSources, recommendedPower, xpForLevel } from "../src/core/meta";
import { attackValue, honed, levelCap, makeDrop, PITY, SLOT_IDS, type Item } from "../src/core/gear";
import { deepOffers } from "../src/core/deep";
import { applyResult, bank, dayKey, pickOffer, pickZone, remember, rideHome, startRun, weekKey, emptyMemory } from "../src/core/route";
import { eventZones, parScores } from "../src/core/par";
import { FLAT_STATS } from "../src/core/contract";
import { Rng } from "../src/core/rng";
import { simulate } from "../tools/power_sim";
import { payRanks, RANKS, ranksAt, rankView } from "../src/core/ranks";
import { applyChange, LocalProvider } from "../src/core/boards";
import { liftGuild, newGuild, practiceGuild } from "../src/core/guild";
import { liftRun } from "../src/core/route";
import { checkName, generatedName } from "../src/core/names";
import { fakeZone } from "./meta_fake";

const NOW = Date.UTC(2026, 11, 28, 12);
const rich = () => { const s = newSave(5, "Test"); s.scrap = 1e7; s.bronze = 1e6; s.meds = 1e5; s.cores = 1e4; return s; };
describe("Power", () => {
  it("starts at 1,000 and matches line 1", () => { expect(power(newSave(1, "a"))).toBe(1000); expect(recommendedPower(1)).toBe(1000); });
  it("line 30 needs about 12,100 and depths keep rising", () => { expect(recommendedPower(30)).toBe(12108); for (let l = 1; l < 80; l++) { expect(foeHp(l + 1)).toBeGreaterThan(foeHp(l)); expect(foeDmg(l + 1)).toBeGreaterThan(foeDmg(l)); } });
  it("every upgrade raises it and none can fail", () => {
    const s = rich(); let p = power(s);
    for (let k = 0; k < 9; k++) { expect(Act.levelItem(s, 1)).toBe(""); const q = power(s); expect(q).toBeGreaterThanOrEqual(p); p = q; }
    expect(Act.levelItem(s, 1)).toMatch(/Raise its tier/);
    expect(Act.raiseTier(s, 1)).toBe(""); expect(Act.levelItem(s, 1, 10)).toBe(""); expect(power(s)).toBeGreaterThan(p);
  });
  it("sources explain it and the hall counts", () => {
    const s = rich(); s.ringerXp.mara = 200000; Act.levelItem(s, 1, 9);
    const hall = { ...NO_HALL, dmg: 0.24, hp: 0.24 }, src = powerSources(s, hall);
    expect(src.find((x) => x.id === "level")!.power).toBeGreaterThan(0); expect(src.find((x) => x.id === "gear")!.power).toBeGreaterThan(0);
    expect(power(s, hall) / power(s)).toBeCloseTo(1.24, 1);
  });
  it("caps for brackets", () => { const s = rich(); s.ringerXp.mara = 900000; const t = computeStats(s); expect(powerOf(capStats(t, 1500))).toBeLessThanOrEqual(1501); expect(powerOf(capStats(t, 1e9))).toBe(powerOf(t)); });
  it("pays more for harder zones, within limits", () => { expect(payFactor(1000, 1500)).toBeCloseTo(1.6); expect(payFactor(1000, 1000)).toBe(1); expect(payFactor(10000, 1000)).toBe(0.4); });
  it("levels stop at 60", () => { let x = 0; for (let l = 1; l < 60; l++) x += xpForLevel(l); expect(levelFromXp(x - 1).lv).toBe(59); expect(levelFromXp(x * 3).lv).toBe(60); });
});
describe("gear", () => {
  it("guarantees a higher tier after eight stops without one", () => {
    let pity = 0, dry = 0, worst = 0;
    for (let i = 0; i < 600; i++) { const d = makeDrop(i * 77, "t", 8, "coat", pity, i, ["nailer"], ["hand"]); pity = d.pity; if (d.lucky) { worst = Math.max(worst, dry); dry = 0; } else dry++; expect(d.item.lv).toBeLessThanOrEqual(levelCap(d.item.tier)); }
    expect(worst).toBeLessThan(PITY);
  });
  it("moving a level never loses strength", () => {
    const s = rich(); Act.levelItem(s, 1, 9);
    const n: Item = { id: 99, slot: "tool", tier: 1, lv: 1, refine: 0, set: "lamplit", kind: "repeater", spent: 0 }; s.items.push(n);
    const before = attackValue(s.items.find((i) => i.id === 1)!);
    expect(Act.move(s, 1, 99)).toBe(""); expect(attackValue(n)).toBeGreaterThanOrEqual(before); expect(s.equipped.tool).toBe(99); expect(s.items.some((i) => i.id === 1)).toBe(false);
  });
  it("will not break down what is worn, and refuses bad requests", () => { const s = rich(); expect(Act.salvage(s, 1)).toMatch(/off/); expect(Act.levelItem(s, 12345)).not.toBe(""); expect(Act.build(s, "nope" as any)).not.toBe(""); const poor = newSave(1, "x"); poor.scrap = 0; expect(Act.levelItem(poor, 1)).toMatch(/more scrap/); expect(poor.items[0].lv).toBe(1); });
});
describe("runs", () => {
  it("the same seed gives the same line", () => {
    const go = () => { const s = newSave(3, "a"), r = startRun(s, { mode: "line", level: 1, now: NOW, seed: 42 }), seen: string[] = []; while (!r.over) { seen.push(JSON.stringify(r.offers)); const c = pickOffer(r, 1); applyResult(r, fakeZone(c)); } bank(s, r); return seen.join() + JSON.stringify(s); };
    expect(go()).toBe(go());
  });
  it("clears a line, ends at a boss, opens the next and pays gear", () => {
    const s = newSave(3, "a"), r = startRun(s, { mode: "line", level: 1, now: NOW, seed: 9 });
    let last = ""; while (!r.over) { const c = pickOffer(r, 0); last = c.spec.job; applyResult(r, fakeZone(c)); }
    expect(last).toBe("boss"); const h = bank(s, r);
    expect(s.lineOpen).toBe(2); expect(h.items.length).toBe(4); expect(h.cores).toBe(1); expect(h.power.after).toBeGreaterThanOrEqual(h.power.before); expect(s.scrap).toBeGreaterThan(60);
  });
  it("carries finds and health, and lets the player ride home", () => {
    const s = newSave(3, "a"), r = startRun(s, { mode: "line", level: 1, now: NOW, seed: 9 });
    expect(rideHome(r)).toBe(false); applyResult(r, fakeZone(pickOffer(r, 0))); const c = pickOffer(r, 0); expect(c.finds).toContain("softsoles"); expect(c.hp).toBeGreaterThan(0.6); applyResult(r, fakeZone(c)); expect(rideHome(r)).toBe(true); expect(bank(s, r).items.length).toBe(2);
  });
  it("going down keeps half the materials and earlier gear", () => {
    const s = newSave(3, "a"), r = startRun(s, { mode: "line", level: 1, now: NOW, seed: 9 }); applyResult(r, fakeZone(pickOffer(r, 0))); applyResult(r, fakeZone(pickOffer(r, 0), "lose")); expect(r.over).toBe("down"); const h = bank(s, r); expect(h.items.length).toBe(1); expect(h.scrap).toBeGreaterThan(40); expect(h.scrap).toBeLessThan(80);
  });
  it("equal-kit boards ignore everything the player owns", () => {
    const a = newSave(1, "a"), b = rich(); b.ringerXp.mara = 1e6; Act.levelItem(b, 1, 9); b.lineOpen = 20; b.depot.workshop = 10; b.depot.mast = 9; b.depot.infirmary = 10;
    for (const mode of ["daily", "weekly"] as const) { const x = startRun(a, { mode, now: NOW }), y = startRun(b, { mode, now: NOW }); while (!x.over) { const p = pickOffer(x, 0), q = pickOffer(y, 0); expect(p).toEqual(q); expect(p.stats).toEqual(FLAT_STATS); applyResult(x, fakeZone(p)); applyResult(y, fakeZone(q)); } }
    expect(startRun(a, { mode: "daily", now: NOW + 864e5 }).seed).not.toBe(startRun(a, { mode: "daily", now: NOW }).seed);
  });
  it("calendar keys", () => { expect(dayKey(Date.UTC(2026, 11, 31, 23, 59))).toBe("2026-12-31"); expect(weekKey(Date.UTC(2027, 0, 1))).toBe("2026-W53"); expect(weekKey(Date.UTC(2027, 0, 4))).toBe("2027-W01"); });
  it("each stop of a depth is as strange as the offer that was taken", () => { const s = rich(); s.lineOpen = 31; const run = startRun(s, { mode: "deep", level: 31, now: NOW, pact: 1 }); expect(run.pact).toEqual(deepOffers(s.id, 1)[1]); for (const o of run.offers) { expect(o.spec.odds).toEqual(run.pact!.odds); expect(o.spec.depth).toBe(1); } });
});
describe("variety", () => {
  it("does not repeat a place within two stops, or a place and job within six", () => {
    const g = new Rng(8), m = emptyMemory(), log: { b: string; j: string }[] = []; const setups = new Set<string>();
    for (let i = 0; i < 3000; i++) { const z = pickZone(g, m, 12, []); remember(m, z); log.push({ b: z.biome, j: z.job }); setups.add([z.biome, z.job, z.mix, z.time, [...z.rules].sort()].join()); }
    for (let i = 2; i < log.length; i++) { expect(log[i].b).not.toBe(log[i - 1].b); expect(log[i].b).not.toBe(log[i - 2].b); }
    for (let i = 6; i < log.length; i++) for (let k = 1; k <= 6; k++) expect(log[i].b + log[i].j).not.toBe(log[i - k].b + log[i - k].j);
    expect(setups.size).toBeGreaterThan(2400);
    const n: Record<string, number> = {}; for (const l of log) n[l.j] = (n[l.j] ?? 0) + 1; expect(Math.min(...Object.values(n))).toBeGreaterThan(200);
  });
  it("keeps early lines simple", () => { const g = new Rng(8); for (let i = 0; i < 200; i++) { const z = pickZone(g, emptyMemory(), 1, []); expect(z.rules.length).toBe(0); expect(["oldtown", "rows", "pinewood"]).toContain(z.biome); expect(["power", "cell", "gather"]).toContain(z.job); } });
});
describe("saves", () => {
  it("export and import are exact, and damage is caught", () => { const s = rich(); s.name = "Zoë"; const t = exportSave(s); expect(importSave(t)).toEqual(s); expect(importSave(t.slice(0, -4))).toBeNull(); expect(importSave("hello")).toBeNull(); expect(loadSave("{")).toBeNull(); expect(loadSave('{"v":99,"id":"x"}')).toBeNull(); });
  it("loads older versions and repairs nonsense", () => {
    const v1: any = JSON.parse(JSON.stringify(newSave(2, "Old"))); v1.v = 1; delete v1.cores; delete v1.marks; delete v1.settings; delete v1.contracts; v1.scrap = -5; v1.equipped.coat = 777; v1.ringer = "zed"; v1.lineOpen = 12;
    const s = loadSave(JSON.stringify(v1))!; expect(s.v).toBe(3); expect(s.cores).toBe(0); expect(s.settings.sfx).toBe(0.9); expect(s.scrap).toBe(0); expect(s.equipped.coat).toBeNull(); expect(s.ringer).toBe("mara"); expect(s.lineOpen).toBe(12); expect(s.contracts.length).toBe(3); expect(power(s)).toBeGreaterThan(800);
  });
});
describe("contracts and names", () => {
  it("has 72 contracts, three open, and pays", () => { expect(CONTRACTS.length).toBe(72); const s = newSave(4, "a"); s.contracts = [{ id: "peal18", n: 0 }, { id: "rescue9", n: 0 }, { id: "sexton", n: 0 }]; const r = startRun(s, { mode: "single", now: NOW }); applyResult(r, fakeZone(pickOffer(r, 0))); const h = bank(s, r); expect(h.contracts.map((c) => c.id)).toEqual(["peal18"]); expect(s.contracts.length).toBe(3); expect(s.contracts.find((c) => c.id === "rescue9")!.n).toBe(1); });
  it("filters names", () => { for (const n of ["Jack", "Peacock", "Class Act", "Zoë 9", "Copper Raven 9"]) expect(checkName(n).ok, n).toBe(true); for (const n of ["ab", "F u c k", "sh1thead", "visit x.com", "Bot 4", "<b>hi</b>", "x".repeat(40), "555-123-4567"]) expect(checkName(n).ok, n).toBe(false); for (let i = 0; i < 3000; i++) expect(checkName(generatedName(i), 20).ok).toBe(true); });
});
describe("board targets", () => {
  it("come from the day's zones, in order, and never fail on an odd key", () => {
    for (const b of ["daily", "weekly"] as const) for (let i = 0; i < 40; i++) { const now = NOW + i * 864e5 * 7, key = `${b}|${b === "daily" ? dayKey(now) : weekKey(now)}`, p = parScores(b, key).map((x) => x.value); expect(p[0]).toBeGreaterThan(p[1]); expect(p[1]).toBeGreaterThan(p[2]); expect(p[2]).toBeGreaterThan(500);
      const run = startRun(newSave(1, "a"), { mode: b, now }), seen: string[] = []; while (!run.over) { const c = pickOffer(run, 0); seen.push(JSON.stringify(c.spec)); applyResult(run, fakeZone(c)); } expect(eventZones(b, key).map((z) => JSON.stringify(z))).toEqual(seen); }
    const h = parScores("hush", "hush|2026-12-28").map((x) => x.value); expect(h[0]).toBeLessThan(h[1]); expect(h[1]).toBeLessThan(h[2]);
    for (const b of ["tin", "gold"]) { const n = parScores("night", `night|2026-W53|${b}`).map((x) => x.value); expect(n[0]).toBeGreaterThan(n[2]); } expect(parScores("night", "x").length).toBe(3); expect(parScores("ladder", "x")).toEqual([]);
  });
  it("first upgrades are worth pressing", () => { const s = rich(); for (const id of [1, 3, 4]) { const p = power(s); Act.levelItem(s, id); expect(power(s) - p).toBeGreaterThanOrEqual(40); } });
  it("refining always helps, a little less each time", () => { let g = 1; for (let n = 0; n < 200; n++) { const d = honed(n + 1) - honed(n); expect(d).toBeGreaterThan(0); expect(d).toBeLessThan(g); g = d; } });
});
describe("the climb", () => {
  it("is on target for a regular player and never leaves them stuck", () => {
    const r = simulate("regular", 45, 0, 18, 100, 7), at = (d: number) => r.rows.find((x) => x.day === d)!;
    expect(at(7).line).toBeGreaterThanOrEqual(6); expect(at(7).line).toBeLessThanOrEqual(12); expect(at(30).line).toBeGreaterThanOrEqual(15); expect(at(30).line).toBeLessThanOrEqual(27); /* 25 before the simulation counted kills by kind, which lets contracts for one kind finish */ expect(at(60).line).toBeGreaterThanOrEqual(24); expect(at(90).line).toBeGreaterThanOrEqual(30);
    expect(r.upgradeShare).toBeGreaterThan(0.78); expect(SLOT_IDS.every((s) => r.save.equipped[s] !== null)).toBe(true); expect(bestUpgrade(r.save) === null || bestUpgrade(r.save)!.gain >= 0).toBe(true);
  });
});
describe("Power ranks", () => {
  it("rise, say what is next, and pay each one once", () => {
    for (let i = 1; i < RANKS.length; i++) expect(RANKS[i].at).toBeGreaterThan(RANKS[i - 1].at);
    const s = newSave(6, "a"); expect(rankView(s, 1000)).toMatchObject({ name: "", share: 0, line: "Next: Lamp Carrier at 1,250", due: [] }); expect(rankView(s, 2600).line).toBe("Next: Signal Keeper at 3,000"); expect(rankView(s, 2600).due.length).toBe(4);
    const had = s.scrap; expect(payRanks(s, 2600).map((q) => q.name).at(-1)).toBe("Switch Hand"); expect(s.scrap - had).toBe(RANKS.slice(0, 4).reduce((n, q) => n + q.pay.scrap, 0)); expect(payRanks(s, 2600)).toEqual([]); expect(payRanks(s, 1000)).toEqual([]); expect(s.ranked).toBe(4); expect(rankView(s, 1000).name).toBe("Switch Hand"); expect(rankView(s, 1e6).next?.name).toBeUndefined();
  });
  it("pay on the way home or when collected, never both", () => {
    const s = rich(), r = startRun(s, { mode: "single", now: NOW }); Act.levelItem(s, 1, 9); Act.levelItem(s, 3, 9); applyResult(r, fakeZone(pickOffer(r, 0))); const h = bank(s, r); expect(h.ranks.length).toBe(ranksAt(power(s))); expect(h.ranks.length).toBeGreaterThan(0); expect(applyChange(s, NO_HALL, "rank", [])).toBe("Nothing to collect");
    for (const id of [1, 3]) for (let k = 0; k < 4; k++) { Act.raiseTier(s, id); Act.levelItem(s, id, 10); } const due = rankView(s, power(s)).due.length; expect(due).toBeGreaterThan(0); expect(applyChange(s, NO_HALL, "rank", [])).toBe(""); expect(s.ranked).toBe(h.ranks.length + due); expect(applyChange(s, NO_HALL, "rank", [])).not.toBe("");
  });
  it("a save keeps its count, and nonsense is repaired", () => { const s = newSave(6, "a"), at = (v: unknown) => loadSave(JSON.stringify({ ...s, ranked: v }))!.ranked; expect([at(3), at(undefined), at(-2), at(2.7), at(999), at("x")]).toEqual([3, 0, 0, 2, RANKS.length, 0]); });
});
describe("records from before Power was ten times larger", () => {
  it("guilds are lifted once", async () => {
    const old = practiceGuild(1, 300, NOW, "2026-W53"); delete old.ps; old.minPower = 250; old.members[0].id = "me"; old.requests = [{ id: "q", name: "Q", power: 280 }]; const was = old.members.map((m) => m.power);
    const kv = new Map([["deadbell.boards", JSON.stringify({ v: 1, best: {}, tries: {}, guild: old, rival: null, left: 0, botDay: "2026-W53|6" })]]), p = new LocalProvider({ get: (k) => kv.get(k) ?? null, set: (k, v) => void kv.set(k, v) });
    const g = (await p.guild({ ...newSave(1, "a"), id: "me" }, NOW))!; expect(g.members.slice(1).map((m) => m.power)).toEqual(was.slice(1).map((x) => x * 10)); expect(g.minPower).toBe(2500); expect(g.requests[0].power).toBe(2800); expect(JSON.stringify(liftGuild(JSON.parse(JSON.stringify(g))))).toBe(JSON.stringify(g));
    expect(newGuild("g", "G", { id: "a", name: "a", power: 1000, joined: NOW, seen: NOW, bot: false }, NOW, "w").ps).toBe(10); expect(liftGuild(null)).toBeNull();
  });
  it("runs are lifted once", () => { const r = startRun(newSave(3, "a"), { mode: "line", level: 1, now: NOW, seed: 9 }), now = JSON.stringify(r), o = JSON.parse(now); delete o.ps; o.power /= 10; for (const x of o.offers) x.rec /= 10; const up = liftRun(o); expect(up).toEqual(r); expect(JSON.stringify(liftRun(r))).toBe(now); });
});
