/** Side rides: the list of tickets, the one quiet card at home, and what one paid. Rules and pay are in core/modes.ts. */
import "../look-sides.css";
import { fullLeft, FULL, isMode, junkChoice, MODES, modesOf, needsOf, nextMode, offerMode, openModes, type ModeId, type ModePay } from "../../core/modes";
import { item, matchup, power, recommendedPower, type Save } from "../../core/meta";
import { PARTS } from "../../core/parts";
import { dayKey, sideLevel } from "../../core/route";
import { SLOT_IDS, tierCost, levelCap } from "../../core/gear";
import { part } from "../../play/art";
import { mark } from "../tips";
import type { App } from "./app";
import { art, h, ic, n, screen } from "./dom";

const mmss = (t: number) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
const word: Record<string, string> = { Easy: "ok", Even: "ok", Hard: "hard", Reckless: "bad" };
/** What the player is short of, in the order that would help most. */
export function needs(s: Save): ModeId[] {
  const m = modesOf(s), worn = SLOT_IDS.map((k) => item(s, k)).filter((i) => !!i), full = worn.filter((i) => i.tier < 5 && i.lv >= levelCap(i.tier)), coat = item(s, "coat"), boots = item(s, "boots");
  return needsOf({ boss: m.stop === 3, coreShort: full.some((i) => s.cores < tierCost(i.tier).cores), bronzeShort: full.some((i) => s.bronze < tierCost(i.tier).bronze) || s.bronze < 20, people: s.people.length, padded: !!coat?.pad || !!boots?.pad, room: s.junk.length < 6 });
}
/** The card at home: one at a time, never after a first fall, and it can be put away for the day. */
export function sideCard(app: App): HTMLElement | null {
  const s = app.save, c = offerMode(s, dayKey(app.now()), needs(s)); if (!c) return null; const m = MODES[c.id];
  const off = async () => { el.remove(); await app.provider.change(s, app.hall, "mode", "away", c.id).catch(() => ""); app.persist(); };
  const el = h("div.sidecard", { class: c.kind }, h("button.sc-go", { onclick: () => app.go("sides", c.id), "aria-label": `${c.head} ${c.text}. See ${m.name}` }, art(m.pic, 44, m.glyph), h("span.grow", null, h("b", null, c.head), h("span", null, c.text)), ic("next", 18)), h("button.sc-off", { onclick: () => void off(), "aria-label": "Put away for today" }, ic("close", 18)));
  return el;
}
export function mountSides(root: HTMLElement, app: App, arg?: unknown): void {
  const s = app.save, day = dayKey(app.now()), left = fullLeft(s, day), st = modesOf(s), open = openModes(s), next = nextMode(s), pw = power(s, app.hall), lv = sideLevel(s, pw), hard = matchup(pw, recommendedPower(lv)).word, first = isMode(String(arg)) ? (arg as ModeId) : null;
  const order = first && open.includes(first) ? [first, ...open.filter((m) => m !== first)] : [...open].reverse();
  const today = junkChoice(s.id, Math.min(30, s.lineOpen), day), unseen = open.filter((m) => !st.told.includes(m)); let want = st.want && today.includes(st.want) ? st.want : today[0];
  const ticket = (id: ModeId) => {
    const m = MODES[id], b = st.best[id], pick = h("div.sd-pick", { role: "group", "aria-label": "Junk to bring home" });
    const go = async () => { if (id === "junk") await app.provider.change(s, app.hall, "mode", "want", want).catch(() => ""); app.play({ mode: id }); };
    if (id === "junk") { const draw = () => pick.replaceChildren(...today.map((p) => h("button", { class: p === want ? "sel" : "", "aria-pressed": String(p === want), "data-hint": `junk:${p}`, onclick: () => { want = p; draw(); } }, part(p, 40), h("span", null, PARTS[p].name)))); draw(); }
    return h("section.fr-ticket.sdt", { "aria-label": m.name },
      h("div.sd-top", null, h("div.plate.t0.sd-pic", null, art(m.pic, 68, m.glyph)), h("div.grow", null, h("h2.withq", null, m.name, mark(`side:${id}`)), h("span.sd-meta", null, ic("clock", 16), m.time, b?.wins ? h("span", null, `Best ${n(b.score)}, ${mmss(b.secs)}`) : b?.tries ? h("span", null, "Not cleared yet") : null)), unseen.includes(id) && h("span.stamp.best.flat", null, "New")),
      h("p.sd-line", null, m.line),
      h("ul.sd-facts", null, h("li", null, ic("flag", 20), h("span", null, h("i", null, "Goal"), m.goal)), h("li.rule", null, ic("star", 20), h("span", null, h("i", null, "Rule"), m.rule))),
      h("div.sd-pay", null, art(m.gift, 44, m.gift), h("span.grow", null, h("i", null, left ? "Pays" : "Pays now"), h("b", null, left ? m.pays : cap(m.less))), id !== "junk" && h("button.main.go", { onclick: () => void go(), "aria-label": `Ride ${m.name}` }, ic("tram", 24), "Ride")),
      id === "junk" && pick, id === "junk" && h("button.main.go", { onclick: () => void go(), "aria-label": `Ride ${m.name}` }, ic("tram", 24), "Ride"));
  };
  screen(root, app, { title: "Side rides", sub: "Short rides with a rule of their own", why: "word:sides", back: "home", tab: "home", cls: "ride-sides" },
    h("div.sd-head", null, h("span.sd-full", { "aria-label": `${left} of ${FULL} full payments left today` }, Array.from({ length: FULL }, (_, i) => h("i", { class: i < left ? "y" : "" }))), h("span.grow", null, h("b", null, left ? `Full pay ${left === 1 ? "once" : "twice"} more today` : "Full pay is back tomorrow"), h("span", null, left ? "After that they pay less. Play as often as you like" : "They still pay a smaller part")), h("span.sd-hard", { class: word[hard] }, h("i", null, `Line ${lv}`), hard)),
    order.length ? h("div.sd-list", null, order.map(ticket)) : h("p", null, "The first one opens at line 2."),
    next && h("div.sd-next", null, ic("lock", 20), h("span", null, h("b", null, MODES[next].name), ` opens at line ${MODES[next].at}`)),
    h("p.note", null, "Your own gear counts here, and it is safe if you go down."));
  if (unseen.length) { for (const m of unseen) void app.provider.change(s, app.hall, "mode", "told", m).catch(() => ""); app.persist(); }
}
const cap = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);
/** What a side ride paid, for the screen after it. */
export function sidePaid(p: ModePay): HTMLElement {
  const m = MODES[p.id], got = [p.parts && p.part ? `${p.parts} ${PARTS[p.part].name.toLowerCase()}` : "", p.bronze ? `${n(p.bronze)} bronze` : "", p.scrap ? `${n(p.scrap)} scrap` : "", p.meds ? `${n(p.meds)} medicine` : "", p.cores ? "A boss core" : "", p.person ? "Someone for your bunkhouse" : "", p.padded ? "Padded clothes" : "", p.marks ? `${p.marks} marks for a first clear` : ""].filter(Boolean).join(", ");
  return h("div.fr-ticket-gold.news.sidepaid", null, p.part ? part(p.part, 60) : art(m.gift, 60, m.gift), h("div.grow", null, h("b", null, got ? cap(got) : "Nothing this time"), h("p.small", null, p.won ? (p.left ? `${m.name}. Full pay ${p.left === 1 ? "once" : "twice"} more today` : p.full ? `${m.name}. That was today's last full pay` : `${m.name}. Full pay is back tomorrow`) : got ? "A part, for how far you got. Clear it for all of it" : `${m.name} pays when you clear it`)));
}
