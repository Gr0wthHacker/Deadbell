// @vitest-environment jsdom
/** The game from start to finish without the fights: runs cut short, days that turn, two tabs, damaged saves. main.ts itself is running here, with the picture, the sound and the zones left out. */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { LocalProvider, parFor, wonBefore, type KV } from "../src/core/boards";
import { warTally } from "../src/core/guild";
import { newSave, power, type Save } from "../src/core/meta";
import { applyResult, bank, dayKey, pickOffer, startRun, weekKey, type Run } from "../src/core/route";
import { mountGear, mountItem } from "../src/ui/screens/depot";
import { mountRoute } from "../src/ui/screens/play";
import { handle, type Ctx } from "../server/service";
import { Conflict, MemoryStore } from "../server/store";
import { fakeZone, replay } from "./meta_fake";

const g = vi.hoisted(() => ({ zone: null as null | ((cfg: any, d: any) => Promise<any>), zones: 0 }));
vi.mock("three", async (real) => ({ ...(await real<object>()), WebGLRenderer: class { domElement = document.createElement("canvas"); } }));
vi.mock("../src/render/stage", () => ({ Stage: class { onPick = null; lord = {}; motion = true; column = false; set() {} view() {} spin() {} pick() {} render() {} setLeft() {} setFree() {} play() {} at() { return null; } } }));
vi.mock("../src/render/view", () => ({ QUALITY: { low: {}, medium: {}, high: {} }, View: class { resizeTo() {} leave() {} wear() {} } }));
vi.mock("../src/render/pack", () => ({ loadPack: async () => ({}) })); vi.mock("../src/render/crowd", () => ({ loadPeople: async () => ({}), loadFine: async () => {} }));
vi.mock("../src/audio/audio", () => ({ GameAudio: class { volumes = {}; load() { return Promise.resolve(); } play() {} music() {} tune() {} ambience() {} suspend() {} resume() {} unlock() {} sting() {} } }));
vi.mock("../src/play/session", () => ({ playZone: (cfg: any, d: any) => { g.zones++; return g.zone!(cfg, d); } }));

const MON = Date.UTC(2026, 11, 28, 12), DAY = 864e5, KEY = "deadbell.save", RUN = "deadbell.run", wait = (ms = 90) => new Promise((r) => setTimeout(r, ms));
const win = async (c: any) => ({ result: fakeZone(c), inputs: "", left: false }), never = () => new Promise(() => {});
let now = MON, heard: [EventTarget, string, any][] = [], timers: (() => void)[] = [];
const app = () => (window as any).app as import("../src/ui/screens/app").App & { resume?: any }, ui = () => document.getElementById("ui")!, words = () => ui().textContent!.replace(/\s+/g, " "), toast = () => document.getElementById("toast")!.textContent;
const kept = () => JSON.parse(localStorage.getItem(KEY)!) as Save;
function press(q: string | RegExp, where: ParentNode = ui()) { const all = [...where.querySelectorAll("button")], b = all.find((x) => { const t = x.getAttribute("aria-label") ?? x.textContent!; return typeof q === "string" ? t === q || x.textContent === q : q.test(t); }); if (!b) throw new Error(`no ${q} in ${all.map((x) => x.getAttribute("aria-label") ?? x.textContent).join(" | ")}`); expect(b.disabled).toBe(false); b.click(); }
/** Waits for something to happen, however busy the computer is. */
const till = async (f: () => boolean) => { for (let i = 0; i < 250 && !f(); i++) await wait(20); expect(f()).toBe(true); }, comes = async (t: string) => { await till(() => words().includes(t)); };
/** Opens the page, as a new tab would after the last one was closed. */
async function boot() {
  delete (window as any).app;
  for (const [t, n, f] of heard) t.removeEventListener(n, f); heard = []; timers = []; vi.resetModules();
  document.documentElement.className = "still"; document.body.innerHTML = `<canvas id="view"></canvas><div id="ui"></div><div id="play"></div><div id="toast"></div><div id="load"><i></i></div>`;
  await import("../src/main"); await till(() => !!(window as any).app && document.getElementById("load")!.hidden && !!ui().firstChild);
}
const put = (f: (s: Save) => void = () => {}) => { const s = newSave(5, "Jack", MON); s.stats.runs = 3; s.tutorial = 1; s.lineOpen = 5; s.settings.motion = false; f(s); localStorage.setItem(KEY, JSON.stringify(s)); return s; };
beforeEach(() => {
  now = MON; g.zone = win; g.zones = 0; localStorage.clear(); vi.spyOn(Date, "now").mockImplementation(() => now); vi.spyOn(console, "error").mockImplementation(() => {});
  vi.stubGlobal("matchMedia", () => ({ matches: false, addEventListener() {} })); vi.stubGlobal("requestAnimationFrame", (f: (t: number) => void) => setTimeout(() => f(performance.now()), 8)); vi.stubGlobal("setInterval", (f: () => void) => (timers.push(f), 0));
  for (const t of [window, document] as EventTarget[]) { const add = t.addEventListener; vi.spyOn(t, "addEventListener").mockImplementation((n: string, f: any, o?: any) => { heard.push([t, n, f]); add.call(t, n, f, o); }); }
});
afterEach(() => { vi.unstubAllGlobals(); vi.restoreAllMocks(); });

describe("a run that was cut short", () => {
  it("goes on at the next start, and pays once", async () => {
    put(); await boot(); press(/^Ride line 5/); await comes("Stop 1 of 4"); (ui().querySelector(".ride") as HTMLElement).click(); await comes("Stop 2 of 4"); g.zone = never as any; (ui().querySelector(".ride") as HTMLElement).click(); await till(() => g.zones === 2);
    await boot(); expect(words()).toContain("Stop 2 of 4"); const was = kept().scrap; press("Take it home now"); await comes("Home safe"); const paid = kept(); expect(paid.scrap).toBeGreaterThan(was); expect(paid.items.length).toBe(5); expect(paid.stats.runs).toBe(4);
    await boot(); expect(app().resume ?? null).toBeNull(); expect(kept().items.length).toBe(5); expect(kept().scrap).toBe(paid.scrap);
  });
  it("a ranked ride can be started twice, and then says the try is gone", async () => {
    put(); g.zone = never as any; await boot(); app().play({ mode: "daily" }); await till(() => g.zones === 1); await boot(); press(/^Carry on with the Daily Bell/); await till(() => g.zones === 2); await boot(); expect(toast()).toContain("started twice"); expect(app().resume ?? null).toBeNull(); expect(await app().provider.triesLeft("daily", app().save, now)).toBe(0);
  });
  it("a run whose board has closed still pays, but is not ranked", async () => {
    put(); let at = 0; g.zone = ((c: any) => (at++ ? never() : win(c))) as any; await boot(); app().play({ mode: "weekly" }); await comes("Stop 1 of 4"); (ui().querySelector(".ride") as HTMLElement).click(); await comes("Stop 2 of 4"); (ui().querySelector(".ride") as HTMLElement).click(); await till(() => g.zones === 2);
    now += 7 * DAY; await boot(); expect(words()).toContain("That board has closed, but what you earned still counts"); press("Take it home now"); await wait(); expect(kept().stats.runs).toBe(4); expect((await app().provider.board("weekly", app().save, now, 1)).you).toBeNull();
  });
  it("a damaged record is thrown away instead of coming back at every start", async () => {
    const s = put(), r = startRun(s, { mode: "line", level: 5, now }); applyResult(r, fakeZone(pickOffer(r, 0))); r.over = "home"; (r as any).played[0].result = null; localStorage.setItem(RUN, JSON.stringify({ v: 1, who: s.id, practice: false, starts: 0, run: r })); const was = kept();
    await boot(); expect(words()).toContain("Ride line 5"); expect(localStorage.getItem(RUN)).toBe(""); expect(kept().scrap).toBe(was.scrap); expect(kept().stats.runs).toBe(3);
  });
  it("a line can be put off before the first stop", async () => { put(); await boot(); press(/^Ride line 5/); await comes("Not now"); press("Not now"); await comes("Ride line 5"); expect(kept().stats.runs).toBe(3); press(/^Ride line 5/); await comes("Stop 1 of 4"); });
});
describe("tries", () => {
  const guild = async () => { await app().provider.act(app().save, { a: "create", name: "Night Ferry" }, now); await app().reload(); };
  it("a raid try is not lost to a double tap, or while another run is waiting", async () => {
    put(); await boot(); await guild(); const used = () => Object.values(app().guild!.raid!.tries)[0] ?? 0; g.zone = never as any; app().go("raid"); press("Fight"); press("Fight"); await till(() => g.zones === 1); await wait(); expect(used()).toBe(1); expect(g.zones).toBe(1);
    await boot(); expect(app().resume.title).toContain("Guild raid"); app().go("raid"); press("Fight"); await wait(); expect(used()).toBe(1); expect(toast()).toContain("on the way");
  });
  it("the Bell War counts three tries and no more", async () => {
    put(); await boot(); await guild(); now = MON + 3 * DAY; await app().reload(); for (let i = 0; i < 3; i++) { app().go("war", 0); press("Play this stop"); await comes("Back to the Bell War"); press("Back to the Bell War"); await wait(5); expect(words()).toContain("Bell War"); expect(ui().querySelector(".hm")).toBeNull(); } app().go("war", 0); expect(ui().querySelector<HTMLButtonElement>(".main.go")!.disabled).toBe(true); expect(Object.values(app().guild!.war!.tries)).toEqual([3]); expect(warTally(app().guild!.war!).held[0]).toBe("ours");
  });
});
describe("going back", () => {
  const back = () => (window as any).deadbellBack() as boolean, esc = () => document.body.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", code: "Escape", bubbles: true, cancelable: true }));
  it("one screen at a time, an open plate first, and only home lets the app close", async () => {
    put(); await boot(); expect(back()).toBe(false); app().go("gear"); app().go("item", 1); (ui().querySelector(".purse") as HTMLElement).click(); expect(words()).toContain("Raises gear to the next tier"); expect(back()).toBe(true); expect(ui().querySelector(".whatis")).toBeNull(); expect(ui().querySelector(".itemscr")).not.toBeNull();
    expect(back()).toBe(true); expect(ui().querySelector(".gearscr")).not.toBeNull(); esc(); expect(ui().querySelector(".hm")).not.toBeNull(); esc(); expect(ui().querySelector(".hm")).not.toBeNull(); expect(back()).toBe(false);
  });
  it("the browser's Back does the same", async () => { put(); await boot(); app().go("lines"); (ui().querySelector(".mode") as HTMLElement).click(); await wait(20); history.back(); await till(() => !!ui().querySelector(".hm")); });
  it("a fight is paused, and a second press leaves it paused", async () => {
    put((s) => { s.stats.runs = 0; }); let pressed = 0; g.zone = (() => { const p = document.getElementById("play")!; window.addEventListener("keydown", (e) => { if (e.code === "Escape") { pressed++; p.innerHTML = `<div class="over"></div>`; } }); return never(); }) as any; await boot(); press(/^Ride line 5/); await till(() => g.zones === 1); await wait(20); expect(back()).toBe(true); expect(back()).toBe(true); expect(pressed).toBe(1);
  });
  it("a run between stops waits at home, and comes home to where it began", async () => {
    put(); await boot(); app().go("events"); app().play({ mode: "weekly" }); await comes("Stop 1 of 4"); (ui().querySelector(".ride") as HTMLElement).click(); await comes("Stop 2 of 4"); expect(back()).toBe(true); expect(words()).toContain("Carry on with the Weekly Line"); press(/^Carry on/); await comes("Stop 2 of 4"); back(); press("Take it home now"); await comes("Back to Contests"); expect(back()).toBe(true); expect(ui().querySelector("h1")!.textContent).toBe("Contests");
  });
});
describe("from one ride to the next", () => {
  it("the results lead straight into the next line, or into the same one again", async () => {
    put(); await boot(); press(/^Ride line 5/); for (let i = 1; i <= 4; i++) { await comes(i < 4 ? `Stop ${i} of 4` : "The terminus"); (ui().querySelector(".ride") as HTMLElement).click(); } await till(() => !!ui().querySelector(".ride-haul")); press("Ride line 6"); await comes("Stop 1 of 4"); expect(words()).toContain("Line 6");
    g.zone = (async (c: any) => ({ result: fakeZone(c, "lose"), inputs: "", left: false })) as any; (ui().querySelector(".ride") as HTMLElement).click(); await till(() => !!ui().querySelector(".ride-haul")); press(/^Ride again/); await comes("Stop 1 of 4"); expect(words()).toContain("Line 6");
  });
  it("tabs carry a mark for what is new, and lose it when they are opened", async () => { put((s) => { s.scrap = 5000; s.bronze = 400; s.meds = 50; }); await boot(); const dots = () => [...ui().querySelectorAll(".nav button")].filter((b) => b.querySelector(".dot")).map((b) => b.querySelector(".tabname")!.textContent); expect(dots()).toEqual(["Gear", "Depot"]); app().go("gear"); app().go("home"); expect(dots()).toEqual(["Depot"]); await boot(); expect(dots()).toEqual(["Depot"]); app().go("depot"); app().go("home"); expect(dots()).toEqual([]); });
});
describe("said once", () => {
  it("what a material is for, kept in the save", async () => { put((s) => { s.stats.runs = 0; }); await boot(); expect(kept().told).toEqual([]); app().play({ mode: "single", level: 1 }); await comes("Ride line"); await till(() => !!ui().querySelector(".ride-haul")); expect(ui().querySelectorAll(".learn").length).toBeGreaterThan(1); expect(words()).toContain("Raises the level of your gear"); press("Home"); expect(ui().querySelector(".hm")).not.toBeNull(); expect(kept().told).toContain("scrap"); app().play({ mode: "single", level: 1 }); await till(() => !!ui().querySelector(".ride-haul")); expect(words()).not.toContain("Raises the level of your gear"); });
  it("the first building, until the depot has been seen", async () => { put((s) => { s.scrap = 500; s.bronze = 50; }); await boot(); press(/^Build the Workshop/); expect(ui().querySelector(".depotscr")).not.toBeNull(); app().go("home"); expect(ui().querySelector(".glow")).toBeNull(); expect(kept().told).toContain("depot"); });
  it("home turns places into tickets only for what is true today", async () => { put(); await boot(); await wait(); const t = () => { press(/^Today/); const l = [...ui().querySelectorAll(".hm-row.ripe")].map((x) => x.textContent); press("Close"); return l; }; expect(t().join()).toBe("Daily BellSame street for all, 12 h left"); expect(ui().querySelector(".hm-top .newn")!.textContent).toBe("1"); await app().provider.act(app().save, { a: "create", name: "Night Ferry" }, now); await app().reload(); const c = app().save.contracts[0]; app().go("raid"); app().go("home"); await wait(); expect(t().join()).toContain("Raid2 tries left"); expect(c.n).toBe(0); });
});
describe("days and weeks", () => {
  it("a screen left open over midnight shows the new day", async () => {
    put(); await boot(); await app().provider.act(app().save, { a: "create", name: "Night Ferry" }, now); await app().reload(); now = MON + 2.5 * DAY - 36e5; app().go("events"); await wait(); expect(words()).toContain("Not open yet"); now += 2 * 36e5; timers.forEach((f) => f()); await wait(); expect(app().guild!.war).not.toBeNull(); expect(words()).not.toContain("Not open yet: Bell War"); expect([...ui().querySelectorAll("button")].some((b) => b.getAttribute("aria-label") === "See the war: Bell War")).toBe(true);
  });
  const own = async () => { const m = new Map<string, string>(), kv: KV = { get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }, s = newSave(1, "Me"), p = new LocalProvider(kv); s.lineOpen = 9; expect(await p.act(s, { a: "create", name: "Last Bell" }, MON)).toBe(""); return { m, kv, s, p }; };
  it("the rival plays its whole week, even when the game was shut", async () => {
    const { s, p } = await own(), THU = MON + 3 * DAY; const g1 = (await p.guild(s, THU - 12 * 36e5 + 1000))!, w = g1.war!; expect(w.theirs.flat().length).toBe(0); await p.guild(s, MON + 7 * DAY); expect(w.closed).toBe(true); expect(w.theirs.flat().length).toBeGreaterThan(5); expect(g1.log.some((l) => /Lost the Bell War/.test(l.text))).toBe(true);
  });
  it("a clock set back pays nothing twice", async () => {
    const { s, p } = await own(), NEXT = MON + 7 * DAY, r0 = (await p.guild(s, NEXT))!.rating, fund = p["st"].guild!.fund, points = p["st"].guild!.seasonPoints; const g1 = (await p.guild(s, MON + 5 * DAY))!; expect(g1.week).toBe("2026-W53"); expect(g1.owed ?? {}).toEqual({}); expect([g1.rating, g1.fund, g1.seasonPoints]).toEqual([r0, fund, points]); expect((await p.guild(s, NEXT + DAY))!.week).toBe("2027-W01");
  });
  it("Long Night targets pay once a week, whatever bracket they were reached in", async () => {
    const { s, p } = await own(), go = async (sec: number) => { const r = startRun(s, { mode: "night", now: MON }); await p.begin(r, s, MON); applyResult(r, { ...fakeZone(pickOffer(r, 0), "lose"), seconds: sec }); const o = await p.submit(r, s, MON); bank(s, r); return [r.key, o.prize?.marks ?? 0]; };
    const [k1, a] = await go(9999); expect(a).toBe(60); for (const i of s.items) { i.tier = 5; i.lv = 60; } s.ringerXp.mara = 9e5; const [k2, b] = await go(9999); expect(k2).not.toBe(k1); expect(b).toBe(0); expect(wonBefore("night", "night|2026-W53|gold", [])).toBeNull(); expect((await p.board("night", s, MON + 7 * DAY, 1)).you!.value).toBe(9999);
  });
  it("a better run without a record never shows the older one instead", async () => {
    const { m, s, p } = await own(), go = async (n: string, lose = false) => { const r = startRun(s, { mode: "weekly", now: MON }); await p.begin(r, s, MON); if (lose) { m.delete("deadbell.boards.first"); p["first"] = null; } for (let i = 0; i < 4; i++) applyResult(r, fakeZone(pickOffer(r, 0), n), n); await p.submit(r, s, MON); bank(s, r); return (await p.board("weekly", s, MON)).you!.replay; };
    expect(await go("win 10")).toBe(true); expect(await go("win 900", true)).toBe(false);
  });
  it("months of play stay small on the phone", async () => {
    const { m, s, p } = await own(); for (let d = 0; d < 150; d++) { const t = MON + d * DAY; for (const mode of ["daily", "weekly"] as const) { const r = startRun(s, { mode, now: t }); if (await p.begin(r, s, t)) continue; while (!r.over) applyResult(r, fakeZone(pickOffer(r, 0), `win ${d}`), "A".repeat(7000)); await p.submit(r, s, t); bank(s, r); } }
    expect(m.get("deadbell.boards")!.length).toBeLessThan(20_000); expect([...m.values()].reduce((a, v) => a + v.length, 0)).toBeLessThan(700_000); expect((await p.board("daily", s, MON + 149 * DAY)).you!.replay).toBe(true);
  }, 60000);
});
describe("saves", () => {
  it("another tab that saved newer progress is not written over", async () => {
    put(); await boot(); const newer = JSON.stringify({ ...kept(), scrap: 4321 }); localStorage.setItem(KEY, newer); window.dispatchEvent(new StorageEvent("storage", { key: KEY, newValue: newer })); expect(document.getElementById("load")!.textContent).toContain("open in another tab"); app().save.scrap = 1; app().persist(); window.dispatchEvent(new Event("pagehide")); expect(kept().scrap).toBe(4321);
  });
  it("a save that crashes the reader starts a new game and is kept aside", async () => { const s: any = put(); s.contracts = [null, null, null]; localStorage.setItem(KEY, JSON.stringify(s)); await boot(); expect(ui().querySelector(".home")).not.toBeNull(); if (app().save.id !== s.id) { expect(localStorage.getItem(KEY + ".broken")).toBe(JSON.stringify(s)); expect(toast()).toContain("could not be read"); } });
  it("a save from another device leaves this one's guild behind", async () => { const m = new Map<string, string>(), p = new LocalProvider({ get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }), a = newSave(1, "A"), b = newSave(2, "B"); a.lineOpen = b.lineOpen = 5; await p.act(a, { a: "create", name: "Last Bell" }, MON); expect(await p.guild(b, MON)).toBeNull(); expect(await p.act(b, { a: "create", name: "First Bell" }, MON)).toBe(""); expect((await p.guild(b, MON))!.members.some((x) => x.id === b.id)).toBe(true); });
  it("damaged board records do not stop the game", async () => { for (const t of ["{", "[]", '{"v":1}', '{"v":1,"best":null,"tries":3,"guild":{},"rival":[]}']) { const p = new LocalProvider({ get: (k) => (k === "deadbell.boards" ? t : null), set() {} }), s = newSave(1, "A"); expect(await p.guild(s, MON)).toBeNull(); expect(await p.triesLeft("daily", s, MON)).toBe(1); expect((await p.board("daily", s, MON)).rows.length).toBe(3); } });
});
describe("bags", () => {
  const face = (s: Save) => { const said: string[] = [], root = document.createElement("div"), p = new LocalProvider({ get: () => null, set() {} }), a: any = { save: s, provider: p, guild: null, hall: { discount: 0, dmg: 0, hp: 0, bellTime: 0, bellCd: 0, xp: 0, heal: 0, loot: 0, hazard: 0, rerolls: 0 }, now: () => MON, go() {}, persist() {}, async reload() {}, toast: (t: string) => said.push(t) }; return { root, a, said }; };
  it("scrapping a very full bag pays exactly what the button says", async () => { const s = newSave(1, "A"); for (let i = 0; i < 900; i++) s.items.push({ id: 100 + i, slot: "coat", tier: 0, lv: 1, refine: 0, set: "lamplit", kind: "", spent: 0 }); s.nextItem = 2000; const { root, a } = face(s); mountGear(root, a); press("Scrap the weaker", root); const says = Number(/for ([\d,]+) scrap\?/.exec(root.textContent!)![1].replace(",", "")), was = s.scrap; press("Scrap them", root); await wait(5); expect(s.scrap - was).toBe(says); });
  it("levels are only offered for moving when that helps", () => { const s = newSave(1, "A"); s.items[2].lv = 4; s.items.push({ id: 50, slot: "coat", tier: 1, lv: 9, refine: 0, set: "lamplit", kind: "", spent: 0 }, { id: 51, slot: "coat", tier: 0, lv: 2, refine: 0, set: "lamplit", kind: "", spent: 0 }); const { root, a } = face(s); mountItem(root, a, 50); expect(root.textContent).not.toContain("Move your levels here"); mountItem(root, a, 51); expect(root.textContent).toContain("Move your levels here"); });
});
describe("the server", () => {
  const world = async () => { const store = new MemoryStore(), c: Ctx = { store, replay: (q) => replay(q).map((z) => ({ ...z, seconds: 3000 })), now: () => now, version: "1" }, r = (await handle(c, { method: "POST", path: "/account", token: "", ip: "a", body: { name: "Ada" } })).body as any, call = (path: string, body: unknown = {}) => handle(c, { method: "POST", path, token: r.token, ip: "a", body }); return { store, id: r.id as string, call }; };
  /** The next writes of a player's record find that someone else was first. */
  const clash = (store: MemoryStore, n: number) => { const put = store.putPlayer.bind(store); store.putPlayer = async (p) => { if (n-- > 0) throw new Conflict(); return put(p); }; };
  const night = async (w: Awaited<ReturnType<typeof world>>) => { const t = (await w.call("/run/start", { mode: "night" })).body as any; now += 36e5; return (await w.call("/run/submit", { ticket: t.ticket, picked: [0], inputs: ["win 9"] })) as any; };
  it("a run is paid once even when the record changed meanwhile", async () => { const w = await world(); clash(w.store, 1); const r = await night(w); expect(r.status).toBe(200); const s = w.store.players.get(w.id)!.save; expect(s.stats.runs).toBe(1); expect(s.scrap).toBe(r.body.save.scrap); expect(s.marks).toBe(r.body.save.marks); });
  it("Long Night targets pay once a week there too", async () => { const w = await world(); expect((await night(w)).body.prize.marks).toBe(60); const p = w.store.players.get(w.id)!; for (const i of p.save.items) { i.tier = 5; i.lv = 60; } p.save.ringerXp.mara = 9e5; const b = await night(w); expect(b.body.best).toBe(true); expect(b.body.prize).toBeUndefined(); expect(new Set([...w.store.rows.values()].map((r) => r.bracket)).size).toBe(2); });
  it("joining that stopped half way can be finished", async () => {
    const w = await world(), save = w.store.players.get(w.id)!.save; save.lineOpen = 5; expect((await w.call("/guild/act", { a: "create", name: "North Bells" })).status).toBe(200); const g = [...(await w.store.guilds())][0], p = w.store.players.get(w.id)!; p.guild = null; expect((await w.call("/guild/act", { a: "join", id: g.id })).status).toBe(200); expect(w.store.players.get(w.id)!.guild).toBe(g.id); expect((await w.store.guild(g.id))!.g.members.length).toBe(1);
  });
});
