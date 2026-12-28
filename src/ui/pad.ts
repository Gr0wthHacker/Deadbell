/** Menus by gamepad and keyboard: the main button is ready when a screen opens, arrows and the D-pad move to the nearest control, A or Enter presses, B or Esc goes back, bumpers change tabs. It stands down while a ride is played. */
export interface PadDeps { root: HTMLElement; /** false while a ride is played or the game is loading */ live: () => boolean; back: () => void; pads?: () => (Gamepad | null)[] }
export type Way = "up" | "down" | "left" | "right";
const FOCUS = "button:not([disabled]),a[href],input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[role=button][tabindex],[role=switch]", TYPING = "input:not([type=range]):not([type=checkbox]),textarea,select";
/** What can be reached now. A plate over the screen keeps everything else out. */
export function reachable(root: HTMLElement): HTMLElement[] {
  const over = [...root.querySelectorAll<HTMLElement>("[role=dialog],[role=alertdialog]")].pop(), scope = over ?? root;
  return [...scope.querySelectorAll<HTMLElement>(FOCUS)].filter((e) => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && getComputedStyle(e).visibility !== "hidden"; });
}
interface Box { left: number; right: number; top: number; bottom: number }
/** The nearest box in a direction: how far ahead it is, and twice as much for how far to the side. -1 when there is none. */
export function nearestTo(from: Box, all: readonly Box[], way: Way): number {
  const cx = (b: Box) => (b.left + b.right) / 2, cy = (b: Box) => (b.top + b.bottom) / 2, gap = (a0: number, a1: number, b0: number, b1: number) => Math.max(0, b0 - a1, a0 - b1), flat = way === "left" || way === "right", sign = way === "down" || way === "right" ? 1 : -1;
  let best = -1, least = Infinity;
  all.forEach((b, i) => {
    const on = ((flat ? cx(b) - cx(from) : cy(b) - cy(from)) * sign); if (on <= 2) return; const near = flat ? gap(from.left, from.right, b.left, b.right) : gap(from.top, from.bottom, b.top, b.bottom), side = flat ? gap(from.top, from.bottom, b.top, b.bottom) : gap(from.left, from.right, b.left, b.right);
    if (flat && side > 0 && near === 0) return; const off = flat ? Math.abs(cy(b) - cy(from)) : Math.abs(cx(b) - cx(from)), k = near + side * 2 + off * 0.3 + on * 0.1; if (k < least) { least = k; best = i; }
  });
  return best;
}
/** The one a screen is for: its big button, else the first ticket, else the first control that is not Back or a tab. */
export function mainOf(root: HTMLElement): HTMLElement | null {
  const all = reachable(root), is = (q: string) => all.find((e) => e.matches(q)); return is(".pullme") ?? is(".leave .main") ?? is(".main.go") ?? is(".main") ?? is(".ride") ?? all.find((e) => !e.closest(".top,.nav,.who") && !e.matches(TYPING)) ?? all[0] ?? null;
}
const nameOf = (e: Element | null) => (e ? e.getAttribute("aria-label") ?? e.textContent ?? "" : "");
export function startPad(d: PadDeps): { poll(t: number): void } {
  const doc = d.root.ownerDocument, html = doc.documentElement; let last = "", kind = "";
  const keys = (on: boolean) => html.classList.toggle("keys", on), focus = (e: HTMLElement | null, show = true) => { if (!e) return; if (show) { e.focus({ preventScroll: true }); e.scrollIntoView?.({ block: "nearest" }); return; } const { hint, why } = e.dataset; delete e.dataset.hint; delete e.dataset.why; e.focus({ preventScroll: true }); if (hint) e.dataset.hint = hint; if (why) e.dataset.why = why; /* a screen that opens must not open an explanation with it */ };
  // the same screen drawn again keeps its place. A new one starts at its main button
  const mounted = () => {
    if (!d.live()) return; const scr = d.root.firstElementChild as HTMLElement | null, k = (scr?.className.split(" ").filter((c) => c !== "again").join(" ") ?? "") + (scr?.querySelector("h1")?.textContent ?? ""); if (!scr) return; const typing = doc.activeElement?.matches?.(TYPING); if (typing && d.root.contains(doc.activeElement)) return;
    const was = k === kind && last ? reachable(d.root).find((e) => nameOf(e) === last) : null; kind = k; focus(was ?? mainOf(d.root), false);
  };
  new MutationObserver(mounted).observe(d.root, { childList: true });
  doc.addEventListener("focusin", (e) => { if (d.root.contains(e.target as Node)) last = nameOf(e.target as Element); });
  for (const t of ["pointerdown", "touchstart"]) doc.addEventListener(t, () => keys(false), { capture: true, passive: true });
  const move = (way: Way) => {
    keys(true); const all = reachable(d.root), at = doc.activeElement as HTMLElement | null; if (!at || !all.includes(at)) return focus(mainOf(d.root)); const rest = all.filter((e) => e !== at && !at.contains(e)), i = nearestTo(at.getBoundingClientRect(), rest.map((e) => e.getBoundingClientRect()), way);
    if (i >= 0) focus(rest[i]); else if (way === "up" || way === "down") d.root.scrollBy?.({ top: way === "up" ? -160 : 160 });
  };
  const press = () => { keys(true); const all = reachable(d.root), at = doc.activeElement as HTMLElement | null; if (at && all.includes(at)) at.click(); else focus(mainOf(d.root)); };
  const tab = (by: number) => { const t = [...d.root.querySelectorAll<HTMLElement>(".nav button")].filter((e) => e.getBoundingClientRect().width > 0), i = t.findIndex((e) => e.classList.contains("sel")); if (!t.length) return; keys(true); t[(Math.max(0, i) + by + t.length) % t.length].click(); };
  const ARROW: Record<string, Way> = { ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right" };
  doc.addEventListener("keydown", (e) => {
    if (!d.live() || e.altKey || e.ctrlKey || e.metaKey) return; const el = e.target as HTMLElement | null, way = ARROW[e.key];
    if (e.key === "Tab") return void keys(true); if (el?.matches?.(TYPING)) return; if (el?.matches?.("input[type=range]") && (way === "left" || way === "right")) return;
    if (way) { e.preventDefault(); return move(way); }
    if ((e.key === "Enter" || e.key === " ") && e.repeat) return e.preventDefault(); // a held key must not run on into the next screen
    if (e.key === "Enter" || e.key === " ") { keys(true); if (!el || !d.root.contains(el)) { e.preventDefault(); press(); } }
  });
  let held: boolean[] = [], was = false, next = 0, dir: Way | "" = "";
  const pads = d.pads ?? (() => (typeof navigator !== "undefined" && navigator.getGamepads ? [...navigator.getGamepads()] : []));
  return { poll(t) {
    const live = d.live(), g = live ? pads().find((q) => q && q.connected && q.mapping === "standard") : null; if (!g) { was = false; return; }
    const now = g.buttons.map((b) => b.pressed), x = g.axes[0] ?? 0, y = g.axes[1] ?? 0, way: Way | "" = now[12] || y < -0.6 ? "up" : now[13] || y > 0.6 ? "down" : now[14] || x < -0.6 ? "left" : now[15] || x > 0.6 ? "right" : "";
    if (!was) { was = true; held = now; dir = way; next = t + 500; return; } // whatever was held when the ride ended does not count here
    const hit = (i: number) => now[i] && !held[i], a = hit(0), b = hit(1), l = hit(4), r = hit(5); held = now;
    if (way !== dir) { dir = way; next = t + 380; if (way) move(way); } else if (way && t >= next) { next = t + 130; move(way); }
    if (a) press(); else if (b) { keys(true); d.back(); } else if (l) tab(-1); else if (r) tab(1);
  } };
}
