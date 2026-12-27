/** Touch, keyboard, mouse and gamepad, turned into the simulation's small quantized inputs. */
import { B, type Input } from "../core/contract";

const TAU = Math.PI * 2;
const q64 = (x: number, y: number) => ((Math.round((Math.atan2(y, x) / TAU) * 64) % 64) + 64) % 64;
export type Aimed = "bell" | "gadget";
export interface AimState { what: Aimed; dx: number; dy: number; d: number; live: boolean }
export class Controls {
  /** stick, -1 to 1 */
  sx = 0; sy = 0; aim: AimState | null = null; holdFire = false; touch = typeof matchMedia !== "undefined" && matchMedia("(pointer: coarse)").matches; pads = false; enabled = true;
  private stick: { id: number; x: number; y: number; x0: number; y0: number; t: number } | null = null; private press: { id: number; x: number; y: number; what: Aimed; moved: boolean } | null = null; private queue = 0; private kept = 0; /** throws waiting their turn: one tick can carry only one aim */ private throws: { b: number; a: number; d: number }[] = []; private keys = new Set<string>(); private off: (() => void)[] = []; private wide = innerWidth > innerHeight; private padWas: boolean[] = []; /** where the right stick of a gamepad points, for the landing mark */ padAim: { dx: number; dy: number; d: number } | null = null; pick = 0; quit = false;
  /** where the mouse points, in world meters from the player */
  mouse: { dx: number; dy: number; used: boolean } = { dx: 0, dy: 0, used: false };
  onStick: ((s: { x: number; y: number; dx: number; dy: number; on: boolean }) => void) | null = null; onPause: (() => void) | null = null; onKeyPick: ((n: number) => void) | null = null; onFirst: (() => void) | null = null; onBlur: (() => void) | null = null; /** the main button of a gamepad while a plate is open */ onOk: (() => void) | null = null; /** whether a press would do anything this tick: "soon" keeps it for up to a third of a second */ can: ((b: number) => "yes" | "soon" | "no") | null = null; onDeny: ((b: number) => void) | null = null; lefty = false; /** one-thumb play: a tap on the button side throws, a quick swipe dashes */ thumb = false; /** how far a throw can go, m */ reach: (what: Aimed) => number = (w) => (w === "bell" ? 11 : 8); private flick: { x: number; y: number } | null = null;
  constructor(private pad: HTMLElement, private radius = () => 56) {
    const on = (el: EventTarget, k: string, f: (e: any) => void, o?: AddEventListenerOptions) => { el.addEventListener(k, f, o); this.off.push(() => el.removeEventListener(k, f, o)); };
    on(pad, "pointerdown", (e: PointerEvent) => { this.onFirst?.(); if (e.pointerType === "mouse") { this.touch = false; if (e.button === 0 || e.button === 2) this.send("bell"); return; } this.touch = true; this.mouse.used = false;
      // a first finger means every earlier one has left the glass, even if the browser never said so
      if (e.isPrimary) { this.lift(); this.press = null; this.aim = null; }
      // a second finger on the walking side takes the stick over from one that landed near the buttons
      if (this.stick) { const w = innerWidth, side = (x: number) => (this.lefty ? x > w * 0.5 : x < w * 0.5); if (side(this.stick.x) || !side(e.clientX)) return; }
      this.stick = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now() }; this.sx = this.sy = 0; this.onStick?.({ x: e.clientX, y: e.clientY, dx: 0, dy: 0, on: true }); e.preventDefault(); });
    on(window, "pointermove", (e: PointerEvent) => { const s = this.stick; if (s && e.pointerId === s.id) { const R = this.radius(); let dx = e.clientX - s.x, dy = e.clientY - s.y; const d = Math.hypot(dx, dy); if (d > R * 1.35) { s.x += (dx / d) * (d - R * 1.35); s.y += (dy / d) * (d - R * 1.35); dx = e.clientX - s.x; dy = e.clientY - s.y; } const m = Math.min(1, d / R), l = d || 1; this.sx = (dx / l) * m; this.sy = (dy / l) * m; this.onStick?.({ x: s.x, y: s.y, dx: this.sx * R, dy: this.sy * R, on: true }); } const p = this.press; if (p && e.pointerId === p.id) { const dx = e.clientX - p.x, dy = e.clientY - p.y, d = Math.hypot(dx, dy); if (d > 14) p.moved = true; if (p.moved) this.aim = { what: p.what, dx: dx / (d || 1), dy: dy / (d || 1), d: Math.min(1, Math.max(0, d - 10) / 78), live: d > 12 }; } });
    const up = (e: PointerEvent, cancel: boolean) => { if (this.stick?.id === e.pointerId) { const q = this.stick, dx = e.clientX - q.x0, dy = e.clientY - q.y0, d = Math.hypot(dx, dy); if (this.thumb && !cancel && performance.now() - q.t < 240) { if (d < 12) { const w = innerWidth; if (this.lefty ? q.x0 < w * 0.5 : q.x0 > w * 0.5) this.send("bell"); } else if (d > 42) { this.flick = { x: dx / d, y: dy / d }; this.tap(B.dash); } } this.lift(); } const p = this.press; if (p?.id === e.pointerId) { this.press = null; const a = this.aim; this.aim = null; if (cancel) return; if (!p.moved) this.send(p.what); else if (a?.live) this.send(p.what, q64(a.dx, a.dy), Math.max(1, Math.round(a.d * 15))); } };
    on(window, "pointerup", (e) => up(e, false)); on(window, "pointercancel", (e) => up(e, true)); on(pad, "contextmenu", (e) => e.preventDefault());
    on(window, "blur", () => { this.release(); this.onBlur?.(); });
    on(window, "keydown", (e: KeyboardEvent) => { if ((e.target as HTMLElement)?.closest?.("input,textarea,select") || e.metaKey || e.ctrlKey) return; const k = e.code; if (/^(Arrow|Space|Tab)/.test(k) && this.enabled) e.preventDefault(); if (e.repeat) return; this.keys.add(k); this.onFirst?.(); if (k === "Escape" || k === "KeyP") this.onPause?.(); const n = "Digit1 Digit2 Digit3 KeyR Digit0".split(" ").indexOf(k); if (n >= 0) this.onKeyPick?.(n + 1); if (!this.enabled) return; if (k === "Space") this.tap(B.dash); if (k === "KeyE" || k === "KeyQ") this.send("bell"); if (k === "KeyF") this.send("gadget"); if (k === "KeyX") this.tap(B.swap); if (k === "KeyG") this.tap(B.trigger); if (k === "KeyC") this.holdFire = !this.holdFire; });
    // a Mac never says that a key came up while Command was held
    on(window, "keyup", (e: KeyboardEvent) => { this.keys.delete(e.code); if (/^(Meta|OS)/.test(e.code)) this.keys.clear(); });
    // turned to the other side: every place on the glass now means something else, so what is held is let go
    on(window, "resize", () => { const w = innerWidth > innerHeight; if (w === this.wide) return; this.wide = w; this.lift(); this.press = null; this.aim = null; });
  }
  private lift() { if (!this.stick) return; this.stick = null; this.sx = this.sy = 0; this.onStick?.({ x: 0, y: 0, dx: 0, dy: 0, on: false }); }
  /** lets go of everything held: keys, stick, a throw being aimed, and presses not yet used */
  release() { this.keys.clear(); this.lift(); this.press = null; this.aim = null; this.queue = this.kept = 0; this.throws = []; this.flick = null; this.pick = 0; this.sx = this.sy = 0; }
  /** a tap, or a press and hold */
  bindHold(el: HTMLElement, tap: () => void, hold: () => void, ms = 420) {
    let id = -1, t = 0; const end = (e: PointerEvent, ok: boolean) => { if (e.pointerId !== id) return; id = -1; if (t) { clearTimeout(t); t = 0; if (ok) tap(); } };
    el.addEventListener("pointerdown", (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); if (id >= 0 && !e.isPrimary) return; clearTimeout(t); id = e.pointerId; t = window.setTimeout(() => { t = 0; hold(); }, ms); });
    const up = (e: PointerEvent) => end(e, true), no = (e: PointerEvent) => end(e, false); window.addEventListener("pointerup", up); window.addEventListener("pointercancel", no); this.off.push(() => { clearTimeout(t); window.removeEventListener("pointerup", up); window.removeEventListener("pointercancel", no); });
    el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) tap(); });
  }
  /** makes a button that throws on tap and aims on drag */
  bindAim(el: HTMLElement, what: Aimed) { el.addEventListener("pointerdown", (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); if (e.pointerType !== "mouse") this.mouse.used = false; if (this.press && !e.isPrimary) return; this.press = { id: e.pointerId, x: e.clientX, y: e.clientY, what, moved: false }; }); el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) this.send(what); }); }
  bindTap(el: HTMLElement, f: () => void) { el.addEventListener("pointerdown", (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); f(); }); el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) f(); }); }
  tap(b: number) { this.queue |= b; }
  send(what: Aimed, a = 0, d = 0) { if (!d && this.mouse.used) { const l = Math.hypot(this.mouse.dx, this.mouse.dy); a = q64(this.mouse.dx, this.mouse.dy); d = Math.max(1, Math.min(15, Math.round((l / this.reach(what)) * 15))); } const b = what === "bell" ? B.bell : B.gadget, old = this.throws.find((q) => q.b === b); if (old) { old.a = a; old.d = d; } else this.throws.push({ b, a, d }); }
  private gamepad() {
    const g = typeof navigator !== "undefined" && navigator.getGamepads ? [...navigator.getGamepads()].find((q) => q && q.connected && q.mapping === "standard") : null; if (!g) { this.pads = false; this.padAim = null; return null; } this.pads = true;
    const now = g.buttons.map((b) => b.pressed), hit = (i: number) => now[i] && !this.padWas[i]; if (now.some((v) => v)) this.onFirst?.(); let ax = g.axes[2] ?? 0, ay = g.axes[3] ?? 0; const am = Math.hypot(ax, ay); if (am < 0.3) ax = ay = 0; this.padAim = am > 0.3 ? { dx: ax / am, dy: ay / am, d: Math.min(1, am) } : null;
    if (!this.enabled) { if (hit(9)) this.onPause?.(); if (hit(0)) this.onOk?.(); this.padWas = now; return null; } if (hit(0)) this.tap(B.dash); if (hit(5) || hit(7)) { if (am > 0.3) this.send("bell", q64(ax, ay), Math.max(1, Math.round(Math.min(1, am) * 15))); else this.send("bell"); } if (hit(4) || hit(6)) { if (am > 0.3) this.send("gadget", q64(ax, ay), Math.max(1, Math.round(Math.min(1, am) * 15))); else this.send("gadget"); } if (hit(3)) this.tap(B.swap); if (hit(2)) this.tap(B.trigger); if (hit(1)) this.holdFire = !this.holdFire; if (hit(9)) this.onPause?.(); if (hit(14)) this.onKeyPick?.(1); if (hit(12)) this.onKeyPick?.(2); if (hit(15)) this.onKeyPick?.(3);
    this.padWas = now; const x = g.axes[0] ?? 0, y = g.axes[1] ?? 0; return Math.hypot(x, y) > 0.2 ? { x, y } : null;
  }
  poll() { this.padXY = this.gamepad(); }
  private padXY: { x: number; y: number } | null = null;
  /** one tick of input; button presses are sent once */
  take(): Input {
    let x = this.sx, y = this.sy; const k = this.keys, has = (...a: string[]) => a.some((c) => k.has(c)); const kx = (has("KeyD", "ArrowRight") ? 1 : 0) - (has("KeyA", "ArrowLeft") ? 1 : 0), ky = (has("KeyS", "ArrowDown") ? 1 : 0) - (has("KeyW", "ArrowUp") ? 1 : 0);
    let m = Math.hypot(x, y); if (kx || ky) { x = kx; y = ky; m = has("ShiftLeft", "ShiftRight") ? 0.4 : 1; } else if (this.flick) { x = this.flick.x; y = this.flick.y; m = 1; } else if (this.padXY) { x = this.padXY.x; y = this.padXY.y; m = Math.hypot(x, y); }
    const mag = (m < 0.14 ? 0 : m < 0.62 ? 1 : 2) as 0 | 1 | 2;
    // a press that comes a moment too early waits for its button. One that can't work says so at once
    let b = this.queue, wait = 0; const t = this.throws[0]; if (t) b |= t.b;
    if (this.can) for (const q of [B.dash, B.bell, B.gadget]) if (b & q) { const c = this.can(q); if (c === "yes") continue; b &= ~q; if (c === "soon" && this.kept < 10) wait |= q; else if (c === "no" || q !== B.dash) this.onDeny?.(q); }
    this.kept = wait ? this.kept + 1 : 0; const thrown = !!t && (b & t.b) !== 0; if (t && !(wait & t.b)) this.throws.shift(); else if (t && this.throws.length > 1) this.throws.push(this.throws.shift()!);
    this.queue = wait & B.dash; if (!(wait & B.dash)) this.flick = null;
    const i: Input = { dir: mag ? q64(x, y) : 0, mag, b: b | (this.holdFire ? B.hold : 0) | (this.quit ? B.quit : 0), aim: thrown ? t.a : 0, dist: thrown ? t.d : 0, pick: this.pick }; this.pick = 0; return i;
  }
  dispose() { for (const f of this.off) f(); }
}
