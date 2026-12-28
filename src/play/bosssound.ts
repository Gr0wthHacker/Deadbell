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
/** The four who were here first, played by the live players of src/audio/score.ts: who, and when */
type L = [beat: number, who: string, midi: number, vol: number];
const live = (f: (c: number[], bar: number) => [number, string, number, number][]): L[] => CH.flatMap((c, i) => f(c, i).map(([b, w, m, v]): L => [i * 4 + b, w, m, v])).sort((a, b) => a[0] - b[0]);
export const PARTS4: Record<string, L[]> = {
  // a grave bell on the first of every other bar, and a smaller one that agrees with it
  sexton: live((c, i) => (i % 2 ? [[2.5, "last", c[1], 0.6]] : [[0, "big", c[0] - 12, 0.6], [3, "last", c[2], 0.5]])),
  // a horn that keeps pulling the same weight up the same fifth
  haulback: live((c, i) => (i % 4 === 3 ? [[0, "horn", c[1], 0.9]] : i % 2 ? [] : [[0, "horn", c[0] - 12, 0.9], [1.5, "horn", c[2] - 12, 0.8], [2.5, "horn", c[0], 1]])),
  // held voices, one after the other, never all breathing at once
  choir: live((c, i) => [[0, "choir", c[i % 3], 0.8], [2, "choir", c[(i + 1) % 3] + (i % 2 ? 12 : 0), 0.6]]),
  // little lights, lit one by one and put out together
  lamplighter: live((c, i) => (i % 4 === 3 ? [[0, "vibes", c[0] + 12, 0.7]] : [0, 1, 2, 3].map((k): [number, string, number, number] => [k * 0.5 + (i % 2 ? 2 : 0), "tine", c[k % 3] + (k === 3 ? 24 : 12), 0.6]))),
};
/** what each new attack says before it comes, and as it lands: sample, how loud, how fast, seconds later */
type S = [n: string, vol: number, rate: number, delay?: number];
export const WARNS: Record<string, S[]> = {
  hook: [["chargewarn", 0.8, 0.8], ["metal", 0.6, 1.3, 0.25], ["metal", 0.6, 1.45, 0.5]], note: [["choir_roar", 0.9, 0.75], ["choir_roar", 0.5, 1.12, 0.5]], gas: [["hitdry", 0.9, 0.7], ["burner", 0.5, 0.6, 0.2]], dig: [["parcel_land", 0.6, 0.5], ["hitdry", 0.6, 0.5, 0.35]],
  big: [["parcel_ring", 1, 0.62], ["parcel_ring", 0.8, 0.62, 0.7]], gallop: [["carousel_roar", 0.7, 1.3], ["carousel_whirl", 0.7, 1.5, 0.3]], quarter: [["ca_note", 0.7, 0.75], ["ca_note", 0.7, 1, 0.25]], gush: [["diver_dive", 0.35, 1.5]], tide: [["diver_roar", 1, 0.7], ["diver_dive", 0.9, 0.6, 0.6]],
  bag: [["understudy_gasp", 0.8, 1.15], ["signalman_points", 0.5, 1.4, 0.3]], sweep: [["signalman_set", 1, 0.7], ["si_note", 0.9, 0.6, 0.3], ["si_note", 0.9, 0.6, 0.7]], listen: [["hush_gasp", 1, 0.7], ["hush_quiet", 0.8, 0.8, 0.3]], dark: [["hush_roar", 0.9, 0.65], ["hush_quiet", 0.9, 0.6, 0.8]],
};
export const LANDS: Record<string, S[]> = {
  hook: [["strike", 1, 0.6], ["metal", 0.7, 0.9]], note: [["choir_roar", 1, 1.35], ["bosshit", 0.6, 1.2]], gas: [["burner", 1, 0.8], ["rush", 0.8, 0.6]], dig: [["bosshit", 0.6, 0.7]], gallop: [["carousel_whirl", 1, 1.25]], quarter: [["carousel_crack", 0.4, 0.8], ["bosshit", 0.4, 1]], gush: [["diver_rise", 0.5, 1.3]], tide: [["diver_rise", 1, 0.65], ["bosshit", 0.8, 0.6]],
  bag: [["parcel_land", 1, 0.55], ["bosshit", 0.9, 0.7]], sweep: [["signalman_points", 0.7, 0.8]], listen: [["hush_gasp", 0.6, 0.6]], dark: [["hush_quiet", 1, 0.55], ["bosshit", 0.6, 0.5]],
};
/** beats in one round of the track */
export const ROUND = BARS * 4;

export class BossSound {
  private beat = -1; private who = ""; private ph = 0; private tick = 0; private said = new Map<number, number>();
  constructor(private a: GameAudio) {}
  /** true: nothing else needs to sound for it */
  event(e: Ev, s: Sim): boolean {
    const a = this.a, at = { x: e.x, y: e.y }, p = (n: string, vol = 1, rate = 1, delay = 0) => a.play(n, { ...at, vol, rate, delay });
    switch (e.t) {
      case "boss": if (!PARTS6[e.k!]) return false; a.play(e.k + "_roar"); a.duck(0.5, 0.6); a.music("boss"); this.beat = -1; return true;
      case "phase": if (!PARTS6[e.k!]) { a.play(e.k + "_roar", { ...at, vol: 0.9, rate: 0.86 }); p("metal", 0.7, 0.62); p("bosshit", 0.9, 0.7); a.duck(0.4, 0.4); return true; } p(e.k + "_roar", 0.8, 1.12); p("metal", 0.7, 0.7); p("bosshit", 0.8, 0.8); a.duck(0.4, 0.3); return true;
      case "kill": if (!PARTS6[e.k!]) return false; p(e.k + "_roar", 1, 0.7); if (e.k === "postmaster") p("parcel_pop", 0.8, 0.7, 0.9); if (e.k === "carousel") for (let i = 0; i < 4; i++) p("carousel_crack", 0.8, 0.75 + i * 0.09, 0.3 + i * 0.27); if (e.k === "diver") p("diver_dive", 1, 0.6, 0.7); if (e.k === "understudy") { p("understudy_pages", 1, 0.8, 0.4); p("understudy_gasp", 0.9, 0.9, 1.1); } if (e.k === "signalman") p("signalman_points", 1, 0.7, 1.2); if (e.k === "hush") p("hush_quiet", 1, 0.8, 1.2); return true;
      case "stagger": if (!PARTS6[e.k!]) return false; p("metal", 0.8, 0.6); p("bosshit", 0.7, 0.7); return true;
      case "wind": if (!PARTS6[e.k!]) return false; p("wu_" + e.k); if (e.k === "signalman") p("signalman_set", 0.9); else if (e.k === "postmaster") p("understudy_pages", 0.7, 0.8); else if (e.k === "diver") p("diver_roar", 0.35, 1.5); else if (e.k === "carousel") p("carousel_whirl", 0.6, 1.2); p("rush", 0.6, 0.6); return true;
      case "slam": { const f = s.foes.find((q) => q.k === "postmaster" && (q.x - e.x!) ** 2 + (q.y - e.y!) ** 2 < 7); if (!f || !f.b || f.b.mode === "throw") return false; if (s.parcels.some((q) => (q.x - e.x!) ** 2 + (q.y - e.y!) ** 2 < 1)) return false; p("postmaster_stamp"); return true; }
      case "parcel": p("parcel_land", 1, 1, e.a === undefined ? 0 : 0.38); if (e.a !== undefined) p("strike", 0.5, 0.8); return true; case "parcelkick": p("hitdry", 0.8, 0.7); return true; case "foryou": p("parcel_ring", 0.9, 1.1); return true; case "parcelpop": p("parcel_pop"); return true; case "parcelhit": p("bosshit", 0.9, 0.7 + 0.12 * (e.n ?? 1)); return true; case "parcelend": p("understudy_pages", 0.3, 1.4); return true;
      case "whirl": p("carousel_whirl"); return true; case "horsedown": p("carousel_crack"); a.duck(0.4, 0.2); return true; case "lean": p("carousel_whirl", 0.35, 1.9); return true; case "leanbell": p("groan", 0.5, 1.5); return true; case "remount": p("carousel_roar", 0.7, 1.25); return true; case "trip": if (!s.horses.some((h) => h.id === e.id)) return false; p("hitdry", 0.9, 0.6); p("carousel_crack", 0.35, 1.3); return true;
      case "dive": p("diver_dive"); return true; case "surface": p("diver_rise"); a.duck(0.35, 0.2); return true; case "bubbles": p("diver_dive", e.n ? 0.5 : 0.14, e.n ? 1.3 : 1.8); return true; case "bonk": p("diver_clang"); if (e.k === "wire") p("zap"); if (e.k === "ice") p("iceshatter"); a.duck(0.5, 0.3); return true; case "poolice": p("freeze"); return true; case "pool": case "poolend": return true;
      case "copy": p("understudy_pages"); p("understudy_roar", 0.4, 1.3); return true; case "act": if (e.k === "crowd") { p("understudy_gasp"); return true; } if (e.k === "bell") p("handbell", 0.6, 0.82, 0.7); else { p("understudy_pages", 0.8, 1.2); if (e.n && e.n < 1) a.play(e.k!, { ...at, vol: 0.4, rate: 0.78, delay: e.n - 0.02 }); else p("understudy_roar", 0.55, 1.1); } return true; case "bossdash": p("dash", 0.8, 0.8); p("understudy_pages", 0.5, 1.5); return true;
      case "signal": p("signalman_set"); p("si_note", 0.9, 0.75, 0.2); return true; case "points": p("signalman_points"); return true; case "trams": a.play("trampass", { x: s.x + (e.x! - s.x) * 0.4, y: s.y + (e.y! - s.y) * 0.4, vol: 1, rate: 1.4 }); p("tramhorn", 0.8, 1.1); return true; case "ownlane": p("tramhorn", 0.6, 1.3); p("bosshit", 1, 0.6); p("diver_clang", 0.7, 0.8); a.duck(0.6, 0.4); return true; case "laneend": return true;
      case "breath": p("hush_gasp", e.n ? 0.06 : 0.12, 0.7); return true; case "gasp": p("hush_gasp"); a.duck(0.75, 0.6); return true; case "seen": p("hush_seen"); return true; case "quieted": p("hush_quiet"); a.duck(0.4, 0.4); return true;
      // what is new since the turn. Each has a sound for its warning and another when it lands, so it can be told apart with the eyes elsewhere
      case "blow": { const q = WARNS[e.k!]; if (q) for (const [n, v, w, d] of q) p(n, v, w, d ?? 0); if (e.k !== "gush" && e.k !== "quarter" && e.k !== "dig") a.duck(0.7, 0.3); return true; }
      case "blowland": { const q = LANDS[e.k!]; if (q) for (const [n, v, w, d] of q) p(n, v, w, d ?? 0); return true; }
      case "blowhit": case "blowend": case "pitend": return true; case "snag": p("metal", 1, e.k === "wall" ? 0.7 : 0.5); p("hitdry", 0.8, 0.5); return true; case "hush4": p("handbell", 0.8, 1.2); p("choir_roar", 0.8, 1.5); a.duck(0.5, 0.3); return true; case "pit": p("parcel_land", 0.8, 0.6); return true; case "pitfall": p("bosshit", 1, 0.55); p("sexton_roar", 0.7, 1.2); return true;
      case "bagged": p("understudy_gasp", 1, 0.9); p("bosshit", 1, 0.6); return true; case "heard": p("hush_roar", 0.8, 1.15); return true; case "unheard": p("hush_seen", 0.9, 0.9); return true;
      case "openup": if (!PARTS6[e.k!]) return false; p("chime", 0.3, 1.2); return true;
    }
    return false;
  }
  /** clocks that tick faster, bells while a road is lit, and the theme */
  frame(s: Sim, dt: number) {
    const a = this.a; if ((this.tick -= dt) < 0) { this.tick = 0.05; for (const q of s.parcels) { const k = Math.max(0, q.left / q.n), due = this.said.get(q.id) ?? 0; if (q.air > 0 || s.t < due) continue; this.said.set(q.id, s.t + 0.07 + 0.5 * k); a.play("parcel_tick", { x: q.x, y: q.y, vol: 0.55 + 0.4 * (1 - k), rate: 1 + 0.35 * (1 - k) }); } if (this.said.size > 60) this.said.clear(); }
    const f = s.over || s.held ? undefined : s.foes.find((q) => !q.dead && q.d.boss && (PARTS4[q.k] || (q.b && PARTS6[q.k])) && q.st !== St.sleep); if (!f) { this.who = ""; this.beat = -1; return; }
    // each part of the fight adds to the music: the parts it shuts between, or thirds of its health where it has none
    const ph = Math.max(f.b?.phase ?? 0, f.hp < f.max * 0.34 ? 2 : f.hp < f.max * 0.67 ? 1 : 0); if (this.who !== f.k || ph !== this.ph) { this.ph = ph; a.score?.phase?.(ph); }
    const t = a.songTime?.() ?? -1; if (!(t >= 0)) { this.beat = -1; return; } const now = (t * BPM) / 60, end = now + 0.6; if (this.who !== f.k || this.beat < now - 1 || this.beat > end + 1) { this.who = f.k; this.beat = now + 0.05; }
    const from = this.beat, r0 = Math.floor(from / ROUND), r1 = Math.floor(end / ROUND), wait = (w: number) => Math.max(0, ((w - now) * 60) / BPM); this.beat = end; const old = PARTS4[f.k];
    if (old) { for (let r = r0; r <= r1; r++) for (const [b, who, m, v] of old) { const w = r * ROUND + b; if (w >= from && w < end) { a.score?.note?.(who, m, v, wait(w)); if (ph && b % 4 === 0 && who !== "big") a.score?.note?.(who, m + 12, v * 0.35 * ph, wait(w)); } } return; }
    // its own instrument, and from the second phase on an octave more of it on the first of each bar
    const P = PARTS6[f.k], quiet = f.k === "hush" && f.b!.seen > 0 ? 1.4 : f.b!.under ? 0.6 : 1; for (let r = r0; r <= r1; r++) for (const [b, m, v] of P.part) { const w = r * ROUND + b; if (w >= from && w < end) { a.play(P.n, { vol: P.vol * v * quiet, rate: 2 ** ((m - P.at) / 12), delay: wait(w) }); if (ph && b % 4 < 0.1) a.play(P.n, { vol: P.vol * v * quiet * 0.4 * Math.min(2, ph), rate: 2 ** ((m - P.at + 12) / 12), delay: wait(w) }); } }
  }
}
