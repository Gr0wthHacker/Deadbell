/** What each Ringer does in the street: the big moves, and what lasts of them. The ring fills in sim.ts, and Sim.ring() comes here.
 *  Everything that stays a while is a list on the sim, each with an id, a place and t, the seconds it has left.
 *  Events, all with x and y: "toll" {k: ringer, r, n: kills at once} for every big move and "tollend" when it is over, then
 *  "express" {a, r: how far it runs, n: seconds, id}, "aboardghost" {a, id} each one it takes, "grave" {r, id, n: seconds} a hole opens, "swallow" {id} one goes under, "graveend" {r, id},
 *  "stopclock" {n: seconds}, "startclock" {n: how many the blows land on}, "heldhit" {id} a blow that waits, "beam" {a, r, n: seconds, id}, "blind" {a, id},
 *  "double" {a, r: reach, n: seconds, id, k: "dash" | "trick"}, "cards" {r, id} it bursts, "vanish" {a: x2, r: y2}, "pup" {k, id}, "fetch" {k: what} Button has it, "bite" {a, id}, "bark" {r, id}, "pupend" {id}, "nearmiss". */
import type { Input } from "./contract";
import { DT, GADGETS, PLAYER } from "./data";
import { angDiff, datan2, dcos, dsin, TAU } from "./dmath";
import { St, type FoeE, type Pick, type Sim } from "./sim";

/** A hole in the street. r: how wide. big: how long it has held someone too big to go under */
export interface Grave { id: number; x: number; y: number; r: number; t: number; T: number }
/** A double. The crowd goes for it until t is up, then it bursts into cards. face: the way it looks. trick: one of the three of a Final Trick */
export interface Decoy { id: number; x: number; y: number; r: number; t: number; T: number; face: number; trick: boolean; attr: number }
/** The ghost tram: where its front is, its heading, how fast, how far it still runs, who it has taken */
export interface Express { id: number; x: number; y: number; px: number; py: number; a: number; v: number; t: number; T: number; ids: number[] }
/** The harbor light. It turns with Hollis. a: where it points, a0: where it began */
export interface Beam { id: number; x: number; y: number; a: number; pa: number; r: number; t: number; T: number }
/** A wind-up dog. button stays all ride, so its t is only how long it has been at what it does. toy: one of the dozen, and t is what is left of its spring. has: the loot in its mouth */
export interface Pup { id: number; k: "button" | "toy"; x: number; y: number; px: number; py: number; vx: number; vy: number; face: number; t: number; T: number; cd: number; bark: number; want: number; has: boolean; sp: number }
/** What a Tilda blow leaves on whoever stands still, until the clock goes on */
export interface Held { dmg: number; how: Parameters<Sim["hurtFoe"]>[2]; ang: number | null; haz: boolean; knock: number }

/** the numbers of the ten, in one place so that the words can read them */
export const TOLL = {
  mara: { r: 9.5 }, ash: { r: 7 }, wren: { secs: 6 }, odell: { secs: 7 },
  juno: { back: 3, len: 28, v: 24, wide: 1.7, dmg: 190, boss: 300 },
  bram: { ahead: 3.6, ring: 2.5, holes: 6, r: 1.35, pull: 5.6, secs: 4.5, big: 44, boss: 280 },
  tilda: { secs: 4, more: 1.2, after: 1.3 },
  hollis: { secs: 3.2, turns: 2, r: 12.5, dmg: 40, burn: 17, blind: 1.6 },
  vesper: { secs: 2.2, r: 10, burst: 3, dmg: 75, step: 6.5 },
  cass: { n: 12, secs: 7, bite: 18, every: 0.5, sp: 7.4 },
} as const;
/** and what they do all the time */
export const TRAIT = {
  juno: { miss: 0.36 }, bram: { near: 4, hit: 0.2, lead: 4.8 }, tilda: { more: 1 }, hollis: { lit: 0.12, lamp: 5.5, sight: 1.5 },
  vesper: { secs: 1, r: 5.5, burst: 2, dmg: 20 }, cass: { fetch: 9, bite: 10, every: 1.2, reach: 5.5, bark: 16, crowd: 5, sp: 6.2 },
} as const;
export const PUPS = 16, GRAVES = 14, DECOYS = 8;
/** how long the ring on the button takes to empty */
export const tollSecs = (k: string): number => ({ wren: 6, odell: 7, juno: (TOLL.juno.len + TOLL.juno.back) / TOLL.juno.v, bram: TOLL.bram.secs, tilda: TOLL.tilda.secs, hollis: TOLL.hollis.secs, vesper: TOLL.vesper.secs, cass: TOLL.cass.secs } as Record<string, number>)[k] ?? 0;

const inside = (a: number, b: number, r: number) => a * a + b * b < r * r;
const small = (f: FoeE) => !f.d.boss && f.k !== "marked" && f.k !== "nest" && f.d.heavy < 3 && !f.lead;
/** forgets the player for a moment */
const lose = (f: FoeE, secs: number) => { if (f.d.boss || f.k === "nest") return; if (f.st === St.hunt || f.st === St.wind) { f.st = St.idle; f.t = secs; f.lost = 0; f.tgt = 0; } };

/** The way a big move is aimed: where the player points, else down the lane with the most of them in it. */
export function tollAim(s: Sim, inp: Input, len: number, wide: number): number {
  if (inp.dist > 0) return ((inp.dist - 1) / 62) * TAU; let ba = s.mag ? s.walkA : s.aimA, bv = -1;
  for (let i = 0; i < 32; i++) { const a = (i / 32) * TAU, c = dcos(a), n = dsin(a); let v = 0; s.near(s.x, s.y, len, (f) => { const dx = f.x - s.x, dy = f.y - s.y, on = dx * c + dy * n; if (on > -1 && Math.abs(dy * c - dx * n) < wide + f.d.r) v += (f.st === St.sleep ? 0.3 : 1) * (f.d.boss ? 9 : f.k === "nest" ? 4 : f.d.heavy > 2 ? 2 : 1); }); if (v > bv + 0.01) { bv = v; ba = a; } }
  return ba;
}

/** Sets off the big move. Returns how far it reaches, for the ring it draws. */
export function ringToll(s: Sim, inp: Input): number {
  const dm = s.cfg.stats.dmg, x = s.x, y = s.y;
  switch (s.cfg.ringer) {
    case "mara": s.near(x, y, 9.5, (f) => { const a = datan2(f.y - y, f.x - x); f.kx += (dcos(a) * 17) / f.d.heavy; f.ky += (dsin(a) * 17) / f.d.heavy; s.hurtFoe(f, (f.d.boss ? 310 : 165) * dm, "bell", a, false, 2.4); f.stun = Math.max(f.stun, f.d.boss ? 1.5 : 2.4); }); s.shots = s.shots.filter((q) => !q.foe); s.danger = []; s.blows = s.blows.filter((q) => q.k === "listen" || q.live > 0); for (const h of s.haz) if (h.k === "wall" && !h.st && inside(h.x - x, h.y - y, 6)) s.breach(h); s.noise(x, y, 30, "bell", 3, 1.2, 0.05, {}); return 9;
    case "ash": s.near(x, y, 7, (f) => { s.hurtFoe(f, 40 * dm * s.mods.fireDmg, "fire", datan2(f.y - y, f.x - x), false, 1.6); if (!f.dead) s.ignite(f, 17, 3.5); }); for (let i = 0; i < 9; i++) { const a = (i / 9) * TAU; if (!s.sol(Math.floor(x + dcos(a) * 4.2), Math.floor(y + dsin(a) * 4.2))) s.fire(x + dcos(a) * 4.2, y + dsin(a) * 4.2, 1.9, 5.2, 16 * dm); } s.noise(x, y, 20, "gun", 2, 2, 0.05, {}); return 7;
    case "wren": s.tollT = 6; for (const f of s.foes) if ((f.st === St.hunt || f.st === St.wind) && !f.d.boss) { f.st = St.idle; f.t = 1.5; f.lost = 0; f.tgt = 0; } s.lockT = 0; s.dashCd = 0; return 5;
    case "odell": s.tollT = 7; s.near(x, y, 6, (f) => { f.stun = Math.max(f.stun, 0.8); s.hurtFoe(f, 40 * dm, "blast", datan2(f.y - y, f.x - x), false, 1.5); }); s.ammo[s.wi] = s.weapon.mag; s.reload = 0; s.noise(x, y, 18, "gun", 2, 2, 0.03, {}); return 6;
    case "juno": {
      const T = TOLL.juno, a = tollAim(s, inp, T.len - 4, T.wide), X = x - dcos(a) * T.back, Y = y - dsin(a) * T.back, secs = (T.len + T.back) / T.v; s.tollT = secs; s.face = a;
      s.express.push({ id: s.nid++, x: X, y: Y, px: X, py: Y, a, v: T.v, t: secs, T: secs, ids: [] }); s.emit({ t: "express", x: X, y: Y, a, r: T.len + T.back, n: secs, id: s.nid - 1 }); s.noise(x, y, 16, "gun", 2, 1.5, 0.04, {}); s.dashCd = 0; return 4;
    }
    case "bram": {
      const T = TOLL.bram, a = tollAim(s, inp, 7, 2.4), o = s.landing(x + dcos(a) * T.ahead, y + dsin(a) * T.ahead); s.tollT = T.secs; s.face = a;
      for (let i = -1; i < T.holes; i++) { const b = a + (i / T.holes) * TAU, X = o.x + (i < 0 ? 0 : dcos(b) * T.ring), Y = o.y + (i < 0 ? 0 : dsin(b) * T.ring); if (s.sol(Math.floor(X), Math.floor(Y)) || s.graves.length >= GRAVES) continue; const t = T.secs - (i < 0 ? 0 : 0.05 * i); s.graves.push({ id: s.nid++, x: X, y: Y, r: T.r, t, T: t }); s.emit({ t: "grave", x: X, y: Y, r: T.r, id: s.nid - 1, n: t }); }
      s.near(o.x, o.y, T.ring + T.r, (f) => { f.stun = Math.max(f.stun, f.d.boss ? 0.6 : 0.5); if (f.d.boss) s.hurtFoe(f, T.boss * dm, "blast", null); }); s.noise(o.x, o.y, 14, "gun", 2, 1.5, 0.03, {}); return T.ring + T.r;
    }
    case "tilda": s.tollT = s.stopT = TOLL.tilda.secs; s.emit({ t: "stopclock", x, y, n: s.stopT }); s.ammo[s.wi] = s.weapon.mag; s.reload = 0; return 9;
    case "hollis": { const T = TOLL.hollis, a = s.aimA; s.tollT = T.secs; s.beam.push({ id: s.nid++, x, y, a, pa: a, r: T.r, t: T.secs, T: T.secs }); s.emit({ t: "beam", x, y, a, r: T.r, n: T.secs, id: s.nid - 1 }); return T.r; }
    case "vesper": {
      const T = TOLL.vesper; let bx = x, by = y, bv = 1e9; const spots: { x: number; y: number }[] = []; s.tollT = T.secs;
      for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU + 0.13, o = s.landing(x + dcos(a) * T.step, y + dsin(a) * T.step); let v = inside(o.x - x, o.y - y, 3.5) ? 40 : 0; s.near(o.x, o.y, 5, (f, d2) => { if (f.k !== "nest") v += (f.st === St.sleep ? 1 : 3) * (d2 < 6 ? 2 : 1); }); for (const f of s.fires) if (inside(f.x - o.x, f.y - o.y, f.r + 0.5)) v += 60; spots.push(o); if (v < bv) { bv = v; bx = o.x; by = o.y; } }
      double(s, x, y, s.face, true); let left = 2; for (const k of [4, 8, 3, 9, 5, 7]) { if (!left) break; const at = spots.findIndex((q) => q.x === bx && q.y === by), o = spots[(at + k) % 12]; if (inside(o.x - bx, o.y - by, 4) || s.decoys.some((q) => q.trick && inside(q.x - o.x, q.y - o.y, 2.5))) continue; double(s, o.x, o.y, datan2(o.y - y, o.x - x), true); left--; }
      s.emit({ t: "vanish", x, y, a: bx, r: by }); s.x = s.px = bx; s.y = s.py = by; s.vx = s.vy = 0; s.dashT = 0; for (const f of s.foes) if (inside(f.x - bx, f.y - by, 14)) lose(f, 0.4); return 4;
    }
    default: {
      const T = TOLL.cass; s.tollT = T.secs; for (let i = 0; i < T.n && s.pups.length < PUPS; i++) { const a = (i / T.n) * TAU, o = s.landing(x + dcos(a) * 1.1, y + dsin(a) * 1.1); s.pups.push(pup(s, "toy", o.x, o.y, a, T.secs + (i % 4) * 0.2)); } s.noise(x, y, 10, "gun", 2, 1, 0.02, {}); return 5;
    }
  }
}

function pup(s: Sim, k: Pup["k"], x: number, y: number, a: number, secs: number): Pup { s.emit({ t: "pup", x, y, k, id: s.nid, a }); return { id: s.nid++, k, x, y, px: x, py: y, vx: dcos(a) * 5, vy: dsin(a) * 5, face: a, t: secs, T: secs, cd: 0.2, bark: 3, want: 0, has: false, sp: 0 }; }
function double(s: Sim, x: number, y: number, a: number, trick: boolean) {
  if (s.decoys.length >= DECOYS) return; const q = trick ? TOLL.vesper : TRAIT.vesper, at = s.noise(x, y, q.r, "bell", 3, q.secs, 0, {});
  s.decoys.push({ id: s.nid++, x, y, r: q.burst, t: q.secs, T: q.secs, face: a, trick, attr: at?.id ?? 0 }); s.emit({ t: "double", x, y, a, r: q.r, n: q.secs, id: s.nid - 1, k: trick ? "trick" : "dash" });
}

// ---------------------------------------------------------------- traits: small hooks for sim.ts
/** once, when the ride starts */
export function settleRinger(s: Sim) { if (s.cfg.ringer === "cass") { const o = s.landing(s.x - 0.9, s.y + 0.5); s.pups.push(pup(s, "button", o.x, o.y, 0, 0)); } }
/** one more of every gadget */
export const moreGadgets = (s: Sim) => (s.cfg.ringer === "tilda" ? TRAIT.tilda.more : 0);
/** gadgets a full pocket holds */
export const pocket = (s: Sim) => (s.gadget ? GADGETS[s.gadget].count + s.mods.gadgets + s.cfg.stats.gadget + moreGadgets(s) : 0);
/** what a dash leaves behind */
export function onDash(s: Sim) { if (s.cfg.ringer === "vesper" && s.decoys.length < 4) double(s, s.x, s.y, s.face, false); }
/** a blow came while still out of reach of it */
export function onDodge(s: Sim) { if (s.cfg.ringer !== "juno" || s.t - s.dashAt > TRAIT.juno.miss || s.dashCd <= 0) return; ready(s); s.emit({ t: "nearmiss", x: s.x, y: s.y }); }
export function onTakedown(s: Sim) { if (s.cfg.ringer === "juno" && s.dashCd > 0) ready(s); }
function ready(s: Sim) { s.dashCd = 0; s.emit({ t: "dashready" }); }
/** stands in lamp light or fire light, or burns */
export function isLit(s: Sim, f: FoeE): boolean { if (f.burn > 0) return true; for (const q of s.fires) if (inside(q.x - f.x, q.y - f.y, q.r + 2)) return true; const L = s.zone.lamps; for (let i = 0; i < L.length; i++) if (s.lampsOn[i] && inside(L[i].x - f.x, L[i].y - f.y, TRAIT.hollis.lamp)) return true; return false; }
/** how much further the dark and the fog let you see. Only for drawing: nobody in the street knows it */
export const farSight = (s: Sim) => (s.cfg.ringer === "hollis" ? TRAIT.hollis.sight : 1);
/** how much harder this Ringer hits this one */
export function hitMore(s: Sim, f: FoeE): number { const k = s.cfg.ringer; return k === "bram" ? (inside(f.x - s.x, f.y - s.y, TRAIT.bram.near + f.d.r) ? 1 + TRAIT.bram.hit : 1) : k === "hollis" ? (isLit(s, f) ? 1 + TRAIT.hollis.lit : 1) : 1; }
/** Time stands still: the blow waits. Returns false when it lands now. */
export function hold(s: Sim, f: FoeE, dmg: number, how: Held["how"], ang: number | null, haz: boolean, knock: number): boolean {
  if (s.stopT <= 0) return false; const h = f.held; if (h) { h.dmg += dmg; h.how = how; h.ang = ang ?? h.ang; h.haz ||= haz; h.knock = Math.min(4, Math.max(h.knock, knock) + knock * 0.2); } else { f.held = { dmg, how, ang, haz, knock }; s.emit({ t: "heldhit", x: f.x, y: f.y, id: f.id }); }
  f.hitT = 0; return true;
}
/** has had enough already, once the clock goes on */
export const doomed = (f: FoeE) => !!f.held && f.held.dmg * TOLL.tilda.more >= f.hp;

// ---------------------------------------------------------------- what lasts, once a tick
export function stepTolls(s: Sim) {
  if (s.stopT > 0) stepClock(s); if (s.express.length) stepExpress(s); if (s.graves.length) stepGraves(s); if (s.beam.length) stepBeam(s); if (s.decoys.length) stepDecoys(s); if (s.pups.length) stepPups(s);
}
function stepClock(s: Sim) {
  for (const q of s.danger) q.at += DT; for (const q of s.swells) q.at += DT; s.stopT -= DT; if (s.stopT > 0) return; s.stopT = 0; let n = 0;
  for (const f of [...s.foes]) { const h = f.held; if (!h) continue; f.held = undefined; if (f.dead) continue; n++; s.land(f, h.dmg * TOLL.tilda.more, h.how, h.ang, h.haz, h.knock); if (!f.dead) f.stun = Math.max(f.stun, f.d.boss ? 0.3 : TOLL.tilda.after); }
  s.emit({ t: "startclock", x: s.x, y: s.y, n });
}
function stepExpress(s: Sim) {
  const T = TOLL.juno, dm = s.cfg.stats.dmg;
  for (let i = s.express.length - 1; i >= 0; i--) {
    const e = s.express[i], c = dcos(e.a), n = dsin(e.a); e.px = e.x; e.py = e.y; e.x += c * e.v * DT; e.y += n * e.v * DT; e.t -= DT;
    s.near(e.x - c * 1.2, e.y - n * 1.2, T.wide + 0.4, (f) => { if (e.ids.includes(f.id) || Math.abs((f.y - e.y) * c - (f.x - e.x) * n) > T.wide + f.d.r) return; e.ids.push(f.id); s.emit({ t: "aboardghost", x: f.x, y: f.y, a: e.a, id: f.id }); s.hurtFoe(f, (f.d.boss || f.k === "nest" ? T.boss : T.dmg) * dm, "blast", e.a, false, 4); if (!f.dead) f.stun = Math.max(f.stun, f.d.boss ? 0.8 : 1.6); });
    if (e.t <= 0) s.express.splice(i, 1);
  }
}
function stepGraves(s: Sim) {
  const T = TOLL.bram, dm = s.cfg.stats.dmg; let cx = 0, cy = 0; for (const g of s.graves) { cx += g.x; cy += g.y; } cx /= s.graves.length; cy /= s.graves.length;
  if (s.tick % 3 === 0) s.near(cx, cy, T.pull, (f) => { if (!small(f)) return; let g: Grave | null = null, bd = 1e9; for (const q of s.graves) { const d = (q.x - f.x) ** 2 + (q.y - f.y) ** 2; if (d < bd) { bd = d; g = q; } } if (!g || bd < 0.2) return; const q = g as Grave, d = Math.sqrt(bd), v = 2.6 / f.d.heavy; f.kx += ((q.x - f.x) / d) * v; f.ky += ((q.y - f.y) / d) * v; });
  for (let i = s.graves.length - 1; i >= 0; i--) {
    const g = s.graves[i]; g.t -= DT; const open = g.T - g.t > 0.25;
    if (open && (s.tick + i) % 4 === 0) s.near(g.x, g.y, g.r - 0.6, (f) => { if (small(f)) { s.emit({ t: "swallow", x: g.x, y: g.y, id: f.id }); s.hurtFoe(f, 1e6, "blast", null); } else if (f.k !== "nest") { f.slow = Math.max(f.slow, 0.8); if (!f.d.boss) { f.stun = Math.max(f.stun, 0.3); f.vx *= 0.3; f.vy *= 0.3; } s.hurtFoe(f, T.big * 0.13 * dm, "blast", null); } });
    if (g.t <= 0) { s.graves.splice(i, 1); s.emit({ t: "graveend", x: g.x, y: g.y, r: g.r, id: g.id }); }
  }
}
function stepBeam(s: Sim) {
  const T = TOLL.hollis, dm = s.cfg.stats.dmg;
  for (let i = s.beam.length - 1; i >= 0; i--) {
    const b = s.beam[i]; b.x = s.x; b.y = s.y; b.pa = b.a; const step = (T.turns * TAU * DT) / b.T; b.a += step; if (b.a > TAU) { b.a -= TAU; b.pa -= TAU; } b.t -= DT;
    s.near(b.x, b.y, b.r, (f) => { const a = datan2(f.y - b.y, f.x - b.x), d = angDiff(a, b.a); if (d < 0 || d >= step || !s.los(b.x, b.y, f.x, f.y)) return; s.emit({ t: "blind", x: f.x, y: f.y, a, id: f.id }); s.hurtFoe(f, T.dmg * dm * s.mods.fireDmg * (f.d.boss ? 1.6 : 1), "fire", a, false, 0.6); if (f.dead) return; s.ignite(f, T.burn, 3); f.stun = Math.max(f.stun, f.d.boss ? 0.4 : T.blind); lose(f, T.blind); });
    if (b.t <= 0) s.beam.splice(i, 1);
  }
}
function stepDecoys(s: Sim) {
  const dm = s.cfg.stats.dmg;
  for (let i = s.decoys.length - 1; i >= 0; i--) {
    const q = s.decoys[i]; q.t -= DT; if (q.t > 0) continue; s.decoys.splice(i, 1); const at = s.attrById(q.attr); if (at) at.until = s.t; const d = (q.trick ? TOLL.vesper.dmg : TRAIT.vesper.dmg) * dm;
    s.emit({ t: "cards", x: q.x, y: q.y, r: q.r, id: q.id }); s.near(q.x, q.y, q.r, (f) => { s.hurtFoe(f, d, "blade", datan2(f.y - q.y, f.x - q.x), false, 0.9); f.stun = Math.max(f.stun, f.d.boss ? 0.2 : 0.5); });
  }
}
/** loot Button can carry: never a gun, never one of two on offer, never what was put down on purpose */
const light = (q: Pick) => q.k !== "gun" && !q.two && !q.left && q.t > 0.35;
function stepPups(s: Sim) {
  const dm = s.cfg.stats.dmg;
  for (let i = s.pups.length - 1; i >= 0; i--) {
    const p = s.pups[i]; p.px = p.x; p.py = p.y; p.cd -= DT; p.bark -= DT; const toy = p.k === "toy", T = TRAIT.cass; let tx = s.x, ty = s.y, go: number = toy ? TOLL.cass.sp : T.sp, near = 1.5; p.t += toy ? -DT : DT;
    if (toy && p.t <= 0) { s.pups.splice(i, 1); s.emit({ t: "pupend", x: p.x, y: p.y, id: p.id }); continue; }
    const D2 = (s.x - p.x) ** 2 + (s.y - p.y) ** 2; if (!toy && D2 > 15 * 15) { const o = s.landing(s.x - dcos(s.walkA) * 1.2, s.y - dsin(s.walkA) * 1.2); p.x = p.px = o.x; p.y = p.py = o.y; p.has = false; p.want = 0; }
    let loot: Pick | null = null; if (!toy && !s.carry) { if (p.want) { loot = s.picks.find((q) => q.id === p.want) ?? null; if (!loot || (!p.has && !s.los(p.x, p.y, loot.x, loot.y))) { p.want = 0; p.has = false; loot = null; } }
      if (!p.want && s.tick % 10 === 0) { let bd: number = T.fetch * T.fetch; for (const q of s.picks) { if (!light(q)) continue; const d = (q.x - s.x) ** 2 + (q.y - s.y) ** 2; if (d < bd && d > PLAYER.pickup ** 2 && s.los(p.x, p.y, q.x, q.y)) { bd = d; loot = q; } } if (loot) p.want = loot.id; } }
    let f: FoeE | null = null; const R = toy ? 11 : T.reach; if (!p.has && (toy || !loot)) { let bd = 1e9; s.near(toy ? p.x : s.x, toy ? p.y : s.y, R, (q) => { if (q.k === "nest" || (!toy && q.st !== St.hunt && q.st !== St.wind) || (s.stopT > 0 && doomed(q))) return; const d = (q.x - p.x) ** 2 + (q.y - p.y) ** 2 + (toy ? ((q.id * 7 + p.id * 5) % 9) * 2 : 0); if (d < bd && s.los(p.x, p.y, q.x, q.y)) { bd = d; f = q; } }); }
    const foe = f as FoeE | null;
    if (p.has && loot) { loot.x = p.x; loot.y = p.y; loot.t = 0.4; if (D2 < 1.7 * 1.7) { p.has = false; p.want = 0; } near = 0.6; }
    else if (loot) { tx = loot.x; ty = loot.y; near = 0; if (inside(tx - p.x, ty - p.y, 0.55)) { p.has = true; s.emit({ t: "fetch", x: p.x, y: p.y, k: loot.k, id: p.id }); } }
    else if (foe) { tx = foe.x; ty = foe.y; near = foe.d.r + 0.25; }
    const dx = tx - p.x, dy = ty - p.y, d = Math.sqrt(dx * dx + dy * dy) || 0.01; let ax = dx / d, ay = dy / d;
    if (foe && d < foe.d.r + 0.75 && p.cd <= 0) { p.cd = toy ? TOLL.cass.every : T.every; const a = datan2(dy, dx); s.emit({ t: "bite", x: foe.x, y: foe.y, a, id: p.id, k: p.k }); s.hurtFoe(foe, (toy ? TOLL.cass.bite : T.bite) * dm, "blade", a, false, toy ? 0.7 : 0.25); if (!foe.d.boss) foe.stun = Math.max(foe.stun, toy ? 0.18 : 0.1); }
    if (!toy && p.bark <= 0 && !p.has && s.tick % 5 === 0) { let n = 0; s.near(s.x, s.y, 5, (q) => { if (q.st === St.hunt || q.st === St.wind) n++; }); if (n >= T.crowd) { p.bark = T.bark; s.noise(p.x, p.y, 6, "bell", 2.7, 1.3, 0, {}); s.emit({ t: "bark", x: p.x, y: p.y, r: 6, id: p.id }); } }
    // back to the player round corners, the way everyone else finds them
    if (!foe && (p.has || !loot) && (d > 3 && !s.los(p.x, p.y, s.x, s.y))) { const cx = Math.floor(p.x), cy = Math.floor(p.y); let bv = s.playerField[cy * s.w + cx], bx = 0, by = 0; for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) { if ((!ox && !oy) || s.sol(cx + ox, cy + oy) || (ox && oy && (s.sol(cx + ox, cy) || s.sol(cx, cy + oy)))) continue; const v = s.playerField[(cy + oy) * s.w + cx + ox]; if (v < bv) { bv = v; bx = ox; by = oy; } } if (bx || by) { const gx = cx + bx + 0.5 - p.x, gy = cy + by + 0.5 - p.y, L = Math.sqrt(gx * gx + gy * gy) || 1; ax = gx / L; ay = gy / L; } }
    if (d < near) go = 0; else if (!foe && !loot && d < 3) go *= 0.6; p.vx += (ax * go - p.vx) * 0.25; p.vy += (ay * go - p.vy) * 0.25; p.x += p.vx * DT; p.y += p.vy * DT; s.collide(p, 0.24); if (s.sol(Math.floor(p.x), Math.floor(p.y))) { p.x = p.px; p.y = p.py; }
    p.sp = Math.sqrt(p.vx * p.vx + p.vy * p.vy); if (p.sp > 0.4) p.face += angDiff(p.face, datan2(p.vy, p.vx)) * 0.35;
  }
}
