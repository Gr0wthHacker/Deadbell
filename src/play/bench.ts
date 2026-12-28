/** The weld bench and the trader's table: the two places in the street where play stands still and the player makes something or buys it. */
import { WEAPONS } from "../core/data";
import { AT, BAG_GUNS, BAG_PARTS, bellName, gadgetName, gunAt, gunOf, hybridOf, isGun, isPart, MELT, merge, PRY_COST, PARTS, SLOTS_LINE, slotsOf, TIER, tryWeld, type Build, type Kit, type PartId } from "../core/parts";
import type { Good, Sim } from "../core/sim";
import { h, ic } from "../ui/screens/dom";
import { part, thing } from "./art";
import { might, weakest } from "../core/compare";
import { against, said } from "./rating";

/** both guns of a pair, one across the other, with the junk hanging off */
export function gunArt(b: Build, size: number): HTMLElement {
  const hy = hybridOf(b); return h("span.gunart", { class: hy ? "two" : "", style: `width:${size}px;height:${size}px` }, thing(hy ? hy.body : b.a, size, b.a), hy && h("span.g2", null, thing(hy.with, Math.round(size * 0.74), hy.with)), b.parts.length > 0 && h("span.gp3", null, b.parts.map((p) => part(p, Math.max(15, Math.round(size * 0.32))))));
}
/** how strong a piece of junk is: one, two or three dots in the color of its tier */
export const pips = (p: PartId): HTMLElement => h("i.pips", { "aria-hidden": "true", style: `color:${TIER[PARTS[p].tier].color}` }, Array.from({ length: { plain: 1, good: 2, rare: 3 }[PARTS[p].tier] }, () => h("u")));
/** the same as a word, for where there is room */
export const tierWord = (p: PartId): HTMLElement => h("span.tierw", { style: `color:${TIER[PARTS[p].tier].color}` }, pips(p), `${TIER[PARTS[p].tier].name} junk`);
/** the places a gun has for junk, the taken ones filled */
export const places = (b: Build): HTMLElement => h("i.plc", { "aria-hidden": "true" }, Array.from({ length: slotsOf(b) }, (_, i) => h("u", { class: i < b.parts.length ? "in" : "" })));
export const placesSay = (b: Build): string => { const n = slotsOf(b), left = n - b.parts.length; return left ? `Room for ${["", "one", "two", "three"][left]} ${left === n ? "" : "more "}${left > 1 ? "pieces" : "piece"} of junk` : "No room for more junk"; };
/** the gun a weld would make, and the stronger of what goes into it. Null for a bell or a gadget */
export function made(k: Kit, i: number, j: number): { now: Build; was: Build } | null {
  if (isPart(i)) [i, j] = [j, i]; const a = gunAt(k, i); if (!a) return null; if (isPart(j)) { const p = k.parts[j - AT.part]; return p ? { now: { ...a, parts: [...a.parts, p] }, was: a } : null; }
  const b = gunAt(k, j); return b && !a.b && !b.b ? { now: merge(a, b), was: might(gunOf(a)) >= might(gunOf(b)) ? a : b } : null;
}
/** a gun on offer next to the weaker one in hand */
export function offered(s: Sim, g: Build): HTMLElement { const all = s.kit.builds, old = all[weakest(all.map(gunOf))]; return h("span.vline", null, said(against(g, old)), h("small", null, `next to your ${gunOf(old).name}`)); }
type Send = (pick: number, aim?: number, dist?: number) => void;
export class Bench {
  el: HTMLElement; private sel: number[] = []; private grid = h("div.bgrid"); private out = h("div.bout"); private acts = h("div.dr"); private said = ""; private flash = "";
  constructor(private s: Sim, private send: Send) {
    this.el = h("div.draft.bench", { role: "dialog", "aria-label": "Weld bench" }, h("div.bbox", null, h("div.bhead", null, h("h2", null, "Weld bench"), h("p", null, "Pick two things to join them")), h("div.bmain", null, this.grid, h("div.bmake", null, this.out, this.acts)))); this.draw();
  }
  /** the simulation has answered: show what is on the bench now */
  update(ev: { t: string; k?: string; n?: number }[]) { for (const e of ev) if (e.t === "weld") { this.said = e.k ?? ""; this.flash = e.n ? "big" : "small"; } else if (e.t === "pried") this.said = `${e.k} is off again`; else if (e.t === "apart") this.said = `Taken apart for ${e.n} scrap`; this.sel = []; this.draw(); }
  private can(i: number, j: number) { return tryWeld(this.s.kit, this.s.bell, this.s.gadget, i, j).ok; }
  private tap(i: number) { const at = this.sel.indexOf(i); this.said = ""; if (at >= 0) this.sel.splice(at, 1); else if (this.sel.length < 2 && (!this.sel.length || this.can(this.sel[0], i))) this.sel.push(i); else this.sel = [i]; this.draw(); }
  private tile(i: number, name: string, sub: string, art: HTMLElement | null, cls = "", more: HTMLElement | null = null, say = "") {
    if (!art) return h("div.wt.empty", { class: cls }, h("span", null, name)); const on = this.sel.includes(i), hot = this.sel.length === 1 && !on && this.can(this.sel[0], i), dim = this.sel.length === 1 && !on && !hot;
    return h("button.wt", { class: `${cls}${on ? " on" : ""}${hot ? " hot" : ""}${dim ? " dim" : ""}`, "aria-pressed": String(on), "aria-label": `${name}. ${sub}${say ? `. ${say}` : ""}`, onclick: () => this.tap(i) }, more, h("span.ba", null, art), h("b", null, name));
  }
  private gun(i: number, empty: string) { const b = gunAt(this.s.kit, i); return b ? this.tile(i, gunOf(b).name, gunOf(b).line, gunArt(b, 58), "gun", places(b), placesSay(b)) : this.tile(i, empty, "", null, "gun"); }
  private draw() {
    const s = this.s, k = s.kit, spare = k.guns.length;
    const bell = h("span.gunart", { style: "width:58px;height:58px" }, thing(s.bell, 58, s.bell), k.bell && h("span.gp3", null, part(k.bell, 18))), gad = s.gadget ? h("span.gunart", { style: "width:58px;height:58px" }, thing(s.gadget, 52, s.gadget), k.gadget && h("span.gp3", null, part(k.gadget, 18))) : null;
    const sec = (cls: string, t: string, n: string, ...kids: Node[]) => h("div.bsec", { class: cls }, h("h3", null, t, n ? h("small", null, n) : null), h("div.brow", null, kids));
    this.grid.replaceChildren(
      sec("hand4", "In hand", "", this.gun(0, "No gun"), this.gun(1, "Room for a gun"), this.tile(AT.bell, bellName(s.bell, k.bell), "", bell), this.tile(AT.gadget, s.gadget ? gadgetName(s.gadget, k.gadget) : "No gadget", "", gad)),
      sec("spare2", "Spare guns", `${spare} of ${BAG_GUNS}`, this.gun(4, "Empty"), this.gun(5, "Empty")),
      sec("junk6", "Junk", `${k.parts.length} of ${BAG_PARTS}`, ...Array.from({ length: BAG_PARTS }, (_, n) => { const p = k.parts[n]; return p ? this.tile(AT.part + n, PARTS[p].name, PARTS[p].gun, part(p, 44), "part", pips(p), `${TIER[PARTS[p].tier].name} junk`) : this.tile(AT.part + n, "", "", null, "part"); })));
    // what it would make, or what is picked
    const [a, b] = this.sel; let kids: (Node | null)[] = [], main: HTMLElement | null = null, side: HTMLElement | null = null;
    if (this.sel.length === 2) { const w = tryWeld(k, s.bell, s.gadget, a, b); const m = w.ok ? made(k, a, b) : null; kids = [h("b", null, w.ok ? w.name : w.why), h("span", null, w.line), m && h("span.vline", null, said(against(m.now, m.was)), h("small", null, `next to your ${gunOf(m.was).name}`))]; if (w.ok) main = h("button.main.weld", { onclick: () => this.send(1, a, b) }, ic("scrap", 22), h("span", null, "Weld them")); }
    else if (this.sel.length === 1) kids = this.about(a);
    else if (this.said) kids = [h("b", null, this.said), h("span", null, this.flash === "big" ? "It is in your hands" : "Done")];
    else kids = [h("b", null, k.parts.length || spare ? "Gun and gun, gun and junk, bell and junk" : "Nothing to weld yet"), h("span", null, k.parts.length || spare ? SLOTS_LINE : "Junk lies in chests and rooms. Leaders of hordes carry guns")];
    if (this.sel.length === 1 && (a === 4 || a === 5)) { main = h("button.main", { onclick: () => this.send(2, a, k.builds.length < 2 ? 1 : s.wi) }, h("span", null, k.builds.length < 2 ? "Take it in hand" : `Swap for ${WEAPONS[k.builds[s.wi].a].name}`)); const g = gunAt(k, a)!; side = h("button.again", { onclick: () => this.send(3, a) }, h("span", null, `Take apart, ${g.b ? 14 : 7} scrap`)); }
    else if (!this.sel.length && k.parts.length >= MELT && (spare < BAG_GUNS || k.builds.length < 2)) side = h("button.again", { onclick: () => this.send(4) }, h("span", null, "Melt 3 junk into a surprise gun"));
    const pg = this.sel.length === 1 && isGun(a) ? gunAt(k, a) : null, pries = (pg?.parts ?? []).map((p, i) => { const short = s.scrap < PRY_COST; return h("button.again.pryb", { disabled: short, "aria-label": `Pry off the ${PARTS[p].name.toLowerCase()} for ${PRY_COST} scrap`, onclick: () => this.send(6, a, i) }, part(p, 24), h("span", null, short ? `Pry off: needs ${PRY_COST - s.scrap} more scrap` : `Pry off ${PARTS[p].name.toLowerCase()}, ${PRY_COST} scrap`)); });
    this.out.className = `bout${this.said && !this.sel.length ? ` said ${this.flash}` : ""}`; this.out.replaceChildren(...kids.filter((q): q is Node => !!q));
    this.acts.replaceChildren(...[main, ...pries, side, h("button.skipb", { onclick: () => this.send(5) }, h("span", null, "Back to the street"), h("kbd", null, "T"), h("kbd.pb", null, "B"))].filter((q): q is HTMLElement => !!q));
  }
  private about(i: number): Node[] {
    const s = this.s, k = s.kit; if (isPart(i)) { const p = PARTS[k.parts[i - AT.part]]; return [h("b", null, p.name), tierWord(p.id), h("span", null, `On a gun: ${p.gun.toLowerCase()}`), h("span", null, `On a bell or gadget: ${p.burst.toLowerCase()}`)]; }
    const list = (ps: PartId[]) => ps.map((p) => h("span", null, `${PARTS[p].name}: ${(isGun(i) ? PARTS[p].gun : PARTS[p].burst).toLowerCase()}`));
    if (isGun(i)) { const b = gunAt(k, i)!, g = gunOf(b); return [h("b", null, g.name), h("span", null, g.line), ...list(b.parts), h("span.dimmed", null, placesSay(b))]; }
    const p = i === AT.bell ? k.bell : k.gadget; return [h("b", null, i === AT.bell ? bellName(s.bell, k.bell) : gadgetName(s.gadget!, k.gadget)), ...(p ? list([p]) : [h("span", null, "Room for one piece of junk")])];
  }
  leave() { this.el.remove(); }
}

const GOOD: Record<Good["kind"], string> = { find: "chest", heal: "meds", junk: "scrap", gun: "nailer", refill: "hand", toll: "power" };
export class Table {
  el: HTMLElement; private box = h("div.cards"); private purse = h("p.cash");
  constructor(private s: Sim, private send: Send) { this.el = h("div.draft.table", { role: "dialog", "aria-label": "The trader" }, h("h2", null, "The trader"), this.purse, this.box, h("div.dr", null, h("button.skipb", { onclick: () => this.send(5) }, h("span", null, "Leave"), h("kbd", null, "Esc"), h("kbd.pb", null, "B")))); this.draw(); }
  update() { this.draw(); }
  private draw() {
    const s = this.s; this.purse.replaceChildren("You have ", h("strong", null, String(s.scrap)), " scrap from this ride");
    this.box.replaceChildren(...(s.deal ?? []).map((q, i) => { const poor = s.scrap < q.cost; return h("button.dc.f-iron", { class: q.sold ? "sold" : poor ? "poor" : "", style: "animation:none", disabled: q.sold || poor, onclick: () => this.send(i + 1) }, h("div.di", null, q.gun ? gunArt(q.gun, 60) : thing(GOOD[q.kind], 60, "chest")), h("div.dt", null, h("b", null, q.name), h("p", null, q.line), q.gun && !q.sold ? offered(s, q.gun) : null, h("small", null, thing("scrap", 22, "scrap"), h("span", null, q.sold ? "Sold" : poor ? `${q.cost} scrap. You need ${q.cost - s.scrap} more` : `${q.cost} scrap`))), h("kbd", null, String(i + 1))); }));
  }
  leave() { this.el.remove(); }
}
