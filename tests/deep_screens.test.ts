// @vitest-environment jsdom
/** The Deep Line on screen: the way there from line 30, the three tickets, choosing a depth, and what comes home. */
import { beforeEach, describe, expect, it } from "vitest";
import { LocalProvider } from "../src/core/boards";
import { deepOffers, ODDS } from "../src/core/deep";
import { payWords } from "../src/core/deeppay";
import { newSave, NO_HALL } from "../src/core/meta";
import { applyResult, bank, pickOffer, startRun, type Run } from "../src/core/route";
import { explain } from "../src/ui/explain";
import { mountDeep } from "../src/ui/screens/deep";
import { mountHaul, mountHome, mountLines, mountRoute } from "../src/ui/screens/play";
import { fakeZone } from "./meta_fake";

const NOW = Date.UTC(2026, 11, 28, 12);
beforeEach(() => document.documentElement.classList.add("still"));
function setup(deepest = 0, line = 31) {
  const m = new Map<string, string>(), save = newSave(3, "Jack"), root = document.createElement("div"), went: unknown[][] = [], played: any[] = []; save.lineOpen = line; save.deepest = deepest; save.stats.runs = 200; save.tutorial = 9; save.told = ["scrap", "bronze", "meds", "cores", "marks", "depot"];
  const app: any = { save, provider: new LocalProvider({ get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }), guild: null, hall: NO_HALL, now: () => NOW, go: (...a: unknown[]) => void went.push(a), play: (o: any) => void played.push(o), persist() {}, async reload() {}, toast() {} };
  const all = () => [...root.querySelectorAll("button")], press = (q: RegExp) => { const b = all().find((x) => q.test(x.getAttribute("aria-label") ?? x.textContent!)); if (!b) throw new Error(`no ${q}: ${all().map((x) => x.getAttribute("aria-label") ?? x.textContent).join(" | ")}`); b.click(); }; return { app, save, root, went, played, press, text: () => root.textContent!.replace(/\s+/g, " ") };
}
const ride = (s: any, o: any): Run => { const r = startRun(s, { now: NOW, seed: 7, ...o }); while (!r.over) { pickOffer(r, 0); applyResult(r, fakeZone({ spec: r.current!.spec, finds: r.finds, level: r.lv, rerolls: r.rerolls, weapons: r.weapons, bell: r.bell, gadget: r.gadget } as any)); } return r; };
const plain = (t: string) => { expect(t).not.toMatch(/[\u2013\u2014!]|undefined|NaN|\[object/); };

describe("the Deep Line on screen", () => {
  it("is shut until line 30 is finished, and says so", () => { const t = setup(0, 12); mountDeep(t.root, t.app); expect(t.text()).toContain("Finish line 30"); expect(t.root.querySelector(".dp-offer")).toBeNull(); });
  it("shows three ways down with a name, a line and what each pays, and rides the one that is pressed", () => {
    const t = setup(3); mountDeep(t.root, t.app); const o = deepOffers(t.save.id, 4); expect(t.root.querySelectorAll(".dp-offer").length).toBe(3); for (const q of o) { expect(t.text()).toContain(payWords(q.pays)); for (const k of q.odds) { expect(t.text()).toContain(ODDS[k].name); expect(t.text()).toContain(ODDS[k].line); } } plain(t.text());
    [...t.root.querySelectorAll<HTMLElement>(".dp-offer .main")][1].click(); expect(t.played[0]).toEqual({ mode: "deep", level: 34, pact: 1 });
  });
  it("goes up to any depth already finished, no further down than one more, and says that those have paid", () => { const t = setup(6); mountDeep(t.root, t.app); expect(t.text()).toContain("Depth7"); expect(t.root.querySelector<HTMLButtonElement>('[aria-label="One depth down"]')!.disabled).toBe(true); for (let i = 0; i < 6; i++) t.press(/^One depth up/); expect(t.text()).toContain("Depth1"); expect(t.root.querySelector<HTMLButtonElement>('[aria-label="One depth up"]')!.disabled).toBe(true); expect(t.text()).toContain("You have finished this one"); t.press(/^Ride depth 1/); expect(t.played[0].level).toBe(31); t.press(/your deepest/); expect(t.text()).toContain("Depth7"); });
  it("a landmark depth has its name, who waits and its chest", () => { const t = setup(4); mountDeep(t.root, t.app); expect(t.text()).toContain("The Drowned Platform"); expect(t.text()).toContain("Two bosses wait at the end"); expect(t.text()).toContain("chest"); expect(t.text()).toContain("Low Rider"); plain(t.text()); });
  it("home and the map lead there", () => { const t = setup(); mountHome(t.root, t.app); expect(t.text()).toContain("The Deep Line is open"); t.press(/^Go down/); expect(t.went[0]).toEqual(["deep"]); mountLines(t.root, t.app); t.press(/^Choose a way down/); expect(t.went[1]).toEqual(["deep"]); const u = setup(4); mountHome(u.root, u.app); expect(u.text()).toContain("The Drowned Platform"); plain(u.text()); });
  it("the day line 30 falls the results say where to go", () => { const t = setup(0, 30), r = ride(t.save, { mode: "line", level: 30 }), x = bank(t.save, r); expect(x.opened).toContain("The Deep Line is open"); mountHaul(t.root, t.app, r, x, () => {}); expect(t.text()).toContain("The rails go on, and down"); expect(t.text()).toContain("Go down to depth 1"); t.press(/^Go down$/); expect(t.went).toEqual([["deep"]]); plain(t.text()); });
  it("the results of a depth say what it paid, and offer the next one or the same again", () => {
    const t = setup(4), r = ride(t.save, { mode: "deep", level: 35, pact: 0 }), x = bank(t.save, r); mountHaul(t.root, t.app, r, x, () => {}); expect(t.text()).toContain("Depth 5, The Drowned Platform is yours"); expect(t.text()).toContain("New title: Low Rider"); expect(t.root.querySelector(".np-deep_5")).not.toBeNull(); t.press(/^Choose the next depth/); expect(t.went[0]).toEqual(["deep"]); plain(t.text());
    const q = startRun(t.save, { mode: "deep", level: 36, now: NOW, seed: 2, pact: 2 }); pickOffer(q, 0); applyResult(q, fakeZone({ spec: q.current!.spec, finds: [], level: 0, rerolls: 0, weapons: q.weapons, bell: q.bell, gadget: q.gadget } as any, "lose")); mountHaul(t.root, t.app, q, bank(t.save, q), () => {}); t.press(/^Ride again/); expect(t.played[0]).toEqual({ mode: "deep", level: 36, pact: 2 });
  });
  it("the tickets between stops say what is strange, and every condition can be looked up", () => { const t = setup(9), r = startRun(t.save, { mode: "deep", level: 40, now: NOW, seed: 2, pact: 1 }); mountRoute(t.root, t.app, r, () => {}, () => {}); for (const o of r.pact!.odds) { expect(t.text()).toContain(ODDS[o].name); const e = explain(`odd:${o}`)!; expect(e.text).toContain(ODDS[o].line); expect(e.rows.length).toBe(3); } });
});
