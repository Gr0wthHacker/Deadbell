/** Recording and replaying runs. A run is its zone setups plus what the player pressed. */
import type { Input, ZoneConfig, ZoneResult } from "./contract";
import { Sim } from "./sim";

export const NO_INPUT: Input = { dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 };
const A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
/** Longest a zone may run: 40 minutes. */
export const MAX_TICKS = 30 * 60 * 40;

/** Packs inputs as text: each change is six characters and two for how long it lasts. */
export class Recorder {
  private out: string[] = []; private last = ""; private n = 0; ticks = 0;
  add(i: Input) {
    const k = A[i.dir & 63] + A[(i.mag & 3) | ((i.pick & 7) << 2)] + A[i.b & 63] + A[((i.b >> 6) & 3) | (((i.aim >> 6) & 3) << 2)] + A[i.aim & 63] + A[i.dist & 63];
    this.ticks++;
    if (k === this.last && this.n < 4095) { this.n++; return; }
    this.flush(); this.last = k; this.n = 1;
  }
  private flush() { if (this.n) this.out.push(this.last + A[this.n >> 6] + A[this.n & 63]); this.n = 0; }
  text(): string { this.flush(); this.last = ""; return this.out.join(""); }
}
export function* readInputs(s: string): Generator<Input> {
  if (typeof s !== "string" || s.length % 8) throw new Error("bad input record");
  let ticks = 0;
  for (let p = 0; p < s.length; p += 8) {
    const v = [0, 1, 2, 3, 4, 5, 6, 7].map((k) => A.indexOf(s[p + k])); if (v.some((q) => q < 0)) throw new Error("bad input record");
    const i: Input = { dir: v[0], mag: Math.min(2, v[1] & 3) as 0 | 1 | 2, pick: (v[1] >> 2) & 7, b: v[2] | ((v[3] & 3) << 6), aim: v[4] | (((v[3] >> 2) & 3) << 6), dist: v[5] };
    let n = v[6] * 64 + v[7]; if (!n) throw new Error("bad input record");
    for (; n > 0; n--) { if (++ticks > MAX_TICKS) throw new Error("too long"); yield i; }
  }
}
export function replayZone(cfg: ZoneConfig, inputs: string): ZoneResult {
  const s = new Sim(cfg);
  // the game stops recording on the step that ends the zone, so anything after it was added by hand
  for (const i of readInputs(inputs)) { if (s.over) throw new Error("the record goes on after the zone ended"); s.step(i); }
  if (!s.over) throw new Error("the record stops before the zone ends");
  return s.result();
}
export function replayRun(run: { configs: ZoneConfig[]; inputs: string[] }): ZoneResult[] {
  if (run.configs.length !== run.inputs.length) throw new Error("setups and inputs do not match");
  return run.configs.map((c, i) => replayZone(c, run.inputs[i]));
}
