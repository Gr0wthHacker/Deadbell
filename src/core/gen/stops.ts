/** The tram line: every stop of a ride begins and ends at a real tram stop. A strip along one long side of the map holds a pavement, a platform and the track,
 *  open at both ends where the line comes in and goes on. The street plan meets it with at least two ways through. */
import type { BiomeId } from "../data";
import { type Draft, LOW, OPEN, S, VOID, WALL } from "./zone";

/** x, y: middle of the platform where you wait. ry: middle of the track. dir: which way the tram runs, 1 to the right */
export interface Stop { x: number; y: number; ry: number; dir: 1 | -1 }
interface Strip { side: 0 | 1; py: number; ry: number }
/** rows added: one of backdrop, three of track, four of platform. The old border row becomes pavement too */
const DEEP = 8;
const LOOK: Record<BiomeId, { bed: number; floor: number; back: string; gap: number; bits: [string, number][] }> = {
  oldtown: { bed: S.cobble, floor: S.paving, back: "rimhouse", gap: 4, bits: [["planter", 2], ["bin", 2], ["newsstand", 1], ["phonebox", 0.7], ["bench", 1.5]] },
  rows: { bed: S.asphalt, floor: S.paving, back: "tree_oak", gap: 4, bits: [["mailbox", 1.5], ["bin", 2], ["hedge", 2], ["bench", 1.5], ["trashbags", 1]] },
  port: { bed: S.concrete, floor: S.asphalt, back: "container", gap: 6, bits: [["pallet_goods", 2], ["spool", 1.5], ["crate", 1.5], ["bin", 1]] },
  switchyard: { bed: S.gravel, floor: S.concrete, back: "noisewall", gap: 4, bits: [["sleepers", 1.5], ["crate", 1.5], ["bin", 1.5], ["bench", 1.5]] },
  pinewood: { bed: S.gravel, floor: S.wood, back: "pine_a", gap: 3, bits: [["woodpile", 2], ["stump", 2], ["bush", 3], ["rock_a", 1.5]] },
  galleria: { bed: S.gravel, floor: S.tile, back: "", gap: 4, bits: [["plant_pot", 2], ["vending", 1.5], ["bench_mall", 2], ["bin", 1]] },
};

/** biggest connected floor of the plan */
function mainFloor(d: Draft): Uint8Array {
  const n = d.w * d.h, id = new Int32Array(n).fill(-1), st: number[] = []; let best = -1, top = 0, c = 0;
  for (let i = 0; i < n; i++) if (!d.solid[i] && id[i] < 0) { let k = 0; st.push(i); id[i] = c; while (st.length) { const j = st.pop()!; k++; const x = j % d.w; for (const q of [x > 0 ? j - 1 : -1, x < d.w - 1 ? j + 1 : -1, j - d.w, j + d.w]) if (q >= 0 && q < n && !d.solid[q] && id[q] < 0) { id[q] = c; st.push(q); } } if (k > top) { top = k; best = c; } c++; }
  const out = new Uint8Array(n); for (let i = 0; i < n; i++) out[i] = id[i] === best ? 1 : 0; return out;
}
/** takes a closed building away, and closes the gap it leaves in the numbering */
function raze(d: Draft, id: number) {
  const b = d.buildings[id - 1]; for (let i = 0; i < d.room.length; i++) if (d.room[i] === id) { d.room[i] = 0; d.solid[i] = OPEN; } else if (d.room[i] > id) d.room[i]--;
  d.props = d.props.filter((p) => p.x < b.x || p.y < b.y || p.x > b.x + b.w || p.y > b.y + b.h); for (const p of d.props) if (p.k === "doorway" && p.v > id) p.v--;
  d.buildings.splice(id - 1, 1); d.buildings.forEach((q, k) => { q.id = k + 1; });
}
/** Finds the ways from the plan onto a strip on this side, and opens more when there are too few. False when it can't be done, as where the plan ends in water. */
function meet(d: Draft, side: 0 | 1, apply: boolean): boolean {
  const { w, h } = d, floor = mainFloor(d), row = (k: number) => (side ? h - 1 - k : k), ways: number[] = [];
  let run = 0; for (let x = 2; x <= w - 2; x++) { if (x < w - 2 && floor[d.i(x, row(1))] && d.solid[d.i(x, row(0))] !== VOID) run++; else { if (run >= 2) for (let q = x - run + 1; q < x; q += 9) ways.push(q); run = 0; } }
  const apart = (x: number, r: number) => ways.every((q) => Math.abs(q - x) >= r), spread = () => (ways.length > 1 ? Math.max(...ways) - Math.min(...ways) : 0);
  for (let k = 0; k < 4 && (ways.length < 3 || spread() < 16); k++) {
    let best: { x: number; deep: number; raze: Set<number> } | null = null, bv = 1e9;
    for (let x = 4; x < w - 7; x++) { if (!apart(x + 1, 11)) continue; let v = Math.abs(x - w / 2) * 0.05 + ((x * 7919) % 5) * 0.3, deep = 0; const gone = new Set<number>(); let ok = false;
      for (let y = 1; y < 11; y++) { let open = 0; for (let a = x; a < x + 3; a++) { const i = d.i(a, row(y)), s = d.solid[i]; if (s === VOID || d.hazards.some((z) => Math.abs(z.x - a - 0.5) < 2.6 && Math.abs(z.y - row(y) - 0.5) < 2.6)) v += 500; if (floor[i]) open++; else if (s === WALL) { const id = d.room[i]; if (id && !d.buildings[id - 1].open) { if (!gone.has(id)) { const b = d.buildings[id - 1]; gone.add(id); v += 6 + b.w * b.h * 0.12 + (b.w * b.h > 90 ? 60 : 0); } } else v += 1.4; } else if (s) v += 0.8; } if (open === 3) { ok = true; break; } deep = y; v += 0.7; }
      if (ok && v < bv) { bv = v; best = { x, deep, raze: gone }; } }
    if (!best || bv > 120) break; ways.push(best.x + 1); if (!apply) continue;
    for (const id of [...best.raze].sort((a, b) => b - a)) raze(d, id);
    for (let y = 1; y <= best.deep; y++) for (let a = best.x; a < best.x + 3; a++) { const i = d.i(a, row(y)); d.solid[i] = OPEN; d.lane[i] = 1; d.keep[i] = 1; d.props = d.props.filter((p) => Math.abs(p.x - a - 0.5) > 0.9 || Math.abs(p.y - row(y) - 0.5) > 0.9); }
  }
  return ways.length > 1 && spread() >= 12;
}
/** makes the map longer on one side and lays the line there */
function lay(d: Draft, side: 0 | 1, biome: BiomeId): Strip {
  const { w, h } = d, L = LOOK[biome], oy = side ? 0 : DEEP, H = h + DEEP, n = w * H, off = oy * w;
  for (const k of ["solid", "surf", "room", "tall", "lane", "keep"] as const) { const a = new Uint8Array(n); a.set(d[k], off); d[k] = a; }
  d.props = d.props.filter((p) => (side ? p.y < h - 0.9 : p.y > 0.9)); d.h = H;
  if (oy) { for (const l of [d.buildings, d.props, d.hazards, d.rails, d.caches, d.sites, d.sides, d.lamps, d.sealed] as { y: number }[][]) for (const q of l) q.y += oy; for (const z of d.hazards) if (z.cells) z.cells = z.cells.map((c) => c + off); }
  // rows counted from the outside in: 0 backdrop, 1 to 3 track, 4 to 7 platform, 8 the old border
  const at = (k: number) => (side ? H - 1 - k : k), g = d.rng;
  for (let k = 0; k <= DEEP; k++) for (let x = 0; x < w; x++) {
    const i = d.i(x, at(k)), end = x === 0 || x === w - 1; if (k === DEEP && (d.solid[i] === VOID || end)) continue;
    d.solid[i] = k === 0 || (end && k > 3) ? WALL : OPEN; d.surf[i] = k < 1 ? L.floor : k < 4 ? L.bed : L.floor; d.lane[i] = k < 4 ? 2 : 1; d.room[i] = 0; d.tall[i] = 0; d.keep[i] = k < 4 ? 1 : 0;
  }
  const back = side && biome === "rows" ? "hedge" : side && biome === "pinewood" ? "bush" : L.back, gap = back === L.back ? L.gap : 1; /* nothing tall between you and the tram */ if (back) for (let x = 0; x < w; x += gap) d.prop(back, x + 0.5, side ? H - 0.5 : 0.5, g.f() * 6.28, 1, g.int(0, 3)); if (L.back) for (const x of [0.5, w - 0.5]) d.prop(L.back, x, at(6) + 0.5, g.f() * 6.28, 1, g.int(0, 3));
  const ry = at(2) + 0.5; for (let x = 2; x <= w; x += 4) d.prop("rail", x, ry, 0);
  d.rails.push({ y: ry, first: 1e9, every: 1e9, dir: 1, live: false });
  for (let x = g.int(4, 7); x < w - 4; x += g.int(9, 12)) if (d.block(biome === "galleria" ? "plant_pot" : "lamp_street", x, at(7), side ? Math.PI / 2 : -Math.PI / 2)) d.lamps.push({ x: x + 0.5, y: at(7) + 0.5, c: biome === "galleria" ? 2 : 0, on: g.chance(0.8), ht: biome === "galleria" ? 2.6 : 3.4 });
  return { side, py: at(5), ry };
}
/** shelter, sign, benches and light. The waiting ground stays clear */
function dress(d: Draft, s: Strip, x: number, biome: BiomeId) {
  const g = d.rng, wall = s.side ? s.py - 2 : s.py + 2, face = s.side ? 0 : Math.PI, L = LOOK[biome];
  for (let a = x - 6; a <= x + 6; a++) for (let k = -4; k <= 4; k++) { const y = s.py + k; if (!d.inb(a, y) || d.lane[d.i(a, y)] === 2) continue; if (k * (s.side ? -1 : 1) > 2) continue; d.props = d.props.filter((p) => !(Math.floor(p.x) === a && Math.floor(p.y) === y)); d.lamps = d.lamps.filter((l) => !(Math.floor(l.x) === a && Math.floor(l.y) === y)); if (d.solid[d.i(a, y)] === LOW) d.set(a, y, OPEN); }
  const sx = s.side ? x : x - 5; /* on the near side it would stand in front of you, so it goes to one side */ for (let a = sx - 1; a <= sx + 1; a++) d.set(a, wall, LOW); d.prop("bus_stop", sx + 0.5, wall + 0.5, face);
  d.block("tram_post", x + 3, wall, 0); for (const a of [s.side ? x - 3 : x + 1, x + 5]) d.block(biome === "galleria" ? "bench_mall" : "bench", a, wall, face);
  if (biome !== "galleria") d.block("lamp_street", s.side ? x - 5 : x - 2, wall, s.side ? Math.PI / 2 : -Math.PI / 2); d.lamps.push({ x: (s.side ? x - 5 : x - 2) + 0.5, y: wall + 0.5, c: biome === "galleria" ? 2 : 0, on: true, ht: 3.4 }, { x: sx + 0.5, y: wall + (s.side ? 1.4 : -0.4), c: 4, on: true, ht: 2.1 });
  for (let a = x - 4; a <= x + 4; a++) for (let k = -2; k <= 2; k++) if (d.inb(a, s.py + k)) d.keep[d.i(a, s.py + k)] = 1;
  for (let k = 0; k < 7; k++) { const a = g.int(3, d.w - 4); if (Math.abs(a - x) > 7) d.block(g.weighted(L.bits, (z) => z[1])[0], a, wall, face, g.int(0, 3)); }
}
/** Lays one or two lines and puts the stops on them. start is null when the plan has room for one line only and it is too short for two stops. */
export function tramLine(d: Draft, biome: BiomeId): { start: Stop | null; exit: Stop } | null {
  const g = d.rng, sides = g.shuffle([0, 1] as (0 | 1)[]).filter((s) => meet(d, s, false)); if (!sides.length) return null;
  const two = sides.length > 1 && g.chance(0.7), use = two ? sides : sides.slice(0, 1); for (const s of use) meet(d, s, true);
  const made = use.map((s) => lay(d, s, biome)); if (made.length > 1 && use[1] === 0) { made[0].py += DEEP; made[0].ry += DEEP; } // the second one pushed everything down
  const dir = g.chance(0.5) ? 1 : -1, out = made[0], stop = (s: Strip, x: number, k: 1 | -1): Stop => ({ x: x + 0.5, y: s.py + 0.5, ry: s.ry, dir: k }), side = g.chance(0.5);
  let ex = g.int(10, d.w - 11), start: Stop | null = null;
  if (two) { const sx = g.int(10, d.w - 11); dress(d, made[1], sx, biome); start = stop(made[1], sx, g.chance(0.5) ? 1 : -1); }
  else if (d.w >= 68 && g.chance(0.45)) { ex = side ? g.int(d.w - 12, d.w - 10) : g.int(9, 11); const sx = side ? g.int(9, 11) : g.int(d.w - 12, d.w - 10); dress(d, out, sx, biome); start = stop(out, sx, dir); }
  dress(d, out, ex, biome); return { start, exit: stop(out, ex, dir) };
}
