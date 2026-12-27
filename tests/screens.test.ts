// @vitest-environment jsdom
/** Presses the buttons on the guild, contest, board and depot screens and checks what they did. */
import { beforeEach, describe, expect, it } from "vitest";
import { LocalProvider, OFFLINE, type KV } from "../src/core/boards";
import { hallBonus, type Guild } from "../src/core/guild";
import { newSave, NO_HALL, power } from "../src/core/meta";
import { applyResult, bank, pickOffer, startRun } from "../src/core/route";
import { mount, type App, type ScreenId } from "../src/ui/screens/index";
import { fakeZone } from "./meta_fake";

const MON = Date.UTC(2026, 11, 28, 12), DAY = 864e5, wait = () => new Promise((r) => setTimeout(r, 5));
let root: HTMLElement, app: App & { said: string[]; at: ScreenId; played: unknown[] }, now = MON;
async function setup(extra: Partial<App> = {}) {
  const m = new Map<string, string>(), kv: KV = { get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }, provider = new LocalProvider(kv), save = newSave(3, "Jack"); save.lineOpen = 9; save.marks = 200; save.scrap = 5000; root = document.createElement("div"); now = MON;
  app = { save, provider, guild: null, hall: NO_HALL, said: [], at: "home", played: [], now: () => now, go(id, arg) { app.at = id; mount(root, app, id, arg); }, play(o, practice) { app.played.push([o.mode, !!practice]); }, persist() {}, async reload() { app.guild = await provider.guild(save, now); const me = app.guild?.members.find((x) => x.id === save.id); app.hall = app.guild && me ? hallBonus(app.guild, me, now) : NO_HALL; }, toast(t) { app.said.push(t); }, ...extra };
}
const buttons = () => [...root.querySelectorAll("button")], text = () => root.textContent!.replace(/\s+/g, " ");
async function press(label: string | RegExp, nth = 0) { const hit = buttons().filter((b) => { const t = b.getAttribute("aria-label") ?? b.textContent!; return typeof label === "string" ? t === label || b.textContent === label : label.test(t); })[nth]; if (!hit) throw new Error(`no button ${label} in: ${buttons().map((b) => b.getAttribute("aria-label") ?? b.textContent).join(" | ")}`); expect(hit.disabled).toBe(false); hit.click(); await wait(); }
const found = async () => { await app.provider.act(app.save, { a: "create", name: "Night Ferry" }, now); await app.reload(); };
beforeEach(() => setup());

describe("guild screens", () => {
  it("starting one, giving marks and building a room", async () => {
    app.go("guild"); await wait(); (root.querySelector("#guildname") as HTMLInputElement).value = "Night Ferry"; await press("Start"); expect(app.guild!.name).toBe("Night Ferry"); expect(app.at).toBe("guild");
    await press(/^Give 200/); expect(app.save.marks).toBe(0); await press(/^Armory/); await press("Build the Armory"); expect(app.guild!.rooms.armory).toBe(1); expect(text()).toContain("1.2% more damage"); for (let i = 0; i < 6; i++) app.guild!.rooms.armory++; await app.reload(); app.go("guild"); const plus = power(app.save, app.hall) - power(app.save); expect(plus).toBeGreaterThan(0); expect(text()).toContain(`${plus} Power in total`); expect(text()).toContain("Daily Bell and Weekly Line");
  });
  it("settings change the banner, name, motto and door", async () => {
    await found(); app.go("guildset"); const g = app.guild!, save = () => buttons().find((b) => b.textContent === "Save changes")!; expect(save().disabled).toBe(true);
    await press("Pennant"); await press("Star"); await press(/^Ask first/); const f = root.querySelector("#gname") as HTMLInputElement; f.value = "Day Ferry"; f.dispatchEvent(new Event("input")); const m = root.querySelector("#gmotto") as HTMLSelectElement; m.value = "4"; m.dispatchEvent(new Event("change")); expect(root.querySelector(".preview")!.textContent).toBe("Day FerryLead them away"); await press("Save changes");
    expect(app.at).toBe("members"); expect(g).toMatchObject({ name: "Day Ferry", join: "request", motto: 4 }); expect(g.banner).toMatchObject({ shape: 5, mark: 1 }); app.go("guildset"); f.value = ""; const n = root.querySelector("#gname") as HTMLInputElement; n.value = "x"; n.dispatchEvent(new Event("input")); await press("Save changes"); expect(app.said.at(-1)).toMatch(/3 characters/); expect(app.at).toBe("guildset");
  });
  it("requests, roles, and removing only after a second press", async () => {
    await found(); await app.provider.act(app.save, { a: "settings", join: "request" }, now); now += DAY; await app.reload(); const g = app.guild!, was = g.members.length; expect(g.requests.length).toBe(2); app.go("members"); expect(text()).toContain("Practice player");
    await press("Accept"); await press("Decline"); expect(g.members.length).toBe(was + 1); expect(g.requests.length).toBe(0); await press(/^\dBot/); await press("Make Warden"); expect(g.members.some((m) => m.role === "warden")).toBe(true);
    await press(/^\dBot/); await press("Remove"); expect(g.members.length).toBe(was + 1); await press("Cancel"); await press("Remove"); await press("Remove"); expect(g.members.length).toBe(was); await press("Leave this guild"); expect(app.guild).not.toBeNull(); await press("Leave"); expect(app.guild).toBeNull();
  });
  it("a prize is collected once", async () => { await found(); app.guild!.owed = { [app.save.id]: { marks: 60, titles: ["war"], why: ["Won the Bell War"] } }; app.go("guild"); expect(root.querySelector(".nav .dot")).not.toBeNull(); await press("Collect"); expect(app.save.marks).toBe(260); expect(app.save.cosmetics.title).toBe("war"); expect(buttons().some((b) => b.textContent === "Collect")).toBe(false); });
});
describe("contests and boards", () => {
  it("each contest starts from the hub", async () => {
    await found(); app.go("events"); await wait(); for (const [n, m] of [["Ride ranked, 1 try: Daily Bell", "daily"], ["Ride ranked, 3 tries: Weekly Line", "weekly"], ["Ride ranked: Long Night", "night"], ["Fight, 2 tries: Guild raid", "raid"]]) { await press(n); expect(app.played.at(-1)).toEqual([m, false]); } expect(app.guild!.raid!.tries).toEqual({}); /* the ride takes the try when it starts, see flow.test.ts */ await press("See the ladder: Season ladder"); expect(text()).toContain("Practice guild, run by the game");
    now = MON + 3 * DAY; await app.reload(); app.go("events"); await wait(); expect(text()).toContain("run by the game"); await press("See the war: Bell War"); expect(app.at).toBe("war"); expect(text()).toContain("practice guild, run by the game");
    const r = startRun(app.save, { mode: "daily", now }); await app.provider.begin(r, app.save, now); app.go("events"); await wait(); await press("Practice: Daily Bell"); expect(app.played.at(-1)).toEqual(["daily", true]);
  });
  it("Watch shows only when it can work", async () => {
    const r = startRun(app.save, { mode: "daily", now }); await app.provider.begin(r, app.save, now); applyResult(r, fakeZone(pickOffer(r, 0)), "abc"); await app.provider.submit(r, app.save, now); bank(app.save, r); app.go("boards"); await wait(); expect(text()).not.toContain("Watch"); const seen: string[][] = []; app.watch = (...a) => void seen.push(a); app.go("boards", "daily"); await wait(); await press("Watch your run"); expect(seen).toEqual([["daily", "daily|2026-12-28", app.save.id]]); expect((await app.provider.replay("daily", seen[0][1], seen[0][2]))!.inputs).toEqual(["abc"]);
  });
  it("a board that can't load says why and can be tried again", async () => { const real = app.provider.board.bind(app.provider); let down = true; app.provider.board = async (...a) => { if (down) throw new Error(OFFLINE); return real(...a); }; app.go("boards", "daily"); await wait(); expect(text()).toContain(OFFLINE); down = false; await press("Try again"); await wait(); expect(text()).toContain("A target to beat"); });
});
describe("gear and depot go through the provider", () => {
  it("building and leveling up", async () => { app.go("depot"); app.save.bronze = 50; app.go("depot"); await press("Build Workshop"); expect(app.save.depot.workshop).toBe(1); app.go("item", 1); await press(/^Level up for/); expect(app.save.items[0].lv).toBe(2); });
  it("a refusal changes nothing and is shown", async () => { app.provider.change = async () => OFFLINE; app.go("item", 1); await press(/^Level up for/); expect(app.save.items[0].lv).toBe(1); expect(app.said).toEqual([OFFLINE]); });
});
it("the field book shows the streets of each place, unseen ones with their line", () => { app.save.director.seen["l:square"] = 3; app.go("book", "places"); const all = [...root.querySelectorAll(".st1")]; expect([all.length, root.querySelectorAll(".st1:not(.unseen)").length]).toEqual([30, 1]); expect(all.find((x) => x.textContent!.includes("The Night Ferry"))!.textContent).toContain("From line 17"); });
it("no screen uses long dashes or exclamation marks", async () => {
  await found(); const g = app.guild as Guild; g.war = null; now = MON + 3 * DAY; await app.reload(); app.watch = () => {}; app.goOnline = async () => "";
  for (const id of ["home", "lines", "gear", "depot", "ringers", "power", "guild", "findguild", "members", "guildset", "events", "war", "raid", "boards", "contracts", "store", "settings", "profile", "book", "landmarks"] as ScreenId[]) { app.go(id); await wait(); expect([id, /[—–!]|undefined|NaN|\[object/.exec(text())?.[0]]).toEqual([id, undefined]); }
});
