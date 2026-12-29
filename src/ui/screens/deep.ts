/** The Deep Line: how deep to ride, and which of three ways down. Also what a depth paid, for the results, and what is strange, for the tickets between stops. The rules are in core/deep.ts. */
import "../look-deep.css";
import { BIOMES, FOES } from "../../core/data";
import { DEEP_FROM, DEEP_MARKS, DEEP_TITLES, deepName, deepOffers, landmarkAt, ODDS, type DeepOffer, type OddId } from "../../core/deep";
import { payWords, type DeepWon } from "../../core/deeppay";
import { matchup, power, recommendedPower, type Save } from "../../core/meta";
import type { Run } from "../../core/route";
import { why } from "../tips";
import type { App } from "./app";
import { art, h, ic, n, screen } from "./dom";
import { mateChip } from "./people";
import { plated } from "./store";

const HARD: Record<string, string> = { Easy: "easy", Even: "even", Hard: "hard", Reckless: "wild" };
const PAY_PIC: Record<string, string> = { bronze: "bronze", marks: "marks", gear: "coat", junk: "scrap", gun: "repeater", core: "core" };
const low = (t: string) => t.charAt(0).toLowerCase() + t.slice(1);
const place = (id: string) => BIOMES.find((b) => b.id === id)!.name;
/** the deepest one that can be ridden now */
export const openDepth = (s: Pick<Save, "deepest">): number => s.deepest + 1;
/** "Depth 5, The Drowned Platform" */
export const depthName = (d: number): string => (landmarkAt(d) ? `Depth ${d}, ${deepName(d)}` : `Depth ${d}`);

const oddRow = (o: OddId) => h("li", { "data-hint": `odd:${o}` }, art(ODDS[o].pic, 44, ODDS[o].glyph), h("span", null, h("b", null, ODDS[o].name), h("span", null, ODDS[o].line)));

export function mountDeep(root: HTMLElement, app: App, arg?: unknown): void {
  const s = app.save, top = openDepth(s), pw = power(s, app.hall);
  if (s.lineOpen <= DEEP_FROM) { screen(root, app, { title: "The Deep Line", sub: "Opens when line 30 is finished", back: "lines", tab: "home", cls: "ride-deep" }, h("p", null, "Past the last stop the rails go on, and down. Finish line 30 to see where.")); return; }
  let d = typeof arg === "number" && arg >= 1 && arg <= top ? Math.floor(arg) : top; const head = h("section.dp-head", { "aria-live": "polite" }), list = h("div.dp-list");
  const draw = () => {
    const land = landmarkAt(d), fresh = d > s.deepest, need = recommendedPower(DEEP_FROM + d), m = matchup(pw, need), ahead = 5 - (d % 5), step = (to: number, icon: string, say: string) => h("button.dp-step", { "aria-label": say, disabled: to < 1 || to > top, onclick: () => { d = to; draw(); } }, ic(icon, 26)), gift = (DEEP_MARKS as readonly number[]).includes(d) && fresh ? DEEP_TITLES[d] : null;
    head.replaceChildren(...[
      h("div.dp-pick", null, step(d - 1, "back", "One depth up"), h("div.dp-num", null, h("small", null, "Depth"), h("b", null, String(d))), step(d + 1, "next", "One depth down")),
      h("div.dp-say", null, land && h("h2", null, land.name), h("p", null, land ? `${land.line}: ${FOES[land.boss].name}${land.pair ? ` and ${low(FOES[land.pair].name)}` : ""}` : `${ahead === 1 ? "One more depth" : `${ahead} more depths`} to ${landmarkAt(d + ahead)!.name}`),
        h("p.dp-need", null, why("word:danger", `stamp ${HARD[m.word]}`, m.word), h("span", null, `Needs ${n(need)} Power, you have ${n(pw)}`)),
        h("p.dp-first", null, fresh ? (land ? "The first time also pays a chest: a core, a rare piece of junk and 50 marks" : "The first time down pays what the ticket says") : "You have finished this one. It pays what any ride pays"),
        gift && h("p.dp-gift", null, h("span", null, `And the title ${gift.name}, with this name plate:`), plated(`plate_${gift.id}`, s.name))),
      d < top && h("button.side.dp-top", { onclick: () => { d = top; draw(); } }, ic("next", 20), `To depth ${top}, your deepest`)].filter((x): x is HTMLElement => !!x));
    list.replaceChildren(...deepOffers(s.id, d).map((o) => offer(o, fresh)));
  };
  const offer = (o: DeepOffer, fresh: boolean) => h("section.fr-ticket.dp-offer", { "aria-label": o.odds.map((q) => ODDS[q].name).join(", ") },
    h("p.dp-from", null, ic("tram", 18), `Starts and ends in ${place(o.home).replace(/^The /, "the ")}`), h("ul.dp-odds", null, o.odds.map(oddRow)),
    h("div.dp-pay", null, art(PAY_PIC[o.pays.id], 40, o.pays.id), h("span", { class: fresh ? "" : "done" }, h("i", null, fresh ? "Pays, the first time" : "Paid"), h("b", null, payWords(o.pays))), h("button.main.go", { onclick: () => app.play({ mode: "deep", level: DEEP_FROM + o.depth, pact: o.i }), "aria-label": `Ride depth ${o.depth}: ${o.odds.map((q) => ODDS[q].name).join(", ")}` }, ic("tram", 24), "Ride")));
  screen(root, app, { title: "The Deep Line", sub: s.deepest ? `Your deepest is ${depthName(s.deepest)}` : "It goes down from line 30, and it does not end", why: "board:deep", back: "lines", tab: "home", cls: "ride-deep" }, head, mateChip(app, "inrow"), h("h3.dp-ask", null, "Three ways down. Take one"), list,
    h("div.pair", null, h("button.side", { onclick: () => app.go("boards", "deep") }, ic("trophy", 20), "See the board")), h("p.note", null, "These three wait here until you finish the depth. You can ride any depth up to your deepest again."));
  draw();
}

/** What is strange on this ride, on the tickets between stops. */
export function deepStrip(run: Pick<Run, "pact">): HTMLElement | null { return run.pact ? h("ul.dp-strip", { "aria-label": "Strange on this ride" }, run.pact.odds.map((o) => h("li", { "data-hint": `odd:${o}` }, art(ODDS[o].pic, 34, ODDS[o].glyph), h("b", null, ODDS[o].name)))) : null; }

/** What a depth paid, for the results. */
export function deepPaid(w: DeepWon, name: string): HTMLElement {
  const got = [w.pays && low(payWords(w.pays)), w.chest && "a landmark chest with a core, a rare piece of junk and 50 marks"].filter(Boolean).join(", and "), next = landmarkAt(w.depth + 5 - (w.depth % 5))!;
  return h("div.fr-ticket-gold.news.dp-won", null, art("mode_deep", 64, "noise"), h("div.grow", null, h("b", null, w.first ? `${depthName(w.depth)} is yours` : `${depthName(w.depth)}, once more`), h("p.small", null, w.first ? (got ? `Your deepest yet. It paid ${got}` : "Your deepest yet") : "Only a new deepest pays the first reward"), w.title && h("p.small", null, `New title: ${w.title}`), w.plate && plated(w.plate, name), h("p.small", null, w.first ? `${next.depth - w.depth === 1 ? "One more depth" : `${next.depth - w.depth} more depths`} to ${next.name}` : "")));
}
/** The day line 30 falls: where to go now. */
export function deepOpens(go: () => void): HTMLElement { return h("div.fr-ticket-gold.news.dp-opens", null, art("mode_deep", 72, "noise"), h("div.grow", null, h("b", null, "The Deep Line is open"), h("p.small", null, "Line 30 was the last stop on the map. The rails go on, and down. Every depth is stranger than the one before, and there is no last one.")), h("button.side", { onclick: go }, ic("tram", 20), "Go down")); }
