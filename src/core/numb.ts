/** Nobody can be held for good. A gun that stuns, lifts, freezes or shoves the same one again and again does less each time, and less still to a boss. It wears off when they are left alone.
 *  numb: how much holding is still in their bones, in seconds. firm: how much shoving. give: the share of the next shove that still moves them, set once a tick so that one blast of pellets counts as one. */
import { DT } from "./data";
import type { FoeE } from "./sim";

export interface NumbBits { numb: number; firm: number; give: number; /** shoves of this tick, which count as one */ push: number; /** seconds it has waded without a rest */ mire: number }
export const newNumb = (): NumbBits => ({ numb: 0, firm: 0, give: 1, push: 0, mire: 0 });
export const NUMB = { /** how fast it builds up against holding, and for a boss */ hold: 0.95, boss: 2.2, /** seconds of it that wear off in a second */ off: 0.3, /** shoves that count for nothing, then how fast they brace, until they lean into it and nothing moves them */ free: 2, stand: 13, most: 2.5, brace: 0.6, more: 0.07, slack: 0.55, /** seconds of wading before it wears off */ mire: 3.5 } as const;
/** the share of a hold that still takes */
export const takes = (f: FoeE): number => 1 / (1 + f.numb * (f.d.boss ? NUMB.boss : NUMB.hold));
/** Holds one still for as long as they still feel it. Returns the seconds it got. */
export function daze(f: FoeE, secs: number): number {
  const k = secs * takes(f); if (k < 0.12 || k <= f.stun) return 0; const more = k - Math.max(0, f.stun); f.stun = k; f.numb = Math.min(9, f.numb + more); return more;
}
export function shoved(f: FoeE, n: number) { f.push = Math.min(NUMB.most, f.push + n); }
/** how fast a slowed one still walks: after a few seconds of it they find their feet */
export const wade = (f: FoeE, k: number): number => (f.slow > 0 ? k + (1 - k) * Math.min(1, Math.max(0, f.mire - NUMB.mire) / 4) : 1);
export function stepNumb(f: FoeE) {
  f.mire = f.slow > 0 ? Math.min(8, f.mire + DT) : Math.max(0, f.mire - DT * 2);
  if (f.numb > 0 && f.stun <= 0) f.numb = Math.max(0, f.numb - NUMB.off * DT); if (f.push > 0) { f.firm = Math.min(18, f.firm + f.push); f.push = 0; } if (f.firm > 0) { f.firm = Math.max(0, f.firm - f.firm * NUMB.slack * DT - 0.002); const x = Math.max(0, f.firm - NUMB.free); f.give = x > NUMB.stand ? 0 : 1 / (1 + x * (NUMB.brace + x * NUMB.more)); } else f.give = 1;
}
