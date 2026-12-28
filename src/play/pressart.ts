/** The junk press as it is drawn: the works, what can come out of it, and the pull itself. The bench in the street and the one at home both use it. */
import { WEAPONS, type WeaponId } from "../core/data";
import { PARTS, type PartId } from "../core/parts";
import { type Odds, PRESS } from "../core/press";
import "../ui/look-press.css";
import { h } from "../ui/screens/dom";
import { part, thing } from "./art";

const rivets = [[70, 74], [230, 74], [70, 168], [230, 168], [112, 74], [188, 74]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="2.6" fill="#f0c878" stroke="#5a3512" stroke-width="1"/>`).join("");
const teeth = Array.from({ length: 10 }, (_, i) => `<rect x="-4" y="-25" width="8" height="9" rx="1.500" fill="#b9803a" transform="rotate(${i * 36})"/>`).join("");
const WORKS = `<path d="M74 176h20v9H74zM206 176h20v9h-20z" fill="#26201a"/>
<g transform="translate(58 138)"><g class="jp-gear">${teeth}<circle r="18" fill="#b9803a" stroke="#5a3512" stroke-width="2"/><circle r="6" fill="#33200f"/></g></g>
<path d="M82 12h136l-26 50h-84z" fill="#6d421c" stroke="#3a1d03" stroke-width="2.500"/><path d="M90 16h120l-7 13H97z" fill="#1a120b"/><path d="M82 12h136l-3 6H85z" fill="#d99a4e"/><path d="M108 56h84v8h-84z" fill="#d99a4e" stroke="#5a3512" stroke-width="1.500"/>
<rect x="60" y="62" width="180" height="116" rx="12" fill="#2c5a50" stroke="#b9803a" stroke-width="4"/><path d="M66 74a8 8 0 0 1 8-8h152a8 8 0 0 1 8 8v6H66z" fill="#3f7a6c"/>${rivets}
<path d="M80 100c-10 0-10 30 0 30M220 98v34" stroke="#8a5a2a" stroke-width="5" fill="none"/><circle cx="88" cy="96" r="11" fill="#f3ead2" stroke="#b9803a" stroke-width="3"/><path class="jp-dial" d="M88 96l0-8" stroke="#c8381f" stroke-width="2.500" stroke-linecap="round"/><circle cx="214" cy="92" r="5" fill="#57d0b8" class="jp-lamp"/>
<circle cx="150" cy="120" r="47" fill="#d99a4e" stroke="#5a3512" stroke-width="2"/><circle cx="150" cy="120" r="40" fill="#0b1514"/>
<g class="jp-lever"><path d="M246 128l26-64" stroke="#7f93a8" stroke-width="8" stroke-linecap="round"/><circle cx="273" cy="60" r="12" fill="#c8381f" stroke="#5a1408" stroke-width="2"/><circle cx="269" cy="56" r="3.500" fill="#ff9b80"/></g><circle cx="245" cy="130" r="10" fill="#b9803a" stroke="#5a3512" stroke-width="2"/>`;
/** when the drum clicks round, in seconds from the lever: the same clicks that jp_run plays */
const CLICKS = Array.from({ length: 23 }, (_, k) => 0.42 + 1.9 * (k / 22) ** 1.55), END = 2.5;
type Play = (name: string, delay?: number, vol?: number) => void;
export class Press {
  el: HTMLElement; private win = h("div.jp-win"); private mouth = h("div.jp-mouth"); private off: (() => void) | null = null;
  constructor() { const box = document.createElement("span"); box.className = "jp-svg"; box.innerHTML = `<svg viewBox="0 0 300 188" width="100%" aria-hidden="true">${WORKS}</svg>`; this.el = h("div.jp-mach", { "aria-hidden": "true" }, box, this.mouth, this.win); this.show(null); }
  /** what stands in the window: a gun, or a question mark */
  show(w: WeaponId | null, cls = "") { this.win.replaceChildren(w ? thing(w, 62, w) : h("b", null, "?")); this.win.className = `jp-win ${cls}`; }
  /** The pull: the junk falls in, the drum runs past guns that could come out, and stops on the one that did. A tap anywhere on it ends it early. */
  pull(parts: readonly PartId[], could: readonly WeaponId[], got: WeaponId, play: Play | null, done: () => void): void {
    const T: ReturnType<typeof setTimeout>[] = [], at = (s: number, f: () => void) => T.push(setTimeout(f, s * 1000)), pics = could.filter((w) => w !== got).slice(0, 7), order = CLICKS.map((_, k) => pics[(k * 3 + (k >> 2)) % Math.max(1, pics.length)] ?? got);
    const end = () => { if (this.off !== end) return; this.off = null; for (const t of T) clearTimeout(t); this.el.onclick = null; this.el.classList.remove("run"); this.mouth.replaceChildren(); if (!this.el.isConnected) return; this.show(got, "got"); play?.("jp_out"); done(); };
    this.off = end; this.el.classList.add("run"); this.mouth.replaceChildren(...parts.map((p, i) => h("i", { style: `--i:${i}` }, part(p, 26)))); this.show(null, "spin"); parts.forEach((_, i) => play?.("jp_drop", i * 0.07, 0.7)); play?.("jp_lever", 0.1); play?.("jp_run", 0.42);
    // every picture is there from the start, so none is still on its way when its turn comes
    const all = new Map([...new Set([...pics, got])].map((w) => [w, thing(w, 62, w)])); at(0.4, () => this.win.replaceChildren(...all.values())); for (const e of all.values()) e.style.display = "none"; let on: HTMLElement | null = null;
    CLICKS.forEach((t, k) => at(t, () => { if (on) on.style.display = "none"; on = all.get(k === CLICKS.length - 1 ? got : order[k])!; on.style.display = ""; })); at(END, end); setTimeout(() => { if (this.off === end) this.el.onclick = end; }, 350);
  }
  get running() { return !!this.off; }
}
export const pct = (p: number): string => (p < 0.01 ? "under 1%" : `${Math.round(p * 100)}%`);
/** What can come out, likeliest first. most: how many get a line of their own */
export function oddsList(o: Odds, most: number, all?: () => void): HTMLElement {
  const top = o.guns.slice(0, most), rest = o.guns.slice(most), left = rest.reduce((n, q) => n + q.p, 0), row = (cls: string, pic: HTMLElement, name: string, p: number) => h("li", { class: cls }, pic, h("span", null, name), h("b", null, pct(p)));
  return h("ul.jp-odds", { "aria-label": "What can come out" }, top.map((q) => row("", thing(q.w, 34, q.w), WEAPONS[q.w].name, q.p)), rest.length > 0 && (all && rest.length > 1 ? h("li.more", null, h("button.jp-all", { "data-b": "all", "aria-label": `${rest.length} other guns, ${pct(left)} together. Show each`, onclick: all }, h("i.jp-q", { "aria-hidden": "true" }, `+${rest.length}`), h("span", null, "Any other gun"), h("b", null, pct(left)))) : row("more", h("i.jp-q", { "aria-hidden": "true" }, `+${rest.length}`), rest.length > 1 ? "Any other gun" : WEAPONS[rest[0].w].name, left)), o.ahead > 0 && row("new", h("i.jp-q", { "aria-hidden": "true" }, "?"), "Beyond your line", o.ahead));
}
/** the words under the odds: the piece that may stay on */
export const staySay = (o: Odds): string => (o.stay ? `${pct(o.stay.p)} chance that the ${PARTS[o.stay.part].name.toLowerCase()} stays on it` : "");
/** the two guns a piece leans toward */
export { KIN } from "../core/press";
export { PRESS };
