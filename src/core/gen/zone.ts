import type { MoodId } from "../levels";
import type { Stop } from "./stops";
import { Rng } from "../rng";
import type { BiomeId, FoeId, JobId, RuleId } from "../data";
import type { ModeId } from "../modes";
import type { OddId } from "../deep";

/** What a cell blocks. */
export const OPEN = 0, WALL = 1, LOW = 2, VOID = 3;
/** Ground surface, for drawing and footsteps. */
export const S = { grass: 0, asphalt: 1, paving: 2, wood: 3, tile: 4, dirt: 5, gravel: 6, concrete: 7, cobble: 8, water: 9, mud: 10, sand: 11 } as const;

export interface Building { id: number; x: number; y: number; w: number; h: number; ht: number; style: number; open: boolean; kind: string }
export interface Prop { k: string; x: number; y: number; r: number; s: number; v: number }
/** wall: a cracked stretch a blast opens. fall: something tall that comes down along r and stays there. hydrant: floods the ground around it. */
export type HazardKind = "drum" | "car" | "cable" | "oil" | "crane" | "gas" | "wall" | "fall" | "hydrant";
export interface HazardDef { k: HazardKind; x: number; y: number; r: number; tx?: number; ty?: number; /** the cells it opens or covers */ cells?: number[] }
/** Things that can be brought down, by place: the model, its size and how far it reaches. */
export const FALLS: Record<BiomeId, { n: string; s: number; len: number }> = { oldtown: { n: "statue", s: 1.35, len: 4 }, rows: { n: "tree_oak", s: 0.95, len: 5 }, port: { n: "floodlight", s: 2.1, len: 5 }, switchyard: { n: "signal", s: 1.4, len: 5 }, pinewood: { n: "pine_b", s: 0.95, len: 6 }, galleria: { n: "statue", s: 1.2, len: 3 } };
export interface Rail { y: number; first: number; every: number; dir: 1 | -1; live: boolean }
export interface Cache { x: number; y: number; k: "meds" | "scrap" | "find"; /** behind a wall only a blast opens */ sealed?: boolean }
/** A small room with no way in but one cracked wall. wall: its number in hazards. x, y, w, h: the building, walls included. */
export interface Sealed { x: number; y: number; w: number; h: number; wall: number }
export interface Site { k: string; x: number; y: number }
export interface Lamp { x: number; y: number; /** 0 street, 1 fire, 2 cold white, 3 red signal, 4 a small warm one in a sealed room */ c: number; on: boolean; ht: number }
export interface FoeSpawn { k: string; x: number; y: number; sleep: boolean }

export interface ZoneSpec { seed: number; biome: BiomeId; job: JobId; rules: RuleId[]; line: number; mix: number; time: number; size?: number; /** which street plan, see levels.ts. The place's first one when missing */ layout?: string; /** what its hazards are like */ mood?: MoodId; /** which stop of the ride, from 0 */ stop?: number; /** a side ride with rules of its own, see modes.ts */ play?: ModeId; /** who waits at the terminus, see bossOf in lines.ts */ boss?: FoeId; /** the enemy this line is known for: more of them */ foe?: FoeId; /** how deep in the Deep Line, what is strange there, and who hunts: see deep.ts */ depth?: number; odds?: OddId[]; hunter?: FoeId }

export interface Zone {
  spec: ZoneSpec; tries: number; narrow: boolean;
  w: number; h: number;
  solid: Uint8Array; surf: Uint8Array; room: Uint8Array; tall: Uint8Array; lane: Uint8Array;
  buildings: Building[]; props: Prop[]; hazards: HazardDef[]; rails: Rail[]; caches: Cache[]; sites: Site[]; sides: Site[]; lamps: Lamp[];
  /** loot rooms to blast open: nothing the job needs is ever in one */ sealed: Sealed[];
  foes: FoeSpawn[]; edges: { x: number; y: number }[]; gathers: { x: number; y: number; c: number }[];
  start: { x: number; y: number }; exit: { x: number; y: number };
  /** the tram stops they stand at. start is null when you came on foot */ stops?: { start: Stop | null; exit: Stop };
}

/** Mutable canvas the generators draw on. */
export class Draft {
  w: number; h: number; solid: Uint8Array; surf: Uint8Array; room: Uint8Array; tall: Uint8Array; lane: Uint8Array;
  /** cells in front of and behind doorways, where nothing solid may stand */
  keep: Uint8Array;
  buildings: Building[] = []; props: Prop[] = []; hazards: HazardDef[] = []; rails: Rail[] = []; caches: Cache[] = []; sites: Site[] = []; sides: Site[] = []; lamps: Lamp[] = []; sealed: Sealed[] = [];
  constructor(w: number, h: number, public rng: Rng, ground: number) {
    this.w = w; this.h = h;
    const n = w * h;
    this.solid = new Uint8Array(n); this.surf = new Uint8Array(n).fill(ground);
    this.room = new Uint8Array(n); this.tall = new Uint8Array(n); this.lane = new Uint8Array(n); this.keep = new Uint8Array(n);
  }
  i(x: number, y: number) { return y * this.w + x; }
  inb(x: number, y: number) { return x >= 0 && y >= 0 && x < this.w && y < this.h; }
  sol(x: number, y: number) { return this.inb(x, y) ? this.solid[y * this.w + x] : WALL; }
  set(x: number, y: number, v: number) { if (this.inb(x, y)) this.solid[y * this.w + x] = v; }
  paint(x: number, y: number, v: number) { if (this.inb(x, y)) this.surf[y * this.w + x] = v; }
  rectSurf(x: number, y: number, w: number, h: number, v: number) { for (let b = y; b < y + h; b++) for (let a = x; a < x + w; a++) this.paint(a, b, v); }
  rectSolid(x: number, y: number, w: number, h: number, v: number) { for (let b = y; b < y + h; b++) for (let a = x; a < x + w; a++) this.set(a, b, v); }
  /** is the rectangle inside the zone and free of solids, rooms and lanes */
  free(x: number, y: number, w: number, h: number, lanes = true) {
    if (x < 1 || y < 1 || x + w > this.w - 1 || y + h > this.h - 1) return false;
    for (let b = y; b < y + h; b++) for (let a = x; a < x + w; a++) {
      const i = b * this.w + a;
      if (this.solid[i] || this.room[i] || this.keep[i] || (lanes && this.lane[i])) return false;
    }
    return true;
  }
  /** round brush for streets: marks lane and paints surface, with a paving rim */
  brush(cx: number, cy: number, r: number, surf: number, rim: number, rimW: number) {
    const R = r + rimW;
    for (let y = Math.floor(cy - R); y <= cy + R; y++) for (let x = Math.floor(cx - R); x <= cx + R; x++) {
      if (!this.inb(x, y)) continue;
      const dx = x + 0.5 - cx, dy = y + 0.5 - cy, d = dx * dx + dy * dy, i = y * this.w + x;
      if (d <= r * r) { this.surf[i] = surf; this.lane[i] = 2; }
      else if (d <= R * R && this.lane[i] !== 2) { this.surf[i] = rim; this.lane[i] = 1; }
    }
  }
  prop(k: string, x: number, y: number, r = 0, s = 1, v = 0) { this.props.push({ k, x, y, r, s, v }); }
  /** low cover that takes up one cell */
  block(k: string, x: number, y: number, r = 0, v = 0, solid = LOW, s = 1) {
    if (!this.inb(x, y) || this.solid[this.i(x, y)] || this.keep[this.i(x, y)]) return false;
    this.set(x, y, solid);
    this.prop(k, x + 0.5, y + 0.5, r, s, v);
    return true;
  }
}

const Q = Math.PI / 2;

/** A building you can walk into: ring of wall cells, openings on several sides, a partition when large. */
export function enterable(d: Draft, x: number, y: number, w: number, h: number, floor: number, kind: string, style: number, doors = 2, ht = 2.7): Building {
  const id = d.buildings.length + 1;
  const b: Building = { id, x, y, w, h, ht, style, open: true, kind };
  d.buildings.push(b);
  const g = d.rng;
  for (let b2 = y; b2 < y + h; b2++) for (let a = x; a < x + w; a++) {
    const i = d.i(a, b2);
    d.room[i] = id; d.surf[i] = floor;
    if (a === x || b2 === y || a === x + w - 1 || b2 === y + h - 1) d.solid[i] = WALL;
  }
  // partition with a doorway
  if (w >= 10 && h >= 6) {
    const px = x + g.int(4, w - 5);
    for (let b2 = y + 1; b2 < y + h - 1; b2++) d.set(px, b2, WALL);
    const dy = y + g.int(1, h - 4);
    gapAt(d, px, dy, false);
  } else if (h >= 10 && w >= 6) {
    const py = y + g.int(4, h - 5);
    for (let a = x + 1; a < x + w - 1; a++) d.set(a, py, WALL);
    const dx = x + g.int(1, w - 4);
    gapAt(d, dx, py, true);
  }
  const sides = g.shuffle([0, 1, 2, 3]);
  let made = 0;
  for (const s of sides) {
    if (made >= doors) break;
    const horiz = s < 2, span = horiz ? w : h;
    if (span < 5) continue;
    const spots: number[] = [];
    for (let o = 1; o < span - 2; o++) {
      const cells = horiz
        ? [[x + o, s === 0 ? y : y + h - 1, 0, s === 0 ? -1 : 1], [x + o + 1, s === 0 ? y : y + h - 1, 0, s === 0 ? -1 : 1]]
        : [[s === 2 ? x : x + w - 1, y + o, s === 2 ? -1 : 1, 0], [s === 2 ? x : x + w - 1, y + o + 1, s === 2 ? -1 : 1, 0]];
      let ok = true;
      for (const [cx, cy, ox, oy] of cells) {
        if (d.sol(cx + ox, cy + oy) || d.sol(cx + ox * 2, cy + oy * 2)) ok = false; // outside must be open
        if (d.sol(cx - ox, cy - oy)) ok = false; // and so must inside
      }
      if (ok) spots.push(o);
    }
    if (!spots.length) continue;
    const o = g.pick(spots);
    if (horiz) doorAt(d, id, x + o, s === 0 ? y : y + h - 1, true); else doorAt(d, id, s === 2 ? x : x + w - 1, y + o, false);
    made++;
  }
  return b;
}

/** A two-wide gap in a wall, kept clear for two cells on both sides. */
function gapAt(d: Draft, x: number, y: number, across: boolean) {
  for (let k = 0; k < 2; k++) {
    const cx = across ? x + k : x, cy = across ? y : y + k;
    d.set(cx, cy, OPEN);
    for (let q = -2; q <= 2; q++) { const a = across ? cx : cx + q, b = across ? cy + q : cy; if (d.inb(a, b)) d.keep[d.i(a, b)] = 1; }
  }
}
/** Opens a two-wide doorway and keeps both sides of it clear. (x, y) is its first cell; across = the wall runs left to right. */
export function doorAt(d: Draft, id: number, x: number, y: number, across: boolean) {
  gapAt(d, x, y, across);
  if (across) d.prop("doorway", x + 1, y + 0.5, 0, 1, id); else d.prop("doorway", x + 0.5, y + 1, Q, 1, id);
}

/** Furniture inside a building, never in front of an opening. */
export function furnish(d: Draft, b: Building, set: string[], density: number) {
  const g = d.rng;
  for (let y = b.y + 1; y < b.y + b.h - 1; y++) for (let x = b.x + 1; x < b.x + b.w - 1; x++) {
    if (d.sol(x, y)) continue;
    const n = d.sol(x, y - 1) === WALL, s = d.sol(x, y + 1) === WALL, w = d.sol(x - 1, y) === WALL, e = d.sol(x + 1, y) === WALL;
    if (!(n || s || w || e)) continue;
    let near = false; // keep openings clear
    for (let oy = -2; oy <= 2 && !near; oy++) for (let ox = -2; ox <= 2; ox++) {
      const xx = x + ox, yy = y + oy;
      const edge = xx === b.x || yy === b.y || xx === b.x + b.w - 1 || yy === b.y + b.h - 1;
      if (edge && d.inb(xx, yy) && d.room[d.i(xx, yy)] === b.id && !d.sol(xx, yy)) { near = true; break; }
    }
    if (near || !g.chance(density)) continue;
    // never seal a one-wide gap
    const openN = (d.sol(x - 1, y) ? 0 : 1) + (d.sol(x + 1, y) ? 0 : 1) + (d.sol(x, y - 1) ? 0 : 1) + (d.sol(x, y + 1) ? 0 : 1);
    if (openN < 2) continue;
    if ((d.sol(x - 1, y) && d.sol(x + 1, y)) || (d.sol(x, y - 1) && d.sol(x, y + 1))) continue;
    d.block(g.pick(set), x, y, n ? 0 : s ? Math.PI : w ? Q : -Q, g.int(0, 3));
  }
}

/** A building that is only a mass to walk around. */
export function mass(d: Draft, x: number, y: number, w: number, h: number, ht: number, style: number, kind = "block"): Building {
  const id = d.buildings.length + 1;
  const b: Building = { id, x, y, w, h, ht, style, open: false, kind };
  d.buildings.push(b);
  for (let b2 = y; b2 < y + h; b2++) for (let a = x; a < x + w; a++) { d.solid[d.i(a, b2)] = WALL; d.room[d.i(a, b2)] = id; }
  return b;
}

/** A closed building that would make a good sealed room: small, with the ground before its south wall kept clear. */
export function lockup(d: Draft, x: number, y: number, w: number, h: number, style: number, kind: string): Building {
  const b = mass(d, x, y, w, h, 2.7, style, kind);
  for (let q = y + h; q < y + h + 2; q++) for (let p = x + 1; p < x + w - 1; p++) if (d.inb(p, q)) d.keep[d.i(p, q)] = 1;
  return b;
}

/** Scatter single-cell clutter on open ground without closing any path. */
export function clutter(d: Draft, kinds: [string, number][], tries: number, okSurf: (s: number, lane: number) => boolean) {
  const g = d.rng;
  for (let t = 0; t < tries; t++) {
    const x = g.int(2, d.w - 3), y = g.int(2, d.h - 3), i = d.i(x, y);
    if (d.solid[i] || d.room[i] || !okSurf(d.surf[i], d.lane[i])) continue;
    let blocked = 0;
    for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) if ((ox || oy) && d.sol(x + ox, y + oy)) blocked++;
    // either in the open, or tucked flat against one wall
    if (blocked > 3 || (blocked > 0 && blocked < 3 && g.chance(0.7))) continue;
    const k = g.weighted(kinds, (z) => z[1])[0];
    d.block(k, x, y, g.f() * Math.PI * 2, g.int(0, 3));
  }
}

/** The outer edge: something tall enough to close the view, with gaps the Hushed arrive through. */
export function rim(d: Draft, kind: string, gap: number) {
  const g = d.rng;
  const put = (x: number, y: number) => {
    const i = d.i(x, y);
    if (d.lane[i] === 2) return; // streets run off the edge
    d.solid[i] = WALL; d.surf[i] = d.surf[i];
  };
  for (let x = 0; x < d.w; x++) { put(x, 0); put(x, d.h - 1); }
  for (let y = 0; y < d.h; y++) { put(0, y); put(d.w - 1, y); }
  for (let x = 0; x < d.w; x += gap) { if (d.sol(x, 0) === WALL) d.prop(kind, x + 0.5, 0.5, g.f() * 6.28, 1, g.int(0, 3)); if (d.sol(x, d.h - 1) === WALL) d.prop(kind, x + 0.5, d.h - 0.5, g.f() * 6.28, 1, g.int(0, 3)); }
  for (let y = gap; y < d.h - 1; y += gap) { if (d.sol(0, y) === WALL) d.prop(kind, 0.5, y + 0.5, g.f() * 6.28, 1, g.int(0, 3)); if (d.sol(d.w - 1, y) === WALL) d.prop(kind, d.w - 0.5, y + 0.5, g.f() * 6.28, 1, g.int(0, 3)); }
}
