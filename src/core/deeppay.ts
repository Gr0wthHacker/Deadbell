/** What the Deep Line pays when a ride is over. A depth finished for the first time pays what its offer said, a landmark depth its chest on top. Riding one again pays what any ride pays. */
import { DEEP_FROM, DEEP_MARKS, DEEP_TITLES, deepLuck, isLandmark, type DeepOffer, type DeepPay } from "./deep";
import { itemName, levelCap, makeDrop, SLOT_IDS, slotName, type SlotId } from "./gear";
import { rollPart, rollGun } from "./loot";
import { bellPool, bronzeAt, storeJunk, weaponPool, type Save } from "./meta";
import { buildOf, setBuild } from "./gear";
import { nameOf, PARTS, PART_IDS, type PartId } from "./parts";
import { Rng } from "./rng";
import type { Haul, Run } from "./route";

/** for the results: how deep, whether that is further than ever, and what the first time brought */
export interface DeepWon { depth: number; first: boolean; pays: DeepPay | null; chest: boolean; title?: string; plate?: string }
/** the last levels below the cap are left to the workshop */
const SPARE = 3;
/** a gun, a coat or a piece of junk comes with no more than the player could already make: levels stay under the cap of their metal */
export function payDeep(save: Save, run: Run, h: Haul): void {
  if (run.mode !== "deep") return; const depth = run.level - DEEP_FROM, pact = run.pact as DeepOffer | undefined, luck = deepLuck(depth);
  for (const q of h.items) if (q.item.lv < levelCap(q.item.tier) - SPARE) q.item.lv = Math.max(q.item.lv, Math.min(levelCap(q.item.tier) - SPARE, Math.round(q.item.lv + (levelCap(q.item.tier) - SPARE - q.item.lv) * luck)));
  if (run.over !== "cleared") return; const first = depth > save.deepest, w: DeepWon = { depth, first, pays: null, chest: false }; h.deep = w;
  if (new Rng(run.seed, "deepcore").chance(luck * 0.5)) { h.cores++; save.cores++; } // now and then the boss had one more
  if (!first) return; save.deepest = depth; h.opened.push(`Depth ${depth} reached`);
  const g = new Rng(run.seed, "deeppay"), rare = PART_IDS.filter((p) => PARTS[p].tier === "rare"), junk = (n: number) => { const js: PartId[] = Array.from({ length: n }, () => g.pick(rare)); h.junk.push(...js); h.scrap += storeJunk(save, js); }, cores = (n: number) => { h.cores += n; save.cores += n; }, marks = (n: number) => { h.marks += n; save.marks += n; }, bronze = (n: number) => { const b = Math.round(n * bronzeAt(DEEP_FROM) * 0.5); h.bronze += b; save.bronze += b; };
  if (pact) {
    const p = (w.pays = pact.pays); if (p.id === "bronze") bronze(p.n); else if (p.id === "marks") marks(p.n); else if (p.id === "core") cores(p.n); else if (p.id === "junk") junk(p.n);
    else {
      const slot: SlotId = p.id === "gun" ? "tool" : g.pick(SLOT_IDS.filter((x) => x !== "tool" && x !== "tool2")), d = makeDrop(run.seed, "deeppay", DEEP_FROM, slot, save.pity, save.nextItem++, weaponPool(save), bellPool(save), 0.6), it = d.item; save.pity = d.pity; it.lv = Math.max(it.lv, levelCap(it.tier) - SPARE - 2);
      if (p.id === "gun") { const b = rollGun(g, DEEP_FROM, new Set(), true); if (!b.parts.length) b.parts.push(rollPart(g, DEEP_FROM, "chest")); it.kind = b.a; it.found = run.level; setBuild(it, b); h.guns.push({ item: it, name: nameOf(buildOf(it)), isNew: true, better: false }); } else h.items.push({ item: it, name: itemName(it), slot: slotName(it.slot), lucky: d.lucky });
      save.items.push(it);
    }
  }
  if (isLandmark(depth)) { w.chest = true; cores(1); marks(50); junk(1); }
  if ((DEEP_MARKS as readonly number[]).includes(depth)) { const t = DEEP_TITLES[depth], own = save.cosmetics.owned, title = `title:${t.id}`, plate = `plate_${t.id}`; for (const x of [title, plate]) if (!own.includes(x)) own.push(x); if (!save.cosmetics.title) save.cosmetics.title = t.id; w.title = t.name; w.plate = plate; }
}
/** what an offer pays, in words */
export const payWords = (p: DeepPay): string => ({ bronze: `${Math.round(p.n * bronzeAt(DEEP_FROM) * 0.5)} bronze`, marks: `${p.n} marks`, gear: "A piece of gear, close to its top level", junk: `${p.n} rare pieces of junk`, gun: "A gun with junk already welded on", core: "A core" })[p.id];
