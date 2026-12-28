/** Counts everything a player owns or could pick up, tick after tick, and names whatever vanished without a word. Whole rides with a stand-in, or with a hand that presses anything at all.
 *  Usage: npx vite-node tools/ledger.ts [rides each, default 1] [modes, default all, or line,junk,watch,...] [lines, default 1-30] [who: bot, wild or both]
 *  One line for each kind of loss: how often, and where it was first seen. */
import { HumanBot, HUMANS } from "../src/core/bot";
import { B, type Input } from "../src/core/contract";
import { buildOf, isTool } from "../src/core/gear";
import { MODE_IDS, MODES } from "../src/core/modes";
import { newSave, type Save } from "../src/core/meta";
import { gunsIn, junkIn, type Build, type Kit } from "../src/core/parts";
import { NO_INPUT } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { applyResult, bank, pickOffer, rideHome, startRun, type Mode, type Run } from "../src/core/route";
import { Sim } from "../src/core/sim";
import { statsAt } from "./stats";

export interface Books { guns: string[]; junk: string[]; scrap: number; bronze: number; meds: number; bells: number; gadgets: number; finds: number; level: number; rerolls: number; people: number; picks: Set<number> }
const bodies = (bs: readonly Build[]) => bs.flatMap((b) => (b.b ? [b.a, b.b] : [b.a])), welded = (bs: readonly Build[]) => bs.flatMap((b) => b.parts);
/** what fell out of a list */
export const missing = (was: readonly string[], now: readonly string[]): string[] => { const left = [...now]; return was.filter((x) => { const i = left.indexOf(x); if (i < 0) return true; left.splice(i, 1); return false; }); };
export function books(s: Sim): Books {
  const lying = s.picks.flatMap((q) => (q.gun ? [q.gun] : [])), all = [...gunsIn(s.kit), ...lying], sum = (k: string) => s.picks.reduce((n, q) => n + (q.k === k ? q.n : 0), 0);
  return { guns: bodies(all), junk: [...junkIn(s.kit), ...welded(all), ...s.picks.flatMap((q) => (q.part ? [q.part] : []))], scrap: s.scrap + sum("scrap"), bronze: s.bronze + sum("bronze"), meds: s.meds + sum("meds"), bells: s.bellCharges, gadgets: s.gadgets, finds: s.finds.length, level: s.level, rerolls: s.rerolls, people: s.allies.filter((a) => !a.dead).length, picks: new Set(s.picks.map((q) => q.id)) };
}
/** What went missing in the last tick with no event to say so. Empty when the books balance. */
export function audit(s: Sim, a: Books, b: Books): string[] {
  const out: string[] = [], has = (...t: string[]) => s.ev.some((e) => t.includes(e.t)), shut = s.ev.filter((e) => e.t === "shut").length, spent = s.ev.reduce((n, e) => n + (e.t === "traded" || e.t === "pried" ? e.n ?? 0 : 0), 0);
  const g = missing(a.guns, b.guns), j = missing(a.junk, b.junk), pressed = has("pressed"), gone = has("scrapped", "apart", "fellapart") || !!s.md?.junk;
  if (g.length && !gone && !shut) out.push(`gun ${s.ev.map((e) => e.t).filter((t) => t !== "step").slice(0, 5).join("+")}`);
  if (j.length && !gone && !shut && !pressed) out.push(`junk ${s.ev.map((e) => e.t).filter((t) => t !== "step").slice(0, 5).join("+")}`);
  for (const k of ["scrap", "bronze", "meds"] as const) if (a[k] - b[k] > (k === "scrap" ? spent : 0)) out.push(k);
  if (a.bells > b.bells && !has("throw")) out.push("bell charge"); if (a.gadgets > b.gadgets && !has("gadget", "throw") && !s.md) out.push("gadget");
  if (a.finds > b.finds) out.push("find"); if (a.level > b.level) out.push("level"); if (a.rerolls > b.rerolls && !s.draft && !has("draft", "heal")) out.push("reroll"); if (a.people > b.people && !has("allydown", "matedown")) out.push("person");
  for (const v of [s.x, s.y, s.hp, s.scrap, s.xp, s.stir, s.toll, s.bellCd, ...s.ammo]) if (!Number.isFinite(v)) out.push("not a number"); if (s.ammo.length !== s.guns.length || s.wi >= s.guns.length || !s.guns[s.wi]) out.push("hand is empty");
  if (s.kit.parts.length > 6 || s.kit.guns.length > 2 || s.kit.builds.length > 2 || !s.kit.builds.length) out.push("bag holds the wrong number");
  if (s.scrap < 0) out.push("scrap below nothing"); return out;
}
/** Things that can never be reached from where the player stands */
export function walled(s: Sim): string[] {
  const f = s.playerField, bad = (x: number, y: number) => { for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const X = Math.floor(x) + a, Y = Math.floor(y) + b; if (X >= 0 && Y >= 0 && X < s.w && Y < s.h && f[Y * s.w + X] < 65535) return false; } return true; }, out: string[] = [];
  for (const q of s.picks) if (bad(q.x, q.y)) out.push(`${q.k} out of reach`); for (const c of s.caches) if (!c.open && !c.sealed && bad(c.x, c.y)) out.push("chest out of reach"); for (const q of s.sites) if (!q.done && bad(q.x, q.y)) out.push(`${q.k} out of reach`);
  if (bad(s.zone.exit.x, s.zone.exit.y)) out.push("tram stop out of reach"); if (s.trader && bad(s.trader.x, s.trader.y)) out.push("trader out of reach"); for (const a of s.allies) if (!a.dead && bad(a.x, a.y)) out.push(`${a.k} out of reach`); return out;
}
/** Presses anything: now and then where it stands, mostly on the way of a stand-in, so that it gets around. */
export class Wild {
  private b: HumanBot; private g: Rng; private run = 0; private last: Input = NO_INPUT;
  constructor(seed: number, /** share of the ticks it takes over */ private much = 0.12) { this.b = new HumanBot(HUMANS.good, seed); this.g = new Rng(seed, "wild"); }
  input(s: Sim): Input {
    const g = this.g, own = { ...this.b.input(s) };
    if (s.draft) return g.f() < 0.3 ? { ...NO_INPUT, pick: g.int(1, 5) } : NO_INPUT;
    if (s.held) { const r = g.f(), junk = s.kit.parts.length; return r < 0.06 ? { ...NO_INPUT, pick: 5 } : r < 0.2 && s.bench && junk > 4 ? { ...NO_INPUT, pick: 4, aim: junk === 5 ? 31 : g.pick([31, 62, 61, 47]) } : { ...NO_INPUT, pick: g.int(1, s.bag ? 3 : 6), aim: g.int(0, 15), dist: g.int(0, g.f() < 0.5 ? 2 : 15) }; }
    if (this.run-- > 0) return this.last; if (g.f() > this.much) return own;
    const r = g.f(); if (r < 0.2) return { ...own, pick: 7, aim: 1, dist: g.int(0, 1) }; if (r < 0.55) return { ...own, pick: 7, aim: g.int(254, 255), dist: g.int(0, 3) }; if (r < 0.65) return { ...own, pick: 6 }; if (r < 0.7) return { ...own, pick: 7, aim: g.int(2, 60) };
    if (r < 0.75) { this.run = g.int(5, 40); return (this.last = { ...NO_INPUT, dir: g.int(0, 63), mag: 2 }); } return { ...own, b: own.b | (g.pick([B.bell, B.dash, B.gadget, B.swap, B.trigger]) as number), aim: g.int(0, 255), dist: g.int(0, 63) };
  }
}
export interface Loss { what: string; at: string }
/** plays one stop and checks the books at every tick. unhurt: keeps the player on their feet, to see the whole stop */
export function play(s: Sim, hand: { input(s: Sim): Input }, at: string, say: (l: Loss) => void, unhurt = false, longest = 900): void {
  let a = books(s), out = new Map<string, number>(); while (!s.over && s.t < longest && s.tick < longest * 60) { if (unhurt) s.hp = Math.max(s.hp, s.maxHp * 0.7); s.step(hand.input(s)); const b = books(s); for (const w of audit(s, a, b)) say({ what: w, at: `${at} t${s.t.toFixed(1)}` }); a = b;
    if (s.tick % 60 === 0) { const now = new Map<string, number>(); for (const w of walled(s)) { const n = (out.get(w) ?? 0) + 1; now.set(w, n); if (n === 20) say({ what: w, at: `${at} t${s.t.toFixed(1)}` }); } out = now; } }
  if (!s.over) say({ what: `never ends: ${s.cfg.spec.play ?? s.job}`, at: `${at} ${s.cfg.spec.layout} t${s.t.toFixed(0)} job ${s.jobDone} exit ${s.exitOpen}` });
}
/** What was carried over a border and did not arrive */
export function border(run: Run, before: Kit | undefined, s: Sim, at: string, say: (l: Loss) => void): void {
  if (!run.kit || s.md || !before) return; const g = missing(bodies(gunsIn(s.kit)), bodies(gunsIn(run.kit))), j = missing([...junkIn(s.kit), ...welded(gunsIn(s.kit))], [...junkIn(run.kit), ...welded(gunsIn(run.kit))]); if (g.length) say({ what: "gun lost between stops", at }); if (j.length) say({ what: "junk lost between stops", at });
}
/** a save that has been played for a while: three guns, people and a hauler to ride along, some of it nearly full */
export function player(line: number, i: number): Save {
  const s = newSave(i * 131 + line * 7 + 3, "l"), g = new Rng(i * 31 + line, "home"); s.lineOpen = line; s.depot.workshop = Math.min(10, Math.floor(line * 0.8)); s.depot.foundry = Math.min(4, Math.floor(line * 0.5)); s.depot.mast = 3; s.gadget = g.pick(["firebomb", "caltrops"]); s.scrap = 500;
  s.people = [{ id: 1, name: "Ada", look: "survivor_a", trade: g.pick(["hauler", "hauler", "medic", "gunner"]), lv: 2, xp: 0, rides: 0, hurt: false, line: 1 }]; s.crew = [1]; s.nextPerson = 2; s.junk = Array(g.int(0, 20)).fill("saw"); return s;
}
export function ride(mode: Mode, line: number, i: number, wild: boolean, say: (l: Loss) => void, longest = 900): Run {
  const save = player(line, i), run = startRun(save, { mode, level: mode === "deep" ? 30 + line : line, now: Date.UTC(2026, 11, 1 + i), seed: i * 7717 + line * 31 }), name = `${mode} ${line} ride ${i}${wild ? " wild" : ""}`; if (!run.equal) run.stats = statsAt(Math.min(30, line), 1.2);
  while (!run.over) {
    const c = pickOffer(run, i % run.offers.length), s = new Sim(c), hand = wild ? new Wild(i * 5 + run.stop + line) : new HumanBot(HUMANS.good, i * 5 + run.stop + line), at = `${name} stop ${run.stop} ${c.spec.job}`; play(s, hand, at, say, mode !== "night", mode === "night" ? 240 : longest); if (!s.over) s.step({ ...NO_INPUT, b: B.quit });
    const was = run.kit; applyResult(run, JSON.parse(JSON.stringify(s.result()))); if (!run.over || run.over === "cleared") border(run, was, s, at, say); if (run.over) break; if (i % 3 === 2 && run.stop === 2) rideHome(run);
  }
  // home: every gun and every piece is on the rack, in the box, or paid for
  if (!run.equal && run.kit && !c0(run.mode)) { const kit = run.over === "down" ? run.safe : run.kit, own = (s: Save) => s.items.filter(isTool).map(buildOf), g0 = bodies(own(save)), had = [...save.junk, ...welded(own(save))], at = `${name} home`; const h = bank(save, run), rack = own(save), box = [...save.junk, ...welded(rack)];
    if (kit) { const found = gunsIn(kit).filter((b) => b.own === undefined || b.own > 0 || b.b || b.parts.length), left = missing([...bodies(found.filter((b) => !b.own)), ...found.filter((b) => b.own && b.b).map((b) => b.b!)], missing(bodies(rack), []).length ? bodies(rack) : []); if (left.length) say({ what: "found gun did not come home", at: `${at}: ${left}` });
      const added = [...junkIn(kit), ...welded(gunsIn(kit))].length, before = had.length, tookOff = welded((run.took ?? [])).length, now = box.length + (h.sold ?? 0); if (now < before + added - tookOff) say({ what: "junk did not come home", at: `${at}: had ${before}, brought ${added}, now ${now}` }); }
    if (missing(g0, bodies(rack)).length) say({ what: "own gun lost at home", at }); }
  return run;
}
const c0 = (m: string) => m in MODES;
function main() {
  const n = Number(process.argv[2] ?? 1), modes = (process.argv[3] && process.argv[3] !== "all" ? process.argv[3].split(",") : ["line", ...MODE_IDS, "daily", "weekly", "night", "deep", "single"]) as Mode[], [lo, hi] = (process.argv[4] ?? "1-30").split("-").map(Number), who = process.argv[5] ?? "both", from = Number(process.env.FROM ?? 0);
  const seen = new Map<string, { n: number; at: string }>(), say = (l: Loss) => { const q = seen.get(l.what); if (q) q.n++; else seen.set(l.what, { n: 1, at: l.at }); }; let rides = 0; const t0 = process.hrtime()[0], most = Number(process.env.SECS ?? 95);
  all: for (let i = from; i < from + n; i++) for (const mode of modes) for (let line = lo; line <= (hi || lo); line += mode === "line" ? 1 : Number(process.env.STEP ?? 4)) for (const wild of who === "both" ? [false, true] : [who === "wild"]) { if (process.hrtime()[0] - t0 > most) { console.log(`stopped at ride ${i} ${mode} ${line}`); break all; } if (mode in MODES && line < MODES[mode as keyof typeof MODES].at) continue; try { ride(mode, line, i, wild, say); } catch (e) { say({ what: `broke: ${(e as Error).message} ${(e as Error).stack?.split("\n")[1]?.trim()}`, at: `${mode} ${line} ride ${i} ${wild ? "wild" : ""}` }); } rides++; }
  console.log(`${rides} rides`); for (const [w, q] of [...seen].sort((a, b) => b[1].n - a[1].n)) console.log(`${String(q.n).padStart(6)}  ${w}   first: ${q.at}`);
}
if (!process.env.LIB && !process.env.VITEST) main();
