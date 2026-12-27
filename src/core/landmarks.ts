/** Landmarks: six long projects that rebuild the terminus. They take what a strong player has too much of, bronze, boss cores and marks, and give small comforts, looks and titles. Never Power by themselves. */
import type { Save } from "./meta";

export type LandId = "clock" | "trams" | "wall" | "lamp" | "garden" | "market";
export const LAND_MAX = 8;
/** The first line at which the yard has room for them. Before that a player needs every core for gear. */
export const LAND_LINE = 5;
export interface LandCost { bronze: number; cores: number; marks: number }
export interface Landmark {
  id: LandId; name: string; line: string; pic: string; title: string; titleName: string; base: LandCost;
  /** what every stage adds, in words */ each: string;
  /** stages that give something bigger */ big: Record<number, string>;
  /** what new thing stands in the yard at each stage */ built: string[];
}
export const LANDMARKS: Landmark[] = [
  { id: "clock", name: "The Great Clock", line: "Stopped the night the bells did", pic: "room_belltower", title: "land_clock", titleName: "Timekeeper", base: { bronze: 230, cores: 6, marks: 0 }, each: "Contracts pay 10% more marks and bronze", big: { 5: "A fourth contract", 8: "A fifth contract" },
    built: ["A stone footing", "The clock tower", "Dials on two sides", "A copper roof", "Lit clock faces", "Lamps at its foot", "The hour bell", "Lights to the top"] },
  { id: "trams", name: "The Tram Fleet", line: "Four in the shed, none that run", pic: "tab_ride", title: "land_trams", titleName: "Fleet Master", base: { bronze: 190, cores: 0, marks: 125 }, each: "Heal 1% more between stops", big: { 4: "One more route card swap" },
    built: ["A cleared siding", "A freight wagon", "A signal", "The first tram back", "A lit platform", "A snow plow", "A second tram", "Lights along the fleet"] },
  { id: "wall", name: "The Memorial Wall", line: "A name for everyone who never came home", pic: "room_trophies", title: "land_wall", titleName: "Name Keeper", base: { bronze: 0, cores: 4, marks: 270 }, each: "1% more experience", big: { 5: "Room for one more helper" },
    built: ["The first stone", "A full wall of names", "Candles", "Planters", "A statue", "Lamps", "Banners", "A light that stays on"] },
  { id: "lamp", name: "The Lighthouse Lamp", line: "Bring the light in from the harbor", pic: "mode_night", title: "land_lamp", titleName: "Lamp Warden", base: { bronze: 85, cores: 8, marks: 0 }, each: "Better finds in caches", big: { 3: "One more route card swap" },
    built: ["A round base", "The first floor", "The second floor", "The gallery", "The lantern room", "The lamp itself", "Two beams", "Beams across the yard"] },
  { id: "garden", name: "The Bell Garden", line: "Every bell you save hangs here", pic: "hand", title: "land_garden", titleName: "Bell Gardener", base: { bronze: 170, cores: 0, marks: 105 }, each: "Bells are heard 1% further", big: { 5: "One more free reroll for finds" },
    built: ["A cleared lawn", "Three small bells", "Flower beds", "Six small bells", "Lamp strings", "The harbor bell", "Hedges and benches", "The cathedral bell"] },
  { id: "market", name: "The Night Market", line: "Somebody has to sell soup", pic: "room_kitchen", title: "land_market", titleName: "Night Trader", base: { bronze: 65, cores: 0, marks: 230 }, each: "Healing works 1% better", big: { 2: "One more gadget use each zone", 6: "One more gadget use each zone" },
    built: ["The first stall", "A second stall", "Tables", "A soup kiosk", "Lamp strings", "A trader's cart", "A third stall", "Colored lights"] },
];
export const LAND: Record<LandId, Landmark> = Object.fromEntries(LANDMARKS.map((l) => [l.id, l])) as Record<LandId, Landmark>;
export const LAND_IDS = LANDMARKS.map((l) => l.id);
export type Land = Record<LandId, number>;
export const newLand = (): Land => ({ clock: 0, trams: 0, wall: 0, lamp: 0, garden: 0, market: 0 });
export function readLand(v: unknown): Land { const l = newLand(); if (v && typeof v === "object") for (const id of LAND_IDS) { const n = (v as Record<string, unknown>)[id]; if (typeof n === "number" && n > 0) l[id] = Math.min(LAND_MAX, Math.floor(n)); } return l; }

const GROW = 1.9;
/** two figures that matter, so prices read well */
const neat = (n: number) => { if (n < 20) return Math.round(n); const k = 10 ** (Math.floor(Math.log10(n)) - 1); return Math.round(n / k) * k; };
export function landCost(id: LandId, stage: number): LandCost { let k = 1; for (let i = 1; i < stage; i++) k *= GROW; const b = LAND[id].base; return { bronze: neat(b.bronze * k), cores: neat(b.cores * k), marks: neat(b.marks * k) }; }
export const landAt = (s: Save, id: LandId): number => s.land?.[id] ?? 0;
/** "" or why it can't be built. */
export function buildLand(s: Save, id: LandId): string {
  if (!LAND_IDS.includes(id)) return "No such landmark"; if (s.lineOpen < LAND_LINE) return `Opens at line ${LAND_LINE}`;
  const at = landAt(s, id), c = landCost(id, at + 1); if (at >= LAND_MAX) return "Finished";
  for (const [k, w] of [["bronze", "bronze"], ["cores", "boss cores"], ["marks", "marks"]] as const) if (s[k] < c[k]) return `Needs ${c[k] - s[k]} more ${w}`;
  s.bronze -= c.bronze; s.cores -= c.cores; s.marks -= c.marks; s.land = { ...newLand(), ...s.land, [id]: at + 1 };
  if (at + 1 === LAND_MAX) { const t = `title:${LAND[id].title}`; if (!s.cosmetics.owned.includes(t)) s.cosmetics.owned.push(t); if (!s.cosmetics.title) s.cosmetics.title = LAND[id].title; }
  return "";
}
// what they add. meta.ts asks here
export const landSwaps = (s: Save) => (landAt(s, "trams") >= 4 ? 1 : 0) + (landAt(s, "lamp") >= 3 ? 1 : 0);
export const landRerolls = (s: Save) => (landAt(s, "garden") >= 5 ? 1 : 0);
export const landHelpers = (s: Save) => (landAt(s, "wall") >= 5 ? 1 : 0);
export const landGadgets = (s: Save) => (landAt(s, "market") >= 2 ? 1 : 0) + (landAt(s, "market") >= 6 ? 1 : 0);
export const contractSlots = (s: Save) => 3 + (landAt(s, "clock") >= 5 ? 1 : 0) + (landAt(s, "clock") >= 8 ? 1 : 0);
export const contractPay = (s: Save) => 1 + 0.1 * landAt(s, "clock");
/** The rim of the name plate, by stages finished in all. */
export const PLATES: { at: number; name: string }[] = [{ at: 0, name: "Tin plate" }, { at: 6, name: "Copper plate" }, { at: 14, name: "Iron plate" }, { at: 24, name: "Bronze plate" }, { at: 36, name: "Silver plate" }, { at: 48, name: "Gold plate" }];
export const landTotal = (s: Save) => LAND_IDS.reduce((n, id) => n + landAt(s, id), 0);
export function plateOf(s: Save): { tier: number; name: string; next: { at: number; name: string } | null } { const n = landTotal(s); let t = 0; while (PLATES[t + 1] && n >= PLATES[t + 1].at) t++; return { tier: t, name: PLATES[t].name, next: PLATES[t + 1] ?? null }; }
