/** Touch, keyboard, mouse and gamepad, turned into the simulation's small quantized inputs. */
import { B, type Input } from "../core/contract";

const TAU = Math.PI * 2;
const q64 = (x: number, y: number) => ((Math.round((Math.atan2(y, x) / TAU) * 64) % 64) + 64) % 64;
export type Aimed = "bell" | "gadget";
export interface AimState { what: Aimed; dx: number; dy: number; d: number; live: boolean }
export class Controls {
  /** stick, -1 to 1 */
  sx = 0; sy = 0; aim: AimState | null = null; holdFire = false; touch = typeof matchMedia !== "undefined" && matchMedia("(pointer: coarse)").matches; pads = false; enabled = true;
  private stick: { id: number; x: number; y: number } | null = null; private press: { id: number; x: number; y: number; what: Aimed; moved: boolean } | null = null; private queue = 0; private qa = 0; private qd = 0; private keys = new Set<string>(); private off: (() => void)[] = []; private padWas: boolean[] = []; pick = 0; quit = false;
  /** where the mouse points, in world meters from the player */
  mouse: { dx: number; dy: number; used: boolean } = { dx: 0, dy: 0, used: false };
  onStick: ((s: { x: number; y: number; dx: number; dy: number; on: boolean }) => void) | null = null; onPause: (() => void) | null = null; onKeyPick: ((n: number) => void) | null = null; onFirst: (() => void) | null = null;
  constructor(private pad: HTMLElement, private radius = () => 56) {
    const on = (el: EventTarget, k: string, f: (e: any) => void, o?: AddEventListenerOptions) => { el.addEventListener(k, f, o); this.off.push(() => el.removeEventListener(k, f, o)); };
    on(pad, "pointerdown", (e: PointerEvent) => { this.onFirst?.(); if (e.pointerType === "mouse") { if (e.button === 2) this.send("bell"); return; } this.touch = true; if (this.stick) return; this.stick = { id: e.pointerId, x: e.clientX, y: e.clientY }; this.sx = this.sy = 0; this.onStick?.({ x: e.clientX, y: e.clientY, dx: 0, dy: 0, on: true }); e.preventDefault(); });
    on(window, "pointermove", (e: PointerEvent) => { const s = this.stick; if (s && e.pointerId === s.id) { const R = this.radius(); let dx = e.clientX - s.x, dy = e.clientY - s.y; const d = Math.hypot(dx, dy); if (d > R * 1.35) { s.x += (dx / d) * (d - R * 1.35); s.y += (dy / d) * (d - R * 1.35); dx = e.clientX - s.x; dy = e.clientY - s.y; } const m = Math.min(1, d / R), l = d || 1; this.sx = (dx / l) * m; this.sy = (dy / l) * m; this.onStick?.({ x: s.x, y: s.y, dx: this.sx * R, dy: this.sy * R, on: true }); } const p = this.press; if (p && e.pointerId === p.id) { const dx = e.clientX - p.x, dy = e.clientY - p.y, d = Math.hypot(dx, dy); if (d > 14) p.moved = true; if (p.moved) this.aim = { what: p.what, dx: dx / (d || 1), dy: dy / (d || 1), d: Math.min(1, Math.max(0, d - 10) / 78), live: d > 12 }; } });
    const up = (e: PointerEvent, cancel: boolean) => { if (this.stick?.id === e.pointerId) { this.stick = null; this.sx = this.sy = 0; this.onStick?.({ x: 0, y: 0, dx: 0, dy: 0, on: false }); } const p = this.press; if (p?.id === e.pointerId) { this.press = null; const a = this.aim; this.aim = null; if (cancel) return; if (!p.moved) this.send(p.what); else if (a?.live) this.send(p.what, q64(a.dx, a.dy), Math.max(1, Math.round(a.d * 15))); } };
    on(window, "pointerup", (e) => up(e, false)); on(window, "pointercancel", (e) => up(e, true)); on(pad, "contextmenu", (e) => e.preventDefault());
    on(window, "blur", () => { this.keys.clear(); this.stick = null; this.press = null; this.aim = null; this.sx = this.sy = 0; this.onStick?.({ x: 0, y: 0, dx: 0, dy: 0, on: false }); });
    on(window, "keydown", (e: KeyboardEvent) => { if ((e.target as HTMLElement)?.closest?.("input,textarea,select")) return; const k = e.code; if (/^(Arrow|Space|Tab)/.test(k) && this.enabled) e.preventDefault(); if (e.repeat) return; this.keys.add(k); this.onFirst?.(); if (k === "Escape" || k === "KeyP") this.onPause?.(); const n = "Digit1 Digit2 Digit3 KeyR Digit0".split(" ").indexOf(k); if (n >= 0) this.onKeyPick?.(n + 1); if (!this.enabled) return; if (k === "Space") this.tap(B.dash); if (k === "KeyE" || k === "KeyQ") this.send("bell"); if (k === "KeyF") this.send("gadget"); if (k === "KeyX") this.tap(B.swap); if (k === "KeyG") this.tap(B.trigger); if (k === "KeyC") this.holdFire = !this.holdFire; });
    on(window, "keyup", (e: KeyboardEvent) => this.keys.delete(e.code));
  }
  /** makes a button that throws on tap and aims on drag */
  bindAim(el: HTMLElement, what: Aimed) { el.addEventListener("pointerdown", (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); if (this.press) return; this.press = { id: e.pointerId, x: e.clientX, y: e.clientY, what, moved: false }; }); el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) this.send(what); }); }
  bindTap(el: HTMLElement, f: () => void) { el.addEventListener("pointerdown", (e) => { e.preventDefault(); e.stopPropagation(); this.onFirst?.(); f(); }); el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0) f(); }); }
  tap(b: number) { this.queue |= b; }
  send(what: Aimed, a = 0, d = 0) { if (!d && this.mouse.used) { const l = Math.hypot(this.mouse.dx, this.mouse.dy); a = q64(this.mouse.dx, this.mouse.dy); d = Math.max(1, Math.min(15, Math.round((l / (what === "bell" ? 11 : 8)) * 15))); } this.queue |= what === "bell" ? B.bell : B.gadget; this.qa = a; this.qd = d; }
  private gamepad() {
    const g = typeof navigator !== "undefined" && navigator.getGamepads ? [...navigator.getGamepads()].find((q) => q && q.connected && q.mapping === "standard") : null; if (!g) { this.pads = false; return null; } this.pads = true;
    const now = g.buttons.map((b) => b.pressed), hit = (i: number) => now[i] && !this.padWas[i]; let ax = g.axes[2] ?? 0, ay = g.axes[3] ?? 0; const am = Math.hypot(ax, ay); if (am < 0.3) ax = ay = 0;
    if (hit(0)) this.tap(B.dash); if (hit(5) || hit(7)) { if (am > 0.3) this.send("bell", q64(ax, ay), Math.max(1, Math.round(am * 15))); else this.send("bell"); } if (hit(4) || hit(6)) { if (am > 0.3) this.send("gadget", q64(ax, ay), Math.max(1, Math.round(am * 15))); else this.send("gadget"); } if (hit(3)) this.tap(B.swap); if (hit(2)) this.tap(B.trigger); if (hit(1)) this.holdFire = !this.holdFire; if (hit(9)) this.onPause?.(); if (hit(14)) this.onKeyPick?.(1); if (hit(12)) this.onKeyPick?.(2); if (hit(15)) this.onKeyPick?.(3);
    this.padWas = now; const x = g.axes[0] ?? 0, y = g.axes[1] ?? 0; return Math.hypot(x, y) > 0.2 ? { x, y } : null;
  }
  poll() { this.padXY = this.gamepad(); }
  private padXY: { x: number; y: number } | null = null;
  /** one tick of input; button presses are sent once */
  take(): Input {
    let x = this.sx, y = this.sy; const k = this.keys, has = (...a: string[]) => a.some((c) => k.has(c)); const kx = (has("KeyD", "ArrowRight") ? 1 : 0) - (has("KeyA", "ArrowLeft") ? 1 : 0), ky = (has("KeyS", "ArrowDown") ? 1 : 0) - (has("KeyW", "ArrowUp") ? 1 : 0);
    let m = Math.hypot(x, y); if (kx || ky) { x = kx; y = ky; m = has("ShiftLeft", "ShiftRight") ? 0.4 : 1; } else if (this.padXY) { x = this.padXY.x; y = this.padXY.y; m = Math.hypot(x, y); }
    const mag = (m < 0.14 ? 0 : m < 0.62 ? 1 : 2) as 0 | 1 | 2, b = this.queue | (this.holdFire ? B.hold : 0) | (this.quit ? B.quit : 0); const i: Input = { dir: mag ? q64(x, y) : 0, mag, b, aim: this.queue & (B.bell | B.gadget) ? this.qa : 0, dist: this.queue & (B.bell | B.gadget) ? this.qd : 0, pick: this.pick }; this.queue = 0; this.pick = 0; return i;
  }
  dispose() { for (const f of this.off) f(); }
}
