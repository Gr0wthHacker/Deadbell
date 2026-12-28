/** The space sounds ring in: one street and one room, both made from numbers. A sound is sent to them through a few fixed taps, so an echo costs no node of its own.
 *  Far things are quieter, duller and wetter. Near things are dry and full. */

/** How a place answers. rt: seconds until it is gone (60 dB). wall: seconds for a clap to cross the street and come back. flut: how much of that is left each time.
 *  slaps: single answers from far off, [seconds, level]. top, low: where the treble starts and ends up, Hz. early: seconds before the tail is there. wet: level of the whole */
export interface Air { rt: number; wall: number; flut: number; slaps: [number, number][]; top: number; low: number; early: number; wet: number }
const air = (o: Partial<Air>): Air => ({ rt: 1.5, wall: 0.062, flut: 0.62, slaps: [[0.19, 0.4], [0.37, 0.24]], top: 6500, low: 1100, early: 0.03, wet: 1, ...o });
/** each area under the open sky */
export const STREETS: Record<string, Air> = {
  oldtown: air({}), // stone on both sides, narrow
  rows: air({ rt: 1.25, wall: 0.088, flut: 0.55, slaps: [[0.24, 0.3], [0.46, 0.15]], low: 900 }), // brick, wider, with gardens
  port: air({ rt: 1.9, wall: 0.15, flut: 0.3, slaps: [[0.31, 0.5], [0.72, 0.3]], top: 7500, low: 1000, early: 0.06, wet: 0.85 }), // open water, then a far quay answers
  switchyard: air({ rt: 1.7, wall: 0.11, flut: 0.45, slaps: [[0.16, 0.45], [0.41, 0.3], [0.63, 0.16]], top: 8200, low: 1700 }), // steel all round
  pinewood: air({ rt: 1.0, wall: 0.07, flut: 0.12, slaps: [[0.52, 0.16]], top: 3600, low: 700, early: 0.07, wet: 0.7 }), // trunks scatter it, needles eat it
  galleria: air({ rt: 2.2, wall: 0.045, flut: 0.6, slaps: [[0.12, 0.35], [0.28, 0.22]], top: 7800, low: 1500, wet: 1.05 }), // glass and tile
};
/** and under a roof */
export const ROOMS: Record<string, Air> = {
  oldtown: air({ rt: 0.42, wall: 0.017, flut: 0.6, slaps: [[0.009, 0.7], [0.023, 0.5]], top: 5200, low: 1300, early: 0.004 }),
  rows: air({ rt: 0.34, wall: 0.014, flut: 0.55, slaps: [[0.008, 0.7], [0.019, 0.45]], top: 4300, low: 1000, early: 0.003 }),
  port: air({ rt: 1.1, wall: 0.052, flut: 0.6, slaps: [[0.03, 0.5], [0.071, 0.4]], top: 6500, low: 1500, early: 0.012 }),
  switchyard: air({ rt: 1.2, wall: 0.047, flut: 0.66, slaps: [[0.026, 0.5], [0.06, 0.45]], top: 7600, low: 2100, early: 0.01 }),
  pinewood: air({ rt: 0.26, wall: 0.012, flut: 0.45, slaps: [[0.007, 0.6]], top: 3400, low: 900, early: 0.002 }),
  galleria: air({ rt: 0.9, wall: 0.03, flut: 0.6, slaps: [[0.014, 0.6], [0.04, 0.4]], top: 7200, low: 1900, early: 0.007 }),
};

/** The answer to one clap, left and right. The same numbers give the same answer. Its energy is wet squared, so a send level means the same in every place. */
export function impulse(rate: number, a: Air, most = 2, seed = 7): [Float32Array<ArrayBuffer>, Float32Array<ArrayBuffer>] {
  const n = Math.max(64, Math.floor(rate * Math.min(most, a.rt * 0.95))), L = new Float32Array(n), R = new Float32Array(n); let q = (seed * 7919 + 1) | 0;
  const rnd = () => { q ^= q << 13; q ^= q >>> 17; q ^= q << 5; return (q >>> 0) / 2147483648 - 1; };
  const at = (sec: number, l: number, r: number) => { const i = Math.round(sec * rate), w = rate * (0.00006 + sec * 0.0007), g = 1 / Math.sqrt(w); for (let j = 0; j < w * 6 && i + j < n; j++) { const v = Math.exp(-j / w) * g * Math.min(1, (j + 1) / (w * 0.3)); L[i + j] += l * v; R[i + j] += r * v; } }; // the further it went, the softer it comes back
  const fall = Math.exp(-6.91 / (a.rt * rate)), grow = Math.exp(-1 / (a.early * rate));
  for (const ch of [L, R]) { // the tail: noise that thickens, then thins and darkens. The filter moves in small steps, which keeps it quick
    let y = 0, z = 0, hp = 0, last = 0, lv = 1, up = 1, c = 1, k = 1; for (let i = 0; i < n; i++) { if (i % 64 === 0) { c = 1 - Math.exp((-6.283 * (a.low + (a.top - a.low) * Math.exp((-i / rate) * 5 / a.rt))) / rate); k = 1.6 / Math.sqrt(c); } lv *= fall; up *= grow; y += (rnd() * (1 - up) * lv - y) * c; z += (y - z) * c; hp = 0.985 * (hp + z - last); last = z; ch[i] = hp * k; }
  }
  let e = 0; for (let i = 0; i < n; i++) e += L[i] * L[i] + R[i] * R[i]; const tail = Math.sqrt(0.55 / (e / 2)); for (let i = 0; i < n; i++) { L[i] *= tail; R[i] *= tail; }
  for (let i = 1, v = 0.42; i < 14 && v > 0.012; i++, v *= a.flut) { const t = i * a.wall * (1 + 0.004 * i * rnd()), s = i % 2 ? 1 : 0.35; at(t, v * s, v * (1.35 - s)); } // from one side to the other and back
  for (const [t, v] of a.slaps) { at(t, v * 0.8, v * 0.55); at(t + 0.007, v * 0.3, v * 0.6); }
  e = 0; for (let i = 0; i < n; i++) e += L[i] * L[i] + R[i] * R[i]; const g = a.wet / Math.sqrt(e / 2), fade = Math.floor(rate * 0.04); for (let i = 0; i < n; i++) { const w = i > n - fade ? (n - i) / fade : 1; L[i] *= g * w; R[i] *= g * w; }
  return [L, R];
}

/** Level of the echo of something at a distance d: it fades slower than the thing itself. */
export function wetAt(d: number, near: number, far: number): number { const w = far * 1.35; if (d <= near) return 0.6; if (d >= w) return 0; const k = 1 - (d - near) / (w - near); return Math.min(1, 0.6 + (d - near) / 22) * k * Math.sqrt(k); }
/** Where the treble ends for something at d of far, Hz. 20000: nothing taken off. */
export function dullAt(k: number): number { return k < 0.12 ? 20000 : 850 + 15000 * (1 - Math.min(1, k)) ** 1.7; }

export const TAPS = [0.05, 0.12, 0.26, 0.55, 1.1, 2.4];
export function tapFor(ratio: number): number { if (ratio < 0.028) return -1; let b = 0; for (let i = 1; i < TAPS.length; i++) if (Math.abs(Math.log(TAPS[i] / ratio)) < Math.abs(Math.log(TAPS[b] / ratio))) b = i; return b; }

export class Space {
  readonly taps: GainNode[] = []; readonly input: GainNode; private open: { gate: GainNode; conv: ConvolverNode } | null = null; private roof: { gate: GainNode; conv: ConvolverNode } | null = null;
  private place = "-"; private under = false;
  /** from: volume of what is sent. to: where the echo comes back */
  constructor(private c: AudioContext, from: AudioNode & { gain: AudioParam }, to: AudioNode) {
    this.input = c.createGain(); from.connect(this.input); for (const v of TAPS) { const g = c.createGain(); g.gain.value = v; g.connect(from); this.taps.push(g); }
    if (typeof c.createConvolver !== "function") return;
    const mk = (on: number) => { const gate = c.createGain(), conv = c.createConvolver(); conv.normalize = false; gate.gain.value = on; this.input.connect(gate); gate.connect(conv); conv.connect(to); return { gate, conv }; }; this.open = mk(1); this.roof = mk(0);
  }
  /** Which area it is. Made once per street, while it loads. "" is a plain quiet hall for the menus */
  go(place: string): void {
    if (place === this.place || !this.open || !this.roof || typeof this.c.createBuffer !== "function") return; this.place = place; const small = ((globalThis.navigator as Navigator | undefined)?.hardwareConcurrency ?? 8) <= 4, r = this.c.sampleRate || 48000;
    const put = (v: ConvolverNode, a: Air, most: number, seed: number) => { const [l, q] = impulse(r, a, most, seed), b = this.c.createBuffer(2, l.length, r); b.getChannelData(0).set(l); b.getChannelData(1).set(q); try { v.buffer = b; } catch { /* the old one stays */ } };
    put(this.open.conv, STREETS[place] ?? STREETS.oldtown, small ? 1.2 : 1.9, 7); put(this.roof.conv, ROOMS[place] ?? ROOMS.oldtown, 1.1, 11);
  }
  /** under a roof or not. What already rings goes on ringing where it was */
  inside(on: boolean): void { if (on === this.under || !this.open || !this.roof) return; this.under = on; const t = this.c.currentTime; this.open.gate.gain.setTargetAtTime(on ? 0.12 : 1, t, 0.09); this.roof.gate.gain.setTargetAtTime(on ? 1 : 0, t, 0.09); }
}
