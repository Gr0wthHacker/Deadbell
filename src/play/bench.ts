/** The weld bench and the trader's table: the two places in the street where play stands still and the player makes something or buys it. */
import { WEAPONS, type WeaponId } from "../core/data";
import { AT, BAG_GUNS, BAG_PARTS, bellName, gadgetName, gunAt, gunOf, hybridOf, isGun, isPart, merge, PRY_COST, PARTS, SLOTS_LINE, slotsOf, TIER, tryWeld, type Build, type Kit, type PartId } from "../core/parts";
import type { Good, Sim } from "../core/sim";
import { fusedGuns } from "../render/fused";
import { WELD, weldShow } from "../render/weldshow";
import { fusedPic } from "../ui/pics";
import { h, ic, soft } from "../ui/screens/dom";
import { part, thing } from "./art";
import { might, weakest } from "../core/compare";
import { against, said } from "./rating";
import { oddsList, PRESS, Press, staySay } from "./pressart";

/** Pictures in a long list: each is fetched only when it comes near the part on screen */
export function later<T extends HTMLElement>(e: T): T { for (const i of e.tagName === "IMG" ? [e] : e.querySelectorAll("img")) i.setAttribute("loading", "lazy"); return e; }
/** A gun with the junk hanging off. A welded pair is one new gun with a picture of its own; one without it shows both, one across the other. dark: only its outline, for one nobody has seen yet */
export function gunArt(b: Build, size: number, dark = false): HTMLElement {
  const hy = hybridOf(b), own = hy && fusedPic(hy.id); return h("span.gunart", { class: `${own ? "one" : hy ? "two" : ""}${dark ? " unseen" : ""}`, style: `width:${size}px;height:${size}px` }, thing(own || (hy ? hy.body : b.a), size, b.a), hy && !own && h("span.g2", null, thing(hy.with, Math.round(size * 0.74), hy.with)), b.parts.length > 0 && h("span.gp3", null, b.parts.map((p) => part(p, Math.max(15, Math.round(size * 0.32))))));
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
/** junk that comes off again with this weld, and where it goes */
export function backLine(ps: readonly PartId[], one: string, more: string): HTMLElement { const l = ps.map((p) => PARTS[p].name.toLowerCase()), t = l.length < 2 ? l[0] : `${l.slice(0, -1).join(", ")} and ${l[l.length - 1]}`; return h("span.backoff", null, ps.slice(0, 3).map((p) => part(p, 24)), h("span", null, h("b", null, `Comes off: ${t}. `), l.length < 2 ? one : more)); }
/** the pairs that were made before this ride, by their ids: any other is shown as an outline until it is made. main.ts fills it from the field book */
export const madeBefore = new Set<string>();
/** the name over what a weld would make */
export const newName = (name: string, seen: boolean): string => (seen ? name : `New: ${name}`);
export interface WeldTale { a: Build; b: Build; now: Build; name: string; line: string; /** never made before */ first: boolean }
/** The moment two guns become one, over whatever is on screen: drawn in 3D where that is possible, as a picture otherwise. A tap or a key ends it. Returns what ends it at once */
export function weldMoment(host: HTMLElement, t: WeldTale, done: () => void): () => void {
  const calm = document.documentElement.classList.contains("still") || !!globalThis.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches, deep = weldShow.able, words = h("div.ws-say", null, t.first && h("small", null, "New gun"), h("b", null, t.name), h("span", null, t.line)), el = h("div.weldshow", { class: `${deep ? "deep" : "flat"}${calm ? " calm" : ""}`, role: "status", style: `--one:${calm ? 0 : WELD.one}s` }, !deep && h("div.ws-pic", null, gunArt(t.now, 190)), words, h("small.ws-skip", { "aria-hidden": "true" }, "Tap to skip")); let over = false, timer = 0;
  const end = () => { if (over) return; over = true; clearTimeout(timer); weldShow.end(); host.classList.remove("welding"); el.remove(); removeEventListener("keydown", key, true); done(); }, key = (e: KeyboardEvent) => { if (e.repeat) return; e.preventDefault(); e.stopPropagation(); end(); };
  host.append(el); host.classList.add("welding"); el.addEventListener("pointerdown", (e) => e.stopPropagation()); el.addEventListener("click", (e) => { e.stopPropagation(); end(); }); addEventListener("keydown", key, true);
  if (deep) weldShow.start(t.a, t.b, t.now, { calm, done: end }); timer = window.setTimeout(end, WELD.end * 1000 + (deep ? 1200 : 0)); /* should nothing be drawn, it still ends */ return end;
}
type Send = (pick: number, aim?: number, dist?: number) => void;
export class Bench {
  el: HTMLElement; private sel: number[] = []; private grid = h("div.bgrid"); private out = h("div.bout"); private acts = h("div.dr"); private said = ""; private flash = ""; /** the pieces picked for the junk press, while it is open */ private load: number[] | null = null; private works: Press | null = null; private lead = h("p"); private head = h("h2");
  /** the two guns being joined, until the street answers */ private tale: WeldTale | null = null; private stop: (() => void) | null = null;
  constructor(private s: Sim, private send: Send) {
    weldShow.ready(); this.el = h("div.draft.bench", { role: "dialog", "aria-label": "Weld bench" }, h("div.bbox", null, h("div.bhead", null, this.head, this.lead), h("div.bmain", null, this.grid, h("div.bmake", null, this.out, this.acts)))); this.draw();
  }
  /** the simulation has answered: show what is on the bench now */
  update(ev: { t: string; k?: string; n?: number }[]) {
    const p = ev.find((e) => e.t === "pressed"); if (p && this.load) { this.reveal(p.n ?? 0); return; } if (this.works?.running) return; const w = ev.find((e) => e.t === "weld"), tale = this.tale; this.tale = null; if (w && tale && !this.el.closest(".watching")) this.stop = weldMoment(this.el, tale, () => { this.stop = null; }); for (const e of ev) if (e.t === "weld") { this.said = e.k ?? ""; this.flash = e.n ? "big" : "small"; } else if (e.t === "pried") this.said = `${e.k} is off again`; else if (e.t === "apart") this.said = `Taken apart for ${e.n} scrap`; this.sel = []; this.draw(); }
  private can(i: number, j: number) { return tryWeld(this.s.kit, this.s.bell, this.s.gadget, i, j).ok; }
  /** the lever has been pulled: the drum runs, then the gun lies there */
  private reveal(at: number) {
    const g = gunAt(this.s.kit, at), went = this.went, show = () => { this.load = null; this.said = g ? gunOf(g).name : ""; this.flash = "big"; this.where = at < 2 ? "It is in your hands" : "It is in your bag"; this.sel = []; this.draw(); this.where = ""; };
    if (!g || !this.works || document.documentElement.classList.contains("still") || typeof requestAnimationFrame !== "function") return show(); this.acts.replaceChildren(); this.works.pull(went, this.could, g.a, null, () => setTimeout(show, 650));
  }
  private went: PartId[] = []; private could: WeaponId[] = []; private where = "";
  private tap(i: number) {
    if (this.works?.running) return; if (this.load) { if (!isPart(i)) return; const n = i - AT.part, k = this.load.indexOf(n); if (k >= 0) this.load.splice(k, 1); else { if (this.load.length >= PRESS) this.load.shift(); this.load.push(n); } this.draw(); return; }
    const at = this.sel.indexOf(i); this.said = ""; if (at >= 0) this.sel.splice(at, 1); else if (this.sel.length < 2 && (!this.sel.length || this.can(this.sel[0], i))) this.sel.push(i); else this.sel = [i]; this.draw(); }
  private tile(i: number, name: string, sub: string, art: HTMLElement | null, cls = "", more: HTMLElement | null = null, say = "") {
    if (!art) return h("div.wt.empty", { class: cls }, h("span", null, name)); const ld = this.load, on = ld ? isPart(i) && ld.includes(i - AT.part) : this.sel.includes(i), hot = this.sel.length === 1 && !on && this.can(this.sel[0], i), dim = ld ? !isPart(i) : this.sel.length === 1 && !on && !hot;
    return h("button.wt", { class: `${cls}${on ? " on" : ""}${hot ? " hot" : ""}${dim ? " dim" : ""}`, "aria-pressed": String(on), "aria-label": `${name}. ${sub}${say ? `. ${say}` : ""}`, onclick: () => this.tap(i) }, more, h("span.ba", null, art), h("b", null, soft(name)));
  }
  private gun(i: number, empty: string) { const b = gunAt(this.s.kit, i); return b ? this.tile(i, gunOf(b).name, gunOf(b).line, gunArt(b, 58), "gun", places(b), placesSay(b)) : this.tile(i, empty, "", null, "gun"); }
  private draw() {
    const s = this.s, k = s.kit, spare = k.guns.length; this.el.classList.toggle("pressing", !!this.load); this.head.textContent = this.load ? "Junk press" : "Weld bench"; this.lead.textContent = this.load ? `${PRESS} junk make a gun` : "Pick two things to join them";
    const bell = h("span.gunart", { style: "width:58px;height:58px" }, thing(s.bell, 58, s.bell), k.bell && h("span.gp3", null, part(k.bell, 18))), gad = s.gadget ? h("span.gunart", { style: "width:58px;height:58px" }, thing(s.gadget, 52, s.gadget), k.gadget && h("span.gp3", null, part(k.gadget, 18))) : null;
    const sec = (cls: string, t: string, n: string, ...kids: Node[]) => h("div.bsec", { class: cls }, h("h3", null, t, n ? h("small", null, n) : null), h("div.brow", null, kids));
    this.grid.replaceChildren(
      sec("hand4", "In hand", "", this.gun(0, "No gun"), this.gun(1, "Room for a gun"), this.tile(AT.bell, bellName(s.bell, k.bell), "", bell), this.tile(AT.gadget, s.gadget ? gadgetName(s.gadget, k.gadget) : "No gadget", "", gad)),
      sec("spare2", "Spare guns", `${spare} of ${BAG_GUNS}`, this.gun(4, "Empty"), this.gun(5, "Empty")),
      sec("junk6", "Junk", `${k.parts.length} of ${BAG_PARTS}`, ...Array.from({ length: BAG_PARTS }, (_, n) => { const p = k.parts[n]; return p ? this.tile(AT.part + n, PARTS[p].name, PARTS[p].gun, part(p, 44), "part", pips(p), `${TIER[PARTS[p].tier].name} junk`) : this.tile(AT.part + n, "", "", null, "part"); })));
    // what it would make, or what is picked
    const [a, b] = this.sel; let kids: (Node | null)[] = [], main: HTMLElement | null = null, side: HTMLElement | null = null;
    if (this.sel.length === 2) { const w = tryWeld(k, s.bell, s.gadget, a, b); const m = w.ok ? made(k, a, b) : null, seen = !w.hybrid || madeBefore.has(w.hybrid) || s.welds.includes(w.hybrid), two = w.ok && w.hybrid ? { a: gunAt(k, a)!, b: gunAt(k, b)!, now: m!.now, name: w.name, line: w.line, first: !seen } : null; if (two) fusedGuns.get(fusedGuns.pair(two.a.a, two.b.a)); kids = [two && h("span.bnew", null, gunArt(m!.now, 76, !seen)), h("b", null, w.ok ? newName(w.name, seen) : w.why), h("span", null, w.line), m && h("span.vline", null, said(against(m.now, m.was)), h("small", null, `next to your ${gunOf(m.was).name}`)), w.ok && w.back?.length ? backLine(w.back, k.parts.length - [a, b].filter(isPart).length >= BAG_PARTS ? "It goes on the ground" : "It goes in your bag", "They go in your bag, or on the ground when it is full") : null]; if (w.ok) main = h("button.main.weld", { onclick: () => { this.tale = two && { ...two, a: { ...two.a, parts: [...two.a.parts] }, b: { ...two.b, parts: [...two.b.parts] } }; this.send(1, a, b); } }, ic("scrap", 22), h("span", null, "Weld them")); }
    else if (this.sel.length === 1) kids = this.about(a);
    else if (this.said) kids = [h("b", null, this.said), h("span", null, this.where || (this.flash === "big" ? "It is in your hands" : "Done"))];
    else kids = [h("b", null, k.parts.length || spare ? "Gun and gun, gun and junk, bell and junk" : "Nothing to weld yet"), h("span", null, k.parts.length || spare ? SLOTS_LINE : "Junk lies in chests and rooms. Leaders of hordes carry guns")];
    if (this.sel.length === 1 && (a === 4 || a === 5)) { main = h("button.main", { onclick: () => this.send(2, a, k.builds.length < 2 ? 1 : s.wi) }, h("span", null, k.builds.length < 2 ? "Take it in hand" : `Swap for ${WEAPONS[k.builds[s.wi].a].name}`)); const g = gunAt(k, a)!; side = h("button.again", { onclick: () => this.send(3, a) }, h("span", null, `Take apart, ${g.b ? 14 : 7} scrap`)); }
    else if (!this.sel.length && k.parts.length) { const room = spare < BAG_GUNS || k.builds.length < 2, less = PRESS - k.parts.length, why = less > 0 ? `Junk press: needs ${less} more junk` : room ? `Make a gun from ${PRESS} junk` : "Junk press: no room for a gun"; side = h("button.again", { disabled: less > 0 || !room, onclick: () => { this.load = k.parts.length === PRESS ? k.parts.map((_, n) => n) : []; this.said = ""; this.draw(); } }, h("span", null, why)); }
    if (this.load) { // the junk press is open
      const at = [...this.load].sort((x, y) => x - y), left = PRESS - at.length, o = at.length ? s.pressOdds(at) : null; this.works ??= new Press(); this.works.show(null); this.out.className = "bout press"; this.out.replaceChildren(this.works.el, ...(o ? [oddsList(o, 4), h("span.jp-stay", null, staySay(o))] : [h("span", null, `Pick ${PRESS} pieces of junk. What goes in changes the odds`)]));
      this.acts.replaceChildren(h("button.main", { disabled: left > 0, onclick: () => { this.went = at.map((n) => k.parts[n]); this.could = o!.guns.map((q) => q.w); this.send(4, at.reduce((m, n) => m | (1 << n), 0)); } }, h("span", null, left > 0 ? `Pick ${left} more` : "Pull the lever")), h("button.skipb", { onclick: () => { this.load = null; this.draw(); } }, h("span", null, "Back to welding"))); return;
    }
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
  leave() { this.stop?.(); this.el.remove(); }
}

const GOOD: Record<Good["kind"], string> = { find: "chest", heal: "meds", junk: "scrap", gun: "nailer", refill: "hand", toll: "power" };
/** why the trader's thing would do nothing for you now */
const NOW: Partial<Record<Good["kind"], string>> = { heal: "Your health is full", refill: "Bells and gadget are full", toll: "Your big move is ready" };
export class Table {
  el: HTMLElement; private box = h("div.cards"); private purse = h("p.cash");
  constructor(private s: Sim, private send: Send) { this.el = h("div.draft.table", { role: "dialog", "aria-label": "The trader" }, h("h2", null, "The trader"), this.purse, this.box, h("div.dr", null, h("button.skipb", { onclick: () => this.send(5) }, h("span", null, "Leave"), h("kbd", null, "Esc"), h("kbd.pb", null, "B")))); this.draw(); }
  update() { this.draw(); }
  private draw() {
    const s = this.s; this.purse.replaceChildren("You have ", h("strong", null, String(s.scrap)), " scrap from this ride");
    this.box.replaceChildren(...(s.deal ?? []).map((q, i) => { const poor = s.scrap < q.cost, idle = !q.sold && !s.wants(q.kind); return h("button.dc.f-iron", { class: q.sold ? "sold" : idle ? "poor idle" : poor ? "poor" : "", style: "animation:none", disabled: q.sold || poor || idle, onclick: () => this.send(i + 1) }, h("div.di", null, q.gun ? gunArt(q.gun, 60) : thing(GOOD[q.kind], 60, "chest")), h("div.dt", null, h("b", null, q.name), h("p", null, q.line), q.gun && !q.sold ? offered(s, q.gun) : null, h("small", null, thing("scrap", 22, "scrap"), h("span", null, q.sold ? "Sold" : idle ? NOW[q.kind] ?? "You don't need this now" : poor ? `${q.cost} scrap. You need ${q.cost - s.scrap} more` : `${q.cost} scrap`))), h("kbd", null, String(i + 1))); }));
  }
  leave() { this.el.remove(); }
}
