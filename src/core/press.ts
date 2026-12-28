/** The junk press: a few pieces of junk go in, one gun comes out. It is always one of the plain guns, never two in one. What goes in leans the odds and is said before the lever is pulled.
 *  The street bench and the bench at home both ask here, so they give the same odds for the same junk. */
import { WEAPON_IDS, type WeaponId } from "./data";
import { GUN_AT } from "./loot";
import { TIER_OF, type PartId, type PartTier } from "./parts";
import type { Rng } from "./rng";

/** pieces of junk for one pull */
export const PRESS = 5;
/** the guns each piece leans toward */
export const KIN: Record<PartId, readonly [WeaponId, WeaponId]> = {
  saw: ["sawcaster", "nailer"], battery: ["arcrod", "treadle"], petrol: ["burner", "tarpot"], spring: ["crossbow", "tramdoor"], magnet: ["harpoon", "wiregun"], frost: ["icebox", "hose"], nails: ["nailer", "scattergun"], fireworks: ["thumper", "burner"],
  pillow: ["crossbow", "flock"], dice: ["repeater", "spiker"], mirror: ["repeater", "gramophone"], clock: ["thumper", "treadle"], chain: ["whip", "harpoon"], soap: ["hose", "kegler"], glue: ["tarpot", "icebox"], paint: ["hose", "tarpot"], honey: ["flock", "gramophone"],
  foghorn: ["gramophone", "scattergun"], scope: ["repeater", "spiker"], flywheel: ["sawcaster", "treadle"], piggy: ["kegler", "scattergun"], fangs: ["whip", "flock"], balloon: ["flock", "wiregun"], anvil: ["kegler", "thumper"], boomerang: ["sawcaster", "whip"],
  disco: ["arcrod", "gramophone"], candle: ["burner", "spiker"], vane: ["arcrod", "crossbow"], ivy: ["whip", "wiregun"], domino: ["kegler", "tramdoor"],
};
const LEAN = 2.5, NEW = 1.5, AHEAD = 0.06, AHEAD_LEAN = 0.02, STAY: Record<PartTier, number> = { plain: 0.04, good: 0.12, rare: 0.25 }, RANK: Record<PartTier, number> = { plain: 0, good: 1, rare: 2 };
export const rankOf = (p: PartId): number => RANK[TIER_OF[p]];
export interface Odds { /** the guns you can already come by, likeliest first */ guns: { w: WeaponId; p: number }[]; /** something you can't come by yet */ ahead: number; beyond: { w: WeaponId; p: number }[]; /** the best piece may stay on the gun */ stay: { part: PartId; p: number } | null }
/** pool: guns that can already turn up. have: guns you own, a little less likely. */
export function oddsOf(parts: readonly PartId[], pool: readonly WeaponId[], have: ReadonlySet<WeaponId>): Odds {
  const lean = (w: WeaponId) => parts.reduce((n, p) => n + (KIN[p].includes(w) ? 1 : 0), 0), share = (ws: readonly WeaponId[], of: number) => { const v = ws.map((w) => ({ w, p: (1 + LEAN * lean(w)) * (have.has(w) ? 1 : NEW) })), sum = v.reduce((n, q) => n + q.p, 0); return v.map((q) => ({ w: q.w, p: (q.p / sum) * of })).sort((a, b) => b.p - a.p || WEAPON_IDS.indexOf(a.w) - WEAPON_IDS.indexOf(b.w)); };
  const near = WEAPON_IDS.filter((w) => pool.includes(w)), far = WEAPON_IDS.filter((w) => !pool.includes(w)), ahead = far.length ? Math.min(0.16, AHEAD + AHEAD_LEAN * parts.filter((p) => KIN[p].some((w) => far.includes(w))).length) : 0;
  let best: PartId | null = null; for (const p of parts) if (!best || RANK[TIER_OF[p]] > RANK[TIER_OF[best]]) best = p;
  return { guns: share(near, 1 - ahead), ahead, beyond: share(far, ahead), stay: best && { part: best, p: Math.min(0.9, 0.1 + parts.reduce((n, p) => n + STAY[TIER_OF[p]], 0)) } };
}
/** Pulls the lever. Two rolls, always, whatever comes out. */
export function pull(g: Rng, o: Odds): { w: WeaponId; part: PartId | null; ahead: boolean } {
  const all = [...o.guns, ...o.beyond]; let r = g.f(), w = all[0].w; for (const q of all) { w = q.w; r -= q.p; if (r < 0) break; } const stay = g.f();
  return { w, part: o.stay && stay < o.stay.p ? o.stay.part : null, ahead: o.beyond.some((q) => q.w === w) };
}
/** guns that can turn up in the street on a line, with those the workshop has opened */
export const streetPool = (line: number, pool: readonly WeaponId[], all = false): WeaponId[] => WEAPON_IDS.filter((w) => all || GUN_AT[w] <= line || pool.includes(w));
