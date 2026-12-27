import { describe, expect, it } from "vitest";
import { handle, turn, type Ctx } from "../server/service";
import { MemoryStore } from "../server/store";
import { GAME_VERSION, HttpProvider, LocalProvider, type KV } from "../src/core/boards";
import { newSave, NO_HALL, type Save } from "../src/core/meta";
import { applyResult, pickOffer, startRun, type Run, type StartOptions } from "../src/core/route";
import { NET, Net, type NetHost } from "../src/net";
import { fakeZone, replay } from "./meta_fake";

const MON = Date.UTC(2026, 11, 28, 12), BASE = "https://x/api";
function world() { const store = new MemoryStore(), w = { now: MON, store, c: null as unknown as Ctx }; w.c = { store, replay, now: () => w.now, version: GAME_VERSION }; return w; }
type W = ReturnType<typeof world>;
/** A phone with the game open. drop: which answers get lost on the way back. */
function phone(w: W, m = new Map<string, string>(), base = BASE) {
  const kv: KV = { get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }, wire = { up: true, drop: null as RegExp | null, calls: [] as string[] };
  const fetcher = (async (u: string, o: any = {}) => {
    const path = u.replace(BASE, ""); wire.calls.push(path); if (!wire.up) throw new TypeError("Failed to fetch");
    const r = await handle(w.c, { method: o.method ?? "GET", path, token: (o.headers?.authorization ?? "").replace("Bearer ", ""), ip: "phone" + m.size + wire.calls.length, body: o.body ? JSON.parse(o.body) : {} });
    if (wire.drop?.test(path)) throw new TypeError("Connection reset"); return new Response(JSON.stringify(r.body), { status: r.status });
  }) as unknown as typeof fetch;
  const said: string[] = [], owners: string[] = [], net = new Net(new LocalProvider(kv), kv, base, { fetcher, replayer: ((c: any, i: string) => fakeZone(c, i)) as any });
  const save: Save = m.has("save") ? JSON.parse(m.get("save")!) : newSave(5, "Ada", w.now);
  const host: NetHost = { save, hall: NO_HALL, toast: (t) => said.push(t), persist: () => m.set("save", JSON.stringify(save)), now: () => w.now };
  const open = async () => { await net.attach(host, (id) => owners.push(id)); net.detach(); };
  const ride = async (o: Partial<StartOptions> = {}, n = 0): Promise<Run | string> => { const r = startRun(save, { mode: "single", now: w.now, ...o } as StartOptions), why = await net.begin(r, save, w.now); if (why) return why; for (let i = 0; i < r.stops && !r.over; i++) { const t = `win ${n}`; applyResult(r, fakeZone(pickOffer(r, 0), t), t); w.now += 3e5; } return r; };
  return { kv, m, wire, said, owners, net, save, host, open, ride };
}
type P = ReturnType<typeof phone>;
const online = async (w: W, name = "Ada") => { const f = phone(w); f.save.name = name; await f.open(); expect(await f.host.goOnline!()).toBe(""); return f; };
const theirs = (w: W, f: P) => w.store.players.get(f.save.id)!;

describe("without a server", () => {
  it("is the on-device game, and offers nothing", async () => {
    const w = world(), f = phone(w, new Map(), ""); await f.open(); expect(f.net.online).toBe(false); expect(f.host.goOnline).toBeUndefined();
    const r = (await f.ride({ mode: "daily" })) as Run, s = await f.net.submit(r, f.save, w.now); expect(s.ok).toBe(true); expect(s.haul).toBeUndefined(); expect((await f.net.board("daily", f.save, w.now)).you!.value).toBe(5000); expect(f.wire.calls).toEqual([]);
  });
});
describe("going online", () => {
  it("offers it, moves the save once and stays online after a restart", async () => {
    const w = world(), f = phone(w); await f.open(); expect(f.net.online).toBe(false); for (let i = 0; i < 3; i++) { const r = (await f.ride()) as Run; await f.net.submit(r, f.save, w.now); (await import("../src/core/route")).bank(f.save, r); }
    const scrap = f.save.scrap; expect(await f.host.goOnline!()).toBe(""); expect(f.net.online).toBe(true); expect(f.host.goOnline).toBeUndefined(); expect(f.owners).toEqual([f.save.id]); expect(f.save.id).toMatch(/^p/); expect(f.save.scrap).toBe(scrap); expect(theirs(w, f).save.scrap).toBe(scrap);
    const g = phone(w, f.m); await g.open(); expect(g.net.online).toBe(true); expect(g.host.goOnline).toBeUndefined(); expect(w.store.players.size).toBe(1);
  });
  it("waits while a ride is on the way, and can be tried again after a lost connection", async () => {
    const w = world(), f = phone(w); await f.open(); f.host.resume = {}; expect(await f.host.goOnline!()).toBe(NET.busy); f.host.resume = null; f.wire.up = false; expect(await f.host.goOnline!()).toMatch(/offline/); expect(f.net.online).toBe(false); f.wire.up = true; f.wire.drop = /profile/; expect(await f.host.goOnline!()).toMatch(/offline/); f.wire.drop = null; expect(await f.host.goOnline!()).toBe(""); expect(w.store.players.size).toBe(1);
  });
});
describe("riding online", () => {
  it("ranks a daily ride and pays exactly what the server pays", async () => {
    const w = world(), f = await online(w), r = (await f.ride({ mode: "daily" }, 70)) as Run, s = await f.net.submit(r, f.save, w.now);
    expect(s.ok).toBe(true); expect(s.rank).toBe(1); expect(s.haul!.scrap).toBeGreaterThan(0); expect(f.save.scrap).toBe(theirs(w, f).save.scrap); expect(f.save.stats.runs).toBe(1); expect((await f.net.board("daily", f.save, w.now)).left).toBe(0); expect(await f.ride({ mode: "daily" })).toMatch(/ranked try is used/);
    const before = JSON.stringify(f.save), p = await f.net.submit(r, f.save, w.now, true); expect(p.haul!.scrap).toBe(0); expect(p.why).toBe(NET.practice); expect(JSON.stringify(f.save)).toBe(before);
  });
  it("gives the same ticket back when the answer to a start was lost, for one try", async () => {
    const w = world(), f = await online(w); f.wire.drop = /run\/start/; expect(await f.ride({ mode: "daily" })).toMatch(/offline/); expect(w.store.tickets.size).toBe(1); expect(w.store.tryMap.size).toBe(1);
    f.wire.drop = null; const r = (await f.ride({ mode: "daily" })) as Run; expect(typeof r).toBe("object"); expect(w.store.tickets.size).toBe(1); expect((await f.net.submit(r, f.save, w.now)).ok).toBe(true); expect(await f.ride({ mode: "daily" })).toMatch(/used/);
    f.wire.drop = /run\/start/; for (let i = 0; i < 4; i++) await f.ride({ mode: "weekly" }); f.wire.drop = null; for (let i = 0; i < 3; i++) expect(typeof (await f.ride({ mode: "weekly" }))).toBe("object"); expect(await f.ride({ mode: "weekly" })).toMatch(/All three/);
  });
  it("does not hand out a ticket again once it arrived, and renews one that got too old", async () => {
    const w = world(), f = await online(w); expect(typeof (await f.ride({ mode: "daily" }))).toBe("object"); expect(await f.ride({ mode: "daily" })).toMatch(/used/); // begun and left
    f.wire.drop = /run\/start/; await f.ride({ mode: "weekly" }); w.now += 3 * 36e5; f.wire.drop = null; const r = (await f.ride({ mode: "weekly" })) as Run; expect((await f.net.submit(r, f.save, w.now)).ok).toBe(true); expect((await f.net.board("weekly", f.save, w.now)).left).toBe(2);
  });
  it("never takes a try when the server stops halfway", async () => {
    const w = world(), f = await online(w), count = w.store.countTry.bind(w.store); w.store.countTry = async () => { throw new Error("down"); }; const err = console.error; console.error = () => {}; expect(await f.ride({ mode: "daily" })).toMatch(/server had a problem/); w.store.countTry = count; expect(w.store.tickets.size).toBe(0);
    const r = (await f.ride({ mode: "daily" })) as Run, put = w.store.putPlayer.bind(w.store); w.store.putPlayer = async () => { throw new Error("down"); }; const s = await f.net.submit(r, f.save, w.now); expect(s.why).toBe(NET.kept); w.store.putPlayer = put; console.error = err; // the ticket is still good
    await f.net.refresh(); expect(f.said.at(-1)).toBe(NET.back(1)); expect(theirs(w, f).save.stats.runs).toBe(1); expect(f.save.stats.runs).toBe(1);
  });
});
describe("losing the connection", () => {
  it("keeps a ride that ended offline and counts it later, once", async () => {
    const w = world(), f = await online(w), r = (await f.ride({ mode: "daily" })) as Run; f.wire.up = false; const s = await f.net.submit(r, f.save, w.now); expect(s.why).toBe(NET.kept); expect(s.haul!.scrap).toBeGreaterThan(0); expect(f.net.waiting).toBe(1); const seen = f.save.scrap;
    await f.net.refresh(); expect(f.net.waiting).toBe(1); f.host.persist();
    const g = phone(w, f.m); await g.open(); expect(g.said).toEqual([NET.back(1)]); expect(g.net.waiting).toBe(0); expect(g.save.scrap).toBe(seen); expect(theirs(w, g).save.scrap).toBe(seen); expect(theirs(w, g).save.stats.runs).toBe(1); await g.net.refresh(); expect(g.said.length).toBe(1); // the game was closed in between
  });
  it("counts a ride once when only the answer was lost", async () => {
    const w = world(), f = await online(w), r = (await f.ride({ mode: "daily" })) as Run; f.wire.drop = /submit/; expect((await f.net.submit(r, f.save, w.now)).why).toBe(NET.kept); f.wire.drop = null; await f.net.refresh(); expect(f.net.waiting).toBe(0); expect(theirs(w, f).save.stats.runs).toBe(1); expect(f.save.scrap).toBe(theirs(w, f).save.scrap); expect((await f.net.board("daily", f.save, w.now)).you!.rank).toBe(1);
  });
  it("lets the player ride on offline, and says that it is for fun", async () => {
    const w = world(), f = await online(w); f.wire.up = false; const before = JSON.stringify(f.save), r = (await f.ride()) as Run; expect(typeof r).toBe("object"); expect(f.said).toContain(NET.loose); const s = await f.net.submit(r, f.save, w.now); expect(s.haul!.xp).toBe(0); expect(s.haul!.items).toEqual([]); expect(JSON.stringify(f.save)).toBe(before);
    expect(await f.ride({ mode: "daily" })).toMatch(/offline/); await expect(f.net.board("daily", f.save, w.now)).rejects.toThrow(/offline/); expect(await f.net.guild(f.save, w.now)).toBeNull(); f.wire.up = true; const t = (await f.ride()) as Run; expect((await f.net.submit(t, f.save, w.now)).ok).toBe(true);
  });
  it("swaps made before a restart still play back", async () => {
    const w = world(), f = await online(w); theirs(w, f).save.depot.mast = 7; theirs(w, f).save.lineOpen = 31; (f.net as any).stale = true; await f.net.refresh(); const { rerollRoute } = await import("../src/core/route");
    const r = startRun(f.save, { mode: "deep", level: 31, now: w.now }); expect(await f.net.begin(r, f.save, w.now)).toBe(""); for (let i = 0; i < 4; i++) { if (i === 2) expect(rerollRoute(r, 1)).toBe(true); applyResult(r, fakeZone(pickOffer(r, 0)), "win"); w.now += 3e5; } f.host.persist();
    const g = phone(w, f.m); await g.open(); expect(await g.net.submit(JSON.parse(JSON.stringify(r)), g.save, w.now)).toMatchObject({ ok: true, why: "" });
  });
});
describe("versions and records", () => {
  it("tells an old game to update before it takes a try, and never marks the player", async () => {
    const w = world(), f = await online(w); w.c.version = "newer"; expect(await f.ride({ mode: "daily" })).toBe("Update the game to post scores"); expect(w.store.tryMap.size).toBe(0); expect(typeof (await f.ride())).toBe("object"); expect(f.said).toContain(NET.old); expect(theirs(w, f).strikes).toBe(0);
    w.c.version = GAME_VERSION; const r = (await f.ride({ mode: "daily" })) as Run; w.c.version = "newer"; const s = await f.net.submit(r, f.save, w.now); expect(s.why).toMatch(/Update/); expect(s.haul!.scrap).toBe(0); expect(theirs(w, f).strikes).toBe(0); // the server moved on in the middle of a ride
  });
  it("tells a hidden player once, and lets them play", async () => {
    const w = world(), f = await online(w), b = await online(w, "Boo"); await f.net.submit((await f.ride({ mode: "daily" }, 9)) as Run, f.save, w.now); theirs(w, f).hidden = true; const g = phone(w, f.m); await g.open(); expect(g.said).toEqual([NET.hidden]); await g.net.board("daily", g.save, w.now); expect(g.said.length).toBe(1);
    expect((await g.net.submit((await g.ride()) as Run, g.save, w.now)).ok).toBe(true); expect((await b.net.board("daily", b.save, w.now)).rows).toEqual([]);
  });
  it("goes back to the phone when the record is gone, keeps the save and can go online again", async () => {
    const w = world(), f = await online(w); await f.net.submit((await f.ride()) as Run, f.save, w.now); const scrap = f.save.scrap; await w.store.deletePlayer(f.save.id); expect(await f.net.change(f.save, NO_HALL, "levelItem", 1)).toMatch(/not found/); expect(f.net.online).toBe(false); expect(f.said.at(-1)).toBe(NET.gone); expect(f.save.scrap).toBe(scrap);
    const old = f.save.id; expect(await f.host.goOnline!()).toBe(""); expect(f.save.id).not.toBe(old); expect(f.save.scrap).toBe(scrap); expect(f.net.online).toBe(true);
  });
});
describe("guilds", () => {
  it("joins one, tries the raid once per ticket, and shows the guild offline after a restart", async () => {
    const w = world(), a = await online(w), b = await online(w, "Boo"); for (const f of [a, b]) { theirs(w, f).save.lineOpen = 5; (f.net as any).stale = true; await f.net.refresh(); }
    expect(await a.net.act(a.save, { a: "create", name: "North Bells" }, w.now)).toBe(""); const [g] = await b.net.guilds(b.save, w.now); expect(await b.net.act(b.save, { a: "join", id: g.id }, w.now)).toBe(""); expect((await b.net.guild(b.save, w.now))!.members.length).toBe(2);
    b.wire.drop = /run\/start/; expect(await b.ride({ mode: "raid", raid: { bracket: "tin", tier: 1 } })).toMatch(/offline/); b.wire.drop = null; const tries = () => b.net.guild(b.save, w.now).then((x) => x!.raid!.tries); const used = JSON.stringify(await tries());
    const r = (await b.ride({ mode: "raid", raid: { bracket: "tin", tier: 1 } })) as Run; expect(typeof r).toBe("object"); expect(JSON.stringify(await tries())).toBe(used); expect((await b.net.submit(r, b.save, w.now)).ok).toBe(true); const after = (await b.net.guild(b.save, w.now))!; expect(after.raid!.left).toBe(after.raid!.pool - 5000);
    b.host.persist(); const c = phone(w, b.m); c.wire.up = false; await c.open(); expect((await c.net.guild(c.save, w.now))!.name).toBe("North Bells"); await turn(w.c);
  });
});
describe("two devices on one record", () => {
  it("share it: the second sees the first one's rides, one ranked try between them", async () => {
    const w = world(), a = await online(w), b = phone(w, new Map(a.m)); await b.open(); await a.net.submit((await a.ride({ mode: "daily" })) as Run, a.save, w.now); expect(await b.ride({ mode: "daily" })).toMatch(/used/);
    (b.net as any).stale = true; await b.net.refresh(); expect(b.save.scrap).toBe(a.save.scrap); const [x, y] = [(await a.ride()) as Run, (await b.ride()) as Run]; await Promise.all([a.net.submit(x, a.save, w.now), b.net.submit(y, b.save, w.now)]); expect(theirs(w, a).save.stats.runs).toBe(3); expect(HttpProvider).toBeDefined();
  });
});
