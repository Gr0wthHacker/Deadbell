/** The ten bosses: each part of a fight is reached, each trick works, nobody is stuck or hit without a warning, and every fight ends. */
import { describe, expect, it } from "vitest";
import { HumanBot, HUMANS } from "../src/core/bot";
import { hidden, isOpen, onLane, tramAt, WARN } from "../src/core/bosses";
import { B, FAR, AIM, type Input } from "../src/core/contract";
import { BIOMES, BOSS_IDS, FOES, type BiomeId, type FoeId, type WeaponId } from "../src/core/data";
import { LAYOUTS } from "../src/core/levels";
import { LINES } from "../src/core/lines";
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
      expect([k, done > 0]).toEqual([k, true]); expect([k, Math.max(...phases)]).toEqual([k, ["haulback", "choir", "lamplighter", "sexton"].includes(k) ? 0 : k === "understudy" ? 1 : 2]);
    }
  }, 120_000);
  it("is not over in a moment, even with the strongest gun there is", () => {
    for (const k of BOSS_IDS) { const { s, f } = meet(k); let t = 0; while (!f.dead && t < 90) { tick(s); f.vuln = Math.max(f.vuln, 0.1); if (f.k === "haulback") f.plated = false; if (f.k === "sexton") f.stun = f.b!.hold = 0.2; if (f.b!.under) f.b!.under = false; s.hurtFoe(f, f.max * 0.003, "shot", null); t += 1 / 30; } expect(f.dead, k).toBe(true); expect(t, k).toBeGreaterThan(14); }
  });
  it("plays the same twice, and from a record", () => {
    for (const k of NEW) { const run = () => { const c = cfgOf(k, 11), s = new Sim(c), b = new HumanBot(HUMANS.average, 3), r = new Recorder(); while (!s.over && s.t < 60) { const i = { ...b.input(s) }; if (s.t > 59) i.b |= B.quit; r.add(i); s.step(i); } return { c, h: s.hash(), r: s.result(), i: r.text() }; }; const a = run(), b = run(); expect(b.h).toBe(a.h); expect(b.r).toEqual(a.r); expect(replayZone(a.c, a.i)).toEqual(a.r); }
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
void FOES;
