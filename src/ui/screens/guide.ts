/** How it works: every explanation in the game, by group, with a search. The words come from explain.ts. */
import { explain, GROUPS, WHY_KEYS, type GroupId, type Why } from "../explain";
import { whyRows } from "../tips";
import type { App } from "./app";
import { art, h, ic, screen } from "./dom";

let group: GroupId | "" = "start", chosen = "";
const word = (s: string) => s.toLowerCase().normalize("NFKD").replace(/[^a-z0-9 ]/g, "");
/** Every part of the search must be somewhere in it. Names that start with it come first. */
export function search(all: Why[], text: string): Why[] {
  const q = word(text).trim(), parts = q.split(/\s+/).filter(Boolean); if (!parts.length) return [];
  const rate = (w: Why) => { const nm = word(w.name); return nm.startsWith(q) ? 0 : nm.includes(q) ? 1 : 2; };
  return all.filter((w) => { const t = word([w.name, w.text, ...w.rows.flat(), GROUPS.find((g) => g.id === w.group)!.name].join(" ")); return parts.every((p) => t.includes(p)); }).sort((a, b) => rate(a) - rate(b));
}
/** key opens the page at that explanation. */
export function mountGuide(root: HTMLElement, app: App, key?: string): void {
  const all = WHY_KEYS.map((k) => explain(k, app)).filter((w): w is Why => !!w), at = key ? all.find((w) => w.key === key) : undefined; if (at) { group = at.group; chosen = at.key; }
  const list = h("div", { "aria-live": "polite" }), pic = (w: Why, size: number) => (w.pic ? art(w.pic, size, w.glyph) : h("span.gic", null, ic(w.glyph, 28)));
  const line = (w: Why): HTMLElement => { const on = chosen === w.key, el = h("div.gline", { class: on ? "on" : "", "data-key": w.key }, h("button.gname1", { "aria-expanded": String(on), onclick: () => { chosen = on ? "" : w.key; el.replaceWith(line(w)); } }, pic(w, 46), h("div.grow", null, h("h3", null, w.name), h("p", null, w.text)), ic(on ? "up" : "next", 18)), on && whyRows(w.rows)); return el; };
  const box = h("input.field", { id: "guidefind", type: "search", placeholder: "Search, for example bell or bronze", "aria-label": "Search the guide", autocomplete: "off", oninput: () => draw() }) as HTMLInputElement;
  const draw = () => {
    if (word(box.value).trim()) { const hit = search(all, box.value); list.replaceChildren(hit.length ? h("div.ggroup.open", null, hit.slice(0, 40).map(line)) : h("p.none.muted", null, "Nothing by that name. Try a shorter word.")); return; }
    list.replaceChildren(...GROUPS.map((g) => { const mine = all.filter((w) => w.group === g.id), on = group === g.id; return h("section.ggroup", { class: on ? "open" : "", "data-group": g.id }, h("button.ghead", { "aria-expanded": String(on), onclick: () => { group = on ? "" : g.id; draw(); if (!on) list.querySelector(`[data-group="${g.id}"]`)?.scrollIntoView?.({ block: "nearest" }); } }, pic(mine.find((w) => w.pic) ?? mine[0], 44), h("h3.grow", null, g.name), h("span.count", null, mine.length), ic("next", 20)), on && mine.map(line)); }));
  };
  screen(root, app, { title: "How it works", sub: "Tap anything to see what it does", back: "profile", tab: "home", cls: "guidescr" }, h("div.find", null, box), list); draw();
  if (at) void Promise.resolve().then(() => list.querySelector(`[data-key="${at.key}"]`)?.scrollIntoView?.({ block: "center" }));
}
