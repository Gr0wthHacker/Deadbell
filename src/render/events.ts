/** Draws the street events. Reads their state from the simulation, never changes it. */
import type { Ev, Sim } from "../core/sim";
import type { StreetE } from "../core/street";
import type { Crowd } from "./crowd";
import * as THREE from "three";
import { Fx, Glows } from "./fx";

/** Their own floor marks and glows. Drawn from both sides: the shared ones in fx.ts lie face down and are never seen. */
export class StreetArt {
  floor: Fx; G: Glows;
  constructor(scene: THREE.Object3D) { this.floor = new Fx(scene, 0.02); this.G = new Glows(scene, 110); for (const g of [this.floor.group, this.G.mesh]) g.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material | undefined; if (m) m.side = THREE.DoubleSide; }); }
  clear() { this.floor.clear(); }
  dispose() { this.floor.dispose(); this.G.mesh.removeFromParent(); }
}
interface Copies { add(x: number, y: number, z: number, ry?: number, s?: number, rx?: number, rz?: number, tint?: number): void }
export interface Tools { d(name: string): Copies; art: StreetArt; fx: Fx; /** true about every n sixtieths of a second */ on(n: number): boolean; /** how many of n bits to make this frame */ many(n: number): number }
const GOLD = 0xffc46a, TEAL = 0x8fe0d0, BLUE = 0x6cc8ff, RED = 0xff5436, TAU = Math.PI * 2;
const yaw = (a: number) => Math.PI / 2 - a;

/** the people in them: whoever calls from a window, and the rival */
export function streetPeople(s: Sim, al: number, T: number, c: Crowd) {
  for (const e of s.street.list) {
    if (e.k === "window" && e.st === 2) c.add("survivor_a", e.x, 0.95, e.y - 0.62, 0, "idle", T, { upper: "throw", timeU: (T * 0.9) % 0.42, scale: 1.05, flash: 0.12 });
    else if (e.k === "rival" && e.st === 2) c.add("survivor_b", e.px + (e.mx - e.px) * al, 0, e.py + (e.my - e.py) * al, yaw(e.face), e.mode === 1 ? "creep" : "run", e.mode === 1 ? T * 0.4 : T * (e.sp / 4.6), { tint: 0x9a86b8, scale: 1.04, flash: 0.14, ...(e.mode === 2 ? { upper: "carry" as const, timeU: T } : e.mode === 1 ? { upper: "takedown" as const, timeU: (T * 0.8) % 0.42 } : {}) });
  }
}
export function drawStreet(s: Sim, al: number, T: number, v: Tools) {
  const { fx } = v, { G, floor } = v.art; G.begin();
  for (const e of s.street.list) {
    const live = e.st === 1 || e.st === 2;
    switch (e.k) {
      case "crate": if (e.st === 3 && e.won) break; {
        v.d("pallet").add(e.x, 0, e.y, 0.2, 1.5); v.d("crate").add(e.x, 0.12, e.y, 0.2 + (live && e.p % 0.9 < 0.12 && e.p > 0 ? 0.06 : 0), 1.55); v.d("bell_tin").add(e.x + 0.16, 0.55, e.y + 0.74, 0.2, 1.5);
        if (live) { G.add(e.x, 0.9, e.y + 0.5, 1.4, GOLD, 0.35 + Math.sin(T * 4) * 0.15); if (v.on(40)) floor.ring(e.x, e.y, 0, 2.1, e.hush ? TEAL : GOLD, 1, 0.7, 2); } break;
      }
      case "organ": if (e.st === 3 && e.won) break; {
        const j = e.st === 2 ? Math.sin(T * (e.mode ? 26 : 9)) * (e.mode ? 0.05 : 0.02) : 0; v.d("handcart").add(e.x, 0, e.y, Math.PI / 2, 1.35); v.d("bell_musicbox").add(e.x, 0.95, e.y, 0, 4.2, 0, j); v.d("bell_hand").add(e.x - 0.5, 1.5, e.y, 0, 1.5, 0, j * 6); v.d("bell_hand").add(e.x + 0.5, 1.5, e.y, 0, 1.5, 0, -j * 6);
        if (!live) break; const c = e.mode ? RED : TEAL; G.add(e.x, 1.3, e.y, 2, c, 0.6); G.add(e.x, 0.07, e.y, 4.5, c, 0.4, true); if (v.on(e.mode ? 12 : 42)) floor.ring(e.x, e.y, 0.5, e.mode ? 5 : 7, c, e.mode ? 0.35 : 1.2, 0.7);
        for (let i = v.many(e.mode ? 0.8 : 0.12); i > 0; i--) fx.p(e.x + (Math.random() - 0.5), 1.8, e.y, (Math.random() - 0.5) * 1.2, 1.2, 0, 0, e.mode ? 0xd8d8d8 : 0xffe2a0, e.mode ? 0.4 : 0.9, 0.1, e.mode ? 0.7 : 0.05, 1.4, e.mode ? 0 : 1, 0.6);
        break;
      }
      case "window": if (e.st === 3 && !e.won) break; v.d("panel_brick_lit").add(e.x, 0, e.y - 0.44, 0, 1); if (live) { G.add(e.x, 2.35, e.y - 0.3, 0.8, GOLD, 0.4 + Math.sin(T * 5) * 0.15); G.add(e.x, 0.07, e.y + 0.6, 2.6, GOLD, 0.3, true); if (v.on(36)) floor.ring(e.x, e.y, 0, 2.1, e.hush ? TEAL : e.bad > 4 ? RED : GOLD, 0.95, 0.8, 2); } break;
      case "lights": for (let i = 0; i < 4; i++) {
        const q = e.path[i], lit = i < e.p && !(e.st === 3 && !e.won), next = live && i === e.p; v.d("lamp_street").add(q.x - 0.37, 0, q.y, 0, 0.62); if (lit) { G.add(q.x, 2.13, q.y, 1.5, 0x9fe8d8, 0.95); G.add(q.x, 0.07, q.y, 4, 0x8fe0d0, 0.42, true); } // green-blue, so nobody takes them for street lamps
        else if (next) { G.add(q.x, 2.13, q.y, 1.1, GOLD, 0.3 + Math.max(0, Math.sin(T * 9)) * 0.6); if (v.on(38)) floor.ring(q.x, q.y, 0, 1.95, TEAL, 1, 0.9, 2); }
        if (next && e.p > 0 && v.on(5)) { const o = e.path[i - 1], k = (T * 0.7) % 1; fx.p(o.x + (q.x - o.x) * k, 1.1 + Math.sin(k * Math.PI) * 0.7, o.y + (q.y - o.y) * k, 0, 0.1, 0, 0, 0x9fe8d8, 0.9, 0.16, 0.03, 0.9, 1, 1); } // a spark that shows the way
      } break;
      case "surge": if (!live) break; G.add(e.x, 0.07, e.y, 9.5, BLUE, e.st === 1 ? 0.1 + 0.06 * Math.sin(T * 13) : 0.16, true); if (v.on(e.st === 1 ? 34 : 20)) floor.ring(e.x, e.y, e.st === 1 ? 0 : 8.4, 9, BLUE, e.st === 1 ? 1 : 0.5, 0.7, e.st === 1 ? 1 : 0);
        for (const h of s.haz) { if ((h.x - e.x) ** 2 + (h.y - e.y) ** 2 > 100 || h.k === "car" || h.k === "wall" || (h.k !== "cable" && h.st > 0)) continue; G.add(h.x, 0.5, h.y, 1.5, BLUE, 0.35 + Math.random() * 0.3); if (e.st === 2 && v.on(26)) floor.ring(h.x, h.y, 0, 1.9, BLUE, 0.6, 0.9, 2); if (e.st === 2 && Math.random() < 0.035) { const a = Math.random() * TAU; fx.beam(h.x, 0.8, h.y, h.x + Math.cos(a) * 1.7, 0.1, h.y + Math.sin(a) * 1.7, 0.16, 0x9fe4ff, 0.16, 0.9, 1); } } break;
      case "runaway": {
        if (!live) break; const [a, b] = e.path, r = yaw(0) - Math.PI / 2 + (e.sp > 0 ? 0 : Math.PI), n = Math.floor(Math.abs(b.x - a.x) / 2.6);
        for (let i = 0; i <= n; i++) { const x = a.x + (b.x - a.x) * (i / n), k = (((T * 1.6 - i * 0.12) % 1) + 1) % 1; if (Math.abs(x - s.x) < 14) for (const q of [-1.2, 1.2]) G.add(x, 0.07, e.y + q, 0.75, RED, 0.2 + 0.6 * Math.max(0, 1 - k * 2.2), true); } // lights that run along the lane the way it will come
        if (v.on(42)) for (const q of [-7, 0, 7]) floor.ring(Math.max(Math.min(a.x, b.x) + 3, Math.min(Math.max(a.x, b.x) - 3, s.x + q)), e.y, 1.2, 3.2, RED, 0.75, 0.42, 3, e.sp > 0 ? 0 : Math.PI);
        if (e.st !== 2) break; const x = e.px + (e.mx - e.px) * al; if (e.rail) v.d("tram_plow").add(x, 0, e.y, r, 0.98); else v.d("car_b").add(x, 0.03 + Math.abs(Math.sin(T * 23)) * 0.06, e.y, r + Math.sin(T * 9) * 0.05, 1, 0, 0, 0xc05038);
        const f = e.rail ? 6.3 : 2.4; G.add(x + e.sp * f, 0.9, e.y, 1.9, 0xfff0c0, 1); G.add(x + e.sp * (f + 2), 0.1, e.y, 5, 0xfff0c0, 0.9, true); if (v.on(2)) fx.burst(x - e.sp * f * 0.8, 0.2, e.y, 3, 3, 0xffc070, { s0: 0.07, up: 1.8, life: 0.4 }); break;
      }
      case "rival": { if (e.st !== 2) break; const x = e.px + (e.mx - e.px) * al, z = e.py + (e.my - e.py) * al; G.add(x, 0.07, z, 1.6, 0xb89aff, 0.75, true); G.add(x + Math.cos(e.face) * 0.35, 1.15, z + Math.sin(e.face) * 0.35, 0.55, 0xffe2b0, 0.8); if (e.mode === 2) { v.d(e.loot === "find" ? "cache_find" : "cache_scrap").add(x + Math.cos(e.face) * 0.45, 0.85, z + Math.sin(e.face) * 0.45, yaw(e.face), 0.7); if (v.on(20)) floor.ring(x, z, 0.3, 1.4, 0xb89aff, 0.5, 0.8); } else if (e.mode < 2 && v.on(40)) { floor.ring(e.x, e.y, 0, 1.6, 0xb89aff, 1, 0.8, 2); floor.ring(x, z, 0.3, 1.2, 0xb89aff, 0.9, 0.9); } if (e.mode < 3) v.d("g_barricade").add(x - Math.cos(e.face) * 0.24, 1.18, z - Math.sin(e.face) * 0.24, yaw(e.face), 0.3); /* a pack on the back, so nobody takes them for one of the dead */ break; }
      case "toll": if (live && v.on(e.st === 1 ? 46 : 24)) { const a = Math.atan2(e.y - s.y, e.x - s.x), D = Math.hypot(e.x - s.x, e.y - s.y); for (const k of [-3.4, 0, 3.4]) { const q = Math.min(D, 4.5 + Math.random() * 2); floor.ring(s.x + Math.cos(a) * q - Math.sin(a) * k, s.y + Math.sin(a) * q + Math.cos(a) * k, 0.8, 2.6, GOLD, e.st === 1 ? 0.9 : 0.7, e.st === 1 ? 0.18 : 0.4, 3, a); } } break; // the pull itself, on the floor around you
    }
  }
  G.end(); floor.tick(T);
}
/** one-off sparks. Returns how hard the picture shakes */
export function streetFx(e: Ev, s: Sim, fx: Fx, { floor }: StreetArt): number {
  const x = e.x ?? 0, z = e.y ?? 0;
  if (e.t === "streetwon") { floor.ring(x, z, 0.4, 5, 0xffdf9a, 0.7, 1); fx.burst(x, 0.8, z, 22, 4, 0xffd48a, { up: 3, s0: 0.1, life: 0.9 }); }
  else if (e.t === "streetfuse") floor.ring(x, z, 0, e.r!, RED, e.n!, 0.85, 1);
  else if (e.t === "streettick") {
    if (e.k === "window") floor.ring(x, z, 0.4, 9, GOLD, 0.9, 0.7); else if (e.k === "crate") { floor.ring(x, z, 0.4, e.r!, e.r! > 5 ? 0xff9a5a : TEAL, 0.6, 0.6); fx.burst(x, 1.1, z + 0.6, 7, 3, 0xffd080, { s0: 0.06, life: 0.3 }); return 0.06; }
    else if (e.k === "lights") { floor.ring(x, z, 0.4, e.r!, 0x9fe8d8, 0.9, 0.7); fx.burst(x, 2.1, z, 14, 1.8, 0x9fe8d8, { s0: 0.09, up: 1, life: 0.8 }); } else if (e.k === "rival") fx.burst(x, 0.9, z, e.n === 3 ? 14 : 5, 3, e.n === 3 ? 0xb89aff : 0xffd080, { s0: 0.08, life: 0.4 }); else if (e.k === "toll") { floor.ring(s.x, s.y, 1, 16, GOLD, 1.5, 0.5); return 0.1; }
  }
  return 0;
}
/** steady lights they give off, for the few real lamps the picture has */
export const streetLit = (e: StreetE) => e.st === 2 && (e.k === "organ" || e.k === "window");
