/** Guns that are yours, as the menus show them: the picture with its welds, the verdict with levels counted in, what is new, and the one weld worth trying. */
import { might, verdict, type Verdict } from "../../core/compare";
import { attackValue, buildOf, isTool, itemName, levelCap, levelCost, tierCost, TIERS, type Item, type SlotId } from "../../core/gear";
import { canWeldHome, guns, gunWorth, type HomeWeld, type OnBench } from "../../core/homebench";
import { item, type Save } from "../../core/meta";
import { gunOf, merge, slotsOf, type Build, type Gun } from "../../core/parts";
import { gunArt } from "../../play/bench";
import type { App } from "./app";
import { art, h } from "./dom";

export const HANDS: SlotId[] = ["tool", "tool2"];
export const inHand = (s: Save, it: Item): 0 | 1 | 2 => (s.equipped.tool === it.id ? 1 : s.equipped.tool2 === it.id ? 2 : 0);
/** any item as a picture. A gun wears what is welded to it */
export const itemArt = (it: Item, size: number): HTMLElement => (isTool(it) && it.weld ? gunArt(buildOf(it), Math.round(size * 0.86)) : art(it.kind || it.slot, size));
const kept = new Map<string, Gun>();
/** a gun of yours with its level and tier in its damage */
export function tuned(it: Item, b: Build = buildOf(it)): Gun {
  const key = `${it.tier}|${it.lv}|${it.refine}|${b.a}|${b.b ?? ""}|${b.parts.join()}`, old = kept.get(key); if (old) return old;
  const g = gunOf(b), out: Gun = { ...g, dmg: g.dmg * attackValue(it) }; if (kept.size > 500) kept.clear(); kept.set(key, out); return out;
}
export const faceOff = (a: Item, b: Item): Verdict => verdict(tuned(a), tuned(b));
/** the weaker of the two in hand, which a new gun would take the place of. Null while a hand is free */
export function weakHand(s: Save): { slot: SlotId; it: Item | null } {
  const t = HANDS.map((slot) => ({ slot, it: item(s, slot) })), free = t.find((q) => !q.it); if (free) return free; return gunWorth(t[1].it!) <= gunWorth(t[0].it!) ? t[1] : t[0];
}
/** both in hand first, then the strongest */
export const racked = (s: Save): Item[] => [...guns(s)].sort((a, b) => (inHand(s, a) || 3) - (inHand(s, b) || 3) || gunWorth(b) - gunWorth(a) || b.id - a.id);
/** its name without the tier, for narrow places */
export const untiered = (full: string): string => { const t = TIERS.find((x) => full.startsWith(`${x.name} `)); return t ? full.slice(t.name.length + 1) : full; };
export const bare = (it: Item): string => untiered(itemName(it));

export interface Idea { x: number; y: OnBench; w: HomeWeld; /** the gun it goes on, and what comes of it, without the tier */ on: string; name: string }
let memo = "", last: Idea | null = null;
/** The weld that would help most now: junk or a spare gun onto a gun in hand. Null when none makes it better. */
export function idea(s: Save): Idea | null {
  const key = JSON.stringify([s.id, s.junk, s.equipped.tool, s.equipped.tool2, guns(s)]); if (key === memo) return last; let best: Idea | null = null, most = 0.06;
  const mine = HANDS.map((q) => item(s, q)).filter((i): i is Item => !!i), spare = guns(s).filter((i) => !inHand(s, i) && !i.weld?.b).sort((a, b) => gunWorth(b) - gunWorth(a)).slice(0, 8);
  for (const a of mine) {
    const was = might(gunOf(buildOf(a))), room = buildOf(a).parts.length < slotsOf(buildOf(a));
    const at = (y: OnBench, b: Build) => { const up = might(gunOf(b)) - was; if (up <= most) return; const w = canWeldHome(s, a.id, y); if (!w.ok || w.verdict?.word === "Worse") return; most = up; best = { x: a.id, y, w, on: bare(a), name: untiered(w.name) }; };
    if (room) s.junk.forEach((p, i) => { if (s.junk.indexOf(p) === i) at({ part: i }, { ...buildOf(a), parts: [...buildOf(a).parts, p] }); });
    if (!a.weld?.b) for (const b of spare) at(b.id, together(a, b));
  }
  memo = key; return (last = best);
}
export const together = (a: Item, b: Item): Build => merge(buildOf(a), buildOf(b));

/** What raising a gun one step takes: a level, then its tier, then refining, which has its own page. */
export function raise(s: Save, it: Item, discount: number): { k: "level" | "tier" | "refine"; can: boolean; scrap: number; bronze: number; cores: number } {
  if (it.lv < levelCap(it.tier)) { const c = levelCost(it.lv, discount); return { k: "level", can: s.scrap >= c, scrap: c, bronze: 0, cores: 0 }; }
  if (it.tier < 5) { const c = tierCost(it.tier, discount); return { k: "tier", can: s.bronze >= c.bronze && s.cores >= c.cores, scrap: 0, ...c }; }
  return { k: "refine", can: true, scrap: 0, bronze: 0, cores: 0 };
}

/** The last gun that was looked at on this device, so later ones carry a mark. */
const SEEN = "deadbell.gunseen", fresh = new Set<number>(); let who = "";
export function newGuns(app: App): Set<number> {
  const s = app.save; if (who !== s.id) { fresh.clear(); who = s.id; } let top = -1; try { const [id, k] = (localStorage.getItem(SEEN) ?? "").split("|"); if (id === s.id) top = Number(k); } catch { /* no storage: nothing is new */ }
  for (const g of guns(s)) if (g.found && g.id > top && !inHand(s, g)) fresh.add(g.id); try { localStorage.setItem(SEEN, `${s.id}|${s.nextItem - 1}`); } catch { /* the same */ }
  return fresh;
}
export const looked = (id: number): void => void fresh.delete(id);
export const handTag = (k: 0 | 1 | 2): HTMLElement | null => (k ? h("mark.hb-hand", null, k === 1 ? "Hand 1" : "Hand 2") : null);
