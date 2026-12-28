/** How the lines climb. The first few are friendly; from the fourth on the Hushed keep up with guns that come home welded, and four lines are walls.
 *  Health is the smallest part of it: past the walls there are more of them, more of the awkward ones, quicker feet and harder hits. */
export interface Climb { /** health */ hp: number; /** what a hit takes */ dmg: number; /** how many come */ crowd: number; /** how many of them are not plain Drifters */ odd: number; /** speed */ quick: number; /** share of the usual healing */ mend: number; /** how much the crowd answers someone who is winning loudly, see answer() in late.ts */ nerve: number }
/** the lines that take more than one try */
export const WALLS = [8, 15, 22, 30];
export const isWall = (line: number): boolean => WALLS.includes(line);
export const PTS: [number, Climb][] = [
  [1, { hp: 1, dmg: 1.12, crowd: 1, odd: 1, quick: 1, mend: 1, nerve: 0 }],
  [3, { hp: 1.06, dmg: 1.18, crowd: 1.04, odd: 1.1, quick: 1, mend: 1, nerve: 0.3 }],
  [5, { hp: 1.25, dmg: 1.45, crowd: 1.14, odd: 1.4, quick: 1.03, mend: 0.85, nerve: 1.3 }],
  [10, { hp: 1.38, dmg: 1.68, crowd: 1.2, odd: 1.65, quick: 1.06, mend: 0.75, nerve: 1.5 }],
  [20, { hp: 1.38, dmg: 1.68, crowd: 1.2, odd: 1.85, quick: 1.09, mend: 0.7, nerve: 1.3 }],
  [30, { hp: 1.44, dmg: 1.72, crowd: 1.2, odd: 1.95, quick: 1.1, mend: 0.68, nerve: 1.1 }],
];
/** on top of the curve: what makes a wall, and what evens out lines whose own streets and crowd are harder or easier than their neighbors' */
export const WALL: Record<number, Partial<Climb>> = { 3: { hp: 0.93, dmg: 0.86 }, 5: { dmg: 1.1 }, 8: { hp: 1.55, dmg: 1.52, crowd: 1.2, nerve: 0.7 }, 9: { dmg: 1.06 }, 10: { hp: 0.96, dmg: 0.92 }, 11: { dmg: 1.12 }, 12: { hp: 0.96, dmg: 0.88 }, 13: { hp: 1.05, dmg: 1.12 }, 15: { hp: 1.35, dmg: 1.2, crowd: 1.12, nerve: 0.7 }, 18: { dmg: 1.08 }, 22: { hp: 1.42, dmg: 1.35, crowd: 1.15, nerve: 0.7 }, 24: { hp: 0.86, dmg: 0.8 }, 26: { hp: 0.95, dmg: 0.93 }, 29: { hp: 0.93, dmg: 0.87 }, 30: { hp: 1.38, dmg: 1.34, crowd: 1.2, nerve: 0.8 } };
/** plain: the same fresh guns for everyone, so nothing to keep up with */
export function climb(line: number, plain = false): Climb {
  const l = Math.max(1, Math.min(30, line)); let i = 0; while (i < PTS.length - 2 && PTS[i + 1][0] <= l) i++; const [a, p] = PTS[i], [b, q] = PTS[i + 1], t = (l - a) / (b - a), out = {} as Climb;
  for (const k of Object.keys(p) as (keyof Climb)[]) out[k] = (p[k] + (q[k] - p[k]) * t) * (WALL[l]?.[k] ?? 1); if (plain) { out.hp = 1; out.dmg = 1 + (out.dmg - 1) * 0.3; out.crowd = 1 + (out.crowd - 1) * 0.4; out.odd = 1 + (out.odd - 1) * 0.4; out.mend = 1; out.nerve *= 0.5; } return out;
}
