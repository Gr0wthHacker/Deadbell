/** The gun on the ground beside you: what it is, how it compares with the one in your hand, and the two things you can do with it. */
import type { Weapon } from "../core/data";
import { St, type Sim } from "../core/sim";
import { BAG_GUNS, gunOf, type Build } from "../core/parts";
import type { View } from "../render/view";
import { h, ic } from "../ui/screens/dom";
import { gunArt } from "./bench";
import { strip } from "./layout";

/** damage a second with reloads counted, and against a crowd what goes through or bursts counts too */
export function force(w: Weapon): number { const t = w.mag / w.rate; return ((w.dmg * w.pellets * w.mag) / (t + w.reload)) * (1 + Math.min(3, w.pierce) * 0.35 + (w.blast ? w.blast * 0.5 : 0)); }
export type Side = -1 | 0 | 1;
const side = (a: number, b: number, k = 0.12): Side => (a > b * (1 + k) ? 1 : a < b * (1 - k) ? -1 : 0);
/** better, the same or worse than the gun in hand, on the three things that decide it */
export function versus(floor: Weapon, hand: Weapon): { what: string; s: Side }[] { return [{ what: "Damage", s: side(force(floor), force(hand)) }, { what: "Reach", s: side(floor.range, hand.range) }, { what: "Quiet", s: side(hand.noise, floor.noise) }]; }

export class FloorGun {
  el: HTMLElement; private pic = h("span.fp"); private name = h("b"); private mid: HTMLElement; private line = h("span.fgl"); private vs = h("span.fgv"); swapb: HTMLElement; /** the strip lies over the Set off button */ tight = false; private bagb: HTMLElement; private bagt = h("span", null, "Bag it"); private key = ""; private left = 0; private pos = ""; private dock = ""; private swapt = h("span", null, "Swap");
  constructor(bind: (el: HTMLElement, f: () => void) => void, swap: () => void, bag: () => void, private o: { left: boolean; buttons: number } = { left: false, buttons: 1 }) {
    const btn = (cls: string, icon: string, key: string, pad: string, t: HTMLElement) => h(`button.fb.${cls}`, null, icon ? ic(icon as "swap", 20) : null, h("kbd", null, key), h("kbd.pb", null, pad), t);
    this.swapb = btn("main", "swap", "F", "Up", this.swapt); this.bagb = btn("", "", "B", "Left", this.bagt);
    this.el = h("div.floorgun", { role: "group", "aria-label": "Gun on the ground" }, h("div.ft", null, this.pic, (this.mid = h("div", null, this.name, this.line))), this.vs, h("div.fbs", null, this.swapb, this.bagb)); bind(this.swapb, swap); bind(this.bagb, bag);
  }
  frame(s: Sim, view: View, dt: number, hide: boolean, pads: boolean, touch = false) {
    const q = hide || s.held || s.over ? null : s.floor; this.left = q ? 0.12 : this.left - dt; const on = !!q || (this.left > 0 && !hide && !s.held); this.el.classList.toggle("show", on); this.el.classList.toggle("pads", pads); this.set(touch, view.width, view.height); this.el.classList.toggle("brief", s.foes.some((f) => (f.st === St.hunt || f.st === St.wind) && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 100)); if (!q) { if (!on) this.key = ""; return; }
    const g = q.gun as Build, hand = s.kit.builds[s.wi], f = gunOf(g), full = s.kit.guns.length >= BAG_GUNS, key = `${q.id}|${f.name}|${g.parts.join()}|${s.weapon.name}|${full}|${touch}`;
    if (key !== this.key) {
      this.key = key; this.pic.replaceChildren(gunArt(g, touch ? 36 : 50)); this.name.textContent = f.name; this.line.textContent = f.line; this.swapb.setAttribute("aria-label", `Swap your ${gunOf(hand).name} for the ${f.name}`); this.bagb.classList.toggle("off", full); this.bagt.textContent = full ? (touch ? "Full" : "Bag full") : touch ? "Bag" : "Bag it"; const vs = versus(f, gunOf(hand)), best = vs[0].s >= 0 ? "swap" : full ? "" : "bag"; this.swapb.classList.toggle("fg-gold", best === "swap"); this.bagb.classList.toggle("fg-gold", best === "bag"); this.bagb.setAttribute("aria-label", full ? "Your bag is full" : `Put the ${f.name} in your bag`);
      this.vs.replaceChildren(h("em", null, `Next to your ${gunOf(hand).name}`), ...vs.map((v) => h(`i.${v.s > 0 ? "up" : v.s < 0 ? "dn" : "eq"}`, null, `${v.what} ${v.s > 0 ? "▲" : v.s < 0 ? "▼" : "="}`)));
    }
    if (touch) return;
    // under your feet, clear of the thumbs and the edges
    const p = view.project(s.x, s.y, 0), W = this.el.offsetWidth || 250, H = this.el.offsetHeight || 130, low = view.width < view.height ? view.height * 0.6 : view.height - 20, x = Math.max(W / 2 + 8, Math.min(view.width - W / 2 - 8, p.x)), y = p.y + 34 + H > low ? Math.max(70, Math.min(low - H, p.y - 96 - H)) : p.y + 34, v = `translate(${(x - W / 2).toFixed(0)}px,${y.toFixed(0)}px)`; if (v !== this.pos) { this.pos = v; this.el.style.transform = v; }
  }
  /** by touch it is a strip in one fixed place above the buttons, so the thumb finds it without a look */
  private set(touch: boolean, W: number, H: number) {
    const k = touch ? `${W}x${H}` : "keys"; if (k === this.dock) return; this.dock = k; const e = this.el, st = e.style, b = touch ? strip(W, H, this.o.buttons, this.o.left) : null; this.tight = !!b?.tight; e.classList.toggle("fg-dock", touch); e.classList.toggle("fg-low", this.tight); this.swapt.textContent = touch ? "Swap" : "Take it"; (touch ? this.mid : this.el).insertBefore(this.vs, touch ? null : this.el.lastElementChild);
    this.pos = ""; st.transform = ""; if (b) { st.left = `${b.x0.toFixed(0)}px`; st.right = `${(W - b.x1).toFixed(0)}px`; st.bottom = `calc(${(H - b.y1).toFixed(0)}px + var(--sb))`; } else st.left = st.right = st.bottom = "";
  }
}
