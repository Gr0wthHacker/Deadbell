import { describe, expect, it } from "vitest";
import * as G from "../src/core/guild";
import { LocalProvider, BOARDS, parFor, type KV } from "../src/core/boards";
import { eventsNow, prizeSteps } from "../src/core/events";
import { newSave, NO_HALL, power } from "../src/core/meta";
import { applyResult, bank, pickOffer, rerollRoute, startRun } from "../src/core/route";
import { fakeZone } from "./meta_fake";

const MON = Date.UTC(2026, 11, 28, 12), THU = MON + 3 * 864e5, SUN = MON + 6 * 864e5;
const person = (id: string, p = 3000) => ({ id, name: id, power: p, joined: MON - 9 * 864e5, seen: MON, bot: false });
const guild = (id: string, n: number, p = 3000) => { const g = G.newGuild(id, id, person(id + 0, p), MON, "2026-W53"); for (let i = 1; i < n; i++) G.join(g, { id: id + i, name: id + i, power: p, line: 9 }, MON - 9 * 864e5); G.startWeek(g, "2026-W53", MON); return g; };
const mem = (): KV => { const m = new Map<string, string>(); return { get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }; };

describe("members", () => {
  it("roles limit what people can do", () => {
    const g = guild("a", 4);
    expect(G.setRole(g, "a1", "a2", "warden", MON)).not.toBe(""); expect(G.setRole(g, "a0", "a1", "warden", MON)).toBe("");
    expect(G.remove(g, "a1", "a0", MON)).not.toBe(""); expect(G.remove(g, "a2", "a3", MON)).not.toBe(""); expect(G.remove(g, "a1", "a3", MON)).toBe("");
    expect(G.leave(g, "a0", MON)).toBe(""); expect(g.members.find((m) => m.role === "keeper")!.id).toBe("a1"); expect(g.members.filter((m) => m.role === "keeper").length).toBe(1);
  });
  it("holds 30, and respects its door", () => { const g = guild("a", 30); expect(g.members.length).toBe(30); expect(G.join(g, person("z") as any, MON)).not.toBe(""); const h = guild("b", 2); h.join = "request"; expect(G.join(h, { ...person("q"), line: 5 }, MON)).toBe("Request sent"); expect(G.accept(h, "b1", "q", MON)).not.toBe(""); expect(G.accept(h, "b0", "q", MON)).toBe(""); expect(G.join(guild("c", 1), { ...person("q"), line: 2 }, MON)).toMatch(/line 3/); });
  it("an absent Keeper hands over", () => { const g = guild("a", 3); g.members[1].seen = MON + 25 * 864e5; expect(G.checkKeeper(g, MON + 25 * 864e5)).toBe(true); expect(g.members[1].role).toBe("keeper"); expect(g.members.filter((m) => m.role === "keeper").length).toBe(1); });
});
describe("hall", () => {
  it("weekly limit, double marks at first, bonuses near a quarter at the top", () => {
    const g = guild("a", 2); let d = G.donate(g, "a1", 500, 1000, MON); expect(d).toEqual({ why: "", gave: 300, worth: 600 }); expect(G.donate(g, "a1", 10, 1000, MON).gave).toBe(0); expect(G.donate(g, "a0", -50, 1000, MON).gave).toBe(0); expect(G.donate(g, "a0", NaN, 1000, MON).gave).toBe(0);
    for (const r of G.ROOM_IDS) g.rooms[r] = 20; G.startWeek(g, "x", MON); d = G.donate(g, "a1", 100, 1000, MON); expect(d.worth).toBe(100);
    const b = G.hallBonus(g, g.members[0], MON), s = newSave(1, "a"); expect(b.dmg).toBeCloseTo(0.24); expect(power(s, b) / power(s)).toBeCloseTo(1.24, 1);
    const fresh = { ...g.members[0], joined: MON }; expect(G.hallBonus(g, fresh, MON).dmg).toBeCloseTo(0.06); expect(G.hallBonus(null, null, MON)).toBe(NO_HALL);
  });
  it("only leaders build, and only with marks", () => { const g = guild("a", 2); g.fund = 100; expect(G.upgradeRoom(g, "a1", "armory", MON)).not.toBe(""); expect(G.upgradeRoom(g, "a0", "armory", MON)).toBe(""); expect(g.fund).toBe(40); expect(G.upgradeRoom(g, "a0", "armory", MON)).toMatch(/more marks/); });
  it("fills in about five months with 15 members and under three with 30", () => {
    const weeks = (n: number) => { const g = guild("a", n); let w = 0; while (G.hallLevel(g) < 160 && w < 80) { w++; g.fund += n * 300 * (G.hallLevel(g) < 40 ? 2 : 1); for (;;) { const r = [...G.ROOM_IDS].sort((a, b) => g.rooms[a] - g.rooms[b])[0]; if (G.upgradeRoom(g, "a0", r, MON)) break; } } return w; };
    expect(weeks(15)).toBeGreaterThan(17); expect(weeks(15)).toBeLessThan(24); expect(weeks(30)).toBeLessThan(13);
  });
});
describe("Bell War", () => {
  it("both sides get the same nine stops, best three count, three tries each", () => {
    const a = guild("a", 5), b = guild("b", 5); G.startWar(a, b, "2026-W53"); expect(a.war!.pair).toBe(b.war!.pair);
    const s = G.warStops("2026-W53", a.war!.pair, a.war!.bracket); expect(s).toEqual(G.warStops("2026-W53", b.war!.pair, b.war!.bracket)); expect(s.length).toBe(9); expect(s.reduce((n, x) => n + x.points, 0)).toBe(15);
    for (let i = 0; i < 3; i++) expect(G.takeWarTry(a, "a1")).toBe(""); expect(G.takeWarTry(a, "a1")).toMatch(/three/);
    for (let i = 0; i < 5; i++) G.warSubmit(a, b, "a" + i, 4, 1000 + i, MON); for (let i = 0; i < 2; i++) G.warSubmit(b, a, "b" + i, 4, 1600, MON);
    G.warSubmit(a, b, "a0", 4, 10, MON); // a worse score never replaces a better one
    let t = G.warTally(a.war!); expect(G.stopTotal(a.war!.ours[4])).toBe(3009); expect(t.held[4]).toBe("theirs"); expect(G.warTally(b.war!).held[4]).toBe("ours");
    G.warSubmit(a, b, "a4", 4, 9000, MON); t = G.warTally(a.war!); expect(t.held[4]).toBe("ours"); expect(t.ours).toBe(3); expect(t.held[0]).toBeNull();
    const ra = G.closeWar(a, SUN)!, rb = G.closeWar(b, SUN)!; expect(ra.result).toBe(1); expect(rb.result).toBe(0); expect(ra.change + rb.change).toBe(0); expect(G.closeWar(a, SUN)).toBeNull(); expect(G.warSubmit(a, b, "a1", 4, 99999, SUN)).not.toBe("");
  });
  it("pairs inside brackets and gives leftovers a practice rival", () => { const gs = [guild("a", 4, 1200), guild("b", 4, 9000), guild("c", 4, 1500), guild("d", 4, 1800), guild("e", 2, 1800)]; const p = G.pairGuilds(gs); for (const [x, y] of p) if (y) expect(G.guildBracket(x)).toBe(G.guildBracket(y)); expect(p.filter(([, y]) => !y).length).toBe(2); expect(p.flat().some((g) => g?.id === "e")).toBe(false); });
  it("rating favors upsets", () => { expect(G.ratingChange(1000, 1000, 1)).toBe(16); expect(G.ratingChange(1000, 1400, 1)).toBeGreaterThan(25); expect(G.ratingChange(1400, 1000, 1)).toBeLessThan(6); });
});
describe("raid, goals and season", () => {
  it("shared health falls and the tier rises", () => { const g = guild("a", 5), r = g.raid!; expect(G.takeRaidTry(g, "a1", "d")).toBe(""); expect(G.takeRaidTry(g, "a1", "d")).toBe(""); expect(G.takeRaidTry(g, "a1", "d")).not.toBe(""); expect(G.takeRaidTry(g, "a1", "e")).toBe(""); G.raidHit(g, "a1", 1000, MON); expect(r.left).toBe(r.pool - 1000); expect(G.raidHit(g, "a2", r.pool, MON)).toBe(true); expect(g.raidTier).toBe(2); G.turnWeek(g, "2027-W01", MON); expect(g.raid!.tier).toBe(2); expect(g.members[1].weeks).toBe(1); });
  it("goals fit the guild and pay once", () => { const s = guild("a", 3), l = guild("b", 30); expect(l.goals[0].goal).toBeGreaterThan(s.goals[0].goal * 5); const c = { finds: [], level: 0, rerolls: 0, weapons: [], bell: "hand", gadget: null } as any; let done = 0; for (let i = 0; i < 400; i++) done += G.addProgress(s, "a1", fakeZone(c), true, MON).length; expect(done).toBe(5); });
  it("a season crowns each bracket and resets ladders, never halls", () => { const gs = [guild("a", 4, 1200), guild("c", 4, 1500), guild("b", 4, 9000)]; gs.forEach((g, i) => { g.seasonPoints = 100 + i; g.rating = 1300; g.rooms.armory = 7; }); const o = G.closeSeason(gs, 1); expect(o.tin[0].id).toBe("c"); expect(gs[1].trophies[0].place).toBe(1); expect(gs[0].rating).toBe(1150); expect(gs[0].seasonPoints).toBe(0); expect(gs[0].rooms.armory).toBe(7); });
});
describe("on-device boards and practice guilds", () => {
  it("labels every par score and bot", async () => {
    const p = new LocalProvider(mem()), s = newSave(1, "Me"); s.lineOpen = 9;
    for (const b of BOARDS) for (const r of (await p.board(b.id, s, MON)).rows) if (!r.you) { expect(r.par || r.bot).toBe(true); expect(r.name).toMatch(/^(Par|Practice):/); }
    for (const g of await p.guilds(s, MON)) { expect(g.name).toMatch(/^Practice:/); for (const m of g.members) { expect(m.bot).toBe(true); expect(m.name).toMatch(/^Bot /); } }
  });
  it("one ranked daily try, scores kept, hush ranks low noise first", async () => {
    const p = new LocalProvider(mem()), s = newSave(1, "Me"), r = startRun(s, { mode: "daily", now: MON }); expect(await p.begin(r, s, MON)).toBe(""); expect(await p.begin(startRun(s, { mode: "daily", now: MON }), s, MON)).not.toBe(""); expect(await p.begin(startRun(s, { mode: "daily", now: MON + 864e5 }), s, MON + 864e5)).toBe("");
    applyResult(r, fakeZone(pickOffer(r, 0), "win 20000")); const o = await p.submit(r, s, MON); expect(o.best).toBe(true); expect(o.rank).toBe(1); const h = await p.board("hush", s, MON); expect(h.you!.value).toBe(100); expect(h.rows[0].you).toBe(true); expect(h.left).toBe(0);
  });
  it("a whole guild week works alone on the phone", async () => {
    const kv = mem(), p = new LocalProvider(kv), s = newSave(1, "Me"); s.lineOpen = 5; s.marks = 400;
    expect(await p.act(s, { a: "create", name: "Last Bell" }, MON)).toBe(""); expect(await p.act(s, { a: "donate", marks: 400 }, MON)).toBe(""); expect(s.marks).toBe(100); expect(await p.act(s, { a: "upgrade", room: "armory" }, MON)).toBe("");
    expect(await p.act(s, { a: "raidTry" }, MON)).toBe(""); let g = (await p.guild(s, MON))!; const raid = startRun(s, { mode: "raid", now: MON, raid: { bracket: "tin", tier: 1 } }); applyResult(raid, fakeZone(pickOffer(raid, 0))); await p.submit(raid, s, MON); bank(s, raid); g = (await p.guild(s, MON))!; expect(g.raid!.left).toBeLessThan(g.raid!.pool);
    g = (await p.guild(s, THU))!; expect(g.war!.rival.bot).toBe(true); expect(await p.act(s, { a: "warTry", stop: 4 }, THU)).toBe("");
    const stop = G.warStops(g.war!.key, g.war!.pair, g.war!.bracket)[4], w = startRun(s, { mode: "war", now: THU, war: { stop, bracket: g.war!.bracket } }); const c = pickOffer(w, 0); expect(c.spec.seed).toBe(stop.spec.seed); applyResult(w, fakeZone(c, "win 90000")); await p.submit(w, s, THU); g = (await p.guild(s, THU))!; expect(G.warTally(g.war!).held[4]).toBe("ours");
    const again = new LocalProvider(kv); expect((await again.guild(s, SUN))!.rooms.armory).toBe(1); g = (await again.guild(s, MON + 7 * 864e5))!; expect(g.war).toBeNull(); expect(g.week).toBe("2027-W01"); expect(g.log.some((l) => /Bell War/.test(l.text))).toBe(true);
    expect(await again.act(s, { a: "leave" }, SUN)).toBe(""); expect(await again.guild(s, SUN)).toBeNull();
  });
});
describe("running a guild", () => {
  it("settings are the Keeper's, and stay inside the lists", () => {
    const g = guild("a", 3); G.setRole(g, "a0", "a1", "warden", MON); expect(G.setSettings(g, "a1", { motto: 1 })).toMatch(/Keeper/); expect(G.setSettings(g, "a0", { join: "request", minPower: 3500, motto: 2 })).toBe(""); expect(g).toMatchObject({ join: "request", minPower: 3500, motto: 2 }); expect(G.setSettings(g, "a0", { motto: -1 })).toBe(""); expect(G.MOTTOS[g.motto!]).toBeUndefined();
    for (const bad of [{ join: "x" }, { minPower: -1 }, { minPower: NaN }, { motto: 99 }, { motto: 1.5 }, { banner: { shape: 0, ink: 0, ground: 9, mark: 0 } }, { banner: null }]) expect(G.setSettings(g, "a0", bad as any)).not.toBe(""); expect(g.minPower).toBe(3500);
  });
  it("handing over leaves one Keeper, and never a practice player", () => { const g = guild("a", 3); g.members[2].bot = true; expect(G.setRole(g, "a0", "a2", "keeper", MON)).toMatch(/practice/); expect(G.setRole(g, "a0", "a1", "keeper", MON)).toBe(""); expect(g.members.map((m) => m.role)).toEqual(["warden", "keeper", "ringer"]); });
  it("a code opens a closed door but not a full or early one", () => { const g = guild("a", 2); g.join = "closed"; g.minPower = 9000; expect(G.join(g, { ...person("q"), line: 5 }, MON)).not.toBe(""); expect(G.join(g, { ...person("q"), line: 2 }, MON, true)).toMatch(/line 3/); expect(G.join(g, { ...person("q"), line: 5 }, MON, true)).toBe(""); expect(G.join(guild("f", 30), { ...person("q"), line: 5 }, MON, true)).toMatch(/full/); expect(G.readCode(" ab-cd 2345x")).toBe("ABCD2345"); });
  it("room text says what the numbers do", () => {
    const g = guild("a", 1); g.rooms.armory = 7; g.rooms.maproom = 9; const m = { ...g.members[0], joined: MON - 864e5 }, t = G.tenure(m.joined, MON), b = G.hallBonus(g, m, MON);
    expect(G.roomGives("armory", 7, t)).toBe(`${Math.round(b.dmg * 1e4) / 100}% more damage`); expect(G.roomGives("maproom", 9, t)).toBe("1 route reroll a run"); expect(G.roomGives("maproom", 4, 1)).toBe(""); expect(G.roomGives("library", 0, 1)).toBe(""); expect(G.roomNext("maproom", 9)).toBe("One more route reroll"); expect(G.roomNext("maproom", 0)).toMatch(/^5 levels/);
    const step = (id: G.RoomId, k: keyof typeof b, each: number) => { const x = guild("x", 1), y = guild("x", 1); y.rooms[id] = 1; expect(G.hallBonus(y, y.members[0], MON)[k] - G.hallBonus(x, x.members[0], MON)[k]).toBeCloseTo(each / 100, 6); expect(G.roomNext(id, 0)).toContain(`${each}%`); };
    step("armory", "dmg", 1.2); step("infirmary", "hp", 1.2); step("belltower", "bellTime", 0.75); step("belltower", "bellCd", 0.5); step("foundry", "discount", 1); step("library", "xp", 1); step("kitchen", "heal", 1); step("kitchen", "loot", 0.5); step("trophies", "hazard", 0.75);
  });
  it("prizes go to those who took part", () => { const g = guild("a", 4); G.raidHit(g, "a1", 5, MON); G.raidHit(g, "a2", g.raid!.pool, MON); G.raidHit(g, "a3", 5, MON); G.raidHit(g, "a3", 5, MON); expect(Object.keys(g.owed!).sort()).toEqual(["a1", "a2", "a3"]); expect(g.owed!.a3.marks).toBe(G.RAID_PAY); expect(G.claim(g, "a1")!.marks).toBe(50); expect(G.claim(g, "a1")).toBeNull(); expect(G.claim(g, "a0")).toBeNull(); });
  it("seasons follow the calendar", () => { expect(G.seasonAt(MON - 1)).toMatchObject({ n: 1, week: 0 }); expect(G.seasonAt(MON)).toMatchObject({ n: 1, week: 0 }); expect(G.seasonAt(MON + 41 * 864e5)).toMatchObject({ n: 1, week: 5 }); expect(G.seasonAt(MON + 42 * 864e5)).toMatchObject({ n: 2, week: 0 }); });
});
describe("contests", () => {
  const pars = { daily: parFor("daily", "x"), weekly: parFor("weekly", "x"), night: parFor("night", "x") }, on = (t: number, g: G.Guild | null) => eventsNow(t, g, "a0", { daily: 1, weekly: 3 }, pars, (_, v) => String(v));
  it("lists all six every day, with the right ones open", () => {
    for (let d = 0; d < 7; d++) { const t = MON + d * 864e5, g = guild("a", 3); if (d >= 3) G.startWar(g, guild("b", 3), "2026-W53"); const l = on(t, g), open = l.filter((e) => e.open).map((e) => e.id); expect(l.length).toBe(6); expect(open.includes("raid")).toBe(d <= 2); expect(open.includes("war")).toBe(d >= 3); for (const e of l) { expect(e.ms).toBeGreaterThan(0); expect(e.prizes.length).toBeGreaterThan(0); } }
    const wed = on(MON + 2 * 864e5, guild("a", 3)), at = (id: string) => wed.find((e) => e.id === id)!; expect(at("raid").ms).toBe(12 * 36e5); expect(at("war").ms).toBe(12 * 36e5); expect(at("daily").ms).toBe(12 * 36e5); expect(at("weekly").ms).toBe(4.5 * 864e5); expect(at("season").ms).toBe(39.5 * 864e5);
  });
  it("beating a target pays marks and never strength", async () => {
    const p = new LocalProvider(mem()), s = newSave(1, "Me"), steps = prizeSteps("daily", parFor("daily", "daily|2026-12-28")), r = startRun(s, { mode: "daily", now: MON }); await p.begin(r, s, MON); applyResult(r, fakeZone(pickOffer(r, 0), `win ${steps[2].target}`)); const pw = power(s), o = await p.submit(r, s, MON); expect(o.prize).toEqual({ marks: 40, titles: ["daily"], why: ["Top target beaten"] }); expect(s.marks).toBe(40); expect(s.cosmetics.owned).toEqual(["title:daily"]); expect(power(s)).toBe(pw);
  });
});
describe("on this device", () => {
  it("keeps the best run for watching, with the setups exactly as played", async () => {
    const kv = mem(), p = new LocalProvider(kv), s = newSave(1, "Me"); let cfg: unknown[] = [];
    const go = async (n: number) => { const r = startRun(s, { mode: "weekly", now: MON }), c: unknown[] = []; expect(await p.begin(r, s, MON)).toBe(""); for (let i = 0; i < 4; i++) { const x = pickOffer(r, 0); c.push(JSON.parse(JSON.stringify(x))); applyResult(r, fakeZone(x, i ? "win" : `win ${n}`), `t${n}.${i}`); } await p.submit(r, s, MON); bank(s, r); return c; };
    await go(100); cfg = await go(900); await go(50); const v = await new LocalProvider(kv).board("weekly", s, MON); expect(v.you!.replay).toBe(true); const b = (await p.replay("weekly", v.key, v.you!.id))!; expect(b.inputs[0]).toBe("t900.0"); expect(b.configs).toEqual(cfg); expect(await p.replay("daily", "daily|none", "x")).toBeNull(); expect((await p.board("weekly", s, MON + 7 * 864e5, 1)).you!.value).toBe(v.you!.value);
  });
  it("finds the setups when route cards were swapped", async () => {
    const p = new LocalProvider(mem()), s = newSave(1, "Me"); s.lineOpen = 31; s.depot.mast = 7; const r = startRun(s, { mode: "deep", level: 31, now: MON }), c: unknown[] = []; await p.begin(r, s, MON); for (let i = 0; i < 4; i++) { if (i === 1) expect(rerollRoute(r, 1)).toBe(true); const x = pickOffer(r, i % r.offers.length); c.push(JSON.parse(JSON.stringify(x))); applyResult(r, fakeZone(x)); } await p.submit(r, s, MON); const v = await p.board("deep", s, MON); expect((await p.replay("deep", v.key, s.id))!.configs).toEqual(c);
  });
  it("never lets kept runs fill the phone", async () => { const kv = mem(), p = new LocalProvider(kv), s = newSave(1, "Me"); for (let d = 0; d < 6; d++) { const t = MON + d * 864e5, r = startRun(s, { mode: "daily", now: t }); await p.begin(r, s, t); applyResult(r, fakeZone(pickOffer(r, 0)), "A".repeat(d === 5 ? 500_000 : 180_000)); await p.submit(r, s, t); bank(s, r); } expect(kv.get("deadbell.boards.runs")!.length).toBeLessThan(600_001); expect((await p.board("daily", s, MON + 4 * 864e5)).you!.replay).toBe(true); expect((await p.board("daily", s, MON + 5 * 864e5)).you!.replay).toBe(false); });
  it("practice players join, ask or stay away as the door says, and always say what they are", async () => {
    const p = new LocalProvider(mem()), s = newSave(1, "Me"); s.lineOpen = 5; await p.act(s, { a: "create", name: "Last Bell" }, MON); let g = (await p.guild(s, MON))!; expect(g.members.length).toBe(3); expect((await p.guild(s, MON))!.members.length).toBe(3);
    await p.act(s, { a: "settings", join: "request" }, MON); g = (await p.guild(s, MON + 864e5))!; expect(g.requests.length).toBe(2); expect(await p.act(s, { a: "accept", id: g.requests[0].id }, MON + 864e5)).toBe(""); expect(await p.act(s, { a: "decline", id: g.requests[0].id }, MON + 864e5)).toBe(""); expect(g.requests).toEqual([]); expect(g.members.length).toBe(4); await p.act(s, { a: "settings", join: "closed" }, MON + 864e5); g = (await p.guild(s, MON + 2 * 864e5))!; expect(g.members.length).toBe(4);
    for (const m of g.members) if (m.id !== s.id) { expect(m.bot).toBe(true); expect(m.name).toMatch(/^Bot \d+$/); } expect(new Set(g.members.map((m) => m.name)).size).toBe(4); expect(await p.act(s, { a: "remove", id: g.members[1].id }, MON + 2 * 864e5)).toBe(""); expect(await p.act(s, { a: "code", code: "ABCD2345" }, MON)).toMatch(/guild|online/);
    expect(g.members.some((m) => m.bot && m.marksWeek > 0)).toBe(true); expect(g.owed ?? {}).not.toHaveProperty(g.members[1].id);
  });
});
