/** 180 days of three players, with an estimated win model. Run: npx vite-node tools/power_sim.ts run */
import { bossOf } from "../src/core/lines";
import type { ZoneResult } from "../src/core/contract";
import { bookBonus, EVENT_IDS, stampsHeld, takeStamps } from "../src/core/book";
import { FOE_LINE, type FoeId } from "../src/core/data";
import { FAMILIES, FINDS, familyCount } from "../src/core/finds";
import { landAt, LAND_IDS, LAND_LINE, LAND_MAX, landCost, landTotal } from "../src/core/landmarks";
import { Act, bestUpgrade, computeStats, DEPOT, depotCost, helperSlots, HELPERS, levelFromXp, newSave, NO_HALL, power, powerSources, recommendedPower, type Save } from "../src/core/meta";
import { applyResult, bank, pickOffer, rideHome, startRun, type Run } from "../src/core/route";
import { hallLevel, hallBonus, newGuild, ROOM_IDS, upgradeRoom, roomCost, donate, startWeek, type Guild } from "../src/core/guild";
import { attackValue, guardValue, levelCap, levelCost, SLOT_IDS, tierCost } from "../src/core/gear";
import { isWall } from "../src/core/climb";
import { Rng } from "../src/core/rng";

/** Chance to finish a whole line at even Power, for an average player: tools/lines.ts, 180 rides, pooled into lines 1 to 6, 7 to 14, 16 to 29 and the walls, for six rides a line are too few to stand alone. The slope is from tools/balance.ts. Between two lines given here it runs straight */
const EVEN: [number, number][] = [[1, 0.83], [6, 0.83], [7, 0.38], [14, 0.38], [16, 0.26], [30, 0.26]], WALL_EVEN = 0.21, SLOPE = 6.5, ZONE_MIN = 4;
const evenAt = (line: number) => { if (isWall(line)) return WALL_EVEN; const l = Math.min(30, line); let i = 0; while (i < EVEN.length - 2 && EVEN[i + 1][0] <= l) i++; const [a, p] = EVEN[i], [b, q] = EVEN[i + 1]; return p + ((q - p) * (l - a)) / (b - a); };
/** chance to clear a full line at Power ratio r, spread over four stops */
const lineChance = (r: number, skill: number, line: number) => { const e = evenAt(line); return 1 / (1 + Math.exp(-(Math.log(e / (1 - e)) + SLOPE * Math.log(r) + skill))); };
/** what falls in a zone and how often, measured with the human-like bots of balance.ts */
const SHARE: [FoeId, number][] = [["drifter", 0.78], ["skitter", 0.14], ["blister", 0.03], ["crier", 0.012], ["listener", 0.008], ["gob", 0.007], ["echo", 0.006], ["mender", 0.005], ["slab", 0.003], ["low", 0.0015]];
/** the things only the field book counts. It has its own dice, so the climb is the same with and without them */
function met(g: Rng, r: ZoneResult, run: Run): ZoneResult {
  const spec = run.current!.spec; for (const [k, n] of SHARE) if ((FOE_LINE[k] ?? 0) <= spec.line) r.killsBy[k] = Math.round(r.kills * n * g.range(0.6, 1.4));
  if (r.cleared && spec.job === "boss") r.killsBy[bossOf(spec)] = 1; if (r.cleared && spec.job === "hunt") r.killsBy.marked = 1; if (r.cleared && spec.job === "nest") r.killsBy.nest = 3;
  r.finds = [...run.finds]; const fam = g.pick(Object.keys(FAMILIES) as (keyof typeof FAMILIES)[]); for (let i = 0; i < 3; i++) { const lean = FINDS.filter((f) => f.fam === fam || familyCount(r.finds, f.fam) > 1), f = g.pick(g.chance(0.45) ? lean : FINDS); if (r.finds.filter((x) => x === f.id).length < f.max) r.finds.push(f.id); }
  r.street = []; for (let i = 0; i < 2; i++) if (spec.line > 1 && g.chance(0.25)) r.street.push(g.pick(EVENT_IDS)); return r;
}
/** scrap picked up in a stop, least and most */ export interface Take { won: [number, number]; lost: [number, number] }
/** what tools/scrap.ts looks at after every ride, and another way to spend */
export interface Watch { take?: Take; spend?: (s: Save, hall: ReturnType<typeof hallBonus>, now: number) => number; ride?: (r: { n: number; day: number; level: number; s: Save; got: number; spent: number; won: boolean }) => void }
const FAKE = (g: Rng, cleared: boolean, run: Run, take: Take = { won: [28, 52], lost: [28, 52] }): ZoneResult => {
  const kills = Math.round(g.range(230, 480) * (cleared ? 1 : 0.55));
  return { cleared, died: !cleared, seconds: 250, score: Math.round(kills * 26 + (cleared ? 1800 : 0)), parts: { kills: 0, peals: 0, job: 0, side: 0, caches: 0, tricks: 0, time: 0, health: 0, rules: 0 }, kills, hazardKills: Math.round(kills * 0.45), takedowns: g.int(0, 8), killsBy: {}, noise: 0, stirMax: g.int(1, 4), bestPeal: g.int(6, 32), scrap: g.int(...(cleared ? take.won : take.lost)), bronze: g.int(3, 7), meds: g.int(1, 4), rescued: g.chance(0.4) ? g.int(1, 2) : 0, drops: 1, finds: [], level: 3, xp: 0, rerolls: 0, hp: cleared ? g.range(0.3, 0.9) : 0, weapons: run.weapons, bell: run.bell, gadget: run.gadget };
};
/** Landmarks get what gear will not need soon: the next tier and ten refinings are kept back. Cheapest stage first. */
export function buildUp(s: Save): number {
  if (s.lineOpen < LAND_LINE) return 0; let n = 0; const worn = SLOT_IDS.map((sl) => s.items.find((i) => i.id === s.equipped[sl])).filter((i) => !!i), keep = { bronze: 0, cores: 0 };
  for (const i of worn) { if (i.tier < 5) { const c = tierCost(i.tier); keep.bronze += c.bronze; keep.cores += c.cores; } else keep.bronze += 100; }
  for (;;) { const c = LAND_IDS.filter((id) => landAt(s, id) < LAND_MAX).map((id) => ({ id, c: landCost(id, landAt(s, id) + 1) })).filter((x) => s.bronze - x.c.bronze >= (x.c.bronze ? keep.bronze : 0) && s.cores - x.c.cores >= (x.c.cores ? keep.cores : 0) && s.marks >= x.c.marks).sort((a, b) => landAt(s, a.id) - landAt(s, b.id))[0]; if (!c || Act.landmark(s, c.id)) return n; n++; }
}
/** Sensible spending: wear the best, keep the slots level, build when affordable. */
export function spend(s: Save, hall = NO_HALL): number {
  let n = 0;
  for (const sl of SLOT_IDS) {
    const val = (i: Save["items"][number]) => (sl === "coat" || sl === "boots" ? guardValue(i) : attackValue(i)) + i.tier * 0.02;
    const own = s.items.filter((i) => i.slot === sl).sort((a, b) => val(b) - val(a));
    const cur = own.find((i) => i.id === s.equipped[sl]);
    const topTier = own.slice().sort((a, b) => b.tier - a.tier || b.lv - a.lv)[0];
    if (topTier && cur && topTier !== cur && topTier.tier > cur.tier) { Act.equip(s, topTier.id); Act.move(s, cur.id, topTier.id); n++; }
    else if (!cur && own[0]) { Act.equip(s, own[0].id); n++; }
    for (const i of s.items.filter((i) => i.slot === sl && i.id !== s.equipped[sl])) Act.salvage(s, i.id);
  }
  for (let k = 0; k < 400; k++) {
    // depot first when cheap, then the lowest item, then whatever helps most
    const cheap = DEPOT.map((d) => ({ d, c: depotCost(d.id, s.depot[d.id] + 1) })).filter((x) => s.depot[x.d.id] < 10).sort((a, b) => a.c.scrap - b.c.scrap)[0];
    const worn = SLOT_IDS.map((sl) => s.items.find((i) => i.id === s.equipped[sl])).filter((i): i is Save["items"][number] => !!i);
    const low = worn.filter((i) => i.lv < levelCap(i.tier)).sort((a, b) => a.lv - b.lv)[0];
    const tier = worn.filter((i) => i.lv >= levelCap(i.tier) && i.tier < 5).find((i) => s.bronze >= tierCost(i.tier).bronze && s.cores >= tierCost(i.tier).cores);
    if (tier && !Act.raiseTier(s, tier.id, hall)) { n++; continue; }
    if (cheap && (!low || cheap.c.scrap < levelCost(low.lv) * 5) && !Act.build(s, cheap.d.id)) { n++; continue; }
    if (low && !Act.levelItem(s, low.id, 1, hall)) { n++; continue; }
    if (!low) { const b = bestUpgrade(s, hall); if (b?.kind === "refine" && !Act.refine(s, b.id as number, hall)) { n++; continue; } }
    break;
  }
  for (const h of HELPERS) if (s.rescued >= h.at && !s.helpers.includes(h.id)) { if (s.helpers.length >= helperSlots(s) && helperSlots(s)) s.helpers.shift(); Act.helper(s, h.id); }
  return n;
}
/** one line per run in the first 60 days: did it end with an upgrade, and if not, what was the next one waiting for */
export const trace: { day: number; did: number; why: string; have: number[]; items: string; line: number; result: string }[] = [];
function waiting(s: Save): string {
  const worn = SLOT_IDS.map((sl) => s.items.find((i) => i.id === s.equipped[sl])).filter((i): i is Save["items"][number] => !!i), why: string[] = [];
  if (worn.some((i) => i.lv < levelCap(i.tier))) why.push("scrap"); const t = worn.filter((i) => i.lv >= levelCap(i.tier) && i.tier < 5); if (t.some((i) => s.cores < tierCost(i.tier).cores)) why.push("cores"); if (t.some((i) => s.bronze < tierCost(i.tier).bronze)) why.push("bronze"); if (worn.some((i) => i.lv >= 60)) why.push("refine"); return why.join("+");
}
/** what is still in the purse, and how far the long goals are */
export interface Left { day: number; bronze: number; cores: number; marks: number; meds: number; land: number; stamps: number; bonus: number }
export interface Row { day: number; line: number; power: number; rec: number; lv: number; hall: number; runs: number }
/** extras: 0 plays without the field book and landmarks, to compare */
export function simulate(kind: string, minutes: number, skill: number, guildSize: number, days = 180, seed = 11, extras = 1, w: Watch = {}) {
  const g = new Rng(seed, kind), g2 = new Rng(seed, kind + "book"), left_: Left[] = [], s = newSave(seed, kind);
  let guild: Guild | null = null, runs = 0, empty = 0, early = 0, tries = 0, wins = 0, evenTries = 0, evenWins = 0;
  const rows: Row[] = [], stuck: number[] = [];
  let lineSince = 0, last = 1;
  for (let day = 1; day <= days; day++) {
    const now = day * 864e5;
    if (!guild && s.lineOpen >= 3 && guildSize) guild = newGuild("g", "Test", { id: s.id, name: kind, power: 1000, joined: now, seen: now, bot: false }, now, "w");
    if (guild && day % 7 === 0) {
      startWeek(guild, "w" + day, now);
      // the rest of the guild gives as much as an ordinary member would
      const others = (guildSize - 1) * 210; guild.fund += others * (hallLevel(guild) < 40 ? 2 : 1);
    }
    let left = minutes * g.range(0.7, 1.3) + 0;
    while (left > 6) {
      const hall = guild ? hallBonus(guild, guild.members[0], now) : NO_HALL, pw = power(s, hall);
      const deep = s.lineOpen > 30; const top = deep ? 30 + s.deepest + 1 : s.lineOpen;
      let level = top;
      // step back when far too weak, as a person would
      while (level > 1 && lineChance(pw / recommendedPower(level), skill, level) < (isWall(level) ? 0.12 : 0.27)) level--;
      const run = startRun(s, { mode: level > 30 ? "deep" : "line", level, now, hall, seed: g.u32() });
      const each = Math.sqrt(Math.sqrt(lineChance(pw / recommendedPower(level), skill, level)));
      while (!run.over && left > 0) {
        pickOffer(run, g.int(0, run.offers.length - 1));
        const ok = g.chance(each);
        applyResult(run, met(g2, FAKE(g, ok, run, w.take), run)); left -= ok ? ZONE_MIN : ZONE_MIN * 0.6;
        if (!run.over && left <= 0) rideHome(run);
      }
      if (!run.over) rideHome(run);
      const ratio = pw / recommendedPower(level); if (run.over !== "home") { tries++; if (run.over === "cleared") wins++; if (ratio > 0.92 && ratio < 1.08) { evenTries++; if (run.over === "cleared") evenWins++; } }
      const purse = s.scrap; bank(s, run, hall); runs++; const full = s.scrap;
      if (guild) { const d = donate(guild, s.id, s.marks, s.marks, now); s.marks -= d.gave; for (;;) { const r = [...ROOM_IDS].sort((a, b) => guild!.rooms[a] - guild!.rooms[b])[0]; if (guild.fund < roomCost(guild.rooms[r] + 1) || upgradeRoom(guild, s.id, r, now)) break; } }
      if (extras === 1 || extras === 2) takeStamps(s); const did = (w.spend ?? spend)(s, hall, now) + (extras === 1 || extras === 3 ? buildUp(s) : 0);
      w.ride?.({ n: runs, day, level, s, got: full - purse, spent: full - s.scrap, won: run.over === "cleared" });
      if (day <= 60) { early++; if (!did) empty++; trace.push({ day, did, why: did ? "" : waiting(s), have: [s.scrap, s.bronze, s.cores], items: SLOT_IDS.map((sl) => { const i = s.items.find((q) => q.id === s.equipped[sl]); return i ? `${i.tier}/${i.lv}+${i.refine}` : "-"; }).join(" "), line: level, result: `${run.over} ${run.played.length}` }); }
    }
    const at = s.lineOpen > 30 ? 30 + s.deepest : s.lineOpen;
    if (at !== last) { lineSince = day; last = at; } else if (day - lineSince > 9 && day <= 100) { stuck.push(day); lineSince = day; }
    const hall = guild ? hallBonus(guild, guild.members[0], now) : NO_HALL;
    if ([7, 30, 90, 180, 365].includes(day)) { left_.push({ day, bronze: s.bronze, cores: s.cores, marks: s.marks, meds: s.meds, land: landTotal(s), stamps: stampsHeld(s).have, bonus: bookBonus(s) }); }
    if ([1, 3, 7, 14, 30, 45, 60, 75, 90, 120, 150, 180].includes(day)) rows.push({ day, line: at, power: power(s, hall), rec: recommendedPower(Math.max(1, s.lineOpen > 30 ? 31 + s.deepest : s.lineOpen)), lv: levelFromXp(s.ringerXp.mara).lv, hall: guild ? hallLevel(guild) : 0, runs });
  }
  return { left: left_, rows, winRate: wins / tries, even: evenWins / Math.max(1, evenTries), upgradeShare: 1 - empty / Math.max(1, early), stuck, save: s, guild };
}
if (process.argv.includes("run")) {
  for (const [k, m, sk, gs] of [["casual", 15, -0.2, 12], ["regular", 45, 0, 18], ["heavy", 120, 0.35, 28], ["solo", 45, 0, 0]] as const) {
    const r = simulate(k, m, sk, gs);
    const many = Array.from({ length: 10 }, (_, i) => simulate(k, m, sk, gs, 60, 11 + i * 37).upgradeShare); // one player is a noisy measure
    console.log(`\n${k}, ${m} min a day, guild of ${gs || "none"}: clear rate ${(r.winRate * 100).toFixed(0)}%, at even Power ${(r.even * 100).toFixed(0)}%, runs ending with an upgrade in 60 days ${(r.upgradeShare * 100).toFixed(0)}%, ten such players ${(many.reduce((a, b) => a + b, 0) * 10).toFixed(1)}%, long waits at days ${r.stuck.join(",") || "none"}`);
    console.log("day  line      power  needed  ringer  hall  runs");
    for (const x of r.rows) console.log(`${String(x.day).padEnd(4)} ${(x.line > 30 ? `depth ${x.line - 30}` : `line ${x.line}`).padEnd(9)} ${String(x.power).padEnd(6)} ${String(x.rec).padEnd(7)} ${String(x.lv).padEnd(7)} ${String(x.hall).padEnd(5)} ${x.runs}`);
    if (k === "regular") console.log(powerSources(r.save, r.guild ? hallBonus(r.guild, r.guild.members[0], 1e13) : NO_HALL).map((p) => `${p.name} ${p.power}`).join(" | "), JSON.stringify(r.save.depot), r.save.items.length, Object.values(r.save.equipped).map((i) => { const it = r.save.items.find((q) => q.id === i); return it ? `${it.tier}/${it.lv}+${it.refine}` : "-"; }).join(" "), `scrap ${r.save.scrap} bronze ${r.save.bronze} cores ${r.save.cores}`);
  }  console.log("\nleft in the purse, without and with the field book and landmarks");
  for (const [k, m, sk, gs] of [["casual", 15, -0.2, 12], ["regular", 45, 0, 18], ["heavy", 120, 0.35, 28]] as const) {
    const a = simulate(k, m, sk, gs, 365, 11, 0), b = simulate(k, m, sk, gs, 365, 11, 1), f = (x: number) => String(Math.round(x)).padStart(7);
    console.log(`\n${k}\nday  bronze        cores         marks          stages of 48  stamps  book Power`);
    b.left.forEach((x, i) => console.log(`${String(x.day).padEnd(4)}${f(a.left[i].bronze)}${f(x.bronze)}${f(a.left[i].cores)}${f(x.cores)}${f(a.left[i].marks)}${f(x.marks)}   ${String(x.land).padEnd(13)} ${String(x.stamps).padEnd(7)} +${(x.bonus * 100).toFixed(1)}%`));
    const line = (r: typeof a) => r.rows.filter((x) => [7, 14, 30, 60, 90, 180].includes(x.day)).map((x) => `${x.day}: ${x.line}`).join("  "); console.log(`line by day, without  ${line(a)}\nline by day, with     ${line(b)}\nlandmarks: ${LAND_IDS.map((id) => `${id} ${landAt(b.save, id)}`).join(", ")}`);
  }
}
