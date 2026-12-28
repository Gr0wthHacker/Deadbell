/** The six late bosses, and what all ten share: a cap on what one opening lets through, phases, and a harder form of the first four from line 16 on. sim.ts calls in from a few short hooks.
 *  To draw: s.parcels, s.horses, s.pools, s.lanes, s.prints and s.quiets are lists of what they leave in the street. On the boss itself: f.vuln seconds it stays open, f.b its phase and what it is up to.
 *  Everything heavy is marked on the ground through s.slam, or by a lit lane, for at least WARN seconds.
 *  Events, all with x, y and mostly id. All: boss, phase {k, n}, openup {n, k} it is open but on its feet, stagger {n, k} it reels, wind. Postmaster: parcel {n; a, r: thrown from}, parcelkick {a}, foryou, parcelpop {r}, parcelhit {n of 3}, parcelend. Carousel: whirl {r, n}, lean {n} a rider leans out to strike, leanbell, fling {a} they throw something, trip, horsedown {n left}, remount.
 *  Diver: dive, bubbles {n, r once it is under you}, surface, bonk {k: car, drum, wire, ice}, pool {r}, poolice {r}, poolend. Understudy: copy {k}, act {a, k: a gun, a Ringer, bell or crowd, n}, bossdash {a}, vanish {a, r}. Signalman: signal {a, r, n}, points {a, r, n} the lane bends, trams {a, r}, ownlane, laneend. Hush: breath {a}, gasp {n} before it strikes, seen {n, k}, quieted {r, n}, snuff {k: hush}. */
import { DT, type FoeId, type WeaponId } from "./data";
import { angDiff, clamp, datan2, dcos, dsin, TAU } from "./dmath";
import { OPEN, WALL } from "./gen/zone";
import { St, type FoeE, type Sim } from "./sim";
import { GATES, newHalf, outAt, stepBlows, turned } from "./turns";

/** A ticking parcel. left: seconds until it goes off, n: what it began at, root: it has swollen and no longer moves, you: it follows the player, air: 1 to 0 while it is still in the air, thrown from (sx, sy) to (x, y) */
export interface Parcel { id: number; x: number; y: number; vx: number; vy: number; left: number; n: number; root: boolean; you: boolean; air: number; sx: number; sy: number; by: number; dmg: number; r: number; /** it has met its sender: only that one feels it */ tame: boolean; /** the last one in the bag. It clears half the street */ big?: boolean }
/** One horse with its rider. a: the way it runs, hp 0 to 1, down: it lies still, lean: seconds its rider leans out, bump: seconds since it was last hit */
export interface Horse { id: number; x: number; y: number; px: number; py: number; a: number; hp: number; down: boolean; lean: number; bump: number; cd: number; trip: number; by: number; /** it broke loose and runs along this blow, see turns.ts */ out?: number }
/** Standing water. want: how far it will spread, ice: seconds it stays frozen, live: seconds current runs in it */
export interface Pool { id: number; x: number; y: number; r: number; want: number; ice: number; live: number; by: number }
/** A lit lane: from (x, y) along a for len meters, then from (bx, by) along a2 for len2 (0: it ends there). wait: seconds until the tram comes, n: what it began at, at: how far the tram has come, or -1. half: half its width */
export interface Lane { id: number; x: number; y: number; a: number; len: number; bx: number; by: number; a2: number; len2: number; wait: number; n: number; at: number; half: number; own: number; hit: number[]; /** seconds until the points are thrown, 0 when they stay */ bend: number }
/** A footprint of someone unseen. a: which way it points, fake: it leads nowhere */
export interface Print { x: number; y: number; a: number; until: number; left: boolean; fake: boolean }
/** A patch where no bell rings */
export interface Quiet { x: number; y: number; r: number; until: number }
/** walk: on its way. work: at its trick (leaves a parcel, raises the lantern, makes a puddle, plays a gun). throw: several at once. dive, under, rise: the diver. whirl: the ring opens wide. down: open and reeling. stalk, lunge: the hush. bell, act, dash: the understudy. turn, new: see turns.ts */
export type BossMode = "turn" | "new" | "walk" | "work" | "throw" | "dive" | "under" | "rise" | "whirl" | "down" | "stalk" | "lunge" | "bell" | "act" | "dash";
/** What a boss is up to. phase: 0, 1, 2. t: seconds left in the mode it is in */
export interface BossState {
  phase: number; mode: BossMode; t: number; /** its health when it came, and how much more it can be hurt right now, see ration */ full: number; room: number; /** it has shown itself */ met: boolean; /** was it open a tick ago */ was: boolean; /** seconds of its own stagger. Any other stun wears off fast */ hold: number; age: number; /** the harder form */ hard: boolean;
  /** understudy: the gun it plays now */ gun: WeaponId | null; /** hush: seconds it can still be seen. Everyone else: 9 */ seen: number; /** diver: under the water */ under: boolean;
  tx: number; ty: number; cd: number; cd2: number; cd3: number; cd4: number; n: number; hits: number; dir: number; ang: number; rad: number; hroom: number; field: Uint16Array | null; at: number; ox: number; oy: number; /** seconds until its new attack, and how many it has made since the turn */ nw: number; nn: number;
}

/** the least warning before anything heavy lands, s */
export const WARN = 0.72;
/** from this line on the first four come back with one more trick */
export const HARD_LINE = 16;
export const PARCEL = { fuse: 5, root: 0.95, r: 1.9, need: 3, push: 4.4, kick: 10.5, follow: 2.9, most: 9 } as const;
export const RING = { rad: 2.8, wide: 4.5, need: 4 } as const;
export const POOL = { most: 7, r: 2.6, grow: 0.4 } as const;
export const LANE = { half: 1.5, len: 17, v: 27, nose: 2.6, dmg: 13 } as const;
export const HUSH = { silent: 4.2, ear: 12, shown: 4.5 } as const;
interface P { x: number; y: number }
const in2 = (a: P, b: P, r: number) => (a.x - b.x) ** 2 + (a.y - b.y) ** 2 < r * r;
const far = (a: P, b: P) => Math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2);
const way = (a: P, b: P) => datan2(b.y - a.y, b.x - a.x);

const OLD: FoeId[] = ["haulback", "choir", "lamplighter", "sexton"];
export function newBoss(s: Sim, f: FoeE): BossState {
  return { phase: 0, mode: "walk", t: 0, full: f.max, room: f.max * 0.05, met: false, was: false, hold: 0, age: 0, hard: s.cfg.spec.line >= HARD_LINE && OLD.includes(f.k), gun: null, seen: f.k === "hush" ? 0 : 9, under: false, tx: f.x, ty: f.y, cd: 2, cd2: 7, cd3: 0, cd4: 5, n: 0, hits: 0, dir: 1, ang: 0, rad: RING.rad, hroom: 1, field: null, at: 0, ox: s.x, oy: s.y, nw: 0, nn: 0 };
}

/** a boss hits hard enough already: it feels less of how a line climbs than the crowd does, so that nothing it does ends a ride from full health */
export const bossBite = (k: number): number => 1 + (k - 1) * 0.35;
/** the first four grow less on the way up: later on it is their new trick that makes them hard */
export const bossBulk = (k: FoeId, hp: number): number => (OLD.includes(k) ? 1 + (hp - 1) * 0.12 : hp);
/** how much longer a mark waits on the way to line 30 */
export const slack = (s: Sim) => 1.28 - 0.28 * clamp((s.cfg.spec.line - 6) / 24, 0, 1);
// ------------------------------------------------------------------ what a blow is worth
/** what comes through while it is shut */
const SHUT: Partial<Record<FoeId, number>> = { postmaster: 0.4, carousel: 0.4, diver: 0.5, understudy: 0.6, signalman: 0.45, hush: 0.35 };
/** seconds it would take to wear one down from full, shut and open, with the strongest gun there is; and what gets through past that */
const PACE = { shut: 105, open: 26, bonus: 0.03, leak: 0.07 } as const;
/** some stay open longer than others */
const LONG: Partial<Record<FoeId, number>> = { lamplighter: 40, choir: 31, haulback: 21, sexton: 21, diver: 19, postmaster: 21, signalman: 21, understudy: 33, hush: 33 };
export const isOpen = (f: FoeE): boolean => (f.k === "haulback" ? !f.plated : f.k === "sexton" ? f.stun > 0 : f.vuln > 0);
/** how much of a blow a late boss feels. The understudy knows its own part too well to be hurt by it */
export function bossWeigh(s: Sim, f: FoeE, how: string): number {
  const b = f.b, k = SHUT[f.k]; if (b?.mode === "turn") return 0.1; if (!b || k === undefined) return 1; if (b.under) return 0; if (f.k === "understudy" && b.mode === "dash") return 0.1;
  let m = f.vuln > 0 ? 1 : k; if (f.k === "understudy" && f.vuln <= 0 && how !== "hazard" && knowsPart(s, b)) m *= 0.45; if (b.age > 140) m *= 1 + Math.min(2, (b.age - 140) / 40); return m;
}
/** What gets through of a blow. A strong gun ends an opening's worth sooner, and past that only a little more comes through, so nobody skips the fight. A phase ends where it ends. */
export function ration(s: Sim, f: FoeE, dmg: number): number {
  const b = f.b; if (!b || dmg <= 0) return dmg; if (f.k === "carousel" && f.vuln <= 0) dmg = spill(s, f, b, dmg);
  const in_ = Math.min(dmg, b.room); b.room -= in_; let out = in_ + (dmg - in_) * PACE.leak; const g = GATES[f.k]?.[b.phase];
  if (g !== undefined && f.hp - out <= f.max * g) { out = Math.max(0, f.hp - f.max * g); turn(s, f, b); } return out;
}
/** A stagger is its own doing; anything else that stuns it wears off in a blink */
export function steady(f: FoeE) { const b = f.b; if (!b) return; b.hold -= DT; if (f.stun > Math.max(0, b.hold)) f.stun = Math.max(0, b.hold, f.stun - DT * 6); }
/** the opening a fight is about: it reels, and everything comes through */
export function open(s: Sim, f: FoeE, secs: number, reel = true) {
  const b = f.b!; if (b.mode === "turn") return; f.vuln = Math.max(f.vuln, secs); b.room = Math.max(b.room, f.max * PACE.bonus); if (!reel) { s.emit({ t: "openup", x: f.x, y: f.y, id: f.id, n: secs, k: f.k }); return; }
  f.stun = Math.max(f.stun, secs); b.hold = Math.max(b.hold, secs); f.st = St.hunt; b.mode = "down"; b.t = secs; s.emit({ t: "stagger", x: f.x, y: f.y, id: f.id, n: secs, k: f.k });
}
/** half beaten: it shakes itself, shuts, and changes how it fights */
function turn(s: Sim, f: FoeE, b: BossState) {
  b.phase++; f.vuln = 0; f.stun = b.hold = 0; f.st = St.hunt; b.hits = 0; b.under = false; turned(s, f, b); b.room = 0; b.cd = Math.max(b.cd, 1.1); b.cd2 = Math.min(b.cd2, 2.2); b.cd3 = Math.min(b.cd3, 3.5); b.cd4 = Math.min(b.cd4, 3); s.emit({ t: "phase", x: f.x, y: f.y, id: f.id, k: f.k, n: b.phase });
  s.noise(f.x, f.y, 20, "scream", 2, 2, 0.05, {}); if (f.k === "hush") { b.seen = b.t; dark(s, f, b); }
}
/** whether a gun can find it: not under the water, and not while nobody sees it */
export const hidden = (f: FoeE): boolean => !!f.b && (f.b.under || f.b.seen <= 0);

// ------------------------------------------------------------------ once a tick
/** walks to a spot by the way that is open */
function goTo(s: Sim, f: FoeE, b: BossState, x: number, y: number, sp: number, close = 0.6) {
  if (!b.field) { b.field = new Uint16Array(s.w * s.h); b.at = -99; } if (s.tick - b.at > 20 || !in2({ x: b.tx, y: b.ty }, { x, y }, 0.8)) { b.at = s.tick; b.tx = x; b.ty = y; s.fillField(b.field, x, y); } s.follow(f, b.field, sp, x, y, close);
}
export const free = (s: Sim, x: number, y: number) => s.sol(Math.floor(x), Math.floor(y)) === OPEN && s.playerField[s.cell(x, y)] < 65535;
/** a mark on open ground, never one drawn on a roof */
export function mark(s: Sim, f: FoeE, x: number, y: number, r: number, wait: number, dmg: number): boolean { if (s.sol(Math.floor(x), Math.floor(y)) === WALL) return false; s.slam(f, x, y, r, Math.max(WARN, wait * slack(s)), dmg); return true; }
/** marks in a row from (x, y) along a, as far as the wall */
function row(s: Sim, f: FoeE, x: number, y: number, a: number, from: number, step: number, n: number, r: number, wait: number, more: number, dmg: number) { for (let i = 0; i < n; i++) { const d = from + i * step, X = x + dcos(a) * d, Y = y + dsin(a) * d; if (!mark(s, f, X, Y, r, wait + i * more, dmg)) return; } }
/** a ring of marks with a way out: gap is how many stay empty, and where they start is on the side with the most room */
function ring(s: Sim, f: FoeE, x: number, y: number, R: number, n: number, gap: number, r: number, wait: number, dmg: number) {
  let g0 = 0, bv = -1; for (let i = 0; i < n; i++) { const a = (i / n) * TAU; let v = s.rng.f(); for (let d = 1; d < R + 2.5; d += 0.8) { if (s.sol(Math.floor(x + dcos(a) * d), Math.floor(y + dsin(a) * d))) break; v++; } if (v > bv) { bv = v; g0 = i; } }
  for (let i = 0; i < n; i++) { const off = Math.min((i - g0 + n) % n, (g0 - i + n) % n); if (off * 2 < gap) continue; const a = (i / n) * TAU; mark(s, f, x + dcos(a) * R, y + dsin(a) * R, r, wait, dmg); }
}
/** a swing at arm's length: marks what is before it */
function swing(s: Sim, f: FoeE, r: number, wait: number, dmg: number, ahead = 1.5) { const a = way(f, s); f.st = St.wind; f.t = Math.max(WARN, wait); f.wa = a; mark(s, f, f.x + dcos(a) * ahead, f.y + dsin(a) * ahead, r, wait, dmg); s.emit({ t: "wind", x: f.x, y: f.y, id: f.id, k: f.k }); }

/** A boss thinks. What the first four do outside of a turn and their new attack is in sim.ts; this returns false for that. */
export function bossStep(s: Sim, f: FoeE, d: number, sp: number, rage: number): boolean {
  const b = f.b; if (!b) return false; b.t -= DT; if (newHalf(s, f, b, d)) return true; if (SHUT[f.k] === undefined) return false; b.cd -= DT * rage; b.cd2 -= DT * rage; b.cd3 -= DT; b.cd4 -= DT;
  switch (f.k) { case "postmaster": postmaster(s, f, b, d, sp, rage); break; case "carousel": carousel(s, f, b, d, sp); break; case "diver": diver(s, f, b, d, sp, rage); break; case "understudy": understudy(s, f, b, d, sp, rage); break; case "signalman": signalman(s, f, b, d, sp, rage); break; default: hush(s, f, b, d, sp, rage); } return true;
}
/** What they leave in the street, and what holds for all ten. Called after everything else has moved. */
export function stepBosses(s: Sim) {
  if (s.stopT > 0) return; let any = false;
  for (const f of s.foes) { const b = f.b; if (!b || f.dead || f.st === St.sleep) continue; any = true; b.age += DT; const o = isOpen(f), full = f.max; if (o && !b.was) b.room = Math.max(b.room, full * PACE.bonus); b.was = o; b.room = Math.min(Math.max(b.room, full * (o ? 0.05 : 0.02)), b.room + (full * DT) / (o ? LONG[f.k] ?? PACE.open : PACE.shut)); if (!o) b.room = Math.min(b.room, full * 0.02); b.hroom = Math.min(0.5, b.hroom + DT / 3.3); }
  if (!any && !s.parcels.length && !s.horses.length && !s.pools.length && !s.lanes.length && !s.prints.length && !s.quiets.length && !s.blows.length && !s.pits.length) return;
  const owner = (id: number) => { const f = s.foes.find((q) => q.id === id); return f && !f.dead ? f : null; };
  if (s.parcels.length) stepParcels(s, owner); if (s.horses.length) stepHorses(s, owner); if (s.pools.length) stepPools(s, owner); if (s.lanes.length) stepLanes(s, owner);
  if (s.blows.length || s.pits.length) stepBlows(s, owner);
  if (s.prints.length) s.prints = s.prints.filter((q) => s.t < q.until); if (s.quiets.length) s.quiets = s.quiets.filter((q) => s.t < q.until);
  for (const f of s.foes) if (f.k === "hush" && f.b && !f.dead) reveal(s, f, f.b);
}

// ------------------------------------------------------------------ the Postmaster
/** Walks its round and leaves a parcel at each door. Three of its own under it, and the mailbag splits. */
function postmaster(s: Sim, f: FoeE, b: BossState, d: number, sp: number, rage: number) {
  const mine = s.parcels.length;
  if (s.tick % 30 === 0) { b.ox = s.x; b.oy = s.y; }
  if (b.mode === "work" || b.mode === "throw") {
    f.vx *= 0.7; f.vy *= 0.7; if (b.t > 0) return; const was = b.mode; b.mode = "walk";
    if (was === "work") { leave(s, f, f.x, f.y, fuse(b), false, 0); if (b.phase && mine < PARCEL.most - 3) leave(s, f, b.ox, b.oy, fuse(b) + 0.6, false, 1); return; }
    // one of two patterns, and both have a way out
    const n = b.n++ % 3, L = 1.35; if (n === 2) { const q = leave(s, f, f.x + dcos(way(f, s)) * 1.2, f.y + dsin(way(f, s)) * 1.2, 7.5, false, 0); if (q) { q.you = true; s.emit({ t: "foryou", x: q.x, y: q.y, id: q.id, n: q.left }); } return; }
    if (n === 0) { leave(s, f, s.x, s.y, L, false, 1); const g = s.rng.int(0, 5); for (let i = 0; i < 6; i++) if (i !== g && i !== (g + 1) % 6) { const a = (i / 6) * TAU; leave(s, f, s.x + dcos(a) * 3, s.y + dsin(a) * 3, L, false, 1); } }
    else { const a = way(f, s), g = s.rng.int(0, 1) ? 1 : -1; for (let i = -2; i <= 2; i++) if (i !== g) leave(s, f, s.x + dcos(a + TAU / 4) * i * 2.4, s.y + dsin(a + TAU / 4) * i * 2.4, L + 0.1 * (i + 2), false, 1); }
    return;
  }
  if (d < f.d.reach + 0.5 && f.cd <= 0) { swing(s, f, 2.1, 0.8, 14); f.cd = f.d.cd + 0.8; return; }
  if (b.phase && b.cd2 <= 0 && d < 13) { b.cd2 = b.phase > 1 ? 6.5 : 8.5; b.mode = "throw"; b.t = 0.55; f.wa = way(f, s); s.emit({ t: "wind", x: f.x, y: f.y, id: f.id, k: f.k }); return; }
  if (b.cd <= 0 && mine < PARCEL.most - 2) { b.cd = 2.5; b.mode = "work"; b.t = 0.3; b.hits = Math.max(0, b.hits); pick(s, f, b); return; }
  // the round: a door, then you, then a door
  if (b.cd4 <= 0 || in2(f, { x: b.ang, y: b.rad }, 1)) pick(s, f, b); if (s.quietT < 3 && d > 7) s.follow(f, s.playerField, sp * 1.25, s.x, s.y, 1.3); else goTo(s, f, b, b.ang, b.rad, sp * (rage > 1 ? 1.1 : 1), 0.5);
}
const fuse = (b: BossState) => PARCEL.fuse - b.phase * 0.5;
function pick(s: Sim, f: FoeE, b: BossState) {
  b.cd4 = 4.5; b.dir = b.dir > 0 ? -1 : 1; b.ang = s.x; b.rad = s.y; if (b.dir > 0) return; let bv = -1e9;
  const test = (x: number, y: number, v: number) => { if (!free(s, x, y)) return; const D = far(s, { x, y }); if (D > 9 || D < 1.6) return; v += s.rng.f() * 3 - Math.abs(far(f, { x, y }) - 4) * 0.4; if (v > bv) { bv = v; b.ang = x; b.rad = y; } };
  for (const p of s.zone.props) if (p.k === "doorway") test(p.x, p.y, 2.5); for (let i = 0; i < 8; i++) { const a = s.rng.f() * TAU; test(s.x + dcos(a) * 3.4, s.y + dsin(a) * 3.4, 0); }
}
/** puts one down, or throws it there */
export function leave(s: Sim, f: FoeE, x: number, y: number, left: number, you: boolean, air: number): Parcel | null {
  if (s.parcels.length >= PARCEL.most) return null; const o = free(s, x, y) ? { x, y } : s.landing(x, y); if (!in2(o, { x, y }, 1.4)) return null; const hot = left < 2;
  const p: Parcel = { id: s.nid++, x: o.x, y: o.y, vx: 0, vy: 0, left, n: left, root: false, you, air, sx: f.x, sy: f.y, by: f.id, dmg: hot ? 11 : 14, r: hot ? 1.4 : PARCEL.r, tame: false }; s.parcels.push(p); s.emit({ t: "parcel", x: p.x, y: p.y, id: p.id, n: left, ...(air ? { a: f.x, r: f.y } : {}) }); return p;
}
function stepParcels(s: Sim, owner: (id: number) => FoeE | null) {
  const boom = s.ev.filter((e) => e.t === "blast" || e.t === "pop" || e.t === "thud" || e.t === "gust");
  for (let i = s.parcels.length - 1; i >= 0; i--) {
    const p = s.parcels[i]; if (!p) continue; /* a turn takes them all */ const f = owner(p.by); if (!f) { s.parcels.splice(i, 1); s.emit({ t: "parcelend", x: p.x, y: p.y, id: p.id }); continue; } p.left -= DT;
    if (p.air > 0) { p.air -= DT / 0.4; if (p.air < 0) p.air = 0; }
    if (!p.root && p.left <= PARCEL.root) { p.root = true; p.vx = p.vy = 0; if (!p.tame) s.slam(f, p.x, p.y, p.r, p.left, p.dmg); }
    if (p.left <= 0) {
      s.parcels.splice(i, 1); s.emit({ t: "parcelpop", x: p.x, y: p.y, r: p.r, id: p.id }); if (!in2(p, f, (p.big ? 2.2 : p.r) + f.d.r) || f.st === St.sleep) continue; const b = f.b!; b.hits += p.big ? PARCEL.need : p.you ? 2 : 1; s.emit({ t: "parcelhit", x: f.x, y: f.y, id: f.id, n: Math.min(PARCEL.need, b.hits) });
      s.hurtFoe(f, f.max * 0.025, "hazard", null, false); if (f.dead || b.mode === "turn") continue; if (b.hits >= PARCEL.need) { b.hits = 0; open(s, f, 6); b.cd = 1.5; b.cd2 = Math.max(b.cd2, 3); } else if (f.vuln <= 0) { f.vuln = 1.5; b.mode = "walk"; b.cd = Math.max(b.cd, 1); } continue;
    }
    if (p.root || p.air > 0) continue; const dx = p.x - s.x, dy = p.y - s.y, d = Math.sqrt(dx * dx + dy * dy) || 0.01;
    // a dash sends it off, a step nudges it, a shot knocks it on, a blast throws it
    if (s.dashT > 0 && d < 1.25 && dx * dcos(s.dashA) + dy * dsin(s.dashA) > -0.35) { let a = s.dashA; const w = way(p, f); if (Math.abs(angDiff(a, w)) < 0.75 && far(p, f) < 9) a = w; if (p.vx * p.vx + p.vy * p.vy < 30) s.emit({ t: "parcelkick", x: p.x, y: p.y, a, id: p.id }); p.vx = dcos(a) * PARCEL.kick; p.vy = dsin(a) * PARCEL.kick; p.you = false; }
    else if (d < 0.8) { const v = PARCEL.push; p.vx += ((dx / d) * v - p.vx) * 0.4; p.vy += ((dy / d) * v - p.vy) * 0.4; }
    for (const q of s.shots) if (!q.foe && !q.hits.includes(-p.id) && in2(q, p, 0.55 + q.r)) { q.hits.push(-p.id); const v = Math.sqrt(q.vx * q.vx + q.vy * q.vy) || 1, k = clamp(1.2 + (q.gun?.knock ?? 0.4) * 2, 1, 6); p.vx += (q.vx / v) * k; p.vy += (q.vy / v) * k; }
    for (const e of boom) if (in2(p, e as P, (e.r ?? 2) + 1)) { const a = way(e as P, p); p.vx += dcos(a) * 9; p.vy += dsin(a) * 9; }
    if (p.you && s.t % 1 >= 0) { const v = PARCEL.follow; let gx = -dx / d, gy = -dy / d; if (d > 2 || !s.los(p.x, p.y, s.x, s.y)) { const cx = Math.floor(p.x), cy = Math.floor(p.y); let bv = s.playerField[cy * s.w + cx], bx = 0, by = 0; for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) { if ((!x && !y) || s.sol(cx + x, cy + y) || (x && y && (s.sol(cx + x, cy) || s.sol(cx, cy + y)))) continue; const q = s.playerField[(cy + y) * s.w + cx + x]; if (q < bv) { bv = q; bx = x; by = y; } } if (bx || by) { const X = cx + bx + 0.5 - p.x, Y = cy + by + 0.5 - p.y, L = Math.sqrt(X * X + Y * Y) || 1; gx = X / L; gy = Y / L; } } p.vx += (gx * v - p.vx) * 0.2; p.vy += (gy * v - p.vy) * 0.2; if (d < 0.9 && p.n - p.left > 1) p.left = Math.min(p.left, PARCEL.root); }
    const v2 = p.vx * p.vx + p.vy * p.vy; if (v2 > 0.01) { p.x += p.vx * DT; p.y += p.vy * DT; const x = p.x, y = p.y; if (s.collide(p, 0.32)) { if (Math.abs(p.x - x) > 0.01) p.vx *= -0.35; if (Math.abs(p.y - y) > 0.01) p.vy *= -0.35; if (s.sol(Math.floor(p.x), Math.floor(p.y))) { const o = s.landing(p.x, p.y); p.x = o.x; p.y = o.y; p.vx = p.vy = 0; } } if (!p.you) { p.vx *= 0.955; p.vy *= 0.955; } }
    // it meets the one who sent it
    if (p.n - p.left > 0.8 && in2(p, f, f.d.r + 0.45) && (v2 > 6 || p.you)) { p.tame = true; p.left = Math.min(p.left, 0.12); }
  }
}

// ------------------------------------------------------------------ the Carousel
/** what a blow does while the ring is whole: the nearest rider takes it, and a little comes through to the pole */
function spill(s: Sim, f: FoeE, b: BossState, dmg: number): number {
  let h: Horse | null = null, bv = 1e9; for (const q of s.horses) if (q.by === f.id && !q.down) { const v = far(q, s) - (q.lean > 0 ? 6 : 0); if (v < bv) { bv = v; h = q; } } if (!h) return dmg;
  const k = Math.min(b.hroom, (dmg / (f.max * 0.04)) * (h.lean > 0 ? 2.5 : 1)); b.hroom -= h.lean > 0 ? k * 0.5 : k; h.hp -= k; h.bump = 0; return dmg * 0.3;
}
const seat = (s: Sim, f: FoeE, a: number, R: number) => { let r = 1; while (r < R && s.sol(Math.floor(f.x + dcos(a) * (r + 0.3)), Math.floor(f.y + dsin(a) * (r + 0.3))) !== WALL) r += 0.3; return Math.min(R, r); };
function carousel(s: Sim, f: FoeE, b: BossState, d: number, sp: number) {
  if (!s.horses.some((h) => h.by === f.id)) for (let i = 0; i < 4; i++) s.horses.push({ id: s.nid++, x: f.x, y: f.y, px: f.x, py: f.y, a: 0, hp: 1, down: false, lean: 0, bump: 9, cd: 1, trip: 0, by: f.id });
  const up = s.horses.filter((h) => h.by === f.id && !h.down).length; if (!up) { for (const h of s.horses) if (h.by === f.id) { h.down = false; h.hp = 0.8; } b.dir *= -1; s.emit({ t: "remount", x: f.x, y: f.y, id: f.id }); }
  if (b.mode === "down") b.mode = "walk";
  if (b.mode === "work" && b.t <= 0) { b.mode = "whirl"; b.t = 3.2; } else if (b.mode === "whirl" && b.t <= 0) b.mode = "walk";
  if (b.mode === "walk" && b.cd2 <= 0 && d < 8) { b.cd2 = 11 - b.phase * 2; b.mode = "work"; b.t = 1; ring(s, f, f.x, f.y, RING.wide, 11, 3, 1.3, 1.05, 17); s.emit({ t: "whirl", x: f.x, y: f.y, r: RING.wide, n: 1, id: f.id }); }
  // whoever keeps well away gets something thrown at them as a rider comes round
  if (d > 4.3 && d < 12 && b.cd <= 0 && s.los(f.x, f.y, s.x, s.y)) { b.cd = 3.4 - b.phase * 0.5; s.emit({ t: "fling", x: f.x, y: f.y, a: way(f, s), id: f.id, n: 1 }); mark(s, f, s.x, s.y, 1.6, 1, 15); mark(s, f, s.x + s.vx * 0.55, s.y + s.vy * 0.55, 1.4, 1.3, 13); if (b.phase) mark(s, f, s.x + s.vx * 1.1, s.y + s.vy * 1.1, 1.4, 1.6, 13); }
  if (d < 1.9 && f.cd <= 0) { swing(s, f, 2.1, 0.85, 15, 0.4); f.cd = 3.4; return; }
  if (b.mode === "work") { f.vx *= 0.85; f.vy *= 0.85; } else s.follow(f, s.playerField, sp * 0.95, s.x, s.y, 2.1);
}
function stepHorses(s: Sim, owner: (id: number) => FoeE | null) {
  if (!s.horses.every((h) => owner(h.by))) { s.horses = s.horses.filter((h) => owner(h.by)); if (!s.horses.length) return; } const f = owner(s.horses[0].by)!, b = f.b!, up = s.horses.filter((h) => !h.down).length, reel = f.stun > 0 && f.vuln > 0;
  const w = b.dir * (1.15 + (4 - up) * 0.26 + b.phase * 0.16) * (b.mode === "whirl" ? 1.35 : 1) * (reel ? 0 : 1) * (f.slow > 0 ? 0.75 : 1); b.rad += clamp((b.mode === "whirl" ? RING.wide : RING.rad) - b.rad, -2.4 * DT, 2.4 * DT); let lean = 0; for (const h of s.horses) if (h.lean > 0 && !h.down) lean++; const om = lean ? w * 0.62 : w; b.ang = (b.ang + om * DT) % TAU;
  const bell = s.bells.find((q) => in2(q, f, 8.5)), pa = way(f, s), D = far(f, s), booms = s.ev.filter((e) => e.t === "blast" || e.t === "pop"); let near: Horse | null = null, nd = 1e9;
  s.horses.forEach((h, i) => {
    h.px = h.x; h.py = h.y; h.bump += DT; h.cd -= DT; h.trip -= DT; h.lean -= DT; const a = b.ang + (i / 4) * TAU; if (h.down) return; const R = seat(s, f, a, b.rad), run = h.out ? s.blows.find((q) => q.id === h.out && q.left <= 0) : null, o = run ? outAt(run) : null; h.x = o ? o.x : f.x + dcos(a) * R; h.y = o ? o.y : f.y + dsin(a) * R; h.a = o ? o.a : a + (b.dir > 0 ? TAU / 4 : -TAU / 4);
    if (bell) { const v = far(bell, h); if (v < nd) { nd = v; near = h; } }
    if (!reel) {
      for (const t of s.traps) if (h.trip <= 0 && t.k !== "smoke" && in2(t, h, t.k === "barricade" ? 1.5 : t.r * 0.6 + 0.4)) { h.trip = 0.9; h.hp -= o ? 1 : t.k === "caltrops" ? 0.3 : 0.6; h.bump = 0; if (t.k === "barricade") t.until = s.t; s.emit({ t: "trip", x: h.x, y: h.y, id: h.id }); }
      for (const q of s.haz) if (q.k === "drum" && (q.vx || q.vy || (o && q.st === 0)) && in2(q, h, 1.3)) { h.hp = 0; if (o && q.st === 0) s.hurtHaz(q, 999, 0.25); q.vx *= -0.3; q.vy *= -0.3; } for (const e of booms) if (in2(e as P, h, (e.r ?? 2) + 0.4)) { h.hp -= e.t === "blast" ? 0.6 : 0.12; h.bump = 0; }
      // it leans out for you, and the ground shows where
      if (h.cd <= 0 && b.mode !== "turn" && b.mode !== "new" && Math.abs(D - R) < 1.55 && f.st !== St.sleep) { let g = (pa - a) * b.dir; g -= TAU * Math.floor(g / TAU); const t = Math.abs(om) > 0.1 ? g / Math.abs(om) : 9; if (t > WARN + 0.03 && t < 1.05) { h.cd = 1.5; mark(s, f, f.x + f.vx * t * 0.6 + dcos(pa) * R, f.y + f.vy * t * 0.6 + dsin(pa) * R, 1.25, t, f.d.dmg * 0.8); s.emit({ t: "lean", x: h.x, y: h.y, id: h.id, n: t }); } }
      if (h.hp <= 0) { h.down = true; h.hp = 0; b.dir *= -1; b.mode = "down"; const left = up - 1; s.emit({ t: "horsedown", x: h.x, y: h.y, id: h.id, n: left }); s.noise(h.x, h.y, 10, "gun", 1.6, 1, 0, {}); open(s, f, left ? 3.3 : 6.5); }
    }
  });
  if (near) { const h = near as Horse; if (h.lean <= 0) s.emit({ t: "leanbell", x: h.x, y: h.y, id: h.id }); h.lean = 0.35; }
}

// ------------------------------------------------------------------ the Diver
export function puddle(s: Sim, f: FoeE, x: number, y: number, want: number): Pool { const old = s.pools.find((q) => in2(q, { x, y }, 1.2)); if (old) { old.want = Math.max(old.want, want); return old; } if (s.pools.length >= POOL.most) { const q = s.pools.shift()!; s.emit({ t: "poolend", x: q.x, y: q.y, id: q.id }); } const p: Pool = { id: s.nid++, x, y, r: 0.9, want, ice: 0, live: 0, by: f.id }; s.pools.push(p); s.emit({ t: "pool", x, y, r: want, id: p.id }); return p; }
/** what it would come up against here: a car, a drum, a live wire, or ice */
export function lid(s: Sim, x: number, y: number): "" | "car" | "drum" | "wire" | "ice" {
  for (const h of s.haz) { if (h.k === "drum" && h.st === 0 && in2(h, { x, y }, 2.3)) return "drum"; if (h.k === "car" && h.st < 3 && in2(h, { x, y }, 3)) return "car"; if (h.k === "cable" && h.st === 0 && in2(h, { x, y }, 3.2)) return "wire"; } for (const p of s.pools) if (p.ice > 0 && in2(p, { x, y }, p.r)) return "ice"; return "";
}
function diver(s: Sim, f: FoeE, b: BossState, d: number, sp: number, rage: number) {
  if (b.mode === "down") { b.mode = "walk"; b.t = 5; }
  if (b.mode === "dive") { f.vx *= 0.6; f.vy *= 0.6; if (b.t > 0) return; b.mode = "under"; b.under = true; b.t = 2.6 - b.phase * 0.3; b.n = 1 + b.phase; s.emit({ t: "dive", x: f.x, y: f.y, id: f.id }); return; }
  if (b.mode === "under") {
    s.follow(f, s.playerField, 5.4, s.x, s.y, 0.3); if (s.tick % 7 === 0) s.emit({ t: "bubbles", x: f.x, y: f.y, id: f.id }); if (b.t > 0 && !(d < 0.9 && b.t < 1.2)) return;
    const o = s.landing(s.x + s.vx * 0.12, s.y + s.vy * 0.12); b.ang = o.x; b.rad = o.y; b.mode = "rise"; b.t = Math.max(0.8, 1.05 - b.phase * 0.08) * slack(s); s.slam(f, o.x, o.y, 1.9, b.t, f.d.dmg); s.emit({ t: "bubbles", x: o.x, y: o.y, id: f.id, n: b.t, r: 1.9 }); return;
  }
  if (b.mode === "rise") {
    f.x = f.px = b.ang; f.y = f.py = b.rad; f.vx = f.vy = 0; if (b.t > 0) return; const up = lid(s, f.x, f.y); b.under = false; b.n--; s.emit({ t: "surface", x: f.x, y: f.y, id: f.id }); puddle(s, f, f.x, f.y, POOL.r + b.phase * 0.4);
    if (up) { s.emit({ t: "bonk", x: f.x, y: f.y, k: up, id: f.id }); b.cd2 = 5; open(s, f, 5.2); return; }
    if (b.n > 0) { b.mode = "under"; b.under = true; b.t = 1.1; s.emit({ t: "dive", x: f.x, y: f.y, id: f.id }); return; }
    if (b.phase > 1) ring(s, f, f.x, f.y, 3.5, 7, 3, 1.25, 0.95, 12); b.mode = "walk"; b.t = 0; b.cd2 = 5.5; b.cd = 2.2; f.vuln = 2.6; f.cd = 2.2; s.emit({ t: "openup", x: f.x, y: f.y, id: f.id, n: 2.6, k: f.k }); return;
  }
  // on its feet: heavy, slow, and on its way back to the water
  if (b.cd2 <= 0) { let p: Pool | null = null, bd = 49; for (const q of s.pools) if (q.ice <= 0) { const v = (q.x - f.x) ** 2 + (q.y - f.y) ** 2; if (v < bd) { bd = v; p = q; } } const iced = s.pools.some((q) => q.ice > 0 && in2(q, f, q.r)); if (iced) { b.cd2 = 1.5; } else if (!p || in2(p, f, p.r * 0.7) || b.cd2 < -3) { if (!p || !in2(p, f, p.r)) puddle(s, f, f.x, f.y, POOL.r); b.mode = "dive"; b.t = 0.55; return; } else { goTo(s, f, b, p.x, p.y, sp * 1.5, 0.3); return; } }
  if (f.vuln > 0) { f.vx *= 0.8; f.vy *= 0.8; return; }
  if (d < f.d.reach + 0.5 && f.cd <= 0) { swing(s, f, 2.1, 0.78, 15); f.cd = f.d.cd + 0.5; return; }
  if (d > 3.2 && d < 11 && b.cd <= 0 && s.los(f.x, f.y, s.x, s.y)) { b.cd = 3 + b.phase * 0.9; f.st = St.wind; f.t = 0.7; f.wa = way(f, s); row(s, f, f.x, f.y, f.wa, 1.8, 1.9, 5, 1.15, 0.78, 0.09, 12); s.emit({ t: "wind", x: f.x, y: f.y, id: f.id, k: f.k }); return; }
  const wade = s.pools.some((q) => in2(q, f, q.r)); s.follow(f, s.playerField, sp * (wade ? 1.5 : 1.05) * (rage > 1 ? 1.05 : 1), s.x, s.y, 1.4);
}
function stepPools(s: Sim, owner: (id: number) => FoeE | null) {
  const cold = s.shots.filter((q) => q.k === "spray" && !q.foe), zaps = s.ev.filter((e) => e.t === "arc" || e.t === "bolt" || (e.t === "zap" && e.r)), frost = s.ev.filter((e) => e.t === "frost");
  for (let i = s.pools.length - 1; i >= 0; i--) {
    const p = s.pools[i], f = owner(p.by); p.ice -= DT; p.live -= DT; if (!f) p.want -= DT; if (p.r < p.want && p.ice <= 0) p.r = Math.min(p.want, p.r + POOL.grow * DT); else if (p.r > p.want) p.r = Math.max(p.want, p.r - DT * 1.2);
    for (const q of cold) if (in2(q, p, p.r)) { if (q.w === "icebox") { if ((p.want >= 0 ? 1 : 0) && p.ice < 6) { p.ice = Math.min(7, Math.max(0, p.ice) + 0.35); if (p.ice > 0.9 && p.ice < 1.3) s.emit({ t: "poolice", x: p.x, y: p.y, r: p.r, id: p.id }); } } else p.want -= 0.05; } for (const e of frost) if (in2(e as P, p, p.r + (e.r ?? 0))) p.ice = Math.max(p.ice, 4);
    for (const h of s.haz) if (h.k === "hydrant" && h.st === 1 && in2(h, p, 7)) p.want -= DT * 0.7; if (p.want < 0.6) { s.pools.splice(i, 1); s.emit({ t: "poolend", x: p.x, y: p.y, id: p.id }); continue; }
    let hot = s.haz.some((h) => h.k === "cable" && h.st === 0 && h.charge > 0 && in2(h, p, p.r + 2.2)); for (const e of zaps) if (in2(e.t === "arc" ? { x: e.a!, y: e.r! } : (e as P), p, p.r + (e.t === "zap" ? 0.5 : 0))) hot = true; if (hot) p.live = 0.7;
    const b = f?.b; if (p.live > 0 && f && b && b.cd3 <= 0 && f.vuln <= 0 && (b.mode === "walk" || b.mode === "under" || b.mode === "dive") && in2(f, p, p.r)) { b.cd3 = 11; b.under = false; s.emit({ t: "zap", x: p.x, y: p.y, r: p.r }); s.emit({ t: "bonk", x: f.x, y: f.y, k: "wire", id: f.id }); b.cd2 = 5; open(s, f, 4); }
  }
}

// ------------------------------------------------------------------ the Understudy
/** how each kind of gun is played from its side of the street */
export const PART_OF: Record<WeaponId, "row" | "fan" | "lob" | "bolt" | "ball"> = { nailer: "row", crossbow: "row", repeater: "row", scattergun: "fan", burner: "fan", arcrod: "bolt", sawcaster: "ball", thumper: "lob", whip: "fan", tramdoor: "fan", icebox: "fan", wiregun: "row", treadle: "bolt", harpoon: "row", hose: "fan", gramophone: "bolt", kegler: "ball", tarpot: "lob", flock: "bolt", spiker: "row" };
/** it plays the gun in your hand: that very one, for two alike are two parts */
export const knowsPart = (s: Sim, b: BossState): boolean => b.gun === (s.weapon?.id ?? null) && b.tx === s.wi;
function understudy(s: Sim, f: FoeE, b: BossState, d: number, sp: number, rage: number) {
  const a = way(f, s), mine = s.weapon?.id ?? null; if (b.mode === "down") b.mode = "walk";
  if (!b.gun && mine) { b.gun = mine; b.tx = s.wi; b.n = 0; b.oy = 0; s.emit({ t: "copy", x: f.x, y: f.y, k: mine, id: f.id }); }
  // you changed guns: it stands there with the wrong part, until it has learned the new one
  if (mine && !knowsPart(s, b)) { if (b.hits === 0) { b.hits = 1; b.rad = 0.9; if (b.oy <= s.t) { b.rad = 3.8 - Math.min(1, b.phase) * 0.4; open(s, f, b.rad, false); b.cd = Math.max(b.cd, 1.2); } } b.rad -= DT; if (b.rad <= 0) { b.gun = mine; b.tx = s.wi; b.hits = 0; b.oy = s.t + 4.2; /* it has both parts in its head for a while */ s.emit({ t: "copy", x: f.x, y: f.y, k: mine, id: f.id }); b.cd = Math.max(b.cd, 0.7); } } else b.hits = 0;
  if (b.mode === "dash") { f.vx = dcos(b.ang) * 14; f.vy = dsin(b.ang) * 14; if (b.t > 0) return; b.mode = "walk"; f.vx *= 0.3; f.vy *= 0.3; }
  if (b.mode === "bell") { f.vx *= 0.7; f.vy *= 0.7; if (b.t > 0) return; b.mode = "walk"; crowd(s, f, b); }
  if (b.mode === "act") { f.vx *= 0.7; f.vy *= 0.7; if (b.t > 0) return; b.mode = "walk"; b.cd = 1.4; f.vuln = Math.max(f.vuln, 2.2); s.emit({ t: "openup", x: f.x, y: f.y, id: f.id, n: 2.2, k: f.k }); }
  if (b.cd3 <= 0 && f.vuln <= 0) for (const q of s.shots) if (!q.foe && in2(q, f, 3.4) && q.age < 0.6) { const v = Math.sqrt(q.vx * q.vx + q.vy * q.vy) || 1; if ((q.vx * (f.x - q.x) + q.vy * (f.y - q.y)) / v < 0.8) continue; b.cd3 = 3.6 - Math.min(1, b.phase) * 0.7; const side = s.rng.f() < 0.5 ? 1 : -1, w = datan2(q.vy, q.vx) + (side * TAU) / 4, k = s.sol(Math.floor(f.x + dcos(w) * 2), Math.floor(f.y + dsin(w) * 2)) ? w + TAU / 2 : w; b.mode = "dash"; b.t = 0.2; b.ang = k; s.emit({ t: "bossdash", x: f.x, y: f.y, a: k, id: f.id }); return; }
  if (b.phase && b.cd2 <= 0 && d < 12) { b.cd2 = 14; bigMove(s, f, b); return; }
  if (b.cd4 <= 0 && d < 14) { b.cd4 = 17 - Math.min(1, b.phase) * 3; b.mode = "bell"; b.t = 0.9; s.emit({ t: "act", x: f.x, y: f.y, k: "bell", id: f.id, n: 0.9 }); return; }
  if (b.cd <= 0 && b.gun && d < 11) { play(s, f, b, b.gun, a, d); b.n++; b.cd = b.n % 4 ? (1.75 / rage) * (b.dir < 0 ? 0.6 : 1) : 2.6; if (b.n % 4 === 0) { f.vuln = Math.max(f.vuln, 2.3); s.emit({ t: "openup", x: f.x, y: f.y, id: f.id, n: 2.3, k: f.k }); } return; }
  // keeps the distance its gun likes, and never stands still
  const fan = b.gun && PART_OF[b.gun] === "fan", want = fan ? 2.4 : 5.2, los = s.los(f.x, f.y, s.x, s.y); if (d > want + 1 || !los) s.follow(f, s.playerField, sp, s.x, s.y, want); else { const side = b.age % 7 < 3.5 ? 1 : -1, k = d < want - 1 ? 1 : 0.15, w = a + TAU / 2, ux = dcos(w) * k - dsin(w) * side, uy = dsin(w) * k + dcos(w) * side; f.vx += (ux * sp * 0.8 - f.vx) * 0.15; f.vy += (uy * sp * 0.8 - f.vy) * 0.15; }
}
/** One line of its part. The same shape as your gun, never your numbers. */
function play(s: Sim, f: FoeE, b: BossState, w: WeaponId, a: number, d: number) {
  s.emit({ t: "act", x: f.x, y: f.y, a, k: w, id: f.id, n: 0.75 * slack(s) }); f.st = St.wind; f.t = 0.75; f.wa = a; const D = f.d.dmg;
  switch (PART_OF[w]) {
    case "row": row(s, f, f.x, f.y, a, 1.3, 1.5, 7, 0.9, 0.75, 0.03, D); break;
    case "fan": for (const k of [-0.45, 0, 0.45]) row(s, f, f.x, f.y, a + k, 1.5, 1.7, 2, 1.15, 0.78, 0.12, D); break;
    case "lob": mark(s, f, s.x, s.y, 2.1, 0.95, D * 1.15); mark(s, f, s.x + s.vx * 0.7, s.y + s.vy * 0.7, 1.7, 1.25, D); break;
    case "bolt": for (let i = 0; i < 3; i++) mark(s, f, s.x + s.vx * i * 0.4, s.y + s.vy * i * 0.4, 1.3, 0.8 + i * 0.28, D * 0.85); break;
    case "ball": { row(s, f, f.x, f.y, a, 1.4, 1.7, 6, 1.1, 0.78, 0.1, D); row(s, f, s.x, s.y, a + (s.rng.f() < 0.5 ? 1.9 : -1.9), 1.7, 1.7, 3, 1, 1.3, 0.1, D); break; }
  }
}
/** its own bell: everyone looks at you */
function crowd(s: Sim, f: FoeE, b: BossState) {
  s.emit({ t: "act", x: s.x, y: s.y, k: "crowd", id: f.id }); s.emit({ t: "ring", x: f.x, y: f.y, r: 16, k: "hand", id: f.id, n: 1 }); for (const o of s.foes) if (!o.d.boss && o.k !== "nest" && in2(o, s, 22) && (o.st !== St.wind)) { o.st = St.hunt; o.lost = 0; o.tgt = 0; o.prio = 0; }
  if (s.foes.length < 40) for (let i = 0; i < 4 + Math.min(1, b.phase) * 2; i++) { const a = (i / 6) * TAU + b.age, q = s.addFoe(i % 3 === 2 ? "skitter" : "drifter", f.x + dcos(a) * 1.8, f.y + dsin(a) * 1.8, St.hunt); if (q) s.beside(q, f); }
}
/** Your Ringer's big move, the way someone does it who has only watched. Slower and smaller, and it bows after. */
function bigMove(s: Sim, f: FoeE, b: BossState) {
  const k = s.cfg.ringer, a = way(f, s), D = f.d.dmg; b.mode = "act"; b.t = 1.5; f.wa = a; s.emit({ t: "act", x: f.x, y: f.y, a, k, id: f.id, n: 1.2 * slack(s) });
  switch (k) {
    case "mara": mark(s, f, f.x, f.y, 3.6, 1.25, D * 1.3); ring(s, f, f.x, f.y, 4.9, 12, 3, 1.2, 1.6, D); break;
    case "ash": for (let i = 0; i < 5; i++) row(s, f, f.x, f.y, a + (i / 5) * TAU, 1.8, 1.9, 4, 1.1, 1.05, 0.08, D); break;
    case "wren": { const o = s.landing(s.x - dcos(a) * -2.6, s.y - dsin(a) * -2.6); s.emit({ t: "vanish", x: f.x, y: f.y, a: o.x, r: o.y }); f.x = f.px = o.x; f.y = f.py = o.y; mark(s, f, s.x, s.y, 2, 0.95, D * 1.3); break; }
    case "odell": for (let i = 0; i < 6; i++) mark(s, f, s.x + s.vx * i * 0.25 + s.rng.range(-1, 1), s.y + s.vy * i * 0.25 + s.rng.range(-1, 1), 1.15, 0.9 + i * 0.22, D * 0.8); break;
    case "juno": row(s, f, f.x, f.y, a, 1.2, 2, 9, 1.4, 1.1, 0.05, D * 1.2); break;
    case "bram": ring(s, f, s.x, s.y, 2.6, 6, 3, 1.25, 1.15, D); mark(s, f, s.x, s.y, 1.35, 1.15, D * 1.2); break;
    case "tilda": for (let i = 0; i < 6; i++) mark(s, f, s.x + dcos(i * 2.4) * i * 0.75, s.y + dsin(i * 2.4) * i * 0.75, 1.3, 1.5, D * 1.1); break;
    case "hollis": for (let i = -2; i <= 2; i++) row(s, f, f.x, f.y, a + i * 0.5, 2, 2.1, 4, 1, 1.05 + (i + 2) * 0.24, 0.02, D); break;
    case "vesper": for (const q of [0, 2.1, -2.1]) mark(s, f, s.x + dcos(a + q) * 1.9, s.y + dsin(a + q) * 1.9, 1.7, 1.2, D * 1.1); break;
    default: for (let i = 0; i < 5; i++) mark(s, f, f.x + (s.x - f.x) * (i / 4), f.y + (s.y - f.y) * (i / 4), 1.2, 0.85 + i * 0.13, D); mark(s, f, s.x + s.vx * 0.8, s.y + s.vy * 0.8, 1.3, 1.6, D);
  }
}

// ------------------------------------------------------------------ the Signalman
/** how far it is open from a spot, one way */
export function clear(s: Sim, x: number, y: number, a: number, most: number): number { let d = 0; while (d < most && s.sol(Math.floor(x + dcos(a) * (d + 0.5)), Math.floor(y + dsin(a) * (d + 0.5))) !== WALL) d += 0.5; return d; }
/** a lane through a spot along the longest of eight ways, never one it has just used */
function lay(s: Sim, f: FoeE, x: number, y: number, wait: number, not: number, bend: boolean): Lane | null {
  let ba = 0, bv = -1, back = 0, on = 0; for (let i = 0; i < 8; i++) { const a = (i / 16) * TAU + 0.02; if (not >= 0 && Math.min(Math.abs(angDiff(a, not)), Math.abs(angDiff(a + TAU / 2, not))) < 0.6) continue; const p = clear(s, x, y, a, LANE.len), q = clear(s, x, y, a + TAU / 2, LANE.len), v = Math.min(p + q, 24) + s.rng.f() * 7; if (v > bv) { bv = v; ba = a; on = p; back = q; } } if (bv < 0) return null;
  if (s.rng.f() < 0.5) { ba += TAU / 2; const t = on; on = back; back = t; } const X = x - dcos(ba) * back, Y = y - dsin(ba) * back, len = on + back;
  const l: Lane = { id: s.nid++, x: X, y: Y, a: ba, len, bx: X + dcos(ba) * len, by: Y + dsin(ba) * len, a2: ba, len2: 0, wait, n: wait, at: -1, half: LANE.half, own: f.id, hit: [], bend: bend ? Math.max(0.4, wait - 1.35) : 0 }; s.lanes.push(l); if (len < 5 || !wayOut(s)) { s.lanes.pop(); return null; } s.emit({ t: "signal", x: X, y: Y, a: ba, r: len, n: wait, id: l.id }); return l;
}
/** is there open ground beside every lane, a few steps from the player? */
function wayOut(s: Sim): boolean { for (const R of [1.2, 2.4, 3.6, 4.6]) for (let i = 0; i < 16; i++) { const a = (i / 16) * TAU, x = s.x + dcos(a) * R, y = s.y + dsin(a) * R; if (s.sol(Math.floor(x), Math.floor(y)) || s.playerField[s.cell(x, y)] > R * 10 + 12) continue; if (s.lanes.every((l) => !onLane(l, x, y, 0.4))) return true; } return false; }
/** is a spot on a lane, with room to spare */
export function onLane(l: Lane, x: number, y: number, more = 0): boolean {
  const hit = (X: number, Y: number, a: number, len: number) => { const dx = x - X, dy = y - Y, on = dx * dcos(a) + dy * dsin(a); return on > -more && on < len + more && Math.abs(dy * dcos(a) - dx * dsin(a)) < l.half + more; }; return hit(l.x, l.y, l.a, l.len) || (l.len2 > 0 && hit(l.bx, l.by, l.a2, l.len2));
}
/** where the tram's nose is, and the way it runs */
export function tramAt(l: Lane, at = l.at): { x: number; y: number; a: number } { const two = at > l.len && l.len2 > 0, a = two ? l.a2 : l.a, d = two ? at - l.len : at; return { x: (two ? l.bx : l.x) + dcos(a) * d, y: (two ? l.by : l.y) + dsin(a) * d, a }; }
function signalman(s: Sim, f: FoeE, b: BossState, d: number, sp: number, rage: number) {
  if (b.mode === "down") b.mode = "walk"; if (b.mode === "work") { f.vx *= 0.7; f.vy *= 0.7; if (b.t <= 0) b.mode = "walk"; else return; }
  if (b.cd2 <= 0 && d < 14) { const wait = (2.9 - b.phase * 0.4) * slack(s); b.cd2 = 6.4 - b.phase * 0.5; b.mode = "work"; b.t = 0.7; f.wa = way(f, s); s.emit({ t: "wind", x: f.x, y: f.y, id: f.id, k: f.k }); const l = lay(s, f, s.x, s.y, wait, b.ang, b.phase > 1); if (l) { b.ang = l.a; if (b.phase > 1) lay(s, f, s.x + s.vx * 0.3, s.y + s.vy * 0.3, wait + 0.45, l.a, false); } else { b.ang = -1; row(s, f, f.x, f.y, f.wa, 1.8, 1.8, 6, 1.2, 0.85, 0.09, 11); } return; }
  if (d < f.d.reach + 0.5 && f.cd <= 0) { swing(s, f, 2, 0.8, 14); f.cd = f.d.cd + 0.6; return; }
  const bell = s.bells.find((q) => q.b !== "tin" && in2(q, f, 14)); if (bell && !in2(bell, f, 1.2)) goTo(s, f, b, bell.x, bell.y, sp * 1.2, 0.8); else s.follow(f, s.playerField, sp * (s.lanes.length ? 1.3 : 1) * (rage > 1 ? 1.1 : 1), s.x, s.y, 1.5);
}
function stepLanes(s: Sim, owner: (id: number) => FoeE | null) {
  for (let i = s.lanes.length - 1; i >= 0; i--) {
    const l = s.lanes[i]; if (!l) continue; const f = owner(l.own); if (!f) { s.lanes.splice(i, 1); s.emit({ t: "laneend", x: l.x, y: l.y, id: l.id }); continue; }
    if (l.at < 0) {
      l.wait -= DT; if (l.bend > 0 && (l.bend -= DT) <= 0) { // the points go over: from where you were heading, a new way on
        l.bend = 0; const m = clamp((s.x - l.x) * dcos(l.a) + (s.y - l.y) * dsin(l.a), 3, l.len - 1), X = l.x + dcos(l.a) * m, Y = l.y + dsin(l.a) * m; let ba = l.a, bl = 0; for (const q of [0.8, -0.8, 1.2, -1.2]) { const v = clear(s, X, Y, l.a + q, 13) + ((Math.abs(angDiff(way({ x: X, y: Y }, s), l.a + q)) < 1.2) ? 3 : 0); if (v > bl) { bl = v; ba = l.a + q; } }
        if (l.len > 4 && bl > 4) { const old = l.len; l.len = m; l.bx = X; l.by = Y; l.a2 = ba; l.len2 = clear(s, X, Y, ba, 13); if (!wayOut(s)) { l.len = old; l.bx = l.x + dcos(l.a) * old; l.by = l.y + dsin(l.a) * old; l.len2 = 0; continue; } l.wait = Math.max(l.wait, 1.25); s.emit({ t: "points", x: X, y: Y, a: ba, r: l.len2, n: l.wait, id: l.id }); }
      }
      if (l.wait > 0) continue; l.at = 0; s.emit({ t: "trams", x: l.x, y: l.y, a: l.a, r: l.len, id: l.id });
    }
    const was = l.at; l.at += LANE.v * DT; const end = l.len + l.len2 + 7;
    const caught = (x: number, y: number, r: number) => { for (let q = Math.max(0, was - LANE.nose); q <= Math.min(l.at, l.len + l.len2); q += 0.7) { const t = tramAt(l, q); if (in2(t, { x, y }, l.half + r)) return true; } return false; };
    if (!l.hit.includes(0) && caught(s.x, s.y, 0)) { if (s.iT <= 0) { l.hit.push(0); s.damage(LANE.dmg, f, "tram", tramAt(l)); } else if (!l.hit.includes(-1)) { l.hit.push(-1); s.emit({ t: "dodge", x: s.x, y: s.y }); } }
    for (const o of s.foes) { if (o.dead || o.k === "nest" || l.hit.includes(o.id) || !caught(o.x, o.y, o.d.r * 0.6)) continue; l.hit.push(o.id); if (o === f) { const b = f.b!; s.emit({ t: "ownlane", x: f.x, y: f.y, id: f.id }); s.hurtFoe(f, f.max * 0.035, "hazard", l.a, false); if (!f.dead) { b.cd2 = 7.5; open(s, f, 5.6); } } else if (!o.d.boss) s.hurtFoe(o, 160 * s.cfg.foeHp, "hazard", l.a, true, 2.4); }
    if (l.at > end) { s.lanes.splice(s.lanes.indexOf(l), 1); s.emit({ t: "laneend", x: l.x, y: l.y, id: l.id }); }
  }
}

// ------------------------------------------------------------------ the Hush
/** near it no bell rings. Returns true when this one stays silent */
export function mute(s: Sim, x: number, y: number): boolean { let q: P | null = null; for (const f of s.foes) if (f.k === "hush" && !f.dead && f.st !== St.sleep && f.b!.seen <= 0 && in2(f, { x, y }, HUSH.silent)) q = f; for (const p of s.quiets) if (in2(p, { x, y }, p.r)) q = p; if (!q) return false; s.emit({ t: "quieted", x, y, r: HUSH.silent }); return true; }
/** a new phase: the lights go, or patches of silence stay behind */
export function dark(s: Sim, f: FoeE, b: BossState) {
  if (s.cfg.spec.line >= 30 && b.phase > 1) { let n = 0; s.zone.lamps.forEach((_, i) => { if (s.lampsOn[i]) { s.lampsOn[i] = false; n++; } }); for (const q of s.fires) if (in2(q, f, 14)) q.until = Math.min(q.until, s.t + 0.5); s.emit({ t: "snuff", x: f.x, y: f.y, r: 40, n, k: "hush" }); }
  for (let i = 0; i < 2 + b.phase; i++) { const a = (i / (2 + b.phase)) * TAU + b.age, o = s.landing(s.x + dcos(a) * 6.5, s.y + dsin(a) * 6.5); s.quiets.push({ x: o.x, y: o.y, r: 2.6, until: s.t + 16 }); s.emit({ t: "quieted", x: o.x, y: o.y, r: 2.6, n: 16 }); }
}
function hush(s: Sim, f: FoeE, b: BossState, d: number, sp: number, rage: number) {
  if (b.mode === "down" || b.mode === "work" || b.mode === "act") b.mode = "stalk"; if (b.mode === "walk") { b.mode = "stalk"; b.dir = s.rng.f() < 0.5 ? 1 : -1; }
  if (b.mode === "lunge") { f.vx *= 0.8; f.vy *= 0.8; if (b.t > 0) return; b.mode = "stalk"; b.seen = Math.max(b.seen, 1.5); f.vuln = Math.max(f.vuln, 1.3); b.cd = 3.4 - b.phase * 0.4; if (b.phase) b.dir *= -1; return; }
  // footprints, and once it has practice, some that lead nowhere
  if (s.tick % 14 === 0 && f.vx * f.vx + f.vy * f.vy > 0.4) { const a = datan2(f.vy, f.vx), left = (s.tick / 14) % 2 === 0; s.prints.push({ x: f.x, y: f.y, a, until: s.t + 3.4, left, fake: false }); s.emit({ t: "breath", x: f.x, y: f.y, a, id: f.id }); if (b.phase > 1 && s.tick % 28 === 0) { const X = 2 * s.x - f.x, Y = 2 * s.y - f.y; if (free(s, X, Y)) { s.prints.push({ x: X, y: Y, a: a + TAU / 2, until: s.t + 3.4, left, fake: true }); s.emit({ t: "breath", x: X, y: Y, a: a + TAU / 2, n: 1 }); } } if (s.prints.length > 60) s.prints.shift(); }
  if (b.cd <= 0 && d < 5.2 && s.los(f.x, f.y, s.x, s.y)) { // a held breath, then it is on you
    b.mode = "lunge"; b.t = 0.86 * slack(s); f.wa = way(f, s); f.st = St.hunt; const a = f.wa; s.emit({ t: "gasp", x: f.x, y: f.y, id: f.id, n: 0.86 * slack(s) }); mark(s, f, s.x, s.y, 1.95, 0.86, f.d.dmg * 0.9); const v = Math.min(11, d * 3.4); f.vx = dcos(a) * v; f.vy = dsin(a) * v; if (b.phase) mark(s, f, s.x + s.vx * 0.7, s.y + s.vy * 0.7, 1.7, 1.45, f.d.dmg * 0.8); if (b.phase > 1) { ring(s, f, s.x, s.y, 3.6, 8, 3, 1.15, 1.9, 14); b.t = 1.5; } return;
  }
  if (b.seen > 0) { s.follow(f, s.playerField, sp * 0.75, s.x, s.y, 2.4); return; }
  if (b.cd < 0.4 || d > 7.5 || !s.los(f.x, f.y, s.x, s.y)) s.follow(f, s.playerField, sp * 1.25 * (rage > 1 ? 1.05 : 1), s.x, s.y, 1.6);
  else { const a = way(s, f), k = d < 4 ? 0.7 : d > 5.5 ? -0.7 : 0, ux = dcos(a) * k - dsin(a) * b.dir, uy = dsin(a) * k + dcos(a) * b.dir; f.vx += (ux * sp * 1.15 - f.vx) * 0.2; f.vy += (uy * sp * 1.15 - f.vy) * 0.2; if (s.sol(Math.floor(f.x + f.vx * 0.3), Math.floor(f.y + f.vy * 0.3))) b.dir *= -1; }
}
/** what shows it: a bell that rings within earshot, fire light, paint, water, smoke, and in the last dark a lit lamp */
function reveal(s: Sim, f: FoeE, b: BossState) {
  if (f.st === St.sleep) return; b.seen -= DT; const was = b.seen > 0; let k = "";
  for (const q of s.bells) if (q.t < 0.5 && in2(q, f, HUSH.ear) && b.cd3 <= 0) { k = "bell"; b.cd3 = 2; }
  if (!k && b.cd4 <= 0) {
    if (f.paint > 0) k = "paint"; else if (f.burn > 0 || s.fires.some((q) => in2(q, f, q.r + 1.6))) k = "fire"; else if (f.soak > 0 || s.haz.some((h) => h.k === "hydrant" && h.st === 1 && in2(h, f, s.soak(h)))) k = "water"; else if (s.inSmoke(f.x, f.y)) k = "smoke";
    else if (b.phase > 0 && s.zone.lamps.some((l, i) => s.lampsOn[i] && in2(l, f, 3.6))) k = "light";
  }
  if (!k) return; b.cd4 = 7.5; b.seen = Math.max(b.seen, HUSH.shown); open(s, f, HUSH.shown, false); if (b.mode !== "lunge") b.cd = Math.max(b.cd, 1.6); if (!was) s.emit({ t: "seen", x: f.x, y: f.y, id: f.id, n: b.seen, k });
}

// ------------------------------------------------------------------ the first four, when they come back
/** haulback: it comes off the first wall and charges once more. Returns true when it does. */
export function rebound(s: Sim, f: FoeE): boolean { const b = f.b!; if (!b.hard || b.hits) { b.hits = 0; return false; } b.hits = 1; f.ai = 2; f.st = St.wind; f.t = 0.95; f.wa = way(f, s); s.emit({ t: "crash", x: f.x, y: f.y }); s.emit({ t: "chargewarn", x: f.x, y: f.y, a: f.wa, id: f.id, n: f.t * slack(s) }); return true; }
/** choir: every third verse is a round, a ring with a gap that closes on you */
export function verse(s: Sim, f: FoeE): boolean { const b = f.b!; if (!b.hard || ++b.hits % 3) return false; ring(s, f, s.x, s.y, 3.2, 9, 3, 1.35, 1.1, 12); mark(s, f, s.x, s.y, 1.6, 1.75, 12); return true; }
/** lamplighter: the swing comes back behind it */
export function backswing(s: Sim, f: FoeE) { if (!f.b!.hard) return; for (let k = 1; k <= 3; k++) mark(s, f, f.x + dcos(f.wa + 2.2) * k * 1.35, f.y + dsin(f.wa + 2.2) * k * 1.35, 0.95, 1.05 + k * 0.05, 13), mark(s, f, f.x + dcos(f.wa - 2.2) * k * 1.35, f.y + dsin(f.wa - 2.2) * k * 1.35, 0.95, 1.05 + k * 0.05, 13); }
/** sexton: a bell it breaks cracks the ground toward you */
export function crack(s: Sim, f: FoeE, x: number, y: number) { if (!f.b!.hard) return; row(s, f, x, y, way({ x, y }, s), 2.4, 2, 7, 1.25, 0.95, 0.1, 17); }
