// @vitest-environment jsdom
/** The title screen, the route map, the tickets and coming home. */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { LocalProvider } from "../src/core/boards";
import { newSave, NO_HALL, power } from "../src/core/meta";
import { applyResult, bank, pickOffer, startRun, type Run } from "../src/core/route";
import { LAYOUT } from "../src/core/levels";
import { mountContracts, mountHaul, mountHome, mountLines, mountPower, mountRoute } from "../src/ui/screens/play";
import { evenLine, gearNow, Seen } from "../src/ui/screens/next";
import { mainOf, nearestTo, startPad } from "../src/ui/pad";
import { fakeZone } from "./meta_fake";

const NOW = Date.UTC(2026, 11, 28, 12), wait = (ms = 5) => new Promise((r) => setTimeout(r, ms));
function setup(f: (s: ReturnType<typeof newSave>) => void = () => {}) {
  const m = new Map<string, string>(), save = newSave(3, "Jack"), root = document.createElement("div"), went: unknown[][] = [], played: any[] = []; f(save);
  const app: any = { save, provider: new LocalProvider({ get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }), guild: null, hall: NO_HALL, now: () => NOW, go: (...a: unknown[]) => void went.push(a), play: (o: any, p?: boolean) => void played.push([o, !!p]), persist() {}, async reload() {}, toast() {} };
  const text = () => root.textContent!.replace(/\s+/g, " "), press = (q: string | RegExp) => { const b = [...root.querySelectorAll("button")].find((x) => { const t = x.getAttribute("aria-label") ?? x.textContent!; return typeof q === "string" ? t === q : q.test(t); }); if (!b) throw new Error(`no ${q}: ${[...root.querySelectorAll("button")].map((x) => x.getAttribute("aria-label") ?? x.textContent).join(" | ")}`); b.click(); };
  return { app, save, root, went, played, text, press };
}
const ride = (s: any, zones: string[], o: any = {}): Run => { const run = startRun(s, { mode: "line", now: NOW, seed: 7, ...o }); for (const z of zones) { pickOffer(run, 0); applyResult(run, fakeZone({ ...pickOfferConfig(run) }, z)); } return run; };
const pickOfferConfig = (run: Run): any => ({ spec: run.current!.spec, finds: run.finds, level: run.lv, rerolls: run.rerolls, weapons: run.weapons, bell: run.bell, gadget: run.gadget });

const motion = (on: boolean) => document.documentElement.classList.toggle("still", !on);
beforeEach(() => void motion(false));
describe("title screen", () => {
  it("a rank reward is collected in place, once", async () => {
    const t = setup((s) => { s.stats.runs = 9; s.lineOpen = 9; for (const i of s.items) { i.lv = 9; i.tier = 1; } }), said: string[] = []; t.app.toast = (x: string) => said.push(x); mountHome(t.root, t.app); const was = t.save.scrap; t.press(/^Collect the reward/); t.press(/^Collect the reward/); await wait(20); expect(t.save.scrap).toBeGreaterThan(was); expect(said.length).toBe(1); expect(t.went).toEqual([]); expect(t.root.querySelector(".collect")).toBeNull(); expect(t.root.querySelector(".nextup")).not.toBeNull(); expect(t.root.querySelector(".hm-coins")!.getAttribute("aria-label")).toContain(t.save.scrap.toLocaleString("en-US"));
  });
  it("offers the highest even line when the next one is too hard", () => { const t = setup((s) => { s.stats.runs = 9; s.lineOpen = 12; }); mountHome(t.root, t.app); const l = evenLine(t.app)!; expect(l).toBeLessThan(12); t.press(new RegExp(`^Ride line ${l} instead`)); expect(t.played[0][0]).toEqual({ mode: "line", level: l }); t.save.lineOpen = 1; mountHome(t.root, t.app); expect(t.root.querySelector(".evenline")).toBeNull(); });
  it("the Gear tile adds up everything there is to wear and raise", () => { const t = setup((s) => { s.stats.runs = 3; s.told.push("depot"); s.scrap = 900; s.lineOpen = 4; s.items.push({ id: 90, slot: "coat", tier: 1, lv: 6, refine: 0, set: "lamplit", kind: "", spent: 0 }); }); mountHome(t.root, t.app); const g = gearNow(t.app); expect(g.wear).toEqual([{ slot: "coat", id: 90 }]); expect(g.all).toBeGreaterThan(g.worn); t.press(/^Today/); expect(t.root.querySelector(".hm-sheet")!.textContent).toContain(`+${g.all} Power waits in Gear`); });
  it("a new player sees no contests", () => { const t = setup((s) => { s.stats.runs = 1; }); mountHome(t.root, t.app); expect(t.text()).not.toMatch(/Contests|Daily/); mountLines(t.root, t.app); expect(t.text()).not.toMatch(/Contests|Daily|Weekly/); expect(t.text()).toContain("Single stop"); });
  it("a new player gets one big button and nothing else to choose", () => { const t = setup(); mountHome(t.root, t.app); expect(t.root.querySelector(".nav")).toBeNull(); expect(t.root.querySelectorAll(".hm-q,.hm-alt button").length).toBe(0); t.press(/^Ride line 1\./); expect(t.played[0][0]).toEqual({ mode: "line", level: 1 }); });
  it("later it shows an upgrade only when one can be paid for", () => { const t = setup((s) => { s.stats.runs = 3; s.scrap = 0; s.bronze = 0; }); mountHome(t.root, t.app); expect(t.root.querySelector(".hm-lead.up")).toBeNull(); t.save.scrap = 500; mountHome(t.root, t.app); expect(t.root.querySelector(".hm-lead.up")!.textContent).toMatch(/\+[\d,]+ Power/); });
  it("a run left part way takes over the big button", () => { const t = setup((s) => { s.stats.runs = 3; }); let on = 0; t.app.resume = { title: "Carry on with line 4", sub: "Stop 2 of 4", go: () => on++ }; mountHome(t.root, t.app); t.press(/^Carry on with line 4/); expect([on, t.played.length]).toEqual([1, 0]); });
});
it("the map: a tap opens a ticket, a closed line can't be ridden, the ranked ride waits for the button", async () => {
  const t = setup((s) => { s.lineOpen = 6; s.linesDone = { 1: 9000 }; }); mountLines(t.root, t.app); t.press(/^Line 1,/); expect(t.root.querySelector(".dock")!.textContent).toContain("Best 9,000"); t.press("Ride line 1"); expect(t.played.at(-1)[0].level).toBe(1);
  t.press(/^Line 7, Close of Day, closed/); expect(t.root.querySelector(".dock .main")).toBeNull(); expect(t.root.querySelector(".dock")!.textContent).toContain("Finish line 6 first"); await wait(); t.press(/^Daily Bell/); expect(t.played.length).toBe(1); t.press("Ride ranked, 1 try"); await wait(); expect(t.played.at(-1)).toEqual([{ mode: "daily" }, false]);
});
it("a ticket is taken once, however often it is tapped", () => { const t = setup((s) => { s.lineOpen = 5; }), run = ride(t.save, ["win"]), got: number[] = []; mountRoute(t.root, t.app, run, (i) => got.push(i), () => {}); const b = [...t.root.querySelectorAll<HTMLElement>(".ride")]; b[1].click(); b[0].click(); b[1].click(); expect(got).toEqual([1]); });
it("a ticket names its street, says when it is new, and tells its character and what it teaches", () => {
  const t = setup((s) => { s.lineOpen = 5; }), run = ride(t.save, ["win"]), o = run.offers[0], card = () => t.root.querySelector<HTMLElement>(".ride")!, draw = () => mountRoute(t.root, t.app, run, () => {}, () => {});
  Object.assign(o.spec, { biome: "port", layout: "ferry", mood: "fuel", line: 5, stop: 1, job: "power" }); draw(); expect(card().querySelector(".view > b")!.textContent).toBe("The Night Ferry"); expect(card().querySelector(".spot")!.textContent).toBe("Container Port"); expect(card().querySelector("img")!.getAttribute("src")).toContain("plan_ferry"); expect(card().getAttribute("aria-label")).toContain(LAYOUT.ferry.line); expect([...card().querySelectorAll(".ttag b")].map((x) => x.textContent).slice(0, 2)).toEqual(["Both ends", "Fuel dump"]);
  const more = t.root.querySelector<HTMLElement>(".tmore")!; expect(more.hidden).toBe(true); t.press("Details of The Night Ferry"); expect(more.hidden).toBe(false); expect(more.textContent).toContain("Fuel dump: drums and oil, everywhere"); expect(more.textContent).toContain(LAYOUT.ferry.line); expect(card().querySelector(".newst")).not.toBeNull(); expect(card().getAttribute("aria-label")).toContain("New street");
  t.save.director.seen["l:ferry"] = 2; draw(); expect(card().querySelector(".newst")).toBeNull();
  Object.assign(o.spec, { biome: "oldtown", layout: undefined, mood: undefined, line: 2, stop: 3 }); draw(); expect(card().querySelector(".view > b")!.textContent).toBe("The Square"); expect(card().querySelector(".ttag.fresh")!.textContent).toBe("Hydrant");
  t.save.contracts[0] = { id: "place_oldtown", n: 0 }; draw(); expect(card().querySelector(".pact")!.textContent).toBe("Contract"); t.save.contracts[0] = { id: "place_port", n: 0 }; t.save.contracts = t.save.contracts.slice(0, 1); draw(); expect(card().querySelector(".pact")).toBeNull();
});
describe("coming home", () => {
  const home = (f: (s: any) => void, zones: string[], o: any = {}, leave?: string, odd: (r: Run) => void = () => {}) => { const t = setup(f), run = ride(t.save, zones, o); odd(run); const x = bank(t.save, run); let left = 0; mountHaul(t.root, t.app, run, x, () => left++, undefined, leave); return { ...t, run, x, left: () => left }; };
  it("the big button is the next ride after a win, the same line after a loss, and a contest's own way back", () => {
    let t = home((s) => { s.lineOpen = 5; }, ["win", "win", "win", "win"]); t.press("Ride line 6"); expect(t.played).toEqual([[{ mode: "line", level: 6 }, false]]); expect(t.root.querySelector(".railbox")!.textContent).toContain("Line 6 is open");
    t = home((s) => { s.lineOpen = 5; }, ["win", "lose"]); t.press(/^Ride again: line 5/); expect(t.played[0][0]).toEqual({ mode: "line", level: 5 }); expect(t.root.querySelector(".railbox")).toBeNull();
    t = home((s) => { s.lineOpen = 8; }, ["win", "win", "win", "win"], { level: 3 }); t.press("Ride line 8"); t = home((s) => { s.lineOpen = 5; }, ["win"], { mode: "daily" }, "Back to Contests"); t.press("Back to Contests"); expect([t.left(), t.played.length]).toEqual([1, 0]); expect(() => t.press("Home")).toThrow();
  });
  it("tells stamps, recipes, tricks and where the points came from", () => {
    const t = home((s) => { s.lineOpen = 5; }, ["win", "win", "win", "win"], {}, undefined, (r) => { const q = r.played[1].result; q.welds = ["nailer+sawcaster"]; q.tricks = { house: 2 }; q.parts.kills = 4200; q.parts.job = 900; }), all = t.text();
    expect(all).toContain("New recipeSaw gun"); expect(all).toMatch(/\d+ new stamps?/); expect(all).toContain("Full house x2"); expect(t.root.querySelector(".ptrow")!.textContent).toBe("4,200 kills900 the job");
  });
  it("a closer look at loot opens on top and closes back to the results", () => {
    const t = home((s) => { s.lineOpen = 5; }, ["win", "win", "win", "win"]); document.body.append(t.root); t.press(/Look closer$/); expect(t.root.querySelector(".over1 .itemscr")).not.toBeNull(); expect(t.root.querySelector(".ride-haul .score")).not.toBeNull(); t.press("Close"); expect(t.root.querySelector(".over1")).toBeNull(); expect(t.root.querySelectorAll(".loot").length).toBe(4); expect(t.went).toEqual([]); t.root.remove();
  });
  it("wear the best puts on all of it, and then steps aside", async () => { const t = home((s) => { s.lineOpen = 5; }, ["win", "win", "win", "win"]), was = power(t.save), g = gearNow(t.app).worn; expect(g).toBeGreaterThan(0); t.press(/^Wear the best/); await wait(30); expect(power(t.save) - was).toBe(g); expect(t.root.querySelector<HTMLElement>(".wearbest")!.hidden).toBe(true); });
  it("the best find comes last, beside the one you wear", () => { const t = home((s) => { s.lineOpen = 5; }, ["win", "win", "win", "win"]), l = [...t.root.querySelectorAll(".loot")]; expect(l.map((x) => x.classList.contains("best1"))).toEqual([false, false, false, true]); expect(l[3].textContent).toContain("Yours"); });
  it("a new Ringer can be ridden at once", async () => { const t = home((s) => { s.lineOpen = 2; }, ["win", "win", "win", "win"]); t.press("Ride as Wren"); await wait(); expect(t.save.ringer).toBe("wren"); expect(t.text()).toContain("Riding now"); });
  it("a new player meets one place after each of the first rides, once", () => { const had = new Set<string>(), t = setup(), heads: string[] = []; t.app.once = (k: string) => !had.has(k) && !!had.add(k); for (let i = 0; i < 4; i++) { const run = ride(t.save, ["lose"]); mountHaul(t.root, t.app, run, bank(t.save, run), () => {}); heads.push(t.root.querySelector(".first1 b")?.textContent ?? ""); } expect(heads).toEqual(["Join two guns at the bench", "A scrap shop has opened", "Your field book fills itself", ""]); });
  it("equips from the card and says so", async () => {
    const t = setup((s) => { s.lineOpen = 5; }), run = ride(t.save, ["win", "win", "win", "win"]), x = bank(t.save, run); let left = 0; mountHaul(t.root, t.app, run, x, () => left++); expect(t.root.querySelector(".wait")).toBeNull(); const was = power(t.save); t.press(/^Equip /); await wait(); expect(power(t.save)).toBeGreaterThan(was); expect(t.root.querySelectorAll(".worn").length).toBe(1); expect(t.root.querySelector(".gain .big")!.textContent).toBe(power(t.save).toLocaleString("en-US")); t.press("Home"); expect(left).toBe(1);
  });
  it("with motion on, one tap shows everything at once and does nothing else", () => { motion(true); const t = setup((s) => { s.lineOpen = 5; }), run = ride(t.save, ["win", "win", "win", "win"]), x = bank(t.save, run); document.body.append(t.root); mountHaul(t.root, t.app, run, x, () => {}); expect(t.root.querySelectorAll(".loot.wait").length).toBe(4); (t.root.querySelector(".see1") as HTMLElement).click(); expect(t.root.querySelector(".wait")).toBeNull(); expect(t.went).toEqual([]); expect(t.root.querySelector(".score .big")!.textContent).toBe(x.score.toLocaleString("en-US")); t.root.remove(); });
  it("a loss says what was kept and gives one tip", () => { const t = setup(), run = ride(t.save, ["lose"]), x = bank(t.save, run); mountHaul(t.root, t.app, run, x, () => {}); expect(t.text()).toContain("You keep all experience"); expect(t.root.querySelectorAll(".tip1 h3").length).toBe(1); });
});
it("no odd text on any of them", () => { const t = setup((s) => { s.lineOpen = 31; s.deepest = 2; s.stats.runs = 9; }); for (const f of [mountHome, mountLines, mountPower, mountContracts]) { f(t.root, t.app); expect(/[—–!]|undefined|NaN|\[object/.exec(t.text())).toBeNull(); } });
it("a tab has a mark for what is new, until it has been opened", () => {
  const t = setup((s) => { s.stats.runs = 3; s.lineOpen = 4; s.scrap = 0; s.bronze = 0; s.meds = 0; s.shop.day = "2026-12-28"; }), kept: string[] = [], seen = new Seen(null, (x) => void kept.push(x)), b = () => ["home", "gear", "depot"].filter((x) => seen.badge(t.app, x as any)).join(); expect(b()).toBe("");
  t.save.items.push({ id: 90, slot: "coat", tier: 1, lv: 6, refine: 0, set: "lamplit", kind: "", spent: 0 }); expect(b()).toContain("gear"); seen.open(t.app, "gear"); expect(b()).not.toContain("gear"); expect(new Seen(kept.at(-1)!, () => {}).badge(t.app, "gear")).toBe(false);
  t.save.scrap = 9999; t.save.bronze = 999; t.save.meds = 99; expect(b()).toContain("gear,depot"); seen.open(t.app, "depot"); expect(b()).not.toContain("depot"); t.save.shop.day = "2026-12-27"; expect(b()).toContain("depot"); expect(seen.once("a")).toBe(true); expect(seen.once("a")).toBe(false); expect(new Seen("{bad", () => {}).badge(t.app, "gear")).toBe(true);
});
describe("keys and gamepad", () => {
  const box = (left: number, top: number, w = 50, hh = 50) => ({ left, top, right: left + w, bottom: top + hh });
  it("moves to the nearest control in a direction", () => { const at = box(100, 100), all = [box(100, 200), box(300, 100), box(180, 110), box(0, 0), box(100, 400)]; expect(nearestTo(at, all, "down")).toBe(0); expect(nearestTo(at, all, "right")).toBe(2); expect(nearestTo(at, all, "up")).toBe(3); expect(nearestTo(box(0, 0), all, "left")).toBe(-1); });
  it("starts at the main button, presses, goes back, changes tabs, and stands down in a ride", async () => {
    const root = document.createElement("div"); document.body.append(root); let live = true, back = 0; const hit: string[] = [], pad: any = { connected: true, mapping: "standard", axes: [0, 0], buttons: Array.from({ length: 16 }, () => ({ pressed: false })) };
    const rect = vi.spyOn(HTMLElement.prototype, "getBoundingClientRect").mockImplementation(function (this: HTMLElement) { const y = Number(this.dataset.y ?? 0); return { ...box(0, y), width: 50, height: 50 } as any; }), p = startPad({ root, live: () => live, back: () => void back++, pads: () => [pad] });
    root.innerHTML = `<div class="scr"><button data-y="0">Top</button><button class="main" data-y="100">Go</button><button data-y="200">More</button><nav class="nav"><button class="sel" data-y="300">Ride</button><button data-y="300">Gear</button></nav></div>`; root.addEventListener("click", (e) => hit.push((e.target as HTMLElement).textContent!)); await wait(); expect(mainOf(root)!.textContent).toBe("Go"); expect(document.activeElement!.textContent).toBe("Go"); expect(document.documentElement.classList.contains("keys")).toBe(false);
    let now = 1000; const press = (i: number) => { pad.buttons[i].pressed = true; p.poll((now += 50)); pad.buttons[i].pressed = false; p.poll((now += 50)); }; pad.buttons[0].pressed = true; p.poll(now); expect(hit).toEqual([]); pad.buttons[0].pressed = false; p.poll((now += 50)); press(0); expect(hit).toEqual(["Go"]); press(13); expect(document.activeElement!.textContent).toBe("More"); expect(document.documentElement.classList.contains("keys")).toBe(true); press(1); expect(back).toBe(1); press(5); expect(hit.at(-1)).toBe("Gear");
    const key = (k: string, repeat = false) => { const e = new KeyboardEvent("keydown", { key: k, bubbles: true, cancelable: true, repeat }); document.activeElement!.dispatchEvent(e); return e.defaultPrevented; }; key("ArrowUp"); expect(document.activeElement!.textContent).toBe("Go"); expect(key("Enter", true)).toBe(true); live = false; key("ArrowUp"); press(0); expect(document.activeElement!.textContent).toBe("Go"); expect(hit.length).toBe(2); rect.mockRestore(); root.remove();
  });
});

describe("the thirty lines on screen", () => {
  it("five districts, a button for each line, dark shapes for those not met, and a place to start", () => {
    const t = setup((s) => { s.lineOpen = 12; s.linesDone = { 1: 9000, 8: 41000 }; s.lineMarks = { 1: 7, 8: 1 }; s.book.foe.haulback = 2; }); mountLines(t.root, t.app); expect([...t.root.querySelectorAll(".dist h2")].map((q) => q.textContent)).toEqual(["Near Side", "Tallow End", "The Iron Mile", "Gilt Hill", "The Far End"]); expect(t.root.querySelectorAll(".mrow").length).toBe(30); expect(t.root.querySelectorAll(".mrow.wall").length).toBe(4); expect(t.root.querySelectorAll(".mrow.here").length).toBe(1);
    const row = (l: number) => t.root.querySelectorAll(".mrow")[l - 1]; expect(row(1).querySelector(".fc.red.dark")).toBeNull(); expect(row(2).querySelector(".fc.red.dark")).not.toBeNull(); expect(row(1).classList.contains("full")).toBe(true); expect(row(8).textContent).toContain("41,000"); expect(row(8).textContent).toContain("Hard one"); expect(t.root.querySelector(".dock")!.textContent).toContain("Tower Service"); expect(t.root.querySelectorAll(".dock .mkrows li").length).toBe(3); expect(t.root.querySelector(".tkbox")).toBeNull();
    mountLines(t.root, t.app, 8); expect(t.root.querySelector(".dock")!.textContent).toContain("The Fair"); t.press("Ride line 8"); expect(t.played.at(-1)[0]).toEqual({ mode: "line", level: 8 }); t.press(/^Line 13, Carriage Row, closed/); expect(t.root.querySelector(".dock")!.textContent).toContain("Line 13"); t.save.modes.line = 12; t.save.modes.falls = 2; mountLines(t.root, t.app); expect(t.root.querySelector(".tkbox")!.textContent).toMatch(/Take one of two/);
  });
  it("home names the line, and a win names the next one with what is new there and its marks", () => {
    const t = setup((s) => { s.stats.runs = 9; s.lineOpen = 5; }); mountHome(t.root, t.app); expect(t.root.querySelector(".where")!.textContent).toContain("Sawdust"); const run = ride(t.save, ["win9000", "win9000", "win9000", "win9000"]), h = bank(t.save, run); mountHaul(t.root, t.app, run, h, () => {}); const rail = t.root.querySelector(".railbox")!.textContent!; expect(rail).toContain("Line 6 is open"); expect(rail).toContain("Matinee"); expect(rail).toContain("The Carousel"); expect(t.root.querySelector(".mkwon")!.textContent).toContain("Clear the line");
  });
  it("a fall says what struck, how to answer it, how close it was, and one thing to do", () => {
    const t = setup((s) => { s.stats.runs = 9; s.lineOpen = 5; s.modes.line = 5; s.modes.falls = 1; s.scrap = 9000; }), run = startRun(t.save, { mode: "line", now: NOW, seed: 7 }); for (const z of ["win", "win", "win", "lose"]) { pickOffer(run, 0); const r = fakeZone(pickOfferConfig(run), z); if (z === "lose") { r.by = "haulback"; r.near = 0.8; } applyResult(run, r); } mountHaul(t.root, t.app, run, bank(t.save, run), () => {});
    const x = t.root.querySelector(".fallbox")!.textContent!; expect(x).toContain("The Haulback got you"); expect(x).toContain("Let it charge into a wall"); expect(x).toContain("The Haulback had 20% health left"); expect(x).toContain("sends a box ahead"); expect(t.root.querySelectorAll(".lesson .helprow").length).toBe(1); expect(t.root.textContent).toContain("All experience and gear are yours");
  });
});
describe("home, laid out for a thumb", () => {
  it("everything that left the front is one plate away, and a plate closes", () => {
    const t = setup((s) => { s.stats.runs = 9; s.lineOpen = 9; }); const see = (b: RegExp) => { mountHome(t.root, t.app); t.press(b); return [...t.root.querySelectorAll(".hm-sheet button")].map((x) => x.getAttribute("aria-label") ?? x.textContent!); };
    const menu = see(/^Menu/).join(); for (const w of ["Profile", "Field book", "Scrap shop", "Contracts", "Contests", "Who comes along", "Wardrobe", "Settings"]) expect(menu).toContain(w); t.press(/^Close$/); expect(t.root.querySelector(".hm-sheet")).toBeNull();
    expect(see(/^Today/).join()).toMatch(/Daily Bell/); for (const [b, id] of [[/^Bench/, "bench"], [/Switch character$/, "ringers"], [/^Store$/, "store"], [/^All rides$/, "lines"]] as const) { mountHome(t.root, t.app); t.press(b); expect(String(t.went[t.went.length - 1])).toMatch(id); }
  });
  it("leaves one open part for whoever rides", () => { const t = setup((s) => { s.stats.runs = 9; }); mountHome(t.root, t.app); expect(t.root.querySelectorAll("[data-win]").length).toBe(1); });
});
