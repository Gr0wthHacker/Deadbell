/** How the lines climb. The first few are friendly; from the fourth on the Hushed keep up with guns that come home welded, and four lines are walls.
 *  Health is the smallest part of it: past the walls there are more of them, more of the awkward ones, quicker feet and harder hits. */
export interface Climb { /** health */ hp: number; /** what a hit takes */ dmg: number; /** how many come */ crowd: number; /** how many of them are not plain Drifters */ odd: number; /** speed */ quick: number; /** share of the usual healing */ mend: number }
/** the lines that take more than one try */
export const WALLS = [8, 15, 22, 30];
export const isWall = (line: number): boolean => WALLS.includes(line);
const PTS: [number, Climb][] = [
  [1, { hp: 1, dmg: 1, crowd: 1, odd: 1, quick: 1, mend: 1 }],
  [3, { hp: 1.05, dmg: 1.1, crowd: 1.05, odd: 1.1, quick: 1, mend: 1 }],
  [5, { hp: 1.3, dmg: 1.35, crowd: 1.15, odd: 1.4, quick: 1.04, mend: 0.9 }],
  [10, { hp: 1.6, dmg: 1.6, crowd: 1.25, odd: 1.7, quick: 1.07, mend: 0.8 }],
  [20, { hp: 1.8, dmg: 1.85, crowd: 1.35, odd: 2, quick: 1.1, mend: 0.7 }],
  [30, { hp: 2, dmg: 2.1, crowd: 1.4, odd: 2.2, quick: 1.12, mend: 0.65 }],
];
const WALL: Record<number, Partial<Climb>> = { 8: { hp: 1.35, dmg: 1.4, crowd: 1.2 }, 15: { hp: 1.12, dmg: 1.15, crowd: 1.1 }, 22: { hp: 1.12, dmg: 1.15, crowd: 1.1 }, 30: { hp: 1.12, dmg: 1.15, crowd: 1.1 } };
/** plain: the same fresh guns for everyone, so nothing to keep up with */
export function climb(line: number, plain = false): Climb {
  const l = Math.max(1, Math.min(30, line)); let i = 0; while (i < PTS.length - 2 && PTS[i + 1][0] <= l) i++; const [a, p] = PTS[i], [b, q] = PTS[i + 1], t = (l - a) / (b - a), out = {} as Climb;
  for (const k of Object.keys(p) as (keyof Climb)[]) out[k] = (p[k] + (q[k] - p[k]) * t) * (WALL[l]?.[k] ?? 1); if (plain) { out.hp = 1; out.dmg = 1 + (out.dmg - 1) * 0.3; out.crowd = 1 + (out.crowd - 1) * 0.4; out.odd = 1 + (out.odd - 1) * 0.4; out.mend = 1; } return out;
}
