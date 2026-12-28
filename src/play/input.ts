/** Touch, keyboard, mouse and gamepad, turned into the simulation's small quantized inputs. */
import { AIM, B, FAR, type Input } from "../core/contract";
import type { Point } from "./targets";

const TAU = Math.PI * 2;
const steps = (a: number, n: number) => ((Math.round((a / TAU) * n) % n) + n) % n;
const q64 = (x: number, y: number) => steps(Math.atan2(y, x), 64);
const far = (d: number) => Math.max(1, Math.min(FAR, Math.round(d * FAR)));
export type Aimed = "bell" | "gadget";
/** A throw being readied. auto: at the spot the game picks. aim: along dx, dy, d from 0 to 1 of the reach. cancel: let go now and nothing is thrown. */
export interface AimState { what: Aimed; dx: number; dy: number; d: number; mode: "auto" | "aim" | "cancel"; by: "touch" | "mouse" | "keys" | "pad"; key?: string; /** when it was pressed, ms */ at?: number }
/** a press this short is a tap: it throws at the pointer at once, ms */
const TAP = 200;
/** The Set off button held down. tap: the thing that was chosen at the press. aim: the one that way. cancel: let go now and nothing goes off. */
export interface Grip { id: number; x: number; y: number; moved: boolean; i: number; a: number; d: number; mode: "tap" | "aim" | "cancel" }
const ARROWS = ["ArrowUp", "ArrowRight", "ArrowDown", "ArrowLeft"];
interface Finger { id: number; x: number; y: number; moved: boolean }

export class Controls {
  /** stick, -1 to 1 */
  sx = 0; sy = 0;
  aim: AimState | null = null;
  /** shoots on its own. Off: only while the player presses fire */
  auto = true;
  touch = typeof matchMedia !== "undefined" && matchMedia("(pointer: coarse)").matches; pads = false; enabled = true;
  /** the right stick of a gamepad */
  padAim: { dx: number; dy: number; d: number } | null = null;
  /** where the mouse points, in world meters from the player */
  mouse: { dx: number; dy: number; used: boolean } = { dx: 0, dy: 0, used: false };
  /** the same place on the street itself, for throws and for things to set off. A shot goes to chest height, and from up here that is another spot */
  ground: { dx: number; dy: number } | null = null;
  pick = 0; /** asked for: 1 the big move, 2 the bench, 3 the gun on the ground, 4 the same for the bag, 5 the bag itself */ call: 0 | 1 | 2 | 3 | 4 | 5 = 0; /** the hand a gun on the ground goes in: 0 the one in use, 1 or 2. 3 only shows the next one */ hand = 0; /** a key or button for the card of a gun on the ground, which knows whether it has been read */ onFloor: ((k: "swap" | "bag" | "other" | "one" | "two" | "next") => void) | null = null; /** an order to the open bench or table */ order: { pick: number; aim: number; dist: number } | null = null; quit = false; lefty = false;
  /** one-thumb play: a tap on the button side throws, a quick swipe dashes */
  thumb = false;
  /** the thing that goes off next, as last shown to the player */
  chosen: number | null = null; grip: Grip | null = null; /** a key stepped to it, so a mouse that lies still does not count */ tabbed = false;
  /** which thing is drawn at a place on the glass, or -1. tight: only right on it */
  hit: (x: number, y: number, tight: boolean) => number = () => -1;
  /** a thing that would hurt the player too: a tap on it asks for a second one */
  risky: (i: number) => boolean = () => false; onRisk: ((i: number) => void) | null = null; private asked = { i: -1, t: -1e9 };
  onSet: ((i: number) => void) | null = null; onNext: (() => void) | null = null;

  onStick: ((s: { x: number; y: number; dx: number; dy: number; on: boolean }) => void) | null = null;
  onPause: (() => void) | null = null; onKeyPick: ((n: number) => void) | null = null; onFirst: (() => void) | null = null; onBlur: (() => void) | null = null; onHelp: (() => void) | null = null;
  /** changed between creeping and running on a stick */
  onGait: ((run: boolean) => void) | null = null; private fast = false;
  /** the cards, bench or table that lie over the street, if any. Arrows and the D-pad move over its buttons */
  sheet: (() => HTMLElement | null) | null = null; /** closes it. False: there is nothing to close */ onClose: (() => boolean) | null = null;
  private over: HTMLElement | null = null; private overAt = 0; private spot = -1;
  /** the main button of a gamepad while a plate is open */
  onOk: (() => void) | null = null;
  /** the player turned shooting on its own on or off */
  onAuto: ((on: boolean) => void) | null = null;
  /** changed between touch and mouse, keys or gamepad */
  onDevice: ((touch: boolean) => void) | null = null;
  /** whether a press would do anything this tick: "soon" keeps it for up to a third of a second */
  can: ((b: number) => "yes" | "soon" | "no") | null = null;
  onDeny: ((b: number) => void) | null = null;
  /** how far a throw can go, m */
  reach: (what: Aimed) => number = (w) => (w === "bell" ? 11 : 8);
  /** what the right mouse button throws */
  right: () => Aimed = () => "gadget";
  /** how far out a quick tap may land, 0 to 1, so that nobody sets themself alight in a hurry */
  tapped: (what: Aimed, d: number) => number = (_w, d) => d;
  /** used on the spot, with nothing to aim */
  instant: (what: Aimed) => boolean = () => false;
  /** where to shoot when fire is pressed with no direction: the nearest of them, or straight ahead */
  nearest: () => number = () => 0;
  /** bends a thumb's rough direction toward someone close to it */
  help: (a: number) => number = (a) => a;
  /** how far a shot goes, m */
  range: () => number = () => 8;

  private stick: { id: number; x: number; y: number; x0: number; y0: number; t: number } | null = null;
  private press: Finger | null = null; private fire: (Finger & { a: number; d: number; aimed: boolean }) | null = null;
  private mouseFire = false; private padFire = false; /** ticks left in which a quick tap still gets its shot */ private late = 0; private lastFire = { a: 0, d: 0 };
  private taps = new Map<number, { x: number; y: number; t: number; i: number }>(); /** things asked to go off, one a tick */ private blow: number[] = []; private rest = 0; private did = -1;
  private queue = 0; private kept = 0; /** throws waiting their turn: one tick can carry only one aim */ private throws: { b: number; a: number; d: number }[] = [];
  private flick: { x: number; y: number } | null = null; private keys = new Set<string>(); private off: (() => void)[] = []; private wide = innerWidth > innerHeight; private padWas: boolean[] = []; private round: { el: HTMLElement; go: (e: PointerEvent) => void }[] = []; private padXY: { x: number; y: number } | null = null;

  constructor(private pad: HTMLElement, private radius = () => 56) {
    const on = (el: EventTarget, k: string, f: (e: any) => void, o?: AddEventListenerOptions) => { el.addEventListener(k, f, o); this.off.push(() => el.removeEventListener(k, f, o)); };
    on(pad, "pointerdown", (e: PointerEvent) => this.down(e));
    on(window, "pointermove", (e: PointerEvent) => this.move(e));
    on(window, "pointerup", (e) => this.up(e, false)); on(window, "pointercancel", (e) => this.up(e, true));
    // pointer events say nothing of a second mouse button while the first is down, mouse events do
    on(pad, "mousedown", (e: MouseEvent) => { if (this.touch || !this.enabled) return; /* the button that is not holding the throw: the left one throws for a key and keeps what the right one aims, the right one keeps what a key aims */ if (e.button === 0) { if (this.aim?.by === "mouse") this.aim = null; else if (this.aim) this.finish(); else this.mouseShoot(true); } else if (e.button === 2) { if (this.aim) this.aim = null; else this.ready(this.right(), "mouse"); } else if (e.button === 1) { e.preventDefault(); this.pads = false; this.setOff(this.chosen); } });
    on(window, "mouseup", (e: MouseEvent) => { if (e.button === 0) this.mouseShoot(false); else if (e.button === 2 && this.aim?.by === "mouse") this.finish(); });
    on(window, "pointerdown", () => document.documentElement.classList.remove("stepping"), { capture: true });
    on(window, "contextmenu", (e) => { if (this.enabled) e.preventDefault(); });
    on(pad, "wheel", (e: WheelEvent) => { if (!this.enabled || Math.abs(e.deltaY) < 4 || performance.now() - this.wheelAt < 220) return; this.wheelAt = performance.now(); this.tap(B.swap); }, { passive: true });
    on(window, "blur", () => { this.release(); this.onBlur?.(); });
    on(window, "keydown", (e: KeyboardEvent) => this.key(e));
    // a Mac never says that a key came up while Command was held
    on(window, "keyup", (e: KeyboardEvent) => { this.keys.delete(e.code); if (/^(Meta|OS)/.test(e.code)) this.keys.clear(); if (this.aim?.by === "keys" && this.aim.key === e.code) this.finish(); });
    // turned to the other side: every place on the glass now means something else, so what is held is let go
    on(window, "resize", () => { const w = innerWidth > innerHeight; if (w === this.wide) return; this.wide = w; this.lift(); this.press = this.fire = null; this.aim = this.grip = null; this.taps.clear(); });
  }
  private wheelAt = 0;

  // ---------------------------------------------------------------- touch
  private down(e: PointerEvent) {
    this.onFirst?.(); if (e.pointerType === "mouse") { this.device(false); this.mouse.used = true; return; } this.device(true); this.mouse.used = false;
    // a first finger means every earlier one has left the glass, even if the browser never said so
    if (e.isPrimary) { this.lift(); this.press = this.fire = null; this.aim = this.grip = null; this.taps.clear(); }
    const x = e.clientX, y = e.clientY, walk = this.walks(x), t = performance.now();
    if (this.enabled) {
      // what lies under the finger is looked up as it lands: the street moves on while it is down. On the walking half only a tap right on the sign counts
      let i = this.hit(x, y, true); const b = i < 0 && !walk ? this.close(x, y, this.thumb ? 14 : 40) : null; if (b) { b.go(e); return; } if (i < 0 && !walk && !this.thumb) i = this.hit(x, y, false); if (i >= 0) { this.taps.set(e.pointerId, { x, y, t, i }); e.preventDefault(); }
    }
    if (!walk && !this.thumb) { e.preventDefault(); return; }
    // a second finger on the walking side takes the stick over from one that landed near the buttons
    if (this.stick && (this.walks(this.stick.x) || !walk)) return;
    this.stick = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now() }; this.sx = this.sy = 0; this.onStick?.({ x: e.clientX, y: e.clientY, dx: 0, dy: 0, on: true }); e.preventDefault();
  }
  private walks(x: number) { return this.lefty ? x > innerWidth * 0.5 : x < innerWidth * 0.5; }
  /** the round button that a thumb just missed: the nearest whose edge is within r pixels */
  private close(x: number, y: number, r: number) {
    let best: { go: (e: PointerEvent) => void } | null = null, bv = r; for (const b of this.round) { const q = b.el.getBoundingClientRect(); if (!q.width) continue; const v = Math.hypot(x - q.left - q.width / 2, y - q.top - q.height / 2) - q.width / 2; if (v > bv) continue; const c = getComputedStyle(b.el); if (c.visibility === "hidden" || c.display === "none" || c.pointerEvents === "none" || c.opacity === "0") continue; bv = v; best = b; } return best;
  }
  private move(e: PointerEvent) {
    const s = this.stick;
    if (s && e.pointerId === s.id) { const R = this.radius(); let dx = e.clientX - s.x, dy = e.clientY - s.y; const d = Math.hypot(dx, dy); if (d > R * 1.1) { s.x += (dx / d) * (d - R * 1.1); s.y += (dy / d) * (d - R * 1.1); dx = e.clientX - s.x; dy = e.clientY - s.y; } const m = Math.min(1, d / R), l = d || 1; this.sx = (dx / l) * m; this.sy = (dy / l) * m; this.onStick?.({ x: s.x, y: s.y, dx: this.sx * R, dy: this.sy * R, on: true }); }
    const p = this.press, q = this.aim;
    if (p && q && e.pointerId === p.id) { const dx = e.clientX - p.x, dy = e.clientY - p.y, d = Math.hypot(dx, dy); if (d > 14) p.moved = true; if (p.moved) { q.mode = d > 12 ? "aim" : "cancel"; q.dx = dx / (d || 1); q.dy = dy / (d || 1); q.d = Math.min(1, Math.max(0, d - 10) / 78); } }
    const w = this.taps.get(e.pointerId); if (w && Math.hypot(e.clientX - w.x, e.clientY - w.y) >= 12) this.taps.delete(e.pointerId);
    const g = this.grip; if (g && e.pointerId === g.id) { const dx = e.clientX - g.x, dy = e.clientY - g.y, d = Math.hypot(dx, dy); if (d > 14) g.moved = true; if (g.moved) { g.mode = d > 12 ? "aim" : "cancel"; g.a = Math.atan2(dy, dx); g.d = Math.min(1, Math.max(0, d - 10) / 78); } }
    const f = this.fire; if (f && e.pointerId === f.id) { const dx = e.clientX - f.x, dy = e.clientY - f.y, d = Math.hypot(dx, dy); if (d > 12) { f.moved = f.aimed = true; f.a = Math.atan2(dy, dx); f.d = Math.min(1, Math.max(0.15, (d - 6) / 70)); } }
  }
  private up(e: PointerEvent, cancel: boolean) {
    const w = this.taps.get(e.pointerId), on = !!w && !cancel && performance.now() - w.t < 250 && Math.hypot(e.clientX - w.x, e.clientY - w.y) < 12; this.taps.delete(e.pointerId); if (on) this.touchOff(w.i);
    if (this.stick?.id === e.pointerId) {
      const q = this.stick, dx = e.clientX - q.x0, dy = e.clientY - q.y0, d = Math.hypot(dx, dy);
      if (this.thumb && !cancel && !on && performance.now() - q.t < 240) { if (d < 12) { const w = innerWidth; if (this.lefty ? q.x0 < w * 0.5 : q.x0 > w * 0.5) this.send("bell"); } else if (d > 42) { this.flick = { x: dx / d, y: dy / d }; this.tap(B.dash); } } this.lift();
    }
    if (this.press?.id === e.pointerId) { this.press = null; if (cancel) this.aim = null; else this.finish(); }
    if (this.fire?.id === e.pointerId) this.fire = null;
    const g = this.grip; if (g && g.id === e.pointerId) { this.grip = null; if (!cancel && g.mode !== "cancel") this.setOff(g.mode === "tap" ? g.i : this.chosen); }
  }
  /** a tap right on a thing. One that stands too close needs a second tap within a second */
  private touchOff(i: number) { const t = performance.now(); if (this.risky(i) && (this.asked.i !== i || t - this.asked.t > 1000)) { this.asked = { i, t }; this.onRisk?.(i); return; } this.asked.i = -1; this.setOff(i, true); }
  private lift() { if (!this.stick) return; this.stick = null; this.sx = this.sy = 0; this.onStick?.({ x: 0, y: 0, dx: 0, dy: 0, on: false }); }
  private device(touch: boolean) { if (touch === this.touch) return; this.touch = touch; this.onDevice?.(touch); }

  // ---------------------------------------------------------------- keys and mouse
  private key(e: KeyboardEvent) {
    // the pause and the results: arrows move over their buttons, as the D-pad does. A slider keeps left and right for itself
    if (!this.enabled && !e.metaKey && !e.ctrlKey) { const lay = this.sheet?.() ?? null, way = ARROWS.indexOf(e.code); if (lay && way >= 0 && !(way % 2 && (e.target as HTMLElement)?.matches?.("input"))) { e.preventDefault(); this.step(lay, way); return; } }
    if ((e.target as HTMLElement)?.closest?.("input,textarea,select") || e.metaKey || e.ctrlKey) return;
    const k = e.code, sh = this.enabled ? this.lying() : null; if (sh) { this.sheetKey(e, k, sh); return; } if (/^(Arrow|Space|Tab)/.test(k) && this.enabled) e.preventDefault(); if (e.repeat) return; this.pads = false; this.keys.add(k); this.onFirst?.();
    if (k === "Escape" && this.grip) { this.grip = null; return; } if (k === "Escape" && this.aim) { this.aim = null; this.press = null; return; }
    if (k === "Escape" || k === "KeyP") this.onPause?.();
    this.pickKey(k);
    if (!this.enabled) return; if (/^(Key[WASD]|Arrow)/.test(k)) this.device(false);
    if (k === "Space") this.tap(B.dash); if (k === "KeyE") this.ready("bell", "keys", k); if (k === "KeyF") this.floor("swap"); if (k === "KeyB") this.floor("bag"); if (k === "KeyI") this.call = 5; if (k === "Digit1") this.onFloor?.("one"); if (k === "Digit2") this.onFloor?.("two"); if (k === "KeyN") this.onFloor?.("next"); if (k === "KeyQ") this.ready("gadget", "keys", k);
    if (k === "KeyX") this.tap(B.swap); if (k === "KeyG") this.setOff(this.chosen); if (k === "Tab") { this.tabbed = true; this.onNext?.(); } if (k === "KeyC") this.setAuto(!this.auto); if (k === "KeyR") this.reload(); if (k === "KeyV") this.call = 1; if (k === "KeyT") this.call = 2; if (k === "KeyH") this.onHelp?.(); if (k === "Enter") this.late = 8;
  }
  private pickKey(k: string) { const n = "Digit1 Digit2 Digit3 KeyR Digit0 Digit4 KeyT KeyI".split(" ").indexOf(k); if (n >= 0) this.onKeyPick?.(n + 1); }

  // ---------------------------------------------------------------- cards, bench and table
  /** what lies over the street now, and since when */
  private lying(): HTMLElement | null { const q = this.sheet?.() ?? null; if (q !== this.over) { this.over = q; this.overAt = performance.now(); this.spot = -1; } return q; }
  /** it only just came up: a key pressed for the fight must not pick a card */
  private get young() { return performance.now() - this.overAt < 400; }
  private sheetKey(e: KeyboardEvent, k: string, sh: HTMLElement) {
    const way = ARROWS.indexOf(k), press = k === "Enter" || k === "Space" || k === "NumpadEnter"; if (way >= 0 || (press && (this.young || e.repeat))) e.preventDefault(); if (e.repeat && way < 0) return; this.pads = false; this.onFirst?.();
    // what is held down for walking still counts once the street is back
    if (!press && k !== "Tab" && !e.repeat) this.keys.add(k); if (this.young) { if (k === "Escape" && !this.onClose?.()) this.onPause?.(); return; }
    if (k === "Escape") { if (!this.onClose?.()) this.onPause?.(); } else if (k === "KeyP") this.onPause?.(); else if (way >= 0) this.step(sh, way); else this.pickKey(k);
  }
  /** moves to the next button up, right, down or left */
  private step(sh: HTMLElement, way: number) {
    const all = this.buttons(sh); if (!all.length) return; const now = all.indexOf(document.activeElement as HTMLElement), bar = all[now] as HTMLInputElement | undefined; if (bar?.type === "range" && way % 2) { if (way === 1) bar.stepUp(5); else bar.stepDown(5); bar.dispatchEvent(new Event("input", { bubbles: true })); return; } if (now < 0) { this.focus(all, this.spot >= 0 ? this.spot : 0); return; }
    const box = all.map((b) => b.getBoundingClientRect()), mid = (q: DOMRect) => [q.left + q.width / 2, q.top + q.height / 2], [x, y] = mid(box[now]); let to = -1, bv = 1e9;
    if (box.some((q) => q.width)) box.forEach((q, i) => { if (i === now) return; const [X, Y] = mid(q), dx = X - x, dy = Y - y, on = [-dy, dx, dy, -dx][way], off = Math.abs(way % 2 ? dy : dx), v = on + off * 2.2; if (on > 6 && v < bv) { bv = v; to = i; } }); else to = Math.max(0, Math.min(all.length - 1, now + (way === 1 || way === 2 ? 1 : -1)));
    if (to >= 0) this.focus(all, to);
  }
  private buttons(sh: HTMLElement) { return [...sh.querySelectorAll<HTMLElement>("button:not([disabled]), input, summary")]; }
  private focus(all: HTMLElement[], i: number) { this.spot = Math.max(0, Math.min(all.length - 1, i)); const b = all[this.spot]; document.documentElement.classList.add("stepping"); b?.focus(); b?.scrollIntoView?.({ block: "nearest" }); }
  /** presses the button that has the focus, and stays on its place when the sheet is drawn anew */
  private pressIt(sh: HTMLElement): boolean { const all = this.buttons(sh), i = all.indexOf(document.activeElement as HTMLElement); if (i < 0) return false; this.spot = i; all[i].click(); this.keep(sh); return true; }
  private keep(sh: HTMLElement) { if (!sh.isConnected || sh.contains(document.activeElement)) return; const all = this.buttons(sh); if (all.length) this.focus(all, Math.max(0, this.spot)); }
  private mouseShoot(on: boolean) { if (on) { this.pads = false; this.mouse.used = true; this.late = 8; } this.mouseFire = on; }
  private floor(k: "swap" | "bag") { if (this.onFloor) this.onFloor(k); else { this.hand = 0; this.call = k === "swap" ? 3 : 4; } }
  reload() { if (this.enabled && !this.pick) this.pick = 6; }
  setAuto(on: boolean) { if (this.auto === on) return; this.auto = on; this.onAuto?.(on); }

  // ---------------------------------------------------------------- throws
  /** starts readying a throw: it shows where it will land, and goes when the button, key or finger is let go */
  ready(what: Aimed, by: AimState["by"], key?: string) {
    if (!this.enabled || this.aim) return; if (this.can?.(what === "bell" ? B.bell : B.gadget) === "no" || this.instant(what)) { this.send(what); return; }
    this.aim = { what, dx: 1, dy: 0, d: 0, mode: "auto", by, key, at: performance.now() }; this.track();
  }
  /** keeps a throw aimed by mouse or stick on what it points at */
  track() {
    const q = this.aim; if (!q) return;
    if (q.by === "pad") { const p = this.padAim; q.mode = p ? "aim" : "auto"; if (p) { q.dx = p.dx; q.dy = p.dy; q.d = p.d; } }
    else if (q.by !== "touch" && this.mouse.used) { const m = this.ground ?? this.mouse, l = Math.hypot(m.dx, m.dy); q.mode = "aim"; q.dx = l ? m.dx / l : 1; q.dy = l ? m.dy / l : 0; q.d = Math.min(1, l / this.reach(q.what)); }
  }
  private finish() { this.track(); const q = this.aim; this.aim = null; if (!q || q.mode === "cancel") return; if (q.mode === "aim" && (q.by === "mouse" || q.by === "keys") && performance.now() - (q.at ?? 0) < TAP) q.d = this.tapped(q.what, q.d); if (q.mode === "aim") this.send(q.what, steps(Math.atan2(q.dy, q.dx), AIM), far(q.d)); else this.send(q.what); }
  /** throws: at a point, or with no distance at the spot the game picks */
  send(what: Aimed, a = 0, d = 0) { const b = what === "bell" ? B.bell : B.gadget, old = this.throws.find((q) => q.b === b); if (old) { old.a = a; old.d = d; } else this.throws.push({ b, a, d }); }

  // ---------------------------------------------------------------- things to set off
  /** Sets off one thing. on: the player touched the thing itself. A second press right behind the first does nothing, so a double tap can't take the next one too. */
  setOff(i: number | null, on = false) { if (i === null || i < 0 || !this.enabled || this.blow.includes(i) || (on ? this.rest > 0 && i === this.did : this.rest > 0 || this.blow.length)) return; this.blow.push(i); this.onSet?.(i); }
  /** what the player points at right now */
  get point(): Point | null {
    const g = this.grip, p = this.padAim, m = this.ground ?? this.mouse; if (g) return g.mode === "aim" ? { k: "way", a: g.a, wide: 1.2, far: g.d, only: true } : { k: "one", i: g.i, only: true };
    if (p && !this.aim) return { k: "way", a: Math.atan2(p.dy, p.dx), wide: 0.61 }; return !this.touch && !this.pads && !this.tabbed && this.mouse.used ? { k: "at", dx: m.dx, dy: m.dy, r: 2.2 } : null;
  }

  // ---------------------------------------------------------------- shooting
  /** which way the player shoots by hand right now */
  private shooting(): { a: number; d: number } | null {
    const f = this.fire, m = this.mouse; if (f) return f.aimed ? { a: this.help(f.a), d: f.d } : { a: this.nearest(), d: 0 };
    if (this.mouseFire || (this.keys.has("Enter") && m.used)) return { a: Math.atan2(m.dy, m.dx), d: Math.min(1, Math.hypot(m.dx, m.dy) / this.range()) };
    if (this.padFire) return this.padAim ? { a: this.help(Math.atan2(this.padAim.dy, this.padAim.dx)), d: this.padAim.d } : { a: this.nearest(), d: 0 };
    return this.keys.has("Enter") ? { a: this.nearest(), d: 0 } : null;
  }
  /** where a shot would go now: by hand if fire is held, else where the mouse or the right stick points. d: share of the reach, 0 for no distance given */
  get shot(): { a: number; d: number; held: boolean } | null {
    const s = this.shooting(), p = this.padAim, m = this.mouse; if (s) return { ...s, held: true }; if (p) return { a: this.help(Math.atan2(p.dy, p.dx)), d: p.d, held: false };
    return !this.touch && !this.pads && m.used ? { a: Math.atan2(m.dy, m.dx), d: Math.min(1, Math.hypot(m.dx, m.dy) / this.range()), held: false } : null;
  }
  /** the way the player means to face, in radians, or null to face where they walk */
  get look(): number | null {
    const q = this.aim; if (q?.mode === "aim") return Math.atan2(q.dy, q.dx); const s = this.shooting(); if (s) return s.a;
    if (this.padAim) return Math.atan2(this.padAim.dy, this.padAim.dx); return !this.touch && this.mouse.used ? Math.atan2(this.mouse.dy, this.mouse.dx) : null;
  }
  /** the line a shot is being aimed along, if a thumb or stick aims it */
  get line(): number | null { return this.fire?.aimed ? this.help(this.fire.a) : this.padAim && !this.aim ? this.help(Math.atan2(this.padAim.dy, this.padAim.dx)) : null; }
  get firing() { return !!this.fire || this.mouseFire || this.padFire || this.keys.has("Enter"); }

  /** forgets presses and throws that were not used yet. What is still held down stays held */
  clearPresses() { this.queue = this.kept = 0; this.throws = []; this.blow = []; this.rest = 0; this.call = 0; this.order = null; this.pick = 0; this.late = 0; this.flick = null; this.aim = this.grip = null; this.press = null; }
  /** lets go of everything held: keys, stick, a throw being aimed, and presses not yet used */
  release() { this.clearPresses(); this.keys.clear(); this.lift(); this.fire = null; this.taps.clear(); this.chosen = null; this.mouseFire = this.padFire = false; this.fast = false; this.sx = this.sy = 0; }

  // ---------------------------------------------------------------- buttons on the glass
  /** hears a press on a button, and a thumb that just missed it */
  private answer(el: HTMLElement, go: (e: PointerEvent) => void) { el.addEventListener("pointerdown", go); if (el.classList.contains("rb")) this.round.push({ el, go }); }
  /** makes a button that throws on a tap and aims on a drag */
  bindAim(el: HTMLElement, what: Aimed) {
    this.answer(el, (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); if (e.pointerType !== "mouse") { this.device(true); this.mouse.used = false; } if (this.press && !e.isPrimary) return; this.aim = null; this.ready(what, "touch"); this.press = this.aim ? { id: e.pointerId, x: e.clientX, y: e.clientY, moved: false } : null; });
    el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) this.send(what); });
  }
  /** makes the button that sets a thing off: a tap for the one it shows, a drag for the one that way */
  bindSet(el: HTMLElement) {
    this.answer(el, (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); if (e.pointerType !== "mouse") { this.device(true); this.mouse.used = false; } if ((this.grip && !e.isPrimary) || this.chosen === null) return; this.grip = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: false, i: this.chosen, a: 0, d: 0, mode: "tap" }; });
    el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) this.setOff(this.chosen); });
  }
  /** makes a button that shoots while held: at the nearest of them, or where the thumb drags it */
  bindFire(el: HTMLElement) {
    this.answer(el, (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); if (e.pointerType !== "mouse") { this.device(true); this.mouse.used = false; } if (this.fire && !e.isPrimary) return; this.fire = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: false, a: 0, d: 0, aimed: false }; this.late = 8; });
    el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) { this.lastFire = { a: this.nearest(), d: 0 }; this.late = 8; } });
  }
  bindTap(el: HTMLElement, f: () => void) { this.answer(el, (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); f(); }); el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) f(); }); }
  tap(b: number) { this.queue |= b; }

  // ---------------------------------------------------------------- gamepad
  private gamepad() {
    const g = typeof navigator !== "undefined" && navigator.getGamepads ? [...navigator.getGamepads()].find((q) => q && q.connected && q.mapping === "standard") : null;
    if (!g) { this.pads = this.padFire = false; this.padAim = null; if (this.aim?.by === "pad") this.aim = null; return null; }
    const now = g.buttons.map((b) => b.pressed), hit = (i: number) => now[i] && !this.padWas[i], let_ = (i: number) => !now[i] && this.padWas[i]; if (now.some((v) => v)) { this.pads = true; this.onFirst?.(); }
    const ax = g.axes[2] ?? 0, ay = g.axes[3] ?? 0, am = Math.hypot(ax, ay); this.padAim = am > 0.3 ? { dx: ax / am, dy: ay / am, d: Math.min(1, (am - 0.2) / 0.75) } : null; if (this.padAim) this.pads = true;
    const sh = this.lying(); if (sh && this.pads) this.keep(sh); if (sh) { const way = [12, 15, 13, 14].findIndex((i) => hit(i)); if (way >= 0) this.step(sh, way); }
    if (sh && this.enabled) { if (hit(9) && !this.onClose?.()) this.onPause?.(); if (hit(0) && !this.young) this.pressIt(sh); if (hit(1)) this.onClose?.(); else if (hit(8)) this.onKeyPick?.(8); this.padWas = now; this.padFire = now[7] ?? false; return this.padStick(g); }
    if (!this.enabled) { if (hit(9) || hit(1)) this.onPause?.(); if (hit(0) && !(sh && this.pressIt(sh))) this.onOk?.(); this.padWas = now; this.padFire = false; return null; }
    if (hit(0)) this.tap(B.dash); if (hit(1)) { if (this.aim?.by === "pad") this.aim = null; else this.setAuto(!this.auto); } if (hit(2)) this.setOff(this.chosen); if (hit(3)) this.tap(B.swap); if (hit(9)) this.onPause?.();
    // hold a bumper to aim with the right stick, let go to throw
    for (const [i, what] of [[5, "bell"], [6, "bell"], [4, "gadget"]] as const) { if (hit(i)) this.ready(what, "pad", String(i)); if (let_(i) && this.aim?.by === "pad" && this.aim.key === String(i)) this.finish(); }
    if (hit(7)) this.late = 8; this.padFire = now[7] ?? false;
    if (hit(14)) this.floor("bag"); if (hit(12)) this.floor("swap"); if (hit(15)) this.onFloor?.("other"); if (hit(8)) this.call = 5; if (hit(11)) this.reload(); if (hit(10)) this.call = 1; if (hit(13)) this.call = 2;
    this.padWas = now; return this.padStick(g);
  }
  private padStick(g: Gamepad) { const x = g.axes[0] ?? 0, y = g.axes[1] ?? 0; return Math.hypot(x, y) > 0.2 ? { x, y } : null; }
  poll() { this.lying(); this.padXY = this.gamepad(); }

  /** one tick of input; button presses are sent once */
  take(): Input {
    let x = this.sx, y = this.sy; const k = this.keys, has = (...a: string[]) => a.some((c) => k.has(c)); const kx = (has("KeyD", "ArrowRight") ? 1 : 0) - (has("KeyA", "ArrowLeft") ? 1 : 0), ky = (has("KeyS", "ArrowDown") ? 1 : 0) - (has("KeyW", "ArrowUp") ? 1 : 0);
    if (this.rest) this.rest--; let m = Math.hypot(x, y), soft = true; if (kx || ky) { soft = false; x = kx; y = ky; m = has("ShiftLeft", "ShiftRight") ? 0.4 : 1; } else if (this.flick) { soft = false; x = this.flick.x; y = this.flick.y; m = 1; } else if (this.padXY) { x = this.padXY.x; y = this.padXY.y; m = Math.hypot(x, y); }
    // a thumb that hovers on the edge between creeping and running must not flip back and forth, so it takes less to keep running than to start
    if (soft) { const f = m >= (this.fast ? 0.5 : 0.62); if (f !== this.fast) { this.fast = f; if (m >= 0.14) this.onGait?.(f); } }
    const mag = (m < 0.14 ? 0 : (soft ? !this.fast : m < 0.62) ? 1 : 2) as 0 | 1 | 2;
    // a press that comes a moment too early waits for its button. One that can't work says so at once
    let b = this.queue, wait = 0; const t = this.throws[0]; if (t) b |= t.b;
    if (this.can) for (const q of [B.dash, B.bell, B.gadget, B.swap]) if (b & q) { const c = this.can(q); if (c === "yes") continue; b &= ~q; if (c === "soon" && this.kept < 10) wait |= q; else if (c === "no" || q !== B.dash) this.onDeny?.(q); }
    this.kept = wait ? this.kept + 1 : 0; const thrown = !!t && (b & t.b) !== 0; if (t && !(wait & t.b)) this.throws.shift(); else if (t && this.throws.length > 1) this.throws.push(this.throws.shift()!);
    this.queue = wait & B.dash; if (!(wait & B.dash)) this.flick = null;
    // a quick tap on fire gets its one shot even if the gun needs a moment
    const now = this.shooting(); if (now) this.lastFire = now; const shoot = now ?? (this.late > 0 ? this.lastFire : null); if (this.late > 0) { this.late--; if (!this.can || this.can(B.fire) === "yes") this.late = 0; }
    const i: Input = { dir: mag ? q64(x, y) : 0, mag, b: b | (this.auto ? 0 : B.hold) | (shoot ? B.fire : 0) | (this.quit ? B.quit : 0), aim: 0, dist: 0, pick: this.pick }; this.pick = 0;
    if (thrown) { i.aim = t.a; i.dist = t.d; } else if (this.call && !i.pick) { i.pick = 7; i.aim = [0, 0, 1, 254, 255, 1][this.call]; i.dist = this.call === 3 ? this.hand : this.call === 5 ? 1 : 0; if (this.call === 1) { const w = shoot?.a ?? this.look; if (w !== null && w !== undefined) i.dist = 1 + (Math.round(((w / 6.283185307179586) % 1 + 1) * 62) % 62); } /* a big move goes where you point */ i.b &= ~(B.fire | B.bell | B.gadget); this.call = 0; }
    else if (this.blow.length && !i.pick) { this.did = this.blow.shift()!; i.pick = 7; i.aim = this.did + 2; i.b &= ~(B.fire | B.bell | B.gadget); this.rest = 8; if (shoot && !now) this.late = Math.max(1, this.late); }
    else if (shoot) { i.aim = steps(shoot.a, AIM); i.dist = shoot.d ? far(shoot.d) : 0; } return i;
  }
  dispose() { for (const f of this.off) f(); }
}
