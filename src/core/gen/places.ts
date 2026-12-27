/** One generator per place type. Each draws streets, buildings, cover and dressing on a Draft. */
import { dcos, dsin, TAU } from "../dmath";
import { clutter, doorAt, Draft, enterable, furnish, lockup, LOW, mass, OPEN, rim, S, VOID, WALL, type Building } from "./zone";

export const Q = Math.PI / 2;
/** Rough prop sizes in cells, for things bigger than one cell. */
export function bigProp(d: Draft, k: string, x: number, y: number, w: number, h: number, r: number, solid = LOW, pad = 1, v = 0, lanes = true): boolean {
  if (!d.free(x - pad, y - pad, w + pad * 2, h + pad * 2, lanes)) return false;
  d.rectSolid(x, y, w, h, solid);
  d.prop(k, x + w / 2, y + h / 2, r, 1, v);
  return true;
}
export const HOME = ["bed", "sofa", "wardrobe", "tv", "table", "stove", "fridge", "bookshelf", "desk", "chair", "bathtub"];
export const SHOP = ["shelf", "shelf", "counter", "crate", "clothes_rack", "plant_pot"];
export const WORK = ["locker", "crate", "desk", "shelf", "barrel", "table"];
export const CABIN = ["bed", "stove", "table", "crate", "bookshelf", "woodpile", "chair"];

/** Fill the space between streets with buildings, some you can enter. */
export function fillLots(d: Draft, tries: number, min: number, max: number, openShare: number, styles: number[], floor: number, kinds: string[][], gap: () => number, htRange: [number, number]) {
  const g = d.rng;
  let n = 0;
  for (let t = 0; t < tries && d.buildings.length < 60; t++) {
    const big = t < tries * 0.4;
    const w = g.int(big ? min + 2 : min, max), h = g.int(big ? min + 2 : min, max - 1);
    const x = g.int(2, d.w - w - 3), y = g.int(2, d.h - h - 3), p = gap();
    if (!d.free(x - p, y - p, w + p * 2, h + p * 2)) continue;
    const style = g.pick(styles);
    if (w >= 7 && h >= 6 && g.chance(openShare)) {
      const k = g.pick(kinds);
      const b = enterable(d, x, y, w, h, floor, k === HOME ? "home" : k === SHOP ? "shop" : "work", style, g.int(2, 3));
      furnish(d, b, k, 0.42);
    } else mass(d, x, y, w, h, g.range(htRange[0], htRange[1]), style);
    n++;
  }
  return n;
}
/** Lamps along streets, spaced out. */
export function streetLamps(d: Draft, k: string, step: number, ht: number, c = 0) {
  const g = d.rng;
  for (let t = 0; t < 700; t++) {
    const x = g.int(2, d.w - 3), y = g.int(2, d.h - 3), i = d.i(x, y);
    if (d.lane[i] !== 1 || d.solid[i] || d.room[i]) continue;
    let next = false;
    for (const [ox, oy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (d.inb(x + ox, y + oy) && d.lane[d.i(x + ox, y + oy)] === 2) next = true;
    if (!next || d.lamps.some((l) => (l.x - x) ** 2 + (l.y - y) ** 2 < step * step)) continue;
    d.block(k, x, y, g.int(0, 3) * Q);
    d.lamps.push({ x: x + 0.5, y: y + 0.5, c, on: g.chance(0.8), ht });
  }
}
export function firebarrels(d: Draft, n: number, k = "firebarrel") {
  const g = d.rng;
  for (let t = 0, made = 0; t < 200 && made < n; t++) {
    const x = g.int(5, d.w - 6), y = g.int(5, d.h - 6);
    if (!d.free(x - 1, y - 1, 3, 3, false) || d.lane[d.i(x, y)] === 2 || d.lamps.some((l) => (l.x - x) ** 2 + (l.y - y) ** 2 < 49)) continue;
    d.block(k, x, y); d.lamps.push({ x: x + 0.5, y: y + 0.5, c: 1, on: true, ht: 1.1 }); made++;
  }
}
export function parkCars(d: Draft, n: number, spots: { x: number; y: number; r: number }[]) {
  const g = d.rng;
  g.shuffle(spots);
  let made = 0;
  for (const s of spots) {
    if (made >= n) break;
    const horiz = Math.abs(dcos(s.r)) > 0.7, w = horiz ? 4 : 2, h = horiz ? 2 : 4;
    const x = Math.floor(s.x - w / 2), y = Math.floor(s.y - h / 2);
    if (!d.free(x, y, w, h, false) || d.hazards.some((z) => (z.x - s.x) ** 2 + (z.y - s.y) ** 2 < 64)) continue;
    d.rectSolid(x, y, w, h, LOW);
    d.hazards.push({ k: "car", x: x + w / 2, y: y + h / 2, r: s.r + (g.chance(0.5) ? Math.PI : 0), tx: g.int(0, 2) });
    made++;
  }
}
export const curb = (s: number, l: number) => l === 1 || (l === 0 && s !== S.water);

// ================================================================== Old Town
export function oldtown(d: Draft) {
  const g = d.rng, cx = d.w / 2 + g.range(-9, 9), cy = d.h / 2 + g.range(-9, 9), R = g.range(7, 10.5);
  const n = g.int(4, 6), off = g.f() * TAU;
  const ends: [number, number][] = [];
  for (let k = 0; k < n; k++) {
    let a = off + (k / n) * TAU + g.range(-0.3, 0.3), x = cx, y = cy;
    const w = g.chance(0.35) ? g.range(1.1, 1.5) : g.range(1.9, 2.8), bend = g.range(-0.05, 0.05);
    for (let s = 0; s < 140; s++) {
      d.brush(x, y, w, S.cobble, S.paving, 1.3);
      a += bend + g.range(-0.07, 0.07);
      x += dcos(a) * 0.7; y += dsin(a) * 0.7;
      if (s === 34) ends.push([x, y]);
      if (x < -1 || y < -1 || x > d.w || y > d.h) break;
    }
  }
  // ring lane, broken in places
  const rr = g.range(19, 25), gapA = g.f() * TAU;
  for (let a = 0; a < TAU; a += 0.025) {
    const da = Math.abs(((a - gapA + TAU * 1.5) % TAU) - Math.PI);
    if (da < 0.35) continue;
    const wob = 1 + 0.12 * dsin(a * 3 + off);
    const x = cx + dcos(a) * rr * wob, y = cy + dsin(a) * rr * wob;
    if (x > 3 && y > 3 && x < d.w - 3 && y < d.h - 3) d.brush(x, y, 1.6, S.cobble, S.paving, 1);
  }
  d.brush(cx, cy, R, S.paving, S.cobble, 1.4);
  for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) if ((x - cx) ** 2 + (y - cy) ** 2 < R * R) d.lane[d.i(x, y)] = 1;
  const fx = Math.floor(cx), fy = Math.floor(cy);
  if (g.chance(0.6)) { d.rectSolid(fx - 2, fy - 2, 5, 5, LOW); d.set(fx - 2, fy - 2, OPEN); d.set(fx + 2, fy - 2, OPEN); d.set(fx - 2, fy + 2, OPEN); d.set(fx + 2, fy + 2, OPEN); d.prop("fountain", fx + 0.5, fy + 0.5); }
  else { d.rectSolid(fx, fy, 2, 2, WALL); d.prop("statue", fx + 1, fy + 1, g.int(0, 3) * Q); }
  for (let k = 0; k < 9; k++) {
    const a = g.f() * TAU, r = R - 1.8, x = Math.floor(cx + dcos(a) * r), y = Math.floor(cy + dsin(a) * r);
    const pk = g.pick(["bench", "planter", "cafe_table", "cafe_table", "market_stall"]);
    if (pk === "market_stall") bigProp(d, pk, x, y, 3, 2, 0, LOW, 1, 0, false); else if (d.free(x - 1, y - 1, 3, 3, false)) d.block(pk, x, y, Q - a);
  }
  fillLots(d, 2600, 6, 12, 0.5, [0, 1, 4], S.wood, [HOME, SHOP, WORK], () => (g.chance(0.5) ? 0 : g.int(1, 2)), [3.2, 5.6]);
  fillLots(d, 2400, 4, 6, 0, [0, 1, 4], S.wood, [WORK], () => (g.chance(0.4) ? 0 : 1), [2.8, 4.6]);
  fillLots(d, 700, 3, 4, 0, [0, 1, 4], S.wood, [WORK], () => 1, [2.7, 2.8]);
  // courtyards
  for (let y = 1; y < d.h - 1; y++) for (let x = 1; x < d.w - 1; x++) { const i = d.i(x, y); if (!d.lane[i] && !d.room[i]) d.surf[i] = g.chance(0.75) ? S.cobble : S.grass; }
  rim(d, "rimhouse", 4);
  streetLamps(d, "lamp_street", 10, 3.4);
  firebarrels(d, 3);
  const spots: { x: number; y: number; r: number }[] = [];
  for (let t = 0; t < 160; t++) { const x = g.int(5, d.w - 6), y = g.int(5, d.h - 6); if (d.lane[d.i(x, y)]) spots.push({ x, y, r: g.int(0, 1) * Q }); }
  parkCars(d, 5, spots);
  clutter(d, [["crate", 3], ["barrel", 2], ["bin", 3], ["trashbags", 3], ["planter", 2], ["bollard", 1], ["handcart", 1], ["rubble", 2], ["newsstand", 1], ["phonebox", 0.6], ["bench", 1.5], ["sandbags", 1], ["sign_post", 1]], 420, curb);
}

// ================================================================== The Rows
export function rows(d: Draft) {
  const g = d.rng;
  const flip = g.chance(0.5); // streets run across or down
  const put = (x: number, y: number, w: number) => (flip ? d.brush(y, x, w, S.asphalt, S.paving, 1.2) : d.brush(x, y, w, S.asphalt, S.paving, 1.2));
  const L = flip ? d.h : d.w, W = flip ? d.w : d.h;
  const streets: number[] = [];
  let p = g.range(9, 14);
  while (p < W - 7) { streets.push(p); p += g.range(19, 25); }
  for (const s of streets) { const amp = g.range(0, 1.6), ph = g.f() * TAU; for (let x = 0; x <= L; x += 0.7) put(x, s + amp * dsin(x * 0.11 + ph), 2.6); }
  for (let k = 0; k <= streets.length; k++) {
    const a = k === 0 ? 0 : streets[k - 1], b = k === streets.length ? W : streets[k];
    const m = g.int(1, 2);
    for (let j = 0; j < m; j++) { const x = g.range(L * (j / m) + 7, L * ((j + 1) / m) - 7); for (let y = a; y <= b; y += 0.7) put(x, y, 2); }
  }
  // houses face the streets, with yards behind
  const lot = (x: number, y: number, w: number, h: number) => (flip ? ([y, x, h, w] as const) : ([x, y, w, h] as const));
  for (const s of streets) for (const side of [-1, 1]) {
    let x = g.range(2, 6);
    while (x < L - 11) {
      const w = g.int(7, 10), h = g.int(6, 8), setb = g.int(5, 6);
      const y = side < 0 ? Math.floor(s - setb - h) : Math.floor(s + setb);
      const [bx, by, bw, bh] = lot(Math.floor(x), y, w, h);
      if (d.free(bx - 1, by - 1, bw + 2, bh + 2)) {
        if (g.chance(0.62)) { const b = enterable(d, bx, by, bw, bh, S.wood, "home", g.pick([2, 2, 1, 0]), g.int(2, 3)); furnish(d, b, HOME, 0.45); }
        else mass(d, bx, by, bw, bh, 2.7, g.pick([2, 1]), "house");
        // yard fences with gaps
        const back = side < 0 ? y - 1 : y + h, dep = g.int(3, 5);
        for (let k = 0; k <= dep; k++) for (const ex of [Math.floor(x) - 1, Math.floor(x) + w]) {
          const [fx, fy] = lot(ex, back + side * k, 1, 1);
          if (g.chance(0.7) && d.free(fx, fy, 1, 1)) d.block(g.chance(0.8) ? "fence" : "hedge", fx, fy, flip ? 0 : Q);
        }
      }
      x += w + g.int(1, 3);
    }
  }
  // homes set back from the street, wherever a block still has room
  for (let t = 0, made = 0; t < 1400 && made < 14; t++) {
    const p2 = t < 700 ? 2 : 1, w = g.int(6, 9), h = g.int(6, 8), x = g.int(2, d.w - w - 3), y = g.int(2, d.h - h - 3);
    if (!d.free(x - p2, y - p2, w + p2 * 2, h + p2 * 2)) continue;
    if (g.chance(0.45)) { const b = enterable(d, x, y, w, h, S.wood, "home", g.pick([2, 2, 1, 0]), 2); furnish(d, b, HOME, 0.45); } else mass(d, x, y, w, h, 2.7, g.pick([2, 1]), "house");
    made++;
  }
  // sheds, garages and hedge lines behind the houses
  for (let t = 0, made = 0; t < 1600 && made < 22; t++) { const w = g.int(3, 6), h = g.int(3, 5), x = g.int(2, d.w - w - 3), y = g.int(2, d.h - h - 3); if (d.free(x - 1, y - 1, w + 2, h + 2)) { mass(d, x, y, w, h, 2.5, g.pick([2, 3]), "shed"); made++; } }
  for (let t = 0, made = 0; t < 500 && made < 11; t++) { const n = g.int(4, 8), v = g.chance(0.5), x = g.int(2, d.w - 11), y = g.int(2, d.h - 11); if (!d.free(x - 1, y - 1, v ? 3 : n + 2, v ? n + 2 : 3)) continue; const hd = g.chance(0.6); for (let k = 0; k < n; k++) d.block(hd ? "hedge" : "fence", v ? x : x + k, v ? y + k : y, v ? Q : 0); made++; }
  for (let t = 0; t < 26; t++) { const x = g.int(3, d.w - 6), y = g.int(3, d.h - 5), k = g.pick(["swing", "tree", "tree", "kennel", "woodpile", "grill"]); if (k === "swing") bigProp(d, k, x, y, 3, 1, 0); else if (k === "tree") { if (d.free(x - 1, y - 1, 3, 3)) d.block("tree_oak", x, y, g.f() * 6, 0, WALL); } else if (d.free(x - 1, y - 1, 3, 3)) d.block(k, x, y, g.int(0, 3) * Q); }
  for (let y = 1; y < d.h - 1; y++) for (let x = 1; x < d.w - 1; x++) if (!d.lane[d.i(x, y)] && !d.room[d.i(x, y)] && g.chance(0.02)) grassPatch(d, x, y, g.int(1, 2));
  rim(d, "tree_oak", 4);
  streetLamps(d, "lamp_street", 12, 3.4);
  firebarrels(d, 3, "grill");
  const spots: { x: number; y: number; r: number }[] = [];
  for (const s of streets) for (let x = 5; x < L - 5; x += 3) for (const o of [-3.4, 3.4, 0.5]) { const [a, b] = flip ? [s + o, x] : [x, s + o]; spots.push({ x: a, y: b, r: flip ? Q : 0 }); }
  parkCars(d, 9, spots);
  clutter(d, [["mailbox", 3], ["bin", 3], ["trashbags", 2], ["hedge", 3], ["crate", 1.5], ["barrel", 1], ["rubble", 1], ["bench", 1], ["bush", 3], ["sandbags", 1], ["jersey", 1.5]], 380, curb);
}
export function grassPatch(d: Draft, cx: number, cy: number, r: number) {
  for (let y = cy - r; y <= cy + r; y++) for (let x = cx - r; x <= cx + r; x++) {
    if (!d.inb(x, y) || (x - cx) ** 2 + (y - cy) ** 2 > r * r + 1) continue;
    const i = d.i(x, y);
    if (!d.solid[i] && !d.room[i] && d.lane[i] !== 2) d.tall[i] = 1;
  }
}

// ================================================================== Container Port
export function port(d: Draft) {
  const g = d.rng;
  for (let i = 0; i < d.surf.length; i++) d.surf[i] = S.concrete;
  const quay = g.int(6, 9), waterSide = g.chance(0.5);
  for (let y = 0; y < quay; y++) for (let x = 0; x < d.w; x++) { const yy = waterSide ? y : d.h - 1 - y; d.surf[d.i(x, yy)] = S.water; d.solid[d.i(x, yy)] = VOID; }
  const y0 = waterSide ? quay : 1, y1 = waterSide ? d.h - 1 : d.h - quay;
  // main road and cross roads
  const road = Math.floor(g.range(y0 + 14, y1 - 14));
  for (let x = 0; x <= d.w; x += 0.7) d.brush(x, road, 2.8, S.asphalt, S.concrete, 1);
  const cross = [g.int(12, Math.floor(d.w * 0.4)), g.int(Math.floor(d.w * 0.6), d.w - 12)];
  for (const c of cross) for (let y = y0; y <= y1; y += 0.7) d.brush(c, y, 2.2, S.asphalt, S.concrete, 1);
  const apron = waterSide ? y0 + 3 : y1 - 4; // quay strip with cranes
  for (let x = 1; x < d.w - 1; x++) for (let k = -3; k <= 3; k++) if (d.inb(x, apron + k)) d.lane[d.i(x, apron + k)] = 1;
  for (let k = 0; k < 2; k++) {
    const cx = Math.floor(d.w * (k ? 0.72 : 0.24) + g.range(-4, 4));
    d.prop("crane", cx, apron + 0.5, 0);
    for (const lx of [-7, 7]) for (const ly of [-1, 1]) d.set(Math.round(cx + lx), apron + ly, LOW);
  }
  // sheds
  for (let t = 0, made = 0; t < 200 && made < 3; t++) {
    const w = g.int(10, 14), h = g.int(8, 11), x = g.int(3, d.w - w - 4), y = g.int(y0 + 7, Math.max(y0 + 8, y1 - h - 3));
    if (!d.free(x - 2, y - 2, w + 4, h + 4)) continue;
    const b = enterable(d, x, y, w, h, S.concrete, "work", 3, 3, 3.4); furnish(d, b, ["crate", "pallet_goods", "barrel", "locker", "shelf", "spool"], 0.38); made++;
  }
  // customs lockups: blank concrete boxes that may turn out to hold something
  for (let t = 0, made = 0; t < 400 && made < 3; t++) { const w = g.int(5, 7), h = g.int(4, 5), x = g.int(4, d.w - w - 5), y = g.int(y0 + 6, Math.max(y0 + 7, y1 - h - 5)); if (!d.free(x - 2, y - 2, w + 4, h + 6)) continue; lockup(d, x, y, w, h, 5, "lockup"); made++; }
  // stacks in lanes, all one way, with random breaks
  const vert = g.chance(0.35), laneW = g.int(3, 4);
  for (let y = y0 + 6; y < y1 - 3; y += (vert ? 6 : 3) + laneW - (g.chance(0.3) ? 1 : 0)) for (let x = 3; x < d.w - 8; ) {
    const w = vert ? 3 : 6, h = vert ? 6 : 3;
    if (g.chance(0.76) && d.free(x, y, w, h)) {
      const two = g.chance(0.38), openC = !two && g.chance(0.14);
      d.rectSolid(x, y, w, h, WALL);
      d.prop(openC ? "container_open" : "container", x + w / 2, y + h / 2, vert ? Q : 0, 1, g.int(0, 7));
      if (two) d.prop("container", x + w / 2, y + h / 2, (vert ? Q : 0) + g.range(-0.03, 0.03), 1, 100 + g.int(0, 7));
      x += w + (g.chance(0.55) ? 0 : g.int(2, 4));
    } else x += g.int(2, 5);
  }
  // loose stacks where the yard is still bare
  for (let t = 0, made = 0, most = g.int(6, 14); t < 500 && made < most; t++) {
    const v = g.chance(vert ? 0.75 : 0.25), w = v ? 3 : 6, h = v ? 6 : 3, x = g.int(3, d.w - w - 4), y = g.int(y0 + 6, y1 - h - 3);
    if (!d.free(x - 2, y - 2, w + 4, h + 4)) continue;
    d.rectSolid(x, y, w, h, WALL); d.prop("container", x + w / 2, y + h / 2, v ? Q : 0, 1, g.int(0, 7)); if (g.chance(0.3)) d.prop("container", x + w / 2, y + h / 2, (v ? Q : 0) + g.range(-0.03, 0.03), 1, 100 + g.int(0, 7)); made++;
  }
  for (let t = 0; t < 14; t++) { const x = g.int(3, d.w - 5), y = g.int(y0 + 2, y1 - 3); bigProp(d, "forklift", x, y, 2, 1, g.int(0, 1) * Math.PI, LOW, 1, 0, false); if (t > 3) break; }
  for (let x = 4; x < d.w - 4; x += g.int(5, 8)) { const y = waterSide ? y0 : y1 - 1; if (!d.sol(x, y)) d.block("quay_bollard", x, y); }
  rim(d, "container", 6);
  streetLamps(d, "floodlight", 12, 2.2, 2);
  for (let t = 0, m = 0; t < 200 && m < 6; t++) { const x = g.int(3, d.w - 4), y = g.int(y0 + 1, y1 - 2); if (d.free(x - 1, y - 1, 3, 3, false) && !d.lamps.some((l) => (l.x - x) ** 2 + (l.y - y) ** 2 < 100)) { d.block("floodlight", x, y, g.int(0, 3) * Q); d.lamps.push({ x: x + 0.5, y: y + 0.5, c: 2, on: true, ht: 2.2 }); m++; } }
  firebarrels(d, 2);
  const spots: { x: number; y: number; r: number }[] = [];
  for (let x = 6; x < d.w - 6; x += 5) spots.push({ x, y: road + 0.5, r: 0 });
  parkCars(d, 3, spots);
  clutter(d, [["pallet", 3], ["pallet_goods", 4], ["spool", 3], ["barrel", 3], ["crate", 3], ["jersey", 2], ["sandbags", 1], ["bollard", 1], ["rubble", 1]], 420, (s) => s !== S.water);
}

// ================================================================== Switchyard
export function switchyard(d: Draft) {
  const g = d.rng;
  for (let i = 0; i < d.surf.length; i++) d.surf[i] = S.gravel;
  const tracks: number[] = [];
  let y = g.int(8, 11);
  while (y < d.h - 8) { tracks.push(y); y += g.pick([5, 6, 7, 11, 13]); }
  const liveN = Math.max(2, Math.floor(tracks.length * 0.45));
  const live = new Set(g.shuffle(tracks.map((_, i) => i)).slice(0, liveN));
  tracks.forEach((ty, i) => {
    for (let x = 0; x < d.w; x++) for (let k = -1; k <= 1; k++) d.lane[d.i(x, ty + k)] = 2;
    for (let x = 2; x <= d.w; x += 4) d.prop("rail", x, ty + 0.5, 0);
    if (live.has(i)) d.rails.push({ y: ty + 0.5, first: g.range(14, 34), every: g.range(26, 38), dir: g.chance(0.5) ? 1 : -1, live: true });
    else {
      // parked wagons with gaps to cross
      let x = g.int(3, 9);
      while (x < d.w - 14) {
        if (g.chance(0.72)) { const flat = g.chance(0.35); d.rectSolid(x, ty - 1, 12, 3, flat ? LOW : WALL); d.prop(flat ? "flatwagon" : "wagon", x + 6, ty + 0.5, 0, 1, g.int(0, 3)); x += 12 + (g.chance(0.4) ? 1 : g.int(3, 7)); }
        else x += g.int(5, 10);
      }
      if (!d.sol(2, ty)) d.block("buffer", 2, ty, Q);
    }
  });
  // service roads across the tracks
  for (const f of [g.range(0.18, 0.35), g.range(0.62, 0.84)]) for (let yy = 0; yy <= d.h; yy += 0.7) {
    const x = d.w * f, r = 2;
    for (let a = Math.floor(x - r); a <= x + r; a++) { const i = d.inb(a, Math.floor(yy)) ? d.i(a, Math.floor(yy)) : -1; if (i >= 0) { d.surf[i] = S.asphalt; if (d.lane[i] !== 2) d.lane[i] = 1; } }
  }
  // sheds and huts between tracks
  for (let t = 0, made = 0; t < 1500 && made < 14; t++) {
    const big = t < 700, w = big ? g.int(7, 13) : g.int(4, 8), h = big ? g.int(5, 9) : g.int(3, 6), x = g.int(3, d.w - w - 4), yy = g.int(2, d.h - h - 3);
    if (!d.free(x - 1, yy - 1, w + 2, h + 2)) continue;
    if (h >= 6 && g.chance(0.7)) { const b = enterable(d, x, yy, w, h, S.concrete, "work", g.pick([3, 0, 5]), 3); furnish(d, b, WORK, 0.4); } else mass(d, x, yy, w, h, g.range(2.8, 4), g.pick([3, 0, 5]));
    made++;
  }
  rim(d, "noisewall", 4);
  for (const r of d.rails) for (const x of [0, d.w - 1]) for (let k = -1; k <= 1; k++) d.set(x, Math.floor(r.y) + k, OPEN);
  for (let t = 0, m = 0; t < 400 && m < 16; t++) { const x = g.int(3, d.w - 4), yy = g.int(3, d.h - 4); if (d.free(x - 1, yy - 1, 3, 3) && !d.lamps.some((l) => (l.x - x) ** 2 + (l.y - yy) ** 2 < 90)) { const s = g.chance(0.3); d.block(s ? "signal" : "lamp_street", x, yy, g.int(0, 3) * Q); d.lamps.push({ x: x + 0.5, y: yy + 0.5, c: s ? 3 : 0, on: g.chance(0.85), ht: 3.4 }); m++; } }
  firebarrels(d, 3);
  clutter(d, [["sleepers", 2], ["barrel", 3], ["crate", 3], ["handcart", 2], ["jersey", 1], ["spool", 1], ["rubble", 2], ["sandbags", 1], ["bush", 2], ["pallet_goods", 1]], 330, (_, l) => l !== 2);
  for (let k = 0; k < 14; k++) grassPatch(d, g.int(3, d.w - 4), g.int(3, d.h - 4), 1);
}

// ================================================================== Pinewood
export function pinewood(d: Draft) {
  const g = d.rng, n = d.w * d.h;
  for (let i = 0; i < n; i++) d.surf[i] = S.grass;
  // cellular automata: 1 = trees
  let a = new Uint8Array(n);
  const dens = g.range(0.4, 0.45);
  for (let i = 0; i < n; i++) a[i] = g.chance(dens) ? 1 : 0;
  for (let it = 0; it < 5; it++) {
    const b = new Uint8Array(n);
    for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) {
      let c = 0;
      for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) { const xx = x + ox, yy = y + oy; if (xx < 0 || yy < 0 || xx >= d.w || yy >= d.h || a[yy * d.w + xx]) c++; }
      b[y * d.w + x] = c >= 5 ? 1 : 0;
    }
    a = b;
  }
  for (let i = 0; i < n; i++) if (a[i]) d.solid[i] = WALL;
  const carve = (x: number, y: number, r: number) => { for (let b = Math.floor(y - r); b <= y + r; b++) for (let c = Math.floor(x - r); c <= x + r; c++) if (c > 0 && b > 0 && c < d.w - 1 && b < d.h - 1 && (c + 0.5 - x) ** 2 + (b + 0.5 - y) ** 2 <= r * r) d.solid[d.i(c, b)] = OPEN; };
  // clearings joined by trails
  const cl: { x: number; y: number; r: number }[] = [];
  for (let t = 0; t < 400 && cl.length < 8; t++) { const r = g.range(5, 9), x = g.range(r + 3, d.w - r - 3), y = g.range(r + 3, d.h - r - 3); if (!cl.some((c) => (c.x - x) ** 2 + (c.y - y) ** 2 < (c.r + r + 4) ** 2)) cl.push({ x, y, r }); }
  for (const c of cl) carve(c.x, c.y, c.r);
  const trail = (p: { x: number; y: number }, q: { x: number; y: number }) => {
    let x = p.x, y = p.y, w = 0;
    for (let s = 0; s < 260; s++) {
      const dx = q.x - x, dy = q.y - y, L = Math.sqrt(dx * dx + dy * dy);
      if (L < 1.2) break;
      w = w * 0.92 + g.range(-0.25, 0.25);
      x += (dx / L) * 0.7 - (dy / L) * w * 0.7; y += (dy / L) * 0.7 + (dx / L) * w * 0.7;
      carve(x, y, 1.9);
      for (let b = Math.floor(y - 1); b <= y + 1; b++) for (let c = Math.floor(x - 1); c <= x + 1; c++) if (d.inb(c, b)) { d.surf[d.i(c, b)] = S.dirt; d.lane[d.i(c, b)] = 1; }
    }
  };
  for (let k = 1; k < cl.length; k++) { let best = 0; for (let j = 1; j < k; j++) if ((cl[j].x - cl[k].x) ** 2 + (cl[j].y - cl[k].y) ** 2 < (cl[best].x - cl[k].x) ** 2 + (cl[best].y - cl[k].y) ** 2) best = j; trail(cl[k], cl[best]); }
  for (let k = 0; k < 4; k++) { const p = g.pick(cl), q = g.pick(cl); if (p !== q) trail(p, q); }
  for (let k = 0; k < 4; k++) { const p = g.pick(cl), s = g.int(0, 3); trail(p, s === 0 ? { x: 2, y: g.range(6, d.h - 6) } : s === 1 ? { x: d.w - 2, y: g.range(6, d.h - 6) } : s === 2 ? { x: g.range(6, d.w - 6), y: 2 } : { x: g.range(6, d.w - 6), y: d.h - 2 }); }
  cl.forEach((c, k) => {
    const x = Math.floor(c.x), y = Math.floor(c.y);
    const w = g.int(7, 9), h = g.int(6, 7);
    if (c.r > 6 && k < 5 && d.free(x - 4, y - 4, w + 2, h + 2, false)) { const b = enterable(d, x - 3, y - 3, w, h, S.wood, "cabin", 2, 2); furnish(d, b, CABIN, 0.45); }
    else { bigProp(d, "tent", x - 4, y - 3, 3, 3, g.range(-0.3, 0.3), WALL, 0, 0, false); bigProp(d, "picnic", x + 2, y + 1, 2, 2, 0, LOW, 0, 0, false); }
    if (d.free(x + 4, y - 3, 1, 1, false)) { d.block("campfire", x + 4, y - 3); d.lamps.push({ x: x + 4.5, y: y - 2.5, c: 1, on: true, ht: 0.8 }); }
  });
  // shut-up huts at the edge of the trees, facing a clearing or a trail
  for (let t = 0, made = 0; t < 3000 && made < 3; t++) {
    const w = g.int(5, 7), h = g.int(4, 5), x = g.int(3, d.w - w - 4), y = g.int(3, d.h - h - 7); let trees = 0, clean = true, front = 0;
    for (let b = y; b < y + h + 2 && clean; b++) for (let c = x; c < x + w; c++) { const i = d.i(c, b); if (d.room[i] || d.keep[i] || (b < y + h && d.lane[i]) || d.solid[i] === LOW) clean = false; else if (b < y + h && d.solid[i]) trees++; }
    for (let c = x + 1; c < x + w - 1; c++) if (!d.sol(c, y + h + 2) && !d.sol(c, y + h + 3)) front++;
    if (!clean || trees < w * h * 0.7 || front < w - 2 || d.props.some((p) => p.x > x - 2 && p.x < x + w + 2 && p.y > y - 2 && p.y < y + h + 2) || d.buildings.some((b) => (b.x - x) ** 2 + (b.y - y) ** 2 < 144)) continue;
    for (let b = y + h; b < y + h + 2; b++) for (let c = x + 1; c < x + w - 1; c++) { d.set(c, b, OPEN); d.surf[d.i(c, b)] = S.dirt; }
    lockup(d, x, y, w, h, 2, "cabin"); made++;
  }
  // trees where the solid mass is, dense at its edge
  for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) {
    const i = d.i(x, y);
    if (d.room[i]) continue;
    if (x === 0 || y === 0 || x === d.w - 1 || y === d.h - 1) d.solid[i] = d.lane[i] ? d.solid[i] : WALL;
    if (d.solid[i] !== WALL) { if (g.chance(0.016)) grassPatch(d, x, y, g.int(1, 2)); continue; }
    if (d.props.some((p) => p.k === "tent" && Math.abs(p.x - x - 0.5) < 2 && Math.abs(p.y - y - 0.5) < 2)) continue;
    let edge = false;
    for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) if (d.inb(x + ox, y + oy) && !d.solid[d.i(x + ox, y + oy)]) edge = true;
    if (edge ? g.chance(0.55) : g.chance(0.16)) d.prop(g.pick(["pine_a", "pine_b", "pine_c", "pine_a", "pine_b"]), x + g.range(0.3, 0.7), y + g.range(0.3, 0.7), g.f() * TAU, g.range(0.8, 1.15), g.int(0, 3));
    else if (edge) d.prop(g.pick(["bush", "rock_a", "bush", "deadtree", "rock_b"]), x + 0.5, y + 0.5, g.f() * TAU, g.range(0.9, 1.3));
  }
  for (let t = 0; t < 8; t++) bigProp(d, "log", g.int(3, d.w - 6), g.int(3, d.h - 4), 3, 1, 0, LOW, 1);
  clutter(d, [["stump", 4], ["rock_a", 3], ["rock_b", 3], ["bush", 3], ["woodpile", 2], ["crate", 1.5], ["barrel", 1.5]], 300, () => true);
  for (let t = 0; t < 120; t++) { const x = g.int(2, d.w - 3), y = g.int(2, d.h - 3); if (!d.sol(x, y) && !d.room[d.i(x, y)]) d.prop("fern", x + g.f(), y + g.f(), g.f() * TAU, g.range(0.7, 1.2)); }
}

/** Back rooms open into the shop next door, and some shops share a second way through. */
export function joinShops(d: Draft, shops: Building[]) {
  const g = d.rng, open = (b: Building) => d.props.some((p) => p.k === "doorway" && p.v === b.id);
  const link = (a: Building, b: Building): boolean => {
    const spots: [number, number, boolean, number, number][] = []; // first cell in a's wall, wall runs across, step into b's wall
    const ok = (x: number, y: number, ox: number, oy: number) => d.sol(x - ox, y - oy) === OPEN && d.sol(x - ox * 2, y - oy * 2) === OPEN && d.sol(x + ox * 2, y + oy * 2) === OPEN && d.sol(x + ox * 3, y + oy * 3) === OPEN;
    for (const [side, oy] of [[a.y + a.h === b.y, 1], [b.y + b.h === a.y, -1]] as const) if (side) { const y = oy > 0 ? a.y + a.h - 1 : a.y; for (let x = Math.max(a.x, b.x) + 1; x < Math.min(a.x + a.w, b.x + b.w) - 2; x++) if (ok(x, y, 0, oy) && ok(x + 1, y, 0, oy)) spots.push([x, y, true, 0, oy]); }
    for (const [side, ox] of [[a.x + a.w === b.x, 1], [b.x + b.w === a.x, -1]] as const) if (side) { const x = ox > 0 ? a.x + a.w - 1 : a.x; for (let y = Math.max(a.y, b.y) + 1; y < Math.min(a.y + a.h, b.y + b.h) - 2; y++) if (ok(x, y, ox, 0) && ok(x, y + 1, ox, 0)) spots.push([x, y, false, ox, 0]); }
    if (!spots.length) return false;
    const [x, y, across, ox, oy] = g.pick(spots);
    doorAt(d, a.id, x, y, across); doorAt(d, b.id, x + ox, y + oy, across);
    return true;
  };
  const done = new Set(shops.filter(open).map((b) => b.id));
  for (let more = true; more; ) {
    more = false;
    for (const a of shops) if (!done.has(a.id)) for (const b of g.shuffle([...shops])) if (done.has(b.id) && link(a, b)) { done.add(a.id); more = true; break; }
  }
  for (const a of shops) if (g.chance(0.3)) for (const b of g.shuffle([...shops])) if (b !== a && done.has(b.id) && link(a, b)) break;
}

// ================================================================== The Galleria
export function galleria(d: Draft) {
  const g = d.rng;
  for (let i = 0; i < d.surf.length; i++) { d.surf[i] = S.tile; }
  for (let x = 0; x < d.w; x++) { d.set(x, 0, WALL); d.set(x, d.h - 1, WALL); }
  for (let y = 0; y < d.h; y++) { d.set(0, y, WALL); d.set(d.w - 1, y, WALL); }
  const aw = g.int(15, 21), ah = g.int(13, 18), ax = Math.floor((d.w - aw) / 2 + g.range(-7, 7)), ay = Math.floor((d.h - ah) / 2 + g.range(-7, 7));
  const hall: [number, number, number, number][] = [[ax, ay, aw, ah]];
  const hw = g.int(5, 6);
  const hy = ay + g.int(2, ah - hw - 2), vx = ax + g.int(2, aw - hw - 2);
  hall.push([1, hy, d.w - 2, hw], [vx, 1, hw, d.h - 2]);
  if (g.chance(0.75)) hall.push([g.chance(0.5) ? g.int(3, 7) : d.w - g.int(9, 13), 1, 4, d.h - 2]);
  if (g.chance(0.75)) hall.push([1, g.chance(0.5) ? g.int(3, 7) : d.h - g.int(9, 13), d.w - 2, 4]);
  for (const [x, y, w, h] of hall) for (let b = y; b < y + h; b++) for (let a = x; a < x + w; a++) if (d.inb(a, b)) d.lane[d.i(a, b)] = 1;
  // split what is left into shops
  const cells: [number, number, number, number][] = [];
  const split = (x: number, y: number, w: number, h: number) => {
    const wide = w > h;
    if ((wide ? w : h) > 15 || ((wide ? w : h) > 11 && g.chance(0.5))) {
      const c = g.int(6, (wide ? w : h) - 6);
      if (wide) { split(x, y, c, h); split(x + c, y, w - c, h); } else { split(x, y, w, c); split(x, y + c, w, h - c); }
    } else if (w >= 5 && h >= 5) cells.push([x, y, w, h]);
  };
  const used = new Uint8Array(d.w * d.h);
  for (let y = 1; y < d.h - 1; y++) for (let x = 1; x < d.w - 1; x++) {
    if (d.lane[d.i(x, y)] || used[d.i(x, y)]) continue;
    let w = 0; while (x + w < d.w - 1 && !d.lane[d.i(x + w, y)] && !used[d.i(x + w, y)]) w++;
    let h = 1; grow: while (y + h < d.h - 1) { for (let k = 0; k < w; k++) if (d.lane[d.i(x + k, y + h)] || used[d.i(x + k, y + h)]) break grow; h++; }
    for (let b = 0; b < h; b++) for (let k = 0; k < w; k++) used[d.i(x + k, y + b)] = 1;
    if (w >= 5 && h >= 5) split(x, y, w, h);
    else if (w < 5 || h < 5) { for (let b = 0; b < h; b++) for (let k = 0; k < w; k++) { d.lane[d.i(x + k, y + b)] = 1; } }
  }
  // every shop starts as solid mass, so a door can only open onto a hall or a finished shop
  for (const [x, y, w, h] of cells) d.rectSolid(x, y, w, h, WALL);
  // one or two small ones on a hall never opened: their shutters are walled up
  const dark = new Set<number>(), order = g.shuffle(cells.map((_, i) => i)), hallAt = (x: number, y: number) => d.inb(x, y) && d.lane[d.i(x, y)] > 0;
  for (const side of [0, 1, -1]) for (const k of order) { // the south wall on a hall, or else a side wall
    const [x, y, w, h] = cells[k]; if (w > 8 || h > 8 || dark.size >= 2 || dark.has(k)) continue; let on = true;
    if (side) for (let q = y + 1; q < y + h - 1; q++) { const a = side > 0 ? x + w : x - 1; if (!hallAt(a, q) || !hallAt(a + side, q)) on = false; } else for (let q = x + 1; q < x + w - 1; q++) if (!hallAt(q, y + h) || !hallAt(q, y + h + 1)) on = false;
    if (on) dark.add(k);
  }
  for (const k of dark) lockup(d, ...cells[k], 5, "store");
  const shops = cells.filter((_, i) => !dark.has(i)).map(([x, y, w, h]) => {
    const kind = g.pick(["shop", "shop", "wear", "food", "store"]);
    d.rectSolid(x, y, w, h, OPEN);
    return enterable(d, x, y, w, h, kind === "food" ? S.tile : S.wood, kind, g.pick([4, 4, 5]), g.int(2, 3));
  });
  joinShops(d, shops);
  for (const b of shops) {
    const { x, y, w, h, kind } = b;
    furnish(d, b, kind === "wear" ? ["clothes_rack", "mannequin", "clothes_rack", "counter"] : kind === "food" ? ["counter", "stove", "table", "fridge"] : kind === "store" ? ["crate", "locker", "shelf", "barrel"] : SHOP, 0.5);
    // racks down the middle of big shops
    if (w >= 9 && h >= 8) for (let a = x + 3; a < x + w - 3; a++) if (g.chance(0.6) && !d.sol(a, y + (h >> 1)) && !d.sol(a, y + (h >> 1) - 1) && !d.sol(a, y + (h >> 1) + 1)) d.block(kind === "wear" ? "clothes_rack" : "shelf", a, y + (h >> 1), 0);
  }
  // atrium
  const mx = ax + (aw >> 1), my = ay + (ah >> 1);
  if (g.chance(0.6)) { d.rectSolid(mx - 2, my - 2, 5, 5, LOW); d.prop("fountain", mx + 0.5, my + 0.5); } else bigProp(d, "kiosk", mx - 1, my - 1, 2, 2, 0, WALL, 1, 0, false);
  for (let t = 0; t < 60; t++) { const [hx, hy2, hw2, hh] = g.pick(hall), x = g.int(hx + 1, hx + hw2 - 3), y = g.int(hy2 + 1, hy2 + hh - 3); if (t < 12 && d.inb(x + 3, y + 3) && d.free(x - 1, y - 1, 4, 4, false) && hw2 > 5 && hh > 5) bigProp(d, "kiosk", x, y, 2, 2, g.int(0, 3) * Q, WALL, 1, 0, false); }
  for (let t = 0, m = 0; t < 500 && m < 24; t++) { const x = g.int(2, d.w - 3), y = g.int(2, d.h - 3); if (!d.sol(x, y) && !d.lamps.some((l) => (l.x - x - 0.5) ** 2 + (l.y - y - 0.5) ** 2 < 95)) { d.lamps.push({ x: x + 0.5, y: y + 0.5, c: 2, on: g.chance(0.6), ht: 2.8 }); m++; } }
  clutter(d, [["bench_mall", 3], ["plant_pot", 4], ["bin", 2], ["vending", 1.5], ["crate", 1.5], ["rubble", 1.5], ["mannequin", 1], ["sandbags", 1], ["trashbags", 1.5]], 260, (_, l) => l === 1);
}
