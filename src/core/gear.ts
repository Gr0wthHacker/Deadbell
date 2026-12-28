import { BELLS, WEAPONS, type BellId, type WeaponId } from "./data";
import { ipow } from "./dmath";
import { Rng } from "./rng";
import { might } from "./compare";
import { gunOf, nameOf, placesAt, plain, type Build, type PartId } from "./parts";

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
  /** what is welded to a gun */ weld?: { b: WeaponId | null; parts: PartId[] };
  /** padded clothes: cuts blasts, costs speed */ pad?: boolean;
  /** the line it was found on, for a gun from the street */ found?: number; /** came out of the junk press: scrapped, it pays less than its junk would have */ made?: boolean;
}
export const isTool = (it: { slot: SlotId }): boolean => it.slot === "tool" || it.slot === "tool2";
/** Any gun fits either hand. The rest goes where it goes. */
export const fits = (it: { slot: SlotId }, slot: SlotId): boolean => it.slot === slot || (isTool(it) && (slot === "tool" || slot === "tool2"));
/** A gun at home as the street and the bench know it. */
export const buildOf = (it: Item): Build => ({ a: WEAPONS[it.kind as WeaponId] ? (it.kind as WeaponId) : "nailer", b: it.weld?.b ?? null, parts: [...(it.weld?.parts ?? [])], slots: placesAt(it.tier), own: it.id });
/** Puts a build back on an item. */
export function setBuild(it: Item, b: Build): void { it.kind = b.a; if (b.b || b.parts.length) it.weld = { b: b.b, parts: [...b.parts] }; else delete it.weld; }
/** How much more than the plain gun a welded one is worth in Power: a little for every weld, more for one that hits harder. 1 to 1.12. */
export function armsValue(it: Item | null): number {
  if (!it?.weld) return 1; const b = buildOf(it), n = b.parts.length + (b.b ? 1 : 0); if (!n) return 1;
  return 1 + Math.min(0.12, Math.max(0.005 * n, 0.07 * (might(gunOf(b)) - might(gunOf(plain(b.a))))));
}
const COAT = ["Watch coat", "Tarp coat", "Conductor's coat", "Harbor coat"];
const BOOTS = ["Yard boots", "Track boots", "Soft shoes", "Pit boots"];
const CHARM = ["Bell key", "Tram token", "Cracked lens", "Match tin"];

/** Padded clothes: the share of blasts, acid bursts and fire they stop, the running speed they cost, and how much louder a step gets. */
export const PAD: Partial<Record<SlotId, { blast: number; run: number; step: number }>> = { coat: { blast: 0.35, run: 0.04, step: 0.05 }, boots: { blast: 0.15, run: 0.02, step: 0.05 } };
export const PAD_MAX = 0.6;
export const canPad = (it: { slot: SlotId }): boolean => !!PAD[it.slot];
export const padCost = (it: Item): number => 90 + 60 * it.tier;
/** What both pieces together do. Nothing for none. */
export function padding(coat: Item | null, boots: Item | null): { blast: number; run: number; step: number } {
  const p = [coat, boots].flatMap((it) => (it?.pad && PAD[it.slot] ? [PAD[it.slot]!] : [])), sum = (k: "blast" | "run" | "step") => p.reduce((n, q) => n + q[k], 0);
  return { blast: Math.min(PAD_MAX, sum("blast")), run: 1 - sum("run"), step: 1 + sum("step") };
}
export function itemName(it: Item): string {
  const t = TIERS[it.tier].name;
  if (isTool(it)) return `${t} ${WEAPONS[it.kind as WeaponId] ? nameOf(buildOf(it)) : "Tool"}`;
  if (it.slot === "bell") return `${t} ${BELLS[it.kind as BellId]?.name ?? "Bell"}`;
  if (it.pad && canPad(it)) return `${t} padded ${it.slot}`;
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
  return Math.max(1, Math.round((12 + 0.38 * lv * lv * ipow(1.004, lv)) * (1 - discount)));
}
export function tierCost(t: Tier, discount = 0): { bronze: number; cores: number } {
  return { bronze: Math.round([30, 100, 240, 440, 800, 0][t] * (1 - discount)), cores: [1, 1, 2, 3, 4, 0][t] };
}
export function refineCost(n: number, discount = 0): { scrap: number; bronze: number } {
  return { scrap: Math.round((1000 + 46 * n) * (1 - discount)), bronze: Math.round((45 + n) * (1 - discount)) };
}
export function salvageValue(it: Item): number {
  return Math.floor(it.spent * 0.8) + (it.made ? 4 : 8 + it.tier * 8);
}

// ------------------------------------------------------------------ drops
export function tierOfLine(line: number): Tier {
  return line <= 5 ? 0 : line <= 10 ? 1 : line <= 16 ? 2 : line <= 22 ? 3 : line <= 28 ? 4 : 5;
}
export const PITY = 8;
/** The item a cleared stop pays. The slot was shown on the route card. pity counts stops since the last higher tier. */
export function makeDrop(seed: number, label: string, line: number, slot: SlotId, pity: number, id: number,
  weapons: readonly WeaponId[], bells: readonly BellId[], /** chance that a coat or boots come padded */ padded = 0.2): { item: Item; pity: number; lucky: boolean } {
  const g = new Rng(seed, "drop" + label);
  const base = tierOfLine(line);
  const roll = g.chance(0.12);
  const up = base < 5 && (roll || pity + 1 >= PITY);
  const tier = (up ? base + 1 : base) as Tier;
  const lv = Math.max(1, Math.min(levelCap(tier), Math.floor(line * 0.9) - 1 + g.int(0, 2)));
  const kind = slot === "tool" || slot === "tool2" ? g.pick(weapons) : slot === "bell" ? g.pick(bells) : "";
  const pad = canPad({ slot }) && new Rng(seed, "pad" + label).chance(padded);
  return { item: { id, slot, tier, lv, refine: 0, set: g.pick(SET_IDS), kind, spent: 0, ...(pad ? { pad } : {}) }, pity: up || base === 5 ? 0 : pity + 1, lucky: up };
}
