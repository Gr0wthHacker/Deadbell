/** Where the arrow points: the next thing to do, along a path you can walk. */
import type { Input } from "../core/contract";
import { jobPoint } from "../core/jobs";
import type { Sim } from "../core/sim";

export const ACT_NONE: Input = { dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 };
export function target(s: Sim): { x: number; y: number; d: number; a: number } | null {
  let t: { x: number; y: number } | null = null; const D = (q: { x: number; y: number }) => s.playerField[s.cell(q.x, q.y)] === 65535 ? 1e6 + (q.x - s.x) ** 2 + (q.y - s.y) ** 2 : s.playerField[s.cell(q.x, q.y)];
  if (s.exitOpen || s.carry) t = s.zone.exit;
  else if (s.md) { t = jobPoint(s); if (!t) return null; }
  else if (s.job === "gather") { if (s.hint && s.hint.n) return null; let bd = 1e9; for (const h of s.haz) if (h.k !== "cable" && h.k !== "wall" && h.k !== "hydrant" && h.st === 0) { const d = D(h); if (d < bd) { bd = d; t = h; } } }
  else if (s.job === "escort") { const a = s.allies.filter((q) => q.k.startsWith("survivor") && !q.dead && !q.safe && !q.found).sort((p, q) => D(p) - D(q))[0]; t = a ?? s.zone.exit; }
  else if (s.job !== "endless") t = jobPoint(s) ?? s.sites.filter((q) => !q.done && !q.side).sort((p, q) => D(p) - D(q))[0] ?? null;
  if (!t && s.marker) t = s.marker; if (!t) return null;
  // walk back from the target toward the player
  const w = s.w, f = s.playerField; let c = s.cell(t.x, t.y); if (f[c] === 65535) { let bd = 1e9, bc = c; for (let oy = -2; oy <= 2; oy++) for (let ox = -2; ox <= 2; ox++) { const x = Math.floor(t.x) + ox, y = Math.floor(t.y) + oy; if (x < 0 || y < 0 || x >= w || y >= s.h) continue; const v = f[y * w + x]; if (v < 65535 && v < bd) { bd = v; bc = y * w + x; } } c = bc; }
  // then aim at the furthest step of that path you can see, so the arrow never points through a wall
  const total = f[c]; let gx = t.x, gy = t.y;
  if (total < 65535 && !(total < 90 && clear(s, t.x, t.y))) {
    let found = false; for (let k = 0; k < 600; k++) { const x = c % w, y = (c - x) / w; if (f[c] <= 90 && clear(s, x + 0.5, y + 0.5)) { gx = x + 0.5; gy = y + 0.5; found = true; break; } let b = c; for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) { const q = (y + oy) * w + x + ox; if (x + ox >= 0 && x + ox < w && q >= 0 && q < f.length && f[q] < f[b]) b = q; } if (b === c) break; c = b; }
    if (!found) { gx = (c % w) + 0.5; gy = Math.floor(c / w) + 0.5; }
  }
  return { x: t.x, y: t.y, d: total < 65535 ? total / 10 : Math.hypot(t.x - s.x, t.y - s.y), a: Math.atan2(gy - s.y, gx - s.x) };
}
/** nothing solid, low walls included, on the straight line from the player */
function clear(s: Sim, x: number, y: number): boolean {
  const dx = x - s.x, dy = y - s.y, n = Math.ceil(Math.hypot(dx, dy) / 0.3); for (let i = 1; i < n; i++) { const c = s.cell(s.x + (dx * i) / n, s.y + (dy * i) / n); if (s.solid[c]) return false; } return true;
}
/** Everyone who would hear a sound made at a point, by the same rule the simulation uses. */
export function hearers(s: Sim, x: number, y: number, r: number): Set<number> {
  const out = new Set<number>(), thin = s.on("thinwalls");
  for (const f of s.foes) { if (f.dead || f.k === "nest" || f.stun > 0) continue; const R = r * (f.st === 0 ? 0.6 : 1) * (f.d.hear > 1 ? Math.min(1.7, 0.7 + f.d.hear * 0.3) : f.d.hear), d2 = (f.x - x) ** 2 + (f.y - y) ** 2; if (d2 > R * R || (d2 > R * R * 0.4225 && !thin && !s.los(x, y, f.x, f.y))) continue; out.add(f.id); }
  return out;
}
