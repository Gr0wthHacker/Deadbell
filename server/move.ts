/** Moving a save made offline to an online record. The phone could have written anything into it, so nothing is taken on trust:
 *  every number is held to the most that many runs could have earned. An honest save passes unchanged, apart from bought looks and titles. */
import { BELL_IDS, RINGER_IDS, WEAPON_IDS, type WeaponId } from "../src/core/data";
import { levelCap, levelCost, refineCost, SET_IDS, SLOT_IDS, tierCost, tierOfLine, type Item, type Tier } from "../src/core/gear";
import { readTried, welcome } from "../src/core/ringers";
import { scrapPay } from "../src/core/route";
import { bronzeAt, CONTRACT_BY_ID, crewSlots, DEPOT, depotCost, fillContracts, gadgetPool, helperSlots, HELPERS, loadSave, power, recommendedPower, STOP_XP, yieldAt, type Save } from "../src/core/meta";

import { FREE, give, LOOK, payEarned, owns, ridePoints, scrapFor, stepAt, tidyLooks } from "../src/core/looks";
import { rankPay, RANKS } from "../src/core/ranks";
import { holdBook } from "../src/core/book";
import { PEOPLE_ROOM, PERSON_MAX } from "../src/core/people";
import { contractSlots, LAND_IDS, LAND_LINE, LAND_MAX, landCost, readLand } from "../src/core/landmarks";

const GUNS_A_RIDE = 5, DAY = 864e5, FIRST_DAY = Date.UTC(2026, 11, 26), RUNS_A_DAY = 40, HALL_OFF = 0.2;
/** What a zone pays when every run of a whole career goes well. Bots bring home about 95 scrap from a cleared zone.
 *  EXTRA covers pay for hard lines, helpers and the hall. */
const ZONE = { scrap: 120, bronze: 9, meds: 5, rescued: 2, xp: 1.4, mastery: 100 }, EXTRA = 1.3 * 1.35;
/** the most one ride adds to the season line */ const RIDE_POINTS = ridePoints(4, 4, true);
export interface Moved { save: Save; trimmed: boolean }

/** Nobody clears a line that asks for more than this many times their Power. */
const REACH = 1.7;
/** own: the new online record. Returns null when the save can't be read. */
export function moveSave(raw: unknown, own: Save, now: number): Moved | null {
  let far = 31 + 1e4, m = hold(raw, own, now, far), cut = false;
  for (let i = 0; m && i < 12; i++) { // a far line pays more, so a line this save is too weak for must not pay for its own gear
    const at = m.save.lineOpen + m.save.deepest, need = power(m.save) * REACH; let ok = at;
    while (ok > 1 && recommendedPower(Math.max(1, ok - 1)) > need) ok--;
    if (ok >= at) break;
    far = ok; cut = true; m = hold(raw, own, now, far);
  }
  return m && { save: m.save, trimmed: m.trimmed || cut };
}
function hold(raw: unknown, own: Save, now: number, far: number): Moved | null {
  let c: Save | null = null;
  try { c = loadSave(JSON.stringify(raw)); } catch { return null; }
  if (!c) return null;
  let trimmed = false;
  const cap = (v: unknown, max: number, min = 0): number => { const n = typeof v === "number" && isFinite(v) ? Math.floor(v) : min, m = Math.max(min, Math.floor(max)), r = Math.max(min, Math.min(m, n)); if (n > m) trimmed = true; return r; };
  const s: Save = JSON.parse(JSON.stringify(own));
  const made = Math.min(now, Math.max(FIRST_DAY, typeof c.created === "number" && isFinite(c.created) ? c.created : now));
  /** the scrap shop sells up to four pieces a day, and may skip three numbers for each */ const shopped = 4 * Math.ceil(1 + (now - made) / DAY);
  const runs = cap(c.stats.runs, RUNS_A_DAY * (1 + (now - made) / DAY));
  s.created = made; s.stats.runs = runs;
  // one new line or depth a run, at most
  s.lineOpen = cap(c.lineOpen, Math.min(31, 1 + runs, far), 1);
  s.deepest = s.lineOpen > 30 ? cap(c.deepest, Math.min(runs - 30, far - 31)) : 0;
  for (let l = 1; l < s.lineOpen; l++) if (c.linesDone[l]) { s.linesDone[l] = cap(c.linesDone[l], 6e5); s.lineMarks[l] = c.lineMarks[l] ?? 1; }
  s.met = [...c.met];
  // the richest path: every run a full win on the highest line open by then, at top pay
  const most = { scrap: 60, bronze: 0, meds: 0, cores: 0, xp: 0, marks: 0 };
  const top = Math.min(30, s.lineOpen) + (s.deepest ? s.deepest + 1 : 0);
  for (let r = 1; r <= runs; r++) {
    const l = Math.min(top, r);
    most.scrap += 4 * ZONE.scrap * yieldAt(l) * Math.max(1, scrapPay(l)) * EXTRA + 400 * yieldAt(l);
    most.bronze += 4 * ZONE.bronze * bronzeAt(l) * EXTRA + 24 * bronzeAt(l);
    most.meds += 4 * ZONE.meds + 8; most.cores += l > 30 ? 5 : 1; most.marks += 60 + 60 + (l > 30 ? 130 : 0); /* a depth pays more the first time */
    most.xp += 4 * STOP_XP * (1 + 0.11 * (l - 1)) * ZONE.xp * EXTRA;
  }
  s.ranked = c.ranked; // a rank the save claims was paid is never paid again
  if (runs) { const k = rankPay(RANKS.slice(0, c.ranked).filter((q) => q.at <= 2 * recommendedPower(Math.max(1, top)))); most.scrap += k.scrap; most.bronze += k.bronze; most.cores += k.cores; most.marks += k.marks; }
  s.totalXp = cap(c.totalXp, most.xp);
  s.rescued = cap(c.rescued, runs * 4 * ZONE.rescued); { const m = c.modes?.best ?? {}; let left = runs; for (const k of Object.keys(m) as (keyof typeof m)[]) { const w = cap(m[k]!.wins, left); left -= w; if (w) s.modes.best[k] = { score: 0, secs: 0, tries: w, wins: w }; } } // side rides won, no more than rides made
  s.ringersOwned = ["mara"]; welcome(s); s.tried = readTried(c.tried); // a sold one comes from a purchase the server knows of, never from the phone
  { // each Ringer may earn double while catching up, and all of them share the same runs
    let left = s.totalXp * 2;
    for (const id of [...RINGER_IDS].sort((a, b) => (c!.ringerXp[b] ?? 0) - (c!.ringerXp[a] ?? 0))) { s.ringerXp[id] = s.ringersOwned.includes(id) ? cap(c.ringerXp[id], left) : 0; left -= s.ringerXp[id]; }
  }
  s.ringer = s.ringersOwned.includes(c.ringer) ? c.ringer : "mara";
  { let left = runs * 4 * ZONE.mastery * 1.3 * 2; for (const w of WEAPON_IDS) { const v = cap(c.mastery[w], left); if (v) s.mastery[w] = v; left -= v; } }

  // the counts behind the field book, then the book, then what its stamps paid
  const z = 4 * runs; s.stats.zones = cap(c.stats.zones, z); s.stats.kills = cap(c.stats.kills, z * 1600);
  { const k = holdBook(c.book, s); if (k.cut) trimmed = true; most.scrap += k.pay.scrap; most.bronze += k.pay.bronze; most.cores += k.pay.cores; most.marks += k.pay.marks; }

  // spending: worn gear first, then the depot, then what is left over
  const pay = { scrap: most.scrap, bronze: most.bronze, meds: most.meds, cores: most.cores };
  const freeTier = Math.min(5, tierOfLine(Math.min(30, s.lineOpen)) + 1), freeLv = Math.max(1, Math.floor(Math.min(30, s.lineOpen) * 0.9) + 1);
  const worn = new Set(SLOT_IDS.map((x) => c!.equipped[x])), seen = new Set<number>(), items: Item[] = [];
  const claims = [...c.items].sort((a, b) => Number(worn.has(b.id)) - Number(worn.has(a.id)) || b.tier - a.tier || b.lv - a.lv);
  /** guns and junk from the street: five guns and nine pieces of junk a ride at most */ let bits = runs * 9, best = 1;
  for (const q of claims) {
    if (items.length >= 4 + (4 + GUNS_A_RIDE) * runs + (runs ? shopped : 0) || seen.has(q.id) || !Number.isInteger(q.id) || q.id < 1) { trimmed = true; continue; }
    const tool = q.slot === "tool" || q.slot === "tool2";
    if (!SET_IDS.includes(q.set) || (tool ? !WEAPON_IDS.includes(q.kind as WeaponId) : q.slot === "bell" ? !BELL_IDS.includes(q.kind as never) : q.kind !== "")) { trimmed = true; continue; }
    seen.add(q.id);
    const wantTier = Math.floor(q.tier), wantLv = Math.min(Math.floor(q.lv), levelCap(wantTier as Tier)), it: Item = { id: q.id, slot: q.slot, set: q.set, kind: q.kind, tier: Math.min(wantTier, freeTier) as Tier, lv: 1, refine: 0, spent: 0, ...(q.pad ? { pad: true } : {}), ...(q.found ? { found: q.found } : {}) };
    if (q.weld) { const parts = q.weld.parts.slice(0, bits), b = runs ? q.weld.b : null; if (parts.length < q.weld.parts.length || b !== q.weld.b) trimmed = true; bits -= parts.length; if (b || parts.length) it.weld = { b, parts }; }
    while (it.tier < wantTier) { const k = tierCost(it.tier, HALL_OFF); if (k.bronze > pay.bronze || k.cores > pay.cores) { trimmed = true; break; } pay.bronze -= k.bronze; pay.cores -= k.cores; it.tier++; }
    it.lv = Math.min(wantLv, q.found && tool ? Math.max(freeLv, best) : freeLv, levelCap(it.tier)); // a gun from the street comes a little under the ones in hand
    while (it.lv < Math.min(wantLv, levelCap(it.tier))) { const k = levelCost(it.lv, HALL_OFF); if (k > pay.scrap) { trimmed = true; break; } pay.scrap -= k; it.spent += k; it.lv++; }
    const refine = it.tier === 5 && it.lv === 60 && typeof q.refine === "number" ? Math.floor(q.refine) : 0;
    while (it.refine < refine) { const k = refineCost(it.refine, HALL_OFF); if (k.scrap > pay.scrap || k.bronze > pay.bronze) { trimmed = true; break; } pay.scrap -= k.scrap; pay.bronze -= k.bronze; it.spent += k.scrap; it.refine++; }
    it.spent = Math.max(0, Math.min(Math.ceil(it.spent / (1 - HALL_OFF)), typeof q.spent === "number" && isFinite(q.spent) ? Math.floor(q.spent) : 0));
    items.push(it); if (tool) best = Math.max(best, it.lv - 1);
  }
  s.items = items;
  for (const sl of SLOT_IDS) { const id = c.equipped[sl]; s.equipped[sl] = items.some((i) => i.id === id && i.slot === sl) ? id : null; }
  s.nextItem = Math.max(cap(c.nextItem, 5 + (4 + GUNS_A_RIDE) * runs + (runs ? 4 * shopped : 0), 1), ...items.map((i) => i.id + 1), 1);
  for (let lv = 1, going = true; going; lv++) { // floor by floor, so one tall claim can't starve the rest
    going = false;
    for (const d of DEPOT) {
      if (!(c.depot[d.id] >= lv) || s.depot[d.id] !== lv - 1 || lv > 10) continue;
      const k = depotCost(d.id, lv);
      if (k.scrap > pay.scrap || k.bronze > pay.bronze || k.meds > pay.meds) { trimmed = true; continue; }
      pay.scrap -= k.scrap; pay.bronze -= k.bronze; pay.meds -= k.meds; s.depot[d.id] = lv; going = true;
    }
  }
  { const want = readLand(c.land); for (let lv = 1; lv <= LAND_MAX; lv++) for (const id of LAND_IDS) { // landmarks come last: they are the first thing an honest player would leave
    if (want[id] < lv || s.land[id] !== lv - 1) continue; const k = landCost(id, lv);
    if (s.lineOpen < LAND_LINE || k.bronze > pay.bronze || k.cores > pay.cores || k.marks > most.marks) { trimmed = true; continue; }
    pay.bronze -= k.bronze; pay.cores -= k.cores; most.marks -= k.marks; s.land[id] = lv;
  } }
  { // looks paid for with scrap, as long as the rides behind them could have paid. Bought ones come back from the store, and nothing else is taken on trust
    const w = c.cosmetics, k = s.cosmetics, free = Object.entries(FREE), p = cap(w.season?.p, runs * RIDE_POINTS), at = stepAt(p);
    for (const id of w.scrap ?? []) { const n = scrapFor(LOOK[id]); if (!n || n > pay.scrap || owns(s, id)) { trimmed = true; continue; } pay.scrap -= n; give(s, id); k.scrap = [...(k.scrap ?? []), id]; }
    k.season = { p, free: (w.season?.free ?? []).filter((n) => n <= at), paid: [] }; for (const [n, id] of free) if (k.season.free.includes(Number(n))) give(s, id);
    for (const q of ["bell", "tram", "gun", "trail", "plate"] as const) k[q] = w[q] ?? ""; s.stats.bestNight = cap(c.stats.bestNight, runs ? 5400 : 0); payEarned(s); k.outfit = { ...w.outfit }; k.decor = [...(w.decor ?? [])]; tidyLooks(s);
  }
  s.scrap = cap(c.scrap, pay.scrap); s.bronze = cap(c.bronze, pay.bronze); s.meds = cap(c.meds, pay.meds); s.cores = cap(c.cores, pay.cores); s.marks = cap(c.marks, most.marks);
  s.junk = runs ? c.junk : []; s.bench = c.bench;
  s.people = c.people.slice(0, Math.min(PEOPLE_ROOM, runs * 4 * ZONE.rescued)).map((p) => { const rides = cap(p.rides, runs); return { ...p, rides, lv: cap(p.lv, Math.min(PERSON_MAX, 6 + rides), 1) }; }); if (s.people.length < c.people.length) trimmed = true; s.crew = c.crew.filter((id) => s.people.some((p) => p.id === id)).slice(0, crewSlots(s)); s.nextPerson = Math.max(1, ...s.people.map((p) => p.id + 1));
  s.pity = cap(c.pity, 7); s.shop = { ...s.shop, kit: runs ? c.shop.kit : [] }; // what is packed comes along. The shelves are filled again for the new record
  s.gadget = gadgetPool(s).includes(c.gadget) ? c.gadget : "firebomb";
  s.helpers = [...new Set(Array.isArray(c.helpers) ? c.helpers : [])].filter((h) => HELPERS.some((x) => x.id === h && s.rescued >= x.at)).slice(0, helperSlots(s));
  s.contractsDone = cap(c.contractsDone, runs * 8);
  s.contracts = c.contracts.map((k) => ({ id: k.id, n: Math.min(Math.max(0, CONTRACT_BY_ID[k.id].goal - 1), Math.max(0, Math.floor(Number(k.n) || 0))) })); s.contracts = s.contracts.slice(0, contractSlots(s)); if (s.contracts.length < 3 || new Set(s.contracts.map((k) => k.id)).size !== s.contracts.length) s.contracts = []; fillContracts(s);
  s.stats.hazard = cap(c.stats.hazard, s.stats.kills); s.stats.takedowns = cap(c.stats.takedowns, z * 60); s.stats.fullPeals = cap(c.stats.fullPeals, z); s.stats.bestPeal = cap(c.stats.bestPeal, runs ? 400 : 0); s.stats.bestScore = cap(c.stats.bestScore, runs ? 2e6 : 0);
  s.tutorial = cap(c.tutorial, 1);
  return { save: s, trimmed };
}
