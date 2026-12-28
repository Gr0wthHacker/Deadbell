/** The bag: every gun and piece of junk you carry, and the guns at your feet. The street stands still while it is open. Tap one to see it, tap a second gun to hold the two side by side. */
import { AT, BAG_GUNS, BAG_PARTS, bellName, gadgetName, gunOf, isGun, isPart, JUNK_SCRAP, PARTS, TIER, unsaved, type Build } from "../core/parts";
import { goodFor, powers, weakest } from "../core/compare";
import type { Sim } from "../core/sim";
import { h, ic, soft } from "../ui/screens/dom";
import { part, thing } from "./art";
import { gunArt, pips, places, placesSay, tierWord } from "./bench";
import { against, badge, duel, meters, short } from "./rating";

type Send = (pick: number, aim?: number, dist?: number) => void;
/** a new row of buttons takes no press for this long, so a second tap never lands on something else */
const REST = 260;
export class Bag {
  el: HTMLElement; private base = 0; private sel = 0; private sure = false; private note = ""; private at = 0; private purse = h("span.bgs"); private grid = h("div.bgg"); private info = h("div.bgi", { role: "status" }); private acts = h("div.bga"); private clear = h("button.bgc", { onclick: () => { if (this.sure) this.do(4); else { this.sure = true; this.at = performance.now(); this.buttons(); } } });
  constructor(private s: Sim, private send: Send) {
    const k = s.kit, g = s.ground(); this.base = Math.min(s.wi, k.builds.length - 1); this.sel = this.base;
    // it was opened to make room: the new gun first, beside the one in the bag it would do best to replace
    if (g.length && k.builds.length > 1) { this.base = AT.ground; this.sel = k.guns.length >= BAG_GUNS ? AT.spare + weakest(k.guns.map(gunOf)) : AT.hand + weakest(k.builds.map(gunOf)); }
    this.el = h("div.draft.bagui", { role: "dialog", "aria-label": "Your bag" }, h("div.bgbox", null, h("div.bgh", null, h("h2", null, "Your bag"), this.purse, this.clear, h("button.bgx", { "aria-label": "Close the bag", onclick: () => this.send(5) }, h("kbd", null, "I"), h("kbd.pb", null, "B"), ic("close", 22))), h("div.bgm", null, this.grid, h("div.bgr", null, this.info, this.acts)))); this.draw();
  }
  private gun(i: number): Build | null { return isGun(i) || i >= AT.ground ? this.s.gunIn(i) : null; }
  /** the simulation has answered */
  update(ev: { t: string; k?: string; n?: number }[]) {
    for (const e of ev) if (e.t === "scrapped") this.note = `+${e.n} scrap`; else if (e.t === "putdown") this.note = `${e.k} is on the ground`; else if (e.t === "swap") this.note = "";
    if (!this.has(this.base) || !this.gun(this.base)) this.base = Math.min(this.s.wi, this.s.kit.builds.length - 1); if (!this.has(this.sel)) this.sel = this.base; this.sure = false; this.at = performance.now(); this.draw();
  }
  private has(i: number): boolean { return isPart(i) ? i - AT.part < this.s.kit.parts.length : i === AT.bell ? true : i === AT.gadget ? !!this.s.gadget : !!this.gun(i); }
  private tap(i: number) { this.sure = false; this.note = ""; if (i === this.sel && this.gun(i)) this.base = i; this.sel = i; this.draw(); }
  private do(pick: number, aim = 0, dist = 0) { if (performance.now() - this.at < REST) return; this.at = performance.now(); this.send(pick, aim, dist); }
  private tile(i: number, name: string, art: HTMLElement | null, cls: string, tag = "", more: HTMLElement | null = null, say = "") {
    if (!art) return h("div.bgt.empty", { class: cls }, h("span", null, name)); const on = i === this.sel, ref = i === this.base && !on && !!this.gun(this.sel);
    return h("button.bgt", { class: `${cls}${on ? " on" : ""}${ref ? " ref" : ""}`, "aria-pressed": String(on), "aria-label": `${name}${tag ? `, ${tag.toLowerCase()}` : ""}${say ? `, ${say.toLowerCase()}` : ""}`, onclick: () => this.tap(i) }, tag ? h("mark", null, tag) : null, more, h("span.ba", null, art), h("b", null, soft(name)));
  }
  private gunTile(i: number, empty: string, tag = "") { const b = this.gun(i); return b ? this.tile(i, gunOf(b).name, gunArt(b, 44), `gun${this.risky(b) ? " risky" : ""}`, tag || (this.risky(b) ? "Not saved" : ""), places(b), `${placesSay(b)}${this.risky(b) ? ". Not saved until this stop is finished" : ""}`) : this.tile(i, empty, null, "gun"); }
  /** found or welded since the last finished stop: a fall or an early end would cost it */
  private risky(b: Build) { return this.s.kit.builds.concat(this.s.kit.guns).includes(b) && !!this.s.cfg.keeps && unsaved(this.s.kit, this.s.cfg.kit).guns.includes(b); }
  private draw() {
    const s = this.s, k = s.kit, g = s.ground(), sec = (cls: string, t: string, n: string, ...kids: (Node | null)[]) => h("div.bgsec", { class: cls }, h("h3", null, t, n ? h("small", null, n) : null), h("div.bgrow", null, kids)); this.purse.replaceChildren(thing("scrap", 20, "scrap"), h("b", null, String(s.scrap)));
    this.grid.replaceChildren(...[
      g.length ? sec("new", "At your feet", "", ...g.map((_, n) => this.gunTile(AT.ground + n, ""))) : null,
      h("div.bgpair", null, sec("", "In hand", "", this.gunTile(0, "No gun", s.wi === 0 && k.builds.length > 1 ? "In use" : ""), this.gunTile(1, "Free hand", s.wi === 1 ? "In use" : "")), sec("", "Spare guns", `${k.guns.length} of ${BAG_GUNS}`, this.gunTile(4, "Empty"), this.gunTile(5, "Empty"))),
      sec("small", "Tools and junk", `${k.parts.length} of ${BAG_PARTS} junk`, this.tile(AT.bell, bellName(s.bell, k.bell), thing(s.bell, 28, s.bell), "part tool tl0"), s.gadget ? this.tile(AT.gadget, gadgetName(s.gadget, k.gadget), thing(s.gadget, 28, s.gadget), "part tool tl0") : this.tile(AT.gadget, "No gadget", null, "part tl0"),
        ...Array.from({ length: BAG_PARTS }, (_, n) => { const p = k.parts[n]; return p ? this.tile(AT.part + n, PARTS[p].name, part(p, 24), "part", "", pips(p), `${TIER[PARTS[p].tier].name} junk`) : this.tile(AT.part + n, "", null, "part"); }))].filter((q): q is HTMLElement => !!q));
    this.about(); this.buttons();
  }
  private about() {
    const s = this.s, k = s.kit, i = this.sel, b = this.gun(i), r = this.base !== i ? this.gun(this.base) : null, out: (Node | null)[] = [];
    if (b && r) { // the one that would come in is judged against the one that is there: from the ground before the bag, from the bag before the hand
      const rank = (q: number) => (q >= AT.ground ? 2 : q < 2 ? 0 : 1), turn = rank(this.base) > rank(i), now = turn ? r : b, was = turn ? b : r, v = against(now, was), p = powers(gunOf(now));
      out.push(h("div.vsh", null, h("b", null, gunOf(was).name), h("b", null, gunOf(now).name)), h("span.vsay", null, badge(v), h("span", null, `${short(now)}: ${v.why.toLowerCase()}`)), ...duel(now, was), h("p", null, `${goodFor(gunOf(now))}${p.length ? `. ${p.slice(0, 4).join(", ")}` : ""}`)); }
    else if (b) { const g = gunOf(b), p = powers(g); out.push(h("b.bgn", null, g.name), h("p", null, `${goodFor(g)}${p.length ? `. ${p.slice(0, 5).join(", ")}` : ""}`), ...meters(b, null), h("p.dimmed", null, this.note || `${placesSay(b)}. Tap another gun to compare`)); }
    else if (isPart(i)) { const p = PARTS[k.parts[i - AT.part]]; out.push(h("b.bgn", null, p.name), tierWord(p.id), h("p", null, `On a gun: ${p.gun.toLowerCase()}`), h("p", null, `On a bell or gadget: ${p.burst.toLowerCase()}`), h("p.dimmed", null, this.note || "The weld bench joins it on")); }
    else { const p = i === AT.bell ? k.bell : k.gadget; out.push(h("b.bgn", null, i === AT.bell ? bellName(s.bell, k.bell) : gadgetName(s.gadget!, k.gadget)), h("p", null, p ? `${PARTS[p].name}: ${PARTS[p].burst.toLowerCase()}` : "Room for one piece of junk"), h("p.dimmed", null, "The weld bench changes it")); }
    this.info.className = `bgi${b && r ? " pairup" : ""}`; this.info.replaceChildren(...out.filter((q): q is Node => !!q));
  }
  private buttons() {
    const s = this.s, k = s.kit, i = this.sel, b = this.gun(i), kids: HTMLElement[] = [], btn = (cls: string, t: string, sub: string, f: (() => void) | null, label = "") => { kids.push(h("button.bgb", { class: cls, disabled: !f, "aria-label": label || (sub ? `${t}, ${sub}` : t), onclick: f ?? undefined }, h("span", null, t), sub ? h("small", null, sub) : null)); };
    if (b) {
      const where = (q: number) => (q >= AT.ground ? 2 : q < 2 ? 0 : 1), r = this.base !== i && this.gun(this.base) ? this.base : -1, name = (q: number) => gunOf(this.gun(q)!).name, brief = (q: number) => short(this.gun(q)!), full = k.guns.length >= BAG_GUNS, hands = k.builds.length > 1, lone = i < 2 && !hands && !k.guns.length;
      const trade = r >= 0 && where(r) !== where(i) ? r : -1;
      if (where(i) && !hands) btn("main", "Take in hand", "", () => this.do(1, i, 1));
      else if (trade >= 0) btn("main", "Swap", `for ${brief(trade)}`, () => this.do(1, i, trade), `Swap the ${name(i)} for the ${name(trade)}`);
      else if (where(i)) { const w = weakest(k.builds.map(gunOf)); btn("main", "Take in hand", `for ${brief(w)}`, () => this.do(1, i, w)); }
      if (where(i) !== 1 && !full && !(i < 2 && !hands)) btn(kids.length ? "" : "main", i < 2 ? "Put away" : "Put in bag", "", () => this.do(1, i, AT.spare + k.guns.length));
      if (i < AT.ground) { btn("", "Drop", lone ? "Your only gun" : "", lone ? null : () => this.do(2, i)); btn("scrap", "Scrap", lone ? "Your only gun" : `+${b.b ? 14 : 7}`, lone ? null : () => this.do(3, i)); }
    } else if (isPart(i)) { btn("", "Drop", "", () => this.do(2, i)); btn("scrap", "Scrap", `+${JUNK_SCRAP}`, () => this.do(3, i)); }
    const n = k.parts.length; this.clear.hidden = !n; this.clear.classList.toggle("sure", this.sure); this.clear.replaceChildren(h("span", null, this.sure ? "Scrap it all?" : "Clear junk"), h("small", null, `+${n * JUNK_SCRAP}`)); this.clear.setAttribute("aria-label", this.sure ? `Yes, scrap all the junk for ${n * JUNK_SCRAP}` : `Clear junk, scraps all ${n} for ${n * JUNK_SCRAP}`);
    const at = [...this.acts.children].indexOf(document.activeElement as Element); this.acts.replaceChildren(...kids); if (at >= 0) (kids[Math.min(at, kids.length - 1)] as HTMLElement | undefined)?.focus();
  }
  leave() { this.el.remove(); }
}
