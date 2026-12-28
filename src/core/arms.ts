/** How the twelve later guns shoot, and what they bring to another gun. sim.ts calls in here from a few short hooks: ready and arm when the trigger goes, armShot for each of their shots in flight, stepArms once a tick, extra for every hit.
 *  To draw: s.wires, s.sentries, s.tars, s.birds and s.wets are lists of what stands in the street. Shots with k "spray" (w icebox or hose), "roll", "tar" and "spike" are in s.shots. Birds are only in s.birds.
 *  On a foe: ice 0 to 1 is how far it has set, frz seconds it stays frozen solid, soak seconds it is wet, reel seconds it is being dragged in. */
import { DT, type WeaponId } from "./data";
import { angDiff, clamp, datan2, dcos, dsin, TAU } from "./dmath";
import { OPEN, WALL } from "./gen/zone";
import { daze, shoved, takes } from "./numb";
import { gunOf, isArm, plain, type Gun } from "./parts";
import { trip } from "./late";
import { St, type FoeE, type Haz, type Shot, type Sim } from "./sim";

/** A wire strung from one end to the other. left: how many more it catches. taut: 0 to 1, just strung or just hit */
export interface Wire { id: number; x: number; y: number; x2: number; y2: number; until: number; left: number; dmg: number; gun: Gun; got: Record<number, number>; taut: number; /** its ends are pegs in the ground, not walls */ peg: [boolean, boolean] }
/** A small sewing machine on the ground. a: where its needle points, hp 0 to 1, fed: the player holds the gun close by, so it runs faster */
export interface Sentry { id: number; x: number; y: number; a: number; hp: number; until: number; born: number; cd: number; n: number; dmg: number; gun: Gun; fed: boolean }
/** Tar on the ground. lit: it has caught fire */
export interface Tar { id: number; x: number; y: number; r: number; until: number; born: number; dmg: number; gun: Gun; lit: boolean }
/** A wind-up bird. tgt: who it is after, 0 while it circles the player */
export interface Bird { id: number; x: number; y: number; px: number; py: number; a: number; v: number; tgt: number; until: number; left: number; dmg: number; gun: Gun; rest: number; hits: number[] }
/** Wet ground */
export interface Wet { id: number; x: number; y: number; r: number; until: number }
interface Reel { f: FoeE; until: number; dmg: number; gun: Gun; hits: number[] }
interface Flung { f: FoeE; until: number; dmg: number; gun: Gun }
/** What the gun in hand has built up. wind: the spike driver, 0 to 1. tune: the gramophone, 0 to 1. grow: a gun welded to one */
export interface ArmState { wind: number; tune: number; tuneT: number; grow: number; gun: Gun | null; /** health that whoever drops may still give back, in points of a hundred */ sips: number; reels: Reel[]; flung: Flung[]; /** the cold spray itself is hitting: that alone never breaks the ice */ icing: boolean }
/** Drinking has its measure: this much at once, and this much more each second */
export const SIP = { most: 9, back: 0.42 } as const;
/** what a drop still gives of n points of health */
export function sip(s: Sim, n: number): number { const k = Math.min(n, s.arm.sips); s.arm.sips -= k; return k; }
export const newArm = (): ArmState => ({ wind: 0, tune: 0, tuneT: 9, grow: 0, gun: null, sips: SIP.most, reels: [], flung: [], icing: false });

export { isArm };
/** guns that put something down at a spot, so a hand-aimed one goes where the hand says */
export const AT_SPOT = new Set<string>(["wire", "sentry", "tar"]);
export const ARM_SHOTS = new Set<string>(["spray", "roll", "tar", "spike"]);
/** seconds and counts that belong to one kind */
export const ARM = {
  wires: 3, wireLife: 10, wireCatch: 5, wireHold: 1.25, sentries: 2, sentryLife: 12, /** a machine with a second gun in it works alone and never misses, so each stitch is worth less */ sentryJoined: 0.55, sentryEvery: 1.1, tars: 4, tarLife: 9, tarR: 2.3, birds: 7, birdLife: 7.5, wets: 14, wetLife: 6,
  tuneFull: 2.4, tuneKeep: 1.5, windFull: 0.62, frozen: 2.4, guard: 0.8, guardWide: 1.15,
} as const;
const in2 = (a: number, b: number, r: number) => a * a + b * b < r * r, sat = (x: number, most: number) => (x * most) / (x + most);

// ------------------------------------------------------------------ pulling the trigger
/** Would a shot do anything now? A machine waits until there is work it can reach, a spike until it is wound, a wire until the old one is spent. */
export function ready(s: Sim, w: Gun, a: number, f: FoeE | null, d: number): boolean {
  const A = s.arm;
  if (w.kind === "drive") { return A.wind >= 1 || !!s.mag || (!!f && in2(f.x - s.x, f.y - s.y, 2.1)); }
  if (s.firing) return true;
  if (w.kind === "sentry" && f) { const n = s.sentries.filter((q) => in2(q.x - f.x, q.y - f.y, w.range * 0.8)).length; return n < 1 + (s.sentries.length < sentriesOf(w) ? 1 : 0) && !(n && s.sentries.length >= sentriesOf(w)); }
  if (w.kind === "tar" && f && s.tars.some((q) => !q.lit && q.until - s.t > 2.5 && in2(q.x - f.x, q.y - f.y, q.r))) { const o = fresh(s, w); return !!o; }
  // one wire still waits between them: let it do its work
  if (w.kind === "wire" && f && !bigOne(f) && f.k !== "gob" && s.wires.some((e) => e.left > 1 && !(f.id in e.got) && between(e, s, f))) return false;
  void a; void d; return true;
}
/** a wire crosses the way from one to the other */
const between = (e: Wire, p: { x: number; y: number }, q: { x: number; y: number }) => { const side = (ax: number, ay: number, bx: number, by: number, x: number, y: number) => (bx - ax) * (y - ay) - (by - ay) * (x - ax) > 0; return side(e.x, e.y, e.x2, e.y2, p.x, p.y) !== side(e.x, e.y, e.x2, e.y2, q.x, q.y) && side(p.x, p.y, q.x, q.y, e.x, e.y) !== side(p.x, p.y, q.x, q.y, e.x2, e.y2); };
const sentriesOf = (w: Gun) => ARM.sentries + (w.pellets > 2 ? 1 : 0);
/** a foe in reach that stands on clean ground, the thickest crowd first */
function fresh(s: Sim, w: Gun): FoeE | null {
  let best: FoeE | null = null, bv = 0; s.near(s.x, s.y, w.range * s.mods.range, (f, d2) => { if (f.k === "nest" || (f.st !== St.hunt && f.st !== St.wind && f.st !== St.lure) || s.tars.some((q) => !q.lit && in2(q.x - f.x, q.y - f.y, q.r))) return; if (f.st === St.lure && f.prio < 2.4) return; let n = 0; s.near(f.x, f.y, 1.7, () => n++); const v = n - Math.sqrt(d2) * 0.15 + 2; if (v > bv && s.los(s.x, s.y, f.x, f.y)) { bv = v; best = f; } }); return best;
}
const shotOf = (s: Sim, k: Shot["k"], w: Gun, a: number, v: number, life: number, dmg: number, r: number, crit: boolean, at: { x: number; y: number } = s): Shot => { const x = at.x + dcos(a) * 0.55, y = at.y + dsin(a) * 0.55; return { id: s.nid++, k, w: w.id, x, y, px: x, py: y, vx: dcos(a) * v, vy: dsin(a) * v, life, age: 0, dmg, pierce: w.pierce + s.mods.pierce, r, hits: [], tx: 0, ty: 0, T: 0, back: false, foe: false, crit, blast: 0, gun: w, bounce: w.bounce, split: false, look: w.look }; };
/** everyone in a wedge before the player, nearest first */
function wedge(s: Sim, a: number, R: number, half: number, los = true): FoeE[] {
  const out: [FoeE, number][] = []; s.near(s.x, s.y, R, (f, d2) => { const d = Math.sqrt(d2), slack = d < 0.9 ? 1 : (f.d.r * 0.8) / d; if (Math.abs(angDiff(a, datan2(f.y - s.y, f.x - s.x))) < half + slack && (!los || s.los(s.x, s.y, f.x, f.y))) out.push([f, d2]); }); return out.sort((p, q) => p[1] - q[1] || p[0].id - q[0].id).map((q) => q[0]);
}
const bigOne = (f: FoeE) => !!f.d.boss || f.k === "nest" || f.k === "marked" || f.d.heavy >= 3;
/** A hit of a gun that throws nothing: what is welded to it happens there. first: the one hit that may also break in two */
function strike(s: Sim, f: FoeE, dm: number, a: number, how: "shot" | "blade", w: Gun, first: boolean) {
  s.onHit(f, dm, a, how, w, NONE); if (first && w.split && s.shots.length < 160) for (let i = 0; i < w.split; i++) shard(s, f, a + (i % 2 ? -1 : 1) * (0.42 + 0.3 * (i >> 1)), dm * 0.5, w);
}
const NONE = null as unknown as Shot;
function shard(s: Sim, f: FoeE, a: number, dmg: number, w: Gun) { s.shots.push({ id: s.nid++, k: "shot", w: null, x: f.x, y: f.y, px: f.x, py: f.y, vx: dcos(a) * 18, vy: dsin(a) * 18, life: 0.4, age: 0, dmg, pierce: 0, r: 0.2, hits: [f.id], tx: 0, ty: 0, T: 0, back: false, foe: false, crit: false, blast: 0, gun: w, bounce: 0, split: true, look: w.look === "saw" ? "saw" : "light" }); }
/** taps whatever can be set off inside a wedge */
function tap(s: Sim, a: number, R: number, half: number, n: number) { for (const h of s.haz) { const dx = h.x - s.x, dy = h.y - s.y; if (in2(dx, dy, R + 0.4) && Math.abs(angDiff(a, datan2(dy, dx))) < half + 0.2 && h.k !== "oil") s.hurtHaz(h, n, 0.05); } }

/** One pull of the trigger for a gun of the later kinds. a: the way, f: who it is meant for, d: how far off, dm: damage. */
export function arm(s: Sim, w: Gun, a: number, f: FoeE | null, d: number, dm: number, crit: boolean) {
  const m = s.mods, R = w.range * m.range, more = 1 + sat(w.pellets - 1, 5) * 0.75, g = s.rng, A = s.arm;
  // what a gun that throws nothing makes of walls: every few swings a blade goes out and bounces
  if (w.bounce && w.kind !== "roll" && w.kind !== "wire" && s.shotN % Math.max(2, 5 - w.bounce) === 0 && s.due("spare", 0.9)) s.blade(s.x + dcos(a) * 0.6, s.y + dsin(a) * 0.6, a, Math.max(16 * s.cfg.stats.dmg, dm * 0.8), w);
  switch (w.kind) {
    case "sweep": {
      const half = Math.min(2.6, 1.15 + (w.pellets - 1) * 0.08 + w.home * 1.5), got = wedge(s, a, R, half), side = s.shotN % 2 ? 1 : -1, hit = dm * more * (1 + sat(w.pierce, 4) * 0.08);
      s.emit({ t: "sweep", x: s.x, y: s.y, a, r: R, n: half, id: side });
      for (let i = 0; i < got.length; i++) { const q = got[i], b = datan2(q.y - s.y, q.x - s.x); strike(s, q, hit, b, "shot", w, i === 0); trip(s, q); if (q.dead || bigOne(q)) continue; const v = (5 * m.knock * w.knock * q.give) / q.d.heavy; shoved(q, w.knock); q.kx += dcos(b + side * 1.25) * v; q.ky += dsin(b + side * 1.25) * v; daze(q, 0.42); }
      if (w.ret) for (const q of got.slice(0, 6)) if (!q.dead) s.onHit(q, hit * 0.35, a, "blade", w, NONE);
      tap(s, a, R, half, 6); return;
    }
    case "bash": {
      const half = Math.min(1.7, 0.8 + (w.pellets - 1) * 0.07 + w.home), got = wedge(s, a, R, half), hit = dm * more * (1 + sat(w.pierce, 4) * 0.1); s.emit({ t: "bash", x: s.x, y: s.y, a, r: R, n: got.length });
      for (let i = 0; i < got.length; i++) { const q = got[i], b = a + angDiff(a, datan2(q.y - s.y, q.x - s.x)) * 0.6; strike(s, q, hit, b, "blade", w, i === 0); trip(s, q); if (q.dead || q.d.boss || q.k === "nest") continue; daze(q, 0.5); fling(s, q, hit * (1 + w.slam), w); }
      if (w.ret) for (const q of got) if (!q.dead) s.onHit(q, hit * 0.35, a, "blade", w, NONE);
      for (const h of s.haz) if (h.k === "drum" && !h.st && !h.vx && !h.vy && in2(h.x - s.x, h.y - s.y, 1.9) && Math.abs(angDiff(a, datan2(h.y - s.y, h.x - s.x))) < half) drumOff(s, h, a); tap(s, a, R, half, 4); return;
    }
    case "spray": {
      const n = Math.min(4, 1 + (w.pellets >> 2)), k = (w.pellets * dm) / n; for (let i = 0; i < n; i++) { const b = a + g.range(-0.13, 0.13) * (1 + w.pellets * 0.12); if (s.shots.length < 190) s.shots.push(shotOf(s, "spray", w, b, w.speed, R / w.speed, k * (1 + sat(w.pierce, 4) * 0.08), 0.42, crit)); } return;
    }
    case "wire": string(s, w, s.x + dcos(a) * clamp(f ? d - 0.7 : d, 1.3, R), s.y + dsin(a) * clamp(f ? d - 0.7 : d, 1.3, R), a, dm * more); return;
    case "sentry": {
      s.fireCd = Math.max(s.fireCd, ARM.sentryEvery / (1 + w.spin * s.wound)); const D = clamp(s.firing ? d : 1.1, 0.9, 3), o = s.landing(s.x + dcos(a) * D, s.y + dsin(a) * D), most = sentriesOf(w); while (s.sentries.length >= most) endSentry(s, 0);
      const q: Sentry = { id: s.nid++, x: o.x, y: o.y, a, hp: 1, until: s.t + ARM.sentryLife, born: s.t, cd: 0.35, n: 0, dmg: dm * (w.mate ? ARM.sentryJoined : 1) * (1 + sat(w.pellets - 1, 5) * 0.5), gun: w, fed: false }; s.sentries.push(q); s.emit({ t: "sentry", x: q.x, y: q.y, id: q.id, a }); return;
    }
    case "hook": hook(s, w, a, R, dm * more); return;
    case "tune": {
      A.tune = A.gun === w && A.tuneT < ARM.tuneKeep ? Math.min(1, A.tune + (1 + w.spin * 0.6) / (w.rate * ARM.tuneFull)) : 0; A.tuneT = 0; A.gun = w; const n = A.tune, half = Math.min(1.5, 0.55 + (w.pellets - 1) * 0.05 + w.home * 0.8), got = wedge(s, a, R, half), hit = dm * more * (0.55 + 2.1 * n) * (1 + sat(w.pierce, 4) * 0.08), shake = n >= 1 && s.shotN % 4 === 0;
      s.emit({ t: "tune", x: s.x, y: s.y, a, r: R, n }); for (let i = 0; i < got.length; i++) { const q = got[i]; strike(s, q, hit, datan2(q.y - s.y, q.x - s.x), "blade", w, i === 0 && s.shotN % 3 === 0); if (shake && !q.dead) daze(q, q.d.boss ? 0.12 : 0.5); }
      if (shake && w.ret) for (const q of got.slice(0, 8)) if (!q.dead) s.onHit(q, hit, a, "blade", w, NONE); return;
    }
    case "roll": { const n = Math.min(3, 1 + (w.pellets >> 2)); for (let i = 0; i < n; i++) { const q = shotOf(s, "roll", w, a + (i - (n - 1) / 2) * 0.24, w.speed, R / w.speed, (dm * w.pellets) / n, 0.5, crit); q.bounce += 1; s.shots.push(q); } return; }
    case "tar": {
      const o = !s.firing && f ? fresh(s, w) : null, D = clamp(o ? Math.sqrt((o.x - s.x) ** 2 + (o.y - s.y) ** 2) : d, 0.9, R), b = o ? datan2(o.y - s.y, o.x - s.x) : a, n = Math.min(3, 1 + (w.pellets >> 2));
      for (let i = 0; i < n; i++) { const c = b + (i ? (i % 2 ? 1 : -1) * 0.42 : 0), q = shotOf(s, "tar", w, c, w.speed, 1, (dm * w.pellets) / n, 0.3, crit); q.tx = s.x + dcos(c) * D; q.ty = s.y + dsin(c) * D; q.T = q.life = Math.max(0.12, D / w.speed); q.vx = (q.tx - q.x) / q.T; q.vy = (q.ty - q.y) / q.T; s.shots.push(q); } return;
    }
    case "birds": { const n = Math.min(3, 1 + (w.pellets >> 2)); for (let i = 0; i < n; i++) release(s, w, a + (i - (n - 1) / 2) * 0.6, (dm * w.pellets) / n); return; }
    case "drive": {
      const full = A.wind >= 0.85, k = full ? 1 : 0.45 + 0.35 * A.wind, n = Math.min(3, 1 + (w.pellets >> 2)); A.wind = 0; if (!full) s.fireCd = Math.max(s.fireCd, 0.5); s.emit({ t: "wind", x: s.x, y: s.y, n: 0 });
      for (let i = 0; i < n; i++) { const q = shotOf(s, "spike", w, a + (i - (n - 1) / 2) * 0.09, w.speed, R / w.speed, ((dm * w.pellets) / n) * k, full ? 0.65 : 0.2, crit); q.pierce = full ? 99 : 1 + w.pierce; q.T = full ? 1 : 0; s.shots.push(q); }
      // the kick of a full one throws back whoever has come too near
      if (full) s.near(s.x, s.y, 1.9, (q) => { if (bigOne(q)) return; const b = datan2(q.y - s.y, q.x - s.x), v = 13 / q.d.heavy; q.kx += dcos(b) * v; q.ky += dsin(b) * v; daze(q, 0.35); }); return;
    }
  }
}

// ------------------------------------------------------------------ what each one leaves
/** a drum sent rolling, as a dash into it does */
function drumOff(s: Sim, h: Haz, a: number) { h.vx = dcos(a) * 10.5; h.vy = dsin(a) * 10.5; h.t = 0; h.n = 0; s.solid[s.cell(h.x, h.y)] = OPEN; s.emit({ t: "kick", x: h.x, y: h.y, a, id: h.i }); s.noise(h.x, h.y, 9, "gun", 1.6, 1, 0, { byPlayer: true }); }
function fling(s: Sim, f: FoeE, dmg: number, gun: Gun) { const l = s.arm.flung; for (const q of l) if (q.f === f) { q.until = s.t + 0.55; q.dmg = dmg; q.gun = gun; return; } if (l.length < 60) l.push({ f, until: s.t + 0.55, dmg, gun }); }
/** how far a line from (x, y) goes before something solid, at most L */
function ray(s: Sim, x: number, y: number, a: number, L: number): [number, boolean] { const c = dcos(a), n = dsin(a); for (let t = 0.3; t < L; t += 0.2) if (s.sol(Math.floor(x + c * t), Math.floor(y + n * t)) !== OPEN) return [t, true]; return [L, false]; }
/** Strings a wire through a spot: between the nearest solid things to either side, or to a peg where there is none. */
function string(s: Sim, w: Gun, x: number, y: number, a: number, dmg: number) {
  const o = s.landing(x, y); let best = 99, B: [number, number, boolean, number, boolean] = [a + TAU / 4, 2.4, false, 2.4, false];
  for (const t of [0, 0.3, -0.3, 0.6, -0.6]) { const b = a + TAU / 4 + t, p = ray(s, o.x, o.y, b, 4.6), q = ray(s, o.x, o.y, b + TAU / 2, 4.6), v = (p[1] ? p[0] : 9) + (q[1] ? q[0] : 9) + Math.abs(t) * 2; if (v < best) { best = v; B = [b, p[1] ? p[0] : Math.min(p[0], 2.4), p[1], q[1] ? q[0] : Math.min(q[0], 2.4), q[1]]; } }
  const most = ARM.wires + Math.min(2, w.bounce), e: Wire = { id: s.nid++, x: o.x + dcos(B[0]) * B[1], y: o.y + dsin(B[0]) * B[1], x2: o.x - dcos(B[0]) * B[3], y2: o.y - dsin(B[0]) * B[3], until: s.t + ARM.wireLife, left: ARM.wireCatch + Math.min(4, w.pierce + s.mods.pierce) + Math.min(2, w.pellets >> 1), dmg, gun: w, got: {}, taut: 1, peg: [!B[2], !B[4]] };
  while (s.wires.length >= most) snap(s, 0); s.wires.push(e); s.emit({ t: "wire", x: e.x, y: e.y, a: e.x2, r: e.y2, id: e.id });
}
function snap(s: Sim, i: number) { const e = s.wires[i]; s.wires.splice(i, 1); s.emit({ t: "wireend", x: (e.x + e.x2) / 2, y: (e.y + e.y2) / 2, id: e.id }); }
function endSentry(s: Sim, i: number, over = false) { const q = s.sentries[i]; s.sentries.splice(i, 1); s.emit({ t: "sentryend", x: q.x, y: q.y, id: q.id, n: over ? 1 : 0 }); }
function endTar(s: Sim, i: number) { const q = s.tars[i]; s.tars.splice(i, 1); s.emit({ t: "tarend", x: q.x, y: q.y, id: q.id }); }
/** the line goes out, through a few of them, and comes back with them */
function hook(s: Sim, w: Gun, a: number, R: number, dmg: number) {
  const c = dcos(a), n = dsin(a), wide = 0.32 + w.home; let end = R; for (let t = 0.6; t < R; t += 0.3) if (s.sol(Math.floor(s.x + c * t), Math.floor(s.y + n * t)) === WALL) { end = t; break; }
  const row: [FoeE, number][] = []; s.near(s.x, s.y, end, (f) => { const dx = f.x - s.x, dy = f.y - s.y, on = dx * c + dy * n; if (on > 0 && on < end && Math.abs(dy * c - dx * n) < f.d.r + wide) row.push([f, on]); }); row.sort((p, q) => p[1] - q[1] || p[0].id - q[0].id);
  const got = row.slice(0, 1 + w.pierce + s.mods.pierce + (w.pellets >> 1)), far = got.length ? got[got.length - 1][1] : end; s.emit({ t: "hook", x: s.x, y: s.y, a: s.x + c * far, r: s.y + n * far });
  for (let i = 0; i < got.length; i++) { const f = got[i][0]; s.onHit(f, dmg * (i ? 0.7 : 1), a, "blade", w, NONE); if (!i && w.split) for (let j = 0; j < w.split; j++) shard(s, f, a + (j % 2 ? -1 : 1) * (0.42 + 0.3 * (j >> 1)), dmg * 0.4, w); if (f.dead) continue; if (bigOne(f)) { f.stun = Math.max(f.stun, f.d.boss ? 0.3 : 0.9); if (!f.d.boss && f.k !== "nest") f.face = datan2(f.y - s.y, f.x - s.x); } else { const l = s.arm.reels; if (!l.some((q) => q.f === f)) l.push({ f, until: s.t + 0.9, dmg: dmg * 0.4, gun: w, hits: [f.id] }); f.reel = 0.9; } }
  for (const h of s.haz) { const dx = h.x - s.x, dy = h.y - s.y, on = dx * c + dy * n; if (on > 0 && on < far && Math.abs(dy * c - dx * n) < 0.5 && h.k !== "oil") s.hurtHaz(h, 20, 0); }
}
export function release(s: Sim, w: Gun, a: number, dmg: number, at: { x: number; y: number } = s) {
  while (s.birds.length >= ARM.birds) s.birds.shift(); const x = at.x + dcos(a) * 0.5, y = at.y + dsin(a) * 0.5;
  s.birds.push({ id: s.nid++, x, y, px: x, py: y, a, v: 8, tgt: 0, until: s.t + ARM.birdLife * (w.ret ? 1.4 : 1), left: 3 + Math.min(3, w.pierce + s.mods.pierce + (w.bounce ? 1 : 0)), dmg, gun: w, rest: 0.12, hits: [] });
}
function pour(s: Sim, x: number, y: number, r: number, dmg: number, gun: Gun, secs: number = ARM.tarLife) {
  const o = s.landing(x, y); while (s.tars.length >= ARM.tars) endTar(s, 0); const q: Tar = { id: s.nid++, x: o.x, y: o.y, r, until: s.t + secs, born: s.t, dmg, gun, lit: false }; s.tars.push(q); s.emit({ t: "tarred", x: q.x, y: q.y, r, id: q.id });
}
function wetten(s: Sim, x: number, y: number, r: number) {
  for (const q of s.wets) if (in2(q.x - x, q.y - y, 1.1)) { q.until = s.t + ARM.wetLife; return; } if (s.wets.length >= ARM.wets) s.wets.shift(); s.wets.push({ id: s.nid++, x, y, r, until: s.t + ARM.wetLife }); s.emit({ t: "wet", x, y, r });
}
/** Ice goes to pieces: hard on the one inside it, and sharp on those beside. Returns what it adds to the blow. */
export function shatter(s: Sim, f: FoeE): number {
  f.frz = 0; f.ice = 0; f.stun = 0; const dm = s.cfg.stats.dmg; s.emit({ t: "shatter", x: f.x, y: f.y, k: "ice", id: f.id }); s.near(f.x, f.y, 1.7, (o) => { if (o !== f && o.frz <= 0) s.hurtFoe(o, 14 * dm, "blade", datan2(o.y - f.y, o.x - f.x), false, 0.6); }); return f.d.boss ? 60 * dm : 34 * dm + f.max * 0.25;
}
function freeze(s: Sim, f: FoeE, n: number) {
  if (f.frz > 0 || f.k === "nest") return; f.ice = Math.min(1, f.ice + (n * Math.max(0.35, takes(f))) / Math.sqrt(f.d.heavy)); f.slow = Math.max(f.slow, 0.5); if (f.ice < 1) return;
  if (f.d.boss) { f.ice = 0; daze(f, 0.35); } else { f.frz = Math.max(0.6, ARM.frozen * takes(f)); daze(f, ARM.frozen); f.stun = Math.max(f.stun, f.frz); } s.emit({ t: "frost", x: f.x, y: f.y, r: 0.7 });
}

// ------------------------------------------------------------------ shots in flight
/** Moves one shot of the later kinds. True when it is done. */
export function armShot(s: Sim, q: Shot): boolean {
  const w = q.gun!, sp = Math.sqrt(q.vx * q.vx + q.vy * q.vy) * DT;
  if (q.k === "tar") {
    q.x += q.vx * DT; q.y += q.vy * DT; if (q.life > 0) return false; const o = s.landing(q.tx, q.ty), r = ARM.tarR * (1 + (w.pellets > 1 ? -0.12 : 0) + w.home * 0.6); q.x = o.x; q.y = o.y; let first = true;
    s.near(o.x, o.y, r - 0.3, (f) => { s.onHit(f, q.dmg, datan2(f.y - o.y, f.x - o.x), "blade", w, NONE); if (first && w.split && !q.split) for (let i = 0; i < w.split; i++) shard(s, f, s.rng.f() * TAU, q.dmg * 0.6, w); first = false; }); pour(s, o.x, o.y, r, q.dmg * 0.55, w);
    if (q.bounce > 0) { const a = datan2(q.vy, q.vx), t = s.landing(o.x + dcos(a) * 3, o.y + dsin(a) * 3); s.shots.push({ ...q, id: s.nid++, px: q.x, py: q.y, tx: t.x, ty: t.y, T: 0.32, life: 0.32, age: 0, vx: (t.x - o.x) / 0.32, vy: (t.y - o.y) / 0.32, dmg: q.dmg * 0.6, bounce: Math.min(1, q.bounce - 1), split: true, hits: [] }); } return true;
  }
  const n = Math.max(1, Math.ceil(sp / 0.4)); let gone = false;
  for (let i = 0; i < n && !gone; i++) {
    const ox = q.x, oy = q.y; q.x += (q.vx * DT) / n; q.y += (q.vy * DT) / n; const c = s.sol(Math.floor(q.x), Math.floor(q.y)), stop = q.k === "roll" ? c !== OPEN : c === WALL;
    if (stop) {
      if (q.k === "spike") { if (q.T) for (const h of s.haz) if (h.k === "wall" && !h.st && in2(h.x - q.x, h.y - q.y, 1.5)) { s.breach(h); s.emit({ t: "wall", x: q.x, y: q.y, k: q.k }); return true; } }
      if (q.k === "roll") for (const h of s.haz) if (h.k !== "cable" && h.k !== "wall" && h.k !== "oil" && !h.st && in2(h.x - q.x, h.y - q.y, h.k === "car" ? 1.8 : 1)) knock(s, h);
      if (q.bounce > 0) { q.bounce--; const bad = (x: number, y: number) => { const v = s.sol(Math.floor(x), Math.floor(y)); return q.k === "roll" ? v !== OPEN : v === WALL; }; let t = false; if (bad(q.x, oy)) { q.vx = -q.vx; t = true; } if (bad(ox, q.y)) { q.vy = -q.vy; t = true; } if (!t) { q.vx = -q.vx; q.vy = -q.vy; } q.x = ox; q.y = oy; q.hits.length = 0; q.life = Math.max(q.life, q.k === "spray" ? 0.2 : 0.5); s.emit({ t: "bounce", x: q.x, y: q.y }); }
      else { s.emit({ t: "wall", x: ox, y: oy, k: q.k }); return true; }
    }
    const a = datan2(q.vy, q.vx);
    s.near(q.x, q.y, q.r, (f) => {
      if (gone || q.hits.includes(f.id)) return; q.hits.push(f.id);
      if (q.k === "spray") return sprayed(s, q, f, a, w);
      const b = q.k === "roll" ? a + clamp(angDiff(a, datan2(f.y - q.y, f.x - q.x)), -0.9, 0.9) : a; s.onHit(f, q.dmg, b, "blade", w, q); if (q.k === "roll") { if (!f.dead && !f.d.boss) daze(f, 0.6); const k = f.d.boss || f.k === "nest" ? 0.4 : 1 - 0.03 * f.d.heavy; q.vx *= k; q.vy *= k; } else { if (!f.dead && !f.d.boss && q.T) daze(f, 0.4); if (--q.pierce < 0) gone = true; }
    });
    if (gone) return true;
    if (q.k !== "spray") for (const h of s.haz) if (h.k !== "cable" && h.k !== "wall" && h.k !== "oil" && h.k !== "crane" && !q.hits.includes(-1 - h.i) && in2(h.x - q.x, h.y - q.y, h.k === "car" ? 1.4 : 0.8)) { q.hits.push(-1 - h.i); if (q.k === "roll" || q.T) knock(s, h); else s.hurtHaz(h, 20, 0); }
  }
  if (q.k === "spray") { q.r = 0.38 + q.age * 0.9; if (w.home && s.tick % 3 === 0) { /* a spray is wide enough to need no aim */ q.r += w.home; } }
  if (q.k === "roll" && (q.vx * q.vx + q.vy * q.vy < 9)) q.life = Math.min(q.life, 0);
  if (q.life <= 0) { if (w.ret && !q.back) { q.back = true; q.dmg *= 0.7; q.vx = -q.vx; q.vy = -q.vy; q.life = q.k === "roll" ? q.age * 0.8 : q.age; q.hits.length = 0; if (q.k === "roll") { const v = Math.sqrt(q.vx * q.vx + q.vy * q.vy) || 1; q.vx *= w.speed / v; q.vy *= w.speed / v; } } else return true; }
  return false;
}
const knock = (s: Sim, h: Haz) => { if (h.k === "car" ? h.st < 3 : h.st === 0) s.hurtHaz(h, h.k === "car" ? 45 : 99, 0.05); };
function sprayed(s: Sim, q: Shot, f: FoeE, a: number, w: Gun) {
  const cold = w.id === "icebox"; f.by = w; f.byT = s.t; s.hitN++; const lucky = w.luck && s.rng.f() < w.luck ? 3 : 1; s.arm.icing = cold; s.hurtFoe(f, q.dmg * lucky, "blade", a, false, w.knock * s.mods.knock * (cold ? 1 : 1 - 0.45 * Math.min(1, q.age * w.speed / w.range))); s.arm.icing = false;
  if (cold) freeze(s, f, 0.125 * (f.soak > 0 ? 1.8 : 1) * (1 + w.chill * 0.3)); else if (!w.burn) { f.soak = 3; f.burn = 0; f.slow = Math.max(f.slow, 0.3); if (s.due("wetten", 0.12)) wetten(s, f.x, f.y, 1.5); }
  if (s.rng.f() < 0.22) s.extras(f, q.dmg * 2.2, w, a, q.split ? NONE : q);
}

// ------------------------------------------------------------------ once a tick
export function stepArms(s: Sim) {
  const A = s.arm, w = s.weapon, dm = s.cfg.stats.dmg; A.tuneT += DT; A.sips = Math.min(SIP.most, A.sips + SIP.back * DT);
  // the spike driver winds up while its owner stands
  if (w && w.kind === "drive" && !s.carry && s.reload <= 0 && s.ammo[s.wi] > 0) { const was = A.wind; A.wind = s.mag || s.dashT > 0 ? Math.max(0, A.wind - DT * 0.7) : Math.min(1, A.wind + (DT / ARM.windFull) * s.mods.rate * (w.rate / 0.75) * (1 + w.spin * 0.5)); if (A.wind !== was && (s.tick % 3 === 0 || A.wind === 1)) s.emit({ t: "wind", x: s.x, y: s.y, n: A.wind, k: "spiker" }); } else A.wind = 0;
  for (const f of s.foes) { if (f.soak > 0) f.soak -= DT; if (f.reel > 0) f.reel -= DT; if (f.frz > 0) { f.frz -= DT; if (f.frz <= 0) { f.frz = 0; f.ice = 0; } } else if (f.ice > 0) f.ice = Math.max(0, f.ice - DT * 0.3); }
  // reeled in, through whoever stands between
  for (let i = A.reels.length - 1; i >= 0; i--) {
    const q = A.reels[i], f = q.f, dx = s.x - f.x, dy = s.y - f.y, d = Math.sqrt(dx * dx + dy * dy); if (f.dead || s.t > q.until || d < 1.5) { A.reels.splice(i, 1); f.reel = 0; if (!f.dead) { f.kx = f.ky = 0; f.stun = Math.max(f.stun, 1.1); s.emit({ t: "reel", x: f.x, y: f.y, id: f.id, n: 1 }); } continue; }
    const v = Math.min(15, 6 + d * 2) / Math.sqrt(Math.max(1, f.d.heavy)); f.kx = (dx / d) * v; f.ky = (dy / d) * v; f.stun = Math.max(f.stun, 0.15); if (s.tick % 3 === 0) s.emit({ t: "reel", x: f.x, y: f.y, id: f.id });
    s.near(f.x, f.y, 0.35, (o) => { if (q.hits.includes(o.id) || A.reels.some((r) => r.f === o)) return; q.hits.push(o.id); s.onHit(o, q.dmg, datan2(o.y - f.y, o.x - f.x), "blade", q.gun, NONE); if (!o.dead && !bigOne(o)) daze(o, 0.5); }); for (const h of s.haz) if (!h.st && h.k !== "cable" && h.k !== "wall" && h.k !== "oil" && in2(h.x - f.x, h.y - f.y, 0.9)) s.hurtHaz(h, 8, 0.05);
  }
  // flung ones hit walls, things that go off, and each other
  for (let i = A.flung.length - 1; i >= 0; i--) {
    const q = A.flung[i], f = q.f, v = Math.sqrt(f.kx * f.kx + f.ky * f.ky); if (f.dead || s.t > q.until) { A.flung.splice(i, 1); continue; } if (v < 3) continue; const a = datan2(f.ky, f.kx), X = f.x + (f.kx / v) * (f.d.r + 0.25), Y = f.y + (f.ky / v) * (f.d.r + 0.25); let hit = 0;
    if (s.sol(Math.floor(X), Math.floor(Y))) hit = 1.3; for (const h of s.haz) if (in2(h.x - X, h.y - Y, h.k === "cable" ? 2.3 : h.k === "car" ? 1.6 : 0.8)) { if (h.k === "cable") hit = Math.max(hit, h.st === 0 ? 1.6 : 0); else if (h.k !== "wall" && h.k !== "oil" && !h.st) { s.hurtHaz(h, 20, 0.05); hit = Math.max(hit, 1); } }
    if (!hit) s.near(X, Y, 0.1, (o) => { if (hit || o === f || o.dead) return; hit = 0.7; s.onHit(o, q.dmg * 0.7, a, "blade", q.gun, NONE); if (!o.dead && !bigOne(o)) { daze(o, 0.4); fling(s, o, q.dmg * 0.6, q.gun); } });
    if (hit) { A.flung.splice(A.flung.indexOf(q), 1); f.by = q.gun; f.byT = s.t; f.kx *= -0.15; f.ky *= -0.15; daze(f, 0.7); s.emit({ t: "slamwall", x: X, y: Y, n: hit }); s.hurtFoe(f, q.dmg * hit, "blade", null); }
  }
  for (let i = s.wires.length - 1; i >= 0; i--) {
    const e = s.wires[i]; if (s.t > e.until || e.left <= 0) { snap(s, i); continue; } e.taut = Math.max(0, e.taut - DT * 3); const dx = e.x2 - e.x, dy = e.y2 - e.y, L2 = dx * dx + dy * dy || 1, L = Math.sqrt(L2), wide = 0.12 + e.gun.home;
    s.near((e.x + e.x2) / 2, (e.y + e.y2) / 2, L / 2, (f) => {
      if (e.left <= 0 || f.k === "stilt" || (f.id in e.got && e.got[f.id] > s.t - (bigOne(f) ? 1.6 : e.gun.ret ? 2.2 : 99))) return; const t = clamp(((f.x - e.x) * dx + (f.y - e.y) * dy) / L2, 0, 1), px = e.x + dx * t, py = e.y + dy * t; if (!in2(f.x - px, f.y - py, f.d.r * 0.7 + wide)) return;
      e.got[f.id] = s.t; e.left--; e.taut = 1; s.emit({ t: "wirehit", x: px, y: py, id: e.id, n: e.left }); strike(s, f, e.dmg, datan2(f.y - s.y, f.x - s.x), "blade", e.gun, e.left % 2 === 0); if (f.dead) return; if (!f.d.boss) { daze(f, f.d.heavy >= 3 ? 0.6 : ARM.wireHold); f.vx = f.vy = 0; f.kx = f.ky = 0; }
    });
  }
  for (let i = s.sentries.length - 1; i >= 0; i--) {
    const q = s.sentries[i], g = q.gun; if (s.t > q.until || q.hp <= 0) { endSentry(s, i, q.hp <= 0); continue; } q.cd -= DT; q.fed = w === g && in2(q.x - s.x, q.y - s.y, 3);
    if (s.tick % 6 === 0) { let n = 0; s.near(q.x, q.y, 0.75, (f) => { if (f.st === St.hunt || f.st === St.wind || f.st === St.lure) n += f.d.heavy >= 3 ? 4 : 1; }); if (n) q.hp -= Math.min(6, n) * 0.034; }
    if (q.cd > 0) continue; const R = Math.min(7.5, g.range * 0.8) * s.mods.range; let b: FoeE | null = null, bd = 1e9; s.near(q.x, q.y, R, (f, d2) => { if ((f.st === St.hunt || f.st === St.wind || (f.st === St.lure && d2 < 16) || f.k === "nest" || f.stun > 0) && f.st !== St.sleep && d2 < bd && s.los(q.x, q.y, f.x, f.y)) { bd = d2; b = f; } }); const f = b as FoeE | null; if (!f) { q.cd = 0.15; continue; }
    q.n++; q.cd = 1 / (g.rate * s.mods.rate * (q.fed ? 1.3 : 1) * (1 + g.spin * Math.min(1, q.n / 20))); const a = datan2(f.y - q.y, f.x - q.x); q.a = a; s.emit({ t: "stitch", x: q.x, y: q.y, a, r: Math.sqrt(bd), id: q.id }); if (q.n % 5 === 0) s.noise(q.x, q.y, g.noise * s.mods.noise, "gun", 2, 1.5, 0.001, {});
    let left = 1 + Math.min(3, g.pierce); if (left < 2) strike(s, f, q.dmg, a, "shot", g, q.n % 3 === 0); else s.near(q.x, q.y, R, (o) => { const dx = o.x - q.x, dy = o.y - q.y; if (left > 0 && dx * dcos(a) + dy * dsin(a) > 0 && Math.abs(dy * dcos(a) - dx * dsin(a)) < o.d.r + 0.1) { left--; strike(s, o, q.dmg, a, "shot", g, q.n % 3 === 0 && o === f); } });
    if (g.ball && q.n % 14 === 0 && s.shots.length < 160) { const p = shotOf(s, "roll", ball(), a, 11, 0.9, q.dmg * 2.6, 0.36, false, q); p.w = null; p.bounce = 1; s.shots.push(p); } if (g.bird && q.n % 16 === 0) release(s, bird(), a, q.dmg * 1.4, q);
    if (g.bounce && q.n % 12 === 0) s.blade(q.x, q.y, a, Math.max(16 * dm, q.dmg * 1.6), g);
  }
  for (let i = s.tars.length - 1; i >= 0; i--) {
    const q = s.tars[i], inside = in2(q.x - s.x, q.y - s.y, q.r + 0.4); if (s.t > q.until) { endTar(s, i); continue; } let hot = s.fires.some((f) => in2(f.x - q.x, f.y - q.y, f.r + q.r - 0.4)) || (s.tick % 3 === 0 && s.shots.some((p) => p.k === "flame" && in2(p.x - q.x, p.y - q.y, q.r))) || (q.gun.burn > 0 && s.t - q.born > 0.3 && !inside);
    s.near(q.x, q.y, q.r - 0.2, (f) => { if (f.k === "nest" || f.k === "stilt") return; f.slow = Math.max(f.slow, 0.4); if (!f.d.boss) { f.vx *= 0.84; f.vy *= 0.84; } if (f.burn > 0 && !inside) hot = true; if (s.tick % 10 === i % 10) { f.by = q.gun; f.byT = s.t; s.hurtFoe(f, q.dmg * 0.33, "blade", null); } });
    if (hot) { q.lit = true; endTar(s, i); s.fire(q.x, q.y, q.r + 0.2, 6.5, 30 * dm * Math.max(1, q.gun.hot / 26)); s.emit({ t: "whoosh", x: q.x, y: q.y, r: q.r }); }
  }
  for (let i = s.wets.length - 1; i >= 0; i--) { const q = s.wets[i]; if (s.t > q.until) { s.wets.splice(i, 1); continue; } if (s.tick % 5) continue; for (const f of s.fires) if (in2(f.x - q.x, f.y - q.y, q.r + 0.5)) f.until = Math.min(f.until, s.t + 0.3); s.near(q.x, q.y, q.r - 0.2, (f) => { f.soak = Math.max(f.soak, 0.4); f.burn = 0; }); if (s.tick % 15 === 0) current(s, q); }
  stepBirds(s);
}
/** a live cable runs through wet ground that touches it */
function current(s: Sim, q: Wet) { const c = s.haz.find((h) => h.k === "cable" && h.st === 0 && h.charge > 0 && in2(h.x - q.x, h.y - q.y, q.r + 2.4)); if (!c) return; let n = 0; s.near(q.x, q.y, q.r - 0.2, (f) => { if (in2(f.x - c.x, f.y - c.y, 2.3) || c.charge <= 0) return; c.charge -= f.d.boss ? 3 : 0.8; n++; s.hurtFoe(f, 27 * s.hz() * s.mods.hazardVolt, "volt", null, true); f.stun = Math.max(f.stun, 0.34 + s.mods.voltStun); }); if (n) s.emit({ t: "zap", x: q.x, y: q.y, r: q.r }); }
function stepBirds(s: Sim) {
  const taken = new Set<number>(); for (const b of s.birds) if (b.tgt) taken.add(b.tgt);
  for (let i = s.birds.length - 1; i >= 0; i--) {
    const b = s.birds[i], w = b.gun; b.px = b.x; b.py = b.y; b.rest -= DT; if (s.t > b.until || b.left <= 0) { s.birds.splice(i, 1); s.emit({ t: "birdend", x: b.x, y: b.y, id: b.id }); continue; }
    let f = b.tgt ? s.foes.find((q) => q.id === b.tgt && !q.dead) ?? null : null; if (f && !in2(f.x - s.x, f.y - s.y, w.range * s.mods.range + 4)) f = null;
    if (!f && b.rest <= 0) { b.tgt = 0; let best: FoeE | null = null, bv = 1e9; s.near(b.x, b.y, 9, (q, d2) => { if ((q.st !== St.hunt && q.st !== St.wind && !(q.st === St.lure && in2(q.x - s.x, q.y - s.y, 5)) && !(q.k === "nest")) || !in2(q.x - s.x, q.y - s.y, w.range * s.mods.range)) return; const v = Math.sqrt(d2) + (taken.has(q.id) ? 7 : 0) + (b.hits.includes(q.id) ? 3 : 0) + (q.k === "gob" || q.k === "crier" || q.k === "mender" ? -4 : 0); if (v < bv && s.los(b.x, b.y, q.x, q.y)) { bv = v; best = q; } }); const o = best as FoeE | null; f = o; if (o) { b.tgt = o.id; taken.add(o.id); } else b.rest = 0.2; }
    const c = i * 2.4 + s.t * 3, tx = f ? f.x : s.x + dcos(c) * 1.7, ty = f ? f.y : s.y + dsin(c) * 1.7, want = datan2(ty - b.y, tx - b.x), fast = f ? w.speed : in2(tx - b.x, ty - b.y, 1) ? 6 : w.speed * 0.8; b.v += (fast - b.v) * 0.2; b.a += clamp(angDiff(b.a, want), -0.38 - w.home, 0.38 + w.home);
    const X = b.x + dcos(b.a) * b.v * DT, Y = b.y + dsin(b.a) * b.v * DT; if (s.sol(Math.floor(X), Math.floor(Y)) === WALL) { b.a += 1.9; b.tgt = 0; } else { b.x = X; b.y = Y; }
    if (f && b.rest <= 0 && in2(f.x - b.x, f.y - b.y, f.d.r + 0.35)) { const a = b.a; b.left--; b.hits.push(f.id); b.tgt = 0; b.rest = 0.3; s.emit({ t: "peck", x: f.x, y: f.y, id: b.id }); strike(s, f, b.dmg, a, "shot", w, true); if (!f.dead && !bigOne(f)) f.stun = Math.max(f.stun, 0.15); b.a += 2.6; }
  }
}

// ------------------------------------------------------------------ what they bring to another gun
/** Before a shot leaves: what the second gun makes of standing still, and of holding the trigger down. */
export function lift(s: Sim, w: Gun): number { const A = s.arm; let k = 1; if (w.grow) { A.grow = A.gun === w && s.lastShot < Math.max(0.5, 1.6 / w.rate) ? Math.min(1, A.grow + 1 / Math.max(3, w.rate * 2.5)) : 0; if (w.kind !== "tune") A.gun = w; k *= 1 + w.grow * A.grow; } if (w.still && s.stillT > 0.6) k *= 1 + w.still; return k; }
/** With each shot: a lash, a ball, a bird, or a stitch at someone else. */
export function sideshow(s: Sim, w: Gun, a: number, f: FoeE | null, dm: number) {
  const k = s.dmgMul(), full = Math.min(60, dm * w.pellets), n = s.shotN;
  if (w.lash && n % w.lash === 0 && s.due("lash", 0.7)) { const R = 3; s.emit({ t: "sweep", x: s.x, y: s.y, a, r: R, n: 1.3, id: n % 2 ? 1 : -1 }); for (const q of wedge(s, a, R, 1.3)) { const b = datan2(q.y - s.y, q.x - s.x); q.by = w; q.byT = s.t; s.hurtFoe(q, Math.max(16 * k, full * 0.6), "blade", b, false, 0.8); if (!q.dead && !bigOne(q)) q.stun = Math.max(q.stun, 0.4); } }
  if (w.ball && n % w.ball === 0 && s.due("ball", 1.1) && s.shots.length < 160) { const q = shotOf(s, "roll", ball(), a, 11, 0.9, Math.max(22 * k, full * 0.9), 0.36, false); q.w = null; q.bounce = 1; s.shots.push(q); }
  if (w.bird && n % w.bird === 0 && s.due("bird", 0.9)) release(s, bird(), a + (n % 2 ? 1 : -1), Math.max(13 * k, full * 0.4));
  if (w.aside && s.due("aside", 0.18)) { let b: FoeE | null = null, bd = 1e9; s.near(s.x, s.y, Math.min(9, w.range), (q, d2) => { if (q !== f && (q.st === St.hunt || q.st === St.wind) && d2 < bd && s.los(s.x, s.y, q.x, q.y)) { bd = d2; b = q; } }); const q = b as FoeE | null; if (q) { const c = datan2(q.y - s.y, q.x - s.x); s.emit({ t: "stitch", x: s.x, y: s.y, a: c, r: Math.sqrt(bd), id: 0 }); q.by = w; q.byT = s.t; s.hurtFoe(q, dm * Math.min(3, w.pellets) * w.aside, "shot", c, false, 0.2); } }
}
/** the plain guns a ball and a bird come from when another gun lets them go */
const ball = () => gunOf(plain("kegler")), bird = () => gunOf(plain("flock"));
/** With each hit: wet, tripped, cold, a wire, a drop of tar. */
export function extra(s: Sim, f: FoeE, dm: number, w: Gun, a: number) {
  if (w.trip && !f.dead && !bigOne(f) && s.rng.f() < w.trip && daze(f, 0.55)) { const v = 4 / f.d.heavy; f.kx += dcos(a + 1.3) * v; f.ky += dsin(a + 1.3) * v; }
  if (w.soak && !f.dead) f.soak = Math.max(f.soak, w.soak); if (w.slam && w.kind !== "bash" && !f.dead && !f.d.boss) fling(s, f, Math.min(60 * s.cfg.stats.dmg, Math.max(12 * s.cfg.stats.dmg, dm)) * w.slam, w);
  if (w.snare && s.hitN % w.snare === 0 && s.due("snare", 1.6)) string(s, WIRE(w), f.x, f.y, a, Math.max(18 * s.cfg.stats.dmg, Math.min(50 * s.cfg.stats.dmg, dm)));
  if (w.tarry && s.hitN % w.tarry === 0 && s.due("tarry", 2)) pour(s, f.x, f.y, 1.5, Math.max(8 * s.cfg.stats.dmg, dm * 0.3), w, 5);
}
/** a wire strung by a hit carries none of the gun's own tricks, or it would string another */
const bare = new WeakMap<Gun, Gun>(), WIRE = (w: Gun): Gun => { let q = bare.get(w); if (!q) { q = { ...w, snare: 0, split: 0, bounce: 0, home: 0, ret: false, pellets: 1, pierce: Math.min(1, w.pierce) }; bare.set(w, q); } return q; };
/** The share of a blow from the front that still gets through while a door is held up. */
export function guard(s: Sim, from: { x: number; y: number }, how: string): number {
  const w = s.weapon, g = w ? (w.kind === "bash" ? Math.max(ARM.guard, w.guard) : w.guard) : 0; if (!g || s.carry || how === "boom" || how === "cold" || how === "spores" || how === "fire" || how === "shock" || how === "tram" || how === "crush") return 1;
  const a = s.lastShot < 1.2 ? s.aimA : s.face; if (Math.abs(angDiff(a, datan2(from.y - s.y, from.x - s.x))) > ARM.guardWide) return 1; s.emit({ t: "guard", x: s.x + dcos(a) * 0.6, y: s.y + dsin(a) * 0.6, a }); return 1 - g;
}
/** ground made wet by a hose */
export const soaked = (s: Sim, x: number, y: number): boolean => { for (const q of s.wets) if (in2(q.x - x, q.y - y, q.r)) return true; return false; };
export type { WeaponId };
