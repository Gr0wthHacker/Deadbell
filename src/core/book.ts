/** The field book: what a player has met and done, page by page. Filled in from finished zones, so it needs nothing the game does not already count.
 *  Each entry has steps. A reached step waits in the book as a stamp to collect: it pays a little, and every stamp adds a sliver of Power for good. */
import type { ZoneResult } from "./contract";
import { BELL_IDS, BIOMES, BOSS_IDS, FOE_IDS, FOE_LINE, GADGET_IDS, MIXES, ROUTE_JOBS, WEAPON_IDS, type BellId, type BiomeId, type FoeId, type GadgetId, type JobId, type WeaponId } from "./data";
import { ODD_IDS, type OddId } from "./deep";
import { FAMILIES, familyCount, FIND_BY_ID, FINDS, type Family } from "./finds";
import type { ZoneSpec } from "./gen/zone";
import { HYBRIDS, RECIPES } from "./parts";
import { TRICK_IDS, type TrickId } from "./tricks";
import type { Save } from "./meta";
import type { StreetId } from "./street";

/** The same list as STREET_IDS in street.ts, kept here so that saves do not pull in the whole simulation. A test compares them. */
export const EVENT_IDS: StreetId[] = ["runaway", "window", "organ", "surge", "crate", "lights", "rival", "toll"];
/** how many different jobs a place asks for: any of them will do, so new kinds never take a stamp away */
export const PLACE_JOBS = 8;
export const CHIMES = Object.keys(FAMILIES) as Family[];

export interface PlaceNote { n: number; best: number; jobs: JobId[] }
export interface Book {
  foe: Partial<Record<FoeId, number>>; place: Partial<Record<BiomeId, PlaceNote>>;
  find: Record<string, number>; chime: Partial<Record<Family, number>>; street: Partial<Record<StreetId, number>>;
  bell: Partial<Record<BellId, number>>; gadget: Partial<Record<GadgetId, number>>;
  /** guns joined and junk recipes found on the bench, by id */ weld: Record<string, number>; trick: Partial<Record<TrickId, number>>;
  /** stops cleared under each strange condition of the Deep Line */ odd: Partial<Record<OddId, number>>;
  /** stamps collected so far, by entry, such as "foe:slab": 2 */ paid: Record<string, number>;
}
export const newBook = (): Book => ({ foe: {}, place: {}, find: {}, chime: {}, street: {}, bell: {}, gadget: {}, weld: {}, trick: {}, odd: {}, paid: {} });

// ------------------------------------------------------------------ pages and entries
export type PageId = "foes" | "places" | "finds" | "street" | "tools" | "bench";
export const PAGES: { id: PageId; name: string; title: string; titleName: string }[] = [
  { id: "foes", name: "Hushed", title: "book_foes", titleName: "Hush Warden" },
  { id: "places", name: "Places", title: "book_places", titleName: "Street Reader" },
  { id: "finds", name: "Finds", title: "book_finds", titleName: "Magpie" },
  { id: "street", name: "Street", title: "book_street", titleName: "Eyewitness" },
  { id: "tools", name: "Kit", title: "book_tools", titleName: "Quartermaster" },
  { id: "bench", name: "Bench", title: "book_bench", titleName: "Mad Welder" },
];
/** Which kind of thing an entry is: decides where its number comes from and what a stamp pays. */
export type Kind = "foe" | "boss" | "place" | "jobs" | "find" | "chime" | "street" | "bell" | "gadget" | "tool" | "pair" | "recipe" | "trick" | "odd";
export interface Entry { key: string; page: PageId; kind: Kind; id: string; steps: readonly number[] }
/** Set from what bots bring down in a zone (280 Drifters, 50 Skitters, 10 Blisters, 1 Slab), so that the third step takes a daily player some months. */
const STEPS: Record<FoeId, readonly number[]> = {
  drifter: [250, 5000, 150000], skitter: [100, 2000, 30000], blister: [50, 1000, 10000], crier: [25, 500, 5000], listener: [15, 300, 3000], gob: [15, 300, 3000], echo: [15, 300, 3000], mender: [10, 200, 2000], slab: [10, 200, 1500], low: [5, 100, 800],
  marked: [1, 20, 150], nest: [3, 60, 400], sexton: [1, 15, 120], haulback: [1, 15, 120], choir: [1, 15, 120], lamplighter: [1, 15, 120],
  waxer: [10, 60, 200], wether: [10, 60, 200], tether: [10, 60, 200], kettle: [10, 60, 200], stilt: [10, 60, 200], moth: [10, 60, 200], halves: [10, 60, 200], snuffer: [10, 60, 200], postmaster: [1, 5, 15], carousel: [1, 5, 15], diver: [1, 5, 15], understudy: [1, 5, 15], signalman: [1, 5, 15], hush: [1, 5, 15]
};
export const isBoss = (id: FoeId) => BOSS_IDS.includes(id);
const E = (page: PageId, kind: Kind, id: string, steps: readonly number[]): Entry => ({ key: `${kind === "boss" ? "foe" : kind}:${id}`, page, kind, id, steps });
export const ENTRIES: Entry[] = [
  ...FOE_IDS.map((id) => E("foes", isBoss(id) ? "boss" : "foe", id, STEPS[id])),
  ...BIOMES.flatMap((b) => [E("places", "place", b.id, [3, 50, 350]), E("places", "jobs", b.id, [PLACE_JOBS])]),
  ...FINDS.map((f) => E("finds", "find", f.id, [1, 40])), ...CHIMES.map((f) => E("finds", "chime", f, [1, 40])),
  ...EVENT_IDS.map((id) => E("street", "street", id, [1, 10, 60])), ...ODD_IDS.map((id) => E("street", "odd", id, [1, 20])),
  ...WEAPON_IDS.map((id) => E("tools", "tool", id, [3, 10, 20])), ...BELL_IDS.map((id) => E("tools", "bell", id, [3, 60, 400])), ...GADGET_IDS.map((id) => E("tools", "gadget", id, [3, 60, 400])),
  ...HYBRIDS.map((q) => E("bench", "pair", q.id, [1])), ...RECIPES.map((q) => E("bench", "recipe", q.id, [1])), ...TRICK_IDS.map((id) => E("bench", "trick", id, [1, 25])),
];
export const ENTRY: Record<string, Entry> = Object.fromEntries(ENTRIES.map((e) => [e.key, e]));
/** The strange conditions stand on the street page and pay their stamps, but no page, no title and no Power waits for them: they are for those who are done with the rest */
const beyond = (e: Entry) => e.kind === "odd";
export const STAMPS = ENTRIES.reduce((n, e) => n + (beyond(e) ? 0 : e.steps.length), 0);
/** What a full book adds to damage and health, and so to Power. */
export const BOOK_BONUS = 0.05;
/** A tin stamp counts once, a bronze one four times and a gold one ten times, so most of it takes months. */
export const STAMP_NAME = ["Tin", "Bronze", "Gold"] as const;
const WORTH = [1, 4, 10];
/** which stamp a step gives: 0 tin, 1 bronze, 2 gold */
export const metal = (e: Entry, step: number): 0 | 1 | 2 => (e.kind === "jobs" ? 1 : (step as 0 | 1 | 2));
/** pairs of the later guns fill pages and pay, but add no Power: nobody's book is worth less for there being more to find */
const FIRST = new Set(HYBRIDS.slice(0, 36).map((q) => `pair:${q.id}`)), extra = (e: Entry) => beyond(e) || (e.kind === "pair" && !FIRST.has(e.key)) || (e.kind === "tool" && WEAPON_IDS.indexOf(e.id as WeaponId) > 7);
const FULL = ENTRIES.reduce((n, e) => n + (extra(e) ? 0 : 1) * e.steps.reduce((a, _, i) => a + WORTH[metal(e, i)], 0), 0);
/** Share of Power one stamp adds. */
export const stampBonus = (e: Entry, step: number): number => extra(e) ? 0 : (BOOK_BONUS * WORTH[metal(e, step)]) / FULL;

// ------------------------------------------------------------------ words
export interface Note { lore: string; weak: string; hint: string }
export const FOE_NOTES: Record<FoeId, Note> = {
  drifter: { lore: "They walk the way they walked to work.", weak: "One bell holds them all. Ring it by a fuel drum", hint: "On every street from line 1" },
  skitter: { lore: "First out of the crowd, last to lie down.", weak: "Very little health. Fire a wall of shots, don't aim", hint: "In packs from line 1" },
  listener: { lore: "It lost its eyes and kept everything else.", weak: "Blind. Creep past it, or behind it for a takedown", hint: "Where it is quiet, from line 2" },
  blister: { lore: "Something in there wants out.", weak: "Drop it from range, in the middle of its own crowd", hint: "In crowds from line 1" },
  slab: { lore: "It wore the street and the street stuck.", weak: "Its back. It turns slowly, so let a bell face it away", hint: "From line 3" },
  gob: { lore: "It never comes to you. It sends something.", weak: "Stand behind a wall, then close in on it", hint: "From line 2" },
  crier: { lore: "It is not sad. It is calling.", weak: "Drop it during the breath before the scream", hint: "From line 3" },
  low: { lore: "Tall grass, and no wind.", weak: "Loud sounds bring it out of the grass early", hint: "In tall grass from line 2" },
  echo: { lore: "It learned one word. The last one you made.", weak: "Go quiet and it has nothing to say", hint: "From line 4" },
  mender: { lore: "It cannot leave a body alone.", weak: "Drop it first. It needs the fallen close by", hint: "From line 5" },
  marked: { lore: "Somebody painted it, and ran.", weak: "It has no trick. Bring fuel drums and bells", hint: "Take a Hunt, from line 4" },
  nest: { lore: "The street is growing something.", weak: "It can't move. Fire works while you walk away", hint: "Take a Clear the nest stop, from line 5" },
  sexton: { lore: "It buried half the city and is not done.", weak: "It smashes bells, then stands dazed. Hit it then", hint: "Waits at the end of some lines" },
  haulback: { lore: "Every noise is a tram to catch.", weak: "Let it charge into a wall. The crash cracks its armor", hint: "Waits at the end of some lines" },
  choir: { lore: "Three throats that forgot how to stop.", weak: "Ring a bell beside it. Only then can you hurt it", hint: "Waits at the end of some lines" },
  lamplighter: { lore: "It used to light them.", weak: "Light. Fight it under a lamp, or set it on fire", hint: "Waits at the end of some lines" },
  waxer: { lore: "It heard enough, and poured.", weak: "It only has eyes. Break its line of sight, then take it from behind", hint: "From line 5, more of them on Sawdust" },
  wether: { lore: "Someone hung the bell on it. The rest just followed.", weak: "Drop it and its pack stands dazed. The first hard hit rings its bell, and that pulls them in", hint: "From line 7, always with others" },
  tether: { lore: "It worked the docks, and never let go of a rope.", weak: "Step aside when it throws. If it has you, dash, or put a wall between you", hint: "From line 9, at the back of the crowd" },
  kettle: { lore: "Somebody left it on.", weak: "Finish it fast, or stop shooting and let it cool. Water and cold work too", hint: "From line 11" },
  stilt: { lore: "It changed every bulb in Harrow. It never looked down.", weak: "Knock it over: a shove, a blast, or a dash between its legs. Down, it takes double", hint: "From line 13, where there are walls to cross" },
  moth: { lore: "The last warm thing they knew was a lamp.", weak: "Hold your fire and step out of the light. Any fire you leave behind draws them in", hint: "In clouds from line 16" },
  halves: { lore: "It never could decide.", weak: "End it with fire, a blast, a takedown, or something heavy. Then it stays down", hint: "From line 19" },
  snuffer: { lore: "It has slept badly since the lamps came in.", weak: "Fight it under a lamp or by a fire. In the light it is slow", hint: "From line 22, wherever a lamp still burns" },
  postmaster: { lore: "It still has your letter. It never says which one.", weak: "Shove its parcels back at it: dash into one. Three under it, and the bag splits", hint: "Waits on the school line, from line 15" },
  carousel: { lore: "The music stopped years ago. Nobody told the horses.", weak: "Stop a horse. Ring a bell beside the ring and its rider leans out: shoot that one", hint: "Waits at the end of Matinee, from line 6" },
  diver: { lore: "They paid by the hour, and never called it up.", weak: "When it is under you, stand by a car, a drum or a live wire, then step away", hint: "Waits where the water is, from line 11" },
  understudy: { lore: "It knows every one of your lines. It has never been asked to go on.", weak: "It plays the gun you hold. Swap guns and it loses the part for a moment", hint: "Waits at the Grand Hotel, from line 16" },
  signalman: { lore: "Every tram that never came, it still has.", weak: "Step off the lit lane and let it follow. Its own tram hits hardest", hint: "Waits at the Turntable, from line 9" },
  hush: { lore: "Before the bell there was only this.", weak: "Ring a bell a few steps from its footprints. Fire, smoke, water and paint show it too", hint: "Waits on Black Lake, and at the last stop" },
};
export const STREET_HINT: Record<StreetId, string> = {
  runaway: "Something heavy on the loose, on rails or a long street", window: "Listen for a voice in a building", organ: "Follow the music", surge: "Wait near a block full of hazards",
  crate: "A box too good to be open", lights: "Look for unlit lamps in a row", rival: "Watch for someone else running to a cache", toll: "Stay long enough to hear the river bell",
};
/** Where a stamp stands: how far, which steps are reached and which of those were collected. */
export interface Standing { have: number; known: boolean; reached: number; paid: number; next: number | null; /** 0 to 1 toward the next step */ share: number }
export function standing(s: Save, e: Entry): Standing {
  const have = countOf(s, e), reached = e.steps.filter((n) => have >= n).length, paid = Math.min(reached, s.book?.paid[e.key] ?? 0), next = e.steps[reached] ?? null, from = reached ? e.steps[reached - 1] : 0;
  return { have, known: e.kind === "tool" ? e.id in s.mastery : have > 0, reached, paid, next, share: next === null ? 1 : Math.max(0, Math.min(1, (have - from) / (next - from))) };
}
/** Ranks of weapon mastery come at the same steps as in meta.ts: 100 for the first, 120 more each time. */
const masteryRank = (xp: number) => { let r = 0, left = xp; while (r < 20 && left >= 100 + 120 * r) { left -= 100 + 120 * r; r++; } return r; };
export function countOf(s: Save, e: Entry): number {
  const b = s.book; if (e.kind === "tool") return masteryRank(s.mastery[e.id as WeaponId] ?? 0); if (!b) return 0;
  switch (e.kind) {
    case "foe": case "boss": return b.foe[e.id as FoeId] ?? 0;
    case "place": return b.place[e.id as BiomeId]?.n ?? 0;
    case "jobs": return b.place[e.id as BiomeId]?.jobs.length ?? 0;
    case "find": return b.find[e.id] ?? 0;
    case "chime": return b.chime[e.id as Family] ?? 0;
    case "street": return b.street[e.id as StreetId] ?? 0;
    case "bell": return b.bell[e.id as BellId] ?? 0;
    case "pair": case "recipe": return b.weld[e.id] ?? 0;
    case "trick": return b.trick[e.id as TrickId] ?? 0;
    case "odd": return b.odd?.[e.id as OddId] ?? 0;
    default: return b.gadget[e.id as GadgetId] ?? 0;
  }
}

// ------------------------------------------------------------------ stamps
export interface StampPay { scrap: number; bronze: number; marks: number; cores: number }
/** No scrap: scrap sets the pace of the climb, and the book must not change it. */
const PAY: StampPay[] = [{ scrap: 0, bronze: 1, marks: 2, cores: 0 }, { scrap: 0, bronze: 8, marks: 10, cores: 0 }, { scrap: 0, bronze: 50, marks: 50, cores: 0 }];
export function stampPay(e: Entry, step: number): StampPay {
  const p = PAY[metal(e, step)]; return e.kind === "boss" && step ? { ...p, cores: step === 2 ? 5 : 1 } : p;
}
/** Stamps ready to collect, on one page or in the whole book. */
export function stampsDue(s: Save, page?: PageId): number { let n = 0; for (const e of ENTRIES) if (!page || e.page === page) { const t = standing(s, e); n += t.reached - t.paid; } return n; }
export function stampsHeld(s: Save, page?: PageId): { have: number; of: number } { let have = 0, of = 0; for (const e of ENTRIES) if (!beyond(e) && (!page || e.page === page)) { have += standing(s, e).paid; of += e.steps.length; } return { have, of }; }
/** Share added to damage and health. Counts collected stamps only, so the number moves when the player presses. */
export function bookBonus(s: Save): number { const p = s.book?.paid; if (!p) return 0; let n = 0; for (const k in p) { const e = ENTRY[k]; if (e && !extra(e)) for (let i = 0; i < p[k] && i < e.steps.length; i++) n += WORTH[metal(e, i)]; } return (BOOK_BONUS * n) / FULL; }
/** Collects every waiting stamp, or one entry's. A full page earns its title. Null when nothing was waiting. */
export function takeStamps(s: Save, only = ""): (StampPay & { stamps: number; titles: string[] }) | null {
  const got = { scrap: 0, bronze: 0, marks: 0, cores: 0, stamps: 0, titles: [] as string[] }, b = s.book; if (!b) return null;
  for (const e of only ? ENTRIES.filter((q) => q.key === only) : ENTRIES) { const t = standing(s, e); for (let i = t.paid; i < t.reached; i++) { const p = stampPay(e, i); got.scrap += p.scrap; got.bronze += p.bronze; got.marks += p.marks; got.cores += p.cores; got.stamps++; } if (t.reached > t.paid) b.paid[e.key] = t.reached; }
  if (!got.stamps) return null;
  s.scrap += got.scrap; s.bronze += got.bronze; s.marks += got.marks; s.cores += got.cores;
  for (const p of PAGES) { const h = stampsHeld(s, p.id), own = `title:${p.title}`; if (h.have >= h.of && !s.cosmetics.owned.includes(own)) { s.cosmetics.owned.push(own); if (!s.cosmetics.title) s.cosmetics.title = p.title; got.titles.push(p.titleName); } }
  return got;
}

// ------------------------------------------------------------------ writing it down
const WELDS = new Set([...HYBRIDS, ...RECIPES].map((q) => q.id));
const add = <K extends string>(o: Partial<Record<K, number>>, k: K, n = 1) => { if (n > 0) o[k] = (o[k] ?? 0) + n; };
/** One finished zone. had: the finds carried in, so a find counts once a run. */
export function noteZone(s: Save, r: ZoneResult, spec: ZoneSpec, had: readonly string[]): void {
  const b = (s.book ??= newBook());
  for (const k in r.killsBy) if (FOE_IDS.includes(k as FoeId)) add(b.foe, k as FoeId, r.killsBy[k as FoeId]);
  for (const id of new Set(r.finds)) if (!had.includes(id) && FIND_BY_ID[id]) add(b.find, id);
  for (const f of CHIMES) if (familyCount(r.finds, f) >= 3 && familyCount(had, f) < 3) add(b.chime, f);
  for (const k of r.street ?? []) add(b.street, k);
  for (const k of new Set(r.welds ?? [])) if (WELDS.has(k)) add(b.weld, k);
  for (const k of TRICK_IDS) add(b.trick, k, r.tricks?.[k] ?? 0);
  const p = (b.place[spec.biome] ??= { n: 0, best: 0, jobs: [] }); p.best = Math.max(p.best, r.score);
  if (!r.cleared) return;
  p.n++; if (ROUTE_JOBS.includes(spec.job) && !p.jobs.includes(spec.job)) p.jobs.push(spec.job);
  for (const k of spec.odds ?? []) add((b.odd ??= {}), k); add(b.bell, r.bell); if (r.gadget) add(b.gadget, r.gadget);
}
/** A book for a save from before there was one, from what it still knows. Kills are shared out by the crowds it has met; finds, bells and street events were never kept. */
export function bookFrom(s: Pick<Save, "stats" | "director" | "lineOpen">): Book {
  const b = newBook(), seen = s.director.seen, zones = BIOMES.reduce((n, p) => n + (seen[`b:${p.id}`] ?? 0), 0); if (!zones) return b;
  const w: Partial<Record<FoeId, number>> = {}; let sum = 0;
  MIXES.forEach((m, i) => { const n = seen[`m:${i}`] ?? 0; if (n) for (const k in m.w) if ((FOE_LINE[k as FoeId] ?? 0) <= s.lineOpen) { const v = (n * m.w[k as FoeId]!) / (k === "drifter" ? 1 : 2); add(w, k as FoeId, v); sum += v; } });
  if (sum) for (const k in w) { const n = Math.floor((s.stats.kills * w[k as FoeId]!) / sum); if (n) b.foe[k as FoeId] = n; }
  // the bosses take turns by chance, so each gets a fair share of the lines and depths that were finished
  const ends = Math.floor((seen["j:boss"] ?? 0) * 0.6); (["sexton", "haulback", "choir", "lamplighter"] as FoeId[]).forEach((k, i) => { const n = Math.floor((ends + 3 - i) / 4); if (n) b.foe[k] = n; });
  if (seen["j:hunt"]) b.foe.marked = Math.ceil(seen["j:hunt"] * 0.7); if (seen["j:nest"]) b.foe.nest = Math.ceil(seen["j:nest"] * 2);
  for (const p of BIOMES) { const n = Math.floor((seen[`b:${p.id}`] ?? 0) * 0.8); if (n) b.place[p.id] = { n, best: 0, jobs: [] }; }
  return b;
}
/** Mends a book from storage. Anything odd is dropped. */
export function readBook(v: unknown): Book {
  const b = newBook(), o = (v && typeof v === "object" ? v : {}) as Record<string, any>, num = (x: unknown) => (typeof x === "number" && isFinite(x) && x > 0 ? Math.floor(x) : 0);
  const take = (to: Record<string, number>, from: unknown, ids: readonly string[]) => { if (from && typeof from === "object") for (const k of ids) { const n = num((from as Record<string, unknown>)[k]); if (n) to[k] = n; } };
  take(b.foe, o.foe, FOE_IDS); take(b.find, o.find, FINDS.map((f) => f.id)); take(b.chime, o.chime, CHIMES); take(b.street, o.street, EVENT_IDS); take(b.bell, o.bell, BELL_IDS); take(b.gadget, o.gadget, GADGET_IDS); take(b.weld, o.weld, [...WELDS]); take(b.trick, o.trick, TRICK_IDS); take(b.odd, o.odd, ODD_IDS);
  for (const p of BIOMES) { const q = o.place?.[p.id]; if (q && typeof q === "object") b.place[p.id] = { n: num(q.n), best: num(q.best), jobs: Array.isArray(q.jobs) ? ROUTE_JOBS.filter((j) => q.jobs.includes(j)) : [] }; }
  if (o.paid && typeof o.paid === "object") for (const e of ENTRIES) { const n = Math.min(e.steps.length, num(o.paid[e.key])); if (n) b.paid[e.key] = n; }
  return b;
}
/** For saves that come from a phone: holds every count to what its zones and kills could have given. s must already hold the checked stats, mastery and line. */
export function holdBook(book: unknown, s: Save): { cut: boolean; pay: StampPay } {
  const b = readBook(book), z = s.stats.zones; let cut = false, left = Math.ceil(s.stats.kills * 1.05) + z; /* a book made from an old save shares its kills out by estimate */
  const cap = (o: Partial<Record<string, number>>, max: number) => { for (const k in o) if (o[k]! > max) { cut = true; if (max > 0) o[k] = max; else delete o[k]; } };
  for (const k of FOE_IDS) { const n = b.foe[k] ?? 0, m = Math.min(left, isBoss(k) || k === "marked" ? 2 * z : k === "nest" ? 6 * z : left); if (n > m) { cut = true; if (m > 0) b.foe[k] = m; else delete b.foe[k]; } left -= Math.min(n, m); }
  cap(b.find, z); cap(b.chime, z); cap(b.street, 2 * z); cap(b.bell, z); cap(b.gadget, z); cap(b.weld, z); cap(b.trick, 12 * z); cap(b.odd, s.lineOpen > 30 ? z : 0);
  let zones = z; for (const p of BIOMES) { const q = b.place[p.id]; if (!q) continue; if (q.n > zones) { cut = true; q.n = zones; } zones -= q.n; q.best = Math.min(q.best, 2e6); if (q.jobs.length > q.n) { if (q.n < q.jobs.length && q.n === 0) cut = true; q.jobs = q.jobs.slice(0, q.n); } }
  s.book = b; const pay: StampPay = { scrap: 0, bronze: 0, marks: 0, cores: 0 };
  for (const e of ENTRIES) { const n = b.paid[e.key] ?? 0, r = standing(s, e).reached; if (n > r) { cut = true; if (r) b.paid[e.key] = r; else delete b.paid[e.key]; } for (let i = 0; i < Math.min(n, r); i++) { const p = stampPay(e, i); pay.scrap += p.scrap; pay.bronze += p.bronze; pay.marks += p.marks; pay.cores += p.cores; } }
  return { cut, pay };
}
