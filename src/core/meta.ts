/** Lasting progression: levels, gear, depot, contracts and saves. Pure functions shared by the game and the server. */
import type { Stats, ZoneConfig, ZoneResult } from "./contract";
import { GUN_AT } from "./loot";
import { FLAT_STATS } from "./contract";
import { BELL_IDS, BIOMES, FOE_IDS, FOE_LINE, GADGET_IDS, RINGERS, RINGER_IDS, RULES, RULE_IDS, WEAPONS, WEAPON_IDS, type BellId, type BiomeId, type FoeId, type GadgetId, type RingerId, type RuleId, type WeaponId } from "./data";
import { canTry, isSold, readTried, setTrial, wayTo, welcome } from "./ringers";
import { ipow } from "./dmath";
import { RULE_AT } from "./lines";
import { deepDmg, deepHp } from "./deep";
import { placeAt } from "./levels";
import { bookBonus, bookFrom, newBook, readBook, stampsHeld, takeStamps, type Book } from "./book";
import { buildLand, contractPay, contractSlots, landAt, landGadgets, landHelpers, landRerolls, landSwaps, newLand, readLand, type Land, type LandId } from "./landmarks";
import { payEarned, tidyLooks, type SeasonState, type Spend } from "./looks";
import { readMarks } from "./marks";
import { newModes, readModes, type ModeState } from "./modes";
import { RANKS } from "./ranks";
import { Rng, hashStr } from "./rng";
import { buyGood, newShop, openShop, readShop, restock, type ShopState } from "./shop";
import { HYBRID, JUNK_SCRAP, pairId, PART_IDS, GUN_PARTS, type PartId } from "./parts";
import { crewRoom, readPeople, type Person } from "./people";
import { armsValue, attackValue, early, fineValue, fits, guardValue, isTool, itemName, canPad, levelCap, levelCost, padCost, padding, refineCost, salvageValue, setCounts, SET_IDS, SLOT_IDS, slotName, tierCost, TIERS, type Item, type SlotId, type Tier } from "./gear";

export const SAVE_VERSION = 3;

/** Power of a new player with starting gear, and what line 1 asks for. Every Power number in the game hangs on this one. */
export const POWER_ONE = 1000;

// ------------------------------------------------------------------ zone levels
/** The first lines step up faster than the rest, because the first gear levels do too (see early in gear.ts). */
const HP_STEP = 1.0994, DMG_STEP = 1.0615;
/** Foe health for a line (1-30) or a Deep Line depth past 30. */
export function foeHp(level: number): number {
  const a = Math.min(level, 30), d = Math.max(0, level - 30);
  return early(a - 1, 0.32, 0.5) * ipow(HP_STEP, a - 1) * deepHp(d);
}
export function foeDmg(level: number): number {
  const a = Math.min(level, 30), d = Math.max(0, level - 30);
  return early(a - 1, 0.26, 0.5) * ipow(DMG_STEP, a - 1) * deepDmg(d);
}
export function recommendedPower(level: number): number {
  return Math.round(POWER_ONE * Math.sqrt(foeHp(level) * foeDmg(level)));
}
export type Match = "Easy" | "Even" | "Hard" | "Reckless";
export function matchup(power: number, rec: number): { word: Match; line: string } {
  const r = power / rec;
  if (r >= 1.2) return { word: "Easy", line: "You are well above this zone" };
  if (r >= 0.92) return { word: "Even", line: "A fair fight" };
  if (r >= 0.75) return { word: "Hard", line: "They hit harder than you. Lead them, don't fight them" };
  return { word: "Reckless", line: "One mistake ends the run" };
}
/** Pay for playing above or below your strength. 0.4 to 1.6. */
export function payFactor(power: number, rec: number): number {
  const r = rec / Math.max(1, power);
  const f = r >= 1 ? 1 + (r - 1) * 1.2 : 1 - (1 - r) * 0.9;
  return Math.max(0.4, Math.min(1.6, f));
}

// ------------------------------------------------------------------ levels
export const MAX_LEVEL = 60;
export function xpForLevel(lv: number): number { return Math.round(115 + 40 * lv + 9.5 * lv * lv); }
export function levelFromXp(xp: number): { lv: number; into: number; need: number } {
  let lv = 1, left = xp;
  while (lv < MAX_LEVEL) { const n = xpForLevel(lv); if (left < n) return { lv, into: left, need: n }; left -= n; lv++; }
  return { lv: MAX_LEVEL, into: 0, need: 0 };
}
export function rankFromXp(xp: number): { rank: number; into: number; need: number } {
  if (!(xp >= 0) || !isFinite(xp)) xp = 0; let rank = 1, left = xp;
  for (;;) { const n = 900 + 900 * rank; if (left < n) return { rank, into: left, need: n }; left -= n; rank++; }
}
export const MASTERY_MAX = 20;
export function masteryFrom(xp: number): { rank: number; into: number; need: number } {
  let rank = 0, left = xp;
  while (rank < MASTERY_MAX) { const n = 100 + 120 * rank; if (left < n) return { rank, into: left, need: n }; left -= n; rank++; }
  return { rank: MASTERY_MAX, into: 0, need: 0 };
}

// ------------------------------------------------------------------ depot
export type BuildingId = "workshop" | "foundry" | "infirmary" | "mast" | "greenhouse" | "bunkhouse";
export const DEPOT_MAX = 10;
export const DEPOT: { id: BuildingId; name: string; does: string; step: (lv: number) => string }[] = [
  { id: "workshop", name: "Workshop", does: "New weapons and damage", step: (l) => { const n = WEAPON_ORDER.slice(gunsAt(l - 1), gunsAt(l)).map((w) => WEAPONS[w].name); return n.length ? `${n.join(" and ")} can now turn up. 1% more damage` : "1% more damage"; } },
  { id: "foundry", name: "Bell Foundry", does: "New bells, shorter recharge", step: (l) => unlockLine(l, ["Tin Alarm", "Music Box", "Flare Bell", "Siren"], 0, "Bells recharge 1% faster") },
  { id: "infirmary", name: "Infirmary", does: "Health, and healing between stops", step: (l) => `1% more health. Heal ${healShare(l)}% between stops` },
  { id: "mast", name: "Radio Mast", does: "Know more before you ride", step: (l) => (l === 1 ? "Cards show which Hushed to expect" : l === 3 ? "A third route card" : l === 5 ? "Cards show the events ahead" : l === 7 ? "One route reroll a line" : "Better finds in caches") },
  { id: "greenhouse", name: "Greenhouse", does: "Rerolls and experience", step: (l) => (l === 2 || l === 6 ? "One more free reroll for finds" : "2% more experience") },
  { id: "bunkhouse", name: "Bunkhouse", does: "People who ride with you or help at home", step: (l) => (l === 1 ? "One helper can work at home" : l === 4 ? "A second person can ride with you. One more helper at home" : l === 7 ? "A third person can ride with you. One more helper at home" : "4% more scrap") },
];
/** in the order the street hands them out */
const WEAPON_ORDER: WeaponId[] = [...WEAPON_IDS].sort((a, b) => GUN_AT[a] - GUN_AT[b] || WEAPON_IDS.indexOf(a) - WEAPON_IDS.indexOf(b));
/** how many kinds of gun a workshop turns out: one more with each of the first two levels, then two */
const gunsAt = (workshop: number) => Math.min(WEAPON_IDS.length, 2 + workshop + Math.max(0, workshop - 2));
function unlockLine(l: number, names: string[], from: number, other: string): string {
  const n = names[from + l - 1];
  return n ? `${n} can now turn up. ${other}` : other;
}
export function healShare(infirmary: number): number { return 25 + Math.round(infirmary * 3.5); }
export interface Cost { scrap: number; bronze: number; meds: number }
export function depotCost(id: BuildingId, toLv: number): Cost {
  const k = ipow(1.42, toLv - 1);
  const m = { workshop: 1.2, foundry: 0.9, infirmary: 1, mast: 0.8, greenhouse: 0.8, bunkhouse: 0.9 }[id];
  return { scrap: Math.round(60 * k * m), bronze: Math.round(6 * k * m), meds: id === "infirmary" || id === "greenhouse" ? Math.round(5 * k * m) : 0 };
}

// ------------------------------------------------------------------ helpers from the bunkhouse
export const HELPERS: { id: string; name: string; line: string; at: number }[] = [
  { id: "tinker", name: "Bea, tinker", line: "One more gadget use each zone", at: 2 },
  { id: "medic", name: "Tomas, medic", line: "Heal 12% more", at: 8 },
  { id: "scout", name: "Ilse, scout", line: "Run 3% faster", at: 18 },
  { id: "bellman", name: "Old Fenn, bellman", line: "Bells ring 6% longer", at: 34 },
  { id: "chemist", name: "Priya, chemist", line: "Hazards hit 8% harder", at: 56 },
  { id: "guard", name: "Rook, guard", line: "Take 4% less damage", at: 85 },
];

// ------------------------------------------------------------------ save
export interface DirectorMemory { last: { biome: BiomeId; job: string; rules: RuleId[]; mix: number; time: number; layout?: string; mood?: import("./levels").MoodId }[]; seen: Record<string, number> }
export interface Contract { id: string; n: number }
export interface Cosmetics { owned: string[]; outfit: Partial<Record<RingerId, string>>; bell: string; tram: string; /** a finish for every gun */ gun?: string; title: string; trail?: string; plate?: string; /** guild hall rooms dressed */ decor?: string[]; season?: SeasonState; spend?: Spend; /** looks paid for with scrap */ scrap?: string[] }
export interface Settings { music: number; sfx: number; /** the sound of the place. As loud as the effects until it is set */ amb?: number; /** blasts and guns come down to the rest */ softLoud?: boolean; /** marks at the edge for sounds that matter. On until it is switched off */ seeSounds?: boolean; vibrate: boolean; shake: boolean; flashes: boolean; motion: boolean; /** Lord gear keeps its look but stops pulsing, sparking and arriving */ reduced: boolean; left: boolean; oneThumb: boolean; /** shooting on its own, by touch and by mouse, keys or gamepad */ autoTouch: boolean; autoKeys: boolean; buttons: number; text: number; slow: boolean; colors: "standard" | "safe"; quality: "auto" | "low" | "high"; analytics: boolean }
export interface Save {
  v: number; id: string; name: string; created: number;
  ringer: RingerId; ringerXp: Record<RingerId, number>; ringersOwned: RingerId[];
  totalXp: number; mastery: Partial<Record<WeaponId, number>>;
  gadget: GadgetId;
  items: Item[]; equipped: Record<SlotId, number | null>; nextItem: number; pity: number;
  scrap: number; bronze: number; meds: number; cores: number; marks: number;
  /** a sold Ringer to ride with once, on the next line ride, and those who have had that ride */ trial?: RingerId | null; tried?: RingerId[];
  depot: Record<BuildingId, number>; rescued: number; helpers: string[];
  /** Power ranks paid so far, see ranks.ts */ ranked: number;
  lineOpen: number; deepest: number; linesDone: Record<string, number>; /** marks of each line, see marks.ts */ lineMarks: Record<string, number>; /** kinds of Hushed seen in the street, so each is introduced once */ met: FoeId[];
  director: DirectorMemory;
  contracts: Contract[]; contractsDone: number;
  /** what was met and done, see book.ts */ book: Book; /** stages of each landmark, see landmarks.ts */ land: Land; /** today's scrap shop and what is packed for the next line ride, see shop.ts */ shop: ShopState;
  /** junk brought home, for the bench there */ junk: PartId[]; /** what the bench had to offer when last seen, see homebench.ts */ bench: string[];
  /** people brought home, who rides along, and the number the next one gets */ people: Person[]; /** who was asked to ride along, in order. Whoever is hurt sits out and keeps the place */ crew: number[]; nextPerson: number;
  /** side rides: today's count, bests, and falls in a row, see modes.ts */ modes: ModeState;
  cosmetics: Cosmetics; settings: Settings; tutorial: number; /** things explained once on the way home or at home: scrap, bronze, meds, cores, marks, depot */ told: string[];
  stats: { runs: number; zones: number; kills: number; hazard: number; takedowns: number; bestPeal: number; fullPeals: number; bestScore: number; /** the longest Long Night, in seconds */ bestNight: number };
}
export function defaultSettings(): Settings {
  return { music: 0.7, sfx: 0.9, vibrate: true, shake: true, flashes: true, motion: true, reduced: false, left: false, oneThumb: false, autoTouch: true, autoKeys: false, buttons: 1, text: 1, slow: false, colors: "standard", quality: "auto", analytics: false };
}
export function newSave(seed: number, name: string, now = 0): Save {
  const mk = (id: number, slot: SlotId, kind: string): Item => ({ id, slot, tier: 0, lv: 1, refine: 0, set: "ironside", kind, spent: 0 });
  const items = [mk(1, "tool", "nailer"), mk(2, "bell", "hand"), mk(3, "coat", ""), mk(4, "tool2", "crossbow")];
  items[0].set = "longcase"; items[1].set = "bellwright"; items[3].set = "nightwalk";
  const s: Save = {
    v: SAVE_VERSION, id: "p" + (seed >>> 0).toString(36), name, created: now,
    ringer: "mara", ringerXp: Object.fromEntries(RINGER_IDS.map((r) => [r, 0])) as Record<RingerId, number>, ringersOwned: ["mara"], trial: null, tried: [],
    totalXp: 0, mastery: {}, gadget: "firebomb",
    items, equipped: { tool: 1, tool2: 4, bell: 2, coat: 3, boots: null, charm: null }, nextItem: 5, pity: 0,
    scrap: 60, bronze: 0, meds: 0, cores: 0, marks: 0,
    depot: { workshop: 0, foundry: 0, infirmary: 0, mast: 0, greenhouse: 0, bunkhouse: 0 }, rescued: 0, helpers: [],
    ranked: 0, lineOpen: 1, deepest: 0, linesDone: {}, lineMarks: {}, met: [],
    director: { last: [], seen: {} }, contracts: [], contractsDone: 0, book: newBook(), land: newLand(), shop: newShop(),
    junk: [], bench: [], people: [], crew: [], nextPerson: 1, modes: newModes(),
    cosmetics: { owned: [], outfit: {}, bell: "", tram: "", gun: "", title: "", trail: "", plate: "", decor: [], season: { p: 0, free: [], paid: [] }, spend: { limit: 3000, list: [] }, scrap: [] }, settings: defaultSettings(), tutorial: 0, told: [],
    stats: { runs: 0, zones: 0, kills: 0, hazard: 0, takedowns: 0, bestPeal: 0, fullPeals: 0, bestScore: 0, bestNight: 0 },
  };
  fillContracts(s);
  return s;
}
/** Loads any older save. Unknown or broken data gives null, never a crash. */
export function loadSave(text: string): Save | null {
  let o: any;
  try { o = JSON.parse(text); } catch { return null; }
  if (!o || typeof o !== "object" || typeof o.v !== "number" || o.v < 1 || o.v > SAVE_VERSION || typeof o.id !== "string") return null;
  const base = newSave(hashStr(o.id), typeof o.name === "string" ? o.name : "Ringer");
  if (o.v < 2) { o.cores = o.cores ?? 0; o.pity = 0; }            // v1 had no tiers above Tin
  if (o.v < 3) { o.marks = 0; o.settings = { ...base.settings, ...o.settings }; } // v2 had no guilds
  const s: Save = { ...base, ...o, v: SAVE_VERSION };
  for (const k of ["ringerXp", "depot", "equipped", "stats", "settings", "cosmetics", "director"] as const) (s as any)[k] = { ...(base as any)[k], ...(o[k] ?? {}) };
  const num = (v: any, d = 0) => (typeof v === "number" && isFinite(v) && v >= 0 ? v : d);
  for (const k of ["scrap", "bronze", "meds", "cores", "marks", "totalXp", "rescued", "pity"] as const) s[k] = num(s[k]);
  s.lineOpen = Math.max(1, Math.min(31, Math.floor(num(s.lineOpen, 1)))); s.deepest = Math.floor(num(s.deepest));
  s.ranked = Math.min(RANKS.length, Math.floor(num(s.ranked)));
  s.items = (Array.isArray(o.items) ? o.items : base.items).filter((i: any) => i && SLOT_IDS.includes(i.slot) && i.tier >= 0 && i.tier <= 5 && i.lv >= 1 && i.lv <= 60);
  s.items = s.items.filter((i) => Number.isInteger(i.id)); for (const i of s.items) { i.tier = Math.floor(i.tier) as Tier; i.lv = Math.floor(i.lv); i.refine = num(i.refine); i.spent = num(i.spent); }
  const plain = (v: any) => (v && typeof v === "object" && !Array.isArray(v) ? v : {}), nums = (v: any, b: any = {}) => { const r: any = { ...b }; for (const [k, x] of Object.entries(plain(v))) r[k] = num(x, b[k] ?? 0); return r; };
  s.ringerXp = nums(s.ringerXp, base.ringerXp); s.stats = nums(s.stats, base.stats); s.mastery = nums(s.mastery); s.linesDone = nums(s.linesDone); s.contractsDone = num(s.contractsDone);
  s.depot = nums(s.depot, base.depot); for (const k in s.depot) s.depot[k as BuildingId] = Math.min(DEPOT_MAX, Math.floor(s.depot[k as BuildingId]));
  s.helpers = Array.isArray(s.helpers) ? s.helpers.filter((h) => HELPERS.some((x) => x.id === h)) : [];
  s.ringersOwned = RINGER_IDS.filter((r) => r === "mara" || (Array.isArray(s.ringersOwned) && s.ringersOwned.includes(r)));
  s.director = { last: (Array.isArray(s.director.last) ? s.director.last : []).filter((z) => z && Array.isArray(z.rules)).slice(-8), seen: nums(s.director.seen) };
  s.lineMarks = readMarks(o.lineMarks, s.linesDone); s.met = FOE_IDS.filter((f) => Array.isArray(o.met) && o.met.includes(f));
  s.name = typeof s.name === "string" ? s.name : "Ringer"; s.cosmetics.owned = Array.isArray(s.cosmetics.owned) ? s.cosmetics.owned : []; payEarned(s); tidyLooks(s);
  const ids = new Set(s.items.map((i) => i.id));
  for (const sl of SLOT_IDS) if (s.equipped[sl] !== null && !ids.has(s.equipped[sl]!)) s.equipped[sl] = null;
  s.nextItem = Math.max(num(s.nextItem, 1), ...s.items.map((i) => i.id + 1), 1);
  for (const i of s.items) readWeld(i); // from before guns came home: none has anything welded on
  for (const sl of ["tool", "tool2"] as SlotId[]) { const it = item(s, sl); if (it) it.slot = sl; } // a gun in hand is always filed under that hand
  s.junk = (Array.isArray(o.junk) ? o.junk : []).filter((p: any) => PART_IDS.includes(p)).slice(0, JUNK_ROOM); s.bench = (Array.isArray(o.bench) ? o.bench : []).filter((k: any) => typeof k === "string").slice(0, 400);
  s.people = readPeople(o.people); s.crew = readCrew(o, s); s.nextPerson = Math.max(1, Math.floor(num(o.nextPerson, 1)), ...s.people.map((p) => p.id + 1));
  s.modes = readModes(o.modes); welcome(s); s.ringersOwned = RINGER_IDS.filter((r) => s.ringersOwned.includes(r)); s.tried = readTried(o.tried); s.trial = RINGER_IDS.includes(o.trial) && canTry(s, o.trial) ? o.trial : null; // whoever has been earned by now is here
  s.book = o.book === undefined ? bookFrom(s) : readBook(o.book); s.land = readLand(o.land); s.shop = readShop(o.shop); // saves from before the book get one from what they still know
  if (!RINGER_IDS.includes(s.ringer) || !s.ringersOwned.includes(s.ringer)) s.ringer = "mara";
  if (!GADGET_IDS.includes(s.gadget)) s.gadget = "firebomb";
  if (Array.isArray(s.contracts) && s.contracts.some((c) => c && CONTRACT_BY_ID[c.id] && contractAt(c.id) > s.lineOpen)) { s.contracts = s.contracts.filter((c) => c && CONTRACT_BY_ID[c.id] && contractAt(c.id) <= s.lineOpen); fillContracts(s); } // one that no open line can finish is swapped
  if (!Array.isArray(s.contracts) || s.contracts.length < 3 || s.contracts.length > contractSlots(s) || s.contracts.some((c) => !c || !CONTRACT_BY_ID[c.id] || !(c.n >= 0))) { s.contracts = []; fillContracts(s); }
  s.told = Array.isArray(o.told) ? TOLD.filter((k) => o.told.includes(k)) : s.stats.runs ? TOLD.filter((k) => k !== "depot" && s[k] > 0) : []; // older players know what they already own
  return s;
}
/** Keeps only welds that can be made: known junk, three at most, and a pair the bench knows. */
function readWeld(it: Item): void {
  const w = it.weld as { b?: unknown; parts?: unknown } | undefined; if (it.found !== undefined && !(typeof it.found === "number" && it.found > 0)) delete it.found; if (it.pad !== true) delete it.pad;
  if (w === undefined) return; delete it.weld; if (!isTool(it) || !w || typeof w !== "object" || !WEAPONS[it.kind as WeaponId]) return;
  const b = WEAPON_IDS.includes(w.b as WeaponId) && HYBRID[pairId(it.kind as WeaponId, w.b as WeaponId)]?.body === it.kind ? (w.b as WeaponId) : null, parts = (Array.isArray(w.parts) ? w.parts : []).filter((p) => PART_IDS.includes(p)).slice(0, GUN_PARTS) as PartId[];
  if (b || parts.length) it.weld = { b, parts };
}
const TOLD = ["scrap", "bronze", "meds", "cores", "marks", "depot"] as const;
function b64(s: string): string { return btoa(unescape(encodeURIComponent(s))); }
function unb64(s: string): string { return decodeURIComponent(escape(atob(s))); }
/** Text a player can copy to another device. Carries a checksum so a cut-off copy is caught. */
export function exportSave(s: Save): string {
  const body = b64(JSON.stringify(s));
  return `DB${SAVE_VERSION}.${hashStr(body).toString(36)}.${body}`;
}
export function importSave(text: string): Save | null {
  const m = /^DB(\d+)\.([0-9a-z]+)\.([A-Za-z0-9+/=]+)$/.exec(text.trim());
  if (!m || hashStr(m[3]).toString(36) !== m[2]) return null;
  try { return loadSave(unb64(m[3])); } catch { return null; }
}

// ------------------------------------------------------------------ strength
export function item(s: Save, slot: SlotId): Item | null {
  const id = s.equipped[slot];
  return id === null ? null : s.items.find((i) => i.id === id) ?? null;
}
/** What the guild hall adds. Built by guild.ts so this file does not depend on guilds. */
export interface HallBonus { dmg: number; hp: number; bellTime: number; bellCd: number; discount: number; xp: number; heal: number; loot: number; hazard: number; rerolls: number }
export const NO_HALL: HallBonus = { dmg: 0, hp: 0, bellTime: 0, bellCd: 0, discount: 0, xp: 0, heal: 0, loot: 0, hazard: 0, rerolls: 0 };

export function computeStats(s: Save, hall: HallBonus = NO_HALL, ringer: RingerId = s.ringer): Stats {
  const lv = levelFromXp(s.ringerXp[ringer]).lv, stars = Math.floor(lv / 10);
  const rank = rankFromXp(s.totalXp).rank - 1;
  const t1 = item(s, "tool"), t2 = item(s, "tool2"), bell = item(s, "bell"), coat = item(s, "coat"), boots = item(s, "boots"), charm = item(s, "charm");
  const mast = (it: Item | null) => (it ? masteryFrom(s.mastery[it.kind as WeaponId] ?? 0).rank : 0);
  const mastery = 1 + 0.01 * (0.6 * mast(t1) + 0.4 * mast(t2));
  const sets = setCounts(SLOT_IDS.map((x) => item(s, x)));
  const two = (k: keyof typeof sets) => (sets[k] ?? 0) >= 2, four = (k: keyof typeof sets) => (sets[k] ?? 0) >= 4;
  const help = (h: string) => s.helpers.includes(h);

  let dmg = (0.6 * attackValue(t1) + 0.4 * attackValue(t2)) * ipow(1.0155, lv - 1) * mastery * (1 + 0.01 * s.depot.workshop) * (1 + 0.003 * rank);
  let hp = (0.7 * guardValue(coat) + 0.3 * guardValue(boots)) * ipow(1.013, lv - 1) * (1 + 0.01 * s.depot.infirmary) * (1 + 0.003 * rank);
  let resist = coat ? 0.03 * coat.tier : 0;
  let crit = 0.03 + 0.17 * fineValue(charm), critDmg = 1.5 + 0.3 * fineValue(charm);
  let bellCd = 1 - 0.01 * s.depot.foundry, bellTime = 1 + 0.18 * fineValue(bell), bellReach = 1 + 0.1 * fineValue(bell);
  let hazard = 1 + 0.25 * fineValue(bell), run = 1 + 0.05 * fineValue(boots), heal = 1, luck = 0.02 * Math.max(0, s.depot.mast - 1), gadget = 0, xp = 1 + 0.02 * s.depot.greenhouse;

  if (ringer === "mara") bellCd *= 1 - 0.015 * stars;
  if (ringer === "wren") crit += 0.012 * stars;
  if (ringer === "odell") dmg *= 1 + 0.01 * stars;
  if (ringer === "ash" || ringer === "tilda") hazard *= 1 + 0.02 * stars;
  if (ringer === "juno") run *= 1 + 0.006 * stars;
  if (ringer === "bram") resist += 0.008 * stars;
  if (ringer === "hollis") bellReach *= 1 + 0.02 * stars;
  if (ringer === "vesper") bellTime *= 1 + 0.02 * stars;
  if (ringer === "cass") heal *= 1 + 0.02 * stars;

  if (two("bellwright")) bellTime *= 1.1;
  if (four("bellwright")) bellCd *= 0.85;
  if (two("nightwalk")) run *= 1.05;
  if (four("nightwalk")) crit += 0.12;
  if (two("powderhouse")) hazard *= 1.15;
  if (four("powderhouse")) { hazard *= 1.4 / 1.15; gadget += 2; }
  if (two("ironside")) hp *= 1.08;
  if (four("ironside")) resist += 0.12;
  if (two("longcase")) dmg *= 1.06;
  if (four("longcase")) critDmg += 0.4;
  if (two("lamplit")) heal *= 1.15;
  if (four("lamplit")) { xp *= 1.1; luck += 0.1; }

  if (help("tinker")) gadget += 1;
  if (help("medic")) heal *= 1.12;
  if (help("scout")) run *= 1.03;
  if (help("bellman")) bellTime *= 1.06;
  if (help("chemist")) hazard *= 1.08;
  if (help("guard")) resist += 0.04;

  const book = 1 + bookBonus(s); dmg *= book; hp *= book;
  // landmarks: comfort, never damage or health
  gadget += landGadgets(s); heal *= 1 + 0.01 * landAt(s, "market"); xp *= 1 + 0.01 * landAt(s, "wall"); luck += 0.01 * landAt(s, "lamp"); bellReach *= 1 + 0.01 * landAt(s, "garden");

  dmg *= 1 + hall.dmg; hp *= 1 + hall.hp; bellTime *= 1 + hall.bellTime; bellCd *= 1 - hall.bellCd; heal *= 1 + hall.heal; xp *= 1 + hall.xp; hazard *= 1 + hall.hazard;
  const pads = padding(coat, boots); run *= pads.run;
  // hazards keep pace with tools, so drums and trams matter as much on line 30 as on line 1
  hazard *= dmg;
  const arms = 0.6 * armsValue(t1) + 0.4 * armsValue(t2);
  return { ...(arms > 1.00001 ? { arms } : {}), ...(pads.blast ? { blast: pads.blast, step: pads.step } : {}), dmg, hp, resist: Math.min(0.45, resist), crit: Math.min(0.6, crit), critDmg, bellCd, bellTime, bellReach, gadget, hazard, run, heal, luck, xp };
}
const attack = (t: Stats) => t.dmg * (1 + t.crit * (t.critDmg - 1)) / 1.015;
const guard = (t: Stats) => t.hp / (1 - t.resist) / 0.991; // both are 1 for a new player in starting gear
export function powerOf(t: Stats): number { return Math.round(POWER_ONE * Math.sqrt(attack(t) * guard(t)) * (t.arms ?? 1)); }
export function power(s: Save, hall: HallBonus = NO_HALL, ringer: RingerId = s.ringer): number { return powerOf(computeStats(s, hall, ringer)); }
/** Which padded clothes are worn, for drawing them. */
export function padded(s: Save): { coat: boolean; boots: boolean } { return { coat: !!item(s, "coat")?.pad, boots: !!item(s, "boots")?.pad }; }
/** Lowers stats so that Power is no higher than cap. Used in bracket contests. */
export function capStats(t: Stats, cap: number): Stats {
  const p = powerOf(t);
  if (p <= cap) return t;
  const f = cap / p;
  return { ...t, dmg: t.dmg * f, hp: t.hp * f, hazard: t.hazard * f };
}
export interface PowerSource { id: string; name: string; detail: string; power: number }
/** How much Power would be lost without each source. */
export function powerSources(s: Save, hall: HallBonus = NO_HALL): PowerSource[] {
  const now = power(s, hall);
  const without = (f: (c: Save) => void, h = hall) => { const c: Save = JSON.parse(JSON.stringify(s)); f(c); return Math.max(0, now - power(c, h)); };
  const lv = levelFromXp(s.ringerXp[s.ringer]).lv;
  const mast = [item(s, "tool"), item(s, "tool2")].filter(Boolean).map((i) => masteryFrom(s.mastery[i!.kind as WeaponId] ?? 0).rank);
  return [
    { id: "gear", name: "Gear", detail: `${SLOT_IDS.filter((x) => item(s, x)).length} of 6 slots filled`, power: without((c) => { SLOT_IDS.forEach((sl, k) => { const i = item(c, sl); if (i) { i.lv = 1; i.tier = 0; i.refine = 0; i.set = SET_IDS[k]; delete i.weld; } }); }) },
    { id: "level", name: `${RINGERS[s.ringer].name}, level ${lv}`, detail: lv < MAX_LEVEL ? "Rises by playing this Ringer" : "At the top level", power: without((c) => { c.ringerXp[c.ringer] = 0; }) },
    { id: "mastery", name: "Weapon mastery", detail: mast.length ? `Rank ${mast.join(" and ")} with your tools` : "No tools equipped", power: without((c) => { c.mastery = {}; }) },
    { id: "depot", name: "Depot", detail: `Workshop ${s.depot.workshop}, Infirmary ${s.depot.infirmary}`, power: without((c) => { c.depot.workshop = 0; c.depot.infirmary = 0; }) },
    { id: "rank", name: `Experience rank ${rankFromXp(s.totalXp).rank}`, detail: "Rises with every Ringer", power: without((c) => { c.totalXp = 0; }) },
    { id: "book", name: "Field book", detail: `${stampsHeld(s).have} of ${stampsHeld(s).of} stamps`, power: without((c) => { if (c.book) c.book.paid = {}; }) },
    { id: "hall", name: "Guild hall", detail: hall.dmg || hall.hp ? "From the Armory and Infirmary" : "Join a guild from line 3", power: without(() => {}, NO_HALL) },
  ];
}

// ------------------------------------------------------------------ unlocks
export function weaponPool(s: Save): WeaponId[] { return WEAPON_ORDER.slice(0, gunsAt(s.depot.workshop)); }
export function bellPool(s: Save): BellId[] { return (["hand", "tin", "musicbox", "flare", "siren"] as BellId[]).slice(0, Math.min(BELL_IDS.length, 1 + s.depot.foundry)); }
export function gadgetPool(s: Save): GadgetId[] { return (["firebomb", "caltrops", "barricade", "smoke", "mine", "medkit"] as GadgetId[]).slice(0, Math.min(GADGET_IDS.length, 2 + Math.floor((s.lineOpen - 1) / 2))); }
export function findRerolls(s: Save): number { return (s.depot.greenhouse >= 2 ? 1 : 0) + (s.depot.greenhouse >= 6 ? 1 : 0) + landRerolls(s); }
export function routeCards(s: Save): number { return s.depot.mast >= 3 ? 3 : 2; }
/** Times the route cards can be swapped in one run. */
export function routeSwaps(s: Save, hall: HallBonus = NO_HALL): number { return (s.depot.mast >= 7 ? 1 : 0) + landSwaps(s) + hall.rerolls; }
/** How many can ride along. */
export const crewSlots = (s: Save): number => crewRoom(s.depot.bunkhouse);
/** Who rides along from home now: those asked who are not hurt. */
export const crewOf = (s: Save): Person[] => s.crew.slice(0, crewSlots(s)).map((id) => s.people.find((p) => p.id === id)).filter((p): p is Person => !!p && !p.hurt);
/** From a save of any age: before there was a crew, one person rode along. */
function readCrew(o: any, s: Save): number[] { const ids: unknown[] = Array.isArray(o.crew) ? o.crew : o.mate ? [o.mate] : []; return [...new Set(ids)].filter((id): id is number => s.people.some((p) => p.id === id)).slice(0, crewSlots(s)); }
/** Asks someone along (id), leaves someone home (-id), or everyone (0). Returns why not, or "". With one place the new one takes it. A hurt one gives up the place first. */
export function askAlong(s: Save, id: number): string {
  if (!id) { s.crew = []; return ""; } if (id < 0) { s.crew = s.crew.filter((q) => q !== -id); return ""; }
  const p = s.people.find((q) => q.id === id), most = crewSlots(s); if (!p) return "They are not here"; if (p.hurt) return `${p.name} is hurt and rests for one ride`; if (s.crew.includes(id)) return "";
  if (s.crew.length >= most) { const i = most === 1 ? 0 : s.crew.findIndex((q) => s.people.find((x) => x.id === q)?.hurt ?? true); if (i < 0) return `${["", "One", "Two", "Three"][most]} can ride with you. Leave someone home first`; s.crew.splice(i, 1); }
  s.crew.push(id); return "";
}
export function helperSlots(s: Save): number { return (s.depot.bunkhouse >= 7 ? 3 : s.depot.bunkhouse >= 4 ? 2 : s.depot.bunkhouse >= 1 ? 1 : 0) + landHelpers(s); }
/** Share of health healed between stops, before anything that makes healing stronger. */
export function stopHeal(s: Save): number { return (healShare(s.depot.infirmary) + landAt(s, "trams")) / 100; }

// ------------------------------------------------------------------ changes a player makes. Each returns "" or why not.
export type Outcome = string;
const need = (n: number, have: number, what: string) => `Needs ${n - have} more ${what}`;
export const Act = {
  /** hand: "tool" or "tool2" for a gun, which fits either. A gun already in the other hand trades places with the one here. */
  equip(s: Save, id: number, hand?: SlotId): Outcome {
    const it = s.items.find((i) => i.id === id);
    if (!it) return "That item is gone";
    const to = hand ?? it.slot; if (!fits(it, to)) return "It does not go there";
    if (isTool(it) && s.equipped[it.slot] === id && to !== it.slot) { const from = it.slot, o = item(s, to); s.equipped[from] = o ? o.id : null; if (o) o.slot = from; }
    it.slot = to; s.equipped[to] = id;
    return "";
  },
  levelItem(s: Save, id: number, times = 1, hall: HallBonus = NO_HALL): Outcome {
    const it = s.items.find((i) => i.id === id);
    if (!it) return "That item is gone";
    let done = 0;
    for (let k = 0; k < Math.min(60, Math.max(1, Math.floor(times))); k++) {
      if (it.lv >= levelCap(it.tier)) return done ? "" : it.tier < 5 ? `${TIERS[it.tier].name} stops at level ${levelCap(it.tier)}. Raise its tier` : "At the top level. Refine it instead";
      const c = levelCost(it.lv, hall.discount);
      if (s.scrap < c) return done ? "" : need(c, s.scrap, "scrap");
      s.scrap -= c; it.spent += c; it.lv++; done++;
    }
    return "";
  },
  raiseTier(s: Save, id: number, hall: HallBonus = NO_HALL): Outcome {
    const it = s.items.find((i) => i.id === id);
    if (!it) return "That item is gone";
    if (it.tier >= 5) return "Gold is the top tier";
    if (it.lv < levelCap(it.tier)) return `Reach level ${levelCap(it.tier)} first`;
    const c = tierCost(it.tier, hall.discount);
    if (s.bronze < c.bronze) return need(c.bronze, s.bronze, "bronze");
    if (s.cores < c.cores) return `Needs ${c.cores - s.cores} more boss ${c.cores - s.cores === 1 ? "core" : "cores"}`;
    s.bronze -= c.bronze; s.cores -= c.cores; it.tier = (it.tier + 1) as Tier;
    return "";
  },
  refine(s: Save, id: number, hall: HallBonus = NO_HALL): Outcome {
    const it = s.items.find((i) => i.id === id);
    if (!it) return "That item is gone";
    if (it.tier < 5 || it.lv < 60) return "Refining starts at Gold level 60";
    const c = refineCost(it.refine, hall.discount);
    if (s.scrap < c.scrap) return need(c.scrap, s.scrap, "scrap");
    if (s.bronze < c.bronze) return need(c.bronze, s.bronze, "bronze");
    s.scrap -= c.scrap; s.bronze -= c.bronze; it.spent += c.scrap; it.refine++;
    return "";
  },
  /** Moves level, tier and refining from one item to another in the same slot. The old one breaks down. */
  move(s: Save, from: number, to: number): Outcome {
    const a = s.items.find((i) => i.id === from), b = s.items.find((i) => i.id === to);
    if (!a || !b || a === b) return "Pick two different items";
    if (!fits(b, a.slot)) return "Both must fit the same slot";
    if (a.tier < b.tier) { // the new item keeps its better tier
      b.lv = Math.max(b.lv, Math.min(a.lv, levelCap(b.tier)));
    } else { b.tier = a.tier; b.lv = Math.max(a.lv, b.lv); b.refine = Math.max(a.refine, b.refine); }
    b.spent += a.spent; if (a.pad && canPad(b)) b.pad = true; // the padding was paid for, and can be taken out again
    stripJunk(s, a); s.items = s.items.filter((i) => i !== a);
    if (s.equipped[a.slot] === a.id) { if (s.equipped[b.slot] === b.id) s.equipped[a.slot] = null; else { b.slot = a.slot; s.equipped[a.slot] = b.id; } }
    return "";
  },
  /** Sews padding into a coat or boots at the workshop, for scrap. */
  pad(s: Save, id: number): Outcome {
    const it = s.items.find((i) => i.id === id); if (!it) return "That item is gone"; if (!canPad(it)) return "Only coats and boots can be padded"; if (it.pad) return "It is padded already";
    if (s.depot.workshop < 1) return "Build the Workshop first"; const c = padCost(it); if (s.scrap < c) return "Not enough scrap"; s.scrap -= c; it.pad = true; return "";
  },
  /** Takes it out again. Nothing comes back. */
  unpad(s: Save, id: number): Outcome { const it = s.items.find((i) => i.id === id); if (!it?.pad) return "There is no padding in it"; delete it.pad; return ""; },
  salvage(s: Save, id: number): Outcome {
    const it = s.items.find((i) => i.id === id);
    if (!it) return "That item is gone";
    if (s.equipped[it.slot] === id) return "Take it off first";
    s.scrap += salvageValue(it); stripJunk(s, it);
    s.items = s.items.filter((i) => i !== it);
    return "";
  },
  build(s: Save, id: BuildingId): Outcome {
    if (!(id in s.depot)) return "No such building";
    const to = s.depot[id] + 1;
    if (to > DEPOT_MAX) return "Fully built";
    const c = depotCost(id, to);
    if (s.scrap < c.scrap) return need(c.scrap, s.scrap, "scrap");
    if (s.bronze < c.bronze) return need(c.bronze, s.bronze, "bronze");
    if (s.meds < c.meds) return need(c.meds, s.meds, "medicine");
    s.scrap -= c.scrap; s.bronze -= c.bronze; s.meds -= c.meds; s.depot[id] = to;
    return "";
  },
  ringer(s: Save, id: RingerId): Outcome {
    if (!RINGER_IDS.includes(id)) return "No such Ringer"; if (!s.ringersOwned.includes(id)) return isSold(id) ? wayTo(s, id).now : wayTo(s, id).text;
    s.ringer = id; s.trial = null;
    return "";
  },
  /** One free ride with a sold Ringer. It is used up when that ride comes home. */
  trial(s: Save, id: RingerId): Outcome { return RINGER_IDS.includes(id) ? setTrial(s, id) : "No such Ringer"; },
  gadget(s: Save, id: GadgetId): Outcome {
    if (!gadgetPool(s).includes(id)) return "Not found yet";
    s.gadget = id;
    return "";
  },
  helper(s: Save, id: string): Outcome {
    const h = HELPERS.find((x) => x.id === id);
    if (!h || s.rescued < h.at) return "Not rescued yet";
    if (s.helpers.includes(id)) { s.helpers = s.helpers.filter((x) => x !== id); return ""; }
    if (s.helpers.length >= helperSlots(s)) return helperSlots(s) ? "The Bunkhouse is full. Send someone to rest first" : "Build the Bunkhouse first";
    s.helpers.push(id);
    return "";
  },
  /** Collects waiting stamps in the field book: one entry, or all of them. */
  stamp(s: Save, key = ""): Outcome { return takeStamps(s, key) ? "" : "Nothing to stamp yet"; },
  landmark(s: Save, id: LandId): Outcome { const why = buildLand(s, id); if (!why) fillContracts(s); return why; },
  /** The scrap shop. day is today where the record is kept, never what a phone says it is. */
  shopOpen(s: Save, day: string): Outcome { return openShop(s, day); },
  shopBuy(s: Save, ref: string, day: string): Outcome { return buyGood(s, ref, day); },
  shopRestock(s: Save, ref: string, day: string): Outcome { return restock(s, ref, day); },
};

/** How much junk there is room for at home. What does not fit is sold. */
export const JUNK_ROOM = 20;
/** Puts junk in the box at home. Returns the scrap paid for what did not fit. */
export function storeJunk(s: Save, parts: readonly PartId[]): number { let pay = 0; for (const p of parts) if (s.junk.length < JUNK_ROOM) s.junk.push(p); else pay += JUNK_SCRAP; s.scrap += pay; return pay; }
/** What was welded to an item goes back in the box before the item goes. */
function stripJunk(s: Save, it: Item): void { if (it.weld) storeJunk(s, it.weld.parts); }
/** The item each slot should hold for the most Power, where that is not what it holds now. Any gun may go in either hand. */
export function bestWear(s: Save, hall: HallBonus = NO_HALL): { id: number; slot: SlotId; gain: number }[] {
  const c: Save = JSON.parse(JSON.stringify(s)), out: { id: number; slot: SlotId; gain: number }[] = []; let now = power(c, hall);
  for (const sl of SLOT_IDS) {
    let best: Item | null = null, most = now;
    for (const it of c.items) { if (!fits(it, sl) || SLOT_IDS.some((x) => c.equipped[x] === it.id)) continue; const was = c.equipped[sl]; c.equipped[sl] = it.id; const p = power(c, hall); c.equipped[sl] = was; if (p > most) { most = p; best = it; } }
    if (best) { Act.equip(c, best.id, sl); out.push({ id: best.id, slot: sl, gain: most - now }); now = most; }
  }
  return out;
}

/** Best next upgrade the player can pay for now, so no screen is a dead end. */
export function bestUpgrade(s: Save, hall: HallBonus = NO_HALL): { kind: "level" | "tier" | "build" | "refine"; id: number | BuildingId; name: string; gain: number } | null {
  const now = power(s, hall);
  let best: ReturnType<typeof bestUpgrade> = null;
  const tryIt = (kind: "level" | "tier" | "build" | "refine", id: number | BuildingId, name: string, f: (c: Save) => Outcome) => {
    const c: Save = JSON.parse(JSON.stringify(s));
    if (f(c)) return;
    const gain = power(c, hall) - now;
    if (!best || gain > best.gain) best = { kind, id, name, gain };
  };
  for (const sl of SLOT_IDS) {
    const it = item(s, sl);
    if (!it) continue;
    tryIt("level", it.id, itemName(it), (c) => Act.levelItem(c, it.id, 1, hall));
    tryIt("tier", it.id, itemName(it), (c) => Act.raiseTier(c, it.id, hall));
    tryIt("refine", it.id, itemName(it), (c) => Act.refine(c, it.id, hall));
  }
  for (const d of DEPOT) tryIt("build", d.id, d.name, (c) => Act.build(c, d.id));
  return best;
}

// ------------------------------------------------------------------ contracts: a pool of 60
export interface ContractDef { id: string; text: string; goal: number; pay: Cost & { marks: number }; test: (r: ZoneResult, c: ZoneConfig) => number }
export const CONTRACTS: ContractDef[] = [];
export const CONTRACT_BY_ID: Record<string, ContractDef> = {};
{
  const add = (id: string, text: string, goal: number, test: ContractDef["test"], size = 1) => {
    const d: ContractDef = { id, text, goal, test, pay: { scrap: Math.round(110 * size), bronze: Math.round(6 * size), meds: Math.round(2 * size), marks: Math.round(10 * size) } };
    CONTRACTS.push(d); CONTRACT_BY_ID[id] = d;
  };
  for (const n of [1, 2, 3]) add(`quiet${n}`, `Clear a zone without passing ${n} ${n === 1 ? "bell" : "bells"} of Stir`, 1, (r) => (r.cleared && r.stirMax <= n ? 1 : 0), 1.6 - n * 0.2);
  for (const [n, sz] of [[18, 0.8], [30, 1], [50, 1.3], [80, 1.7], [120, 2.4]]) add(`peal${n}`, `Score a peal of ${n}`, 1, (r) => (r.bestPeal >= n ? 1 : 0), sz);
  for (const n of [8, 15, 25]) add(`take${n}`, `Take down ${n} Hushed from behind`, n, (r) => r.takedowns, 0.7 + n / 25);
  for (const n of [120, 240, 400, 640]) add(`hazard${n}`, `Drop ${n} Hushed with hazards`, n, (r) => r.hazardKills, 0.6 + n / 400);
  for (const n of [180, 145, 110]) add(`fast${n}`, `Clear a zone in ${Math.floor(n / 60)}:${String(n % 60).padStart(2, "0")} or less`, 1, (r) => (r.cleared && r.seconds <= n ? 1 : 0), 1 + (180 - n) / 85);
  for (const b of BIOMES) add(`place_${b.id}`, `Clear two zones in ${b.name.startsWith("The") ? b.name : "the " + b.name}`, 2, (r, c) => (r.cleared && c.spec.biome === b.id ? 1 : 0));
  for (const r of RULE_IDS) add(`rule_${r}`, `Clear a zone under ${RULES[r].name}`, 1, (z, c) => (z.cleared && c.spec.rules.includes(r) ? 1 : 0), 1.1);
  for (const w of WEAPON_IDS) add(`tool_${w}`, `Clear two zones carrying the ${WEAPONS[w].name}`, 2, (z) => (z.cleared && z.weapons.includes(w) ? 1 : 0));
  for (const n of [2, 5, 9]) add(`rescue${n}`, `Bring ${n} survivors home`, n, (r) => r.rescued, 0.8 + n / 6);
  for (const n of [5000, 10000, 18000]) add(`score${n}`, `Score ${n.toLocaleString("en-US")} in one zone`, 1, (r) => (r.score >= n ? 1 : 0), 0.7 + n / 13500);
  for (const n of [4, 5]) add(`loud${n}`, `Clear a zone after reaching ${n} bells of Stir`, 1, (r) => (r.cleared && r.stirMax >= n ? 1 : 0), 1.2 + (n - 4) * 0.5);
  for (const n of [0.5, 0.8]) add(`whole${n}`, `Board the tram with ${Math.round(n * 100)}% health or more`, 1, (r) => (r.cleared && r.hp >= n ? 1 : 0), 0.6 + n);
  for (const f of ["listener", "slab", "crier", "gob", "mender", "echo"] as const) add(`foe_${f}`, `Drop ${f === "mender" || f === "echo" ? 4 : 8} ${f === "gob" ? "Gobs" : f[0].toUpperCase() + f.slice(1) + "s"}`, f === "mender" || f === "echo" ? 4 : 8, (r) => r.killsBy[f] ?? 0, 1.2);
  add("sexton", "Bring down the Sexton", 1, (r) => r.killsBy.sexton ?? 0, 2.6);
  add("crowd500", "Drop 500 Hushed in one zone", 1, (r) => (r.kills >= 500 ? 1 : 0), 1.8);
}
/** the line a contract can first be met on. Places and rules open with the lines */
const contractAt = (id: string): number => { const [k, r] = id.split("_"); return k === "place" ? placeAt(r as BiomeId) : k === "rule" ? RULE_AT[r as RuleId] : k === "foe" ? FOE_LINE[r as FoeId] ?? 1 : FOE_AT[id] ?? 1; };
const FOE_AT: Record<string, number> = { sexton: 4, rescue2: 2, rescue5: 2, rescue9: 2, hazard240: 3, hazard400: 6, hazard640: 10, score10000: 6, score18000: 14, peal50: 3, peal80: 7, peal120: 11, crowd500: 9, fast110: 5, take25: 3, loud5: 4 };
export function fillContracts(s: Save): void {
  const g = new Rng(hashStr(s.id) ^ Math.imul(s.contractsDone + 1, 0x9e3779b1), "contract" + s.contracts.length);
  while (s.contracts.length < contractSlots(s)) {
    const kinds = new Set(s.contracts.map((c) => c.id.replace(/[0-9._].*$/, "")));
    const pool = CONTRACTS.filter((c) => !kinds.has(c.id.replace(/[0-9._].*$/, "")) && contractAt(c.id) <= s.lineOpen
      && (!c.id.startsWith("tool_") || weaponPool(s).includes(c.id.slice(5) as WeaponId)));
    s.contracts.push({ id: g.pick(pool).id, n: 0 });
  }
}
/** Adds one zone's result to open contracts and pays the finished ones. */
export function workContracts(s: Save, r: ZoneResult, c: ZoneConfig): ContractDef[] {
  const done: ContractDef[] = [];
  const y = yieldAt(s.lineOpen), k0 = contractPay(s);
  for (const k of [...s.contracts]) {
    const d = CONTRACT_BY_ID[k.id];
    k.n = Math.min(d.goal, k.n + d.test(r, c));
    if (k.n >= d.goal) {
      done.push(d);
      s.scrap += Math.round(d.pay.scrap * y); s.bronze += Math.round(d.pay.bronze * bronzeAt(s.lineOpen) * k0); s.meds += d.pay.meds; s.marks += Math.round(d.pay.marks * k0);
      s.contracts = s.contracts.filter((q) => q !== k); s.contractsDone++;
    }
  }
  fillContracts(s);
  return done;
}

// ------------------------------------------------------------------ yields
export function yieldAt(level: number): number { return ipow(1.072, Math.min(level, 30) - 1) * (1 + (0.1 * Math.max(0, level - 30)) / (Math.max(0, level - 30) + 10)); } // past line 30 it all but stops growing: the deep pays in other things
export function bronzeAt(level: number): number { return 1 + 0.075 * (Math.min(level, 45) - 1); }
export const STOP_XP = 130;
export function zoneXp(level: number, r: ZoneResult): number {
  const base = STOP_XP * (1 + 0.11 * (level - 1));
  const share = r.cleared ? 1 : Math.min(0.55, r.kills / 500);
  return Math.round(base * share * (1 + Math.min(0.5, r.score / 90000)));
}
export const FLAT = FLAT_STATS;
