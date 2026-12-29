/** People brought home, and those who ride along. What each trade does in the street is in sim.ts, stepMate. */
import type { Rng } from "./rng";

export type TradeId = "gunner" | "medic" | "lookout" | "hauler" | "bellhop";
export type LookId = "survivor_a" | "survivor_b" | "survivor_c" | "survivor_d" | "survivor_e" | "survivor_f";
export const LOOK_IDS: LookId[] = ["survivor_a", "survivor_b", "survivor_c", "survivor_d", "survivor_e", "survivor_f"];
export interface Trade { name: string; /** what they do, in a few words */ line: string; pic: string; /** the numbers at a level */ at: (lv: number) => string }
export interface Person { id: number; name: string; look: LookId; trade: TradeId; lv: number; xp: number; rides: number; /** sits out the next ride */ hurt: boolean; /** the line they were found on */ line: number }
/** Who rides along, as the street needs to know them. */
export interface Mate { id: number; name: string; look: LookId; trade: TradeId; lv: number }

/** What each trade is worth in the street, by level. One place, so the words and the street say the same. */
export const GUNNER = { hit: (lv: number) => 9 + lv * 0.7, every: 0.75, reach: 9 };
export const MEDIC = { calm: 4, every: 2.5, heal: 2, most: (lv: number) => 24 + lv * 3 };
export const LOOKOUT = { sight: (lv: number) => 24 + lv, warn: (lv: number) => 4 + Math.floor(lv / 4) };
export const HAULER = { junk: (lv: number) => 3 + Math.floor(lv / 3), guns: 1 };
export const BELLHOP = { every: (lv: number) => 38 - lv, crowd: 5, reach: 7.5, away: 8 };
export const TRADES: Record<TradeId, Trade> = {
  gunner: { name: "Gunner", line: "Shoots whoever is after you", pic: "repeater", at: (lv) => `${Math.round((GUNNER.hit(lv) / GUNNER.every) * 10) / 10} damage a second` },
  medic: { name: "Medic", line: "Patches you up when it is calm", pic: "medkit", at: (lv) => `Up to ${MEDIC.most(lv)} health a stop` },
  lookout: { name: "Lookout", line: "Spots foes and loot far off, and calls hordes sooner", pic: "scope", at: (lv) => `Sees ${LOOKOUT.sight(lv)} m, calls hordes ${LOOKOUT.warn(lv)} s sooner` },
  hauler: { name: "Hauler", line: "Carries what your bag has no room for", pic: "junk", at: (lv) => `One more gun and ${HAULER.junk(lv)} more junk, straight home` },
  bellhop: { name: "Bellhop", line: "Rings a small bell to pull a crowd off you", pic: "hand", at: (lv) => `Every ${BELLHOP.every(lv)} seconds` },
};
export const TRADE_IDS = Object.keys(TRADES) as TradeId[];
/** Bunkhouse levels that make room on the tram for a second and a third to ride along */
export const CREW_AT = [0, 4, 7] as const;
export const crewRoom = (bunkhouse: number): number => CREW_AT.filter((l) => bunkhouse >= l).length;
/** What the next one of a trade adds when someone of the same trade is already along */
export const SAME_TRADE = 0.5;
/** the share someone adds with that many of their trade along before them. Multiplied out, so that every device gets the same number */
export const shareAt = (same: number): number => { let k = 1; for (let i = 0; i < same; i++) k *= SAME_TRADE; return k; };
/** the most people the depot has beds for, and the top level */
export const PEOPLE_ROOM = 12, PERSON_MAX = 10;
/** stops ridden with you to reach the next level */
export const personNeed = (lv: number) => 2 + lv * 2;
export const personLine = (p: Pick<Person, "trade" | "lv">) => `${TRADES[p.trade].name}, level ${p.lv}`;

/** The names of the town, by face. A name always has the same face, so the one met in the street is the one in the Bunkhouse. */
const NAMED: Record<LookId, string[]> = {
  survivor_a: ["Ada", "Edda", "Lotte", "Pia", "Yara", "Esme", "Nell"], survivor_b: ["Celia", "Greta", "Rosa", "Vera", "Alma", "Hedy"], survivor_c: ["Bert", "Hugo", "Otto", "Sten", "Wim", "Dirk"],
  survivor_d: ["Felix", "Imre", "Milo", "Bas", "Ivo", "Jory"], survivor_e: ["Jett", "Kit", "Quill", "Umber", "Kaya", "Thea", "Cora"], survivor_f: ["Dov", "Zeb", "Fritz", "Lars"],
};
const NAMES = LOOK_IDS.flatMap((l) => NAMED[l]);
export const lookOf = (name: string, id = 0): LookId => LOOK_IDS.find((l) => NAMED[l].includes(name)) ?? LOOK_IDS[id % LOOK_IDS.length];
/** Someone new. The first five all have different trades, so there is soon a choice. */
export function newPerson(g: Rng, id: number, line: number, have: readonly Person[], look?: LookId): Person {
  const fit = look ? NAMED[look] : NAMES, free = fit.filter((n) => !have.some((p) => p.name === n)), names = free.length ? free : fit, left = TRADE_IDS.filter((t) => !have.some((p) => p.trade === t));
  const name = g.pick(names), trade = g.pick(left.length ? left : TRADE_IDS); return { id, name, look: look ?? lookOf(name, id), trade, lv: Math.min(6, 1 + Math.floor((Math.min(30, line) - 1) / 6)), xp: 0, rides: 0, hurt: false, line };
}
/** Adds stops ridden. Returns true when they went up a level. */
export function teach(p: Person, stops: number): boolean { let up = false; p.xp += stops; while (p.lv < PERSON_MAX && p.xp >= personNeed(p.lv)) { p.xp -= personNeed(p.lv); p.lv++; up = true; } if (p.lv >= PERSON_MAX) p.xp = 0; return up; }
export function readPeople(v: unknown): Person[] {
  const out: Person[] = [], n = (x: unknown, lo: number, hi: number) => (typeof x === "number" && isFinite(x) ? Math.max(lo, Math.min(hi, Math.floor(x))) : lo);
  for (const p of Array.isArray(v) ? (v as Partial<Person>[]) : []) if (p && Number.isInteger(p.id) && p.id! > 0 && TRADE_IDS.includes(p.trade!) && !out.some((q) => q.id === p.id) && out.length < PEOPLE_ROOM)
    out.push({ id: p.id!, name: typeof p.name === "string" ? p.name.slice(0, 16) : "Someone", look: lookOf(typeof p.name === "string" ? p.name.slice(0, 16) : "Someone", p.id), trade: p.trade!, lv: n(p.lv, 1, PERSON_MAX), xp: n(p.xp, 0, 99), rides: n(p.rides, 0, 1e6), hurt: p.hurt === true, line: n(p.line, 1, 1e4) });
  return out;
}
