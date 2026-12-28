/** Ten cast bells, made from numbers when the game starts to sound. Each rings a tone of the chord that is playing, and its third is chosen, major or minor, to fit the key, as a carillon founder would tune it.
 *  score.ts owns the one instance: `strike` is a single blow, `walk` gives the next tone of a phrase. */
import type { Port } from "./audio";

export type BellKind = "hand" | "tin" | "musicbox" | "siren" | "flare" | "big" | "tram" | "terminus" | "last" | "peal";
/** a partial: times the strike note, level, seconds until it is down to a third */
type P = [ratio: number, level: number, tau: number];
export interface Cast {
  /** the note it is cast at, and the notes it may be asked for */ at: number; lo: number; hi: number; sec: number;
  parts: P[]; /** the tierce, level and seconds. Struck beside the rest, a minor or a major third up. 0: it has none */ third: [number, number];
  /** level of its loudest tenth of a second, dB */ db: number; /** how hard the clapper is, and how bright its knock, Hz */ clap: number; knock: number; /** how far the two halves of a partial are apart: the slow beating of an uneven rim */ beat: number;
}
// hum an octave under the strike note, prime, (tierce), quint, nominal, twelfth and what shimmers above
const BRONZE = (s: number, hum = 0.42): P[] => [[0.5, hum, 1.35 * s], [1, 0.8, 0.9 * s], [1.498, 0.24, 0.5 * s], [2, 0.9, 0.55 * s], [2.667, 0.1, 0.26 * s], [2.997, 0.36, 0.3 * s], [4.012, 0.22, 0.19 * s], [5.351, 0.13, 0.12 * s], [6.74, 0.08, 0.08 * s], [8.2, 0.05, 0.05 * s]];
export const CASTS: Record<BellKind, Cast> = {
  hand: { at: 74, lo: 69, hi: 81, sec: 4.6, parts: BRONZE(1.5, 0.2), third: [0.34, 0.8], db: -15, clap: 0.5, knock: 3200, beat: 0.0009 },
  tin: { at: 84, lo: 79, hi: 89, sec: 1.5, parts: [[1, 1, 0.42], [2.003, 0.3, 0.2], [2.99, 0.5, 0.14], [5.41, 0.3, 0.06], [8.9, 0.16, 0.03]], third: [0, 0], db: -17, clap: 0.7, knock: 5200, beat: 0.003 },
  musicbox: { at: 86, lo: 79, hi: 93, sec: 1.9, parts: [[1, 1, 0.62], [2.001, 0.16, 0.4], [6.27, 0.24, 0.07]], third: [0, 0], db: -19, clap: 0.35, knock: 6000, beat: 0.0004 },
  siren: { at: 57, lo: 50, hi: 62, sec: 5.2, parts: BRONZE(1.9, 0.6), third: [0.42, 1.1], db: -14, clap: 0.7, knock: 1500, beat: 0.0016 },
  flare: { at: 77, lo: 69, hi: 84, sec: 2.8, parts: [[0.5, 0.18, 0.8], [1, 1, 0.8], [2.0, 0.55, 0.42], [3.01, 0.5, 0.26], [4.21, 0.34, 0.14], [5.43, 0.26, 0.09], [7.1, 0.16, 0.05]], third: [0.16, 0.4], db: -15, clap: 0.65, knock: 4600, beat: 0.0022 },
  big: { at: 50, lo: 43, hi: 57, sec: 7.5, parts: BRONZE(3.0, 0.75), third: [0.5, 1.9], db: -12, clap: 0.55, knock: 1100, beat: 0.0007 },
  tram: { at: 79, lo: 74, hi: 82, sec: 1.8, parts: [[1, 1, 0.55], [2.0, 0.4, 0.34], [2.76, 0.36, 0.2], [4.07, 0.26, 0.1], [5.6, 0.2, 0.06]], third: [0.2, 0.3], db: -16, clap: 0.9, knock: 3800, beat: 0.002 },
  terminus: { at: 57, lo: 50, hi: 62, sec: 7, parts: BRONZE(2.7, 0.7).map(([r, a, t]) => [r, a * (r > 2.5 ? 0.45 : 1), t] as P), third: [0.46, 1.7], db: -14, clap: 0.12, knock: 900, beat: 0.0008 },
  last: { at: 69, lo: 62, hi: 74, sec: 4.2, parts: BRONZE(1.5, 0.5).map(([r, a, t]) => [r, a * (r > 2.5 ? 0.4 : 1), t] as P), third: [0.36, 0.9], db: -17, clap: 0.12, knock: 1600, beat: 0.001 },
  peal: { at: 79, lo: 69, hi: 93, sec: 3.4, parts: BRONZE(1.15, 0.24), third: [0.3, 0.6], db: -15, clap: 0.4, knock: 3600, beat: 0.0008 },
};
export const BELL_KINDS = Object.keys(CASTS) as BellKind[];
/** what the rest of the game calls them */
export const NAMES: Record<string, BellKind> = { handbell: "hand", tinalarm: "tin", musicbox: "musicbox", siren: "siren", flarebell: "flare", bigbell: "big", trambell: "tram", terminusbell: "terminus", lastring: "last", peal_ring: "peal", peal_chorus: "peal", peal_full: "peal" };
export const HZ = (m: number) => 440 * 2 ** ((m - 69) / 12);
export const BELL_RATE = 32000;

/** Casts one bell a partial at a time, so a phone never waits. Every partial is two tones a hair apart; each is one number turned round and round, with no sine in the loop. */
export function* casting(k: BellKind, rate = BELL_RATE): Generator<void, Float32Array<ArrayBuffer>> {
  const c = CASTS[k], n = Math.floor(c.sec * rate), d = new Float32Array(n), f0 = HZ(c.at); let seed = 7 + BELL_KINDS.indexOf(k) * 131; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  for (let i = 0; i < c.parts.length; i++) {
    const [r, a, tau] = c.parts[i]; if (f0 * r > rate * 0.42) continue; const end = Math.min(n, Math.floor(tau * 8 * rate)), fall = Math.exp(-1 / (tau * rate));
    // the strong one of the pair sits next to the true pitch, so the ear hears that pitch and the other only makes it swell
    for (const [f, g] of [[f0 * r * (1 - c.beat * 0.2), 0.76], [f0 * r * (1 + c.beat * 0.8), 0.24]]) { const w = (2 * Math.PI * f) / rate, cs = Math.cos(w) * fall, sn = Math.sin(w) * fall, p = rnd() * 0.9; let x = Math.cos(p) * a * g, y = Math.sin(p) * a * g; for (let j = 0; j < end; j++) { d[j] += y; const q = x * cs - y * sn; y = x * sn + y * cs; x = q; } yield; }
  }
  const on = Math.floor(rate * (c.clap < 0.2 ? 0.004 : 0.0012)); for (let j = 0; j < on; j++) d[j] *= j / on;
  let lo = 0, bp = 0; const g = 2 * Math.sin((Math.PI * Math.min(c.knock, rate / 7)) / rate), kn = Math.floor(rate * 0.03); for (let j = 0; j < kn; j++) { const v = rnd() * 2 - 1, hi = v - lo - bp * 0.8; bp += g * hi; lo += g * bp; d[j] += bp * c.clap * 1.6 * Math.exp(-j / (rate * 0.005)); }
  const cut = Math.floor(n * 0.7); for (let j = cut; j < n; j++) { const q = 1 - (j - cut) / (n - cut); d[j] *= q * q * (3 - 2 * q); }
  // level, by the loudest tenth of a second
  const w = Math.floor(rate / 10); let s = 0, best = 0, pk = 0; for (let j = 0; j < w * 3; j++) { s += d[j] * d[j]; if (j >= w) s -= d[j - w] * d[j - w]; if (s > best) best = s; } let m = 10 ** (c.db / 20) / Math.sqrt(best / w + 1e-12); for (let j = 0; j < w * 3; j++) pk = Math.max(pk, Math.abs(d[j])); m = Math.min(m, 0.89 / pk); for (let j = 0; j < n; j++) d[j] *= m; AMP[k] = m;
  return d;
}
/** what each bell was turned down by, so its third is turned down the same */
export const AMP: Partial<Record<BellKind, number>> = {};
/** a chord as the score knows it: pitch classes from the root up, and the scale around it */
export interface Chord { root: number; tones: number[]; scale: number[] }
/** 3 for a minor third, 4 for a major one: whichever the key has */
export const thirdOf = (m: number, c: Chord): 3 | 4 => (c.scale.includes((m + 3) % 12) && !(c.tones.includes((m + 4) % 12) && !c.tones.includes((m + 3) % 12)) ? 3 : 4);
/** the chord tone nearest to m and not `not`, inside lo..hi */
export function near(m: number, c: Chord, lo: number, hi: number, not = -1): number { let best = m, d = 99; for (let q = lo; q <= hi; q++) if (q !== not && c.tones.includes(q % 12)) { const e = Math.abs(q - m) + (q < m ? 0.1 : 0); if (e < d) { d = e; best = q; } } return best; }
/** the contour every bell walks, whatever the chord: the tune of the whole game, D A F G, C A F D, and its answer */
export const WALK = [0, -5, 3, 5, -2, -5, 3, 0, 7, 3, 5, 10, 8, 7, 3, 0];

const MAX = 9;
export class Bells {
  private bufs = new Map<BellKind, AudioBuffer>(); private work: { k: BellKind; g: Generator<void, Float32Array<ArrayBuffer>> } | null = null; private todo: BellKind[] = []; private step = 0; private was = -1; private live: { src: AudioBufferSourceNode; gain: GainNode; end: number }[] = [];
  /** level and side of a spot, and how much of it rings on */ place: (x: number, y: number) => [level: number, pan: number, wet: number] = () => [1, 0, 0.5]; onStrike: ((end: number) => void) | null = null;
  constructor(private p: Port) { this.todo = typeof p.ctx.createBuffer === "function" ? [...BELL_KINDS] : []; }
  has(k: BellKind) { return this.bufs.has(k); }
  get busy() { const t = this.p.ctx.currentTime; let n = 0; for (const q of this.live) if (q.end > t) n++; return n; }
  /** half a partial of one bell. true while there is more to cast */
  cast(first?: BellKind): boolean {
    if (!this.work) { const k = first && this.todo.includes(first) ? first : this.todo[0]; if (!k) return false; this.todo.splice(this.todo.indexOf(k), 1); this.work = { k, g: casting(k) }; }
    const r = this.work.g.next(); if (r.done) { const b = this.p.ctx.createBuffer(1, r.value.length, BELL_RATE); if (typeof b.copyToChannel === "function") b.copyToChannel(r.value, 0); else b.getChannelData(0).set(r.value); this.bufs.set(this.work.k, b); this.work = null; } return true;
  }
  /** the next tone of the walk for this bell: always a tone of the chord, never the one just rung. up: how far above its middle it starts */
  walk(k: BellKind, c: Chord, up = 0): number { const b = CASTS[k], base = 50 + 12 * Math.round((b.at - 50) / 12) + up, m = near(Math.max(b.lo, Math.min(b.hi, base + WALK[this.step++ % WALK.length])), c, b.lo, b.hi, this.was); return (this.was = m); }
  /** starts the walk at another place */
  turn(i: number) { this.step = i; }
  /** One blow at context time `at`. x and y put it in the street. False: it can't be played yet. */
  strike(k: BellKind, m: number, c: Chord, at: number, o: { vol?: number; x?: number; y?: number; pan?: number; wet?: number; toMusic?: boolean } = {}): boolean {
    const b = this.bufs.get(k), x = this.p.ctx; if (!b) return false; const now = x.currentTime; at = Math.max(at, now); const [lv, pan, wet] = o.x === undefined ? [1, o.pan ?? 0, 0.5] : this.place(o.x, o.y!), v = (o.vol ?? 1) * lv; if (v < 0.01 && wet < 0.02) return true;
    let i = 0; for (const q of this.live) if (q.end > now) this.live[i++] = q; this.live.length = i; if (i >= MAX) { const q = this.live.shift()!; q.gain.gain.cancelScheduledValues(now); q.gain.gain.setTargetAtTime(0, now, 0.05); try { q.src.stop(now + 0.35); } catch { /* over */ } }
    const C = CASTS[k], r = 2 ** ((m - C.at) / 12), src = x.createBufferSource(), gain = x.createGain(), echo = x.createGain(), end = at + C.sec / r, out = o.toMusic ? this.p.music : this.p.bells, ring = o.toMusic ? this.p.send : this.p.ring; src.buffer = b; src.playbackRate.value = r; gain.gain.value = v; echo.gain.value = Math.min(1, (o.vol ?? 1) * (o.wet ?? wet)); src.connect(gain);
    const side = typeof x.createStereoPanner === "function" && pan ? x.createStereoPanner() : null; if (side) { side.pan.value = pan; gain.connect(side); side.connect(out); } else gain.connect(out); src.connect(echo); echo.connect(ring); src.start(at);
    let osc: OscillatorNode | null = null, og: GainNode | null = null; if (C.third[0] && typeof x.createOscillator === "function") { osc = x.createOscillator(); og = x.createGain(); const a = C.third[0] * (AMP[k] ?? 0.2); osc.frequency.value = HZ(m + thirdOf(m % 12, c)); og.gain.setValueAtTime(0.0001, at); og.gain.linearRampToValueAtTime(a, at + 0.004); og.gain.setTargetAtTime(0, at + 0.006, C.third[1] / r); osc.connect(og); og.connect(gain); og.connect(echo); osc.start(at); osc.stop(Math.min(end, at + (C.third[1] / r) * 6)); }
    src.onended = () => { src.disconnect(); gain.disconnect(); echo.disconnect(); side?.disconnect(); osc?.disconnect(); og?.disconnect(); }; this.live.push({ src, gain, end }); this.onStrike?.(at + Math.min(1.2, C.sec / r)); return true;
  }
  /** every bell dies away */
  hush(sec = 0.6) { const t = this.p.ctx.currentTime; for (const q of this.live) if (q.end > t) { q.gain.gain.cancelScheduledValues(t); q.gain.gain.setTargetAtTime(0, t, sec / 3); try { q.src.stop(t + sec * 2); } catch { /* over */ } q.end = 0; } this.live.length = 0; }
}
