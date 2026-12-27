/** One interface for boards and guilds. LocalProvider works now, on the device, with Par scores and practice guilds.
 *  HttpProvider talks to the server in /server and is a drop-in replacement. */
import type { ZoneResult } from "./contract";
import { hashStr, Rng } from "./rng";
import { capStats, computeStats, levelFromXp, power, powerOf, type Outcome, type Save } from "./meta";
import { dayKey, runScore, type Haul, weekKey, weekday, type Run } from "./route";
import { addProgress, botWarScores, botWeek, BRACKETS, bracketOf, canDo, donate, guildBracket, guildPower, hallBonus, join, leave, newGuild, practiceGuild, raidHit, setRole, SIGNALS, startWar, takeRaidTry, takeWarTry, turnWeek, upgradeRoom, vote, warSubmit, type BracketId, type Guild, type Member, type Role, type RoomId } from "./guild";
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
/** par: a target the game sets. bot: a practice guild. you: this player or their guild. None of them is ever shown as another person. */
export interface Row { rank: number; id: string; name: string; value: number; show: string; you: boolean; par: boolean; bot: boolean; replay: boolean }
export interface BoardView { board: BoardId; key: string; bracket: BracketId | null; rows: Row[]; you: Row | null; total: number; left: number | null; note: string }
export interface Submitted { ok: boolean; why: string; best: boolean; rank: number | null;
  /** from the server only: the checked save and what the run paid */
  save?: Save; haul?: Haul }
export type GuildAct =
  | { a: "create"; name: string } | { a: "join"; id: string } | { a: "leave" } | { a: "donate"; marks: number } | { a: "vote"; room: RoomId } | { a: "upgrade"; room: RoomId }
  | { a: "signal"; s: number } | { a: "target"; stop: number | null } | { a: "role"; id: string; role: Role } | { a: "rename"; name: string } | { a: "warTry"; stop: number } | { a: "raidTry" };
export interface Provider {
  readonly online: boolean;
  board(id: BoardId, save: Save, now: number): Promise<BoardView>;
  /** Tries left on a limited board. null means no limit. */
  triesLeft(id: BoardId, save: Save, now: number): Promise<number | null>;
  /** Called when a limited run starts. "" means go ahead. */
  begin(run: Run, save: Save, now: number): Promise<Outcome>;
  submit(run: Run, save: Save, now: number, practice?: boolean): Promise<Submitted>;
  guild(save: Save, now: number): Promise<Guild | null>;
  guilds(save: Save, now: number): Promise<Guild[]>;
  act(save: Save, act: GuildAct, now: number): Promise<Outcome>;
  setName(save: Save, name: string): Promise<Outcome>;
  report(id: string, why: string): Promise<Outcome>;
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
/** Targets shown on boards before real scores exist. main.ts can replace this with scores measured by the bots. */
export let parFor: (b: BoardId, key: string) => { name: string; value: number }[] = (b, key) => {
  const g = new Rng(hashStr(`par|${b}|${key}`), "par"), j = g.range(0.9, 1.12);
  const t: Partial<Record<BoardId, number[]>> = { daily: [9800, 6400, 3600], hush: [900, 1700, 3000], weekly: [46000, 29000, 15000], night: [720, 480, 300], deep: [8e6, 4e6, 1e6] };
  return (t[b] ?? []).map((v, i) => ({ name: ["Par: Full Peal", "Par: Chorus", "Par: Ring"][i], value: b === "deep" ? v : Math.round(v * j) }));
};
export function setPar(f: typeof parFor): void { parFor = f; }

export interface KV { get(k: string): string | null; set(k: string, v: string): void }
interface LocalState { v: 1; best: Record<string, { value: number; at: number }>; tries: Record<string, number>; guild: Guild | null; rival: Guild | null; left: number }

export class LocalProvider implements Provider {
  readonly online = false;
  private st: LocalState;
  constructor(private kv: KV, private key = "deadbell.boards") {
    let s: LocalState | null = null;
    try { s = JSON.parse(kv.get(key) ?? "null"); } catch { s = null; }
    this.st = s && s.v === 1 ? s : { v: 1, best: {}, tries: {}, guild: null, rival: null, left: 0 };
  }
  private put() { this.kv.set(this.key, JSON.stringify(this.st)); }
  private slot(b: BoardId, save: Save, now: number): string {
    const br = bracketOf(power(save));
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
    return "";
  }
  async submit(run: Run, save: Save, now: number, practice = false): Promise<Submitted> {
    let best = false, rank: number | null = null;
    const g = await this.guild(save, now);
    if (g && !practice) {
      run.played.forEach((p, i) => addProgress(g, save.id, p.result, i === run.played.length - 1 && run.over === "cleared" && run.stops > 1, now));
      if (run.mode === "war" && g.war) warSubmit(g, this.st.rival, save.id, Number(run.key.split("|")[1]), runScore(run), now);
      if (run.mode === "raid") raidHit(g, save.id, runScore(run), now);
    }
    if (!practice) for (const b of ({ daily: ["daily", "hush"], weekly: ["weekly"], night: ["night"], deep: ["deep"] } as Partial<Record<Run["mode"], BoardId[]>>)[run.mode] ?? []) {
      const v = boardValue(b, run);
      if (v === null) continue;
      const k = this.slot(b, save, now), old = this.st.best[k];
      if (!old || (LOWER_WINS[b] ? v < old.value : v > old.value)) { this.st.best[k] = { value: v, at: now }; best = true; }
      if (b !== "hush") rank = (await this.board(b, save, now)).you?.rank ?? null;
    }
    this.put();
    return { ok: true, why: "", best, rank };
  }
  async board(b: BoardId, save: Save, now: number): Promise<BoardView> {
    const def = BOARDS.find((x) => x.id === b)!, key = this.slot(b, save, now);
    const rows: Omit<Row, "rank">[] = [];
    if (def.kind === "guild") {
      const g = await this.guild(save, now), all = [...(g ? [g] : []), ...(await this.guilds(save, now))].filter((x, i, a) => a.findIndex((y) => y.id === x.id) === i);
      for (const x of all) {
        const v = b === "ladder" ? x.rating : b === "raid" ? (x.raid?.tier ?? 1) * 1e9 + ((x.raid?.pool ?? 0) - (x.raid?.left ?? 0)) : x.seasonPoints || (x.practice ? 120 + (hashStr(x.id + x.week) % 220) : 0);
        rows.push({ id: x.id, name: x.name, value: v, show: showValue(b, v), you: x.id === g?.id, par: false, bot: x.practice && x.id !== g?.id, replay: false });
      }
    } else {
      for (const p of parFor(b, key)) rows.push({ id: p.name, name: p.name, value: p.value, show: showValue(b, p.value), you: false, par: true, bot: false, replay: false });
      const mine = this.st.best[key];
      if (mine) rows.push({ id: save.id, name: save.name, value: mine.value, show: showValue(b, mine.value), you: true, par: false, bot: false, replay: true });
    }
    rows.sort((x, y) => (LOWER_WINS[b] ? x.value - y.value : y.value - x.value) || (x.you ? -1 : 1));
    const ranked = rows.map((r, i) => ({ ...r, rank: i + 1 }));
    return { board: b, key, bracket: def.kind === "equal" ? null : bracketOf(power(save)), rows: ranked, you: ranked.find((r) => r.you) ?? null, total: ranked.length, left: await this.triesLeft(b, save, now), note: def.kind === "guild" ? "Practice guilds are run by the game" : "Par scores are targets set by the game" };
  }
  // ---- guilds: your own, or a practice one with bots, plus practice rivals
  private near(save: Save): number { return Math.max(100, power(save)); }
  async guilds(save: Save, now: number): Promise<Guild[]> {
    const week = weekKey(now), share = (weekday(now) * 864e5 + (now % 864e5)) / (7 * 864e5), out: Guild[] = [];
    for (let i = 0; i < 6; i++) { const g = practiceGuild(i, this.near(save) * [0.8, 1.05, 0.95, 1.1, 1, 0.9][i], now, week, [9, 14, 18, 24, 12, 20][i]); botWeek(g, share, weekday(now) + 1); out.push(g); }
    return out;
  }
  async guild(save: Save, now: number): Promise<Guild | null> {
    const g = this.st.guild;
    if (!g) return null;
    const week = weekKey(now), day = weekday(now), me = g.members.find((m) => m.id === save.id);
    if (me) { me.power = power(save, hallBonus(g, me, now)); me.name = save.name; me.seen = now; }
    if (g.week !== week) {
      const bots = g.members.filter((m) => m.bot);
      if (g.practice) for (const m of bots) { m.marksTotal += 180; g.fund += 180; m.seen = now; }
      turnWeek(g, week, now); this.st.rival = null;
      if (g.practice) botWeek(g, 0.02, 0);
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
    const line = save.lineOpen, me = (): Member | undefined => g?.members.find((m) => m.id === save.id);
    let why = "";
    if (act.a === "create") {
      if (g) return "Leave your guild first";
      if (line < 3) return "Guilds open at line 3";
      const c = checkName(act.name, 20);
      if (!c.ok) return c.why;
      this.st.guild = newGuild("me-" + save.id, c.name, { id: save.id, name: save.name, power: power(save), joined: now - 3 * 864e5, seen: now, bot: false }, now, weekKey(now));
    } else if (act.a === "join") {
      if (g) return "Leave your guild first";
      const t = (await this.guilds(save, now)).find((x) => x.id === act.id);
      if (!t) return "That guild is gone";
      why = join(t, { id: save.id, name: save.name, power: power(save), line }, now);
      if (!why) this.st.guild = t;
    } else if (!g) return "You are not in a guild";
    else switch (act.a) {
      case "leave": why = leave(g, save.id, now); if (!why) { this.st.guild = null; this.st.rival = null; } break;
      case "donate": { const d = donate(g, save.id, act.marks, save.marks, now); why = d.why; save.marks -= d.gave; break; }
      case "vote": why = vote(g, save.id, act.room); if (!why && g.practice && !canDo(me(), "upgrade") && g.fund >= 60 * (g.rooms[act.room] + 1)) why = upgradeRoom(g, g.members.find((m) => m.role === "keeper")!.id, act.room, now); break;
      case "upgrade": why = upgradeRoom(g, save.id, act.room, now); break;
      case "signal": if (!SIGNALS[act.s]) return "No such signal"; g.signals.unshift({ member: save.id, name: save.name, s: act.s, at: now }); g.signals.length = Math.min(20, g.signals.length); break;
      case "target": if (!canDo(me(), "target")) return "Only the Keeper and Wardens can do that"; if (g.war) g.war.target = act.stop; break;
      case "role": why = setRole(g, save.id, act.id, act.role, now); break;
      case "rename": { if (!canDo(me(), "rename")) return "Only the Keeper can do that"; const c = checkName(act.name, 20); if (!c.ok) return c.why; g.name = c.name; break; }
      case "warTry": why = takeWarTry(g, save.id); break;
      case "raidTry": why = weekday(now) > 2 ? "The raid runs Monday to Wednesday" : takeRaidTry(g, save.id, dayKey(now)); break;
    }
    this.put();
    return why;
  }
  async setName(save: Save, name: string): Promise<Outcome> { const c = checkName(name); if (c.ok) save.name = c.name; return c.why; }
  async report(): Promise<Outcome> { return "Reports open when online play does"; }
}

/** Talks to /server. The server keeps its own record of the player, so the save sent here is only a cache. */
export class HttpProvider implements Provider {
  readonly online = true;
  constructor(private base: string, private auth: () => string, private fetcher: typeof fetch = fetch) {}
  private async call<T>(method: string, path: string, body?: unknown): Promise<T> {
    const r = await this.fetcher(this.base + path, { method, headers: { "content-type": "application/json", authorization: `Bearer ${this.auth()}` }, body: body === undefined ? undefined : JSON.stringify(body) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error((j as any).why ?? `The server answered ${r.status}`);
    return j as T;
  }
  static async signUp(base: string, name: string, fetcher: typeof fetch = fetch): Promise<{ id: string; token: string; name: string }> {
    const r = await fetcher(base + "/account", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ name }) });
    if (!r.ok) throw new Error("Could not create an online record");
    return r.json() as any;
  }
  board(id: BoardId) { return this.call<BoardView>("GET", `/board/${id}`); }
  async triesLeft(id: BoardId) { return (await this.board(id)).left; }
  /** Asks for a ticket. The server chooses the seed, strength and stops, and run is updated to match. */
  async begin(run: Run): Promise<Outcome> {
    try { const t = await this.call<{ ticket: string; run: Run }>("POST", "/run/start", { mode: run.mode, level: run.level, extraRule: run.extraRule, war: run.mode === "war" ? Number(run.key.split("|")[1]) : undefined }); Object.assign(run, t.run); (run as Run & { ticket?: string }).ticket = t.ticket; return ""; }
    catch (e) { return (e as Error).message; }
  }
  async submit(run: Run, save: Save, _n: number, practice = false): Promise<Submitted> {
    if (practice) return { ok: true, why: "", best: false, rank: null };
    try { const r = await this.call<Submitted>("POST", "/run/submit", { ticket: (run as Run & { ticket?: string }).ticket, picked: run.picked, routeRerolls: run.routeRerolls, home: run.over === "home", inputs: run.played.map((p) => p.inputs), claim: runScore(run) }); if (r.save) Object.assign(save, r.save, { settings: save.settings }); return r; }
    catch (e) { return { ok: false, why: (e as Error).message, best: false, rank: null }; }
  }
  guild() { return this.call<Guild | null>("GET", "/guild"); }
  guilds() { return this.call<Guild[]>("GET", "/guilds"); }
  async act(save: Save, act: GuildAct): Promise<Outcome> { try { const r = await this.call<{ marks?: number }>("POST", "/guild/act", act); if (r.marks !== undefined) save.marks = r.marks; return ""; } catch (e) { return (e as Error).message; } }
  async setName(save: Save, name: string): Promise<Outcome> { try { const r = await this.call<{ name: string }>("POST", "/name", { name }); save.name = r.name; return ""; } catch (e) { return (e as Error).message; } }
  async report(id: string, why: string): Promise<Outcome> { try { await this.call("POST", "/report", { id, why }); return ""; } catch (e) { return (e as Error).message; } }
}
export { guildBracket, BRACKETS, computeStats, capStats, powerOf, levelFromXp };
