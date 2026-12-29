// @vitest-environment jsdom
/** The bench at home, the people, and what a ride brought home, as the player presses through them. */
import { beforeEach, describe, expect, it } from "vitest";
import { LocalProvider } from "../src/core/boards";
import type { Item } from "../src/core/gear";
import { benchNews, guns } from "../src/core/homebench";
import { JUNK_ROOM, newSave, NO_HALL, power, type Save } from "../src/core/meta";
import { applyResult, bank, pickOffer, startRun, type Haul, type Run } from "../src/core/route";
import { explain, WHY_KEYS } from "../src/ui/explain";
import { idea, racked, weakHand } from "../src/ui/screens/guns";
import { mount, mountHaul, mountRoute, type App, type ScreenId } from "../src/ui/screens/index";
import { gearNow } from "../src/ui/screens/next";
import { fakeZone } from "./meta_fake";

const wait = (ms = 12) => new Promise((r) => setTimeout(r, ms));
let root: HTMLElement, app: App & { said: string[]; at: string; rides: unknown[] };
const gun = (id: number, kind: string, o: Partial<Item> = {}): Item => ({ id, slot: "tool", kind, tier: 0, lv: 1, refine: 0, set: "longcase", spent: 0, found: 2, ...o });
beforeEach(() => {
  localStorage.clear(); document.documentElement.classList.add("still"); /* a first press would only hurry the results along */ const save = newSave(3, "Jack"), m = new Map<string, string>(); save.scrap = 3000; save.stats.runs = 4; save.lineOpen = 4; root = document.createElement("div"); document.body.replaceChildren(root);
  app = { save, provider: new LocalProvider({ get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }), guild: null, hall: NO_HALL, said: [], at: "", rides: [], now: () => 0, go(id: ScreenId, arg?: unknown) { app.at = id; mount(root, app, id, arg); }, play(o) { app.rides.push(o); }, persist() {}, async reload() {}, toast(t) { app.said.push(t); } } as typeof app;
});
const all = () => [...root.querySelectorAll<HTMLButtonElement>("button")], name = (b: Element) => b.getAttribute("aria-label") ?? b.textContent!;
const btn = (r: RegExp) => { const b = all().find((x) => r.test(name(x))); if (!b) throw new Error(`no ${r} in ${all().map(name).join(" | ")}`); return b; };
const has = (r: RegExp) => all().some((x) => r.test(name(x)));
const click = async (r: RegExp) => { btn(r).click(); await wait(); };

describe("the bench at home", () => {
  it("puts both hands first, joins junk to a gun and says what it would make first", async () => {
    app.save.junk = ["battery", "pillow"]; app.save.items.push(gun(20, "scattergun", { lv: 3 })); app.go("bench"); expect(racked(app.save).slice(0, 2).map((i) => i.id)).toEqual([1, 4]); expect(root.querySelectorAll(".hb-gun").length).toBe(3); expect(root.querySelectorAll(".hb-part:not(.empty)").length).toBe(2);
    await click(/^Tin Nailer, level 1/); expect(btn(/^Level up for/)).toBeTruthy(); await click(/^Car battery/); expect(root.querySelector(".hb-res")!.textContent).toContain("Sparking Nailer"); expect(root.querySelector(".hb-bench .vb")!.textContent).toMatch(/Better|Different|About even/); expect(root.querySelectorAll(".hb-bars .mtr").length).toBeGreaterThan(2);
    expect(app.save.junk.length).toBe(2); await click(/^Weld them/); expect(app.save.junk).toEqual(["pillow"]); expect(app.save.items[0].weld).toEqual({ b: null, parts: ["battery"] }); expect(root.textContent).toContain("Welded: ");
  });
  it("joining two guns keeps the one in hand and uses up the other", async () => {
    app.save.items.push(gun(20, "sawcaster", { lv: 6 })); app.go("bench"); await click(/Sawcaster, level 6/); await click(/^Tin Nailer, level 1/); expect(root.textContent).toContain("Uses up both guns"); await click(/^Weld them\. Makes Tin Saw Gun/);
    expect(app.save.items.some((i) => i.id === 20)).toBe(false); expect(app.save.items.find((i) => i.id === 1)).toMatchObject({ lv: 6, weld: { b: "sawcaster" } }); expect(app.save.equipped.tool).toBe(1);
  });
  it("raises a gun, pries junk off, and takes any gun in either hand", async () => {
    app.save.items.push(gun(20, "repeater", { weld: { b: null, parts: ["spring"] } })); app.go("bench", 20); await click(/^Level up for/); expect(app.save.items.find((i) => i.id === 20)!.lv).toBe(2); expect(root.textContent).toContain("Level 2");
    await click(/^Pry off the bed spring/); expect(app.save.junk).toEqual(["spring"]); await click(/^Take .* in hand 2, in place of Crossbow/); expect(app.save.equipped.tool2).toBe(20); await click(/^Take .* in hand 1/); expect([app.save.equipped.tool, app.save.equipped.tool2]).toEqual([20, 1]);
  });
  it("pries off a gun found on a ride with the box full, by making room, and says why when scrap is short", async () => {
    app.save.items.push(gun(20, "nailer", { weld: { b: "sawcaster", parts: ["battery", "disco"] } })); app.save.junk = Array(JUNK_ROOM).fill("spring"); app.save.junk[4] = "vane"; app.save.scrap = 100; app.go("bench", 20);
    await click(/^Pry off the disco ball/); expect(root.querySelector(".sure")!.textContent).toContain("The junk box is full. Sell the bed spring"); expect(app.save.items.find((i) => i.id === 20)!.weld!.parts).toHaveLength(2);
    await click(/^Sell it and pry/); expect(app.save.items.find((i) => i.id === 20)!.weld).toEqual({ b: "sawcaster", parts: ["battery"] }); expect(app.save.junk).toHaveLength(JUNK_ROOM); expect(app.save.junk).toContain("disco"); expect(app.save.junk).toContain("vane"); expect(app.save.scrap).toBe(92);
    app.save.scrap = 3; app.go("bench", 20); app.said.length = 0; const b = btn(/^Pry off the car battery/); expect(b.textContent).toContain("Needs 7 more scrap"); b.click(); await wait(); expect(app.said.join()).toContain("7 more scrap"); expect(app.save.items.find((i) => i.id === 20)!.weld!.parts).toEqual(["battery"]);
  });
  it("scraps the worse guns only after asking once, and never one in hand", async () => {
    const s = app.save; for (const id of [1, 4]) s.items.find((i) => i.id === id)!.lv = 9; s.items.push(gun(20, "nailer"), gun(21, "nailer"), gun(22, "sawcaster", { tier: 2, lv: 20 })); app.go("bench"); await click(/^Scrap the 2 worse guns for/); expect(guns(s).length).toBe(5); expect(btn(/^Scrap them/)).toBeTruthy(); await click(/^Scrap them/); expect(guns(s).map((i) => i.id)).toEqual([1, 4, 22]);
  });
  it("the mark at home counts what is new and goes once the bench was opened", async () => {
    app.save.scrap = 0; app.save.junk = ["saw"]; expect(benchNews(app.save)).toBe(1); app.go("home"); expect(btn(/^Bench, 1 new thing/).querySelector(".newn")!.textContent).toBe("1"); await click(/^Bench/); expect(app.at).toBe("bench"); app.go("home"); expect(name(root.querySelector(".tobench")!)).toBe("Bench"); expect(root.querySelector(".tobench .newn")).toBeNull();
  });
  it("offers a weld worth making and puts both things on the bench with one press", async () => {
    app.save.junk = ["pillow", "anvil"]; const t = idea(app.save)!; expect(t.w.ok).toBe(true); app.go("bench"); await click(/^Try this/); expect(root.querySelector(".hb-bench")!.className).toContain("m-two");
  });
  it("the junk press shows the odds, wants five, gives a gun, and offers a hand for it", async () => {
    app.save.settings.motion = false; app.save.junk = ["saw", "saw", "nails", "disco", "soap", "glue"]; const had = guns(app.save).length; app.go("bench"); await click(/^Junk press/); expect(app.at).toBe("press"); expect(btn(/^Pull the lever/).disabled).toBe(true); await click(/^Disco ball/); expect(root.querySelector(".jp-kin")!.textContent).toMatch(/leans toward/); expect(root.querySelectorAll(".jp-odds li").length).toBeGreaterThan(3); await click(/^Fill the rest/); expect(btn(/^Pull the lever/).disabled).toBe(false);
    await click(/^Pull the lever/); expect(guns(app.save).length).toBe(had + 1); expect(app.save.junk.length).toBe(1); expect(root.querySelector(".jp-made")!.textContent!.length).toBeGreaterThan(8); await click(/in hand 2/); expect(app.save.equipped.tool2).toBe(guns(app.save).at(-1)!.id); expect(app.at).toBe("bench");
  });
  it("the press runs its drum when things may move, and leaving halfway keeps the gun", async () => { document.documentElement.classList.remove("still"); const mm = window.matchMedia; window.matchMedia = (() => ({ matches: false })) as never; app.save.settings.motion = true; try { app.save.junk = ["saw", "saw", "nails", "disco", "soap"]; const had = guns(app.save).length; app.go("press"); await click(/^Fill with/); await click(/^Pull the lever/); expect(root.querySelector(".jp-mach.run")).not.toBeNull(); btn(/^Pull the lever/).click(); await wait(500); expect(guns(app.save).length).toBe(had + 1); expect(root.querySelector(".jp-made")).toBeNull(); root.querySelector<HTMLElement>(".jp-mach")!.click(); expect(root.querySelector(".jp-made")).not.toBeNull(); app.save.junk = ["saw", "saw", "nails", "disco", "soap"]; app.go("press"); await click(/^Saw blade/); await click(/^Fill the rest/); await click(/^Pull the lever/); app.go("home"); await wait(30); expect(guns(app.save).length).toBe(had + 2); expect(app.at).toBe("home"); } finally { window.matchMedia = mm; } });
  it("focus stays on what was pressed", async () => { app.go("bench"); const b = btn(/^Tin Nailer/); b.focus(); b.click(); expect((document.activeElement as HTMLElement).dataset.b).toBe("g1"); });
  it("the first ride of a new player shows none of it", () => { app.save.stats.runs = 0; app.go("home"); expect(root.querySelector(".hm-quick")).toBeNull(); expect(root.querySelector(".matechip")).toBeNull(); });
  it("from home the gear, the store, the guild and the bench are one press away", () => { for (const [r, id] of [[/^Gear$/, "gear"], [/^Store$/, "store"], [/^Guild/, "guild"], [/^Bench/, "bench"]] as const) { app.go("home"); const b = r.source === "^Gear$" || r.source.startsWith("^Guild") ? [...root.querySelectorAll<HTMLElement>(".nav button")].find((x) => r.test(x.textContent!))! : btn(r); b.click(); expect(app.at).toBe(id); } });
});

describe("gear", () => {
  it("a spare gun can go in the weaker hand from its page, and Wear the best knows both", async () => {
    app.save.items.push(gun(20, "repeater", { lv: 9, tier: 1 })); expect(weakHand(app.save).it).toBeTruthy(); const w = gearNow(app); expect(w.wear.map((x) => x.id)).toContain(20); app.go("gear"); const was = power(app.save); await click(/^Wear the best/); expect(power(app.save) - was).toBe(w.worn); expect(Object.values(app.save.equipped).filter((i) => i === 20).length).toBe(1);
    app.save.items.push(gun(21, "arcrod", { weld: { b: null, parts: ["frost"] } })); app.go("item", 21); expect(root.querySelector("h1")!.textContent).toContain("Frosty"); expect(root.querySelector(".bigpic .gunart")).not.toBeNull(); await click(/^Take in hand/); expect(Object.values(app.save.equipped)).toContain(21); await click(/^Open it on the bench/); expect(app.at).toBe("bench");
  });
});

const PEOPLE = [{ id: 1, name: "Ivo", look: "survivor_a", trade: "gunner", lv: 2, xp: 1, rides: 3, hurt: false, line: 2 }, { id: 2, name: "Celia", look: "survivor_b", trade: "medic", lv: 1, xp: 0, rides: 0, hurt: true, line: 3 }] as Save["people"];
describe("people", () => {
  it("lists everyone, says who is hurt, and takes one along or nobody", async () => {
    app.go("people"); expect(root.textContent).toContain("The beds are empty"); app.save.people = structuredClone(PEOPLE); app.go("people"); expect(btn(/^Celia, medic.*Hurt/).disabled).toBe(true); await click(/^Ivo, gunner, level 2/); expect(app.save.crew).toEqual([1]); expect(btn(/^Ivo, gunner, level/).getAttribute("aria-pressed")).toBe("true");
    app.go("home"); expect(name(root.querySelector(".matechip")!)).toContain("Ivo, gunner, rides with you"); app.go("lines"); expect(root.querySelector(".dock .matechip")).not.toBeNull(); const r = startRun(app.save, { mode: "line", level: 1, now: 0 }); mountRoute(root, app, r, () => {}, () => {}); expect(root.querySelector(".crewbar")!.textContent).toContain("IvoReady");
    app.go("people"); await click(/^Everyone stays home/); expect(app.save.crew).toEqual([]); app.go("home"); expect(name(root.querySelector(".matechip")!)).toContain("You ride alone"); app.go("depot"); await click(/^People at the depot/); expect(app.at).toBe("people");
  });
});

/** rides a line with things in the bag and draws what came of it */
function ride(ends: ("win" | "lose")[]): { run: Run; haul: Haul } {
  const s = app.save, run = startRun(s, { mode: "line", level: 1, now: 0 }); for (const e of ends) { const z = fakeZone(pickOffer(run, 0), e), kit = structuredClone(run.kit!); if (!run.stop) { kit.guns = [{ a: "scattergun", b: "burner", parts: ["anvil"] }]; kit.parts = ["glue", "dice"]; } applyResult(run, { ...z, kit, rescued: e === "win" && !run.stop ? 1 : 0 }); }
  const haul = bank(s, run); mountHaul(root, app, run, haul, () => {}); return { run, haul };
}
describe("coming home", () => {
  it("a win shows the found gun with its verdict, the junk and who came along", async () => {
    const { haul } = ride(["win", "win", "win", "win"]); expect(haul.guns.length).toBeGreaterThan(0); const k = root.querySelector(".keep")!; expect(k.textContent).toContain("You kept"); expect(k.querySelector(".vb")).not.toBeNull(); expect(k.textContent).toContain("2 pieces of junk"); expect(k.textContent).toContain(`${haul.people[0].name} came home`);
    const id = haul.guns.find((g) => g.isNew)!.item.id; await click(/^Take .* in hand/); expect(Object.values(app.save.equipped)).toContain(id); expect(k.textContent).toContain("In hand "); await click(/^Bring .* on the next ride/); expect(app.save.crew).toEqual([haul.people[0].id]); await click(/^Open the bench/); expect(root.querySelector(".over1 .benchscr")).not.toBeNull(); expect(root.querySelector(".gone")).toBeNull();
    const order = [...root.querySelector(".ride-haul")!.children].map((e) => e.className); expect(order[0]).toContain("result"); expect(order[1]).toContain("homecome"); expect(root.querySelector(".homecome > .score")).toBeTruthy();
  });
  it("a fall says what stayed behind, that home is safe, and rides again with one press", async () => {
    app.save.junk = ["saw"]; const { haul } = ride(["lose"]); expect(haul.lost.guns.length).toBe(1); expect(root.querySelector(".gone")!.textContent).toContain("2 pieces of junk"); expect(root.querySelector(".kept")!.textContent).toContain("Everything at home is safe"); expect(app.save.junk).toEqual(["saw"]);
    expect(root.querySelectorAll(".lesson .side, .helprow").length).toBe(1); const again = root.querySelector<HTMLElement>(".leave .main")!; expect(again.textContent).toContain("Ride again"); again.click(); expect(app.rides).toEqual([{ mode: "line", level: 1 }]);
  });
});
it("explains the bench, the rack, what is kept, the people and the trades", () => { for (const k of ["word:homebench", "word:rack", "word:junkhome", "word:kept", "word:people", "word:mate", "word:hurt", "trade:gunner", "trade:hauler"]) { expect(WHY_KEYS).toContain(k); expect(explain(k)!.text).not.toMatch(/[—–!]/); } });
