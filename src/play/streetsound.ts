/** The street itself: what hangs, drips, hums and cries somewhere off to one side, a different thing each time and never on a clock, and rain on whatever it falls on. */
import type { Sim } from "../core/sim";
import type { GameAudio } from "../audio/audio";

type Bit = [name: string, weight: number, near: number, far: number];
const BITS: Record<string, Bit[]> = {
  oldtown: [["sp_sign", 4, 6, 16], ["sp_shutter", 3, 8, 20], ["sp_bell", 1.4, 30, 40], ["sp_wire", 3, 5, 14], ["sp_tram", 1.6, 24, 34], ["sp_dog", 1, 26, 38], ["sp_gust", 2.4, 6, 14], ["sp_glass", 1, 8, 16]],
  rows: [["sp_cricket", 4, 6, 14], ["sp_leaves", 4, 4, 12], ["sp_shutter", 2, 9, 20], ["sp_dog", 2.2, 22, 36], ["sp_sign", 1.6, 8, 18], ["sp_gust", 2, 6, 14], ["sp_wire", 1.2, 8, 16]],
  port: [["sp_gull", 4, 14, 30], ["sp_hull", 3.4, 14, 30], ["sp_buoy", 2.4, 24, 38], ["sp_gust", 2, 6, 14], ["sp_drip", 1.6, 4, 10], ["sp_wire", 1.6, 8, 18]],
  switchyard: [["sp_rail", 4, 5, 18], ["sp_relay", 3, 6, 18], ["sp_tram", 3, 20, 34], ["sp_wire", 3.4, 5, 14], ["sp_hull", 1, 20, 32], ["sp_gust", 1.4, 6, 14]],
  pinewood: [["sp_owl", 2.6, 16, 32], ["sp_branch", 3.4, 7, 22], ["sp_gust", 4.4, 6, 16], ["sp_leaves", 2.4, 4, 12], ["sp_cricket", 2, 6, 14], ["sp_bell", 0.6, 34, 42]],
  galleria: [["sp_drip", 4, 4, 16], ["sp_speaker", 2.2, 12, 26], ["sp_glass", 2.4, 6, 18], ["sp_relay", 2, 6, 18], ["sp_sign", 1.4, 9, 18]],
};
/** what a roof is made of there */
const ROOF: Record<string, [string, number]> = { oldtown: ["rain_gutter", 1.7], rows: ["rain_tin", 1.1], port: ["rain_tin", 1.6], switchyard: ["rain_tin", 1.6], pinewood: ["rain_tin", 0.9], galleria: ["rain_glass", 1.8] };

export class StreetSound {
  private next = 4; private was = ["", ""]; private rainT = 0; private roof = 0; private gut = 0;
  constructor(private a: GameAudio) {}
  start() { this.next = 3 + Math.random() * 3; this.was = ["", ""]; this.rainT = 0; this.roof = this.gut = 0; }
  frame(s: Sim, dt: number) {
    const a = this.a, b = s.cfg.spec.biome; if (s.over || s.held) return;
    if ((this.next -= dt) <= 0) {
      const list = BITS[b] ?? BITS.oldtown; let sum = 0; for (const q of list) if (q[0] !== this.was[0] && q[0] !== this.was[1]) sum += q[1]; let r = Math.random() * sum, got: Bit | null = null; for (const q of list) if (q[0] !== this.was[0] && q[0] !== this.was[1]) { got = q; if ((r -= q[1]) <= 0) break; }
      if (got) { this.was[1] = this.was[0]; this.was[0] = got[0]; const w = Math.random() * Math.PI * 2, d = got[2] + Math.random() * (got[3] - got[2]); a.play(got[0], { x: s.x + Math.cos(w) * d, y: s.y + Math.sin(w) * d * 0.8, vol: 1 + Math.random() * 0.5, rate: 0.93 + Math.random() * 0.14 }); }
      // gaps of all lengths, long ones now and then, so nothing comes round
      const u = Math.random(); this.next = (2.4 + 9 * u * u + (Math.random() < 0.15 ? 7 : 0)) * (s.stir > 3 ? 1.7 : 1);
    }
    if (!s.on("downpour")) return; if ((this.rainT -= dt) > 0) return; this.rainT = 0.3; const inn = !!s.zone.room[s.cell(s.x, s.y)], near = inn || this.eaves(s); a.shelter(inn);
    const [n, v] = ROOF[b] ?? ROOF.oldtown; this.roof += ((inn ? 1 : near ? 0.38 : 0.08) - this.roof) * 0.5; this.gut += ((inn ? 0.1 : near ? 0.7 : 0.3) - this.gut) * 0.5; a.loop(n, "z:roof", { vol: v * (n === "rain_gutter" ? Math.max(this.roof, this.gut) : this.roof), fade: 0.4 }); if (n !== "rain_gutter") a.loop("rain_gutter", "z:gut", { vol: this.gut * 1.4, fade: 0.4 });
  }
  /** is there a roof within a few steps */
  private eaves(s: Sim): boolean { for (let i = 0; i < 8; i++) { const c = s.cell(s.x + Math.cos(i * 0.785) * 3.2, s.y + Math.sin(i * 0.785) * 3.2); if (s.zone.room[c] || s.zone.tall[c]) return true; } return false; }
}
