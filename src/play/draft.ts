/** Three cards to pick from: paper tickets with an enamel header in the family's color. */
import { BELLS, GADGETS, WEAPONS } from "../core/data";
import { FAMILIES, FIND_BY_ID, familyCount } from "../core/finds";
import type { Sim } from "../core/sim";
import { h, ic } from "../ui/screens/dom";
import { findArt, thing } from "./art";
import { plain } from "../core/parts";
import { offered } from "./bench";

/** the numbers in a line stand out */
export const numbers = (t: string): (Node | string)[] => t.split(/((?:\d+(?:\.\d+)?%?)|\b(?:one|two|twice|three times|half)\b)/i).map((q, i) => (i % 2 ? h("strong", null, q) : q)).filter((q) => q !== "");
export const gems = (have: number, add = 0) => h("span.gems", { role: "img", "aria-label": `${Math.min(3, have + add)} of 3` }, [0, 1, 2].map((i) => h("i", { class: i < have ? "y" : i < have + add ? "y new" : "" })));
export class Draft {
  el: HTMLElement; private at = performance.now(); private picked = false;
  constructor(s: Sim, private send: (n: number) => void) {
    const o = s.draft!; this.el = h("div.draft", { role: "dialog", "aria-label": "Pick a find" },
      h("h2", null, "Pick one"), h("div.cards", null, o.map((q, i) => this.card(s, q, i))),
      h("div.dr", null, h("button.skipb", { onclick: () => this.pick(5) }, ic("health", 22), h("span", null, "Skip, heal ", h("strong", null, "12"))), s.rerolls > 0 && h("button.again", { onclick: () => this.pick(4) }, ic("replay", 22), h("span", null, "New cards"), h("b.left", { "aria-label": `${s.rerolls} left` }, String(s.rerolls)))));
  }
  private pick(n: number, el?: HTMLElement) { if (this.picked || performance.now() - this.at < 320) return; this.picked = true; el?.classList.add("chosen"); this.el.classList.add("done"); this.send(n); }
  private card(s: Sim, o: { kind: string; id: string }, i: number): HTMLElement {
    let el: HTMLElement; const go = () => this.pick(i + 1, el), at = `--i:${i}`, k = h("kbd", null, String(i + 1));
    if (o.kind !== "find") {
      const w = o.kind === "weapon" ? WEAPONS[o.id as keyof typeof WEAPONS] : null, b = w ?? BELLS[o.id as keyof typeof BELLS] ?? GADGETS[o.id as keyof typeof GADGETS], was = w ? s.weapon.name : "";
      return (el = h("button.dc", { class: "f-iron", style: at, onclick: go }, h("div.di", null, thing(o.id, 64, o.id)), h("div.dt", null, h("div.dh", null, h("em", null, w ? "Weapon" : o.kind === "bell" ? "Bell" : "Gadget"), h("mark", null, "New")), h("b", null, b?.name ?? o.id), h("p", null, b?.line ?? ""), w ? offered(s, plain(w.id)) : null, h("small", null, was ? (s.kit.builds.length < 2 ? "Goes in your free hand" : s.kit.guns.length < 2 ? "Goes in your bag" : `Takes the place of your ${was}`) : "Replaces the one you carry")), k));
    }
    const f = FIND_BY_ID[o.id], F = FAMILIES[f.fam], c = familyCount(s.finds, f.fam), have = s.finds.filter((q) => q === f.id).length, full = c === 2;
    return (el = h("button.dc", { class: `f-${f.fam}${full ? " set" : ""}`, style: at, onclick: go }, h("div.di", null, findArt(f.id, f.fam, 64)), h("div.dt", null, h("div.dh", null, h("em", null, F.name), h("mark", { class: have ? "up" : "" }, have ? `Level ${have + 1}` : "New")), h("b", null, f.name), h("p", null, numbers(f.line)),
      h("small", null, gems(Math.min(3, c), c < 3 ? 1 : 0), h("span", null, c >= 3 ? `${F.chime} is ringing` : full ? `Rings ${F.chime}` : `${2 - c} more for ${F.chime}`)), full && h("small.ch", null, F.chimeLine)), k));
  }
  /** lets the chosen card fly before the street comes back */
  leave(now = false) { this.el.className = "drafted"; if (now) this.el.remove(); else setTimeout(() => this.el.remove(), 300); }
}
