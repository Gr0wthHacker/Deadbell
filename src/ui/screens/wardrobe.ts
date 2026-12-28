/** The wardrobe: everything owned, by kind, one tap to wear or take off. Also the short racks of looks that stand beside the thing they change: coats by the Ringers, bells by the bell, paint by the tram, decor in its hall room. */
import { RINGER_IDS, RINGERS, type RingerId } from "../../core/data";
import { TITLES, hasTitle } from "../../core/events";
import { FREE, LOOK, LOOKS, owns, type Look, type LookKind } from "../../core/looks";
import { item, type Save } from "../../core/meta";
import type { App, ScreenId } from "./app";
import { art, change, h, ic, screen } from "./dom";
import { cameFrom, dressUp, faces, has, inView, isUsual, keepPlace, lookArt, mayOffer, show, usual, ware, windowOf, worn, type Came } from "./store";

const RACKS: [LookKind, string][] = [["outfit", "Outfits"], ["gun", "Gun finishes"], ["bell", "Bells"], ["tram", "Tram paint"], ["trail", "Trails"], ["plate", "Name plates"], ["title", "Titles"], ["decor", "Guild hall"]];
const titleLook = (id: string): Look => LOOK[`title:${id}`] ?? { id: `title:${id}`, kind: "title", name: TITLES[id].name, line: TITLES[id].how, tint: "#2f6a5c" };
/** Everything owned of a kind, in the order the catalog has it. Titles earned in contests and the field book hang here too. */
export const rackOf = (s: Save, kind: LookKind): Look[] => (kind === "title" ? Object.keys(TITLES).filter((id) => hasTitle(s, id)).map(titleLook) : LOOKS.filter((l) => l.kind === kind && owns(s, l.id)));
const wearing = (s: Save, l: Look, who: RingerId) => (l.kind === "title" ? s.cosmetics.title === l.id.slice(6) : worn(s, l, who));
let last = "", /** who gets the outfits that fit everyone */ who: RingerId = "mara";
export function mountWardrobe(root: HTMLElement, app: App, arg?: unknown): void {
  const a = (arg && typeof arg === "object" ? arg : {}) as Came; if (a.from) cameFrom.wardrobe = a.from; if (!root.querySelector(".s-wardrobe")) { last = ""; who = app.save.ringer; }
  const s = app.save, racks = RACKS.map(([k, name]) => ({ k, name, all: rackOf(s, k) })).filter((x) => x.all.length), every = racks.flatMap((x) => x.all), redo = () => keepPlace(root, ".mk-rack", () => mountWardrobe(root, app)), again = root.querySelector(".s-wardrobe") ? " again" : "";
  const way = (cls: string) => h(`button.${cls}`, { onclick: () => app.go("season", { from: "wardrobe" }) }, "See the season line"), top = { title: "Wardrobe", back: cameFrom.wardrobe ?? "profile", tab: "home" as ScreenId };
  if (!every.length) {
    const first = Object.entries(FREE).slice(0, 3);
    screen(root, app, { ...top, cls: "mk s-wardrobe none" }, h("section.panel.fr-screws.wd-none", null, h("div.wd-pegs", { "aria-hidden": "true" }, h("i"), h("i"), h("i"), h("i")), h("h2", null, "Empty pegs, for now"), h("p", null, "The first looks are free. They wait on the season line, and rides take you along it."),
      h("div.mk-shelf.n3", null, first.map(([n, id]) => ware(LOOK[id], { own: s.name, tag: `Step ${n}`, say: `${LOOK[id].name}, step ${n}`, press: () => app.go("season", { from: "wardrobe", look: { row: "free", n: Number(n) } }) }))), way("main")));
    return;
  }
  const now = every.find((l) => l.id === last) ?? every.find((l) => l.kind === "outfit" && (l.ringer ?? who) === who && wearing(s, l, who)) ?? every[0], on = every.filter((l) => wearing(s, l, who)).length, lords = every.some((l) => l.kind === "outfit" && !l.ringer);
  const press = async (l: Look) => { last = l.id; if (l.ringer) who = l.ringer; await dressUp(root, app, l, redo, who); };
  screen(root, app, { ...top, sub: `${every.length} ${every.length === 1 ? "look" : "looks"}, ${on} in use`, cls: `see mk s-wardrobe${again}`, extra: mayOffer(root, app) && h("button.iconbtn", { "aria-label": "Store", onclick: () => app.go("store", { from: "wardrobe" }) }, ic("store", 24)) },
    windowOf(app, now, !lords && now.kind !== "title" && now.kind !== "plate" && h("p.wd-name", null, h("b", null, now.name), now.kind === "outfit" ? `, ${RINGERS[now.ringer ?? who].name}` : ""), lords && faces(RINGER_IDS.filter((r) => s.ringersOwned.includes(r)), who, (r) => { who = r; const l = every.find((q) => q.id === last); if (l?.ringer) last = ""; redo(); })),
    h("div.mk-rack", { "data-solid": true }, racks.map((x) => h("section.wd-rack", { "aria-label": x.name }, h("h2", null, x.name), h("div.mk-shelf.n4", null, x.all.map((l) => { const y = wearing(s, l, who), up = l.kind === "decor"; return ware(l, { own: s.name, name: l.ringer && !l.dye ? `${RINGERS[l.ringer].name}, ${l.name.toLowerCase()}` : l.name, on: y, tag: y ? (up ? "Up now" : "Worn") : up ? "Put up" : "Wear", say: `${y ? (up ? "Take down" : "Take off") : up ? "Put up" : "Wear"} ${l.name}`, press: () => void press(l) }); })))),
      h("div.wd-more", null, way("side"))));
  inView(root); show(root, app, now, who);
}

// ------------------------------------------------------------------ looks beside the thing they change
/** A short rack for one kind: the usual one, what is owned, and what the store has. Owned ones go on with a tap, the others open in the store. Null before the first ride and on the way home. */
export function lookRack(root: HTMLElement, app: App, kind: "outfit" | "bell" | "tram", from: ScreenId, redo: () => void, ringer: RingerId = app.save.ringer): HTMLElement | null {
  if (!mayOffer(root, app)) return null; const s = app.save, all = LOOKS.filter((l) => l.kind === kind && (kind !== "outfit" || (l.ringer ?? ringer) === ringer) && ((l.cents && !l.tier) || owns(s, l.id))), cur = all.find((l) => worn(s, l, ringer));
  const plain = kind === "outfit" ? usual(ringer) : null, name = { outfit: "Coat", bell: "How your bell looks", tram: "Tram paint" }[kind], off = () => { if (cur) void change(root, app, "", redo, "look", cur.id, 0); };
  const cell = (l: Look) => { const mine = has(s, l), on = mine && worn(s, l, ringer); return h("button.lr-item", { class: on ? "on" : mine ? "" : "far", "aria-pressed": mine ? String(on) : undefined, "aria-label": mine ? `${on ? "Worn" : "Wear"}: ${l.name}` : `${l.name}, see it in the store`, onclick: () => (mine ? void dressUp(root, app, l, redo, ringer) : app.go("store", { look: l.id, from })) }, lookArt(l), on && h("span.tickb", null, ic("check", 14)), h("span", null, isUsual(l) ? "Usual" : l.name)); };
  return h("section.panel.fr-dark.lr", { "aria-label": name, "data-solid": true }, h("div.sethead", null, h("h3", null, name), h("button.text", { onclick: () => app.go("wardrobe", { from }) }, "Wardrobe")),
    h("div.lr-row", null, plain ? cell(plain) : h("button.lr-item", { class: cur ? "" : "on", "aria-pressed": String(!cur), "aria-label": `${cur ? "Use" : "In use"}: the usual one`, onclick: off }, h("span.lk.lk-plain", { "aria-hidden": "true" }, kind === "bell" ? art(item(s, "bell")?.kind || "hand", 64, "bell") : art("tab_ride", 64, "tram")), !cur && h("span.tickb", null, ic("check", 14)), h("span", null, "Usual")), all.map(cell)));
}
/** The decor for one hall room, inside that room. */
export function roomLook(root: HTMLElement, app: App, room: string, redo: () => void): HTMLElement | null {
  const l = LOOKS.find((x) => x.kind === "decor" && x.room === room); if (!l || !mayOffer(root, app)) return null; const s = app.save, mine = owns(s, l.id), on = mine && worn(s, l);
  return h("div.lr-room", null, lookArt(l), h("div.grow", null, h("h3", null, l.name), h("p.small", null, l.line)), mine ? h("button.side", { "aria-label": `${on ? "Take down" : "Put up"} ${l.name}`, onclick: () => void dressUp(root, app, l, redo) }, on ? "Take down" : "Put up") : h("button.side", { "aria-label": `See ${l.name} in the store`, onclick: () => app.go("store", { look: l.id, from: "guild" }) }, "See it"));
}
