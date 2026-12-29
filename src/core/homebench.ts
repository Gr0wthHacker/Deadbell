/** The bench at home: weld junk or a second gun onto a gun that is yours, take junk off again, and clear out the guns that are worse than yours.
 *  The sums are those of the bench in the street, see parts.ts. Everything here changes a save, so it goes through applyChange. */
import { might, verdict, type Verdict } from "./compare";
import { attackValue, buildOf, isTool, itemName, levelCap, levelCost, SET_IDS, setBuild, tierOfLine, type Item, type SlotId } from "./gear";
import { item, JUNK_ROOM, NO_HALL, power, storeJunk, weaponPool, type HallBonus, type Save } from "./meta";
import { AT, gunOf, HYBRID, JUNK_SCRAP, merge, newKit, pairId, PARTS, slotsOf, tryWeld, type Build, type PartId } from "./parts";
import { type Odds, oddsOf, PRESS, pull, rankOf, streetPool } from "./press";
import { hashStr, Rng } from "./rng";

/** A thing on the bench: an item's number, or a piece in the junk box by its place. */
export type OnBench = number | { part: number };
export interface HomeWeld { ok: boolean; why: string; name: string; line: string; /** next to the gun as it is now */ verdict: Verdict | null; /** Power gained, when the gun is in hand */ gain: number; hybrid?: string; recipe?: string; /** junk the new gun has no place for: it goes back in the box */ back?: PartId[] }
const no = (why: string): HomeWeld => ({ ok: false, why, name: "", line: "", verdict: null, gain: 0 });
export const guns = (s: Save): Item[] => s.items.filter(isTool);
const gunBy = (s: Save, id: number) => s.items.find((i) => i.id === id && isTool(i)) ?? null;
const held = (s: Save, it: Item) => s.equipped.tool === it.id || s.equipped.tool2 === it.id;

/** The gun two of yours would make. The first keeps its number and its set, and the better of both levels, tiers and refining. */
function joined(a: Item, b: Item): Item {
  const hi = b.tier > a.tier ? b : a, lo = hi === a ? b : a, it: Item = { ...a, tier: hi.tier, lv: Math.max(hi.lv, Math.min(lo.lv, levelCap(hi.tier))), refine: Math.max(a.refine, b.refine), spent: a.spent + b.spent }; if (!(a.made && b.made)) delete it.made;
  setBuild(it, merge(buildOf(a), buildOf(b))); return it;
}
/** What joining two things would make. x is a gun, y another gun or a piece of junk; the other way round works too. Changes nothing. */
export function canWeldHome(s: Save, x: OnBench, y: OnBench, hall: HallBonus = NO_HALL): HomeWeld {
  if (typeof x !== "number") { if (typeof y !== "number") return no("Junk needs a gun"); [x, y] = [y, x]; }
  const a = gunBy(s, x); if (!a) return no("That gun is gone"); const was = buildOf(a), k = newKit([]); let it: Item, w: ReturnType<typeof tryWeld>;
  k.builds = [was];
  if (typeof y === "number") {
    const b = gunBy(s, y); if (!b) return no("That gun is gone"); if (a === b) return no("Pick two things");
    k.builds.push(buildOf(b)); w = tryWeld(k, "hand", null, 0, 1); if (!w.ok) return no(w.why); it = joined(a, b);
  } else {
    const p = s.junk[y.part]; if (!p) return no("Nothing there"); k.parts = [p]; w = tryWeld(k, "hand", null, AT.hand, AT.part); if (!w.ok) return no(w.why); it = { ...a }; setBuild(it, { ...was, parts: [...was.parts, p] });
  }
  const c: Save = { ...s, items: s.items.filter((i) => i.id !== y).map((i) => (i.id === x ? it : i)), equipped: { ...s.equipped } }; for (const h of ["tool", "tool2"] as SlotId[]) if (c.equipped[h] === y) c.equipped[h] = null;
  return { ok: true, why: "", name: itemName(it), line: w.line, verdict: verdict(gunOf(buildOf(it)), gunOf(was)), gain: held(s, a) ? power(c, hall) - power(s, hall) : 0, ...(w.hybrid ? { hybrid: w.hybrid } : {}), ...(w.recipe ? { recipe: w.recipe } : {}), ...(w.back?.length ? { back: w.back } : {}) };
}
/** Joins two things for good. A second gun is used up, and what it was welded with goes along as far as it fits. */
export function weldHome(s: Save, x: OnBench, y: OnBench): string {
  const w = canWeldHome(s, x, y); if (!w.ok) return w.why; if (typeof x !== "number") [x, y] = [y, x]; const a = gunBy(s, x as number)!; if (w.hybrid) s.book.weld[w.hybrid] = (s.book.weld[w.hybrid] ?? 0) + 1; // the field book counts a pair made here like one made on a ride
  if (typeof y === "number") {
    const b = gunBy(s, y)!, all = [...buildOf(a).parts, ...buildOf(b).parts]; Object.assign(a, joined(a, b)); const over = all.slice(buildOf(a).parts.length); s.items = s.items.filter((i) => i !== b); storeJunk(s, over);
    if (s.equipped[b.slot] === b.id) { if (held(s, a)) s.equipped[b.slot] = null; else { a.slot = b.slot; s.equipped[b.slot] = a.id; } }
  } else { const p = s.junk.splice(y.part, 1)[0], b = buildOf(a); b.parts.push(p); setBuild(a, b); }
  return "";
}
/** scrap to take one piece of junk off again */
export const pryCost = (it: Item) => 10 + it.tier * 5;
/** The piece in the box that is missed least: the plainest, and of those one there are most of. */
export function leastJunk(s: Save): number { const rank = { plain: 0, good: 1, rare: 2 }, n = (p: PartId) => s.junk.filter((q) => q === p).length; let at = 0; for (let i = 1; i < s.junk.length; i++) { const a = s.junk[i], b = s.junk[at], d = rank[PARTS[a].tier] - rank[PARTS[b].tier]; if (d < 0 || (!d && n(a) > n(b))) at = i; } return at; }
/** Why a piece can't come off now, or "". A full box is no reason: the piece missed least makes room. */
export const whyNoPry = (s: Save, it: Item): string => (s.scrap < pryCost(it) ? `Needs ${pryCost(it) - s.scrap} more scrap` : "");
/** Takes a piece of junk off a gun and puts it back in the box. With the box full, the piece missed least is sold first. Two guns in one stay that way. */
export function pry(s: Save, id: number, at: number): string {
  const it = gunBy(s, id); if (!it) return "That gun is gone"; const b = buildOf(it); if (!b.parts[at]) return "Nothing there";
  const no = whyNoPry(s, it); if (no) return no; if (s.junk.length >= JUNK_ROOM) sellJunk(s, leastJunk(s));
  s.scrap -= pryCost(it); s.junk.push(b.parts.splice(at, 1)[0]); setBuild(it, b); return "";
}
/** Sells one piece from the box. */
export function sellJunk(s: Save, at: number): string { if (!s.junk[at]) return "Nothing there"; s.junk.splice(at, 1); s.scrap += JUNK_SCRAP; return ""; }

/** Guns at home that one of the two in hand beats in every way that counts: no stronger on the bench, no higher level or tier. */
export function worseGuns(s: Save): Item[] {
  const mine = (["tool", "tool2"] as SlotId[]).map((x) => item(s, x)).filter((i): i is Item => !!i);
  return guns(s).filter((i) => !held(s, i) && mine.some((h) => i.tier <= h.tier && attackValue(i) <= attackValue(h) && ["Worse", "About even"].includes(verdict(gunOf(buildOf(i)), gunOf(buildOf(h))).word)));
}
/** What a gun is worth all told, for sorting: levels, tier and what the gun itself does. */
export const gunWorth = (i: Item) => Math.log(attackValue(i)) + might(gunOf(buildOf(i)));

/** Things the bench could do now: weld a piece that has come in, try a gun that has come in, raise a gun in hand. */
function offers(s: Save, hall: HallBonus): string[] {
  const out: string[] = [], room = guns(s).some((i) => buildOf(i).parts.length < slotsOf(buildOf(i))), n: Partial<Record<PartId, number>> = {};
  if (room) for (const p of s.junk) { n[p] = (n[p] ?? 0) + 1; out.push(`j${p}${n[p]}`); }
  const plainGuns = guns(s).filter((i) => !i.weld?.b); for (const i of guns(s)) if (i.found && !held(s, i) && (!i.weld?.b ? plainGuns.length > 1 : true)) out.push(`g${i.id}`);
  for (const h of ["tool", "tool2"] as SlotId[]) { const i = item(s, h); if (i && i.lv < levelCap(i.tier) && s.scrap >= levelCost(i.lv, hall.discount)) out.push(`u${i.id}`); }
  return out;
}
/** How many things can be welded or upgraded now that could not when the bench was last seen. For the badge on the way in. */
export function benchNews(s: Save, hall: HallBonus = NO_HALL): number { return offers(s, hall).filter((k) => !s.bench.includes(k)).length; }
export function benchSeen(s: Save, hall: HallBonus = NO_HALL): string { s.bench = offers(s, hall).slice(0, 400); return ""; }

/** "part:3" is the fourth piece in the junk box, for changes that travel as text. */
export function onBench(v: number | string | undefined): OnBench { const m = /^part:(\d+)$/.exec(String(v)); return m ? { part: Number(m[1]) } : Math.floor(Number(v)); }
/** What a pair of guns is called, or "" when there is no such pair. */
export const pairName = (a: Build, b: Build) => HYBRID[pairId(a.a, b.a)]?.name ?? "";
export { PARTS };

// ------------------------------------------------------------------ the junk press at home
const owned = (s: Save) => new Set(guns(s).flatMap((i) => { const b = buildOf(i); return b.b ? [b.a, b.b] : [b.a]; }));
/** the levels a gun made now can have: a little below the guns in hand, closer with better junk */
export function pressLevels(s: Save, parts: readonly PartId[]): [number, number] {
  const mine = [item(s, "tool"), item(s, "tool2")].filter((i): i is Item => !!i), own = mine.length ? Math.floor(mine.reduce((n, i) => n + i.lv, 0) / mine.length) : 1, up = Math.floor(parts.reduce((n, p) => n + rankOf(p), 0) / 2), cap = levelCap(tierOfLine(Math.min(30, s.lineOpen))), f = (n: number) => Math.max(1, Math.min(cap, own, n));
  return [f(own - 3 + up), f(own - 1 + up)];
}
export const homeOdds = (s: Save, parts: readonly PartId[]): Odds => { const have = owned(s); return oddsOf(parts, streetPool(Math.min(30, s.lineOpen), [...weaponPool(s), ...have]), have); };
/** The places in the box that are missed least: plain before rare, and of those what there is most of. */
export function spare(s: Save, not: readonly number[] = [], n = PRESS - not.length): number[] {
  const left = s.junk.map((p, i) => ({ p, i })).filter((q) => !not.includes(q.i)), out: number[] = [];
  while (out.length < n && left.length) { const many = (p: PartId) => left.filter((q) => q.p === p).length; let at = 0; for (let k = 1; k < left.length; k++) { const a = left[k].p, b = left[at].p, d = rankOf(a) - rankOf(b); if (d < 0 || (!d && many(a) > many(b))) at = k; } out.push(left.splice(at, 1)[0].i); }
  return out;
}
/** Five pieces from the box become a gun that is yours. at: their places. The same save and the same junk always give the same gun, so asking twice changes nothing. */
export function pressGun(s: Save, at: readonly number[]): string {
  const set = [...new Set(at)]; if (set.length !== PRESS || set.some((i) => !Number.isInteger(i) || !s.junk[i])) return `It takes ${PRESS} pieces of junk`;
  const parts = set.sort((a, b) => a - b).map((i) => s.junk[i]), g = new Rng(hashStr(s.id), `press${s.nextItem}|${parts.join()}`), got = pull(g, homeOdds(s, parts)), [lo, hi] = pressLevels(s, parts);
  const it: Item = { id: s.nextItem++, slot: "tool", tier: tierOfLine(Math.min(30, s.lineOpen)), lv: g.int(lo, hi), refine: 0, set: g.pick(SET_IDS), kind: got.w, spent: 0, made: true };
  if (got.part) setBuild(it, { a: got.w, b: null, parts: [got.part] }); s.junk = s.junk.filter((_, i) => !set.includes(i)); s.items.push(it); return "";
}
