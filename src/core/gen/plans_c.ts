/** More street plans: the woods and the galleria. Each draws on a Draft like the ones in places.ts. */
import { datan2, dcos, dsin, TAU } from "../dmath";
import { bigProp, CABIN, firebarrels, grassPatch, parkCars, Q, streetLamps, WORK } from "./places";
import { clutter, doorAt, Draft, enterable, furnish, lockup, LOW, mass, OPEN, S, VOID, WALL, type Building } from "./zone";

type P = [number, number];
type Spot = { x: number; y: number; r: number };
const sq = (x: number, y: number) => Math.sqrt(x * x + y * y);

// ================================================================== tools for the woods
/** Opens a round patch of ground, never the outermost cells. lane: 0 leaves the lane as it is. */
function dig(d: Draft, x: number, y: number, r: number, surf = -1, lane = 0) {
  for (let b = Math.floor(y - r); b <= y + r; b++) for (let a = Math.floor(x - r); a <= x + r; a++) {
    if (a < 1 || b < 1 || a > d.w - 2 || b > d.h - 2 || (a + 0.5 - x) ** 2 + (b + 0.5 - y) ** 2 > r * r) continue;
    const i = d.i(a, b); d.solid[i] = OPEN; if (surf >= 0) d.surf[i] = surf; if (lane) d.lane[i] = lane;
  }
}
/** A winding track: wide open ground with a worn strip down the middle. */
function track(d: Draft, p: P, q: P, r: number, core: number, surf: number, lane = 1) {
  const g = d.rng; let [x, y] = p, w = 0; const pts: P[] = [];
  for (let s = 0; s < 260; s++) { const dx = q[0] - x, dy = q[1] - y, L = sq(dx, dy); if (L < 1) break; w = w * 0.9 + g.range(-0.2, 0.2); if (L < 6) w *= 0.6; x += (dx / L) * 0.7 - (dy / L) * w * 0.7; y += (dy / L) * 0.7 + (dx / L) * w * 0.7; pts.push([x, y]); }
  for (const [a, b] of pts) dig(d, a, b, r); for (const [a, b] of pts) dig(d, a, b, core, surf, lane);
}
/** Closes the border and stands trees on everything solid that is not a building. Runs before props go down. */
function trees(d: Draft) {
  const g = d.rng;
  for (let x = 0; x < d.w; x++) { d.set(x, 0, WALL); d.set(x, d.h - 1, WALL); } for (let y = 0; y < d.h; y++) { d.set(0, y, WALL); d.set(d.w - 1, y, WALL); }
  for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) {
    const i = d.i(x, y); if (d.solid[i] !== WALL || d.room[i]) continue; d.lane[i] = 0; let edge = false;
    for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) if (d.inb(x + ox, y + oy) && d.solid[d.i(x + ox, y + oy)] !== WALL) edge = true;
    if (edge ? g.chance(0.55) : g.chance(0.16)) d.prop(g.pick(["pine_a", "pine_b", "pine_c", "pine_a", "pine_b"]), x + g.range(0.3, 0.7), y + g.range(0.3, 0.7), g.f() * TAU, g.range(0.8, 1.15), g.int(0, 3));
    else if (edge) d.prop(g.pick(["bush", "rock_a", "bush", "deadtree", "rock_b"]), x + 0.5, y + 0.5, g.f() * TAU, g.range(0.9, 1.3));
  }
}
const ferns = (d: Draft, n: number) => { const g = d.rng; for (let t = 0; t < n; t++) { const x = g.int(2, d.w - 3), y = g.int(2, d.h - 3), i = d.i(x, y); if (!d.solid[i] && !d.room[i] && d.surf[i] === S.grass) d.prop("fern", x + g.f(), y + g.f(), g.f() * TAU, g.range(0.7, 1.2)); } };
/** The free rectangle nearest to a point, found by looking further and further out. */
function seat(d: Draft, px: number, py: number, R: number, w: number, h: number, pad = 1, lanes = true, below = 0): P | null {
  const g = d.rng;
  for (let t = 0; t < 90; t++) { const k = (R * (t + 1)) / 90, x = Math.round(px - w / 2 + g.range(-k, k)), y = Math.round(py - h / 2 + g.range(-k, k)); if (d.free(x - pad, y - pad, w + pad * 2, h + pad * 2 + below, lanes)) return [x, y]; }
  return null;
}
function cabin(d: Draft, px: number, py: number, R: number, w: number, h: number, kind = "cabin", style = 2, set = CABIN, doors = 2, lanes = true): Building | null {
  const p = seat(d, px, py, R, w, h, 1, lanes); if (!p) return null;
  const b = enterable(d, p[0], p[1], w, h, kind === "cabin" ? S.wood : S.concrete, kind, style, doors); furnish(d, b, set, 0.4); return b;
}
function hut(d: Draft, px: number, py: number, R: number, style: number, kind: string, lanes = true): boolean {
  const g = d.rng, w = g.int(5, 7), h = g.int(4, 5), p = seat(d, px, py, R, w, h, 2, lanes, 2); if (!p) return false;
  lockup(d, p[0], p[1], w, h, style, kind); return true;
}
/** A shut hut with its back in the trees, facing south onto the clearing around x, y. */
function backed(d: Draft, x: number, y: number, r: number): boolean {
  const g = d.rng;
  for (let t = 0; t < 40; t++) {
    const w = g.int(5, 6), h = g.int(4, 5), a = Math.round(x - w / 2 + g.range(-r, r) * 0.7), b = Math.round(y - h + g.range(-r, 0) * 0.8); if (a < 2 || b < 2 || a + w > d.w - 2 || b + h + 3 > d.h - 2) continue;
    let ok = true, front = 0; for (let q = b - 1; q < b + h + 3 && ok; q++) for (let p = a - 1; p <= a + w; p++) { const i = d.i(p, q), v = d.solid[i]; if (d.room[i] || d.keep[i] || v === VOID || v === LOW || (d.lane[i] && q < b + h)) ok = false; else if (!v && q >= b + h) front++; }
    if (!ok || front < (w + 2) * 3 - 3) continue;
    d.props = d.props.filter((p) => p.x < a - 0.5 || p.y < b - 0.5 || p.x > a + w + 0.5 || p.y > b + h + 1); for (let q = b + h; q < b + h + 2; q++) for (let p = a; p < a + w; p++) d.set(p, q, OPEN);
    lockup(d, a, b, w, h, 2, "cabin"); return true;
  }
  return false;
}
/** Something long that stands at any angle. r is the way its length runs. */
function turned(d: Draft, k: string, x: number, y: number, w: number, h: number, r: number, solid = LOW, s = 1, v = 0): boolean {
  const c = dcos(r), n = dsin(r), R = sq(w, h) / 2 + 1, cells: number[] = [];
  for (let b = Math.floor(y - R); b <= y + R; b++) for (let a = Math.floor(x - R); a <= x + R; a++) {
    const p = a + 0.5 - x, q = b + 0.5 - y; if (Math.abs(p * c + q * n) > w / 2 + 0.15 || Math.abs(q * c - p * n) > h / 2 + 0.15) continue;
    if (!d.inb(a, b)) return false; const i = d.i(a, b); if (d.solid[i] || d.room[i] || d.keep[i]) return false; cells.push(i);
  }
  for (const i of cells) d.solid[i] = solid; d.prop(k, x, y, r, s, v); return cells.length > 0;
}
const fire = (d: Draft, x: number, y: number) => { x = Math.floor(x); y = Math.floor(y); if (!d.free(x - 1, y - 1, 3, 3, false)) return; d.block("campfire", x, y); d.lamps.push({ x: x + 0.5, y: y + 0.5, c: 1, on: true, ht: 0.8 }); };

// ================================================================== Black Lake
/** A ring of bays around one big water, and a boardwalk that crosses it by way of an island. */
function lake(d: Draft) {
  const g = d.rng; d.solid.fill(WALL);
  const cx = d.w / 2 + g.range(-3, 3), cy = d.h / 2 + g.range(-3, 3), rx = d.w * g.range(0.215, 0.255), ry = d.h * g.range(0.215, 0.255), p2 = g.f() * TAU, p3 = g.f() * TAU, k2 = g.range(0.08, 0.15), k3 = g.range(0.04, 0.09);
  const bank = (a: number) => 1 + k2 * dsin(a * 2 + p2) + k3 * dsin(a * 3 + p3), on = (a: number, out: number): P => [cx + dcos(a) * (rx * bank(a) + out), cy + dsin(a) * (ry * bank(a) + out)];
  const far = (x: number, y: number) => { const a = datan2((y - cy) / ry, (x - cx) / rx); return sq((x - cx) / rx, (y - cy) / ry) / bank(a); }; // 1 at the water's edge
  for (let a = 0; a < TAU; a += 0.03) dig(d, ...on(a, 2.9), 4.1);
  // bays on the outside of the path, each with something in it
  const bays: { x: number; y: number; r: number; a: number }[] = [], quarter = TAU / 4;
  for (const a of [...[0, 1, 2, 3].map((k) => quarter * (k + 0.5) + g.range(-0.2, 0.2)), ...g.shuffle([0, 1, 2, 3]).slice(0, g.int(3, 4)).map((k) => quarter * k + g.range(-0.3, 0.3))]) {
    const big = bays.length < 4, r = big ? g.range(8.4, 9.8) : g.range(5.8, 7); let [x, y] = on(a, r + 3); x = Math.max(r + 1, Math.min(d.w - r - 1, x)); y = Math.max(r + 1, Math.min(d.h - r - 1, y)); bays.push({ x, y, r, a }); dig(d, x, y, r);
  } // the corners have room for the big ones
  for (let a = 0; a < TAU; a += 0.03) dig(d, ...on(a, 3.4), 1.5, S.dirt, 1);
  for (const b of bays) if (g.chance(0.8)) track(d, [b.x, b.y], [b.x + dcos(b.a) * 40, b.y + dsin(b.a) * 40].map((v, i) => Math.max(1.5, Math.min((i ? d.h : d.w) - 1.5, v))) as P, 2.1, 1.1, S.dirt, 0);
  // the water
  for (let y = 1; y < d.h - 1; y++) for (let x = 1; x < d.w - 1; x++) { const f = far(x + 0.5, y + 0.5), i = d.i(x, y); if (f < 1) { d.solid[i] = VOID; d.surf[i] = S.water; d.lane[i] = 0; } else if (f < 1.09 && !d.solid[i] && !d.lane[i]) d.surf[i] = S.sand; }
  // the way across
  const A = g.f() * TAU, B = A + Math.PI + g.range(-0.5, 0.5), ix = cx + g.range(-0.22, 0.22) * rx, iy = cy + g.range(-0.22, 0.22) * ry, ir = g.range(4.6, 5.8);
  for (let a = 0; a < TAU; a += 0.2) dig(d, ix + dcos(a) * 1.3, iy + dsin(a) * 1.1, ir - 0.6, S.sand); dig(d, ix, iy, ir - 0.8, S.grass);
  for (const a of [A, B]) { const [ex, ey] = on(a, 2), L = sq(ex - ix, ey - iy); for (let s = ir - 1.5; s < L; s += 0.35) dig(d, ix + ((ex - ix) * s) / L, iy + ((ey - iy) * s) / L, 1.8, S.wood, 1); }
  trees(d);
  // on the island: a shut hut, or a dead tree you can see from every bank
  if (!(g.chance(0.45) && hut(d, ix, iy - 1, 2, 2, "cabin", false))) { const x = Math.floor(ix), y = Math.floor(iy); if (d.free(x - 1, y - 1, 3, 3, false)) d.block("deadtree", x, y, g.f() * TAU, 0, WALL, 1.5); fire(d, x + 3, y); }
  for (const a of [A, B]) for (const o of [-0.16, 0.16]) { const [x, y] = on(a + o, 5.4).map(Math.floor); if (d.free(x, y, 1, 1, false) && d.block("lamp_street", x, y)) { d.lamps.push({ x: x + 0.5, y: y + 0.5, c: 0, on: g.chance(0.8), ht: 3.4 }); break; } }
  const turn = g.int(0, 3); bays.forEach((b, k) => {
    const kind = k < 4 ? (k + turn) % 4 % 3 : 2;
    if (kind < 2) cabin(d, b.x + dcos(b.a) * 1.5, b.y + dsin(b.a) * 1.5, 5, g.int(7, 9), g.int(6, 7), kind ? "shed" : "cabin", kind ? 3 : 2, kind ? WORK : CABIN);
    else { for (let t = 0; t < (k < 4 ? 3 : 1); t++) { const p = seat(d, b.x, b.y, b.r, 3, 3, 1); if (p) { d.rectSolid(p[0], p[1], 3, 3, WALL); d.prop("tent", p[0] + 1.5, p[1] + 1.5, g.range(-0.5, 0.5)); } } const p = seat(d, b.x, b.y, b.r, 2, 2, 1); if (p) bigProp(d, "picnic", p[0], p[1], 2, 2, 0, LOW, 0); }
    fire(d, b.x + g.range(-3, 3), b.y + g.range(-3, 3));
  });
  let huts = 0; for (const b of g.shuffle([...bays])) if (huts < 3 && backed(d, b.x, b.y, b.r)) huts++;
  for (let k = 0; k < 3; k++) { const [x, y] = on(g.f() * TAU, 6), p = seat(d, x, y, 4, 3, 1, 1); if (p) bigProp(d, "log", p[0], p[1], 3, 1, 0, LOW, 0); }
  // reeds along the bank
  for (let y = 2; y < d.h - 2; y++) for (let x = 2; x < d.w - 2; x++) { const f = far(x + 0.5, y + 0.5), i = d.i(x, y); if (f > 1 && f < 1.12 && !d.solid[i] && !d.lane[i] && !d.room[i] && dsin(x * 0.35 + p2) + dsin(y * 0.4 + p3) > 0.1) d.tall[i] = 1; else if (f > 1.3 && !d.lane[i] && g.chance(0.02)) grassPatch(d, x, y, 1); }
  clutter(d, [["stump", 3], ["rock_a", 3], ["rock_b", 3], ["bush", 2], ["woodpile", 1.5], ["crate", 1.5], ["barrel", 1.5]], 230, (s) => s !== S.water && s !== S.wood); ferns(d, 90);
}

// ================================================================== The Sawmill
/** A yard cut in two by the mill race: log piles in lanes on one bank, the sheds on the other. */
function sawmill(d: Draft) {
  const g = d.rng, flip = g.chance(0.5), U = flip ? d.h : d.w, V = flip ? d.w : d.h, up = g.chance(0.5); // u runs along the race
  const xy = (u: number, v: number): P => (flip ? [up ? v : V - v, u] : [u, up ? v : V - v]), box = (u: number, v: number, w: number, h: number): [number, number, number, number] => { const [a, b] = xy(u, v), [c, e] = xy(u + w, v + h); return [Math.min(a, c), Math.min(b, e), Math.abs(a - c), Math.abs(b - e)]; };
  d.surf.fill(S.dirt); const e1 = g.f() * TAU, e2 = g.f() * TAU;
  // a ragged edge of trees
  for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) { const m = Math.min(x, y, d.w - 1 - x, d.h - 1 - y), s = 2.1 + 1.7 * dsin((x + y) * 0.17 + e1) + 1.1 * dsin((x - y) * 0.29 + e2); if (m < s) { d.set(x, y, WALL); d.paint(x, y, S.grass); } else if (m < s + 2.4) d.paint(x, y, S.grass); }
  // the race, with a kink where the wheel is
  const v0 = V * g.range(0.47, 0.54), kink = U * g.range(0.35, 0.65), step = g.range(3, 6) * (g.chance(0.5) ? 1 : -1), half = g.range(2, 2.5), mid = (u: number) => v0 + step * Math.max(-0.5, Math.min(0.5, (u - kink) / 7));
  const cross = [0.1, 0.36, 0.64, 0.9].map((f) => Math.round(U * f + g.range(-2.5, 2.5)));
  for (let u = 0; u < U; u++) for (let v = 1; v < V - 1; v++) { const o = v + 0.5 - mid(u + 0.5); if (Math.abs(o) > half + 1) continue; const [x, y] = box(u, v, 1, 1), deck = cross.some((c) => Math.abs(u - c) <= 2) && u > 0 && u < U - 1; if (Math.abs(o) <= half) { d.set(x, y, deck ? OPEN : VOID); d.paint(x, y, deck ? S.wood : S.water); if (deck) d.lane[d.i(x, y)] = 1; } else { d.paint(x, y, deck ? S.wood : S.gravel); d.set(x, y, OPEN); if (deck) d.lane[d.i(x, y)] = 1; } }
  // haul road: along both banks and out over the crossings
  const road = (u: number, v: number) => { const [x, y] = xy(u, v); for (let b = Math.floor(y - 2); b < y + 2; b++) for (let a = Math.floor(x - 2); a < x + 2; a++) if (d.inb(a, b) && !d.sol(a, b) && d.surf[d.i(a, b)] !== S.wood) { d.surf[d.i(a, b)] = S.gravel; d.lane[d.i(a, b)] = 1; } };
  for (let u = 1; u < U - 1; u++) { road(u, mid(u) - half - 3.4); road(u, mid(u) + half + 3.4); }
  const gates = [cross[g.int(0, 1)], cross[g.int(2, 3)]]; for (const c of gates) for (let v = 1; v < V - 1; v++) { if (Math.abs(v - mid(c)) > half + 2) { const [x, y] = xy(c, v); for (let o = -2; o <= 2; o++) { const a = flip ? x : x + o, b = flip ? y + o : y; if (a > 0 && b > 0 && a < d.w - 1 && b < d.h - 1) d.set(a, b, OPEN); } road(c, v); } }
  trees(d);
  // the mill stands on the bank at the kink, with its wheel in the water
  const side = step > 0 ? 1 : -1, bw = Math.round(U * g.range(0.2, 0.24)), bh = g.int(9, 11), mv = side > 0 ? mid(kink) + half + 6 : mid(kink) - half - 6 - bh;
  const mill = seat(d, ...(xy(kink, mv + bh / 2) as P), 9, flip ? bh : bw, flip ? bw : bh, 1); if (mill) { const b = enterable(d, mill[0], mill[1], flip ? bh : bw, flip ? bw : bh, S.wood, "work", 3, 4, 3.4); furnish(d, b, ["crate", "locker", "woodpile", "table", "spool", "barrel"], 0.3); }
  { const [x, y] = xy(kink, mid(kink)); d.prop("spool", x, y, flip ? Q : 0, 2.6); }
  // sheds on that bank
  const lo = side > 0 ? mid(kink) + half + 6 : 5, hi = side > 0 ? V - 5 : mid(kink) - half - 6;
  for (let t = 0, m = 0; t < 40 && m < 4; t++) { const l = g.int(9, 14), s = g.int(6, 8), across = g.chance(0.6), [x, y] = xy(g.range(8, U - 8), g.range(lo + 3, hi - 3)), p = seat(d, x, y, 5, flip !== across ? l : s, flip !== across ? s : l, 2); if (!p) continue; const b = enterable(d, p[0], p[1], flip !== across ? l : s, flip !== across ? s : l, S.concrete, "work", 3, 3); furnish(d, b, [...WORK, "woodpile", "pallet_goods"], 0.35); m++; }
  // log piles in lanes on the other bank: long low walls you can shoot across
  const pile = (x: number, y: number, len: number, along: boolean) => { const w = along ? len : 4, h = along ? 4 : len; if (!d.free(x - 1, y - 1, w + 2, h + 2)) return false; d.rectSolid(x, y, w, h, LOW); for (let k = 0; k < len; k++) d.prop("log", along ? x + k + 0.5 : x + 2, along ? y + 2 : y + k + 0.5, along ? Q : 0, 1.32 + g.range(-0.04, 0.06)); return true; };
  const la = side > 0 ? 4 : mid(kink) + half + 6, lb = side > 0 ? mid(kink) - half - 6 : V - 4, lane = g.int(3, 4), start = g.int(4, 7);
  const rows = Math.max(1, Math.floor((lb - la + lane) / (4 + lane))), v1 = side > 0 ? lb - rows * (4 + lane) + lane : la; for (let k = 0; k < rows; k++) for (let u = start + g.int(0, 3); u < U - 8; ) { const len = g.int(5, 10), [x, y] = box(u, Math.floor(v1 + k * (4 + lane)), len, 4); if (g.chance(0.9) && pile(Math.round(x), Math.round(y), len, !flip)) u += len + (g.chance(0.6) ? 3 : g.int(4, 6)); else u += 2; }
  for (let t = 0, m = 0; t < 30 && m < 3; t++) { const [x, y] = xy(g.range(7, U - 7), m ? g.range(6, V - 6) : g.range(lo, hi)); if (hut(d, x, y, 5, g.pick([3, 5]), "shed")) m++; }
  // sawn boards on pallets by the sheds
  for (let t = 0, m = 0; t < 80 && m < 7; t++) { const [x, y] = xy(g.range(6, U - 6), g.range(lo - 2, hi)), w = g.int(2, 4), p = seat(d, x, y, 3, w, 2, 1); if (!p) continue; for (let b = 0; b < 2; b++) for (let a = 0; a < w; a++) d.block("pallet_goods", p[0] + a, p[1] + b, 0, g.int(0, 3)); m++; }
  { const p = seat(d, ...(xy(U / 2, (lo + hi) / 2) as P), 14, 2, 1, 1, false); if (p) bigProp(d, "forklift", p[0], p[1], 2, 1, 0, LOW, 0, 0, false); }
  for (let k = 0; k < 26; k++) { const m = g.int(0, 3), x = m < 2 ? g.int(3, d.w - 4) : m === 2 ? g.int(3, 6) : d.w - g.int(4, 7), y = m < 2 ? (m ? g.int(3, 6) : d.h - g.int(4, 7)) : g.int(3, d.h - 4); grassPatch(d, x, y, g.int(1, 2)); } for (let i = 0; i < d.tall.length; i++) if (d.lane[i]) d.tall[i] = 0;
  firebarrels(d, 3); streetLamps(d, "floodlight", 17, 2.2, 2);
  const spots: Spot[] = []; for (let t = 0; t < 40; t++) { const [x, y] = xy(g.range(6, U - 6), g.range(lo, hi)); spots.push({ x, y, r: g.int(0, 1) * Q }); } parkCars(d, 2, spots);
  clutter(d, [["stump", 3], ["woodpile", 4], ["pallet", 1], ["barrel", 2], ["crate", 2], ["handcart", 1.5], ["sleepers", 1], ["bush", 1]], 240, (s, l) => s !== S.water && s !== S.wood && !(l && g.chance(0.6))); ferns(d, 50);
}

// ================================================================== The Fairground
/** An open field in circles: a tower ride in the middle, a ring of stalls, a ring of tents, and one big thing in each corner. */
function fairground(d: Draft) {
  const g = d.rng, cx = d.w / 2 + g.range(-4, 4), cy = d.h / 2 + g.range(-4, 4), R = Math.min(d.w, d.h) / 2, e1 = g.f() * TAU;
  for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) { const m = Math.min(x, y, d.w - 1 - x, d.h - 1 - y); if (m < 1.4 + 1.2 * dsin((x + y * 1.3) * 0.21 + e1)) d.set(x, y, WALL); }
  const r0 = R * g.range(0.25, 0.3), r1 = r0 + 1.6, r2 = r1 + g.range(8, 9.5), spokes = g.int(4, 6), a0 = g.f() * TAU;
  // trodden ground: the plaza, the round walk and the spokes
  d.brush(cx, cy, r0, S.gravel, S.sand, 0.8); const sand = (x: number, y: number, r: number) => { for (let b = Math.floor(y - r); b <= y + r; b++) for (let a = Math.floor(x - r); a <= x + r; a++) if (d.inb(a, b) && !d.sol(a, b) && (a + 0.5 - x) ** 2 + (b + 0.5 - y) ** 2 < r * r && d.lane[d.i(a, b)] !== 2) { d.surf[d.i(a, b)] = S.sand; d.lane[d.i(a, b)] = 1; } };
  const walkR = (r1 + r2) / 2 + 0.6; for (let a = 0; a < TAU; a += 0.04) sand(cx + dcos(a) * walkR, cy + dsin(a) * walkR, 2);
  const ways = Array.from({ length: spokes }, (_, k) => a0 + ((k + g.range(-0.12, 0.12)) / spokes) * TAU); for (const a of ways) for (let s = r0; s < R * 1.5; s += 0.6) sand(cx + dcos(a) * s, cy + dsin(a) * s, 1.9);
  const way = (a: number, r: number, wide: number) => ways.some((w) => Math.abs(((a - w + TAU * 2.5) % TAU) - Math.PI) * r < wide);
  trees(d);
  // the tower ride, fenced, seen from everywhere
  { const x = Math.floor(cx) - 2, y = Math.floor(cy) - 2; d.rectSolid(x, y, 4, 4, WALL); d.prop("depot_mast", x + 2, y + 2, 0); d.lamps.push({ x: x + 2, y: y + 5, c: 3, on: true, ht: 3.4 }); }
  // corners first: the big top, the ghost house, the show people's huts, the car field
  const corner = g.shuffle([[0, 0], [1, 0], [0, 1], [1, 1]] as P[]), at = (c: P, k: number): P => [c[0] ? d.w - k : k, c[1] ? d.h - k : k];
  { const s = g.range(3.3, 3.9), t = Math.round(s * 3), [x, y] = at(corner[0], t / 2 + 3), px = Math.round(x - t / 2), py = Math.round(y - t / 2); for (let b = 0; b < t; b++) for (let a = 0; a < t; a++) { const i = d.i(px + a, py + b); if (d.inb(px + a, py + b) && d.solid[i] !== WALL) { d.solid[i] = WALL; d.lane[i] = 0; } } d.props = d.props.filter((p) => p.x < px || p.y < py || p.x > px + t || p.y > py + t); d.prop("tent", px + t / 2, py + t / 2, 0, s); }
  { const [x, y] = at(corner[1], 9), w = g.int(11, 14), h = g.int(9, 11); const p = seat(d, x, y, 6, w, h, 1, false); if (p) { const b = enterable(d, p[0], p[1], w, h, S.wood, "work", 5, 3); // the ghost house: inner walls to lose your way in
    for (let k = 0; k < 3; k++) { const v = g.chance(0.5), u = v ? p[0] + g.int(3, w - 4) : p[1] + g.int(3, h - 4), o = v ? p[1] + g.int(2, h - 5) : p[0] + g.int(2, w - 5); let ok = true; for (let q = -1; q <= 3; q++) for (let s = -2; s <= 2; s++) { const a = v ? u + s : o + q, c = v ? o + q : u + s; if (d.sol(a, c) || d.keep[d.i(a, c)]) ok = false; } if (ok) for (let q = 0; q < 3; q++) d.set(v ? u : o + q, v ? o + q : u, WALL); }
    furnish(d, b, ["mannequin", "wardrobe", "crate", "mannequin", "bed"], 0.35); } }
  { const [x, y] = at(corner[2], 10); for (let k = 0; k < 3; k++) cabin(d, x, y, 9, g.int(7, 8), 6, "shed", g.pick([2, 3]), CABIN, 2, false); fire(d, x, y); }
  const spots: Spot[] = []; { const [x, y] = at(corner[3], 11); for (let k = 0; k < 60; k++) spots.push({ x: x + g.int(-9, 9), y: y + g.int(-9, 9), r: 0 }); } parkCars(d, 6, spots);
  for (let t = 0, m = 0; t < 30 && m < 3; t++) { const c = g.pick(corner.slice(1)), [x, y] = at(c, 12); if (hut(d, x, y, 9, g.pick([3, 5]), "shed", false)) m++; }
  // stalls face the plaza, tents and small rides face the walk
  const n1 = Math.floor((TAU * r1) / 3.5); for (let k = 0; k < n1; k++) { const a = a0 + (k / n1) * TAU; if (way(a, r1, 3) || g.chance(0.06)) continue; turned(d, "market_stall", cx + dcos(a) * r1, cy + dsin(a) * r1, 3, 2, a + Q, LOW, 1, g.int(0, 3)); }
  const n2 = Math.floor((TAU * r2) / 5); for (let k = 0; k < n2; k++) {
    const a = a0 + ((k + 0.5) / n2) * TAU, x = cx + dcos(a) * r2, y = cy + dsin(a) * r2; if (way(a, r2, 3.7)) continue;
    if (g.chance(0.24)) { // a roundabout
      const X = Math.floor(x), Y = Math.floor(y); if (!d.free(X - 3, Y - 3, 7, 7, false)) { turned(d, "tent", x, y, 3, 3, a + Q, WALL); continue; }
      for (let b = -2; b <= 2; b++) for (let c = -2; c <= 2; c++) if (b * b + c * c < 7) d.set(X + c, Y + b, LOW); d.prop("kiosk", X + 0.5, Y + 0.5, 0, 0.9); for (let q = 0; q < 6; q++) d.prop(q % 2 ? "chair" : "handcart", X + 0.5 + dcos(q * 1.0472) * 1.9, Y + 0.5 + dsin(q * 1.0472) * 1.9, q * 1.0472 + Q, 0.8);
    } else turned(d, "tent", x, y, 3.6, 3.6, a + Q, WALL, 1.25);
  }
  // swings, picnic places and hedges on the outer grass
  for (let k = 0; k < 26; k++) { const a = g.f() * TAU, r = r2 + g.range(5, 13), x = cx + dcos(a) * r, y = cy + dsin(a) * r, q = g.f(); if (way(a, r, 3)) continue; if (q < 0.4) turned(d, "tent", x, y, 3, 3, a + Q, WALL); else if (q < 0.6) turned(d, "swing", x, y, 4, 2, a + Q, LOW, 1.35); else if (q < 0.8) turned(d, "picnic", x, y, 2, 2, a, LOW); else for (let s = -2; s <= 2; s++) { const X = Math.floor(x - dsin(a) * s), Y = Math.floor(y + dcos(a) * s); if (d.free(X, Y, 1, 1)) d.block("hedge", X, Y); } }
  // lamp posts round the walk, nearly all of them dead
  for (let k = 0; k < 10; k++) { const a = a0 + ((k + 0.25) / 10) * TAU, x = Math.floor(cx + dcos(a) * (walkR + 2.4)), y = Math.floor(cy + dsin(a) * (walkR + 2.4)); if (d.free(x, y, 1, 1, false) && d.block("lamp_street", x, y, a)) d.lamps.push({ x: x + 0.5, y: y + 0.5, c: 0, on: g.chance(0.15), ht: 3.4 }); }
  firebarrels(d, 4);
  for (let k = 0; k < 34; k++) { const a = g.f() * TAU, r = r2 + g.range(3, 16); grassPatch(d, Math.floor(cx + dcos(a) * r), Math.floor(cy + dsin(a) * r), g.int(1, 2)); }
  for (let i = 0; i < d.tall.length; i++) if (d.lane[i]) d.tall[i] = 0;
  clutter(d, [["bin", 2], ["trashbags", 2], ["crate", 2], ["barrel", 1.5], ["bench", 2], ["sandbags", 1], ["bush", 2], ["fence", 2], ["cafe_table", 1.5]], 300, (_, l) => l !== 2 || g.chance(0.2)); ferns(d, 40);
}

// ================================================================== The Quarry
/** Half a bowl cut into one side of the map: four levels, each let down to the next by ramps, and pools at the bottom. */
function quarry(d: Draft) {
  const g = d.rng, side = g.int(0, 3), flip = side > 1, near = side % 2 === 0, U = flip ? d.h : d.w, V = flip ? d.w : d.h;
  const uv = (x: number, y: number): P => { const u = flip ? y : x, v = flip ? x : y; return [u, near ? v : V - v]; }, xy = (u: number, v: number): P => { const q = near ? v : V - v; return flip ? [q, u] : [u, q]; };
  const u0 = U * g.range(0.42, 0.58), v0 = V * g.range(0.17, 0.21), aU = U * g.range(0.58, 0.64), aV = V * g.range(0.7, 0.76), f1 = g.f() * TAU, f2 = g.f() * TAU;
  const depth = (x: number, y: number): [number, number] => { const [u, v] = uv(x, y), p = (u - u0) / aU, q = (v - v0) / aV, a = datan2(q, p), s = Math.abs(p), t = Math.abs(q); return [sq(s, t) * (1 + 0.05 * dsin(a * 3 + f1) + 0.03 * dsin(a * 7 + f2)) + 0.12 * Math.min(s, t), a]; }; // squarer than a circle, as cut stone is
  const T = [0.37, 0.62, 0.86].map((t) => t + g.range(-0.02, 0.02)), floor = [S.mud, S.sand, S.gravel, S.grass];
  const D = new Float32Array(d.w * d.h), A = new Float32Array(d.w * d.h);
  for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) { const [q, a] = depth(x + 0.5, y + 0.5), i = d.i(x, y); D[i] = q; A[i] = a; d.surf[i] = floor[q < T[0] ? 0 : q < T[1] ? 1 : q < T[2] ? 2 : 3]; }
  // trees up on the rim only
  const e1 = g.f() * TAU; for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) { const m = Math.min(x, y, d.w - 1 - x, d.h - 1 - y), q = D[d.i(x, y)]; if (q > T[2] + 0.05 && m < 1.5 + 1.4 * dsin((x + y) * 0.23 + e1) + (q > 1.14 ? (q - 1.14) * 26 : 0)) d.set(x, y, WALL); }
  trees(d);
  // the foot of the cliff on the low side
  for (const p of d.props) if (D[d.i(Math.floor(p.x), Math.floor(p.y))] < T[2]) { p.k = g.pick(["rock_a", "rock_b", "rock_a"]); p.s = g.range(1.5, 2.3); }
  // ledges: a line of broken rock at each step down, with three ramps through it, never one below another
  const ramps: [number, number][][] = T.map((_, j) => [0.13, 0.47, 0.82].map((f) => { const w = (f + j * 0.17 + g.range(-0.03, 0.03)) % 1; return [0.12 + w * (Math.PI - 0.24), j === 0 ? 2.8 : 3.1] as [number, number]; }));
  for (let y = 1; y < d.h - 1; y++) for (let x = 1; x < d.w - 1; x++) {
    const i = d.i(x, y); if (d.solid[i]) continue;
    for (let j = 0; j < 3; j++) {
      if (D[i] < T[j]) continue; let step = false; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if (D[i + b * d.w + a] < T[j]) step = true;
      if (!step) continue; const [u, v] = uv(x + 0.5, y + 0.5), r = sq(u - u0, v - v0);
      if (ramps[j].some(([a, w]) => Math.abs(A[i] - a) * r < w)) { d.surf[i] = S.dirt; d.lane[i] = 1; continue; }
      d.solid[i] = LOW; d.prop(g.chance(0.75) ? "rock_a" : "rock_b", x + 0.5, y + 0.5, g.f() * TAU, g.range(1.15, 1.7));
    }
  }
  // the haul road runs from ramp to ramp
  const dirt = (x: number, y: number) => { for (let b = Math.floor(y - 1.6); b <= y + 1.6; b++) for (let a = Math.floor(x - 1.6); a <= x + 1.6; a++) if (d.inb(a, b) && !d.sol(a, b)) { d.surf[d.i(a, b)] = S.dirt; d.lane[d.i(a, b)] = 1; } };
  const foot = (j: number, k: number, o: number): P => { const a = ramps[j][k][0]; let s = 0; for (; s < 80; s += 0.5) { const [x, y] = xy(u0 + dcos(a) * s, v0 + dsin(a) * s); if (!d.inb(Math.floor(x), Math.floor(y)) || D[d.i(Math.floor(x), Math.floor(y))] >= T[j]) break; } s += o; return xy(u0 + dcos(a) * s, v0 + dsin(a) * s); };
  for (let j = 0; j < 3; j++) for (let k = 0; k < 3; k++) { const p = foot(j, k, -3), q = foot(j, k, 5); for (let s = 0; s <= 1; s += 0.05) dirt(p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s); if (j < 2) { const t = foot(j + 1, k, -3); for (let s = 0; s <= 1; s += 0.03) dirt(q[0] + (t[0] - q[0]) * s, q[1] + (t[1] - q[1]) * s); } }
  // pools on the floor, with mud between them
  const pool = (u: number, v: number, a: number, b: number) => { const ph = g.f() * TAU, [cx, cy] = xy(u, v), ax = flip ? b : a, ay = flip ? a : b; for (let y = Math.floor(cy - ay - 2); y <= cy + ay + 2; y++) for (let x = Math.floor(cx - ax - 2); x <= cx + ax + 2; x++) { if (!d.inb(x, y)) continue; const p = (x + 0.5 - cx) / ax, q = (y + 0.5 - cy) / ay, i = d.i(x, y); if (d.solid[i] || D[i] > T[0] - 0.1 || x < 5 || y < 5 || x > d.w - 6 || y > d.h - 6) continue; if (sq(p, q) < 1 + 0.16 * dsin(datan2(q, p) * 3 + ph)) { d.solid[i] = VOID; d.surf[i] = S.water; d.lane[i] = 0; } } };
  const split = g.range(5.5, 8); pool(u0 - split - 1, v0 + g.range(0, 3), g.range(5, 7), g.range(4.5, 6.5)); pool(u0 + split + 1, v0 + g.range(0, 3), g.range(4, 6.5), g.range(4.5, 6.5));
  // the crusher on a middle level, huts and a powder store above
  const put = (j: number, a: number): P => { const t = j === 3 ? T[2] + 0.13 : (T[j - 1] + T[j]) / 2; let s = 0; for (; s < 90; s += 0.5) { const [x, y] = xy(u0 + dcos(a) * s, v0 + dsin(a) * s); if (!d.inb(Math.floor(x), Math.floor(y)) || D[d.i(Math.floor(x), Math.floor(y))] >= t) break; } return xy(u0 + dcos(a) * s, v0 + dsin(a) * s); };
  let made = 0; for (let t = 0; t < 14 && made < 1; t++) if (cabin(d, ...put(g.int(1, 2), g.range(0.5, 2.6)), 4, g.int(9, 11), g.int(7, 8), "work", 3, ["crate", "barrel", "locker", "spool", "table"], 3, t < 8)) made++;
  made = 0; for (let t = 0; t < 26 && made < 4; t++) if (cabin(d, ...put(g.pick([1, 2, 3, 3]), g.range(0.2, 2.9)), 5, g.int(7, 8), g.int(6, 7), g.pick(["cabin", "shed"]), g.pick([2, 3]), WORK, 2, t < 16)) made++;
  made = 0; for (let t = 0; t < 40 && made < 3; t++) if (hut(d, ...put(g.int(1, 3), g.range(0.15, 3)), 5, 5, "lockup", t < 20)) made++;
  // heaps of stone and what was left behind
  for (let t = 0, m = 0; t < 60 && m < 9; t++) { const [x, y] = put(g.int(1, 2), g.range(0.05, 3.1)), s = g.int(2, 3), p = seat(d, x, y, 3, s, s, 2); if (!p) continue; d.rectSolid(p[0], p[1], s, s, s > 2 ? WALL : LOW); d.prop("rock_a", p[0] + s / 2, p[1] + s / 2, g.f() * TAU, s * 0.95); if (s > 2) d.prop("rock_b", p[0] + 1, p[1] + 1.2, g.f() * TAU, 2.6); m++; }
  { const p = seat(d, ...put(1, g.range(1, 2.2)), 8, 2, 1, 1); if (p) bigProp(d, "forklift", p[0], p[1], 2, 1, 0, LOW, 0); }
  const spots: Spot[] = []; for (let t = 0; t < 50; t++) { const [x, y] = put(g.int(1, 3), g.range(0.1, 3)); spots.push({ x: Math.floor(x), y: Math.floor(y), r: g.int(0, 1) * Q }); } parkCars(d, 3, spots);
  for (let k = 0; k < 30; k++) { const [x, y] = put(3, g.range(0, 3.14)); grassPatch(d, Math.floor(x + g.range(-5, 5)), Math.floor(y + g.range(-5, 5)), g.int(1, 2)); } for (let i = 0; i < d.tall.length; i++) if (d.surf[i] !== S.grass) d.tall[i] = 0;
  for (let t = 0, m = 0; t < 80 && m < 6; t++) { const [x, y] = put(g.int(1, 3), g.range(0.1, 3)), X = Math.floor(x), Y = Math.floor(y); if (d.free(X - 1, Y - 1, 3, 3, false) && !d.lamps.some((l) => (l.x - X) ** 2 + (l.y - Y) ** 2 < 190)) { d.block("floodlight", X, Y, g.int(0, 3) * Q); d.lamps.push({ x: X + 0.5, y: Y + 0.5, c: 2, on: g.chance(0.6), ht: 2.2 }); m++; } }
  firebarrels(d, 2);
  clutter(d, [["rock_a", 4], ["rock_b", 4], ["rubble", 2], ["barrel", 1.5], ["crate", 1.5], ["jersey", 1], ["sandbags", 0.7], ["stump", 0.6], ["handcart", 1]], 240, (s, l) => s !== S.water && !(l && g.chance(0.5))); ferns(d, 40);
}

// ================================================================== tools for indoors
// Indoors every bare WALL cell is drawn as a concrete block, so anything with a model of its own stands on LOW cells.
function shell(d: Draft, floor: number) { d.surf.fill(floor); for (let x = 0; x < d.w; x++) { d.set(x, 0, WALL); d.set(x, d.h - 1, WALL); } for (let y = 0; y < d.h; y++) { d.set(0, y, WALL); d.set(d.w - 1, y, WALL); } }
const hallway = (d: Draft, x: number, y: number, w: number, h: number) => { for (let b = y; b < y + h; b++) for (let a = x; a < x + w; a++) if (d.inb(a, b)) d.lane[d.i(a, b)] = 1; };
/** A room with bare walls and no doors yet. Neighbors share one wall, so a blast can join them. */
function chamber(d: Draft, x: number, y: number, w: number, h: number, floor: number, kind: string, style: number): Building {
  const b: Building = { id: d.buildings.length + 1, x, y, w, h, ht: 2.7, style, open: true, kind }; d.buildings.push(b);
  for (let q = y; q < y + h; q++) for (let p = x; p < x + w; p++) { const i = d.i(p, q), edge = p === x || q === y || p === x + w - 1 || q === y + h - 1; d.room[i] = b.id; d.surf[i] = floor; d.solid[i] = edge ? WALL : OPEN; d.lane[i] = 0; }
  return b;
}
/** An opening n cells wide in a wall, kept clear on both sides. Two wide ones get a door frame. */
function gate(d: Draft, id: number, x: number, y: number, across: boolean, n: number) {
  if (n === 2) return doorAt(d, id, x, y, across);
  for (let k = 0; k < n; k++) for (let q = -2; q <= 2; q++) { const a = across ? x + k : x + q, b = across ? y + q : y + k; if (!d.inb(a, b)) continue; if (!q) d.set(a, b, OPEN); d.keep[d.i(a, b)] = 1; }
}
function ceiling(d: Draft, n: number, gap: number, c: number, on: number) { const g = d.rng; for (let t = 0, m = 0; t < 600 && m < n; t++) { const x = g.int(2, d.w - 3), y = g.int(2, d.h - 3); if (!d.sol(x, y) && !d.lamps.some((l) => (l.x - x - 0.5) ** 2 + (l.y - y - 0.5) ** 2 < gap)) { d.lamps.push({ x: x + 0.5, y: y + 0.5, c, on: g.chance(on), ht: 2.8 }); m++; } } }

// ================================================================== The Picture House
/** A long lobby with three halls down each side. Behind every screen there is a way out to the passage that runs round the back. */
function cinema(d: Draft) {
  const g = d.rng, flip = g.chance(0.5), U = flip ? d.h : d.w, V = flip ? d.w : d.h, box = (u: number, v: number, w: number, h: number): [number, number, number, number] => (flip ? [v, u, h, w] : [u, v, w, h]), back = 5;
  shell(d, S.tile); for (let i = 0; i < d.lane.length; i++) d.lane[i] = 1;
  const lw = g.int(12, 15), l0 = Math.floor((V - lw) / 2) + g.int(-3, 3), l1 = l0 + lw; // the lobby lies between v = l0 and l1
  const seats = g.pick(["chair", "chair", "bench_mall"]), halls: Building[] = [];
  for (const s of [0, 1]) {
    const va = s ? l1 : back + 1, vb = s ? V - back - 2 : l0 - 1, a = back + 1, b = U - back - 2, L = b - a; // walls included
    const c1 = a + Math.round(L * g.range(0.27, 0.4)), c2 = b - Math.round(L * g.range(0.27, 0.4)), cut = [a, c1, c2, b];
    for (let k = 0; k < 3; k++) {
      const x0 = cut[k], w = cut[k + 1] - x0 + 1, h = vb - va + 1, r = chamber(d, ...box(x0, va, w, h), S.wood, "hall", g.pick([1, 5])); halls.push(r);
      const door = (u: number, v: number, n: number) => (flip ? gate(d, r.id, v, u, false, n) : gate(d, r.id, u, v, true, n));
      const front = s ? va : vb, rear = s ? vb : va, dir = s ? 1 : -1; // dir: from the lobby towards the screen
      const wide = g.chance(0.5); door(x0 + 2, front, wide ? 3 : 2); door(x0 + w - (wide ? 5 : 4), front, wide ? 3 : 2);
      // the screen stands clear of the back wall, so there is a way round behind it
      const sv = rear - dir * 4, inset = g.int(3, 4); for (let u = x0 + inset; u < x0 + w - inset; u++) { const [x, y] = box(u, sv, 1, 1); d.set(x, y, WALL); }
      if (g.chance(0.6)) door(x0 + g.int(2, w - 5), rear, 3); else { door(x0 + 2, rear, 2); door(x0 + w - 4, rear, 2); }
      // rows of seats with aisles at the sides and one down the middle
      { const pw = Math.min(8, w - 10), [x, y, pa, pb] = box(x0 + ((w - pw) >> 1), s ? va : vb - 3, pw, 4); if (w > 15 && pw > 4) mass(d, x, y, pa, pb, 2.7, 5, "store"); } // the projection box
      const rows = g.pick([3, 3, 4]), aisle = x0 + (w >> 1) + g.int(-2, 1); for (let v = front + dir * 6; dir * (sv - dir * 5 - v) >= 0; v += dir * rows) for (let u = x0 + 3; u < x0 + w - 3; u++) { if (Math.abs(u - aisle) <= 1 || g.chance(0.05)) continue; const [x, y] = box(u, v, 1, 1); d.block(seats, x, y, flip ? (dir > 0 ? -Q : Q) : dir > 0 ? 0 : Math.PI, g.int(0, 3), LOW, seats === "chair" ? 1.5 : 1); }
      for (let q = 0; q < 2; q++) { const [x, y] = box(x0 + (q ? w - 2 : 1), sv - dir * 2, 1, 1); d.block("banner", x, y, 0, 0, LOW, 0.8); }
    }
  }
  // the lobby: a long sweet counter, ticket boxes and two rooms that stay shut
  const lm = (l0 + l1) >> 1, bar = g.int(7, 10), bu = Math.floor(U * g.range(0.42, 0.58)) - (bar >> 1);
  for (let k = 0; k < bar; k++) for (let e = 0; e < 3; e++) { if (e === 1 && k > 0 && k < bar - 1) { const [x, y] = box(bu + k, lm - 1 + e, 1, 1); d.set(x, y, LOW); if (k % 2) d.prop(k % 4 === 1 ? "vending" : "stove", x + 0.5, y + 0.5, 0); continue; } const [x, y] = box(bu + k, lm - 1 + e, 1, 1); d.block("counter", x, y, (flip ? Q : 0) + (e ? Math.PI : 0), g.int(0, 3)); }
  for (const f of g.shuffle([0.13, 0.27, 0.73, 0.87]).slice(0, 3)) { const w = g.int(5, 6), h = g.int(4, 5), [x, y] = box(Math.round(U * f), lm, 0, 0), p = seat(d, x, y, 4, w, h, 2, false); if (p) lockup(d, p[0], p[1], w, h, 5, "store"); }
  for (const f of g.shuffle([0.2, 0.33, 0.67, 0.8])) { const [x, y] = box(Math.round(U * f), lm, 0, 0), p = seat(d, x, y, 4, 2, 2, 2, false); if (p) bigProp(d, "kiosk", p[0], p[1], 2, 2, g.int(0, 3) * Q, LOW, 1, 0, false); }
  ceiling(d, 22, 95, 2, 0.35); for (const r of halls) if (g.chance(0.6)) d.lamps.push({ x: r.x + r.w / 2, y: r.y + r.h / 2, c: 3, on: true, ht: 2.8 });
  clutter(d, [["bench_mall", 3], ["plant_pot", 4], ["bin", 3], ["vending", 1.5], ["crate", 1.5], ["trashbags", 2], ["rubble", 1], ["sandbags", 1]], 230, (_, l) => l === 1);
}

// ================================================================== Parking Level 3
/** One low floor from wall to wall: rows of pillars and bays with drive aisles between them, walled ramps, and stair cores. */
function garage(d: Draft) {
  const g = d.rng, flip = g.chance(0.5), U = flip ? d.h : d.w, V = flip ? d.w : d.h, box = (u: number, v: number, w: number, h: number): [number, number, number, number] => (flip ? [v, u, h, w] : [u, v, w, h]);
  shell(d, S.asphalt); d.lane.fill(1);
  const n = Math.max(3, Math.floor((V - 2 - 5) / 17)), deep = V - 2 - 6 * (n + 1) >= 12 * n ? 12 : 11, aisle = Math.floor((V - 2 - n * deep) / (n + 1)), rest = V - 2 - n * deep - aisle * (n + 1), mir = g.chance(0.5), e0 = mir ? 6 : 13, e1 = mir ? 13 : 6, pitch = g.int(7, 8), spots: Spot[] = [];
  const order = g.shuffle(Array.from({ length: n * 3 }, (_, k) => k)), job = new Map<number, string>(); // each strip has three parts
  order.forEach((k, j) => job.set(k, j < 2 ? "ramp" : j < 3 + n ? "core" : j < 5 + n ? "shut" : "bays")); // two ramps, a few stair cores, two plant rooms
  let v0 = 1 + aisle + g.int(0, Math.max(0, rest));
  for (let s = 0; s < n; s++) {
    const L = U - e0 - e1 - 2, c1 = e0 + 1 + Math.floor(L * g.range(0.3, 0.36)), c2 = e0 + 1 + Math.floor(L * g.range(0.64, 0.7)), cut = [e0 + 1, c1, c2, U - e1 - 1];
    d.rectSurf(...box(e0 + 1, v0, L, deep), S.concrete);
    for (let k = 0; k < 3; k++) {
      const a = cut[k] + (k ? 1 : 0), w = cut[k + 1] - a - (k < 2 ? 1 : 0), what = job.get(s * 3 + k)!, vm = v0 + (deep >> 1);
      if (what === "ramp") { // two lanes between solid walls, with a low divider: a way through, but a tight one
        for (let u = a + 1; u < a + w - 1; u++) for (const o of [0, 1, deep - 2, deep - 1]) { const [x, y] = box(u, v0 + o, 1, 1); d.set(x, y, WALL); }
        d.rectSurf(...box(a + 1, v0 + 2, w - 2, deep - 4), S.paving); for (let u = a + 3; u < a + w - 3; u++) if ((u - a) % 7 !== 0) { const [x, y] = box(u, vm, 1, 1); d.block("jersey", x, y, flip ? Q : 0); }
        for (const u of [a, a + w - 1]) for (const o of [1, deep - 2]) { const [x, y] = box(u, v0 + o, 1, 1); d.block("bollard", x, y); } continue;
      }
      if (what === "core") { // stairs, lifts, the pay office
        const cw = Math.min(w - 2, g.int(9, 12)), o = a + g.int(1, Math.max(1, w - cw - 1)), b = enterable(d, ...box(o, v0 + 1, cw, deep - 2), S.tile, "work", 5, 3); furnish(d, b, ["locker", "vending", "desk", "bin", "crate", "shelf"], 0.3); bays(o + cw + 1, a + w, vm); bays(a, o - 1, vm); continue;
      }
      if (what === "shut") { const w1 = g.int(5, 6), h1 = g.int(4, 5), o = a + g.int(1, 3), [x, y] = box(o, v0 + 2, 1, 1); lockup(d, x, y, w1, h1, 5, "store"); bays(o + (flip ? h1 : w1) + 2, a + w, vm); continue; }
      bays(a, a + w, vm);
    }
    v0 += deep + aisle;
  }
  // plant rooms, stores and the guard's room along one end wall
  for (let v = g.int(0, 4); v < V - 9; ) {
    const l = Math.min(V - v, g.int(7, 11)), u = mir ? U - 7 : 0, q = g.f();
    if (q < 0.42) { const r = chamber(d, ...box(u, v, 7, l), S.concrete, "work", 5); const [x, y] = box(mir ? u : 6, v + g.int(1, l - 4), 1, 1); gate(d, r.id, x, y, flip, g.int(2, 3)); furnish(d, r, ["locker", "crate", "shelf", "desk", "barrel"], 0.4); v += l - 1; }
    else if (q < 0.85) { mass(d, ...box(u, v, 7, Math.min(l, 8)), 2.7, 5, "store"); v += Math.min(l, 8) - (g.chance(0.5) ? 1 : 0); }
    else v += g.int(4, 6);
  }
  // bays: pillars down the spine with a low wall between some of them, and room for a car on either side
  function bays(a: number, b: number, vm: number) {
    if (b - a < 3) return;
    for (let u = a + 1; u < b; u++) { const k = (u - a - 1) % pitch, [x, y] = box(u, vm, 1, 1); if (k < 2 && u - k + 1 < b) { const [p, q, w, h] = box(u, vm, 1, 2); for (let c = 0; c < w * h; c++) if (d.free(p + (w > 1 ? c : 0), q + (h > 1 ? c : 0), 1, 1, false)) d.set(p + (w > 1 ? c : 0), q + (h > 1 ? c : 0), WALL); if (!k) for (const o of [-5, 5]) { const [m, l] = box(u, vm + o, 1, 1); if (d.free(m, l, 1, 1, false)) d.set(m, l, WALL); } } else if (((u - a - 1 - k) / pitch) % 4 !== 3 && k !== 2 && k !== pitch - 1) { d.block("jersey", x, y, flip ? Q : 0); if (deep > 11) d.block("jersey", ...(box(u, vm + 1, 1, 1).slice(0, 2) as P), flip ? Q : 0); } }
    for (let u = a + 2; u < b - 1; u += 3) for (const o of [-3, 4]) { const [x, y] = box(u, vm + o, 0, 0); spots.push({ x, y, r: flip ? 0 : Q }); }
  }
  // along the outer walls, nose in
  for (let u = e0 - 1; u < U - e1; u += 3) for (const v of [3, V - 3]) { const [x, y] = box(u, v, 0, 0); if (aisle > 5) spots.push({ x, y, r: flip ? 0 : Q }); }
  for (let u = e0 + 2; u < U - e1; u += pitch) for (const v of [1, V - 3]) { const [x, y, w, h] = box(u, v, 1, 2); d.rectSolid(x, y, w, h, WALL); } // piers on the outer walls
  parkCars(d, 18, spots);
  // the rest stood here too long: flat batteries, no alarm. Never close to one that works
  let dead = 0; for (const q of spots) { const across = Math.abs(dcos(q.r)) > 0.7, w = across ? 4 : 2, h = across ? 2 : 4, x = Math.floor(q.x - w / 2), y = Math.floor(q.y - h / 2); if (dead > 25 || !d.free(x, y, w, h, false) || d.hazards.some((z) => (z.x - q.x) ** 2 + (z.y - q.y) ** 2 < 26)) continue; d.rectSolid(x, y, w, h, LOW); d.prop(g.pick(["car_a", "car_b", "car_c"]), x + w / 2, y + h / 2, q.r + (g.chance(0.5) ? Math.PI : 0)); dead++; }
  for (let t = 0, m = 0; t < 60 && m < 2; t++) { const [x, y] = box(g.int(6, U - 6), g.pick([4, V - 5]), 0, 0), p = seat(d, x, y, 3, 2, 1, 1, false); if (p) { bigProp(d, "forklift", p[0], p[1], 2, 1, 0, LOW, 0, 0, false); m += 2; } }
  ceiling(d, 26, 90, 2, 0.5); firebarrels(d, 2);
  clutter(d, [["bollard", 2], ["jersey", 3], ["trashbags", 2], ["bin", 1.5], ["crate", 1.5], ["barrel", 1.5], ["rubble", 1.5], ["pallet_goods", 1], ["sandbags", 1]], 300, (s) => s === S.concrete || g.chance(0.3));
}

// ================================================================== City Museum
/** Rooms that lead into each other all the way round, wound about a court with a glass house in it. */
function museum(d: Draft) {
  const g = d.rng, turn = g.chance(0.5); shell(d, S.tile);
  const W = d.w - 1, H = d.h - 1, x1 = Math.round(d.w * g.range(0.27, 0.33)), x2 = Math.round(d.w * g.range(0.67, 0.73)), y1 = Math.round(d.h * g.range(0.27, 0.33)), y2 = Math.round(d.h * g.range(0.67, 0.73));
  // four wings laid like the arms of a windmill, each cut into two or three rooms
  type Room = { x: number; y: number; w: number; h: number; id: number; wing: number }; const ring: Room[] = [];
  const wings: [number, number, number, number, boolean, boolean][] = turn // corner to corner, runs across, runs backwards
    ? [[0, 0, x2, y1, true, false], [x2, 0, W, y2, false, false], [x1, y2, W, H, true, true], [0, y1, x1, H, false, true]]
    : [[x1, 0, W, y1, true, false], [x2, y1, W, H, false, false], [0, y2, x2, H, true, true], [0, 0, x1, y2, false, true]];
  wings.forEach(([a, b, c, e, across, rev], wing) => { const L = across ? c - a : e - b, n = L > 44 && g.chance(0.6) ? 3 : 2, cut = [0]; for (let k = 1; k < n; k++) cut.push(Math.round((L * (k + g.range(-0.14, 0.14))) / n)); cut.push(L); const part = cut.slice(1).map((q, k): Room => (across ? { x: a + cut[k], y: b, w: q - cut[k] + 1, h: e - b + 1, id: 0, wing } : { x: a, y: b + cut[k], w: c - a + 1, h: q - cut[k] + 1, id: 0, wing })); ring.push(...(rev ? part.reverse() : part)); });
  // every other room is a plain hall, the rest are fitted out with floors and dressed walls
  const odd = g.int(0, 1), wall = (r: Room) => { for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) if (x === r.x || y === r.y || x === r.x + r.w - 1 || y === r.y + r.h - 1) d.set(x, y, WALL); };
  for (const r of ring) { wall(r); hallway(d, r.x + 1, r.y + 1, r.w - 2, r.h - 2); } ring.forEach((r, k) => { if (k % 2 === odd) r.id = chamber(d, r.x, r.y, r.w, r.h, g.chance(0.6) ? S.wood : S.paving, "gallery", g.pick([1, 5, 0])).id; });
  // wide openings from each room to the next, wherever they share a wall
  const join = (p: Room, q: Room, n: number) => {
    const ax = Math.max(p.x, q.x), bx = Math.min(p.x + p.w, q.x + q.w) - 1, ay = Math.max(p.y, q.y), by = Math.min(p.y + p.h, q.y + q.h) - 1, id = p.id || q.id;
    if (bx - ax > by - ay) gate(d, id, g.int(ax + 2, Math.max(ax + 2, bx - n - 1)), by, true, n); else gate(d, id, bx, g.int(ay + 2, Math.max(ay + 2, by - n - 1)), false, n);
  };
  ring.forEach((r, k) => join(r, ring[(k + 1) % ring.length], g.int(3, 5)));
  // the court: glass house in the middle, pillars around it, store rooms in its corners
  const court: Room = { x: x1, y: y1, w: x2 - x1 + 1, h: y2 - y1 + 1, id: 0, wing: -1 }, mx = (x1 + x2) >> 1, my = (y1 + y2) >> 1; d.rectSurf(x1 + 1, y1 + 1, x2 - x1 - 1, y2 - y1 - 1, S.paving); hallway(d, x1 + 1, y1 + 1, x2 - x1 - 1, y2 - y1 - 1);
  for (let w = 0; w < 4; w++) { const near = ring.filter((r) => r.wing === w && (w % 2 ? Math.min(r.y + r.h, y2) - Math.max(r.y, y1) : Math.min(r.x + r.w, x2) - Math.max(r.x, x1)) > 10); if (near.length) join(court, g.pick(near), 4); }
  for (let y = my - 6; y <= my + 6; y++) for (let x = mx - 6; x <= mx + 6; x++) if ((x + 0.5 - mx) ** 2 + (y + 0.5 - my) ** 2 < 42) d.paint(x, y, S.grass);
  d.rectSolid(mx - 3, my - 3, 7, 6, LOW); d.prop("depot_greenhouse", mx + 0.5, my);
  { const rx = (x2 - x1) * 0.36, ry = (y2 - y1) * 0.36; for (let k = 0; k < 8; k++) { const a = ((k + 0.5) / 8) * TAU, x = Math.floor(mx + 0.5 + dcos(a) * rx), y = Math.floor(my + 0.5 + dsin(a) * ry); if (d.free(x, y, 1, 1, false)) d.set(x, y, WALL); } }
  for (const [a, b] of g.shuffle([[0, 0], [1, 0], [0, 1], [1, 1]] as P[]).slice(0, g.int(3, 4))) { const w = g.int(5, 7), h = g.int(4, 5), x = a ? x2 - w : x1 + 1, y = b ? y2 - h - 3 : y1 + 1; if (d.free(x, y, w, h + 2, false)) lockup(d, x, y, w, h, 5, "store"); }
  const bare = (x: number, y: number, w: number, h: number) => { for (let b = y; b < y + h; b++) for (let a = x; a < x + w; a++) if (d.sol(a, b) || d.keep[d.i(a, b)]) return false; return true; }; // like d.free, but rooms count too
  // what is on show. A case is glass with something small inside
  const small = ["trophy", "bell_hand", "plant_pot", "mannequin", "bell_musicbox"], show = (k: string, x: number, y: number) => {
    if (k === "case") { if (!bare(x - 1, y - 1, 4, 4)) return; d.rectSolid(x, y, 2, 2, LOW); d.prop("skylight", x + 1, y + 1, 0, 1.35); d.prop(g.pick(small), x + 1, y + 1, g.f() * TAU, 0.55); }
    else if (k === "statue") { if (bare(x - 1, y - 1, 4, 4)) { d.rectSolid(x, y, 2, 2, LOW); d.prop(k, x + 1, y + 1, g.int(0, 3) * Q); } } else if (k === "rock_a") { if (bare(x - 1, y - 1, 4, 4)) { d.rectSolid(x, y, 2, 2, LOW); d.prop(k, x + 1, y + 1, g.f() * TAU, 1.7); } }
    else if (bare(x - 1, y - 1, 3, 3)) d.block(k, x, y, g.int(0, 3) * Q, g.int(0, 3), LOW);
  };
  const themes = g.shuffle([["statue", "statue", "bench_mall"], ["case", "case", "mannequin"], ["deadtree", "rock_a", "bush"], ["case", "trophy", "case"], ["bookshelf", "case", "desk"], ["mannequin", "statue", "case"], ["case", "case", "plant_pot"]]); let trains = 0; const spots: Spot[] = [];
  ring.forEach((r, k) => {
    const cx = r.x + (r.w >> 1), cy = r.y + (r.h >> 1), v = r.h > r.w;
    if (!trains && !r.id && Math.max(r.w, r.h) >= 20) { const L = 12, x = v ? cx - 1 : cx - (L >> 1), y = v ? cy - (L >> 1) : cy - 1; if (d.free(x - 2, y - 2, (v ? 3 : L) + 4, (v ? L : 3) + 4, false)) { d.rectSolid(x, y, v ? 3 : L, v ? L : 3, LOW); d.prop("wagon", x + (v ? 1.5 : 6), y + (v ? 6 : 1.5), v ? Q : 0, 1, g.int(0, 3)); trains++; } } // the transport hall
    else if (!r.id && r.w > 12 && r.h > 12 && spots.length < 2) spots.push({ x: cx, y: cy, r: g.int(0, 1) * Q }); if (spots.length) parkCars(d, 1, [spots[spots.length - 1]]);
    if (r.id) for (const [e, f] of g.shuffle([[0, 0], [1, 0], [0, 1], [1, 1]] as P[]).slice(0, 2)) { // a strong room in a corner or two
      const w = g.int(5, 6), h = 5, x = e ? r.x + r.w - w : r.x, y = f ? r.y + r.h - h : r.y; let ok = g.chance(0.8); for (let q = y - 1; q <= y + h && ok; q++) for (let p = x - 1; p <= x + w; p++) if (d.inb(p, q) && d.keep[d.i(p, q)]) ok = false; if (ok) mass(d, x, y, w, h, 2.7, 5, "store"); }
    if (r.id ? g.chance(0.9) : g.chance(0.3)) { // a free-standing wall to hang pictures on, now and then two
      const L = Math.floor((v ? r.h : r.w) * g.range(0.35, 0.5)), o = (v ? cy : cx) - (L >> 1); for (const e of (v ? r.w : r.h) > 17 ? [-3, 3] : [0]) if (v ? bare(cx + e - 1, o - 1, 3, L + 2) : bare(o - 1, cy + e - 1, L + 2, 3)) d.rectSolid(v ? cx + e : o, v ? o : cy + e, v ? 1 : L, v ? L : 1, WALL); }
    const th = themes[k % themes.length], sx = 5, ox = r.x + 3 + (((r.w - 6) % sx) >> 1), oy = r.y + 3 + (((r.h - 6) % sx) >> 1); for (let y = oy; y < r.y + r.h - 4; y += sx) for (let x = ox; x < r.x + r.w - 4; x += sx) if (g.chance(0.95)) show(g.pick(th), x, y);
  });
  for (const b of d.buildings) if (b.open) furnish(d, b, ["bookshelf", "bench_mall", "shelf", "plant_pot"], 0.14);
  ceiling(d, 26, 90, 2, 0.6);
  clutter(d, [["bench_mall", 4], ["plant_pot", 3], ["bollard", 3], ["bin", 1], ["crate", 1], ["rubble", 1.5], ["sandbags", 1]], 220, (_, l) => l === 1);
}

// ================================================================== The Grand Hotel
/** Two long corridors side by side with rooms off both, a lobby across one end, the dining room across the other, and the ballroom between them. */
function hotel(d: Draft) {
  const g = d.rng, flip = g.chance(0.5), U = flip ? d.h : d.w, V = flip ? d.w : d.h, box = (u: number, v: number, w: number, h: number): [number, number, number, number] => (flip ? [v, u, h, w] : [u, v, w, h]), door = (id: number, u: number, v: number, along: boolean, n = 2) => { const [x, y] = box(u, v, 1, 1); gate(d, id, x, y, flip ? !along : along, n); };
  shell(d, S.tile); d.lane.fill(1);
  const front = g.int(11, 14), dine = g.int(10, 12), mir = g.chance(0.5), a = mir ? dine : front, b = U - 1 - (mir ? front : dine), hall = 5; // the rooms lie between u = a and b
  const big = V > 74 ? 1 : 0, out = g.int(9, 10) + big, inn = g.int(8, 9) + big, c1 = out + 1, c2 = V - out - 1 - hall; // corridors start at v = c1 and c2
  const link = a + Math.round((b - a) * g.range(0.4, 0.6)); // the short passage that joins them in the middle
  d.rectSurf(...box(a, c1, b - a + 1, hall), S.wood); d.rectSurf(...box(a, c2, b - a + 1, hall), S.wood);
  const m0 = c1 + hall + inn - 1, m1 = c2 - inn; // the middle lies between these walls
  const row = (v: number, h: number, wall: number, rear: number | null) => {
    const list: { b: Building; u: number; w: number }[] = [];
    for (const [s, e] of rear === null ? [[a, b]] : [[a, link - 3], [link + 3, b]]) {
      let u = s; const mine: typeof list = [];
      while (u < e - 4) {
        let w = g.int(6, 8); if (e - u - w < 6) w = e - u; if (w > 11) w >>= 1; const last = mine[mine.length - 1];
        if (w < 8 && g.chance(0.3) && last && last.b.open) { const r = mass(d, ...box(u, v, w + 1, h), 2.7, 1, "store"); mine.push({ b: r, u, w }); u += w; continue; } // nobody has the key to this one
        const r = chamber(d, ...box(u, v, w + 1, h), S.wood, "home", g.pick([0, 1, 1])); mine.push({ b: r, u, w }); u += w;
      }
      list.push(...mine);
      // doors: one to the corridor, some to the room next door, some out the back
      const other = wall === v ? v + h - 1 : v; mine.forEach((q, k) => {
        if (!q.b.open) return; const o = q.u + g.int(1, q.w - 2);
        door(q.b.id, o, wall, true); const n = mine[k + 1]; if (n && n.b.open && (k % 2 === 0 || g.chance(0.3))) door(n.b.id, n.u, (wall === v ? v + h - 5 : v + 3) + g.int(-1, 0), false);
        if (rear !== null && g.chance(0.45)) door(q.b.id, q.u + g.int(1, q.w - 2), other, true);
      });
    }
    return list;
  };
  const rooms = [...row(0, out + 1, out, null), ...row(V - out - 1, out + 1, V - out - 1, null), ...row(c1 + hall, inn, c1 + hall, m0), ...row(m1, inn, m1 + inn - 1, m1)];
  // a bathroom behind a thin wall in the deeper ones
  for (const { b: r } of rooms) { if (!r.open) continue; const v0 = flip ? r.x : r.y, dv = flip ? r.w : r.h, u0 = flip ? r.y : r.x, du = flip ? r.h : r.w; if (dv < 10 || g.chance(0.35)) continue; const v = v0 === 0 ? 3 : V - 4; let ok = true; for (let u = u0 + 1; u < u0 + du - 1; u++) for (const o of [-1, 0, 1]) { const [x, y] = box(u, v + o, 1, 1); if (!o && d.keep[d.i(x, y)]) ok = false; } if (!ok) continue; for (let u = u0 + 1; u < u0 + du - 1; u++) { const [x, y] = box(u, v, 1, 1); d.set(x, y, WALL); } door(r.id, u0 + g.int(1, du - 3), v, true); const [x, y] = box(u0 + (g.chance(0.5) ? 1 : du - 2), v0 === 0 ? 1 : V - 2, 1, 1); if (!d.keep[d.i(x, y)]) d.block("bathtub", x, y, flip ? 0 : Q); }
  for (const { b: r } of rooms) if (r.open) furnish(d, r, ["bed", "bed", "wardrobe", "tv", "desk", "chair", "sofa", "table"], 0.42);
  // the middle: a ballroom on one side of the passage, a winter garden on the other
  const ball = g.chance(0.5), mh = m1 - m0 - 1; for (const [k, s, e] of [[0, a, link - 3], [1, link + 3, b]] as const) {
    const dance = (k === 0) === ball; for (let v = m0 + 1; v < m1; v++) for (const u of [s, e]) { const [x, y] = box(u, v, 1, 1); d.set(x, y, WALL); }
    const o = Math.max(3, Math.min(4, mh - 4)), mv = m0 + 1 + ((mh - o) >> 1); door(0, s, mv, false, o); door(0, e, mv, false, o);
    d.rectSurf(...box(s + 1, m0 + 1, e - s - 1, mh), dance ? S.wood : S.grass); const [cx, cy] = box((s + e) >> 1, (m0 + m1) >> 1, 0, 0);
    if (dance) { for (let u = s + 4; u < e - 3; u += 5) for (const v of mh > 11 ? [m0 + 3, m1 - 3] : []) { const [x, y] = box(u, v, 1, 1); if (d.free(x, y, 1, 1, false)) d.set(x, y, WALL); } }
    else { if (mh > 10) { d.rectSolid(cx - 2, cy - 2, 5, 5, LOW); d.prop("fountain", cx + 0.5, cy + 0.5); } for (let u = s + 4; u < e - 4; u += 4) for (const q of [m0 + 2, m1 - 5]) for (let c = 0; c < 4; c++) { const [x, y] = box(u, q + c, 1, 1); if (mh > 12 && d.free(x, y, 1, 1, false)) d.block("hedge", x, y); } for (let t = 0; t < 26; t++) { const [x, y] = box(g.int(s + 2, e - 2), g.int(m0 + 2, m1 - 2), 1, 1); if (d.free(x - 1, y - 1, 3, 3, false)) d.block(g.pick(["planter", "bush", "hedge", "plant_pot", "bench"]), x, y, g.int(0, 3) * Q); } }
  }
  // lobby desk and pillars, tables in the dining room
  const lu = mir ? b + 1 : 1, ld = front - 1, du = mir ? 1 : b + 1, dd = dine - 1; { const at = Math.floor(V / 2), n = g.int(7, 10), u = mir ? lu + ld - 5 : lu + 4; for (let k = 0; k < n; k++) { const [x, y] = box(u, at - (n >> 1) + k, 1, 1); d.block("counter", x, y, flip ? 0 : Q, g.int(0, 3)); }
    for (const f of [0.14, 0.27, 0.73, 0.86]) { const [x, y] = box(lu + (ld >> 1), Math.round(V * f), 1, 1); if (d.free(x - 1, y - 1, 3, 3, false)) d.set(x, y, WALL); } }
  for (let v = 4; v < V - 4; v += 4) for (const o of [2, dd - 4]) { const [x, y] = box(du + o + 1, v + g.int(0, 1), 1, 1); if (g.chance(0.72) && d.free(x - 1, y - 1, 3, 3, false)) d.block("cafe_table", x, y, g.int(0, 3) * Q); }
  for (const u0 of [lu + (ld >> 1), du + (dd >> 1)]) { const w = g.int(5, 6), h = g.int(4, 5), [x, y] = box(u0, g.pick([5, V - 6]), 0, 0), p = seat(d, x, y, 3, w, h, 2, false); if (p) lockup(d, p[0], p[1], w, h, 5, "store"); }
  ceiling(d, 28, 80, 0, 0.5);
  clutter(d, [["plant_pot", 4], ["bench_mall", 2], ["sofa", 1.5], ["bin", 1.5], ["handcart", 2], ["crate", 1], ["trashbags", 1.5], ["rubble", 1], ["sandbags", 0.7]], 230, (_, l) => l === 1);
}

export const PLANS: Record<string, (d: Draft) => void> = { lake, sawmill, fairground, quarry, cinema, garage, museum, hotel };
