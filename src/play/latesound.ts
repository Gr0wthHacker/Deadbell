/** The later eight, heard: something each does when it is near, so an ear learns it before an eye finds it, and something for each blow. */
import { St, type Ev, type FoeE, type Sim } from "../core/sim";
import type { GameAudio } from "../audio/audio";

/** seconds between one sound and the next, how loud, how far it carries, whether it must be walking */
const NEAR: Record<string, [gap: number, vol: number, far: number, walks?: boolean]> = { waxer: [3, 0.7, 15], wether: [0.78, 0.8, 20, true], tether: [2.6, 0.75, 16], kettle: [1.25, 0.65, 14], stilt: [0.56, 0.85, 18, true], moth: [0.42, 0.75, 13], halves: [2.9, 0.75, 16], snuffer: [2.3, 0.85, 16] };
const LATE = new Set(Object.keys(NEAR));
export class LateSound {
  private at: Record<string, number> = {}; private haul = 0; private called = -9;
  constructor(private a: GameAudio) {}
  /** true: nothing else needs to sound for it */
  event(e: Ev, s: Sim): boolean {
    const a = this.a, p = (n: string, vol = 1, rate = 1, delay = 0) => a.play(n, { x: e.x, y: e.y, vol, rate, delay });
    switch (e.t) {
      case "wind": if (!LATE.has(e.k!)) return false;
        if (e.k === "tether") { if (e.n) p("tether_whirl"); else p("rush", 0.4); } else if (e.k === "wether") p("wether", 0.9, 0.8); else if (e.k === "halves") p("halves", 0.6, 1.5); else if (e.k === "snuffer") p("snuffer_run", 0.6, 1.3); else if (e.k === "stilt") p("stilt_over", 0.6, 1.4); else if (e.k === "waxer") p("waxer", 0.8, 1.45); else if (e.k === "kettle") p("kettle", 0.9, 1.3); return true;
      case "strike": if (!LATE.has(e.k!)) return false; p("strike", e.k === "moth" ? 0.12 : 0.5); if (e.k === "waxer") p("waxer_hit"); else if (e.k === "stilt") p("stilt_stamp"); else if (e.k === "moth") p("moth_bite", 0.8); else if (e.k === "wether") p("metal", 0.6, 0.6); else if (e.k === "kettle") p("metal", 0.5, 0.8); return true;
      case "deaf": p("waxer", 0.6, 1.2); return true; case "led": if (Math.abs(s.t - this.called) > 7) { this.called = s.t; p("wether_call", 0.85); } return true; case "leadlost": p("wether_down"); return true;
      case "line": p("tether_throw"); return true; case "lineon": p("tether_hit"); a.duck(0.2, 0.1); this.haul = 0.35; return true; case "lineoff": p("tether", 0.7, 1.5); return true;
      case "boil": if ((e.n ?? 0) >= 1) p("kettle_boil"); else p("kettle", 0.9, 1 + 0.4 * (e.n ?? 0)); return true; case "scald": p("kettle_scald"); a.duck(0.2, 0.1); return true;
      case "over": p("stilt_over"); return true; case "trip": p("stilt_stamp", 0.8, 0.85); p("pins", 0.5, 0.8, 0.08); return true;
      case "flutter": for (let i = 0; i < 3; i++) p("moth", 0.9, 0.85 + i * 0.12, i * 0.13); return true; case "split": p("halves_rip"); return true;
      case "reach": p("snuffer", 0.9, 0.9); return true; case "snuffed": p("snuffer_out"); return true; case "darkrun": p("snuffer_run"); return true;
      case "siege": p("rush", 0.8, 0.7); return true; case "twosides": p("groan", 0.7, 0.8); return true;
      case "kill": if (e.k === "kettle") p("kettle_scald", 0.45, 1.3); else if (e.k === "waxer") p("waxer_hit", 0.6, 0.8); else if (e.k === "stilt") p("pins", 0.6, 0.75); else if (e.k === "snuffer") p("snuffer_out", 0.6, 1.25); else if (e.k === "moth") p("moth_bite", 0.6, 1.2); return false;
    }
    return false;
  }
  /** the nearest of each kind says that it is there */
  frame(s: Sim, dt: number) {
    if (s.over || s.held) return; const best: Partial<Record<string, FoeE>> = {}, d2: Record<string, number> = {}; let moths = 0;
    for (const k in this.at) this.at[k] -= dt;
    for (const f of s.foes) { if (!f.late || f.st === St.sleep || f.stun > 0) continue; const q = NEAR[f.k], d = (f.x - s.x) ** 2 + (f.y - s.y) ** 2; if (d > q[2] * q[2] || (q[3] && f.vx * f.vx + f.vy * f.vy < 0.4)) continue; if (f.k === "moth") moths++; if (d < (d2[f.k] ?? 1e9)) { d2[f.k] = d; best[f.k] = f; } }
    for (const k in best) { if ((this.at[k] ?? 0) > 0) continue; const f = best[k]!, q = NEAR[k]; let vol = q[1], rate = 1, gap = q[0]; if (k === "kettle") { vol *= 0.7 + 0.6 * f.heat; rate = 1 + 0.45 * f.heat; gap /= 1 + f.heat; } else if (k === "moth") { vol *= Math.min(1.2, 0.4 + moths * 0.09); gap *= 0.7 + 0.5 * Math.random(); } else if (k === "halves" && f.half) { rate = 1.4; gap *= 0.7; } else if (k === "stilt" || k === "wether") gap = Math.max(gap * 0.7, Math.min(gap * 1.5, (gap * 2.3) / Math.max(0.6, Math.hypot(f.vx, f.vy)))); else gap *= 0.75 + 0.5 * Math.random(); this.at[k] = gap; this.a.play(k, { x: f.x, y: f.y, vol, rate }); }
    if (s.late.hooked && (this.haul -= dt) < 0) { const f = s.foes.find((q) => q.id === s.late.hooked); this.haul = 0.45; if (f) this.a.play("tether_haul", { x: f.x, y: f.y, vol: 0.9 }); }
  }
}
