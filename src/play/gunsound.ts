/** The twenty guns, heard: the shot with what is welded to it, the action worked by hand, the reload step by step, the trigger on nothing, and what each does to whoever it hits.
 *  When each piece of a reload sounds is in beats.ts, which the hands go by as well. */
import type { Ev, Sim } from "../core/sim";
import type { WeaponId } from "../core/data";
import type { GameAudio } from "../audio/audio";
import { BEATS, rackAt } from "./beats";

/** what a phone cannot give but headphones can, under the heavy ones: pitch it starts and ends at, length, level */
const SUB: Partial<Record<WeaponId, [number, number, number, number]>> = { scattergun: [120, 36, 0.24, 0.34], thumper: [104, 34, 0.3, 0.34], tramdoor: [110, 40, 0.2, 0.26], harpoon: [130, 48, 0.16, 0.18], kegler: [108, 34, 0.26, 0.34], spiker: [110, 26, 0.5, 0.6], repeater: [120, 55, 0.09, 0.08] };
/** guns that sound as long as they run, not once a shot */
const STEADY = new Set(["icebox", "hose", "gramophone", "treadle", "burner"]);
/** how loud a hit is against the shot: fast guns stay out of their own way */
const HIT: Partial<Record<WeaponId, number>> = { nailer: 0.6, repeater: 0.7, burner: 0.45, icebox: 0.4, hose: 0.45, gramophone: 0.4, treadle: 0.55, scattergun: 0.6, flock: 0.6 };
const NAMES: Record<string, string> = {}; const nm = (a: string, b: string, c = "") => { const k = a + b + c; return (NAMES[k] ??= c ? `${a}_${b}_${c}` : `${a}_${b}`); };

export class GunSound {
  private record = -9; private layerAt = -9; private turn = 0; private gunAt = -9; private hits = 0; private hitAt = -1; private was = 0; private warned = -9; private flame = false;
  constructor(private a: GameAudio) {}
  fire(e: Ev, s: Sim) {
    const a = this.a, k = e.k as WeaponId, w = s.weapon, b = s.kit?.builds[s.wi], soft = !!b?.parts.includes("pillow"), at = { x: e.x, y: e.y, vol: soft ? 0.7 : 1, low: soft ? 950 : 20000 }, q = SUB[k];
    if (k === "gramophone") { if (s.t - this.record > 0.7) a.play(k, at); this.record = s.t; }
    if (!STEADY.has(k)) { a.play(k, at); if (q && !soft) a.tone({ f0: q[0], f1: q[1], dur: q[2], vol: q[3], wet: 0.1 }); }
    if (k === "scattergun" || k === "thumper") a.duck(0.22, 0.08); else if (k === "spiker") { a.duck(0.35, 0.12); a.gust({ f0: 4200, f1: 260, dur: 0.4, vol: 0.3, wet: 0.6 }); }
    // two guns in one speak together, and junk adds its word: one piece at a time, in turn, never more than four a second
    if (w?.mate && !STEADY.has(w.mate) && s.t - this.gunAt > 0.16) { this.gunAt = s.t; a.play(w.mate, { x: e.x, y: e.y, vol: soft ? 0.25 : 0.4, rate: 1.06, low: soft ? 950 : 20000 }); }
    if (b?.parts.length && s.t - this.layerAt > 0.24) { this.layerAt = s.t; const p = b.parts[this.turn++ % b.parts.length]; a.play(nm("wl", p), { x: e.x, y: e.y, vol: 0.62 }); }
    if (k !== w?.id) return; const rack = rackAt(k, 1 / Math.max(0.03, s.fireCd)), left = s.ammo[s.wi]; if (rack > 0 && left > 0) a.play(nm("rk", k), { vol: 0.8, delay: rack });
    if (left > 0 && left <= Math.ceil(w.mag * 0.25) && s.t - this.warned > 0.2 && w.mag > 3) { this.warned = s.t; a.play("wn_ammo", { vol: 0.5 + 0.35 * (1 - left / Math.ceil(w.mag * 0.25)), rate: 1.15 - 0.3 * (left / Math.ceil(w.mag * 0.25)), dip: false }); }
  }
  dry(s: Sim) { this.a.play(nm("dr", s.weapon.id), { vol: 0.75 }); }
  swap(s: Sim) { this.was = 0; this.a.play(nm("rl", s.weapon.id, "close"), { vol: 0.8 }); this.a.play(nm("dr", s.weapon.id), { vol: 0.4, delay: 0.05 }); }
  /** true: it was a gun of the player's */
  hit(e: Ev, s: Sim): void {
    const w = s.weapon?.id; if (!w) return; if (s.tick !== this.hitAt) { this.hitAt = s.tick; this.hits = 0; } if (this.hits++ > 2) return; const n = e.n ?? 0, big = Math.min(1, n / 70); // three at one moment is already a crowd falling
    this.a.play(nm("hit", w), { x: e.x, y: e.y, vol: (HIT[w] ?? 0.85) * (1.05 + 0.4 * big), rate: 1.05 - 0.14 * big });
  }
  /** the steps of a reload as the hand gets to them */
  frame(s: Sim) {
    const a = this.a, w = s.weapon; if (!w) return;
    if (s.reload > 0) { const p = Math.min(1, Math.max(0, 1 - s.reload / Math.max(0.05, w.reload * s.mods.reload))), r = BEATS[w.id]?.reload; if (p < this.was) this.was = 0; if (r) for (const b of r) if (b.at > this.was && b.at <= p) a.play(nm("rl", w.id, b.what), { vol: 0.85 }); this.was = p; } else this.was = 0;
    const on = w.kind === "flame" && s.lastShot < 0.17 && !s.over && s.reload <= 0; if (on !== this.flame) { this.flame = on; a.play(on ? "burner_on" : "burner_off", { vol: 0.8 }); }
  }
  get burning() { return this.flame; }
  stop() { this.flame = false; this.was = 0; }
}
