/** The store: looks, and two people. A shop window with the 3D set in it, a counter with the chosen thing, and shelves under an awning. Every look has a price in scrap, open to everyone, and one in money, which waits for app.shop. */
import { RINGERS, RINGER_IDS, SOLD_RINGERS, type RingerId } from "../../core/data";
import { levelCap, levelCost, SLOT_IDS } from "../../core/gear";
import { EARN, LOOK, LORDS, onShelf, owns, PACK, scrapFor, SEASON_ID, seasonOf, SEASON_NAME, SHELVES, STEPS, stepAt, usd, whyNot, whyNotScrap, wornNow, type Look, type LookKind } from "../../core/looks";
import { item, type Save } from "../../core/meta";
import { canTry, wayTo } from "../../core/ringers";
import { ridePay } from "../../core/shop";
import { stepOf } from "../explain";
import { pic } from "../pics";
import { mark } from "../tips";
import type { App, ScreenId } from "./app";
import { art, bar, beat, change, h, ic, n, screen, still } from "./dom";

// ------------------------------------------------------------------ pieces the store, the season line and the wardrobe share
/** Said once on a screen that shows a price while there is no shop. */
export const NOTICE = "Opens with the store version. You can try everything on now";
export const notice = (app: App): HTMLElement | null => (app.shop ? null : h("p.mk-note", { "data-solid": true }, NOTICE));
/** True on a screen opened from the results of a ride. Nothing there leads to the store. */
export const quiet = (root: HTMLElement): boolean => !!root.closest(".over1,.ride-haul");
/** Whether a way into the store may stand on this screen: never before the first ride, never on the way home. */
export const mayOffer = (root: HTMLElement, app: App): boolean => app.save.stats.runs > 0 && !quiet(root);
/** Where Back leads. The same screen drawn again keeps it. */
export const cameFrom: Partial<Record<ScreenId, ScreenId>> = {};
export interface Came { from?: ScreenId }

const GLYPH: Record<LookKind, string> = { outfit: "coat", gun: "nailer", bell: "hand", tram: "tram", trail: "boots", plate: "contract", decor: "armory", title: "star", pack: "star", season: "tram" };
/** The name of a name plate or a player on the plate, as a band. Without a plate it is the plain text. */
export function plated(plate: string, text: string): HTMLElement { return h("span", { class: LOOK[plate]?.kind === "plate" ? `np np-${plate.slice(6)}` : "np0" }, plate === "plate_neon" && text.length > 2 ? [text.slice(0, 1), h("i.flick", null, text.slice(1, 2)), text.slice(2)] : text); }
/** Your own name on the plate you wear. */
export const myName = (app: App, text = app.save.name): HTMLElement => plated(app.save.cosmetics.plate ?? "", text);
/** What a look looks like, standing on its own color. Plates and titles are drawn here, the rest are pictures with an icon in reserve. */
export function lookArt(l: Look, name = "Ringer"): HTMLElement {
  const box = (cls: string, ...kids: Parameters<typeof h>[2][]) => h("span.lk", { class: cls, style: `--tint:${l.tint}`, "aria-hidden": "true" }, kids), short = name.split(" ")[0].slice(0, 8);
  if (l.kind === "plate") return box("lk-plate", plated(l.id, short)); if (l.kind === "title") return box("lk-title", h("span.lk-rib", null, l.name));
  if (l.kind === "pack") return box("lk-pack", PACK.slice(0, 4).map((x) => shot(`ringer_${x}`, "person"))); if (l.kind === "season") return box("", shot("tram_market", "tram"));
  return box(`lk-${l.kind}`, shot(l.kind === "outfit" ? `ringer_${l.id}` : l.id, l.kind === "decor" ? l.room ?? "armory" : GLYPH[l.kind]));
}
/** A picture that may not be painted yet. */
function shot(name: string, glyph: string): HTMLElement { const p = pic(name, 96); p.onerror = () => p.replaceWith(h("span.lk-none", null, ic(glyph, 44))); return p; }
/** The coat everyone starts with, as the first thing on the shelf. */
export const usual = (r: RingerId): Look => ({ id: r, kind: "outfit", ringer: r, name: "Usual coat", line: `What ${RINGERS[r].name} always wore`, tint: "#8a7a52" });
export const isUsual = (l: Look) => l.kind === "outfit" && l.id === l.ringer;
export const has = (s: Save, l: Look) => isUsual(l) || owns(s, l.id);
/** who: the Ringer in question, for an outfit that fits everyone */
export const worn = (s: Save, l: Look, who: RingerId = s.ringer) => (isUsual(l) ? !s.cosmetics.outfit[l.ringer!] : l.kind === "outfit" ? s.cosmetics.outfit[l.ringer ?? who] === l.id : wornNow(s, l));
/** Puts a look on or takes it off. The usual coat goes on by taking the other one off. */
export function dressUp(root: HTMLElement, app: App, l: Look, redo: () => void, who: RingerId = app.save.ringer): Promise<boolean> {
  const s = app.save, on = !worn(s, l, who), was = isUsual(l) ? s.cosmetics.outfit[l.ringer!] : ""; if (isUsual(l) && !was) return Promise.resolve(false);
  const done = isUsual(l) ? change(root, app, "", redo, "look", was!, 0) : l.kind === "title" ? change(root, app, "", redo, "title", on ? l.id.slice(6) : "") : change(root, app, "", redo, "look", l.kind === "outfit" && !l.ringer ? `${l.id}@${who}` : l.id, on ? 1 : 0);
  return done.then((ok) => { if (ok) { app.sound?.("uiconfirm"); app.stage?.play("equip", l.ringer ?? who); } return ok; });
}
/** Shows a look in the 3D set, in the open part of the screen. */
export function show(root: HTMLElement, app: App, l: Look, who?: RingerId): void {
  const b = root.querySelector(".mk-window")?.getBoundingClientRect(), r = l.ringer ?? who, low = root.querySelector(".mk-faces") ? 68 : 8, W = globalThis.innerWidth || 0, H = globalThis.innerHeight || 0, open = !!b && b.height > 120 && b.width > 200, side = !open && W > H ? root.querySelector(".scr")?.getBoundingClientRect() : undefined; // on wide windows the set stands beside the panel
  app.stage?.view("fitting", { ...(isUsual(l) ? {} : { look: l.id }), ...(r ? { ringer: r } : {}), ...(open ? { area: [(b!.left + b!.width * 0.04) / W, (b!.top + 30) / H, (b!.right - b!.width * 0.04) / W, (b!.bottom - low) / H] as [number, number, number, number] } : side && side.width > 0 && side.right < W * 0.8 ? { area: [side.right / W + 0.02, 0.05, 0.98, 0.96] as [number, number, number, number] } : {}) });
}
/** One thing on a shelf: it stands on the board, its paper tag hangs from it. */
export function ware(l: Look, o: { name?: string; tag: string; /** what it costs, when it can be bought */ cost?: { scrap: number; cash: string } | null; picked?: boolean; on?: boolean; say: string; press: () => void; own?: string; /** no Lord tag, where the shelf says it */ bare?: boolean }): HTMLElement {
  return h("button.mk-item", { class: `${o.picked ? "sel" : ""} ${o.on ? "on" : ""} ${l.tier ?? ""}`, style: l.tier ? `--tint:${l.tint}` : undefined, "aria-pressed": String(!!(o.picked ?? o.on)), "aria-label": o.say, onclick: o.press }, lookArt(l, o.own), l.tier && !o.bare && h("span.mk-lord", null, "Lord"), o.on && h("span.tickb", null, ic("check", 14)), h("span.mk-tag", null, h("b", null, o.name ?? l.name), o.cost ? [h("span.mk-cost", null, art("scrap", 20, "scrap"), n(o.cost.scrap)), h("i", null, o.cost.cash)] : h("span", null, o.tag)));
}
/** The 3D set shows through here. Without one the picture stands in its place. */
export const windowOf = (app: App, l: Look, ...kids: Parameters<typeof h>[2][]): HTMLElement => h("div.mk-window", { class: app.stage ? "" : "flat" }, h("div.mk-lights", { "aria-hidden": "true" }), h("div.air", { "aria-hidden": "true" }, !app.stage && lookArt(l, app.save.name)), app.stage && (l.kind === "plate" || l.kind === "title") && h("div.mk-band", { "aria-hidden": "true" }, plated(l.kind === "plate" ? l.id : app.save.cosmetics.plate ?? "", app.save.name), l.kind === "title" && h("span", null, l.name)), kids);
/** Everyone who could wear it, in one row that slides. */
export const faces = (list: readonly RingerId[], now: RingerId, pick: (r: RingerId) => void): HTMLElement => h("div.mk-faces", { role: "group", "aria-label": "Ringer" }, list.map((x) => h("button.plate", { class: x === now ? "t3 picked" : "t0", "aria-pressed": String(x === now), "aria-label": RINGERS[x].name, onclick: () => pick(x) }, art(`face_${x}`, 52, "person"))));
/** Slides the rows that are wider than the screen so that the chosen one is in the middle. */
export function inView(root: HTMLElement): void { for (const c of [".mk-tabs", ".mk-faces"]) { const e = root.querySelector<HTMLElement>(c), x = e?.querySelector<HTMLElement>(".sel,.picked"); if (e && x) e.scrollLeft = x.offsetLeft - (e.clientWidth - x.offsetWidth) / 2; } }
/** Draws a screen again with its inner list where it was. */
export function keepPlace(root: HTMLElement, list: string, draw: () => void): void { const y = root.querySelector(list)?.scrollTop ?? 0; draw(); const q = root.querySelector(list); if (q && y) q.scrollTop = y; }

let paying = false;
/** The one button for a price, with why it can't be pressed standing beside it. */
export function till(root: HTMLElement, app: App, l: Look, redo: () => void): HTMLElement {
  const shop = app.shop, cost = shop?.price(l.id) ?? usd(l.cents ?? 0), why = shop ? whyNot(app.save, l.id, app.now()) : "Not on sale yet";
  const buy = async () => { if (!app.shop || paying) return; paying = true; const here = still(root); let no = ""; try { no = await app.shop.buy(l.id); } catch (e) { no = (e as Error).message; } finally { paying = false; } app.toast(no || `${l.name} is yours`); if (!no) app.persist(); if (here()) redo(); };
  return h("div.mk-till", null, h("button.side.mk-price", { disabled: !shop || !!why, "aria-label": why ? `${l.name}, ${cost}. ${why}` : `Buy ${l.name} for ${cost}`, onclick: () => void buy() }, cost), why && h("p.small", null, why));
}
/** Wear or take off, for something owned. */
export const wearButton = (root: HTMLElement, app: App, l: Look, redo: () => void, who: RingerId = app.save.ringer, big = false): HTMLElement => {
  const on = worn(app.save, l, who); if (on && isUsual(l)) return h("p.owned", null, ic("check", 20), "Worn");
  return h(big && !on ? "button.main" : "button.side", { class: on ? "" : "chosen", "aria-label": `${on ? "Take off" : "Wear"} ${l.name}`, onclick: () => void dressUp(root, app, l, redo, who) }, l.kind === "decor" ? (on ? "Take down" : "Put up") : on ? "Take off" : "Wear");
};

// ------------------------------------------------------------------ paying with scrap
/** the look being asked about, and the one that was just bought */
let asking = "", fresh = "";
const cash = (app: App, l: Look) => app.shop?.price(l.id) ?? usd(l.cents ?? 0);
/** How far this scrap would go on worn gear, lowest level first. */
export function levelsFor(app: App, scrap: number): number {
  const lv = SLOT_IDS.flatMap((x) => { const i = item(app.save, x); return i ? [{ lv: i.lv, cap: levelCap(i.tier) }] : []; }); let k = 0;
  for (;;) { const q = lv.filter((x) => x.lv < x.cap).sort((a, b) => a.lv - b.lv)[0]; if (!q || (scrap -= levelCost(q.lv, app.hall.discount)) < 0) return k; q.lv++; k++; }
}
/** "2,140 more scrap, about 6 rides" */
export function shortOf(s: Save, l: Look): string { const k = scrapFor(l) - s.scrap, r = Math.max(1, Math.ceil(k / ridePay(s.lineOpen))); return k > 0 ? `${n(k)} more scrap, about ${r} ${r === 1 ? "ride" : "rides"}` : ""; }
/** Both prices. Scrap is the button, and money stands beside it. */
function prices(root: HTMLElement, app: App, l: Look, redo: () => void): HTMLElement {
  const k = scrapFor(l), why = whyNotScrap(app.save, l.id);
  return h("div.mk-till", null, h("button.main.mk-scrap", { disabled: !!why, "aria-label": why ? `${l.name}, ${n(k)} scrap. ${why}` : `Buy ${l.name} for ${n(k)} scrap`, onclick: () => { asking = l.id; redo(); root.querySelector<HTMLElement>(".mk-ask .acts button:last-child")?.focus?.({ preventScroll: true }); } }, art("scrap", 30, "scrap"), n(k)),
    app.shop ? till(root, app, l, redo) : h("p.mk-later", null, h("b", null, cash(app, l)), " opens with the store version"));
}
/** Asked once before scrap is spent. The way back is ready under the finger. */
function ask(root: HTMLElement, app: App, l: Look, redo: () => void): HTMLElement {
  const k = scrapFor(l), lv = levelsFor(app, k), text = `Spend ${n(k)} scrap on ${l.name}?`;
  const go = async () => { asking = ""; if (!(await change(root, app, "", () => {}, "buyLook", l.id))) return redo(); fresh = l.id; app.toast(`${l.name} is yours`); app.stage?.play("cheer"); redo(); app.sound?.("buy"); beat(app, root.querySelector(".mk-counter"), "upgrade"); root.querySelector<HTMLElement>(".mk-counter .main")?.focus?.({ preventScroll: true }); };
  return h("section.fr-ticket.mk-counter.mk-ask.sure", { role: "alertdialog", "aria-label": text, class: l.tier ?? "", style: `--tint:${l.tint}` }, h("h2", null, text), h("p", null, `You have ${n(app.save.scrap)}.${lv > 1 ? ` The same scrap is ${lv} levels for your gear.` : ""}`),
    h("div.acts", null, h("button.main", { onclick: () => void go() }, "Spend it"), h("button.side", { onclick: () => { asking = ""; redo(); root.querySelector<HTMLElement>(".mk-scrap")?.focus?.({ preventScroll: true }); } }, "Not now")));
}
/** How a set that is not sold is won, and how far along that is. */
function earning(s: Save, l: Look): HTMLElement { const e = EARN[l.earn!], at = e.at?.(s); return h("div.mk-earn", null, h("b", null, e.text), at && at[1] > 0 && [bar(at[0] / at[1], "b", `${n(at[0])} of ${n(at[1])}`), h("span", null, `${n(at[0])} of ${n(at[1])}`)]); }

// ------------------------------------------------------------------ the store
type Tab = "lord" | "outfit" | "gun" | "bell" | "tram" | "decor" | "people" | "season";
const shelfName = (id: string) => SHELVES.find((x) => x.id === id)!.name;
const TABS: [Tab, string, string, string][] = [["lord", "Lords", "ringer_lord_ember", "star"], ["outfit", shelfName("outfit"), "coat", "coat"], ["gun", shelfName("gun"), "nailer", "nailer"], ["bell", shelfName("bell"), "hand", "hand"], ["tram", shelfName("tram"), "tram_night", "tram"], ["decor", shelfName("decor"), "guildhall", "guild"], ["people", "People", "face_vesper", "person"], ["season", "Season line", "tab_ride", "tram"]];
/** What the season line's own shelf shows: its coats, a bell and a tram. */
const BEST = ["mara_lantern", "wren_patch", "ash_eater", "tram_opera", "bell_skull", "trail_petal"], PIECE: Partial<Record<LookKind, string>> = { outfit: "Outfit", gun: "Guns", bell: "Bell", tram: "Tram" };
/** The four pieces of a Lord set, outfit first. */
const setOf = (id: string): Look[] => ["lord", "gun", "bell", "tram"].map((k) => LOOK[`${k}_${id}`]);
let tab: Tab = "lord", who: RingerId | "" = "", picked: Partial<Record<Tab, string>> = {}, page: "" | "pack" = "", packPick = "", /** the screen that opened the pack page, when it was not the store */ packFrom: ScreenId | "" = "";
export interface StoreArg extends Came { look?: string; shelf?: Tab }
/** Opens at a look, a shelf or the supporter pack. */
function aim(app: App, a: StoreArg): void {
  page = ""; packPick = ""; asking = fresh = ""; if (a.shelf) tab = a.shelf; else if (!a.look) { tab = "lord"; picked = {}; }
  who = app.save.ringer; const l = a.look ? LOOK[a.look] : undefined; if (!l) return;
  if (l.kind === "pack") { page = "pack"; packFrom = a.from ?? ""; return; } if (l.kind === "season") { tab = "season"; return; }
  const t = SHELVES.find((x) => (l.cents || l.earn) && x.kinds.includes(l.kind))?.id as Tab | undefined; tab = l.tier && l.kind === "outfit" ? "lord" : t ?? "season"; if (l.ringer) who = l.ringer; picked[tab] = l.id;
}
export function mountStore(root: HTMLElement, app: App, arg?: unknown): void {
  const a = (arg && typeof arg === "object" ? arg : {}) as StoreArg; if (a.from) cameFrom.store = a.from; aim(app, a); if (page === "pack") return mountPack(root, app); draw(root, app);
  const rack = root.querySelector<HTMLElement>(".mk-rack"), at = a.look ? rack?.querySelector<HTMLElement>(".mk-item.sel") : null, on = at?.closest<HTMLElement>(".mk-set") ?? at; if (rack && on) rack.scrollTop = Math.max(0, on.offsetTop - rack.offsetTop - 12);
}
/** The two who are sold: who they are, and the way to their one free ride. */
function folk(app: App, id: RingerId): HTMLElement {
  const r = RINGERS[id], s = app.save, own = s.ringersOwned.includes(id), free = canTry(s, id);
  return h("section.fr-ticket.mk-counter", { "aria-live": "polite", "aria-label": r.name }, h("div.grow", null, h("h2.withq", null, r.name, mark(`ringer:${id}`)), h("p", null, r.line), h("p.small.muted", null, own ? "Lives at your depot" : "Not stronger than anyone else")),
    h("div.mk-till", null, h("button.main", { "aria-label": free ? `Try ${r.name} for one ride` : `Meet ${r.name}`, onclick: () => app.go("ringers", id) }, free ? "Free ride" : "Meet"), !own && h("p.mk-later", null, h("b", null, app.shop?.price(id) ?? usd(wayTo(s, id).cents!)), app.shop ? "" : " Not on sale yet")));
}
function draw(root: HTMLElement, app: App): void {
  const s = app.save, r = who || s.ringer, redo = () => keepPlace(root, ".mk-rack", () => draw(root, app)), again = root.querySelector(".s-store") ? " again" : "", lords = tab === "lord", dress = tab === "outfit" || lords;
  const shelf: Look[] = tab === "season" ? BEST.map((x) => LOOK[x]) : lords ? LORDS.flatMap(setOf) : tab === "outfit" ? [usual(r), ...onShelf("outfit").filter((l) => !l.ringer || l.ringer === r)] : tab === "people" ? [] : onShelf(tab);
  const on = (l: Look) => has(s, l) && worn(s, l, r), first = tab === "season" ? LOOK[SEASON_ID] : shelf.find((l) => (!dress || l.kind === "outfit") && on(l)) ?? shelf[0] ?? usual(r), now = shelf.find((l) => l.id === picked[tab]) ?? first, man = SOLD_RINGERS.find((x) => x === picked.people) ?? SOLD_RINGERS[0];
  const choose = (id: string) => { picked[tab] = id; asking = fresh = ""; redo(); }, turn = (t: Tab) => { tab = t; asking = fresh = ""; draw(root, app); }, seen = tab === "people" ? usual(man) : now.kind === "season" ? LOOK.mara_lantern : now;
  const cost = (l: Look) => (!has(s, l) && scrapFor(l) ? { scrap: scrapFor(l), cash: cash(app, l) } : null), tag = (l: Look) => (tab === "season" ? `Step ${stepOf(l.id)!.n}` : on(l) ? (l.kind === "decor" ? "Up now" : "Worn") : has(s, l) ? "Yours" : l.earn ? "Earned" : `${n(scrapFor(l))} scrap or ${cash(app, l)}`);
  const line = now.kind === "season" ? "30 looks to ride for, and 12 free ones beside them" : now.line, step = stepOf(now.id), short = !has(s, now) && scrapFor(now) ? shortOf(s, now) : "", joins = now.kind === "outfit" && !s.ringersOwned.includes(now.ringer ?? r) ? `${RINGERS[now.ringer ?? r].name}: ${wayTo(s, now.ringer ?? r).text.toLowerCase()}` : now.kind === "decor" && !app.guild ? "Needs a guild hall to hang in" : "";
  const act = now.kind === "season" ? (owns(s, SEASON_ID) ? h("p.owned", null, ic("check", 20), "Yours") : till(root, app, now, redo)) : has(s, now) ? h("div.mk-till", null, wearButton(root, app, now, redo, r, fresh === now.id)) : tab === "season" ? h("button.side", { onclick: () => app.go("season", { from: "store", step: step!.n }) }, `See step ${step!.n}`) : now.earn ? earning(s, now) : prices(root, app, now, redo);
  const q = seasonOf(s), put = (l: Look) => ware(l, { own: s.name, name: lords ? PIECE[l.kind] : l.set && LOOK[`lord_${l.set}`].name, bare: lords, tag: tag(l), cost: tab === "season" ? null : cost(l), picked: l.id === now.id, on: on(l), say: `${l.name}, ${tag(l)}`, press: () => choose(l.id) });
  screen(root, app, { title: "Store", sub: "Looks and people. Never Power", back: cameFrom.store ?? "home", tab: "home", cls: `see mk s-store${again}`, extra: h("button.iconbtn", { "aria-label": "Wardrobe", onclick: () => app.go("wardrobe", { from: "store" }) }, ic("coat", 24)) },
    tab === "season" && notice(app),
    windowOf(app, seen, h("span.mk-purse", { role: "img", "aria-label": `You have ${n(s.scrap)} scrap` }, art("scrap", 28, "scrap"), h("b", null, s.scrap >= 1e6 ? `${(s.scrap / 1e6).toFixed(1)}M` : n(s.scrap))), dress && faces(RINGER_IDS, r, (x) => { who = x; if (!lords) delete picked.outfit; asking = fresh = ""; redo(); })),
    tab === "people" ? folk(app, man) : asking === now.id && !has(s, now) ? ask(root, app, now, redo) : h("section.fr-ticket.mk-counter", { "aria-live": "polite", "aria-label": now.name, class: `${now.tier ?? ""}${fresh === now.id ? " got" : ""}`, style: `--tint:${now.tint}` }, h("div.grow", null, now.tier && h("span.mk-lord", null, "Lord"), h("h2.withq", null, now.kind === "season" ? SEASON_NAME : now.name, mark(now.kind === "season" ? "word:season" : isUsual(now) ? "word:outfit" : `look:${now.id}`)), short ? h("p.mk-short", null, short) : h("p", null, fresh === now.id ? "Yours for good" : line), joins && h("p.small.muted", null, joins)), act),
    h("div.mk-tabs", { role: "tablist", "aria-label": "Shelves" }, TABS.map(([id, name, p, g]) => h("button", { role: "tab", "aria-selected": String(tab === id), class: tab === id ? "sel" : "", onclick: () => turn(id) }, h("span.mk-tpic", null, art(p, 38, g)), h("span", null, name)))),
    h("div.mk-rack", { "data-solid": true },
      tab === "season" && h("button.mk-way", { onclick: () => app.go("season", { from: "store" }) }, h("span.mk-stops", { "aria-hidden": "true" }, Array.from({ length: 6 }, (_, i) => h("i", { class: i < Math.ceil((stepAt(q.p) / STEPS) * 6) ? "y" : "" }))), h("b.grow", null, `See all ${STEPS} steps`), ic("next", 20)),
      lords ? LORDS.map((id) => { const set = setOf(id), l = set[0], own = set.filter((x) => owns(s, x.id)).length; return h("section.mk-set", { "aria-label": l.name, style: `--tint:${l.tint}` }, h("div.mk-sethead", null, h("h3", { "data-hint": "word:lords" }, l.name), h("span.mk-setsay", null, own ? `${own} of 4 yours` : l.earn ? EARN[l.earn].text : "")), h("div.mk-shelf.n4", null, set.map(put))); })
        : tab === "people" ? h("div.mk-shelf.n2", null, SOLD_RINGERS.map((id) => { const pay = app.shop?.price(id) ?? usd(wayTo(s, id).cents!), own = s.ringersOwned.includes(id); return ware({ ...usual(id), tint: id === "vesper" ? "#7a3f8a" : "#3f7f8a" }, { name: RINGERS[id].name, tag: own ? "Yours" : pay, picked: id === man, say: `${RINGERS[id].name}, ${own ? "yours" : pay}`, press: () => choose(id) }); }))
          : h("div.mk-shelf", { class: `n${shelf.length}` }, shelf.map(put)),
      packCard(app, "store")));
  inView(root);
  show(root, app, seen, tab === "people" ? man : dress || seen.kind === "gun" ? r : undefined);
}

// ------------------------------------------------------------------ the supporter pack
/** The one card for the supporter pack. Null once it is owned. */
export function packCard(app: App, from: ScreenId): HTMLElement | null {
  const l = LOOK.supporter, own = owns(app.save, l.id); if (own && from !== "store") return null;
  return h("button.fr-ticket-gold.mk-pack", { "aria-label": `${l.name}. See what is in it`, onclick: () => app.go("store", from === "store" ? { look: l.id } : { look: l.id, from }) }, lookArt(l), h("div.grow", null, h("h3", null, l.name), h("p", null, own ? "Yours. The soundtrack plays in here" : "Four outfits, a title, a gold name plate and the soundtrack")), ic("next", 22));
}
/** The game's own music, by the file each one is in. */
export const TRACKS: [string, string][] = [["mus_title", "Depot at night"], ["mus_draft", "Between stops"], ["mus_zone_drone", "Empty street"], ["mus_zone_pulse", "Something moved"], ["mus_zone_perc", "They heard you"], ["mus_zone_full", "The whole street"], ["mus_boss", "End of the line"], ["mus_victory", "Everyone home"], ["mus_defeat", "Lights out"]];
let playing = "";
function player(app: App, redo: () => void): HTMLElement {
  const can = owns(app.save, "supporter") && !!app.music, set = (t: string) => { playing = playing === t ? "" : t; app.music!(playing || null); redo(); };
  return h("section.mk-music", { "aria-label": "Soundtrack" }, h("div.mk-reel", { "aria-hidden": "true" }, h("i", { class: playing && can ? "go" : "" }), h("i", { class: playing && can ? "go" : "" })), h("h2", null, "Soundtrack"), !can && h("p.small.muted", null, "Plays here once you have the pack"),
    h("ol", null, TRACKS.map(([t, name], i) => { const on = can && playing === t, words = [h("span.mk-no", null, i + 1), h("b.grow", null, name)]; return h("li", { class: on ? "on" : "" }, can ? h("button", { "aria-pressed": String(on), "aria-label": `${on ? "Stop" : "Play"} ${name}`, onclick: () => set(t) }, words, h("span.mk-play", { class: on ? "stop" : "", "aria-hidden": "true" })) : words); })));
}
function mountPack(root: HTMLElement, app: App): void {
  const s = app.save, l = LOOK.supporter, own = owns(s, l.id), redo = () => keepPlace(root, ".mk-rack", () => mountPack(root, app)), now = packPick ? LOOK[packPick] : l, again = root.querySelector(".s-pack") ? " again" : "", close = () => { page = ""; if (packFrom) app.go(packFrom); else draw(root, app); };
  const row = (x: Look) => h("div.mk-line", { class: packPick === x.id ? "sel" : "" }, h("button.mk-see", { "aria-pressed": String(packPick === x.id), "aria-label": `See ${x.name}`, onclick: () => { packPick = packPick === x.id ? "" : x.id; redo(); } }, lookArt(x, s.name), h("span.grow", null, h("b", null, x.ringer ? `${RINGERS[x.ringer].name}, ${x.name.toLowerCase()}` : x.name), h("span", null, x.kind === "title" ? "A title under your name" : x.line), h("span.mk-alone", null, x.cents ? `${app.shop?.price(x.id) ?? usd(x.cents)} or ${n(scrapFor(x))} scrap on its own` : "Only in this pack"))), own && wearButton(root, app, x, redo));
  screen(root, app, { title: l.name, sub: "Bought once, kept for good", tab: "home", cls: `see mk s-pack${again}`, lead: h("button.iconbtn", { "aria-label": "Close", onclick: close }, ic("back", 22)) },
    notice(app), windowOf(app, now),
    h("section.fr-ticket-gold.mk-counter", { "aria-label": l.name }, h("div.grow", null, h("h2.withq", null, "What is in it", mark(`look:${l.id}`)), h("p", null, "Four outfits, a title, a name plate and nine tracks")), own ? h("p.owned", null, ic("check", 20), "Yours") : till(root, app, l, redo)),
    h("div.mk-rack", { "data-solid": true }, h("div.mk-lines", null, PACK.map((x) => row(LOOK[x]))), player(app, redo)));
  show(root, app, now);
}
