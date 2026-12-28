/** The round that made the street push back: quiet play, breakers that trip, bursting bells, the doors, one last box, and streets that differ. */
import { describe, expect, it } from "vitest";
import { Bot, GHOST, HumanBot, HUMANS } from "../src/core/bot";
import { B, type Input } from "../src/core/contract";
import { DRUM_R } from "../src/core/data";
import { buildZone } from "../src/core/gen/build";
import { twistOf } from "../src/core/levels";
import { NO_INPUT, Recorder, replayZone } from "../src/core/replay";
import { Sim, St, type Ev } from "../src/core/sim";
import { setup } from "./play_kit";

const D = (a: { x: number; y: number }, b: { x: number; y: number }) => Math.hypot(a.x - b.x, a.y - b.y);
/** a zone with nobody in it and nothing planned */
const bare = (seed = 700, job: Parameters<typeof setup>[1] = "power", line = 6) => { const s = new Sim(setup(seed, job, [], { bell: "hand", weapons: ["nailer", "crossbow"], ringer: "wren" }, line)); s.events = []; s.street.list = []; s.foes = []; return s; };
const put = (s: Sim, p: { x: number; y: number }) => { const o = s.landing(p.x, p.y); s.x = s.px = o.x; s.y = s.py = o.y; };
const step = (s: Sim, i: Partial<Input> = {}): Ev[] => { s.hp = s.maxHp; s.step({ ...NO_INPUT, b: B.hold, pick: s.held ? 5 : 0, ...i }); return s.ev.map((e) => ({ ...e })); };
const wait = (s: Sim, secs: number, each: () => void = () => {}) => { const out: Ev[] = []; for (let k = 0; k < secs * 30 && !s.over; k++) { each(); out.push(...step(s)); } return out; };
const crowd = (s: Sim, p: { x: number; y: number }, n: number, r = 1.2, st = St.idle) => Array.from({ length: n }, (_, i) => s.addFoe("drifter", p.x + Math.cos(i * 2.4) * r * Math.sqrt((i + 0.5) / n), p.y + Math.sin(i * 2.4) * r * Math.sqrt((i + 0.5) / n), st)!);
const far = (s: Sim) => s.zone.gathers.filter((q) => D(q, s) > 25)[0] ?? s.zone.exit;

describe("quiet play", () => {
  it("sends packs to where you were last heard, and says so", () => {
    const s = bare(), was = { x: s.x, y: s.y }; s.noise(s.x, s.y, 12, "gun", 2, 1, 0, { byPlayer: true }); put(s, far(s)); s.quietT = 5; s.ev = []; s.spawnPack(10);
    const e = s.ev.find((q) => q.t === "quietpack")!; expect(D(e as never, was)).toBeLessThan(0.1); const f = s.foes.find((q) => q.st === St.lure)!; expect(D(s.attrById(f.attr)!, was)).toBeLessThan(0.1);
    s.quietT = 0; s.foes = []; s.ev = []; s.spawnPack(10); expect(s.ev.some((q) => q.t === "quietpack")).toBe(false); expect(D(s.attrById(s.foes[0].attr)!, s)).toBeLessThan(6);
  });
  it("lets a careful step reach someone from behind", () => {
    let got = 0; for (let k = 0; k < 8; k++) { const s = bare(710 + k), g = far(s); put(s, g); const f = s.addFoe("drifter", s.x + 3.4, s.y, St.idle)!; let ok = false; for (let i = 0; i < 90 && !ok; i++) { f.st = f.st === St.idle ? St.idle : f.st; f.face = 0; f.vx = f.vy = 0; f.t = 9; f.wa = -99; ok = step(s, { mag: 1, dir: 0 }).some((e) => e.t === "takedown"); } if (ok) got++; } expect(got).toBeGreaterThan(6);
  });
  it("can carry a whole job", () => {
    for (const job of ["power", "quiet"] as const) { let won = 0, loud = 0, all = 0; for (let k = 0; k < 5; k++) { const s = new Sim(setup(720 + k, job, [], { weapons: ["crossbow", "nailer"], foeDmg: 0.6, foeHp: 0.8 }, 4)), b = new Bot(GHOST, k + 1); while (!s.over && s.t < 500) { s.step(b.input(s)); all++; if (s.quietT < 4) loud++; } if (s.over === "cleared") won++; } expect(won, job).toBeGreaterThan(1); expect(loud / all, job).toBeLessThan(job === "quiet" ? 0.45 : 0.65); }
  }, 60_000);
});
describe("things that go wrong", () => {
  it("a crowded breaker trips back, twice at most, and never once the job is done", () => {
    const s = bare(), qs = s.sites.filter((q) => q.k === "breaker"), pile = (q: { x: number; y: number }) => { const l = crowd(s, q, 7, 1); return () => { s.foes = l; for (const f of l) { f.hp = 1e6; f.stun = 9; f.x = f.px; f.y = f.py; } }; }; put(s, s.zone.start);
    for (let n = 0; n < 3; n++) { qs[0].done = true; const ev = wait(s, 8, pile(qs[0])); expect(ev.some((e) => e.t === "tripped" && e.k === "breaker")).toBe(n < 2); expect(qs[0].done).toBe(n > 1); }
    const z = bare(701), q = z.sites.filter((o) => o.k === "breaker"); for (const o of q) o.done = true; step(z); expect(z.jobDone).toBe(true); const l = crowd(z, q[0], 7, 1); for (let k = 0; k < 240; k++) { z.foes = l; for (const f of l) { f.stun = 9; f.x = f.px; f.y = f.py; } step(z); } expect(q[0].done).toBe(true); expect(z.trips).toBe(0);
  });
  it("a survivor lost costs four tenths", () => { const pay = [false, true].map((dead) => { const s = bare(702, "escort"); s.allies[0].found = true; put(s, s.zone.exit); if (dead) s.allies[1].dead = true; for (const a of s.allies) if (!a.dead) { a.found = true; a.x = a.px = s.x; a.y = a.py = s.y; } step(s); step(s); expect(s.jobDone).toBe(true); return s.sc.job - (dead ? 0 : 0); }); expect(pay[1]).toBeLessThan(pay[0] * 0.65); });
});
describe("new moves", () => {
  const rung = () => { const s = bare(703); put(s, s.zone.gathers[0]); s.bellCharges = 1; step(s, { b: B.hold | B.bell, dist: 20, aim: 0 }); for (let k = 0; k < 40 && !s.bells.length; k++) step(s); return s; };
  it("shatter: only a bell that has rung a second, with no charge left", () => {
    const s = rung(); expect(s.bells.length).toBe(1); expect(s.canShatter).toBe(false); step(s, { b: B.hold | B.bell }); expect(s.bells.length).toBe(1); wait(s, 1.1); expect(s.canShatter).toBe(true); s.bellCharges = 1; expect(s.canShatter).toBe(false); s.bellCharges = 0;
    const q = s.bells[0], l = crowd(s, q, 6, 1.5); step(s); const cd = s.bellCd, ev = step(s, { b: B.hold | B.bell }), e = ev.find((o) => o.t === "shatter")!; expect(e.n).toBe(6); expect(e.r).toBe(3.5); expect(l.every((f) => f.dead)).toBe(true); expect(s.bells.length).toBe(0); expect(ev.some((o) => o.t === "bellend")).toBe(true); expect(s.bellCd).toBeLessThan(cd - 3.5);
  });
  it("encore: seven with one blast gives a charge back, but not twice in a row", () => {
    const s = bare(704); const g = far(s); const go = (n: number) => { s.foes = []; const l = crowd(s, g, n, 1.5); step(s); s.ev = []; s.blast(g.x, g.y, DRUM_R, 900, "drum"); void l; return s.ev.find((e) => e.t === "encore"); };
    s.bellCharges = 0; s.toll = 0; expect(go(5)).toBe(undefined); expect(go(9)!.n).toBeGreaterThan(6); expect(s.bellCharges).toBe(1); expect(s.toll).toBeGreaterThan(0.2); s.bellCharges = 0; expect(go(9)).toBe(undefined);
  });
  it("doors: staying while the tram waits pays, up to sixty percent, and brings more of them", () => {
    const s = bare(705); for (const q of s.sites) q.done = true; put(s, s.zone.exit); while (s.tramAt < 0) { s.foes = []; step(s); } s.last = null; const out = (r: number) => { for (let a = 0; a < 16; a++) { const p = { x: s.zone.exit.x + Math.cos(a) * r, y: s.zone.exit.y + Math.sin(a) * r }, o = s.landing(p.x, p.y); if (D(o, s.zone.exit) > 3.4 && D(o, s.zone.exit) < 11) return put(s, o); } }; out(6);
    while (!s.tramHere) { s.foes = []; step(s); } const n: number[] = []; for (let k = 0; k < 30 * 16; k++) { s.foes = []; for (const e of step(s)) if (e.t === "doors") n.push(e.n!); } expect(n).toEqual([12, 24, 36, 48, 60]); const was = s.sc.job; put(s, s.zone.exit); step(s); expect(s.over).toBe("cleared"); expect(s.sc.job).toBeCloseTo(was * 1.6, 3);
  });
  it("one last thing: a box well off the way, open for a while, with two things to choose from", () => {
    let seen = 0, runs = 0, opened = 0, gone = 0; for (let k = 0; k < 24; k++) {
      const s = bare(730 + k); for (const q of s.sites) q.done = true; const from = { x: s.x, y: s.y }; runs++; const e = step(s).find((q) => q.t === "lastthing"); if (!e) continue; seen++; expect(e.n).toBe(35); expect(D(e as never, from)).toBeGreaterThan(14); expect(s.playerField[s.cell(e.x!, e.y!)]).toBeLessThan(65535);
      if (k % 2) { put(s, s.last!); const ev = step(s); expect(ev.some((q) => q.t === "lastopen")).toBe(true); expect(s.last).toBe(null); expect(s.picks.filter((p) => (p.k === "gun" || p.k === "part") && D(p, s) < 4).length).toBeGreaterThan(0); expect(s.foes.length).toBeGreaterThan(8); opened++; }
      else { const ev = wait(s, 36, () => { s.foes = []; }); expect(ev.some((q) => q.t === "lastgone")).toBe(true); gone++; }
    } expect(seen).toBeGreaterThan(runs * 0.3); expect(seen).toBeLessThan(runs); expect(opened * gone).toBeGreaterThan(0);
    const c = setup(1, "power", [], {}, 1); c.spec.stop = 0; const s = new Sim(c); for (const q of s.sites) q.done = true; expect(wait(s, 1).some((e) => e.t === "lastthing")).toBe(false);
  });
  it("a dash with no direction goes on along the last steps, or away from whoever is close", () => { const s = bare(706); put(s, s.zone.gathers[0]); s.walkA = 1; s.face = 4; step(s, { b: B.hold | B.dash }); expect(s.dashA).toBe(1); s.dashCd = s.dashT = 0; const f = s.addFoe("drifter", s.x + 1.5, s.y, St.hunt)!; f.stun = 5; const a = Math.atan2(s.y - f.y, s.x - f.x); step(s, { b: B.hold | B.dash }); expect(Math.cos(s.dashA - a)).toBeCloseTo(1, 2); });
  it("choices wait for room to breathe, eight seconds at most", () => { const s = bare(707); const f = s.addFoe("drifter", s.x + 3, s.y, St.hunt)!; s.openDraft(); expect(s.draft).toBe(null); expect(s.owed).toBe(1); let at = -1; for (let k = 0; k < 300 && at < 0; k++) { s.foes = [f]; f.stun = 9; f.st = St.hunt; f.x = s.x + 3; f.y = s.y; s.step({ ...NO_INPUT, b: B.hold }); if (s.draft) at = s.t; } expect(at).toBeGreaterThan(7.5); expect(at).toBeLessThan(9); });
});
describe("streets that differ", () => {
  const zone = (layout: string, biome: string, seed: number) => ({ seed, biome: biome as never, layout, job: "power" as const, rules: [], line: 10, mix: 0, time: 0 }), sum = (layout: string, biome: string, f: (z: ReturnType<typeof buildZone>) => number) => { let n = 0; for (let k = 0; k < 6; k++) n += f(buildZone(zone(layout, biome, 9100 + k * 31))); return n / 6; };
  it("full has many asleep, open has few, rich has twice the loot", () => {
    const naps = (z: ReturnType<typeof buildZone>) => z.foes.filter((f) => f.sleep).length, plain = sum("square", "oldtown", naps); expect(twistOf("square")).toBe(null); expect(sum("cathedral", "oldtown", naps)).toBeGreaterThan(plain * 1.4); expect(sum("crescent", "rows", naps)).toBeLessThan(plain * 0.75);
    expect(sum("market", "oldtown", (z) => z.caches.length)).toBeGreaterThan(sum("square", "oldtown", (z) => z.caches.length) * 1.5);
  });
  const sim = (layout: string, biome: string, k = 0) => { const c = setup(760 + k, "power", [], { ringer: "wren" }, 10); c.spec.layout = layout; c.spec.biome = biome as never; return new Sim(c); };
  it("a den has two leaders with a gun each, an echo carries, and both ends means both", () => {
    const d = sim("yard", "switchyard"); expect(d.foes.filter((f) => f.lead && f.gun).length).toBe(2); const f = d.foes.find((q) => q.lead)!, name = f.gun!.a; d.hurtFoe(f, 1e9, "shot", null); expect(d.picks.some((p) => p.k === "gun" && p.gun!.a === name)).toBe(true);
    const e = sim("station", "switchyard"); e.noise(e.x, e.y, 8, "gun", 2, 1, 0, { byPlayer: true }); expect(e.attrs.find((a) => a.kind === "gun")!.r).toBeCloseTo(10);
    let two = 0; for (let k = 0; k < 7; k++) { const s = sim("canal", "oldtown", k); s.events = []; s.street.list = []; let h: Ev | undefined; for (let i = 0; i < 30 * 70 && !h; i++) { s.foes = []; s.quietT = 0; h = step(s).find((q) => q.t === "horde"); } expect(h).toBeDefined(); if (s.horde.two) { two++; const a = Math.atan2(s.horde.y - s.y, s.horde.x - s.x), b = Math.atan2(s.horde.two.y - s.y, s.horde.two.x - s.x); expect(Math.cos(a - b)).toBeLessThan(0.2); } } expect(two).toBeGreaterThan(1);
  });
  it("the very first stop starts small, with a lesson asleep by a drum", () => { for (let k = 0; k < 5; k++) { const c = setup(780 + k, "power", [], {}, 1, "oldtown"); c.spec.stop = 0; const z = buildZone(c.spec), later = buildZone({ ...c.spec, stop: 1 }); expect(z.foes.length).toBeLessThan(later.foes.length * 0.8); expect(z.hazards.some((h) => h.k === "drum" && z.foes.filter((f) => f.sleep && D(f, h) < 3.8).length >= 5)).toBe(true); } });
});
it("runs on every kind of street play back exactly, fingerprint included", () => {
  for (const [k, [layout, biome]] of ([["cathedral", "oldtown"], ["crescent", "rows"], ["canal", "oldtown"], ["station", "switchyard"], ["market", "oldtown"], ["yard", "switchyard"]] as const).entries()) {
    const c = setup(800 + k, k % 2 ? "gather" : "power", [], { foeDmg: 0.5 }, 9); c.spec.layout = layout; c.spec.biome = biome; const s = new Sim(c), b = new HumanBot(HUMANS.average, k), rec = new Recorder(), keys: Input[] = []; while (!s.over) { const i = { ...b.input(s) }; if (s.t > 150) i.b |= B.quit; rec.add(i); keys.push(i); s.step(i); }
    expect(replayZone(c, rec.text()), layout).toEqual(s.result()); const t = new Sim(c); for (const i of keys) t.step(i); expect(t.hash(), layout).toBe(s.hash());
  }
}, 60_000);
