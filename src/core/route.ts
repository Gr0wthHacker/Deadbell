/** Runs: which zones are offered, what each is worth, and what comes home. Deterministic from the seed. */
import { climb } from "./climb";
import { copyKit, gunOf, nameOf, newKit, plain, sameGun, unsaved, type Build, type Kit, type PartId } from "./parts";
import { verdict } from "./compare";
import { newPerson, PEOPLE_ROOM, teach, type Mate, type Person } from "./people";
import { FLAT_STATS, type Stats, type ZoneConfig, type ZoneResult } from "./contract";
import { GADGETS, BELL_IDS, BIOMES, GADGET_IDS, MIXES, RINGERS, RINGER_IDS, ROUTE_JOBS, RULE_IDS, WEAPON_IDS, type BellId, type BiomeId, type GadgetId, type JobId, type RingerId, type RuleId, type WeaponId } from "./data";
import type { ZoneSpec } from "./gen/zone";
import { noteZone, stampsDue } from "./book";
import { FIRST, layoutsAt, MOOD_IDS, MOODS, type MoodId } from "./levels";
import { payRanks, type PowerRank } from "./ranks";
import { addPoints, payEarned, ridePoints } from "./looks";
import { Rng, hashStr } from "./rng";
import { buildOf, isTool, itemName, levelCap, makeDrop, SET_IDS, setBuild, SLOT_IDS, tierOfLine, slotName, type Item, type SlotId } from "./gear";
import { bellPool, bronzeAt, capStats, computeStats, findRerolls, foeDmg, foeHp, gadgetPool, item, levelFromXp, NO_HALL, payFactor, power, POWER_ONE, powerOf, rankFromXp, recommendedPower, routeCards, stopHeal, storeJunk, weaponPool, workContracts, yieldAt, zoneXp, type ContractDef, type DirectorMemory, type HallBonus, type Save } from "./meta";
import { nextRider, usedTrial, welcome } from "./ringers";
import { packRun, type SupplyId } from "./shop";
import { isMode, junkChoice, MODES, modePay, modesOf, noteLine, type ModeId, type ModePay } from "./modes";
import { bracketOf, BRACKETS, warStops, type BracketId, type WarStop } from "./guild";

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
  weapons: WeaponId[]; bell: BellId; gadget: GadgetId | null; finds: string[]; lv: number; xp: number; rerolls: number; hp: number; /** what is welded to what, and the bag */ kit?: Kit; /** what was carried when the last finished stop ended: this comes home whatever happens */ safe?: Kit; /** guns from home as they left it. Missing in rides from before guns came home */ took?: Build[]; /** who rides along, and whether they were hurt on the way */ mate?: Mate; mateDown?: boolean;
  equal: boolean; board: string | null; key: string;
  memory: DirectorMemory; offers: Offer[]; picked: number[];
  /** one entry per zone played: enough to replay the run */
  played: { offer: Offer; result: ZoneResult; inputs: string }[];
  current: Offer | null; over: "" | "cleared" | "home" | "down";
  /** Deep Line: rule the player chose for this depth */
  extraRule: RuleId | null; routeRerolls: number;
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
const jobAt: Partial<Record<JobId, number>> = { power: 1, cell: 1, gather: 1, escort: 2, nest: 2, vault: 3, still: 3, hunt: 4, hold: 2, lamps: 3, cart: 4, pit: 5, quiet: 6 };
const biomeAt: Record<BiomeId, number> = { oldtown: 1, rows: 1, pinewood: 1, port: 3, switchyard: 4, galleria: 5 };
const mixAt = [1, 1, 2, 2, 3, 2, 3, 5];
export function emptyMemory(): DirectorMemory { return { last: [], seen: {} }; }
export function remember(m: DirectorMemory, s: ZoneSpec): void {
  m.last.push({ biome: s.biome, job: s.job, rules: [...s.rules], mix: s.mix, time: s.time, layout: s.layout, mood: s.mood });
  if (m.last.length > 8) m.last.shift();
  for (const k of [`b:${s.biome}`, `l:${s.layout ?? FIRST[s.biome]}`, `j:${s.job}`, `m:${s.mix}`, ...s.rules.map((r) => `r:${r}`)]) m.seen[k] = Math.min(999, (m.seen[k] ?? 0) + 1);
}
export function pickZone(g: Rng, m: DirectorMemory, level: number, taken: ZoneSpec[], force?: { job?: JobId; rule?: RuleId | null }): ZoneSpec {
  const last2 = m.last.slice(-2).map((z) => z.biome), last6 = m.last.slice(-6);
  const fresh = (k: string) => (m.seen[k] ? 1 / (1 + 0.12 * m.seen[k]) : 3);
  const recent = (f: (z: DirectorMemory["last"][number]) => boolean) => m.last.reduce((n, z, i) => (f(z) ? n + (i + 1) / m.last.length : n), 0);
  const inTaken = (b: BiomeId) => taken.some((t) => t.biome === b);
  let biomes = BIOMES.filter((b) => biomeAt[b.id] <= level && !last2.includes(b.id) && !inTaken(b.id));
  if (!biomes.length) biomes = BIOMES.filter((b) => biomeAt[b.id] <= level && m.last.at(-1)?.biome !== b.id && !inTaken(b.id));
  if (!biomes.length) biomes = BIOMES.filter((b) => biomeAt[b.id] <= level && m.last.at(-1)?.biome !== b.id);
  if (!biomes.length) biomes = BIOMES.filter((b) => biomeAt[b.id] <= level);
  const biome = g.weighted(biomes, (b) => fresh(`b:${b.id}`) / (1 + recent((z) => z.biome === b.id))).id;
  let jobs = ROUTE_JOBS.filter((j) => jobAt[j]! <= level && !last6.some((z) => z.biome === biome && z.job === j) && !taken.some((t) => t.job === j));
  if (!jobs.length) jobs = ROUTE_JOBS.filter((j) => jobAt[j]! <= level);
  const job = force?.job ?? g.weighted(jobs, (j) => fresh(`j:${j}`) / (1 + 1.5 * recent((z) => z.job === j)));
  const mix = g.weighted(MIXES.map((_, i) => i).filter((i) => mixAt[i] <= level), (i) => fresh(`m:${i}`) / (1 + 1.5 * recent((z) => z.mix === i)));
  const pRule = level <= 1 ? 0 : level < 4 ? 0.35 : level < 9 ? 0.6 : 0.8;
  const rules: RuleId[] = force?.rule ? [force.rule] : [];
  const n = (g.chance(pRule) ? 1 : 0) + (level >= 9 && g.chance(0.28) ? 1 : 0);
  while (rules.length < n) {
    const ok = RULE_IDS.filter((r) => !rules.includes(r) && !clash(r, rules, biome, job));
    rules.push(g.weighted(ok, (r) => fresh(`r:${r}`) / (1 + 2 * recent((z) => z.rules.includes(r)))));
  }
  const times = [0, 1, 2, 3];
  const time = rules.includes("blackout") ? 3 : g.weighted(times, (t) => 1 / (1 + 1.5 * recent((z) => z.time === t)));
  const open = layoutsAt(biome, level), unused = open.filter((l) => !taken.some((t) => (t.layout ?? FIRST[t.biome]) === l.id)), rested = unused.filter((l) => !m.last.slice(-3).some((z) => (z.layout ?? FIRST[z.biome]) === l.id)), plans = rested.length ? rested : unused.length ? unused : open, layout = plans.length ? g.weighted(plans, (l) => (fresh(`l:${l.id}`) * (l.at >= level - 1 && level > 1 ? 1.6 : 1)) / (1 + 3 * recent((z) => z.layout === l.id))).id : FIRST[biome];
  const odd = MOOD_IDS.filter((k) => k !== "plain" && MOODS[k].at <= level && !taken.some((t) => t.mood === k) && moodFits(k, biome, job)); // a street with a character of its own, on about a third of the cards
  const mood = odd.length && g.chance(level < 6 ? 0.25 : 0.38) ? g.weighted(odd, (k) => 1 / (1 + 2 * recent((z) => z.mood === k))) : "plain";
  return { seed: g.u32(), biome, job, rules, line: level, mix, time, layout, mood };
}
/** a big gather needs things to set off, and some places have no pipes or no parked cars */
const moodFits = (k: MoodId, b: BiomeId, j: JobId) => !(k === "bare" && (j === "gather" || j === "boss")) && !(k === "jam" && (b === "pinewood" || b === "galleria")) && !(k === "pipes" && b === "pinewood") && !(k === "wet" && b === "pinewood");
function clash(r: RuleId, have: RuleId[], biome: BiomeId, job: JobId): boolean {
  const pair = (a: RuleId, b: RuleId) => (r === a && have.includes(b)) || (r === b && have.includes(a));
  if (pair("downpour", "whiteout") || pair("blackout", "fog") || pair("restless", "lasttram")) return true;
  if (biome === "galleria" && (r === "downpour" || r === "whiteout" || r === "fog")) return true;
  if (r === "lasttram" && (job === "boss" || job === "vault" || job === "endless")) return true;
  return false;
}
/** Share of all setups that repeat the one before. Used by the tests. */
export function makeOffers(run: Run): Offer[] { const out = draw(run); for (const o of out) o.spec.stop = run.stop; return out; }
function draw(run: Run): Offer[] {
  const g = new Rng(run.seed, `stop${run.stop}.${run.routeRerolls}`);
  const boss = run.stop === run.stops - 1 && (run.mode === "line" || run.mode === "deep" || run.mode === "weekly");
  if (run.mode === "raid" || boss) {
    const z = pickZone(g, run.memory, Math.max(run.level, 2), [], { job: "boss" });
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
  for (let i = 0; i < run.cards; i++) {
    const z = pickZone(g, run.memory, run.level, out.map((o) => o.spec), run.extraRule && i >= 0 ? { rule: run.extraRule } : undefined);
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
  extraRule?: RuleId | null; weapon?: WeaponId;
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
  const hands: Build[] = [hand(t1, weapons[0]), hand(t2, weapons[1])], pal0 = save.people.find((p) => p.id === save.mate && !p.hurt);
  if (weapons[0] === weapons[1] && took.length < 2) { const i = hands[1].own && !o.weapon ? 0 : 1; if (hands[i].own) took.pop(); weapons[i] = weaponPool(save).find((w) => w !== weapons[1 - i]) ?? "crossbow"; hands[i] = { ...plain(weapons[i]), own: 0 }; }
  let pal = pal0, bell = (b?.kind as BellId) ?? "hand", gadget: GadgetId | null = save.gadget, pool = weaponPool(save), rerolls = findRerolls(save), memory: DirectorMemory = JSON.parse(JSON.stringify(save.director));
  switch (o.mode) {
    case "line": stops = 4; level = Math.min(level, 30, save.lineOpen); break;
    case "deep": stops = 4; level = 30 + Math.max(1, (o.level ?? 31) - 30); board = "deep"; key = br; break;
    case "single": level = Math.min(level, 30, save.lineOpen); break;
    case "junk": case "watch": case "cavein": case "quiet": case "bosses": level = sideLevel(save, pw); key = day; if (o.mode === "quiet") pal = undefined; break; // nobody shoots on a quiet round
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
    extraRule: o.mode === "deep" ? o.extraRule ?? null : null, routeRerolls: 0,
  };
  if (!equal) { run.kit = { ...newKit([]), builds: hands }; run.took = took; if (pal) run.mate = { id: pal.id, name: pal.name, look: pal.look, trade: pal.trade, lv: pal.lv }; }
  if (guest) run.trial = true; if (o.mode === "line") packRun(run, save.shop.kit);
  run.offers = o.mode === "war" ? [{ spec: o.war!.stop.spec, rec: recommendedPower(level), reward: null }] : makeOffers(run);
  return run;
}
/** Runs kept from before Power was ten times larger: lifts their Power numbers once, in place. */
export function liftRun(run: Run): Run {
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
export function pickOffer(run: Run, i: number): ZoneConfig {
  const o = run.offers[Math.max(0, Math.min(run.offers.length - 1, i))];
  run.current = o; run.picked.push(run.offers.indexOf(o));
  return configFor(run, o);
}
export function configFor(run: Run, o: Offer): ZoneConfig {
  const k = run.stops > 1 ? STOP_K[Math.min(3, run.stop)] : 1;
  const flat = run.equal ? 1 + 0.12 * run.stop : 0; // equal-kit runs use fixed strength
  return {
    spec: o.spec, ringer: run.ringer, weapons: [...run.weapons], bell: run.bell, gadget: run.gadget, ...(run.kit ? { kit: copyKit(run.kit) } : {}), ...(run.took && !run.equal ? { keeps: true } : {}), ...(run.mate && !run.mateDown && !run.equal ? { mate: { ...run.mate } } : {}), finds: [...run.finds], level: run.lv, xp: run.xp, rerolls: run.rerolls,
    hp: run.hp, stats: { ...run.stats }, foeHp: run.equal ? flat : foeHp(run.level) * k, foeDmg: run.equal ? flat : foeDmg(run.level) * k, ranked: run.board !== null, pool: [...run.pool],
  };
}
/** Folds a finished zone into the run. Sets run.over when the run ends. */
export function applyResult(run: Run, r: ZoneResult, inputs = ""): void {
  if (!run.current) throw new Error("no zone in play");
  run.played.push({ offer: run.current, result: r, inputs });
  remember(run.memory, run.current.spec);
  run.current = null;
  run.finds = [...r.finds]; run.lv = r.level; run.xp = r.xp; run.rerolls = r.rerolls; run.weapons = [...r.weapons]; if (r.kit) run.kit = copyKit(r.kit); if (r.mateDown) run.mateDown = true; run.bell = r.bell; run.gadget = r.gadget;
  if (!r.cleared) { run.over = run.mode === "night" ? "cleared" : "down"; return; }
  run.stop++; if (run.kit) run.safe = copyKit(run.kit);
  run.hp = Math.min(1, r.hp + run.heal * run.stats.heal * (run.equal ? 1 : climb(run.level).mend));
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
  /** junk brought home, people who came along, and what a fall cost */ junk: PartId[]; people: Person[]; lost: { guns: string[]; junk: number };
  /** the one who rode along, after the ride */ mate: { person: Person; up: boolean } | null;
  contracts: ContractDef[]; /** what a side ride paid */ mode?: ModePay; opened: string[]; score: number; best: boolean; /** points on the season line */ season: number;
}
/** Guns and junk after a ride. What was carried at the end of a finished stop comes home for good. A fall or an early end costs only what was found or welded since. */
function keepFinds(save: Save, run: Run, h: Haul): void {
  if (!run.kit || !run.played.length) return; const down = run.over === "down", kit = down ? run.safe ?? newKit([]) : run.kit; const all = [...kit.builds, ...kit.guns, ...(kit.sack?.guns ?? [])], junk = [...kit.parts, ...(kit.sack?.parts ?? [])];
  const mine = [item(save, "tool"), item(save, "tool2")].filter((i): i is Item => !!i);
  if (!run.took) { run.took = []; for (const t of mine) { const b = all.find((q) => q.own === undefined && (q.a === t.kind || q.b === t.kind)); if (b) { b.own = t.id; run.took.push(buildOf(t)); } } } // a ride begun before guns came home: the first of the kind you hold is yours
  /** a loaner goes back, unless something was made of it */ const found = (b: Build) => b.own === undefined || (b.own === 0 && !!(b.b || b.parts.length));
  if (down) { const u = unsaved(run.kit, run.safe ?? { ...newKit([]), builds: run.took }); h.lost = { guns: u.guns.map(nameOf), junk: u.parts.length }; }
  const g = new Rng(run.seed, "guns"), line = Math.min(30, run.level), had = new Set(save.items.filter(isTool).map((i) => nameOf(buildOf(i)))), own = mine.length ? mine.reduce((n, i) => n + i.lv, 0) / mine.length : 1;
  const low = mine.map((i) => gunOf(buildOf(i))), beats = (b: Build) => !low.length || low.some((q) => verdict(gunOf(b), q).word === "Better");
  for (const b of all) {
    if (b.own) { // changed on the ride, and not changed at home since
      const it = save.items.find((i) => i.id === b.own), was = run.took.find((q) => q.own === b.own); if (!it || !was || sameGun(b, was) || !sameGun(buildOf(it), was)) continue; const better = verdict(gunOf(b), gunOf(was)).word === "Better";
      if (b.ate) { const two = save.items.find((i) => i.id === b.ate), w2 = run.took.find((q) => q.own === b.ate); if (!two || !w2 || !sameGun(buildOf(two), w2)) continue; useUp(save, it, two); }
      setBuild(it, b); h.guns.push({ item: it, name: itemName(it), isNew: false, better });
    } else if (found(b)) {
      const tier = tierOfLine(line), it: Item = { id: save.nextItem++, slot: "tool", tier, lv: Math.max(1, Math.min(levelCap(tier), Math.floor(own) - g.int(1, 3))), refine: 0, set: g.pick(SET_IDS), kind: b.a, spent: 0, found: run.level };
      setBuild(it, b); save.items.push(it); h.guns.push({ item: it, name: itemName(it), isNew: !had.has(nameOf(b)), better: beats(b) });
    }
  }
  h.junk = junk; h.scrap += storeJunk(save, junk);
}
/** A second gun from home went into the first: the better of both levels stays, as on the bench at home. */
function useUp(save: Save, it: Item, two: Item): void {
  const hi = two.tier > it.tier ? two : it, lo = hi === it ? two : it; it.lv = Math.max(hi.lv, Math.min(lo.lv, levelCap(hi.tier))); it.tier = hi.tier; it.refine = Math.max(it.refine, two.refine); it.spent += two.spent;
  save.items = save.items.filter((i) => i !== two); if (save.equipped[two.slot] === two.id) save.equipped[two.slot] = null;
}
/** Survivors who got on the tram stay at the depot while there are beds. Whoever rode along learns from it, or rests if they were hurt. */
function keepPeople(save: Save, run: Run, h: Haul): void {
  run.played.forEach((p, i) => { if (!p.result.cleared) return; const g = new Rng(run.seed, "people" + i); for (let k = 0; k < p.result.rescued && save.people.length < PEOPLE_ROOM; k++) { const q = newPerson(g, save.nextPerson++, run.equal ? Math.min(30, save.lineOpen) : run.level, save.people); save.people.push(q); h.people.push(q); } });
  for (const p of save.people) if (p.id !== run.mate?.id) p.hurt = false;
  const p = run.mate && save.people.find((q) => q.id === run.mate!.id); if (!p) return;
  p.rides++; p.hurt = !!run.mateDown; h.mate = { person: p, up: teach(p, run.played.filter((q) => q.result.cleared).length) };
}
/** What a side ride pays on top of what was picked up. */
function paySide(save: Save, run: Run, h: Haul): void {
  const r = run.played.at(-1)?.result, m = run.mode as ModeId; if (!r) return; const st = modesOf(save), today = junkChoice(save.id, Math.min(30, save.lineOpen), run.key), want = st.want && today.includes(st.want) ? st.want : today[0];
  const p = modePay(save, m, r, run.key, SIDE_BRONZE * bronzeAt(run.level), want), g = new Rng(run.seed, "side"); h.mode = p;
  h.scrap += p.scrap; h.bronze += p.bronze; h.meds += p.meds; h.cores += p.cores; h.marks += p.marks; save.scrap += p.scrap; save.bronze += p.bronze; save.meds += p.meds; save.cores += p.cores; save.marks += p.marks;
  if (p.part) { const js = Array.from({ length: p.parts }, () => p.part!); h.junk.push(...js); h.scrap += storeJunk(save, js); }
  if (p.person) { save.rescued++; if (save.people.length < PEOPLE_ROOM) { const q = newPerson(g, save.nextPerson++, run.level, save.people); save.people.push(q); h.people.push(q); } else { p.person = false; p.meds = 6; h.meds += 6; save.meds += 6; } }
  if (p.padded) { const d = makeDrop(run.seed, "side", Math.min(30, run.level), g.chance(0.6) ? "coat" : "boots", save.pity, save.nextItem++, weaponPool(save), bellPool(save), 1); save.pity = d.pity; save.items.push(d.item); h.items.push({ item: d.item, name: itemName(d.item), slot: slotName(d.item.slot), lucky: d.lucky }); }
}
/** bronze one good stop pays on line 1 */
const SIDE_BRONZE = 4;
/** Pays a finished run into the save. Call once. */
export function bank(save: Save, run: Run, hall: HallBonus = NO_HALL): Haul {
  if (!run.over) throw new Error("the run is still going");
  const p0 = power(save, hall), l0 = levelFromXp(save.ringerXp[run.equal ? save.ringer : run.ringer]).lv, r0 = rankFromXp(save.totalXp).rank;
  const h: Haul = { power: { before: p0, after: p0 }, xp: 0, level: { before: l0, after: l0 }, rank: { before: r0, after: r0 }, scrap: 0, bronze: 0, meds: 0, cores: 0, marks: 0, rescued: 0, items: [], pity: save.pity, ranks: [], guns: [], junk: [], people: [], lost: { guns: [], junk: 0 }, mate: null, stamps: -stampsDue(save), contracts: [], opened: [], score: runScore(run), best: false, season: addPoints(save, ridePoints(run.played.filter((p) => p.result.cleared).length, run.stops, run.over === "cleared")) };
  // equal-kit runs pay a set amount for the player's own line, so ranked play never falls behind
  const level = run.equal ? Math.min(30, save.lineOpen) : run.level;
  const f = run.equal ? 1 : payFactor(run.power, recommendedPower(run.level));
  const xpMul = (run.equal ? computeStats(save, hall).xp : run.stats.xp) * f;
  const lootMul = f * (1 + hall.loot) * (1 + (save.depot.bunkhouse ? 0.04 * save.depot.bunkhouse : 0));
  const topXp = Math.max(...Object.values(save.ringerXp));
  const catchUp = !run.equal && save.ringerXp[run.ringer] < topXp * 0.9 ? 2 : 1;
  run.played.forEach((p, i) => {
    const r = p.result, keep = r.cleared || run.mode === "night" ? 1 : 0.8;
    h.xp += zoneXp(level, r) * xpMul;
    h.scrap += r.scrap * yieldAt(level) * keep * lootMul; h.bronze += r.bronze * bronzeAt(level) * keep * lootMul; h.meds += r.meds * keep;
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
  if (isMode(run.mode)) paySide(save, run, h); else if (run.mode === "line") noteLine(save, run.level, run.over, run.stop);
  keepPeople(save, run, h);
  const who = run.equal ? save.ringer : run.ringer;
  save.ringerXp[who] += Math.round(h.xp * catchUp); save.totalXp += h.xp;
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
  if (run.mode === "deep" && run.over === "cleared") { const d = run.level - 30; if (d > save.deepest) { save.deepest = d; h.opened.push(`Depth ${d} reached`); } }
  if (run.mode === "night" && !run.equal) save.stats.bestNight = Math.max(save.stats.bestNight, Math.floor(run.played[0]?.result.seconds ?? 0)); const lords = payEarned(save); if (lords.length) h.lords = lords;
  if (run.trial) usedTrial(save, run.ringer); for (const id of welcome(save)) h.opened.push(`${RINGERS[id].name} joins the depot`);
  h.level.after = levelFromXp(save.ringerXp[who]).lv; h.rank.after = rankFromXp(save.totalXp).rank; h.pity = save.pity; h.power.after = power(save, hall);
  h.ranks = payRanks(save, h.power.after); h.stamps = Math.max(0, h.stamps + stampsDue(save));
  return h;
}
/** Three rules to choose from before each depth of the Deep Line. */
export function deepRules(save: Save, depth: number): RuleId[] {
  const g = new Rng(hashStr(`${save.id}|deep|${depth}|${save.stats.runs}`), "rules");
  return g.shuffle([...RULE_IDS].filter((r) => r !== "lasttram")).slice(0, 3);
}
export { warStops };
