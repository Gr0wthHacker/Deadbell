/** The Deep Line: what waits after line 30. Everything about it that can be read off a table is here: the strange conditions, the three offers before each depth, the landmark depths, how it climbs and what it pays.
 *  What the conditions do in the street is in strange.ts, the paying in deeppay.ts. All of it comes from the player's id and the depth, so the phone, a board and the server deal the same ride. */
import { BIOMES, type BiomeId, type FoeId, type RuleId } from "./data";
import { PTS, type Climb } from "./climb";
import { Rng, hashStr } from "./rng";

/** the level of a depth is this many more */
export const DEEP_FROM = 30;
export const depthOf = (level: number): number => Math.max(0, level - DEEP_FROM);

// ------------------------------------------------------------------ the strange conditions
export type OddId = "rise" | "spark" | "rearm" | "thinair" | "hunter" | "loudest" | "astray" | "thinskin" | "faced" | "leak" | "parade" | "ashes" | "farbell" | "ward" | "oddones";
export interface Odd { id: OddId; name: string; /** what it does, exactly */ line: string; /** what to do about it */ tip: string; /** 1 gives as much as it takes, 3 is the worst of them */ hard: 1 | 2 | 3; /** share of the score it adds */ score: number; /** the first depth it turns up on */ at: number; /** never beside these */ not?: OddId[]; /** never on a street with these rules */ bars?: RuleId[]; /** pictures that stand for it */ pic: string; glyph: string }
const O = (id: OddId, name: string, line: string, tip: string, hard: 1 | 2 | 3, at: number, pic: string, glyph: string, not?: OddId[], bars?: RuleId[]): Odd => ({ id, name, line, tip, hard, score: hard * 0.1, at, pic, glyph, ...(not ? { not } : {}), ...(bars ? { bars } : {}) });
/** What each number means in the street. The lines below quote them, and tests/deep.test.ts holds the two together. */
export const ODD = {
  rise: { wait: 2.2, bell: 9, hp: 0.4, room: 150 }, spark: { find: 14, secs: 22, near: 5.5, more: 1.25 }, rearm: { secs: 25, clear: 1.3 }, thinair: { hear: 0.5, see: 2 }, hunter: { at: 30, hp: 0.5 }, loudest: { over: 12, reach: 1.4, blast: 22, hold: 4, free: 2.6 },
  thinskin: { them: 1.7, you: 1.4 }, faced: { front: 1.05, back: 1.9, slow: 0.5, quick: 1.35, r: 15 }, leak: { drain: 0.006, floor: 0.25, give: 0.0012 }, parade: { first: 20, every: 50 }, ashes: { r: 0.9, secs: 2.2, dps: 15, most: 16 },
  farbell: { first: 25, every: 45, run: 8, quick: 1.55, daze: 4 }, ward: { r: 6, through: 0.28, cost: 3 }, oddones: { plain: 0.12, budget: 0.8 },
} as const;
export const ODDS: Record<OddId, Odd> = Object.fromEntries([
  O("rise", "They get up once", "Whoever falls gets up again, unless a bell is ringing close by", "Ring your bell in the middle of the fallen, or keep clear of where they lie", 3, 1, "foe_mender", "bell"),
  O("spark", "Every lamp is out", "Each one you put down lights the nearest lamp. They are weaker in its light", "Fight close to a lamp, and stay in its light", 1, 1, "rule_blackout", "endless", undefined, ["blackout", "fog"]),
  O("rearm", "Wound up again", "Drums, cars and pipes are ready again 25 seconds after they go off", "Learn where the drums stand, and lead them round again", 1, 1, "firebomb", "setoff"),
  O("thinair", "Thin air", "Sound carries half as far. They see twice as far", "Stay behind walls. Your guns wake far fewer of them, and bells reach only half as far", 2, 1, "foe_listener", "quiet", ["loudest"], ["fog"]),
  O("hunter", "Company", "A boss hunts you from the first stop. Its wounds stay until you put it down", "Lead it past drums and trams. It turns to bells like the rest", 3, 1, "foe_sexton", "boss"),
  O("loudest", "The loudest thing", "All of them turn to the loudest sound, even those after you", "A blast, an alarm or a bell takes all of them off you. A loud gun brings all of them", 1, 1, "siren", "noise", ["thinair"]),
  O("astray", "The tram goes astray", "When the job is done it stops somewhere else. Follow the arrow", "Keep a bell and a dash for the walk. If you miss it, it moves again", 2, 1, "mode_line", "tram", undefined, ["lasttram"]),
  O("thinskin", "Thin skin", "Everyone is hurt more easily, you and them", "Shoot first, from further off", 2, 1, "find_keenedge", "damage"),
  O("faced", "Do not turn your back", "They are slow in front of you and quick behind you", "Walk at them, or back away only as far as you must. Shooting at them counts as facing them", 2, 1, "foe_skitter", "dash"),
  O("leak", "A slow leak", "Your health runs down slowly. Each one you put down gives a little back", "Keep going. Standing about costs more than a fight", 2, 2, "medkit", "health"),
  O("parade", "A procession", "A long column crosses the street every 50 seconds", "Leave the column be, or lead it past a drum", 1, 2, "foe_drifter", "person"),
  O("ashes", "Hot ashes", "The ground burns for a moment where they fall", "Never stand where they fall. Lead the rest over it", 2, 2, "burner", "fire"),
  O("farbell", "A far bell", "Every 45 seconds it tolls. They run for 8, then stand dazed for 4", "Be behind a wall or on a drum by then, and hit them while they are dazed", 2, 3, "hand", "hand"),
  O("ward", "Looked after", "Shots hardly hurt the ones near a tough one. Take the tough one first", "Go round the crowd for the tough one. Blasts, fire and takedowns get through", 3, 3, "foe_wether", "lock"),
  O("oddones", "Only the odd ones", "Hardly a plain Drifter among them, and fewer in all", "Bring a gun for each kind, and look at who is there before you ring", 3, 4, "foe_stilt", "star"),
].map((o) => [o.id, o])) as Record<OddId, Odd>;
export const ODD_IDS = Object.keys(ODDS) as OddId[];
const beside = (a: OddId, b: OddId) => a !== b && !ODDS[a].not?.includes(b) && !ODDS[b].not?.includes(a);

/** how many come together: one on the first three depths, two to the ninth, three from there on */
export const oddsAt = (depth: number): 1 | 2 | 3 => (depth < 4 ? 1 : depth < 10 ? 2 : 3);

// ------------------------------------------------------------------ landmark depths
/** Every fifth depth has a name, the same one for everybody, and two bosses at its end or one that fights with both halves from the start. */
export interface Landmark { depth: number; name: string; line: string; /** who waits */ boss: FoeId; /** and who waits beside it */ pair?: FoeId; both?: true }
export const LANDMARK_NAMES = ["The Drowned Platform", "The Other Depot", "The Long Stair", "Where the Rails Meet", "The Ticket Hall", "Below the Map", "The Sleeping Engine", "No Daylight", "The Hanging Yard", "The Bottom Bell"] as const;
/** they share a street without getting in each other's way */
const PAIRS: [FoeId, FoeId][] = [["haulback", "choir"], ["lamplighter", "sexton"], ["choir", "postmaster"], ["sexton", "understudy"], ["haulback", "lamplighter"], ["postmaster", "sexton"], ["understudy", "choir"], ["diver", "lamplighter"]];
const BOTH: FoeId[] = ["signalman", "carousel", "diver", "hush", "postmaster", "understudy"];
export const isLandmark = (depth: number): boolean => depth > 0 && depth % 5 === 0;
export function landmarkAt(depth: number): Landmark | null {
  if (!isLandmark(depth)) return null; const k = depth / 5 - 1, n = LANDMARK_NAMES.length, round = Math.floor(k / n), name = LANDMARK_NAMES[k % n] + (round ? round === 1 ? ", lower down" : `, ${round} times lower` : "");
  if (k % 2 === 0) { const [boss, pair] = PAIRS[(k / 2) % PAIRS.length]; return { depth, name, boss, pair, line: "Two bosses wait at the end" }; }
  return { depth, name, boss: BOTH[((k - 1) / 2) % BOTH.length], both: true, line: "Its boss fights with everything it has from the start" };
}
export const deepName = (depth: number): string => landmarkAt(depth)?.name ?? `Depth ${depth}`;
/** what each of two bosses has of its health, and one with both halves */
export const LAND_HP = { pair: 0.58, both: 0.85 } as const;

// ------------------------------------------------------------------ three offers
export type PayId = "bronze" | "marks" | "gear" | "junk" | "gun" | "core";
export interface DeepPay { id: PayId; n: number }
/** One of three ways down. pays comes home the first time this depth is finished, and only then */
export interface DeepOffer { depth: number; i: number; odds: OddId[]; pays: DeepPay; /** where it starts and ends */ home: BiomeId; /** who hunts, when someone does */ hunter?: FoeId }
/** what the easiest, the middle and the hardest offer pay from */
const PAYS: PayId[][] = [["bronze", "marks"], ["gear", "junk"], ["gun", "core"]];
export function payOf(id: PayId, depth: number): DeepPay { const far = Math.min(20, depth); return { id, n: id === "bronze" ? 40 + far * 3 : id === "marks" ? 40 + far * 2 : id === "junk" ? (depth < 10 ? 2 : 3) : 1 }; }
const HUNTERS: FoeId[] = ["sexton", "haulback", "lamplighter", "understudy"];
/** Always the same three for one player and depth: they wait until the depth is finished, and are there again when it is ridden once more. No condition is in two of them. */
export function deepOffers(player: string, depth: number): DeepOffer[] {
  const d = Math.max(1, Math.floor(depth)), g = new Rng(hashStr(`${player}|deep|${d}`), "offers"), n = oddsAt(d), free = g.shuffle(ODD_IDS.filter((o) => ODDS[o].at <= d)), sets: OddId[][] = [[], [], []];
  // one at a time to each in turn, and never two of the worst to the same offer
  for (let k = 0; k < n; k++) for (const s of sets) { const worst = s.some((q) => ODDS[q].hard === 3), i = free.findIndex((o) => !(worst && ODDS[o].hard === 3) && s.every((q) => beside(o, q))), at = i >= 0 ? i : free.findIndex((o) => s.every((q) => beside(o, q))); if (at >= 0) s.push(...free.splice(at, 1)); }
  const homes = g.shuffle(BIOMES.map((b) => b.id)), hard = (s: OddId[]) => s.reduce((a, o) => a + ODDS[o].hard, 0), order = [0, 1, 2].sort((a, b) => hard(sets[a]) - hard(sets[b]) || a - b);
  return order.map((k, i) => { const odds = sets[k].sort((a, b) => ODDS[b].hard - ODDS[a].hard || ODD_IDS.indexOf(a) - ODD_IDS.indexOf(b)); return { depth: d, i, odds, pays: payOf(g.pick(PAYS[i]), d), home: homes[i], ...(odds.includes("hunter") ? { hunter: g.pick(HUNTERS) } : {}) }; });
}

// ------------------------------------------------------------------ how it climbs
const cut = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, v)), pow = (b: number, n: number) => { let r = 1; for (let i = 0; i < n; i++) r *= b; return r; };
/** Health and harm past line 30, next to line 30. Steep for six depths, then less and less: from the sixteenth on three in two hundred, and the rest of it is numbers, feet and strangeness. */
export const deepHp = (depth: number): number => pow(1.06, cut(depth, 0, 6)) * pow(1.04, cut(depth - 6, 0, 9)) * pow(1.015, Math.max(0, Math.min(2000, depth) - 15));
export const deepDmg = (depth: number): number => pow(1.035, cut(depth, 0, 6)) * pow(1.025, cut(depth - 6, 0, 9)) * pow(1.015, Math.max(0, Math.min(2000, depth) - 15));
/** What climb.ts is for a line. It starts from line 30 without its wall, and nothing in it ever stops growing, only ever more slowly. */
export function deepClimb(depth: number): Climb {
  const p = PTS[PTS.length - 1][1], up = (most: number, half: number) => (most * depth) / (depth + half), ease = [1, 1, 0.97, 0.9][oddsAt(depth)]; // one more strange thing comes with a little less of the rest, or the fourth and the tenth depth would each be a wall
  return { hp: p.hp * DEEP.hp * ease, dmg: p.dmg * DEEP.dmg * ease, crowd: p.crowd * (1 + up(0.7, 34)), odd: p.odd * (1 + up(1.6, 34)), quick: p.quick * (1 + up(0.32, 46)), mend: p.mend * (1 - up(0.35, 40)), nerve: p.nerve * DEEP.nerve, gear: DEEP.gear };
}
export const DEEP = { hp: 0.95, dmg: 0.88, nerve: 1, gear: 0.6 };

// ------------------------------------------------------------------ better finds further out
/** 0 on the first depth, half at the twelfth, never quite 1 */
export const deepLuck = (depth: number): number => (depth < 1 ? 0 : depth / (depth + 12));
/** titles and plates for the first time a depth is finished. Worn, and nothing else */
export const DEEP_MARKS = [5, 10, 20, 30, 50] as const;
export const DEEP_TITLES: Record<number, { id: string; name: string }> = { 5: { id: "deep_5", name: "Low Rider" }, 10: { id: "deep_10", name: "Deep Ringer" }, 20: { id: "deep_20", name: "Lamp in the Dark" }, 30: { id: "deep_30", name: "Past the Map" }, 50: { id: "deep_50", name: "Bottom Bell" } };

