/** What a ride brings home in scrap, and how many rides a look takes. Usage: npx vite-node tools/scrap.ts scrap [players, default 12]
 *  A stop pays what the human-like bots of balance.ts carry home: about 95 when cleared and 50 when not, on every line, before the line's own yield. A person leaves a little lying.
 *  The saver puts a quarter of every ride aside and spends the rest on Power. That is fair as long as the saver still climbs as fast as the climb in power_sim.ts, which its tests hold. */
import { SCRAP_PRICE } from "../src/core/looks";
import { refineCost } from "../src/core/gear";
import type { HallBonus, Save } from "../src/core/meta";
import { simulate, spend, type Take } from "./power_sim";

export const TAKE: Take = { won: [66, 104], lost: [26, 60] }, SHARE = 0.25;
export interface Ride { n: number; line: number; got: number; /** put aside so far */ jar: number; purse: number; /** the line ridden, and whether it was finished */ at: number; won: boolean }
/** One player's rides: a regular one, 45 minutes a day in a guild of 18. share: how much of the scrap is put aside. take: null pays what the climb in power_sim.ts counts on */
export function rides(seed: number, share: number, days = 90, take: Take | null = TAKE): Ride[] {
  const out: Ride[] = []; let jar = 0, last = 0;
  simulate("regular", 45, 0, 18, days, seed, 1, { ...(take ? { take } : {}), spend: (s: Save, h: HallBonus) => { const a = Math.floor(Math.max(0, s.scrap - last) * share); jar += a; s.scrap -= a; const n = spend(s, h); last = s.scrap; return n; }, ride: (r) => out.push({ n: r.n, line: Math.min(31, r.s.lineOpen), got: r.got, jar, purse: r.s.scrap, at: r.level, won: r.won }) }); return out;
}
export const mean = (a: number[]) => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length);
/** what a ride pays near a line */
export const payNear = (a: Ride[][], line: number) => mean(a.flat().filter((r) => (line < 3 || line > 29 ? r.line === line : Math.abs(r.line - line) <= 1)).map((r) => r.got));
/** how many rides a line takes before it is finished, on average, with the Power that comes in between */
export const triesAt = (a: Ride[][], line: number) => mean(a.flatMap((r) => { const t = r.filter((q) => q.at === line), k = t.findIndex((q) => q.won); return k < 0 ? [] : [k + 1]; }));
/** and how many rides on easier lines were taken in between */
export const asideAt = (a: Ride[][], line: number) => mean(a.flatMap((r) => { const i = r.findIndex((q) => q.at === line), k = r.findIndex((q) => q.at === line && q.won); return i < 0 || k < 0 ? [] : [r.slice(i, k).filter((q) => q.at < line).length]; }));
/** the line open after a ride, on average */
export const lineAt = (a: Ride[][], ride: number) => mean(a.map((r) => r[ride - 1]?.line ?? 31));
/** the ride after which the jar holds this much */
export const firstAt = (a: Ride[][], cost: number) => a.map((r) => r.findIndex((q) => q.jar >= cost) + 1).filter(Boolean).sort((x, y) => x - y);
if (process.argv.includes("scrap")) {
  const f = (x: number, w = 7) => (isFinite(x) ? x < 100 ? x.toFixed(1) : String(Math.round(x)) : "never").padStart(w), n = Number(process.argv.find((a) => /^\d+$/.test(a)) ?? 12), seeds = Array.from({ length: n }, (_, i) => 11 + i * 37), save = seeds.map((s) => rides(s, SHARE)), all = seeds.map((s) => rides(s, 0)), model = seeds.map((s) => rides(s, 0, 90, null));
  console.log("line   a ride pays   rides for 5,000 / 10,000, a quarter put aside   everything put aside");
  for (const L of [2, 5, 10, 15, 20, 25, 30, 31]) { const got = payNear(save, L); console.log(`${(L > 30 ? "deep" : String(L)).padEnd(5)}${f(got, 11)}${f(SCRAP_PRICE.plain / got / SHARE, 26)}${f(SCRAP_PRICE.lord / got / SHARE, 9)}${f(SCRAP_PRICE.plain / got, 26)}${f(SCRAP_PRICE.lord / got, 8)}`); }
  console.log("\nline open after ride       10     25     40     60    100    150    200"); for (const [name, a] of [["the climb the tests hold", model], ["all scrap on Power", all], ["a quarter put aside", save]] as const) console.log(name.padEnd(25) + [10, 25, 40, 60, 100, 150, 200].map((k) => f(lineAt(a, k))).join(""));
  console.log("\ntries a line takes, a quarter put aside: " + Array.from({ length: 30 }, (_, i) => `${i + 1}: ${triesAt(save, i + 1).toFixed(1)}`).join("  ")); console.log("rides on easier lines while stuck there: " + [8, 15, 22, 30].map((l) => `${l}: ${asideAt(save, l).toFixed(1)}`).join("  "));
  for (const [name, c] of [["first regular look", SCRAP_PRICE.plain], ["first Lord piece", SCRAP_PRICE.lord]] as const) { const k = firstAt(save, c); console.log(`${name} at ride ${k[k.length >> 1]} (${k[0]} to ${k.at(-1)})`); }
  console.log(`past line 30 a ride leaves ${Math.round(mean(all.flatMap((r) => { const d = r.filter((q) => q.line > 30); return d.length > 20 ? [(d.at(-1)!.purse - d[0].purse) / d.length] : []; })))} scrap that Power has no use for. The 30th refine costs ${refineCost(30).scrap}`);
}
