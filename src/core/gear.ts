import { BELLS, WEAPONS, type BellId, type WeaponId } from "./data";
import { ipow } from "./dmath";
import { Rng } from "./rng";

export type SlotId = "tool" | "tool2" | "bell" | "coat" | "boots" | "charm";
export const SLOTS: { id: SlotId; name: string; does: string }[] = [
  { id: "tool", name: "Tool", does: "Most of your damage" },
  { id: "tool2", name: "Second tool", does: "The rest of your damage" },
  { id: "bell", name: "Bell", does: "Bell time and hazard damage" },
  { id: "coat", name: "Coat", does: "Most of your health" },
  { id: "boots", name: "Boots", does: "Health and running speed" },
  { id: "charm", name: "Charm", does: "Critical hits" },
];
export const SLOT_IDS = SLOTS.map((s) => s.id);
export const slotName = (s: SlotId) => SLOTS.find((x) => x.id === s)!.name;

export type Tier = 0 | 1 | 2 | 3 | 4 | 5;
export const TIERS = [
  { name: "Tin", cap: 10, color: "#9aa8ab" },
  { name: "Copper", cap: 20, color: "#c9764a" },
  { name: "Iron", cap: 30, color: "#7f93a8" },
  { name: "Bronze", cap: 40, color: "#d99a4e" },
  { name: "Silver", cap: 50, color: "#cfd8dc" },
  { name: "Gold", cap: 60, color: "#f0c24b" },
] as const;

export type SetId = "bellwright" | "nightwalk" | "powderhouse" | "ironside" | "longcase" | "lamplit";
export const SETS: Record<SetId, { name: string; two: string; four: string }> = {
  bellwright: { name: "Bellwright", two: "Bells ring 10% longer", four: "Bells recharge 15% faster" },
  nightwalk: { name: "Nightwalk", two: "Run 5% faster", four: "12% more critical hits" },
  powderhouse: { name: "Powderhouse", two: "Hazards hit 15% harder", four: "Hazards hit 40% harder, two more gadget uses" },
  ironside: { name: "Ironside", two: "8% more health", four: "Take 12% less damage" },
  longcase: { name: "Longcase", two: "6% more damage", four: "Critical hits do 40% more" },
  lamplit: { name: "Lamplit", two: "Heal 15% more", four: "10% more experience, better caches" },
};
export const SET_IDS = Object.keys(SETS) as SetId[];

export interface Item {
  id: number; slot: SlotId; tier: Tier; lv: number; refine: number; set: SetId;
  /** weapon or bell this item is, for tool and bell slots */
  kind: string;
  /** scrap put in so far, used when breaking it down */
  spent: number;
}
const COAT = ["Watch coat", "Tarp coat", "Conductor's coat", "Harbor coat"];
const BOOTS = ["Yard boots", "Track boots", "Soft shoes", "Pit boots"];
const CHARM = ["Bell key", "Tram token", "Cracked lens", "Match tin"];

export function itemName(it: Item): string {
  const t = TIERS[it.tier].name;
  if (it.slot === "tool" || it.slot === "tool2") return `${t} ${WEAPONS[it.kind as WeaponId]?.name ?? "Tool"}`;
  if (it.slot === "bell") return `${t} ${BELLS[it.kind as BellId]?.name ?? "Bell"}`;
  const pool = it.slot === "coat" ? COAT : it.slot === "boots" ? BOOTS : CHARM;
  return `${t} ${pool[it.id % pool.length].toLowerCase()}`;
}

// ------------------------------------------------------------------ strength
/** The first few levels do the most: a new player should see Power jump. Climbs from 1 to 1 + size and stays there. */
export function early(n: number, size: number, left = 0.6): number { return 1 + size * (1 - ipow(left, n)); }
/** Refining never ends, but each step adds a little less than the one before. 0 to 1; about 0.4 after 25 steps. */
export function honed(n: number): number { return n / (n + 38); }
/** Damage value of a tool. A level 1 Tin tool is 1. */
export function attackValue(it: Item | null): number {
  if (!it) return 0.9;
  return early(it.lv - 1, 0.32, 0.36) * ipow(1.0172, it.lv - 1) * ipow(1.055, it.tier) * (1 + 0.6 * honed(it.refine));
}
/** Health value of a coat or boots. */
export function guardValue(it: Item | null): number {
  if (!it) return 0.97;
  return early(it.lv - 1, 0.26, 0.36) * ipow(1.00855, it.lv - 1) * ipow(1.025, it.tier) * (1 + 0.5 * honed(it.refine));
}
/** 0 to about 1 for the slots that give flat bonuses. */
export function fineValue(it: Item | null): number {
  if (!it) return 0;
  return (it.lv + it.tier * 4) / 80 + 0.16 * honed(it.refine);
}
export function setCounts(items: (Item | null)[]): Partial<Record<SetId, number>> {
  const c: Partial<Record<SetId, number>> = {};
  for (const it of items) if (it) c[it.set] = (c[it.set] ?? 0) + 1;
  return c;
}

// ------------------------------------------------------------------ costs (all fixed, all certain)
export const levelCap = (t: Tier) => TIERS[t].cap;
export function levelCost(lv: number, discount = 0): number {
  return Math.max(1, Math.round((12 + 0.38 * lv * lv * ipow(1.006, lv)) * (1 - discount)));
}
export function tierCost(t: Tier, discount = 0): { bronze: number; cores: number } {
  return { bronze: Math.round([30, 100, 240, 440, 800, 0][t] * (1 - discount)), cores: [1, 1, 2, 3, 4, 0][t] };
}
export function refineCost(n: number, discount = 0): { scrap: number; bronze: number } {
  return { scrap: Math.round((1100 + 90 * n) * (1 - discount)), bronze: Math.round((50 + 2.5 * n) * (1 - discount)) };
}
export function salvageValue(it: Item): number {
  return Math.floor(it.spent * 0.8) + 8 + it.tier * 8;
}

// ------------------------------------------------------------------ drops
export function tierOfLine(line: number): Tier {
  return line <= 5 ? 0 : line <= 10 ? 1 : line <= 16 ? 2 : line <= 22 ? 3 : line <= 28 ? 4 : 5;
}
export const PITY = 8;
/** The item a cleared stop pays. The slot was shown on the route card. pity counts stops since the last higher tier. */
export function makeDrop(seed: number, label: string, line: number, slot: SlotId, pity: number, id: number,
  weapons: readonly WeaponId[], bells: readonly BellId[]): { item: Item; pity: number; lucky: boolean } {
  const g = new Rng(seed, "drop" + label);
  const base = tierOfLine(line);
  const roll = g.chance(0.12);
  const up = base < 5 && (roll || pity + 1 >= PITY);
  const tier = (up ? base + 1 : base) as Tier;
  const lv = Math.max(1, Math.min(levelCap(tier), Math.floor(line * 0.9) - 1 + g.int(0, 2)));
  const kind = slot === "tool" || slot === "tool2" ? g.pick(weapons) : slot === "bell" ? g.pick(bells) : "";
  return { item: { id, slot, tier, lv, refine: 0, set: g.pick(SET_IDS), kind, spent: 0 }, pity: up || base === 5 ? 0 : pity + 1, lucky: up };
}
