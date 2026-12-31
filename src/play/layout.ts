/** Where the round buttons and the plates stand, in one place: the signs over the street keep clear of them, and the tests read the same numbers. */
import type { Box } from "./marks";

/** from the bottom corner on the shooting side: how far in, how far up, width, height. hud.css has the same numbers */
export type Spot4 = [number, number, number, number];
export const UPRIGHT: Record<string, Spot4> = { bell: [0, 0, 112, 112], dash: [118, 0, 80, 80], gad: [102, 84, 76, 76], gun: [2, 116, 96, 96], swap: [104, 162, 48, 48], toll: [4, 218, 72, 72], trig: [130, 212, 84, 84], auto: [0, 302, 124, 36], benchb: [132, 302, 96, 36] };
/** on its side there is no height to spare: the big move and the switches stand on the inner side */
export const SIDEWAYS: Record<string, Spot4> = { ...UPRIGHT, toll: [186, 78, 72, 72], auto: [206, 0, 124, 36], benchb: [338, 0, 96, 36] };
/** a phone on its side: Set off beside the others instead of over Pause and the bag, and switches a thumb can hit. look-side.css has the same numbers */
export const LOW: Record<string, Spot4> = { ...SIDEWAYS, trig: [190, 152, 84, 84], auto: [206, 0, 130, 50], benchb: [340, 0, 100, 50] };
const EDGE = 10, FOOT = 18;
/** small windows draw every button a little smaller */
export const fit = (W: number, H: number) => (W >= H ? (H <= 460 ? 0.86 : 1) : H <= 660 ? 0.84 : 1);
export function button(k: string, W: number, H: number, b: number, left: boolean): Box {
  const [r, up, w, h] = (W >= H ? (H <= 460 ? LOW : SIDEWAYS) : UPRIGHT)[k], s = b * fit(W, H), x1 = W - EDGE - r * s, y1 = H - FOOT - up * s, x0 = x1 - w * s; return left ? { x0: W - x1, x1: W - x0, y0: y1 - h * s, y1 } : { x0, x1, y0: y1 - h * s, y1 };
}
/** The card for a gun on the ground. In a fight a strip. tight: with large buttons it lies over the Set off button, which then makes room. calm: nobody near, so it takes the place of the big move and Set off, and stands clear of the player */
export function strip(W: number, H: number, b: number, left: boolean, calm = false): Box & { tight: boolean } {
  const s = b * fit(W, H); if (W >= H) { const i = EDGE + 204 * s; return { x0: left ? i : 160, x1: left ? W - 160 : W - i, y0: H - (calm ? 136 : 70), y1: H - 8, tight: false }; }
  if (calm) { const up = Math.min(FOOT + 212 * s + 10, H * 0.44); return { x0: 6, x1: W - 6, y0: H - up - 168, y1: H - up, tight: false }; }
  const want = FOOT + 300 * s, most = H * 0.52 - 64, up = Math.min(want, most), tight = want > most + 4, i = tight ? EDGE + 80 * s : 6; return { x0: left ? i : 6, x1: left ? W - 6 : W - i, y0: H - up - 64, y1: H - up, tight };
}
/** the resting walking stick */
export function stick(W: number, H: number, b: number, left: boolean): Box { const x = left ? W - 80 : 80, base = fit(W, H) < 1 ? 84 : 100, up = W >= H ? base : Math.max(base, base + 180 * fit(W, H) * (b - 1)); return { x0: x - 62, x1: x + 62, y0: H - up - 62, y1: H - up + 62 }; }
