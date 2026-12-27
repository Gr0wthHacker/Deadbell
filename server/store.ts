/** What the service needs from storage. MemoryStore is for tests and local play; NeonStore is for production. */
import type { Guild } from "../src/core/guild";
import type { Save } from "../src/core/meta";
import type { Run } from "../src/core/route";

export interface Player { id: string; tokenHash: string; name: string; save: Save; guild: string | null; version: number; hidden: boolean; strikes: number; made: number; seen: number }
export interface Ticket { id: string; player: string; run: Run; version: string; made: number; guild: string | null }
export interface ScoreRow { board: string; key: string; bracket: string; player: string; name: string; value: number; at: number; run: { start: Run; picked: number[]; inputs: string[]; swaps?: number[]; version: string } | null }
export interface Report { target: string; by: string; why: string; at: number; done: boolean }
export class Conflict extends Error {}

export interface Store {
  addPlayer(p: Player): Promise<void>;
  playerByToken(hash: string): Promise<Player | null>;
  player(id: string): Promise<Player | null>;
  /** Saves only if nobody else changed the row since it was read. Throws Conflict otherwise. */
  putPlayer(p: Player): Promise<void>;
  deletePlayer(id: string): Promise<void>;
  /** False when there is a ticket with this id already. */
  addTicket(t: Ticket): Promise<boolean>;
  ticket(id: string): Promise<Ticket | null>;
  /** Removes and returns a ticket in one step, so it can be used once. */
  takeTicket(id: string): Promise<Ticket | null>;
  /** Tries already started on a limited board. Counts one more and returns the new total. */
  countTry(player: string, key: string): Promise<number>;
  tries(player: string, key: string): Promise<number>;
  putScore(s: ScoreRow, lowerWins: boolean): Promise<boolean>;
  scores(board: string, key: string, bracket: string, lowerWins: boolean, limit: number, offset?: number): Promise<ScoreRow[]>;
  score(board: string, key: string, bracket: string, player: string): Promise<ScoreRow | null>;
  rank(board: string, key: string, bracket: string, value: number, lowerWins: boolean): Promise<number>;
  countScores(board: string, key: string, bracket: string): Promise<number>;
  addGuild(g: Guild): Promise<void>;
  guild(id: string): Promise<{ g: Guild; version: number } | null>;
  /** The guild with this invite code. */
  guildByCode(code: string): Promise<{ g: Guild; version: number } | null>;
  putGuild(g: Guild, version: number): Promise<void>;
  deleteGuild(id: string): Promise<void>;
  guilds(): Promise<Guild[]>;
  guildNameTaken(name: string): Promise<boolean>;
  addReport(r: Report): Promise<number>;
  /** Requests under this key in the current window, this one included. */
  hit(key: string, windowS: number, now: number): Promise<number>;
  meta(k: string): Promise<string | null>;
  setMeta(k: string, v: string): Promise<void>;
}

const copy = <T>(x: T): T => JSON.parse(JSON.stringify(x));
export class MemoryStore implements Store {
  players = new Map<string, Player>(); tickets = new Map<string, Ticket>(); tryMap = new Map<string, number>(); rows = new Map<string, ScoreRow>();
  gs = new Map<string, { g: Guild; version: number }>(); reports: Report[] = []; hits = new Map<string, number>(); metas = new Map<string, string>();
  async addPlayer(p: Player) { this.players.set(p.id, copy(p)); }
  async playerByToken(h: string) { for (const p of this.players.values()) if (p.tokenHash === h) return copy(p); return null; }
  async player(id: string) { const p = this.players.get(id); return p ? copy(p) : null; }
  async putPlayer(p: Player) { const o = this.players.get(p.id); if (!o || o.version !== p.version) throw new Conflict(); this.players.set(p.id, { ...copy(p), version: p.version + 1 }); }
  async deletePlayer(id: string) { this.players.delete(id); for (const [k, r] of this.rows) if (r.player === id) this.rows.delete(k); }
  async addTicket(t: Ticket) { if (this.tickets.has(t.id)) return false; this.tickets.set(t.id, copy(t)); return true; }
  async ticket(id: string) { const t = this.tickets.get(id); return t ? copy(t) : null; }
  async takeTicket(id: string) { const t = this.tickets.get(id) ?? null; this.tickets.delete(id); return t; }
  async countTry(p: string, k: string) { const n = (this.tryMap.get(p + k) ?? 0) + 1; this.tryMap.set(p + k, n); return n; }
  async tries(p: string, k: string) { return this.tryMap.get(p + k) ?? 0; }
  private sk(b: string, k: string, br: string, p: string) { return [b, k, br, p].join("\u0001"); }
  async putScore(s: ScoreRow, low: boolean) { const k = this.sk(s.board, s.key, s.bracket, s.player), o = this.rows.get(k); if (o && (low ? s.value >= o.value : s.value <= o.value)) return false; this.rows.set(k, copy(s)); return true; }
  private list(b: string, k: string, br: string, low: boolean) { return [...this.rows.values()].filter((r) => r.board === b && r.key === k && r.bracket === br && !this.players.get(r.player)?.hidden).sort((x, y) => (low ? x.value - y.value : y.value - x.value) || x.at - y.at); }
  async scores(b: string, k: string, br: string, low: boolean, limit: number, offset = 0) { return copy(this.list(b, k, br, low).slice(offset, offset + limit)); }
  async score(b: string, k: string, br: string, p: string) { const r = this.rows.get(this.sk(b, k, br, p)); return r ? copy(r) : null; }
  async rank(b: string, k: string, br: string, v: number, low: boolean) { return 1 + this.list(b, k, br, low).filter((r) => (low ? r.value < v : r.value > v)).length; }
  async countScores(b: string, k: string, br: string) { return this.list(b, k, br, false).length; }
  async addGuild(g: Guild) { this.gs.set(g.id, { g: copy(g), version: 1 }); }
  async guild(id: string) { const g = this.gs.get(id); return g ? copy(g) : null; }
  async guildByCode(code: string) { for (const x of this.gs.values()) if (x.g.code === code) return copy(x); return null; }
  async putGuild(g: Guild, version: number) { const o = this.gs.get(g.id); if (!o || o.version !== version) throw new Conflict(); this.gs.set(g.id, { g: copy(g), version: version + 1 }); }
  async deleteGuild(id: string) { this.gs.delete(id); }
  async guilds() { return [...this.gs.values()].map((x) => copy(x.g)); }
  async guildNameTaken(n: string) { return [...this.gs.values()].some((x) => x.g.name.toLowerCase() === n.toLowerCase()); }
  async addReport(r: Report) { if (!this.reports.some((q) => q.by === r.by && q.target === r.target && !q.done)) this.reports.push(copy(r)); return this.reports.filter((q) => q.target === r.target && !q.done).length; }
  async hit(k: string, w: number, now: number) { const id = `${k}|${Math.floor(now / 1000 / w)}`; const n = (this.hits.get(id) ?? 0) + 1; this.hits.set(id, n); return n; }
  async meta(k: string) { return this.metas.get(k) ?? null; }
  async setMeta(k: string, v: string) { this.metas.set(k, v); }
}
