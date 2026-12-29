/** What the street hands out, line by line: how many pieces of junk and guns land in a stop, which ones, and how good. The simulation asks here, so the rates stand in one place.
 *  Rules: junk that welds is scarce and scrap is common. Strong pieces come later. A chest or a leader offers two things and you take one. About one gun a ride is worth keeping. Measured with tools/loot.ts. */
import { WEAPONS, type WeaponId } from "./data";
import { might } from "./compare";
import { gunOf, HYBRID, merge, pairId, PART_IDS, PARTS, partsAt, placesAt, plain, RECIPE, recipeId, TIER_OF, type Build, type PartId, type PartTier } from "./parts";
import { tierOfLine } from "./gear";
import type { Rng } from "./rng";

/** where a piece of junk comes from: off the ground and the crowd, out of a chest, or from a leader, a boss or the last box */
export type Source = "street" | "chest" | "lead";
export interface Plan { /** pieces lying about when you arrive */ lie: number; /** the most the street, chests and crowds give in one stop. Leaders and bosses come on top. In an endless street one more every two and a half minutes */ most: number; /** chance that a crate holds junk. The big chests always do */ crate: number; /** chance of a piece for a horde broken */ horde: number; /** the crowd owes a piece after this many */ every: number;
  /** chance of a gun lying about, in a big chest, behind a blown wall */ gunLie: number; gunChest: number; gunWall: number; /** and from each of the crowd */ gunKill: number; /** guns in one stop, a boss on top */ guns: number; /** chance that a horde has a leader, and the most of them in a stop */ lead: number; leads: number }
const up = (line: number, at1: number, at30: number) => at1 + (at30 - at1) * Math.min(1, Math.max(0, (line - 1) / 29));
export const planOf = (line: number): Plan => ({
  lie: line < 3 ? 0 : line < 10 ? 1 : 2, most: 2 + Math.floor(Math.min(35, line) / 7), crate: up(line, 0.12, 0.35), horde: up(line, 0.25, 0.6), every: Math.round(up(line, 260, 150)),
  gunLie: up(line, 0.25, 0.45), gunChest: 0.1, gunWall: 0.3, gunKill: up(line, 0.0006, 0.0014), guns: line < 12 ? 1 : 2, lead: line < 2 ? 0 : up(line, 0.18, 0.5), leads: line < 12 ? 1 : 2,
});
const WEIGHT: Record<Source, Record<PartTier, number>> = { street: { plain: 1, good: 0.45, rare: 0.1 }, chest: { plain: 1, good: 0.9, rare: 0.3 }, lead: { plain: 0.25, good: 1, rare: 0.5 } };
/** how far ahead of the line a leader's piece may be: the one way to see a rare one early */
const AHEAD = 8;
/** One piece of junk. all: every kind can come, on the equal-kit boards. not: never this one. */
export function rollPart(g: Rng, line: number, from: Source, all = false, not?: PartId): PartId {
  const w = WEIGHT[from], pool = all ? PART_IDS : from === "lead" ? PART_IDS.filter((p) => PARTS[p].at <= line + AHEAD) : partsAt(line);
  return g.weighted(pool, (p) => (p === not ? 0 : w[TIER_OF[p]] * (PARTS[p].at > line && !all ? 0.3 : 1)));
}
/** Two pieces to choose from. Now and then the second one goes with something you already carry. */
export function rollPair(g: Rng, line: number, from: Source, have: readonly PartId[], all = false): [PartId, PartId] {
  const a = rollPart(g, line, from, all), kin = g.f() < 0.35 ? PART_IDS.filter((p) => p !== a && (all || PARTS[p].at <= line) && have.some((h) => RECIPE[recipeId(h, p)])) : [];
  return [a, kin.length ? g.pick(kin) : rollPart(g, line, from, all, a)];
}

/** the line each gun starts lying about on */
export const GUN_AT: Record<WeaponId, number> = { nailer: 1, crossbow: 1, repeater: 1, scattergun: 1, arcrod: 2, sawcaster: 4, thumper: 5, burner: 6,
  tramdoor: 2, whip: 2, icebox: 7, wiregun: 8, treadle: 9, kegler: 10, harpoon: 12, hose: 13, gramophone: 15, tarpot: 17, flock: 21, spiker: 25 };
/** The most any gun that can be made on a line is worth next to the better one that went into it. Places for junk set it: two on tin for two guns in one, three later. tests/loot.test.ts tries every combination. */
export const ceilingAt = (line: number): number => (line <= 5 ? 2.9 : 4.6);
/** what a usual starting gun is worth, see might() */
const START = Math.log(54);
/** Places for junk on a gun from the street: those of the metal it will be at home, so one to line 5, two to line 10, then three. */
export const foundSlots = (line: number): number => placesAt(tierOfLine(line));
/** A gun someone left behind. mine: bodies already carried, less likely again. fine: from a leader, a boss or the last box. */
export function rollGun(g: Rng, line: number, mine: ReadonlySet<WeaponId>, fine = false, all = false): Build {
  const ids = (Object.keys(WEAPONS) as WeaponId[]).filter((w) => all || GUN_AT[w] <= line), pick = () => g.weighted(ids, (w) => (mine.has(w) ? 0.35 : 1)), slots = foundSlots(line);
  let b: Build = { ...plain(pick()), slots }; const two = (line < 3 ? 0 : 0.03 + Math.min(0.09, line * 0.005)) * (fine ? 3 : 1); if (g.f() < two) { const o = pick(); if (HYBRID[pairId(b.a, o)]) b = merge(b, { ...plain(o), slots }); }
  const junk = fine ? 0.6 : Math.min(0.45, 0.2 + line * 0.01); if (g.f() < junk) b.parts.push(rollPart(g, line, fine ? "chest" : "street", all)); if (b.parts.length && b.parts.length < slots && g.f() < 0.2) b.parts.push(rollPart(g, line, "street", all));
  const top = START + Math.log(fine ? 2.2 : 1.8) + Math.min(0.5, line * 0.02); while (b.parts.length && might(gunOf(b)) > top) b.parts.pop(); return b;
}

/** Guns grow slower than they once did, so the Hushed are softer by as much: the share of their health they have, by stop of the ride. Fitted with tools/loot.ts so that an average player at matching Power clears as many stops as before.
 *  The first stop is the softest, since nothing has been found yet, softer still on lines 2 to 4, and on line 1 it is the last one, where the first boss stands. */
const SOFT = [0.68, 0.8, 0.84, 0.82], SOFT1 = [0.9, 0.9, 0.85, 0.6];
export const softAt = (line: number, stop?: number): number => { if (stop === undefined) return 0.8; const i = Math.min(3, stop); return line < 2 ? SOFT1[i] : line < 5 && !i ? 0.58 : line < 3 ? (SOFT[i] + SOFT1[i]) / 2 : SOFT[i]; };
