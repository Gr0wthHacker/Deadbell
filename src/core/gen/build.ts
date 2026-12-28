/** Turns a ZoneSpec into a finished, checked zone. Same spec, same zone, on every device. */
import { FOE_LINE, FOES, type BiomeId, type FoeId } from "../data";
import { MOST } from "../late";
import { mixOf } from "../lines";
import { dcos, dsin, TAU } from "../dmath";
import { Rng } from "../rng";
import { twistOf } from "../levels";
import { deal, gap, kindsFor, OWN, PIECES, pieces, shares, target, wallDrums, type Made } from "./hazards";
import { galleria, oldtown, parkCars, pinewood, port, rows, switchyard } from "./places";
import { PLANS as A } from "./plans_a";
import { PLANS as B } from "./plans_b";
import { PLANS as C } from "./plans_c";
import { tramLine } from "./stops";
import { Draft, FALLS, LOW, OPEN, S, WALL, type Building, type HazardDef, type Site, type Zone, type ZoneSpec } from "./zone";

const GEN: Record<BiomeId, (d: Draft) => void> = { oldtown, rows, port, switchyard, pinewood, galleria };
const PLANS: Record<string, (d: Draft) => void> = { ...A, ...B, ...C };
const GROUND: Record<BiomeId, number> = { oldtown: S.cobble, rows: S.grass, port: S.concrete, switchyard: S.gravel, pinewood: S.grass, galleria: S.tile };

/** how far a live pool reaches, and how far from its spot each kind of work is done */
const POOL = 3.1, WORK: Record<string, number> = { ring: 4.5, pit: 3.4, lamp: 2.6, lever: 2.6, cart: 2.6, breaker: 2.6, nest: 2.6 };
const RING = 15, ring: number[][] = Array.from({ length: RING }, () => []), fill = new Int32Array(RING); // kept between calls: this runs many times a second
/** Walking distance from one cell to every other, in tenths of a meter. 65535 = can't get there. */
export function walk(solid: Uint8Array, w: number, h: number, sx: number, sy: number, out: Uint16Array = new Uint16Array(w * h), skip?: Uint8Array): Uint16Array {
  out.fill(65535);
  const s = sy * w + sx, last = w * (h - 1);
  if (solid[s]) return out;
  // one bucket for each distance; a step costs 10 straight or 14 across a corner
  out[s] = 0; ring[0][0] = s; let left = 1;
  fill.fill(0); fill[0] = 1;
  for (let c = 0; left > 0 && c < 64980; c++) {
    const b = c % RING, n = fill[b]; if (!n) continue;
    const q = ring[b], b1 = (c + 10) % RING, b2 = (c + 14) % RING, q1 = ring[b1], q2 = ring[b2], v1 = c + 10, v2 = c + 14; let n1 = fill[b1], n2 = fill[b2];
    for (let k = 0; k < n; k++) {
      const i = q[k]; if (out[i] !== c) continue;
      const x = i % w, W = x > 0 && !solid[i - 1], E = x < w - 1 && !solid[i + 1], N = i >= w && !solid[i - w], D = i < last && !solid[i + w];
      if (W && v1 < out[i - 1] && !(skip && skip[i - 1])) { out[i - 1] = v1; q1[n1++] = i - 1; }
      if (E && v1 < out[i + 1] && !(skip && skip[i + 1])) { out[i + 1] = v1; q1[n1++] = i + 1; }
      if (N) { // never across the corner of a wall
        const j = i - w; if (v1 < out[j] && !(skip && skip[j])) { out[j] = v1; q1[n1++] = j; }
        if (W && v2 < out[j - 1] && !solid[j - 1] && !(skip && skip[j - 1])) { out[j - 1] = v2; q2[n2++] = j - 1; }
        if (E && v2 < out[j + 1] && !solid[j + 1] && !(skip && skip[j + 1])) { out[j + 1] = v2; q2[n2++] = j + 1; }
      }
      if (D) {
        const j = i + w; if (v1 < out[j] && !(skip && skip[j])) { out[j] = v1; q1[n1++] = j; }
        if (W && v2 < out[j - 1] && !solid[j - 1] && !(skip && skip[j - 1])) { out[j - 1] = v2; q2[n2++] = j - 1; }
        if (E && v2 < out[j + 1] && !solid[j + 1] && !(skip && skip[j + 1])) { out[j + 1] = v2; q2[n2++] = j + 1; }
      }
    }
    left += n1 - fill[b1] + n2 - fill[b2] - n; fill[b1] = n1; fill[b2] = n2; fill[b] = 0;
  }
  return out;
}
/** How much open floor surrounds each cell, up to 6. */
export function clearance(solid: Uint8Array, w: number, h: number): Uint8Array {
  const c = new Uint8Array(w * h).fill(9);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; if (solid[i]) c[i] = 0; else if (!x || !y || x === w - 1 || y === h - 1) c[i] = 1; else c[i] = Math.min(c[i], c[i - 1] + 1, c[i - w] + 1, c[i - w - 1] + 1, c[i - w + 1] + 1); }
  for (let y = h - 2; y >= 0; y--) for (let x = w - 2; x > 0; x--) { const i = y * w + x; if (!solid[i]) c[i] = Math.min(c[i], c[i + 1] + 1, c[i + w] + 1, c[i + w - 1] + 1, c[i + w + 1] + 1); }
  return c;
}

export interface Report { ok: boolean; playable: boolean; why: string; openShare: number; walkLen: number; narrow: boolean; deadEnds: number; nearHazards: number }

export function buildZone(spec: ZoneSpec): Zone {
  let last: Zone | null = null, soft: Zone | null = null;
  for (let t = 0; t < 24; t++) {
    const { zone, rep } = attempt(spec, t);
    last = zone;
    if (rep.ok) return zone;
    if (rep.playable) soft ??= zone; // breaks a taste rule only: better than nothing
  }
  return soft ?? last!;
}

export function attempt(spec: ZoneSpec, t: number): { zone: Zone; rep: Report } {
  const g = new Rng((spec.seed + Math.imul(t, 0x9e3779b1)) | 0, spec.biome);
  const long = spec.job === "endless" ? 4 : 0;
  const size = spec.size ?? g.int(64, 76) + long + Math.min(8, Math.floor(spec.line / 4) * 2);
  const w = size + g.int(-4, 6), h0 = Math.max(56, size + g.int(-6, 4) - 10); // the tram line adds eight rows, or twice that
  const d = new Draft(w, h0, g, GROUND[spec.biome]);
  (PLANS[spec.layout ?? ""] ?? GEN[spec.biome])(d);
  const line = tramLine(d, spec.biome), h = d.h;
  const n = w * h, play = kindsFor(spec), total = target(spec, n), mood = spec.mood ?? "plain"; keepCars(d, spec, total);
  const bad = (why: string): { zone: Zone; rep: Report } => ({ zone: finish(d, spec, t, { x: w / 2, y: h / 2 }, { x: w / 2, y: h / 2 }, [], [], false, []), rep: { ok: false, playable: false, why, openShare: 0, walkLen: 0, narrow: false, deadEnds: 0, nearHazards: 0 } });

  // keep only the biggest connected floor; seal the rest
  const comp = new Int32Array(n).fill(-1);
  let best = -1, bestN = 0, cid = 0;
  const st: number[] = [];
  for (let i = 0; i < n; i++) if (!d.solid[i] && comp[i] < 0) {
    let c = 0; st.push(i); comp[i] = cid;
    while (st.length) { const j = st.pop()!; c++; const x = j % w; for (const k of [x > 0 ? j - 1 : -1, x < w - 1 ? j + 1 : -1, j - w, j + w]) if (k >= 0 && k < n && !d.solid[k] && comp[k] < 0) { comp[k] = cid; st.push(k); } }
    if (c > bestN) { bestN = c; best = cid; } cid++;
  }
  // a building nobody can enter becomes a closed one; other cut-off corners are blocked
  for (const b of d.buildings) if (b.open) {
    let c = 0; for (let y = b.y; y < b.y + b.h; y++) for (let x = b.x; x < b.x + b.w; x++) if (comp[d.i(x, y)] === best) c++;
    if (c >= 6) continue;
    b.open = false; d.rectSolid(b.x, b.y, b.w, b.h, WALL);
    d.props = d.props.filter((p) => p.x < b.x || p.y < b.y || p.x > b.x + b.w || p.y > b.y + b.h);
  }
  for (let i = 0; i < n; i++) if (!d.solid[i] && comp[i] !== best) d.solid[i] = LOW;
  for (const c of d.hazards.slice()) if (c.k === "car") { // a car nobody can walk up to goes
    const x = Math.floor(c.x), y = Math.floor(c.y); let by = false, side = false; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if (d.inb(x + a, y + b) && comp[d.i(x + a, y + b)] === best) by = true;
    if (by) continue; const own = carCells(d, c); for (const i of own) for (const j of [i - 1, i + 1, i - w, i + w]) if (comp[j] === best) side = true;
    d.hazards.splice(d.hazards.indexOf(c), 1); if (side) for (const i of own) { d.solid[i] = OPEN; comp[i] = best; }
  }
  const inMain = (x: number, y: number) => d.inb(x, y) && comp[d.i(x, y)] === best && d.solid[d.i(x, y)] !== WALL;
  if (bestN < n * 0.3) return bad("too little floor");
  const clr = clearance(d.solid, w, h);

  // start and tram stop on open ground, far apart
  const outdoor = (x: number, y: number) => !d.room[d.i(x, y)];
  const cand: { x: number; y: number }[] = [];
  for (let k = 0; k < 2600 && cand.length < 60; k++) { const x = g.int(4, w - 5), y = g.int(4, h - 5); if (inMain(x, y) && outdoor(x, y) && clr[d.i(x, y)] >= 3 && !onRail(d, y)) cand.push({ x, y }); }
  if (cand.length < 8) return bad("no open ground"); if (!line && t < 12) return bad("no room for the tram");
  const rimD = (p: { x: number; y: number }) => Math.min(p.x, p.y, w - p.x, h - p.y);
  const starts = [...cand].sort((a, b) => rimD(a) - rimD(b)).slice(0, 12);
  let start = starts[0], field = new Uint16Array(n), exits: typeof cand = [];
  for (let k = 0; k < 5 && !exits.length; k++) {
    start = line?.start ? { x: Math.floor(line.start.x), y: Math.floor(line.start.y) } : g.pick(starts); walk(d.solid, w, h, start.x, start.y, field);
    exits = (line ? [{ x: Math.floor(line.exit.x), y: Math.floor(line.exit.y) }] : cand).filter((c) => { const v = field[d.i(c.x, c.y)]; return v >= 460 && v < 65535; });
  }
  if (!exits.length) return bad("no far tram stop");
  exits.sort((a, b) => field[d.i(b.x, b.y)] - field[d.i(a.x, a.y)]);
  const exit = g.pick(exits.slice(0, Math.max(3, exits.length >> 1)));
  // tram post beside the stop
  if (!line) for (const [ox, oy] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) if (!d.sol(exit.x + ox, exit.y + oy)) { d.block("tram_post", exit.x + ox, exit.y + oy); break; }
  if (!line) d.lamps.push({ x: exit.x + 0.5, y: exit.y - 1.5, c: 0, on: true, ht: 3 });

  // sites, placed so that the way start, job, tram is a real trip
  const back = walk(d.solid, w, h, exit.x, exit.y);
  let trip = spec.job === "gather" || spec.job === "endless" || spec.job === "boss" ? 0 : 750;
  const taken: { x: number; y: number; r: number }[] = [{ ...start, r: 13 }, { ...exit, r: 8 }];
  const spot = (minWalk: number, sep: number, cl: number, inside: boolean | null, tries = 1600): { x: number; y: number } | null => {
    for (let k = 0; k < tries; k++) {
      const x = g.int(3, w - 4), y = g.int(3, h - 4), i = d.i(x, y);
      if (!inMain(x, y) || d.solid[i] || clr[i] < cl || field[i] === 65535 || field[i] < minWalk || field[i] + back[i] < trip || d.keep[i] || onRail(d, y)) continue;
      if (inside !== null && (d.room[i] > 0) !== inside) continue;
      if (taken.some((s) => (s.x - x) ** 2 + (s.y - y) ** 2 < Math.max(s.r, sep) ** 2)) continue;
      return { x, y };
    }
    return null;
  };
  const sites: Site[] = [], sides: Site[] = [];
  const addSite = (k: string, sep: number, cl: number, inside: boolean | null, solidAt = LOW, minWalk = 200): boolean => {
    let p = spot(minWalk, sep, cl, inside) ?? spot(minWalk * 0.6, sep * 0.6, Math.max(2, cl - 1), null);
    if (!p) return false;
    if (solidAt) d.set(p.x, p.y, solidAt);
    sites.push({ k, x: p.x + 0.5, y: p.y + 0.5 }); taken.push({ ...p, r: 6 }); trip = 0;
    return true;
  };
  /** One site where test holds, on the widest ground there is: cl free cells around it, or fewer when there is no such place. */
  const find = (k: string, cl: number, solidAt: number, test: (x: number, y: number, i: number) => boolean, least = 2): boolean => {
    for (let c = cl; c >= least; c--) for (let q = 0; q < 1500; q++) {
      const x = g.int(3, w - 4), y = g.int(3, h - 4), i = d.i(x, y); if (!inMain(x, y) || d.solid[i] || clr[i] < c || field[i] === 65535 || d.keep[i] || onRail(d, y) || !test(x, y, i)) continue;
      if (solidAt) d.set(x, y, solidAt); sites.push({ k, x: x + 0.5, y: y + 0.5 }); taken.push({ x, y, r: 6 }); return true;
    }
    return false;
  };
  const off = (x: number, y: number, r: number, of: { x: number; y: number }[] = taken) => of.every((s) => (s.x - x) ** 2 + (s.y - y) ** 2 >= r * r), beds: { x: number; y: number; id: number }[] = [];
  /** the sites of the five later jobs */
  function laterJob(): boolean {
    if (spec.job === "hold") return find("ring", 4, OPEN, (x, y, i) => field[i] > 240 && field[i] + back[i] > 700 && off(x, y, 13)) && find("ring", 4, OPEN, (x, y) => off(x, y, 18, sites) && !off(x, y, 36, sites) && off(x, y, 12, [start, exit]));
    if (spec.job === "lamps") { for (let k = 0; k < 5; k++) { const gap = k < 3 ? 14 : 11; if (!find("lamp", 2, LOW, (x, y, i) => field[i] > 130 && off(x, y, 11, [start]) && off(x, y, 7, [exit]) && off(x, y, gap, sites) && (!k || !off(x, y, 30, sites)) && !d.room[i] && d.lamps.every((l) => (l.x - x) ** 2 + (l.y - y) ** 2 > 20))) return false; const s = sites[k]; d.prop("lamp_street", s.x, s.y); d.lamps.push({ x: s.x, y: s.y, c: 0, on: false, ht: 3.4 }); } return true; }
    if (spec.job === "cart") return find("cart", 3, OPEN, (x, y, i) => field[i] > 200 && back[i] > 560 && back[i] < 820 && off(x, y, 12, [start])) || find("cart", 3, OPEN, (x, y, i) => back[i] > 420 && back[i] < 1000 && off(x, y, 8, [start]));
    if (spec.job === "pit") {
      const wide = (x: number, y: number, i: number) => field[i] > 220 && off(x, y, 14, [start]) && off(x, y, 9, [exit]); if (!find("pit", 5, OPEN, (x, y, i) => wide(x, y, i) && !d.room[i], 4) && !find("pit", 5, OPEN, wide, 3)) return false;
      const p = sites[0], fp = walk(d.solid, w, h, Math.floor(p.x), Math.floor(p.y)); for (let k = 0; k < 6; k++) taken.push({ x: p.x + dcos((k / 6) * TAU) * 2.3 - 0.5, y: p.y + dsin((k / 6) * TAU) * 2.3 - 0.5, r: 1 }); // nothing stands on the trapdoor
      const lever = (x: number, y: number, i: number) => { const D = (x + 0.5 - p.x) ** 2 + (y + 0.5 - p.y) ** 2; return D > 49 && D < 121 && fp[i] < 170 && off(x, y, 4, [exit]); };
      return find("lever", 2, LOW, (x, y, i) => lever(x, y, i) && sees(x, y, p.x, p.y)) || find("lever", 2, LOW, lever, 1);
    }
    for (let k = 0; k < 4; k++) if (!find("keep", 1, OPEN, (x, y, i) => d.room[i] > 0 && !beds.some((b) => b.id === d.room[i]) && off(x, y, 12, [start]) && off(x, y, 8, sites) && floorIn(d.room[i]) > 11, 1) && !find("keep", 2, OPEN, (x, y) => off(x, y, 12, [start]) && off(x, y, 11, sites))) return false; else { const s = sites[k]; beds.push({ x: s.x, y: s.y, id: d.room[d.i(Math.floor(s.x), Math.floor(s.y))] || -1 - k }); }
    return true;
  }
  /** no wall between two points */
  function sees(x: number, y: number, a: number, b: number) { for (let k = 1; k < 24; k++) if (d.sol(Math.floor(x + 0.5 + (a - x - 0.5) * (k / 24)), Math.floor(y + 0.5 + (b - y - 0.5) * (k / 24))) === WALL) return false; return true; }
  function floorIn(id: number) { const b = d.buildings[id - 1]; let c = 0; if (b) for (let y = b.y; y < b.y + b.h; y++) for (let x = b.x; x < b.x + b.w; x++) if (d.inb(x, y) && !d.solid[d.i(x, y)]) c++; return c; }
  let ok = true;
  switch (spec.job) {
    case "power": for (let k = 0; k < 3; k++) ok = addSite("breaker", 15, 2, k === 1 ? true : null) && ok; break;
    case "escort": for (let k = 0; k < 2; k++) ok = addSite("survivor", 16, 1, true, OPEN) && ok; break;
    case "vault": ok = addSite("vault", 14, 3, null, LOW, 300); break;
    case "cell": ok = addSite("cell", 14, 2, null, OPEN, 420); break;
    case "nest": for (let k = 0; k < 3; k++) ok = addSite("nest", 14, 3, null) && ok; break;
    case "still": ok = addSite("bigbell", 14, 4, false, LOW, 420) || addSite("bigbell", 10, 3, null, LOW, 250); break;
    case "hunt": ok = addSite("marked", 14, 3, null, OPEN, 380); break;
    case "boss": ok = addSite("boss", 14, 4, false, OPEN, 160) || addSite("boss", 10, 3, null, OPEN, 120); break;
    case "hold": case "lamps": case "cart": case "pit": case "quiet": ok = laterJob(); break;
    default: break;
  }
  if (!ok) return bad("no room for the job");
  trip = 0;
  const nSide = spec.job === "boss" || spec.job === "endless" ? 1 : g.int(1, 2);
  for (let k = 0; k < nSide; k++) { const p = spot(90, 11, 2, null); if (p) { const kk = k ? "radio" : "stash"; d.set(p.x, p.y, LOW); sides.push({ k: kk, x: p.x + 0.5, y: p.y + 0.5 }); taken.push({ ...p, r: 5 }); } }

  const close = (z: HazardDef, p: { x: number; y: number }, r: number) => (z.x - p.x) ** 2 + (z.y - p.y) ** 2 < r * r; d.hazards = d.hazards.filter((z) => z.k === "car" || !(close(z, start, 7) || close(z, exit, 6) || taken.slice(2).some((q) => close(z, q, 3))));

  // gathering spots: wide floor a crowd can fill
  const gathers: { x: number; y: number; c: number }[] = [];
  for (let k = 0; k < 900 && gathers.length < 12; k++) {
    const x = g.int(6, w - 7), y = g.int(6, h - 7), i = d.i(x, y);
    if (!inMain(x, y) || d.solid[i] || clr[i] < 3 || field[i] === 65535 || (x - start.x) ** 2 + (y - start.y) ** 2 < 100) continue;
    if (gathers.some((q) => (q.x - x) ** 2 + (q.y - y) ** 2 < 130)) continue;
    gathers.push({ x: x + 0.5, y: y + 0.5, c: clr[i] });
  }
  // cracked walls: two cells of a thin wall with a long walk between its two sides, so a blast there opens a real shortcut
  const weak: { x: number; y: number; r: number; cells: number[]; gain: number }[] = [];
  for (let y = 2; y < h - 3; y++) for (let x = 2; x < w - 3; x++) for (const across of [true, false]) {
    const a = d.i(x, y), b = across ? a + 1 : a + w, side = across ? w : 1; if (d.solid[a] !== WALL || d.solid[b] !== WALL || !d.room[a] || !d.room[b] || !d.buildings[d.room[a] - 1]?.open) continue;
    const s = [a - side, a + side, b - side, b + side]; if (s.some((i) => d.solid[i] || field[i] === 65535)) continue;
    const gain = Math.max(Math.abs(field[s[0]] - field[s[1]]), Math.abs(back[s[0]] - back[s[1]])) / 10; weak.push({ x: across ? x + 1 : x + 0.5, y: across ? y + 0.5 : y + 1, r: across ? Math.PI / 2 : 0, cells: [a, b], gain: gain + (gain < 5 ? -20 : 0) + g.range(0, 12) });
  }
  weak.sort((a, b) => b.gain - a.gain); const cracks: typeof weak = [], drums = wallDrums(spec, total), most = !play.includes("wall") ? 0 : Math.min(spec.biome === "galleria" ? 8 : 5, Math.ceil(drums * 1.5));
  for (const q of weak) if (cracks.length < Math.min(most, q.gain < 0 ? 2 : 9) && !cracks.some((o) => (o.x - q.x) ** 2 + (o.y - q.y) ** 2 < 64)) cracks.push(q);
  for (const q of cracks) d.hazards.push({ k: "wall", x: q.x, y: q.y, r: q.r, cells: q.cells });
  // hazards near them
  let live = new Uint8Array(n); const liveR = spec.rules.includes("downpour") ? 3.6 : 2.7, probe = new Uint16Array(n); // ground that live cables cover
  const clear = (next: Uint8Array): boolean => { walk(d.solid, w, h, start.x, start.y, probe, next); for (let i = 0; i < n; i++) if (field[i] < 65535 && !d.solid[i] && !next[i] && probe[i] === 65535) return false; return true; };
  const nine = (x: number, y: number) => { for (let b = y - 1; b <= y + 1; b++) for (let a = x - 1; a <= x + 1; a++) if (!d.inb(a, b) || d.solid[d.i(a, b)] || d.keep[d.i(a, b)]) return false; return true; };
  const byWall = new Set<HazardDef>(); let floods = 0; const mall = spec.biome === "galleria"; // drums that belong to a wall, and how often the whole map was walked
  const have: Partial<Record<Made, number>> = {}; for (const z of d.hazards) if (z.k !== "wall") have[z.k] = (have[z.k] ?? 0) + 1;
  /** Puts one down near p, or doesn't. at: where to point it. wall: the drum of a cracked wall. */
  const addHaz = (k: Made, p: { x: number; y: number }, R = 3.4, indoors = false, tries = 24, at?: { x: number; y: number }, wall = false): HazardDef | null => {
    const put = (z: HazardDef) => { d.hazards.push(z); have[k] = (have[k] ?? 0) + 1; if (wall) byWall.add(z); return z; };
    for (let q = 0; q < tries; q++) {
      const x = Math.floor(p.x + g.range(-R, R)), y = Math.floor(p.y + g.range(-R, R));
      if (!d.inb(x, y) || !inMain(x, y) || onRail(d, y)) continue;
      if (d.hazards.some((z) => { if (z.k === "wall") return false; const r = gap(k, z.k, wall || byWall.has(z)); return (z.x - x - 0.5) ** 2 + (z.y - y - 0.5) ** 2 < r * r; }) || (x - start.x) ** 2 + (y - start.y) ** 2 < 36 || (x - exit.x) ** 2 + (y - exit.y) ** 2 < 25) continue;
      const need = k === "crane" ? 4 : k === "oil" || k === "cable" ? 3 : 2;
      if (!(indoors && (k === "drum" || k === "gas" || k === "hydrant" || (mall && (k === "cable" || k === "oil"))) ? nine(x, y) : d.free(x - 1, y - 1, 3, 3, false)) || clr[d.i(x, y)] < Math.min(3, need)) continue;
      if (taken.some((s) => (s.x - x) ** 2 + (s.y - y) ** 2 < 4)) continue;
      if (k === "cable" && [...sites, ...sides].some((s) => (s.x - x - 0.5) ** 2 + (s.y - y - 0.5) ** 2 < (POOL + (WORK[s.k] ?? 2)) ** 2)) continue; // where you must stand is never live
      if (k === "crane") { // its load blocks three by six meters when it lands, so there must be a way round and nothing to bury
        let room = true; for (let oy = -2; oy <= 2; oy++) for (let ox = -4; ox <= 3; ox++) if (!inMain(x + ox, y + oy) || d.solid[d.i(x + ox, y + oy)] || d.keep[d.i(x + ox, y + oy)]) room = false;
        if (!room || taken.some((s) => (s.x - x) ** 2 + (s.y - y) ** 2 < 36)) continue;
      }
      if ((k === "cable" || k === "fall") && ++floods > 90) return null;
      if (k === "cable") { // it may never be the only way through
        const next = live.slice(); for (let b = Math.max(0, y - 4); b <= Math.min(h - 1, y + 4); b++) for (let a = Math.max(0, x - 4); a <= Math.min(w - 1, x + 4); a++) if ((a - x) ** 2 + (b - y) ** 2 < liveR * liveR) next[b * w + a] = 1;
        if (!clear(next)) continue; live = next;
      }
      if (k === "fall") { // it blocks where it lands, so everything must still be in reach with it down
        const F = FALLS[spec.biome], dirs = g.shuffle([0, 1, 2, 3]); let done: HazardDef | null = null; if (at) dirs.sort((a, b) => facing(b, at.x - x, at.y - y) - facing(a, at.x - x, at.y - y));
        for (const o of dirs) { const dx = [1, 0, -1, 0][o], dy = [0, 1, 0, -1][o], cells: number[] = []; let room = true;
          for (let s = 1; s <= F.len && room; s++) { const a = x + dx * s, b = y + dy * s; if (!inMain(a, b) || d.solid[d.i(a, b)] || d.keep[d.i(a, b)] || d.room[d.i(a, b)] !== d.room[d.i(x, y)] || onRail(d, b) || taken.some((s2) => (s2.x - a) ** 2 + (s2.y - b) ** 2 < 6) || d.hazards.some((z) => z.k !== "wall" && (z.x - a) ** 2 + (z.y - b) ** 2 < 4)) room = false; else cells.push(d.i(a, b)); }
          if (!room) continue; const next = live.slice(); next[d.i(x, y)] = 1; for (const c of cells) next[c] = 1; if (!clear(next)) continue;
          live = next; d.set(x, y, LOW); done = put({ k, x: x + 0.5, y: y + 0.5, r: o * (Math.PI / 2), cells }); taken.push({ x: x + dx * 2, y: y + dy * 2, r: 3 }); break; }
        if (done) return done; continue;
      }
      let o = g.int(0, 3); if (k === "gas") { // a pipe needs a street to blow into
        if (at) { o = [0, 1, 2, 3].reduce((a, b) => (facing(b, at.x - x - 0.5, at.y - y - 0.5) > facing(a, at.x - x - 0.5, at.y - y - 0.5) ? b : a)); if (blow(x, y, o) < 3 || Math.abs((at.x - x - 0.5) * (o & 1 ? 1 : 0) + (at.y - y - 0.5) * (o & 1 ? 0 : 1)) > 1) continue; }
        else o = [0, 1, 2, 3].map((a) => (o + a) & 3).reduce((a, b) => (blow(x, y, b) > blow(x, y, a) ? b : a));
      }
      if (k === "drum" || k === "gas" || k === "hydrant" || k === "cable") d.set(x, y, LOW);
      if (k === "crane") taken.push({ x, y, r: 6 });
      return put({ k, x: x + 0.5, y: y + 0.5, r: o * (Math.PI / 2) });
    }
    return null;
  };
  /** free meters before a pipe, up to six */
  const blow = (x: number, y: number, o: number) => { let s = 1; while (s <= 6 && !d.sol(x + [1, 0, -1, 0][o] * s, y + [0, 1, 0, -1][o] * s)) s++; return s - 1; };
  const locked: Zone["caches"] = [], asleep: Zone["foes"] = []; if (play.includes("wall")) sealRooms();
  /** Turns one or two small closed buildings into loot rooms: a cracked wall is the only way in, and there is always a drum or a car near enough to open it. */
  function sealRooms() {
    const far = (x: number, y: number, p: { x: number; y: number }, r: number) => (p.x - x) ** 2 + (p.y - y) ** 2 >= r * r, most = g.chance(0.4) && drums > 2 ? 2 : 1;
    const inner = (b: Building) => (b.w - 2) * (b.h - 2), list = g.shuffle(d.buildings.filter((b) => !b.open && b.w >= 4 && b.h >= 4 && b.w + b.h >= 9 && inner(b) <= 36)).sort((a, b) => Number(inner(a) > 20) - Number(inner(b) > 20)); // small ones first
    // a wall facing the camera reads best, so those are tried first. The north side is hidden, so it is never used
    for (const south of [true, false]) for (const b of list) {
      if (d.sealed.length >= most || (!south && d.sealed.length)) return;
      if (b.open || d.sealed.some((o) => !far(b.x, b.y, o, 18))) continue;
      // two cells of wall with open ground before them
      const spots: { cells: number[]; x: number; y: number; ox: number; oy: number }[] = [];
      for (const [ox, oy] of south ? [[0, 1]] : [[1, 0], [-1, 0]]) for (let o = 1; o < (oy ? b.w : b.h) - 2; o++) {
        const px = oy ? b.x + o : ox > 0 ? b.x + b.w - 1 : b.x, py = oy ? b.y + b.h - 1 : b.y + o, qx = px + (oy ? 1 : 0), qy = py + (oy ? 0 : 1), x = oy ? px + 1 : px + 0.5, y = oy ? py + 0.5 : py + 1;
        let ok = far(x, y, start, 15) && far(x, y, exit, 7) && [...sites, ...sides].every((s) => far(x, y, s, 4));
        for (let k = 1; k <= 2 && ok; k++) for (const [cx, cy] of [[px, py], [qx, qy]]) { const a = cx + ox * k, c = cy + oy * k; if (!inMain(a, c) || d.solid[d.i(a, c)] || field[d.i(a, c)] === 65535 || onRail(d, c)) ok = false; }
        if (ok) spots.push({ cells: [d.i(px, py), d.i(qx, qy)], x, y, ox, oy });
      }
      for (const q of g.shuffle(spots)) {
        // the ground before it stays clear, then something that blows up goes close by
        const mine: number[] = []; for (const c of q.cells) for (let k = 1; k <= 2; k++) { const i = c + (q.ox + q.oy * w) * k; if (!d.keep[i]) { d.keep[i] = 1; mine.push(i); } }
        const near2: { x: number; y: number }[] = []; for (let y = -5; y <= 5; y++) for (let x = -5; x <= 5; x++) { const X = Math.floor(q.x) + x, Y = Math.floor(q.y) + y, D = (X + 0.5 - q.x) ** 2 + (Y + 0.5 - q.y) ** 2; if (D > 5 && D < 21 && (X + 0.5 - q.x) * q.ox + (Y + 0.5 - q.y) * q.oy > 1) near2.push({ x: X + 0.5, y: Y + 0.5 }); }
        const ready = g.shuffle(near2).some((p) => addHaz("drum", p, 0, true, 1, undefined, true)) || d.hazards.some((z) => z.k === "car" && !far(z.x, z.y, q, 5.2) && (z.x - q.x) * q.ox + (z.y - q.y) * q.oy > 0.5);
        if (!ready) { for (const i of mine) d.keep[i] = 0; continue; }
        for (const c of q.cells) for (let k = 1; k <= 4; k++) for (const s of [-1, 0, 1]) { const i = c + (q.ox + q.oy * w) * k + (q.oy ? s : s * w); if (i >= 0 && i < n) d.tall[i] = 0; } // no tall grass over the light on the ground
        fillRoom(b, q); break;
      }
    }
  }
  function fillRoom(b: Building, q: { cells: number[]; x: number; y: number; ox: number; oy: number }) {
    const x0 = b.x + 1, y0 = b.y + 1, iw = b.w - 2, ih = b.h - 2, floor = spec.biome === "port" || spec.biome === "switchyard" ? S.concrete : spec.biome === "galleria" ? S.tile : S.wood;
    b.open = true; b.ht = 2.7; d.rectSolid(x0, y0, iw, ih, OPEN); d.rectSurf(b.x, b.y, b.w, b.h, floor);
    d.sealed.push({ x: b.x, y: b.y, w: b.w, h: b.h, wall: d.hazards.length }); d.hazards.push({ k: "wall", x: q.x, y: q.y, r: q.oy ? Math.PI / 2 : 0, cells: q.cells });
    // loot against the far walls, sleepers in between, a lamp that shows through the cracks
    const all: { x: number; y: number }[] = []; for (let y = 0; y < ih; y++) for (let x = 0; x < iw; x++) all.push({ x: x0 + x + 0.5, y: y0 + y + 0.5 }); g.shuffle(all);
    const from = (p: { x: number; y: number }, o: { x: number; y: number }) => Math.sqrt((p.x - o.x) ** 2 + (p.y - o.y) ** 2), best = (v: (p: { x: number; y: number }) => number) => all.reduce((a, p) => (v(p) > v(a) ? p : a));
    const one = best((p) => from(p, q)), two = best((p) => Math.min(from(p, q), from(p, one) * 1.1)); locked.push({ ...one, k: "find", sealed: true }, { ...two, k: g.chance(0.5) ? "meds" : "scrap", sealed: true });
    if (iw > 2 && ih > 2) for (const [x, y] of [[x0, y0], [x0 + iw - 1, y0], [x0, y0 + ih - 1], [x0 + iw - 1, y0 + ih - 1]]) if (from({ x: x + 0.5, y: y + 0.5 }, q) > 1.9 && from({ x: x + 0.5, y: y + 0.5 }, one) > 0.9 && from({ x: x + 0.5, y: y + 0.5 }, two) > 0.9 && g.chance(0.75)) d.block(g.pick(["shelf", "crate", "locker", "barrel"]), x, y, y === y0 ? 0 : Math.PI, g.int(0, 3));
    const beds = all.filter((p) => !d.solid[d.i(Math.floor(p.x), Math.floor(p.y))] && from(p, one) > 0.9 && from(p, two) > 0.9 && from(p, q) > 1.6 && from(p, start) > 13).sort((a, p) => Number(from(p, q) > 2.2) - Number(from(a, q) > 2.2)); // out of reach of the falling wall, where there is room
    for (const p of beds.slice(0, g.int(0, iw * ih < 9 ? 2 : 3))) asleep.push({ k: "drifter", x: p.x, y: p.y, sleep: true });
    d.lamps.push({ x: q.x - q.ox * 1.4, y: q.y - q.oy * 1.4, c: 4, on: true, ht: 2.1 });
  }
  // most cracked walls have a drum beside them. The others need one rolled over
  cracks.forEach((q, i) => { if ((i % 3 !== 2 || mood === "bare") && byWall.size < drums) for (const s of g.shuffle([1, -1])) if (addHaz("drum", { x: q.x + (q.r ? 0 : s * 2.6), y: q.y + (q.r ? s * 2.6 : 0) }, 1.6, true, 14, undefined, true)) break; });
  setPieces();
  /** Three to six planned pairs where a crowd would gather, then single ones between them, with a stretch or two left quiet. */
  function setPieces() {
    const ks = shares(spec, have.car ?? 0), quota = deal(ks, total, have, g), inside = mall, count = () => { let c = 0; for (const k in have) c += have[k as Made]!; return c; };
    const floor: { x: number; y: number }[] = []; for (let y = 3; y < h - 3; y += 3) for (let x = 3; x < w - 3; x += 3) if (field[d.i(x, y)] < 65535) floor.push({ x, y }); if (!floor.length) return;
    // a boss gets them in a ring around where it stands
    const boss = spec.job === "boss" ? sites[0] : null, turn = g.f() * TAU, ring = [0, 3, 6, 1, 4, 7, 2, 5].map((k) => ({ x: boss ? boss.x + dcos(turn + (k / 8) * TAU) * 9.5 : 0, y: boss ? boss.y + dsin(turn + (k / 8) * TAU) * 9.5 : 0 }));
    const spots: { x: number; y: number }[] = boss ? ring : g.shuffle([...gathers]); while (spots.length < 6) spots.push(g.pick(floor));
    const take = (k: Made, z: HazardDef | null) => { if (z) quota[k] = Math.max(0, (quota[k] ?? 0) - 1); return z; }, used = new Set<HazardDef>(), left = (k: Made) => (quota[k] ?? 0) > 0;
    const most = pieces(spec, total), done: { x: number; y: number }[] = [];
    for (let k = 0; k < 40 && left("crane"); k++) { const z = take("crane", addHaz("crane", k < 12 && spots[k] ? spots[k] : g.pick(floor), 5, inside)); if (z) used.add(z); } // these need the most room, so they go first
    for (let k = 0; k < spots.length * 2 && done.length < most; k++) {
      const p = spots[k % spots.length], near = (a: HazardDef, b: HazardDef) => (a.x - p.x) ** 2 + (a.y - p.y) ** 2 - (b.x - p.x) ** 2 - (b.y - p.y) ** 2;
      const old = { car: d.hazards.filter((z) => z.k === "car" && !used.has(z)).sort(near), wall: [...byWall].filter((z) => !used.has(z)).sort(near) };
      const ok = PIECES.filter((q) => left(q.b) && (q.from ? old[q.from].length > 0 : left(q.a) && (q.a !== q.b || quota[q.a]! > 1))); if (!ok.length) break;
      const q = g.weighted(ok, (o) => o.w * Math.sqrt((o.from ? 1 : quota[o.a]!) * quota[o.b]!)), a = q.from ? old[q.from][0] : take(q.a, addHaz(q.a, p, 3.4, inside, 24, p)); if (!a) continue;
      used.add(a); const turn = g.int(0, 15), sides = Array.from({ length: 16 }, (_, i) => ((i + turn) / 16) * TAU), out = (s: number) => dcos(s) * (a.x - p.x) + dsin(s) * (a.y - p.y); // the second goes to the first free side
      if (q.from === "car") sides.sort((i, j) => out(j) - out(i)); // behind the car, seen from the crowd
      if (q.aim) sides.splice(0, 16, ...[0, 1, 2, 3].map((i) => ((turn + i) & 3) * (TAU / 4)));
      for (let i = 0; i < sides.length * (q.aim ? 5 : 2); i++) { const s = sides[i % sides.length], r = g.range(q.lo + 0.2, q.hi), z = take(q.b, addHaz(q.b, { x: a.x + dcos(s) * r, y: a.y + dsin(s) * r }, 0, inside || q.from === "wall", 1, q.aim ? a : p)); if (z) { used.add(z); done.push(a); break; } }
    }
    // single ones, never near the last. A few places stay quiet
    const quiet = mood === "loaded" || boss ? [] : g.shuffle([...floor]).filter((q) => done.every((o) => (o.x - q.x) ** 2 + (o.y - q.y) ** 2 > 144)).slice(0, total > 18 ? 1 : 2);
    const order = Object.keys(ks) as Made[], miss: Partial<Record<Made, number>> = {};
    const mine = OWN[mood]; for (let k = 0; k < 200 && count() < total; k++) {
      let open = order.filter((o) => o !== "car" && left(o) && (miss[o] ?? 0) < (mine?.[o] ? 40 : 12));
      if (!open.length) { open = order.filter((o) => o !== "car" && (miss[o] ?? 0) < (mine?.[o] ? 40 : 12)); if (!open.length) break; quota[g.weighted(open, (o) => ks[o]!)] = 1; continue; } // no room for that one: something else then
      const kind = g.weighted(open, (o) => quota[o]! * (mine?.[o] ? 3 : 1)); let to = floor[0], tv = -1;
      for (let i = 0; i < 9; i++) { const q = boss && k < 40 ? { x: boss.x + g.range(-17, 17), y: boss.y + g.range(-17, 17) } : g.pick(floor); let v = 1e9; for (const z of d.hazards) if (z.k !== "wall") v = Math.min(v, (z.x - q.x) ** 2 + (z.y - q.y) ** 2); v = Math.min(v, 150); if (k < 60 && quiet.some((o) => (o.x - q.x) ** 2 + (o.y - q.y) ** 2 < 100)) v = 0; if (v > tv) { tv = v; to = q; } }
      if (!take(kind, addHaz(kind, to, k < 60 ? 3.4 : 6, true)) && (!boss || k >= 40)) miss[kind] = (miss[kind] ?? 0) + 1;
    }
  }

  // caches, mostly indoors
  const caches: Zone["caches"] = [];
  const kinds = g.shuffle(["scrap", "scrap", "meds", "scrap", "meds", "scrap", "find", "scrap"] as Zone["caches"][number]["k"][]).slice(0, g.int(6, 8));
  if (!kinds.includes("find")) kinds[0] = "find";
  const twist = twistOf(spec.layout), opening = spec.line < 2 && spec.stop === 0; if (twist === "rich") for (const k of [...kinds]) kinds.push(k === "find" && kinds.filter((q) => q === "find").length > 1 ? "scrap" : k);
  for (const k of kinds) { const p = spot(60, 7, 1, g.chance(0.75) ? true : null) ?? spot(60, 6, 1, null); if (p) { caches.push({ x: p.x + 0.5, y: p.y + 0.5, k }); taken.push({ ...p, r: 4 }); } }

  // where the Hushed come from
  const edges: { x: number; y: number }[] = [];
  for (let k = 0; k < 4000 && edges.length < 26; k++) {
    const s = g.int(0, 3), o = g.int(2, (s < 2 ? w : h) - 3), dep = g.int(1, 3);
    const x = s < 2 ? o : s === 2 ? dep : w - 1 - dep, y = s < 2 ? (s ? h - 1 - dep : dep) : o;
    if (inMain(x, y) && !d.solid[d.i(x, y)] && field[d.i(x, y)] < 65535 && !edges.some((e) => (e.x - x) ** 2 + (e.y - y) ** 2 < 25)) edges.push({ x: x + 0.5, y: y + 0.5 });
  }
  if (edges.length < 5) return bad("closed off");

  // sleepers and wanderers
  const foes: Zone["foes"] = [];
  const mix = mixOf(spec), has: Partial<Record<FoeId, number>> = {}, few = (f: FoeId) => { const n = (has[f] = (has[f] ?? 0) + 1); return n > (MOST[f] ?? 999) * 0.5 ? "drifter" : f; };
  const ids = (Object.keys(mix.w) as FoeId[]).filter((f) => (FOE_LINE[f] ?? 0) <= spec.line);
  let budget = opening ? 45 : 84 + Math.min(80, spec.line * 5) + (spec.job === "endless" ? -30 : 0); const plain = budget, nap = twist === "full" ? 0.643 : twist === "open" ? 0.333 : 0.5; if (twist === "full") budget *= 1.4; else if (twist === "open") budget *= 0.75;
  if (twist === "rich") for (let k = 0, more = plain * 0.35; k < 400 && more > 0 && caches.length; k++) { // someone sits on all that
    const c = g.pick(caches), x = c.x + g.range(-6, 6), y = c.y + g.range(-6, 6), a = Math.floor(x), b = Math.floor(y); if (!inMain(a, b) || d.solid[d.i(a, b)] || (c.x - x) ** 2 + (c.y - y) ** 2 < 4 || (x - start.x - 0.5) ** 2 + (y - start.y - 0.5) ** 2 < 156) continue;
    let f = g.weighted(ids, (z) => mix.w[z]!); if (f === "low" || f === "moth") f = "drifter"; f = few(f); foes.push({ k: f, x, y, sleep: g.chance(0.6) }); more -= FOES[f].cost;
  }
  for (let k = 0; k < 900 && budget > 0; k++) {
    const p = spot(0, 0, 1, null, 40); if (!p) continue;
    if ((p.x - start.x) ** 2 + (p.y - start.y) ** 2 < 14 * 14) continue;
    let f = g.weighted(ids, (z) => mix.w[z]!);
    if (spec.rules.includes("runners") && f === "drifter" && g.chance(0.34)) f = "skitter";
    const pack = f === "drifter" ? g.int(1, 4) : f === "skitter" ? g.int(2, 3) : f === "moth" ? 5 : 1; f = few(f);
    for (let q = 0; q < pack; q++) {
      const x = p.x + 0.5 + (q ? g.range(-1.6, 1.6) : 0), y = p.y + 0.5 + (q ? g.range(-1.6, 1.6) : 0);
      if (!inMain(Math.floor(x), Math.floor(y)) || d.solid[d.i(Math.floor(x), Math.floor(y))] || (x - start.x - 0.5) ** 2 + (y - start.y - 0.5) ** 2 < 156) continue;
      foes.push({ k: f, x, y, sleep: f === "low" || g.chance(nap) }); budget -= FOES[f].cost;
    }
  }
  if (spec.job === "nest") for (const s of sites) for (let q = 0; q < 5; q++) { const x = s.x + g.range(-3, 3), y = s.y + g.range(-3, 3); if (inMain(Math.floor(x), Math.floor(y)) && !d.solid[d.i(Math.floor(x), Math.floor(y))] && (x - start.x - 0.5) ** 2 + (y - start.y - 0.5) ** 2 >= 156) foes.push({ k: "drifter", x, y, sleep: true }); }
  for (const s of beds) { // three to five sleepers around each keepsake, close but not in arm's reach
    const most = Math.min(5, 3 + (spec.line > 9 ? 1 : 0) + g.int(0, 1)), from = walk(d.solid, w, h, Math.floor(s.x), Math.floor(s.y)); let got = 0; for (let k = foes.length - 1; k >= 0; k--) if ((foes[k].x - s.x) ** 2 + (foes[k].y - s.y) ** 2 < 36) foes.splice(k, 1);
    for (let k = 0; k < 140 && got < most; k++) { const x = s.x + g.range(-4.4, 4.4), y = s.y + g.range(-4.4, 4.4), a = Math.floor(x), b = Math.floor(y), D = (x - s.x) ** 2 + (y - s.y) ** 2; if (D < 3.4 || !inMain(a, b) || d.solid[d.i(a, b)] || from[d.i(a, b)] > 70 || (k < 90 && d.room[d.i(a, b)] !== Math.max(0, s.id)) || d.keep[d.i(a, b)] || (x - start.x - 0.5) ** 2 + (y - start.y - 0.5) ** 2 < 156 || foes.some((f) => (f.x - x) ** 2 + (f.y - y) ** 2 < 0.8)) continue; foes.push({ k: spec.line > 11 && got === 1 ? "skitter" : "drifter", x, y, sleep: true }); got++; }
  }
  foes.push(...asleep);
  if (opening) { // five of them asleep around a drum on the way to the first goal: the first lesson
    const goal = sites.slice().sort((p, q) => (p.x - start.x) ** 2 + (p.y - start.y) ** 2 - (q.x - start.x) ** 2 - (q.y - start.y) ** 2)[0] ?? exit, G = walk(d.solid, w, h, ...near(d, goal)); let best: HazardDef | null = null, bv = 1e9;
    for (const z of d.hazards) if (z.k === "drum" && (z.x - start.x - 0.5) ** 2 + (z.y - start.y - 0.5) ** 2 > 210) { const q = near(d, z), i = d.i(q[0], q[1]); if (field[i] === 65535 || G[i] === 65535) continue; const v = field[i] + G[i]; if (v < bv) { bv = v; best = z; } }
    if (best) for (let k = 0, got = 0; k < 160 && got < 5; k++) { const x = best.x + g.range(-2.6, 2.6), y = best.y + g.range(-2.6, 2.6), a = Math.floor(x), b = Math.floor(y); if (!inMain(a, b) || d.solid[d.i(a, b)] || (x - best.x) ** 2 + (y - best.y) ** 2 < 0.9 || foes.some((f) => (f.x - x) ** 2 + (f.y - y) ** 2 < 0.6)) continue; foes.push({ k: "drifter", x, y, sleep: true }); got++; }
  }

  // checks
  const f2 = walk(d.solid, w, h, start.x, start.y);
  const reach = (x: number, y: number) => { for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) { const xx = Math.floor(x) + ox, yy = Math.floor(y) + oy; if (d.inb(xx, yy) && f2[d.i(xx, yy)] < 65535) return f2[d.i(xx, yy)]; } return -1; };
  let open = 0; for (let i = 0; i < n; i++) if (!d.solid[i]) open++;
  const openShare = open / n;
  let walkLen = 0, cur = start as { x: number; y: number }, left = sites.map((s) => s), why = "", playable = true;
  for (const s of [...sites, ...caches, ...sides, ...d.hazards, { k: "", ...exit }]) if (reach(s.x, s.y) < 0) { why = "something can't be reached"; playable = false; }
  while (left.length) { const fl = walk(d.solid, w, h, ...near(d, cur)); let bi = 0, bv = 1e9; left.forEach((s, i) => { const v = nearVal(d, fl, s); if (v < bv) { bv = v; bi = i; } }); walkLen += bv / 10; cur = left[bi]; left.splice(bi, 1); }
  { const fl = walk(d.solid, w, h, ...near(d, cur)); walkLen += nearVal(d, fl, exit) / 10; }
  if (openShare < 0.35 || openShare > 0.84) why = "floor share";
  if (walkLen > 290) why = "too far";
  if (walkLen < (sites.length ? 68 : 45)) why = "too close";
  // a second way round: block the middle of the shortest way and try again
  const block = new Uint8Array(n);
  { let x = exit.x, y = exit.y; const tot = f2[d.i(x, y)];
    for (let k = 0; k < 400; k++) { const v = f2[d.i(x, y)]; if (v === 0) break; if (v > 90 && v < tot - 90) for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) block[d.i(x + ox, y + oy)] = 1; let bx = x, by = y, bv = v; for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) { const xx = x + ox, yy = y + oy; if (d.inb(xx, yy) && f2[d.i(xx, yy)] < bv && !(ox && oy && (d.sol(x + ox, y) || d.sol(x, y + oy)))) { bv = f2[d.i(xx, yy)]; bx = xx; by = yy; } } if (bx === x && by === y) break; x = bx; y = by; } }
  const alt = walk(d.solid, w, h, start.x, start.y, undefined, block);
  const narrow = alt[d.i(exit.x, exit.y)] === 65535;
  let nearHazards = 0; for (const z of d.hazards) if (gathers.some((q) => (q.x - z.x) ** 2 + (q.y - z.y) ** 2 < 144)) nearHazards++;
  // worth another try or two, but some plans just have less room
  if (t < 2 && d.hazards.filter((z) => z.k !== "wall").length < (spec.job === "gather" ? 14 : total * 0.6)) why = "too few hazards";
  if (t < 2 && play.includes("wall") && !cracks.length) why = "no wall to open";
  const deadEnds = countDeadEnds(d);
  if (deadEnds > 6) why = "dead ends";
  if (foes.some((f) => (f.x - start.x) ** 2 + (f.y - start.y) ** 2 < 144)) why = "crowded start";
  const zone = finish(d, spec, t, { x: start.x + 0.5, y: start.y + 0.5 }, { x: exit.x + 0.5, y: exit.y + 0.5 }, foes, edges, narrow, gathers);
  if (line) zone.stops = { start: line.start, exit: line.exit };
  zone.sites = sites; zone.sides = sides; zone.caches = [...caches, ...locked]; // the locked ones come last and are never counted on
  return { zone, rep: { ok: !why, playable, why, openShare, walkLen, narrow, deadEnds, nearHazards } };
}
/** how well direction o (0 right, 1 down, 2 left, 3 up) points along x, y */
const facing = (o: number, x: number, y: number) => [x, y, -x, -y][o];
/** the cells a parked car fills */
function carCells(d: Draft, c: HazardDef): number[] {
  const across = Math.abs(dcos(c.r)) > 0.7, cw = across ? 4 : 2, ch = across ? 2 : 4, x0 = Math.floor(c.x - cw / 2), y0 = Math.floor(c.y - ch / 2), out: number[] = [];
  for (let y = y0; y < y0 + ch; y++) for (let x = x0; x < x0 + cw; x++) if (d.inb(x, y) && d.solid[d.i(x, y)] === LOW) out.push(d.i(x, y));
  return out;
}
/** The street plan parks the cars. This keeps as many as the street should have, never two side by side, and parks more in a jam. */
function keepCars(d: Draft, spec: ZoneSpec, total: number) {
  const g = d.rng, jam = spec.mood === "jam", few = spec.line <= 1 && (spec.stop ?? 1) <= 0;
  const oil = kindsFor(spec).includes("oil") && spec.mood !== "bare" ? d.hazards.filter((z) => z.k === "oil") : []; // slicks a plan has drawn stay. Anything else is placed here
  for (const z of d.hazards) if (z.k !== "car" && z.k !== "oil" && z.k !== "wall") d.set(Math.floor(z.x), Math.floor(z.y), OPEN);
  d.hazards = d.hazards.filter((z) => z.k === "car");
  if (jam || (few && !d.hazards.length)) { const spots: { x: number; y: number; r: number }[] = []; for (let t = 0; t < 500; t++) { const x = g.int(4, d.w - 5), y = g.int(4, d.h - 5); if (d.lane[d.i(x, y)] && !onRail(d, y)) spots.push({ x, y, r: g.int(0, 1) * (Math.PI / 2) }); } parkCars(d, jam ? Math.max(0, 22 - d.hazards.length) : 1, spots); }
  const cars = d.hazards.length, s = shares(spec, cars), all = Object.values(s).reduce((a, b) => a + b, 0);
  const most = jam ? Math.max(9, Math.round(total * 0.75)) : few ? g.int(1, 2) : Math.min(cars, Math.round((total * (s.car ?? 0)) / all + g.range(-0.4, 0.4)));
  const kept: HazardDef[] = []; for (const c of g.shuffle([...d.hazards])) if (kept.length < most && !kept.some((o) => (o.x - c.x) ** 2 + (o.y - c.y) ** 2 < gap("car", "car") ** 2)) kept.push(c); else for (const i of carCells(d, c)) d.solid[i] = OPEN;
  for (const z of oil) if (!kept.some((o) => (o.x - z.x) ** 2 + (o.y - z.y) ** 2 < gap(o.k, "oil") ** 2)) kept.push(z);
  d.hazards = kept;
}
function onRail(d: Draft, y: number) { return d.rails.some((r) => Math.abs(r.y - y - 0.5) < 2.6); }
function near(d: Draft, p: { x: number; y: number }): [number, number] {
  const x = Math.floor(p.x), y = Math.floor(p.y);
  for (let r = 0; r < 3; r++) for (let oy = -r; oy <= r; oy++) for (let ox = -r; ox <= r; ox++) if (d.inb(x + ox, y + oy) && !d.solid[d.i(x + ox, y + oy)]) return [x + ox, y + oy];
  return [x, y];
}
function nearVal(d: Draft, f: Uint16Array, p: { x: number; y: number }): number { const [x, y] = near(d, p); return f[d.i(x, y)]; }
/** Coarse 4 m map: chains of three or more squares that lead nowhere. */
function countDeadEnds(d: Draft): number {
  const W = Math.floor(d.w / 4), H = Math.floor(d.h / 4), node = new Uint8Array(W * H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let c = 0; for (let b = 0; b < 4; b++) for (let a = 0; a < 4; a++) if (!d.solid[d.i(x * 4 + a, y * 4 + b)]) c++; node[y * W + x] = c >= 7 ? 1 : 0; }
  const link = (x: number, y: number, ox: number, oy: number) => { const xx = x + ox, yy = y + oy; if (xx < 0 || yy < 0 || xx >= W || yy >= H || !node[yy * W + xx]) return false; for (let k = 0; k < 4; k++) { const ax = ox ? (ox > 0 ? x * 4 + 3 : x * 4) : x * 4 + k, ay = oy ? (oy > 0 ? y * 4 + 3 : y * 4) : y * 4 + k; if (!d.solid[d.i(ax, ay)] && !d.solid[d.i(ax + ox, ay + oy)]) return true; } return false; };
  let count = 0;
  for (let round = 0; round < 3; round++) { const cut: number[] = []; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (node[y * W + x]) { let c = 0; for (const [ox, oy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (link(x, y, ox, oy)) c++; if (c === 1) cut.push(y * W + x); } if (round === 2) count = cut.length; for (const i of cut) node[i] = 0; }
  return count;
}
function finish(d: Draft, spec: ZoneSpec, tries: number, start: { x: number; y: number }, exit: { x: number; y: number }, foes: Zone["foes"], edges: Zone["edges"], narrow: boolean, gathers: Zone["gathers"]): Zone {
  return { spec, tries, narrow, w: d.w, h: d.h, solid: d.solid, surf: d.surf, room: d.room, tall: d.tall, lane: d.lane, buildings: d.buildings, props: d.props, hazards: d.hazards, rails: d.rails, caches: d.caches, sites: [], sides: [], lamps: d.lamps, sealed: d.sealed, foes, edges, gathers, start, exit };
}
void WALL;
