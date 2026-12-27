/** Explanations beside the thing itself. Put data-why="tool:nailer" on something that has no press of its own, or use mark(). Put data-hint on a button that already
 *  does something: a mouse over it, keyboard focus or a long press then explains it, and a press still does what it did. The words are in explain.ts. */
import "./look-guide.css";
import type { HallBonus, Save } from "../core/meta";
import { part } from "../play/art";
import { explain, nameOf, type Who, type Why } from "./explain";
import { art, h, ic } from "./screens/dom";

export interface TipOwner { save: Save; hall: HallBonus; go?(id: "guide", arg?: unknown): void }
export interface Box { left: number; top: number; right: number; bottom: number }
const EDGE = 10, GAP = 10;
/** Where a plate of w by hh goes: above or below its thing, never on it, never off the screen. max is the height it may take. Above is taken first when it fits, since a thumb hides what is below. */
export function place(a: Box, w: number, hh: number, W: number, H: number): { x: number; y: number; max: number; up: boolean } {
  const over = a.top - GAP - EDGE, under = H - a.bottom - GAP - EDGE, up = hh <= over || over >= under, max = Math.max(96, up ? over : under), tall = Math.min(hh, max);
  const x = Math.max(EDGE, Math.min(W - w - EDGE, (a.left + a.right) / 2 - w / 2)), y = up ? a.top - GAP - tall : a.bottom + GAP; return { x, y: Math.max(EDGE, Math.min(H - tall - EDGE, y)), max, up };
}
let owner: TipOwner | null = null, cur: { el: HTMLElement; from: HTMLElement; /** opened by a press: stays until closed */ held: boolean } | null = null, wait = 0, press = 0, /** what the next click is for: closing the plate, or nothing at all after a long press */ eat: "" | "close" | "keep" = "", quiet = false, px = 0, py = 0;
const open = () => (cur && !cur.el.isConnected ? (cur = null) : cur);
/** Takes the open explanation away. */
export function closeTip(back = false): void {
  clearTimeout(wait); eat = ""; const c = open(); cur = null; if (!c) return; c.el.remove(); c.from.removeAttribute("aria-expanded");
  if (back && c.from.isConnected) { quiet = true; c.from.focus?.({ preventScroll: true }); quiet = false; }
}
/** What stands inside an explanation, for the guide page and for the plate. */
/** What it looks like: junk is drawn, the rest are pictures. Null when it has only a line icon. */
export const whyPic = (w: Why, size: number): HTMLElement | null => (w.key.startsWith("junk:") ? part(w.key.slice(5), size) : w.pic ? art(w.pic, size, w.glyph) : null);
export function whyRows(rows: [string, string][]): HTMLElement { return h("dl.whyrows", null, rows.map(([k, v]) => h("div", null, h("dt", null, k), h("dd", null, v)))); }
/** Shows the explanation for key beside anchor. who gives the player's numbers; menus already know them. Returns false when there is no such explanation. */
export function openTip(anchor: HTMLElement, key: string, o: { who?: Who; held?: boolean; keyboard?: boolean } = {}): boolean {
  const w = explain(key, o.who ?? owner); if (!w) return false; closeTip();
  const root = anchor.closest<HTMLElement>(".scr") ?? document.body, held = o.held ?? true, guide = !!owner?.go && root !== document.body && !root.classList.contains("guidescr");
  const x = h("button.tipx", { "aria-label": "Close", onclick: () => closeTip(true) }, ic("close", 20));
  const el = h("div.tip", { role: held ? "dialog" : "tooltip", "aria-label": w.name, "data-tip": key }, h("div.tiphead", null, whyPic(w, 52) ?? h("span.tipic", null, ic(w.glyph, 30)), h("h3", null, w.name), x), h("p", null, w.text), whyRows(w.rows),
    guide && h("button.tipmore", { onclick: () => { const go = owner!; closeTip(); go.go!("guide", key); } }, "More in the guide", ic("next", 18)));
  root.append(el); cur = { el, from: anchor, held }; anchor.setAttribute("aria-expanded", "true"); fit(); if (o.keyboard) x.focus?.({ preventScroll: true }); return true;
}
function fit(): void {
  const c = open(); if (!c) return; const W = globalThis.innerWidth || 390, H = globalThis.innerHeight || 844, r = c.from.getBoundingClientRect(), w = Math.min(340, W - EDGE * 2); c.el.style.width = `${w}px`; c.el.style.maxHeight = "none";
  const p = place(r, w, c.el.offsetHeight || 220, W, H); c.el.style.left = `${Math.round(p.x)}px`; c.el.style.top = `${Math.round(p.y)}px`; c.el.style.maxHeight = `${Math.round(p.max)}px`; c.el.classList.toggle("up", p.up);
}
const near = (t: EventTarget | null) => { const q = (t as Element | null)?.closest?.<HTMLElement>("[data-why],[data-hint]") ?? null; return q && !q.closest(".tip") ? q : null; };
const keyOf = (q: HTMLElement) => q.dataset.why ?? q.dataset.hint ?? "", inTip = (t: EventTarget | null) => !!(t as Element | null)?.closest?.(".tip");
let on = false;
/** Called with every screen that is drawn: whose numbers to show, and that the old plate is gone. The listeners go on once, for the whole page, so they work in a zone too. */
export function useTips(o: TipOwner): void {
  owner = o; closeTip(); if (on || typeof document === "undefined") return; on = true; const d = document, slow = { passive: true, capture: true } as const;
  d.addEventListener("pointerdown", (e) => {
    clearTimeout(wait); clearTimeout(press); px = e.clientX; py = e.clientY; const c = open(), q = near(e.target); eat = ""; if (inTip(e.target)) return;
    if (c?.held) { if (!(q && q !== c.from && q.dataset.why)) { eat = "close"; e.stopPropagation(); return; } } // a tap away closes and does nothing else
    else closeTip();
    if (q?.dataset.hint && e.pointerType !== "mouse") press = +setTimeout(() => { press = 0; if (q.isConnected && openTip(q, keyOf(q))) eat = "keep"; }, 450);
  }, true);
  d.addEventListener("pointermove", (e) => { if (press && Math.hypot(e.clientX - px, e.clientY - py) > 10) { clearTimeout(press); press = 0; } }, slow);
  for (const t of ["pointerup", "pointercancel"]) d.addEventListener(t, () => { clearTimeout(press); press = 0; }, slow);
  d.addEventListener("click", (e) => {
    if (inTip(e.target)) return; const c = open(), q = near(e.target), was = eat; eat = "";
    if (was) { e.stopPropagation(); e.preventDefault(); if (was === "close") closeTip(); return; }
    if (q?.dataset.why) { e.stopPropagation(); e.preventDefault(); if (c?.held && c.from === q) closeTip(); else openTip(q, keyOf(q), { keyboard: e.detail === 0 && e.isTrusted }); return; }
    closeTip();
  }, true);
  d.addEventListener("contextmenu", (e) => { if (near(e.target)?.dataset.hint) e.preventDefault(); }, true);
  d.addEventListener("pointerover", (e) => { if (e.pointerType !== "mouse") return; const c = open(); if (c?.held) return; clearTimeout(wait); if (inTip(e.target)) return; const q = near(e.target); if (c && c.from === q) return; wait = +setTimeout(() => { closeTip(); if (q?.isConnected) openTip(q, keyOf(q), { held: false }); }, q ? 380 : 160); }, slow);
  d.addEventListener("focusin", (e) => { const q = near(e.target); if (quiet || !q || open()?.from === q || q !== e.target) return; let ring = false; try { ring = q.matches(":focus-visible"); } catch { /* older browser */ } if (ring && !press && !eat) openTip(q, keyOf(q), { held: false }); }, true);
  d.addEventListener("focusout", () => { if (cur && !cur.held) closeTip(); }, true);
  d.addEventListener("keydown", (e) => { const q = near(e.target); if ((e.key === "Enter" || e.key === " ") && q?.dataset.why && q === e.target && q.tagName !== "BUTTON") { e.preventDefault(); e.stopPropagation(); openTip(q, keyOf(q), { keyboard: true }); return; } if (e.key === "Escape" && open()) { e.stopPropagation(); e.preventDefault(); closeTip(true); } }, true);
  d.addEventListener("scroll", (e) => { if (!inTip(e.target)) closeTip(); }, slow); globalThis.addEventListener?.("resize", () => closeTip());
}
/** The small round mark that means "this can be explained". Its press area is larger than it looks. */
export function mark(key: string, name = nameOf(key)): HTMLElement { return h("button.why", { "data-why": key, "aria-label": `What is ${name}?`, "aria-haspopup": "dialog" }, h("i", { "aria-hidden": "true" }, "i")); }
/** Words or a picture that explain themselves when pressed. They carry the same mark. */
export function why(key: string, cls: string, ...kids: Parameters<typeof h>[2][]): HTMLElement { return h("button.whyd", { class: cls, "data-why": key, "aria-label": `What is ${nameOf(key)}?`, "aria-haspopup": "dialog" }, ...kids); }
