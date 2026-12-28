/** One interface for boards and guilds. LocalProvider works now, on the device, with Par scores and practice guilds.
 *  HttpProvider talks to the server in /server and is a drop-in replacement. */
import { hashStr } from "./rng";
import type { ZoneConfig } from "./contract";
import { benchSeen, onBench, pressGun, pry, sellJunk, weldHome, worseGuns } from "./homebench";
import { Act, capStats, computeStats, levelFromXp, power, POWER_ONE, powerOf, type HallBonus, type Outcome, type Save } from "./meta";
import { liftRun, applyResult, dayKey, makeOffers, pickOffer, runScore, takeOver, type Haul, weekKey, weekday, type Run } from "./route";
import { buyScrap, collectStep, setLimit, wear } from "./looks";
import { payRanks } from "./ranks";
import { award, collect, hasTitle, isSolo, prizeSteps, titleOf, type Prize } from "./events";
import { parScores } from "./par";
import { replayZone } from "./replay";
import { accept, addProgress, botDay, botWarScores, botWeek, BRACKETS, bracketOf, canDo, claim, decline, donate, endSeason, guildBracket, guildPower, hallBonus, join, leave, liftGuild, newGuild, practiceCaller, practiceGuild, practicePoints, raidHit, remove, seasonAt, setRole, setSettings, SIGNALS, startWar, startWeek, takeRaidTry, takeWarTry, turnWeek, upgradeRoom, vote, warSubmit, type Banner, type BracketId, type Guild, type GuildPatch, type Member, type Role, type RoomId } from "./guild";
import { isMode, modesOf, putAway, tellMode } from "./modes";
import { PART_IDS, type PartId } from "./parts";
import { checkName } from "./names";

export type BoardId = "daily" | "hush" | "weekly" | "night" | "deep" | "ladder" | "raid" | "season";
export interface BoardDef { id: BoardId; name: string; kind: "equal" | "power" | "guild"; by: string; line: string; tries: string }
export const BOARDS: BoardDef[] = [
  { id: "daily", name: "Daily Bell", kind: "equal", by: "Score", line: "Same zone and kit for everyone. Resets at midnight UTC", tries: "One ranked try a day" },
  { id: "hush", name: "Daily Hush", kind: "equal", by: "Least noise", line: "The quietest clear of today's zone", tries: "Shares your Daily Bell try" },
  { id: "weekly", name: "Weekly Line", kind: "equal", by: "Score", line: "Three zones and a boss. Same for everyone", tries: "Best of three" },
  { id: "night", name: "Long Night", kind: "power", by: "Time", line: "One endless zone. Your gear counts", tries: "No limit" },
  { id: "deep", name: "Deep Line", kind: "power", by: "Depth", line: "How far past line 30 you have gone", tries: "No limit" },
  { id: "ladder", name: "Guild ladder", kind: "guild", by: "Rating", line: "Won and lost in the Bell War", tries: "One war a week" },
  { id: "raid", name: "Guild raid", kind: "guild", by: "Tier, then damage", line: "This week's boss", tries: "Two tries a day each" },
  { id: "season", name: "Guild season", kind: "guild", by: "Points", line: "Wars, raids and goals over six weeks", tries: "" },
];
/** par: a target the game sets. bot: a practice guild. you: this player or their guild. None of them is ever shown as another person.
 *  replay: Watch works on this row. */
export interface Row { rank: number; id: string; name: string; value: number; show: string; you: boolean; par: boolean; bot: boolean; replay: boolean; /** a guild's own banner, when known */ banner?: Banner }
export interface BoardView { board: BoardId; key: string; bracket: BracketId | null; rows: Row[]; you: Row | null; total: number; left: number | null; note: string }
export interface Submitted { ok: boolean; why: string; best: boolean; rank: number | null;
  /** marks and titles won on this board just now. Already in the save. */
  prize?: Prize;
  /** from the server only: the checked save and what the run paid. When these are here, do not call bank() as well */
  save?: Save; haul?: Haul;
  /** true when the run is kept on the phone and will be sent again */ waits?: boolean }
export type GuildAct =
  | { a: "create"; name: string } | { a: "join"; id: string } | { a: "code"; code: string } | { a: "leave" } | { a: "donate"; marks: number } | { a: "vote"; room: RoomId } | { a: "upgrade"; room: RoomId }
  | { a: "signal"; s: number } | { a: "target"; stop: number | null } | { a: "role"; id: string; role: Role } | { a: "remove"; id: string } | { a: "accept"; id: string } | { a: "decline"; id: string }
  | { a: "rename"; name: string } | ({ a: "settings" } & GuildPatch) | { a: "newCode" } | { a: "claim" } | { a: "warTry"; stop: number } | { a: "raidTry" };
/** Changes to gear, depot and looks. The names are the ones in Act, plus breaking down several items and picking a title. */
export type Change = keyof typeof Act | "salvageAll" | "title" | "look" | "buyLook" | "step" | "limit" | "rank" | "weldHome" | "pry" | "sellJunk" | "pressGun" | "scrapWorse" | "benchSeen" | "mate" | "mode";
export type ChangeArg = number | string;
export interface Playback { configs: ZoneConfig[]; inputs: string[] }
export interface Provider {
  readonly online: boolean;
  /** back: 0 for the board that is open, 1 for the one before it. */
  board(id: BoardId, save: Save, now: number, back?: 0 | 1): Promise<BoardView>;
  /** Tries left on a limited board. null means no limit. */
  triesLeft(id: BoardId, save: Save, now: number): Promise<number | null>;
  /** Called when a limited run starts. "" means go ahead. */
  begin(run: Run, save: Save, now: number): Promise<Outcome>;
  submit(run: Run, save: Save, now: number, practice?: boolean): Promise<Submitted>;
  guild(save: Save, now: number): Promise<Guild | null>;
  guilds(save: Save, now: number): Promise<Guild[]>;
  act(save: Save, act: GuildAct, now: number): Promise<Outcome>;
  /** Makes one change to the save. Online, the server makes it first. */
  change(save: Save, hall: HallBonus, name: Change, ...args: ChangeArg[]): Promise<Outcome>;
  /** What is needed to watch a row of a board, or null when no replay is kept. key is BoardView.key, row is Row.id. */
  replay(id: BoardId, key: string, row: string): Promise<Playback | null>;
  setName(save: Save, name: string): Promise<Outcome>;
  report(id: string, why: string): Promise<Outcome>;
}
/** The one place where gear and depot changes happen, on the phone and on the server. now is the clock of whoever keeps the record. */
export function applyChange(s: Save, hall: HallBonus, name: string, args: ChangeArg[], now = Date.now()): Outcome {
  const [x, y] = args, id = Math.floor(Number(x)), times = y === undefined ? 1 : Math.floor(Number(y)) || 1;
  switch (name as Change) {
    case "equip": return Act.equip(s, id, y === "tool" || y === "tool2" ? y : undefined);
    case "weldHome": return y === undefined ? "Pick two things" : weldHome(s, onBench(x), onBench(y));
    case "pry": return pry(s, id, Math.floor(Number(y)));
    case "sellJunk": return sellJunk(s, id);
    case "pressGun": return pressGun(s, String(x ?? "").split(",").filter(Boolean).slice(0, 20).map(Number));
    case "scrapWorse": { const w = worseGuns(s); for (const i of w) Act.salvage(s, i.id); return w.length ? "" : "No gun here is worse than yours"; }
    case "benchSeen": return benchSeen(s, hall);
    case "mate": { if (!id) { s.mate = null; return ""; } const p = s.people.find((q) => q.id === id); if (!p) return "They are not here"; if (p.hurt) return `${p.name} is hurt and rests for one ride`; s.mate = id; return ""; }
    case "mode": { // side rides: a card put away for today, or the junk asked for
      const v = String(y); if (x === "want") { if (!PART_IDS.includes(v as PartId)) return "No such junk"; modesOf(s).want = v as PartId; return ""; }
      if (!isMode(v)) return "No such ride"; if (x === "away") putAway(s, dayKey(now), v); else tellMode(s, v); return "";
    }
    case "levelItem": return Act.levelItem(s, id, times, hall);
    case "raiseTier": return Act.raiseTier(s, id, hall);
    case "refine": return Act.refine(s, id, hall);
    case "move": return Act.move(s, id, Math.floor(Number(y)));
    case "salvage": return Act.salvage(s, id);
    case "pad": return Act.pad(s, id);
    case "unpad": return Act.unpad(s, id);
    case "salvageAll": { let n = 0; for (const i of args.slice(0, 400)) if (!Act.salvage(s, Math.floor(Number(i)))) n++; return n ? "" : "Those items are gone"; }
    case "build": return Object.prototype.hasOwnProperty.call(s.depot, String(x)) ? Act.build(s, x as never) : "No such building";
    case "ringer": return Act.ringer(s, String(x) as never);
    case "trial": return Act.trial(s, String(x) as never);
    case "gadget": return Act.gadget(s, String(x) as never);
    case "helper": return Act.helper(s, String(x));
    case "stamp": return Act.stamp(s, String(x ?? ""));
    case "landmark": return Act.landmark(s, String(x) as never);
    case "shopOpen": return Act.shopOpen(s, dayKey(now));
    case "shopBuy": return Act.shopBuy(s, String(x ?? ""), dayKey(now));
    case "shopRestock": return Act.shopRestock(s, String(x ?? ""), dayKey(now));
    case "title": if (x !== "" && !hasTitle(s, String(x))) return "You have not earned that title"; s.cosmetics.title = String(x); return "";
    case "look": return wear(s, String(x ?? ""), y === undefined || Number(y) !== 0);
    case "buyLook": return buyScrap(s, String(x ?? ""));
    case "step": return collectStep(s, x === "paid" ? "paid" : "free", Math.floor(Number(y)));
    case "limit": return setLimit(s, x === "" || x === undefined ? null : Number(x));
    case "rank": return payRanks(s, power(s, hall)).length ? "" : "Nothing to collect";
    default: return "No such change";
  }
}
/** Works out each zone's setup from a run's first state and what happened in it. swaps: route card swaps made so far at each stop. */
export function retrace(start: Run, end: Run): (Playback & { swaps: number[] }) | null {
  const run: Run = JSON.parse(JSON.stringify(start)), out = { configs: [] as ZoneConfig[], inputs: [] as string[], swaps: [] as number[] };
  for (const [i, p] of end.played.entries()) {
    const want = JSON.stringify(p.offer), at = end.picked[i], m = end.moves?.find((x) => x.at === i); if (m) takeOver(run, m);
    while (JSON.stringify(run.offers[at]) !== want) { // the cards were swapped here
      if (run.routeRerolls >= end.routeRerolls) return null;
      run.routeRerolls++; run.offers = makeOffers(run);
    }
    out.swaps.push(run.routeRerolls); out.configs.push(pickOffer(run, at)); out.inputs.push(p.inputs);
    applyResult(run, p.result, p.inputs);
  }
  return out;
}
export function clock(s: number): string { return `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`; }
export function showValue(b: BoardId, v: number): string {
  if (b === "night") return clock(v);
  if (b === "deep") return `Depth ${Math.floor(v / 1e6)}`;
  if (b === "raid") return `Tier ${Math.floor(v / 1e9)}, ${(v % 1e9).toLocaleString("en-US")}`;
  return Math.round(v).toLocaleString("en-US");
}
export const LOWER_WINS: Partial<Record<BoardId, true>> = { hush: true };
/** The number a finished run is ranked by, or null when it does not qualify. */
export function boardValue(b: BoardId, run: Run): number | null {
  const cleared = run.over === "cleared";
  if (b === "daily" || b === "weekly") return runScore(run);
  if (b === "hush") return cleared ? Math.round(run.played.reduce((n, p) => n + p.result.noise, 0)) : null;
  if (b === "night") return run.played[0]?.result.seconds ?? null;
  if (b === "deep") return cleared ? (run.level - 30) * 1e6 + Math.min(999999, runScore(run)) : null;
  return null;
}
/** Targets shown on boards, measured with bots on real event days. See par.ts. */
export let parFor: (b: BoardId, key: string) => { name: string; value: number }[] = parScores;
/** The key that a solo event's targets are drawn from, the same on the phone and the server. */
export function parKey(b: BoardId, now: number, bracket: BracketId): string { return b === "night" ? `night|${weekKey(now)}|${bracket}` : `${b}|${b === "weekly" ? weekKey(now) : dayKey(now)}`; }
export function setPar(f: typeof parFor): void { parFor = f; }

export interface KV { get(k: string): string | null; set(k: string, v: string): void }
interface LocalState { v: 1; best: Record<string, { value: number; at: number }>; tries: Record<string, number>; guild: Guild | null; rival: Guild | null; left: number;
  /** last day practice members played, as week|day, and the last day some asked to join */ botDay?: string; calls?: string }
/** Best runs kept for watching. rows: board key to run id. Kept small, because phones allow a page about five million letters. */
interface Shelf { /** the version the runs were played on: another one plays them out differently */ v: string; runs: Record<string, Playback & { at: number }>; rows: Record<string, string> }
const SHELF_MAX = 600_000, ONE_MAX = 400_000, RAID_SHUT = "The raid runs Monday to Wednesday";
/** The Long Night has one board a bracket, but pays each target once a week. Turns what was reached in any bracket into a score on this one. */
export function wonBefore(b: "night", key: string, had: { key: string; value: number }[]): number | null {
  const at = prizeSteps(b, parFor(b, key)); let most = -1; for (const q of had) most = Math.max(most, prizeSteps(b, parFor(b, q.key)).filter((s) => q.value >= s.target).length - 1);
  return most < 0 ? null : at[Math.min(most, at.length - 1)].target;
}

export class LocalProvider implements Provider {
  readonly online = false;
  private st: LocalState; private first: Run | null = null;
  constructor(private kv: KV, private key = "deadbell.boards", private clock: () => number = Date.now) {
    let s: LocalState | null = null;
    try { s = JSON.parse(kv.get(key) ?? "null"); } catch { s = null; }
    const rec = <T,>(x: T): T => (x && typeof x === "object" && !Array.isArray(x) ? x : ({} as T)), whole = (g: Guild | null | undefined) => (g && Array.isArray(g.members) && Array.isArray(g.goals) && g.rooms && g.banner ? g : null);
    this.st = s && s.v === 1 ? { ...s, best: rec(s.best), tries: rec(s.tries), guild: whole(s.guild), rival: whole(s.rival) } : { v: 1, best: {}, tries: {}, guild: null, rival: null, left: 0 };
    liftGuild(this.st.guild); liftGuild(this.st.rival);
  }
  /** Drops results and tries that no screen can show any more, so a year of play stays small. */
  private tidy(now: number) {
    const day = dayKey(now - 60 * 864e5), week = weekKey(now - 60 * 864e5), old = (k: string) => { const [b, at] = k.split("|"); return b === "daily" || b === "hush" ? at < day : (b === "weekly" || b === "night") && at < week; };
    for (const o of [this.st.best, this.st.tries]) for (const k of Object.keys(o)) if (old(k)) delete o[k];
  }
  /** The state a ranked run started from. Kept on the device too, so a run that was resumed can still be watched. */
  private started(id: string): Run | null { if (this.first?.id === id) return this.first; try { const r = JSON.parse(this.kv.get(this.key + ".first") || "null") as Run | null; return r?.id === id ? liftRun(r) : null; } catch { return null; } }
  private put() { this.kv.set(this.key, JSON.stringify(this.st)); }
  private shelf(): Shelf { try { const s = JSON.parse(this.kv.get(this.key + ".runs") ?? "null"); if (s?.runs && s.rows && s.v === GAME_VERSION) return s; } catch { /* start again */ } return { v: GAME_VERSION, runs: {}, rows: {} }; }
  private keep(run: Run, rows: string[], now: number) {
    const first = this.started(run.id); let p: ReturnType<typeof retrace> = null; try { p = first && retrace(first, run); } catch { /* can't be shown */ }
    const s = this.shelf(), one = { configs: p?.configs ?? [], inputs: p?.inputs ?? [], at: now }, size = p ? JSON.stringify(one).length : Infinity; // without a record the older run goes too: it is not the best one now
    for (const k of rows) delete s.rows[k];
    if (size <= ONE_MAX) { s.runs[run.id] = one; for (const k of rows) s.rows[k] = run.id; }
    const used = () => new Set(Object.values(s.rows));
    const tidy = () => { const u = used(); for (const id of Object.keys(s.runs)) if (!u.has(id)) delete s.runs[id]; };
    tidy();
    while (JSON.stringify(s).length > SHELF_MAX) { const old = Object.keys(s.runs).sort((a, b) => s.runs[a].at - s.runs[b].at)[0]; for (const k of Object.keys(s.rows)) if (s.rows[k] === old) delete s.rows[k]; delete s.runs[old]; }
    this.kv.set(this.key + ".runs", JSON.stringify(s));
  }
  async replay(_id: BoardId, key: string, _row: string): Promise<Playback | null> { const s = this.shelf(), r = s.runs[s.rows[key]]; return r ? { configs: r.configs, inputs: r.inputs } : null; }
  async change(save: Save, hall: HallBonus, name: Change, ...args: ChangeArg[]): Promise<Outcome> { return applyChange(save, hall, name, args, this.clock()); }
  private slot(b: BoardId, save: Save, now: number): string {
    const g = this.st.guild, br = bracketOf(power(save, hallBonus(g, g?.members.find((m) => m.id === save.id) ?? null, now)));
    return b === "daily" || b === "hush" ? `${b}|${dayKey(now)}` : b === "weekly" ? `${b}|${weekKey(now)}` : b === "night" ? `${b}|${weekKey(now)}|${br}` : `${b}|${br}`;
  }
  async triesLeft(b: BoardId, save: Save, now: number): Promise<number | null> {
    if (b === "daily" || b === "hush") return Math.max(0, 1 - (this.st.tries[`daily|${dayKey(now)}`] ?? 0));
    if (b === "weekly") return Math.max(0, 3 - (this.st.tries[`weekly|${weekKey(now)}`] ?? 0));
    return null;
  }
  async begin(run: Run, save: Save, now: number): Promise<Outcome> {
    if (run.mode === "daily" || run.mode === "weekly") {
      const k = `${run.mode}|${run.key}`, max = run.mode === "daily" ? 1 : 3;
      if ((this.st.tries[k] ?? 0) >= max) return run.mode === "daily" ? "Your ranked try is used. Practice does not count" : "All three tries are used";
      this.st.tries[k] = (this.st.tries[k] ?? 0) + 1; this.put();
    }
    if (run.mode === "war" || run.mode === "raid") { // the try is taken here, when the ride really starts
      const g = await this.guild(save, now); if (!g) return "Join a guild first";
      const why = run.mode === "war" ? (g.war && g.war.key !== run.key.split("|")[0] ? "That war is over" : takeWarTry(g, save.id)) : weekday(now) > 2 ? RAID_SHUT : takeRaidTry(g, save.id, dayKey(now));
      if (why) return why; this.put();
    }
    if (run.board) { const t = JSON.stringify(run); this.first = JSON.parse(t); this.kv.set(this.key + ".first", t); }
    return "";
  }
  async submit(run: Run, save: Save, now: number, practice = false): Promise<Submitted> {
    let best = false, rank: number | null = null, prize: Prize | undefined; const kept: string[] = [];
    const g = await this.guild(save, now);
    if (g && !practice) {
      run.played.forEach((p, i) => addProgress(g, save.id, p.result, i === run.played.length - 1 && run.over === "cleared" && run.stops > 1, now));
      if (run.mode === "war" && g.war?.key === run.key.split("|")[0]) warSubmit(g, this.st.rival, save.id, Number(run.key.split("|")[1]), runScore(run), now);
      if (run.mode === "raid" && g.raid?.key === run.key) raidHit(g, save.id, runScore(run), now);
    }
    if (!practice) for (const b of ({ daily: ["daily", "hush"], weekly: ["weekly"], night: ["night"], deep: ["deep"] } as Partial<Record<Run["mode"], BoardId[]>>)[run.mode] ?? []) {
      const v = boardValue(b, run);
      if (v === null) continue;
      const k = `${b}|${run.key}`, old = this.st.best[k];
      if (!old || (LOWER_WINS[b] ? v < old.value : v > old.value)) { this.st.best[k] = { value: v, at: now }; best = true; kept.push(k); if (isSolo(b)) prize = award(save, b, v, b === "night" ? wonBefore(b, k, Object.entries(this.st.best).filter(([q]) => q.startsWith(k.slice(0, k.lastIndexOf("|") + 1)) && (q !== k || old)).map(([key, q]) => ({ key, value: key === k ? old!.value : q.value }))) : old?.value ?? null, parFor(b, k)) ?? undefined; }
      if (b !== "hush") rank = (await this.board(b, save, now)).you?.rank ?? null;
    }
    if (kept.length) this.keep(run, kept, now);
    this.tidy(now); this.put();
    return { ok: true, why: "", best, rank, prize };
  }
  async board(b: BoardId, save: Save, now: number, back: 0 | 1 = 0): Promise<BoardView> {
    const def = BOARDS.find((x) => x.id === b)!, season = seasonAt(now); let key = this.slot(b, save, now - back * (b === "daily" || b === "hush" ? 1 : 7) * 864e5);
    if (b === "night" && back && !this.st.best[key]) { const lead = key.slice(0, key.lastIndexOf("|") + 1); key = Object.keys(this.st.best).filter((k) => k.startsWith(lead)).sort((x, y) => this.st.best[y].at - this.st.best[x].at)[0] ?? key; } // last week may have been played in another bracket
    const rows: Omit<Row, "rank">[] = [];
    if (def.kind === "guild") {
      const g = await this.guild(save, now), all = [...(g ? [g] : []), ...(await this.guilds(save, now))].filter((x, i, a) => a.findIndex((y) => y.id === x.id) === i);
      for (const x of all) {
        const v = b === "ladder" ? x.rating : b === "raid" ? (x.raid?.tier ?? 1) * 1e9 + ((x.raid?.pool ?? 0) - (x.raid?.left ?? 0)) : x.seasonPoints || (x.practice && x.id !== g?.id ? practicePoints(x.id, season.n, season.week) : 0);
        rows.push({ id: x.id, name: x.name, value: v, show: showValue(b, v), you: x.id === g?.id, par: false, bot: x.practice && x.id !== g?.id, replay: false, banner: x.banner });
      }
    } else {
      for (const p of parFor(b, key)) rows.push({ id: p.name, name: p.name, value: p.value, show: showValue(b, p.value), you: false, par: true, bot: false, replay: false });
      const mine = this.st.best[key];
      if (mine) rows.push({ id: save.id, name: save.name, value: mine.value, show: showValue(b, mine.value), you: true, par: false, bot: false, replay: key in this.shelf().rows });
    }
    rows.sort((x, y) => (LOWER_WINS[b] ? x.value - y.value : y.value - x.value) || (x.you ? -1 : 1));
    const ranked = rows.map((r, i) => ({ ...r, rank: i + 1 }));
    return { board: b, key, bracket: def.kind === "equal" ? null : def.kind === "power" ? (key.split("|").pop() as BracketId) : bracketOf(power(save)), rows: ranked, you: ranked.find((r) => r.you) ?? null, total: ranked.length, left: back ? null : await this.triesLeft(b, save, now), note: def.kind === "guild" ? "Practice guilds are run by the game, not by people" : back ? "" : "Par scores are targets set by the game" };
  }
  // ---- guilds: your own, or a practice one with bots, plus practice rivals
  private near(save: Save): number { return Math.max(POWER_ONE, power(save)); }
  async guilds(save: Save, now: number): Promise<Guild[]> {
    const week = weekKey(now), share = (weekday(now) * 864e5 + (now % 864e5)) / (7 * 864e5), out: Guild[] = [];
    for (let i = 0; i < 6; i++) { const g = practiceGuild(i, this.near(save) * [0.8, 1.05, 0.95, 1.1, 1, 0.9][i], now, week, [9, 14, 18, 24, 12, 20][i]); botWeek(g, share, weekday(now) + 1); out.push(g); }
    return out;
  }
  async guild(save: Save, now: number): Promise<Guild | null> {
    const g = this.st.guild;
    const me = g?.members.find((m) => m.id === save.id);
    if (!g || !me) return null; // a save loaded from another device does not bring its guild, and must not walk into this one
    const week = weekKey(now), day = weekday(now); if (me.joined > now) me.joined = now;
    { me.power = power(save, hallBonus(g, me, now)); me.name = save.name; me.seen = now; me.title = titleOf(save) || undefined; }
    if (week < g.week) { // the clock was set back: open that week again, but close nothing and pay nothing
      g.war = null; this.st.rival = null; g.season = Math.min(g.season, seasonAt(now).n); startWeek(g, week, now); this.st.botDay = `${week}|${day}`; this.put();
    } else if (g.week !== week) {
      const [ow, od] = (this.st.botDay ?? "").split("|"); if (ow === g.week) for (let d = Number(od) + 1; d <= 6; d++) botDay(g, d); // the rest of the old week went on without the player
      if (g.war && !g.war.closed && this.st.rival) { botWarScores(this.st.rival, g.war, "theirs", 1); if (g.practice) botWarScores(g, g.war, "ours", 1); }
      for (const m of g.members) if (m.bot) m.seen = now;
      turnWeek(g, week, now); this.st.rival = null; this.st.botDay = `${week}|-1`;
      const s = seasonAt(now);
      if (g.season < s.n) { // practice guilds fill the rest of the ladder
        const mine = g.seasonPoints, place = 1 + [0, 1, 2, 3, 4, 5].filter((i) => `bot-${i}` !== g.id && practicePoints(`bot-${i}`, g.season, 5) > mine).length;
        endSeason(g, g.season, guildBracket(g), mine > 0 ? place : 0, s.n);
      }
      this.put();
    }
    // practice members play once a day, whether or not the game was open
    const [bw, bd] = (this.st.botDay ?? `${week}|${day}`).split("|"), from = bw === week ? Number(bd) : -1;
    if (from < day || !this.st.botDay) { for (let d = from + 1; d <= day; d++) botDay(g, d); this.st.botDay = `${week}|${day}`; this.put(); }
    const today = dayKey(now);
    if (!g.practice && this.st.calls !== today && g.join !== "closed") { // practice players look for a guild too
      this.st.calls = today;
      for (let k = 0; k < 2 && g.members.length + g.requests.length < 12; k++) join(g, practiceCaller(g, today, k), now);
      this.put();
    }
    if (day >= 3 && !g.war && g.members.length) {
      const r = practiceGuild(1 + (hashStr(week) % 5), guildPower(g), now, week, Math.max(6, g.members.length));
      if (r.id === g.id) r.name = "Practice: Far Siding";
      startWar(g, r, week); this.st.rival = r; this.put();
    }
    if (g.war && !g.war.closed && this.st.rival) {
      const share = Math.min(1, ((day - 3) * 864e5 + (now % 864e5)) / (4 * 864e5));
      botWarScores(this.st.rival, g.war, "theirs", share);
      if (g.practice) botWarScores(g, g.war, "ours", share);
    }
    return g;
  }
  async act(save: Save, act: GuildAct, now: number): Promise<Outcome> {
    let g = await this.guild(save, now);
    const online = "Codes open with online play. Practice players join you until then", line = save.lineOpen, me = (): Member | undefined => g?.members.find((m) => m.id === save.id);
    let why = "";
    if (act.a === "create") {
      if (g) return "Leave your guild first";
      if (line < 3) return "Guilds open at line 3";
      const c = checkName(act.name, 20);
      if (!c.ok) return c.why;
      this.st.guild = newGuild("me-" + save.id, c.name, { id: save.id, name: save.name, power: power(save), joined: now - 3 * 864e5, seen: now, bot: false }, now, weekKey(now));
      this.st.botDay = undefined; this.st.calls = undefined;
    } else if (act.a === "join") {
      if (g) return "Leave your guild first";
      const t = (await this.guilds(save, now)).find((x) => x.id === act.id);
      if (!t) return "That guild is gone";
      why = join(t, { id: save.id, name: save.name, power: power(save), line }, now);
      if (!why) { this.st.guild = t; this.st.botDay = undefined; }
    } else if (act.a === "code") return online;
    else if (!g) return "You are not in a guild";
    else switch (act.a) {
      case "leave": { const o = claim(g, save.id); if (o) collect(save, o); why = leave(g, save.id, now); if (!why) { this.st.guild = null; this.st.rival = null; } break; }
      case "donate": { const d = donate(g, save.id, act.marks, save.marks, now); why = d.why; save.marks -= d.gave; break; }
      case "vote": why = vote(g, save.id, act.room); if (!why && g.practice && !canDo(me(), "upgrade") && g.fund >= 60 * (g.rooms[act.room] + 1)) why = upgradeRoom(g, g.members.find((m) => m.role === "keeper")!.id, act.room, now); break;
      case "upgrade": why = upgradeRoom(g, save.id, act.room, now); break;
      case "signal": if (!SIGNALS[act.s]) return "No such signal"; g.signals.unshift({ member: save.id, name: save.name, s: act.s, at: now }); g.signals.length = Math.min(20, g.signals.length); break;
      case "target": if (!canDo(me(), "target")) return "Only the Keeper and Wardens can do that"; if (g.war) g.war.target = act.stop; break;
      case "role": why = setRole(g, save.id, act.id, act.role, now); break;
      case "rename": { if (!canDo(me(), "rename")) return "Only the Keeper can do that"; const c = checkName(act.name, 20); if (!c.ok) return c.why; g.name = c.name; break; }
      case "remove": why = remove(g, save.id, act.id, now); break;
      case "accept": why = accept(g, save.id, act.id, now); break;
      case "decline": why = decline(g, save.id, act.id); break;
      case "settings": why = setSettings(g, save.id, act); break;
      case "newCode": return online;
      case "claim": { const o = claim(g, save.id); if (!o) return "Nothing to collect"; collect(save, o); break; }
      case "warTry": why = takeWarTry(g, save.id); break;
      case "raidTry": why = weekday(now) > 2 ? RAID_SHUT : takeRaidTry(g, save.id, dayKey(now)); break;
    }
    this.put();
    return why;
  }
  async setName(save: Save, name: string): Promise<Outcome> { const c = checkName(name); if (c.ok) save.name = c.name; return c.why; }
  async report(): Promise<Outcome> { return "Reports open when online play does"; }
}

// ------------------------------------------------------------------ online
/** Raise this whenever a change makes the same inputs play out differently. The phone and the server are built from the same line, and runs from another version are turned away kindly instead of counting as false. */
export const GAME_VERSION = "11";
export const UPDATE = "Update the game to post scores";
export const OFFLINE = "You are offline. Check the connection and try again";
export class NetError extends Error { constructor(why: string, readonly offline: boolean, readonly status: number) { super(why); } }
export interface Account { id: string; token: string }
export interface HttpOptions {
  /** Where runs wait when the connection drops. Without it they wait only until the game closes. */ kv?: KV;
  fetcher?: typeof fetch;
  /** Plays one zone again. Tests bring their own. */ replayer?: typeof replayZone;
  /** Tests bring another one. */ version?: string;
}
type Ticketed = Run & { ticket?: string };
const UNSENT = "deadbell.unsent", FIRST = "deadbell.first.online", GUILD = "deadbell.guild.online", ASKED = "deadbell.asked", TICKET_MS = 3 * 36e5;
/** Copies the server's record over the save. Settings and lessons already seen belong to this device. */
function take(save: Save, from: Save): void { const { settings, tutorial, told } = save; Object.assign(save, from, { settings, tutorial: Math.max(tutorial, from.tutorial), told: [...new Set([...(from.told ?? []), ...(told ?? [])])] }); }

/** Talks to /server. The server keeps its own record of the player, so the save here is only a copy of it. */
export class HttpProvider implements Provider {
  readonly online = true;
  /** True after a call failed to reach the server, until one gets through. */
  offline = false;
  /** The server does not know this device's record: it was deleted, or taken away. */
  gone = false;
  /** The server runs another version of the game. */
  outdated = false;
  /** The scores of this record are kept off the boards. */
  hidden = false;
  private version: string;
  private first: Run | null = null; private lastGuild: Guild | null = null; private mem: string | null = null;
  private kv?: KV; private fetcher: typeof fetch; private replayer: typeof replayZone;
  constructor(private base: string, private auth: () => string, o: HttpOptions = {}) { this.kv = o.kv; this.fetcher = o.fetcher ?? ((u, i) => fetch(u, i)); this.replayer = o.replayer ?? replayZone; this.version = o.version ?? GAME_VERSION; try { this.lastGuild = JSON.parse(this.kv?.get(GUILD) || "null"); } catch { /* ask again */ } }
  private async call<T>(method: string, path: string, body?: unknown): Promise<T> {
    let r: Response; const stop = new AbortController(), t = setTimeout(() => stop.abort(), 25000);
    try { r = await this.fetcher.call(undefined, this.base + path, { method, signal: stop.signal, headers: { "content-type": "application/json", authorization: `Bearer ${this.auth()}` }, body: body === undefined ? undefined : JSON.stringify(body) }); }
    catch { this.offline = true; throw new NetError(OFFLINE, true, 0); } finally { clearTimeout(t); }
    this.offline = false;
    const j = (await r.json().catch(() => null)) as (T & { why?: string }) | null;
    if (r.status === 401) this.gone = true; if (j?.why === UPDATE) this.outdated = true;
    if (!r.ok) throw new NetError(r.status >= 500 ? "The server had a problem. Try again in a minute" : r.status === 401 ? "This device's online record was not found" : j?.why ?? "The server could not do that. Try again later", false, r.status);
    if (j === null && r.status !== 200) throw new NetError("The server sent an empty answer. Try again", false, r.status);
    return j as T;
  }
  private async try(f: () => Promise<unknown>): Promise<Outcome> { try { await f(); return ""; } catch (e) { return (e as Error).message; } }
  static async signUp(base: string, name: string, fetcher: typeof fetch = (u, i) => fetch(u, i)): Promise<Account & { name: string }> {
    let r: Response; try { r = await fetcher(base + "/account", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ name }) }); } catch { throw new NetError(OFFLINE, true, 0); }
    if (!r.ok) throw new NetError(((await r.json().catch(() => ({}))) as { why?: string }).why ?? "Could not make an online record. Try again later", false, r.status);
    return r.json() as Promise<Account & { name: string }>;
  }
  /** Brings the save up to date with the server's record. */
  sync(save: Save): Promise<Outcome> { return this.try(async () => { const r = await this.call<{ save: Save; hidden?: boolean }>("GET", "/profile"); this.hidden = !!r.hidden; take(save, r.save); }); }
  /** Deletes the online record and its scores for good. */
  remove(): Promise<Outcome> { return this.try(() => this.call("POST", "/delete")); }
  /** Moves a save made offline to a new online record. Works once. trimmed: some of it was more than its runs could have earned. */
  async move(save: Save): Promise<{ why: Outcome; trimmed: boolean }> { try { const r = await this.call<{ save: Save; trimmed: boolean }>("POST", "/move", { save }); take(save, r.save); return { why: "", trimmed: r.trimmed }; } catch (e) { return { why: (e as Error).message, trimmed: false }; } }
  board(id: BoardId, _s?: Save, _n?: number, back: 0 | 1 = 0) { return this.call<BoardView>("GET", `/board/${id}${back ? "/1" : ""}`); }
  /** null when the server can't be reached: begin() gives the reason. */
  async triesLeft(id: BoardId) { try { return (await this.board(id)).left; } catch { return null; } }
  /** Asks for a ticket. The server chooses the seed, strength and stops, and run is updated to match. */
  async begin(run: Run): Promise<Outcome> {
    const what = `${run.mode}|${run.key}|${run.level}`; let asked: { what: string; nonce: string } | null = null; try { asked = JSON.parse((this.kv ? this.kv.get(ASKED) : this.asked) || "null"); } catch { /* ask as new */ }
    if (asked?.what !== what) asked = { what, nonce: Array.from(crypto.getRandomValues(new Uint8Array(12)), (b) => b.toString(16).padStart(2, "0")).join("") }; // an answer that got lost: asking again with the same mark brings the same ticket
    const put = (v: string) => { if (this.kv) this.kv.set(ASKED, v); else this.asked = v; }; put(JSON.stringify(asked));
    try {
      const t = await this.call<{ ticket: string; run: Run }>("POST", "/run/start", { nonce: asked.nonce, version: this.version, mode: run.mode, level: run.level, extraRule: run.extraRule, war: run.mode === "war" ? Number(run.key.split("|")[1]) : undefined });
      this.first = JSON.parse(JSON.stringify(t.run)); this.kv?.set(FIRST, JSON.stringify(this.first)); Object.assign(run, t.run); (run as Ticketed).ticket = t.ticket; put(""); return "";
    } catch (e) { return (e as NetError).offline ? "You are offline. Rides need a connection so the score can be checked" : (e as Error).message; }
  }
  async submit(run: Run, save: Save, now: number, practice = false): Promise<Submitted> {
    if (practice) return { ok: true, why: "", best: false, rank: null };
    let first = this.first; if (first?.id !== run.id) try { first = JSON.parse(this.kv?.get(FIRST) || "null"); } catch { first = null; } // the game was closed on the way
    const swaps = (first?.id === run.id ? retrace(first, run)?.swaps : null) ?? run.played.map(() => run.routeRerolls);
    const body = { ticket: (run as Ticketed).ticket, picked: run.picked, swaps, riders: run.picked.map((_, i) => run.moves?.find((m) => m.at === i)?.ringer ?? null), home: run.over === "home", inputs: run.played.map((p) => p.inputs), claim: runScore(run) };
    try { const r = await this.call<Submitted>("POST", "/run/submit", body); if (r.save) take(save, r.save); return r; }
    catch (e) {
      if (!(e as NetError).offline && (e as NetError).status < 500) return { ok: false, why: (e as Error).message, best: false, rank: null };
      this.setUnsent([...this.unsent().slice(-2), { at: now, body }]);
      return { ok: false, why: "You are offline. This run is kept, and counts if you are back within three hours", best: false, rank: null, waits: true };
    }
  }
  private asked: string | null = null;
  /** Runs that wait for the connection. */
  get waiting(): number { return this.unsent().length; }
  private unsent(): { at: number; body: unknown }[] { try { const l = JSON.parse((this.kv ? this.kv.get(UNSENT) : this.mem) ?? "[]"); return Array.isArray(l) ? l : []; } catch { return []; } }
  private setUnsent(l: { at: number; body: unknown }[]) { const t = JSON.stringify(l); if (this.kv) this.kv.set(UNSENT, t); else this.mem = t; }
  /** Sends runs that were finished offline. Call when the game opens and when the connection returns. Returns how many counted. */
  async sendWaiting(save: Save, now: number): Promise<number> {
    let left = this.unsent().filter((x) => now - x.at < TICKET_MS), sent = 0; const had = this.unsent().length;
    while (left.length) {
      try { const r = await this.call<Submitted>("POST", "/run/submit", left[0].body); if (r.save) take(save, r.save); sent++; }
      catch (e) { if ((e as NetError).offline || (e as NetError).status >= 500 || (e as NetError).status === 409) break; } // anything else will never count
      left = left.slice(1); this.setUnsent(left);
    }
    if (had !== left.length) { this.setUnsent(left); if (!this.offline) await this.sync(save); }
    return sent;
  }
  /** The last guild seen stands in when the server can't be reached, so the menus keep working. */
  async guild(): Promise<Guild | null> { try { this.lastGuild = await this.call<Guild | null>("GET", "/guild"); this.kv?.set(GUILD, JSON.stringify(this.lastGuild)); } catch { /* keep the last one */ } return this.lastGuild; }
  get guildSeen(): Guild | null { return this.lastGuild; }
  guilds() { return this.call<Guild[]>("GET", "/guilds"); }
  async act(save: Save, act: GuildAct): Promise<Outcome> {
    if (act.a === "warTry" || act.a === "raidTry") return ""; // the server counts these when the run starts
    let note = "";
    const why = await this.try(async () => { const r = await this.call<{ marks?: number; note?: string; cosmetics?: Save["cosmetics"] }>("POST", "/guild/act", act); if (r.marks !== undefined) save.marks = r.marks; if (r.cosmetics) save.cosmetics = r.cosmetics; note = r.note ?? ""; });
    return why || note;
  }
  change(save: Save, _hall: HallBonus, name: Change, ...args: ChangeArg[]): Promise<Outcome> { return this.try(async () => take(save, (await this.call<{ save: Save }>("POST", "/act", { do: name, args })).save)); }
  /** Plays the run again here to find each zone's setup, so the server does not have to. */
  async replay(id: BoardId, key: string, row: string): Promise<Playback | null> {
    const r = await this.call<{ start: Run; picked: number[]; inputs: string[]; swaps?: number[] }>("GET", `/replay/${encodeURIComponent(`${id}~${key}~${row}`)}`).catch((e) => { if ((e as NetError).status === 404) return null; throw e; });
    if (!r) return null;
    const run: Run = r.start, configs: ZoneConfig[] = [];
    for (let i = 0; i < r.inputs.length; i++) {
      const to = r.swaps?.[i] ?? 0; if (run.routeRerolls < to) { run.routeRerolls = to; run.offers = makeOffers(run); }
      const c = pickOffer(run, r.picked[i]); configs.push(c);
      if (i < r.inputs.length - 1) applyResult(run, this.replayer(c, r.inputs[i]), r.inputs[i]);
    }
    return { configs, inputs: r.inputs };
  }
  setName(save: Save, name: string): Promise<Outcome> { return this.try(async () => { save.name = (await this.call<{ name: string }>("POST", "/name", { name })).name; }); }
  report(id: string, why: string): Promise<Outcome> { return this.try(() => this.call("POST", "/report", { id, why })); }
}
const ACCOUNT = "deadbell.account";
interface Kept extends Account { moved: boolean }
const account = (kv: KV): Kept | null => { try { const a = JSON.parse(kv.get(ACCOUNT) || "null"); return a?.token ? a : null; } catch { return null; } };
/** The provider for this device's online record, or null when it has none yet. */
export function openOnline(base: string, kv: KV, o: HttpOptions = {}): HttpProvider | null { const a = account(kv); return a?.moved ? new HttpProvider(base, () => a.token, { kv, ...o }) : null; }
/** Lets go of an online record that is gone, so the player can go on here and make a new one. */
export function closeOnline(kv: KV): void { const a = kv.get(ACCOUNT); if (a) kv.set(ACCOUNT + ".lost", a); for (const k of [ACCOUNT, UNSENT, FIRST, GUILD, ASKED]) kv.set(k, ""); }
/** Makes an online record and moves the save to it, once. A failed try can be repeated and makes no second record. The old save stays under deadbell.save.offline. */
export async function goOnline(base: string, save: Save, kv: KV, o: HttpOptions = {}): Promise<{ why: Outcome; provider: HttpProvider | null; trimmed: boolean }> {
  let a = account(kv), trimmed = false;
  try { if (!a) { const n = await HttpProvider.signUp(base, save.name, o.fetcher); a = { id: n.id, token: n.token, moved: false }; kv.set(ACCOUNT, JSON.stringify(a)); } } catch (e) { return { why: (e as Error).message, provider: null, trimmed }; }
  const token = a.token, p = new HttpProvider(base, () => token, { kv, ...o });
  if (!a.moved) {
    kv.set("deadbell.save.offline", JSON.stringify(save));
    if (save.stats.runs > 0) {
      const m = await p.move(save); trimmed = m.trimmed;
      if (m.why) { // the answer may have been lost on the way: if the record has runs, the move went through
        const now = JSON.parse(JSON.stringify(save)) as Save; now.stats.runs = 0;
        if ((await p.sync(now)) || !now.stats.runs) return { why: m.why, provider: null, trimmed };
        take(save, now);
      }
    } else { const why = await p.sync(save); if (why) return { why, provider: null, trimmed }; }
    kv.set(ACCOUNT, JSON.stringify({ ...a, moved: true }));
  }
  return { why: "", provider: p, trimmed };
}
export { guildBracket, BRACKETS, computeStats, capStats, powerOf, levelFromXp };
