/** The score: layers that come and go on the beat with the danger, a few soft players who never play the same bar twice, and the bells, in the key of the moment.
 *  Every song has one clock. All its layers start on one sample, and whatever changes, changes on a beat of that clock, also when one song hands over to the next.
 *  The files come from art/audio/music.py and areas.py. The chords below are theirs, bar for bar. */
import type { BellHit, MusicMode, MusicState, Port, ScoreHook } from "./audio";
import type { Sim } from "../core/sim";
import { Bells, HZ, NAMES, near, type BellKind, type Chord } from "./bells";

// ------------------------------------------------------------------ harmony
const ch = (root: number, tones: number[], scale: number[]): Chord => ({ root, tones, scale }), MINOR = [2, 4, 5, 7, 9, 10, 0], HARM = [2, 4, 5, 7, 9, 10, 1], PHRYG = [2, 3, 5, 7, 9, 10, 0];
export const Dm = ch(2, [2, 5, 9], MINOR), Bb = ch(10, [10, 2, 5], MINOR), Gm = ch(7, [7, 10, 2], MINOR), F = ch(5, [5, 9, 0], MINOR), C = ch(0, [0, 4, 7], MINOR), A7 = ch(9, [9, 1, 4, 7], HARM), Eb = ch(3, [3, 7, 10], PHRYG), Am = ch(9, [9, 0, 4], MINOR), DM = ch(2, [2, 6, 9], [2, 4, 6, 7, 9, 11, 1]);
export interface Song { bpm: number; beats: number; /** beats each chord lasts */ per: number; chords: Chord[] }
export const SONGS: Record<"title" | "depot" | "zone" | "boss", Song> = {
  title: { bpm: 72, beats: 96, per: 4, chords: [Dm, Bb, F, C, Dm, Bb, F, C, Dm, Bb, Gm, A7, Gm, C, F, Bb, Gm, C, Am, Dm, Bb, F, Gm, A7] },
  depot: { bpm: 72, beats: 48, per: 4, chords: [F, C, Dm, Bb, F, Am, Bb, C, Dm, Bb, Gm, C] },
  zone: { bpm: 80, beats: 64, per: 8, chords: [Dm, Dm, Bb, F, Gm, Dm, Eb, A7] },
  boss: { bpm: 132, beats: 96, per: 4, chords: [Dm, Dm, Eb, Dm, Dm, Dm, Bb, A7, Gm, Gm, Dm, Dm, Eb, Eb, A7, A7, Dm, Eb, Dm, Bb, Gm, Eb, A7, A7] },
};
export const chordOf = (s: Song, beat: number): Chord => s.chords[Math.floor((((beat % s.beats) + s.beats) % s.beats) / s.per)];
/** the chord of this moment, for anyone who makes a tone: kill runs, finds, tricks */
let NOW: Chord = Dm;
/** the i-th step of a five-note run that fits the music now, from about 390 Hz up, in Hz */
export function inKey(i: number): number { const c = NOW, five = FIVE.get(c) ?? five5(c), n = five.length, o = Math.floor(i / n); return HZ(five[((i % n) + n) % n] + 12 * o); }
const FIVE = new Map<Chord, number[]>(); function five5(c: Chord): number[] { const out: number[] = [], pcs = new Set(c.tones); for (const p of [2, 7, 9, 0, 5, 4]) if (pcs.size < 5 && c.scale.includes(p) && !pcs.has((p + 1) % 12) && !pcs.has((p + 11) % 12)) pcs.add(p); for (let m = 67; m < 79; m++) if (pcs.has(m % 12)) out.push(m); FIVE.set(c, out); return out; }

// ------------------------------------------------------------------ danger, and which layers it wakes
export type Level = 0 | 1 | 2 | 3 | 4;
/** 0 breath, 1 calm, 2 uneasy, 3 chase, 4 horde. To go up a step danger must pass `up`; to come down it must fall below `down` and stay there */
export const UP = [0, 0.07, 0.25, 0.47, 0.76], DOWN = [0, 0.03, 0.15, 0.34, 0.58];
/** how much danger there is, 0 to 1: who is on you counts most, then what the street knows */
export function dangerOf(s: MusicState): number {
  if (s.hush && s.hunt < 0.15) return 0; const near = s.hunt > 0 ? s.hunt ** 0.7 : 0, base = s.stir / 5; let d = 0.1 + Math.max(near * 0.8, base * 0.34) + 0.14 * Math.min(near, base); if (s.hurt) d += 0.07; if (s.hidden) d -= 0.1; if (s.thin < 1) d = Math.min(d, 0.02); return Math.max(0, Math.min(1, d));
}
/** level of each layer: drone, the area's own, drums, the full band */
export const MIX: [number, number, number, number][] = [[0.42, 0, 0, 0], [0.95, 0.42, 0, 0], [0.95, 0.95, 0, 0], [0.8, 0.9, 0.82, 0], [0.7, 0.72, 0.95, 0.92]];
/** how each level may be set out: 0 as written, 1 without the area's layer, 2 without the band, 3 drums held back, 4 the area's layer in front */
const TURNS = [[0], [0, 1, 4], [0, 1, 4], [0, 3, 4], [0, 1, 2, 3]];
/** Follows danger and changes its mind only on beats: up on the next beat, down on a bar line, and only after two bars. It knows nothing of sound, so tests can run it. */
export class Conductor {
  level: Level = 1; d = 0.1; private since = -99; /** which way the band is set out, one of TURNS */ turn = 0; private last = -1;
  constructor(private rnd: () => number = Math.random) {}
  /** beat: the one about to come. Returns true when the layers change on it */
  beat(b: number, want: number, dt: number): boolean {
    this.d += (want - this.d) * (1 - Math.exp(-dt / (want > this.d ? 0.45 : 2.6))); if (b === this.last) return false; this.last = b; const bar = b % 4 === 0, was = this.level, turned = this.turn;
    let l = was as number; while (l < 4 && this.d > UP[l + 1]) l++; if (l === was && bar && (b - this.since >= 8 || want === 0)) while (l > 0 && this.d < DOWN[l]) l--;
    // a long fight must breathe: every four bars the band is set out anew
    if (b % 16 === 0 && l > 0) { const all = TURNS[l], q = Math.floor(this.rnd() * (all.length - 1)); this.turn = all.filter((t) => t !== this.turn)[q] ?? 0; } // never the same way twice running, and in no fixed round, so it does not fall in with the loop
    if (l !== was) { this.level = l as Level; this.since = b; this.turn = 0; } return l !== was || this.turn !== turned;
  }
  /** straight to a level, for a release or a new street */
  set(l: Level, b: number): void { this.level = l; this.since = b; this.turn = 0; this.d = (UP[l] + (UP[l + 1] ?? 1)) / 2; }
  gains(hidden: boolean, lean: boolean, out: number[]): number[] {
    const m = MIX[this.level], t = this.turn; for (let i = 0; i < 4; i++) out[i] = m[i]; if (t === 1) out[1] *= 0.3; if (t === 2) out[3] *= 0; if (t === 3) out[2] *= 0.35; if (t === 4) { out[1] = Math.min(1, out[1] * 1.35); out[0] *= 0.6; }
    if (hidden) { out[1] *= 0.75; out[2] *= 0.5; out[3] *= 0.5; } if (lean) { out[1] *= 0.6; out[2] *= 0.75; out[3] *= 0.7; } return out;
  }
}

// ------------------------------------------------------------------ the players
type Inst = "piano" | "gtr" | "reed" | "horn" | "dulc" | "whis" | "vibes" | "tine" | "choir" | "cello";
/** the notes each was recorded at */
const AT: Record<Inst, number[]> = { piano: [50, 62, 74], gtr: [52, 67], reed: [62, 74], horn: [50, 62], dulc: [62, 74], whis: [67, 79], vibes: [62, 74], tine: [74, 86], choir: [57, 69], cello: [38, 50] };
type Cell = [beat: number, midi: number, vol: number][];
interface Area { lead: Inst; reply: Inst; lo: number; hi: number; side: number; cells: Cell[] }
const LAY: Record<string, string> = { oldtown: "zone_pulse", rows: "area_rows", port: "area_port", switchyard: "area_switchyard", pinewood: "area_pinewood", galleria: "area_galleria" }, PERC: Record<string, string> = { oldtown: "zone_perc", rows: "perc_rows", port: "perc_port", switchyard: "perc_switchyard", pinewood: "perc_pinewood", galleria: "perc_galleria" };
const T = 1 / 3;
/** Six ways to say D A F G. A cell is eight beats; strong notes are moved to the chord of the moment, the rest to its scale */
export const AREAS: Record<string, Area> = {
  oldtown: { lead: "piano", reply: "tine", lo: 60, hi: 84, side: 0.25, cells: [[[0, 74, 0.8], [2, 69, 0.6], [3, 77, 0.65], [4, 79, 0.85]], [[0.5, 77, 0.6], [1, 74, 0.7], [3, 69, 0.55], [4, 72, 0.7], [5.5, 69, 0.5], [6, 65, 0.55]], [[2, 69, 0.55], [2.5, 72, 0.6], [3, 74, 0.75], [6, 69, 0.5]], [[0, 81, 0.6], [1.5, 79, 0.55], [2, 77, 0.65], [4, 74, 0.7], [7, 69, 0.45]], [[1, 65, 0.6], [2, 69, 0.6], [3, 72, 0.65], [4, 70, 0.7], [6, 67, 0.5]]] },
  rows: { lead: "reed", reply: "gtr", lo: 57, hi: 79, side: 0.35, cells: [[[0, 69, 0.7], [1 + 2 * T, 65, 0.55], [2, 67, 0.7], [4, 62, 0.7]], [[2 * T, 62, 0.5], [1, 65, 0.6], [1 + 2 * T, 67, 0.6], [2, 69, 0.75], [5, 67, 0.5], [6, 65, 0.6]], [[0, 74, 0.6], [2, 72, 0.6], [2 + 2 * T, 69, 0.5], [3, 67, 0.55], [4, 65, 0.65]], [[1, 60, 0.55], [2, 62, 0.65], [3, 57, 0.55], [4, 65, 0.7], [5 + 2 * T, 67, 0.5], [6, 69, 0.6]]] },
  port: { lead: "horn", reply: "vibes", lo: 50, hi: 72, side: -0.4, cells: [[[0, 62, 0.8], [4, 57, 0.65]], [[1.5, 57, 0.55], [2, 65, 0.7], [5, 67, 0.75]], [[0, 50, 0.7], [3, 57, 0.65], [4, 62, 0.75]], [[2, 65, 0.65], [3.5, 62, 0.55], [4, 57, 0.7]]] },
  switchyard: { lead: "dulc", reply: "dulc", lo: 57, hi: 82, side: 0.5, cells: [[[0, 74, 0.7], [0.5, 74, 0.5], [0.75, 74, 0.5], [1, 69, 0.65], [2.5, 77, 0.6], [3, 79, 0.75]], [[0, 69, 0.6], [0.75, 70, 0.55], [1.5, 69, 0.65], [4, 67, 0.55], [4.75, 69, 0.5], [5.5, 65, 0.65]], [[2, 62, 0.6], [2.25, 62, 0.45], [2.5, 65, 0.6], [2.75, 65, 0.45], [3, 69, 0.75], [6, 70, 0.55], [6.5, 69, 0.6]], [[1, 79, 0.6], [1.5, 77, 0.55], [2, 75, 0.6], [2.5, 74, 0.7]]] },
  pinewood: { lead: "whis", reply: "gtr", lo: 65, hi: 86, side: -0.35, cells: [[[0, 74, 0.7], [2, 81, 0.6], [5, 77, 0.55]], [[1, 79, 0.55], [1 + 2 * T, 77, 0.5], [2, 74, 0.7], [5, 69, 0.55]], [[0, 69, 0.6], [2 * T, 72, 0.5], [1, 74, 0.7], [4, 77, 0.6], [4 + 2 * T, 79, 0.55], [5, 77, 0.65]], [[3, 81, 0.5], [4, 74, 0.65]]] },
  galleria: { lead: "vibes", reply: "tine", lo: 65, hi: 88, side: 0.3, cells: [[[0, 74, 0.7], [1, 69, 0.55], [1 + 2 * T, 77, 0.6], [2 + 2 * T, 79, 0.7]], [[2 * T, 81, 0.5], [1, 79, 0.6], [1 + 2 * T, 77, 0.55], [2, 74, 0.65], [4, 72, 0.6], [5, 69, 0.5]], [[0, 77, 0.65], [2 * T, 74, 0.5], [1 + 2 * T, 70, 0.55], [2 + T, 69, 0.6], [4, 65, 0.6]], [[2, 86, 0.45], [2 + 2 * T, 84, 0.45], [3, 81, 0.5], [4, 77, 0.6], [5, 74, 0.55]]] },
};
const CALL: Cell = [[0, 62, 0.9], [2, 57, 0.8], [3, 65, 0.8], [4, 67, 1]];
const HOME: Cell[] = [[[0, 72, 0.55], [1, 69, 0.5], [2, 77, 0.6], [4, 74, 0.55]], [[2, 69, 0.5], [2.5, 72, 0.5], [3, 74, 0.6], [5, 69, 0.45]], [[0, 77, 0.5], [1.5, 76, 0.45], [2, 74, 0.55], [4, 69, 0.5], [6, 67, 0.45]]];
/** the note a cell means under this chord */
export function fit(m: number, c: Chord, strong: boolean, lo: number, hi: number): number { if (strong) return near(m, c, lo, hi); const pc = ((m % 12) + 12) % 12; if (c.scale.includes(pc)) return Math.max(lo, Math.min(hi, m)); return c.scale.includes((pc + 11) % 12) ? m - 1 : m + 1; }
/** short musical answers. Steps up the ladder of the chord that is playing, so they fit over any bar: beat, who, step, level */
type Say = [beat: number, who: Inst | BellKind, step: number, vol: number][];
export const ANSWERS: Record<"join" | "lord" | "best" | "stop" | "fall", Say> = {
  join: [[0, "gtr", 0, 0.9], [0.5, "gtr", 1, 0.8], [1, "gtr", 2, 0.9], [1.5, "reed", 4, 0.8], [2.5, "reed", 3, 0.7], [3, "reed", 5, 0.95], [3, "gtr", 0, 0.8]],
  lord: [[0, "big", 0, 0.9], [0, "cello", 0, 1.2], [1, "horn", 0, 1], [1, "horn", 2, 0.9], [2, "choir", 3, 1], [2, "choir", 4, 0.9], [3, "terminus", 2, 0.7], [4, "peal", 6, 0.5]],
  best: [[0, "vibes", 2, 0.8], [0.5, "vibes", 3, 0.8], [1, "vibes", 4, 0.9], [1.5, "peal", 5, 0.6], [2, "peal", 6, 0.6], [2.5, "peal", 7, 0.65], [3, "peal", 8, 0.7], [3, "choir", 3, 0.8]],
  stop: [[0, "hand", 3, 0.7], [0.5, "hand", 2, 0.55], [1, "hand", 4, 0.65], [1.5, "hand", 5, 0.7], [2, "terminus", 0, 0.8], [2, "choir", 3, 1.1], [2, "choir", 4, 1], [2, "choir", 5, 0.9], [2, "piano", 0, 0.9], [2.06, "piano", 2, 0.7], [2.12, "piano", 4, 0.7], [4.5, "tine", 6, 0.5]],
  fall: [[5, "last", 3, 0.55], [8, "piano", 3, 0.4]],
};
const ladder = (i: number, c: Chord, base: number): number => { const n = c.tones.length === 4 ? 3 : c.tones.length, o = Math.floor(i / n), r = base + ((c.tones[0] - base) % 12 + 12) % 12; return r + ((c.tones[i % n] - c.tones[0] + 12) % 12) + 12 * o; };

// ------------------------------------------------------------------ the engine
interface Lay { name: string; src: AudioBufferSourceNode; gain: GainNode; g: number }
interface Play { key: string; song: Song | null; t0: number; spb: number; lays: Lay[]; area: string }
interface Slot { t: number; who: string; m: number; v: number; pan: number; on: boolean; c: Chord }
const LOOK = 0.32, LIVE = 1.15, MOST = 13;
const FILES = (key: string): string[] => { const [k, a] = key.split(":"); return k === "zone" ? ["zone_drone", LAY[a] ?? "zone_pulse", PERC[a] ?? "zone_perc", "zone_full"] : k === "boss" ? ["boss", "boss_more"] : k === "none" ? [] : k.startsWith("mus_") ? [k.slice(4)] : [k]; };
export class Score implements ScoreHook {
  bells: Bells | null = null; readonly con: Conductor; private p: Port | null = null; private bus!: GainNode; private veil: BiquadFilterNode | null = null; private wetG!: GainNode; private live!: GainNode; private held = new Map<string, { buf: AudioBuffer; start: number; dur: number }>();
  private cur: Play | null = null; private want = "none"; private draft = false; private timer: ReturnType<typeof setInterval> | undefined; private st: MusicState = { stir: 0, hunt: -1, hush: false, hidden: false, thin: 1, hurt: false }; private beatAt = -1; private barAt = -1; private then = 0;
  private q: Slot[] = Array.from({ length: 64 }, () => ({ t: 0, who: "piano", m: 60, v: 0, pan: 0, on: false, c: Dm })); private ends: number[] = []; private g: number[] = [0, 0, 0, 0]; private phaseN = 0; private lean = -1; private said: number[] = []; private lastCell = -1; private rest = 0; private wasThin = 1; private frameAt = -9; private under = false; private warm = 0; private roof = false; private back = 0; private climb = 0; private climbAt = -9; private tramAt = -9;
  private rung = new Map<number, { next: number; n: number; kind: BellKind; seen: number }>(); private lastDue = -9;
  /** what was scheduled, for the tests */ log: ((what: string, at: number, v: number, vol?: number) => void) | null = null;
  constructor(private rnd: () => number = Math.random) { this.con = new Conductor(rnd); }

  // ---- what audio.ts calls
  ready(p: Port): void {
    if (this.p?.ctx !== p.ctx) { this.p = p; const c = p.ctx; this.bus = c.createGain(); this.live = c.createGain(); this.live.gain.value = LIVE; this.wetG = c.createGain(); this.wetG.gain.value = 0.22; if (typeof c.createBiquadFilter === "function") { const f = c.createBiquadFilter(); f.type = "lowpass"; f.frequency.value = 18000; f.Q.value = 0.3; this.bus.connect(f); f.connect(p.music); this.veil = f; } else this.bus.connect(p.music); this.live.connect(p.music); this.live.connect(this.wetG); this.wetG.connect(p.send); this.bells = new Bells(p); this.bells.place = (x, y) => p.place("handbell", x, y); }
    if (!this.timer) this.timer = setInterval(() => this.tick(), 80); this.get("n_piano_62"); this.tick();
  }
  mode(m: MusicMode, place = ""): boolean {
    if (!this.p) return false; const k = this.cur?.key ?? this.want; if (m === "draft") { this.draft = true; if (k === "none") this.want = "depot"; this.tick(); return true; } this.draft = false; this.want = m === "zone" ? `zone:${LAY[place] ? place : "oldtown"}` : m; if (m === "boss" && k !== "boss") this.phaseN = 0; if (m !== "none") this.tick(); return true; /* an ending may follow in the same breath, and wants the beat of what still plays */
  }
  level(s: MusicState): void { Object.assign(this.st, s); if (s.thin < 1 && this.wasThin === 1) this.release(); if (s.thin === 1 && this.wasThin < 1 && this.con.level === 0) this.con.d = 0.1; this.wasThin = s.thin; }
  /** the end of a stop. The street's music stops on the beat and the answer begins there */
  sting(w: "victory" | "defeat"): boolean {
    const p = this.p; if (!p) return false; const at = this.grid(1, 0.05), c = w === "victory" ? DM : Dm; this.want = "none"; this.draft = false; this.leave(at, w === "victory" ? 0.35 : 0.8); this.cur = null; this.drop(); this.warm = 0; NOW = c; this.log?.(`sting:${w}`, at, 0);
    if (w === "victory") this.say("stop", at, c, 0.62); else { this.one("defeat", at, 1); this.say("fall", at, c, 0.75); } return true;
  }
  songTime(): number { const q = this.cur, c = this.p?.ctx; return q && c && q.key === "boss" && !this.draft ? c.currentTime - q.t0 : -1; }
  /** a boss has lost another part of itself: the music gains one */
  phase(n: number): void { this.phaseN = Math.max(this.phaseN, n); }
  /** "answer:best" and its like, from the menus. False: it is not one of these */
  answer(name: string): boolean {
    if (!name.startsWith("answer:")) return false; const k = name.slice(7), p = this.p, q = this.cur; if (!p) return true; const at = this.grid(1, 0.04);
    if (k === "line") { const s = this.one("victory", at, 1); if (s && q) { for (const l of q.lays) this.to(l, 0.0001, at, 0.2); this.back = at + 5.6; } return true; }
    const say = ANSWERS[k as "best"]; if (say) { const b = q ? (at - q.t0) / q.spb : 0; this.say(k as "best", at, q?.song ? chordOf(q.song, b + 0.01) : DM, q?.spb ?? 0.75, q); } return true;
  }
  /** does this kind of bell ring from here, so that its sample can stay quiet? */
  rings(k: string): boolean { return !!this.p && !!this.bells?.has((NAMES[k] ?? k) as BellKind); }
  /** One of the game's bells, by the name of its sample. rate says whether it should sound lower or higher than usual */
  bell(e: BellHit): boolean {
    const k = NAMES[e.k], b = this.bells, p = this.p; if (!k || !b || !p || !b.has(k)) return false; const now = p.ctx.currentTime, c = this.chord(now), up = Math.round(12 * Math.log2(e.rate || 1)), at = now + 0.004 + (e.delay ?? 0), o = { vol: e.vol, x: e.x, y: e.y };
    if (k === "peal") { // each peal in a row starts higher
      if (now - this.climbAt > 14) this.climb = 0; this.climbAt = now; const n = e.k === "peal_full" ? 9 : e.k === "peal_chorus" ? 6 : 4, s = this.climb; this.climb = Math.min(3, this.climb + 1); for (let i = 0, m = 0; i < n; i++) { m = ladder(s + i, c, 57); while (m > 93) m -= 12; b.strike("peal", m, c, at + i * 0.085, { vol: (e.vol * (0.62 + 0.05 * i)), pan: (i % 2 ? 0.4 : -0.4), wet: 0.6 }); } if (n > 5) b.strike("big", near(50, c, 43, 57), c, at + n * 0.085, { vol: 0.7, wet: 0.7 }); this.bow(at); return true;
    }
    const m = b.walk(k, c, up); b.strike(k, m, c, at, o); this.log?.(`ring:${k}`, at, m, e.vol); if (k === "tin") b.strike(k, near(m + 3, c, 79, 89, m), c, at + 0.13, { ...o, vol: e.vol * 0.8 }); if (k === "tram" && at - this.tramAt > 0.7) b.strike(k, m, c, at + 0.17, { ...o, vol: e.vol * 0.75 }); if (k === "tram") this.tramAt = at; if (k === "hand" || k === "flare" || k === "tin" || k === "siren" || k === "big") { this.said.push(m); if (this.said.length > 4) this.said.shift(); this.bow(at); } return true;
  }
  /** Once a frame in a street: bells that lie there go on ringing, on the beat, up and down the chord */
  frame(sim: unknown): void {
    const s = sim as Sim, p = this.p, b = this.bells; if (!p || !b || !s.bells) return; const now = p.ctx.currentTime; this.frameAt = now; if (s.held || now - this.lastDue < 0.05) return; this.lastDue = now;
    for (const q of s.bells) {
      const k: BellKind = q.b, r = this.rung.get(q.id); if (!r) { if (this.rung.size > 12) for (const [i, o] of this.rung) if (now - o.seen > 1) this.rung.delete(i); this.rung.set(q.id, { next: this.pulse(now + 0.3, k), n: 0, kind: k, seen: now }); continue; }
      r.seen = now; if (r.next > now + 0.12 || r.next < now - 1) { if (r.next < now - 1) r.next = this.pulse(now + 0.05, k); continue; } const left = q.until - s.t - (r.next - now); if (left < 0.15) { r.next = now + 9; continue; }
      const c = this.chord(r.next), v = (q.small ? 0.5 : 0.8) * (k === "siren" ? 0.55 : 1), m = b.walk(k, c, q.small ? 7 : 0), o = { vol: v * (r.n % 2 ? 0.8 : 1), x: q.x, y: q.y }; b.strike(k, m, c, r.next, o); if (k === "tin") b.strike(k, near(m + 4, c, 79, 89, m), c, r.next + this.step(k) / 4, { ...o, vol: v * 0.7 }); if (!q.small) { this.said.push(m); if (this.said.length > 4) this.said.shift(); } this.log?.(`ring:${k}`, r.next, m, o.vol); r.n++;
      const st = this.step(k); r.next += k === "flare" ? (left < 1.6 ? st / 4 : left < 3 ? st / 2 : st) : st;
    }
  }
  /** seconds between two blows of a bell that lies in the street: a beat, or two when the beat is quick */
  private step(k: BellKind): number { let s = this.cur?.song ? this.cur.spb : 0.75; if (s < 0.55) s *= 2; return k === "musicbox" ? s / 2 : k === "siren" ? s * 4 : s; }
  private pulse(t: number, k: BellKind): number { const q = this.cur, s = k === "siren" ? this.step("hand") : this.step(k); return q?.song ? q.t0 + Math.ceil((t - q.t0) / s) * s : t; }
  /** a place for a note from someone else's part, such as a boss's own instrument */
  note(who: string, m: number, vol: number, delay: number): void { const p = this.p; if (p) this.push(p.ctx.currentTime + delay, who, m, vol, 0, this.chord(p.ctx.currentTime + delay)); }

  // ---- clocks
  private chord(t: number): Chord { const q = this.cur; return q?.song ? chordOf(q.song, (t - q.t0) / q.spb + 0.02) : NOW; }
  /** the next moment that falls on every `unit`-th beat of what plays now, at least `min` seconds away */
  private grid(unit: number, min: number): number { const q = this.cur, t = this.p!.ctx.currentTime + min; if (!q) return t; const u = q.spb * unit; return Math.max(q.t0, q.t0 + Math.ceil((t - q.t0) / u - 1e-6) * u); }

  tick(): void {
    const p = this.p, b = this.bells; if (!p || !b || p.ctx.state !== "running") return; const now = p.ctx.currentTime, dt = Math.min(0.5, Math.max(0, now - this.then)); this.then = now; const work = performance.now(); while (b.cast(this.want.startsWith("zone") ? "hand" : undefined) && performance.now() - work < 4) { /* a few milliseconds at a time */ }
    if (this.want !== (this.cur?.key ?? "none")) this.change(now); const q = this.cur; if (q && now + LOOK > q.t0) {
      if (q.song) NOW = chordOf(q.song, (now - q.t0) / q.spb + 0.1); if (this.back && now > this.back) { this.back = 0; this.set(this.grid(2, 0.05), 0.9); }
      const zone = q.key.startsWith("zone"), nb = Math.floor((now + 0.1 - q.t0) / q.spb) + 1, at = q.t0 + nb * q.spb;
      if (zone) { const want = this.draft || this.idle(now) ? 0.12 : dangerOf(this.st), ch = this.con.beat(nb, want, dt); if (ch) { this.log?.(`level:${this.con.level}`, at, this.con.turn); this.set(at, 0.14); } }
      if (nb !== this.beatAt) { this.beatAt = nb; if (zone && this.st.hidden !== this.roof) { this.roof = this.st.hidden; this.set(at, 0.4); } if (this.lean >= 0 && nb >= this.lean) { this.lean = -1; if (zone) this.set(at, 0.5); } const v = this.draft || this.idle(now); if (v !== this.under) { this.under = v; this.veil?.frequency.setTargetAtTime(v ? 850 : 18000, at, v ? 0.25 : 0.12); this.set(at, 0.2); } if (nb % 4 === 0) this.bar(q, nb, at); }
    }
    for (const s of this.q) if (s.on && s.t < now + LOOK) { s.on = false; this.sound(s); }
  }
  /** paused, or a card is up: the street has stopped */
  private idle(now: number): boolean { const k = this.cur?.key ?? ""; return this.frameAt > 0 && now - this.frameAt > 0.6 && now - this.frameAt < 1e6 && (k.startsWith("zone") || k === "boss"); }

  // ---- songs
  private late = new Map<string, [since: number, asked: number]>();
  /** a piece of a file, or null while it loads. One that will not come is asked for less and less */
  private get(n: string) { let h = this.held.get(n); if (!h) { const t = this.p!.ctx.currentTime, w = this.late.get(n); if (w && t - w[0] > 8 && t - w[1] < 6) return null; const s = this.p!.slice(n); if (!s) { if (w) w[1] = t; else this.late.set(n, [t, t]); return null; } this.late.delete(n); h = { buf: s.buf, start: s.start, dur: s.dur }; if (!n.startsWith("n_")) this.held.set(n, h); } return h; }
  private change(now: number): void {
    const p = this.p!, key = this.want, from = this.cur?.key ?? "none", files = FILES(key); let all = true; for (const f of files) if (!this.get(f)) all = false; if (!all) return;
    const k = key.split(":")[0], unit = k === "boss" || k === "none" ? 1 : k === "zone" && from !== "boss" ? 2 : 4, at = this.cur ? this.grid(unit, 0.06) : now + 0.09, soft = k === "none" ? 0.4 : k === "boss" ? 0.13 : 0.55; this.leave(at, soft); this.log?.(`song:${key}`, at, 0);
    const song = k in SONGS ? SONGS[k as "zone"] : null, c = p.ctx, lays: Lay[] = files.map((n) => { const h = this.held.get(n)!, src = c.createBufferSource(), gain = c.createGain(); src.buffer = h.buf; src.loop = true; src.loopStart = h.start; src.loopEnd = h.start + h.dur; gain.gain.setValueAtTime(0, now); src.connect(gain); gain.connect(this.bus); src.start(at, h.start); return { name: n, src, gain, g: -1 }; });
    this.cur = key === "none" ? null : { key, song, t0: at, spb: 60 / (song?.bpm ?? 80), lays, area: key.split(":")[1] ?? "" }; this.drop(); this.beatAt = this.barAt = -1; this.back = 0; this.lean = -1; this.rest = 0; this.lastCell = -1; if (k !== "zone" && k !== "boss") this.frameAt = -9;
    if (k === "zone") { this.con.set(1, 0); if (from === "boss") { this.con.set(0, 0); this.warm = 1; } } this.set(at, k === "boss" ? 0.03 : k === "zone" ? 0.5 : 0.7);
    const keep = new Set([...files, "defeat", "victory"]); this.get(k === "zone" || k === "boss" ? "defeat" : "victory"); if (k === "boss") for (const f of FILES(from)) keep.add(f); if (k === "title" || k === "depot") { keep.add("title"); keep.add("depot"); } if (k !== "none") for (const f of [...this.held.keys()]) if (!keep.has(f)) this.held.delete(f);
  }
  private leave(at: number, tc: number): void { const q = this.cur; if (!q) return; for (const l of q.lays) { l.gain.gain.setTargetAtTime(0, at, tc); try { l.src.stop(at + tc * 7); } catch { /* over */ } l.src.onended = () => { l.src.disconnect(); l.gain.disconnect(); }; } }
  private to(l: Lay, g: number, at: number, tc: number): void { if (Math.abs(l.g - g) < 0.001) return; l.gain.gain.setTargetAtTime(g, at, tc); this.log?.(`gain:${l.name}`, at, g); l.g = g; }
  private set(at: number, tc: number): void {
    const q = this.cur; if (!q || this.back) return; const calm = this.under ? 0.62 : 1; if (q.key.startsWith("zone")) { this.con.gains(this.st.hidden, this.lean >= 0, this.g); q.lays.forEach((l, i) => this.to(l, this.g[i] * calm, at, this.g[i] < l.g ? tc * 3 : tc)); }
    else if (q.key === "boss") { this.to(q.lays[0], (this.phaseN ? 0.95 : 0.86) * calm, at, tc); this.to(q.lays[1], [0, 0.5, 0.9, 1][Math.min(3, this.phaseN)] * calm, at, 0.4); } else for (const l of q.lays) this.to(l, 1, at, tc);
  }
  /** a bell is heard: the band steps back for a bar and its player answers with the bell's own notes */
  private bow(at: number): void { const q = this.cur; if (!q?.song || !q.key.startsWith("zone")) return; const b = Math.ceil((at + 0.05 - q.t0) / q.spb); if (this.lean < 0) { this.lean = b + 4; this.set(q.t0 + b * q.spb, 0.1); } else this.lean = b + 4; }
  /** the crowd is beaten: one warm chord, then room */
  private release(): void { const q = this.cur; if (!q?.key.startsWith("zone")) return; const at = this.grid(1, 0.08), b = Math.round((at - q.t0) / q.spb); this.con.set(0, b); this.drop(); this.set(at, 0.25); this.glow(at, chordOf(q.song!, b)); this.warm = 0; this.rest = b + 12; this.log?.("release", at, 0); }
  private glow(at: number, c: Chord): void { const s = 0.75; for (const [i, v] of [[3, 1.1], [4, 1], [5, 0.9], [7, 0.6]]) this.push(at + i * 0.03, "choir", ladder(i, c, 38), v, (i - 4) * 0.25, c); for (const [i, d, v] of [[0, 0, 0.9], [2, 0.05, 0.7], [4, 0.1, 0.65]]) this.push(at + d, "piano", ladder(i, c, 38), v, -0.1, c); this.push(at + s * 2, "terminus", near(57, c, 50, 62), 0.4, 0.2, c); }

  // ---- the players' bars
  private bar(q: Play, b: number, at: number): void {
    if (b === this.barAt || !q.song) return; this.barAt = b; const bar = b / 4, c = chordOf(q.song, b), r = this.rnd, spb = q.spb, L = this.con.level;
    if (q.key === "boss") { this.set(at, 0.3); return; } if (q.key === "title" || q.key === "depot") { if (this.back) return; if (bar % 4 === 2 && r() < (q.key === "depot" ? 0.7 : 0.45)) this.cell(q, HOME[Math.floor(r() * HOME.length)], b, at, r() < 0.5 ? "reed" : q.key === "depot" ? "piano" : "gtr", 62, 81, 0.55, 0.3); return; }
    if (this.warm) { this.warm = 0; this.rest = b + 12; this.glow(at, c); return; }
    if (this.draft) { [0, 2, 3, 4].forEach((s, i) => this.push(at + spb * [0, 1, 1.5, 2.5][i] + r() * 0.015, "piano", ladder(s, c, i ? 50 : 38), i ? 0.42 : 0.55, -0.15 + 0.1 * i, c)); if (r() < 0.5) this.push(at + spb * 3, "tine", near(86, c, 79, 91), 0.35, 0.4, c); return; }
    if (this.under) return; const A = AREAS[q.area] ?? AREAS.oldtown;
    if (this.lean >= 0 && this.said.length > 1 && L < 4) { this.said.forEach((m, i) => this.push(at + spb * (i * 0.5 + 0.5), A.lead, near(m, chordOf(q.song!, b + i * 0.5 + 0.5), A.lo, A.hi), 0.6 - i * 0.06, A.side, c)); this.said.length = 0; return; }
    if (L === 0) { // breath: one long note, a tone or two, and nothing in the way of a footstep
      if (bar % 2 === 0 && r() < 0.75) this.push(at, r() < 0.6 ? "choir" : "cello", r() < 0.5 ? near(57, c, 50, 65) : near(45, c, 38, 52), 0.42, r() - 0.5, c); if (b >= this.rest && r() < 0.6) this.push(at + spb * [0.5, 1, 2, 3][Math.floor(r() * 4)], "piano", near(62 + Math.floor(r() * 20), c, 60, 84), 0.42, r() * 0.8 - 0.4, c); return;
    }
    if (b < this.rest) return;
    if (L <= 2) { // a call, then either an answer or nothing
      const p = bar % 4; if (p === 0) { if (r() < (L === 1 ? 0.78 : 0.5)) { let i = Math.floor(r() * A.cells.length); if (i === this.lastCell) i = (i + 1) % A.cells.length; this.lastCell = i; this.cell(q, A.cells[i], b, at, A.lead, A.lo, A.hi, L === 1 ? 0.8 : 0.62, A.side); } else this.lastCell = -1; }
      if (p === 2 && this.lastCell >= 0 && r() < 0.62) { const x = A.cells[this.lastCell], n = Math.min(x.length, 2 + Math.floor(r() * 2)); this.cell(q, x.slice(-n).map(([t, m, v]) => [t - x[x.length - n][0] + 1, m, v]), b, at, A.reply, A.lo + 2, Math.min(91, A.hi + 5), 0.5, -A.side); } return;
    }
    // in a fight the band has the tune. Where it leaves room, someone calls it from far off
    if (bar % 4 === 0 && r() < (this.con.turn ? 0.85 : 0.3)) { if (r() < 0.45) this.cell(q, CALL, b, at, "horn", 50, 70, 0.95, -0.3); else { let i = Math.floor(r() * A.cells.length); if (i === this.lastCell) i = (i + 1) % A.cells.length; this.lastCell = i; this.cell(q, A.cells[i], b, at, A.lead, A.lo, A.hi, 1.05, A.side); } }
  }
  private cell(q: Play, x: Cell, b: number, at: number, who: Inst, lo: number, hi: number, vol: number, side: number): void { const r = this.rnd, up = who === "tine" ? 12 : r() < 0.2 && hi > 80 ? 12 : 0, late = r() < 0.25 ? 1 : 0, skip = x.length > 3 && r() < 0.25 ? 1 + Math.floor(r() * (x.length - 2)) : -1; let last = -1; x.forEach(([t, m, v], i) => { if (i === skip) return; const c = chordOf(q.song!, b + t + late), strong = t % 1 === 0 || i === x.length - 1; let n = fit(m + up, c, strong, lo, hi); if (n === last && strong) n = near(m + up, c, lo, hi, last); last = n; this.push(at + (t + late) * q.spb + r() * 0.014, who, n, v * vol, side, c); }); }
  private say(k: keyof typeof ANSWERS, at: number, c: Chord, spb: number, q: Play | null = null): void { this.drop(); for (const [t, who, s, v] of ANSWERS[k]) { const c1 = q?.song ? chordOf(q.song, (at + t * spb - q.t0) / q.spb + 0.02) : c, base = who === "peal" || who === "hand" ? 57 : who === "vibes" || who === "tine" || who === "gtr" || who === "reed" ? 52 : 38; this.push(at + t * spb, who, ladder(s, c1, base), v, (s % 3 - 1) * 0.3, c1); } this.log?.(`answer:${k}`, at, 0); }

  // ---- notes
  private push(t: number, who: string, m: number, v: number, pan: number, c: Chord): void { for (const s of this.q) if (!s.on) { s.on = true; s.t = t; s.who = who; s.m = m; s.v = v; s.pan = pan; s.c = c; return; } }
  private drop(): void { for (const s of this.q) s.on = false; }
  /** how many live notes sound now */
  get busy(): number { const t = this.p?.ctx.currentTime ?? 0; let n = 0; for (const e of this.ends) if (e > t) n++; return n; }
  private sound(s: Slot): void {
    const p = this.p!, c = p.ctx; if (s.who in ({ hand: 1, big: 1, terminus: 1, last: 1, peal: 1 } as Record<string, number>)) { this.bells!.strike(s.who as BellKind, s.m, s.c, s.t, { vol: s.v, pan: s.pan, toMusic: true, wet: 0.35 }); this.log?.(`cast:${s.who}`, s.t, s.m, s.v); return; }
    const at = AT[s.who as Inst]; if (!at) return; let i = 0; for (const e of this.ends) if (e > c.currentTime) this.ends[i++] = e; this.ends.length = i; if (i >= MOST) return; let ref = at[0]; for (const m of at) if (Math.abs(m - s.m) < Math.abs(ref - s.m)) ref = m; const h = this.get(`n_${s.who}_${ref}`); if (!h) return;
    const src = c.createBufferSource(), g = c.createGain(), side = s.pan && typeof c.createStereoPanner === "function" ? c.createStereoPanner() : null, r = 2 ** ((s.m - ref) / 12), t = Math.max(c.currentTime, s.t); src.buffer = h.buf; src.playbackRate.value = r; g.gain.value = s.v; src.connect(g); if (side) { side.pan.value = Math.max(-1, Math.min(1, s.pan)); g.connect(side); side.connect(this.live); } else g.connect(this.live); src.start(t, h.start, h.dur); this.ends.push(t + h.dur / r); this.log?.(`note:${s.who}`, t, s.m, s.v); src.onended = () => { src.disconnect(); g.disconnect(); side?.disconnect(); };
  }
  /** a whole piece, once */
  private one(n: string, at: number, v: number): AudioBufferSourceNode | null { const h = this.get(n); if (!h) return null; const c = this.p!.ctx, s = c.createBufferSource(), g = c.createGain(); s.buffer = h.buf; g.gain.value = v; s.connect(g); g.connect(this.live); s.start(at, h.start, h.dur); s.onended = () => { s.disconnect(); g.disconnect(); }; return s; }
  /** for the end of the page and for tests */
  stop(): void { clearInterval(this.timer); this.timer = undefined; }
}
