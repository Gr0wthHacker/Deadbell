// @vitest-environment jsdom
import { beforeEach, describe, expect, it } from "vitest";
import { B } from "../src/core/contract";
import { Controls } from "../src/play/input";
import { choose, Picker, type Spot } from "../src/play/targets";
import { Teacher } from "../src/play/lessons";
import { Floats } from "../src/play/floats";
import { View } from "../src/render/view";
import * as THREE from "three";
import { Fx, Glows } from "../src/render/fx";
import { arcs, Reticle } from "../src/play/reticle";

let pad: HTMLElement, c: Controls;
const ev = (el: EventTarget, t: string, id: number, x: number, y: number, first = id === 1) => { const e = new MouseEvent(t, { bubbles: true, clientX: x, clientY: y }); Object.assign(e, { pointerId: id, pointerType: "touch", isPrimary: first }); el.dispatchEvent(e); };
const key = (t: string, code: string, o = {}) => window.dispatchEvent(new KeyboardEvent(t, { code, ...o }));
const size = (w: number, h: number) => { Object.assign(window, { innerWidth: w, innerHeight: h }); window.dispatchEvent(new Event("resize")); };
beforeEach(() => { Object.assign(window, { innerWidth: 390, innerHeight: 844 }); c?.dispose(); document.body.innerHTML = ""; pad = document.createElement("div"); document.body.append(pad); c = new Controls(pad); });

describe("touch", () => {
  it("walks with one finger while another aims and lets go", () => {
    const bell = document.createElement("button"); document.body.append(bell); c.bindAim(bell, "bell");
    ev(pad, "pointerdown", 1, 80, 600); ev(window, "pointermove", 1, 140, 600); ev(bell, "pointerdown", 2, 300, 700); ev(window, "pointermove", 2, 300, 620); expect(c.aim?.mode).toBe("aim");
    ev(window, "pointerup", 2, 300, 620); const i = c.take(); expect(i.mag).toBe(2); expect(i.b & B.bell).toBeTruthy(); expect(i.aim).toBe(192); expect(i.dist).toBeGreaterThan(40); expect(c.take().b).toBe(0);
    ev(window, "pointerup", 1, 140, 600); expect(c.take().mag).toBe(0);
  });
  it("throws nothing when the aim is dragged back or taken away", () => {
    const bell = document.createElement("button"); document.body.append(bell); c.bindAim(bell, "bell");
    ev(bell, "pointerdown", 1, 300, 700); ev(window, "pointermove", 1, 300, 620); ev(window, "pointermove", 1, 302, 702); ev(window, "pointerup", 1, 302, 702); expect(c.take().b).toBe(0);
    ev(bell, "pointerdown", 1, 300, 700); ev(window, "pointermove", 1, 300, 620); ev(window, "pointercancel", 1, 300, 620); expect(c.take().b).toBe(0); expect(c.aim).toBe(null);
  });
  it("lets go when the phone is turned, but not when the address bar slides away", () => {
    ev(pad, "pointerdown", 1, 80, 600); ev(window, "pointermove", 1, 140, 600); size(390, 780); expect(c.take().mag).toBe(2); size(844, 390); expect(c.take().mag).toBe(0);
  });
});
describe("presses", () => {
  it("keeps both throws of one tick, each with its own aim", () => { c.send("bell", 5, 9); c.send("gadget", 40, 3); const a = c.take(), b = c.take(); expect([a.b, a.aim, a.dist]).toEqual([B.bell, 5, 9]); expect([b.b, b.aim, b.dist]).toEqual([B.gadget, 40, 3]); expect(c.take().b).toBe(0); });
  it("holds an early dash until it is ready, and answers one that is far too early", () => {
    let st: "yes" | "soon" | "no" = "soon", no = 0; c.can = () => st; c.onDeny = () => no++; c.tap(B.dash); expect(c.take().b).toBe(0); expect(c.take().b).toBe(0); st = "yes"; expect(c.take().b).toBe(B.dash); expect(c.take().b).toBe(0);
    st = "no"; c.tap(B.dash); expect(c.take().b).toBe(0); expect(no).toBe(1); st = "yes"; expect(c.take().b).toBe(0);
    st = "soon"; c.tap(B.dash); for (let i = 0; i < 12; i++) expect(c.take().b).toBe(0); st = "yes"; expect(c.take().b).toBe(0);
  });
  it("forgets everything held when it is told to", () => { key("keydown", "KeyD"); c.send("bell", 5, 9); c.tap(B.dash); c.pick = 2; c.release(); expect(c.take()).toEqual({ dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 }); });
  it("does not keep a key a Mac forgot to give back", () => { key("keydown", "KeyD"); key("keydown", "MetaLeft"); key("keyup", "MetaLeft"); expect(c.take().mag).toBe(0); });
});
describe("shooting by hand", () => {
  const mb = (t: string, button: number, el: EventTarget = window) => el.dispatchEvent(new MouseEvent(t, { bubbles: true, button }));
  beforeEach(() => { c.touch = false; c.auto = false; c.mouse = { dx: 0, dy: 6, used: true }; c.range = () => 9; });
  it("stays silent until fire is pressed, then shoots where the mouse points", () => {
    expect(c.take().b).toBe(B.hold); mb("mousedown", 0, pad); let i = c.take(); expect(i.b).toBe(B.hold | B.fire); expect(i.aim).toBe(64); expect(i.dist).toBe(42); c.mouse.dx = 6; c.mouse.dy = 0; expect(c.take().aim).toBe(0); mb("mouseup", 0); expect(c.take().b).toBe(B.hold);
  });
  it("gives a quick click its shot, even when the gun needs a moment", () => { let ok = false; c.can = (b) => (b === B.fire && !ok ? "soon" : "yes"); mb("mousedown", 0, pad); mb("mouseup", 0); expect(c.take().b & B.fire).toBeTruthy(); expect(c.take().b & B.fire).toBeTruthy(); ok = true; expect(c.take().b & B.fire).toBeTruthy(); expect(c.take().b & B.fire).toBe(0); });
  it("aims the gadget with the right button and throws when it is let go. The bell when there is nothing to throw", () => {
    mb("mousedown", 2, pad); expect(c.aim?.what).toBe("gadget"); expect(c.aim?.mode).toBe("aim"); expect(c.take().b & B.gadget).toBe(0); c.mouse.dx = -4; c.mouse.dy = 0; mb("mouseup", 2); let i = c.take(); expect([i.b & B.gadget, i.aim, i.dist]).toEqual([B.gadget, 128, 32]); expect(c.take().b & B.gadget).toBe(0);
    c.right = () => "bell"; mb("mousedown", 2, pad); c.mouse.dx = -5.5; mb("mouseup", 2); i = c.take(); expect([i.b & B.bell, i.aim, i.dist]).toEqual([B.bell, 128, 32]);
  });
  it("keeps a throw with the other button, and throws a key's one with a click", () => {
    mb("mousedown", 2, pad); mb("mousedown", 0, pad); expect(c.aim).toBe(null); mb("mouseup", 0); mb("mouseup", 2); expect(c.take().b & (B.gadget | B.fire)).toBe(0);
    key("keydown", "KeyQ"); mb("mousedown", 2, pad); expect(c.aim).toBe(null); key("keyup", "KeyQ"); mb("mouseup", 2); expect(c.take().b & B.gadget).toBe(0);
    key("keydown", "KeyQ"); mb("mousedown", 0, pad); mb("mouseup", 0); expect(c.take().b & B.gadget).toBeTruthy(); key("keyup", "KeyQ"); expect(c.take().b & B.gadget).toBe(0);
  });
  it("a quick tap throws at the pointer, but not onto the player's own feet; a long hold goes where it points", async () => {
    c.tapped = (_w, d) => Math.max(d, 0.5); c.mouse.dx = 0.8; c.mouse.dy = 0; key("keydown", "KeyQ"); key("keyup", "KeyQ"); expect(c.take().dist).toBe(32); key("keydown", "KeyQ"); await new Promise((r) => setTimeout(r, 230)); key("keyup", "KeyQ"); expect(c.take().dist).toBe(6);
  });
  it("aims with a key, and Escape keeps the throw without stopping the game", () => {
    let paused = 0; c.onPause = () => paused++; key("keydown", "KeyE"); expect(c.aim?.what).toBe("bell"); key("keydown", "Escape"); expect(c.aim).toBe(null); key("keyup", "KeyE"); expect(c.take().b & B.bell).toBe(0); expect(paused).toBe(0); key("keydown", "Escape"); expect(paused).toBe(1);
    key("keydown", "KeyQ"); key("keyup", "KeyQ"); expect(c.take().b & B.gadget).toBeTruthy();
  });
  it("shoots at the nearest while the gun button is held, and along a drag", () => {
    const gun = document.createElement("button"); document.body.append(gun); c.bindFire(gun); c.nearest = () => Math.PI; ev(gun, "pointerdown", 1, 300, 600); expect(c.touch).toBe(true); let i = c.take(); expect([i.b & B.fire, i.aim]).toEqual([B.fire, 128]); ev(window, "pointermove", 1, 300, 560); expect(c.take().aim).toBe(192); expect(c.line).toBeCloseTo(-Math.PI / 2); ev(window, "pointerup", 1, 300, 560); expect(c.take().b & B.fire).toBe(0);
  });
  it("switches auto-fire and says so", () => { const said: boolean[] = []; c.onAuto = (v) => said.push(v); key("keydown", "KeyC"); expect(c.take().b).toBe(0); key("keydown", "KeyC"); expect(c.take().b).toBe(B.hold); expect(said).toEqual([true, false]); });
});
describe("setting things off", () => {
  /** things drawn on the glass, by number */
  const drawn: Record<number, [number, number]> = { 3: [120, 400], 7: [160, 405] }, fired = () => { const i = c.take(); return i.pick === 7 ? i.aim - 2 : null; };
  const L = [3, 7].map((i): Spot => ({ i, n: 3, label: "drum", d: 5, near: false, dx: i === 3 ? -5 : 5, dy: 0, ex: 0, ey: 0 })), look = () => { c.chosen = choose(L, L[0], c.chosen === null ? null : { i: c.chosen, idle: 0 }, c.point)?.i ?? null; };
  beforeEach(() => { c.hit = (x, y, tight) => { let b = -1, bv = tight ? 26 : 44; for (const k in drawn) { const d = Math.hypot(drawn[k][0] - x, drawn[k][1] - y); if (d < bv) { bv = d; b = +k; } } return b; }; });
  it("takes the one of two close things that was tapped, once", () => {
    ev(pad, "pointerdown", 1, 155, 400); ev(window, "pointerup", 1, 157, 401); expect(fired()).toBe(7); expect(fired()).toBe(null); ev(pad, "pointerdown", 1, 122, 398); ev(window, "pointerup", 1, 122, 398); expect(fired()).toBe(3); expect(fired()).toBe(null);
  });
  it("still walks when the tap misses, is slow or turns into a drag", () => {
    ev(pad, "pointerdown", 1, 60, 600); ev(window, "pointerup", 1, 60, 600); expect(fired()).toBe(null); ev(pad, "pointerdown", 1, 120, 400); ev(window, "pointermove", 1, 190, 400); let i = c.take(); expect(i.mag).toBe(2); expect(i.pick).toBe(0); ev(window, "pointermove", 1, 121, 400); ev(window, "pointerup", 1, 121, 400); expect(fired()).toBe(null);
    ev(pad, "pointerdown", 1, 120, 400); const t = performance.now; performance.now = () => t.call(performance) + 400; ev(window, "pointerup", 1, 120, 400); performance.now = t; expect(fired()).toBe(null); i = c.take(); expect(i.mag).toBe(0);
  });
  it("takes a tap from a second finger while the first keeps walking", () => { ev(pad, "pointerdown", 1, 80, 600); ev(window, "pointermove", 1, 140, 600); ev(pad, "pointerdown", 2, 160, 405); ev(window, "pointerup", 2, 160, 405); const i = c.take(); expect([i.pick, i.aim, i.mag]).toEqual([7, 9, 2]); expect(c.take().mag).toBe(2); });
  it("throws with one thumb unless the tap is right on a thing", () => {
    c.thumb = true; drawn[7] = [300, 405]; ev(pad, "pointerdown", 1, 335, 405); ev(window, "pointerup", 1, 335, 405); let i = c.take(); expect([i.b & B.bell, i.pick]).toEqual([B.bell, 0]); ev(pad, "pointerdown", 1, 305, 410); ev(window, "pointerup", 1, 305, 410); i = c.take(); expect([i.b & B.bell, i.pick, i.aim]).toEqual([0, 7, 9]); expect(c.take().b).toBe(0); drawn[7] = [160, 405];
  });
  it("fires what the button showed at the press, or the thing the drag points at, or nothing", () => {
    const btn = document.createElement("button"); document.body.append(btn); c.bindSet(btn); look(); expect(c.chosen).toBe(3); ev(btn, "pointerdown", 1, 250, 600); c.chosen = 7; look(); expect(c.chosen).toBe(3); ev(window, "pointerup", 1, 250, 602); expect(fired()).toBe(3); for (let k = 0; k < 9; k++) expect(fired()).toBe(null);
    ev(btn, "pointerdown", 1, 250, 600); ev(window, "pointermove", 1, 300, 598); look(); expect(c.grip?.mode).toBe("aim"); expect(c.chosen).toBe(7); ev(window, "pointermove", 1, 200, 600); look(); expect(c.chosen).toBe(3); ev(window, "pointermove", 1, 300, 600); look(); ev(window, "pointerup", 1, 300, 600); expect(fired()).toBe(7); for (let k = 0; k < 9; k++) c.take();
    ev(btn, "pointerdown", 1, 250, 600); ev(window, "pointermove", 1, 300, 600); look(); ev(window, "pointermove", 1, 252, 601); expect(c.grip?.mode).toBe("cancel"); ev(window, "pointerup", 1, 252, 601); expect(fired()).toBe(null); ev(btn, "pointerdown", 1, 250, 600); ev(window, "pointercancel", 1, 250, 600); expect(fired()).toBe(null); expect(c.grip).toBe(null);
    ev(btn, "pointerdown", 1, 250, 600); ev(window, "pointermove", 1, 250, 520); look(); expect(c.chosen).toBe(null); ev(window, "pointerup", 1, 250, 520); expect(fired()).toBe(null);
  });
  it("answers a double tap on the button once", () => { const btn = document.createElement("button"); document.body.append(btn); c.bindSet(btn); c.chosen = 3; ev(btn, "pointerdown", 1, 250, 600); ev(window, "pointerup", 1, 250, 600); ev(btn, "pointerdown", 1, 250, 600); ev(window, "pointerup", 1, 250, 600); expect(fired()).toBe(3); c.chosen = 7; ev(btn, "pointerdown", 1, 250, 600); ev(window, "pointerup", 1, 250, 600); expect(fired()).toBe(null); });
  it("takes what the mouse is on, with G or the middle button", () => {
    c.touch = false; c.mouse = { dx: 4, dy: 1, used: true }; look(); expect(c.chosen).toBe(7); key("keydown", "KeyG"); expect(fired()).toBe(7); for (let k = 0; k < 9; k++) c.take(); c.mouse.dx = -4.5; look(); pad.dispatchEvent(new MouseEvent("mousedown", { bubbles: true, button: 1 })); expect(fired()).toBe(3);
  });
  it("steps with Tab, and a mouse that lies still does not take it back", () => { let n = 0; c.touch = false; c.mouse = { dx: 4, dy: 1, used: true }; c.onNext = () => n++; key("keydown", "Tab"); expect(n).toBe(1); expect(c.point).toBe(null); });
  it("is taught with a hand that stays on the thing while the street moves", () => {
    const sign = document.createElement("i"); let x = 100; sign.getBoundingClientRect = () => ({ left: x, top: 200, width: 0, height: 0 }) as DOMRect; const t = new Teacher(true, () => true, (id) => (id === "mark" ? sign : null)); const s = { foes: [], hint: { i: 1, n: 3, label: "drum" }, bellCharges: 0, sites: [], toll: 0, kit: { parts: [] } } as any, m = { walked: 9, crept: 0, bells: 0, dashes: 0, sets: 0, hurts: 0, time: 1, fired: 0, autos: 0, benched: 0, tolls: 0, swaps: 0, touch: true };
    t.frame(s, m, 1, false); expect(t.el.textContent).toContain("Tap the thing itself"); const hand = t.el.querySelector(".tapper") as HTMLElement; expect(hand.classList.contains("on")).toBe(true); x = 140; t.frame(s, m, 1, false); expect(hand.style.left).toBe("140px"); m.sets = 1; t.frame(s, m, 1, false); expect(t.busy).toBe(false);
  });
  it("waits a tick for a throw, and forgets it when told to", () => { c.send("bell", 5, 9); c.setOff(3); expect(c.take().b & B.bell).toBeTruthy(); expect(fired()).toBe(3); c.setOff(7, true); c.release(); expect(fired()).toBe(null); });
});
describe("gamepad", () => {
  it("picks with the right stick and sets it off with X", () => {
    const btn = Array.from({ length: 17 }, () => ({ pressed: false })), axes = [0, 0, 0, 0]; Object.defineProperty(navigator, "getGamepads", { value: () => [{ connected: true, mapping: "standard", buttons: btn, axes }], configurable: true }); const T = (i: number, dx: number, dy: number): Spot => ({ i, n: 2, label: "drum", d: 5, near: false, dx, dy, ex: 0, ey: 0 }), l = [T(4, 5, 0), T(6, 0, -5)], p = new Picker();
    c.poll(); expect(p.run(l, l[0], c.point, 0.03)?.i).toBe(4); axes[2] = 0.2; axes[3] = -0.9; c.poll(); c.chosen = p.run(l, l[0], c.point, 0.03)!.i; expect(c.chosen).toBe(6); expect(c.look).toBeCloseTo(-1.35, 1); axes[2] = axes[3] = 0; c.poll(); c.chosen = p.run(l, l[0], c.point, 0.03)!.i; btn[2].pressed = true; c.poll(); const i = c.take(); expect([i.pick, i.aim]).toEqual([7, 8]); c.poll(); expect(c.take().pick).toBe(0); Object.defineProperty(navigator, "getGamepads", { value: () => [], configurable: true });
  });
  it("does nothing behind a plate but answer it", () => {
    const btn = Array.from({ length: 17 }, () => ({ pressed: false })); let ok = 0, pause = 0; Object.defineProperty(navigator, "getGamepads", { value: () => [{ connected: true, mapping: "standard", buttons: btn, axes: [0, 0, 0, 0] }], configurable: true }); c.onOk = () => ok++; c.onPause = () => pause++;
    c.enabled = false; btn[5].pressed = btn[0].pressed = true; c.poll(); c.poll(); expect(ok).toBe(1); btn[9].pressed = true; c.poll(); expect(pause).toBe(1); c.enabled = true; c.poll(); expect(c.take().b).toBe(0); Object.defineProperty(navigator, "getGamepads", { value: () => [], configurable: true });
  });
});
describe("floating words", () => {
  it("never print over each other, and repeats of a word stay on the picture", () => {
    const f = new Floats(), view = { project: (x: number, y: number, h: number) => ({ x: x * 30, y: y * 26 - h * 20 }) } as unknown as View, s = { x: 0, y: 0, picks: [], foes: [{ id: 1, x: 0, y: 0, max: 200, d: {} }] } as any;
    for (let i = 0; i < 30; i++) { f.events([{ t: "clank", x: 0, y: 0 }, { t: "hit", id: 1, n: 12 }, { t: "takedown", x: 0, y: 0 }], s, i / 60); f.frame(i / 60, view); }
    const y = [...f.el.children].map((e) => /, ?(-?[\d.]+)px/.exec((e as HTMLElement).style.transform)?.[1]).map(Number).sort((a, b) => a - b); expect(y.length).toBe(3); for (const v of y) expect(Number.isFinite(v)).toBe(true); expect(Math.min(y[1] - y[0], y[2] - y[1])).toBeGreaterThan(15);
  });
});
describe("quality steps", () => {
  const make = () => { const v = Object.create(View.prototype) as any; Object.assign(v, { scale: 1, tn: 0, ts: 0, was: 0, dud: 0, rest: false, calm: 0, patience: 9, rose: 0, n: 0, resizeTo() {}, soften: () => false }); return v; }, run = (v: any, ms: () => number, sec: number) => { for (let t = 0; t < sec;) { const d = ms() / 1000; v.tune(d); t += d; } };
  it("goes down when slow, back up when it has been smooth for long", () => { const v = make(); run(v, () => 27 * v.scale ** 2, 9); expect(v.scale).toBeLessThan(1); const low = v.scale; run(v, () => 16.7, 90); expect(v.scale).toBeGreaterThan(low); expect(v.scale).toBe(1); });
  it("does not swing up and down on a phone that is just too slow", () => { const v = make(); let ups = 0, was = 1; run(v, () => { if (v.scale > was) ups++; was = v.scale; return Math.max(16.7, 26 * v.scale ** 2); }, 600); expect(v.scale).toBeLessThan(1); expect(ups).toBeLessThan(6); });
  it("gives sharpness back when the phone runs at 30 whatever it draws", () => { const v = make(); run(v, () => 33.3, 60); expect(v.scale).toBe(1); expect(v.rest).toBe(true); });
});
describe("things flat on the floor", () => {
  it("are drawn from above: boss warnings, sound rings, stains and light pools", () => { const g = new THREE.Group(); new Fx(g); new Glows(g); let n = 0; g.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material | undefined; if (m) { n++; expect(m.side).toBe(THREE.DoubleSide); } }); expect(n).toBe(5); });
});

/** a button of the given class with a place on the glass */
const at = (cls: string, x: number, y: number, r: number, bind: (e: HTMLElement) => void) => { const e = document.createElement("button"); e.className = cls; e.getBoundingClientRect = () => ({ left: x - r, top: y - r, width: r * 2, height: r * 2 }) as DOMRect; document.body.append(e); bind(e); return e; };
describe("cards, bench and table over the street", () => {
  const plate = (n: number) => { const e = document.createElement("div"), got: number[] = []; for (let i = 0; i < n; i++) { const b = document.createElement("button"); b.onclick = () => got.push(i); e.append(b); } document.body.append(e); return { e, got }; }, later = (ms: number, f: () => void) => { const t = performance.now; performance.now = () => t.call(performance) + ms; try { f(); } finally { performance.now = t; } };
  it("drops presses when one closes, but not what is held", () => {
    ev(pad, "pointerdown", 1, 80, 600); ev(window, "pointermove", 1, 140, 600); key("keydown", "ShiftLeft"); c.touch = false; c.mouse = { dx: 5, dy: 0, used: true }; pad.dispatchEvent(new MouseEvent("mousedown", { bubbles: true, button: 0 }));
    c.send("bell", 5, 9); c.tap(B.dash); c.pick = 2; c.call = 3; c.setOff(4); c.clearPresses(); let i = c.take(); expect([i.mag, i.b, i.pick]).toEqual([2, B.fire, 0]); i = c.take(); expect([i.mag, i.b]).toEqual([2, B.fire]); key("keydown", "KeyD"); expect(c.take().mag).toBe(1);
  });
  it("closes the bench with Escape, and pauses only when there is nothing to close", () => { let open = true, paused = 0; const p = plate(2); c.sheet = () => (open ? p.e : null); c.onClose = () => { const was = open; open = false; return was; }; c.onPause = () => paused++; key("keydown", "Escape"); expect([open, paused]).toEqual([false, 0]); key("keydown", "Escape"); expect(paused).toBe(1); });
  it("ignores keys on cards that only just came up", () => { const got: number[] = [], p = plate(3); c.onKeyPick = (n) => got.push(n); c.sheet = () => p.e; key("keydown", "Digit2"); expect(got).toEqual([]); later(450, () => key("keydown", "Digit2")); expect(got).toEqual([2]); });
  it("walks on after the cards for a key that was pressed while they were up", () => { let open = true; const p = plate(1); c.sheet = () => (open ? p.e : null); key("keydown", "KeyD"); open = false; expect(c.take().mag).toBe(2); key("keyup", "KeyD"); expect(c.take().mag).toBe(0); });
  it("moves a gamepad over the buttons, presses the chosen one and closes with B", () => {
    const btn = Array.from({ length: 17 }, () => ({ pressed: false })), p = plate(3), picked: number[] = []; let shut = 0; Object.defineProperty(navigator, "getGamepads", { value: () => [{ connected: true, mapping: "standard", buttons: btn, axes: [0, 0, 0, 0] }], configurable: true }); const push = (i: number) => { btn[i].pressed = true; c.poll(); btn[i].pressed = false; c.poll(); };
    c.onKeyPick = (n) => picked.push(n); c.onClose = () => { shut++; return true; }; c.sheet = () => p.e; push(14); expect(p.got).toEqual([]); later(500, () => { push(13); push(0); }); expect(p.got).toEqual([1]); push(1); expect(shut).toBe(1); expect(picked).toEqual([]); expect(c.take()).toEqual({ dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 });
    c.sheet = () => null; push(12); let i = c.take(); expect([i.pick, i.aim]).toEqual([7, 254]); push(14); i = c.take(); expect([i.pick, i.aim]).toEqual([7, 255]); Object.defineProperty(navigator, "getGamepads", { value: () => [], configurable: true });
  });
});
describe("thumbs", () => {
  it("gives a press just beside a round button to that button, and never walks on that half", () => {
    let dash = 0; at("rb", 300, 700, 40, (e) => c.bindTap(e, () => dash++)); at("rb", 340, 560, 30, (e) => c.bindFire(e)); ev(pad, "pointerdown", 1, 300, 630); expect(dash).toBe(1); ev(pad, "pointerdown", 1, 285, 540); expect(c.take().b & B.fire).toBeTruthy(); ev(window, "pointerup", 1, 285, 540); for (let i = 0; i < 9; i++) c.take(); expect(c.firing).toBe(false);
    ev(pad, "pointerdown", 1, 220, 300); ev(window, "pointermove", 1, 290, 300); expect(c.take().mag).toBe(0); expect(dash).toBe(1); ev(pad, "pointerdown", 1, 100, 300); ev(window, "pointermove", 1, 170, 300); expect(c.take().mag).toBe(2);
  });
  it("turns that round for the left hand, and lets one thumb walk anywhere", () => {
    let dash = 0; c.lefty = true; at("rb", 90, 700, 40, (e) => c.bindTap(e, () => dash++)); ev(pad, "pointerdown", 1, 150, 700); expect(dash).toBe(1); ev(pad, "pointerdown", 1, 100, 300); ev(window, "pointermove", 1, 170, 300); expect(c.take().mag).toBe(0); ev(pad, "pointerdown", 1, 300, 300); ev(window, "pointermove", 1, 370, 300); expect(c.take().mag).toBe(2);
    c.lefty = false; c.thumb = true; ev(pad, "pointerdown", 1, 300, 300); ev(window, "pointermove", 1, 370, 300); expect(c.take().mag).toBe(2);
  });
  it("starts to run further out than it goes back to creeping, and says when it changes", () => {
    const said: boolean[] = []; c.onGait = (r) => said.push(r); const to = (k: number) => { ev(window, "pointermove", 1, 100 + 56 * k, 600); return c.take().mag; }; ev(pad, "pointerdown", 1, 100, 600); expect([0.05, 0.4, 0.58, 0.66, 0.56, 0.52, 0.46, 0.58].map(to)).toEqual([0, 1, 1, 2, 2, 2, 1, 1]); expect(said).toEqual([true, false]);
  });
  it("lets the stick follow once the thumb is past its edge", () => { let x = 0; c.onStick = (s) => { x = s.x; }; ev(pad, "pointerdown", 1, 60, 600); ev(window, "pointermove", 1, 60 + 56 * 1.1, 600); expect(x).toBeCloseTo(60, 1); ev(window, "pointermove", 1, 160, 600); expect(x).toBeCloseTo(160 - 56 * 1.1, 1); });
  it("sets a thing off from the walking half only right on its sign, and asks twice when it is too close", () => {
    const asked: number[] = []; c.hit = (x, y, tight) => (Math.hypot(x - 100, y - 400) < (tight ? 26 : 44) ? 5 : -1); const tap = (x: number) => { ev(pad, "pointerdown", 1, x, 400); ev(window, "pointerup", 1, x, 400); const i = c.take(); return i.pick === 7 ? i.aim - 2 : null; }; expect(tap(135)).toBe(null); expect(tap(120)).toBe(5); for (let i = 0; i < 9; i++) c.take();
    c.risky = () => true; c.onRisk = (i) => asked.push(i); expect(tap(100)).toBe(null); expect(asked).toEqual([5]); expect(tap(100)).toBe(5); for (let i = 0; i < 9; i++) c.take(); expect(tap(100)).toBe(null); const t = performance.now; performance.now = () => t.call(performance) + 1200; expect(tap(100)).toBe(null); performance.now = t;
  });
});
describe("the mouse", () => {
  it("shoots at what it is on, and throws at the street under it", () => { c.touch = false; c.range = () => 9; c.mouse = { dx: 0, dy: -4, used: true }; c.ground = { dx: 5.5, dy: 0 }; pad.dispatchEvent(new MouseEvent("mousedown", { bubbles: true, button: 0 })); expect(c.take().aim).toBe(192); window.dispatchEvent(new MouseEvent("mouseup", { button: 0 })); c.ready("bell", "keys", "KeyE"); key("keyup", "KeyE"); const i = c.take(); expect([i.aim, i.dist]).toEqual([0, 32]); expect(c.point).toEqual({ k: "at", dx: 5.5, dy: 0, r: 2.2 }); });
  it("finds the point at chest height nearer the camera than the one on the street", () => { const v = Object.create(View.prototype) as any; v.v3 = new THREE.Vector3(); v.width = 1280; v.height = 720; v.cam = new THREE.PerspectiveCamera(40, 1280 / 720, 0.5, 140); v.cam.position.set(20, 15, 30); v.cam.lookAt(20, 0, 20); v.cam.updateMatrixWorld(); const s = v.project(22, 17, 0.9), p = v.pick(s.x, s.y, 0.9), g = v.pick(s.x, s.y); expect(p.x).toBeCloseTo(22, 3); expect(p.y).toBeCloseTo(17, 3); expect(g.y).toBeLessThan(16.7); });
  it("widens the crosshair with the spread and says hit and kill", () => {
    const r = new Reticle(document.body), q = { on: true, x: 10, y: 20, gap: 0, over: false, far: false, load: -1, aim: false, carry: false }, ring = () => r.el.querySelector(".o.r")!.getAttribute("d"); for (let i = 0; i < 40; i++) r.frame(q, 0.05); expect(ring()).toBe(arcs(9)); for (let i = 0; i < 40; i++) r.frame({ ...q, gap: 20, over: true }, 0.05); expect(ring()).toBe(arcs(28)); expect(r.el.className).toContain("over");
    r.hit(false); r.frame(q, 0.01); expect(r.el.className).toContain("told"); r.frame(q, 0.1); expect(r.el.className).not.toContain("told"); r.hit(true); r.frame(q, 0.01); expect(r.el.className).toMatch(/told.*kill/); r.frame(q, 0.3); expect(r.el.className).not.toContain("kill"); r.frame({ ...q, on: false }, 0.01); expect(document.body.classList.contains("sighted")).toBe(false); r.dispose();
  });
});
