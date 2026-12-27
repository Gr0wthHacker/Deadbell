/** Guilds: members, the shared hall, weekly goals, Bell War, the raid and the season ladder.
 *  Pure functions over plain data, so the phone (practice guilds) and the server (real ones) run the same rules. */
import type { ZoneResult } from "./contract";
import type { ZoneSpec } from "./gen/zone";
import { ipow } from "./dmath";
import type { HallBonus } from "./meta";
import { NO_HALL } from "./meta";
import { Rng, hashStr } from "./rng";
import { emptyMemory, pickZone, remember } from "./route";

export const GUILD_MAX = 30, ROOM_MAX = 20, WEEKLY_MARKS = 300, GUILD_LINE = 3, WAR_TRIES = 3, RAID_TRIES = 2, CATCH_UP_LEVELS = 40, SEASON_WEEKS = 6;

// ------------------------------------------------------------------ brackets
export type BracketId = "tin" | "copper" | "iron" | "bronze" | "silver" | "gold";
/** top: the most Power that counts. level: the zone level used in contests. */
export const BRACKETS: Record<BracketId, { name: string; from: number; top: number; level: number }> = {
  tin: { name: "Tin", from: 0, top: 2000, level: 5 },
  copper: { name: "Copper", from: 2000, top: 3500, level: 13 },
  iron: { name: "Iron", from: 3500, top: 5500, level: 19 },
  bronze: { name: "Bronze", from: 5500, top: 8000, level: 24 },
  silver: { name: "Silver", from: 8000, top: 11000, level: 28 },
  gold: { name: "Gold", from: 11000, top: 15000, level: 32 },
};
export const BRACKET_IDS = Object.keys(BRACKETS) as BracketId[];
export function bracketOf(power: number): BracketId {
  let b: BracketId = "tin";
  for (const id of BRACKET_IDS) if (power >= BRACKETS[id].from) b = id;
  return b;
}

// ------------------------------------------------------------------ rooms
export type RoomId = "armory" | "infirmary" | "belltower" | "foundry" | "library" | "kitchen" | "maproom" | "trophies";
export const ROOMS: { id: RoomId; name: string; does: string; /** what a level gives. Fractions are fine: new members get a share. */ at: (lv: number) => string; /** what one more level adds */ step: string }[] = [
  { id: "armory", name: "Armory", does: "More damage for every member", at: (l) => `${pct(l * 1.2)} more damage`, step: "1.2% more damage" },
  { id: "infirmary", name: "Infirmary", does: "More health for every member", at: (l) => `${pct(l * 1.2)} more health`, step: "1.2% more health" },
  { id: "belltower", name: "Bell Tower", does: "Longer bells, sooner back", at: (l) => `Bells ring ${pct(l * 0.75)} longer, recharge ${pct(l * 0.5)} faster`, step: "0.75% longer bells, 0.5% faster recharge" },
  { id: "foundry", name: "Foundry", does: "Cheaper gear upgrades", at: (l) => `Gear upgrades cost ${pct(l)} less`, step: "1% off gear upgrades" },
  { id: "library", name: "Library", does: "More experience", at: (l) => `${pct(l)} more experience`, step: "1% more experience" },
  { id: "kitchen", name: "Kitchen", does: "Better healing, more materials", at: (l) => `${pct(l)} more healing, ${pct(l * 0.5)} more materials`, step: "1% more healing, 0.5% more materials" },
  { id: "maproom", name: "Map Room", does: "Rerolls for route cards", at: (l) => `${Math.floor(l / 5)} route ${Math.floor(l / 5) === 1 ? "reroll" : "rerolls"} a run`, step: "One route reroll every 5 levels" },
  { id: "trophies", name: "Trophy Hall", does: "Stronger hazards, and the guild's history", at: (l) => `Hazards hit ${pct(l * 0.75)} harder`, step: "Hazards hit 0.75% harder" },
];
const pct = (n: number) => `${Math.round(n * 100) / 100}%`;
export const ROOM_IDS = ROOMS.map((r) => r.id);
/** What a room gives one member right now. share is their tenure. Route rerolls are never shared out. */
export function roomGives(id: RoomId, lv: number, share: number): string {
  const d = ROOMS.find((r) => r.id === id)!, l = id === "maproom" ? lv : lv * share;
  return l > 0 && !(id === "maproom" && lv < 5) ? d.at(l) : "";
}
/** What the next level adds, in full. */
export function roomNext(id: RoomId, lv: number): string {
  if (id !== "maproom") return ROOMS.find((r) => r.id === id)!.step;
  const left = 5 - (lv % 5);
  return left === 1 ? "One more route reroll" : `${left} levels to the next route reroll`;
}
export function roomCost(toLv: number): number { return 60 * toLv; }
export function hallLevel(g: Guild): number { return ROOM_IDS.reduce((n, r) => n + g.rooms[r], 0); }
/** Full bonuses after three days, so joining for one evening is not worth it. */
export function tenure(joined: number, now: number): number { return Math.min(1, 0.25 + (0.75 * Math.max(0, now - joined)) / (3 * 864e5)); }
export function hallBonus(g: Guild | null, member: Member | null, now: number): HallBonus {
  if (!g || !member) return NO_HALL;
  const t = tenure(member.joined, now), r = g.rooms;
  return { dmg: 0.012 * r.armory * t, hp: 0.012 * r.infirmary * t, bellTime: 0.0075 * r.belltower * t, bellCd: 0.005 * r.belltower * t, discount: 0.01 * r.foundry * t, xp: 0.01 * r.library * t, heal: 0.01 * r.kitchen * t, loot: 0.005 * r.kitchen * t, hazard: 0.0075 * r.trophies * t, rerolls: Math.floor(r.maproom / 5) };
}

// ------------------------------------------------------------------ data
export type Role = "keeper" | "warden" | "ringer";
export interface Member { id: string; name: string; role: Role; power: number; joined: number; seen: number; marksWeek: number; marksTotal: number; bot: boolean; weeks: number; title?: string }
export interface Banner { shape: number; ink: number; ground: number; mark: number }
export type GoalKind = "stops" | "chorus" | "hazard" | "rescued" | "jobs";
export interface Goal { k: GoalKind; text: string; goal: number; n: number; paid: boolean }
export interface WarScore { member: string; name: string; score: number; at: number }
export interface War { key: string; bracket: BracketId; pair: string; rival: { id: string; name: string; banner: Banner; bot: boolean; rating: number }; ours: WarScore[][]; theirs: WarScore[][]; tries: Record<string, number>; target: number | null; closed: boolean }
export interface Raid { key: string; tier: number; pool: number; left: number; hits: { member: string; name: string; score: number }[]; tries: Record<string, number>; broken: boolean; paid?: string[] }
/** Prizes a member has won with the guild and not collected yet. */
export interface Owed { marks: number; titles: string[]; why: string[] }
export type Door = "open" | "request" | "closed"
export interface Guild {
  /** marks Power on the scale where a new player has 1,000. Older guilds have no mark */ ps?: 10;
  id: string; name: string; banner: Banner; join: Door; minPower: number; practice: boolean; made: number;
  members: Member[]; requests: { id: string; name: string; power: number }[];
  rooms: Record<RoomId, number>; fund: number; votes: Record<string, RoomId>;
  rating: number; season: number; seasonPoints: number; week: string; goals: Goal[]; war: War | null; raid: Raid | null; raidTier: number;
  trophies: { season: number; bracket: BracketId; place: number }[]; signals: { member: string; name: string; s: number; at: number }[];
  log: { at: number; text: string }[];
  /** place in MOTTOS */ motto?: number; /** invite code. The server shows it to the Keeper and Wardens only. */ code?: string; owed?: Record<string, Owed>;
}
export const SIGNALS = ["Hello all", "Good run", "Thank you", "Hold this stop", "Take this stop", "Raid is up", "Raid is nearly down", "Save your attempts", "Use your attempts", "Vote Armory", "Vote Infirmary", "Marks to the hall please", "One more goal to go", "We are ahead", "We are behind", "Loud run tonight", "Quiet run tonight", "New here", "Away this week", "Back again", "Well rung", "So close", "Great peal", "Good night"];
/** Guild mottos come from this list, so none of them needs checking. */
export const MOTTOS = ["Ring once, move twice", "Quiet feet, loud bells", "Nobody rides alone", "Last tram, every night", "Lead them away", "We hold the line", "Slow is safe", "Bells before bullets", "Leave the lights on", "Everyone gets home", "One more stop", "Old bells, new ropes", "Small guild, big noise", "Here most evenings", "Weekend riders", "New riders welcome"];
export const BANNER_PARTS: Record<keyof Banner, number> = { shape: 6, ink: 6, ground: 6, mark: 8 };
export function canDo(m: Member | undefined, what: "invite" | "remove" | "upgrade" | "target" | "rename" | "settings" | "role" | "vote" | "donate"): boolean {
  if (!m) return false;
  if (m.role === "keeper") return true;
  if (m.role === "warden") return what !== "rename" && what !== "settings" && what !== "role";
  return what === "vote" || what === "donate";
}
export function newGuild(id: string, name: string, founder: Omit<Member, "role" | "marksWeek" | "marksTotal" | "weeks">, now: number, week: string, practice = false): Guild {
  const h = hashStr(id);
  const g: Guild = {
    ps: 10, id, name, banner: { shape: h % 6, ink: (h >>> 4) % 6, ground: (h >>> 8) % 6, mark: (h >>> 12) % 8 }, join: "open", minPower: 0, practice, made: now,
    members: [{ ...founder, role: "keeper", marksWeek: 0, marksTotal: 0, weeks: 0 }], requests: [],
    rooms: { armory: 0, infirmary: 0, belltower: 0, foundry: 0, library: 0, kitchen: 0, maproom: 0, trophies: 0 }, fund: 0, votes: {},
    rating: 1000, season: seasonAt(now).n, seasonPoints: 0, week, goals: [], war: null, raid: null, raidTier: 1, trophies: [], signals: [], log: [],
  };
  startWeek(g, week, now);
  return g;
}
/** Guilds stored before Power was ten times larger: lifts their Power numbers once, in place. */
export function liftGuild<T extends Guild | null | undefined>(g: T): T {
  if (g && g.ps !== 10) { for (const m of g.members) m.power *= 10; for (const r of g.requests ?? []) r.power *= 10; g.minPower *= 10; g.ps = 10; }
  return g;
}
const mem = (g: Guild, id: string) => g.members.find((m) => m.id === id);
const say = (g: Guild, at: number, text: string) => { g.log.unshift({ at, text }); g.log.length = Math.min(30, g.log.length); };

// ------------------------------------------------------------------ membership. Each returns "" or why not.
export function join(g: Guild, p: { id: string; name: string; power: number; line: number; bot?: boolean }, now: number, invited = false): string {
  if (p.line < GUILD_LINE) return `Guilds open at line ${GUILD_LINE}`;
  if (mem(g, p.id)) return "Already a member";
  if (g.members.length >= GUILD_MAX) return "This guild is full";
  if (!invited) { // a code skips the door and the Power limit
    if (p.power < g.minPower) return `Needs ${g.minPower.toLocaleString("en-US")} Power`;
    if (g.join === "closed") return "This guild is closed. Ask a member for a code";
    if (g.join === "request") {
      if (!g.requests.some((r) => r.id === p.id)) { if (g.requests.length >= 30) return "Too many people are waiting. Try later"; g.requests.push({ id: p.id, name: p.name, power: p.power }); }
      return "Request sent";
    }
  }
  add(g, p, now);
  return "";
}
function add(g: Guild, p: { id: string; name: string; power: number; bot?: boolean }, now: number) {
  g.requests = g.requests.filter((q) => q.id !== p.id);
  g.members.push({ id: p.id, name: p.name, power: p.power, role: "ringer", joined: now, seen: now, marksWeek: 0, marksTotal: 0, bot: !!p.bot, weeks: 0 });
  say(g, now, `${p.name} joined`);
}
export function accept(g: Guild, by: string, id: string, now: number): string {
  if (!canDo(mem(g, by), "invite")) return "Only the Keeper and Wardens can do that";
  const r = g.requests.find((q) => q.id === id);
  if (!r) return "That request is gone";
  if (g.members.length >= GUILD_MAX) return "The guild is full";
  add(g, { ...r, bot: r.id.startsWith("bot-") }, now);
  return "";
}
export function decline(g: Guild, by: string, id: string): string {
  if (!canDo(mem(g, by), "invite")) return "Only the Keeper and Wardens can do that";
  if (!g.requests.some((q) => q.id === id)) return "That request is gone";
  g.requests = g.requests.filter((q) => q.id !== id);
  return "";
}
export interface GuildPatch { join?: Door; minPower?: number; motto?: number; banner?: Banner }
/** Changes the door, the Power limit, the motto or the banner. Leaves out what is not in the patch. */
export function setSettings(g: Guild, by: string, p: GuildPatch): string {
  if (!canDo(mem(g, by), "settings")) return "Only the Keeper can do that";
  const whole = (v: unknown, below: number) => typeof v === "number" && Number.isInteger(v) && v >= 0 && v < below;
  if (p.join !== undefined && !["open", "request", "closed"].includes(p.join)) return "Pick who can join";
  if (p.minPower !== undefined && !whole(p.minPower, 50001)) return "Pick a Power limit from 0 to 50,000";
  if (p.motto !== undefined && p.motto !== -1 && !whole(p.motto, MOTTOS.length)) return "Pick a motto from the list";
  const b = p.banner;
  if (b !== undefined && !(b && (Object.keys(BANNER_PARTS) as (keyof Banner)[]).every((k) => whole(b[k], BANNER_PARTS[k])))) return "That banner can't be drawn";
  if (p.join !== undefined) g.join = p.join;
  if (p.minPower !== undefined) g.minPower = p.minPower;
  if (p.motto !== undefined) g.motto = p.motto;
  if (b) g.banner = { shape: b.shape, ink: b.ink, ground: b.ground, mark: b.mark };
  return "";
}
const CODE = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";
/** Eight letters and numbers without look-alikes. The caller brings the random bytes. */
export function makeCode(bytes: ArrayLike<number>): string { return Array.from({ length: 8 }, (_, i) => CODE[bytes[i] % CODE.length]).join(""); }
export function readCode(raw: string): string { return raw.toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 8); }
export function leave(g: Guild, id: string, now: number): string {
  const m = mem(g, id);
  if (!m) return "Not a member";
  g.members = g.members.filter((x) => x !== m); delete g.votes[id];
  if (m.role === "keeper" && g.members.length) passKeeper(g, now);
  say(g, now, `${m.name} left`);
  return "";
}
export function remove(g: Guild, by: string, id: string, now: number): string {
  const a = mem(g, by), b = mem(g, id);
  if (!canDo(a, "remove")) return "Only the Keeper and Wardens can do that";
  if (!b || b.role === "keeper" || (b.role === "warden" && a!.role !== "keeper")) return "You can't remove that member";
  g.members = g.members.filter((x) => x !== b); delete g.votes[id]; say(g, now, `${b.name} was removed`);
  return "";
}
export function setRole(g: Guild, by: string, id: string, role: Role, now: number): string {
  const a = mem(g, by), b = mem(g, id);
  if (!canDo(a, "role")) return "Only the Keeper can do that";
  if (!b || b === a) return "Pick another member";
  if (role === "keeper" && b.bot) return "A practice player can't run your guild";
  if (b.role === role) return "";
  if (role === "keeper") a!.role = "warden";
  b.role = role; say(g, now, `${b.name} is now ${role === "keeper" ? "Keeper" : role === "warden" ? "a Warden" : "a Ringer"}`);
  return "";
}
function passKeeper(g: Guild, now: number) {
  const order = (m: Member) => (m.role === "warden" ? 1e15 : 0) + m.seen + m.marksTotal;
  const next = [...g.members].sort((a, b) => order(b) - order(a))[0];
  next.role = "keeper"; say(g, now, `${next.name} is now Keeper`);
}
/** A Keeper away for 21 days hands over on their own. */
export function checkKeeper(g: Guild, now: number): boolean {
  const k = g.members.find((m) => m.role === "keeper");
  if (!k || now - k.seen < 21 * 864e5 || g.members.length < 2 || g.members.every((m) => m === k || now - m.seen > 21 * 864e5)) return false;
  k.role = "warden";
  const others = g.members.filter((m) => m !== k); const best = others.sort((a, b) => (b.role === "warden" ? 1 : 0) - (a.role === "warden" ? 1 : 0) || b.seen - a.seen)[0];
  best.role = "keeper"; say(g, now, `${best.name} is now Keeper`);
  return true;
}

// ------------------------------------------------------------------ hall
export function donate(g: Guild, id: string, marks: number, have: number, now: number): { why: string; gave: number; worth: number } {
  const m = mem(g, id);
  if (!m) return { why: "Not a member", gave: 0, worth: 0 };
  const gave = Math.min(Math.floor(marks), have, WEEKLY_MARKS - m.marksWeek);
  if (!(gave > 0)) return { why: m.marksWeek >= WEEKLY_MARKS ? "You have given the most for this week" : "No marks to give", gave: 0, worth: 0 };
  const worth = gave * (hallLevel(g) < CATCH_UP_LEVELS ? 2 : 1);
  m.marksWeek += gave; m.marksTotal += gave; m.seen = now; g.fund += worth;
  return { why: "", gave, worth };
}
export function vote(g: Guild, id: string, room: RoomId): string {
  if (!canDo(mem(g, id), "vote") || !ROOM_IDS.includes(room)) return "Not a member";
  g.votes[id] = room;
  return "";
}
export function voteTally(g: Guild): Record<RoomId, number> {
  const t = Object.fromEntries(ROOM_IDS.map((r) => [r, 0])) as Record<RoomId, number>;
  for (const r of Object.values(g.votes)) t[r]++;
  return t;
}
export function upgradeRoom(g: Guild, by: string, room: RoomId, now: number): string {
  if (!canDo(mem(g, by), "upgrade")) return "Only the Keeper and Wardens can do that";
  const to = g.rooms[room] + 1;
  if (!(to <= ROOM_MAX)) return "This room is complete";
  if (g.fund < roomCost(to)) return `Needs ${roomCost(to) - g.fund} more marks`;
  g.fund -= roomCost(to); g.rooms[room] = to; g.votes = {};
  say(g, now, `${ROOMS.find((r) => r.id === room)!.name} reached level ${to}`);
  return "";
}

// ------------------------------------------------------------------ prizes from the guild's contests. Marks and titles, never strength.
export const WAR_PAY = { win: 60, draw: 40, loss: 25 }, RAID_PAY = 50, SEASON_PAY = [200, 150, 120, 60];
export function owe(g: Guild, id: string, marks: number, why: string, title?: string): void {
  const m = mem(g, id);
  if (!m || m.bot) return;
  const o = ((g.owed ??= {})[id] ??= { marks: 0, titles: [], why: [] });
  o.marks += marks; o.why.push(why); if (title && !o.titles.includes(title)) o.titles.push(title);
}
/** Hands over what a member has won. Null when there is nothing. */
export function claim(g: Guild, id: string): Owed | null {
  const o = g.owed?.[id];
  if (!o) return null;
  delete g.owed![id];
  return o;
}
// ------------------------------------------------------------------ seasons follow the calendar: six weeks each, from Monday 28 December 2026
const SEASON_ONE = Date.UTC(2026, 11, 28);
export function seasonAt(now: number): { n: number; week: number; ends: number } {
  const len = SEASON_WEEKS * 7 * 864e5, i = Math.max(0, Math.floor((now - SEASON_ONE) / len));
  return { n: i + 1, week: Math.max(0, Math.floor((now - SEASON_ONE - i * len) / (7 * 864e5))), ends: SEASON_ONE + (i + 1) * len };
}

// ------------------------------------------------------------------ week
/** Average Power of the 15 strongest active members. */
export function guildPower(g: Guild): number {
  const p = g.members.map((m) => m.power).sort((a, b) => b - a).slice(0, 15);
  return p.length ? Math.round(p.reduce((a, b) => a + b, 0) / p.length) : 0;
}
export const guildBracket = (g: Guild) => bracketOf(guildPower(g));
const GOALS: { k: GoalKind; text: (n: string) => string; each: number }[] = [
  { k: "stops", text: (n) => `Clear ${n} stops`, each: 14 },
  { k: "chorus", text: (n) => `Score ${n} Choruses or better`, each: 3 },
  { k: "hazard", text: (n) => `Drop ${n} Hushed with hazards`, each: 700 },
  { k: "rescued", text: (n) => `Bring ${n} survivors home`, each: 4 },
  { k: "jobs", text: (n) => `Finish ${n} lines or board runs`, each: 4 },
];
export function startWeek(g: Guild, week: string, now: number): void {
  g.week = week;
  const active = Math.max(3, g.members.filter((m) => now - m.seen < 10 * 864e5).length);
  g.goals = GOALS.map((d) => { const goal = Math.max(1, Math.round((d.each * active) / 5) * 5); return { k: d.k, text: d.text(goal.toLocaleString("en-US")), goal, n: 0, paid: false }; });
  for (const m of g.members) m.marksWeek = 0;
  g.raid = { key: week, tier: g.raidTier, pool: raidPool(g.raidTier, active), left: raidPool(g.raidTier, active), hits: [], tries: {}, broken: false };
}
/** Counts one finished zone toward the guild's goals. Returns goals that were just completed. */
export function addProgress(g: Guild, id: string, r: ZoneResult, runDone: boolean, now: number): Goal[] {
  const m = mem(g, id);
  if (!m) return [];
  m.seen = now;
  const inc: Record<GoalKind, number> = { stops: r.cleared ? 1 : 0, chorus: r.bestPeal >= 25 ? 1 : 0, hazard: r.hazardKills, rescued: r.cleared ? r.rescued : 0, jobs: runDone ? 1 : 0 };
  const done: Goal[] = [];
  for (const q of g.goals) {
    q.n = Math.min(q.goal, q.n + inc[q.k]);
    if (q.n >= q.goal && !q.paid) { q.paid = true; g.fund += 120; g.seasonPoints += 15; done.push(q); say(g, now, `Goal done: ${q.text}`); }
  }
  return done;
}

// ------------------------------------------------------------------ Bell War
export interface WarStop { i: number; points: 1 | 2 | 3; spec: ZoneSpec; x: number; y: number }
const WAR_POINTS: (1 | 2 | 3)[] = [1, 2, 1, 2, 3, 2, 1, 2, 1];
/** Nine shared stops for one pairing. Both guilds get exactly these. */
export function warStops(week: string, pair: string, bracket: BracketId): WarStop[] {
  const g = new Rng(hashStr(`war|${week}|${pair}`), "stops"), m = emptyMemory(), out: WarStop[] = [];
  for (let i = 0; i < 9; i++) {
    const spec = pickZone(g, m, BRACKETS[bracket].level, []);
    remember(m, spec);
    out.push({ i, points: WAR_POINTS[i], spec, x: (i % 3) + g.range(-0.18, 0.18), y: Math.floor(i / 3) + g.range(-0.18, 0.18) });
  }
  return out;
}
export function startWar(g: Guild, rival: Guild, week: string): void {
  const pair = [g.id, rival.id].sort().join("|"), bracket = BRACKET_IDS[Math.min(BRACKET_IDS.indexOf(guildBracket(g)), BRACKET_IDS.indexOf(guildBracket(rival)))];
  const mk = (them: Guild): War => ({ key: week, bracket, pair, rival: { id: them.id, name: them.name, banner: them.banner, bot: them.practice, rating: them.rating }, ours: Array.from({ length: 9 }, () => []), theirs: Array.from({ length: 9 }, () => []), tries: {}, target: null, closed: false });
  g.war = mk(rival); rival.war = mk(g);
}
/** Neighbours by rating inside each bracket. Guilds left over get a practice rival. */
export function pairGuilds(gs: Guild[], lastRival: Record<string, string> = {}): [Guild, Guild | null][] {
  const out: [Guild, Guild | null][] = [];
  for (const b of BRACKET_IDS) {
    const pool = gs.filter((g) => guildBracket(g) === b && g.members.length >= 3).sort((x, y) => y.rating - x.rating || (x.id < y.id ? -1 : 1));
    while (pool.length > 1) {
      const a = pool.shift()!; let j = 0;
      if (lastRival[a.id] === pool[0].id && pool.length > 1) j = 1; // avoid meeting twice in a row
      out.push([a, pool.splice(j, 1)[0]]);
    }
    if (pool.length) out.push([pool[0], null]);
  }
  return out;
}
export function takeWarTry(g: Guild, id: string): string {
  if (!g.war || g.war.closed) return "No Bell War is open";
  if (!mem(g, id)) return "Not a member";
  if ((g.war.tries[id] ?? 0) >= WAR_TRIES) return "You have used your three attempts";
  g.war.tries[id] = (g.war.tries[id] ?? 0) + 1;
  return "";
}
export function warSubmit(g: Guild, rival: Guild | null, id: string, stop: number, score: number, now: number): string {
  const m = mem(g, id);
  if (!g.war || g.war.closed || !m) return "No Bell War is open";
  if (!(stop >= 0 && stop < 9)) return "No such stop";
  const put = (list: WarScore[]) => {
    const old = list.find((s) => s.member === id);
    if (old) { if (score > old.score) { old.score = score; old.at = now; } } else list.push({ member: id, name: m.name, score, at: now });
    list.sort((a, b) => b.score - a.score || a.at - b.at);
  };
  put(g.war.ours[stop]);
  if (rival?.war && rival.war.key === g.war.key) put(rival.war.theirs[stop]);
  return "";
}
export const stopTotal = (l: WarScore[]) => l.slice(0, 3).reduce((n, s) => n + s.score, 0);
export function warTally(w: War): { ours: number; theirs: number; held: ("ours" | "theirs" | null)[] } {
  let a = 0, b = 0;
  const held = w.ours.map((o, i) => {
    const x = stopTotal(o), y = stopTotal(w.theirs[i]);
    if (x === y) return null; // empty or tied stops belong to nobody
    if (x > y) { a += WAR_POINTS[i]; return "ours" as const; }
    b += WAR_POINTS[i]; return "theirs" as const;
  });
  return { ours: a, theirs: b, held };
}
/** Rating change for the winner side: 32 points at even odds. Table keeps it exact on every device. */
const ODDS = [0.5, 0.57, 0.64, 0.7, 0.76, 0.81, 0.85, 0.88, 0.91, 0.93, 0.95];
export function ratingChange(mine: number, theirs: number, result: 0 | 0.5 | 1): number {
  const d = mine - theirs, i = Math.min(10, Math.floor(Math.abs(d) / 50)), e = d >= 0 ? ODDS[i] : 1 - ODDS[i];
  return Math.round(32 * (result - e));
}
export function closeWar(g: Guild, now: number): { result: 0 | 0.5 | 1; change: number } | null {
  const w = g.war;
  if (!w || w.closed) return null;
  w.closed = true;
  const t = warTally(w), result = t.ours > t.theirs ? 1 : t.ours < t.theirs ? 0 : 0.5;
  const change = w.rival.bot && !g.practice ? 0 : ratingChange(g.rating, w.rival.rating, result);
  g.rating += change; g.seasonPoints += result === 1 ? 100 : result === 0.5 ? 60 : 30; g.fund += result === 1 ? 300 : 150;
  for (const id of Object.keys(w.tries)) owe(g, id, result === 1 ? WAR_PAY.win : result ? WAR_PAY.draw : WAR_PAY.loss, result === 1 ? "Won the Bell War" : result ? "Drew the Bell War" : "Fought in the Bell War", result === 1 ? "war" : undefined);
  say(g, now, result === 1 ? `Won the Bell War against ${w.rival.name}, ${t.ours} to ${t.theirs}` : result ? `Drew the Bell War with ${w.rival.name}` : `Lost the Bell War to ${w.rival.name}, ${t.ours} to ${t.theirs}`);
  return { result, change };
}

// ------------------------------------------------------------------ raid
export function raidPool(tier: number, active: number): number { return Math.round((9000 * Math.max(3, active) * ipow(1.16, tier - 1)) / 100) * 100; }
export function takeRaidTry(g: Guild, id: string, day: string): string {
  if (!g.raid) return "No raid is open";
  if (g.raid.broken) return "The raid is already won";
  const k = `${id}|${day}`;
  if (!mem(g, id)) return "Not a member";
  if ((g.raid.tries[k] ?? 0) >= RAID_TRIES) return "Two attempts a day. More tomorrow";
  g.raid.tries[k] = (g.raid.tries[k] ?? 0) + 1;
  return "";
}
export function raidHit(g: Guild, id: string, score: number, now: number): boolean {
  const m = mem(g, id), r = g.raid;
  if (!m || !r) return false;
  const h = r.hits.find((x) => x.member === id);
  if (h) h.score += score; else r.hits.push({ member: id, name: m.name, score });
  r.hits.sort((a, b) => b.score - a.score);
  r.left = Math.max(0, r.left - score); m.seen = now;
  const pay = () => { r.paid ??= []; for (const x of r.hits) if (!r.paid.includes(x.member)) { r.paid.push(x.member); owe(g, x.member, RAID_PAY, `Raid tier ${r.tier} is down`, r.tier >= 3 ? "raid" : undefined); } };
  if (r.broken) pay();
  if (r.left === 0 && !r.broken) { pay(); r.broken = true; g.raidTier = r.tier + 1; g.seasonPoints += 40 + 5 * r.tier; g.fund += 200; say(g, now, `Raid tier ${r.tier} is down`); return true; }
  return false;
}

/** Monday 00:00 UTC. Closes the week and opens the next one. */
export function turnWeek(g: Guild, week: string, now: number): void {
  if (g.week === week) return;
  closeWar(g, now);
  for (const m of g.members) if (m.marksWeek > 0 || g.raid?.hits.some((h) => h.member === m.id)) m.weeks++;
  if (g.raid && !g.raid.broken && g.raid.left > g.raid.pool * 0.5) g.raidTier = Math.max(1, g.raid.tier - 1);
  checkKeeper(g, now);
  g.war = null;
  startWeek(g, week, now);
}
/** Final order in each bracket, best first. */
export function seasonOrder(gs: Guild[]): Record<BracketId, Guild[]> {
  return Object.fromEntries(BRACKET_IDS.map((b) => [b, gs.filter((g) => guildBracket(g) === b && g.seasonPoints > 0).sort((x, y) => y.seasonPoints - x.seasonPoints || y.rating - x.rating)])) as Record<BracketId, Guild[]>;
}
/** Closes one guild's season. place counts from 1, or 0 for no place. Does nothing the second time. */
export function endSeason(g: Guild, season: number, bracket: BracketId, place: number, next = season + 1): void {
  if (g.season > season) return;
  if (place > 0 && place <= 10) {
    g.trophies.unshift({ season, bracket, place });
    // two active weeks, so nobody joins on the last day for the prize
    for (const m of g.members) if (m.weeks >= 2) owe(g, m.id, SEASON_PAY[Math.min(3, place - 1)], `Number ${place} in ${BRACKETS[bracket].name}, season ${season}`, place === 1 ? "winner" : place <= 3 ? "podium" : undefined);
  }
  g.season = next; g.seasonPoints = 0; g.rating = Math.round((g.rating + 1000) / 2);
  for (const m of g.members) m.weeks = 0;
}
export function closeSeason(gs: Guild[], season: number): Record<BracketId, Guild[]> {
  const out = seasonOrder(gs), at = gs.map((g) => { const b = guildBracket(g); return [g, b, out[b].indexOf(g) + 1] as const; });
  for (const [g, b, place] of at) endSeason(g, season, b, place);
  return out;
}

// ------------------------------------------------------------------ practice guilds. Every member is marked as a bot and named as one.
export const BOT_GUILDS = ["Practice: Night Shift", "Practice: Low Tide", "Practice: Brass Band", "Practice: Third Rail", "Practice: Lantern Row", "Practice: Cold Forge"];
export function practiceGuild(i: number, power: number, now: number, week: string, size = 14): Guild {
  const id = `bot-${i}`, r = new Rng(hashStr(id), "guild");
  const g = newGuild(id, BOT_GUILDS[i % BOT_GUILDS.length], { id: `${id}-0`, name: "Bot 1", power, joined: now - 60 * 864e5, seen: now, bot: true }, now, week, true);
  for (let k = 1; k < size; k++) g.members.push({ id: `${id}-${k}`, name: `Bot ${k + 1}`, role: k < 3 ? "warden" : "ringer", power: Math.round(power * r.range(0.7, 1.15)), joined: now - 60 * 864e5, seen: now, marksWeek: 0, marksTotal: 0, bot: true, weeks: 0 });
  const per = Math.max(0, Math.min(ROOM_MAX, Math.floor(power / 700)));
  for (const room of ROOM_IDS) g.rooms[room] = Math.max(0, Math.min(ROOM_MAX, per + r.int(-1, 2)));
  g.rating = 1000 + r.int(-120, 120);
  startWeek(g, week, now);
  return g;
}
/** What practice bots have done by a given moment of the week. A fixed function of time, so nothing runs in the background. */
export function botWarScores(g: Guild, w: War, side: "ours" | "theirs", share: number): void {
  const r = new Rng(hashStr(`${g.id}|${w.key}`), "botwar");
  for (const m of g.members) {
    if (!m.bot) continue;
    for (let k = 0; k < WAR_TRIES; k++) {
      const stop = r.int(0, 8), when = r.f(), skill = r.range(0.45, 1), base = 3400 + 2300 * WAR_POINTS[stop];
      if (when > share) continue;
      const list = w[side][stop], score = Math.round(base * skill), old = list.find((s) => s.member === m.id);
      if (old) old.score = Math.max(old.score, score); else list.push({ member: m.id, name: m.name, score, at: Math.round(when * 1000) });
      list.sort((a, b) => b.score - a.score || a.at - b.at);
    }
  }
}
export function botWeek(g: Guild, share: number, days: number): void {
  const r = new Rng(hashStr(`${g.id}|${g.week}`), "botweek");
  for (const m of g.members) if (m.bot) {
    m.marksWeek = Math.round(Math.min(WEEKLY_MARKS, r.range(60, 330)) * share);
    if (g.raid && !g.raid.hits.some((h) => h.member === m.id)) {
      const score = Math.round(r.range(1600, 4600) * Math.min(1, days / 3) * 2.2);
      if (score > 0) { g.raid.hits.push({ member: m.id, name: m.name, score }); g.raid.left = Math.max(0, g.raid.left - score); }
    }
    for (const q of g.goals) q.n = Math.min(q.goal, q.n + Math.round((q.goal / g.members.length) * r.range(0.5, 1.15) * share));
  }
  g.raid?.hits.sort((a, b) => b.score - a.score);
  if (g.raid && g.raid.left === 0) g.raid.broken = true;
}
/** One day of the week for the practice players in a guild on this phone. day 0 is Monday. */
export function botDay(g: Guild, day: number): void {
  const r = new Rng(hashStr(`${g.id}|${g.week}|${day}`), "botday");
  for (const m of g.members) {
    if (!m.bot) continue;
    const gave = Math.min(WEEKLY_MARKS - m.marksWeek, r.int(10, 45)); m.marksWeek += gave; m.marksTotal += gave; g.fund += gave;
    if (day <= 2 && g.raid && !g.raid.broken) raidHit(g, m.id, Math.round(r.range(1200, 3400)), m.seen);
    for (const q of g.goals) q.n = Math.min(q.goal, q.n + Math.round((q.goal / g.members.length) * r.range(0, 0.24)));
  }
}
/** A practice player who would like to join a guild on this phone. */
export function practiceCaller(g: Guild, day: string, k: number): { id: string; name: string; power: number; line: number; bot: true } {
  const r = new Rng(hashStr(`${g.id}|${day}|${k}`), "caller"), taken = new Set([...g.members, ...g.requests].map((m) => m.name)); let i = r.int(1, 60);
  while (taken.has(`Bot ${i}`)) i++;
  return { id: `bot-call-${day}-${k}`, name: `Bot ${i}`, power: Math.max(g.minPower, Math.round(guildPower(g) * r.range(0.75, 1.1))), line: GUILD_LINE, bot: true };
}
/** Season points a practice guild has by a given week. */
export function practicePoints(id: string, season: number, week: number): number { let n = 0; for (let w = 0; w <= week; w++) n += 50 + (hashStr(`${id}|${season}|${w}`) % 100); return n; }
