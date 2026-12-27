/** Which one thing goes off: what the player points at, the one chosen before, or the game's own best guess. */
import { DRUM_R, type BiomeId } from "../core/data";
import type { Haz, Sim, Target } from "../core/sim";

/** a thing in reach, with its place from the player, m. ex, ey: half its length, for things that are long */
export interface Spot extends Target { dx: number; dy: number; ex: number; ey: number }
/** What the player points at. at: a place, m from the player. way: a direction, far from 0 to 1 if they also show how far. one: that very thing. only: nothing else will do. */
export type Point = { k: "at"; dx: number; dy: number; r: number } | { k: "way"; a: number; wide: number; far?: number; only?: boolean } | { k: "one"; i: number; only?: boolean };
export interface Last { i: number; /** seconds with nobody near it */ idle: number }

/** seconds a thing stays chosen after the last of them has walked away from it */
const LINGER = 0.7;
const FELL: Record<BiomeId, string> = { oldtown: "Topple the statue", galleria: "Topple the statue", rows: "Fell the tree", pinewood: "Fell the tree", port: "Drop the mast", switchyard: "Drop the signal" };
const NAME: Record<string, string> = { drum: "Fuel drum", car: "Blow the car", alarm: "Car alarm", oil: "Light the oil", crane: "Drop the crane", gas: "Gas jet", hydrant: "Hydrant" };
export const nameOf = (label: string, biome: BiomeId) => (label === "fall" ? FELL[biome] : NAME[label] ?? "Set off");

/** worth offering without being asked: somebody is near it, or it calls them */
export const worth = (t: Target) => t.n > 0 || t.label === "alarm";
const rank = (t: Target) => t.n * 2 - (t.near ? 6 : 0) - t.d * 0.05;
const turn = (a: number) => Math.abs(a - Math.PI * 2 * Math.round(a / (Math.PI * 2)));
/** from a point to a line between two others */
export const toLine = (px: number, py: number, ax: number, ay: number, bx: number, by: number) => { const dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy, k = l ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / l)) : 0; return Math.hypot(px - ax - dx * k, py - ay - dy * k); };

export function spots(s: Sim): Spot[] {
  return s.targets.map((t) => { const h = s.haz[t.i], long = h.k === "car" ? 1.4 : h.k === "crane" ? 2 : 0, r = h.k === "car" ? h.r : 0; /* an alarm hurts nobody */ return { ...t, near: t.near && t.label !== "alarm", dx: h.x - s.x, dy: h.y - s.y, ex: Math.cos(r) * long, ey: Math.sin(r) * long }; });
}
/** the one pointed at, if any. The one chosen before wins a close call, so it does not flip between two */
export function pointed(list: Spot[], p: Point, last = -1): Spot | null {
  let best: Spot | null = null, bv = 1e9; const R = Math.max(1, ...list.map((q) => q.d));
  for (const q of list) {
    let v = 0;
    if (p.k === "one") { if (q.i !== p.i) continue; }
    else if (p.k === "at") { v = toLine(p.dx, p.dy, q.dx - q.ex, q.dy - q.ey, q.dx + q.ex, q.dy + q.ey); if (v > p.r) continue; if (q.i === last) v -= 0.25; }
    else { v = turn(Math.atan2(q.dy, q.dx) - p.a); if (v > p.wide) continue; v += p.far === undefined ? q.d * 0.01 : 0.2 * Math.abs(q.d / R - p.far); if (q.i === last) v -= 0.06; }
    if (v < bv) { bv = v; best = q; }
  }
  return best;
}
/** the best one to offer when nobody points */
function offer(list: Spot[], hint: Target | null): Spot | null {
  const h = hint && list.find((q) => q.i === hint.i); if (h && worth(h)) return h; let best: Spot | null = null; for (const q of list) if (worth(q) && (!best || rank(q) > rank(best))) best = q; return best;
}
export function choose(list: Spot[], hint: Target | null, last: Last | null, point: Point | null): Spot | null {
  if (point) { const p = pointed(list, point, last?.i); if (p) return p; if (point.k !== "at" && point.only) return null; }
  const was = last && list.find((q) => q.i === last.i), best = offer(list, hint); if (!was || (!worth(was) && last.idle > LINGER)) return best; if (!best || best.i === was.i) return was;
  // it only gives way to one that is clearly better, or as good and further from the player
  return best.n - was.n >= (was.n ? Math.max(3, was.n * 0.4) : 2) || (was.near && !best.near && best.n >= was.n) ? best : was;
}
/** the next one round the player, for a key that steps through them */
export function next(list: Spot[], i: number): Spot | null {
  if (!list.length) return null; const o = [...list].sort((a, b) => Math.atan2(a.dy, a.dx) - Math.atan2(b.dy, b.dx) || a.i - b.i); return o[(o.findIndex((q) => q.i === i) + 1) % o.length];
}
/** Remembers the choice from one frame to the next. */
export class Picker {
  last: Last | null = null; /** picked on purpose, and the seconds it stays so once the stick is let go */ private meant: { i: number; left: number } | null = null;
  /** the player touched this one: it stays chosen for a moment, so its sign can say what is wrong with it */
  mean(i: number, sec = 1.5) { this.meant = { i, left: sec }; this.last = { i, idle: 0 }; }
  step(list: Spot[]) { const n = next(list, this.last?.i ?? -1); if (n) { this.meant = { i: n.i, left: Infinity }; this.last = { i: n.i, idle: 0 }; } return n; }
  run(list: Spot[], hint: Target | null, point: Point | null, dt: number): Spot | null {
    const m = this.meant; if (m && !point) { m.left -= dt; if (m.left <= 0 || !list.some((q) => q.i === m.i)) this.meant = null; else point = { k: "one", i: m.i }; }
    else if (point) { const p = point.k === "way" && !point.only ? pointed(list, point, this.last?.i) : null; if (p) this.meant = { i: p.i, left: 1.5 }; else if (point.k !== "way") this.meant = null; }
    const c = choose(list, hint, this.last, point); if (c) this.last = { i: c.i, idle: worth(c) ? 0 : (this.last?.i === c.i ? this.last.idle : 0) + dt }; else if (!point || point.k === "at") this.last = null; return c;
  }
}

/** what it covers on the ground: a circle, or a strip with its middle, half length, half width and turn */
export interface Area { x: number; y: number; r: number; l: number; w: number; a: number }
export function area(h: Haz, label: string, blast: number): Area {
  const strip = (from: number, to: number, w: number, a: number): Area => ({ x: h.x + (Math.cos(a) * (from + to)) / 2, y: h.y + (Math.sin(a) * (from + to)) / 2, r: 0, l: (to - from) / 2, w, a }), ring = (r: number): Area => ({ x: h.x, y: h.y, r, l: 0, w: 0, a: 0 });
  if (label === "gas") return strip(0.3, 7.5, 0.9, h.r); if (label === "fall") return strip(0, h.cells.length + 0.6, 1.2, h.r); if (label === "crane") return strip(-3.2, 3.2, 1.7, 0);
  return ring(label === "drum" ? DRUM_R * blast : label === "car" ? 5.5 * blast : label === "hydrant" ? 4.7 : label === "alarm" ? 2.6 : 3);
}
