/** What the strange conditions of the Deep Line look like: light on the ground, and nothing else. Reads core/strange.ts, never changes it. */
import { ODD } from "../core/deep";
import type { Sim } from "../core/sim";

interface Lights { add(x: number, y: number, z: number, r: number, col: number, a: number, floor?: boolean): void }
const COLD = 0x8fd0ff, GRAVE = 0x9be0a0, LAMP = 0xffc46a, HASTE = 0xff6a4a;
/** once a frame. x, z: the player, so that nothing off screen is drawn */
export function deepLight(s: Sim, G: Lights, x: number, z: number, T: number, still: boolean) {
  const o = s.strange; if (!o) return; const near = (a: number, b: number) => (a - x) ** 2 + (b - z) ** 2 < 300, beat = still ? 0.5 : 0.5 + 0.5 * Math.sin(T * 5);
  for (const q of o.up) if (near(q.x, q.y)) { const k = 1 - Math.max(0, Math.min(1, (q.at - s.t) / ODD.rise.wait)); G.add(q.x, 0.06, q.y, 0.5 + 0.7 * k, GRAVE, 0.25 + 0.5 * k, true); } // the ground where someone is about to get up
  if (s.odd("ward")) for (const f of s.foes) { if (!near(f.x, f.y)) continue; if ((f.kept ?? 0) > s.t) G.add(f.x, 0.06, f.y, 0.72, COLD, 0.42, true); else if (f.d.cost >= ODD.ward.cost && !f.d.boss && f.d.cost < 40) G.add(f.x, 0.07, f.y, 1.7 + 0.25 * beat, COLD, 0.55, true); } // the big ring is the one to go for
  if (s.odd("spark")) for (const f of s.foes) if ((f.shown ?? 0) > s.t && near(f.x, f.y)) G.add(f.x, 0.06, f.y, 0.7, LAMP, 0.35, true);
  if (o.running) for (const f of s.foes) if (near(f.x, f.y) && !f.d.boss) G.add(f.x, 0.06, f.y, 0.62, HASTE, 0.22 + 0.16 * beat, true);
}
