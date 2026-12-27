/** Small movements for menus. Everything ends in its final state at once when motion is off or the page has no animation frames. */
import { n } from "./dom";

/** Whether menus may move right now. */
export function moves(): boolean {
  if (typeof document === "undefined" || document.hidden || document.documentElement.classList.contains("still")) return false;
  if (typeof requestAnimationFrame !== "function" || typeof performance === "undefined") return false;
  return !(typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches);
}
/** Runs f with 0 to 1 over ms, always ending on 1. Returns a function that jumps to the end. */
export function tween(ms: number, f: (k: number) => void, live: () => boolean = () => true): () => void {
  if (!moves() || ms <= 0) { f(1); return () => {}; }
  const t0 = performance.now(); let over = false;
  const end = () => { if (over) return; over = true; clearTimeout(net); f(1); };
  const net = setTimeout(end, ms + 150); // frames stop when the page is hidden
  const go = (t: number) => { if (over) return; const k = Math.max(0, Math.min(1, (t - t0) / ms)); if (k >= 1 || !live()) return end(); f(1 - (1 - k) ** 3); requestAnimationFrame(go); };
  f(0); requestAnimationFrame(go); return end;
}
/** Counts the number in el up or down. show turns it into text, seen is told every value shown. */
export function countUp(el: HTMLElement, from: number, to: number, o: { ms?: number; show?: (v: number) => string; seen?: (v: number) => void } = {}): () => void {
  const show = o.show ?? n, set = (v: number) => { el.textContent = show(v); o.seen?.(v); };
  if (from === to) { set(to); return () => {}; }
  return tween(o.ms ?? 600, (k) => set(k >= 1 ? to : from + (to - from) * k));
}
/** Moves the fill of a .bar from one share to another. */
export function fill(el: HTMLElement, from: number, to: number, ms = 500): () => void {
  const i = el.querySelector("i") as HTMLElement | null; if (!i) return () => {};
  return tween(ms, (k) => { i.style.width = `${Math.max(0, Math.min(100, (from + (to - from) * k) * 100)).toFixed(1)}%`; });
}
/** f after ms, or now when nothing may move. */
export function soon(ms: number, f: () => void): void { if (moves()) setTimeout(f, ms); else f(); }

/** One step of a sequence. show starts it and returns a function that ends its own movement early. wait is how long the next one holds back. quick: it only has to stand as it ends, without sound. */
export interface Step { el: HTMLElement; wait: number; show?: (quick: boolean) => (() => void) | void }
/** Shows steps one after another. Each el waits unseen as .wait and arrives with .come. hurry() shows all that is left at once. */
export function sequence(steps: Step[], done?: () => void): { hurry: () => boolean } {
  const ends: (() => void)[] = []; let at = 0, t: ReturnType<typeof setTimeout> | undefined, over = false;
  const one = (s: Step, quick: boolean) => { s.el.classList.remove("wait"); if (!quick) s.el.classList.add("come"); const e = s.show?.(quick); if (e) { if (quick) e(); else ends.push(e); } };
  const finish = () => { if (!over) { over = true; done?.(); } };
  if (!moves()) { for (const s of steps) one(s, true); finish(); return { hurry: () => false }; }
  for (const s of steps) s.el.classList.add("wait");
  const next = () => { if (at >= steps.length) return finish(); const s = steps[at++]; one(s, false); t = setTimeout(next, s.wait); };
  next();
  return { hurry() { if (over) return false; clearTimeout(t); while (at < steps.length) one(steps[at++], true); for (const e of ends) e(); finish(); return true; } };
}
