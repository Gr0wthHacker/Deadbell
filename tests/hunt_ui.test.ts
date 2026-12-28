// @vitest-environment jsdom
/** Presses every button of the menus from many saves, and the presses in the street that once did nothing or said nothing. */
import { readFileSync } from "node:fs";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { crawl, MENUS, ride, RIDES, SAVES, wait, world } from "../tools/crawl_ui";
import { B } from "../src/core/contract";
import { defaultSettings } from "../src/core/meta";
import { NO_INPUT } from "../src/core/replay";
import { Sim } from "../src/core/sim";
import { Hud } from "../src/play/hud";
import { Controls } from "../src/play/input";
import { refusal } from "../src/play/refuse";
import { playZone } from "../src/play/session";
import { pauseSheet } from "../src/play/sheets";
import { are, nShort } from "../src/ui/screens/dom";
import { mountHaul, mountRingers, mountRoute } from "../src/ui/screens/index";
import { setup } from "./play_kit";

HTMLCanvasElement.prototype.getContext = (() => null) as never;
const still = (on: boolean) => document.documentElement.classList.toggle("still", on), named = (r: ParentNode, q: RegExp) => [...r.querySelectorAll<HTMLButtonElement>("button")].find((b) => q.test(b.getAttribute("aria-label") ?? b.textContent!))!;
beforeEach(() => { still(true); document.body.innerHTML = ""; vi.stubGlobal("matchMedia", () => ({ matches: false, addEventListener() {}, removeEventListener() {} })); });

describe("every button in the menus", () => {
  it("does something, breaks nothing, and every screen has a way on", async () => {
    const until = Date.now() + 18000; let presses = 0;
    for (const [save, only] of [["five", ["home", "bench", "press", "shop", "ringers"]], ["fresh", ["home", "lines", "settings"]], ["late", ["gear", "depot", "people", "sides", "store"]], ["broke", ["bench", "item", "power", "season"]], ["rich", ["press", "contracts", "wardrobe"]]] as const) {
      const r = await crawl(save, MENUS.filter(([n]) => (only as readonly string[]).includes(n)), { depth: 2, states: 3, ever: 1, same: 1, until }); presses += r.presses; expect(r.found, save).toEqual([]);
    }
    const r = await crawl("five", RIDES, { depth: 1, states: 1, until: until + 5000 }); expect(r.found.filter((q) => q.kind !== "trapped")).toEqual([]); expect(presses + r.presses).toBeGreaterThan(60);
  }, 60000);
});
describe("the menus say what is so", () => {
  it("a ride can be ended on the tickets with motion off: the second press counts", async () => {
    for (const on of [true, false]) { still(on); const w = await world(SAVES.five()), run = ride(w.app.save, ["win"]); let home = 0; mountRoute(w.root, w.app, run, () => {}, () => home++); const b = named(w.root, /^End the ride here/); b.click(); await wait(5); expect(b.textContent).toBe("Tap again to end the ride"); expect(home).toBe(0); b.click(); expect(home).toBe(1); }
  });
  it("a character on sale who was never tried is not said to have had the free ride", async () => {
    const w = await world(SAVES.five()), run = ride(w.app.save, ["win"]), draw = () => mountRingers(w.root, w.app, "cass", { run, back() {} }); draw(); expect(w.root.textContent).not.toContain("You have had your free ride"); expect(w.root.textContent).toContain("You can try them for one ride"); w.app.save.tried = ["cass"]; draw(); expect(w.root.textContent).toContain("You have had your free ride");
  });
  it("boots are, a coat is, and big numbers are short", async () => {
    expect(["Bronze pit boots", "Iron soft shoes", "New soles", "Gold watch coat"].map(are)).toEqual(["are", "are", "are", "is"]); expect([999, 21000, 128_400, 9_876_543, 999_999].map(nShort)).toEqual(["999", "21,000", "128K", "9.8M", "999K"]);
    const w = await world(SAVES.rich()); w.app.go("home"); expect(w.root.querySelector(".hm-coins b")?.textContent ?? w.root.querySelector(".hm-coins")!.textContent).toContain("9.8M");
  });
  it("Today and Menu stand picture over word on an upright phone, so the bar fits", () => {
    const css = readFileSync("src/ui/look-home.css", "utf8"); expect(css).toMatch(/@media \(max-aspect-ratio: 1\/1\) \{ \.scr \.hm-top:not\(\.alone\) \{ flex-direction: column;/);
    // the widths of the letters at each size, icon, Power, scrap, two buttons and the gaps
    const digits = (t: string, px: number) => [...t].reduce((a, c) => a + (c === "," ? 0.21 : 0.445) * px, 0), bar = (vw: number, t: number) => { const s = vw < 350, m = vw < 380, a = Math.min(t, 1.12); return (s ? 34 : m ? 42 : 50) + 7 + digits("12,345", s ? 26 : m ? 30 : 34 * Math.min(t, 1.1)) + (s ? 34 : 42) + digits("84,978", (s ? 17 : 19) * a) + 2 * (12 + 2.1 * 15 * a) + 4 * (m ? 5 : 7) + 18; };
    for (const vw of [320, 360, 375, 390, 412]) for (const t of [1, 1.3]) expect(bar(vw, t), `${vw} ${t}`).toBeLessThanOrEqual(vw + 1);
  });
  it("on a phone held sideways the big button is one line, so the dock stays clear of the reward to collect", async () => {
    const css = readFileSync("src/ui/look-home.css", "utf8"), m = css.slice(css.lastIndexOf("@media")); expect(m).toMatch(/max-height: 500px/); expect(m).toMatch(/\.hm-ride \.hm-nm, \.scr\.hm > \.nextup\.due small \{ display: none; \}/); const w = await world(SAVES.late()); w.app.go("home"); expect(w.root.querySelector(".hm-ride .hm-nm")!.textContent).toBe("Lights Out. "); expect(w.root.querySelector(".hm-words small")!.textContent).toMatch(/^Lights Out\. Reckless, needs [\d,]+ Power$/);
  });
  it("coming home", async () => { const w = await world(SAVES.five()), run = ride(w.app.save, ["win", "win", "win", "win", "win"]); const { bank } = await import("../src/core/route"); mountHaul(w.root, w.app, run, bank(w.app.save, run, w.app.hall), () => {}); expect(w.root.textContent).not.toMatch(/gear is yours|(shoes|boots) adds/); });
});

const street = (o: Parameters<typeof setup>[3] = {}, job: Parameters<typeof setup>[1] = "power") => { const s = new Sim(setup(77, job, [], o, 9)); s.foes.length = 0; return s; };
describe("a press in the street that can't work says why", () => {
  it("the big move, the bench, reloading and the gadget", () => {
    const s = street(); s.toll = 0.4; expect(refusal(s, "toll")![0]).toBe("Your big move is not ready"); s.toll = 1; expect(refusal(s, "toll")).toBeNull(); expect(refusal(s, "bench")).toBeNull(); expect(refusal(s, "reload")).toBeNull();
    s.carry = true; for (const k of ["toll", "bench", "reload", "gadget"] as const) expect(refusal(s, k)![1]).toContain("Dash"); // and a dash does drop it
    s.step({ ...NO_INPUT, b: B.dash, dir: 0, mag: 2 }); expect(s.carry).toBe(false);
    s.gadget = "medkit"; s.gadgets = 1; expect(refusal(s, "gadget")![0]).toBe("You are at full health"); s.hp = s.maxHp / 2; expect(refusal(s, "gadget")).toBeNull(); s.gadgets = 0; expect(refusal(s, "gadget")![0]).toBe("No more of these");
  });
  it("nothing is refused that the street would have done", () => { const s = street(); s.toll = 1; expect(refusal(s, "toll")).toBeNull(); s.step({ ...NO_INPUT, pick: 7, aim: 0 }); expect(s.toll).toBe(0); expect(refusal(s, "bench")).toBeNull(); s.step({ ...NO_INPUT, pick: 7, aim: 1 }); expect(s.bench).toBe(true); });
  /** a whole street with the picture and the sound left out, a frame at a time */
  const live = (cfg: ReturnType<typeof setup>, watch?: { title: string; inputs: string }) => {
    let raf: ((t: number) => void) | null = null, now = performance.now(), sim!: Sim; vi.stubGlobal("requestAnimationFrame", (f: (t: number) => void) => { raf = f; return 1; }); vi.stubGlobal("cancelAnimationFrame", () => { raf = null; });
    const any = (o: object): any => new Proxy(o, { get: (t: any, k) => (k in t ? t[k] : typeof k === "string" ? (t[k] = vi.fn(() => undefined)) : undefined) }), view = any({ width: 390, height: 844, lord: {}, r: { domElement: document.createElement("canvas") }, setZone: (s: Sim) => { sim = s; }, project: (x: number, y: number) => ({ x: 195 + (x - sim.x) * 30, y: 380 + (y - sim.y) * 26 }), pick: () => ({ x: 0, y: 0 }) }), root = document.createElement("div"); document.body.append(root);
    const done = playZone(cfg, { root, view, audio: any({ volumes: {} }), set: { ...defaultSettings(), autoTouch: true, autoKeys: true }, teach: false, met: [], onMet() {}, onTaught() {}, autoQuality: false, saveSettings() {}, watch }), frames = (k = 1) => { for (let i = 0; i < k; i++) { const f = raf; raf = null; f?.((now += 34)); } }, key = (code: string) => { window.dispatchEvent(new KeyboardEvent("keydown", { code, key: code, cancelable: true })); window.dispatchEvent(new KeyboardEvent("keyup", { code, key: code })); };
    return { sim, root, done, frames, key, said: () => root.querySelector(".call")!.textContent ?? "" };
  };
  it("by key and by button alike, and it is on screen", () => {
    for (const how of ["key", "button"] as const) { const q = live(setup(77, "power", [], {}, 9)); q.sim.foes.length = 0; q.frames(70); /* the street has been named */ q.sim.toll = 0; if (how === "key") q.key("KeyV"); else named(q.root, /^Big move/).click(); q.frames(4); expect(q.said(), how).toContain("Your big move is not ready"); q.sim.carry = true; q.frames(90); if (how === "key") q.key("KeyT"); else named(q.root, /^Weld bench/).click(); q.frames(6); expect(q.said(), how).toContain("Your hands are full"); q.key("Escape"); q.frames(); }
  });
  it("arrows move over the pause, and Enter's button is the first", () => {
    const q = live(setup(77, "power", [], {}, 9)); q.frames(3); q.key("Escape"); const s = q.root.querySelector(".psheet")!; expect(document.activeElement).toBe(s.querySelector(".main")); q.key("ArrowDown"); expect(document.activeElement).not.toBe(s.querySelector(".main")); expect(s.contains(document.activeElement)).toBe(true); q.key("ArrowUp"); expect(document.activeElement).toBe(s.querySelector(".main")); q.key("Escape"); expect(q.root.querySelector(".psheet")).toBeNull();
  });
  it("Escape leaves a replay, as Stop does", async () => { const q = live(setup(77, "power", [], {}, 9), { title: "Watching", inputs: "" }); q.key("Escape"); q.frames(3); expect((await q.done).left).toBe(true); });
  it("a second thumb can skip the hints while the first one walks", () => { expect(readFileSync("src/play/session.ts", "utf8")).toContain(".teach button"); const h = new Hud(document.body, new Controls(document.createElement("div")), { left: false, teach: true, met: [], buttons: 1 }); expect(h.el.querySelector(".teach button.skip")).not.toBeNull(); });
  it("the pause offers no auto-fire where there are no guns", () => { const s = street(), d: any = { set: defaultSettings(), touch: true, auto: true, ranked: false, resume() {}, leave() {}, volume() {}, setAuto() {} }; expect(pauseSheet(s, d).querySelector("input[type=checkbox]")).not.toBeNull(); s.md = { quiet: {}, id: "quiet" } as never; expect(pauseSheet(s, d).querySelector("input[type=checkbox]")).toBeNull(); });
  it("long junk names can break, and their dots take no room from them", () => { const css = readFileSync("src/ui/hud.css", "utf8"); expect(css).toMatch(/\.bgt\.part > \.pips \{ position: absolute;/); });
});
