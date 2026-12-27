/** More street plans: the docks and the railway. Each draws on a Draft like the ones in places.ts. */
import { dcos, dsin, TAU } from "../dmath";
import { fillLots, firebarrels, grassPatch, parkCars, Q, WORK } from "./places";
import { clutter, doorAt, Draft, enterable, furnish, lockup, LOW, mass, OPEN, rim, S, VOID, WALL, type Building } from "./zone";

type Spot = { x: number; y: number; r: number };
const STORE = ["crate", "pallet_goods", "barrel", "locker", "shelf", "spool"];
const DOCK: [string, number][] = [["pallet", 3], ["pallet_goods", 3], ["spool", 2], ["barrel", 2], ["crate", 3], ["jersey", 2], ["sandbags", 1], ["bollard", 1], ["rubble", 1]];
const TRACK: [string, number][] = [["sleepers", 1.5], ["barrel", 2], ["crate", 3], ["handcart", 2], ["jersey", 1], ["spool", 1], ["rubble", 2], ["sandbags", 1], ["pallet_goods", 1]];

/** Left becomes right on every other ride, so a street learned one way still has to be read. */
const turn = (f: (d: Draft) => void) => (d: Draft) => {
  const flip = d.rng.chance(0.5); f(d); if (!flip) return;
  const { w, h } = d, m = (x: number) => w - x;
  for (const a of [d.solid, d.surf, d.room, d.tall, d.lane, d.keep]) for (let y = 0; y < h; y++) a.subarray(y * w, y * w + w).reverse();
  for (const b of d.buildings) b.x = w - b.x - b.w;
  for (const p of d.props) { p.x = m(p.x); if (p.k !== "doorway") p.r = -p.r; }
  for (const l of d.lamps) l.x = m(l.x);
  for (const z of d.hazards) { z.x = m(z.x); z.r = z.k === "gas" ? Math.PI - z.r : -z.r; }
};
/** Open water, or the drop into a dock: seen and shot across, never walked. */
function drop(d: Draft, x: number, y: number, w: number, h: number, surf: number = S.water) { d.rectSurf(x, y, w, h, surf); d.rectSolid(x, y, w, h, VOID); }
/** A floor you can walk, whatever was there. */
function deck(d: Draft, x: number, y: number, w: number, h: number, surf: number, lane = 0) { d.rectSurf(x, y, w, h, surf); d.rectSolid(x, y, w, h, OPEN); for (let b = y; b < y + h; b++) for (let a = x; a < x + w; a++) if (d.inb(a, b)) d.lane[d.i(a, b)] = lane; }
/** Railings stand on the drop itself, beside every floor cell that meets it. */
function railings(d: Draft, x0: number, y0: number, x1: number, y1: number) {
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    if (d.sol(x, y) !== VOID) continue;
    if (d.sol(x, y - 1) === OPEN) d.prop("fence", x + 0.5, y + 0.12, 0); else if (d.sol(x, y + 1) === OPEN) d.prop("fence", x + 0.5, y + 0.88, 0);
    if (d.sol(x - 1, y) === OPEN) d.prop("fence", x + 0.12, y + 0.5, Q); else if (d.sol(x + 1, y) === OPEN) d.prop("fence", x + 0.88, y + 0.5, Q);
  }
}
/** A building with its ways in where the plan wants them. post: no walls, only a post every few cells. */
function hall(d: Draft, x: number, y: number, w: number, h: number, floor: number, kind: string, style: number, post = 0): Building {
  const b: Building = { id: d.buildings.length + 1, x, y, w, h, ht: 3.4, style, open: true, kind }; d.buildings.push(b);
  const at = (o: number, n: number) => !post || o === 0 || o === n - 1 || (o % post === 0 && n - 1 - o >= post - 1);
  for (let q = y; q < y + h; q++) for (let p = x; p < x + w; p++) {
    const i = d.i(p, q); d.room[i] = b.id; d.surf[i] = floor; d.solid[i] = OPEN;
    const v = p === x || p === x + w - 1, u = q === y || q === y + h - 1;
    if ((v && at(q - y, h) && (!post || u || at(q - y, h))) || (u && at(p - x, w))) d.solid[i] = WALL;
  }
  return b;
}
/** A gap n cells wide in a wall, kept clear on both sides. */
function gate(d: Draft, x: number, y: number, n: number, across: boolean) {
  for (let k = 0; k < n; k++) for (let q = -2; q <= 2; q++) { const a = across ? x + k : x + q, b = across ? y + q : y + k; if (!d.inb(a, b)) continue; if (!q) d.set(a, b, OPEN); d.keep[d.i(a, b)] = 1; }
}
/** Something big and low or tall at an exact place, if there is room. Works indoors too. */
function stand(d: Draft, k: string, x: number, y: number, w: number, h: number, r: number, solid = LOW, v = 0): boolean {
  for (let b = y; b < y + h; b++) for (let a = x; a < x + w; a++) if (!d.inb(a, b) || d.solid[d.i(a, b)] || d.keep[d.i(a, b)]) return false;
  d.rectSolid(x, y, w, h, solid); d.prop(k, x + w / 2, y + h / 2, r, 1, v); return true;
}
/** Lamps on open ground, well apart. */
function lamps(d: Draft, k: string, n: number, apart: number, c: number, ht: number, on = 0.85) {
  const g = d.rng;
  for (let t = 0, m = 0; t < 900 && m < n; t++) { const x = g.int(2, d.w - 3), y = g.int(2, d.h - 3); if (!d.free(x - 1, y - 1, 3, 3) || d.lamps.some((l) => (l.x - x) ** 2 + (l.y - y) ** 2 < apart * apart)) continue; d.block(k, x, y, g.int(0, 3) * Q); d.lamps.push({ x: x + 0.5, y: y + 0.5, c, on: g.chance(on), ht }); m++; }
}
/** Lamps hung in a building, down its middle. */
function inside(d: Draft, b: Building, step: number, on: number, c = 2) { const g = d.rng, wide = b.w >= b.h; for (let o = step >> 1; o < (wide ? b.w : b.h) - 1; o += step) d.lamps.push({ x: wide ? b.x + o + 0.5 : b.x + b.w / 2, y: wide ? b.y + b.h / 2 : b.y + o + 0.5, c, on: g.chance(on), ht: 2.8 }); }
/** One small shut building somewhere in a rectangle. */
function shut(d: Draft, n: number, x0: number, y0: number, x1: number, y1: number, style = 5) {
  const g = d.rng; let made = 0;
  for (let t = 0; t < 300 && made < n; t++) { const w = g.int(5, 7), h = g.int(4, 6); if (x1 - w <= x0 || y1 - h <= y0) continue; const x = g.int(x0, x1 - w), y = g.int(y0, y1 - h); if (!d.free(x - 1, y - 2, w + 2, h + 5)) continue; lockup(d, x, y, w, h, style, "lockup"); made++; }
  return made;
}
/** Sheds you can walk through and stores you can't, wherever a rectangle has room for them. */
function works(d: Draft, tries: number, x0: number, y0: number, x1: number, y1: number, min: number, max: number, open: number, styles: number[], floor: number, pad = 2) {
  const g = d.rng;
  for (let t = 0; t < tries; t++) {
    const w = g.int(min, max), h = g.int(Math.max(4, min - 2), Math.max(5, max - 3)); if (x1 - w < x0 || y1 - h < y0) continue;
    const x = g.int(x0, x1 - w), y = g.int(y0, y1 - h); if (!d.free(x - pad, y - pad, w + pad * 2, h + pad * 2)) continue;
    if (w >= 7 && h >= 6 && g.chance(open)) furnish(d, enterable(d, x, y, w, h, floor, "work", g.pick(styles), g.int(2, 3)), floor === S.concrete ? STORE : WORK, 0.4); else mass(d, x, y, w, h, g.range(2.7, 5.6), g.pick(styles));
  }
}
/** Rails for looks only, in any direction. */
function track(d: Draft, x0: number, y0: number, x1: number, y1: number) { const L = Math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2), n = Math.floor(L / 4), up = Math.abs(x1 - x0) < 0.01, a = up ? Q : 0; for (let k = 0; k < n; k++) { const t = (k * 4 + 2) / L; d.prop("rail", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, a); } }
/** A track with trams on it: three clear rows from edge to edge. */
function tram(d: Draft, y: number) {
  const g = d.rng; for (let x = 0; x < d.w; x++) for (let k = -1; k <= 1; k++) d.lane[d.i(x, y + k)] = 2;
  for (let x = 2; x <= d.w; x += 4) d.prop("rail", x, y + 0.5, 0);
  d.rails.push({ y: y + 0.5, first: g.range(14, 34), every: g.range(26, 38), dir: g.chance(0.5) ? 1 : -1, live: true });
}
/** After the edge has been closed: trams still have to get in and out. */
function mouths(d: Draft) { for (const r of d.rails) for (const x of [0, d.w - 1]) for (let k = -1; k <= 1; k++) d.set(x, Math.floor(r.y) + k, OPEN); }
const road = (d: Draft, x: number, y: number, w: number, h: number) => { for (let b = y; b < y + h; b++) for (let a = x; a < x + w; a++) if (d.inb(a, b) && !d.solid[d.i(a, b)]) { d.surf[d.i(a, b)] = S.asphalt; d.lane[d.i(a, b)] = 1; } };

// ================================================================== Fish Market: back street, open sheds, quay, and basins with piers between them
function fishmarket(d: Draft) {
  const g = d.rng, W = d.w, H = d.h, sea = g.int(4, 6), depth = Math.floor(W * g.range(0.19, 0.24)), pont = W - sea - 4, quay = pont - depth; // basins run from quay to pont
  drop(d, W - sea, 0, sea, H);
  // two or three basins, a pier between each pair, and a pontoon along their mouths
  const n = H > 68 && g.chance(0.6) ? 3 : 2, pier = g.int(7, 9), bh = Math.floor((H - 12 - pier * (n - 1)) / n);
  deck(d, pont, 1, 4, H - 2, S.wood);
  for (let k = 0; k < n; k++) {
    const y = 6 + k * (bh + pier), y1 = y + bh - g.int(0, 2); drop(d, quay, y, depth, y1 - y);
    if (k < n - 1) d.rectSurf(quay, y1, depth, pier + 2, S.wood);
    // a barge or two lying at the wall, loaded
    for (let q = 0, x = quay + g.int(2, 4); q < 2 && x < pont - 7; q++) { const by = g.chance(0.5) ? y + 1 : y1 - 4; d.rectSurf(x, by, 6, 3, S.wood); for (let a = 0; a < 6; a++) for (let b = 0; b < 3; b++) if (g.chance(0.45)) d.prop(g.pick(["crate", "barrel", "pallet_goods", "spool"]), x + a + 0.5, by + b + 0.5, g.int(0, 3) * Q, 1, g.int(0, 3)); x += g.int(8, 10); }
  }
  railings(d, quay, 1, pont, H - 1);
  // quay street, and the back street on the far side of the sheds
  const qs = quay - 7, back = g.int(12, 14), bw = 5; road(d, back, 1, bw, H - 2); d.rectSurf(qs, 1, 7, H - 2, S.cobble);
  for (let y = 1; y < H - 1; y++) for (let x = quay - 4; x < quay - 1; x++) d.lane[d.i(x, y)] = 1;
  // open sheds: a roof on posts, stalls in rows, water on the floor
  const sx = back + bw + 1, sw = qs - sx, m = H > 66 ? 4 : 3, gap = 4, sh = Math.floor((H - 6 - gap * (m - 1)) / m), closed = g.int(0, m - 1);
  for (let k = 0; k < m; k++) {
    const y = 3 + k * (sh + gap), x = sx + g.int(0, 1), w = sw - g.int(1, 2), h = sh - g.int(0, 1);
    if (k === closed) { // one of them has walls: the auction room and the cold store
      const b = hall(d, x, y, w, h, S.tile, "work", 5), cut = x + Math.floor(w * g.range(0.4, 0.6)); for (let q = y + 1; q < y + h - 1; q++) d.set(cut, q, WALL);
      gate(d, cut, y + g.int(2, h - 5), 2, false); gate(d, x, y + g.int(2, h - 5), 3, false); gate(d, x + w - 1, y + g.int(2, h - 5), 3, false); doorAt(d, b.id, x + g.int(2, cut - x - 3), y + h - 1, true); doorAt(d, b.id, cut + g.int(2, x + w - cut - 4), y, true);
      furnish(d, b, ["crate", "counter", "table", "locker", "barrel", "pallet_goods"], 0.45); inside(d, b, 7, 0.6); continue;
    }
    const b = hall(d, x, y, w, h, S.tile, "work", 3, 5); inside(d, b, 6, 0.75);
    for (let q = y + 2; q + 2 < y + h - 1; q += 5) for (let p = x + 2; p + 3 < x + w - 1; p += g.int(4, 5)) if (g.chance(0.9)) { if (g.chance(0.6)) stand(d, "market_stall", p, q, 3, 2, 0); else for (let c = 0; c < 3; c++) if (g.chance(0.8)) d.block(g.pick(["crate", "table", "pallet_goods", "barrel"]), p + c, q, 0, g.int(0, 3)); }
  }
  // ice houses and offices along the back wall, one of them a tower
  const tower = g.range(0.3, 0.7) * H;
  for (let y = 3; y < H - 9; ) { const h = g.int(5, 8), w = Math.min(back - 4, g.int(6, 9)), x = back - 2 - w; if (y <= tower && y + h > tower) mass(d, x, y, w, h, 8.1, 5, "ice"); else if (g.chance(0.5) || h < 6 || w < 7) lockup(d, x, y, w, Math.min(h, 6), 5, "lockup"); else furnish(d, enterable(d, x, y, w, h, S.wood, "work", g.pick([0, 1, 5]), 2), WORK, 0.4); y += h + g.int(2, 4); }
  for (let t = 0; t < 26; t++) { const x = g.int(sx, quay), y = g.int(3, H - 4), r = g.int(1, 2); for (let b = y - r; b <= y + r; b++) for (let a = x - r - 1; a <= x + r; a++) if (d.inb(a, b) && !d.solid[d.i(a, b)] && (a - x) ** 2 + (b - y) ** 2 <= r * r + 1 && d.surf[d.i(a, b)] !== S.wood && d.surf[d.i(a, b)] !== S.water) d.surf[d.i(a, b)] = S.asphalt; } // washed down every night, never quite dry
  for (let y = 3; y < H - 3; y += g.int(6, 9)) d.block("quay_bollard", quay - 1, y);
  rim(d, "container", 6); lamps(d, "floodlight", 9, 10, 2, 2.2); firebarrels(d, 3);
  const spots: Spot[] = []; for (let y = 6; y < H - 6; y += 3) spots.push({ x: back + 1.5, y, r: Q }, { x: back + 4, y, r: Q }, { x: qs + 2, y, r: Q });
  parkCars(d, 7, spots);
  clutter(d, DOCK, 330, (s) => s !== S.water);
}

// ================================================================== Tank Farm: open ground, round tanks in rows, pipes from one to the next
function tankfarm(d: Draft) {
  const g = d.rng, W = d.w, H = d.h, m = 9.5;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (g.chance(0.12)) d.surf[d.i(x, y)] = S.gravel;
  // a road all the way round, and one through on the slant
  const lap = (x0: number, y0: number, x1: number, y1: number) => { const L = Math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2); for (let s = 0; s <= L; s += 0.7) d.brush(x0 + ((x1 - x0) * s) / L, y0 + ((y1 - y0) * s) / L, 2.2, S.asphalt, S.concrete, 0.6); };
  lap(m, m, W - m, m); lap(W - m, m, W - m, H - m); lap(W - m, H - m, m, H - m); lap(m, H - m, m, m); for (const [x, y, a, b] of [[W * 0.5, 0, W * 0.5, m], [0, H * 0.5, m, H * 0.5], [W, H * 0.5, W - m, H * 0.5], [W * 0.5, H, W * 0.5, H - m]]) if (g.chance(0.6)) lap(x, y, a, b);
  // tanks on a staggered grid inside it
  const tanks: { x: number; y: number; r: number; row: number }[] = [], x0 = m + 7, x1 = W - m - 7, y0 = m + 7, y1 = H - m - 7, rows = y1 - y0 > 34 ? 4 : 3, pump = g.int(1, rows - 2);
  const tank = (x: number, y: number, r: number, row: number) => {
    for (let b = Math.floor(y - r); b <= y + r; b++) for (let a = Math.floor(x - r); a <= x + r; a++) if (d.inb(a, b) && (a + 0.5 - x) ** 2 + (b + 0.5 - y) ** 2 <= r * r) { d.set(a, b, WALL); d.lane[d.i(a, b)] = 0; }
    d.prop("tank", x, y, g.f() * TAU, r / 0.8); tanks.push({ x, y, r, row });
  };
  let house: Building | null = null;
  for (let k = 0; k < rows; k++) {
    const y = y0 + ((y1 - y0) * k) / (rows - 1), n = k % 2 ? 3 : g.int(3, 4), off = k % 2 ? 0.17 : 0;
    for (let j = 0; j < n; j++) {
      const x = x0 + (x1 - x0) * (off + ((1 - off * 2) * j) / (n - 1)), r = k === 0 && j === n - 1 ? 5 : g.pick([3, 3.4, 3.8, 3.8, 4.2]);
      if (k === pump && j === 1) { const w = g.int(9, 11), h = g.int(7, 8), hx = Math.floor(x - w / 2), hy = Math.floor(y - h / 2); house = enterable(d, hx, hy, w, h, S.concrete, "work", 0, 4); furnish(d, house, WORK, 0.35); inside(d, house, 5, 1); continue; }
      tank(x + g.range(-0.8, 0.8), y + g.range(-0.8, 0.8), r, k);
    }
  }
  // a pipeline between each two rows, stepped over where a length is missing, and a branch to it from every tank
  const lines: number[] = []; for (let k = 1; k < rows; k++) {
    const y = Math.round(y0 + ((y1 - y0) * (k - 0.5)) / (rows - 1)); lines.push(y); let hole = g.int(1, 3);
    for (let x = Math.round(x0) - 3; x < x1 + 2; x += 3) { if (hole-- === 0) { hole = g.int(2, 4); continue; } stand(d, "log", x, y, 3, 1, 0); }
  }
  for (const t of tanks) for (const y of lines) { const down = y > t.y, a = down ? Math.ceil(t.y + t.r) : y + 1, e = down ? y : Math.floor(t.y - t.r); if (e - a > 9 || e - a < 3 || !g.chance(0.6)) continue; for (let q = down ? e - 3 : a; q >= a && q + 3 <= e; q += down ? -3 : 3) stand(d, "log", Math.round(t.x), q, 1, 3, Q); }
  // low walls round some of them, broken at the corners
  for (const t of g.shuffle([...tanks]).slice(0, 3)) { const R = Math.ceil(t.r) + 2, x = Math.round(t.x), y = Math.round(t.y); for (let o = -R + 2; o <= R - 2; o++) for (const [a, b, r] of [[o, -R, 0], [o, R, 0], [-R, o, Q], [R, o, Q]] as const) if (Math.abs(o) > 1 && d.free(x + a, y + b, 1, 1)) d.block("jersey", x + a, y + b, r); }
  // outside the road: stores, a guard hut, the edge
  for (const [a, b, c, e] of [[2, 2, W - 2, 7], [2, H - 9, W - 2, H - 2], [2, 2, 7, H - 2], [W - 8, 2, W - 2, H - 2]]) shut(d, 1, a, b, c, e);
  for (const [a, b, c, e] of [[2, 2, W - 2, 8], [2, H - 9, W - 2, H - 2]]) works(d, 60, a, b, c, e, 5, 8, 0.5, [0, 3, 5], S.concrete, 1);
  for (let k = 0; k < 2; k++) works(d, 25, 13, 13, W - 13, H - 13, 7, 9, 1, [0, 3, 5], S.concrete, 2);
  // fuel on the ground near the pumps
  for (let t = 0, k = 0; t < 60 && k < 3; t++) { const a = g.pick(tanks), q = g.f() * TAU, x = Math.floor(a.x + dcos(q) * (a.r + 3)), y = Math.floor(a.y + dsin(q) * (a.r + 3)); if (d.free(x - 2, y - 2, 5, 5) && !d.hazards.some((z) => (z.x - x) ** 2 + (z.y - y) ** 2 < 144)) { d.hazards.push({ k: "oil", x: x + 0.5, y: y + 0.5, r: 0 }); k++; } }
  rim(d, "container", 6); lamps(d, "floodlight", 12, 12, 2, 2.2);
  const spots: Spot[] = []; for (let x = 14; x < W - 14; x += 5) spots.push({ x, y: Math.round(m) - 1, r: 0 }, { x, y: Math.round(H - m) + 1, r: 0 }); for (let y = 14; y < H - 14; y += 5) spots.push({ x: Math.round(m) - 1, y, r: Q }, { x: Math.round(W - m) + 1, y, r: Q });
  parkCars(d, 9, spots);
  clutter(d, [["barrel", 4], ["jersey", 3], ["crate", 2], ["spool", 2], ["pallet_goods", 1], ["sandbags", 1.5], ["rubble", 1], ["bollard", 1]], 190, () => true);
}

// ================================================================== Dry Dock: a pit across the middle with a ship in it, and the ways round
function drydock(d: Draft) {
  const g = d.rng, W = d.w, H = d.h, sea = g.int(4, 6), ph = 12, px = g.int(12, 15), pw = W - sea - 5 - px, py = Math.floor(H * g.range(0.4, 0.5) - ph / 2), cy = py + ph / 2;
  drop(d, W - sea, 0, sea, H); drop(d, px, py, pw, ph, S.asphalt); drop(d, px + 1, py + 1, pw - 2, ph - 2, S.mud); drop(d, px + 2, py + 2, pw - 4, ph - 4, S.water);
  // the head of the dock is rounded
  for (let y = 0; y < ph; y++) for (let x = 0; x < 4; x++) if ((4 - x) ** 2 + (Math.max(0, Math.abs(y + 0.5 - ph / 2) - 2)) ** 2 > 20) { d.set(px + x, py + y, OPEN); d.paint(px + x, py + y, S.concrete); }
  // the walk round it, and the gate you can cross at the sea end
  for (let y = py - 6; y < py + ph + 6; y++) for (let x = px - 6; x < W - sea; x++) if (d.sol(x, y) === OPEN) { d.lane[d.i(x, y)] = 1; if (y >= py - 2 && y < py + ph + 2) d.surf[d.i(x, y)] = S.paving; }
  d.rectSurf(px + pw + 1, py, 3, ph, S.wood);
  // one plank bridge ahead of the bow
  const bx = px + g.int(6, 8); deck(d, bx, py, 3, ph, S.wood, 1); for (let y = py; y < py + ph; y++) for (let x = bx; x < bx + 3; x++) d.keep[d.i(x, y)] = 1;
  // the ship
  const sx = bx + 6, len = Math.min(g.int(24, 32), pw - (sx - px) - 3), y0 = py + 3; const hull = (x: number, y: number, w: number, h: number, ht: number, st: number) => mass(d, x, y, w, h, ht, st, "ship");
  hull(sx, y0 + 2, 2, 2, 2.7, 3); hull(sx + 2, y0 + 1, 3, 4, 2.7, 3); hull(sx + 5, y0, len - 13, 6, 2.7, 3); hull(sx + len - 8, y0, 6, 6, 8.1, 5); hull(sx + len - 2, y0 + 1, 2, 4, 2.7, 3);
  railings(d, px, py, px + pw, py + ph);
  // cranes stand across the pit, a leg on each side
  for (const f of g.chance(0.5) ? [0.3, 0.72] : [0.52]) { const x = Math.floor(px + pw * f); d.prop("crane", x + 0.5, cy, Q); for (const a of [-1, 1]) for (const y of [Math.floor(cy) - 7, Math.floor(cy) + 6]) { d.set(x + a, y, LOW); } }
  // a road behind the shops on each side
  const nr = Math.floor(py - 6 - (py - 6) * 0.62), top = py - 6, bot = py + ph + 6, big = H - bot;
  // north: great shops with their doors on the dock
  const shops = (y: number, h: number, up: boolean) => {
    let x = 4; while (x < W - sea - 10) {
      const w = Math.min(g.int(11, 17), W - sea - 3 - x); if (w < 8) break; const b = hall(d, x, y, w, h, S.concrete, "work", g.pick([3, 0, 3]));
      gate(d, x + g.int(2, w - 6), up ? y + h - 1 : y, 4, true); gate(d, x + g.int(2, w - 4), up ? y : y + h - 1, 2, true); if (g.chance(0.6)) gate(d, g.chance(0.5) ? x : x + w - 1, y + g.int(2, h - 4), 2, false);
      if (w >= 14) { const c = x + g.int(5, w - 6); for (let q = y + 1; q < y + h - 1; q++) if (!d.keep[d.i(c, q)]) d.set(c, q, WALL); gate(d, c, y + g.int(2, h - 4), 2, false); }
      furnish(d, b, STORE, 0.4); inside(d, b, 7, 0.6); x += w + g.int(3, 5);
    }
  };
  if (top - 3 >= 9) shops(top - Math.min(10, top - 5), Math.min(10, top - 5), true); else works(d, 200, 3, 2, W - sea - 3, top, 5, 7, 0.4, [3, 5], S.concrete);
  if (nr > 5) road(d, 1, 2, W - sea - 2, Math.max(3, top - 10 - 3));
  // south: the lay-down yard, plates and timber in short rows, then stores along the edge
  road(d, 1, bot, W - sea - 2, 5); const yd = bot + 6;
  for (let x = 4; x < W - sea - 8; x += g.int(9, 12)) for (let y = yd; y < H - 10; y += 4) { if (!g.chance(0.75)) continue; const k = g.int(0, 2); if (k === 0) { if (d.free(x, y, 6, 3)) { d.rectSolid(x, y, 6, 3, WALL); d.prop("container", x + 3, y + 1.5, 0, 1, g.int(0, 7)); } } else for (let q = 0; q < 3; q++) if (k === 1) stand(d, "sleepers", x + q * 2, y + 1, 2, 1, 0); else d.block(g.pick(["spool", "pallet_goods", "crate"]), x + q * 2, y + 1, 0, g.int(0, 3)); }
  shut(d, 3, 3, yd, W - sea - 3, H - 3); if (big > 16) works(d, 300, 3, yd, W - sea - 3, H - 2, 7, 11, 0.8, [3, 0, 5], S.concrete);
  // the winch house at the head of the dock
  { const h = g.int(6, 7), y = Math.floor(cy - h / 2); if (px - 6 >= 8) { d.lane.fill(0, 0, 0); lockup(d, 2, y, 5, 5, 0, "lockup"); } }
  for (let x = px; x < W - sea - 3; x += g.int(5, 7)) for (const y of [py - 2, py + ph + 1]) if (g.chance(0.6)) d.block("quay_bollard", x, y);
  rim(d, "container", 6); lamps(d, "floodlight", 12, 10, 2, 2.2); for (let x = px; x < W - sea - 6; x += 12) for (const y of [py - 4, py + ph + 3]) if (d.block("floodlight", x, y, y < cy ? 0 : Math.PI)) d.lamps.push({ x: x + 0.5, y: y + 0.5, c: 2, on: g.chance(0.85), ht: 2.2 });
  firebarrels(d, 3);
  const spots: Spot[] = []; for (let x = 6; x < W - sea - 5; x += 4) spots.push({ x, y: bot + 1, r: 0 }, { x, y: bot + 4, r: 0 }, { x, y: 4, r: 0 });
  parkCars(d, 8, spots);
  clutter(d, DOCK, 340, (s) => s !== S.water);
}

// ================================================================== The Night Ferry: a ship at its berth. Quay, two gangways, decks round a car deck
function ferry(d: Draft) {
  const g = d.rng, W = d.w, H = d.h, south = g.chance(0.6), quay = g.int(11, 13), gapW = 4, top = 3;
  /** a rectangle, with the quay below or above */
  const Y = (y: number, h: number) => (south ? y : H - y - h);
  drop(d, 0, 0, W, H);
  const qy = H - quay; deck(d, 0, Y(qy, quay), W, quay, S.concrete);
  // the hull: square at the stern, pointed at the bow
  const hy = top, hh = qy - gapW - top, x0 = 3, x1 = W - 4, bow = Math.floor(hh * 0.62), mid = hy + hh / 2, half = (x: number) => { const t = (x + 0.5 - (x1 - bow)) / bow; return t <= 0 ? hh / 2 : (hh / 2) * Math.sqrt(Math.max(0, 1 - t * t * 0.96)); };
  for (let x = x0; x < x1; x++) for (let y = hy; y < hy + hh; y++) if (Math.abs(y + 0.5 - mid) <= half(x)) { const yy = Y(y, 1); d.set(x, yy, OPEN); d.paint(x, yy, S.wood); }
  // gangways
  const gx = [Math.floor(W * g.range(0.16, 0.24)), Math.floor(W * g.range(0.58, 0.66))]; for (const x of gx) { deck(d, x, Y(hy + hh - 1, gapW + 2), 4, gapW + 2, S.wood, 1); for (let y = hy + hh - 4; y < qy + 3; y++) for (let k = 0; k < 4; k++) d.keep[d.i(x + k, Y(y, 1))] = 1; }
  railings(d, 1, 1, W - 1, H - 1);
  // car deck down the middle, cabins on both sides, a walk outside them
  const walkW = hh > 42 ? 4 : 3, cab = Math.max(7, Math.min(10, Math.floor(hh * 0.21))), cy0 = hy + walkW + cab, ch = hh - 2 * (walkW + cab), stern = x0 + 5, fore = x1 - bow + Math.floor(bow * 0.3);
  for (let y = cy0; y < cy0 + ch; y++) for (let x = x0; x < fore; x++) { const yy = Y(y, 1); d.surf[d.i(x, yy)] = S.asphalt; d.lane[d.i(x, yy)] = 1; }
  for (const side of [0, 1]) {
    const y = side ? cy0 + ch : hy + walkW; let x = stern + g.int(0, 2);
    while (x < fore - 7) {
      const g0 = side ? gx.find((q) => q >= x - 1 && q < x + 9) : undefined; if (g0 !== undefined && g0 < x + 6) { x = g0 + 5; continue; } // the gangways lead straight in
      let w = Math.min(g.int(9, side ? 13 : 16), fore - x); const stop = side ? gx.find((q) => q > x && q < x + w + 1) : undefined; if (stop !== undefined) w = stop - 1 - x; if (w < 6) { x += w + 1; continue; }
      const yy = Y(y, cab), kind = g.f();
      if (w < 8 || (kind < 0.16 && w < 12)) { mass(d, x, yy, w, cab, g.pick([2.7, 5.4]), 5, "deckhouse"); x += w + 3; continue; }
      const b = hall(d, x, yy, w, cab, S.wood, "work", 5), saloon = kind > 0.6;
      if (saloon) { gate(d, x + g.int(2, w - 5), yy, 3, true); gate(d, x + g.int(2, w - 5), yy + cab - 1, 3, true); furnish(d, b, ["sofa", "table", "chair", "counter", "plant_pot", "tv"], 0.5); }
      else { // cabins: walls across, each with its own two ways out
        const n = w >= 13 ? 3 : 2; for (let k = 1; k < n; k++) for (let q = yy + 1; q < yy + cab - 1; q++) d.set(x + Math.floor((w * k) / n), q, WALL);
        for (let k = 0; k < n; k++) { const a = x + Math.floor((w * k) / n) + 1, e = x + Math.floor((w * (k + 1)) / n) - 1; for (const up of [true, false]) if (e - a >= 2 && (k !== 1 || n === 2 || up)) doorAt(d, b.id, a + g.int(0, Math.max(0, e - a - 2)), up ? yy : yy + cab - 1, true); }
        if (n === 3) gate(d, x + Math.floor(w / 3), yy + g.int(2, cab - 5), 2, false);
        furnish(d, b, ["bed", "wardrobe", "desk", "chair", "locker"], 0.5);
      }
      inside(d, b, 6, 0.5, 0); x += w + g.int(3, 4);
    }
  }
  // the casing down the middle: locked stores and the funnel
  { const cw = g.int(5, 6), c1 = Math.floor(x0 + (fore - x0) * 0.3), c2 = Math.floor(x0 + (fore - x0) * 0.66), y = Y(Math.floor(mid - 2), 4); for (const x of g.chance(0.5) ? [c1, c2] : [c2, c1]) lockup(d, x - 3, y, cw, 4, 3, "lockup"); if (c2 - c1 > 16) { mass(d, ((c1 + c2) >> 1) - 1, y, 4, 4, 8.1, 3, "funnel"); } }
  // the bridge looks out over the foredeck
  { const w = 6, h = Math.min(13, ch - 2) | 1, y = Y(Math.floor(mid - h / 2), h); mass(d, fore + 2, y, w, h, 5.4, 5, "bridge"); }
  for (let t = 0; t < 40; t++) { const x = g.int(fore + 9, x1 - 3), y = Y(Math.floor(mid + g.range(-half(x) + 2, half(x) - 2)), 1); if (d.free(x - 1, y - 1, 3, 3)) d.block(g.pick(["spool", "quay_bollard", "crate"]), x, y, g.int(0, 3) * Q); }
  // lorries that never drove off
  for (let t = 0, k = 0; t < 120 && k < 5; t++) { const x = g.int(x0 + 2, fore - 8), y = Y(cy0 + g.pick([1, ch - 4]), 3); if (d.free(x - 2, y, 10, 3, false)) { d.rectSolid(x, y, 6, 3, WALL); d.prop(g.chance(0.3) ? "container_open" : "container", x + 3, y + 1.5, 0, 1, g.int(0, 7)); k++; } }
  // the quay: ticket office, stores, cars still in the queue
  road(d, 1, Y(qy + 4, 4), W - 2, 4);
  { const w = g.int(9, 11), x = Math.floor((gx[0] + gx[1]) / 2 - w / 2) + g.int(-3, 3), y = south ? H - 8 : 2; for (let b = y - 1; b < y + 7; b++) for (let a = x - 1; a < x + w + 1; a++) if (d.inb(a, b)) d.lane[d.i(a, b)] = 0; furnish(d, enterable(d, x, y, w, 6, S.tile, "work", 1, 3), ["counter", "bench_mall", "vending", "locker"], 0.4); }
  for (const x of [g.int(3, 6), W - g.int(9, 12)]) { const y = south ? H - 7 : 2; if (d.free(x, y, 5, 4, false)) lockup(d, x, y, 5, 4, 5, "lockup"); }
  const sol = d.solid.slice(); rim(d, "container", 6); for (let i = 0; i < sol.length; i++) if (sol[i] === VOID) d.solid[i] = VOID;
  const spots: Spot[] = []; for (let x = x0 + 5; x < fore - 4; x += 3) for (let y = cy0 + 2; y < cy0 + ch - 1; y += 3) spots.push({ x, y: Y(y, 0), r: 0 }); for (let x = 6; x < W - 6; x += 5) spots.push({ x, y: Y(qy + 6, 0), r: 0 });
  parkCars(d, 14, spots); lamps(d, "lamp_street", 7, 11, 0, 3.4); for (let x = stern + 4; x < fore; x += 9) for (const y of [cy0 + 0.5, cy0 + ch - 0.5]) d.lamps.push({ x, y: south ? y : H - y, c: 2, on: g.chance(0.6), ht: 2.8 });
  clutter(d, [["crate", 3], ["barrel", 1.5], ["pallet_goods", 1], ["bench", 3], ["spool", 1], ["handcart", 1], ["bin", 1], ["sandbags", 1]], 260, (s) => s !== S.water);
}

// ================================================================== Central Station: forecourt, one great hall, six platforms like the teeth of a comb
function station(d: Draft) {
  const g = d.rng, W = d.w, H = d.h, fy = 2, fh = 6, hy = fy + fh + 1, hh = g.int(12, 14), hx = 3, hw = W - 6;
  road(d, 1, fy, W - 2, fh);
  const b = hall(d, hx, hy, hw, hh, S.tile, "work", 1);
  // offices at both ends of the hall
  const e0 = hx + g.int(8, 10), e1 = hx + hw - g.int(9, 11); for (const c of [e0, e1]) { for (let q = hy + 1; q < hy + hh - 1; q++) d.set(c, q, WALL); gate(d, c, hy + g.int(2, hh - 5), 2, false); }
  for (const [a, c] of [[hx + 1, e0], [e1 + 1, hx + hw - 1]]) { const m = hy + g.int(5, hh - 6); if (g.chance(0.7)) { for (let p = a; p < c; p++) if (!d.keep[d.i(p, m)]) d.set(p, m, WALL); gate(d, a + g.int(1, c - a - 3), m, 2, true); } }
  // doors to the forecourt, and one gate for each platform
  const P = 6, pitch = (W - 8) / P, pl = (k: number) => Math.floor(4 + pitch * k + (pitch - 5) / 2), end = H - g.int(8, 10), head = hy + hh + 5;
  for (const f of [0.08, 0.36, 0.6, 0.9]) gate(d, Math.floor(hx + hw * f) + g.int(-1, 1), hy, 3, true);
  for (let k = 0; k < P; k++) { let x = pl(k) + 1; for (const c of [e0, e1]) if (x <= c && x + 3 > c) x = c + (g.chance(0.5) ? 1 : -4); gate(d, x, hy + hh - 1, 3, true); }
  // under the clock: columns and benches
  for (let x = e0 + 4; x < e1 - 3; x += 6) for (const y of [hy + 3, hy + hh - 4]) if (!d.keep[d.i(x, y)] && !d.keep[d.i(x + 1, y)]) d.rectSolid(x, y, 2, 2, WALL);
  for (let x = e0 + 2; x < e1 - 1; x++) if (g.chance(0.55)) { const y = hy + (hh >> 1); if (!d.sol(x, y - 1) && !d.sol(x, y + 1)) d.block(g.pick(["bench_mall", "bench_mall", "bench_mall", "vending", "bin"]), x, y, 0); }
  furnish(d, b, ["counter", "vending", "locker", "shelf", "plant_pot", "phonebox"], 0.22); for (let x = hx + 5; x < hx + hw - 3; x += 7) for (const y of [hy + 3.5, hy + hh - 3.5]) d.lamps.push({ x: x + 0.5, y, c: 2, on: g.chance(0.6), ht: 2.8 });
  d.rectSurf(1, hy + hh, W - 2, head - hy - hh, S.paving);
  // platforms with canopies, waiting rooms and rails between
  const wait = new Set(g.shuffle([0, 1, 2, 3, 4, 5]).slice(0, 3));
  for (let k = 0; k < P; k++) {
    const x = pl(k), stop = end - g.int(0, 4); d.rectSurf(x, head, 5, stop - head, S.paving);
    for (let y = head; y < stop; y++) for (let a = x; a < x + 5; a++) d.lane[d.i(a, y)] = 0;
    let y = head + g.int(1, 4), first = true;
    while (y < stop - 5) {
      const left = stop - y; if (first && wait.has(k) && left > 9) { const h = g.int(7, 9); d.keep[d.i(x, y)] = 0; furnish(d, enterable(d, x - 1, y, 7, h, S.wood, "work", g.pick([0, 1]), 3), ["bench_mall", "vending", "locker", "bin"], 0.35); y += h + g.int(3, 4); }
      else if (left > 14 && g.chance(0.8)) { stand(d, "depot_platform", x, y, 4, 14, Q); y += 14 + g.int(3, 5); }
      else if (g.chance(0.5)) { stand(d, "kiosk", x + 1, y, 2, 2, 0, WALL); y += g.int(5, 7); } else { for (let a = 0; a < 3; a++) d.block(g.pick(["bench", "planter", "handcart", "crate"]), x + 2, y + a * 2, Q); y += 8; }
      first = false;
    }
    if (k < P - 1) { const rx = (pl(k) + 5 + pl(k + 1)) / 2; track(d, rx, head + 2, rx, H); for (let q = -1; q < 1; q++) d.set(Math.floor(rx) + q, head + 1, LOW); d.prop("buffer", rx, head + 1.5, Q); }
  }
  // past the platform ends: a signal box and stores
  shut(d, 3, 3, end - 2, W - 3, H - 1); if (g.chance(0.7)) works(d, 160, 3, end + 1, W - 3, H - 2, 6, 8, 0.8, [0, 3], S.concrete, 1);
  rim(d, "noisewall", 4); lamps(d, "lamp_street", 10, 10, 0, 3.4); lamps(d, "signal", 5, 9, 3, 3.4); firebarrels(d, 3);
  const spots: Spot[] = []; for (let x = 5; x < W - 5; x += 3) spots.push({ x, y: fy + 1, r: 0 }, { x, y: fy + 4, r: 0 }, { x, y: head - 2, r: 0 }, { x, y: end + 1, r: 0 }, { x, y: H - 3, r: 0 }); parkCars(d, 14, spots); // mail vans at the platform heads
  clutter(d, [["bench", 2], ["handcart", 3], ["crate", 2], ["bin", 2], ["trashbags", 2], ["rubble", 1.5], ["sandbags", 1], ["barrel", 1], ["newsstand", 1]], 280, () => true);
  for (let k = 0; k < 10; k++) grassPatch(d, g.int(3, W - 4), g.int(end, H - 4), 1);
}

// ================================================================== The Roundhouse: a turntable, and everything set round it like the hours on a clock
function roundhouse(d: Draft) {
  const g = d.rng, W = d.w, H = d.h, cy = H >> 1, cx = Math.floor(W / 2 + g.range(-1, 1) * Math.max(0, (W - H) / 2 + 1)), T = 7.5, in0 = 12, len = 12, out = in0 + len;
  tram(d, cy);
  // the pit round the table, open where the tram runs and at two or three more places
  const holes = [Q + g.range(-0.3, 0.3), -Q + g.range(-0.3, 0.3)];
  for (let y = cy - 11; y <= cy + 11; y++) for (let x = cx - 11; x <= cx + 11; x++) {
    const a = x + 0.5 - cx, b = y - cy, r = Math.sqrt(a * a + b * b), i = d.i(x, y); if (r > 10.5) continue; if (r <= T) { d.surf[i] = S.wood; d.lane[i] = 2; } else d.surf[i] = r < T + 1.6 ? S.wood : S.paving;
    if (r > T && r < T + 1.6 && Math.abs(b) > 3.5 && !holes.some((h) => a * dcos(h) + b * dsin(h) > 0 && Math.abs(a * dsin(h) - b * dcos(h)) < 2.2)) { d.solid[i] = VOID; d.surf[i] = S.water; } else if (r > T) d.lane[i] ||= 1;
  }
  // spokes: engines and wagons in their stalls, some stalls empty
  const n = g.int(12, 14), off = 0.5; let gone = 0;
  for (let k = 0; k < n; k++) {
    const a = ((k + off) / n) * TAU, ca = dcos(a), sa = dsin(a); if (Math.abs(sa) < 0.24) continue;
    for (let r = 10.5; r < out; r += 4) d.prop("rail", cx + ca * (r + 2), cy + 0.5 + sa * (r + 2), a);
    if (gone < 3 && g.chance(0.26)) { gone++; for (let q = 0; q < 4; q++) d.block(g.pick(["rubble", "sleepers", "barrel", "crate"]), Math.floor(cx + ca * (in0 + 2 + q * 3)), Math.floor(cy + sa * (in0 + 2 + q * 3)), a, g.int(0, 3)); continue; }
    const flat = g.chance(0.3), mx = cx + ca * (in0 + len / 2), my = cy + 0.5 + sa * (in0 + len / 2);
    for (let y = Math.floor(my - 8); y <= my + 8; y++) for (let x = Math.floor(mx - 8); x <= mx + 8; x++) { const u = (x + 0.5 - mx) * ca + (y + 0.5 - my) * sa, v = (y + 0.5 - my) * ca - (x + 0.5 - mx) * sa; if (Math.abs(u) <= 5.9 && Math.abs(v) <= 1.35 && x > 0 && y > 0 && x < W - 1 && y < H - 1) d.set(x, y, flat ? LOW : WALL); }
    d.prop(flat ? "flatwagon" : "wagon", mx, my, a, 1, g.int(0, 3));
  }
  // a lap outside the stalls
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const r = Math.sqrt((x + 0.5 - cx) ** 2 + (y - cy) ** 2), i = d.i(x, y); if (r > out + 3.6 || d.solid[i]) continue; if (r > out - 0.5) d.surf[i] = S.asphalt; d.lane[i] ||= 1; } // nothing gets built among the stalls
  // workshops in the four corners, as deep as the lap leaves room for
  for (const [sx, sy] of [[0, 0], [1, 0], [0, 1], [1, 1]]) {
    const w = g.int(10, 13), h = g.int(8, 11), x = sx ? W - 3 - w : 3, y = sy ? H - 3 - h : 3; let ww = w, hh = h; while (ww > 7 && !d.free(sx ? W - 3 - ww : 3, sy ? H - 3 - hh : 3, ww, hh)) { ww--; if (hh > 6) hh--; } const X = sx ? W - 3 - ww : x, Y = sy ? H - 3 - hh : y; if (!d.free(X, Y, ww, hh)) continue;
    const b = enterable(d, X, Y, ww, hh, S.concrete, "work", g.pick([0, 0, 3]), 3); furnish(d, b, WORK, 0.4); inside(d, b, 6, 0.7);
  }
  shut(d, 2, 2, 2, W - 2, H - 2, 0); works(d, 700, 2, 2, W - 3, H - 3, 5, 10, 0.75, [0, 3, 5], S.concrete, 1);
  // the water tower
  for (let t = 0; t < 200; t++) { const x = g.int(3, W - 8), y = g.int(3, H - 8); if (!d.free(x - 1, y - 1, 6, 6)) continue; d.rectSolid(x, y, 4, 4, WALL); d.prop("tank", x + 2, y + 2, 0, 2.6); break; }
  rim(d, "noisewall", 4); mouths(d); lamps(d, "lamp_street", 11, 9, 0, 3.4); firebarrels(d, 3);
  const spots: Spot[] = []; for (let k = 0; k < 40; k++) { const a = g.f() * TAU; spots.push({ x: Math.round(cx + dcos(a) * (out + 2)), y: Math.round(cy + dsin(a) * (out + 2)), r: Math.abs(dsin(a)) > 0.7 ? 0 : Q }); }
  parkCars(d, 7, spots.filter((s) => Math.abs(s.y - cy) > 6));
  clutter(d, TRACK, 300, (_, l) => l !== 2); for (let k = 0; k < 10; k++) grassPatch(d, g.int(3, W - 4), g.int(3, H - 4), 1);
}

// ================================================================== Carriage Sheds: long sheds side by side, a tram yard at each end
function sheds(d: Draft) {
  const g = d.rng, W = d.w, H = d.h, t0 = 3, t1 = H - 5, y0 = t0 + g.int(5, 6), y1 = t1 - 4; tram(d, t0); tram(d, t1);
  const n = W >= 78 ? 5 : 4, sw = 11, ally = (W - 4 - n * sw) / (n + 1), court = g.int(0, n - 1), L = y1 - y0;
  for (let k = 0; k < n; k++) {
    const x = Math.floor(2 + ally + k * (sw + ally)), a = y0 + g.int(0, 2), h = L - g.int(0, 2) - (a - y0), mx = x + sw / 2;
    if (k === court) { // one is gone: what is left is a yard with its end rooms, and the water tower
      const h1 = g.int(10, 13); const b = hall(d, x, a, sw, h1, S.concrete, "work", 0); gate(d, x + 3, a, 5, true); gate(d, x + 3, a + h1 - 1, 5, true); doorAt(d, b.id, g.chance(0.5) ? x : x + sw - 1, a + g.int(3, h1 - 5), false); furnish(d, b, WORK, 0.4);
      d.rectSurf(x, a + h1, sw, h - h1, S.concrete); const ty = a + h1 + g.int(4, 6); d.rectSolid(x + 3, ty, 5, 5, WALL); d.prop("tank", x + 5.5, ty + 2.5, 0, 3.2); if (a + h - ty > 26) mass(d, x + g.int(0, 4), ty + 8, 7, g.int(6, 8), 5.4, 0);
      lockup(d, x + g.int(0, 5), a + h - 6, 6, 5, 0, "lockup"); for (let q = ty + 7; q < a + h - 8; q += 3) if (g.chance(0.6)) d.block(g.pick(["rubble", "sandbags", "jersey", "crate"]), x + g.int(1, sw - 2), q, 0); track(d, mx, y0 - 3, mx, a); continue;
    }
    const b = hall(d, x, a, sw, h, S.concrete, "work", g.pick([3, 0, 3])); gate(d, x + 3, a, 5, true); gate(d, x + 3, a + h - 1, 5, true); track(d, mx, a - 3, mx, a + h + 3);
    // a wall across, and doors to the alleys that never face each other
    const c = a + Math.floor(h * g.range(0.42, 0.58)); for (let p = x + 1; p < x + sw - 1; p++) d.set(p, c, WALL); gate(d, x + g.pick([1, 1, 3, 5, 7]), c, 3, true);
    for (const s of [0, 1]) { let q = a + g.int(6, 9) + s * 4; while (q < a + h - 6) { if (Math.abs(q - c) > 3) doorAt(d, b.id, s ? x + sw - 1 : x, q, false); q += g.int(11, 15); } }
    // what was being mended still stands on the track: flat wagons, and bodies lifted off their wheels. Nothing taller fits under the roof
    for (let q = a + g.int(3, 5); q < a + h - 14; ) { if (q <= c + 2 && q + 12 >= c - 2) { q++; continue; } if (g.chance(0.65)) stand(d, "flatwagon", x + 4, q, 3, 12, Q); else { stand(d, "container", x + 4, q, 3, 6, Q, WALL, g.int(0, 7)); if (g.chance(0.7)) stand(d, "container_open", x + 4, q + 7, 3, 5, Q, WALL, g.int(0, 7)); } q += 12 + g.int(2, 5); }
    furnish(d, b, ["locker", "crate", "barrel", "shelf", "spool", "table"], 0.42); inside(d, b, 9, 0.22);
  }
  // stores at the ends of the alleys
  shut(d, 2, 2, t0 + 3, W - 2, y0 + 1, 0); shut(d, 2, 2, y1, W - 2, t1 - 1, 0); 
  rim(d, "noisewall", 4); mouths(d); lamps(d, "lamp_street", 12, 10, 0, 3.4, 0.6); lamps(d, "signal", 4, 9, 3, 3.4); firebarrels(d, 3);
  const spots: Spot[] = []; for (let k = 0; k <= n; k++) { const x = Math.round(2 + k * (sw + ally) + ally / 2); for (let y = y0 + 4; y < y1 - 4; y += 4) spots.push({ x, y, r: Q }); } for (let x = 6; x < W - 6; x += 5) spots.push({ x, y: t0 + 4, r: 0 }, { x, y: t1 - 3, r: 0 });
  for (let y = y0 + 16; y < y1 - 6; y += 3) spots.push({ x: Math.round(2 + ally + court * (sw + ally)) + (g.chance(0.5) ? 2 : sw - 2), y, r: Q });
  parkCars(d, 14, ally >= 4 ? spots : spots.filter((s) => s.r === 0 || s.x > 2 + ally + court * (sw + ally) && s.x < 2 + ally + court * (sw + ally) + sw));
  clutter(d, TRACK, 260, (_, l) => l !== 2); for (let k = 0; k < 14; k++) grassPatch(d, g.int(3, W - 4), g.int(3, H - 4), 1);
}

// ================================================================== Under the Viaduct: two rows of piers from top to bottom, streets beside them, trams that cross below
function viaduct(d: Draft) {
  const g = d.rng, W = d.w, H = d.h, pd = 3, open = 5, pitch = pd + open, amp = g.range(3, 6), ph = g.f() * TAU, aisle = 6, pw = 4, n = Math.floor((H - 2) / pitch), y00 = 1 + ((H - 2 - n * pitch + open) >> 1), mid = (y: number) => Math.floor(W / 2 + amp * dsin((y / H) * TAU * 0.75 + ph));
  const cross = new Set([g.int(1, (n >> 1) - 1), g.int((n >> 1) + 1, n - 2)]);
  for (const k of cross) tram(d, y00 + k * pitch + pd + 2);
  const near = (y: number, h: number) => d.rails.some((r) => r.y > y - 2 && r.y < y + h + 2);
  // the long walk, paved, and a street on each side of it
  for (let y = 1; y < H - 1; y++) { const c = mid(y); for (let x = c - 17; x <= c + 17; x++) { const o = Math.abs(x + 0.5 - c), i = d.i(x, y); if (!d.inb(x, y) || d.lane[i] === 2) continue; if (o < 16.5) d.lane[i] = 1; if (o < 3.5) d.surf[i] = S.paving; else if (o < 8) d.surf[i] = S.cobble; else if (o > 11 && o < 16.5) d.surf[i] = S.asphalt; } }
  let shutN = 0; const lit: [number, number][] = [];
  for (let k = 0; k < n; k++) {
    const y = y00 + k * pitch, c = mid(y + 1), last = k === n - 1;
    for (const s of [-1, 1]) { const x = s < 0 ? c - 3 - pw : c + 3; if (s < 0 ? k % 2 : k % 2 === 0) lit.push([s < 0 ? c - 3 : c + 2, y + 1]); mass(d, x, y, pw, pd, 8.1, 0, "pier"); }
    if (last || cross.has(k)) continue;
    // some arches were let: a workshop from pier to pier, or a store with its shutter down
    const c2 = mid(y + pitch + 1), h = open, fill = shutN < 2 && g.chance(0.5) ? 3 : g.int(0, 3); // 0 neither side, 1 left, 2 right, 3 one of them shut
    for (const s of [-1, 1]) {
      if (fill === 0 || (fill === 1 && s > 0) || (fill === 2 && s < 0)) continue; if (near(y + pd, open)) continue;
      const a = s < 0 ? Math.min(c, c2) - 3 - 8 : Math.max(c, c2) + 3;
      if (fill === 3 && s < 0 && shutN < 3) { const x = Math.min(c, c2) - 3 - 6; if (d.free(x, y + pd, 6, 4, false)) { lockup(d, x, y + pd, 6, 4, 0, "lockup"); shutN++; } continue; }
      if (g.chance(0.25) || !d.free(a, y + pd, 8, h, false)) continue;
      hall(d, a, y + pd, 8, h, S.concrete, "work", 0); gate(d, a, y + pd + 1, 3, false); gate(d, a + 7, y + pd + 1, g.pick([2, 3]), false); if (g.chance(0.7)) d.block(g.pick(["crate", "locker", "barrel", "shelf"]), a + 3, y + pd + (g.chance(0.5) ? 1 : 3), 0); d.lamps.push({ x: a + 4, y: y + pd + 2.5, c: 0, on: g.chance(0.5), ht: 2.6 });
    }
  }
  // yards and works along both edges, seen through the arches
  for (const [a, b] of [[2, 14], [W - 15, W - 2]]) { shut(d, 1, a, 3, b, H - 3, 0); }
  works(d, 900, 2, 2, W - 3, H - 3, 7, 11, 0.8, [0, 3, 5], S.concrete, 1); fillLots(d, 500, 4, 7, 0, [0, 3, 5], S.concrete, [WORK], () => 1, [2.7, 4]);
  rim(d, "noisewall", 4); mouths(d); lamps(d, "lamp_street", 9, 9, 0, 3.4); for (const [x, y] of lit) if (d.block("lamp_street", x, y, x < mid(y) ? 0 : Math.PI)) d.lamps.push({ x: x + 0.5, y: y + 0.5, c: 0, on: g.chance(0.7), ht: 3.4 }); firebarrels(d, 4);
  const spots: Spot[] = []; for (let y = 6; y < H - 6; y += 3) for (const o of [-15, -12, 12, 15]) if (!near(y - 2, 4)) spots.push({ x: mid(y) + o, y, r: Q }); parkCars(d, 10, spots);
  clutter(d, [["crate", 3], ["barrel", 2], ["trashbags", 3], ["bin", 2], ["handcart", 1.5], ["rubble", 2], ["sandbags", 1], ["bollard", 1.5], ["jersey", 1], ["sleepers", 0.6]], 330, (_, l) => l !== 2); for (let k = 0; k < 22; k++) { const x = g.int(3, W - 4), y = g.int(3, H - 4); if (Math.abs(x - mid(y)) > 9) grassPatch(d, x, y, 1); }
}

export const PLANS: Record<string, (d: Draft) => void> = { fishmarket: turn(fishmarket), tankfarm: turn(tankfarm), drydock: turn(drydock), ferry: turn(ferry), station: turn(station), roundhouse: turn(roundhouse), sheds: turn(sheds), viaduct: turn(viaduct) };
