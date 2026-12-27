// @vitest-environment jsdom
/** The play screen: where the buttons stand, what is said and when, and the hints that are kept one by one. */
import { readFileSync } from "node:fs";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { NO_INPUT } from "../src/core/replay";
import { Sim } from "../src/core/sim";
import { FloorGun } from "../src/play/floorgun";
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
  it("has words for everything new", () => { const r = rig(); const said: string[] = []; for (const e of [{ t: "encore", n: 6 }, { t: "doors", n: 24 }, { t: "lastthing", x: 1, y: 1, n: 35 }, { t: "tripped", x: 1, y: 1 }, { t: "lastopen", x: 1, y: 1 }, { t: "leaddown", x: 1, y: 1 }]) { r.hud.events([e as never], r.s); r.run(0.2); said.push(r.line()); r.run(4); } expect(said).toEqual(["Encore|One bell back", "Doors held +24%|Stay for more, or get on", "One last thing|A box lights up for 35 s", "A breaker tripped|They are at it", "Got the last one|Now ride home", "Leader down|The rest are stunned. It dropped a gun"]); });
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
  it("lies in one place by touch, and gold is on what is no worse", () => {
    const s = new Sim(setup(77, "power", [], {}, 3)); s.foes.length = 0; for (let i = 0; i < 3; i++) s.step(NO_INPUT); const g = new FloorGun(() => {}, () => {}, () => {}, { left: false, buttons: 1 }), show = (a: string, touch = true) => { s.floor = { id: Math.random(), k: "gun", gun: { a, b: null, parts: [] }, x: s.x, y: s.y, n: 1, t: 1 } as never; g.frame(s, view(), 0.1, false, false, touch); return [...g.el.querySelectorAll(".fb")].map((e) => e.classList.contains("fg-gold")); };
    s.kit.builds[s.wi] = { a: "nailer", b: null, parts: [] }; s.kit.guns.length = 0; expect(show("nailer")).toEqual([true, false]); const at = g.el.style.cssText; s.x += 5; show("nailer"); expect(g.el.style.cssText).toBe(at); expect(g.el.classList.contains("fg-dock")).toBe(true);
    s.kit.builds[s.wi] = { a: "thumper", b: null, parts: [] }; expect(show("nailer")).toEqual([false, true]); s.kit.guns.push({ a: "nailer", b: null, parts: [] }, { a: "nailer", b: null, parts: [] }); expect(show("nailer")).toEqual([false, false]); show("nailer", false); expect(g.el.textContent).toContain("Take it"); expect(g.el.classList.contains("fg-dock")).toBe(false);
  });
  it("shows no small word while a hurt number is up", () => { const f = new Floats(), s = { x: 0, y: 0, foes: [] } as any; f.events([{ t: "takedown", x: 0, y: 0 }, { t: "hurt", n: 5 }, { t: "takedown", x: 0, y: 0 }], s, 0); expect(f.el.textContent).toBe("-5"); });
});
