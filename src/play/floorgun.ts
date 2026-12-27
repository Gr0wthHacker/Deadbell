/** The gun on the ground beside you: what it is, how it compares with the one in your hand, and the two things you can do with it. */
import type { Weapon } from "../core/data";
import { St, type Sim } from "../core/sim";
import { BAG_GUNS, gunOf, type Build } from "../core/parts";
import type { View } from "../render/view";
import { h, ic } from "../ui/screens/dom";
import { gunArt } from "./bench";

/** damage a second with reloads counted, and against a crowd what goes through or bursts counts too */
export function force(w: Weapon): number { const t = w.mag / w.rate; return ((w.dmg * w.pellets * w.mag) / (t + w.reload)) * (1 + Math.min(3, w.pierce) * 0.35 + (w.blast ? w.blast * 0.5 : 0)); }
export type Side = -1 | 0 | 1;
const side = (a: number, b: number, k = 0.12): Side => (a > b * (1 + k) ? 1 : a < b * (1 - k) ? -1 : 0);
/** better, the same or worse than the gun in hand, on the three things that decide it */
export function versus(floor: Weapon, hand: Weapon): { what: string; s: Side }[] { return [{ what: "Damage", s: side(force(floor), force(hand)) }, { what: "Reach", s: side(floor.range, hand.range) }, { what: "Quiet", s: side(hand.noise, floor.noise) }]; }

export class FloorGun {
  el: HTMLElement; private pic = h("span.fp"); private name = h("b"); private line = h("span.fgl"); private vs = h("span.vs"); private swapb: HTMLElement; private bagb: HTMLElement; private bagt = h("span", null, "Bag it"); private key = ""; private left = 0; private pos = "";
  constructor(bind: (el: HTMLElement, f: () => void) => void, swap: () => void, bag: () => void) {
    const btn = (cls: string, icon: string, key: string, pad: string, t: HTMLElement) => h(`button.fb.${cls}`, null, icon ? ic(icon as "swap", 20) : null, h("kbd", null, key), h("kbd.pb", null, pad), t);
    this.swapb = btn("main", "swap", "F", "Up", h("span", null, "Swap")); this.bagb = btn("", "", "B", "Left", this.bagt);
    this.el = h("div.floorgun", { role: "group", "aria-label": "Gun on the ground" }, h("div.ft", null, this.pic, h("div", null, this.name, this.line)), this.vs, h("div.fbs", null, this.swapb, this.bagb)); bind(this.swapb, swap); bind(this.bagb, bag);
  }
  frame(s: Sim, view: View, dt: number, hide: boolean, pads: boolean) {
    const q = hide || s.held || s.over ? null : s.floor; this.left = q ? 0.12 : this.left - dt; const on = !!q || (this.left > 0 && !hide && !s.held); this.el.classList.toggle("show", on); this.el.classList.toggle("pads", pads); this.el.classList.toggle("brief", s.foes.some((f) => (f.st === St.hunt || f.st === St.wind) && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 64)); if (!q) { if (!on) this.key = ""; return; }
    const g = q.gun as Build, hand = s.kit.builds[s.wi], f = gunOf(g), full = s.kit.guns.length >= BAG_GUNS, key = `${q.id}|${f.name}|${g.parts.join()}|${s.weapon.name}|${full}`;
    if (key !== this.key) {
      this.key = key; this.pic.replaceChildren(gunArt(g, 50)); this.name.textContent = f.name; this.line.textContent = f.line; this.swapb.setAttribute("aria-label", `Swap your ${gunOf(hand).name} for the ${f.name}`); this.bagb.classList.toggle("off", full); this.bagt.textContent = full ? "Bag full" : "Bag it";
      this.vs.replaceChildren(h("em", null, `Next to your ${gunOf(hand).name}`), ...versus(f, gunOf(hand)).map((v) => h(`i.${v.s > 0 ? "up" : v.s < 0 ? "dn" : "eq"}`, null, `${v.what} ${v.s > 0 ? "▲" : v.s < 0 ? "▼" : "="}`)));
    }
    // under your feet, clear of the thumbs and the edges
    const p = view.project(s.x, s.y, 0), W = this.el.offsetWidth || 250, H = this.el.offsetHeight || 130, low = view.width < view.height ? view.height * 0.6 : view.height - 20, x = Math.max(W / 2 + 8, Math.min(view.width - W / 2 - 8, p.x)), y = p.y + 34 + H > low ? Math.max(70, Math.min(low - H, p.y - 96 - H)) : p.y + 34, v = `translate(${(x - W / 2).toFixed(0)}px,${y.toFixed(0)}px)`; if (v !== this.pos) { this.pos = v; this.el.style.transform = v; }
  }
}
