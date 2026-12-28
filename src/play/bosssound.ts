/** The six late bosses, heard: a voice, what each does, and its own instrument over the boss music. The parts below are written for the 24 bars of art/audio/music.py boss() and follow its chords, so they fit wherever the fight stands. */
import type { Ev, Sim } from "../core/sim";
import { St } from "../core/sim";
import type { GameAudio } from "../audio/audio";

type N = [beat: number, midi: number, vol: number];
const BPM = 132, BARS = 24, D = [62, 65, 69], E = [63, 67, 70], B = [62, 65, 70], A = [61, 64, 69], G = [62, 67, 70], CH = [D, D, E, D, D, D, B, A, G, G, D, D, E, E, A, A, D, E, D, B, G, E, A, A];
/** the tune the low brass plays: beat, note */
const TUNE = [[0, 50], [4, 45], [6, 53], [8, 55], [14, 53], [16, 48], [20, 45], [22, 53], [24, 50], [28, 49], [32, 58], [35, 57], [36, 55], [40, 53], [42, 57], [44, 50], [48, 51], [51, 55], [52, 58], [56, 57], [60, 61], [64, 62], [68, 58], [70, 55], [72, 57], [74, 53], [76, 53], [78, 50], [80, 55], [83, 58], [84, 63], [88, 61], [92, 57]];
const bars = (f: (c: number[], bar: number) => N[]): N[] => CH.flatMap((c, i) => f(c, i).map(([b, m, v]): N => [i * 4 + b, m, v])).sort((a, b) => a[0] - b[0]);
/** for each: the sample, the note it was made at, how loud, and its part */
export const PARTS6: Record<string, { n: string; at: number; vol: number; part: N[] }> = {
  // a post horn call and, every fourth bar, someone answering it
  postmaster: { n: "pm_note", at: 62, vol: 0.42, part: bars((c, i) => (i % 2 ? (i % 4 === 3 ? [[2, c[2], 0.6], [2.75, c[1], 0.5], [3, c[0], 0.6]] : []) : [[0, c[0], 0.8], [0.5, c[0], 0.6], [0.75, c[1], 0.7], [1, c[2], 1], [2.5, c[1], 0.7], [3, c[2], 0.9]])) },
  // a waltz that will not give up its three against everyone else's four
  carousel: { n: "ca_note", at: 62, vol: 0.34, part: bars((c, i) => [0, 1, 2, 3].flatMap((b): N[] => { const q = (i * 4 + b) % 3; return q ? [[b, c[1], 0.5], [b, c[2], 0.5]] : [[b, c[0] - 12, 1], [b, c[(i + b) % 3] + 12, 0.75], [b + 0.67, c[(i + b + 1) % 3] + 12, 0.5]]; })) },
  // two pings, and the bottom answers
  diver: { n: "di_note", at: 74, vol: 0.5, part: bars((c, i) => [[0, c[i % 3], 1], [1.5, c[i % 3], 0.35], ...(i % 2 ? ([[2.5, c[0] - 12, 0.8]] as N[]) : [])]) },
  // the same tune as the brass, one beat late and an octave too high
  understudy: { n: "un_note", at: 62, vol: 0.46, part: TUNE.flatMap(([b, m]): N[] => [[b + 1, m + 12, 1], [b + 1.5, m + 24, 0.45]]).filter((q) => q[0] < 96) },
  // the bells of a crossing where the gates never lift
  signalman: { n: "si_note", at: 74, vol: 0.3, part: bars((c, i) => (i % 8 === 7 ? [[0, c[2], 1]] : [0, 1, 2, 3, 4, 5, 6, 7].map((k): N => [k / 2, k % 2 ? c[1] : c[2], k % 2 ? 0.6 : 0.9]))) },
  // a wet finger on the rim of a glass, now and then, and never where you wait for it
  hush: { n: "hu_note", at: 74, vol: 0.5, part: bars((c, i) => (i % 2 ? [[1.5, c[2] + 12, 0.55]] : [[0, c[0] + 12, 0.8], [2.5, c[1] + 12, 0.6]])) },
};
/** beats in one round of the track */
export const ROUND = BARS * 4;

export class BossSound {
  private beat = -1; private who = ""; private tick = 0; private said = new Map<number, number>();
  constructor(private a: GameAudio) {}
  /** true: nothing else needs to sound for it */
  event(e: Ev, s: Sim): boolean {
    const a = this.a, at = { x: e.x, y: e.y }, p = (n: string, vol = 1, rate = 1, delay = 0) => a.play(n, { ...at, vol, rate, delay });
    switch (e.t) {
      case "boss": if (!PARTS6[e.k!]) return false; a.play(e.k + "_roar"); a.duck(0.5, 0.6); a.music("boss"); this.beat = -1; return true;
      case "phase": if (!PARTS6[e.k!]) { p("bosshit"); return false; } p(e.k + "_roar", 0.8, 1.12); p("metal", 0.7, 0.7); p("bosshit", 0.8, 0.8); a.duck(0.4, 0.3); return true;
      case "kill": if (!PARTS6[e.k!]) return false; p(e.k + "_roar", 1, 0.7); if (e.k === "postmaster") p("parcel_pop", 0.8, 0.7, 0.9); if (e.k === "carousel") for (let i = 0; i < 4; i++) p("carousel_crack", 0.8, 0.75 + i * 0.09, 0.3 + i * 0.27); if (e.k === "diver") p("diver_dive", 1, 0.6, 0.7); if (e.k === "understudy") { p("understudy_pages", 1, 0.8, 0.4); p("understudy_gasp", 0.9, 0.9, 1.1); } if (e.k === "signalman") p("signalman_points", 1, 0.7, 1.2); if (e.k === "hush") p("hush_quiet", 1, 0.8, 1.2); return true;
      case "stagger": if (!PARTS6[e.k!]) return false; p("metal", 0.8, 0.6); p("bosshit", 0.7, 0.7); return true;
      case "wind": if (!PARTS6[e.k!]) return false; if (e.k === "signalman") p("signalman_set", 0.9); else if (e.k === "postmaster") p("understudy_pages", 0.7, 0.8); else if (e.k === "diver") p("diver_roar", 0.35, 1.5); else if (e.k === "carousel") p("carousel_whirl", 0.6, 1.2); p("rush", 0.6, 0.6); return true;
      case "slam": { const f = s.foes.find((q) => q.k === "postmaster" && (q.x - e.x!) ** 2 + (q.y - e.y!) ** 2 < 7); if (!f || !f.b || f.b.mode === "throw") return false; if (s.parcels.some((q) => (q.x - e.x!) ** 2 + (q.y - e.y!) ** 2 < 1)) return false; p("postmaster_stamp"); return true; }
      case "parcel": p("parcel_land", 1, 1, e.a === undefined ? 0 : 0.38); if (e.a !== undefined) p("strike", 0.5, 0.8); return true; case "parcelkick": p("hitdry", 0.8, 0.7); return true; case "foryou": p("parcel_ring", 0.9, 1.1); return true; case "parcelpop": p("parcel_pop"); return true; case "parcelhit": p("bosshit", 0.9, 0.7 + 0.12 * (e.n ?? 1)); return true; case "parcelend": p("understudy_pages", 0.3, 1.4); return true;
      case "whirl": p("carousel_whirl"); return true; case "horsedown": p("carousel_crack"); a.duck(0.4, 0.2); return true; case "lean": p("carousel_whirl", 0.35, 1.9); return true; case "leanbell": p("groan", 0.5, 1.5); return true; case "remount": p("carousel_roar", 0.7, 1.25); return true; case "trip": if (!s.horses.some((h) => h.id === e.id)) return false; p("hitdry", 0.9, 0.6); p("carousel_crack", 0.35, 1.3); return true;
      case "dive": p("diver_dive"); return true; case "surface": p("diver_rise"); a.duck(0.35, 0.2); return true; case "bubbles": p("diver_dive", e.n ? 0.5 : 0.14, e.n ? 1.3 : 1.8); return true; case "bonk": p("diver_clang"); if (e.k === "wire") p("zap"); if (e.k === "ice") p("iceshatter"); a.duck(0.5, 0.3); return true; case "poolice": p("freeze"); return true; case "pool": case "poolend": return true;
      case "copy": p("understudy_pages"); p("understudy_roar", 0.4, 1.3); return true; case "act": if (e.k === "crowd") { p("understudy_gasp"); return true; } if (e.k === "bell") p("handbell", 0.6, 0.82, 0.7); else { p("understudy_pages", 0.8, 1.2); if (e.n && e.n < 1) a.play(e.k!, { ...at, vol: 0.4, rate: 0.78, delay: e.n - 0.02 }); else p("understudy_roar", 0.55, 1.1); } return true; case "bossdash": p("dash", 0.8, 0.8); p("understudy_pages", 0.5, 1.5); return true;
      case "signal": p("signalman_set"); p("si_note", 0.9, 0.75, 0.2); return true; case "points": p("signalman_points"); return true; case "trams": a.play("trampass", { x: s.x + (e.x! - s.x) * 0.4, y: s.y + (e.y! - s.y) * 0.4, vol: 1, rate: 1.4 }); p("tramhorn", 0.8, 1.1); return true; case "ownlane": p("tramhorn", 0.6, 1.3); p("bosshit", 1, 0.6); p("diver_clang", 0.7, 0.8); a.duck(0.6, 0.4); return true; case "laneend": return true;
      case "breath": p("hush_gasp", e.n ? 0.06 : 0.12, 0.7); return true; case "gasp": p("hush_gasp"); a.duck(0.75, 0.6); return true; case "seen": p("hush_seen"); return true; case "quieted": p("hush_quiet"); a.duck(0.4, 0.4); return true;
      case "openup": if (!PARTS6[e.k!]) return false; p("chime", 0.3, 1.2); return true;
    }
    return false;
  }
  /** clocks that tick faster, bells while a road is lit, and the theme */
  frame(s: Sim, dt: number) {
    const a = this.a; if ((this.tick -= dt) < 0) { this.tick = 0.05; for (const q of s.parcels) { const k = Math.max(0, q.left / q.n), due = this.said.get(q.id) ?? 0; if (q.air > 0 || s.t < due) continue; this.said.set(q.id, s.t + 0.07 + 0.5 * k); a.play("parcel_tick", { x: q.x, y: q.y, vol: 0.55 + 0.4 * (1 - k), rate: 1 + 0.35 * (1 - k) }); } if (this.said.size > 60) this.said.clear(); }
    const f = s.over || s.held ? undefined : s.foes.find((q) => !q.dead && q.b && PARTS6[q.k] && q.st !== St.sleep); if (!f) { this.who = ""; this.beat = -1; return; }
    const t = a.songTime?.() ?? -1; if (!(t >= 0)) { this.beat = -1; return; } const P = PARTS6[f.k], now = (t * BPM) / 60, end = now + 0.6; if (this.who !== f.k || this.beat < now - 1 || this.beat > end + 1) { this.who = f.k; this.beat = now + 0.05; }
    const quiet = f.k === "hush" && f.b!.seen > 0 ? 1.4 : f.b!.under ? 0.6 : 1, from = this.beat; for (let r = Math.floor(from / ROUND); r <= Math.floor(end / ROUND); r++) for (const [b, m, v] of P.part) { const w = r * ROUND + b; if (w >= from && w < end) a.play(P.n, { vol: P.vol * v * quiet, rate: 2 ** ((m - P.at) / 12), delay: Math.max(0, ((w - now) * 60) / BPM) }); } this.beat = end;
  }
}
