/** More street plans. Each draws on a Draft like the ones in places.ts. */
import { dcos, dsin, PI, TAU } from "../dmath";
import { bigProp, curb, firebarrels, grassPatch, HOME, parkCars, Q, SHOP, streetLamps, WORK } from "./places";
import { clutter, doorAt, enterable, furnish, LOW, lockup, mass, OPEN, rim, S, VOID, WALL, type Building, type Draft } from "./zone";

type Spot = { x: number; y: number; r: number };
/** Draws a plan turned and mirrored at random. Plans think in (u, v), 0..L by 0..W; everything lands on the draft as (x, y). */
class Pen {
  L: number; W: number; private flip: boolean; private mu: boolean; private mv: boolean; cars: Spot[] = [];
  constructor(public d: Draft, turn: boolean | null = null) {
    const g = d.rng; this.flip = turn ?? g.chance(0.5); this.mu = g.chance(0.5); this.mv = g.chance(0.5);
    this.L = this.flip ? d.h : d.w; this.W = this.flip ? d.w : d.h;
  }
  pt(u: number, v: number): [number, number] { const a = this.mu ? this.L - u : u, b = this.mv ? this.W - v : v; return this.flip ? [b, a] : [a, b]; }
  box(u: number, v: number, w: number, h: number): [number, number, number, number] { const [a, b] = this.pt(u, v), [c, e] = this.pt(u + w, v + h); return [Math.min(a, c), Math.min(b, e), Math.abs(c - a), Math.abs(e - b)]; }
  /** does something that runs along u run left to right */
  across(alongU: boolean) { return alongU !== this.flip; }
  rot(alongU: boolean) { return this.across(alongU) ? 0 : Q; }
  street(u0: number, v0: number, u1: number, v1: number, r: number, surf: number, rimS: number, rimW = 1) {
    const D = Math.sqrt((u1 - u0) ** 2 + (v1 - v0) ** 2), n = Math.max(1, Math.ceil(D / 0.7));
    for (let k = 0; k <= n; k++) this.dab(u0 + ((u1 - u0) * k) / n, v0 + ((v1 - v0) * k) / n, r, surf, rimS, rimW);
  }
  dab(u: number, v: number, r: number, surf: number, rimS: number, rimW = 1) { const [x, y] = this.pt(u, v); this.d.brush(x, y, r, surf, rimS, rimW); }
  surf(u: number, v: number, w: number, h: number, s: number, lane = -1) { const [x, y, a, b] = this.box(u, v, w, h); for (let q = y; q < y + b; q++) for (let p = x; p < x + a; p++) if (this.d.inb(p, q)) { this.d.surf[this.d.i(p, q)] = s; if (lane >= 0) this.d.lane[this.d.i(p, q)] = lane; } }
  /** outer walls and a floor, no doors yet */
  shell(u: number, v: number, w: number, h: number, floor: number, kind: string, style: number): Building {
    const d = this.d, [x, y, a, b] = this.box(u, v, w, h), o = mass(d, x, y, a, b, 2.7, style, kind); o.open = true;
    d.rectSurf(x, y, a, b, floor); d.rectSolid(x + 1, y + 1, a - 2, b - 2, OPEN); return o;
  }
  mass(u: number, v: number, w: number, h: number, ht: number, style: number, kind = "block") { const [x, y, a, b] = this.box(u, v, w, h); return mass(this.d, x, y, a, b, ht, style, kind); }
  free(u: number, v: number, w: number, h: number, pad = 0, lanes = true) { const [x, y, a, b] = this.box(u, v, w, h); return this.d.free(x - pad, y - pad, a + pad * 2, b + pad * 2, lanes); }
  wall(u: number, v: number, w: number, h: number) { const [x, y, a, b] = this.box(u, v, w, h); this.d.rectSolid(x, y, a, b, WALL); }
  /** a doorway of two cells, the first at (u, v) */
  door(b: Building, u: number, v: number, alongU: boolean) { const [x, y] = this.box(u, v, alongU ? 2 : 1, alongU ? 1 : 2); doorAt(this.d, b.id, x, y, this.across(alongU)); }
  /** opens n cells of a wall without a frame and keeps the ground on both sides clear */
  gap(u: number, v: number, n: number, alongU: boolean) {
    const d = this.d, [x, y, a, b] = this.box(u, v, alongU ? n : 1, alongU ? 1 : n), ac = this.across(alongU); d.rectSolid(x, y, a, b, OPEN);
    for (let q = -2; q <= 2; q++) for (let k = 0; k < n; k++) { const p = ac ? x + k : x + q, r = ac ? y + q : y + k; if (d.inb(p, r)) d.keep[d.i(p, r)] = 1; }
  }
  /** one cell of something, if the ground is free */
  put(k: string, u: number, v: number, alongU = true, solid = LOW, s = 1) { const [x, y] = this.box(u, v, 1, 1); return this.d.block(k, x, y, this.rot(alongU), this.d.rng.int(0, 3), solid, s); }
  big(k: string, u: number, v: number, w: number, h: number, pad = 0, solid = LOW, lanes = false, rot: boolean = w >= h) { const [x, y, a, b] = this.box(u, v, w, h); return bigProp(this.d, k, x, y, a, b, this.rot(rot), solid, pad, 0, lanes); }
  /** a stall on a floor that already belongs to a building */
  stall(u: number, v: number) { const d = this.d, [x, y, a, b] = this.box(u, v, 3, 2); for (let q = y; q < y + b; q++) for (let p = x; p < x + a; p++) if (d.sol(p, q) || d.keep[d.i(p, q)]) return; d.rectSolid(x, y, a, b, LOW); d.prop("market_stall", x + a / 2, y + b / 2, this.rot(true)); }
  car(u: number, v: number, alongU = true) { const [x, y] = this.pt(u, v); this.cars.push({ x, y, r: this.rot(alongU) }); }
}
/** Things standing alone with a clear cell all round. */
function scatter(d: Draft, kinds: string[], n: number, ok: (i: number) => boolean, solid = LOW) {
  const g = d.rng;
  for (let t = 0, made = 0; t < n * 12 && made < n; t++) { const x = g.int(3, d.w - 4), y = g.int(3, d.h - 4); if (!d.free(x - 1, y - 1, 3, 3, false) || !ok(d.i(x, y))) continue; d.block(g.pick(kinds), x, y, g.int(0, 3) * Q, g.int(0, 3), solid); made++; }
}
/** Small shut buildings that could turn out to hold something. */
function stores(d: Draft, n: number, style: number[], kind: string, lo = 4, hi = 6, pad = 1, lanes = true) {
  const g = d.rng;
  for (let t = 0, made = 0; t < 900 && made < n; t++) { const w = g.int(lo + 1, hi + 1), h = g.int(lo, hi - 1), x = g.int(3, d.w - w - 4), y = g.int(3, d.h - h - 6); if (!d.free(x - pad, y - pad, w + pad * 2, h + pad * 2 + 1, lanes)) continue; lockup(d, x, y, w, h, g.pick(style), kind); made++; }
}
const TOWN: [string, number][] = [["crate", 3], ["barrel", 2], ["bin", 3], ["trashbags", 3], ["planter", 2], ["bollard", 1], ["handcart", 1], ["rubble", 2], ["newsstand", 0.8], ["phonebox", 0.6], ["bench", 1.5], ["sandbags", 1], ["sign_post", 1]];
const SUBURB: [string, number][] = [["mailbox", 2], ["bin", 3], ["trashbags", 2], ["crate", 1.5], ["barrel", 1], ["rubble", 1], ["bench", 1.5], ["bush", 3], ["sandbags", 1], ["jersey", 1.5]];
/** Fills every gap between streets with houses standing wall to wall, now and then leaving a yard. Never leaves a slot one cell wide. */
function pack(d: Draft, min: number, max: number, open: number, kinds: string[][], styles: number[], ht: [number, number], leave: number, kind = "block", ok: (x: number, y: number) => boolean = () => true) {
  const g = d.rng, skip = new Uint8Array(d.w * d.h);
  for (let y = 1; y < d.h - min; y++) for (let x = 1; x < d.w - min; x++) {
    if (skip[d.i(x, y)] || d.buildings.length > 200 || !d.free(x, y, min, min) || !ok(x, y)) continue;
    if (g.chance(leave)) { for (let b = y; b < y + min; b++) for (let a = x; a < x + min; a++) skip[d.i(a, b)] = 1; continue; }
    const tw = g.int(min, max), th = g.int(min, max); let w = min, h = min;
    while (w < tw && d.free(x + w, y, 1, h)) w++; while (h < th && d.free(x, y + h, w, 1)) h++;
    if (d.free(x + w, y, 1, h) && !d.free(x + w, y, 2, h)) w++; if (d.free(x, y + h, w, 1) && !d.free(x, y + h, w, 2)) h++;
    if (w >= 7 && h >= 6 && g.chance(open)) { const k = g.pick(kinds), b = enterable(d, x, y, w, h, S.wood, k === HOME ? "home" : k === SHOP ? "shop" : "work", g.pick(styles), 3); furnish(d, b, k, 0.42); }
    else mass(d, x, y, w, h, g.range(ht[0], ht[1]), g.pick(styles), kind);
  }
}
/** old houses round whatever is already there, big ones first */
function oldHouses(d: Draft, open: number, ht: [number, number] = [3.2, 5.6], leave = 0.1) {
  pack(d, 6, 10, open, [HOME, SHOP, WORK], [0, 1, 4], ht, leave);
  pack(d, 4, 6, 0, [WORK], [0, 1, 4], [2.8, 4.6], leave * 2);
  pack(d, 3, 4, 0, [WORK], [0, 1, 4], [2.7, 2.8], 0.3);
}
/** Yards that ended up walled in on all sides get filled with old things, so nothing looks open that can't be reached. Comes last. */
function shutYards(d: Draft, kinds: string[]) {
  const n = d.w * d.h, id = new Int32Array(n).fill(-1), size: number[] = [], st: number[] = [], g = d.rng;
  for (let i = 0; i < n; i++) if (!d.solid[i] && id[i] < 0) { let c = 0; st.push(i); id[i] = size.length; while (st.length) { const j = st.pop()!, x = j % d.w; c++; for (const k of [x > 0 ? j - 1 : -1, x < d.w - 1 ? j + 1 : -1, j - d.w, j + d.w]) if (k >= 0 && k < n && !d.solid[k] && id[k] < 0) { id[k] = size.length; st.push(k); } } size.push(c); }
  const most = Math.max(...size);
  for (let y = 1; y < d.h - 1; y++) for (let x = 1; x < d.w - 1; x++) { const i = d.i(x, y); if (d.solid[i] || d.room[i] || size[id[i]] === most) continue; d.tall[i] = 0; d.keep[i] = 0; d.block(g.pick(kinds), x, y, g.int(0, 3) * Q, g.int(0, 3)); }
}
const courts = (d: Draft, a: number, b: number, share: number) => { for (let y = 1; y < d.h - 1; y++) for (let x = 1; x < d.w - 1; x++) { const i = d.i(x, y); if (!d.lane[i] && !d.room[i] && !d.solid[i]) d.surf[i] = d.rng.chance(share) ? a : b; } };

// ================================================================== Canal Street: a canal and its branch cut the town in three. Four bridges join them
function canal(d: Draft) {
  const g = d.rng, p = new Pen(d), { L, W } = p, half = g.range(2.7, 3.5), mid = W * g.range(0.4, 0.48), amp = g.range(1.6, 4), ph = g.f() * TAU, bu = L * g.range(0.42, 0.58), lean = g.range(-0.12, 0.12);
  const at = (u: number) => mid + amp * dsin(u * 0.09 + ph), br = (v: number) => bu + (v - mid) * lean + 1.4 * dsin(v * 0.12 + ph), quay = 3.6;
  // where the bridges go: two over the main canal at least, one over the branch at least
  const main = [L * g.range(0.15, 0.24), L * g.range(0.76, 0.85)], side = [W * g.range(0.68, 0.76)];
  if (g.chance(0.5)) main.push(bu + (g.chance(0.5) ? 1 : -1) * g.range(9, 11)); else { side[0] = W * g.range(0.63, 0.68); side.push(W * g.range(0.86, 0.9)); }
  // a street runs on from both ends of every bridge
  for (const u of main) { const r = g.range(1.7, 2.3); p.street(u, at(u), u + g.range(-3, 3), 0, r, S.cobble, S.paving); p.street(u, at(u), u + g.range(-3, 3), W, r, S.cobble, S.paving); }
  for (const v of side) { const r = g.range(1.6, 2.1); p.street(br(v), v, 0, v + g.range(-2, 2), r, S.cobble, S.paving); p.street(br(v), v, L, v + g.range(-2, 2), r, S.cobble, S.paving); }
  const back = at(0) > 26 ? g.range(8, 11) : g.range(6.5, 8); for (let u = 0; u <= L; u += 0.7) p.dab(u, back + 1.2 * dsin(u * 0.1 + ph), 1.7, S.cobble, S.paving);
  for (let u = 0; u <= L; u += 0.6) p.dab(u, at(u), half + quay, S.paving, S.cobble, 1.2);
  for (let v = at(bu); v <= W; v += 0.6) p.dab(br(v), v, half + quay - 0.4, S.paving, S.cobble, 1.2);
  // a landing square at one bridge
  const pu = g.pick(main.slice(0, 2)), pr = g.range(5.5, 7), pv = at(pu) - half - pr * 0.75; p.dab(pu, pv, pr, S.paving, S.cobble, 1);
  const wet = (u: number, v: number, r: number) => { const [cx, cy] = p.pt(u, v); for (let y = Math.floor(cy - r); y <= cy + r; y++) for (let x = Math.floor(cx - r); x <= cx + r; x++) if (d.inb(x, y) && (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r) { const i = d.i(x, y); d.solid[i] = VOID; d.surf[i] = S.water; } };
  for (let u = 0; u <= L; u += 0.6) wet(u, at(u), half);
  for (let v = at(bu); v <= W; v += 0.6) wet(br(v), v, half - 0.3);
  const span = (u: number, v: number, over: boolean) => { // planks or stone from bank to bank, with a post at each corner
    const b = g.int(3, 5), stone = b > 3, R = Math.ceil(half + 2.6), a = Math.floor(over ? u - b / 2 : v - b / 2), c = Math.floor(over ? v : u);
    for (let k = -R; k <= R; k++) for (let q = 0; q < b; q++) { const [x, y] = over ? p.box(a + q, c + k, 1, 1) : p.box(c + k, a + q, 1, 1), i = d.inb(x, y) ? d.i(x, y) : -1; if (i < 0) continue; if (d.solid[i] === VOID) { d.solid[i] = OPEN; d.surf[i] = stone ? S.cobble : S.wood; } d.lane[i] = 2; d.keep[i] = 1; }
    for (const k of [-R, R]) for (const q of [-1, b]) if (over) p.put("quay_bollard", a + q, c + k); else p.put("quay_bollard", c + k, a + q);
  };
  for (const u of main) span(u, at(u), true);
  for (const v of side) span(br(v), v, false);
  // barges tied up along the way
  for (let t = 0, made = 0; t < 60 && made < 4; t++) { const u = g.int(4, L - 10), v = Math.round(at(u + 3)) - 1, [x, y, w, h] = p.box(u, v, 6, 2); let ok = true; for (let b = y - 1; b <= y + h; b++) for (let a = x - 1; a <= x + w; a++) if (d.sol(a, b) !== VOID || d.surf[d.i(a, b)] !== S.water) ok = false; if (!ok) continue; d.rectSurf(x, y, w, h, S.wood); for (let k = 0; k < 6; k++) if (g.chance(0.6)) { const [a, b] = p.box(u + k, v + g.int(0, 1), 1, 1); d.prop(g.pick(["pallet_goods", "crate", "barrel", "crate"]), a + 0.5, b + 0.5, g.int(0, 3) * Q); } made++; }
  // the toll house where the waters meet, taller than anything near it
  { let bu2 = 0, bv = 0, bd = 1e9; for (let v = Math.floor(mid); v < W - 6; v++) for (let u = 2; u < L - 7; u++) { const q = Math.abs(u + 2.5 - bu) + (v - mid) * 1.2; if (q < bd && p.free(u, v, 4, 4)) { bd = q; bu2 = u; bv = v; } } if (bd < 40) p.mass(bu2, bv, 4, 4, 8.1, 0, "tower"); else for (const k of [3]) if (bd > 40) for (let v = Math.floor(mid); v < W - 6; v++) for (let u = 2; u < L - 7; u++) if (bd > 40 && p.free(u, v, k, k)) { p.mass(u, v, k, k, 8.1, 0, "tower"); bd = 0; } }
  if (g.chance(0.5)) { const [x, y] = p.pt(pu, pv), a = Math.floor(x) - 1, b = Math.floor(y) - 1; if (d.free(a, b, 2, 2, false)) { d.rectSolid(a, b, 2, 2, WALL); d.prop("statue", a + 1, b + 1, g.int(0, 3) * Q); } }
  for (let k = 0; k < 7; k++) { const a = g.f() * TAU, u = Math.floor(pu + dcos(a) * (pr - 1.8)), v = Math.floor(pv + dsin(a) * (pr - 1.8)); if (g.chance(0.5)) p.big("market_stall", u, v, 3, 2, 1); else if (p.free(u, v, 1, 1, 1, false)) p.put(g.pick(["cafe_table", "bench", "planter"]), u, v); }
  oldHouses(d, 0.5);
  courts(d, S.cobble, S.grass, 0.8);
  // posts along the water's edge
  for (let y = 3; y < d.h - 3; y++) for (let x = 3; x < d.w - 3; x++) if (d.free(x, y, 1, 1, false) && (x * 3 + y * 5) % 7 === 0 && [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => d.sol(x + a, y + b) === VOID)) { d.block("quay_bollard", x, y); d.keep[d.i(x, y)] = 1; }
  rim(d, "rimhouse", 4);
  streetLamps(d, "lamp_street", 10, 3.4); firebarrels(d, 3);
  for (let u = 5; u < L - 5; u += 4) { p.car(u, at(u) - half - 2.2); p.car(u, at(u) + half + 2.2); p.car(u, back); }
  parkCars(d, 10, p.cars);
  clutter(d, TOWN, 330, curb); shutYards(d, ["crate", "barrel", "trashbags", "rubble", "bush"]);
}

// ================================================================== Market Halls: one long roof over rows of stalls, a second hall in two parts, and a trading street between
function market(d: Draft) {
  const g = d.rng, p = new Pen(d), { L, W } = p, dA = 15, dB = g.int(10, 11), mid = g.int(8, 9), st = 5, v0 = Math.floor((W - dA - dB - mid - st * 2) / 2 + g.int(-2, 2)) + st, end = g.int(9, 11), u0 = end + g.int(-2, 1), len = L - end * 2 + g.int(-1, 2);
  const vA = v0, vS = v0 + dA, vB = vS + mid;
  // streets: two long ones outside, the trading street, one across each end, and ways out
  for (const v of [vA - st / 2, vS + mid / 2, vB + dB + st / 2]) p.street(u0 - 4, v, u0 + len + 4, v, v === vS + mid / 2 ? mid / 2 - 0.4 : 2.2, S.cobble, S.paving, 0.8);
  for (const u of [u0 - 3, u0 + len + 3]) p.street(u, vA - st / 2, u, vB + dB + st / 2, 2.3, S.cobble, S.paving, 0.8);
  p.street(0, vS + mid / 2, L, vS + mid / 2, 2.4, S.cobble, S.paving, 0.8);
  for (const u of [u0 + len * g.range(0.1, 0.3), u0 + len * g.range(0.68, 0.9)]) p.street(u, 0, u, vA, 1.9, S.cobble, S.paving, 0.8);
  for (const u of [u0 + len * g.range(0.15, 0.4), u0 + len * g.range(0.6, 0.85)]) p.street(u, vB + dB, u, W, 1.9, S.cobble, S.paving, 0.8);
  // the long hall: stalls in two double rows, pillars between them, an open crossing somewhere in the middle
  const A = p.shell(u0, vA, len, dA, S.concrete, "shed", 0), cross = Math.floor(u0 + len * g.range(0.36, 0.58));
  for (const v of [vA, vA + dA - 1]) for (let u = u0 + g.int(2, 4); u < u0 + len - 3; u += g.int(6, 9)) p.door(A, u, v, true);
  for (const u of [u0, u0 + len - 1]) p.gap(u, vA + 6, 3, false);
  const row = (v: number, a: number, b: number, skip: number) => { for (let u = a; u < b - 2; ) { if (u > skip - 4 && u < skip + 3) { u = skip + 4; continue; } if (g.chance(0.92)) p.stall(u, v); u += 3; if (g.chance(0.45)) { if (g.chance(0.7)) p.wall(u, v + (g.chance(0.5) ? 1 : 0), 1, 1); u += 1 + g.int(2, 3); } } };
  row(vA + 4, u0 + 4, u0 + len - 4, cross); row(vA + 9, u0 + 4, u0 + len - 4, cross);
  for (const [a, b] of [[-3, 3], [3, 3], [-3, 11], [3, 11]]) p.wall(cross + a, vA + b, 1, 1);
  // the other side: a hall of stalls and a cold store cut into rooms
  const cut = Math.floor(len * g.range(0.42, 0.58)), way = g.int(4, 5), first = g.chance(0.5);
  p.street(u0 + cut, vS + 3, u0 + cut, vB + dB + 2, way / 2, S.cobble, S.paving, 0);
  const parts: [number, number, boolean][] = [[u0, cut - Math.floor(way / 2), first], [u0 + cut + Math.ceil(way / 2), len - cut - Math.ceil(way / 2), !first]];
  for (const [a, l, cold] of parts) {
    const b = p.shell(a, vB, l, dB, cold ? S.tile : S.concrete, "work", cold ? 5 : 3);
    if (cold) { let u = a + g.int(6, 7); while (u < a + l - 5) { p.wall(u, vB + 1, 1, dB - 2); p.gap(u, vB + g.int(1, dB - 4), 2, false); u += g.int(6, 8); }
      for (let q = a + 2; q < a + l - 3; q += g.int(5, 7)) for (const v of g.chance(0.6) ? [vB, vB + dB - 1] : [g.chance(0.5) ? vB : vB + dB - 1]) if (![-1, 0, 1, 2].some((k) => { const [x, y] = p.box(q + k, vB + 1, 1, 1); return d.sol(x, y) === WALL; })) p.door(b, q, v, true);
      furnish(d, b, ["crate", "shelf", "locker", "pallet_goods", "barrel"], 0.4);
    } else { for (const v of [vB, vB + dB - 1]) for (let u = a + 2; u < a + l - 3; u += g.int(6, 8)) p.door(b, u, v, true); row(vB + Math.floor(dB / 2) - 1, a + 4, a + l - 3, -99); }
  }
  // stalls down the open street, broken often enough to weave through
  for (let u = u0 + 2; u < u0 + len - 5; ) { if (g.chance(0.62)) p.big("market_stall", u, vS + Math.floor(mid / 2) - 1, 3, 2, 1); u += g.int(4, 7); }
  oldHouses(d, 0.45);
  courts(d, S.cobble, S.paving, 0.7);
  rim(d, "rimhouse", 4);
  streetLamps(d, "lamp_street", 9, 3.4); firebarrels(d, 4);
  for (let u = u0; u < u0 + len; u += 4) for (const v of [vA - 2, vB + dB + 2]) p.car(u, v);
  for (let v = vA; v < vB + dB; v += 5) for (const u of [u0 - 3, u0 + len + 3]) p.car(u, v, false);
  parkCars(d, 10, p.cars);
  clutter(d, [["crate", 5], ["pallet_goods", 3], ["pallet", 2], ["barrel", 2], ["handcart", 3], ["trashbags", 2], ["bin", 2], ["sign_post", 1], ["cafe_table", 1.5], ["rubble", 1]], 330, curb); shutYards(d, ["crate", "barrel", "trashbags", "rubble", "bush"]);
}

// ================================================================== Cathedral Close: a cross-shaped church on a green, and alleys that wind round it
function cathedral(d: Draft) {
  const g = d.rng, p = new Pen(d, null), { L, W } = p, nv = 13, ln = Math.min(33, Math.floor(L * g.range(0.42, 0.48))), arm = Math.min(8, Math.floor(W * 0.11)), tw = g.int(9, 10), ap = 6;
  const u0 = Math.floor((L - ln - ap) / 2 + g.range(-2, 3)), v0 = Math.floor((W - nv) / 2 + g.range(-3, 3)), tu = u0 + Math.floor(ln * g.range(0.56, 0.66)), cu = u0 + (ln + ap) / 2, cv = v0 + nv / 2;
  const parts: [number, number, number, number][] = [[u0 - 4, v0 - 1, ln + 5, nv + 2], [tu, v0 - arm, tw, nv + arm * 2], [u0 + ln, v0 + 2, ap, nv - 4]];
  // alleys first: a ring near the edge that wanders, and lanes in to the green, few of them straight
  const ru = L / 2 - g.range(8, 9.5), rv = W / 2 - g.range(8, 9.5), ph = g.f() * TAU, ring = (a: number): [number, number] => { const c = dcos(a), s = dsin(a), k = 1 / Math.sqrt(Math.sqrt(c * c * c * c + s * s * s * s)), wob = 1 + 0.045 * dsin(a * 5 + ph); return [L / 2 + c * k * ru * wob, W / 2 + s * k * rv * wob]; };
  for (let a = 0; a < TAU; a += 0.018) { const [u, v] = ring(a); p.dab(u, v, 1.5, S.cobble, S.paving, 0.6); }
  const n = g.int(7, 9), off = g.f() * TAU;
  for (let k = 0; k < n; k++) { const a = off + (k / n) * TAU + g.range(-0.2, 0.2), [u, v] = ring(a), b = a + g.range(-0.3, 0.3), r = g.pick([1.2, 1.5, 1.9]); p.street(cu + dcos(b) * 12, cv + dsin(b) * 9, u, v, r, S.cobble, S.paving, 0.6); const e = a + g.range(-0.25, 0.25), [eu, ev] = ring(e); p.street(eu, ev, L / 2 + (eu - L / 2) * 1.5, W / 2 + (ev - W / 2) * 1.5, r, S.cobble, S.paving, 0.6); }
  for (let k = 0; k < 3; k++) { const [u, v] = ring(off + 0.9 + k * 2.1 + g.range(-0.3, 0.3)); p.dab(u, v, g.range(3.8, 4.8), S.paving, S.cobble, 0.8); } // little squares on the ring
  // the green follows the outline of the church
  const wide = g.range(5, 6.4);
  for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) { let q = 99; for (const [a, b, w, h] of parts) { const [bx, by, bw, bh] = p.box(a, b, w, h), dx = Math.max(bx - x - 0.5, 0, x + 0.5 - bx - bw), dy = Math.max(by - y - 0.5, 0, y + 0.5 - by - bh); q = Math.min(q, Math.sqrt(dx * dx + dy * dy)); } if (q < wide) { const i = d.i(x, y); d.lane[i] = 1; d.surf[i] = q < 2.2 ? S.paving : S.grass; } }
  p.surf(u0 - 10, v0 + 1, 10, nv - 2, S.paving, 1);
  // nave, two arms and the choir. Wide openings join them
  const nave = p.shell(u0, v0, ln, nv, S.tile, "shed", 5), arms = [p.shell(tu, v0 - arm, tw, arm, S.tile, "shed", 5), p.shell(tu, v0 + nv, tw, arm, S.tile, "shed", 5)], choir = p.shell(u0 + ln, v0 + 2, ap, nv - 4, S.tile, "shed", 5);
  for (const v of [v0 - 1, v0, v0 + nv - 1, v0 + nv]) p.gap(tu + 2, v, tw - 4, true);
  for (const u of [u0 + ln - 1, u0 + ln]) p.gap(u, v0 + 4, nv - 8, false);
  p.gap(u0, v0 + 5, 3, false);
  p.door(arms[0], tu + g.int(2, tw - 4), v0 - arm, true); p.door(arms[1], tu + g.int(2, tw - 4), v0 + nv + arm - 1, true);
  p.door(nave, u0 + g.int(3, 7), g.chance(0.5) ? v0 : v0 + nv - 1, true); p.door(choir, u0 + ln + ap - 1, v0 + g.int(4, nv - 6), false);
  if (g.chance(0.6)) p.door(nave, u0 + g.int(9, Math.max(9, tu - u0 - 4)), g.chance(0.5) ? v0 : v0 + nv - 1, true);
  for (let u = u0 + 3; u < u0 + ln - 2; u += 4) if (u < tu + 1 || u > tu + tw - 2) for (const v of [v0 + 3, v0 + nv - 4]) p.wall(u, v, 1, 1);
  for (let u = u0 + 5; u < tu - 1; u += 2) for (const v of [v0 + 4, v0 + 5, v0 + 7, v0 + 8]) if (g.chance(0.72)) p.put("bench", u, v, false);
  p.put("table", u0 + ln - 3, v0 + 6, false); for (const v of [v0 + 3, v0 + 9]) p.put("statue", u0 + ln + ap - 2, v, true, LOW, 0.7);
  for (const b of arms) furnish(d, b, ["bookshelf", "bench", "crate", "plant_pot"], 0.3);
  // two towers over the west door
  const th = g.pick([8.1, 10.8]); p.mass(u0 - 4, v0, 4, 4, th, 5, "tower"); p.mass(u0 - 4, v0 + nv - 4, 4, 4, g.chance(0.25) ? 5.4 : th, 5, "tower"); // too small to be picked as a loot room, which would cost them their height
  scatter(d, ["tree_oak"], 9, (i) => d.surf[i] === S.grass && d.lane[i] === 1, WALL);
  scatter(d, ["hedge", "bench", "statue", "bush", "planter"], 16, (i) => d.surf[i] === S.grass && d.lane[i] === 1);
  oldHouses(d, 0.5, [3.2, 5.6]);
  courts(d, S.cobble, S.grass, 0.6);
  rim(d, "rimhouse", 4);
  streetLamps(d, "lamp_street", 9, 3.4); firebarrels(d, 4);
  for (let a = 0; a < TAU; a += 0.17) { const [u, v] = ring(a); p.car(u, v, Math.abs(dcos(a)) < 0.6); } for (let v = v0 - 1; v < v0 + nv; v += 4) p.car(u0 - 8, v, false); for (let k = 0; k < 14; k++) p.car(g.range(u0 - 6, u0 + ln + ap + 4), g.chance(0.5) ? v0 - g.range(3, 5) : v0 + nv + g.range(3, 5));
  parkCars(d, 8, p.cars);
  clutter(d, TOWN, 330, (s, l) => curb(s, l) && s !== S.grass); shutYards(d, ["crate", "barrel", "trashbags", "rubble", "bush"]);
}

// ================================================================== The Ramparts: a wall with towers and gates, a ring street behind it, and a second wall you can walk inside
function ramparts(d: Draft) {
  const g = d.rng, p = new Pen(d), { L, W } = p, o = g.int(7, 8), a0 = o, b0 = o, a1 = L - o, b1 = W - o, ku = g.int(-2, 2), kv = g.int(-2, 2), deep = Math.floor(Math.min(L, W) * 0.19) + 1;
  const c0 = a0 + deep + ku, e0 = b0 + deep + kv, c1 = a1 - deep + ku, e1 = b1 - deep + kv, T2 = 5;
  for (let i = 0; i < d.w * d.h; i++) d.surf[i] = S.cobble;
  // outside: a rough strip under the wall
  for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) { const m = Math.min(x, y, d.w - 1 - x, d.h - 1 - y); if (m < o) { d.surf[d.i(x, y)] = m > 2 && m < 6 ? S.dirt : S.grass; d.lane[d.i(x, y)] = m > 2 && m < 6 ? 2 : 1; } }
  // gates: outer ones first, inner ones never straight behind them. side 0, 1 = v low, high. 2, 3 = u low, high
  const along = (s: number) => (s < 2 ? [a0, a1] : [b0, b1]), used: number[][] = [[], [], [], []], inner: number[][] = [[], [], [], []];
  const sides = g.shuffle([0, 1, 2, 3]);
  sides.forEach((s, k) => { const [a, b] = along(s), m = (a + b) / 2, l = b - a; if (k < 2) used[s].push(Math.round(m - l * g.range(0.2, 0.3)), Math.round(m + l * g.range(0.18, 0.3))); else used[s].push(Math.round(m + l * g.range(-0.18, 0.18))); });
  sides.forEach((s, k) => { if (k === 3 && g.chance(0.4)) return; const [a, b] = s < 2 ? [c0, c1] : [e0, e1]; let best = 0, bv = -1; for (let t = 0; t < 8; t++) { const q = g.int(a + 7, b - 8), v = Math.min(...used[s].map((z) => Math.abs(z - q))); if (v > bv) { bv = v; best = q; } } inner[s].push(best); });
  const gw = 4, iw = 3;
  for (let s = 0; s < 4; s++) for (const q of used[s]) { // a street through each gate, out to the edge
    const v = s === 0 ? 0 : s === 1 ? W : 0, w = s === 0 ? b0 + deep * 0.6 : b1 - deep * 0.6; if (s < 2) p.street(q, v, q, w, 1.9, S.cobble, S.paving, 0.8); else p.street(s === 2 ? 0 : L, q, s === 2 ? a0 + deep * 0.6 : a1 - deep * 0.6, q, 1.9, S.cobble, S.paving, 0.8);
  }
  // the ring street hugs the inner wall
  { const r = 2.6, k = 3.2; for (const [x0, y0, x1, y1] of [[c0 - k, e0 - k, c1 + k, e0 - k], [c0 - k, e1 + k, c1 + k, e1 + k], [c0 - k, e0 - k, c0 - k, e1 + k], [c1 + k, e0 - k, c1 + k, e1 + k]]) p.street(x0, y0, x1, y1, r, S.cobble, S.paving, 0.6); }
  // the outer wall, cut at its gates, with a pair of towers at each and one on every corner
  const line = (s: number, from: number, to: number) => { if (to - from < 1) return; const t = 2; if (s === 0) p.mass(from, b0, to - from, t, 2.7, 5, "rampart"); else if (s === 1) p.mass(from, b1 - t, to - from, t, 2.7, 5, "rampart"); else if (s === 2) p.mass(a0, from, t, to - from, 2.7, 5, "rampart"); else p.mass(a1 - t, from, t, to - from, 2.7, 5, "rampart"); };
  const tower = (u: number, v: number, w: number, h: number, ht: number) => p.mass(u, v, w, h, ht, 5, "tower");
  for (const [u, v] of [[a0 - 1, b0 - 1], [a1 - 4, b0 - 1], [a0 - 1, b1 - 4], [a1 - 4, b1 - 4]]) tower(u, v, 5, 5, 5.4);
  // two opposite corners are built up to the edge, so nobody walks all the way round outside
  { const s = g.chance(0.5); for (const [u, v, w, h] of s ? [[1, b0 - 1, a0 - 2, 5], [a1 + 1, b1 - 4, L - a1 - 2, 5]] : [[a1 + 1, b0 - 1, L - a1 - 2, 5], [1, b1 - 4, a0 - 2, 5]]) { p.surf(u, v, w, h, S.cobble, 0); p.mass(u, v, w, h, 5.4, g.pick([0, 1])); } }
  const breach = g.int(0, 3);
  for (let s = 0; s < 4; s++) {
    const [a, b] = along(s), cuts = used[s].map((q) => [q - gw / 2, q + gw / 2, 1]);
    if (s === breach) { for (let t = 0; t < 30; t++) { const q = g.int(a + 8, b - 12); if (cuts.every((c) => q + 4 < c[0] - 5 || q > c[1] + 5)) { cuts.push([q, q + 4, 0]); break; } } } // a stretch that has come down
    cuts.sort((x, y) => x[0] - y[0]); let from = a + 4;
    for (const [x, y, gate] of cuts) { const k = gate ? 3 : 0; line(s, from, x - k); if (gate) for (const q of [x - 3, y]) s < 2 ? tower(q, s ? b1 - 3 : b0, 3, 3, 5.4) : tower(s === 3 ? a1 - 3 : a0, q, 3, 3, 5.4); else for (let k2 = 0; k2 < 6; k2++) s < 2 ? p.put("rubble", x + g.int(0, 3), s ? b1 - g.int(0, 3) : b0 + g.int(-1, 2)) : p.put("rubble", s === 3 ? a1 - g.int(0, 3) : a0 + g.int(-1, 2), x + g.int(0, 3)); from = y + k; }
    line(s, from, b - 4);
  }
  // the inner wall is hollow: galleries with doors to both sides, broken at the gates
  const gallery = (u: number, v: number, w: number, h: number) => {
    if (Math.max(w, h) < 5) { p.mass(u, v, w, h, 2.7, 0); return; }
    const b = p.shell(u, v, w, h, S.wood, "work", 0), lu = w > h, l = lu ? w : h, D = lu ? h : w;
    if (l > 14) { const k = g.int(6, l - 7); if (lu) { p.wall(u + k, v + 1, 1, D - 2); p.gap(u + k, v + 1, 2, false); } else { p.wall(u + 1, v + k, D - 2, 1); p.gap(u + 1, v + k, 2, true); } }
    for (const q of [0, D - 1]) for (let k = g.int(1, 3), m = 0; k < l - 2 && m < 3; k += g.int(6, 10)) { const cell = (j: number, z: number) => (lu ? p.box(u + k + j, v + z, 1, 1) : p.box(u + z, v + k + j, 1, 1)), inq = q ? D - 2 : 1, out = q ? D : -1; if ([0, 1].some((j) => { const [x, y] = cell(j, inq), [x2, y2] = cell(j, out); return d.sol(x, y) || d.sol(x2, y2); })) continue; if (lu) p.door(b, u + k, v + q, true); else p.door(b, u + q, v + k, false); m++; }
    furnish(d, b, ["crate", "barrel", "locker", "bed", "shelf", "table"], 0.22);
  };
  for (let s = 0; s < 4; s++) { // two sides take the corners, the other two fit between them
    const lo = s < 2 ? c0 : e0 + T2, hi = s < 2 ? c1 : e1 - T2, cuts = inner[s].map((q) => Math.min(hi - 5 - iw, Math.max(lo + 5, q))); let from = lo;
    for (const q of [...cuts, hi]) { const to = q; if (s < 2) gallery(from, s ? e1 - T2 : e0, to - from, T2); else gallery(s === 3 ? c1 - T2 : c0, from, T2, to - from); from = to + iw; }
    for (const q of cuts) if (s < 2) p.surf(q, s ? e1 - T2 : e0, iw, T2, S.paving, 2); else p.surf(s === 3 ? c1 - T2 : c0, q, T2, iw, S.paving, 2);
    for (const q of cuts) { const [x, y, w, h] = s < 2 ? p.box(q, s ? e1 - T2 - 2 : e0 - 2, iw, T2 + 4) : p.box(s === 3 ? c1 - T2 - 2 : c0 - 2, q, T2 + 4, iw); for (let b = y; b < y + h; b++) for (let a = x; a < x + w; a++) if (d.inb(a, b)) d.keep[d.i(a, b)] = 1; }
  }
  // the ward: the keep stands off to one corner, the rest is open
  const iu = c0 + T2, iv = e0 + T2, lu = c1 - c0 - T2 * 2, lv = e1 - e0 - T2 * 2; p.surf(iu, iv, lu, lv, S.paving, 1);
  { const k = Math.min(lu, lv) > 19 ? 9 : 6, u = iu + (g.chance(0.5) ? 3 : lu - k - 3), v = iv + (g.chance(0.5) ? 3 : lv - k - 3); const [x, y] = p.box(u, v, k, k); for (let q = 0; q < k; q += 3) mass(d, x, y + q, k, 3, q ? 5.4 : 8.1, 5, "tower"); const fu = u < iu + lu / 2 ? iu + lu - 5 : iu + 3, fv = v < iv + lv / 2 ? iv + lv - 5 : iv + 3; p.big("statue", fu, fv, 2, 2, 1, WALL); }
  oldHouses(d, 0.45, [2.7, 4.4]);
  rim(d, "rimhouse", 4);
  streetLamps(d, "lamp_street", 10, 3.4); firebarrels(d, 5);
  scatter(d, ["tree_oak"], 6, (i) => d.surf[i] === S.grass && !d.room[i], WALL);
  for (let u = c0; u < c1; u += 4) for (const v of [e0 - 3, e1 + 3]) p.car(u, v); for (let v = e0; v < e1; v += 4) for (const u of [c0 - 3, c1 + 3]) p.car(u, v, false); for (let u = 6; u < L - 6; u += 6) for (const v of [4, W - 4]) p.car(u, v);
  parkCars(d, 10, p.cars);
  clutter(d, [["sandbags", 4], ["crate", 3], ["barrel", 3], ["handcart", 2], ["rubble", 3], ["woodpile", 2], ["bin", 1], ["bench", 1], ["sign_post", 0.6]], 360, (s) => s !== S.water); shutYards(d, ["crate", "barrel", "trashbags", "rubble", "bush"]);
}

// ================================================================== Rose Crescent: rings of terraces open to one side like a theater, with a green on the stage
function crescent(d: Draft) {
  const g = d.rng, p = new Pen(d), { L, W } = p, cu = L / 2 + g.range(-4, 4), cv = g.range(8, 10), green = g.range(12, 14), r1 = green + 3.6, in1 = r1 + 3.8, r2 = in1 + g.range(11, 12.5), in2 = r2 + 3.4, r3 = in2 + g.range(10, 11.5);
  const P2 = (a: number, r: number): [number, number] => [cu + dcos(a) * r, cv + dsin(a) * r];
  const arc = (r: number, w: number, surf: number, rw: number) => { for (let a = -0.6; a < PI + 0.6; a += 0.5 / r) { const [u, v] = P2(a, r); if (u > -2 && v > cv - 1 && u < L + 2 && v < W + 2) p.dab(u, v, w, surf, S.paving, rw); } };
  arc(r1, 2.5, S.asphalt, 1); arc(r2, 1.8, S.dirt, 0.6); arc(r3, 2.2, S.asphalt, 1);
  p.street(0, cv - 2.5, L, cv - 2.5, 2.5, S.asphalt, S.paving, 1);
  // ways through the terraces, never in line with one another
  const c1 = [g.range(0.24, 0.32), g.range(0.68, 0.76)], c2 = [g.range(0.12, 0.17), g.range(0.45, 0.55), g.range(0.83, 0.88)];
  for (const q of c1) { const [a, b] = P2(q * PI, r1), [c, e] = P2(q * PI, r2); p.street(a, b, c, e, 1.7, S.paving, S.paving, 0.5); }
  for (const q of c2) { const [a, b] = P2(q * PI, r2), [c, e] = P2(q * PI, r3 + 1), [s, t] = P2(q * PI, r3 + 40); p.street(a, b, c, e, 1.8, S.asphalt, S.paving, 0.8); if (g.chance(0.6)) p.street(c, e, s, t, 1.8, S.asphalt, S.paving, 0.8); }
  // the green: a hedge round it with openings, a bandstand, trees
  for (let a = 0.06; a < PI - 0.06; a += 0.6 / green) { if (dsin(a * 9 + cu) > 0.35) continue; const [u, v] = P2(a, green - 0.6); if (p.free(Math.floor(u), Math.floor(v), 1, 1)) p.put("hedge", Math.floor(u), Math.floor(v)); }
  { const [u, v] = P2(PI * g.range(0.4, 0.6), green * g.range(0.42, 0.55)); p.big("kiosk", Math.floor(u), Math.floor(v), 2, 2, 1, WALL); }
  const onGreen = (i: number) => { const [a, b] = p.pt(cu, cv); return !d.lane[i] && ((i % d.w) - a) ** 2 + (Math.floor(i / d.w) - b) ** 2 < (green - 2) ** 2; };
  scatter(d, ["tree_oak"], 5, onGreen, WALL); scatter(d, ["bench", "bush", "bench"], 7, onGreen);
  for (let t = 0; t < 30; t++) { const [u, v] = P2(g.range(0.1, 0.9) * PI, g.range(3, green - 4)); if (p.big("picnic", Math.floor(u), Math.floor(v), 2, 2, 1, LOW, true) && g.chance(0.5)) break; }
  // houses shoulder to shoulder, stepping round the curve
  const terrace = (rIn: number, open: number, lo: number, hi: number) => {
    for (let a = 0.02; a < PI; a += 0.35 / rIn) {
      const w = g.int(lo, hi), h = g.int(lo, hi), c = dcos(a), s = dsin(a), R = rIn + (Math.abs(c) * w) / 2 + (Math.abs(s) * h) / 2, u = Math.round(cu + c * R - w / 2), v = Math.round(cv + s * R - h / 2);
      if (!p.free(u, v, w, h)) continue; const [x, y, bw, bh] = p.box(u, v, w, h), st = g.pick([0, 2, 0, 1]);
      if (bw >= 6 && bh >= 6 && g.chance(open)) { const b = enterable(d, x, y, bw, bh, S.wood, "home", st, 2); furnish(d, b, HOME, 0.42); } else mass(d, x, y, bw, bh, g.chance(0.5) ? 5.4 : 2.7, st, "house");
    }
  };
  const r4 = r3 + g.range(14, 15.5), away = (x: number, y: number) => { const [a, b] = p.pt(cu, cv); return (x + 2 - a) ** 2 + (y + 2 - b) ** 2 > (green + 3) ** 2; };
  arc(r4, 1.7, S.dirt, 0.6);
  terrace(in1, 0.62, 6, 7); terrace(in2, 0.55, 6, 7); terrace(r3 + 3.6, 0.5, 6, 8); terrace(r4 + 3, 0.4, 6, 7);
  for (const r of [in1, in2, r3 + 3.6, r4 + 3]) terrace(r, 0, 4, 5); // the gaps between them
  // front hedges close the curve where the houses do not
  for (const r of [in1 + 0.4, in2 + 0.4, r3 + 4]) for (let a = 0.02; a < PI; a += 0.5 / r) { if (dsin(a * 11 + r) > 0.55) continue; const [u, v] = P2(a, r), x = Math.floor(u), y = Math.floor(v); if (p.free(x, y, 1, 1)) p.put("hedge", x, y); }
  // sheds and fences between the backs and the lane, then whatever still fits in the corners
  for (let t = 0, made = 0; t < 900 && made < 16; t++) { const w = g.int(3, 5), h = g.int(3, 5), x = g.int(2, d.w - w - 3), y = g.int(2, d.h - h - 3); if (!away(x, y) || !d.free(x - 1, y - 1, w + 2, h + 2)) continue; mass(d, x, y, w, h, 2.5, g.pick([2, 3]), "shed"); made++; }
  scatter(d, ["tree_oak"], 6, (i) => !d.lane[i], WALL);
  for (let y = 1; y < d.h - 1; y++) for (let x = 1; x < d.w - 1; x++) if (!d.lane[d.i(x, y)] && !d.room[d.i(x, y)] && g.chance(0.016)) grassPatch(d, x, y, g.int(1, 2));
  rim(d, "tree_oak", 4);
  streetLamps(d, "lamp_street", 11, 3.4); firebarrels(d, 3, "grill");
  for (const r of [r1, r3]) for (let a = 0.1; a < PI; a += 4 / r) for (const o of [-1.4, 1.6]) { const [u, v] = P2(a, r + o); if (Math.abs(dcos(a)) < 0.55 || Math.abs(dcos(a)) > 0.8) p.car(u, v, Math.abs(dcos(a)) < 0.7); }
  for (let u = 5; u < L - 5; u += 5) p.car(u, cv - 2.5 + g.pick([-1.4, 1.4]));
  parkCars(d, 13, p.cars);
  clutter(d, SUBURB, 300, curb); shutYards(d, ["bush", "bush", "hedge", "woodpile", "crate"]);
}

// ================================================================== The Allotments: a quilt of hedged plots with paths two cells wide, stitched together by a few cart tracks
function allotments(d: Draft) {
  const g = d.rng, p = new Pen(d), { L, W } = p;
  /** cuts a length into plots with paths between: wide tracks (4) and narrow ones (2) */
  const cut = (len: number, wide: number[]) => { const out: [number, number][] = []; let q = 3, k = 0; while (q < len - 8) { let s = g.int(7, 9); if (len - 3 - q - s < 9) s = len - 3 - q; out.push([q, s]); k++; q += s + (wide.includes(k) ? 4 : 2); } return out; };
  const cols = cut(L, [g.pick([2, 3]), g.pick([5, 6])]), rows2 = cut(W, [g.pick([2, 3]), g.pick([5, 6])]);
  for (let i = 0; i < d.w * d.h; i++) { d.surf[i] = S.gravel; d.lane[i] = 1; }
  for (let k = 1; k < cols.length; k++) if (cols[k][0] - cols[k - 1][0] - cols[k - 1][1] > 2) p.street(cols[k][0] - 2, 0, cols[k][0] - 2, W, 1.9, S.dirt, S.gravel, 0);
  for (let k = 1; k < rows2.length; k++) if (rows2[k][0] - rows2[k - 1][0] - rows2[k - 1][1] > 2) p.street(0, rows2[k][0] - 2, L, rows2[k][0] - 2, 1.9, S.dirt, S.gravel, 0);
  // what each plot is. A few blocks of four are something else
  const C = cols.length, R = rows2.length, use = new Map<number, string>(), big: [string, number, number, number, number][] = [];
  const spots = g.shuffle(Array.from({ length: (C - 1) * (R - 1) }, (_, k) => k)), want = ["green", "club", "glass", "park"]; if (C * R > 34) want.push("trees");
  for (const k of spots) { if (!want.length) break; const a = k % (C - 1), b = Math.floor(k / (C - 1)), flat = want[0] === "park" || want[0] === "glass", w = 2, h = flat ? 1 : 2; let ok = true; for (let y = b; y < b + h; y++) for (let x = a; x < a + w; x++) if (use.has(y * C + x)) ok = false; if (!ok) continue; const kind = want.shift()!; for (let y = b; y < b + h; y++) for (let x = a; x < a + w; x++) use.set(y * C + x, kind); big.push([kind, cols[a][0], rows2[b][0], cols[a + w - 1][0] + cols[a + w - 1][1] - cols[a][0], rows2[b + h - 1][0] + rows2[b + h - 1][1] - rows2[b][0]]); }
  for (const [kind, u, v, w, h] of big) {
    p.surf(u, v, w, h, kind === "park" ? S.gravel : S.grass, kind === "park" ? 1 : 0);
    if (kind === "green") { const [x, y] = p.box(u + (w >> 1), v + (h >> 1), 1, 1); d.block("campfire", x, y); d.lamps.push({ x: x + 0.5, y: y + 0.5, c: 1, on: true, ht: 0.8 }); for (let k = 0; k < 14; k++) p.big("picnic", u + g.int(1, w - 3), v + g.int(1, h - 3), 2, 2, 2); for (let k = 0; k < 3; k++) { const a = u + g.int(1, w - 2), b = v + g.int(1, h - 2); if (p.free(a, b, 1, 1, 2, false)) p.put("tree_oak", a, b, true, WALL); } }
    else if (kind === "club") { const bw = g.int(11, Math.min(13, w - 4)), bh = g.int(7, 9), [x, y, a, b] = p.box(u + g.int(2, w - bw - 2), v + g.int(2, h - bh - 4), bw, bh); const o = enterable(d, x, y, a, b, S.wood, "home", 2, 3); furnish(d, o, ["table", "chair", "counter", "crate", "bookshelf", "sofa"], 0.4); }
    else if (kind === "glass") for (let q = 0, k = g.int(0, 1), n = g.int(0, 1); k + 8 <= w; k += 9, n++) { if (n % 2) { const [x, y, a, b] = p.box(u + k, v + q, 8, 7), o = enterable(d, x, y, a, b, S.dirt, "work", 5, 2); furnish(d, o, ["planter", "plant_pot", "shelf", "table"], 0.55); } else { const [x, y] = p.box(u + k, v + q, 7, 7), a = 7, b = 6; if (d.free(x, y, a, b, false)) { d.rectSolid(x, y, a, b, WALL); d.prop("depot_greenhouse", x + a / 2, y + b / 2 - 0.4, 0); } } }
    else if (kind === "trees") for (let q = 2; q < h - 1; q += 4) for (let k = 2; k < w - 1; k += 4) { if (g.chance(0.85)) p.put("tree_oak", u + k, v + q, true, WALL, 0.7); }
    else for (let k = 3; k < w - 2; k += 5) { p.car(u + k, v + 2); p.car(u + k, v + h - 2); }
  }
  // the plots themselves: a hedge or fence with two or three openings, beds in rows, a shed in a corner
  for (let b = 0; b < R; b++) for (let a = 0; a < C; a++) {
    if (use.has(b * C + a)) continue;
    const [u, w] = cols[a], [v, h] = rows2[b]; p.surf(u, v, w, h, S.grass, 0);
    const sort = g.f(), n = g.chance(0.35) ? 3 : 2, open = g.shuffle([0, 1, 2, 3]).slice(0, n).map((s) => [s, g.int(1, (s < 2 ? w : h) - 3)]), hedge = sort < 0.5;
    const gone = (s: number, k: number) => open.some(([q, o]) => q === s && k >= o && k < o + 2);
    if (sort < 0.9) { for (let k = 0; k < w; k++) for (const s of [0, 1]) if (!gone(s, k)) p.put(hedge ? "hedge" : "fence", u + k, s ? v + h - 1 : v, true); for (let k = 1; k < h - 1; k++) for (const s of [2, 3]) if (!gone(s, k)) p.put(hedge ? "hedge" : "fence", s === 3 ? u + w - 1 : u, v + k, false); }
    for (const [s, o] of open) for (let k = 0; k < 2; k++) for (let q = 0; q < 2; q++) { const [x, y] = s < 2 ? p.box(u + o + k, s ? v + h - 1 - q : v + q, 1, 1) : p.box(s === 3 ? u + w - 1 - q : u + q, v + o + k, 1, 1); d.keep[d.i(x, y)] = 1; }
    if (g.chance(0.72)) { const sw = g.int(3, 5), sh = g.int(3, 4); for (let t = 0; t < 6; t++) { const x = u + (g.chance(0.5) ? 1 : w - 1 - sw), y = v + (g.chance(0.5) ? 1 : h - 1 - sh); if (p.free(x, y, sw, sh, 0, false)) { p.mass(x, y, sw, sh, 2.5, g.pick([2, 3, 2]), "shed"); break; } } }
    const lines = g.chance(0.5), kind = g.f(); for (let q = 1; q < (lines ? h : w) - 1; q += 2) for (let k = 1; k < (lines ? w : h) - 1; k++) { const [x, y] = lines ? p.box(u + k, v + q, 1, 1) : p.box(u + q, v + k, 1, 1), i = d.i(x, y); if (d.solid[i] || d.room[i]) continue; d.surf[i] = S.dirt; if (kind < 0.4) d.tall[i] = 1; else if (kind < 0.55 && q % 4 === 1 && k % 3 && !d.keep[i]) d.block("bush", x, y); }
  }
  stores(d, 3, [2, 0], "shed", 4, 5);
  rim(d, "tree_oak", 4);
  for (let t = 0, m = 0; t < 500 && m < 13; t++) { const x = g.int(3, d.w - 4), y = g.int(3, d.h - 4); if (!d.free(x, y, 1, 1, false) || d.lamps.some((l) => (l.x - x) ** 2 + (l.y - y) ** 2 < 144)) continue; let c = 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if (d.sol(x + a, y + b)) c++; if (c !== 0 && c !== 3) continue; d.block("lamp_street", x, y, g.int(0, 3) * Q); d.lamps.push({ x: x + 0.5, y: y + 0.5, c: 0, on: g.chance(0.8), ht: 3.4 }); m++; }
  firebarrels(d, 3, "firebarrel");
  for (let k = 1; k < rows2.length; k++) if (rows2[k][0] - rows2[k - 1][0] - rows2[k - 1][1] > 2) for (let u = 6; u < L - 6; u += 9) p.car(u, rows2[k][0] - 1);
  parkCars(d, 8, p.cars);
  scatter(d, ["handcart", "barrel", "woodpile", "crate", "bin", "grill", "kennel"], 40, () => true);
}

// ================================================================== St Hild's School: wings of classrooms on four sides of a yard, corridors facing in, a playing field on the open side
function school(d: Draft) {
  const g = d.rng, p = new Pen(d, d.h > d.w), { L, W } = p, D = 11, thin = 6, Lq = Math.min(L - 23, g.int(43, 48)), Wq = Math.min(W - 16, g.int(43, 48)), u0 = thin, v0 = Math.floor((W - Wq) / 2 + g.int(-1, 1)), u1 = u0 + Lq, v1 = v0 + Wq;
  // roads: one behind the school, one beyond the field, and a path all round
  p.street(L - 4.5, 0, L - 4.5, W, 2.4, S.asphalt, S.paving, 0.8);
  p.street(u0 - 2.6, 0, u0 - 2.6, W, 1.9, S.asphalt, S.paving, 0.6);
  for (const v of [v0 - 2.6, v1 + 2.6]) p.street(0, v, L, v, 1.7, S.paving, S.paving, 0.4);
  p.surf(u0, v0, Lq, Wq, S.asphalt, 1);
  /** a wing with its corridor on side s: rooms in a row behind it, thin walls between them */
  const wing = (u: number, v: number, w: number, h: number, s: number, inside: boolean) => {
    const b = p.shell(u, v, w, h, S.tile, "work", 0), lu = s < 2, l = lu ? w : h, dep = lu ? h : w, back = dep - 5; // back: where the corridor wall stands, counted from the outside
    const at = (k: number, q: number): [number, number] => (lu ? [u + k, s === 1 ? v + q : v + h - 1 - q] : [s === 3 ? u + q : u + w - 1 - q, v + k]); // k along the wing, q from the outside in
    for (let k = 1; k < l - 1; k++) { const [a, c] = at(k, back); p.wall(a, c, 1, 1); }
    const walls = [0]; while (l - 1 - walls[walls.length - 1] > 12) walls.push(walls[walls.length - 1] + g.int(7, 9)); walls.push(l - 1);
    for (const k of walls.slice(1, -1)) for (let q = 1; q < back; q++) { const [a, c] = at(k, q); p.wall(a, c, 1, 1); }
    const door = (k: number, q: number) => { const [a, c] = at(k, q); p.door(b, a, c, lu); };
    for (let r = 0; r < walls.length - 1; r++) { const a = walls[r] + 1, z = walls[r + 1] - 3; door(g.int(a, z), back); if (g.chance(0.55)) door(g.int(a, z), 0); if (g.chance(0.6) || r === 0) door(g.int(a, z), dep - 1);
      // desks in rows
      const kind = g.f(); for (let k = a + 1; k < walls[r + 1] - 1; k += 2) for (let q = 2; q < back - 1; q += 2) if (kind < 0.8 && g.chance(0.75)) { const [c, e] = at(k, q); p.put(g.chance(0.75) ? "desk" : "chair", c, e, lu); } }
    for (const k of [0, l - 1]) if (inside || g.chance(0.7)) { const q = back + 1, [a, c] = at(k, q), [a2, c2] = at(k, q + 1), [nx, ny] = at(k ? l : -1, q), [px, py] = p.box(nx, ny, 1, 1); if (!d.sol(px, py)) p.door(b, Math.min(a, a2), Math.min(c, c2), !lu); }
    for (let k = 3; k < l - 3; k++) if (g.chance(0.22)) { const [a, c] = at(k, back + 1); p.put("locker", a, c, lu); }
    furnish(d, b, ["bookshelf", "desk", "shelf", "locker"], 0.16); return b;
  };
  const pass = 4; wing(u0, v0, Lq, D, 1, true); wing(u0, v1 - D, Lq, D, 0, true);
  // left and right wings stand between, with open archways at some corners. The one toward the field is the gym, or missing
  const inV = v0 + D, inH = Wq - D * 2, east = g.f();
  wing(u0, inV + pass, D, inH - pass * 2, 3, true);
  if (east < 0.7) { const gw = 9, gh = Math.min(inH - pass * 2, g.int(12, 15)), gv = inV + pass + g.int(0, inH - pass * 2 - gh), b = p.shell(u1 - gw, gv, gw, gh, S.wood, "shed", 0); p.door(b, u1 - gw, gv + g.int(2, 4), false); p.door(b, u1 - gw, gv + gh - g.int(4, 6), false); p.door(b, u1 - 1, gv + g.int(3, gh - 5), false); p.door(b, u1 - gw + g.int(2, gw - 4), g.chance(0.5) ? gv : gv + gh - 1, true); for (const [a, c] of [[2, 1], [gw - 3, 1], [2, gh - 2], [gw - 3, gh - 2]]) p.put(g.pick(["bench", "crate", "locker"]), u1 - gw + a, gv + c); }
  else for (let v = inV + 1; v < v1 - D - 1; v++) if (v % 9 > 2) p.put("fence", u1 - 2, v, false);
  // the yard: open ground, with a few things to run round
  const yu = u0 + D, yl = Lq - D - (east < 0.7 ? 9 : 2); { const a = yu + Math.floor(yl / 2) - 1 + g.int(-3, 3), b = inV + Math.floor(inH / 2) - 1 + g.int(-3, 3); p.put("tree_oak", a, b, true, WALL); for (const [x, y] of [[-1, -1], [1, 1], [-1, 1], [1, -1]]) p.put("bench", a + x * 2, b + y * 2); }
  for (let t = 0, m = 0; t < 40 && m < 3; t++) if (p.big(g.pick(["swing", "bus_stop"]), yu + g.int(1, yl - 4), inV + g.int(1, inH - 3), 3, 1, 2)) m++;
  // the field and what stands beside it
  const fu = u1 + 2, fl = Math.min(20, L - 8 - fu), fv = v0 + 1, fh = Wq - 2; if (fl > 5) { p.surf(fu, fv, fl, fh, S.grass, 1); for (const v of [fv, fv + fh - 1]) for (let k = 0; k < fl; k++) if (k < fl / 2 - 2 || k > fl / 2 + 1) p.put("fence", fu + k, v, true); for (const v of [fv + 3, fv + fh - 4]) for (const k of [-2, 2]) p.put("sign_post", fu + (fl >> 1) + k, v); }
  if (g.chance(0.6)) p.big("bus_stop", L - 8, v0 + g.int(4, Wq - 8), 1, 3, 1, LOW, false, false);
  pack(d, 6, 8, 0.6, [HOME, HOME, WORK], [2, 1, 0], [2.7, 2.8], 0.2, "house"); pack(d, 4, 5, 0, [WORK], [0, 3, 2], [2.6, 2.7], 0.45, "shed");
  scatter(d, ["tree_oak"], 8, (i) => !d.lane[i], WALL); scatter(d, ["hedge", "bush", "bench"], 10, (i) => !d.lane[i]);
  for (let y = 1; y < d.h - 1; y++) for (let x = 1; x < d.w - 1; x++) if (!d.lane[d.i(x, y)] && !d.room[d.i(x, y)] && g.chance(0.01)) grassPatch(d, x, y, g.int(1, 2));
  rim(d, "tree_oak", 4);
  streetLamps(d, "lamp_street", 11, 3.4); firebarrels(d, 3);
  for (let v = 5; v < W - 5; v += 5) { p.car(L - 5.5 + g.pick([0, 1.8]), v, false); p.car(u0 - 3, v, false); } for (let v = inV + 3; v < v1 - D - 2; v += 6) p.car(yu + g.range(3, yl - 3), v, g.chance(0.5));
  parkCars(d, 10, p.cars);
  clutter(d, SUBURB, 260, (s, l) => curb(s, l) && s !== S.tile); shutYards(d, ["bush", "bush", "hedge", "woodpile", "crate"]);
}

// ================================================================== The Towers: tall blocks far apart on open lawns. Paths cut across, a road loops round, low things are all the cover there is
function towers(d: Draft) {
  const g = d.rng, p = new Pen(d), { L, W } = p, blocks: { u: number; v: number; w: number; h: number }[] = [];
  const want = g.int(6, 7) + (L * W > 5600 ? 1 : 0);
  for (let t = 0; t < 1500 && blocks.length < want; t++) { const lng = g.chance(0.4), w = lng ? g.int(12, 14) : g.int(8, 10), h = lng ? g.int(6, 7) : g.int(9, 10), a = g.chance(0.5), bw = a ? w : h, bh = a ? h : w, u = g.int(9, L - bw - 9), v = g.int(9, W - bh - 9), sep = t < 900 ? 11 : 8; if (blocks.some((b) => u < b.u + b.w + sep && u + bw + sep > b.u && v < b.v + b.h + sep && v + bh + sep > b.v)) continue; blocks.push({ u, v, w: bw, h: bh }); }
  const mid = (b: (typeof blocks)[number]): [number, number] => [b.u + b.w / 2, b.v + b.h / 2];
  const e = 4.6;
  // paths from door to door
  const paths: [number, number][] = []; blocks.forEach((b, i) => { const near = blocks.map((c, j) => ({ j, q: (mid(c)[0] - mid(b)[0]) ** 2 + (mid(c)[1] - mid(b)[1]) ** 2 })).filter((c) => c.j !== i).sort((x, y) => x.q - y.q).slice(0, 2); for (const { j } of near) if (!paths.some(([x, y]) => (x === i && y === j) || (x === j && y === i))) paths.push([i, j]); });
  for (const [i, j] of paths) { const [a, b] = mid(blocks[i]), [c, f] = mid(blocks[j]); p.street(a, b, c, f, 1.3, S.paving, S.paving, 0); }
  for (const b of blocks) { const [a, c] = mid(b); if (b.u < L / 3) p.street(a, c, e, c, 1.3, S.paving, S.paving, 0); if (b.v + b.h > W * 0.66) p.street(a, c, a, W - e, 1.3, S.paving, S.paving, 0); if (b.u + b.w > L * 0.66) p.street(a, c, L, c, 1.3, S.paving, S.paving, 0); if (b.v < W / 3) p.street(a, c, a, 0, 1.3, S.paving, S.paving, 0); }
  // one road along two sides
  p.street(e, 0, e, W - e, 2.4, S.asphalt, S.paving, 0.8); p.street(e, W - e, L, W - e, 2.4, S.asphalt, S.paving, 0.8);
  // each block has an apron, and most have a low entrance hall you can go through
  for (const b of blocks) p.surf(b.u - 2, b.v - 2, b.w + 4, b.h + 4, S.concrete, 1);
  for (const b of blocks) {
    p.mass(b.u, b.v, b.w, b.h, g.pick([8.1, 10.8, 10.8]), g.pick([5, 5, 0]), "tower");
    if (!g.chance(0.85)) continue; const s = g.int(0, 3), lu = s < 2, w = lu ? Math.min(b.w, g.int(7, 9)) : g.int(6, 7), h = lu ? g.int(6, 7) : Math.min(b.h, g.int(7, 9)), u = lu ? b.u + g.int(0, b.w - w) : s === 2 ? b.u - w : b.u + b.w, v = lu ? (s === 0 ? b.v - h : b.v + b.h) : b.v + g.int(0, b.h - h);
    if (u < 3 || v < 3 || u + w > L - 3 || v + h > W - 3 || !p.free(u, v, w, h, 0, false)) continue; const [x, y, bw, bh] = p.box(u, v, w, h), o = enterable(d, x, y, bw, bh, S.tile, "work", 5, 3); furnish(d, o, ["mailbox", "locker", "plant_pot", "sofa", "desk", "bin"], 0.35);
  }
  // a row of shops by the road, a hall, and garages in lines
  for (const [n, w, h, k, st] of [[1, g.int(12, 14), g.int(8, 9), SHOP, 4], [1, g.int(10, 12), 8, WORK, 0]] as const) for (let t = 0, m = 0; t < 500 && m < n; t++) { const a = g.chance(0.5), bw = a ? w : h, bh = a ? h : w, x = g.int(3, d.w - bw - 4), y = g.int(3, d.h - bh - 4); if (!d.free(x - 2, y - 2, bw + 4, bh + 4)) continue; const o = enterable(d, x, y, bw, bh, S.tile, k === SHOP ? "shop" : "work", st, 3); furnish(d, o, k, 0.42); m++; }
  for (let t = 0, m = 0; t < 700 && m < 3; t++) { const a = g.chance(0.6), n = g.int(3, 4), gw = 5, w = a ? n * gw : 5, h = a ? 4 : n * 4, x = g.int(3, d.w - w - 4), y = g.int(3, d.h - h - 6); if (!d.free(x - 2, y - 2, w + 4, h + 5)) continue; d.rectSurf(x - 1, y - 1, w + 2, h + 3, S.concrete); for (let k = 0; k < n; k++) lockup(d, a ? x + k * gw : x, a ? y : y + k * 4, 5, 4, 3, "shed"); m++; }
  // lawns: a few trees, broken hedges and fences, washing lines and swings
  stores(d, 1, [3], "shed", 4, 5);
  scatter(d, ["tree_oak"], 18, (i) => !d.lane[i], WALL);
  for (let t = 0, m = 0; t < 400 && m < 22; t++) { const n = g.int(4, 9), a = g.chance(0.5), x = g.int(3, d.w - 12), y = g.int(3, d.h - 12), k = g.pick(["hedge", "hedge", "fence", "jersey"]); if (!d.free(x - 1, y - 1, a ? n + 2 : 3, a ? 3 : n + 2)) continue; for (let q = 0; q < n; q++) d.block(k, a ? x + q : x, a ? y : y + q, a ? 0 : Q); m++; }
  for (let t = 0, m = 0; t < 200 && m < 5; t++) { const k = g.pick(["swing", "picnic", "swing"]); if (k === "swing" ? bigProp(d, k, g.int(4, d.w - 8), g.int(4, d.h - 6), 3, 1, 0, LOW, 2) : bigProp(d, k, g.int(4, d.w - 8), g.int(4, d.h - 6), 2, 2, 0, LOW, 2)) m++; }
  for (let y = 1; y < d.h - 1; y++) for (let x = 1; x < d.w - 1; x++) if (!d.lane[d.i(x, y)] && !d.room[d.i(x, y)] && g.chance(0.006)) grassPatch(d, x, y, g.int(1, 2));
  rim(d, "tree_oak", 4);
  streetLamps(d, "lamp_street", 11, 3.4); firebarrels(d, 5);
  scatter(d, ["bench", "bin", "planter", "bench"], 18, (i) => d.lane[i] === 1 || !d.lane[i]);
  for (let v = 5; v < W - 6; v += 5) for (const o of [-1.4, 1.4]) p.car(e + o, v, false); for (let u = 8; u < L - 5; u += 5) for (const o of [-1.4, 1.4]) p.car(u, W - e + o); for (const b of blocks) { p.car(b.u - 3, b.v + b.h / 2, false); p.car(b.u + b.w / 2, b.v + b.h + 3); }
  parkCars(d, 14, p.cars);
  clutter(d, SUBURB, 200, curb);
}

export const PLANS: Record<string, (d: Draft) => void> = { canal, market, cathedral, ramparts, crescent, allotments, school, towers };
