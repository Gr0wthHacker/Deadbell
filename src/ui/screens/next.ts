/** What is worth doing next: the real gain waiting in the bag, the nearest reward, the line that is a fair fight, and which tabs have something new. Plain sums, no screens. */
import { SLOT_IDS, type SlotId } from "../../core/gear";
import { CONTRACT_BY_ID, DEPOT, matchup, power, recommendedPower, type BuildingId, type Save } from "../../core/meta";
import type { Offer } from "../../core/route";
import { dayKey } from "../../core/route";
import { rankView } from "../../core/ranks";
import { landReady } from "./book";
import { plan, priced, toBuilding } from "./depot";
import type { App, ScreenId } from "./app";

const copy = (s: Save): Save => JSON.parse(JSON.stringify(s));
export interface GearNow { /** better items in the bag, one for a slot */ wear: { slot: SlotId; id: number }[]; /** Power from putting them on */ worn: number; /** Power from putting them on and raising levels with the scrap at hand */ all: number }
let memo = "", last: GearNow | null = null;
/** Everything Gear can add right now without a ride, as one number. */
export function gearNow(app: App): GearNow {
  const s = app.save, key = JSON.stringify([s.id, s.scrap, s.items, s.equipped, s.depot, s.ringer, s.ringerXp, s.totalXp, s.book, app.hall]); if (last && key === memo) return last;
  const c = copy(s), start = power(c, app.hall), wear: GearNow["wear"] = [];
  for (const sl of SLOT_IDS) { const was = c.equipped[sl], now = power(c, app.hall); let best = 0, most = now; for (const x of c.items) if (x.slot === sl && x.id !== was) { c.equipped[sl] = x.id; const p = power(c, app.hall); if (p > most) { most = p; best = x.id; } } if (best) { c.equipped[sl] = best; wear.push({ slot: sl, id: best }); } else c.equipped[sl] = was; }
  const worn = power(c, app.hall) - start, more = plan(Object.create(app, { save: { value: c } })); for (const [id, k] of more.steps) c.items.find((i) => i.id === id)!.lv += k;
  memo = key; return (last = { wear, worn, all: power(c, app.hall) - start });
}
/** The highest open line that is an even fight or better, when the next one is not. Null when the next one is fine. */
export function evenLine(app: App): number | null {
  const s = app.save, pw = power(s, app.hall), ok = (l: number) => { const w = matchup(pw, recommendedPower(l)).word; return w === "Even" || w === "Easy"; };
  if (ok(s.lineOpen > 30 ? 31 + s.deepest : s.lineOpen)) return null; for (let l = Math.min(30, s.lineOpen > 30 ? 30 : s.lineOpen - 1); l > 0; l--) if (ok(l)) return l; return null;
}
export interface Reward { text: string; share: number; go: () => void; pic: string; glyph: string }
/** The closest thing to a reward: a building nearly paid for, or the next Power rank. */
export function nearest(app: App): Reward | null {
  const s = app.save, pw = power(s, app.hall), rk = rankView(s, pw), out: Reward[] = [], num = (x: number) => Math.ceil(x).toLocaleString("en-US");
  for (const d of DEPOT) {
    const { c, full, can } = priced(s, d.id as BuildingId); if (full || can) continue; const parts = ([["scrap", s.scrap, c.scrap], ["bronze", s.bronze, c.bronze], ["medicine", s.meds, c.meds]] as const).filter((x) => x[2] > 0), want = parts.reduce((a, x) => a + Math.min(1, x[1] / x[2]), 0) / parts.length;
    out.push({ text: `${parts.filter((x) => x[1] < x[2]).map((x) => `${num(x[2] - x[1])} ${x[0]}`).join(", ")} to the ${d.name}`, share: want, go: () => toBuilding(app, d.id), pic: `build_${d.id}`, glyph: d.id });
  }
  if (rk.next) out.push({ text: `${num(rk.next.at - pw)} Power to ${rk.next.name}`, share: rk.share, go: () => app.go("power"), pic: "power", glyph: "damage" });
  return out.sort((a, b) => b.share - a.share)[0] ?? null;
}
/** What is new behind a tab, as names. A tab has a mark while one of them has not been seen. */
export function news(app: App, id: ScreenId): string[] {
  const s = app.save, pw = power(s, app.hall); if (!s.stats.runs) return [];
  if (id === "gear") { const g = gearNow(app); return [...g.wear.map((w) => `i${w.id}`), ...(g.all - g.worn >= pw * 0.03 ? [`up${s.stats.runs}`] : [])]; }
  if (id === "depot") return [...DEPOT.filter((d) => priced(s, d.id).can).map((d) => `b${d.id}${s.depot[d.id]}`), ...(s.shop.day !== dayKey(app.now()) ? [`shop${dayKey(app.now())}`] : []), ...(landReady(app) ? ["land" + Object.values(s.land ?? {}).join("")] : [])];
  if (id === "home") return rankView(s, pw).due.map((r) => `rank${r.at}`);
  return [];
}
/** Remembers what was new when a tab was last open. */
export class Seen {
  private had: Record<string, string[]>;
  constructor(text: string | null, private save: (t: string) => void) { let o: unknown = null; try { o = JSON.parse(text ?? "null"); } catch { /* start again */ } this.had = {}; if (o && typeof o === "object") for (const [k, v] of Object.entries(o)) if (Array.isArray(v)) this.had[k] = v.filter((x) => typeof x === "string"); }
  badge(app: App, id: ScreenId): boolean { const h = this.had[id] ?? []; return news(app, id).some((k) => !h.includes(k)); }
  open(app: App, id: ScreenId): void { const now = news(app, id), was = this.had[id] ?? []; if (now.join() === was.join()) return; this.had[id] = now; this.save(JSON.stringify(this.had)); }
  /** true the first time a one-time card is asked for */
  once(k: string): boolean { const l = (this.had.once ??= []); if (l.includes(k)) return false; l.push(k); this.save(JSON.stringify(this.had)); return true; }
}
/** The open contract a ticket would work toward, by what it asks for. Null when any ride would do as well. */
export function helps(s: Save, o: Offer, foes: readonly string[]): string | null {
  const z = o.spec;
  for (const c of s.contracts) {
    const [k, rest] = c.id.split("_"), w = k.replace(/[0-9.]+$/, "");
    if ((w === "place" && rest === z.biome) || (w === "rule" && z.rules.some((r) => r === rest)) || (w === "rescue" && z.job === "escort") || (w === "crowd" && z.job === "gather") || (w === "sexton" && foes.includes("sexton")) || (w === "foe" && foes.includes(rest))) return CONTRACT_BY_ID[c.id].text;
  }
  return null;
}
