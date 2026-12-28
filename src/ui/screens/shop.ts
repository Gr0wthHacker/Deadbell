import { SETS, setCounts, SLOT_IDS, slotName, TIERS, itemName, type Item } from "../../core/gear";
import { Act, item, power, type Save } from "../../core/meta";
import { dayKey, msToNextDay } from "../../core/route";
import { goodName, refOf, RESTOCKS, shopOn, stockOf, SUPPLY, type Good, type Price } from "../../core/shop";
import { clockOf } from "../explain";
import type { App, ScreenId } from "./app";
import { are, art, beat, change, h, ic, kick, n, screen, sure } from "./dom";
import { mayOffer, packCard } from "./store";

/** What Pell says, one a day. */
const SAYS = ["Everything on the shelf has a price on it. No surprises.", "Heard you coming. I put something by for you.", "Scrap in, something useful out. That is the whole trade.", "Take your time. The tram is not going anywhere.", "I pulled the seats out. Best thing I ever did.", "If it is not for you, come back tomorrow."];
const copy = (s: Save): Save => JSON.parse(JSON.stringify(s));
const signed = (x: number) => (x > 0 ? `+${n(x)}` : x < 0 ? `-${n(-x)}` : "0");
/** Power with a piece worn as it is, and with your levels moved onto it. have: how many of its set you would wear. */
function fit(app: App, it: Item): { worn: Item | null; plain: number; moved: number; have: number } {
  const now = power(app.save, app.hall), worn = item(app.save, it.slot), a = copy(app.save), id = a.nextItem; a.items.push({ ...it, id }); const b = copy(a); a.equipped[it.slot] = id;
  if (worn) Act.move(b, worn.id, id);
  return { worn, plain: power(a, app.hall) - now, moved: worn ? power(b, app.hall) - now : 0, have: setCounts(SLOT_IDS.map((x) => item(a, x)))[it.set] ?? 1 };
}
let look = -1, asking = false, bought: { ref: string; id: number } | null = null;

export function mountShop(root: HTMLElement, app: App): void {
  const s = app.save, day = dayKey(app.now()), st = shopOn(s, day), goods = stockOf(s, st), redo = () => mountShop(root, app), again = !!root.querySelector(".scr.shop"); if (!again) { look = -1; asking = false; }
  // the first look of the day settles the stock, so a new line later today does not change it. It stays quiet when there is no connection
  if (s.shop.day !== day) void app.provider.change(s, app.hall, "shopOpen").then((why) => { if (!why) app.persist(); }, () => {});
  const short = (p: Price) => (s.scrap < p.scrap ? `${n(p.scrap - s.scrap)} scrap short` : s.bronze < p.bronze ? `${n(p.bronze - s.bronze)} bronze short` : "");
  const buy = async (i: number) => {
    const g = goods[i], ref = refOf(st, i), had = new Set(s.items.map((x) => x.id));
    const ok = await change(root, app, g.kind === "supply" ? `${goodName(g)}: packed for your next line ride` : g.kind === "gear" ? `${goodName(g)} ${are(goodName(g))} in your bag` : `${goodName(g)} added`, () => {}, "shopBuy", ref);
    if (ok && g.kind === "gear") bought = { ref, id: s.items.find((x) => !had.has(x.id))?.id ?? 0 };
    if (!root.querySelector(".scr.shop")) return; redo(); if (ok) { beat(app, root.querySelector(`[data-g="${i}"] .plate`), "buy"); kick(app, root.querySelector(".purse"), "paid"); }
  };
  /** The price is the button. Sold things say what became of them. */
  const till = (g: Good, i: number) => {
    const sold = st.sold.includes(i), why = short(g.price);
    if (g.kind === "supply" && st.kit.includes(g.id)) return h("p.owned", null, ic("check", 20), "Packed");
    if (sold && g.kind === "gear") { const id = bought?.ref === refOf(st, i) && s.items.some((x) => x.id === bought!.id) ? bought.id : 0; return h("button.side", { "aria-label": `See ${goodName(g)} in your gear`, onclick: () => (id ? app.go("item", id) : app.go("gear")) }, "See it"); }
    if (sold) return h("p.owned", null, ic("check", 20), g.kind === "trade" ? "Traded" : "Sold");
    return h("button.side.till", { disabled: !!why, "aria-label": `Buy ${goodName(g)} for ${n(g.price.scrap)} scrap${g.price.bronze ? ` and ${n(g.price.bronze)} bronze` : ""}${why ? `. ${why}` : ""}`, onclick: () => void buy(i) },
      (["scrap", "bronze"] as const).filter((k) => g.price[k]).map((k) => h("span.pr", null, art(k, 30), h("b", { class: s[k] < g.price[k] ? "lack" : "" }, n(g.price[k])))));
  };
  const ware = (g: Good, i: number, ...kids: Parameters<typeof h>[2][]) => { const done = st.sold.includes(i) || (g.kind === "supply" && st.kit.includes(g.id)), why = short(g.price); return h("div.sw", { "data-g": i, class: `${g.kind} ${done ? "fr-ticket-used" : look === i ? "fr-ticket-gold" : "fr-ticket"}` }, kids, h("div.foot", null, !done && why && h("p.lacks", null, why), till(g, i))); };
  const gear = (i: number) => {
    const g = goods[i]; if (g.kind !== "gear") return null; const it = g.item, f = fit(app, it), up = Math.max(f.plain, f.moved), by = f.plain > 0 ? (f.worn ? "worn as it is" : `your ${slotName(it.slot).toLowerCase()} slot is empty`) : f.moved > 0 ? "with your levels moved" : "no more Power than yours", sold = st.sold.includes(i), set = SETS[it.set];
    return ware(g, i, h("button.gtop", { "aria-expanded": String(look === i), "aria-label": `Compare ${goodName(g)}, level ${it.lv}, with yours`, onclick: () => { look = look === i ? -1 : i; redo(); } },
      h("span.plate", { class: `t${it.tier}` }, art(it.kind || it.slot, 92), h("b.lv", null, it.lv)), h("span.gwords", null, h("h3", null, goodName(g)), h("span.small.muted", null, `${set.name} set`),
        h("span.gives", { class: sold ? "" : up > 0 ? "good" : "even" }, sold ? h("span", null, "In your bag") : [h("b", null, up > 0 ? `${signed(up)} Power` : "A side step"), h("span", null, by)]), h("span.more", null, look === i ? "Close" : "Compare"))));
  };
  const versus = () => {
    const g = goods[look]; if (!g || g.kind !== "gear") return null; const it = g.item, f = fit(app, it), w = f.worn, set = SETS[it.set], mine = w && SETS[w.set], now = power(s, app.hall);
    const row = (k: string, a: string, b: string, d = 0) => h("tr", null, h("th", { scope: "row" }, k), h("td", null, a), h("td", { class: d > 0 ? "good" : d < 0 ? "bad" : "" }, b)), sold = st.sold.includes(look);
    return h("div.panel.fr-screws.cmp", null, h("table.gvs", null, h("thead", null, h("tr", null, h("th", null, slotName(it.slot)), h("th", null, "Yours"), h("th", null, "This one"))), h("tbody", null,
      row("Tier", w ? TIERS[w.tier].name : "None", TIERS[it.tier].name, it.tier - (w?.tier ?? -1)), row("Level", w ? String(w.lv) : "None", String(it.lv), it.lv - (w?.lv ?? 0)), row("Set", mine ? mine.name : "None", set.name),
      !sold && row("Power, worn as it is", n(now), n(now + f.plain), f.plain), !sold && w && row("Power, levels moved", n(now), n(now + f.moved), f.moved))),
      h("p.small.setline", { class: f.have >= 2 ? "good" : "muted" }, f.have >= 4 ? `You would wear ${f.have} of the ${set.name} set: ${set.four}` : f.have >= 2 ? `You would wear ${f.have} of the ${set.name} set: ${set.two}` : `Two of the ${set.name} set: ${set.two}`),
      w && !sold && h("p.small.muted", null, `Moving puts the levels of your ${itemName(w)} on this one and uses it up. You do that for free on the Gear screen.`));
  };
  const supply = (i: number) => { const g = goods[i]; if (g.kind !== "supply") return null; const p = SUPPLY[g.id]; return ware(g, i, h("div.pack", null, h("span.plate.t0", null, art(p.pic, 74)), h("div.gwords", null, h("h3", null, p.name), h("p.small", null, p.line)))); };
  const trade = (i: number) => { const g = goods[i]; if (g.kind !== "trade") return null; return ware(g, i, h("div.pack", null, h("span.plate.t0", null, art(g.gives, 74)), h("div.gwords", null, h("p.sum", null, `+${n(g.amount)}`), h("h3", null, g.gives === "meds" ? "Medicine" : "Bronze"), h("p.small.muted", null, `Now ${n(s[g.gives])}`)))); };
  const turn = clockOf(app.now() + msToNextDay(app.now())), says = SAYS[[...day].reduce((a, c) => a + c.charCodeAt(0), Number(day.slice(8))) % SAYS.length];
  screen(root, app, { title: "Scrap shop", sub: `New things each day at ${turn}`, back: "depot", tab: "depot", purse: true, cls: `shop roomy${again ? " again" : ""}` }, h("div.cols", null, h("div.col", null,
    h("div.counter", null, h("div.awning", { "aria-hidden": "true" }), h("span.car", null, art("tram_night", 172, "tram")), h("div.fr-ticket.says", null, h("h3", null, "Pell"), h("p", null, says))),
    h("h2", null, "Gear"), h("div.goods.long", null, gear(0), look === 0 && versus(), gear(1), look === 1 && versus())), h("div.col", null,
    h("h2", null, "For your next line ride"), h("div.goods", null, supply(2), supply(3)),
    st.kit.length ? h("div.panel.fr-dark.packed", null, ic("tram", 30), h("div.grow", null, h("h3", null, `Packed: ${st.kit.map((k) => SUPPLY[k].name.toLowerCase()).join(", ")}`), h("p.small.muted", null, "Works on every stop of one line ride"))) : h("p.note", null, "Lasts one line ride. Contests stay equal for everyone"),
    h("h2", null, "Trades"), h("div.goods", null, trade(4), trade(5)),
    st.turn < RESTOCKS ? (asking ? h("div.panel.fr-dark", null, sure("Swap everything on the shelves? What you see now goes away.", "Swap it", () => { asking = false; look = -1; void change(root, app, "New stock is out", redo, "shopRestock", `${st.day}.${st.turn}`); }, () => { asking = false; redo(); })) : h("div.act.swap", null, h("button.side", { onclick: () => { asking = true; redo(); } }, ic("swap", 22), "See other stock"), h("p.small.muted.gunder", null, "Free, once a day"))) : h("p.note", null, `That is all for today. New stock comes at ${turn}`))),
    mayOffer(root, app) && packCard(app, "shop"));
}
/** The best thing on the shelves for this player now: the gear that adds most Power, else the cheapest thing left. */
export function bestOffer(app: App): { good: Good; up: number } | null {
  const s = app.save, st = shopOn(s, dayKey(app.now())), left = stockOf(s, st).filter((g, i) => !st.sold.includes(i) && !(g.kind === "supply" && st.kit.includes(g.id)));
  const gear = left.flatMap((g) => (g.kind === "gear" ? [{ good: g as Good, up: (({ plain, moved }) => Math.max(plain, moved))(fit(app, g.item)) }] : [])).filter((x) => x.up > 0).sort((a, b) => b.up - a.up), can = (g: Good) => s.scrap >= g.price.scrap && s.bronze >= g.price.bronze;
  return gear.find((x) => can(x.good)) ?? gear[0] ?? left.map((good) => ({ good, up: 0 })).sort((a, b) => Number(can(b.good)) - Number(can(a.good)) || a.good.price.scrap - b.good.price.scrap)[0] ?? null;
}
/** The way in from the depot, with its best offer. Appears after the first ride, when there is scrap to spend. */
export function shopCard(app: App): HTMLElement | null {
  const s = app.save; if (!s.stats.runs) return null; const day = dayKey(app.now()), fresh = s.shop.day !== day, o = bestOffer(app), g = o?.good, short = g && (s.scrap < g.price.scrap || s.bronze < g.price.bronze);
  return h("button.fr-ticket.shopway", { onclick: () => app.go("shop" as string as ScreenId) }, art("tram_night", 62, "tram"), h("div.grow", null, h("h3", null, "Scrap shop", h("small", null, fresh ? "New stock" : `New at ${clockOf(app.now() + msToNextDay(app.now()))}`)),
    g ? h("p.offer", null, h("b", null, goodName(g)), o.up > 0 ? h("span.good", null, ` ${signed(o.up)} Power`) : g.kind === "supply" ? " for your next line ride" : null) : h("p.small.muted", null, "Sold out for today")), g && h("span.oprice", { class: short ? "short" : "" }, (["scrap", "bronze"] as const).filter((k) => g.price[k]).map((k) => h("span", null, art(k, 24), h("b", null, n(g.price[k]))))), ic("next", 22), fresh && h("span.dot", { "aria-label": "New stock" }));
}
