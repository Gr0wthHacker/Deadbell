import { describe, expect, it } from "vitest";
import { handle, turn, type Ctx } from "../server/service";
import { MemoryStore } from "../server/store";
import { runScore, type Run } from "../src/core/route";
import { replay } from "./meta_fake";

const MON = Date.UTC(2026, 11, 28, 12);
function world() {
  const store = new MemoryStore(); let now = MON;
  const c: Ctx = { store, replay, now: () => now, version: "1" };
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
    const s4 = (await w.call(a.token, "POST", "/run/start", { mode: "single" })).body as any; w.tick(3e5); w.c.version = "2"; expect(((await w.call(a.token, "POST", "/run/submit", { ...body, ticket: s4.ticket })).body as any).why).toMatch(/Update/);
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
    const ref = `/replay/${encodeURIComponent(`daily~2026-12-28~all~${a.id}`)}`; expect((await w.call(a.token, "GET", ref)).status).toBe(403); w.tick(864e5); const r = await w.call(a.token, "GET", ref); expect(r.status).toBe(200); expect((r.body as any).inputs).toEqual(["win"]);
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
