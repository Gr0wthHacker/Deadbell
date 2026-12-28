/** The scrap shop: six things a day for scrap earned on rides. You always see what you buy, nothing here costs real money, and nothing sold here comes back as more scrap.
 *  The stock is worked out from the day, the save and what the player had when the shop opened that day, so the phone and the server always agree and it stays the same all day. */
import { FLAT_STATS, type Stats } from "./contract";
import { itemName, levelCap, levelCost, SET_IDS, SLOT_IDS, tierCost, tierOfLine, type Item, type SlotId, type Tier } from "./gear";
import { bellPool, bronzeAt, item, weaponPool, yieldAt, type Save } from "./meta";
import { Rng, hashStr } from "./rng";

// ------------------------------------------------------------------ supplies: packed for one line ride, then gone
export type SupplyId = "satchel" | "ticket" | "meal" | "bandages" | "oil" | "soles";
/** The parts of a run a supply may touch. */
interface Kitted { stats: Stats; heal: number; rerolls: number }
/** cost is a share of what one good line ride pays in scrap. */
export interface Supply { id: SupplyId; name: string; line: string; pic: string; cost: number; use: (r: Kitted) => void }
export const SUPPLIES: Supply[] = [
  { id: "satchel", name: "Deep pockets", line: "One more use of your gadget at every stop", pic: "find_spares", cost: 0.3, use: (r) => { r.stats.gadget += 1; } },
  { id: "ticket", name: "Second ticket", line: "One more reroll when you choose a find", pic: "mode_single", cost: 0.2, use: (r) => { r.rerolls += 1; } },
  { id: "meal", name: "Hot meal", line: "10% more health", pic: "room_kitchen", cost: 0.3, use: (r) => { r.stats.hp *= 1.1; } },
  { id: "bandages", name: "Clean bandages", line: "Heal 10% more between stops", pic: "medkit", cost: 0.25, use: (r) => { r.heal += 0.1; } },
  { id: "oil", name: "Bell oil", line: "Your bell is ready 8% sooner", pic: "find_oiled", cost: 0.25, use: (r) => { r.stats.bellCd *= 0.92; } },
  { id: "soles", name: "New soles", line: "Run 4% faster", pic: "find_softsoles", cost: 0.2, use: (r) => { r.stats.run *= 1.04; } },
];
export const SUPPLY = Object.fromEntries(SUPPLIES.map((x) => [x.id, x])) as Record<SupplyId, Supply>;
/** Packs supplies into a run that is about to start. Power stays as it was, so pay does too. route.ts calls this for line rides only: contests and boards never see a supply. */
export function packRun(run: Kitted & { pack?: SupplyId[] }, kit: readonly SupplyId[]): void { if (!kit.length) return; run.stats = { ...FLAT_STATS, ...run.stats }; for (const id of kit) SUPPLY[id]?.use(run); run.pack = [...kit]; }

// ------------------------------------------------------------------ what a save keeps
export interface ShopState {
  /** the UTC day this stock is for, and how often it was swapped that day */ day: string; turn: number;
  /** the player as the shop first saw them that day. A new line or building changes tomorrow's stock, not today's */ line: number; workshop: number; foundry: number; weak: SlotId;
  /** places in the stock already sold */ sold: number[];
  /** supplies waiting for the next line ride */ kit: SupplyId[];
}
export const newShop = (): ShopState => ({ day: "", turn: 0, line: 1, workshop: 0, foundry: 0, weak: "charm", sold: [], kit: [] });
export function readShop(v: unknown): ShopState {
  const o = (v && typeof v === "object" ? v : {}) as Record<string, unknown>, out = newShop(), int = (x: unknown, lo: number, hi: number) => (typeof x === "number" && x >= lo ? Math.min(hi, Math.floor(x)) : lo);
  if (Array.isArray(o.kit)) out.kit = SUPPLIES.map((x) => x.id).filter((id) => (o.kit as unknown[]).includes(id));
  if (typeof o.day !== "string" || !/^\d{4}-\d\d-\d\d$/.test(o.day) || !SLOT_IDS.includes(o.weak as SlotId)) return out;
  return { ...out, day: o.day, turn: int(o.turn, 0, RESTOCKS), line: int(o.line, 1, 30), workshop: int(o.workshop, 0, 10), foundry: int(o.foundry, 0, 10), weak: o.weak as SlotId, sold: Array.isArray(o.sold) ? [...new Set(o.sold.filter((i) => Number.isInteger(i) && i >= 0 && i < 6) as number[])] : [] };
}

// ------------------------------------------------------------------ prices
export const RESTOCKS = 1;
export interface Price { scrap: number; bronze: number }
/** Scrap from one good line ride: about 40 a stop on line 1. Every price is a share of this, so the shop costs the same in rides on every line. */
export const rideScrap = (line: number) => 160 * yieldAt(Math.min(30, line));
/** What an ordinary line ride brings home in all, contracts and rides cut short counted in. Measured with tools/scrap.ts, to say how many rides something is away. */
export const ridePay = (line: number) => 350 * yieldAt(line);
const five = (n: number) => Math.max(5, Math.round(n / 5) * 5);
/** Levels a little above what the line drops. */
const shopLevel = (line: number) => (line <= 12 ? line + 2 : Math.floor(14 + (line - 12) * 0.75));
/** The item itself, plus most of what its levels would have cost on a dropped one. Always more than leveling the drop. A tier above the line takes bronze too. */
export function gearPrice(it: Item, line: number): Price {
  const base = tierOfLine(line), up = it.tier > base; let c = 0.4 * rideScrap(line);
  for (let l = Math.max(1, Math.floor(line * 0.9) - 1); l < it.lv; l++) c += 0.7 * levelCost(l);
  return { scrap: five(c * (up ? 1.3 : 1)), bronze: up ? five(tierCost(base).bronze * 0.6) : 0 };
}

// ------------------------------------------------------------------ the stock
export type Good = { price: Price } & ({ kind: "gear"; item: Item } | { kind: "supply"; id: SupplyId } | { kind: "trade"; gives: "bronze" | "meds"; amount: number });
/** The slot that needs something most: an empty one first, then the lowest. */
function weakest(s: Save): SlotId { const at = (x: SlotId) => { const i = item(s, x); return i ? i.tier * 4 + i.lv : -1; }; return [...SLOT_IDS].sort((a, b) => at(a) - at(b))[0]; }
const open = (s: Save, day: string, turn: number): ShopState => ({ day, turn, line: Math.max(1, Math.min(30, s.lineOpen)), workshop: s.depot.workshop, foundry: s.depot.foundry, weak: weakest(s), sold: [], kit: s.shop.kit });
/** The shop as it stands on a day: the one in the save, or a new one that is not in the save yet. */
export const shopOn = (s: Save, day: string): ShopState => (s.shop.day === day ? s.shop : open(s, day, 0));
/** The six things on the shelves: two pieces of gear, two supplies, two trades. */
export function stockOf(s: Save, st: ShopState): Good[] {
  const whole = new Rng(hashStr(`${s.id}|shop|${st.day}`), "day"), others = whole.shuffle([...SLOT_IDS]), packs = whole.shuffle(SUPPLIES.map((x) => x.id)); // a restock brings the next ones of the same shuffle, so nothing repeats
  const g = new Rng(hashStr(`${s.id}|shop|${st.day}|${st.turn}`), "stock"), at = { depot: { workshop: st.workshop, foundry: st.foundry } } as Save, base = tierOfLine(st.line), ride = rideScrap(st.line);
  let first: string = ""; const gear = (slot: SlotId, chance: number): Good => {
    const tier = (base < 4 && g.chance(chance) ? base + 1 : base) as Tier, kind = slot === "tool" || slot === "tool2" ? g.pick(weaponPool(at)) : slot === "bell" ? g.pick(bellPool(at)) : "";
    const it: Item = { id: g.int(0, 3), slot, tier, lv: Math.max(1, Math.min(levelCap(tier), shopLevel(st.line) + g.int(-1, 1))), refine: 0, set: g.pick(SET_IDS.filter((x) => x !== first)), kind, spent: 0 }; first = it.set;
    return { kind: "gear", item: it, price: gearPrice(it, st.line) };
  };
  const supply = (id: SupplyId): Good => ({ kind: "supply", id, price: { scrap: five(ride * SUPPLY[id].cost), bronze: 0 } });
  return [gear(st.weak, 0.5), gear(others.filter((x) => x !== st.weak)[st.turn], 0.25), supply(packs[st.turn * 2]), supply(packs[st.turn * 2 + 1]),
    { kind: "trade", gives: "bronze", amount: Math.round(12 * bronzeAt(st.line)), price: { scrap: five(ride * 0.35), bronze: 0 } },
    { kind: "trade", gives: "meds", amount: Math.round(6 + 0.3 * st.line), price: { scrap: five(ride * 0.35), bronze: 0 } }];
}
/** Names one thing in one day's stock. A phone sends this, so a stock that changed at midnight is noticed and never sells something else. */
export const refOf = (st: ShopState, i: number) => `${st.day}.${st.turn}.${i}`;
export const goodName = (g: Good) => (g.kind === "gear" ? itemName(g.item) : g.kind === "supply" ? SUPPLY[g.id].name : `${g.amount} ${g.gives === "meds" ? "medicine" : "bronze"}`);

// ------------------------------------------------------------------ changes. day always comes from the clock of whoever keeps the record
const MOVED = "New stock has come in. Take another look";
export function openShop(s: Save, day: string): string { s.shop = shopOn(s, day); return ""; }
export function buyGood(s: Save, ref: string, day: string): string {
  const st = shopOn(s, day), i = Number(ref.split(".")[2]), g = stockOf(s, st)[i];
  if (!g || ref !== refOf(st, i)) return MOVED;
  if (st.sold.includes(i)) return "Sold. New stock comes tomorrow";
  if (g.kind === "supply" && st.kit.includes(g.id)) return "Already packed for your next ride";
  if (s.scrap < g.price.scrap) return `Needs ${g.price.scrap - s.scrap} more scrap`;
  if (s.bronze < g.price.bronze) return `Needs ${g.price.bronze - s.bronze} more bronze`;
  s.scrap -= g.price.scrap; s.bronze -= g.price.bronze;
  s.shop = { ...st, sold: [...st.sold, i], kit: g.kind === "supply" ? [...st.kit, g.id] : st.kit };
  if (g.kind === "trade") s[g.gives] += g.amount;
  if (g.kind === "gear") { let id = s.nextItem; while (id % 4 !== g.item.id) id++; /* the number picks the name of a coat, so it keeps the one on the shelf */ s.items.push({ ...g.item, id }); s.nextItem = id + 1; }
  return "";
}
/** Swaps everything on the shelves, sold or not. ref is the stock the player was looking at. */
export function restock(s: Save, ref: string, day: string): string {
  const st = shopOn(s, day); if (ref !== `${st.day}.${st.turn}`) return MOVED;
  if (st.turn >= RESTOCKS) return "One restock a day. New stock comes tomorrow";
  s.shop = open(s, day, st.turn + 1); return "";
}
