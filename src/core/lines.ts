/** The thirty lines. Each has a name, a home place, one new thing it is known for, and who waits at its end. The route deals its streets with these in mind; everything else about a stop stays random. */
import { BOSS_IDS, FOES, MIXES, type BiomeId, type FoeId, type JobId, type RuleId } from "./data";
import type { MoodId } from "./levels";

export type LateFoe = "waxer" | "wether" | "tether" | "kettle" | "stilt" | "moth" | "halves" | "snuffer";
export type LateBoss = "postmaster" | "carousel" | "diver" | "understudy" | "signalman" | "hush";
export interface Line {
  n: number; name: string; /** what it is known for, on its ticket */ line: string;
  /** most of its stops are here */ home: BiomeId; /** the first stop's street */ first: string;
  /** who waits at the terminus */ boss: FoeId; /** the ones it is known for: more of them, and the first time someone new is met */ foe: FoeId;
  /** goals it leans on */ jobs: JobId[]; /** a rule on at least one of its stops */ rule?: RuleId; mood?: MoodId;
}
const L = (n: number, name: string, line: string, home: BiomeId, first: string, boss: FoeId, foe: FoeId, jobs: JobId[], rule?: RuleId, mood?: MoodId): Line => ({ n, name, line, home, first, boss, foe, jobs, ...(rule ? { rule } : {}), ...(mood ? { mood } : {}) });
export const LINES: Line[] = [
  L(1, "The Milk Run", "Short, slow, and nearly quiet", "oldtown", "square", "haulback", "drifter", ["power", "cell"]),
  L(2, "Garden Loop", "Hedges, and what lies down behind them", "rows", "allotments", "choir", "low", ["escort", "hold"]),
  L(3, "Market Line", "Open stalls, open throats", "oldtown", "market", "lamplighter", "crier", ["lamps", "vault"]),
  L(4, "The Night Shift", "The yard never closed. Neither did they", "switchyard", "yard", "sexton", "slab", ["cart", "hunt"], undefined, "fuel"),
  L(5, "Sawdust", "Wax in their ears. Some never hear a bell", "pinewood", "sawmill", "haulback", "waxer", ["gather", "nest"]),
  L(6, "Matinee", "Dark halls and a full house", "galleria", "cinema", "carousel", "echo", ["quiet", "power"], "blackout"),
  L(7, "Close of Day", "One of them leads. Find that one first", "oldtown", "cathedral", "choir", "wether", ["still", "hold"]),
  L(8, "The Fair", "Every light off, every ride still turning", "pinewood", "fairground", "carousel", "skitter", ["pit", "gather"], "runners", "loaded"),
  L(9, "Turntable", "They throw a line, and pull", "switchyard", "roundhouse", "signalman", "tether", ["cart", "cell"]),
  L(10, "Level Three", "Other people's cars, and no way to be quiet", "galleria", "garage", "sexton", "blister", ["vault", "hunt"], "thinwalls", "jam"),
  L(11, "Dry Dock", "Shoot one long enough and it boils", "port", "drydock", "diver", "kettle", ["pit", "still"], "downpour"),
  L(12, "Tower Service", "Wide lawns, and nowhere to stand", "rows", "towers", "lamplighter", "gob", ["escort", "hold"], "fog", "bare"),
  L(13, "Carriage Row", "They step over whatever you put in the way", "switchyard", "sheds", "signalman", "stilt", ["lamps", "power"]),
  L(14, "The Quarry Car", "Straight down, and it is wet at the bottom", "pinewood", "quarry", "diver", "slab", ["nest", "gather"], "whiteout", "loose"),
  L(15, "Return to Sender", "Parcels on every step. Do not sign for them", "rows", "school", "postmaster", "crier", ["quiet", "vault"], "thinwalls"),
  L(16, "Grand Hotel", "They come to the light, all at once", "galleria", "hotel", "understudy", "moth", ["lamps", "escort"], "blackout"),
  L(17, "Night Ferry", "One gangway in, one gangway out", "port", "ferry", "diver", "tether", ["cell", "still"], "downpour", "wet"),
  L(18, "The Ramparts", "A wall inside a wall, and both have gates", "oldtown", "ramparts", "haulback", "wether", ["hold", "hunt"], "restless"),
  L(19, "Museum Mile", "Cut one down and there are two", "galleria", "museum", "understudy", "halves", ["quiet", "vault"]),
  L(20, "Under the Arches", "A long walk, and they know the way", "switchyard", "viaduct", "signalman", "stilt", ["cart", "escort"], "lasttram"),
  L(21, "Fish Night", "Wet floors, live wires, bad company", "port", "fishmarket", "postmaster", "kettle", ["pit", "power"], "spores", "live"),
  L(22, "Lights Out", "They eat the light, and then they run", "oldtown", "canal", "lamplighter", "snuffer", ["lamps", "hold"], "blackout"),
  L(23, "Black Lake Local", "One path around, one across", "pinewood", "lake", "hush", "low", ["nest", "still"], "fog"),
  L(24, "Tank Farm", "It smells of fuel. It smells of them", "port", "tankfarm", "carousel", "blister", ["gather", "pit"], "scarce", "pipes"),
  L(25, "Central", "Six platforms, and all of them full", "switchyard", "station", "understudy", "moth", ["cart", "hunt"], "runners"),
  L(26, "Rose Crescent", "Everyone is home", "rows", "crescent", "postmaster", "halves", ["escort", "vault"], "restless"),
  L(27, "The Stacks", "Long lanes, long arms", "port", "stacks", "signalman", "tether", ["cell", "hold"], "thinwalls", "loaded"),
  L(28, "The Atrium", "Glass overhead, and something walking on it", "galleria", "atrium", "hush", "stilt", ["quiet", "still"], "blackout"),
  L(29, "Clear Cut", "No walls. No doors. All of them", "pinewood", "clearings", "sexton", "waxer", ["gather", "nest"], "whiteout"),
  L(30, "Last Stop", "Where the first bell rang", "oldtown", "square", "hush", "snuffer", ["hold", "lamps"], "blackout", "loaded"),
];
export const lineOf = (n: number): Line => LINES[Math.max(1, Math.min(30, n)) - 1];
/** the first line someone is met on */
export const metOn = (id: FoeId): number => LINES.find((l) => l.foe === id || l.boss === id)?.n ?? 1;

// ------------------------------------------------------------------ districts
/** The city in five parts, from the depot outward. The last four end at a line that takes more than one try. */
export interface District { id: "near" | "tallow" | "iron" | "gilt" | "far"; name: string; line: string; from: number; to: number; /** a street whose picture stands for it */ pic: string }
export const DISTRICTS: District[] = [
  { id: "near", name: "Near Side", line: "Close to the depot. A few lamps still burn", from: 1, to: 4, pic: "square" },
  { id: "tallow", name: "Tallow End", line: "Candle makers, sawyers, and a fair", from: 5, to: 8, pic: "fairground" },
  { id: "iron", name: "The Iron Mile", line: "Rails, docks and deep cuts", from: 9, to: 15, pic: "roundhouse" },
  { id: "gilt", name: "Gilt Hill", line: "Where the money lived. It is still dressed up", from: 16, to: 22, pic: "hotel" },
  { id: "far", name: "The Far End", line: "The last stops. Few have seen them", from: 23, to: 30, pic: "station" },
];
export const districtOf = (n: number): District => DISTRICTS.find((d) => n <= d.to) ?? DISTRICTS[DISTRICTS.length - 1];

// ------------------------------------------------------------------ who is there
/** the first line each boss waits on, which is when it joins the ones that can turn up elsewhere */
const FROM = Object.fromEntries(BOSS_IDS.map((b) => [b, metOn(b)])) as Record<FoeId, number>;
export const bossesBy = (line: number): FoeId[] => BOSS_IDS.filter((b) => FROM[b] <= Math.max(1, line));
/** One of the bosses met by this line. Depths, weeks, raids and side rides end with one of these. */
export function bossAt(line: number, seed: number): FoeId { const b = bossesBy(line); return b[(seed >>> 0) % b.length]; }
/** Who waits in a zone. Rides kept from before lines had their own bosses say nothing, and get who they always had. */
export const bossOf = (z: { boss?: FoeId; seed: number }): FoeId => z.boss ?? (["haulback", "choir", "lamplighter", "sexton"] as FoeId[])[z.seed % 4];
const WITH = new Map<string, { w: Partial<Record<FoeId, number>> }>();
/** The crowd of a zone: its mix, with the line's own enemy turning up far more often. */
export function mixOf(z: { mix: number; foe?: FoeId }): { w: Partial<Record<FoeId, number>> } {
  const m = MIXES[z.mix] ?? MIXES[0], f = z.foe; if (!f || f === "drifter") return m; const k = `${m.id}|${f}`; let out = WITH.get(k);
  if (!out) WITH.set(k, (out = { w: { ...m.w, [f]: Math.max((m.w[f] ?? 0) * 1.4, 0.7 + 2.6 / (f === "moth" ? 6 : FOES[f].cost)) } })); return out;
}
/** the line each rule can first turn up on */
export const RULE_AT: Record<RuleId, number> = { downpour: 3, blackout: 6, runners: 8, thinwalls: 10, fog: 12, whiteout: 14, restless: 18, lasttram: 20, spores: 21, scarce: 24 };
/** the line each job can first turn up on */
export const JOB_AT: Partial<Record<JobId, number>> = { power: 1, cell: 1, gather: 1, escort: 2, hold: 2, vault: 3, lamps: 3, hunt: 4, cart: 4, nest: 5, quiet: 6, still: 7, pit: 8 };
