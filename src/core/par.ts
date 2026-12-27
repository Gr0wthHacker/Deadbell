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
  job: {power: {score: 10200, noise: 950}, cell: {score: 5200, noise: 3040}, gather: {score: 7500, noise: 1020}, escort: {score: 8900, noise: 1560}, nest: {score: 17300, noise: 3930}, vault: {score: 13300, noise: 1300}, still: {score: 7200, noise: 1140}, hunt: {score: 11300, noise: 2000}, boss: {score: 15000, noise: 4130}},
  daily: [2.08, 1, 0.68],
  weekly: [1.49, 1.02, 0.31],
  hush: [0.68, 1.16, 2.14],
  night: {tin: [400, 210, 160], copper: [380, 200, 150], iron: [390, 210, 150], bronze: [300, 190, 130], silver: [560, 220, 170], gold: [470, 260, 190]},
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
