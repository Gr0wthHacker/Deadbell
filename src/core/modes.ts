/** Side rides: five short ways to play beside the lines. What each one is, when it opens, what it pays home, and when home offers it.
 *  What happens in the street is in modeplay.ts. Nothing here is sold, and there are no tries to run out of. */
import type { ZoneResult } from "./contract";
import type { JobId } from "./data";
import { partsAt, PARTS, type PartId } from "./parts";
import { Rng } from "./rng";

export type ModeId = "junk" | "watch" | "cavein" | "quiet" | "bosses";
export interface ModeDef {
  id: ModeId; name: string; /** the one line a new player reads */ line: string; goal: string; /** what is different about it */ rule: string; time: string;
  /** opens when this line is open, and why then */ at: number; after: string;
  /** the job its street is laid out for */ job: JobId;
  /** what it pays, in words, and later the same day */ pays: string; less: string; /** the result, in words */ won: string; lost: string; /** pictures: the mode, the reward */ pic: string; glyph: string; gift: string;
}
export const MODES: Record<ModeId, ModeDef> = {
  junk: { id: "junk", name: "Junk run", line: "Three minutes. Every gun falls apart when it runs dry, so grab, weld and keep going", goal: "Put down enough of them in three minutes", rule: "No reloading. An empty gun is gone. Welding fills it again", time: "3 min", at: 2, after: "You know the bench now", job: "endless", pays: "2 pieces of junk you choose", less: "1 piece", won: "Enough of them", lost: "Time ran out", pic: "job_gather", glyph: "scrap", gift: "scrap" },
  watch: { id: "watch", name: "Night watch", line: "They want the big bell. Block the ways in, then hold it through five waves", goal: "Keep the bell standing for five waves", rule: "They go for the bell, not for you. You build before each wave", time: "4 min", at: 4, after: "You can block a street now", job: "hold", pays: "Bronze", less: "a third of the bronze", won: "The bell still stands", lost: "The bell is down", pic: "job_still", glyph: "hand", gift: "bronze" },
  cavein: { id: "cavein", name: "Cave-in", line: "The street is falling in behind you. Run from lamp to lamp and reach the tram", goal: "Reach the tram before the street is gone", rule: "The ground goes. Standing still to fight loses the race", time: "2 min", at: 5, after: "You know your way round a street now", job: "endless", pays: "Padded clothes", less: "scrap", won: "Out in time", lost: "The street took you", pic: "job_lamps", glyph: "dash", gift: "coat" },
  quiet: { id: "quiet", name: "Quiet round", line: "No guns. Creep in, take four keepsakes and walk out while they sleep", goal: "Take four keepsakes and get to the tram stop", rule: "No guns. The third alarm ends it", time: "2 min", at: 7, after: "You know how to creep now", job: "quiet", pays: "Someone for your bunkhouse", less: "medicine", won: "Nobody heard a thing", lost: "The whole street is up", pic: "job_quiet", glyph: "quiet", gift: "build_bunkhouse" },
  bosses: { id: "bosses", name: "Boss bell", line: "Three bosses, one after another. You have one heal, so choose when", goal: "Bring down three bosses", rule: "One heal for the whole fight", time: "3 min", at: 9, after: "You have met every boss now", job: "boss", pays: "A boss core", less: "bronze", won: "All three are down", lost: "The bosses won", pic: "job_boss", glyph: "boss", gift: "core" },
};
export const MODE_IDS = Object.keys(MODES) as ModeId[];
export const isMode = (m: string): m is ModeId => m in MODES;
/** clears a day, over all of them, that pay in full */
export const FULL = 2;

/** What the save remembers about them. */
export interface ModeState {
  /** the day the count is for, and clears that day */ day: string; n: number;
  /** best score and quickest or longest clear, tries and clears */ best: Partial<Record<ModeId, { score: number; secs: number; tries: number; wins: number }>>;
  /** already shown as new */ told: ModeId[]; /** the day the card at home was put away */ away: string;
  /** falls in a row on the line that is open, and on which stop the last one was */ line: number; falls: number; stop: number; /** junk asked for last */ want: PartId | null;
}
export const newModes = (): ModeState => ({ day: "", n: 0, best: {}, told: [], away: "", line: 0, falls: 0, stop: 0, want: null });
/** Reads it from a save of any age. */
export function readModes(o: any): ModeState {
  const s = newModes(), num = (v: unknown) => (typeof v === "number" && Number.isFinite(v) && v >= 0 ? v : 0); if (!o || typeof o !== "object") return s;
  s.day = typeof o.day === "string" ? o.day : ""; s.away = typeof o.away === "string" ? o.away : ""; s.n = num(o.n); s.line = num(o.line); s.falls = num(o.falls); s.stop = num(o.stop); s.want = typeof o.want === "string" && o.want in PARTS ? o.want : null;
  if (Array.isArray(o.told)) s.told = MODE_IDS.filter((m) => o.told.includes(m));
  for (const m of MODE_IDS) { const b = o.best?.[m]; if (b && typeof b === "object") s.best[m] = { score: num(b.score), secs: num(b.secs), tries: num(b.tries), wins: num(b.wins) }; }
  return s;
}
type Has = { lineOpen: number; modes?: ModeState };
export const modesOf = (s: Has): ModeState => (s.modes ??= newModes());
export const modeOpen = (s: Has, m: ModeId) => s.lineOpen >= MODES[m].at;
export const openModes = (s: Has): ModeId[] => MODE_IDS.filter((m) => modeOpen(s, m));
/** the next one to open, for the list */
export const nextMode = (s: Has): ModeId | null => MODE_IDS.find((m) => !modeOpen(s, m)) ?? null;
/** clears that still pay in full today */
export const fullLeft = (s: Has, day: string) => Math.max(0, FULL - (modesOf(s).day === day ? modesOf(s).n : 0));

/** Three kinds of junk to choose from, the same all day. */
export function junkChoice(id: string, line: number, day: string): PartId[] { const g = new Rng(hash(`${id}|${day}`), "junkrun"), p = partsAt(line); return g.shuffle([...p]).slice(0, 3); }
const hash = (t: string) => { let h = 2166136261 >>> 0; for (let i = 0; i < t.length; i++) h = Math.imul(h ^ t.charCodeAt(i), 16777619) >>> 0; return h; };

// ------------------------------------------------------------------ when home speaks of one
/** After each line ride: counts falls in a row on the open line. A clear, or a new line, starts it again. */
export function noteLine(s: Has, level: number, over: string, stop: number): void {
  const m = modesOf(s), end = s.lineOpen > 30; if (over === "cleared") { if (level === m.line || level >= s.lineOpen || !m.falls) { m.falls = 0; m.line = s.lineOpen; } return; } // an easier line ridden in between keeps the count
  if (over !== "down" || (level !== s.lineOpen && !end)) return; if (m.line !== level) { m.line = level; m.falls = 0; } m.falls++; m.stop = stop;
}
export interface Card { id: ModeId; kind: "stuck" | "new"; head: string; text: string }
/** At most one card, and never after a first fall. needs: what the player is short of, most wanted first. */
export function offerMode(s: Has, day: string, needs: ModeId[]): Card | null {
  const m = modesOf(s); if (m.away === day || !openModes(s).length) return null;
  if (m.falls >= 2 && m.line === s.lineOpen && fullLeft(s, day) > 0) { const id = needs.find((q) => modeOpen(s, q)) ?? openModes(s)[0]; return { id, kind: "stuck", head: `Stuck on line ${s.lineOpen}?`, text: HELP[id] }; }
  const fresh = [...openModes(s)].reverse().find((q) => !m.told.includes(q)); if (!fresh || m.falls === 1) return null;
  return { id: fresh, kind: "new", head: `New: ${MODES[fresh].name}`, text: `${MODES[fresh].after}. Pays ${small(MODES[fresh].pays)}` };
}
const HELP: Record<ModeId, string> = { junk: "Junk run pays junk you choose, to weld on your gun", watch: "Night watch pays bronze for your gun", cavein: "Cave-in pays padded clothes, which take blasts better", quiet: "Quiet round brings home someone to ride with you", bosses: "Boss bell pays a boss core for better gear" };
const small = (t: string) => t.charAt(0).toLowerCase() + t.slice(1);
/** What would help most, from what is missing. The caller knows the save; this only puts the answers in order. */
export function needsOf(o: { /** fell to the boss */ boss: boolean; coreShort: boolean; people: number; padded: boolean; bronzeShort: boolean; room: boolean }): ModeId[] {
  const out: ModeId[] = []; if (o.coreShort) out.push("bosses"); if (!o.people) out.push("quiet"); if (o.bronzeShort) out.push("watch"); if (o.boss && !o.padded) out.push("cavein"); if (o.room) out.push("junk"); if (!o.padded) out.push("cavein"); out.push("watch", "junk");
  return out.filter((m, i) => out.indexOf(m) === i);
}
/** Marks the card as seen, or puts all cards away for the day. */
export function putAway(s: Has, day: string, id: ModeId): void { const m = modesOf(s); m.away = day; if (!m.told.includes(id)) m.told.push(id); }
export function tellMode(s: Has, id: ModeId): void { const m = modesOf(s); if (!m.told.includes(id)) m.told.push(id); }

// ------------------------------------------------------------------ what it pays
/** What a finished side ride brings home. The caller puts it in the save. */
export interface ModePay { id: ModeId; won: boolean; full: boolean; /** clears that still pay in full today */ left: number; best: boolean; part: PartId | null; parts: number; bronze: number; scrap: number; meds: number; cores: number; person: boolean; padded: boolean; /** for the first clear ever */ marks: number }
/** base: bronze a good stop of this line pays. got: how far it went, 0 to 1. */
export function modePay(s: Has, m: ModeId, r: ZoneResult, day: string, base: number, want: PartId | null): ModePay {
  const st = modesOf(s), won = r.cleared, got = won ? 1 : Math.min(0.9, r.goal ?? 0); if (st.day !== day) { st.day = day; st.n = 0; } const full = st.n < FULL, k = (won ? 1 : got * 0.4) * (full ? 1 : 1 / 3);
  const b = (st.best[m] ??= { score: 0, secs: 0, tries: 0, wins: 0 }), best = r.score > b.score; b.tries++; if (best) b.score = r.score; if (won) { b.wins++; if (!b.secs || r.seconds < b.secs) b.secs = r.seconds; st.n++; } tellMode(s, m);
  const p: ModePay = { id: m, won, full, left: Math.max(0, FULL - st.n), best, part: null, parts: 0, bronze: 0, scrap: 0, meds: 0, cores: 0, person: false, padded: false, marks: won && b.wins === 1 ? 25 : 0 };
  if (m === "junk") { p.parts = won ? (full ? 2 : 1) : full && got >= 0.5 ? 1 : 0; p.part = p.parts ? want : null; }
  else if (m === "watch") p.bronze = Math.round(base * 3 * k);
  else if (m === "cavein") { p.padded = won && full; if (!p.padded) p.scrap = Math.round(base * 30 * (won ? 1 / 3 : got * 0.4)); }
  else if (m === "quiet") { p.person = won && full; if (!p.person) p.meds = Math.round(6 * (won ? 1 / 3 : got * 0.4)); }
  else { p.cores = won && full ? 1 : 0; if (!p.cores) p.bronze = Math.round(base * 2 * (won ? 1 / 3 : got * 0.4)); }
  return p;
}
