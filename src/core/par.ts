/** Targets on the solo boards, measured by playing human-like bots through real event days. The table is written by tools/par.ts: rerun it after any balance change. */
import { RULES, type JobId } from "./data";
import { hashStr } from "./rng";
import { emptyMemory, makeOffers, remember, type Run } from "./route";
import type { BracketId } from "./guild";
import type { ZoneSpec } from "./gen/zone";

export interface ParTable {
  /** what an average player scores, and how much noise a clear makes, on each job with no rules */
  job: Partial<Record<JobId, { score: number; noise: number }>>;
  /** top, middle and low target as a share of what the day's zones are worth */
  daily: number[]; weekly: number[]; hush: number[];
  /** seconds in the Long Night */
  night: Record<BracketId, number[]>;
  /** depth in the Deep Line */
  deep: number[];
}
// table: start
export const PAR: ParTable = {
  job: {power: {score: 27300, noise: 3890}, cell: {score: 7200, noise: 520}, gather: {score: 11300, noise: 1180}, escort: {score: 15400, noise: 3470}, nest: {score: 16700, noise: 3050}, vault: {score: 26300, noise: 1480}, still: {score: 9400, noise: 1630}, hunt: {score: 10300, noise: 1760}, boss: {score: 10100, noise: 1870}, hold: {score: 22100, noise: 1530}, lamps: {score: 27200, noise: 1410}, cart: {score: 18300, noise: 2340}, pit: {score: 12800, noise: 1740}, quiet: {score: 13900, noise: 4050}},
  daily: [2, 1, 0.54],
  weekly: [1.48, 0.77, 0.21],
  hush: [0.65, 1.24, 1.82],
  night: {tin: [550, 410, 280], copper: [490, 230, 130], iron: [630, 350, 120], bronze: [610, 330, 190], silver: [660, 360, 240], gold: [440, 200, 120]},
  deep: [9, 4, 1],
};
// table: end

/** The zones of an equal-kit event, known from its key alone ("daily|2026-12-28", "weekly|2026-W53"). */
export function eventZones(b: "daily" | "weekly", key: string): ZoneSpec[] {
  const seed = hashStr(key), week = b === "weekly";
  const run = { mode: b, seed, level: (week ? 9 : 6) + (seed % 5), stop: 0, stops: week ? 4 : 1, cards: 1, equal: true, memory: emptyMemory(), routeRerolls: 0, extraRule: null } as unknown as Run, out: ZoneSpec[] = [];
  for (; run.stop < run.stops; run.stop++) { const s = makeOffers(run)[0].spec; out.push(s); remember(run.memory, s); }
  return out;
}
const typical = (j: JobId) => PAR.job[j] ?? PAR.job.power!;
/** What an average run through these zones scores: each job's usual score, raised by its rules. */
export function worth(zones: ZoneSpec[]): number { return zones.reduce((n, z) => n + typical(z.job).score * (1 + z.rules.reduce((k, r) => k + RULES[r].score, 0)), 0); }
export function loudness(zones: ZoneSpec[]): number { return zones.reduce((n, z) => n + typical(z.job).noise, 0); }

const NAMES = ["Par: Full Peal", "Par: Chorus", "Par: Ring"], round = (v: number, to: number) => Math.round(v / to) * to;
let last: { k: string; v: { name: string; value: number }[] }[] = [];
/** Top, middle and low target for a board. key is parKey() in boards.ts. */
export function parScores(b: string, key: string): { name: string; value: number }[] {
  const k = `${b}>${key}`, had = last.find((q) => q.k === k); if (had) return had.v.map((q) => ({ ...q }));
  let v: number[] = [];
  if (b === "daily" || b === "weekly") { const w = worth(eventZones(b, key)); v = PAR[b].map((f) => round(w * f, 50)); }
  else if (b === "hush") { const w = loudness(eventZones("daily", key.replace(/^hush/, "daily"))); v = PAR.hush.map((f) => round(w * f, 10)); }
  else if (b === "night") v = PAR.night[(key.split("|").pop() ?? "") as BracketId] ?? PAR.night.tin;
  else if (b === "deep") v = PAR.deep.map((d) => d * 1e6);
  const out = v.map((value, i) => ({ name: NAMES[i], value })); last = [{ k, v: out }, ...last].slice(0, 12);
  return out.map((q) => ({ ...q }));
}
