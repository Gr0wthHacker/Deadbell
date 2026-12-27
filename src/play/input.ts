/** Touch, keyboard, mouse and gamepad, turned into the simulation's small quantized inputs. */
import { AIM, B, FAR, type Input } from "../core/contract";
import type { Point } from "./targets";

const TAU = Math.PI * 2;
const steps = (a: number, n: number) => ((Math.round((a / TAU) * n) % n) + n) % n;
const q64 = (x: number, y: number) => steps(Math.atan2(y, x), 64);
const far = (d: number) => Math.max(1, Math.min(FAR, Math.round(d * FAR)));
export type Aimed = "bell" | "gadget";
/** A throw being readied. auto: at the spot the game picks. aim: along dx, dy, d from 0 to 1 of the reach. cancel: let go now and nothing is thrown. */
export interface AimState { what: Aimed; dx: number; dy: number; d: number; mode: "auto" | "aim" | "cancel"; by: "touch" | "mouse" | "keys" | "pad"; key?: string }
/** The Set off button held down. tap: the thing that was chosen at the press. aim: the one that way. cancel: let go now and nothing goes off. */
export interface Grip { id: number; x: number; y: number; moved: boolean; i: number; a: number; d: number; mode: "tap" | "aim" | "cancel" }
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
  pick = 0; /** asked for: 1 the big move, 2 the bench, 3 the gun on the ground, 4 the same for the bag */ call: 0 | 1 | 2 | 3 | 4 = 0; /** an order to the open bench or table */ order: { pick: number; aim: number; dist: number } | null = null; quit = false; lefty = false;
  /** one-thumb play: a tap on the button side throws, a quick swipe dashes */
  thumb = false;
  /** the thing that goes off next, as last shown to the player */
  chosen: number | null = null; grip: Grip | null = null; /** a key stepped to it, so a mouse that lies still does not count */ tabbed = false;
  /** which thing is drawn at a place on the glass, or -1. tight: only right on it */
  hit: (x: number, y: number, tight: boolean) => number = () => -1;
  onSet: ((i: number) => void) | null = null; onNext: (() => void) | null = null;

  onStick: ((s: { x: number; y: number; dx: number; dy: number; on: boolean }) => void) | null = null;
  onPause: (() => void) | null = null; onKeyPick: ((n: number) => void) | null = null; onFirst: (() => void) | null = null; onBlur: (() => void) | null = null; onHelp: (() => void) | null = null;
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
  private flick: { x: number; y: number } | null = null; private keys = new Set<string>(); private off: (() => void)[] = []; private wide = innerWidth > innerHeight; private padWas: boolean[] = []; private padXY: { x: number; y: number } | null = null;

  constructor(private pad: HTMLElement, private radius = () => 56) {
    const on = (el: EventTarget, k: string, f: (e: any) => void, o?: AddEventListenerOptions) => { el.addEventListener(k, f, o); this.off.push(() => el.removeEventListener(k, f, o)); };
    on(pad, "pointerdown", (e: PointerEvent) => this.down(e));
    on(window, "pointermove", (e: PointerEvent) => this.move(e));
    on(window, "pointerup", (e) => this.up(e, false)); on(window, "pointercancel", (e) => this.up(e, true));
    // pointer events say nothing of a second mouse button while the first is down, mouse events do
    on(pad, "mousedown", (e: MouseEvent) => { if (this.touch || !this.enabled) return; if (e.button === 0) { if (this.aim) this.finish(); else this.mouseShoot(true); } else if (e.button === 2) this.ready("bell", "mouse"); else if (e.button === 1) { e.preventDefault(); this.pads = false; this.setOff(this.chosen); } });
    on(window, "mouseup", (e: MouseEvent) => { if (e.button === 0) this.mouseShoot(false); else if (e.button === 2 && this.aim?.by === "mouse") this.finish(); });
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
    // what lies under the finger is looked up as it lands: the street moves on while it is down
    if (this.enabled) { const i = this.hit(e.clientX, e.clientY, this.thumb && (this.lefty ? e.clientX < innerWidth * 0.5 : e.clientX > innerWidth * 0.5)); if (i >= 0) { this.taps.set(e.pointerId, { x: e.clientX, y: e.clientY, t: performance.now(), i }); e.preventDefault(); } }
    // a second finger on the walking side takes the stick over from one that landed near the buttons
    if (this.stick) { const w = innerWidth, side = (x: number) => (this.lefty ? x > w * 0.5 : x < w * 0.5); if (side(this.stick.x) || !side(e.clientX)) return; }
    this.stick = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now() }; this.sx = this.sy = 0; this.onStick?.({ x: e.clientX, y: e.clientY, dx: 0, dy: 0, on: true }); e.preventDefault();
  }
  private move(e: PointerEvent) {
    const s = this.stick;
    if (s && e.pointerId === s.id) { const R = this.radius(); let dx = e.clientX - s.x, dy = e.clientY - s.y; const d = Math.hypot(dx, dy); if (d > R * 1.35) { s.x += (dx / d) * (d - R * 1.35); s.y += (dy / d) * (d - R * 1.35); dx = e.clientX - s.x; dy = e.clientY - s.y; } const m = Math.min(1, d / R), l = d || 1; this.sx = (dx / l) * m; this.sy = (dy / l) * m; this.onStick?.({ x: s.x, y: s.y, dx: this.sx * R, dy: this.sy * R, on: true }); }
    const p = this.press, q = this.aim;
    if (p && q && e.pointerId === p.id) { const dx = e.clientX - p.x, dy = e.clientY - p.y, d = Math.hypot(dx, dy); if (d > 14) p.moved = true; if (p.moved) { q.mode = d > 12 ? "aim" : "cancel"; q.dx = dx / (d || 1); q.dy = dy / (d || 1); q.d = Math.min(1, Math.max(0, d - 10) / 78); } }
    const w = this.taps.get(e.pointerId); if (w && Math.hypot(e.clientX - w.x, e.clientY - w.y) >= 12) this.taps.delete(e.pointerId);
    const g = this.grip; if (g && e.pointerId === g.id) { const dx = e.clientX - g.x, dy = e.clientY - g.y, d = Math.hypot(dx, dy); if (d > 14) g.moved = true; if (g.moved) { g.mode = d > 12 ? "aim" : "cancel"; g.a = Math.atan2(dy, dx); g.d = Math.min(1, Math.max(0, d - 10) / 78); } }
    const f = this.fire; if (f && e.pointerId === f.id) { const dx = e.clientX - f.x, dy = e.clientY - f.y, d = Math.hypot(dx, dy); if (d > 12) { f.moved = f.aimed = true; f.a = Math.atan2(dy, dx); f.d = Math.min(1, Math.max(0.15, (d - 6) / 70)); } }
  }
  private up(e: PointerEvent, cancel: boolean) {
    const w = this.taps.get(e.pointerId), on = !!w && !cancel && performance.now() - w.t < 250 && Math.hypot(e.clientX - w.x, e.clientY - w.y) < 12; this.taps.delete(e.pointerId); if (on) this.setOff(w.i, true);
    if (this.stick?.id === e.pointerId) {
      const q = this.stick, dx = e.clientX - q.x0, dy = e.clientY - q.y0, d = Math.hypot(dx, dy);
      if (this.thumb && !cancel && !on && performance.now() - q.t < 240) { if (d < 12) { const w = innerWidth; if (this.lefty ? q.x0 < w * 0.5 : q.x0 > w * 0.5) this.send("bell"); } else if (d > 42) { this.flick = { x: dx / d, y: dy / d }; this.tap(B.dash); } } this.lift();
    }
    if (this.press?.id === e.pointerId) { this.press = null; if (cancel) this.aim = null; else this.finish(); }
    if (this.fire?.id === e.pointerId) this.fire = null;
    const g = this.grip; if (g && g.id === e.pointerId) { this.grip = null; if (!cancel && g.mode !== "cancel") this.setOff(g.mode === "tap" ? g.i : this.chosen); }
  }
  private lift() { if (!this.stick) return; this.stick = null; this.sx = this.sy = 0; this.onStick?.({ x: 0, y: 0, dx: 0, dy: 0, on: false }); }
  private device(touch: boolean) { if (touch === this.touch) return; this.touch = touch; this.onDevice?.(touch); }

  // ---------------------------------------------------------------- keys and mouse
  private key(e: KeyboardEvent) {
    if ((e.target as HTMLElement)?.closest?.("input,textarea,select") || e.metaKey || e.ctrlKey) return;
    const k = e.code; if (/^(Arrow|Space|Tab)/.test(k) && this.enabled) e.preventDefault(); if (e.repeat) return; this.pads = false; this.keys.add(k); this.onFirst?.();
    if (k === "Escape" && this.grip) { this.grip = null; return; } if (k === "Escape" && this.aim) { this.aim = null; this.press = null; return; }
    if (k === "Escape" || k === "KeyP") this.onPause?.();
    const n = "Digit1 Digit2 Digit3 KeyR Digit0 Digit4 KeyT".split(" ").indexOf(k); if (n >= 0) this.onKeyPick?.(n + 1);
    if (!this.enabled) return; if (/^(Key[WASD]|Arrow)/.test(k)) this.device(false);
    if (k === "Space") this.tap(B.dash); if (k === "KeyE") this.ready("bell", "keys", k); if (k === "KeyF") this.call = 3; if (k === "KeyB") this.call = 4; if (k === "KeyQ") this.ready("gadget", "keys", k);
    if (k === "KeyX") this.tap(B.swap); if (k === "KeyG") this.setOff(this.chosen); if (k === "Tab") { this.tabbed = true; this.onNext?.(); } if (k === "KeyC") this.setAuto(!this.auto); if (k === "KeyR") this.reload(); if (k === "KeyV") this.call = 1; if (k === "KeyT") this.call = 2; if (k === "KeyH") this.onHelp?.(); if (k === "Enter") this.late = 8;
  }
  private mouseShoot(on: boolean) { if (on) { this.pads = false; this.mouse.used = true; this.late = 8; } this.mouseFire = on; }
  reload() { if (this.enabled && !this.pick) this.pick = 6; }
  setAuto(on: boolean) { if (this.auto === on) return; this.auto = on; this.onAuto?.(on); }

  // ---------------------------------------------------------------- throws
  /** starts readying a throw: it shows where it will land, and goes when the button, key or finger is let go */
  ready(what: Aimed, by: AimState["by"], key?: string) {
    if (!this.enabled || this.aim) return; if (this.can?.(what === "bell" ? B.bell : B.gadget) === "no" || this.instant(what)) { this.send(what); return; }
    this.aim = { what, dx: 1, dy: 0, d: 0, mode: "auto", by, key }; this.track();
  }
  /** keeps a throw aimed by mouse or stick on what it points at */
  track() {
    const q = this.aim; if (!q) return;
    if (q.by === "pad") { const p = this.padAim; q.mode = p ? "aim" : "auto"; if (p) { q.dx = p.dx; q.dy = p.dy; q.d = p.d; } }
    else if (q.by !== "touch" && this.mouse.used) { const l = Math.hypot(this.mouse.dx, this.mouse.dy); q.mode = "aim"; q.dx = l ? this.mouse.dx / l : 1; q.dy = l ? this.mouse.dy / l : 0; q.d = Math.min(1, l / this.reach(q.what)); }
  }
  private finish() { this.track(); const q = this.aim; this.aim = null; if (!q || q.mode === "cancel") return; if (q.mode === "aim") this.send(q.what, steps(Math.atan2(q.dy, q.dx), AIM), far(q.d)); else this.send(q.what); }
  /** throws: at a point, or with no distance at the spot the game picks */
  send(what: Aimed, a = 0, d = 0) { const b = what === "bell" ? B.bell : B.gadget, old = this.throws.find((q) => q.b === b); if (old) { old.a = a; old.d = d; } else this.throws.push({ b, a, d }); }

  // ---------------------------------------------------------------- things to set off
  /** Sets off one thing. on: the player touched the thing itself. A second press right behind the first does nothing, so a double tap can't take the next one too. */
  setOff(i: number | null, on = false) { if (i === null || i < 0 || !this.enabled || this.blow.includes(i) || (on ? this.rest > 0 && i === this.did : this.rest > 0 || this.blow.length)) return; this.blow.push(i); this.onSet?.(i); }
  /** what the player points at right now */
  get point(): Point | null {
    const g = this.grip, p = this.padAim, m = this.mouse; if (g) return g.mode === "aim" ? { k: "way", a: g.a, wide: 1.2, far: g.d, only: true } : { k: "one", i: g.i, only: true };
    if (p && !this.aim) return { k: "way", a: Math.atan2(p.dy, p.dx), wide: 0.61 }; return !this.touch && !this.pads && !this.tabbed && m.used ? { k: "at", dx: m.dx, dy: m.dy, r: 2.2 } : null;
  }

  // ---------------------------------------------------------------- shooting
  /** which way the player shoots by hand right now */
  private shooting(): { a: number; d: number } | null {
    const f = this.fire, m = this.mouse; if (f) return f.aimed ? { a: this.help(f.a), d: f.d } : { a: this.nearest(), d: 0 };
    if (this.mouseFire || (this.keys.has("Enter") && m.used)) return { a: Math.atan2(m.dy, m.dx), d: Math.min(1, Math.hypot(m.dx, m.dy) / this.range()) };
    if (this.padFire) return this.padAim ? { a: this.help(Math.atan2(this.padAim.dy, this.padAim.dx)), d: this.padAim.d } : { a: this.nearest(), d: 0 };
    return this.keys.has("Enter") ? { a: this.nearest(), d: 0 } : null;
  }
  /** the way the player means to face, in radians, or null to face where they walk */
  get look(): number | null {
    const q = this.aim; if (q?.mode === "aim") return Math.atan2(q.dy, q.dx); const s = this.shooting(); if (s) return s.a;
    if (this.padAim) return Math.atan2(this.padAim.dy, this.padAim.dx); return !this.touch && this.mouse.used ? Math.atan2(this.mouse.dy, this.mouse.dx) : null;
  }
  /** the line a shot is being aimed along, if a thumb or stick aims it */
  get line(): number | null { return this.fire?.aimed ? this.help(this.fire.a) : this.padAim && !this.aim ? this.help(Math.atan2(this.padAim.dy, this.padAim.dx)) : null; }
  get firing() { return !!this.fire || this.mouseFire || this.padFire || this.keys.has("Enter"); }

  /** lets go of everything held: keys, stick, a throw being aimed, and presses not yet used */
  release() { this.keys.clear(); this.lift(); this.press = this.fire = null; this.aim = this.grip = null; this.taps.clear(); this.blow = []; this.rest = 0; this.chosen = null; this.mouseFire = this.padFire = false; this.late = 0; this.queue = this.kept = 0; this.throws = []; this.flick = null; this.pick = 0; this.call = 0; this.order = null; this.sx = this.sy = 0; }

  // ---------------------------------------------------------------- buttons on the glass
  /** makes a button that throws on a tap and aims on a drag */
  bindAim(el: HTMLElement, what: Aimed) {
    el.addEventListener("pointerdown", (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); if (e.pointerType !== "mouse") { this.device(true); this.mouse.used = false; } if (this.press && !e.isPrimary) return; this.aim = null; this.ready(what, "touch"); this.press = this.aim ? { id: e.pointerId, x: e.clientX, y: e.clientY, moved: false } : null; });
    el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) this.send(what); });
  }
  /** makes the button that sets a thing off: a tap for the one it shows, a drag for the one that way */
  bindSet(el: HTMLElement) {
    el.addEventListener("pointerdown", (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); if (e.pointerType !== "mouse") { this.device(true); this.mouse.used = false; } if ((this.grip && !e.isPrimary) || this.chosen === null) return; this.grip = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: false, i: this.chosen, a: 0, d: 0, mode: "tap" }; });
    el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) this.setOff(this.chosen); });
  }
  /** makes a button that shoots while held: at the nearest of them, or where the thumb drags it */
  bindFire(el: HTMLElement) {
    el.addEventListener("pointerdown", (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); if (e.pointerType !== "mouse") { this.device(true); this.mouse.used = false; } if (this.fire && !e.isPrimary) return; this.fire = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: false, a: 0, d: 0, aimed: false }; this.late = 8; });
    el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) { this.lastFire = { a: this.nearest(), d: 0 }; this.late = 8; } });
  }
  bindTap(el: HTMLElement, f: () => void) { el.addEventListener("pointerdown", (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); f(); }); el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) f(); }); }
  tap(b: number) { this.queue |= b; }

  // ---------------------------------------------------------------- gamepad
  private gamepad() {
    const g = typeof navigator !== "undefined" && navigator.getGamepads ? [...navigator.getGamepads()].find((q) => q && q.connected && q.mapping === "standard") : null;
    if (!g) { this.pads = this.padFire = false; this.padAim = null; if (this.aim?.by === "pad") this.aim = null; return null; }
    const now = g.buttons.map((b) => b.pressed), hit = (i: number) => now[i] && !this.padWas[i], let_ = (i: number) => !now[i] && this.padWas[i]; if (now.some((v) => v)) { this.pads = true; this.onFirst?.(); }
    const ax = g.axes[2] ?? 0, ay = g.axes[3] ?? 0, am = Math.hypot(ax, ay); this.padAim = am > 0.3 ? { dx: ax / am, dy: ay / am, d: Math.min(1, (am - 0.2) / 0.75) } : null; if (this.padAim) this.pads = true;
    if (!this.enabled) { if (hit(9)) this.onPause?.(); if (hit(0)) this.onOk?.(); this.padWas = now; this.padFire = false; return null; }
    if (hit(0)) this.tap(B.dash); if (hit(1)) { if (this.aim?.by === "pad") this.aim = null; else this.setAuto(!this.auto); } if (hit(2)) this.setOff(this.chosen); if (hit(3)) this.tap(B.swap); if (hit(9)) this.onPause?.();
    // hold a bumper to aim with the right stick, let go to throw
    for (const [i, what] of [[5, "bell"], [6, "bell"], [4, "gadget"]] as const) { if (hit(i)) this.ready(what, "pad", String(i)); if (let_(i) && this.aim?.by === "pad" && this.aim.key === String(i)) this.finish(); }
    if (hit(7)) this.late = 8; this.padFire = now[7] ?? false;
    if (hit(14)) { this.onKeyPick?.(1); this.call = 4; } if (hit(12)) { this.onKeyPick?.(2); this.call = 3; } if (hit(15)) this.onKeyPick?.(3); if (hit(11)) this.reload(); if (hit(10)) this.call = 1; if (hit(13)) this.call = 2;
    this.padWas = now; const x = g.axes[0] ?? 0, y = g.axes[1] ?? 0; return Math.hypot(x, y) > 0.2 ? { x, y } : null;
  }
  poll() { this.padXY = this.gamepad(); }

  /** one tick of input; button presses are sent once */
  take(): Input {
    let x = this.sx, y = this.sy; const k = this.keys, has = (...a: string[]) => a.some((c) => k.has(c)); const kx = (has("KeyD", "ArrowRight") ? 1 : 0) - (has("KeyA", "ArrowLeft") ? 1 : 0), ky = (has("KeyS", "ArrowDown") ? 1 : 0) - (has("KeyW", "ArrowUp") ? 1 : 0);
    if (this.rest) this.rest--; let m = Math.hypot(x, y); if (kx || ky) { x = kx; y = ky; m = has("ShiftLeft", "ShiftRight") ? 0.4 : 1; } else if (this.flick) { x = this.flick.x; y = this.flick.y; m = 1; } else if (this.padXY) { x = this.padXY.x; y = this.padXY.y; m = Math.hypot(x, y); }
    const mag = (m < 0.14 ? 0 : m < 0.62 ? 1 : 2) as 0 | 1 | 2;
    // a press that comes a moment too early waits for its button. One that can't work says so at once
    let b = this.queue, wait = 0; const t = this.throws[0]; if (t) b |= t.b;
    if (this.can) for (const q of [B.dash, B.bell, B.gadget]) if (b & q) { const c = this.can(q); if (c === "yes") continue; b &= ~q; if (c === "soon" && this.kept < 10) wait |= q; else if (c === "no" || q !== B.dash) this.onDeny?.(q); }
    this.kept = wait ? this.kept + 1 : 0; const thrown = !!t && (b & t.b) !== 0; if (t && !(wait & t.b)) this.throws.shift(); else if (t && this.throws.length > 1) this.throws.push(this.throws.shift()!);
    this.queue = wait & B.dash; if (!(wait & B.dash)) this.flick = null;
    // a quick tap on fire gets its one shot even if the gun needs a moment
    const now = this.shooting(); if (now) this.lastFire = now; const shoot = now ?? (this.late > 0 ? this.lastFire : null); if (this.late > 0) { this.late--; if (!this.can || this.can(B.fire) === "yes") this.late = 0; }
    const i: Input = { dir: mag ? q64(x, y) : 0, mag, b: b | (this.auto ? 0 : B.hold) | (shoot ? B.fire : 0) | (this.quit ? B.quit : 0), aim: 0, dist: 0, pick: this.pick }; this.pick = 0;
    if (thrown) { i.aim = t.a; i.dist = t.d; } else if (this.call && !i.pick) { i.pick = 7; i.aim = [0, 0, 1, 254, 255][this.call]; i.b &= ~(B.fire | B.bell | B.gadget); this.call = 0; }
    else if (this.blow.length && !i.pick) { this.did = this.blow.shift()!; i.pick = 7; i.aim = this.did + 2; i.b &= ~(B.fire | B.bell | B.gadget); this.rest = 8; if (shoot && !now) this.late = Math.max(1, this.late); }
    else if (shoot) { i.aim = steps(shoot.a, AIM); i.dist = shoot.d ? far(shoot.d) : 0; } return i;
  }
  dispose() { for (const f of this.off) f(); }
}
