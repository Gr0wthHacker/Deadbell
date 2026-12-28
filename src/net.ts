/** Chooses where boards, guilds and the save's record live: on the phone, or on the server when the build has VITE_API and the player went online.
 *  main.ts holds one Net and never needs to know which it is. */
import { closeOnline, goOnline, HttpProvider, LocalProvider, OFFLINE, openOnline, UPDATE, type BoardId, type BoardView, type Change, type ChangeArg, type GuildAct, type HttpOptions, type KV, type Playback, type Provider, type Submitted } from "./core/boards";
import type { Guild } from "./core/guild";
import type { HallBonus, Outcome, Save } from "./core/meta";
import { bank, type Haul, type Run } from "./core/route";

/** What Net needs from the game around it. App fits. */
export interface NetHost { save: Save; hall: HallBonus; toast(t: string): void; persist(): void; now(): number; goOnline?: () => Promise<string>; resume?: unknown }
/** A ride that started without the server. It can be played, but nothing from it is kept. */
type Loose = Run & { loose?: true; ticket?: string };
export const NET = {
  loose: "You are offline. You can still ride, but this ride won't be kept",
  old: "There is a newer version of the game. You can still ride, but this ride won't be kept",
  kept: "You are offline. This ride is kept, and counts if you are back within three hours",
  back: (n: number) => (n > 1 ? `Back online. ${n} rides counted` : "Back online. Your ride counted"),
  lost: "Back online. The ride you finished offline could not be counted",
  hidden: "Your scores are hidden from other players while they are checked. You can go on playing",
  gone: "Your online record is not there any more. Your save is still on this phone",
  busy: "Finish the ride you are on first",
  practice: "Practice. It is not ranked, and pays nothing online",
};
/** Modes a player may ride for fun when the server can't be reached. Ranked and guild rides wait. */
const FREE = ["line", "single", "deep", "junk", "watch", "cavein", "quiet", "bosses"];

export class Net implements Provider {
  private http: HttpProvider | null; private host: NetHost | null = null; private turned: ((id: string) => void) | null = null;
  private told = new Set<string>(); private timer: ReturnType<typeof setInterval> | null = null; private flushing: Promise<void> | null = null; private stale = false;
  constructor(private local: LocalProvider, private kv: KV, private base = "", private o: HttpOptions = {}) { this.base = base.replace(/\/+$/, ""); this.http = this.base ? openOnline(this.base, kv, o) : null; }
  private get p(): Provider { return this.http ?? this.local; }
  get online(): boolean { return !!this.http; }
  /** Rides waiting for the connection. */
  get waiting(): number { return this.http?.waiting ?? 0; }

  /** Joins the game. owner is told when the save gets another id, so that main.ts does not take it for a save from another device. */
  async attach(host: NetHost, owner: (id: string) => void): Promise<void> {
    this.host = host; this.turned = owner; if (!this.base) return;
    if (!this.http) this.offer();
    if (typeof window !== "undefined") {
      const go = () => { if (!document.hidden) void this.refresh(); };
      addEventListener("online", go); document.addEventListener("visibilitychange", go); this.timer = setInterval(() => { if (this.http && (this.http.waiting || this.http.offline || this.stale)) go(); }, 30000);
    }
    this.stale = true; await this.refresh();
  }
  detach(): void { if (this.timer) clearInterval(this.timer); this.timer = null; }
  private once(t: string) { if (this.told.has(t)) return; this.told.add(t); this.host?.toast(t); }
  private offer() { const h = this.host!; h.goOnline = async () => {
    if (h.resume) return NET.busy;
    const r = await goOnline(this.base, h.save, this.kv, this.o); if (!r.provider) return r.why || OFFLINE;
    this.http = r.provider; h.goOnline = undefined; this.stale = false; this.turned?.(h.save.id); h.persist(); if (r.trimmed) setTimeout(() => h.toast("You are online. Some of the save was more than its rides could have earned, so that part stayed behind"), 0); return "";
  }; }
  /** Sends what waits and reads the server's record. Quiet when there is nothing to say. One at a time. */
  refresh(): Promise<void> { return (this.flushing ??= this.flush().finally(() => { this.flushing = null; })); }
  private async flush(): Promise<void> {
    const h = this.host, p = this.http; if (!h || !p) return;
    const had = p.waiting; if (!had && !p.offline && !this.stale) return;
    let sent = 0; if (had) sent = await p.sendWaiting(h.save, h.now());
    const settled = had > p.waiting; if (!settled || this.stale || p.gone) { if (await p.sync(h.save)) { if (p.gone) this.lose(); return; } }
    this.stale = false; if (p.gone) return this.lose();
    h.persist(); if (settled) h.toast(sent ? NET.back(sent) : NET.lost); else if (p.hidden) this.once(NET.hidden);
  }
  /** The record is gone from the server. The save stays, and play goes on here. */
  private lose() { const h = this.host; if (!this.http) return; closeOnline(this.kv); this.http = null; if (h) { this.offer(); h.persist(); h.toast(NET.gone); } }
  private after<T>(x: T): T { if (this.http?.gone) this.lose(); return x; }

  async begin(run: Run, save: Save, now: number): Promise<Outcome> {
    const p = this.http; if (!p) return this.local.begin(run, save, now);
    if (p.waiting || p.offline) await this.refresh(); if (!this.http) return this.local.begin(run, save, now);
    const why = await p.begin(run); if (!why) return ""; if (p.gone) { this.lose(); return NET.gone; }
    if (FREE.includes(run.mode) && (p.offline || why === UPDATE)) { (run as Loose).loose = true; this.host?.toast(p.offline ? NET.loose : NET.old); return ""; }
    return why;
  }
  /** Online, haul is always set, so main.ts must not call bank(). */
  async submit(run: Run, save: Save, now: number, practice = false): Promise<Submitted> {
    const p = this.http; if (!p) { if (!(run as Loose).ticket && !(run as Loose).loose) return this.local.submit(run, save, now, practice); return { ok: false, why: NET.gone, best: false, rank: null, haul: (run as Loose).loose ? this.nothing(run, save) : bank(save, run, this.host?.hall) }; }
    if (practice || (run as Loose).loose) return { ok: false, why: practice ? NET.practice : "That ride was for fun. It was not kept", best: false, rank: null, haul: this.nothing(run, save) };
    if (!(run as Loose).ticket) return { ok: false, why: "That ride began before you went online, so it can't be checked", best: false, rank: null, haul: this.nothing(run, save) };
    const r = await p.submit(run, save, now);
    if (r.ok) return { ...r, haul: r.haul ?? this.nothing(run, save) };
    if (p.gone) { this.lose(); return { ...r, why: NET.gone, haul: bank(save, run, this.host?.hall) }; }
    if (r.waits) return { ...r, why: NET.kept, haul: bank(save, run, this.host?.hall) }; // shown now, and replaced by the server's own sum when it answers
    this.stale = true; return { ...r, haul: this.nothing(run, save) };
  }
  /** What the end screen shows for a ride that pays nothing. */
  private nothing(run: Run, save: Save): Haul {
    const h = bank(JSON.parse(JSON.stringify(save)), run, this.host?.hall);
    return { ...h, power: { before: h.power.before, after: h.power.before }, level: { before: h.level.before, after: h.level.before }, rank: { before: h.rank.before, after: h.rank.before }, xp: 0, scrap: 0, bronze: 0, meds: 0, cores: 0, marks: 0, rescued: 0, items: [], ranks: [], contracts: [], opened: [], best: false };
  }
  async guild(save: Save, now: number): Promise<Guild | null> {
    const p = this.http; if (!p) return this.local.guild(save, now);
    let t: ReturnType<typeof setTimeout> | undefined; const slow = new Promise<Guild | null>((f) => { t = setTimeout(() => f(p.guildSeen), 4000); }); // a weak connection must not hold up the menus
    return this.after(await Promise.race([p.guild(), slow]).finally(() => clearTimeout(t)));
  }
  async board(id: BoardId, save: Save, now: number, back: 0 | 1 = 0): Promise<BoardView> { try { const v = await this.p.board(id, save, now, back); if (this.http?.hidden) this.once(NET.hidden); return v; } finally { this.after(0); } }
  triesLeft(id: BoardId, save: Save, now: number): Promise<number | null> { return this.p.triesLeft(id, save, now); }
  guilds(save: Save, now: number): Promise<Guild[]> { return this.p.guilds(save, now); }
  async act(save: Save, act: GuildAct, now: number): Promise<Outcome> { return this.after(await this.p.act(save, act, now)); }
  async change(save: Save, hall: HallBonus, name: Change, ...args: ChangeArg[]): Promise<Outcome> { return this.after(await this.p.change(save, hall, name, ...args)); }
  replay(id: BoardId, key: string, row: string): Promise<Playback | null> { return this.p.replay(id, key, row); }
  setName(save: Save, name: string): Promise<Outcome> { return this.p.setName(save, name); }
  report(id: string, why: string): Promise<Outcome> { return this.http ? this.http.report(id, why) : this.local.report(); }
}
if (typeof window !== "undefined" && (window as unknown as { androidBridge?: unknown }).androidBridge) void import("./native").catch((e) => console.error(e));
