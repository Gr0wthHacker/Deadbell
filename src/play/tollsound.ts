/** What the big moves of Juno, Bram, Tilda, Hollis, Vesper and Cass sound like, from the same tones, gusts and samples as the rest of the street. Events are listed in core/tolls.ts. */
import type { Ev, Sim } from "../core/sim";
import type { GameAudio } from "../audio/audio";

const NEW = new Set(["juno", "bram", "tilda", "hollis", "vesper", "cass"]);
/** a chime by half steps from A */
const hz = (n: number) => 440 * 2 ** (n / 12);

export class TollSound {
  /** seconds to the next tick, hum or creak */ private next = 0; private ticks = 0; private sweep = 0; private bites = 0;
  constructor(private a: GameAudio) {}
  /** true: this one is made here and nothing else should play for it */
  event(e: Ev, s: Sim): boolean {
    const a = this.a, at = { x: e.x, y: e.y }, n = e.n ?? 0;
    switch (e.t) {
      case "toll": if (!NEW.has(e.k!)) return false; a.duck(0.7, 0.55); a.wake(); if (e.k !== "tilda" && e.k !== "vesper") a.tone({ f0: 130, f1: 28, dur: 0.9, vol: 0.85 }); return true;
      case "tollend": if (!NEW.has(s.cfg.ringer)) return false; if (s.cfg.ringer !== "tilda") a.play("lastring", { vol: 0.35, rate: 1.1 }); return true;
      // a bell, a horn out of another year, and eleven meters of tram that go by from one ear to the other
      case "express": a.play("trambell", { vol: 0.9, rate: 0.82 }); a.play("tramhorn", { vol: 0.8, rate: 0.78, delay: 0.06 }); a.play("trampass", { ...at, vol: 1, rate: 1.35 }); a.gust({ f0: 260, f1: 3200, dur: 0.7, vol: 0.8, attack: 0.45 }); a.gust({ f0: 2600, f1: 160, dur: 1.1, vol: 0.7, delay: 0.62, attack: 0.05, x: e.x! + Math.cos(e.a ?? 0) * 14, y: e.y! + Math.sin(e.a ?? 0) * 14 }); for (const [f, v] of [[hz(-9), 0.12], [hz(-2), 0.09], [hz(2), 0.07]]) a.tone({ f0: f, f1: f * 0.94, dur: 1.5, vol: v, type: "triangle", attack: 0.12 }); return true;
      case "aboardghost": a.play("hitdry", { ...at, vol: 0.8, rate: 0.75 }); a.play("chime", { ...at, vol: 0.22, rate: 1.6 }); return true;
      case "nearmiss": a.gust({ f0: 900, f1: 4200, dur: 0.16, vol: 0.35 }); a.tone({ f0: hz(12), f1: hz(19), dur: 0.14, vol: 0.12, type: "triangle" }); return true;
      // the ground gives way: stone, then something under it
      case "grave": if (this.next < s.t || this.next > s.t + 5) { this.next = s.t + 0.3; a.play("cranedrop", { ...at, vol: 0.7, rate: 0.7 }); a.tone({ f0: 74, f1: 31, dur: 1.4, vol: 0.8, attack: 0.05, ...at }); a.play("lowrise", { vol: 0.6, rate: 0.6 }); } a.gust({ f0: 900, f1: 110, dur: 0.55, vol: 0.4, ...at }); return true;
      case "swallow": a.tone({ f0: 190, f1: 38, dur: 0.42, vol: 0.4, ...at }); a.play("groan", { ...at, vol: 0.45, rate: 0.7 }); return true;
      case "graveend": a.play("step_gravel_hard_2", { ...at, vol: 0.9, rate: 0.55 }); a.tone({ f0: 90, f1: 44, dur: 0.2, vol: 0.4, ...at }); return true;
      // everything stops but the clock
      case "stopclock": this.ticks = 0; this.next = s.t; a.duck(0.9, Math.max(1, n - 0.3)); a.tone({ f0: 660, f1: 82, dur: 0.9, vol: 0.4, type: "triangle" }); a.gust({ f0: 5200, f1: 90, dur: 0.8, vol: 0.6 }); a.play("bigbell", { vol: 0.55, rate: 1.35 }); return true;
      case "heldhit": a.tone({ f0: hz(24 + (this.ticks % 3) * 2), dur: 0.09, vol: 0.09, type: "triangle", ...at }); return true;
      case "startclock": { a.wake(); const k = Math.min(1, n / 10); a.play("bigbell", { vol: 0.7, rate: 1.05 }); a.gust({ f0: 300, f1: 4800, dur: 0.22, vol: 0.5, attack: 0.16 }); if (n) { a.tone({ f0: 170, f1: 30, dur: 0.7, vol: 0.55 + 0.4 * k, delay: 0.1 }); a.play("blast_far", { vol: 0.5 + 0.4 * k, delay: 0.1 }); a.play("bosshit", { vol: 0.4 + 0.4 * k, rate: 1.2, delay: 0.1 }); } return true; }
      // a foghorn over the water, and a big glass that turns
      case "beam": this.sweep = 0; a.play("tramhorn", { vol: 0.95, rate: 0.5 }); for (const f of [87, 131]) a.tone({ f0: f, f1: f * 0.97, dur: 1.9, vol: 0.32, type: "sawtooth", attack: 0.09 }); a.play("flareburst", { ...at, vol: 0.5, rate: 0.8 }); return true;
      case "blind": a.play("fire", { ...at, vol: 0.4, rate: 1.4 }); a.gust({ f0: 6200, f1: 900, dur: 0.24, vol: 0.28, ...at }); return true;
      case "vanish": a.gust({ f0: 400, f1: 5200, dur: 0.3, vol: 0.5, attack: 0.2 }); a.play("smoke", { ...at, vol: 0.9, rate: 1.2 }); [0, 4, 7, 11, 16].forEach((q, i) => a.tone({ f0: hz(3 + q), dur: 0.5, vol: 0.11, type: "triangle", delay: 0.05 * i })); return true;
      case "double": if (e.k !== "trick") { a.gust({ f0: 700, f1: 3600, dur: 0.2, vol: 0.28, ...at }); a.tone({ f0: hz(15), f1: hz(10), dur: 0.22, vol: 0.09, type: "triangle", ...at }); } return true;
      case "cards": for (let i = 0; i < 4; i++) a.gust({ f0: 5200, f1: 1500, dur: 0.07, vol: 0.32, delay: i * 0.035, ...at }); a.play("blast", { ...at, vol: 0.42, rate: 1.7 }); a.play("glass", { ...at, vol: 0.4, rate: 1.5 }); a.tone({ f0: hz(7), f1: hz(-12), dur: 0.35, vol: 0.2, type: "triangle", ...at }); return true;
      // clockwork: the key, small feet, a tin bark
      case "pup": a.play("spiketick", { ...at, vol: 0.6, rate: 1.2 + (n % 3) * 0.1 }); if (e.k === "toy" && this.bites !== s.tick) { this.bites = s.tick; a.play("treadle", { ...at, vol: 0.9, rate: 1.3 }); this.bark(at, 0.8, 1); this.bark(at, 0.6, 1.25, 0.16); } return true;
      case "bark": this.bark(at, 1, 0.9); this.bark(at, 0.9, 1, 0.17); return true;
      case "bite": a.play("metal", { ...at, vol: 0.3, rate: 1.9 }); a.play("peck", { ...at, vol: 0.6, rate: 0.8 }); return true;
      case "fetch": this.bark(at, 0.5, 1.4); return true;
      case "pupend": a.play("metal", { ...at, vol: 0.25, rate: 1.6 }); a.tone({ f0: 900, f1: 260, dur: 0.3, vol: 0.08, type: "square", ...at }); return true;
    }
    return false;
  }
  private bark(at: { x?: number; y?: number }, vol: number, k: number, delay = 0) { const a = this.a; a.tone({ f0: 420 * k, f1: 210 * k, dur: 0.1, vol: 0.2 * vol, type: "square", delay, ...at }); a.gust({ f0: 2400 * k, f1: 700, dur: 0.09, vol: 0.35 * vol, delay, ...at }); }
  /** what goes on while a move lasts */
  frame(s: Sim) {
    const a = this.a;
    if (s.stopT > 0 && s.t >= this.next) { const late = s.stopT < 1.1; this.next = s.t + (late ? 0.25 : 0.5); this.ticks++; a.play("spiketick", { vol: late ? 1 : 0.8, rate: this.ticks % 2 ? 0.8 : 0.62 }); a.tone({ f0: this.ticks % 2 ? 1320 : 990, dur: 0.05, vol: late ? 0.16 : 0.1, type: "triangle" }); if (this.ticks % 4 === 1) a.tone({ f0: 55, dur: 0.5, vol: 0.3 }); }
    const b = s.beam[0]; if (b && s.t >= this.sweep) { this.sweep = s.t + 0.2; const x = s.x + Math.cos(b.a) * 7, y = s.y + Math.sin(b.a) * 7; a.gust({ f0: 1500, f1: 700, dur: 0.34, vol: 0.34, attack: 0.1, x, y }); a.tone({ f0: 196, f1: 185, dur: 0.32, vol: 0.09, type: "triangle", attack: 0.1, x, y }); }
    if (s.graves.length && s.t >= this.next && s.stopT <= 0) { const g = s.graves[Math.floor(s.t * 7) % s.graves.length]; this.next = s.t + 0.6; a.gust({ f0: 130, f1: 420, dur: 0.7, vol: 0.4, attack: 0.3, x: g.x, y: g.y }); a.tone({ f0: 62, f1: 49, dur: 0.6, vol: 0.28, attack: 0.15, x: g.x, y: g.y }); }
  }
}
