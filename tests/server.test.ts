import { describe, expect, it } from "vitest";
import { handle, turn, type Ctx } from "../server/service";
import { MemoryStore } from "../server/store";
import { runScore, type Run } from "../src/core/route";
import { fakeZone, replay } from "./meta_fake";
import { moveSave } from "../server/move";
import { GAME_VERSION, goOnline, HttpProvider, OFFLINE, openOnline, parFor, parKey, type KV } from "../src/core/boards";
import { makeCode, WAR_PAY } from "../src/core/guild";
import { newSave, NO_HALL, power, type Save } from "../src/core/meta";
import { applyResult, bank, pickOffer, rerollRoute, startRun } from "../src/core/route";
import { simulate as simulated, type simulate as Simulate } from "../tools/power_sim";
/** The stand-in players roll each kind of enemy on its own, so the kinds can add up to more than the whole. In the game they never do. */
const simulate: typeof Simulate = (...a) => { const r = simulated(...a), s = r.save; s.stats.kills = Math.max(s.stats.kills, Object.values(s.book.foe).reduce((n: number, v) => n + (v ?? 0), 0)); return r; };

const MON = Date.UTC(2026, 11, 28, 12);
function world() {
  const store = new MemoryStore(); let now = MON;
  const c: Ctx = { store, replay, now: () => now, version: GAME_VERSION };
  const call = (token: string, method: string, path: string, body: unknown = {}) => handle(c, { method, path, token, ip: "1.1.1." + token.length, body });
  const join = async (name: string, line = 1) => { const r = (await handle(c, { method: "POST", path: "/account", token: "", ip: "ip" + name, body: { name } })).body as any; const p = store.players.get(r.id)!; p.save.lineOpen = line; return r as { id: string; token: string; name: string }; };
  /** plays a run honestly */
  const play = async (token: string, start: object, inputs: string[], extra: object = {}, wait = 1000 * 200 * 4) => {
    const s = await call(token, "POST", "/run/start", start); if (s.status !== 200) return s; now += wait;
    const { ticket, run } = s.body as { ticket: string; run: Run };
    return call(token, "POST", "/run/submit", { ticket, picked: inputs.map(() => 0), inputs, ...extra, run });
  };
  return { store, c, call, join, play, tick: (ms: number) => { now += ms; }, at: (t: number) => { now = t; }, now: () => now };
}
/** The phone's side, talking to the same rules through a pretend network. */
function phone(w: ReturnType<typeof world>) {
  const m = new Map<string, string>(), kv: KV = { get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }, net = { up: true, lose: false, calls: 0 };
  const fetcher = (async (u: string, o: any = {}) => {
    net.calls++; if (!net.up) throw new TypeError("Failed to fetch");
    const r = await handle(w.c, { method: o.method ?? "GET", path: u.replace("https://x/api", ""), token: (o.headers?.authorization ?? "").replace("Bearer ", ""), ip: "phone" + net.calls, body: o.body ? JSON.parse(o.body) : {} });
    if (net.lose) throw new TypeError("Connection reset"); return new Response(JSON.stringify(r.body), { status: r.status });
  }) as unknown as typeof fetch;
  const o = { fetcher, replayer: ((c: any, i: string) => fakeZone(c, i)) as any }, base = "https://x/api";
  const sign = async (name: string) => { const a = await HttpProvider.signUp(base, name, fetcher), save = newSave(9, a.name); const p = new HttpProvider(base, () => a.token, { kv, ...o }); await p.sync(save); return { p, save, id: a.id }; };
  return { kv, net, o, base, sign };
}
describe("accounts", () => {
  it("needs a real token, keeps only its hash, and filters names", async () => {
    const w = world(), a = await w.join("Ada"); expect([...w.store.players.values()][0].tokenHash).not.toContain(a.token);
    expect((await w.call("nope", "GET", "/profile")).status).toBe(401); expect((await w.call(a.token, "GET", "/profile")).status).toBe(200);
    expect((await w.call(a.token, "POST", "/name", { name: "sh1thead" })).status).toBe(400); expect((await w.call(a.token, "POST", "/name", { name: "Ada B" })).body).toEqual({ name: "Ada B" });
    expect((await w.call(a.token, "POST", "/delete")).status).toBe(200); expect((await w.call(a.token, "GET", "/profile")).status).toBe(401);
  });
  it("slows floods", async () => { const w = world(), a = await w.join("Ada"); let last = 0; for (let i = 0; i < 125; i++) last = (await w.call(a.token, "GET", "/profile")).status; expect(last).toBe(429); });
});
describe("runs", () => {
  it("replays, pays from its own record and ranks", async () => {
    const w = world(), a = await w.join("Ada"), b = await w.join("Boo");
    const r = await w.play(a.token, { mode: "daily" }, ["win 300"]); expect(r.status).toBe(200); expect((r.body as any).rank).toBe(1); expect((r.body as any).save.scrap).toBeGreaterThan(60);
    await w.play(b.token, { mode: "daily" }, ["win 900"]); const v = (await w.call(a.token, "GET", "/board/daily")).body as any; expect(v.rows.map((x: any) => x.name)).toEqual(["Boo", "Ada"]); expect(v.you.rank).toBe(2); expect(v.left).toBe(0);
    const h = (await w.call(a.token, "GET", "/board/hush")).body as any; expect(h.rows[0].name).toBe("Boo");
  });
  it("refuses a used ticket, someone else's ticket, an old one and an old version", async () => {
    const w = world(), a = await w.join("Ada"), b = await w.join("Boo");
    const s = (await w.call(a.token, "POST", "/run/start", { mode: "single" })).body as any; w.tick(3e5); const body = { ticket: s.ticket, picked: [0], inputs: ["win"] };
    expect((await w.call(a.token, "POST", "/run/submit", body)).status).toBe(200); expect((await w.call(a.token, "POST", "/run/submit", body)).status).toBe(400);
    const s2 = (await w.call(a.token, "POST", "/run/start", { mode: "single" })).body as any; expect((await w.call(b.token, "POST", "/run/submit", { ...body, ticket: s2.ticket })).status).toBe(400);
    const s3 = (await w.call(a.token, "POST", "/run/start", { mode: "single" })).body as any; w.tick(4 * 36e5); expect(((await w.call(a.token, "POST", "/run/submit", { ...body, ticket: s3.ticket })).body as any).why).toMatch(/too old/);
    const s4 = (await w.call(a.token, "POST", "/run/start", { mode: "single" })).body as any; w.tick(3e5); w.c.version = "newer"; expect(((await w.call(a.token, "POST", "/run/submit", { ...body, ticket: s4.ticket })).body as any).why).toMatch(/Update/);
  });
  it("refuses a false claim, a run faster than time, a stop never offered and an unfinished run", async () => {
    const w = world(), a = await w.join("Ada");
    expect((await w.play(a.token, { mode: "single" }, ["win 5"], { claim: 999999 })).status).toBe(400); expect((await w.play(a.token, { mode: "single" }, ["win 5"], {}, 1000)).status).toBe(400);
    expect((await w.play(a.token, { mode: "single" }, ["win 5"], { picked: [7] })).status).toBe(400); expect((await w.play(a.token, { mode: "line" }, ["win"])).status).toBe(400); expect((await w.play(a.token, { mode: "line" }, ["win"], { home: true })).status).toBe(200); expect((await w.play(a.token, { mode: "single" }, ["win", "win"])).status).toBe(400);
    for (let i = 0; i < 4; i++) await w.play(a.token, { mode: "single" }, ["win"], { claim: 1 }); expect(w.store.players.get(a.id)!.hidden).toBe(true); expect(w.store.players.get(a.id)!.save.stats.runs).toBe(1);
  });
  it("uses its own strength, not the phone's", async () => {
    const w = world(), a = await w.join("Ada"); const s = (await w.call(a.token, "POST", "/run/start", { mode: "single", stats: { dmg: 99 }, save: { scrap: 1e9 } })).body as { run: Run }; expect(s.run.stats.dmg).toBeLessThan(1.2);
    expect((await w.call(a.token, "POST", "/run/start", { mode: "line", level: 9 })).status).toBe(400); expect((await w.call(a.token, "POST", "/run/start", { mode: "deep", level: 40 })).status).toBe(400); expect((await w.call(a.token, "POST", "/run/start", { mode: "raid" })).status).toBe(400);
    expect((await w.call(a.token, "POST", "/act", { do: "levelItem", args: [1, 1] })).status).toBe(200); expect((await w.call(a.token, "POST", "/act", { do: "levelItem", args: [1, 9] })).status).toBe(200); expect((await w.call(a.token, "POST", "/act", { do: "levelItem", args: [1, 9] })).status).toBe(400); expect((await w.call(a.token, "POST", "/act", { do: "constructor", args: [] })).status).toBe(400);
  });
  it("limits ranked tries and keeps replays closed until the day ends", async () => {
    const w = world(), a = await w.join("Ada"); await w.play(a.token, { mode: "daily" }, ["win"]); expect((await w.call(a.token, "POST", "/run/start", { mode: "daily" })).status).toBe(400);
    for (let i = 0; i < 3; i++) await w.play(a.token, { mode: "weekly" }, ["win", "win", "win", "win"]); expect((await w.call(a.token, "POST", "/run/start", { mode: "weekly" })).status).toBe(400);
    const b = await w.join("Boo"), ref = `/replay/${encodeURIComponent(`daily~2026-12-28~all~${a.id}`)}`; expect((await w.call(b.token, "GET", ref)).status).toBe(403); expect((await w.call(a.token, "GET", ref)).status).toBe(200); w.at(MON + 864e5); const r = await w.call(b.token, "GET", ref);
    const y = (await w.call(b.token, "GET", "/board/daily/1")).body as any; expect(y.rows[0].replay).toBe(true); expect(y.left).toBeNull(); expect(((await w.call(b.token, "GET", "/board/daily")).body as any).rows.length).toBe(0); w.c.version = "newer"; expect((await w.call(b.token, "GET", ref)).status).toBe(404); expect(r.status).toBe(200); expect((r.body as any).inputs).toEqual(["win"]);
  });
});
describe("guilds online", () => {
  it("runs a full week between two guilds", async () => {
    const w = world(), A = [], B = [];
    for (let i = 0; i < 3; i++) { A.push(await w.join("Ann " + i, 5)); B.push(await w.join("Ben " + i, 5)); }
    for (const [t, n] of [[A, "North Bells"], [B, "South Bells"]] as const) { expect((await w.call(t[0].token, "POST", "/guild/act", { a: "create", name: n })).status).toBe(200); const id = w.store.players.get(t[0].id)!.guild!; for (const p of t.slice(1)) expect((await w.call(p.token, "POST", "/guild/act", { a: "join", id })).status).toBe(200); }
    expect((await w.call(A[0].token, "POST", "/guild/act", { a: "create", name: "Again" })).status).toBe(400);
    w.store.players.get(A[1].id)!.save.marks = 500; const d = await w.call(A[1].token, "POST", "/guild/act", { a: "donate", marks: 9999 }); expect((d.body as any).marks).toBe(200); expect((await w.call(A[1].token, "POST", "/guild/act", { a: "donate", marks: 10 })).status).toBe(400); expect((await w.call(A[1].token, "POST", "/guild/act", { a: "upgrade", room: "armory" })).status).toBe(400); expect((await w.call(A[0].token, "POST", "/guild/act", { a: "upgrade", room: "armory" })).status).toBe(200);
    const raid = await w.play(A[1].token, { mode: "raid" }, ["win"]); expect(raid.status).toBe(200); let g = (await w.call(A[1].token, "GET", "/guild")).body as any; expect(g.raid.left).toBe(g.raid.pool - 5000); expect(g.goals[0].n).toBe(1);
    w.at(MON + 3 * 864e5); expect((await turn(w.c)).paired).toBe(1); expect((await turn(w.c)).paired).toBe(0);
    expect((await w.play(A[1].token, { mode: "war", war: 4 }, ["win 40"])).status).toBe(200); g = (await w.call(B[0].token, "GET", "/guild")).body as any; expect(g.war.theirs[4][0].score).toBe(5040); expect(g.war.rival.name).toBe("North Bells");
    for (let i = 0; i < 2; i++) await w.play(A[1].token, { mode: "war", war: 4 }, ["win"]); expect((await w.call(A[1].token, "POST", "/run/start", { mode: "war", war: 4 })).status).toBe(400); expect((await w.call(A[1].token, "POST", "/run/start", { mode: "raid" })).status).toBe(400);
    w.at(MON + 7 * 864e5); expect((await turn(w.c)).turned).toBe(2); g = (await w.call(A[0].token, "GET", "/guild")).body as any; expect(g.rating).toBe(1016); expect(g.war).toBeNull(); expect(((await w.call(A[0].token, "GET", "/board/ladder")).body as any).rows[0].name).toBe("North Bells");
    expect((await w.call(A[0].token, "POST", "/guild/act", { a: "remove", id: A[2].id })).status).toBe(200); expect((await w.call(A[2].token, "POST", "/guild/act", { a: "vote", room: "armory" })).status).toBe(400); expect((await w.call(A[2].token, "GET", "/guild")).body).toBeNull();
  });
  it("pairs a lone guild with a labeled practice one and does not move its rating", async () => {
    const w = world(), P = []; for (let i = 0; i < 3; i++) P.push(await w.join("Cy " + i, 5)); await w.call(P[0].token, "POST", "/guild/act", { a: "create", name: "Alone" }); const id = w.store.players.get(P[0].id)!.guild!; for (const p of P.slice(1)) await w.call(p.token, "POST", "/guild/act", { a: "join", id });
    w.at(MON + 5 * 864e5); await turn(w.c); const g = (await w.call(P[0].token, "GET", "/guild")).body as any; expect(g.war.rival.bot).toBe(true); expect(g.war.rival.name).toMatch(/^Practice:/); expect(g.war.theirs.flat().length).toBeGreaterThan(0); w.at(MON + 7 * 864e5); await turn(w.c); expect(((await w.call(P[0].token, "GET", "/guild")).body as any).rating).toBe(1000);
  });
  it("closes a season after six weeks", async () => { const w = world(), a = await w.join("Ada", 5); await w.call(a.token, "POST", "/guild/act", { a: "create", name: "Six Weeks" }); let s: number | null = null; for (let i = 1; i <= 6; i++) { w.at(MON + i * 7 * 864e5); s = (await turn(w.c)).season; } expect(s).toBe(1); expect(await w.store.meta("season")).toBe("2"); });
  it("two people giving at once both count", async () => { const w = world(), P = []; for (let i = 0; i < 4; i++) P.push(await w.join("Di " + i, 5)); await w.call(P[0].token, "POST", "/guild/act", { a: "create", name: "Busy" }); const id = w.store.players.get(P[0].id)!.guild!; for (const p of P.slice(1)) await w.call(p.token, "POST", "/guild/act", { a: "join", id }); for (const p of P) w.store.players.get(p.id)!.save.marks = 50; const r = await Promise.all(P.map((p) => w.call(p.token, "POST", "/guild/act", { a: "donate", marks: 50 }))); expect(r.every((x) => x.status === 200)).toBe(true); expect((await w.store.guild(id))!.g.fund).toBe(400); });
});

describe("the phone online", () => {
  it("checks every gear and depot change on the server", async () => {
    const w = world(), f = phone(w), { p, save, id } = await f.sign("Ada"); const mine = () => w.store.players.get(id)!.save;
    save.scrap = 1e9; save.settings.text = 1.3; save.tutorial = 1; // the phone can claim anything
    expect(await p.change(save, NO_HALL, "levelItem", 1, 2)).toBe(""); expect(save.items[0].lv).toBe(3); expect(save.scrap).toBe(mine().scrap); expect(save.scrap).toBeLessThan(60); expect(save.settings.text).toBe(1.3); expect(save.tutorial).toBe(1);
    expect(await p.change(save, NO_HALL, "levelItem", 1, 50)).toBe(""); expect(await p.change(save, NO_HALL, "build", "workshop")).toMatch(/more scrap/); expect(await p.change(save, NO_HALL, "build", "toString")).toBe("No such building"); save.scrap = 1e9; expect(await p.change(save, NO_HALL, "buyLook", "bell_ship")).toMatch(/more scrap/); expect(mine().cosmetics.owned).toEqual([]); mine().scrap += 5000; expect(await p.change(save, NO_HALL, "buyLook", "bell_ship")).toBe(""); expect(save.cosmetics.owned).toEqual(["bell_ship"]); expect(save.scrap).toBeLessThan(60); expect(await p.change(save, NO_HALL, "title", "winner")).toMatch(/not earned/);
    for (let i = 0; i < 5; i++) mine().items.push({ ...mine().items[0], id: 20 + i, spent: 0 }); expect(await p.change(save, NO_HALL, "salvageAll", 20, 21, 22, 23, 24, 1)).toBe(""); expect(save.items.length).toBe(4); expect(power(save)).toBe(power(mine()));
  });
  it("says so in plain words when offline, and keeps the menus alive", async () => {
    const w = world(), f = phone(w), { p, save } = await f.sign("Ada"); w.store.players.get(save.id)!.save.lineOpen = 5; expect(await p.act(save, { a: "create", name: "Night Ferry" })).toBe(""); expect((await p.guild())!.name).toBe("Night Ferry");
    f.net.up = false; const before = JSON.stringify(save);
    expect(await p.change(save, NO_HALL, "levelItem", 1)).toBe(OFFLINE); expect(await p.act(save, { a: "donate", marks: 5 })).toBe(OFFLINE); expect(await p.setName(save, "Bea")).toBe(OFFLINE); expect(await p.begin(startRun(save, { mode: "daily", now: MON }))).toMatch(/^You are offline/); await expect(p.board("daily")).rejects.toThrow(OFFLINE);
    expect(await p.triesLeft("daily")).toBeNull(); expect((await p.guild())!.name).toBe("Night Ferry"); expect(p.offline).toBe(true); expect(JSON.stringify(save)).toBe(before); f.net.up = true; await p.board("daily"); expect(p.offline).toBe(false);
  });
  it("keeps a run finished offline and sends it once", async () => {
    const w = world(), f = phone(w), { p, save } = await f.sign("Ada"), run = startRun(save, { mode: "single", now: MON }); expect(await p.begin(run)).toBe(""); applyResult(run, fakeZone(pickOffer(run, 0)), "win"); w.tick(4e5);
    f.net.up = false; const r = await p.submit(run, save, w.now()); expect(r.ok).toBe(false); expect(r.why).toMatch(/kept/); expect(await p.sendWaiting(save, w.now())).toBe(0); f.net.up = true; expect(await p.sendWaiting(save, w.now())).toBe(1); expect(save.stats.runs).toBe(1); expect(await p.sendWaiting(save, w.now())).toBe(0);
    // the answer got lost: the run counted, the ticket is used, and the save still catches up
    const two = startRun(save, { mode: "single", now: MON }); await p.begin(two); applyResult(two, fakeZone(pickOffer(two, 0)), "win"); w.tick(4e5); f.net.lose = true; await p.submit(two, save, w.now()); f.net.lose = false; expect(save.stats.runs).toBe(1); expect(await p.sendWaiting(save, w.now())).toBe(0); expect(save.stats.runs).toBe(2);
  });
  it("pays prizes once per target and gives the title", async () => {
    const w = world(), f = phone(w), { p, save } = await f.sign("Ada"), top = Math.max(...parFor("weekly", parKey("weekly", MON, "tin")).map((x) => x.value)), go = async (n: number) => { const r = startRun(save, { mode: "weekly", now: w.now() }); expect(await p.begin(r)).toBe(""); for (let i = 0; i < 4; i++) { const t = i ? "win" : `win ${n}`; applyResult(r, fakeZone(pickOffer(r, 0), t), t); } w.tick(9e5); return p.submit(r, save, w.now()); };
    const a = await go(top - 1 - 20000); expect(a.prize!.marks).toBe(50); const b = await go(top - 20000); expect(b.prize!.marks).toBe(30); expect(b.prize!.titles).toEqual(["weekly"]); expect(save.cosmetics.title).toBe("weekly"); expect((await go(top)).prize).toBeUndefined();
    expect((await p.board("weekly")).you!.value).toBe(top + 20000); expect(await p.change(save, NO_HALL, "title", "")).toBe(""); expect(save.cosmetics.title).toBe("");
  });
  it("plays back a run whose cards were swapped at a later stop", async () => {
    const w = world(), f = phone(w), { p, save, id } = await f.sign("Ada"); const s = w.store.players.get(id)!.save; s.depot.mast = 7; s.lineOpen = 31; await p.sync(save);
    const run = startRun(save, { mode: "deep", level: 31, now: MON, pact: 2 }), deal = JSON.stringify(run.pact); expect(await p.begin(run)).toBe(""); expect(JSON.stringify(run.pact)).toBe(deal); expect(run.offers[0].spec.odds).toEqual(run.pact!.odds); /* the server deals the same way down */ const cfg = []; for (let i = 0; i < 4; i++) { if (i === 2) expect(rerollRoute(run, 1)).toBe(true); const c = pickOffer(run, run.offers.length - 1); cfg.push(JSON.parse(JSON.stringify(c))); applyResult(run, fakeZone(c), "win"); } w.tick(1e6);
    const r = await p.submit(run, save, w.now()); expect(r.why).toBe(""); expect(save.deepest).toBe(1); const v = await p.board("deep"); expect(v.you!.replay).toBe(true); const back = (await p.replay("deep", v.key, v.you!.id))!; expect(back.inputs).toEqual(["win", "win", "win", "win"]); expect(back.configs).toEqual(cfg); expect(await p.replay("deep", v.key, "nobody")).toBeNull();
  });
});
describe("moving an offline save", () => {
  const day = MON + 200 * 864e5;
  it("lets honest saves through whole, whoever played them", () => {
    for (const [k, m, sk, gs, d] of [["casual", 15, -0.2, 12, 40], ["regular", 45, 0, 18, 90], ["heavy", 120, 0.35, 28, 180], ["solo", 45, 0, 0, 30]] as const) {
      const s = simulate(k, m, sk, gs, d).save; s.created = MON; s.marks = Math.min(s.marks, 300); const own = newSave(77, "Own"), r = moveSave(s, own, day)!;
      expect([k, r.trimmed]).toEqual([k, false]); expect([k, power(r.save)]).toEqual([k, power(s)]); expect(r.save.scrap).toBe(s.scrap); expect(r.save.depot).toEqual(s.depot); expect(r.save.lineOpen).toBe(s.lineOpen); expect(r.save.deepest).toBe(s.deepest);
    }
  });
  it("cuts an edited save down to what its runs could have earned", () => {
    const s = simulate("regular", 45, 0, 18, 10).save, own = newSave(77, "Own"), real = power(s); s.created = MON; for (const i of s.items) { i.tier = 5; i.lv = 60; i.refine = 400; } s.scrap = s.bronze = s.cores = s.marks = s.totalXp = 1e12; s.ringerXp.mara = 1e12; s.lineOpen = 31; s.deepest = 500; s.cosmetics.owned = ["supporter", "title:winner"]; for (const k in s.depot) (s.depot as any)[k] = 10; s.mastery.nailer = 1e9;
    const r = moveSave(s, own, day)!; expect(r.trimmed).toBe(true); expect(r.save.cosmetics.owned.every((x) => /_dawn$/.test(x) && r.save.lineOpen > 25)).toBe(true); /* what line 25 brings, nothing that was only written in */ expect(r.save.deepest).toBeLessThanOrEqual(Math.max(0, s.stats.runs - 30)); expect(power(r.save)).toBeLessThan(real * 3);
    const none = { ...s, stats: { ...s.stats, runs: 0 } }, n = moveSave(none, own, day)!.save; expect(n.lineOpen).toBe(1); expect(power(n)).toBeLessThan(1260); expect(n.scrap).toBeLessThanOrEqual(60); expect(n.totalXp).toBe(0); expect(moveSave("rubbish", own, day)).toBeNull(); expect(moveSave({ ...s, items: [{ id: 1, slot: "tool", tier: 0, lv: 1, refine: 0, set: "longcase", kind: "railgun", spent: 0 }] }, own, day)!.save.items.length).toBe(0);
    const fast = { ...s, created: 0, stats: { ...s.stats, runs: 1e9 } }; expect(moveSave(fast, own, MON)!.save.stats.runs).toBeLessThanOrEqual(140);
  });
  it("works once, survives a lost answer and never makes a second record", async () => {
    const w = world(), f = phone(w); w.at(day); const s: Save = simulate("regular", 45, 0, 18, 20).save; s.created = MON; s.name = "Jack"; s.settings.music = 0.1; const was = power(s); expect(openOnline(f.base, f.kv, f.o)).toBeNull();
    f.net.up = false; expect((await goOnline(f.base, s, f.kv, f.o)).why).toBe(OFFLINE); expect(w.store.players.size).toBe(0); f.net.up = true;
    const a = await goOnline(f.base, s, f.kv, f.o); expect(a.why).toBe(""); expect(a.trimmed).toBe(false); expect(s.id).toMatch(/^p[0-9a-f]{18}$/); expect(power(s)).toBe(was); expect(s.settings.music).toBe(0.1); expect(openOnline(f.base, f.kv, f.o)).not.toBeNull(); expect(f.kv.get("deadbell.save.offline")).toContain("Jack");
    expect((await a.provider!.move(s)).why).toMatch(/already in use/); expect(w.store.players.size).toBe(1);
    const g = phone(w), t: Save = simulate("casual", 15, 0, 0, 9).save; t.created = MON; const real = g.o.fetcher; g.o.fetcher = (async (u: string, o: any) => { const r = await real(u, o); if (String(u).endsWith("/move")) throw new TypeError("lost"); return r; }) as any; // the answer to /move never arrives
    const b = await goOnline(g.base, t, g.kv, g.o); expect(b.why).toBe(""); expect(w.store.players.size).toBe(2); expect(t.id).toMatch(/^p[0-9a-f]{18}$/);
  });
});
describe("running a guild online", () => {
  const act = (w: ReturnType<typeof world>, t: string, b: object) => w.call(t, "POST", "/guild/act", b);
  it("codes, requests, settings and roles", async () => {
    const w = world(), [a, b, c, d, e] = await Promise.all(["Ann", "Bob", "Cat", "Dan", "Eve"].map((n) => w.join(n, 5))); await act(w, a.token, { a: "create", name: "Harbor Lights" }); const id = w.store.players.get(a.id)!.guild!, seen = async (t: string) => (await w.call(t, "GET", "/guild")).body as any;
    expect((await act(w, a.token, { a: "settings", join: "closed", minPower: 9000, motto: 3, banner: { shape: 1, ink: 2, ground: 3, mark: 4 } })).status).toBe(200); expect((await act(w, a.token, { a: "settings", banner: { shape: 99, ink: 0, ground: 0, mark: 0 } })).status).toBe(400); expect((await act(w, a.token, { a: "settings", motto: "<b>" })).status).toBe(400);
    const g = await seen(a.token); expect(g).toMatchObject({ join: "closed", minPower: 9000, motto: 3, banner: { shape: 1, ink: 2, ground: 3, mark: 4 } }); expect(g.code).toMatch(/^[A-Z2-9]{8}$/); expect((await w.call(b.token, "GET", "/guilds")).body).toEqual([]);
    expect((await act(w, b.token, { a: "join", id })).status).toBe(400); expect((await act(w, b.token, { a: "code", code: "WRONG234" })).status).toBe(404); expect((await act(w, b.token, { a: "code", code: ` ${g.code.slice(0, 4).toLowerCase()}-${g.code.slice(4)} ` })).status).toBe(200); expect((await seen(b.token)).code).toBeUndefined();
    expect((await act(w, b.token, { a: "newCode" })).status).toBe(403); expect((await act(w, a.token, { a: "newCode" })).status).toBe(200); expect((await act(w, c.token, { a: "code", code: g.code })).status).toBe(404);
    await act(w, a.token, { a: "settings", join: "request", minPower: 0 }); for (const p of [c, d, e]) expect((await act(w, p.token, { a: "join", id })).body).toMatchObject({ note: "Request sent" }); const list = (await w.call(c.token, "GET", "/guilds")).body as any; expect(list[0].requests.map((r: any) => r.id)).toEqual([c.id]); expect(JSON.stringify(list)).not.toContain('"code"'); expect((await seen(b.token)).requests).toEqual([]);
    expect((await act(w, b.token, { a: "accept", id: c.id })).status).toBe(400); expect((await act(w, a.token, { a: "accept", id: c.id })).status).toBe(200); expect((await seen(c.token)).name).toBe("Harbor Lights"); expect((await act(w, a.token, { a: "decline", id: d.id })).status).toBe(200);
    await act(w, e.token, { a: "create", name: "Elsewhere" }); expect(((await act(w, a.token, { a: "accept", id: e.id })).body as any).why).toMatch(/another guild/); expect((await seen(a.token)).requests).toEqual([]); expect((await seen(e.token)).name).toBe("Elsewhere"); expect((await seen(a.token)).members.length).toBe(3);
    await act(w, a.token, { a: "role", id: b.id, role: "keeper" }); expect((await act(w, a.token, { a: "rename", name: "Mine" })).status).toBe(403); expect((await act(w, b.token, { a: "remove", id: a.id })).status).toBe(200); expect(await seen(a.token)).toBeNull();
    expect(makeCode([0, 1, 2, 3, 4, 5, 6, 255])).toHaveLength(8);
  });
  it("pays war prizes to those who played, once", async () => {
    const w = world(), P = []; for (let i = 0; i < 3; i++) P.push(await w.join("Cy " + i, 5)); await act(w, P[0].token, { a: "create", name: "Alone" }); const id = w.store.players.get(P[0].id)!.guild!; for (const p of P.slice(1)) await act(w, p.token, { a: "join", id });
    w.at(MON + 3 * 864e5); await turn(w.c); for (let i = 0; i < 9; i++) expect((await w.play(P[i % 2].token, { mode: "war", war: i }, ["win 90000"])).status).toBe(i < 6 ? 200 : 400); w.at(MON + 7 * 864e5); await turn(w.c);
    const g = (await w.call(P[0].token, "GET", "/guild")).body as any; expect(Object.keys(g.owed)).toEqual([P[0].id]); expect(g.owed[P[0].id].marks).toBe(WAR_PAY.win); const had = w.store.players.get(P[0].id)!.save.marks; const c = await act(w, P[0].token, { a: "claim" }); expect((c.body as any).marks).toBe(had + 60); expect((c.body as any).cosmetics.owned).toContain("title:war"); expect((await act(w, P[0].token, { a: "claim" })).status).toBe(400); expect((await act(w, P[2].token, { a: "claim" })).status).toBe(400);
  });
  it("a season that closes twice pays and resets once", async () => {
    const w = world(), a = await w.join("Ada", 5); await act(w, a.token, { a: "create", name: "Six Weeks" }); await turn(w.c); const id = w.store.players.get(a.id)!.guild!, g = w.store.gs.get(id)!.g; g.seasonPoints = 90; g.members[0].weeks = 4; w.at(MON + 42 * 864e5); expect((await turn(w.c)).season).toBe(1); await w.store.setMeta("season", "1"); expect((await turn(w.c)).season).toBe(1); expect((await turn(w.c)).season).toBeNull();
    const n = (await w.store.guild(id))!.g; expect(n.season).toBe(2); expect(n.trophies).toEqual([{ season: 1, bracket: "tin", place: 1 }]); expect(n.owed![a.id]).toEqual({ marks: 200, titles: ["winner"], why: ["Number 1 in Tin, season 1"] });
  });
});
