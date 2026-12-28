// @vitest-environment jsdom
/** The play screen: where the buttons stand, what is said and when, and the hints that are kept one by one. */
import { verdict, weakest } from "../src/core/compare";
import type { WeaponId } from "../src/core/data";
import { gunOf, plain } from "../src/core/parts";
import { readFileSync } from "node:fs";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { NO_INPUT } from "../src/core/replay";
import { Sim } from "../src/core/sim";
import { FloorGun } from "../src/play/floorgun";
import { Bag } from "../src/play/bag";
import { Floats } from "../src/play/floats";
import { Hud } from "../src/play/hud";
import { Controls } from "../src/play/input";
import { button, SIDEWAYS, stick, strip, UPRIGHT } from "../src/play/layout";
import { LESSONS, Teacher, type Memo } from "../src/play/lessons";
import type { Box } from "../src/play/marks";
import type { View } from "../src/render/view";
import { setup } from "./play_kit";

HTMLCanvasElement.prototype.getContext = (() => null) as never;
beforeEach(() => { vi.stubGlobal("matchMedia", () => ({ matches: true, addEventListener() {} })); document.body.innerHTML = ""; });
const CSS = readFileSync("src/ui/hud.css", "utf8"), W3 = [[390, 844], [360, 640], [844, 390]] as const, SIZES = [0.8, 0.9, 1, 1.15, 1.3, 1.4];
const flat = (a: Box, b: Box) => Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0) > 1 && Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0) > 1;
/** two round buttons lie on each other */
const touch = (a: Box, b: Box) => Math.hypot((a.x0 + a.x1 - b.x0 - b.x1) / 2, (a.y0 + a.y1 - b.y0 - b.y1) / 2) < (a.x1 - a.x0 + b.x1 - b.x0) / 2 - 1;
const view = (W = 390, H = 844) => ({ width: W, height: H, project: (x: number, y: number) => ({ x: W / 2 + (x - 20) * 30, y: H * 0.45 + (y - 20) * 26 }) }) as unknown as View;

describe("the round buttons", () => {
  it("stand where the stylesheet puts them", () => { for (const k of ["bell", "dash", "gad", "gun", "swap", "toll", "trig"]) { const m = new RegExp(`\\.hud \\.${k} \\{ right: (\\d+)px; bottom: (\\d+)px; width: (\\d+)px; height: (\\d+)px`).exec(CSS); expect(m?.slice(1).map(Number), k).toEqual(UPRIGHT[k]); } const m = /\.hud \.toll \{ right: (\d+)px; bottom: (\d+)px; \} \.hud \.auto \{ right: (\d+)px; bottom: (\d+)(?:px)?; \}/.exec(CSS); expect(m?.slice(1).map(Number)).toEqual([...SIDEWAYS.toll.slice(0, 2), ...SIDEWAYS.auto.slice(0, 2)]); });
  it("keep the big move off the stick and off every other button, at every size and for both hands", () => {
    for (const [W, H] of W3) for (const b of SIZES) for (const left of [false, true]) { const B = (k: string) => button(k, W, H, b, left), t = B("toll"), at = `${W}x${H} ${b} ${left}`; expect(touch(t, stick(W, H, b, left)), at).toBe(false); expect(touch(B("dash"), stick(W, H, b, left)), at).toBe(false); for (const k of ["bell", "dash", "gad", "gun", "swap", "trig"]) expect(touch(t, B(k)), `${k} ${at}`).toBe(false); for (const k of ["auto", "benchb"]) expect(flat(t, B(k)), `${k} ${at}`).toBe(false); expect(t.y0, at).toBeGreaterThan(0); expect(W < H ? (left ? t.x1 < W * 0.5 : t.x0 > W * 0.5) : true, at).toBe(true); }
  });
  it("leave room for the strip, which lies under the player's feet or lets one button make way", () => {
    for (const [W, H] of W3) for (const b of SIZES) for (const left of [false, true]) { const s = strip(W, H, b, left), at = `${W}x${H} ${b} ${left}`; expect(s.x1 - s.x0, at).toBeGreaterThan(236); expect(s.x0, at).toBeGreaterThanOrEqual(0); expect(s.x1, at).toBeLessThanOrEqual(W); expect(s.y0, at).toBeGreaterThan(H * 0.46); for (const k of ["bell", "dash", "gad", "gun", "swap", "toll", ...(s.tight ? [] : ["trig"])]) expect(flat(s, button(k, W, H, b, left)), `${k} ${at}`).toBe(false); }
  });
});
describe("what is said", () => {
  const rig = (teach = false, met: string[] = []) => { const root = document.createElement("div"); document.body.append(root); const pad = document.createElement("div"), c = new Controls(pad), hud = new Hud(root, c, { left: false, teach, met, buttons: 1 }), s = new Sim(setup(5, "power", [], {}, 3)), v = view(); hud.start(s); let now = 0; s.foes.length = 0; const run = (sec: number) => { for (let t = 0; t < sec; t += 0.1) { now += 0.1; hud.frame(s, now, 0.1, null, v, null); } }; run(2.2); return { hud, s, c, run, line: () => (root.querySelector(".call.show b")?.textContent ?? "") + "|" + (root.querySelector(".call.show span")?.textContent ?? ""), root }; };
  it("says danger at once, and drops small talk while something is up", () => {
    const r = rig(); r.hud.say("One"); r.run(0.2); expect(r.line()).toBe("One|"); r.hud.say("Small", "", "", 0); r.hud.events([{ t: "horde", x: r.s.x + 20, y: r.s.y, n: 6, k: "Saw Gun" }], r.s); r.run(0.1); expect(r.line()).toBe("A horde is coming|From the right. Its leader carries a Saw Gun"); r.run(4); expect(r.line()).toBe("|");
  });
  it("shows nothing older than three seconds", () => { const r = rig(); for (const t of ["a", "b", "c", "d"]) r.hud.say(t, "long"); const seen = new Set<string>(); for (let i = 0; i < 60; i++) { r.run(0.1); seen.add(r.line()[0]); } expect(seen.has("a")).toBe(true); expect(seen.has("c")).toBe(false); });
  it("has words for everything new", () => { const r = rig(); const said: string[] = []; for (const e of [{ t: "encore", n: 6 }, { t: "doors", n: 24 }, { t: "lastthing", x: 1, y: 1, n: 35 }, { t: "tripped", x: 1, y: 1 }, { t: "lastopen", x: 1, y: 1 }, { t: "leaddown", x: 1, y: 1 }]) { r.hud.events([e as never], r.s); r.run(0.2); said.push(r.line()); r.run(4); } expect(said).toEqual(["Encore|One bell back", "Doors held +24%|Stay for more, or get on", "One last thing|A box lights up for 35 s", "A breaker tripped|They are at it", "Got the last one|Now ride home", "Leader down|The rest are stunned. Take its gun or its junk"]); });
  it("steps back while two or more are close, and returns after two seconds", () => { const r = rig(); for (let i = 0; i < 2; i++) r.s.addFoe("drifter", r.s.x + 3, r.s.y + i, 3); r.run(0.2); const h = r.root.querySelector(".hud")!; expect(h.classList.contains("fighting")).toBe(true); r.s.foes.length = 0; r.run(1.5); expect(h.classList.contains("fighting")).toBe(true); r.run(1); expect(h.classList.contains("fighting")).toBe(false); });
  it("reloads on a tap on the number", () => { const r = rig(); r.root.querySelector(".gun .n")!.dispatchEvent(new MouseEvent("pointerdown", { bubbles: true })); expect(r.c.take().pick).toBe(6); expect(r.c.firing).toBe(false); });
});
describe("hints", () => {
  const memo = (o: Partial<Memo> = {}): Memo => ({ walked: 0, crept: 0, bells: 0, dashes: 0, sets: 0, hurts: 0, time: 1, fired: 0, autos: 0, benched: 0, tolls: 0, swaps: 0, touch: true, ...o }), s = { foes: [], hint: null, bellCharges: 1, sites: [], toll: 0, floor: null, kit: { parts: [] } } as any;
  it("remember each one, so the next ride does not start at walking again", () => { const met = new Set<string>(), learn = (id: string) => met.add(id), t = new Teacher(true, () => true, () => null, met, learn); t.frame(s, memo(), 1, false); expect(t.el.textContent).toContain("Drag here to walk"); t.frame(s, memo({ walked: 9 }), 1.5, false); expect(met.has("l_walk")).toBe(true); const u = new Teacher(true, () => true, () => null, met, learn); u.frame(s, memo(), 1, false); expect(u.busy).toBe(false); });
  it("let the names of enemies through once the first ones are done", () => { const met = new Set(LESSONS.filter((l) => l.by < 900).map((l) => "l_" + l.id)), t = new Teacher(true, () => true, () => null, met); expect(t.on).toBe(false); expect(new Teacher(true, () => true, () => null).on).toBe(true); });
  it("say what the gun does while it fires by itself", () => { const met = new Set(["l_walk"]), f = { ...s, foes: [{ x: 2, y: 0, st: 3 }], x: 0, y: 0 }, go = (auto: boolean) => { const t = new Teacher(true, () => true, () => null, met); t.frame(f, memo({ auto }), 1, false); return t.el.textContent!; }; expect(go(true)).toContain("fires by itself"); expect(go(false)).toContain("Hold the gun and drag"); });
  it("tell a player of old about a new move once", () => { const met = new Set<string>(), t = new Teacher(false, () => true, () => null, met, (id) => met.add(id)); t.frame(s, memo(), 1, false); expect(t.busy).toBe(false); t.frame(s, memo({ canBurst: true }), 1, false); expect(t.el.textContent).toContain("burst the one that's ringing"); t.frame(s, memo({ bursts: 1 }), 1.5, false); expect([...met]).toContain("l_shatter"); });
});
describe("the gun on the ground", () => {
  const G = (a: string) => ({ a, b: null, parts: [] }) as never, press = (e: Element, x = 9) => { const E = (t: string, X: number) => e.dispatchEvent(Object.assign(new MouseEvent(t, { bubbles: true, clientX: X, clientY: 9 }), { pointerId: 3 })); E("pointerdown", 9); E("pointerup", x); };
  const table = (hands: string[], bag: string[] = []) => { const s = new Sim(setup(77, "power", [], {}, 3)); s.foes.length = 0; for (let i = 0; i < 3; i++) s.step(NO_INPUT); s.kit.builds.splice(0, 9, ...hands.map(G)); s.kit.guns.splice(0, 9, ...bag.map(G)); (s as any).sync(); const did: string[] = [], g = new FloorGun({ swap: (n) => did.push("swap" + n), bag: () => did.push("bag") }), run = (n = 6, touch = true) => { for (let i = 0; i < n; i++) g.frame(s, view(), 0.1, false, false, touch); }, lay = (a: string) => { s.floor = { id: Math.random(), k: "gun", gun: G(a), x: s.x, y: s.y, n: 1, t: 1 }; }, q = (c: string) => g.el.querySelector<HTMLElement>(c)!; return { s, g, did, run, lay, q }; };
  it("says better or worse than the weaker gun, and lets the player pick the other", () => { const two = ["sawcaster", "nailer"] as const, G = (w: WeaponId) => gunOf(plain(w)), low = weakest(two.map(G)), other = 1 - low, says = (i: number) => verdict(G("crossbow"), G(two[i])).word, t = table([...two]); t.lay("crossbow"); t.run(); expect(t.q(".vb").textContent).toContain(says(low)); expect(t.q(".fb.main").textContent).toContain(G(two[low]).name); press(t.g.el.querySelectorAll(".fsl")[other]); t.run(1); expect(t.q(".vb").textContent).toContain(says(other)); expect(t.q(".fb.main").textContent).toContain(G(two[other]).name); press(t.q(".fb.main")); expect(t.did).toEqual([`swap${other + 1}`]); });
  it("takes no press before it could be read, nor from a thumb that slides over it", () => { const t = table(["nailer", "nailer"]); t.lay("crossbow"); t.run(3); press(t.q(".fb.main")); expect(t.did).toEqual([]); t.run(4); press(t.q(".fb.main"), 60); expect(t.did).toEqual([]); t.lay("thumper"); t.run(1); press(t.q(".fb.main")); expect(t.did).toEqual([]); t.run(5); press(t.q(".fb.main")); expect(t.did).toEqual(["swap1"]); });
  it("just takes it with a hand free, and makes room when the bag is full", () => { const t = table(["nailer"]); t.lay("crossbow"); t.run(); expect(t.q(".fb.main").textContent).toContain("Take it"); expect(t.q(".fb.second").hidden).toBe(true); press(t.q(".fb.main")); expect(t.did).toEqual(["swap0"]); const f = table(["nailer", "burner"], ["nailer", "nailer"]); f.lay("crossbow"); f.run(); expect(f.q(".fb.second").textContent).toContain("Make room"); press(f.q(".fb.second")); expect(f.did).toEqual(["bag"]); });
  it("shrinks in a fight, has one place by touch, and does not pop in and out", () => { const t = table(["nailer", "burner"]); t.lay("crossbow"); t.run(1); expect(t.g.el.classList.contains("show")).toBe(false); t.run(20); expect(t.g.el.className).toContain("fg-dock"); expect(t.g.el.classList.contains("brief")).toBe(false); const at = t.g.el.style.cssText; t.s.x += 1; t.run(2); expect(t.g.el.style.cssText).toBe(at); t.s.floor = null; t.run(1); expect(t.g.el.classList.contains("show")).toBe(true); t.run(3); expect(t.g.el.classList.contains("show")).toBe(false); t.lay("crossbow"); t.s.addFoe("drifter", t.s.x + 3, t.s.y, 3); t.run(3); expect(t.g.el.classList.contains("brief")).toBe(true); });
  it("stands clear of the gun and the player while nobody is near", () => { for (const [W, H] of W3) for (const b of SIZES) for (const left of [false, true]) { const s = strip(W, H, b, left, true), at = `${W}x${H} ${b} ${left}`; for (const k of ["bell", "dash", "gad", "gun", "swap"]) expect(flat(s, button(k, W, H, b, left)) && b <= 1, `${k} ${at}`).toBe(false); } });
  it("has its keys: F, B, 1 and 2 go to the card, I opens the bag, and the hand is sent along", () => {
    const pad = document.createElement("div"), c = new Controls(pad), got: string[] = [], key = (code: string) => { window.dispatchEvent(new KeyboardEvent("keydown", { code })); window.dispatchEvent(new KeyboardEvent("keyup", { code })); }; c.onFloor = (k) => got.push(k); for (const k of ["KeyF", "KeyB", "Digit1", "Digit2"]) key(k); expect(got).toEqual(["swap", "bag", "one", "two"]); expect(c.take().pick).toBe(0);
    key("KeyI"); let i = c.take(); expect([i.pick, i.aim, i.dist]).toEqual([7, 1, 1]); c.hand = 2; c.call = 3; i = c.take(); expect([i.pick, i.aim, i.dist]).toEqual([7, 254, 2]); c.call = 2; i = c.take(); expect([i.pick, i.aim, i.dist]).toEqual([7, 1, 0]); c.dispose();
  });
  it("opens as a sheet that compares, asks once before clearing junk, and never offers to drop the only gun", () => {
    const t = table(["nailer", "crossbow"], ["burner"]), sent: string[] = []; t.s.kit.parts.splice(0, 9, "saw", "dice"); const now = performance.now; let at = now.call(performance); performance.now = () => at; try {
      const b = new Bag(t.s, (...a) => sent.push(a.join())), q = (c: string) => [...b.el.querySelectorAll<HTMLElement>(c)], tap = (e: HTMLElement) => { at += 400; e.click(); }; expect(q("button:not([aria-label])").length).toBe(0); expect(q(".duel").length).toBe(0); expect(q(".mtr").length).toBe(5); tap(q(".bgt")[2]); expect(q(".duel").length).toBe(5); expect(["Better", "Worse", "About even", "Different"].some((w) => q(".vb")[0].textContent!.includes(w))).toBe(true); tap(q(".bgb.main")[0]); expect(sent.pop()).toBe(`1,4,${t.s.wi}`);
      tap(q(".bgc")[0]); expect(sent.length).toBe(0); expect(q(".bgc")[0].textContent).toContain("Scrap it all?"); tap(q(".bgc")[0]); expect(sent.pop()).toBe("4,0,0"); t.s.kit.builds.length = 1; t.s.kit.guns.length = 0; t.s.wi = 0; b.update([]); tap(q(".bgt")[0]); expect(q(".bgb").every((e) => (e as HTMLButtonElement).disabled)).toBe(true); tap(q(".bgx")[0]); expect(sent.pop()).toBe("5");
    } finally { performance.now = now; }
  });
  it("shows no small word while a hurt number is up", () => { const f = new Floats(), s = { x: 0, y: 0, foes: [] } as any; f.events([{ t: "takedown", x: 0, y: 0 }, { t: "hurt", n: 5 }, { t: "takedown", x: 0, y: 0 }], s, 0); expect(f.el.textContent).toBe("-5"); });
});
