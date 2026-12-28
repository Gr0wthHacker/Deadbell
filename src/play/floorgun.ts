/** The gun on the ground beside you: better or worse than the one it would replace, on what, and what you can do with it. */
import { St, type Sim } from "../core/sim";
import { BAG_GUNS, gunOf, type Build } from "../core/parts";
import { goodFor, powers, weakest } from "../core/compare";
import type { View } from "../render/view";
import { h } from "../ui/screens/dom";
import { gunArt } from "./bench";
import { strip } from "./layout";
import { against, badge, meters, SHAPE, short } from "./rating";

/** a new card, or one that just changed its place, takes no press for this long: nobody has read it yet */
const READ = 0.35, CALM = 1.6;
export interface FloorDo { /** hand: 1 or 2, the hand it goes in. 0 with a hand free */ swap(hand: number): void; bag(): void; /** the next one of a pile */ next?(): void; first?(): void }
export class FloorGun {
  el: HTMLElement; private pic = h("span.fp"); private name = h("b"); private mark = h("span.fv"); private why = h("span.fgl"); private good = h("span.fgg"); private bars = h("div.fgs"); private acts: HTMLElement; private slots: HTMLElement[]; private slotn = [h("span"), h("span")]; private slotrow: HTMLElement;
  swapb: HTMLElement; /** the strip lies over the Set off button */ tight = false; /** nobody near: the whole card, low down */ calm = true; private bagb: HTMLElement; private nextb: HTMLElement; private nextn = h("small.fnx"); private bagt = h("span", null, "Bag it"); private swapt = h("span", null, "Swap"); private swaps = h("small");
  private key = ""; private held = 0; private left = 0; private since = 0; private quiet = CALM; private pos = ""; private dock = ""; private gun = -1; private hand = 0; private mine = false; private two = false;
  constructor(private act: FloorDo, private o: { left: boolean; buttons: number } = { left: false, buttons: 1 }) {
    const btn = (cls: string, key: string, pad: string, ...t: HTMLElement[]) => h(`button.fb.${cls}`, null, h("kbd", null, key), h("kbd.pb", null, pad), h("span.ft2", null, t));
    this.swapb = btn("main", "F", "Up", this.swapt, this.swaps); this.bagb = btn("second", "B", "Left", this.bagt); this.nextb = btn("nextg", "N", "", h("span", null, "Next"), this.nextn); this.nextb.setAttribute("aria-label", "Show the next gun here"); this.nextb.hidden = true;
    this.slots = [0, 1].map((i) => h("button.fsl", { "aria-pressed": "false" }, h("i.fdot", { "aria-hidden": "true" }), h("kbd", null, String(i + 1)), this.slotn[i])); this.slotrow = h("div.fslots", { role: "group", "aria-label": "Which gun it replaces" }, h("em", null, "In place of", h("kbd.pb", null, "Right")), this.slots);
    this.el = h("div.floorgun", { role: "group", "aria-label": "Gun on the ground" }, h("div.ft", null, this.pic, h("div.fn", null, h("div.fnn", null, this.name, this.mark), this.why, this.good)), this.bars, (this.acts = h("div.fa", null, this.slotrow, h("div.fbs", null, this.swapb, this.bagb))), this.nextb);
    this.press(this.swapb, () => this.swap()); this.press(this.bagb, () => this.bag()); this.press(this.nextb, () => this.next(), true); this.slots.forEach((e, i) => this.press(e, () => this.choose(i), true));
  }
  /** Works on letting go, and only if the finger came down on a card that had been read and did not slide: a thumb on its way to walk or shoot does nothing here */
  private press(el: HTMLElement, f: () => void, soon = false) {
    let id = -1, x = 0, y = 0; el.addEventListener("pointerdown", (e) => { e.preventDefault(); e.stopPropagation(); this.act.first?.(); id = soon || this.ready ? e.pointerId : -1; x = e.clientX; y = e.clientY; });
    el.addEventListener("pointerup", (e) => { const ok = id === e.pointerId && Math.hypot(e.clientX - x, e.clientY - y) < 16; id = -1; if (ok) f(); }); el.addEventListener("pointercancel", () => { id = -1; });
    el.addEventListener("click", (e) => { if ((e as MouseEvent).detail === 0 && (soon || this.ready)) f(); });
  }
  get ready() { return this.key !== "" && this.since >= READ; }
  /** the hand it would go in, 0 or 1 */
  get target() { return this.hand; }
  swap() { if (this.ready) this.act.swap(this.two ? this.hand + 1 : 0); }
  bag() { if (this.ready && this.two) this.act.bag(); }
  next() { if (this.key && !this.nextb.hidden) this.act.next?.(); }
  /** the other hand, or this one */
  choose(i = this.hand ^ 1) { if (!this.two || !this.key) return; this.hand = i; this.mine = true; }
  frame(s: Sim, view: View, dt: number, hide: boolean, pads: boolean, touch = false) {
    // a step past it does not make it flicker: it takes a moment to come and a moment to go
    const f0 = hide || s.held || s.over ? null : s.floor; this.held = f0 ? this.held + dt : 0; const q = f0 && (this.held > 0.12 || this.left > 0) ? f0 : null; this.left = q ? 0.22 : this.left - dt; const on = !!q || (this.left > 0 && !hide && !s.held && !s.over);
    this.quiet = s.foes.some((f) => (f.st === St.hunt || f.st === St.wind) && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 100) ? 0 : this.quiet + dt; const calm = this.quiet >= CALM; if (calm !== this.calm) { this.calm = calm; this.since = 0; }
    this.el.classList.toggle("show", on); this.el.classList.toggle("pads", pads); this.el.classList.toggle("brief", !calm); this.set(touch, view.width, view.height); if (!q) { if (!on) { this.key = ""; this.gun = -1; this.since = 0; } return; } this.since += dt;
    const g = q.gun as Build, all = s.kit.builds, f = gunOf(g), full = s.kit.guns.length >= BAG_GUNS; this.two = all.length > 1; if (q.id !== this.gun) { this.gun = q.id; this.mine = false; } if (!this.mine) this.hand = this.two ? weakest(all.map(gunOf)) : 0;
    const more = s.ground().length - 1, own = `${q.id}|${f.name}|${g.parts.join()}|${all.map((b) => gunOf(b).name).join()}|${full}`, key = `${own}|${this.hand}|${touch}|${more}|${calm}`; if (key === this.key) { this.place(s, view, touch); return; } if (!this.key.startsWith(own)) this.since = 0; this.key = key;
    const old = this.two ? all[this.hand] : null, v = old ? against(g, old) : null, on2 = old ? short(old) : "", extra = powers(f);
    this.pic.replaceChildren(gunArt(g, calm ? 46 : 34)); this.name.textContent = calm ? f.name : short(g); this.mark.replaceChildren(badge(v, "Free hand")); this.why.textContent = v ? v.why : "Nothing has to go"; this.good.textContent = `${goodFor(f)}${extra.length ? `. ${extra.slice(0, 3).join(", ")}` : ""}`;
    this.el.dataset.v = v ? SHAPE[v.word][1] : "eq"; this.bars.replaceChildren(...meters(g, old, 4)); this.slotrow.hidden = !this.two; this.slots.forEach((e, i) => { const b = all[i], sel = i === this.hand; e.classList.toggle("on", sel); e.setAttribute("aria-pressed", String(sel)); if (b) { this.slotn[i].textContent = short(b); e.setAttribute("aria-label", `Replace your ${gunOf(b).name}`); } });
    this.swapt.textContent = this.two ? "Swap" : "Take it"; this.swaps.textContent = this.two ? on2 : ""; this.bagb.hidden = !this.two; this.bagt.textContent = full ? "Make room" : "Bag it"; const good = !v || v.word === "Better"; this.swapb.classList.toggle("fg-gold", good); this.bagb.classList.toggle("fg-gold", false);
    this.swapb.setAttribute("aria-label", this.two ? `Swap your ${on2} for the ${f.name}. ${v!.word}. ${v!.why}` : `Take the ${f.name}`); this.bagb.setAttribute("aria-label", full ? "Your bag is full. Open it to make room" : `Put the ${f.name} in your bag`); this.nextb.hidden = more < 1; this.nextn.textContent = `${more} more`; this.place(s, view, touch);
  }
  private place(s: Sim, view: View, touch: boolean) {
    if (touch) return;
    // under your feet, clear of the thumbs and the edges
    const p = view.project(s.x, s.y, 0), W = this.el.offsetWidth || 400, H = this.el.offsetHeight || 245, low = view.width < view.height ? view.height * 0.6 : view.height - 20, x = Math.max(W / 2 + 8, Math.min(view.width - W / 2 - 8, p.x)), y = p.y + 40 + H > low ? Math.max(70, Math.min(low - H, p.y - 96 - H)) : p.y + 40, cx = view.width > view.height && y + H > view.height - 190 ? (this.o.left ? Math.max(x, 490 + W / 2) : Math.min(x, view.width - 490 - W / 2)) : x, v = `translate(${(Math.max(W / 2 + 8, Math.min(view.width - W / 2 - 8, cx)) - W / 2).toFixed(0)}px,${y.toFixed(0)}px)`; if (v !== this.pos) { this.pos = v; this.el.style.transform = v; }
  }
  /** by touch it has one fixed place above the shooting thumb: the whole card while nobody is near, a strip in a fight */
  private set(touch: boolean, W: number, H: number) {
    const k = touch ? `${W}x${H}${this.calm}` : "keys"; if (k === this.dock) return; this.dock = k; const e = this.el, st = e.style, b = touch ? strip(W, H, this.o.buttons, this.o.left, this.calm) : null; this.tight = !!b?.tight; e.classList.toggle("fg-dock", touch); e.classList.toggle("fg-low", this.tight);
    this.pos = ""; st.transform = ""; if (b) { st.left = `${b.x0.toFixed(0)}px`; st.right = `${(W - b.x1).toFixed(0)}px`; st.bottom = `calc(${(H - b.y1).toFixed(0)}px + var(--sb))`; } else st.left = st.right = st.bottom = "";
  }
}

