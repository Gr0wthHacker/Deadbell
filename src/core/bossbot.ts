/** What someone who has learned a boss would do next. For the stand-in players in bot.ts: it reads only what is on the screen. */
import { hidden, knowsPart, onLane } from "./bosses";
import { datan2, dcos, dsin, TAU } from "./dmath";
import type { FoeE, Sim } from "./sim";

interface P { x: number; y: number }
export interface Tip { /** where to stand */ go?: P & { stay: number }; /** where a bell helps */ bell?: P; swap?: boolean; /** dash this way, now */ dash?: number; /** that dash is to get away, so it takes quick hands */ out?: boolean; /** ground to keep off */ bad: { x: number; y: number; r: number; w: number }[]; /** nobody to shoot at: no running after it */ lost?: boolean }
const far = (a: P, b: P) => Math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2), way = (a: P, b: P) => datan2(b.y - a.y, b.x - a.x);
const open = (s: Sim, x: number, y: number) => !s.sol(Math.floor(x), Math.floor(y)) && s.playerField[s.cell(x, y)] < 65535;
/** knows: they have the trick in mind right now. Without it they only keep out of the way */
export function bossTip(s: Sim, f: FoeE, knows: boolean): Tip {
  const b = f.b, t: Tip = { bad: [] }, d = far(s, f); if (!b) return t;
  switch (f.k) {
    case "postmaster": {
      for (const p of s.parcels) if (!p.root && p.left < 1.9 && far(p, s) < 5) t.bad.push({ x: p.x, y: p.y, r: p.r + 0.3, w: 2 }); if (!knows || f.vuln > 2) break;
      const you = s.parcels.find((p) => p.you && p.left > 1); if (you) { const a = way(you, f), x = f.x + dcos(a) * 2.6, y = f.y + dsin(a) * 2.6; if (open(s, x, y)) t.go = { x, y, stay: 0.8 }; break; }
      let bv = 1e9; for (const p of s.parcels) { const D = far(p, s), F = far(p, f); if (p.root || p.air > 0 || p.left < 1.25 || D > 6.5 || F > 8 || F < 1 || !s.los(p.x, p.y, f.x, f.y)) continue; const a = way(p, f), x = p.x - dcos(a) * 0.95, y = p.y - dsin(a) * 0.95; if (!open(s, x, y)) continue; const v = D + (p.left < 1.8 ? 2 : 0); if (v >= bv || s.dashCd > p.left - 1) continue; bv = v; t.go = { x, y, stay: 0.3 }; const m = way(s, p), off = Math.abs(((m - a + TAU * 1.5) % TAU) - TAU / 2); t.dash = D < 1.2 && off < 0.8 && s.dashCd <= 0 ? m : undefined; } break;
    }
    case "carousel": { if (knows && f.vuln <= 0 && d < 9 && s.bellCharges > 0) { const a = way(f, s); t.bell = { x: f.x + dcos(a + 1.2) * 4, y: f.y + dsin(a + 1.2) * 4 }; } if (!knows) break; const a = way(f, s), R = f.vuln > 0 ? 3.4 : 5.4; if (d < 4.6 && f.vuln <= 0) for (const k of [0, 0.5, -0.5, 1, -1]) { const x = f.x + dcos(a + k) * R, y = f.y + dsin(a + k) * R; if (open(s, x, y)) { t.go = { x, y, stay: 0.7 }; break; } } break; }
    case "diver": {
      if (b.mode === "rise") break; if (!knows || (!b.under && b.cd2 > 1.6)) break; let bd = 13, q: P | null = null, R = 2; for (const h of s.haz) { const ok = h.k === "drum" ? h.st === 0 : h.k === "car" ? h.st < 3 : h.k === "cable" && h.st === 0; if (!ok) continue; const D = far(h, s); if (D < bd) { bd = D; q = h; R = h.k === "drum" ? 1.6 : h.k === "car" ? 2.2 : 2.8; } } for (const p of s.pools) if (p.ice > 1 && far(p, s) < bd) { bd = far(p, s); q = p; R = p.r * 0.5; }
      if (q) { const a = way(q, s); for (const k of [0, 0.7, -0.7, 1.4, -1.4, 2.2, -2.2, 3]) { const x = q.x + dcos(a + k) * R, y = q.y + dsin(a + k) * R; if (open(s, x, y)) { t.go = { x, y, stay: 0.5 }; break; } } } break;
    }
    case "understudy": { if (knows && s.weapons.length > 1 && f.vuln <= 0 && knowsPart(s, b) && b.oy <= s.t) t.swap = true; break; }
    case "signalman": {
      for (const l of s.lanes) for (const [x, y, a, n] of [[l.x, l.y, l.a, l.len], [l.bx, l.by, l.a2, l.len2]]) for (let q = 0.8; q < n; q += 1.6) { const X = x + dcos(a) * q, Y = y + dsin(a) * q; if ((X - s.x) ** 2 + (Y - s.y) ** 2 < 40) t.bad.push({ x: X, y: Y, r: l.half + 0.55, w: l.at < 0 && l.wait > 1.7 ? 1.8 : 5 }); }
      const hot = s.lanes.find((q) => (q.at >= 0 || q.wait < 0.35) && onLane(q, s.x, s.y, 0.2)); if (hot && s.dashCd <= 0) { const u = hot.len2 && onLane({ ...hot, len: 0, x: -99 }, s.x, s.y, 0.2) ? hot.a2 : hot.a, side = -(s.x - hot.x) * dsin(u) + (s.y - hot.y) * dcos(u) > 0 ? 1 : -1; for (const k of [side, -side]) if (open(s, s.x - dsin(u) * k * 2.2, s.y + dcos(u) * k * 2.2)) { t.dash = u + (k * TAU) / 4; t.out = true; return t; } }
      const l = s.lanes.find((q) => q.at < 0 && q.wait > 0.9); if (!l || !knows || f.vuln > 0) break; const nx = -dsin(l.a), ny = dcos(l.a), on = (s.x - l.x) * dcos(l.a) + (s.y - l.y) * dsin(l.a), side = (f.x - l.x) * nx + (f.y - l.y) * ny, k = side > 0 ? -1 : 1; if (onLane(l, f.x, f.y, -0.1) && !onLane(l, s.x, s.y, 0.6)) break;
      for (const R of [2.5, 3.2]) { const x = l.x + dcos(l.a) * on + nx * k * R, y = l.y + dsin(l.a) * on + ny * k * R; if (open(s, x, y)) { t.go = { x, y, stay: 0.7 }; break; } } if (!t.go && s.bellCharges > 0) t.bell = { x: l.x + dcos(l.a) * on, y: l.y + dsin(l.a) * on }; break;
    }
    case "hush": {
      if (!hidden(f)) break; t.lost = true; let p: P | null = null; for (let i = s.prints.length - 1; i >= 0; i--) if (!s.prints[i].fake || !knows) { p = s.prints[i]; break; } if (!p) break; const D = far(p, s); if (D < 6) t.bad.push({ x: p.x, y: p.y, r: 2.6, w: 1.2 });
      if (knows && s.bellCharges > 0 && b.cd4 < 4 && D < 9) { const a = way(p, s); for (const k of [0, 0.7, -0.7, 1.3, -1.3]) { const x = p.x + dcos(a + k) * 6.4, y = p.y + dsin(a + k) * 6.4; if (open(s, x, y) && !s.quiets.some((q) => far(q, { x, y }) < q.r)) { t.bell = { x, y }; break; } } }
      if (knows && b.phase && !s.bellCharges) { let bd = 12; for (const l of s.zone.lamps) { const v = far(l, s); if (v < bd && v > 1) { bd = v; t.go = { x: l.x, y: l.y, stay: 1.6 }; } } } break;
    }
    case "lamplighter": { if (!knows || f.vuln > 0) break; let bd = 14; s.zone.lamps.forEach((l, i) => { const v = far(l, s); if (s.lampsOn[i] && v < bd) { bd = v; t.go = { x: l.x, y: l.y, stay: 3 }; } }); break; }
    case "choir": { if (knows && s.bellCharges > 0 && f.vuln <= 0 && d < 12) { const a = way(f, s); t.bell = { x: f.x + dcos(a) * 5, y: f.y + dsin(a) * 5 }; } break; }
    default:
  }
  return t;
}
