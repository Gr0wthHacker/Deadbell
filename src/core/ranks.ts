/** Named steps on the way up in Power. Each pays once, when the player comes home from a run or collects it on the Power screen. */
import type { Save } from "./meta";

export interface RankPay { scrap: number; bronze: number; marks: number; cores: number }
export interface PowerRank { at: number; name: string; pay: RankPay }
const r = (at: number, name: string, scrap: number, bronze: number, marks: number, cores = 0): PowerRank => ({ at, name, pay: { scrap, bronze, marks, cores } });
/** Close together at first, so a new player reaches one in the first session. Never reorder these: a save keeps how many it was paid for. */
export const RANKS: PowerRank[] = [
  r(1250, "Lamp Carrier", 60, 5, 10), r(1500, "Rope Hand", 90, 8, 10), r(2000, "Gate Runner", 140, 12, 15), r(2500, "Switch Hand", 190, 16, 15),
  r(3000, "Signal Keeper", 240, 20, 20, 1), r(4000, "Night Conductor", 320, 30, 20), r(5000, "Line Captain", 420, 40, 25, 1), r(6500, "Bell Founder", 550, 55, 25),
  r(8000, "Crossing Master", 700, 70, 30, 1), r(10000, "Yard Master", 900, 90, 30, 2), r(12500, "Tower Ringer", 1100, 110, 40, 2), r(15000, "Storm Ringer", 1400, 130, 40, 2),
  r(18000, "Iron Voice", 1700, 160, 50, 2), r(22000, "City Bell", 2100, 200, 50, 3), r(26000, "Last Light", 2500, 240, 60, 3), r(30000, "Deadbell", 3000, 300, 80, 3),
];
/** How many ranks this much Power reaches. */
export function ranksAt(power: number): number { let n = 0; while (n < RANKS.length && power >= RANKS[n].at) n++; return n; }
/** Everything a screen needs. A rank once paid is kept, even if a change of Ringer lowers Power for now. */
export interface RankView {
  /** name of the rank held, or "" before the first */ name: string;
  next: PowerRank | null; /** 0 to 1 on the way to the next rank */ share: number;
  /** ready to show: "Next: Signal Keeper at 3,000" */ line: string;
  /** reached and not paid yet, lowest first */ due: PowerRank[];
}
export function rankView(s: Save, power: number): RankView {
  const at = ranksAt(power), n = Math.max(s.ranked, at), next = RANKS[n] ?? null, from = n ? RANKS[n - 1].at : 1000;
  return { name: n ? RANKS[n - 1].name : "", next, share: next ? Math.max(0, Math.min(1, (power - from) / (next.at - from))) : 1, line: next ? `Next: ${next.name} at ${next.at.toLocaleString("en-US")}` : "Top rank reached", due: RANKS.slice(s.ranked, at) };
}
export function rankPay(list: readonly PowerRank[]): RankPay { return list.reduce((a, q) => ({ scrap: a.scrap + q.pay.scrap, bronze: a.bronze + q.pay.bronze, marks: a.marks + q.pay.marks, cores: a.cores + q.pay.cores }), { scrap: 0, bronze: 0, marks: 0, cores: 0 }); }
/** Pays every rank this Power has reached and the save was not paid for. Returns them. The second call pays nothing. */
export function payRanks(s: Save, power: number): PowerRank[] {
  const due = RANKS.slice(s.ranked, ranksAt(power)), p = rankPay(due);
  s.scrap += p.scrap; s.bronze += p.bronze; s.marks += p.marks; s.cores += p.cores; s.ranked += due.length;
  return due;
}
