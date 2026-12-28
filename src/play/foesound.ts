/** The Hushed, heard. Each kind murmurs in its own voice when it is near, says so when it has noticed the player, and draws breath for exactly as long as its blow takes to come. Many together become one crowd that breathes. */
import { St, type Ev, type FoeE, type Sim } from "../core/sim";
import type { GameAudio } from "../audio/audio";

/** kinds that murmur here. The later eight do it in latesound.ts */
const IDLE = new Set(["drifter", "skitter", "listener", "blister", "slab", "gob", "crier", "low", "echo", "mender", "marked"]);
/** kinds that are told apart by how they notice you, and how loud that is. The rest only do it alone */
const ALERT: Record<string, number> = { drifter: 0.5, skitter: 0.7, listener: 1, blister: 0.8, slab: 1, gob: 0.85, crier: 1, low: 1, echo: 0.8, mender: 0.9, marked: 1, waxer: 0.85, wether: 1, tether: 0.95, kettle: 0.9, stilt: 0.95, moth: 0.4, halves: 0.85, snuffer: 1 };
/** the small ones strike all the time: they are heard, and nothing steps back for them */
const SMALL = new Set(["drifter", "skitter", "moth"]);
const N: Record<string, string> = {}, nm = (a: string, k: string) => (N[a + k] ??= `${a}_${k}`);

export class FoeSound {
  private t = 0.4; private idle = 1; private last = ""; private winds = 0; private windAt = -9; private back = -9; private mad = 0; private many = 0; private side = 0;
  /** a sound that means something came from there: hud marks it at the edge */ onHear: (x: number, y: number, k: string, near?: boolean) => void = () => {};
  constructor(private a: GameAudio) {}
  /** it is about to strike. True when it had a sound of its own */
  wind(e: Ev, s: Sim): boolean {
    const k = e.k!, d2 = (e.x! - s.x) ** 2 + (e.y! - s.y) ** 2, small = SMALL.has(k); if (small && d2 > 64) return true; if (s.t - this.windAt > 0.25) { this.windAt = s.t; this.winds = 0; } if (small && this.winds++ > 2) return true;
    this.a.play(nm("wu", k), { x: e.x, y: e.y, vol: small ? 0.85 : 1, dip: !small }); if (!small) this.onHear(e.x!, e.y!, "blow"); return true;
  }
  notice(e: Ev, s: Sim) { const k = e.k ?? "", v = ALERT[k]; if (!v) return; if ((k === "drifter" || k === "skitter" || k === "moth") && this.many > 14) return; this.a.play(nm("al", k), { x: e.x, y: e.y, vol: v }); if (v >= 0.9 && (e.x! - s.x) ** 2 + (e.y! - s.y) ** 2 < 900) this.onHear(e.x!, e.y!, "eye"); }
  frame(s: Sim, dt: number) {
    this.t -= dt; this.idle -= dt; if (this.t > 0) return; this.t = 0.25; const a = this.a; let n = 0, on = 0, sx = 0, w = 0; let pick: FoeE | null = null, pv = 0, rear: FoeE | null = null, rd = 17;
    const fx = Math.cos(s.face), fy = Math.sin(s.face);
    if (!s.over && !s.held) for (const f of s.foes) {
      if (f.st === St.sleep || f.stun > 0) continue; const dx = f.x - s.x, dy = f.y - s.y, d2 = dx * dx + dy * dy; if (d2 > 484) continue; const q = 1 - d2 / 484; n += q; if (f.st >= St.hunt) on += q; w += q; sx += dx * q;
      if (IDLE.has(f.k) && d2 < 324 && f.st !== St.wind) { const v = (1 / (4 + Math.sqrt(d2))) * (f.k === "drifter" ? 0.35 : f.k === this.last ? 0.4 : 1.6) * (0.4 + Math.random()); if (v > pv) { pv = v; pick = f; } }
      if (f.st === St.hunt && d2 < rd && d2 > 1.7 && dx * fx + dy * fy < -0.5 * Math.sqrt(d2)) { rd = d2; rear = f; }
    }
    // one voice at a time, a different kind each time if there is one. In a crowd single voices thin out and the crowd itself is heard
    if (this.idle <= 0 && pick) { this.last = pick.k; a.play(nm("id", pick.k), { x: pick.x, y: pick.y, vol: 1.15 - Math.min(0.45, n * 0.01) }); this.idle = (0.9 + Math.random() * 1.6) * (n > 12 ? 1.5 : 1) * (n < 3 ? 1.6 : 1); }
    this.many += (n - this.many) * 0.4; this.mad += (on - this.mad) * 0.35; this.side += ((w ? sx / w / 11 : 0) - this.side) * 0.4;
    const v = this.many < 6 ? 0 : Math.min(1, ((this.many - 6) / 42) ** 0.6), k = this.many > 0.1 ? Math.min(1, this.mad / this.many) : 0, pan = Math.max(-0.6, Math.min(0.6, this.side)); this.bed("crowd", "z:many", v * (1 - 0.6 * k) * 1.1, pan); this.bed("crowdmad", "z:mad", v * k * 1.15, pan);
    // someone close behind while the player looks and shoots the other way
    if (rear && this.many < 26 && s.t - this.back > 5 && s.lastShot < 2.5) { this.back = s.t; a.play("wn_behind", { x: rear.x, y: rear.y, vol: 1.5 }); this.onHear(rear.x, rear.y, "behind", true); }
  }
  private up: Record<string, boolean> = {};
  private bed(n: string, id: string, vol: number, pan: number) { if (vol < 0.02) { if (this.up[id]) { this.up[id] = false; this.a.stopLoop(id, 1); } return; } this.up[id] = true; this.a.loop(n, id, { vol, pan, fade: 0.5 }); }
  stop() { this.up = {}; this.many = this.mad = 0; this.back = -9; this.windAt = -9; }
}
