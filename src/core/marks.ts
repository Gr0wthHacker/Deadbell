/** Three marks for each line, to collect on any ride: clear it, clear it the way that suits it, and beat its score. Each pays once, a little. */
import { FOES, type FoeId } from "./data";
import { LINES, lineOf } from "./lines";
import { bronzeAt, storeJunk, type Save } from "./meta";
import { partsAt, PARTS, type PartId } from "./parts";
import type { ZoneResult } from "./contract";
import { rideScrap } from "./shop";

/** quiet: Stir never over this. bell: no bell thrown. fast: minutes. people, city (put down by hazards), peal, behind (takedowns), hordes and foe: how many. whole: health left at the end, in percent */
export type Way = "quiet" | "bell" | "fast" | "people" | "city" | "peal" | "behind" | "hordes" | "foe" | "whole";
const WAY: Record<number, [Way, number]> = {
  1: ["bell", 0], 2: ["people", 2], 3: ["foe", 200], 4: ["city", 400], 5: ["foe", 200], 6: ["behind", 8], 7: ["foe", 25], 8: ["peal", 150], 9: ["fast", 10], 10: ["city", 900],
  11: ["foe", 60], 12: ["people", 2], 13: ["foe", 80], 14: ["whole", 80], 15: ["quiet", 4], 16: ["people", 2], 17: ["fast", 10], 18: ["hordes", 8], 19: ["behind", 10], 20: ["fast", 10],
  21: ["city", 1500], 22: ["foe", 80], 23: ["quiet", 4], 24: ["city", 1500], 25: ["peal", 220], 26: ["people", 2], 27: ["foe", 80], 28: ["behind", 12], 29: ["hordes", 8], 30: ["whole", 50],
};
/** the score each line asks for, in thousands: about what a skilled player gets on a good ride. Measured with tools/marks.ts, as are the numbers above */
const SCORE = [22, 35, 55, 32, 46, 52, 50, 72, 56, 70, 58, 64, 85, 84, 110, 66, 86, 110, 78, 90, 140, 85, 95, 150, 120, 110, 110, 150, 120, 130];
export const targetOf = (line: number): number => SCORE[Math.max(1, Math.min(30, line)) - 1] * 1000;
/** more than one of them */
export const manyOf = (id: FoeId): string => (id === "halves" ? "Halves" : id === "echo" ? "Echoes" : `${FOES[id].name}s`);
export const wayOf = (line: number): { way: Way; n: number; text: string } => {
  const [way, n] = WAY[Math.max(1, Math.min(30, line))];
  const text: Record<Way, string> = { bell: "Never throw your bell", quiet: `Never go over ${n} bells of Stir`, fast: `All four stops in ${n} minutes`, people: `Bring ${n} people home`, city: `${n.toLocaleString("en-US")} put down by the street itself`, peal: `A peal of ${n}`, behind: `${n} taken down from behind`, hordes: `Break ${n} hordes`, foe: `Put down ${n} ${manyOf(lineOf(line).foe)}`, whole: `End with ${n}% health` };
  return { way, n, text: text[way] };
};
/** How far a whole ride got with the second mark, and whether that is enough. */
export function wayDone(line: number, rs: readonly ZoneResult[]): { have: number; ok: boolean } {
  const { way, n } = wayOf(line), sum = (f: (r: ZoneResult) => number) => rs.reduce((a, r) => a + f(r), 0), top = (f: (r: ZoneResult) => number) => rs.reduce((a, r) => Math.max(a, f(r)), 0), all = rs.length > 0;
  if (way === "bell") { const have = sum((r) => r.rung ?? 1); return { have, ok: all && have === 0 }; }
  if (way === "quiet") { const have = top((r) => r.stirMax); return { have, ok: all && have <= n }; }
  if (way === "fast") { const have = sum((r) => r.seconds) / 60; return { have, ok: all && have <= n }; }
  const have = way === "people" ? sum((r) => r.rescued) : way === "city" ? sum((r) => r.hazardKills) : way === "peal" ? top((r) => r.bestPeal) : way === "behind" ? sum((r) => r.takedowns) : way === "hordes" ? sum((r) => r.hordes ?? 0) : way === "foe" ? sum((r) => r.killsBy[lineOf(line).foe] ?? 0) : Math.round((rs[rs.length - 1]?.hp ?? 0) * 100);
  return { have, ok: have >= n };
}
export const MARKS = 3;
/** bit k is mark k */
export const marksOf = (s: Pick<Save, "lineMarks">, line: number): number => s.lineMarks?.[line] ?? 0;
export const hasMark = (s: Pick<Save, "lineMarks">, line: number, k: number): boolean => !!(marksOf(s, line) & (1 << k));
export const markCount = (s: Pick<Save, "lineMarks">, line: number): number => [0, 1, 2].filter((k) => hasMark(s, line, k)).length;
export const marksHeld = (s: Pick<Save, "lineMarks">): number => LINES.reduce((n, l) => n + markCount(s, l.n), 0);
/** the piece of junk the second mark of a line pays: always the same one, a good or rare one of those the line has */
export function markPart(line: number): PartId { const p = partsAt(line), good = p.filter((q) => PARTS[q].tier !== "plain"), of = good.length ? good : p; return of[(line * 7) % of.length]; }
export interface Pay { bronze: number; part: PartId | null; scrap: number }
export const markPay = (line: number, k: number): Pay => ({ bronze: k === 0 ? Math.round(4 * bronzeAt(line)) : 0, part: k === 1 ? markPart(line) : null, scrap: k === 2 ? Math.round((rideScrap(line) * 0.6) / 5) * 5 : 0 });
export const markText = (line: number, k: number): string => (k === 0 ? "Clear the line" : k === 1 ? wayOf(line).text : `Score ${targetOf(line).toLocaleString("en-US")}`);

/** marks earned by one ride, and what they paid in all */
export interface Won { line: number; got: number[]; pay: { bronze: number; scrap: number; parts: PartId[] } }
/** Only a cleared line earns marks, and each only once. Null when there is nothing new. */
export function payMarks(s: Save, run: { level: number; over: string; played: { result: ZoneResult }[] }): Won | null {
  if (run.over !== "cleared") return null; const l = run.level, rs = run.played.map((p) => p.result), score = rs.reduce((n, r) => n + r.score, 0), ok = [true, wayDone(l, rs).ok, score >= targetOf(l)], got = ok.flatMap((v, k) => (v && !hasMark(s, l, k) ? [k] : [])); if (!got.length) return null;
  const pay: Won["pay"] = { bronze: 0, scrap: 0, parts: [] }; for (const k of got) { const p = markPay(l, k); pay.bronze += p.bronze; pay.scrap += p.scrap; if (p.part) pay.parts.push(p.part); }
  s.lineMarks[l] = got.reduce((m, k) => m | (1 << k), marksOf(s, l)); s.bronze += pay.bronze; s.scrap += pay.scrap + storeJunk(s, pay.parts); return { line: l, got, pay };
}
/** Marks from storage. A save from before there were any gets those its best scores show, unpaid. */
export function readMarks(o: unknown, linesDone: Record<string, number>): Record<string, number> {
  const out: Record<string, number> = {}; for (const { n } of LINES) { const v = o && typeof o === "object" ? Number((o as Record<string, unknown>)[n]) : NaN; let m = Number.isInteger(v) && v > 0 ? v & 7 : 0; if (linesDone[n]) m |= 1; if (!o && linesDone[n] >= targetOf(n)) m |= 4; if (m) out[n] = m; } return out;
}
/** lines that are clear and have a mark open, the nearest to the last one first */
export const openMarks = (s: Pick<Save, "lineMarks" | "linesDone">): number[] => LINES.map((l) => l.n).filter((n) => s.linesDone[n] && markCount(s, n) < MARKS).reverse();
