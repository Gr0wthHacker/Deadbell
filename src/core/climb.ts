/** How the lines climb. The first few are friendly; from the fourth on the Hushed keep up with guns that come home welded, and four lines are walls.
 *  Health is the smallest part of it: past the walls there are more of them, more of the awkward ones, quicker feet and harder hits. */
export interface Climb { /** health */ hp: number; /** what a hit takes */ dmg: number; /** how many come */ crowd: number; /** how many of them are not plain Drifters */ odd: number; /** speed */ quick: number; /** share of the usual healing */ mend: number; /** how much the crowd answers someone who is winning loudly, see answer() in late.ts */ nerve: number; /** how much of what a gun has over the usual one for the line the Hushed make up for, see mettle() here */ gear: number }
/** the lines that take more than one try */
export const WALLS = [8, 15, 22, 30];
export const isWall = (line: number): boolean => WALLS.includes(line);
export const PTS: [number, Climb][] = [
  [1, { hp: 1, dmg: 1.12, crowd: 1, odd: 1, quick: 1, mend: 1, nerve: 0, gear: 0 }],
  [3, { hp: 1.06, dmg: 1.18, crowd: 1.04, odd: 1.1, quick: 1, mend: 1, nerve: 0.3, gear: 0 }],
  [5, { hp: 1.25, dmg: 1.45, crowd: 1.14, odd: 1.4, quick: 1.03, mend: 0.85, nerve: 1.3, gear: 0.35 }],
  [10, { hp: 1.38, dmg: 1.68, crowd: 1.2, odd: 1.65, quick: 1.06, mend: 0.75, nerve: 1.5, gear: 0.45 }],
  [20, { hp: 1.38, dmg: 1.68, crowd: 1.2, odd: 1.85, quick: 1.09, mend: 0.7, nerve: 1.3, gear: 0.45 }],
  [30, { hp: 1.44, dmg: 1.72, crowd: 1.2, odd: 1.95, quick: 1.1, mend: 0.68, nerve: 1.1, gear: 0.45 }],
];
/** on top of the curve: what makes a wall, and what evens out lines whose own streets and crowd are harder or easier than their neighbors' */
export const WALL: Record<number, Partial<Climb>> = { 3: { hp: 0.93, dmg: 0.86 }, 5: { dmg: 1.06, nerve: 1.4, gear: 2.4 }, 6: { nerve: 1.2, gear: 1.6 }, 8: { hp: 1.44, dmg: 1.43, crowd: 1.15, nerve: 1.3, gear: 2.1 }, 9: { dmg: 1.06 }, 10: { hp: 0.96, dmg: 0.92 }, 11: { dmg: 1.12 }, 12: { hp: 0.96, dmg: 0.9, nerve: 1.3, gear: 1.3 }, 13: { hp: 1.05, dmg: 1.12 }, 15: { hp: 1.24, dmg: 1.04, crowd: 1.1, nerve: 1.2, gear: 2.1 }, 18: { dmg: 1.02, nerve: 1.2, gear: 1.4 }, 22: { hp: 1.38, dmg: 1.3, crowd: 1.12, nerve: 1.2, gear: 1.5 }, 24: { hp: 0.86, dmg: 0.8 }, 21: { nerve: 1.15, gear: 1.3 }, 25: { nerve: 1.3, gear: 1.5, dmg: 0.95 }, 26: { hp: 0.95, dmg: 0.93, gear: 1.4 }, 29: { hp: 0.93, dmg: 0.87, nerve: 1.3, gear: 1.4 }, 30: { hp: 1.3, dmg: 1.3, crowd: 1.12, nerve: 1.3, gear: 2.4 } };
/** what the better gun in hand is worth on most rides that get to a line, see might() */
const usual = (line: number): number => Math.log(54 * (1.5 + 0.05 * Math.min(8, Math.max(0, line - 4))));
/** The dead by a line have met good guns before. best: might() of the better gun in hand. What it has over the usual one is made up for in part, more of it at a wall, never all */
export function mettle(line: number, best: number, gear: number): { hp: number; dmg: number } { const over = Math.min(1.1, Math.max(0, best - usual(line))) * gear; return { hp: Math.exp(over), dmg: Math.exp(over * 0.7) }; }
/** A crew makes the street easier, so the dead push back a little for the second and the third one along: less than those two are worth, so that company never costs you. The first one along is free, and the third adds little to it, for it is often someone who does not fight. At a wall they only last longer: a harder hit there ate up all that the company was worth. */
/** share of health and of harm on top for the second, the same at a wall, and how much of that the third brings again */
export const CREWED = { hp: 0.03, dmg: 0.02, wallHp: 0.032, wallDmg: 0, third: 0.2 };
export function crewed(line: number, n: number): { hp: number; dmg: number } { const more = (n < 2 ? 0 : n < 3 ? 1 : 1 + CREWED.third) * clampLine(line), w = isWall(line); return { hp: 1 + more * (w ? CREWED.wallHp : CREWED.hp), dmg: 1 + more * (w ? CREWED.wallDmg : CREWED.dmg) }; }
const clampLine = (line: number) => Math.max(0, Math.min(1, (line - 2) / 6));
/** plain: the same fresh guns for everyone, so nothing to keep up with */
export function climb(line: number, plain = false): Climb {
  const l = Math.max(1, Math.min(30, line)); let i = 0; while (i < PTS.length - 2 && PTS[i + 1][0] <= l) i++; const [a, p] = PTS[i], [b, q] = PTS[i + 1], t = (l - a) / (b - a), out = {} as Climb;
  for (const k of Object.keys(p) as (keyof Climb)[]) out[k] = (p[k] + (q[k] - p[k]) * t) * (WALL[l]?.[k] ?? 1); if (plain) { out.hp = 1; out.dmg = 1 + (out.dmg - 1) * 0.3; out.crowd = 1 + (out.crowd - 1) * 0.4; out.odd = 1 + (out.odd - 1) * 0.4; out.mend = 1; out.nerve *= 0.5; out.gear = 0; } return out;
}
