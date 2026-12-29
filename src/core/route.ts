/** Runs: which zones are offered, what each is worth, and what comes home. Deterministic from the seed. */
import { climb, crewed } from "./climb";
import { bossAt, JOB_AT, LINES, lineOf, RULE_AT } from "./lines";
import { payMarks, type Won } from "./marks";
import { copyKit, gunOf, gunsIn, junkIn, nameOf, newKit, plain, sameGun, unsaved, type Build, type Kit, type PartId } from "./parts";
import { verdict } from "./compare";
import { lookOf, newPerson, PEOPLE_ROOM, teach, type Mate, type Person } from "./people";
import { FLAT_STATS, type Stats, type ZoneConfig, type ZoneResult } from "./contract";
import { GADGETS, BELL_IDS, BIOMES, GADGET_IDS, MIXES, RINGERS, RINGER_IDS, ROUTE_JOBS, RULE_IDS, WEAPON_IDS, type BellId, type BiomeId, type GadgetId, type JobId, type RingerId, type RuleId, type WeaponId } from "./data";
import type { ZoneSpec } from "./gen/zone";
import { noteZone, stampsDue } from "./book";
import { FIRST, LAYOUT, layoutsAt, MOOD_IDS, MOODS, placeAt, type MoodId } from "./levels";
import { payRanks, type PowerRank } from "./ranks";
import { addPoints, payEarned, ridePoints } from "./looks";
import { Rng, hashStr } from "./rng";
import { buildOf, isTool, itemName, levelCap, makeDrop, SET_IDS, setBuild, SLOT_IDS, tierOfLine, slotName, type Item, type SlotId } from "./gear";
import { askAlong, bellPool, bronzeAt, capStats, computeStats, crewOf, findRerolls, foeDmg, foeHp, gadgetPool, item, levelFromXp, NO_HALL, JUNK_ROOM, payFactor, power, POWER_ONE, powerOf, rankFromXp, recommendedPower, routeCards, stopHeal, storeJunk, weaponPool, workContracts, yieldAt, zoneXp, type ContractDef, type DirectorMemory, type HallBonus, type Save } from "./meta";
import { nextRider, usedTrial, welcome } from "./ringers";
import { packRun, type SupplyId } from "./shop";
import { isMode, junkChoice, MODES, modePay, modesOf, noteLine, type ModeId, type ModePay } from "./modes";
import { bracketOf, BRACKETS, warStops, type BracketId, type WarStop } from "./guild";
import { deepClimb, deepOffers, depthOf, landmarkAt, ODDS, type DeepOffer } from "./deep";
import { payDeep, type DeepWon } from "./deeppay";

export type Mode = "line" | "single" | "deep" | "daily" | "weekly" | "night" | "war" | "raid" | ModeId;
export const MODE_NAME: Record<Mode, string> = { line: "Line", single: "Single stop", deep: "Deep Line", daily: "Daily Bell", weekly: "Weekly Line", night: "Long Night", war: "Bell War", raid: "Guild raid", junk: MODES.junk.name, watch: MODES.watch.name, cavein: MODES.cavein.name, quiet: MODES.quiet.name, bosses: MODES.bosses.name };

export interface Offer { spec: ZoneSpec; rec: number; reward: SlotId | "core" | null }
export interface Run {
  v: 1; /** marks Power on the scale where a new player has 1,000. Older runs have no mark */ ps?: 10; id: string; mode: Mode; seed: number;
  /** line 1-30, or 30 + depth in the Deep Line */
  level: number;
  stop: number; stops: number;
  ringer: RingerId; /** the one free ride with a sold Ringer */ trial?: true; stats: Stats; power: number; pool: WeaponId[]; heal: number; cards: number;
  /** carried between stops */
  weapons: WeaponId[]; bell: BellId; gadget: GadgetId | null; finds: string[]; lv: number; xp: number; rerolls: number; hp: number; /** what is welded to what, and the bag */ kit?: Kit; /** what was carried when the last finished stop ended: this comes home whatever happens */ safe?: Kit; /** guns from home as they left it. Missing in rides from before guns came home */ took?: Build[]; /** who rides along */ crew?: Mate[]; /** who of them was hurt on this ride, by id */ crewDown?: number[]; /** finished stops each one rode, by id */ crewStops?: Record<number, number>;
  /** who set out, once someone else took over */ first?: { ringer: RingerId; power: number }; /** changes of Ringer between stops: from which stop on, who, and what they are worth */ moves?: { at: number; ringer: RingerId; stats: Stats; power: number }[];
  equal: boolean; board: string | null; key: string;
  memory: DirectorMemory; offers: Offer[]; picked: number[];
  /** one entry per zone played: enough to replay the run */
  played: { offer: Offer; result: ZoneResult; inputs: string }[];
  current: Offer | null; over: "" | "cleared" | "home" | "down";
  /** Deep Line: rule the player chose for this depth */
  extraRule: RuleId | null; /** Deep Line: which of the three offers was taken, see deep.ts. Rides from before there were any have a rule instead */ pact?: DeepOffer; routeRerolls: number; /** streets offered so far, so a line shows new ones first */ dealt?: string[]; /** the box the depot sends ahead after falls in a row, see fell.ts */ help?: number;
  /** supplies from the scrap shop used on this ride. Line rides only */ pack?: SupplyId[];
}

// ------------------------------------------------------------------ calendar, all in UTC
export function dayKey(ms: number): string {
  const d = new Date(ms);
  return `${d.getUTCFullYear()}-${String(d.getUTCMonth() + 1).padStart(2, "0")}-${String(d.getUTCDate()).padStart(2, "0")}`;
}
export function weekKey(ms: number): string { // ISO week
  const d = new Date(ms);
  const t = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate());
  const dow = (d.getUTCDay() + 6) % 7;
  const thu = t + (3 - dow) * 864e5, y = new Date(thu).getUTCFullYear();
  const w = 1 + Math.floor((thu - Date.UTC(y, 0, 1)) / (7 * 864e5));
  return `${y}-W${String(w).padStart(2, "0")}`;
}
/** 0 is Monday */
export function weekday(ms: number): number { return (new Date(ms).getUTCDay() + 6) % 7; }
export function msToNextDay(ms: number): number { return 864e5 - (ms % 864e5); }

// ------------------------------------------------------------------ variety director
const biomeAt = Object.fromEntries(BIOMES.map((b) => [b.id, placeAt(b.id)])) as Record<BiomeId, number>;
const mixAt = [1, 1, 2, 2, 3, 2, 3, 5, 5, 7, 9, 11, 13, 16, 19, 22];
export function emptyMemory(): DirectorMemory { return { last: [], seen: {} }; }
export function remember(m: DirectorMemory, s: ZoneSpec): void {
  m.last.push({ biome: s.biome, job: s.job, rules: [...s.rules], mix: s.mix, time: s.time, layout: s.layout, mood: s.mood });
  if (m.last.length > 8) m.last.shift();
  for (const k of [`b:${s.biome}`, `l:${s.layout ?? FIRST[s.biome]}`, `j:${s.job}`, `m:${s.mix}`, ...s.rules.map((r) => `r:${r}`)]) m.seen[k] = Math.min(999, (m.seen[k] ?? 0) + 1);
}
/** What a zone has to be. Whatever is left out is dealt by chance. */
export interface Wish { job?: JobId; rule?: RuleId | null; biome?: BiomeId; layout?: string; mood?: MoodId; /** goals it leans on */ jobs?: readonly JobId[]; /** not in this place */ away?: BiomeId; /** streets and goals this ride has had */ not?: readonly string[]; had?: readonly JobId[] }
export function pickZone(g: Rng, m: DirectorMemory, level: number, taken: ZoneSpec[], force?: Wish): ZoneSpec {
  const last2 = m.last.slice(-2).map((z) => z.biome), last6 = m.last.slice(-6);
  const fresh = (k: string) => (m.seen[k] ? 1 / (1 + 0.12 * m.seen[k]) : 3);
  const recent = (f: (z: DirectorMemory["last"][number]) => boolean) => m.last.reduce((n, z, i) => (f(z) ? n + (i + 1) / m.last.length : n), 0);
  const inTaken = (b: BiomeId) => taken.some((t) => t.biome === b);
  const not = force?.not ?? [], can = BIOMES.filter((b) => biomeAt[b.id] <= level && b.id !== force?.away && !(force?.rule && clash(force.rule, [], b.id, "power")) && layoutsAt(b.id, level).some((l) => !not.includes(l.id)));
  let biomes = can.filter((b) => !last2.includes(b.id) && !inTaken(b.id));
  if (!biomes.length) biomes = can.filter((b) => m.last.at(-1)?.biome !== b.id && !inTaken(b.id));
  if (!biomes.length) biomes = can.filter((b) => m.last.at(-1)?.biome !== b.id);
  if (!biomes.length) biomes = can.length ? can : BIOMES.filter((b) => biomeAt[b.id] <= level);
  const biome = (force?.layout ? LAYOUT[force.layout].biome : force?.biome) ?? g.weighted(biomes, (b) => fresh(`b:${b.id}`) / (1 + recent((z) => z.biome === b.id))).id;
  const fits = (j: JobId) => JOB_AT[j]! <= level && !(force?.rule && clash(force.rule, [], biome, j)) && !(force?.mood && moodFits(force.mood, biome, "power", force.layout) && !moodFits(force.mood, biome, j, force.layout)); // a mood this street can't have says nothing about its goals
  let jobs = ROUTE_JOBS.filter((j) => fits(j) && !last6.some((z) => z.biome === biome && z.job === j) && !taken.some((t) => t.job === j) && !force?.had?.includes(j));
  if (!jobs.length) jobs = ROUTE_JOBS.filter((j) => fits(j) && !taken.some((t) => t.job === j) && !force?.had?.includes(j));
  if (!jobs.length) jobs = ROUTE_JOBS.filter((j) => fits(j) && !taken.some((t) => t.job === j)); if (!jobs.length) jobs = ROUTE_JOBS.filter((j) => JOB_AT[j]! <= level);
  const job = force?.job ?? g.weighted(jobs, (j) => ((force?.jobs?.includes(j) ? 4 : 1) * fresh(`j:${j}`)) / (1 + 1.5 * recent((z) => z.job === j)));
  const mix = g.weighted(MIXES.map((_, i) => i).filter((i) => mixAt[i] <= level), (i) => fresh(`m:${i}`) / (1 + 1.5 * recent((z) => z.mix === i)));
  const known = RULE_IDS.filter((r) => RULE_AT[r] <= level).length, pRule = (level < 9 ? 0.6 : 0.8) * Math.min(1, known ? 0.35 + 0.16 * known : 0); // while there are few rules, most streets have none
  const rules: RuleId[] = force?.rule && !clash(force.rule, [], biome, job) ? [force.rule] : [];
  const n = (g.chance(pRule) ? 1 : 0) + (level >= 9 && g.chance(0.28) ? 1 : 0);
  while (rules.length < n) {
    const ok = RULE_IDS.filter((r) => RULE_AT[r] <= level && !rules.includes(r) && !clash(r, rules, biome, job)); if (!ok.length) break;
    rules.push(g.weighted(ok, (r) => fresh(`r:${r}`) / (1 + 2 * recent((z) => z.rules.includes(r)))));
  }
  const times = [0, 1, 2, 3];
  const time = rules.includes("blackout") ? 3 : g.weighted(times, (t) => 1 / (1 + 1.5 * recent((z) => z.time === t)));
  const every = layoutsAt(biome, level), open = every.some((l) => !not.includes(l.id)) ? every.filter((l) => !not.includes(l.id)) : every, unused = open.filter((l) => !taken.some((t) => (t.layout ?? FIRST[t.biome]) === l.id)), rested = unused.filter((l) => !m.last.slice(-3).some((z) => (z.layout ?? FIRST[z.biome]) === l.id)), plans = rested.length ? rested : unused.length ? unused : open, layout = force?.layout ? force.layout : plans.length ? g.weighted(plans, (l) => (fresh(`l:${l.id}`) * (l.at >= level - 1 && level > 1 ? 1.6 : 1)) / (1 + 3 * recent((z) => z.layout === l.id))).id : FIRST[biome];
  const odd = MOOD_IDS.filter((k) => k !== "plain" && MOODS[k].at <= level && !taken.some((t) => t.mood === k) && moodFits(k, biome, job, layout)); // a street with a character of its own, on about a third of the cards
  const mood = force?.mood && moodFits(force.mood, biome, job, layout) ? force.mood : odd.length && g.chance(0.38 * Math.min(1, 0.4 + 0.15 * MOOD_IDS.filter((k) => MOODS[k].at <= level).length)) ? g.weighted(odd, (k) => 1 / (1 + 2 * recent((z) => z.mood === k))) : "plain";
  return { seed: g.u32(), biome, job, rules, line: level, mix, time, layout, mood };
}
/** a big gather needs things to set off, and some places have no pipes or no parked cars */
const moodFits = (k: MoodId, b: BiomeId, j: JobId, l?: string) => !(k === "bare" && (j === "gather" || j === "boss")) && !(k === "jam" && (b === "pinewood" || (b === "galleria" && l !== "garage"))) && !(k === "pipes" && b === "pinewood") && !(k === "wet" && b === "pinewood");
function clash(r: RuleId, have: RuleId[], biome: BiomeId, job: JobId): boolean {
  const pair = (a: RuleId, b: RuleId) => (r === a && have.includes(b)) || (r === b && have.includes(a));
  if (pair("downpour", "whiteout") || pair("blackout", "fog") || pair("restless", "lasttram")) return true;
  if (biome === "galleria" && (r === "downpour" || r === "whiteout" || r === "fog")) return true;
  if (r === "lasttram" && (job === "boss" || job === "vault" || job === "endless")) return true;
  return false;
}
/** Share of all setups that repeat the one before. Used by the tests. */
export function makeOffers(run: Run): Offer[] {
  const out = draw(run), l = run.level;
  for (const { spec: z } of out) { z.stop = run.stop; if (z.job === "boss") z.boss = run.mode === "line" ? lineOf(l).boss : bossAt(l, z.seed); if (run.mode === "line" || run.mode === "single") z.foe = lineOf(l).foe; else if (run.mode === "deep") goDeep(run, z); }
  if (run.mode === "line") run.dealt = [...(run.dealt ?? []), ...out.map((o) => o.spec.layout!)]; return out;
}
/** Makes a street part of the depth it is on: what is strange there, who hunts and who waits */
function goDeep(run: Run, z: ZoneSpec): void {
  const d = depthOf(run.level), p = run.pact, land = landmarkAt(d); z.foe = LINES[z.seed % LINES.length].foe; z.depth = d; if (z.job === "boss" && land) z.boss = land.boss; if (!p) return;
  z.odds = [...p.odds]; z.rules = z.rules.filter((r) => !p.odds.some((o) => ODDS[o].bars?.includes(r))); if (z.time !== 3 && p.odds.includes("spark")) z.time = 3; if (p.hunter && z.job !== "boss") z.hunter = p.hunter;
}
/** The stops of a line. It begins on its own street and ends at home, in a street kept back for its boss; most cards between are at home too, one is elsewhere. Its rule and its mood are on the first card and on one later stop. Which streets, goals and stops is up to the seed. */
function dealLine(run: Run, g: Rng): ZoneSpec[] {
  const L = lineOf(run.level), p = new Rng(run.seed, "line"), had = run.played.map((q) => q.offer.spec.layout ?? FIRST[q.offer.spec.biome]), jobs = run.played.map((q) => q.offer.spec.job), homes = layoutsAt(L.home, run.level).map((l) => l.id), rest = homes.filter((l) => l !== L.first);
  const end = rest.length ? p.pick(rest) : "", apart = p.int(1, 2), ruled = p.int(1, 2), moody = p.int(1, 2), out: ZoneSpec[] = [], all = BIOMES.flatMap((b) => layoutsAt(b.id, run.level).map((l) => l.id)), dealt = run.dealt ?? [];
  if (run.stop === run.stops - 1) {
    const left = homes.filter((l) => !had.includes(l)), layout = left.includes(end) ? end : left.includes(L.first) ? L.first : left[0] ?? all.find((l) => !had.includes(l));
    return [pickZone(g, run.memory, Math.max(run.level, 2), [], { job: "boss", not: had, ...(layout ? { layout } : {}), ...(L.rule && p.chance(0.4) ? { rule: L.rule } : {}) })];
  }
  let held = [...had, end]; if (all.filter((l) => !held.includes(l)).length < Math.min(2, run.cards)) held = had;
  const n = Math.min(run.cards, all.filter((l) => !held.includes(l)).length);
  for (let i = 0; i < n; i++) {
    const not = [...held, ...out.map((z) => z.layout!)], free = homes.filter((l) => !not.includes(l)), unseen = free.filter((l) => !dealt.includes(l)), at = unseen.length ? unseen : free, own = !run.stop && i === (run.memory.seen[`l:${L.first}`] ? n - 1 : 0), away = own ? false : run.stop ? run.stop === apart && i === n - 1 : homes.length < 5;
    const home = own ? L.first : !away && at.length ? g.weighted(at, (l) => (run.memory.seen[`l:${l}`] ? 1 / (1 + 0.12 * run.memory.seen[`l:${l}`]) : 3)) : "", w: Wish = { jobs: L.jobs, not, had: jobs };
    if (L.rule && (own || run.stop === ruled)) w.rule = L.rule; if (L.mood && (own || run.stop === moody)) w.mood = L.mood;
    if (home) w.layout = home; else if (BIOMES.some((b) => b.id !== L.home && layoutsAt(b.id, run.level).some((l) => !not.includes(l.id)))) w.away = L.home;
    out.push(pickZone(g, run.memory, run.level, out, w));
  }
  return out;
}
function draw(run: Run): Offer[] {
  const g = new Rng(run.seed, `stop${run.stop}.${run.routeRerolls}`);
  const boss = run.stop === run.stops - 1 && (run.mode === "line" || run.mode === "deep" || run.mode === "weekly");
  if (run.mode === "raid" || boss) {
    const z = run.mode === "line" ? dealLine(run, g)[0] : pickZone(g, run.memory, Math.max(run.level, 2), [], { job: "boss", ...(run.pact ? { biome: run.pact.home } : {}) });
    return [{ spec: z, rec: recommendedPower(run.level), reward: run.equal ? null : "core" }];
  }
  if (isMode(run.mode)) {
    const z = pickZone(g, run.memory, run.level, [], { job: MODES[run.mode].job }); z.rules = []; z.mood = "plain"; z.play = run.mode;
    if (run.mode === "watch" || run.mode === "bosses") z.mood = "loaded"; return [{ spec: z, rec: recommendedPower(run.level), reward: null }];
  }
  if (run.mode === "night") {
    const z = pickZone(g, run.memory, run.level, [], { job: "endless" });
    z.rules = z.rules.filter((r) => r !== "lasttram");
    return [{ spec: z, rec: recommendedPower(run.level), reward: null }];
  }
  if (run.mode === "daily") return [{ spec: pickZone(g, run.memory, run.level, []), rec: 0, reward: null }];
  const out: Offer[] = [], slots = g.shuffle([...SLOT_IDS]);
  // the very first stop teaches: breakers, no rule, plain crowds
  if (run.mode === "line" && run.level === 1 && run.stop === 0 && !run.memory.last.length) { const z = pickZone(g, run.memory, 1, [], { job: "power", rule: null }); z.biome = "oldtown"; z.layout = "square"; z.mood = "plain"; z.time = 0; z.mix = 0; return [{ spec: z, rec: recommendedPower(1), reward: slots[0] }]; }
  if (run.mode === "line") return dealLine(run, g).map((z, i) => ({ spec: z, rec: recommendedPower(run.level), reward: slots[i % slots.length] }));
  for (let i = 0; i < run.cards; i++) {
    const z = pickZone(g, run.memory, run.level, out.map((o) => o.spec), run.extraRule ? { rule: run.extraRule } : run.pact ? { ...(run.pact.odds.includes("spark") ? { had: ["lamps"] as JobId[] } : {}), ...(!i && !run.stop ? { biome: run.pact.home } : {}) } : undefined);
    out.push({ spec: z, rec: recommendedPower(run.level), reward: run.equal ? null : slots[i % slots.length] });
  }
  return out;
}
/** Later stops in a line press a little harder; the terminus most of all. */
const STOP_K = [0.88, 0.96, 1.04, 1.1];

// ------------------------------------------------------------------ starting a run
export interface StartOptions {
  mode: Mode; level?: number; now: number; seed?: number; hall?: HallBonus;
  /** Bell War: which stop, and the pairing's key */
  war?: { stop: WarStop; bracket: BracketId }; raid?: { bracket: BracketId; tier: number };
  /** Deep Line: which of the three offers, 0 to 2 */ pact?: number; weapon?: WeaponId;
}
/** Side rides follow the player's strength: the hardest line that is still an even fight, a few below the open one at most. */
export function sideLevel(save: Save, pw: number): number { const top = Math.min(30, save.lineOpen); let l = top; while (l > Math.max(1, top - 4) && pw < recommendedPower(l) * 0.97) l--; return l; }
export function startRun(save: Save, o: StartOptions): Run {
  const day = dayKey(o.now), week = weekKey(o.now);
  const equal = o.mode === "daily" || o.mode === "weekly";
  let seed = (o.seed ?? hashStr(`${save.id}|${save.stats.runs}|${o.mode}`)) >>> 0;
  let level = Math.max(1, o.level ?? save.lineOpen), stops = 1, key = "", board: string | null = null, cards = routeCards(save);
  const guest = o.mode === "line" && nextRider(save) !== save.ringer ? nextRider(save) : null; let stats = computeStats(save, o.hall ?? NO_HALL, guest ?? save.ringer), pw = powerOf(stats);
  const br = bracketOf(pw);
  const t1 = item(save, "tool"), t2 = item(save, "tool2"), b = item(save, "bell");
  let ringer = guest ?? save.ringer, weapons = [o.weapon ?? (t1?.kind as WeaponId) ?? RINGERS[ringer].weapon, (t2?.kind as WeaponId) ?? "crossbow"] as WeaponId[];
  // guns from home come as they are, welds and all, two of a kind too. What fills an empty hand is a loaner
  const took: Build[] = [], hand = (t: Item | null, w: WeaponId): Build => { if (!t || t.kind !== w) return { ...plain(w), own: 0 }; took.push(buildOf(t)); return buildOf(t); };
  const hands: Build[] = [hand(t1, weapons[0]), hand(t2, weapons[1])], ask = crewOf(save);
  if (weapons[0] === weapons[1] && took.length < 2) { const i = hands[1].own && !o.weapon ? 0 : 1; if (hands[i].own) took.pop(); weapons[i] = weaponPool(save).find((w) => w !== weapons[1 - i]) ?? "crossbow"; hands[i] = { ...plain(weapons[i]), own: 0 }; }
  let along = ask, bell = (b?.kind as BellId) ?? "hand", gadget: GadgetId | null = save.gadget, pool = weaponPool(save), rerolls = findRerolls(save), memory: DirectorMemory = JSON.parse(JSON.stringify(save.director));
  switch (o.mode) {
    case "line": stops = 4; level = Math.min(level, 30, save.lineOpen); break;
    case "deep": stops = 4; level = 30 + Math.max(1, (o.level ?? 31) - 30); board = "deep"; key = br; break;
    case "single": level = Math.min(level, 30, save.lineOpen); break;
    case "junk": case "watch": case "cavein": case "quiet": case "bosses": level = sideLevel(save, pw); key = day; if (o.mode === "quiet") along = []; break; // nobody shoots on a quiet round
    case "daily": seed = hashStr("daily|" + day); level = 6 + (seed % 5); key = day; board = "daily"; cards = 1; break;
    case "weekly": seed = hashStr("weekly|" + week); level = 9 + (seed % 5); stops = 4; key = week; board = "weekly"; cards = 1; break;
    case "night": seed = hashStr(`night|${week}|${br}`); level = BRACKETS[br].level; key = `${week}|${br}`; board = "night"; memory = emptyMemory(); break;
    case "war": {
      const w = o.war!; seed = w.stop.spec.seed; level = BRACKETS[w.bracket].level; board = "war"; key = `${week}|${w.stop.i}`;
      stats = capStats(stats, BRACKETS[w.bracket].top); pw = powerOf(stats); break;
    }
    case "raid": seed = hashStr(`raid|${week}|${o.raid!.tier}`); level = Math.max(1, BRACKETS[o.raid!.bracket].level - 1 + o.raid!.tier); board = "raid"; key = `${week}`; memory = emptyMemory(); break;
  }
  if (equal) {
    const g = new Rng(seed, "kit");
    memory = emptyMemory();
    ringer = g.pick(RINGER_IDS); const w = g.shuffle([...WEAPON_IDS]); weapons = [w[0], w[1]]; bell = g.pick(BELL_IDS); gadget = g.pick(GADGET_IDS);
    stats = { ...FLAT_STATS }; pw = POWER_ONE; pool = [...WEAPON_IDS]; rerolls = 1;
  }
  const run: Run = {
    v: 1, ps: 10, id: `${o.mode}-${seed.toString(36)}-${save.stats.runs}`, mode: o.mode, seed, level, stop: 0, stops, ringer, stats, power: pw, pool,
    heal: equal ? 0.35 : stopHeal(save), cards,
    weapons, bell, gadget, finds: [], lv: 0, xp: 0, rerolls, hp: 1, equal, board, key, memory, offers: [], picked: [], played: [], current: null, over: "",
    extraRule: null, routeRerolls: 0,
  };
  if (!equal) { run.kit = { ...newKit([]), builds: hands }; run.took = took; if (along.length) run.crew = along.map(mateIn); }
  if (o.mode === "line") { const m = modesOf(save); if (m.line === level && m.falls >= 2) run.help = Math.min(2, m.falls - 1); }
  if (o.mode === "deep") run.pact = deepOffers(save.id, depthOf(level))[Math.max(0, Math.min(2, Math.floor(Number(o.pact)) || 0))];
  if (guest) run.trial = true; if (o.mode === "line") packRun(run, save.shop.kit);
  run.offers = o.mode === "war" ? [{ spec: o.war!.stop.spec, rec: recommendedPower(level), reward: null }] : makeOffers(run);
  return run;
}
/** Runs kept from before Power was ten times larger: lifts their Power numbers once, in place. */
export function liftRun(run: Run): Run {
  const o = run as Run & { mate?: Mate; mateDown?: boolean }; if (o.mate) { run.crew = [{ ...o.mate, look: lookOf(o.mate.name, o.mate.id) }]; if (o.mateDown) run.crewDown = [o.mate.id]; run.crewStops = { [o.mate.id]: run.played.filter((p) => p.result.cleared).length }; delete o.mate; delete o.mateDown; }
  if (run.ps === 10) return run;
  const up = (o: Offer | null) => { if (o) o.rec *= 10; };
  run.power *= 10; run.offers.forEach(up); run.played.forEach((p) => up(p.offer)); up(run.current); run.ps = 10;
  return run;
}
/** Swap the route cards for new ones. Returns false when none are left. */
export function rerollRoute(run: Run, allowed: number): boolean {
  if (run.equal || run.current || run.routeRerolls >= allowed || run.offers.length < 2) return false;
  run.routeRerolls++; run.offers = makeOffers(run);
  return true;
}
const mateIn = (p: Person): Mate => ({ id: p.id, name: p.name, look: p.look, trade: p.trade, lv: p.lv });
/** Who gets off at the next stop: the crew, less whoever is hurt. Nobody on equal-kit boards. */
export const crewNow = (run: Run): Mate[] => (run.equal ? [] : (run.crew ?? []).filter((m) => !run.crewDown?.includes(m.id)));
/** Between stops people can get on and off, on any ride that takes a crew at all. */
export const canCrew = (run: Run): boolean => !run.equal && run.mode !== "quiet" && !run.current && !run.over && run.stop > 0;
/** Swaps the crew between stops: id gets on, -id gets off, 0 clears it. Whoever was hurt on this ride waits on the tram. Home remembers the choice. Returns why not, or "". */
export function swapCrew(run: Run, save: Save, id: number): string {
  if (!canCrew(run)) return "Nobody can get on or off now"; if (id > 0 && run.crewDown?.includes(id)) return `${save.people.find((p) => p.id === id)?.name ?? "They"} is hurt and waits on the tram`;
  for (const q of run.crewDown ?? []) if (id > 0) save.crew = save.crew.filter((x) => x !== q); const why = askAlong(save, id); if (why) return why;
  run.crew = [...(run.crew ?? []).filter((m) => run.crewDown?.includes(m.id)), ...crewOf(save).filter((p) => !run.crewDown?.includes(p.id)).map(mateIn)]; return "";
}
/** Between stops anyone at the depot can take over. Never on equal-kit boards, on a free ride with someone, or where there is only one stop. */
export const canSwitch = (run: Run): boolean => !run.equal && !run.trial && !run.current && !run.over && run.stops > 1;
/** Hands the ride to someone else. Guns, finds and the share of health left stay. Only what comes from the Ringer changes: their level, and what they are good at. */
export function switchRinger(run: Run, save: Save, hall: HallBonus, id: RingerId): string {
  if (!RINGER_IDS.includes(id) || !save.ringersOwned.includes(id)) return `${RINGERS[id]?.name ?? "They"} is not at the depot yet`;
  if (!canSwitch(run)) return "Nobody can take over on this ride";
  if (id === run.ringer) return "";
  const a = computeStats(save, hall, run.ringer) as unknown as Record<string, number>, b = computeStats(save, hall, id) as unknown as Record<string, number>, was = run.stats as unknown as Record<string, number>, now: Record<string, number> = { ...was };
  // supplies and caps already sit in the ride's numbers, so the difference between the two goes on top of them
  for (const k of Object.keys(b)) if (typeof was[k] === "number" && a[k] !== b[k]) now[k] = k === "crit" || k === "resist" || k === "luck" || k === "gadget" || !a[k] ? Math.max(0, was[k] + b[k] - (a[k] ?? 0)) : was[k] * (b[k] / a[k]);
  const power = Math.round(run.power * powerOf(b as unknown as Stats) / powerOf(a as unknown as Stats));
  takeOver(run, { ringer: id, stats: now as unknown as Stats, power });
  return "";
}
/** puts a Ringer in charge from the next stop on, and notes it so the ride plays back the same */
export function takeOver(run: Run, m: { ringer: RingerId; stats: Stats; power: number }): void {
  run.first ??= { ringer: run.ringer, power: run.power }; run.ringer = m.ringer; run.stats = { ...m.stats }; run.power = m.power;
  run.moves = [...(run.moves ?? []).filter((x) => x.at !== run.stop), { at: run.stop, ringer: m.ringer, stats: { ...m.stats }, power: m.power }];
}
/** who rode a stop */
export const riderAt = (run: Run, stop: number): RingerId => { let who = run.first?.ringer ?? run.ringer; for (const m of run.moves ?? []) if (m.at <= stop) who = m.ringer; return who; };
/** the most Power any stop was ridden with, so handing over to someone weaker at the last stop pays nothing extra */
export const ridePower = (run: Run): number => { const n = run.played.length; if (!run.first || !n) return run.power; let top = 0, now = run.first.power; for (let i = 0; i < n; i++) { now = run.moves?.find((m) => m.at === i)?.power ?? now; top = Math.max(top, now); } return top; };
export function pickOffer(run: Run, i: number): ZoneConfig {
  const o = run.offers[Math.max(0, Math.min(run.offers.length - 1, i))];
  run.current = o; run.picked.push(run.offers.indexOf(o));
  return configFor(run, o);
}
export function configFor(run: Run, o: Offer): ZoneConfig {
  const k = run.stops > 1 ? STOP_K[Math.min(3, run.stop)] : 1;
  const flat = run.equal ? 1 + 0.12 * run.stop : 0; // equal-kit runs use fixed strength
  const with_ = crewNow(run), tough = crewed(run.level, with_.length);
  return {
    spec: o.spec, ringer: run.ringer, weapons: [...run.weapons], bell: run.bell, gadget: run.gadget, ...(run.kit ? { kit: copyKit(run.kit) } : {}), ...(run.took && !run.equal ? { keeps: true } : {}), ...(with_.length ? { crew: with_.map((m) => ({ ...m })) } : {}), finds: [...run.finds], level: run.lv, xp: run.xp, rerolls: run.rerolls,
    hp: run.hp, stats: { ...run.stats }, foeHp: run.equal ? flat : foeHp(run.level) * k * tough.hp, foeDmg: run.equal ? flat : foeDmg(run.level) * k * tough.dmg, ranked: run.board !== null, pool: [...run.pool], ...(run.help && !run.stop ? { help: run.help } : {}), ...(run.pact?.hunter ? { hunt: run.played.at(-1)?.result.hunter ?? 1 } : {}),
  };
}
/** Folds a finished zone into the run. Sets run.over when the run ends. */
export function applyResult(run: Run, r: ZoneResult, inputs = ""): void {
  if (!run.current) throw new Error("no zone in play");
  run.played.push({ offer: run.current, result: r, inputs });
  remember(run.memory, run.current.spec);
  run.current = null;
  run.finds = [...r.finds]; run.lv = r.level; run.xp = r.xp; run.rerolls = r.rerolls; run.weapons = [...r.weapons]; if (r.kit) run.kit = copyKit(r.kit); if (r.crewDown?.length) run.crewDown = [...new Set([...(run.crewDown ?? []), ...r.crewDown])]; for (const m of crewNow(run)) (run.crewStops ??= {})[m.id] = (run.crewStops[m.id] ?? 0) + (r.cleared ? 1 : 0); for (const id of r.crewDown ?? []) (run.crewStops ??= {})[id] = (run.crewStops[id] ?? 0) + (r.cleared ? 1 : 0); run.bell = r.bell; run.gadget = r.gadget;
  if (!r.cleared) { run.over = run.mode === "night" ? "cleared" : "down"; return; }
  run.stop++; if (run.kit) run.safe = copyKit(run.kit);
  run.hp = Math.min(1, r.hp + run.heal * run.stats.heal * (run.equal ? 1 : run.mode === "deep" ? deepClimb(depthOf(run.level)).mend : climb(run.level).mend));
  if (run.stop >= run.stops) { run.over = "cleared"; return; }
  run.offers = makeOffers(run);
}
/** Ride home with what has been earned. Allowed between stops, never on equal-kit boards. */
export function rideHome(run: Run): boolean {
  if (run.over || run.current || run.stop === 0) return false;
  run.over = "home";
  return true;
}
export function runScore(run: Run): number { return run.played.reduce((n, p) => n + p.result.score, 0); }

// ------------------------------------------------------------------ coming home
export interface Haul {
  power: { before: number; after: number };
  xp: number; level: { before: number; after: number }; rank: { before: number; after: number };
  scrap: number; bronze: number; meds: number; cores: number; marks: number; rescued: number;
  items: { item: Item; name: string; slot: string; lucky: boolean }[]; pity: number; /** Lord sets this ride earned */ lords?: string[];
  /** Power ranks reached and paid by this run */ ranks: PowerRank[]; /** new stamps waiting in the field book after this run */ stamps: number;
  /** guns found on the ride that are yours now, and your own that came back changed */ guns: { item: Item; name: string; isNew: boolean; better: boolean }[];
  /** junk brought home, people who came along, and what a fall cost */ junk: PartId[]; people: Person[]; lost: { guns: string[]; junk: number }; /** pieces of junk the box at home had no room for, sold: their scrap is counted above */ sold?: number; /** people who got on the tram and found every bed taken */ noBed?: number;
  /** those who rode along, after the ride */ crew: { person: Person; up: boolean }[];
  contracts: ContractDef[]; /** what a side ride paid */ mode?: ModePay; /** marks of a line earned on this ride */ won?: Won; /** how the Deep Line paid */ deep?: DeepWon; opened: string[]; score: number; best: boolean; /** points on the season line */ season: number;
}
/** Guns and junk after a ride. What was carried at the end of a finished stop comes home for good. A fall or an early end costs only what was found or welded since. */
function keepFinds(save: Save, run: Run, h: Haul): void {
  if (!run.kit || !run.played.length) return; const down = run.over === "down", kit = down ? run.safe ?? newKit([]) : run.kit; const all = gunsIn(kit), junk = junkIn(kit);
  const mine = [item(save, "tool"), item(save, "tool2")].filter((i): i is Item => !!i);
  if (!run.took) { run.took = []; for (const t of mine) { const b = all.find((q) => q.own === undefined && (q.a === t.kind || q.b === t.kind)); if (b) { b.own = t.id; run.took.push(buildOf(t)); } } } // a ride begun before guns came home: the first of the kind you hold is yours
  /** a loaner goes back, unless something was made of it */ const found = (b: Build) => b.own === undefined || (b.own === 0 && !!(b.b || b.parts.length));
  if (down) { const u = unsaved(run.kit, run.safe ?? { ...newKit([]), builds: run.took }); h.lost = { guns: u.guns.map(nameOf), junk: u.parts.length }; }
  const g = new Rng(run.seed, "guns"), line = Math.min(30, run.level), had = new Set(save.items.filter(isTool).map((i) => nameOf(buildOf(i)))), own = mine.length ? mine.reduce((n, i) => n + i.lv, 0) / mine.length : 1;
  const low = mine.map((i) => gunOf(buildOf(i))), beats = (b: Build) => !low.length || low.some((q) => verdict(gunOf(b), q).word === "Better");
  for (const b of all) {
    if (b.own) { // changed on the ride
      const it = save.items.find((i) => i.id === b.own), was = run.took.find((q) => q.own === b.own); if (!was || sameGun(b, was)) continue; const two = b.ate ? save.items.find((i) => i.id === b.ate) : null, w2 = b.ate ? run.took.find((q) => q.own === b.ate) : null;
      if (!it || !sameGun(buildOf(it), was) || (b.ate && (!two || !w2 || !sameGun(buildOf(two), w2)))) { loose(b, was, w2 ?? null); continue; } const better = verdict(gunOf(b), gunOf(was)).word === "Better";
      if (two) useUp(save, it, two);
      setBuild(it, b); h.guns.push({ item: it, name: itemName(it), isNew: false, better });
    } else if (found(b)) take(b);
  }
  h.junk = junk; h.sold = Math.max(0, save.junk.length + junk.length - JUNK_ROOM); h.scrap += storeJunk(save, junk);
  /** a gun off the street becomes one of yours */
  function take(b: Build) {
    const tier = tierOfLine(line), it: Item = { id: save.nextItem++, slot: "tool", tier, lv: Math.max(1, Math.min(levelCap(tier), Math.floor(own) - g.int(1, 3))), refine: 0, set: g.pick(SET_IDS), kind: b.a, spent: 0, found: run.level, ...(b.made && !b.b ? { made: true } : {}) };
    setBuild(it, b); save.items.push(it); h.guns.push({ item: it, name: itemName(it), isNew: !had.has(nameOf(b)), better: beats(b) });
  }
  /** The gun was welded, joined or scrapped at home while the ride waited, so the weld can't go on it any more. What the ride put on it comes home by itself: the junk in the box, a found gun on the rack. */
  function loose(b: Build, was: Build, w2: Build | null) {
    const old = [...was.parts, ...(w2?.parts ?? [])]; for (const p of b.parts) { const i = old.indexOf(p); if (i >= 0) old.splice(i, 1); else junk.push(p); } for (const p of old) { const i = junk.indexOf(p); if (i >= 0) junk.splice(i, 1); } // and what was pried off it is still on it at home
    if (b.b && !was.b && !b.ate) take({ ...plain(b.a === was.a ? b.b : b.a), slots: b.slots });
  }
}
/** A second gun from home went into the first: the better of both levels stays, as on the bench at home. */
function useUp(save: Save, it: Item, two: Item): void {
  const hi = two.tier > it.tier ? two : it, lo = hi === it ? two : it; it.lv = Math.max(hi.lv, Math.min(lo.lv, levelCap(hi.tier))); it.tier = hi.tier; it.refine = Math.max(it.refine, two.refine); it.spent += two.spent; if (!two.made) delete it.made;
  save.items = save.items.filter((i) => i !== two); if (save.equipped[two.slot] === two.id) save.equipped[two.slot] = null;
}
/** Survivors who got on the tram stay at the depot while there are beds. Whoever rode along learns from it, or rests if they were hurt. */
function keepPeople(save: Save, run: Run, h: Haul): void {
  run.played.forEach((p, i) => { if (!p.result.cleared) return; const g = new Rng(run.seed, "people" + i); for (let k = 0; k < p.result.rescued; k++) { const face = p.result.met?.[k]; if (save.people.length >= PEOPLE_ROOM) { h.noBed = (h.noBed ?? 0) + 1; continue; } const q = newPerson(g, save.nextPerson++, run.equal ? Math.min(30, save.lineOpen) : run.level, save.people, face); save.people.push(q); h.people.push(q); } });
  const down = run.crewDown ?? [], rode = new Set([...Object.keys(run.crewStops ?? {}).map(Number), ...down]);
  for (const p of save.people) { p.hurt = down.includes(p.id); if (!rode.has(p.id)) continue; p.rides++; h.crew.push({ person: p, up: teach(p, run.crewStops?.[p.id] ?? 0) }); }
}
/** What a side ride pays on top of what was picked up. */
function paySide(save: Save, run: Run, h: Haul): void {
  const r = run.played.at(-1)?.result, m = run.mode as ModeId; if (!r) return; const st = modesOf(save), today = junkChoice(save.id, Math.min(30, save.lineOpen), run.key), want = st.want && today.includes(st.want) ? st.want : today[0];
  const p = modePay(save, m, r, run.key, SIDE_BRONZE * bronzeAt(run.level), want), g = new Rng(run.seed, "side"); h.mode = p;
  h.scrap += p.scrap; h.bronze += p.bronze; h.meds += p.meds; h.cores += p.cores; h.marks += p.marks; save.scrap += p.scrap; save.bronze += p.bronze; save.meds += p.meds; save.cores += p.cores; save.marks += p.marks;
  if (p.part) { const js = Array.from({ length: p.parts }, () => p.part!); h.junk.push(...js); h.sold = (h.sold ?? 0) + Math.max(0, save.junk.length + js.length - JUNK_ROOM); h.scrap += storeJunk(save, js); }
  if (p.person) { save.rescued++; if (save.people.length < PEOPLE_ROOM) { const q = newPerson(g, save.nextPerson++, run.level, save.people); save.people.push(q); h.people.push(q); } else { p.person = false; p.meds = 6; h.meds += 6; save.meds += 6; } }
  if (p.padded) { const d = makeDrop(run.seed, "side", Math.min(30, run.level), g.chance(0.6) ? "coat" : "boots", save.pity, save.nextItem++, weaponPool(save), bellPool(save), 1); save.pity = d.pity; save.items.push(d.item); h.items.push({ item: d.item, name: itemName(d.item), slot: slotName(d.item.slot), lucky: d.lucky }); }
}
/** Later lines are finished less often, so what is picked up there is worth more: a little less than picked up to line 5, nearly half as much again from line 12 on. Kept so that a 5,000 look is about 21 rides of spare scrap near line 15, see tools/scrap.ts */
export const scrapPay = (level: number): number => 0.94 + 0.51 * Math.min(1, Math.max(0, (level - 5) / 7));
/** bronze one good stop pays on line 1 */
const SIDE_BRONZE = 4;
/** Pays a finished run into the save. Call once. */
export function bank(save: Save, run: Run, hall: HallBonus = NO_HALL): Haul {
  if (!run.over) throw new Error("the run is still going");
  const p0 = power(save, hall), l0 = levelFromXp(save.ringerXp[run.equal ? save.ringer : run.ringer]).lv, r0 = rankFromXp(save.totalXp).rank;
  const h: Haul = { power: { before: p0, after: p0 }, xp: 0, level: { before: l0, after: l0 }, rank: { before: r0, after: r0 }, scrap: 0, bronze: 0, meds: 0, cores: 0, marks: 0, rescued: 0, items: [], pity: save.pity, ranks: [], guns: [], junk: [], people: [], lost: { guns: [], junk: 0 }, crew: [], stamps: -stampsDue(save), contracts: [], opened: [], score: runScore(run), best: false, season: addPoints(save, ridePoints(run.played.filter((p) => p.result.cleared).length, run.stops, run.over === "cleared")) };
  // equal-kit runs pay a set amount for the player's own line, so ranked play never falls behind
  const level = run.equal ? Math.min(30, save.lineOpen) : run.level;
  const f = run.equal ? 1 : payFactor(ridePower(run), recommendedPower(run.level));
  const xpMul = (run.equal ? computeStats(save, hall).xp : run.stats.xp) * f;
  const lootMul = (run.mode === "deep" ? Math.min(f, payFactor(ridePower(run), recommendedPower(30))) : f) /* past line 30 a harder depth is no better place to earn scrap */ * (1 + hall.loot) * (1 + (save.depot.bunkhouse ? 0.04 * save.depot.bunkhouse : 0));
  const topXp = Math.max(...Object.values(save.ringerXp));
  const learned: Partial<Record<RingerId, number>> = {}; // each stop teaches whoever rode it
  run.played.forEach((p, i) => {
    const r = p.result, keep = r.cleared || run.mode === "night" ? 1 : 0.8, rider = run.equal ? save.ringer : riderAt(run, i);
    h.xp += zoneXp(level, r) * xpMul; learned[rider] = (learned[rider] ?? 0) + zoneXp(level, r) * xpMul;
    h.scrap += r.scrap * yieldAt(level) * keep * scrapPay(level) * lootMul; h.bronze += r.bronze * bronzeAt(level) * keep * lootMul; h.meds += r.meds * keep;
    h.rescued += r.cleared ? r.rescued : 0;
    if (r.cleared) {
      h.marks += 15;
      if (p.offer.reward === "core") h.cores += run.level > 30 ? 2 : 1;
      const slot: SlotId | null = p.offer.reward === "core" ? new Rng(run.seed, "boss" + i).pick(SLOT_IDS) : p.offer.reward;
      if (slot) {
        const d = makeDrop(run.seed, `${run.stop}.${i}`, Math.min(30, run.level), slot, save.pity, save.nextItem++, weaponPool(save), bellPool(save), p.offer.reward === "core" || p.offer.spec.job === "vault" ? 0.5 : 0.2);
        save.pity = d.pity; save.items.push(d.item);
        h.items.push({ item: d.item, name: itemName(d.item), slot: slotName(slot), lucky: d.lucky });
      }
    }
    save.stats.zones++; save.stats.kills += r.kills; save.stats.hazard += r.hazardKills; save.stats.takedowns += r.takedowns;
    save.stats.bestPeal = Math.max(save.stats.bestPeal, r.bestPeal); if (r.bestPeal >= 50) save.stats.fullPeals++;
    if (!run.equal) for (const w of new Set(r.weapons)) save.mastery[w] = (save.mastery[w] ?? 0) + Math.round((r.kills * 0.12 + (r.cleared ? 14 : 0)) * f);
    noteZone(save, r, p.offer.spec, i ? run.played[i - 1].result.finds : []);
    h.contracts.push(...workContracts(save, r, configFor({ ...run, stop: i }, p.offer)));
  });
  h.xp = Math.round(h.xp); h.scrap = Math.round(h.scrap); h.bronze = Math.round(h.bronze); h.meds = Math.round(h.meds);
  save.scrap += h.scrap; save.bronze += h.bronze; save.meds += h.meds; save.cores += h.cores; save.marks += h.marks; save.rescued += h.rescued;
  if (!run.equal) keepFinds(save, run, h);
  if (isMode(run.mode)) paySide(save, run, h); else if (run.mode === "line") { noteLine(save, run.level, run.over, run.stop); const w = payMarks(save, run); if (w) h.won = w; }
  keepPeople(save, run, h);
  const who = run.equal ? save.ringer : run.ringer;
  for (const [q, x] of Object.entries(learned) as [RingerId, number][]) save.ringerXp[q] += Math.round(Math.round(x) * (!run.equal && save.ringerXp[q] < topXp * 0.9 ? 2 : 1)); save.totalXp += h.xp;
  save.stats.runs++;
  if (run.pack) save.shop = { ...save.shop, kit: save.shop.kit.filter((k) => !run.pack!.includes(k)) }; // used up when the ride is over, so one that never started costs nothing
  if (h.score > save.stats.bestScore) { save.stats.bestScore = h.score; h.best = true; }
  if (!run.equal && run.mode !== "war" && run.mode !== "raid") save.director = run.memory;
  if (run.mode === "line" && run.over === "cleared") {
    save.linesDone[run.level] = Math.max(save.linesDone[run.level] ?? 0, h.score);
    if (run.level === save.lineOpen) {
      const had = gadgetPool(save).length; save.lineOpen = Math.min(31, save.lineOpen + 1);
      h.opened.push(save.lineOpen <= 30 ? `Line ${save.lineOpen} is open` : "The Deep Line is open");
      if (save.lineOpen === 3) h.opened.push("Guilds are open");
      for (const g of gadgetPool(save).slice(had)) h.opened.push(`New gadget: ${GADGETS[g].name}`);
    }
  }
  payDeep(save, run, h);
  if (run.mode === "night" && !run.equal) save.stats.bestNight = Math.max(save.stats.bestNight, Math.floor(run.played[0]?.result.seconds ?? 0)); const lords = payEarned(save); if (lords.length) h.lords = lords;
  if (run.trial) usedTrial(save, run.ringer); for (const id of welcome(save)) h.opened.push(`${RINGERS[id].name} joins the depot`);
  h.level.after = levelFromXp(save.ringerXp[who]).lv; h.rank.after = rankFromXp(save.totalXp).rank; h.pity = save.pity; h.power.after = power(save, hall);
  h.ranks = payRanks(save, h.power.after); h.stamps = Math.max(0, h.stamps + stampsDue(save));
  return h;
}
export { warStops };
