/** The Deep Line: the offers are fair and always the same, each condition does what its line says, a ride can be finished and plays back exactly, and a depth pays its first time once. */
import { describe, expect, it } from "vitest";
import { Bot, BOTS, HumanBot, HUMANS } from "../src/core/bot";
import { retrace, showValue, boardValue } from "../src/core/boards";
import { B, FLAT_STATS, type Input } from "../src/core/contract";
import { FOES, type FoeId } from "../src/core/data";
import { deepClimb, deepDmg, deepHp, deepLuck, deepName, deepOffers, DEEP_MARKS, DEEP_TITLES, isLandmark, landmarkAt, LANDMARK_NAMES, ODD, ODDS, ODD_IDS, oddsAt, type OddId } from "../src/core/deep";
import { TITLES } from "../src/core/events";
import { buildZone } from "../src/core/gen/build";
import { levelCap } from "../src/core/gear";
import { LOOK, wear } from "../src/core/looks";
import { newPerson } from "../src/core/people";
import { askAlong, loadSave, newSave, recommendedPower, yieldAt, type Save } from "../src/core/meta";
import { plain } from "../src/core/parts";
import { NO_INPUT, readInputs, Recorder } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { applyResult, bank, emptyMemory, makeOffers, pickOffer, pickZone, startRun, type Run } from "../src/core/route";
import { Sim, St, type FoeE } from "../src/core/sim";
import { GATES } from "../src/core/turns";
import { fakeZone } from "./meta_fake";
import { statsAt } from "../tools/stats";

const NOW = Date.UTC(2026, 11, 28, 12), spec = { ...pickZone(new Rng(5, "arms"), emptyMemory(), 6, [], { job: "power" }), line: 33, depth: 3, rules: [] as [] }, zone = buildZone(spec);
/** an empty, open street with these conditions */
function street(odds: OddId[], o: { foeHp?: number; lamps?: boolean; packs?: boolean; hunter?: FoeId; hunt?: number } = {}) {
  const s = new Sim({ spec: { ...spec, odds, ...(o.hunter ? { hunter: o.hunter } : {}) }, ringer: "mara", weapons: ["nailer"], bell: "hand", gadget: null, finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: { ...FLAT_STATS }, foeHp: o.foeHp ?? 20, foeDmg: 1, ranked: true, pool: [], kit: { builds: [plain("nailer")], bell: null, gadget: null, parts: [], guns: [] }, ...(o.hunt === undefined ? {} : { hunt: o.hunt }) }, structuredClone(zone)), q = s as any;
  q.foes = []; q.events = []; q.haz = []; q.allies = []; q.picks = []; q.hordeDue = 1e9; if (!o.packs) q.spawnPack = () => {}; for (const k of ["farAt", "siegeAt", "heavyAt", "partyAt"]) (s.late as any)[k] = 1e9; s.street.list.length = 0; s.solid.fill(0); s.zone.rails.length = 0; if (!o.lamps) { s.zone.lamps.length = 0; s.lampsOn.length = 0; } s.x = s.px = 22; s.y = s.py = 22; q.refreshField(true); return s;
}
const put = (s: Sim, k: FoeId, dx: number, dy = 0, st = St.hunt): FoeE => { const f = s.addFoe(k, s.x + dx, s.y + dy, st)!; f.face = Math.atan2(-dy, -dx); (s as any).hashFoes(); return f; }, kill = (s: Sim, f: FoeE) => { s.hurtFoe(f, 1e7, "take", null); };
const HOLD: Input = { ...NO_INPUT, b: B.hold };
function run(s: Sim, secs: number, inp: Input = HOLD) { const n: Record<string, number> = {}; for (let i = 0; i < Math.round(secs * 30); i++) { s.waveB = 0; s.step(inp); for (const e of s.ev) { const k = e.t === "strange" ? `s:${e.k}` : e.t; n[k] = (n[k] ?? 0) + 1; } if (s.held) s.draft = null; } return n; }
const far = (s: Sim, f: FoeE) => Math.hypot(f.x - s.x, f.y - s.y), deepSave = (deepest = 0): Save => { const s = newSave(9, "Deep"); s.lineOpen = 31; s.deepest = deepest; return s; };
const setOdds = (r: Run, odds: OddId[]) => { r.pact!.odds = odds; if (odds.includes("hunter")) r.pact!.hunter ??= "sexton"; else delete r.pact!.hunter; r.offers = makeOffers(r); return r; };

describe("three offers", () => {
  it("one condition to depth 3, two to depth 9, three from there on, never one in two offers and never two that spoil each other", () => {
    expect(ODD_IDS.length).toBeGreaterThanOrEqual(14); for (let p = 0; p < 12; p++) for (let d = 1; d <= 40; d++) { const o = deepOffers(`p${p}`, d), all = o.flatMap((q) => q.odds); expect(o.length).toBe(3); for (const q of o) expect(q.odds.length, `${p} ${d}`).toBe(oddsAt(d)); expect(new Set(all).size).toBe(all.length); for (const q of o) for (const a of q.odds) { expect(ODDS[a].at).toBeLessThanOrEqual(d); for (const b of q.odds) expect(ODDS[a].not?.includes(b) ?? false).toBe(false); expect(!!q.hunter).toBe(q.odds.includes("hunter")); } expect(new Set(o.map((q) => q.home)).size).toBe(3); expect(new Set(o.map((q) => q.pays.id)).size).toBe(3); }
  });
  it("are the same for one player and depth, others for another, and every condition comes up", () => { expect(deepOffers("a", 7)).toEqual(deepOffers("a", 7)); expect(deepOffers("a", 7)).not.toEqual(deepOffers("b", 7)); expect(deepOffers("a", 7)).not.toEqual(deepOffers("a", 8)); const seen = new Set<string>(); for (let d = 1; d <= 20; d++) for (const o of deepOffers("a", d)) for (const q of o.odds) seen.add(q); expect(seen.size).toBe(ODD_IDS.length); });
  it("the harder one pays in better things", () => { for (let d = 1; d < 30; d++) { const o = deepOffers("x", d), hard = o.map((q) => q.odds.reduce((a, k) => a + ODDS[k].hard, 0)); expect(hard[0]).toBeLessThanOrEqual(hard[1]); expect(hard[1]).toBeLessThanOrEqual(hard[2]); expect(["bronze", "marks"]).toContain(o[0].pays.id); expect(["gun", "core"]).toContain(o[2].pays.id); } });
  it("say what they do in plain words, with the numbers they have", () => { for (const o of Object.values(ODDS)) for (const t of [o.name, o.line, o.tip]) { expect(t, t).not.toMatch(/[\u2013\u2014!-]/); expect(t.length).toBeLessThan(110); } expect(ODDS.rearm.line).toContain(String(ODD.rearm.secs)); expect(ODDS.parade.line).toContain(String(ODD.parade.every)); for (const k of ["every", "run", "daze"] as const) expect(ODDS.farbell.line).toContain(String(ODD.farbell[k])); expect(ODD.thinair).toEqual({ hear: 0.5, see: 2 }); });
});

describe("the way down", () => {
  it("gets harder at every step, never by a leap, and in the end by numbers and not by health", () => {
    for (let d = 1; d < 200; d++) { expect(deepHp(d + 1)).toBeGreaterThan(deepHp(d)); expect(deepDmg(d + 1)).toBeGreaterThan(deepDmg(d)); expect(deepHp(d + 1) / deepHp(d)).toBeLessThan(1.09); const a = deepClimb(d), b = deepClimb(d + 1); for (const k of ["crowd", "odd", "quick"] as const) expect(b[k]).toBeGreaterThan(a[k]); expect(b.mend).toBeLessThan(a.mend); expect(recommendedPower(31 + d)).toBeGreaterThan(recommendedPower(30 + d)); }
    expect(deepHp(40) / deepHp(20)).toBeLessThan(1.4); expect(deepClimb(500).quick / deepClimb(1).quick).toBeLessThan(1.35);
  });
  it("every fifth depth is a landmark: the same name for all, two bosses or one with both halves", () => {
    for (let d = 1; d < 120; d++) { const l = landmarkAt(d); expect(!!l).toBe(d % 5 === 0); if (l) { expect(!!l.pair !== !!l.both).toBe(true); expect(FOES[l.boss].boss).toBe(true); if (l.both) expect((GATES[l.boss] ?? []).length).toBe(2); } } expect(new Set(Array.from({ length: 30 }, (_, i) => deepName(5 * (i + 1)))).size).toBe(30); expect(isLandmark(0)).toBe(false); expect(landmarkAt(50)!.name).toBe(LANDMARK_NAMES[9]);
  });
  it("two bosses both have to fall before the tram can be called, and one with both halves shows what it learned at once", () => {
    const at = (depth: number) => { const r = startRun(deepSave(depth), { mode: "deep", level: 30 + depth, now: NOW, seed: 5 }); r.stop = 3; r.offers = makeOffers(r); return new Sim(pickOffer(r, 0)); };
    const s = at(5), l = landmarkAt(5)!, bs = s.foes.filter((f) => f.d.boss); expect(bs.map((f) => f.k).sort()).toEqual([l.boss, l.pair!].sort()); expect(s.sites.filter((q) => q.k === "boss").length).toBe(2); for (const f of bs) expect(s.playerField[s.cell(f.x, f.y)]).toBeLessThan(65535);
    const fall = (f: FoeE) => { f.b!.phase = 9; f.b!.room = 1e9; f.vuln = 5; f.stun = 5; f.plated = false; s.land(f, 1e9, "take", null, false, 0); }; fall(bs[0]); for (let i = 0; i < 30; i++) { s.draft = null; s.owed = 0; s.step(HOLD); } expect(s.jobDone).toBe(false); fall(bs[1]); for (let i = 0; i < 30; i++) { s.draft = null; s.owed = 0; s.step(HOLD); } expect(s.jobDone).toBe(true);
    const t = at(10), b = t.foes.find((f) => f.d.boss)!; expect(b.k).toBe(landmarkAt(10)!.boss); expect(b.b!.phase).toBe(2);
  });
});

describe("each does what its line says", () => {
  it("they get up once, unless a bell rings close by", () => {
    const s = street(["rise"]), f = put(s, "drifter", 4, 0, St.idle); kill(s, f); const n = run(s, 3); expect(n["s:rise"]).toBe(1); const g = s.foes.find((q) => q.again)!; expect(g.hp).toBeLessThan(g.max * 0.5); kill(s, g); expect(run(s, 3)["s:rise"]).toBeUndefined();
    const t = street(["rise"]), h = put(t, "drifter", 4, 0, St.idle); t.thrown.push({ id: 900, k: "bell", bell: "hand", x: 22, y: 22, sx: 22, sy: 22, tx: 27, ty: 22, t: 0, T: 0.1, small: false }); run(t, 0.3); kill(t, h); expect(run(t, 3)["s:rise"]).toBeUndefined(); expect(t.foes.length).toBe(0);
    const u = street([]); kill(u, put(u, "drifter", 4, 0, St.idle)); expect(run(u, 3)["raise"]).toBeUndefined();
  });
  it("every lamp is out, a kill lights the nearest, and they are weaker in its light", () => {
    const s = street(["spark"], { lamps: true }), first = s.zone.lamps.map((l, i) => ({ l, i })).filter((q) => q.l.c !== 1); expect(first.length).toBeGreaterThan(2); expect(first.every((q) => !s.lampsOn[q.i])).toBe(true); expect(s.on("blackout")).toBe(true);
    const { l, i } = first[0]; s.x = l.x + 7; s.y = l.y; (s as any).refreshField(true); const d = s.addFoe("drifter", l.x + 1, l.y, St.idle)!; (s as any).hashFoes(); kill(s, d); expect(s.lampsOn[i]).toBe(true); const a = s.addFoe("slab", l.x - 1, l.y, St.idle)!, b = s.addFoe("slab", l.x + 30 > s.w - 4 ? l.x - 30 : l.x + 30, l.y, St.idle)!; a.stun = b.stun = 9; run(s, 0.6); const w = (f: FoeE) => s.weigh(f, "take", null, false); expect(w(a) / w(b)).toBeCloseTo(ODD.spark.more); a.stun = 99; run(s, ODD.spark.secs + 1); expect(s.lampsOn[i]).toBe(false);
  });
  it("drums, cars and pipes are ready again after 25 seconds", () => {
    const s = street(["rearm"]), mk = (k: "drum" | "car" | "gas", x: number) => { s.haz.push({ i: s.haz.length, k, x, y: 40.5, r: 0, hp: k === "car" ? 70 : 18, st: 0, t: 0, charge: 40, v: 0, uses: k === "gas" ? 1 : 1, vx: 0, vy: 0, cells: [] }); return s.haz[s.haz.length - 1]; }, d = mk("drum", 10.5), c = mk("car", 22.5), g = mk("gas", 36.5); for (const h of [d, c, g]) { s.hurtHaz(h, 999, 0); s.hurtHaz(h, 999, 0); }
    run(s, 8); expect([d.st, c.st, g.st]).toEqual([2, 4, 2]); expect(s.solid[s.cell(d.x, d.y)]).toBe(0); run(s, 26); expect([d.st, c.st, g.st]).toEqual([0, 0, 0]); expect(d.hp).toBe(18); expect(s.solid[s.cell(d.x, d.y)]).toBe(2); s.hurtHaz(d, 999, 0); expect(run(s, 0.5)["blast"]).toBe(1);
    const t = street([]); t.haz.push({ ...d, st: 2, hp: 0 }); run(t, 40); expect(t.haz[0].st).toBe(2);
  });
  it("sound carries half as far, and they see twice as far", () => {
    const reach = (odds: OddId[]) => { let r = 0; for (let d = 2; d < 24; d += 0.5) { const s = street(odds), f = put(s, "drifter", d, 0, St.idle); f.face = 0; s.noise(s.x, s.y, 14, "gun", 2, 3, 0); if (f.st === St.lure) r = d; } return r; }; expect(reach(["thinair"])).toBeCloseTo(reach([]) / 2, 0);
    const see = (odds: OddId[]) => { let r = 0; for (let d = 2; d < 22; d += 0.5) { const s = street(odds), f = put(s, "drifter", d); f.st = St.idle; s.mag = 2; if (s.sense(f, d, -d, 0)) r = d; } return r; }; expect(see([])).toBeLessThan(8); expect(see(["thinair"])).toBe(10);
  });
  it("a boss hunts from the first stop, keeps its wounds, and does not come back once it is down", () => {
    const s = street(["hunter"], { hunter: "sexton" }); expect(run(s, ODD.hunter.at - 1)["boss"]).toBeUndefined(); run(s, 2); const f = s.foes.find((q) => q.k === "sexton")!; expect(f).toBeTruthy(); f.hp = f.max * 0.4; expect(s.result().hunter).toBeCloseTo(0.4, 2);
    const t = street(["hunter"], { hunter: "sexton", hunt: 0.4 }); run(t, ODD.hunter.at + 0.2); const g = t.foes.find((q) => q.k === "sexton")!; expect(g.hp / g.max).toBeCloseTo(0.4, 2); g.b!.phase = 9; t.land(g, 1e9, "take", null, false, 0); expect(t.result().hunter).toBe(0); const u = street(["hunter"], { hunter: "sexton", hunt: 0 }); expect(run(u, 40)["boss"]).toBeUndefined();
    const r = startRun(deepSave(), { mode: "deep", level: 31, now: NOW, seed: 3 }); setOdds(r, ["hunter"]); expect(pickOffer(r, 0).hunt).toBe(1); applyResult(r, { ...fakeZone(configOf(r)), hunter: 0.35 }); expect(pickOffer(r, 0).hunt).toBe(0.35);
  });
  it("those after you turn to the loudest sound, and a loud gun is one", () => {
    const hold = (odds: OddId[]) => { const s = street(odds), f = put(s, "drifter", 7); s.noise(s.x, s.y + 14, 30, "alarm", 2.3, 9, 0); f.st = St.hunt; f.lost = 0; run(s, 1); return f.st; }; expect(hold(["loudest"])).toBe(St.lure); expect(hold([])).toBe(St.hunt);
    const s = street(["loudest"]), f = put(s, "drifter", 7); s.blast(s.x + 14, s.y, 3, 1, "drum"); f.st = St.hunt; run(s, 0.6); expect(f.st).toBe(St.lure); expect(s.attrById(f.attr)!.x).toBeCloseTo(s.x + 14, 0);
  });
  it("the tram stops somewhere else once the job is done, and again when it leaves without you", () => {
    const s = street(["astray"]), was = { ...s.zone.exit }; run(s, 1); expect(s.zone.exit).toEqual(was); s.exitOpen = s.jobDone = true; run(s, 0.1); const one = { ...s.zone.exit }; expect(Math.hypot(one.x - was.x, one.y - was.y)).toBeGreaterThan(6); expect(s.playerField[s.cell(one.x, one.y)]).toBeLessThan(65535); s.tramAt = s.t + 1; run(s, 0.2); s.tramAt = -1; run(s, 0.1); expect(Math.hypot(s.zone.exit.x - one.x, s.zone.exit.y - one.y)).toBeGreaterThan(6); expect(zone.exit).toEqual(was);
  });
  it("everyone is hurt more easily", () => { const s = street(["thinskin"]), t = street([]), hurt = (q: Sim) => { const f = put(q, "drifter", 5), h = f.hp; q.hurtFoe(f, 10, "shot", null); const a = h - f.hp, p = q.hp; q.damage(10, null, "slam"); return [a, p - q.hp]; }, [a, b] = hurt(s), [c, d] = hurt(t); expect(a / c).toBeCloseTo(ODD.thinskin.them, 1); expect(b / d).toBeCloseTo(ODD.thinskin.you, 1); });
  it("they are slow in front of you and quick behind you", () => { const go = (odds: OddId[], face: number) => { const s = street(odds); s.face = face; const f = put(s, "drifter", 9); f.sp = 3; run(s, 1); return 9 - far(s, f); }; const base = go([], 0); expect(go(["faced"], 0) / base).toBeLessThan(0.65); expect(go(["faced"], Math.PI) / base).toBeGreaterThan(1.2); });
  it("health runs down slowly but never all the way, and a kill gives some back", () => { const s = street(["leak"]); run(s, 10); expect(s.hp / s.maxHp).toBeCloseTo(1 - ODD.leak.drain * 10, 2); const h = s.hp; kill(s, put(s, "drifter", 5)); expect(s.hp - h).toBeCloseTo(s.maxHp * ODD.leak.give, 3); s.hp = s.maxHp * 0.26; run(s, 30); expect(s.hp / s.maxHp).toBeCloseTo(ODD.leak.floor, 2); s.hp = s.maxHp * 0.1; run(s, 2); expect(s.hp / s.maxHp).toBeGreaterThanOrEqual(0.0999); });
  it("a column crosses every 50 seconds", () => { const s = street(["parade"]); let t = 0; const when: number[] = []; while (t < 125) { const n = run(s, 1); t++; if (n["event"]) when.push(t); s.foes = s.foes.filter((f) => f.st === St.march).slice(0, 0); } expect(when.length).toBe(3); expect(when[1] - when[0]).toBeGreaterThanOrEqual(49); expect(when[1] - when[0]).toBeLessThanOrEqual(51); });
  it("the ground burns where they fall", () => { const s = street(["ashes"]), f = put(s, "drifter", 5); kill(s, f); expect(s.fires.length).toBe(1); const g = put(s, "drifter", 5); g.stun = 9; const h = g.hp; run(s, 1); expect(g.hp).toBeLessThan(h); run(s, 2.5); expect(s.fires.length).toBe(0); });
  it("a far bell: they run for 8 seconds, then stand dazed for 4", () => { const s = street(["farbell"]), f = put(s, "drifter", 16, 0, St.hunt); f.sp = 1; run(s, ODD.farbell.first - 2); f.x = s.x + 16; f.st = St.hunt; f.lost = -99; const n = run(s, 3); expect(n["s:farbell"]).toBe(1); expect(s.strange!.running).toBeGreaterThan(0); const m = run(s, 7.5); expect(m["s:dazed"]).toBe(1); expect(f.stun).toBeGreaterThan(2); });
  it("shots hardly hurt the ones near a tough one, blasts and takedowns do", () => { const s = street(["ward"]), a = put(s, "drifter", 6), k = put(s, "slab", 8), b = put(s, "drifter", -9); for (const q of [a, k, b]) q.stun = 9; run(s, 0.4); const w = (f: FoeE, how: string) => s.weigh(f, how, null, false); expect(w(a, "shot")).toBeCloseTo(ODD.ward.through); expect(w(b, "shot")).toBe(1); expect(w(a, "blast")).toBe(1); kill(s, a); expect(a.dead).toBe(true); const c = put(s, "drifter", 6); c.stun = 9; kill(s, k); run(s, 0.6); expect(w(c, "shot")).toBe(1); });
  it("hardly a plain Drifter among them, and fewer in all", () => { const mix = (odds: OddId[]) => { const s = street(odds, { packs: true }); s.stir = 2; for (let i = 0; i < 6; i++) s.spawnPack(30, { x: 40, y: 40 }); const n = s.foes.length; return { n, plain: s.foes.filter((f) => f.k === "drifter").length / n }; }, a = mix(["oddones"]), b = mix([]); expect(a.plain).toBeLessThan(b.plain * 0.5); expect(a.n).toBeLessThan(b.n); });
  it("adds to the score by as much as it says", () => { const s = street(["rise"]); s.sc.kills = 1000; expect(s.score().parts.rules).toBe(300); });
});
const configOf = (r: Run): any => ({ spec: r.current!.spec, finds: r.finds, level: r.lv, rerolls: r.rerolls, weapons: r.weapons, bell: r.bell, gadget: r.gadget });

describe("a ride", () => {
  /** strong enough that it is the job and not the fight that is being tried */
  const strong = (r: Run) => { r.stats = { ...statsAt(30, 1), dmg: 160, hp: 220 }; return r; };
  for (const odd of ODD_IDS) it(`can be finished with ${ODDS[odd].name.toLowerCase()}`, () => {
    let won = 0; const N = 4; for (let i = 0; i < N; i++) { const r = strong(setOdds(startRun(deepSave(3), { mode: "deep", level: 33, now: NOW, seed: 100 + i * 7 }), [odd])); let ok = true; for (let q = 0; q < 1 && ok; q++) { const s = new Sim(pickOffer(r, i % r.offers.length)), b = new HumanBot(HUMANS.ace, i * 3 + q); while (!s.over && s.t < 600) s.step(b.input(s)); expect(s.over, `${odd} ${i} ${r.current!.spec.job} on ${r.current!.spec.layout}`).not.toBe(""); applyResult(r, s.result()); ok = r.over === ""; } if (ok) won++; } expect(won).toBeGreaterThanOrEqual(3);
  }, 170000);
  it("plays back exactly, stop after stop, three conditions at once", () => {
    for (const odds of [["rise", "spark", "ward"], ["hunter", "astray", "ashes"], ["loudest", "farbell", "rearm"], ["thinair", "faced", "leak"], ["parade", "oddones", "thinskin"]] as OddId[][]) {
      const r = setOdds(startRun(deepSave(11), { mode: "deep", level: 42, now: NOW, seed: 77 }), odds), first: Run = JSON.parse(JSON.stringify(strong(r))); for (let q = 0; q < 2 && !r.over; q++) { const c = pickOffer(r, 0), s = new Sim(c), b = new Bot(BOTS[BOTS.length - 1], 4), rec = new Recorder(); while (!s.over && s.t < 150) { const i = b.input(s); rec.add(i); s.step(i); } if (!s.over) { const i = { ...NO_INPUT, b: B.quit }; rec.add(i); s.step(i); } const t = new Sim(JSON.parse(JSON.stringify(c))); for (const i of readInputs(rec.text())) t.step(i); expect(t.hash(), odds.join()).toBe(s.hash()); expect(t.result()).toEqual(s.result()); applyResult(r, s.result(), rec.text()); }
      const p = retrace(first, r)!; expect(p).not.toBeNull(); p.configs.forEach((c, i) => { const t = new Sim(c); for (const q of readInputs(p.inputs[i])) t.step(q); expect(t.result()).toEqual(r.played[i].result); });
    }
  }, 170000);
  it("is the same ride from the same seed and choice, and another from another choice", () => { const a = startRun(deepSave(), { mode: "deep", level: 31, now: NOW, seed: 5, pact: 2 }), b = startRun(deepSave(), { mode: "deep", level: 31, now: NOW + 9e6, seed: 5, pact: 2 }); expect(b).toEqual(a); expect(startRun(deepSave(), { mode: "deep", level: 31, now: NOW, seed: 5, pact: 0 }).offers).not.toEqual(a.offers); expect(startRun(deepSave(), { mode: "deep", level: 31, now: NOW, seed: 5, pact: 99 }).pact!.i).toBe(2); expect(startRun(deepSave(), { mode: "deep", level: 31, now: NOW, seed: 5, pact: NaN }).pact!.i).toBe(0); });
  it("takes the crew along, all three", () => { const s = deepSave(4), g = new Rng(3, "p"); s.depot.bunkhouse = 7; for (let i = 1; i < 4; i++) { const p = newPerson(g, i, 20, s.people); s.people.push(p); expect(askAlong(s, p.id)).toBe(""); } const r = startRun(s, { mode: "deep", level: 34, now: NOW, seed: 5 }), c = pickOffer(r, 0); expect(c.crew!.map((m) => m.id)).toEqual([1, 2, 3]); const t = new Sim(c); expect(t.crew.length).toBe(3); expect(t.foes.length).toBeGreaterThan(10); });
  it("no street has a rule that a condition bars", () => { for (let i = 0; i < 60; i++) for (const k of ["spark", "thinair", "astray"] as OddId[]) { const r = setOdds(startRun(deepSave(2), { mode: "deep", level: 32, now: NOW, seed: i }), [k]); for (const o of r.offers) for (const q of o.spec.rules) expect(ODDS[k].bars).not.toContain(q); } });
});

describe("what it pays", () => {
  const ride = (s: Save, depth: number, pact = 0, end = "") => { const r = startRun(s, { mode: "deep", level: 30 + depth, now: NOW, seed: 40 + depth, pact }); while (!r.over) { pickOffer(r, 0); applyResult(r, fakeZone(configOf(r), end && r.stop === 3 ? end : undefined)); } return r; };
  it("the first time down pays the offer, once, and starts at any depth up to the deepest", () => {
    for (let i = 0; i < 3; i++) { const s = deepSave(3), pays = deepOffers(s.id, 4)[i].pays, r = ride(s, 4, i), was = { cores: s.cores, junk: s.junk.length, guns: s.items.filter((q) => q.slot === "tool").length }, h = bank(s, r); expect(h.deep).toMatchObject({ depth: 4, first: true, pays, chest: false }); expect(s.deepest).toBe(4); expect(h.opened).toContain("Depth 4 reached"); if (pays.id === "junk") expect(s.junk.length - was.junk).toBeGreaterThanOrEqual(pays.n); if (pays.id === "core") expect(h.cores).toBeGreaterThanOrEqual(3); if (pays.id === "gun") { const g = h.guns.find((q) => q.isNew)!.item; expect(g.weld!.parts.length + (g.weld!.b ? 1 : 0)).toBeGreaterThan(0); expect(g.lv).toBeLessThanOrEqual(levelCap(g.tier)); }
      const again = bank(s, ride(s, 4, i)); expect(again.deep).toMatchObject({ first: false, pays: null }); expect(again.opened).toEqual([]); const low = bank(s, ride(s, 2, i)); expect(low.deep!.first).toBe(false); expect(s.deepest).toBe(4); }
  });
  it("a landmark pays its chest, and at 5, 10, 20, 30 and 50 a title and a plate that can be worn and change nothing else", () => {
    for (const d of DEEP_MARKS) { const s = deepSave(d - 1), h = bank(s, ride(s, d)), t = DEEP_TITLES[d]; expect(h.deep).toMatchObject({ chest: true, title: t.name, plate: `plate_${t.id}` }); expect(TITLES[t.id].name).toBe(t.name); expect(LOOK[`plate_${t.id}`].cents).toBeUndefined(); expect(wear(s, `plate_${t.id}`, true)).toBe(""); expect(wear(s, `title:${t.id}`, true)).toBe(""); const back = loadSave(JSON.stringify(s))!; expect(back.cosmetics.plate).toBe(`plate_${t.id}`); expect(back.deepest).toBe(d); }
    expect(loadSave(JSON.stringify(deepSave(12)))!.cosmetics.owned).toEqual(expect.arrayContaining(["plate_deep_5", "title:deep_10"]));
  });
  it("a fall or an early end pays no depth", () => { const s = deepSave(4), h = bank(s, ride(s, 5, 0, "lose")); expect(h.deep).toBeUndefined(); expect(s.deepest).toBe(4); });
  it("scrap all but stops growing, gear stays under its cap, and finds get better", () => { expect(yieldAt(1000) / yieldAt(30)).toBeLessThan(1.11); for (const d of [1, 12, 80]) { const s = deepSave(d), h = bank(s, ride(s, d)); for (const q of h.items) expect(q.item.lv).toBeLessThanOrEqual(levelCap(q.item.tier)); } expect(deepLuck(1)).toBeLessThan(0.1); expect(deepLuck(12)).toBe(0.5); expect(deepLuck(500)).toBeLessThan(1); });
  it("the board ranks by depth, then by score", () => { const a = ride(deepSave(4), 4), b = ride(deepSave(5), 5); expect(boardValue("deep", b)!).toBeGreaterThan(boardValue("deep", a)!); expect(showValue("deep", boardValue("deep", b)!)).toBe("Depth 5"); expect(boardValue("deep", ride(deepSave(5), 5, 0, "lose"))).toBeNull(); });
});
