/** The bench at home: every gun that is yours on a rack, the junk box, and a bench between them. One thing on the bench can be raised, taken in hand or taken apart; two things can be joined. */
import { goodFor, powers, stats, telling, type Verdict } from "../../core/compare";
import { buildOf, isTool, itemName, levelCap, salvageValue, TIERS, type Item } from "../../core/gear";
import { canWeldHome, guns, gunWorth, leastJunk, pryCost, whyNoPry, worseGuns, type OnBench } from "../../core/homebench";
import { item, JUNK_ROOM, power, type Save } from "../../core/meta";
import { ENTRY, standing } from "../../core/book";
import { fusedOf } from "../../render/fused";
import { weldShow } from "../../render/weldshow";
import { gunOf, hybridOf, JUNK_SCRAP, PARTS, slotsOf, SLOTS_LINE } from "../../core/parts";
import { PRESS } from "../../core/press";
import { part } from "../../play/art";
import { backLine, gunArt, later, newName, pips, places, tierWord, weldMoment, type WeldTale } from "../../play/bench";
import { badge, meter, short } from "../../play/rating";
import "../look-bench.css";
import "../look-press.css";
import { mark } from "../tips";
import type { App } from "./app";
import { art, bar, beat, change, h, ic, kick, n, screen, soft, sure } from "./dom";
import { bare, faceOff, HANDS, handTag, idea, inHand, looked, newGuns, racked, raise, together, tuned, untiered, weakHand } from "./guns";

let sel: OnBench[] = [], said = "", asking = "", along = 0;
const same = (a: OnBench, b: OnBench) => (typeof a === "number" || typeof b === "number" ? a === b : a.part === b.part);
const wire = (x: OnBench): string | number => (typeof x === "number" ? x : `part:${x.part}`);
const there = (s: Save, x: OnBench) => (typeof x === "number" ? s.items.some((i) => i.id === x && isTool(i)) : !!s.junk[x.part]);
/** the gun that keeps its number and its hand: the one in hand, else the stronger */
function order(s: Save, x: OnBench, y: OnBench): [OnBench, OnBench] {
  if (typeof x !== "number") return [y, x]; if (typeof y !== "number") return [x, y];
  const a = s.items.find((i) => i.id === x)!, b = s.items.find((i) => i.id === y)!, k = (i: Item) => (inHand(s, i) ? 100 : 0) + gunWorth(i); return k(b) > k(a) ? [y, x] : [x, y];
}
export const verdictLine = (v: Verdict, by = ""): HTMLElement => h("span.vsay", null, badge(v), h("span", null, v.why, by && h("small", null, ` ${by}`)));
/** whether this pair has ever been made with this save: on a ride, as the field book has it, or here, as long as the gun is still about */
export const madeOnce = (s: Save, pair: string): boolean => standing(s, ENTRY[`pair:${pair}`]).have > 0 || s.items.some((i) => isTool(i) && !!i.weld?.b && hybridOf(buildOf(i))?.id === pair);
/** the bars of a gun, held against another one */
const bars = (a: ReturnType<typeof tuned>, b: ReturnType<typeof tuned> | null, most = 5) => h("div.hb-bars", null, telling(stats(a, b), most).map(meter));

export function mountBench(root: HTMLElement, app: App, arg?: unknown): void {
  const s = app.save, was = root.querySelector(".benchscr"), redo = () => mountBench(root, app), all = racked(s), fresh = newGuns(app), d = app.hall.discount;
  if (!was) { weldShow.ready(); sel = []; said = ""; asking = ""; along = 0; }
  if (typeof arg === "number" && there(s, arg)) sel = [arg]; else if (arg && typeof arg === "object" && Array.isArray((arg as { on?: OnBench[] }).on)) sel = (arg as { on: OnBench[] }).on.filter((x) => there(s, x)).slice(0, 2);
  sel = sel.filter((x) => there(s, x)); const scroll = root.scrollTop, held = (was?.querySelector(".hb-rack") as HTMLElement | null)?.scrollLeft ?? along, at = (document.activeElement as HTMLElement | null)?.dataset?.b ?? "";
  for (const x of sel) if (typeof x === "number") looked(x);
  const gun = (x: OnBench) => (typeof x === "number" ? s.items.find((i) => i.id === x)! : null), first = !s.stats.runs || !!app.once?.("home:bench");
  const [p, q] = sel, pair = sel.length === 2 ? order(s, p, q) : null, w = pair && canWeldHome(s, pair[0], pair[1], app.hall), can = (x: OnBench) => { const [a, b] = order(s, p, x); return canWeldHome(s, a, b, app.hall).ok; };
  const tap = (x: OnBench) => { said = ""; asking = ""; const i = sel.findIndex((y) => same(x, y)); if (i >= 0) sel.splice(i, 1); else if (!sel.length) sel = [x]; else if (sel.length === 1 && can(x)) sel.push(x); else sel = [x]; app.sound?.("uitap", { vol: 0.5 }); redo(); };
  const state = (x: OnBench) => { const on = sel.some((y) => same(x, y)), one = sel.length === 1 && !on; return { on, hot: one && can(x), dim: one && !can(x) }; };
  const cls = (q: ReturnType<typeof state>) => `${q.on ? " on" : ""}${q.hot ? " hot" : ""}${q.dim ? " dim" : ""}`;

  // the rack
  const weak = weakHand(s), tile = (it: Item) => { const k = inHand(s, it), st = state(it.id), v = !k && weak.it ? faceOff(it, weak.it) : null, isNew = fresh.has(it.id);
    return h("button.hb-gun", { class: cls(st), "data-b": `g${it.id}`, "aria-pressed": String(st.on), "aria-label": `${isNew ? "New. " : ""}${itemName(it)}, level ${it.lv}${k ? `, in hand ${k}` : v ? `, ${v.word.toLowerCase()} next to your ${bare(weak.it!)}` : ""}${st.hot ? ". Can be joined" : ""}`, onclick: () => tap(it.id) },
      h("span.plate", { class: `t${it.tier}` }, later(gunArt(buildOf(it), 58)), h("b.lv", null, it.lv), isNew && h("span.dot")), handTag(k), h("b.hb-name", null, bare(it)), v && badge(v)); };
  const bad = worseGuns(s), pays = bad.reduce((a, i) => a + salvageValue(i), 0);
  const rack = h("div.hb-rack", { role: "group", "aria-label": "Your guns", onscroll: (e: Event) => { along = (e.target as HTMLElement).scrollLeft; } }, all.map(tile));
  const clear = async () => { asking = ""; const had = bad.map((i) => i.id), ok = await change(root, app, "", () => {}, "scrapWorse"); if (ok) { said = `${had.length} ${had.length === 1 ? "gun" : "guns"} scrapped for ${n(pays)}`; app.sound?.("buy"); } redo(); };

  // the bench
  const slot = (x: OnBench | undefined, k: number) => { if (x === undefined) return h("span.hb-slot.empty", { "aria-hidden": "true" }, k ? "+" : ""); const it = gun(x), name = it ? bare(it) : PARTS[s.junk[(x as { part: number }).part]].name;
    return h("button.hb-slot", { "data-b": `s${k}`, "aria-label": `${name}. Take it off the bench`, onclick: () => tap(x) }, it ? gunArt(buildOf(it), 58) : part(s.junk[(x as { part: number }).part], 50), h("span.hb-off", { "aria-hidden": "true" }, ic("close", 13))); };
  const put = (x: OnBench, y: OnBench) => { sel = [x, y]; said = ""; redo(); };
  const weld = async () => {
    if (!pair || !w?.ok) return; const name = w.name, keep = pair[0] as number, a = gun(pair[0])!, b = gun(pair[1]), tale: WeldTale | null = b && w.hybrid ? { a: buildOf(a), b: buildOf(b), now: together(a, b), name: untiered(name), line: w.line, first: !madeOnce(s, w.hybrid) } : null, ok = await change(root, app, "", () => {}, "weldHome", wire(pair[0]), wire(pair[1])); if (!ok) return redo();
    sel = [keep]; said = `Welded: ${name}`; app.persist(); redo(); const then = () => { app.stage?.play("equip"); beat(app, root.querySelector(".hb-big"), "newbest", bare(s.items.find((i) => i.id === keep)!)); }, scr = root.querySelector<HTMLElement>(".benchscr");
    if (!tale || !scr) return then(); app.sound?.("bn_weld"); app.sound?.("bn_made", { delay: weldShow.one }); weldMoment(scr, tale, () => { app.stage?.play("equip"); root.querySelector<HTMLElement>(".hb-bench button:not([disabled])")?.focus?.({ preventScroll: true }); });
  };
  const two = (): HTMLElement[] => {
    const a = gun(pair![0])!, y = pair![1], b = gun(y), last = b && inHand(s, a) && inHand(s, b);
    if (!w!.ok) return [h("b.hb-title", null, w!.why)];
    const now = b ? together(a, b) : { ...buildOf(a), parts: [...buildOf(a).parts, s.junk[(y as { part: number }).part]] }, top = b && b.tier > a.tier ? b : a, better = b ? { ...top, lv: Math.max(a.lv, b.lv), refine: Math.max(a.refine, b.refine) } : a, seen = !w!.hybrid || madeOnce(s, w!.hybrid); if (b) fusedOf(now); // sent for while it is being thought about
    return [h("div.hb-res", null, h("span.plate.hb-big", { class: `t${better.tier}` }, gunArt(now, 78, !seen)), h("div.grow", null, h("b.hb-title", null, seen ? w!.name : newName(untiered(w!.name), false)), h("p.small", null, w!.line))),
      w!.verdict && verdictLine(w!.verdict, `next to your ${bare(a)}`), bars(tuned(better, now), tuned(a), 4), w!.back?.length ? backLine(w!.back, "It goes back in the box", "They go back in the box") : null,
      h("button.main.hb-go", { "data-b": "weld", onclick: () => void weld(), "aria-label": `Weld them. Makes ${w!.name}` }, ic("scrap", 24), "Weld them", w!.gain > 0 && h("span.gplus", null, `+${n(w!.gain)} Power`)),
      h("p.small.hb-foot", null, b ? `Uses up both guns. The new one keeps the better level${last ? ", and one hand is left empty" : ""}` : "The piece stays on. You can pry it off later for a little scrap")].filter((k): k is HTMLElement => !!k);
  };
  const up = async (it: Item, times: number) => { const r = raise(s, it, d); if (r.k === "refine") return app.go("item", it.id); const before = power(s, app.hall), ok = await change(root, app, "", () => {}, r.k === "level" ? "levelItem" : "raiseTier", it.id, times); if (ok) { const g = power(s, app.hall) - before; said = `${r.k === "level" ? `Level ${it.lv}` : `Now ${TIERS[it.tier].name}`}${g > 0 ? `, +${n(g)} Power` : ""}`; app.stage?.play("levelup"); app.sound?.(r.k === "level" ? "upgrade" : "newbest"); } redo(); if (ok) kick(app, root.querySelector(".hb-big"), "ghit"); };
  /** how many levels the scrap at hand pays for */
  const reach = (it: Item) => { let k = 0, cost = 0; for (let lv = it.lv; lv < levelCap(it.tier); lv++) { const c = raise({ ...s, scrap: 1e12 }, { ...it, lv }, d).scrap; if (cost + c > s.scrap) break; cost += c; k++; } return { k, cost }; };
  const take = async (it: Item, k: 0 | 1) => { const ok = await change(root, app, "", () => {}, "equip", it.id, HANDS[k]); if (ok) { said = `In hand ${k + 1}`; app.stage?.play("equip"); app.sound?.("upgrade"); } redo(); };
  const drop = async (it: Item) => { asking = ""; const back = salvageValue(it), ok = await change(root, app, "", () => {}, "salvage", it.id); if (ok) { said = `${bare(it)} scrapped for ${n(back)}`; app.sound?.("buy"); } redo(); };
  const pull = async (it: Item, i: number) => { asking = ""; const p = buildOf(it).parts[i], ok = await change(root, app, "", () => {}, "pry", it.id, i); if (ok) { said = `${PARTS[p].name} is back in the box`; app.sound?.("uiconfirm"); } redo(); };
  const one = (it: Item): HTMLElement[] => {
    const k = inHand(s, it), g = tuned(it), plus = powers(g), cap = levelCap(it.tier), r = raise(s, it, d), many = r.k === "level" ? reach(it) : { k: 0, cost: 0 }, b = buildOf(it), free = slotsOf(b) - b.parts.length, v = !k && weak.it ? faceOff(it, weak.it) : null, lone = guns(s).length < 2;
    return [h("div.hb-res", null, h("span.plate.hb-big", { class: `t${it.tier}` }, gunArt(b, 78)), h("div.grow", null, h("b.hb-title", null, bare(it)), h("p.hb-lv", null, h("span", { style: `color:${TIERS[it.tier].color}` }, TIERS[it.tier].name), ` level ${it.lv} of ${cap}`, places(b)), bar(it.lv / cap, "b", `Level ${it.lv} of ${cap}`))),
      v ? verdictLine(v, `next to your ${bare(weak.it!)}`) : h("p.small.hb-good", null, `${goodFor(gunOf(b))}${plus.length ? `. ${plus.slice(0, 3).join(", ")}` : ""}`), bars(g, v ? tuned(weak.it!) : null, 4),
      h("div.hb-parts", null, h("small", null, sel.length === 1 && all.length + s.junk.length > 1 && (free || !b.b) ? `${free ? `${free} free ${free === 1 ? "place" : "places"} for junk` : "No free place for junk"}. Tap what is lit to join it` : free ? `${free} free ${free === 1 ? "place" : "places"} for junk` : "No free place for junk"), b.parts.map((p, i) => { const short = whyNoPry(s, it); return h("button.hb-pry", { "data-hint": `junk:${p}`, "data-b": `p${i}`, class: short ? "poor" : "", "aria-disabled": String(!!short), "aria-label": `Pry off the ${PARTS[p].name.toLowerCase()} for ${pryCost(it)} scrap. ${short || PARTS[p].gun}`, onclick: () => { if (short) { said = ""; app.toast(`${short} to pry it off`); return; } if (s.junk.length >= JUNK_ROOM) { asking = `pry${i}`; return redo(); } void pull(it, i); } }, part(p, 30), h("span", null, h("b", null, "Pry off"), h("small", null, short || `${pryCost(it)} scrap`))); })),
      asking.startsWith("pry") && b.parts[+asking.slice(3)] && sure(`The junk box is full. Sell the ${PARTS[s.junk[leastJunk(s)]].name.toLowerCase()} for ${JUNK_SCRAP} scrap to make room?`, "Sell it and pry", () => void pull(it, +asking.slice(3)), () => { asking = ""; redo(); }),
      h("div.hb-acts", null,
        h("button.main.hb-up", { "data-b": "up", disabled: !r.can, onclick: () => void up(it, 1), "aria-label": r.k === "level" ? `Level up for ${n(r.scrap)} scrap` : r.k === "tier" ? `Raise to ${TIERS[it.tier + 1].name} for ${n(r.bronze)} bronze and ${r.cores} boss cores` : "Refine it" }, r.k === "level" ? ["Level up", h("span.price", null, art("scrap", 28), n(r.scrap))] : r.k === "tier" ? [`To ${TIERS[it.tier + 1].name}`, h("span.price", null, art("bronze", 28), n(r.bronze), art("core", 28), n(r.cores))] : "Refine it"),
        many.k > 1 && h("button.side", { "data-b": "many", onclick: () => void up(it, many.k), "aria-label": `${many.k} levels for ${n(many.cost)} scrap` }, h("span.hb-two", null, h("b", null, `+${many.k} levels`), h("small", null, `${n(many.cost)} scrap`)))),
      !r.can && h("p.small.bad.hb-foot", null, r.k === "level" ? `Needs ${n(r.scrap - s.scrap)} more scrap` : "Boss cores come from the terminus, bronze from every ride"),
      h("div.hb-acts", null, ([0, 1] as const).map((x) => k !== x + 1 && h("button.side", { "data-b": `h${x}`, onclick: () => void take(it, x), "aria-label": `Take ${bare(it)} in hand ${x + 1}${item(s, HANDS[x]) ? `, in place of ${bare(item(s, HANDS[x])!)}` : ""}` }, h("span.hb-two", null, h("b", null, k ? `To hand ${x + 1}` : `Hand ${x + 1}`), h("small", null, item(s, HANDS[x]) ? `for ${gunShort(item(s, HANDS[x])!)}` : "free")))),
        !k && !lone && h("button.side.hb-junk", { "data-b": "scrap", onclick: () => { asking = "scrap"; redo(); }, "aria-label": `Scrap it for ${n(salvageValue(it))}` }, h("span.hb-two", null, h("b", null, "Scrap"), h("small", null, `+${n(salvageValue(it))}`)))),
      asking === "scrap" && sure(`Scrap ${bare(it)} for ${n(salvageValue(it))}? It is gone for good.`, "Scrap it", () => void drop(it), () => { asking = ""; redo(); })].filter((k): k is HTMLElement => !!k);
  };
  const junk1 = (i: number): HTMLElement[] => { const p = PARTS[s.junk[i]]; return [h("div.hb-res", null, h("span.plate.hb-big.t0", null, part(p.id, 66)), h("div.grow", null, h("b.hb-title", null, p.name), tierWord(p.id), h("p.small", null, `On a gun: ${p.gun.charAt(0).toLowerCase()}${p.gun.slice(1)}`))), h("p.small.hb-foot", null, "Tap a gun to put it on"), h("div.hb-acts", null, h("button.side", { "data-b": "sell", onclick: () => void change(root, app, "", () => {}, "sellJunk", i).then((ok) => { if (ok) { said = `${p.name} sold for ${JUNK_SCRAP}`; app.sound?.("buy"); } redo(); }) }, `Sell it for ${JUNK_SCRAP} scrap`))]; };
  const none = (): HTMLElement[] => {
    const t = idea(s), how = first && !s.junk.length ? "Guns and junk you find on a ride come home to this bench" : "Tap one gun to raise it, or two things to join them";
    return [h("b.hb-title", null, said || how), said ? h("p.small", null, how) : null,
      t && h("button.hb-idea", { "data-b": "idea", onclick: () => put(t.x, t.y), "aria-label": `Try this: ${t.w.name}. ${t.w.verdict?.why ?? ""}` }, typeof t.y === "number" ? gunArt(buildOf(gun(t.y)!), 40) : part(s.junk[t.y.part], 38), h("span.grow", null, h("small", null, "Try this"), h("b", null, t.name)), t.w.verdict && badge(t.w.verdict), ic("next", 18))].filter((k): k is HTMLElement => !!k);
  };
  const lonely = sel.length === 1 ? gun(p) : null, mode = pair ? "two" : lonely ? "one" : sel.length ? "junk" : "none";
  const bench = h("section.panel.fr-screws.hb-bench", { class: `m-${mode}`, "aria-live": "polite" }, mode !== "one" && h("div.hb-top", { "aria-hidden": sel.length ? undefined : "true" }, slot(p, 0), h("b", null, "+"), slot(q, 1)), said && mode !== "none" && h("p.small.good.hb-did", { role: "status" }, ic("check", 17), said), mode === "two" ? two() : mode === "one" ? one(lonely!) : mode === "junk" ? junk1((p as { part: number }).part) : none());

  // the junk box
  const box = h("div.hb-box", { role: "group", "aria-label": "Junk" }, s.junk.map((id, i) => { const st = state({ part: i }); return h("button.hb-part", { class: cls(st), "data-b": `j${i}`, "data-hint": `junk:${id}`, "aria-pressed": String(st.on), "aria-label": `${PARTS[id].name}. ${PARTS[id].gun}`, onclick: () => tap({ part: i }) }, part(id, 38), pips(id), h("small", null, soft(PARTS[id].name))); }), Array.from({ length: Math.max(0, 6 - s.junk.length) }, () => h("span.hb-part.empty", { "aria-hidden": "true" })));
  screen(root, app, { title: "Bench", back: "home", tab: "home", purse: true, extra: h("button.iconbtn", { "aria-label": "Recipes in the field book", "data-hint": "word:book", onclick: () => app.go("book", "bench") }, ic("contract", 22)), cls: `see benchscr${was ? " again" : ""}` },
    h("div.hb-cols", null,
      h("div.hb-left", null, h("div.hb-head", null, h("h2.withq", null, `Guns, ${all.length}`, mark("word:rack")), bad.length > 0 && asking !== "worse" && h("button.side.tiny", { "data-b": "worse", onclick: () => { asking = "worse"; redo(); }, "aria-label": `Scrap the ${bad.length} worse ${bad.length === 1 ? "gun" : "guns"} for ${n(pays)} scrap` }, bad.length === 1 ? "Scrap the worse one" : `Scrap the ${bad.length} worse`)),
        asking === "worse" && h("div.panel.fr-red.hb-sure", null, sure(`Scrap ${bad.length} ${bad.length === 1 ? "gun" : "guns"} weaker than yours for ${n(pays)} scrap? ${bad.length === 1 ? "It is" : "They are"} gone for good.`, "Scrap them", () => void clear(), () => { asking = ""; redo(); })), rack),
      bench,
      h("div.hb-junkbox", null, h("div.hb-head", null, h("h2.withq", null, `Junk, ${s.junk.length} of ${JUNK_ROOM}`, mark("word:junkhome")), h("button.side.tiny.jp-way", { class: s.junk.length >= PRESS ? "ready" : "", "data-b": "press", onclick: () => app.go("press"), "aria-label": `Junk press. Turns ${PRESS} pieces of junk into a gun` }, ic("scrap", 18), "Make a gun")), s.junk.length ? box : h("p.panel.fr-dark.small.hb-nojunk", null, `Junk you find on a ride comes home when the ride does. ${SLOTS_LINE}.`))));
  const el = root.querySelector<HTMLElement>(".hb-rack")!; el.scrollLeft = held; if (was) root.scrollTop = scroll; app.stage?.view("depot", { focus: "workshop" });
  if (at) { const again = root.querySelector<HTMLElement>(`[data-b="${at}"]:not([disabled])`) ?? root.querySelector<HTMLElement>(".hb-bench button:not([disabled])"); again?.focus?.({ preventScroll: true }); }
  // what is on offer has now been seen: the mark at home goes. It is kept by whoever keeps the save
  if (!was) void app.provider.change(s, app.hall, "benchSeen").then((why) => { if (!why) app.persist(); }).catch(() => {});
}
const gunShort = (it: Item) => short(buildOf(it));
