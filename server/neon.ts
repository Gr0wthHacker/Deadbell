import { neon } from "@neondatabase/serverless";
import { liftGuild, type Guild } from "../src/core/guild";
import { liftRun, type Run } from "../src/core/route";
import { Conflict, type Player, type Report, type ScoreRow, type Store, type Ticket } from "./store";

type Row = Record<string, any>;
const player = (r: Row): Player => ({ id: r.id, tokenHash: r.token_hash, name: r.name, save: r.save, guild: r.guild, version: r.version, hidden: r.hidden, strikes: r.strikes, made: Number(r.made), seen: Number(r.seen) });
const ticket = (r: Row): Ticket => ({ id: r.id, player: r.player, run: liftRun(r.run as Run), version: r.version, made: Number(r.made), guild: r.guild });
const score = (r: Row): ScoreRow => ({ board: r.board, key: r.key, bracket: r.bracket, player: r.player, name: r.name, value: Number(r.value), at: Number(r.at), run: r.run ?? null });

export class NeonStore implements Store {
  private q: (text: string, params?: unknown[]) => Promise<Row[]>;
  constructor(url: string) { const sql = neon(url); this.q = (t, p = []) => sql.query(t, p as any[]) as Promise<Row[]>; }
  async addPlayer(p: Player) { await this.q("insert into players (id, token_hash, name, save, guild, version, hidden, strikes, made, seen) values ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10)", [p.id, p.tokenHash, p.name, JSON.stringify(p.save), p.guild, p.version, p.hidden, p.strikes, p.made, p.seen]); }
  async playerByToken(h: string) { const [r] = await this.q("select * from players where token_hash = $1", [h]); return r ? player(r) : null; }
  async player(id: string) { const [r] = await this.q("select * from players where id = $1", [id]); return r ? player(r) : null; }
  async putPlayer(p: Player) {
    const r = await this.q("update players set name=$2, save=$3, guild=$4, hidden=$5, strikes=$6, seen=$7, version=version+1 where id=$1 and version=$8 returning id", [p.id, p.name, JSON.stringify(p.save), p.guild, p.hidden, p.strikes, p.seen, p.version]);
    if (!r.length) throw new Conflict();
  }
  async deletePlayer(id: string) { await this.q("delete from players where id = $1", [id]); }
  async addTicket(t: Ticket) { return (await this.q("insert into tickets (id, player, run, version, made, guild) values ($1,$2,$3,$4,$5,$6) on conflict (id) do nothing returning id", [t.id, t.player, JSON.stringify(t.run), t.version, t.made, t.guild])).length > 0; }
  async ticket(id: string) { const [r] = await this.q("select * from tickets where id = $1", [id]); return r ? ticket(r) : null; }
  async takeTicket(id: string) { const [r] = await this.q("delete from tickets where id = $1 returning *", [id]); return r ? ticket(r) : null; }
  async countTry(p: string, k: string) { const [r] = await this.q("insert into tries (player, key, n) values ($1,$2,1) on conflict (player, key) do update set n = tries.n + 1 returning n", [p, k]); return r.n as number; }
  async tries(p: string, k: string) { const [r] = await this.q("select n from tries where player=$1 and key=$2", [p, k]); return (r?.n as number) ?? 0; }
  async putScore(s: ScoreRow, low: boolean) {
    const r = await this.q(`insert into scores (board, key, bracket, player, name, value, at, run) values ($1,$2,$3,$4,$5,$6,$7,$8)
      on conflict (board, key, bracket, player) do update set name=excluded.name, value=excluded.value, at=excluded.at, run=excluded.run
      where excluded.value ${low ? "<" : ">"} scores.value returning player`, [s.board, s.key, s.bracket, s.player, s.name, s.value, s.at, JSON.stringify(s.run)]);
    return r.length > 0;
  }
  async scores(b: string, k: string, br: string, low: boolean, limit: number, offset = 0) {
    const r = await this.q(`select s.board, s.key, s.bracket, s.player, s.name, s.value, s.at from scores s join players p on p.id = s.player where s.board=$1 and s.key=$2 and s.bracket=$3 and not p.hidden order by s.value ${low ? "asc" : "desc"}, s.at limit $4 offset $5`, [b, k, br, limit, offset]);
    return r.map(score);
  }
  async score(b: string, k: string, br: string, p: string) { const [r] = await this.q("select * from scores where board=$1 and key=$2 and bracket=$3 and player=$4", [b, k, br, p]); return r ? score(r) : null; }
  async rank(b: string, k: string, br: string, v: number, low: boolean) { const [r] = await this.q(`select count(*)::int as n from scores s join players p on p.id = s.player where s.board=$1 and s.key=$2 and s.bracket=$3 and not p.hidden and s.value ${low ? "<" : ">"} $4`, [b, k, br, v]); return 1 + (r.n as number); }
  async countScores(b: string, k: string, br: string) { const [r] = await this.q("select count(*)::int as n from scores s join players p on p.id = s.player where s.board=$1 and s.key=$2 and s.bracket=$3 and not p.hidden", [b, k, br]); return r.n as number; }
  async addGuild(g: Guild) { await this.q("insert into guilds (id, name, data) values ($1,$2,$3)", [g.id, g.name, JSON.stringify(g)]); }
  async guild(id: string) { const [r] = await this.q("select data, version from guilds where id=$1", [id]); return r ? { g: liftGuild(r.data as Guild), version: r.version as number } : null; }
  async guildByCode(code: string) { const [r] = await this.q("select data, version from guilds where data->>'code' = $1", [code]); return r ? { g: liftGuild(r.data as Guild), version: r.version as number } : null; }
  async putGuild(g: Guild, version: number) { const r = await this.q("update guilds set name=$2, data=$3, version=version+1 where id=$1 and version=$4 returning id", [g.id, g.name, JSON.stringify(g), version]); if (!r.length) throw new Conflict(); }
  async deleteGuild(id: string) { await this.q("delete from guilds where id=$1", [id]); }
  async guilds() { return (await this.q("select data from guilds")).map((r) => liftGuild(r.data as Guild)); }
  async guildNameTaken(n: string) { return (await this.q("select 1 from guilds where lower(name) = lower($1)", [n])).length > 0; }
  async addReport(r: Report) { await this.q("insert into reports (target, by_player, why, at) values ($1,$2,$3,$4) on conflict do nothing", [r.target, r.by, r.why, r.at]); const [n] = await this.q("select count(*)::int as n from reports where target=$1 and not done", [r.target]); return n.n as number; }
  async hit(k: string, w: number, now: number) { const [r] = await this.q("insert into hits (key, slot, n) values ($1,$2,1) on conflict (key, slot) do update set n = hits.n + 1 returning n", [`${k}|${w}`, Math.floor(now / 1000 / w)]); return r.n as number; }
  async meta(k: string) { const [r] = await this.q("select value from meta where key=$1", [k]); return (r?.value as string) ?? null; }
  async setMeta(k: string, v: string) { await this.q("insert into meta (key, value) values ($1,$2) on conflict (key) do update set value = excluded.value", [k, v]); }
  /** Clears rows nobody needs any more. Run by the daily job. */
  async sweep(now: number) { await this.q("delete from tickets where made < $1", [now - 864e5]); await this.q("delete from hits where slot * split_part(key, '|', -1)::bigint * 1000 < $1", [now - 2 * 864e5]); await this.q("update scores set run = null where at < $1", [now - 60 * 864e5]); }
}
