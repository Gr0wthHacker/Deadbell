/** The ten bosses: each part of a fight is reached, each trick works, nobody is stuck or hit without a warning, and every fight ends. */
import { describe, expect, it } from "vitest";
import { HumanBot, HUMANS } from "../src/core/bot";
import { hidden, isOpen, onLane, tramAt, WARN } from "../src/core/bosses";
import { B, FAR, AIM, type Input } from "../src/core/contract";
import { BIOMES, BOSS_IDS, FOES, type BiomeId, type FoeId, type WeaponId } from "../src/core/data";
import { LAYOUTS } from "../src/core/levels";
import { LINES } from "../src/core/lines";
import { GATES, HALF, inBlow, NEWT, TURN, type BlowK } from "../src/core/turns";
import { NO_INPUT, Recorder, replayZone } from "../src/core/replay";
import { St, Sim, type FoeE } from "../src/core/sim";
import { setup } from "./play_kit";

const NEW: FoeId[] = ["postmaster", "carousel", "diver", "understudy", "signalman", "hush"], breathe = () => new Promise((r) => setTimeout(r));
const cfgOf = (k: FoeId, seed: number, over = {}, line = LINES.find((l) => l.boss === k)!.n, biome?: BiomeId, layout?: string) => { const c = setup(seed, "boss", [], { ...over }, line, biome); c.spec.boss = k; if (layout) c.spec.layout = layout; return c; };
/** awake, close by, on open ground, with nobody else about */
function meet(k: FoeId, seed = 5, over = {}, line?: number): { s: Sim; f: FoeE } {
  const s = new Sim(cfgOf(k, seed, { weapons: ["repeater", "scattergun"], bell: "hand", gadget: "medkit", ringer: "mara", ...over }, line)); s.foes = s.foes.filter((q) => q.d.boss); const f = s.foes[0], g = [...s.zone.gathers].sort((a, b) => b.c - a.c)[0] ?? s.zone.exit, o = s.landing(g.x, g.y);
  s.x = s.px = o.x; s.y = s.py = o.y; const q = s.landing(o.x + 5, o.y); f.x = f.px = q.x; f.y = f.py = q.y; f.hitT = 0; f.st = St.hunt; return { s, f };
}
/** one tick with nobody else in the street, and a player who cannot fall */
const tick = (s: Sim, i: Partial<Input> = {}) => { s.foes = s.foes.filter((q) => q.d.boss); s.hp = s.maxHp; s.step({ ...NO_INPUT, b: B.hold, ...i }); };
const until = (s: Sim, ok: () => boolean, secs: number, i: () => Partial<Input> = () => ({})) => { const t = s.t; while (!ok() && s.t - t < secs) tick(s, i()); return ok(); };
const go = (s: Sim, x: number, y: number): Partial<Input> => { const dx = x - s.x, dy = y - s.y; return dx * dx + dy * dy < 0.06 ? {} : { dir: Math.round((Math.atan2(dy, dx) / (Math.PI * 2)) * 64) & 63, mag: 2 }; };
const saw = (s: Sim, t: string) => s.ev.some((e) => e.t === t);

describe("who waits", () => {
  it("is the one the line says, and all ten turn up", () => { expect(new Set(LINES.map((l) => l.boss))).toEqual(new Set(BOSS_IDS)); for (const k of BOSS_IDS) { const s = new Sim(cfgOf(k, 3)); expect(s.foes.filter((f) => f.d.boss).map((f) => f.k)).toEqual([k]); } });
  it("roars once, however it was woken", () => { for (const k of BOSS_IDS) { const { s } = meet(k); let n = 0; until(s, () => { if (saw(s, "boss")) n++; return false; }, 3); expect([k, n]).toEqual([k, 1]); } });
});

describe("a fight", () => {
  it("goes through every phase and ends, for someone who knows it", async () => {
    for (const k of BOSS_IDS) {
      await breathe(); const phases = new Set<number>(); let done = 0; for (let i = 0; i < 4 && done < 2; i++) { const c = cfgOf(k, 40 + i, { stats: { ...setup(1, "boss", []).stats, hp: 6, dmg: 3 } }), s = new Sim(c), b = new HumanBot(HUMANS.ace, i); while (!s.over && s.t < 420) { s.step(b.input(s)); for (const f of s.foes) if (f.b) phases.add(f.b.phase); if (saw(s, "bossdown")) { done++; break; } } }
      expect([k, done > 0]).toEqual([k, true]); expect([k, Math.max(...phases)]).toEqual([k, ["haulback", "choir", "lamplighter", "sexton"].includes(k) ? 1 : 2]);
    }
  }, 120_000);
  it("is not over in a moment, even with the strongest gun there is", () => {
    for (const k of BOSS_IDS) { const { s, f } = meet(k); let t = 0; while (!f.dead && t < 90) { tick(s); f.vuln = Math.max(f.vuln, 0.1); if (f.k === "haulback") f.plated = false; if (f.k === "sexton") f.stun = f.b!.hold = 0.2; if (f.b!.under) f.b!.under = false; s.hurtFoe(f, f.max * 0.003, "shot", null); t += 1 / 30; } expect(f.dead, k).toBe(true); expect(t, k).toBeGreaterThan(14); }
  });
  it("plays the same twice, and from a record", () => {
    for (const k of BOSS_IDS) { const run = () => { const c = cfgOf(k, 11), s = new Sim(c), b = new HumanBot(HUMANS.average, 3), r = new Recorder(); while (!s.over && s.t < 60) { const i = { ...b.input(s) }; if (s.t > 59) i.b |= B.quit; r.add(i); s.step(i); } return { c, h: s.hash(), r: s.result(), i: r.text() }; }; const a = run(), b = run(); expect(b.h).toBe(a.h); expect(b.r).toEqual(a.r); expect(replayZone(a.c, a.i)).toEqual(a.r); }
  });
  it("leaves nothing behind when it is over", () => { for (const k of NEW) { const { s, f } = meet(k); until(s, () => s.parcels.length + s.horses.length + s.lanes.length + s.pools.length + s.prints.length > 1, 14); s.foes = [f]; f.hp = 1; f.b!.phase = 2; f.b!.under = false; f.vuln = 9; f.b!.room = f.max; s.hurtFoe(f, f.max, "take", null); expect(f.dead, k).toBe(true); for (let i = 0; i < 200; i++) tick(s); expect([k, s.parcels.length, s.horses.length, s.lanes.length, s.pools.length, s.prints.length]).toEqual([k, 0, 0, 0, 0, 0]); } });
});

describe("every place and street", () => {
  it("has room for each of them: nobody ends in a wall, and nothing heavy comes unannounced", async () => {
    const plans = LAYOUTS.map((l) => l.id); let n = 0;
    for (const [i, id] of plans.entries()) for (const k of [NEW[i % 6], NEW[(i + 3) % 6]]) {
      await breathe(); const L = LAYOUTS[i], s = new Sim(cfgOf(k, 200 + i, {}, 30, L.biome, id)), b = new HumanBot(HUMANS.good, i), f = s.foes.find((q) => q.d.boss)!; const o = s.landing(f.x + 3, f.y); s.x = s.px = o.x; s.y = s.py = o.y; let bad = 0, soon = 0;
      while (!s.over && s.t < 26) { s.hp = Math.max(s.hp, s.maxHp * 0.8); s.step(b.input(s)); if (s.solid[s.cell(f.x, f.y)] === 1) bad++; for (const p of s.parcels) if (s.solid[s.cell(p.x, p.y)] === 1) bad++; for (const e of s.ev) if (e.t === "telegraph" && e.id === f.id && e.n! < WARN - 0.01) soon++; for (const l of s.lanes) if (l.at < 0 && l.n < WARN) soon++; if (f.dead) break; }
      expect([id, k, bad, soon]).toEqual([id, k, 0, 0]); n++;
    }
    expect(n).toBe(60); expect(new Set(LAYOUTS.map((l) => l.biome)).size).toBe(BIOMES.length);
  }, 120_000);
});

describe("the tricks", () => {
  it("Postmaster: a dash sends a parcel into it, and three split the bag", () => {
    const { s, f } = meet("postmaster"); expect(until(s, () => s.parcels.some((p) => p.air <= 0 && !p.root), 12)).toBe(true); const p = s.parcels.find((q) => q.air <= 0 && !q.root)!; f.x = f.px = p.x + 3; f.y = f.py = p.y; if (s.sol(Math.floor(f.x), Math.floor(f.y))) { f.x = f.px = p.x - 3; } const k = f.x > p.x ? 1 : -1; s.x = s.px = p.x - k * 0.9; s.y = s.py = p.y; s.dashCd = 0; p.left = 4; tick(s, { b: B.dash | B.hold, mag: 2, dir: k > 0 ? 0 : 32 }); expect(Math.abs(p.vx)).toBeGreaterThan(5);
    let hit = 0; until(s, () => { if (saw(s, "parcelhit")) hit++; return hit > 0; }, 2); expect(hit).toBeGreaterThan(0); expect(f.b!.hits).toBeGreaterThan(0); f.b!.hits = 2; s.parcels.push({ ...p, id: 9999, x: f.x, y: f.y, vx: 0, vy: 0, left: 0.02, root: true }); tick(s); expect(isOpen(f) && f.stun > 4).toBe(true);
  });
  it("Carousel: a stopped horse opens the ring and turns it round, and a bell makes a rider lean", () => {
    const { s, f } = meet("carousel"); until(s, () => s.horses.length === 4, 3); for (let i = 0; i < 30; i++) tick(s); const dir = f.b!.dir; const h = s.horses[0]; s.ev.length = 0; h.hp = -1; tick(s); expect(h.down).toBe(true); expect(f.b!.dir).toBe(-dir); expect(f.stun).toBeGreaterThan(2.8); until(s, () => f.stun <= 0, 6);
    const a = Math.atan2(f.y - s.y, f.x - s.x), d = Math.min(9, Math.hypot(f.x - s.x, f.y - s.y) + 1); s.bellCharges = 1; tick(s, { b: B.bell | B.hold, aim: Math.round((a / (Math.PI * 2)) * AIM + AIM) % AIM, dist: Math.round((d / 11) * FAR) }); expect(until(s, () => s.horses.some((q) => q.lean > 0), 3)).toBe(true);
  });
  it("Carousel: shots at the pole wear the nearest rider down first", () => { const { s, f } = meet("carousel"); until(s, () => s.horses.length === 4, 3); const hp = f.hp; s.hurtFoe(f, f.max * 0.02, "shot", 0); expect(s.horses.some((h) => h.hp < 1)).toBe(true); expect(hp - f.hp).toBeLessThan(f.max * 0.01); });
  it("Diver: it dives, comes up where you were, and is dazed under a drum, a car, a wire or ice", () => {
    for (const lid of ["drum", "car", "wire", "ice"]) {
      const { s, f } = meet("diver"); s.haz = []; expect(until(s, () => f.b!.under, 20)).toBe(true); expect(hidden(f)).toBe(true); const hp = f.hp; s.hurtFoe(f, 500, "shot", 0); expect(f.hp).toBe(hp);
      expect(until(s, () => f.b!.mode === "rise", 9)).toBe(true); const x = f.b!.ang, y = f.b!.rad; if (lid === "ice") s.pools.push({ id: 1, x, y, r: 2, want: 2, ice: 5, live: 0, by: f.id }); else s.haz.push({ i: 0, k: lid === "wire" ? "cable" : (lid as "drum"), x: x + 1, y, r: 0, hp: 50, st: 0, t: 0, charge: 40, v: 0, uses: 1, vx: 0, vy: 0, cells: [] });
      let bonk = false; until(s, () => { if (saw(s, "bonk")) bonk = true; return !f.b!.under; }, 3, () => go(s, x - 4, y)); expect([lid, bonk]).toEqual([lid, true]); expect(f.stun).toBeGreaterThan(3); expect(s.pools.length).toBeGreaterThan(0);
    }
  });
  it("Diver: a hose washes a pool away and cold shuts it", () => {
    const { s, f } = meet("diver"); void f; const p = { id: 1, x: s.x + 3, y: s.y, r: 2, want: 2, ice: 0, live: 0, by: f.id }; s.pools.push(p); s.kit.builds[0] = { ...s.kit.builds[0], a: "icebox" as WeaponId, parts: [], b: null } as never; s.sync(); s.wi = 0; s.ammo = [99, 9]; for (let i = 0; i < 50; i++) { f.x = s.x - 8; tick(s, { b: B.fire, aim: 0, dist: 30 }); } expect(p.ice).toBeGreaterThan(1);
  });
  it("Understudy: plays the gun you hold, and loses the part when you swap", () => {
    const { s, f } = meet("understudy"); expect(until(s, () => f.b!.gun === "repeater", 6)).toBe(true); expect(until(s, () => s.ev.some((e) => e.t === "act" && e.k === "repeater"), 8)).toBe(true); until(s, () => f.vuln <= 0 && f.b!.mode === "walk", 6); tick(s, { b: B.swap | B.hold }); expect(until(s, () => f.vuln > 2.5, 2)).toBe(true); expect(until(s, () => f.b!.gun === "scattergun", 7)).toBe(true);
    tick(s, { b: B.swap | B.hold }); f.vuln = 0; tick(s); expect(f.vuln).toBeLessThan(1); // it still remembers the last one
  });
  it("Understudy: gives its own weaker turn of every Ringer's big move, always marked", async () => { const { RINGER_IDS } = await import("../src/core/data"); for (const ringer of RINGER_IDS) { const { s, f } = meet("understudy", 5, { ringer }); for (let i = 0; i < 40; i++) tick(s); f.b!.phase = 1; f.b!.cd2 = 0; s.danger = []; expect(until(s, () => s.ev.some((e) => e.t === "act" && e.k === ringer), 12), ringer).toBe(true); expect(s.danger.length, ringer).toBeGreaterThan(0); for (const q of s.danger) if (q.by === f.id) expect(q.at - s.t, ringer).toBeGreaterThan(0.6); } });
  it("Signalman: its own tram knocks it over, and there is always a way off the lanes", () => {
    const { s, f } = meet("signalman"); expect(until(s, () => s.lanes.length > 0, 14)).toBe(true); const l = s.lanes[0]; expect(l.n).toBeGreaterThan(1.8); expect(onLane(l, s.x, s.y, 0.5)).toBe(true); const x = l.x + Math.cos(l.a) * l.len * 0.5, y = l.y + Math.sin(l.a) * l.len * 0.5; let own = false;
    until(s, () => { if (saw(s, "ownlane")) own = true; return own || !s.lanes.includes(l); }, 7, () => { f.x = f.px = x; f.y = f.py = y; return go(s, s.x - Math.sin(l.a) * 3, s.y + Math.cos(l.a) * 3); }); expect(own).toBe(true); expect(f.stun).toBeGreaterThan(4); expect(tramAt(l, 1).a).toBe(l.a);
  });
  it("Signalman: later two lanes cross, and one bends", () => { let two = 0, bent = 0; for (let k = 0; k < 6 && !(two && bent); k++) { const { s, f } = meet("signalman", 5 + k); f.b!.phase = 2; until(s, () => { if (s.lanes.filter((l) => l.at < 0).length > 1) two++; if (saw(s, "points")) bent++; return two > 0 && bent > 0; }, 40, () => ({ mag: 2, dir: Math.floor(s.t * 4) & 63 })); } expect(two).toBeGreaterThan(0); expect(bent).toBeGreaterThan(0); });
  it("Hush: unseen until a bell, fire, smoke, paint or water shows it, and silent close by", () => {
    for (const way of ["bell", "fire", "smoke", "paint"]) {
      const { s, f } = meet("hush"); until(s, () => f.b!.met && f.b!.mode === "stalk" && f.b!.seen <= 0 && f.b!.cd4 <= 0, 14); expect([way, hidden(f)]).toEqual([way, true]); expect(s.target()).toBeNull();
      if (way === "bell") { s.bells.push({ id: 1, b: "hand", x: f.x + 6, y: f.y, t: 0, until: s.t + 3, attr: 0, small: false, hurtT: 0, hp: 3 }); f.b!.cd3 = 0; } else if (way === "fire") s.fire(f.x, f.y, 2, 3, 1); else if (way === "smoke") s.traps.push({ id: 1, k: "smoke", x: f.x, y: f.y, r: 3.6, until: s.t + 5, t: 0, cells: [] }); else f.paint = 3; let seen = false; until(s, () => (seen ||= saw(s, "seen")), 1); expect([way, seen, hidden(f), f.vuln > 2]).toEqual([way, true, false, true]);
    }
    const { s, f } = meet("hush"); until(s, () => f.b!.met && f.b!.seen <= 0 && f.b!.mode === "stalk", 9); const n = s.bells.length; f.x = f.px = s.x + 3; f.y = f.py = s.y; s.bellCharges = 1; let q = false; tick(s, { b: B.bell | B.hold, aim: 0, dist: Math.round((3 / 11) * FAR) }); until(s, () => { f.x = f.px = s.x + 3; f.y = f.py = s.y; f.b!.seen = 0; return (q ||= saw(s, "quieted")); }, 1.5); expect(q).toBe(true); expect(s.bells.length).toBe(n);
  });
  it("Hush: on the last line it puts every lamp out, and a lamp you light shows it", () => { const { s, f } = meet("hush", 5, {}, 30); until(s, () => f.b!.met, 3); s.lampsOn = s.lampsOn.map(() => true); f.b!.phase = 1; f.b!.room = f.max; f.vuln = 5; s.hurtFoe(f, f.max * 0.9, "shot", 0); expect(f.b!.phase).toBe(2); expect(s.lampsOn.some(Boolean)).toBe(false); });
  it("the first four have one more trick from line 16 on", () => {
    const hard = (k: FoeId) => meet(k, 5, {}, 18), a = hard("haulback"); expect(a.f.b!.hard).toBe(true); expect(meet("haulback", 5, {}, 5).f.b!.hard).toBe(false); let n = 0; until(a.s, () => { if (saw(a.s, "chargewarn")) n++; return a.f.stun > 2; }, 40, () => ({ mag: 2, dir: Math.floor(a.s.t * 5) & 63 })); expect(n).toBeGreaterThan(1);
    const c = hard("choir"); let most = 0; until(c.s, () => { most = Math.max(most, c.s.ev.filter((e) => e.t === "telegraph").length); return most > 4; }, 20); expect(most).toBeGreaterThan(4); const l = hard("lamplighter"); most = 0; until(l.s, () => { most = Math.max(most, l.s.ev.filter((e) => e.t === "telegraph").length); return most > 5; }, 20); expect(most).toBeGreaterThan(5);
  });
});

describe("where a fight turns", () => {
  /** brings it to the edge of its n-th turn and over it */
  const turn = (s: Sim, f: FoeE, n: number) => { const b = f.b!; b.phase = n - 1; b.mode = "walk"; b.under = false; b.room = 1e9; f.vuln = 5; f.plated = false; f.st = St.hunt; f.ai = 0; f.hp = f.max * (GATES[f.k]![n - 1] + 0.01); s.hurtFoe(f, f.max * 0.4, "shot", 0); expect([f.k, b.phase, b.mode]).toEqual([f.k, n, "turn"]); };
  /** past the turn and into the new attack, with the player d meters off */
  const fresh = (k: FoeId, n: number, want: BlowK | "big", d = 4.2): { s: Sim; f: FoeE } => {
    for (let seed = 5; seed < 12; seed++) { const { s, f } = meet(k, seed); until(s, () => f.b!.met, 2); turn(s, f, n); let got = false; until(s, () => (got ||= s.ev.some((e) => e.t === "blow" && e.k === want)), 14, () => { const a = Math.atan2(s.y - f.y, s.x - f.x), D = Math.hypot(s.x - f.x, s.y - f.y); if (k === "diver" && f.b!.mode === "walk" && f.b!.cd2 < 0.5) f.b!.cd2 = 1; return D < d - 0.3 ? go(s, s.x + Math.cos(a) * 2, s.y + Math.sin(a) * 2) : D > d + 1 ? go(s, f.x, f.y) : {}; }); if (got) return { s, f }; } throw new Error(`${k} never does ${want}`);
  };
  const mine = (s: Sim, f: FoeE) => s.blows.length + s.pits.length + s.danger.filter((q) => q.by === f.id).length + s.parcels.length + s.lanes.filter((l) => l.at < 0).length;
  it("has a name and advice for every half, short enough for a phone and in plain words", () => { for (const k of BOSS_IDS) { expect(HALF[k]!.length, k).toBe(GATES[k]!.length); expect(GATES[k]!.length, k).toBe(NEW.includes(k) ? 2 : 1); for (const [a, b] of HALF[k]!) { expect(a.length, a).toBeLessThan(26); expect(b.length, b).toBeLessThan(50); expect(a + b).not.toMatch(/[\u2013\u2014-]/); } } });
  it("stops at each turn, drops what it was doing, and the crowd stands back", () => {
    for (const k of BOSS_IDS) for (let n = 1; n <= GATES[k]!.length; n++) {
      const { s, f } = meet(k); until(s, () => f.b!.met, 2); until(s, () => mine(s, f) > 0, 9); if (f.b!.under) until(s, () => !f.b!.under, 9); const o = s.landing(f.x + 1.5, f.y), q = s.addFoe("drifter", o.x, o.y, St.hunt)!; s.step(NO_INPUT); if (f.b!.under) f.b!.under = false; turn(s, f, n); expect([k, n, mine(s, f)]).toEqual([k, n, 0]); expect(q.stun, k).toBeGreaterThanOrEqual(TURN.secs - 0.01); expect(q.kx * (q.x - f.x) + q.ky * (q.y - f.y), k).toBeGreaterThanOrEqual(0); expect(saw(s, "phase")).toBe(true); expect(hidden(f), k).toBe(false);
      const x = f.x, y = f.y; for (let i = 0; i < 40; i++) { tick(s); expect(s.blows.length + s.danger.length, k).toBe(0); } expect(Math.hypot(f.x - x, f.y - y), k).toBeLessThan(0.8);
    }
  });
  it("gives fair warning, hurts whoever stands in it, and leaves one who steps out of it alone", async () => {
    const list: [FoeId, number, BlowK][] = [["haulback", 1, "hook"], ["choir", 1, "note"], ["lamplighter", 1, "gas"], ["sexton", 1, "dig"], ["carousel", 1, "gallop"], ["carousel", 2, "quarter"], ["diver", 1, "gush"], ["diver", 2, "tide"], ["understudy", 2, "bag"], ["signalman", 1, "sweep"], ["hush", 2, "dark"]];
    for (const [k, n, want] of list) for (const safe of [false, true]) {
      await breathe(); const { s, f } = fresh(k, n, want); let hits = 0, least = 9; const born = s.blows.map((q) => q.n); least = Math.min(...born); expect([want, least >= WARN]).toEqual([want, true]); let goal: { x: number; y: number } | null = null;
      if (!safe) { const q = s.blows[0]; if (want === "gush") { const p = s.landing(q.x, q.y); s.x = s.px = p.x; s.y = s.py = p.y; } if (want === "note") expect(inBlow(q, s.x, s.y)).toBe(true); }
      until(s, () => { hits += s.ev.filter((e) => e.t === "blowhit" && e.k !== "pit").length; return !s.blows.length; }, 9, () => {
        if (!safe) { s.iT = 0; return {}; } const now = s.blows.filter((q) => q.left < Math.min(...s.blows.map((o) => o.left)) + 0.2), on = (x: number, y: number) => now.some((q) => inBlow(q, x, y, 0.3, q.k === "sweep" ? 0.9 : 0)); if (want === "bag" && now[0].left > NEWT.bag.lock) return {};
        if (on(s.x, s.y) || (goal && on(goal.x, goal.y))) { let bv = 1e9; goal = null; for (let R = 0.8; R < 7; R += 0.6) for (let i = 0; i < 24; i++) { const x = s.x + Math.cos((i / 24) * 6.283) * R, y = s.y + Math.sin((i / 24) * 6.283) * R; if (s.sol(Math.floor(x), Math.floor(y)) || on(x, y) || !s.los(s.x, s.y, x, y)) continue; const v = R + (want === "sweep" ? 2 * Math.hypot(x - f.x, y - f.y) * 0.2 : 0); if (v < bv) { bv = v; goal = { x, y }; } } } return goal ? go(s, goal.x, goal.y) : {}; });
      expect([k, want, safe, hits > 0]).toEqual([k, want, safe, !safe]);
    }
  }, 60_000);
  it("The hook sticks in the wall when it finds nobody, and brings a drum back onto its owner", () => {
    const { s, f } = fresh("haulback", 1, "hook"); const q = s.blows[0]; let stuck = false; until(s, () => (stuck ||= saw(s, "snag")), 4, () => go(s, s.x - Math.sin(q.a) * 3, s.y + Math.cos(q.a) * 3)); expect(stuck && isOpen(f) && f.stun > 1.5).toBe(true);
    const b = fresh("haulback", 1, "hook"), w = b.s.blows[0]; b.s.haz = [{ i: 0, k: "drum", x: w.x + Math.cos(w.a) * 3, y: w.y + Math.sin(w.a) * 3, r: 0, hp: 50, st: 0, t: 0, charge: 0, v: 0, uses: 1, vx: 0, vy: 0, cells: [] }]; let drum = ""; until(b.s, () => { for (const e of b.s.ev) if (e.t === "snag") drum = e.k!; return !!drum; }, 4, () => go(b.s, b.s.x - Math.sin(w.a) * 3, b.s.y + Math.cos(w.a) * 3)); expect(drum).toBe("drum"); expect(Math.hypot(b.s.haz[0].x - b.f.x, b.s.haz[0].y - b.f.y)).toBeLessThan(1.5);
  });
  it("A bell breaks the long note", () => { const { s, f } = fresh("choir", 1, "note"); s.bells.push({ id: 1, b: "hand", x: f.x + 4, y: f.y, t: 0, until: s.t + 3, attr: 0, small: false, hurtT: 0, hp: 3 }); let hit = 0; until(s, () => { hit += s.ev.filter((e) => e.t === "blowhit").length; return false; }, 2.4); expect(hit).toBe(0); expect(f.vuln).toBeGreaterThan(0); });
  it("The Lamplighter's own fire shows it up", () => { const { s, f } = fresh("lamplighter", 1, "gas"); until(s, () => s.fires.length > 1, 3); const q = s.fires[0]; expect(q.until - s.t).toBeGreaterThan(3); s.lampsOn = s.lampsOn.map(() => false); f.x = f.px = q.x; f.y = f.py = q.y; f.vuln = 0; f.cd = 9; until(s, () => f.vuln > 0, 1); expect(f.vuln).toBeGreaterThan(0); });
  it("The Sexton falls into a grave that lies between you", () => { const { s, f } = fresh("sexton", 1, "dig"); const a = Math.atan2(s.y - f.y, s.x - f.x); until(s, () => s.pits.length > 0, 3, () => go(s, s.x + Math.cos(a) * 2, s.y + Math.sin(a) * 2)); expect(s.pits.length).toBeGreaterThan(0); const p = s.pits[0]; const o = s.landing(p.x + Math.cos(a) * 2.4, p.y + Math.sin(a) * 2.4); s.x = s.px = o.x; s.y = s.py = o.y; let fell = false; until(s, () => { f.cd = Math.max(f.cd, 1); return (fell ||= saw(s, "pitfall")); }, 6); expect(fell).toBe(true); expect(f.stun).toBeGreaterThan(2); });
  it("The big parcel: standing by it hurts, running clears it, and kicked back it splits the bag at once", () => {
    for (const run of [false, true]) { const { s, f } = fresh("postmaster", 2, "big"), p = s.parcels.find((q) => q.big)!; expect(p.left).toBeGreaterThan(3); let hurt = 0; const a = Math.atan2(s.y - f.y, s.x - f.x); let goal = { x: s.x, y: s.y }, bv = 0; for (let i = 0; i < 24; i++) for (let R = 4; R < 9; R++) { const x = p.x + Math.cos((i / 24) * 6.283) * R, y = p.y + Math.sin((i / 24) * 6.283) * R, v = R + Math.cos((i / 24) * 6.283 - a) * 2; if (!s.sol(Math.floor(x), Math.floor(y)) && s.los(s.x, s.y, x, y) && v > bv) { bv = v; goal = { x, y }; } } until(s, () => { hurt += s.ev.filter((e) => e.t === "hurt").length; if (!run) { s.x = s.px = p.x + 1; s.y = s.py = p.y; } f.x = f.px; return !s.parcels.includes(p); }, 9, () => (run ? go(s, goal.x, goal.y) : {})); if (!run) expect(hurt).toBeGreaterThan(0); }
    const { s, f } = fresh("postmaster", 2, "big"), p = s.parcels.find((q) => q.big)!; until(s, () => p.air <= 0, 1); f.vuln = 0; p.left = 0.03; p.root = true; p.x = f.x; p.y = f.y; until(s, () => f.stun > 4, 0.3); expect(f.stun).toBeGreaterThan(4);
  });
  it("A trap in its way fells the horse that broke loose", () => { const { s, f } = fresh("carousel", 1, "gallop"), q = s.blows[0]; s.traps.push({ id: 1, k: "caltrops", x: q.x + Math.cos(q.a) * 6, y: q.y + Math.sin(q.a) * 6, r: 1.6, until: s.t + 9, t: 0, cells: [] }); let down = false; until(s, () => (down ||= saw(s, "horsedown")), 5, () => go(s, s.x - Math.sin(q.a) * 3, s.y + Math.cos(q.a) * 3)); expect(down).toBe(true); expect(s.horses.some((h) => h.out)).toBe(false); expect(f.stun).toBeGreaterThan(2); });
  it("Its own light falls on the Understudy when you lead it there", () => { const { s, f } = fresh("understudy", 2, "bag"); let hit = false; until(s, () => { const q = s.blows[0]; if (q) { q.x = f.x; q.y = f.y; } return (hit ||= saw(s, "bagged")); }, 6); expect(hit).toBe(true); expect(f.stun).toBeGreaterThan(3); });
  it("The Hush finds whoever moves while it listens, and shows itself to whoever does not", () => { for (const still of [true, false]) { const { s, f } = fresh("hush", 1, "listen"); let heard = false, not = false; until(s, () => { if (saw(s, "heard")) heard = true; if (saw(s, "unheard")) not = true; return heard || not; }, 6, () => (still || s.blows[0]?.left > 0 ? {} : { mag: 2, dir: 5 })); expect([still, heard, not]).toEqual([still, !still, still]); if (still) expect(!hidden(f) && f.vuln > 2).toBe(true); else { expect(s.danger.length).toBeGreaterThan(0); for (const q of s.danger) expect(q.at - s.t).toBeGreaterThan(WARN - 0.05); } } });
  it("A bell or a lit lamp keeps the dark out", () => { const { s } = fresh("hush", 2, "dark"); s.bells.push({ id: 1, b: "hand", x: s.x, y: s.y, t: 0, until: s.t + 9, attr: 0, small: false, hurtT: 0, hp: 3 }); let hit = 0; until(s, () => { hit += s.ev.filter((e) => e.t === "blowhit").length; return !s.blows.length; }, 5); expect(hit).toBe(0); });
  it("leaves nothing in the street when it dies in the middle of the new attack", () => { for (const [k, n, w] of [["haulback", 1, "hook"], ["choir", 1, "note"], ["lamplighter", 1, "gas"], ["sexton", 1, "dig"], ["postmaster", 2, "big"], ["carousel", 1, "gallop"], ["diver", 2, "tide"], ["understudy", 2, "bag"], ["signalman", 1, "sweep"], ["hush", 2, "dark"]] as [FoeId, number, BlowK | "big"][]) { const { s, f } = fresh(k, n, w); f.b!.phase = 2; f.b!.under = false; f.hp = 1; s.hurtFoe(f, 1e9, "take", null); expect(f.dead, k).toBe(true); expect([k, mine(s, f)]).toEqual([k, 0]); for (let i = 0; i < 30; i++) tick(s); expect([k, mine(s, f), s.horses.length]).toEqual([k, 0, 0]); } });
});
void FOES;
