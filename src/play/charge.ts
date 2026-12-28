/** What the gun in hand has built up, for the small bar by the gun button or the crosshair: the Spike Driver winds up while you stand, the Gramophone and guns joined to it while they play. */
import { ARM } from "../core/arms";
import type { Sim } from "../core/sim";
/** 0 to 1, or -1 when there is nothing to show */
export function charge(s: Sim): number {
  const w = s.weapon, A = s.arm; if (!w || s.reload > 0 || s.carry || s.md?.quiet) return -1; if (w.kind === "drive") return A.wind; if (w.kind === "tune") return A.tuneT < 0.6 && A.gun === w ? A.tune : 0; return w.grow ? (A.gun === w && s.lastShot < Math.max(0.5, 1.6 / w.rate) ? A.grow : 0) : -1;
}
