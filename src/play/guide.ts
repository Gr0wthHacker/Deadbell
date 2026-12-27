/** Where the arrow points: the next thing to do, along a path you can walk. */
import type { Input } from "../core/contract";
import type { Sim } from "../core/sim";

export const ACT_NONE: Input = { dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 };
export function target(s: Sim): { x: number; y: number; d: number; a: number } | null {
  let t: { x: number; y: number } | null = null; const D = (q: { x: number; y: number }) => s.playerField[s.cell(q.x, q.y)] === 65535 ? 1e6 + (q.x - s.x) ** 2 + (q.y - s.y) ** 2 : s.playerField[s.cell(q.x, q.y)];
  if (s.exitOpen || s.carry) t = s.zone.exit;
  else if (s.job === "gather") { if (s.hint && s.hint.n) return null; let bd = 1e9; for (const h of s.haz) if (h.k !== "cable" && h.st === 0) { const d = D(h); if (d < bd) { bd = d; t = h; } } }
  else if (s.job === "escort") { const a = s.allies.filter((q) => q.k.startsWith("survivor") && !q.dead && !q.safe && !q.found).sort((p, q) => D(p) - D(q))[0]; t = a ?? s.zone.exit; }
  else if (s.job !== "endless") t = s.sites.filter((q) => !q.done && !q.side).sort((p, q) => D(p) - D(q))[0] ?? null;
  if (!t && s.marker) t = s.marker; if (!t) return null;
  // walk back from the target toward the player until about five meters away
  const w = s.w, f = s.playerField; let c = s.cell(t.x, t.y); if (f[c] === 65535) { let bd = 1e9, bc = c; for (let oy = -2; oy <= 2; oy++) for (let ox = -2; ox <= 2; ox++) { const x = Math.floor(t.x) + ox, y = Math.floor(t.y) + oy; if (x < 0 || y < 0 || x >= w || y >= s.h) continue; const v = f[y * w + x]; if (v < 65535 && v < bd) { bd = v; bc = y * w + x; } } c = bc; }
  const total = f[c]; let gx = t.x, gy = t.y;
  if (total < 65535 && total > 60) for (let k = 0; k < 400 && f[c] > 48; k++) { let b = c; const x = c % w, y = (c - x) / w; for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) { const q = (y + oy) * w + x + ox; if (x + ox >= 0 && x + ox < w && q >= 0 && q < f.length && f[q] < f[b]) b = q; } if (b === c) break; c = b; gx = (c % w) + 0.5; gy = Math.floor(c / w) + 0.5; }
  return { x: t.x, y: t.y, d: total < 65535 ? total / 10 : Math.hypot(t.x - s.x, t.y - s.y), a: Math.atan2(gy - s.y, gx - s.x) };
}
