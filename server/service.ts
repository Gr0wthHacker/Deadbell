/** The online rules. Every number that matters is computed here from the server's own record; the phone only sends choices. */
import { createHash, randomBytes } from "node:crypto";
import type { ZoneConfig, ZoneResult } from "../src/core/contract";
import { applyChange, BOARDS, boardValue, LOWER_WINS, parFor, showValue, UPDATE, wonBefore, type BoardId, type BoardView, type GuildAct, type Row } from "../src/core/boards";
import { award, collect, isSolo, titleOf, type Prize } from "../src/core/events";
import { accept, addProgress, bracketOf, BRACKET_IDS, canDo, claim, decline, donate, endSeason, guildBracket, guildPower, hallBonus, join, leave, newGuild, pairGuilds, practiceGuild, raidHit, readCode, makeCode, remove, seasonAt, seasonOrder, setRole, setSettings, SIGNALS, startWar, takeRaidTry, takeWarTry, turnWeek, upgradeRoom, vote, warStops, warSubmit, botWarScores, type BracketId, type Guild } from "../src/core/guild";
import { newSave, NO_HALL, power, routeSwaps, type HallBonus, type Save } from "../src/core/meta";
import { checkName, generatedName } from "../src/core/names";
import { isMode, MODE_IDS, modeOpen } from "../src/core/modes";
import { applyResult, bank, dayKey, pickOffer, rerollRoute, rideHome, runScore, startRun, switchRinger, weekday, weekKey, type Mode, type Run } from "../src/core/route";
import { hashStr } from "../src/core/rng";
import type { RingerId } from "../src/core/data";
import { moveSave } from "./move";
import { Conflict, type Player, type Store, type Ticket } from "./store";

export type Replay = (run: { configs: ZoneConfig[]; inputs: string[] }) => ZoneResult[];
export interface Ctx { store: Store; replay: Replay; now: () => number; version: string }
export interface Req { method: string; path: string; token: string; ip: string; body: any }
export interface Res { status: number; body: unknown }
class Stop extends Error { constructor(public status: number, public why: string) { super(why); } }
const no = (status: number, why: string): never => { throw new Stop(status, why); };
export const sha = (s: string) => createHash("sha256").update(s).digest("hex");
const TICKET_MS = 3 * 36e5;
const MAX_INPUT = 500_000;

export async function handle(c: Ctx, q: Req): Promise<Res> {
  for (let i = 0; ; i++) {
    try { return { status: 200, body: await route(c, q) }; }
    catch (e) {
      if (e instanceof Stop) return { status: e.status, body: { why: e.why } };
      if (e instanceof Conflict && i < 4 && !q.path.startsWith("/run/submit")) continue; // someone else wrote first: read again
      if (e instanceof Conflict) return { status: 409, body: { why: "Busy. Try again" } };
      console.error(e);
      return { status: 500, body: { why: "Something went wrong" } };
    }
  }
}
async function route(c: Ctx, q: Req): Promise<unknown> {
  const now = c.now(), b = q.body && typeof q.body === "object" ? q.body : {};
  if (q.method === "GET" && q.path === "/health") return { ok: true, version: c.version };
  if (q.method === "POST" && q.path === "/account") {
    if ((await c.store.hit(`new|${q.ip}`, 3600, now)) > 10) no(429, "Too many new accounts from here. Try later");
    const id = "p" + randomBytes(9).toString("hex"), token = randomBytes(24).toString("base64url"), n = checkName(String(b.name ?? ""));
    const name = n.ok ? n.name : generatedName(hashStr(id)), save = newSave(hashStr(id), name, now);
    save.id = id;
    await c.store.addPlayer({ id, tokenHash: sha(token), name, save, guild: null, version: 1, hidden: false, strikes: 0, made: now, seen: now });
    return { id, token, name, save };
  }
  const p = q.token ? await c.store.playerByToken(sha(q.token)) : null;
  if (!p) return no(401, "Sign in again");
  if ((await c.store.hit(`all|${p.id}`, 60, now)) > 120) no(429, "Slow down for a minute");
  const [, a, x] = q.path.split("/"), G = q.method === "GET", P = q.method === "POST";
  if (G && a === "profile") return { save: p.save, hidden: p.hidden, guild: p.guild, power: power(p.save, (await mine(c, p, now)).hall) };
  if (P && a === "delete") { const g = await mine(c, p, now); if (g.g) { leave(g.g, p.id, now); if (g.g.members.length) await c.store.putGuild(g.g, g.v); else await c.store.deleteGuild(g.g.id); } await c.store.deletePlayer(p.id); return { ok: true }; }
  if (P && a === "act") return doAct(c, p, b, now);
  if (P && a === "move") {
    if (p.save.stats.runs > 0 || (await c.store.tries(p.id, "move")) > 0) no(400, "This online record is already in use, so a save can't be moved to it");
    const m = moveSave(b.save, p.save, now); if (!m) return no(400, "That save can't be read");
    if ((await c.store.countTry(p.id, "move")) > 1) no(400, "This online record is already in use, so a save can't be moved to it");
    for (let i = 0; ; i++) { // the one try is spent, so a clash must not lose it
      p.save = { ...m.save, id: p.id, name: p.name };
      try { await c.store.putPlayer(p); break; } catch (e) { if (!(e instanceof Conflict) || i > 6) throw e; p.version = (await c.store.player(p.id))!.version; }
    }
    return { save: p.save, trimmed: m.trimmed };
  }
  if (P && a === "name") {
    if ((await c.store.hit(`name|${p.id}`, 86400, now)) > 5) no(429, "You can change your name five times a day");
    const n = checkName(String(b.name ?? "")); if (!n.ok) no(400, n.why);
    p.name = p.save.name = n.name; await c.store.putPlayer(p); return { name: n.name };
  }
  if (P && a === "report") {
    const t = await c.store.player(String(b.id ?? "")); if (!t || t.id === p.id) return no(404, "No such player");
    if ((await c.store.hit(`report|${p.id}`, 86400, now)) > 10) no(429, "That is enough reports for today");
    await c.store.addReport({ target: t.id, by: p.id, why: String(b.why ?? "").slice(0, 80), at: now, done: false });
    return { ok: true };
  }
  if (P && a === "run" && x === "start") return start(c, p, b, now);
  if (P && a === "run" && x === "submit") return submit(c, p, b, now);
  if (G && a === "board") return board(c, p, x as BoardId, now, q.path.split("/")[3] === "1" ? 1 : 0);
  if (G && a === "replay") return replayOf(c, p, x ?? "", now);
  if (G && a === "guild") {
    const { g } = await mine(c, p, now), w = g?.war;
    if (g && w && w.rival.bot && !w.closed) botWarScores(practiceRival(g, w.rival.id, now), w, "theirs", Math.min(1, ((weekday(now) - 3) * 864e5 + (now % 864e5)) / (4 * 864e5)));
    return g && seenBy(g, p.id);
  }
  if (G && a === "guilds") return (await c.store.guilds()).filter((g) => g.members.length < 30 && g.join !== "closed").sort((m, n) => n.seasonPoints - m.seasonPoints).slice(0, 40).map((g) => ({ ...g, requests: g.requests.filter((r) => r.id === p.id), signals: [], log: [], code: undefined, owed: undefined }));
  if (P && a === "guild" && x === "act") return guildAct(c, p, b as GuildAct, now);
  return no(404, "No such call");
}

async function mine(c: Ctx, p: Player, now: number): Promise<{ g: Guild | null; v: number; hall: HallBonus }> {
  if (!p.guild) return { g: null, v: 0, hall: NO_HALL };
  const r = await c.store.guild(p.guild), m = r?.g.members.find((q) => q.id === p.id);
  if (!r || !m) return { g: null, v: 0, hall: NO_HALL };
  const hall = hallBonus(r.g, m, now);
  m.power = power(p.save, hall); m.name = p.name; m.seen = now; m.title = titleOf(p.save) || undefined;
  return { g: r.g, v: r.version, hall };
}

/** A guild as one member may see it: the code and requests are for those who can use them, prizes only for their owner. */
function seenBy(g: Guild, id: string): Guild {
  const lead = canDo(g.members.find((m) => m.id === id), "invite"), own = g.owed?.[id];
  return { ...g, code: lead ? g.code : undefined, requests: lead ? g.requests : [], owed: own ? { [id]: own } : undefined };
}
async function memberSomewhere(c: Ctx, q: Player): Promise<boolean> { return !!q.guild && !!(await c.store.guild(q.guild))?.g.members.some((m) => m.id === q.id); }
const practiceRival = (g: Guild, id: string, now: number) => practiceGuild(Number(id.slice(4)) || 1, guildPower(g), now, g.war?.key ?? weekKey(now), Math.max(6, g.members.length));

// ------------------------------------------------------------------ gear, depot and other changes to the record
async function doAct(c: Ctx, p: Player, b: any, now: number): Promise<unknown> {
  const { hall } = await mine(c, p, now), args = Array.isArray(b.args) ? b.args.slice(0, 400).map((v: unknown) => (typeof v === "number" ? Math.floor(v) : String(v).slice(0, 24))) : [];
  const why = applyChange(p.save, hall, String(b.do), args, now);
  if (why) no(400, why);
  await c.store.putPlayer(p);
  return { save: p.save, power: power(p.save, hall) };
}

// ------------------------------------------------------------------ runs
const MODES: Mode[] = ["line", "single", "deep", "daily", "weekly", "night", "war", "raid", ...MODE_IDS];
async function start(c: Ctx, p: Player, b: any, now: number): Promise<unknown> {
  const mode = b.mode as Mode;
  if (!MODES.includes(mode)) no(400, "No such mode");
  if (b.version !== undefined && b.version !== c.version) no(400, UPDATE); // before a try is spent
  if ((await c.store.hit(`start|${p.id}`, 3600, now)) > 80) no(429, "Too many runs started this hour");
  const m = await mine(c, p, now), level = Math.floor(Number(b.level) || p.save.lineOpen);
  if (mode === "deep" && (p.save.lineOpen <= 30 || level > 31 + p.save.deepest)) no(400, "That depth is not open");
  if (isMode(mode) && !modeOpen(p.save, mode)) no(400, "That ride is not open yet");
  if ((mode === "line" || mode === "single") && level > p.save.lineOpen) no(400, "That line is not open");
  // the phone sends a mark of its own with each start. If the answer was lost it asks again with the same mark, and gets the same ticket for the same try
  const nonce = typeof b.nonce === "string" && /^[\w-]{16,64}$/.test(b.nonce) ? b.nonce : null, id = nonce ? sha(`${p.id}|${nonce}`) : randomBytes(16).toString("base64url");
  const had = nonce ? await c.store.ticket(id) : null, same = !!had && had.run.mode === mode && had.run.key.startsWith(mode === "daily" ? dayKey(now) : ["weekly", "war", "raid", "night"].includes(mode) ? weekKey(now) : "");
  if (had && same && had.version === c.version && now - had.made < TICKET_MS / 2) return { ticket: id, run: had.run };
  if (had) await c.store.takeTicket(id); // too old to finish: a new ticket, and the try it was made for still stands
  let war, raid;
  if (mode === "war" || mode === "raid") {
    if (!m.g) return no(400, "Join a guild first");
    if (mode === "war") {
      const i = Math.floor(Number(b.war)); const why = same ? "" : takeWarTry(m.g, p.id); if (why) no(400, why);
      if (!m.g.war) return no(400, "That war is over");
      const s = warStops(m.g.war!.key, m.g.war!.pair, m.g.war!.bracket)[i]; if (!s) return no(400, "No such stop");
      war = { stop: s, bracket: m.g.war!.bracket };
    } else {
      if (weekday(now) > 2) no(400, "The raid runs Monday to Wednesday");
      const why = same ? "" : takeRaidTry(m.g, p.id, dayKey(now)); if (why) no(400, why);
      raid = { bracket: guildBracket(m.g), tier: m.g.raid!.tier };
    }
  }
  // campaign seeds come from the server, so a good zone cannot be picked by asking again and again on the phone
  const seed = randomBytes(4).readUInt32BE(0);
  const run = startRun(p.save, { mode, level, now, seed, hall: m.hall, war, raid, extraRule: b.extraRule ?? null });
  // the ticket goes first and the try is counted after it, so a server that stops in between never takes a try and gives nothing
  if (!(await c.store.addTicket({ id, player: p.id, run, version: c.version, made: now, guild: m.g?.id ?? null }))) { const t = await c.store.ticket(id); if (t) return { ticket: id, run: t.run }; return no(409, "Busy. Try again"); }
  if (!same) try {
    if (mode === "daily" && (await c.store.countTry(p.id, `daily|${dayKey(now)}`)) > 1) no(400, "Your ranked try is used");
    if (mode === "weekly" && (await c.store.countTry(p.id, `weekly|${weekKey(now)}`)) > 3) no(400, "All three tries are used");
    if ((war || raid) && m.g) await c.store.putGuild(m.g, m.v);
  } catch (e) { await c.store.takeTicket(id); throw e; }
  return { ticket: id, run };
}
export function rebuild(c: Pick<Ctx, "replay">, startRunState: Run, picked: number[], inputs: string[], rerolls: number | number[], home: boolean, who?: { save: Save; hall: HallBonus; riders: (string | null)[] }): Run {
  const run: Run = JSON.parse(JSON.stringify(startRunState));
  for (let i = 0; i < inputs.length; i++) {
    if (run.over) throw new Stop(400, "The run was already over");
    const to = typeof rerolls === "number" ? rerolls : rerolls[i]; // cards may be swapped before any stop
    while (run.routeRerolls < to) if (!rerollRoute(run, to)) throw new Stop(400, "Those cards could not be swapped");
    const rider = who?.riders[i]; if (rider) { const why = switchRinger(run, who!.save, who!.hall, rider as RingerId); if (why) throw new Stop(400, why); }
    const at = Math.floor(Number(picked[i]));
    if (!(at >= 0 && at < run.offers.length)) throw new Stop(400, "That stop was not offered");
    const cfg = pickOffer(run, at), [r] = c.replay({ configs: [cfg], inputs: [inputs[i]] });
    if (!r) throw new Stop(400, "The run does not play back");
    applyResult(run, r, inputs[i]);
  }
  if (!run.over) { if (home) rideHome(run); if (!run.over) throw new Stop(400, "The run did not finish"); }
  return run;
}
async function submit(c: Ctx, p: Player, b: any, now: number): Promise<unknown> {
  const held: { t: Ticket | null } = { t: null };
  try { return await settle(c, p, b, now, held); }
  catch (e) { if (held.t && !(e instanceof Stop)) await c.store.addTicket(held.t).catch(() => false); throw e; } // the server failed, not the player: the phone may send it again
}
async function settle(c: Ctx, p: Player, b: any, now: number, held: { t: Ticket | null }): Promise<unknown> {
  const inputs: string[] = Array.isArray(b.inputs) ? b.inputs : [], picked: number[] = Array.isArray(b.picked) ? b.picked : [];
  if (!inputs.length || inputs.length > 4 || inputs.some((s) => typeof s !== "string" || s.length > MAX_INPUT)) no(400, "Nothing to play back");
  const t = await c.store.takeTicket(String(b.ticket ?? ""));
  if (!t || t.player !== p.id) return no(400, "This ticket was used or never given");
  if (now - t.made > TICKET_MS) no(400, "This ticket is too old");
  if (t.version !== c.version) no(400, UPDATE);
  held.t = t;
  const m = await mine(c, p, now), swaps: number[] = inputs.map((_, i) => Math.max(0, Math.floor(Number(Array.isArray(b.swaps) ? b.swaps[i] : b.routeRerolls) || 0)));
  if (Math.max(...swaps) > routeSwaps(p.save, m.hall)) no(400, "Too many route swaps");
  const run = rebuild(c, t.run, picked, inputs, swaps, !!b.home, { save: p.save, hall: m.hall, riders: Array.isArray(b.riders) ? b.riders : [] });
  const score = runScore(run), played = run.played.reduce((n, z) => n + z.result.seconds, 0) * 1000;
  let honest = true;
  // a run cannot take less real time than it took to play, with room for 100% speed and slow clocks
  if (played > (now - t.made) * 1.1 + 5000) honest = false;
  if (typeof b.claim === "number" && Math.abs(b.claim - score) > 0) honest = false;
  if (!honest) { p.strikes++; if (p.strikes >= 5) p.hidden = true; await c.store.putPlayer(p); return no(400, "This run did not match when played back"); }
  const bracket = run.equal ? "all" : bracketOf(run.power); let haul = bank(p.save, run, m.hall), won: Parameters<typeof award> | null = null;
  let best = false, rank: number | null = null, prize: Prize | null = null;
  const boards = ({ daily: ["daily", "hush"], weekly: ["weekly"], night: ["night"], deep: ["deep"] } as Partial<Record<Mode, BoardId[]>>)[run.mode] ?? [];
  for (const id of boards) {
    const v = boardValue(id, run); if (v === null) continue;
    const key = id === "deep" ? "all" : run.mode === "night" ? run.key.split("|")[0] : run.key, low = !!LOWER_WINS[id], had = id === "night" ? await Promise.all(BRACKET_IDS.map(async (q) => ({ key: `night|${key}|${q}`, value: (await c.store.score(id, key, q, p.id))?.value ?? -1 }))) : [], old = id === "night" ? wonBefore(id, `night|${key}|${bracket}`, had) : isSolo(id) ? (await c.store.score(id, key, bracket, p.id))?.value ?? null : null;
    const nb = await c.store.putScore({ board: id, key, bracket, player: p.id, name: p.name, value: v, at: now, run: { start: t.run, picked, inputs, swaps, version: c.version } }, low);
    if (nb) best = true;
    if (nb && isSolo(id)) { won = [p.save, id, v, old, parFor(id, id === "night" ? `night|${key}|${bracket}` : `${id}|${key}`)]; prize = award(...won); }
    if (id !== "hush") rank = await c.store.rank(id, key, bracket, v, low);
  }
  for (let i = 0; ; i++) { // the ticket is spent, so a clash with another change must not lose the run: pay it into the newer record
    p.seen = now; try { await c.store.putPlayer(p); break; } catch (e) { if (!(e instanceof Conflict) || i > 6) throw e; }
    const n = await c.store.player(p.id); if (!n) return no(404, "That record is gone"); p = n; haul = bank(p.save, run, m.hall); if (won) prize = award(p.save, ...(won.slice(1) as [Parameters<typeof award>[1], number, number | null, { value: number }[]]));
  }
  held.t = null; // paid. From here a failure must not let it be paid again
  if (m.g && t.guild === m.g.id) await guildCredit(c, m.g.id, p, run, now).catch((e) => console.error(e));
  return { ok: true, why: "", best, rank, prize: prize ?? undefined, save: p.save, haul, hidden: p.hidden };
}
async function guildCredit(c: Ctx, id: string, p: Player, run: Run, now: number) {
  for (let i = 0; i < 8; i++) {
    const r = await c.store.guild(id); if (!r) return;
    run.played.forEach((z, k) => addProgress(r.g, p.id, z.result, k === run.played.length - 1 && run.over === "cleared" && run.stops > 1, now));
    if (run.mode === "raid" && r.g.raid?.key === run.key) raidHit(r.g, p.id, runScore(run), now);
    const [week, stop] = run.key.split("|"), war = run.mode === "war" && r.g.war?.key === week;
    if (war) warSubmit(r.g, null, p.id, Number(stop), runScore(run), now);
    try { await c.store.putGuild(r.g, r.version); } catch (e) { if (e instanceof Conflict) continue; throw e; }
    if (war && !r.g.war!.rival.bot) for (let k = 0; k < 8; k++) { // the rival sees the same score
      const o = await c.store.guild(r.g.war!.rival.id); if (!o?.g.war || o.g.war.key !== week) break;
      o.g.war.theirs[Number(stop)] = r.g.war!.ours[Number(stop)];
      try { await c.store.putGuild(o.g, o.version); break; } catch (e) { if (!(e instanceof Conflict)) throw e; }
    }
    return;
  }
}

// ------------------------------------------------------------------ boards
async function board(c: Ctx, p: Player, id: BoardId, now: number, back: 0 | 1 = 0): Promise<BoardView> {
  const def = BOARDS.find((d) => d.id === id); if (!def) return no(404, "No such board");
  const m = await mine(c, p, now);
  if (def.kind === "guild") {
    const br = m.g ? guildBracket(m.g) : bracketOf(power(p.save, m.hall));
    const val = (g: Guild) => (id === "ladder" ? g.rating : id === "raid" ? (g.raid?.tier ?? 1) * 1e9 + ((g.raid?.pool ?? 0) - (g.raid?.left ?? 0)) : g.seasonPoints);
    const all = (await c.store.guilds()).filter((g) => guildBracket(g) === br).sort((x, y) => val(y) - val(x));
    const rows: Row[] = all.map((g, i) => ({ rank: i + 1, id: g.id, name: g.name, value: val(g), show: showValue(id, val(g)), you: g.id === m.g?.id, par: false, bot: g.practice, replay: false, banner: g.banner }));
    return { board: id, key: br, bracket: br, rows: rows.slice(0, 100), you: rows.find((r) => r.you) ?? null, total: rows.length, left: null, note: "" };
  }
  const low = !!LOWER_WINS[id], br = def.kind === "equal" ? "all" : bracketOf(power(p.save, m.hall));
  const key = id === "daily" || id === "hush" ? dayKey(now - back * 864e5) : id === "deep" ? "all" : weekKey(now - back * 7 * 864e5), closed = back === 1 || id === "deep";
  const row = (s: { player: string; name: string; value: number }, rank: number): Row => ({ rank, id: s.player, name: s.name, value: s.value, show: showValue(id, s.value), you: s.player === p.id, par: false, bot: false, replay: closed || s.player === p.id });
  const top = await c.store.scores(id, key, br, low, 100), own = await c.store.score(id, key, br, p.id), rows = top.map((s, i) => row(s, i + 1));
  let you: Row | null = rows.find((r) => r.you) ?? null;
  if (own && !you) {
    const rank = await c.store.rank(id, key, br, own.value, low); you = row(own, rank);
    const from = Math.max(100, rank - 6); (await c.store.scores(id, key, br, low, 11, from)).forEach((s, i) => rows.push(row(s, from + i + 1)));
  }
  const max = id === "daily" || id === "hush" ? 1 : id === "weekly" ? 3 : null, used = max === null || back ? 0 : await c.store.tries(p.id, id === "weekly" ? `weekly|${key}` : `daily|${key}`);
  return { board: id, key: `${key}~${br}`, bracket: def.kind === "equal" ? null : (br as any), rows, you, total: await c.store.countScores(id, key, br), left: max === null || back ? null : Math.max(0, max - used), note: "" };
}
/** /replay/daily~2026-12-27~all~p123 once the board has closed. Your own runs are always open. */
async function replayOf(c: Ctx, p: Player, ref: string, now: number): Promise<unknown> {
  const [b, key, br, who] = decodeURIComponent(ref).split("~"), open = key === dayKey(now) || key === weekKey(now);
  if (open && who !== p.id) no(403, "Replays open when the board closes");
  const s = await c.store.score(b, key, br, who); if (!s?.run) return no(404, "No replay kept");
  if (s.run.version !== c.version) no(404, "That run was played on an older version");
  return { name: s.name, value: s.value, ...s.run };
}

// ------------------------------------------------------------------ guilds
async function guildAct(c: Ctx, p: Player, a: GuildAct, now: number): Promise<unknown> {
  if ((await c.store.hit(`guild|${p.id}`, 60, now)) > 40) no(429, "Slow down for a minute");
  const m = await mine(c, p, now), week = weekKey(now), pw = power(p.save, m.hall);
  if (a.a === "create") {
    if (m.g) no(400, "Leave your guild first");
    if (p.save.lineOpen < 3) no(400, "Guilds open at line 3");
    const n = checkName(String(a.name ?? ""), 20); if (!n.ok) no(400, n.why);
    if (await c.store.guildNameTaken(n.name)) no(400, "That name is taken");
    const g = newGuild("g" + randomBytes(8).toString("hex"), n.name, { id: p.id, name: p.name, power: pw, joined: now, seen: now, bot: false }, now, week);
    g.code = makeCode(randomBytes(8)); p.guild = g.id; await c.store.putPlayer(p); await c.store.addGuild(g); return { ok: true };
  }
  if (a.a === "join") {
    if (m.g) no(400, "Leave your guild first");
    const r = await c.store.guild(String(a.id)); if (!r) return no(404, "That guild is gone");
    if (r.g.members.some((q) => q.id === p.id)) { p.guild = r.g.id; await c.store.putPlayer(p); return { ok: true, note: "" }; } // an earlier try got only half way
    const why = join(r.g, { id: p.id, name: p.name, power: pw, line: p.save.lineOpen }, now);
    if (why && why !== "Request sent") no(400, why);
    await c.store.putGuild(r.g, r.version);
    if (!why) { p.guild = r.g.id; await c.store.putPlayer(p); }
    return { ok: true, note: why };
  }
  if (a.a === "code") {
    if (m.g) no(400, "Leave your guild first");
    if ((await c.store.hit(`code|${p.id}`, 3600, now)) > 20) no(429, "Too many codes tried. Wait an hour");
    const code = readCode(String(a.code ?? "")), r = code.length === 8 ? await c.store.guildByCode(code) : null; if (!r) return no(404, "No guild has that code");
    if (r.g.members.some((q) => q.id === p.id)) { p.guild = r.g.id; await c.store.putPlayer(p); return { ok: true }; }
    const why = join(r.g, { id: p.id, name: p.name, power: pw, line: p.save.lineOpen }, now, true); if (why) no(400, why);
    await c.store.putGuild(r.g, r.version); p.guild = r.g.id; await c.store.putPlayer(p); return { ok: true };
  }
  const g = m.g; if (!g) return no(400, "You are not in a guild");
  if (a.a === "claim") {
    const o = claim(g, p.id); if (!o) return no(400, "Nothing to collect");
    await c.store.putGuild(g, m.v); collect(p.save, o); // the guild's record goes first, so a prize is never paid twice
    for (let i = 0; ; i++) try { await c.store.putPlayer(p); break; } catch (e) { if (!(e instanceof Conflict) || i > 6) throw e; p = (await c.store.player(p.id))!; collect(p.save, o); }
    return { ok: true, marks: p.save.marks, cosmetics: p.save.cosmetics };
  }
  const me = g.members.find((q) => q.id === p.id); let why = "", marks: number | undefined;
  switch (a.a) {
    case "leave": { const o = claim(g, p.id); if (o) { collect(p.save, o); marks = p.save.marks; } } why = leave(g, p.id, now); p.guild = null; if (!g.members.length) { await c.store.putPlayer(p); await c.store.deleteGuild(g.id); return { ok: true, marks }; } break;
    case "donate": {
      const d = donate(g, p.id, Math.floor(Number(a.marks)), p.save.marks, now); if (d.why) no(400, d.why);
      p.save.marks -= d.gave; await c.store.putPlayer(p); // taken once, then given until the guild's record accepts it
      let at = { g, version: m.v };
      for (let i = 0; ; i++) try { await c.store.putGuild(at.g, at.version); break; } catch (e) { if (!(e instanceof Conflict) || i > 12) throw e; const n = await c.store.guild(g.id); if (!n) break; at = n; donate(at.g, p.id, d.gave, d.gave, now); }
      return { ok: true, marks: p.save.marks };
    }
    case "vote": why = vote(g, p.id, a.room); break;
    case "upgrade": why = a.room in g.rooms ? upgradeRoom(g, p.id, a.room, now) : "No such room"; break;
    case "signal": if (!SIGNALS[a.s]) no(400, "No such signal"); g.signals.unshift({ member: p.id, name: p.name, s: a.s, at: now }); g.signals.length = Math.min(20, g.signals.length); break;
    case "target": if (!canDo(me, "target")) no(403, "Only the Keeper and Wardens can do that"); if (g.war) g.war.target = a.stop === null ? null : Math.max(0, Math.min(8, Math.floor(a.stop))); break;
    case "role": why = ["keeper", "warden", "ringer"].includes(a.role) ? setRole(g, p.id, a.id, a.role, now) : "No such role"; break;
    case "rename": { if (!canDo(me, "rename")) no(403, "Only the Keeper can do that"); const n = checkName(String(a.name), 20); if (!n.ok) no(400, n.why); if (await c.store.guildNameTaken(n.name)) no(400, "That name is taken"); g.name = n.name; break; }
    case "settings": why = setSettings(g, p.id, a); break;
    case "newCode": if (!canDo(me, "invite")) no(403, "Only the Keeper and Wardens can do that"); g.code = makeCode(randomBytes(8)); break;
    case "decline": why = decline(g, p.id, String(a.id)); break;
    case "accept": {
      why = accept(g, p.id, a.id, now); if (why) break;
      const n = await c.store.player(a.id);
      if (!n || (n.guild !== g.id && (await memberSomewhere(c, n)))) { g.members = g.members.filter((q) => q.id !== a.id); g.log.shift(); await c.store.putGuild(g, m.v); no(400, "They joined another guild"); }
      n!.guild = g.id; await c.store.putPlayer(n!); break;
    }
    case "remove": { const o = g.owed?.[a.id]; why = remove(g, p.id, a.id, now); if (!why) { const n = await c.store.player(a.id); if (n?.guild === g.id) { n.guild = null; if (o) { collect(n.save, o); delete g.owed![a.id]; } await c.store.putPlayer(n); } } break; }
    default: no(400, "No such call");
  }
  if (why) no(400, why);
  await c.store.putGuild(g, m.v);
  if (a.a === "leave") await c.store.putPlayer(p);
  return { ok: true, marks };
}

// ------------------------------------------------------------------ the weekly turn. Safe to run more than once.
export async function turn(c: Ctx): Promise<{ week: string; turned: number; paired: number; season: number | null }> {
  const now = c.now(), week = weekKey(now), day = weekday(now); let turned = 0, paired = 0, closed: number | null = null;
  for (const { id, week: w } of await c.store.guilds()) if (w !== week) {
    const r = await c.store.guild(id); if (!r) continue;
    if (r.g.war?.rival.bot && !r.g.war.closed) botWarScores(practiceRival(r.g, r.g.war.rival.id, now), r.g.war, "theirs", 1);
    turnWeek(r.g, week, now); await c.store.putGuild(r.g, r.version); turned++;
  }
  const season = seasonAt(now).n, stored = await c.store.meta("season"), was = Number(stored ?? season);
  if (stored === null) await c.store.setMeta("season", String(season));
  if (season > was) {
    // the order is written down first, so a job that stops halfway can be run again and give the same places
    let places = JSON.parse((await c.store.meta(`places.${was}`)) ?? "null") as Record<string, [BracketId, number]> | null;
    if (!places) { places = {}; for (const [b, l] of Object.entries(seasonOrder(await c.store.guilds()))) l.forEach((g, i) => { places![g.id] = [b as BracketId, i + 1]; }); await c.store.setMeta(`places.${was}`, JSON.stringify(places)); }
    for (const { id } of await c.store.guilds()) for (let i = 0; i < 6; i++) {
      const r = await c.store.guild(id); if (!r) break; const [b, at] = places[id] ?? [guildBracket(r.g), 0];
      endSeason(r.g, was, b, at, season);
      try { await c.store.putGuild(r.g, r.version); break; } catch (e) { if (!(e instanceof Conflict)) throw e; }
    }
    await c.store.setMeta("season", String(season)); closed = was;
  }
  if (day >= 3 && (await c.store.meta("war")) !== week) {
    const all = await c.store.guilds(), last = JSON.parse((await c.store.meta("rivals")) ?? "{}"), next: Record<string, string> = {};
    for (const [a, b] of pairGuilds(all.filter((g) => !g.war), last)) {
      const ra = await c.store.guild(a.id); if (!ra) continue;
      if (b) { const rb = await c.store.guild(b.id); if (!rb) continue; startWar(ra.g, rb.g, week); await c.store.putGuild(rb.g, rb.version); next[a.id] = b.id; next[b.id] = a.id; }
      else startWar(ra.g, practiceGuild(1 + (hashStr(week + a.id) % 5), guildPower(ra.g), now, week, Math.max(6, ra.g.members.length)), week);
      await c.store.putGuild(ra.g, ra.version); paired++;
    }
    await c.store.setMeta("war", week); await c.store.setMeta("rivals", JSON.stringify(next));
  }
  return { week, turned, paired, season: closed };
}
export { BRACKET_IDS };
export type { Save };
