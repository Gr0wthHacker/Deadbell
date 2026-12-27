// @vitest-environment jsdom
/** The title screen, the route map, the tickets and coming home. */
import { beforeEach, describe, expect, it } from "vitest";
import { LocalProvider } from "../src/core/boards";
import { newSave, NO_HALL, power } from "../src/core/meta";
import { applyResult, bank, pickOffer, startRun, type Run } from "../src/core/route";
import { LAYOUT } from "../src/core/levels";
import { mountContracts, mountHaul, mountHome, mountLines, mountPower, mountRoute } from "../src/ui/screens/play";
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
  it("a new player gets one big button and nothing else to choose", () => { const t = setup(); mountHome(t.root, t.app); expect(t.root.querySelector(".nav")).toBeNull(); expect(t.root.querySelectorAll(".tile").length).toBe(0); t.press(/^Ride line 1\./); expect(t.played[0][0]).toEqual({ mode: "line", level: 1 }); });
  it("later it shows an upgrade only when one can be paid for", () => { const t = setup((s) => { s.stats.runs = 3; s.scrap = 0; s.bronze = 0; }); mountHome(t.root, t.app); expect(t.root.querySelector(".tile.lit")).toBeNull(); t.save.scrap = 500; mountHome(t.root, t.app); expect(t.root.querySelector(".tile.lit")!.textContent).toMatch(/\+[\d,]+ Power/); });
  it("a run left part way takes over the big button", () => { const t = setup((s) => { s.stats.runs = 3; }); let on = 0; t.app.resume = { title: "Carry on with line 4", sub: "Stop 2 of 4", go: () => on++ }; mountHome(t.root, t.app); t.press(/^Carry on with line 4/); expect([on, t.played.length]).toEqual([1, 0]); });
});
it("the map: a tap opens a ticket, a closed line can't be ridden, the ranked ride waits for the button", async () => {
  const t = setup((s) => { s.lineOpen = 6; s.linesDone = { 1: 9000 }; }); mountLines(t.root, t.app); t.press(/^Line 1,/); expect(t.root.querySelector(".dock")!.textContent).toContain("Best 9,000"); t.press("Ride line 1"); expect(t.played.at(-1)[0].level).toBe(1);
  t.press(/^Line 7, closed/); expect(t.root.querySelector(".dock .main")).toBeNull(); expect(t.root.querySelector(".dock")!.textContent).toContain("Finish line 6 first"); await wait(); t.press(/^Daily Bell/); expect(t.played.length).toBe(1); t.press("Ride ranked"); await wait(); expect(t.played.at(-1)).toEqual([{ mode: "daily" }, false]);
});
it("a ticket is taken once, however often it is tapped", () => { const t = setup((s) => { s.lineOpen = 5; }), run = ride(t.save, ["win"]), got: number[] = []; mountRoute(t.root, t.app, run, (i) => got.push(i), () => {}); const b = [...t.root.querySelectorAll<HTMLElement>(".ride")]; b[1].click(); b[0].click(); b[1].click(); expect(got).toEqual([1]); });
it("a ticket names its street, says when it is new, and tells its character and what it teaches", () => {
  const t = setup((s) => { s.lineOpen = 5; }), run = ride(t.save, ["win"]), o = run.offers[0], card = () => t.root.querySelector<HTMLElement>(".ride")!, draw = () => mountRoute(t.root, t.app, run, () => {}, () => {});
  Object.assign(o.spec, { biome: "port", layout: "ferry", mood: "fuel", line: 5, stop: 1, job: "power" }); draw(); expect(card().querySelector(".view > b")!.textContent).toBe("The Night Ferry"); expect(card().querySelector(".spot")!.textContent).toBe("Container Port"); expect(card().querySelector("img")!.getAttribute("src")).toContain("plan_ferry"); expect(card().textContent).toContain(LAYOUT.ferry.line); expect(card().textContent).toContain("Fuel dump: drums and oil, everywhere"); expect(card().querySelector(".newst")).not.toBeNull(); expect(card().getAttribute("aria-label")).toContain("New street");
  t.save.director.seen["l:ferry"] = 2; draw(); expect(card().querySelector(".newst")).toBeNull();
  Object.assign(o.spec, { biome: "oldtown", layout: undefined, mood: undefined, line: 2, stop: 3 }); draw(); expect(card().querySelector(".view > b")!.textContent).toBe("The Square"); expect(card().querySelector(".ttag.fresh")!.textContent).toBe("New here: hydrant");
});
describe("coming home", () => {
  it("equips from the card and says so", async () => {
    const t = setup((s) => { s.lineOpen = 5; }), run = ride(t.save, ["win", "win", "win", "win"]), x = bank(t.save, run); let left = 0; mountHaul(t.root, t.app, run, x, () => left++); expect(t.root.querySelector(".wait")).toBeNull(); const was = power(t.save); t.press(/^Equip /); await wait(); expect(power(t.save)).toBeGreaterThan(was); expect(t.root.querySelectorAll(".worn").length).toBe(1); expect(t.root.querySelector(".gain .big")!.textContent).toBe(power(t.save).toLocaleString("en-US")); t.press("Back to the depot"); expect(left).toBe(1);
  });
  it("with motion on, one tap shows everything at once and does nothing else", () => { motion(true); const t = setup((s) => { s.lineOpen = 5; }), run = ride(t.save, ["win", "win", "win", "win"]), x = bank(t.save, run); document.body.append(t.root); mountHaul(t.root, t.app, run, x, () => {}); expect(t.root.querySelectorAll(".loot.wait").length).toBe(4); (t.root.querySelector(".see1") as HTMLElement).click(); expect(t.root.querySelector(".wait")).toBeNull(); expect(t.went).toEqual([]); expect(t.root.querySelector(".score .big")!.textContent).toBe(x.score.toLocaleString("en-US")); t.root.remove(); });
  it("a loss says what was kept and gives one tip", () => { const t = setup(), run = ride(t.save, ["lose"]), x = bank(t.save, run); mountHaul(t.root, t.app, run, x, () => {}); expect(t.text()).toContain("You keep all experience"); expect(t.root.querySelectorAll(".tip h3").length).toBe(1); });
});
it("no odd text on any of them", () => { const t = setup((s) => { s.lineOpen = 31; s.deepest = 2; s.stats.runs = 9; }); for (const f of [mountHome, mountLines, mountPower, mountContracts]) { f(t.root, t.app); expect(/[—–!]|undefined|NaN|\[object/.exec(t.text())).toBeNull(); } });
