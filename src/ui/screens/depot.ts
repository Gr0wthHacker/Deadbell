import { BELLS, GADGETS, RINGERS, RINGER_IDS, WEAPONS, type BellId, type RingerId, type WeaponId } from "../../core/data";
import { attackValue, buildOf, canPad, isTool, itemName, levelCap, levelCost, PAD, padCost, refineCost, salvageValue, setCounts, SETS, SLOTS, slotName, tierCost, TIERS, SLOT_IDS, type Item, type SetId, type SlotId } from "../../core/gear";
import { Act, bellPool, computeStats, DEPOT, DEPOT_MAX, depotCost, gadgetPool, healShare, HELPERS, helperSlots, item, levelFromXp, masteryFrom, newSave, power, powerOf, RINGER_AT, weaponPool, type BuildingId, type Save } from "../../core/meta";
import { ENTRY, standing } from "../../core/book";
import { worseGuns } from "../../core/homebench";
import { LAND_LINE } from "../../core/landmarks";
import { gunOf, HYBRIDS, plain } from "../../core/parts";
import { gunArt } from "../../play/bench";
import { gives } from "../explain";
import { mark, why } from "../tips";
import type { App } from "./app";
import { landReady } from "./book";
import { bare, HANDS, inHand, itemArt, weakHand } from "./guns";
import { gearNow } from "./next";
import { mateOf, personFace } from "./people";
import { shopCard } from "./shop";
import { lookRack } from "./wardrobe";
import { art, bar, beat, change, costs, count, drag, h, ic, kick, lively, n, purse, screen, still, sure, ticks } from "./dom";

const copy = (s: Save): Save => JSON.parse(JSON.stringify(s));
/** Power gained by a change, tried on a copy. */
export function gain(app: App, f: (s: Save) => string): number { const c = copy(app.save); f(c); return power(c, app.hall) - power(app.save, app.hall); }
/** Runs f with one slot holding another item, then puts the slot back. */
function wearing<T>(s: Save, it: Item, f: () => T, slot: SlotId = it.slot): T { const was = s.equipped[slot]; s.equipped[slot] = it.id; try { return f(); } finally { s.equipped[slot] = was; } }
/** Where an item would go: its own slot, or for a spare gun the hand where it adds most. */
function goes(app: App, it: Item, now: number): { slot: SlotId; g: number } {
  const at = (slot: SlotId) => ({ slot, g: wearing(app.save, it, () => power(app.save, app.hall), slot) - now }); if (!isTool(it) || inHand(app.save, it)) return at(it.slot); const [a, b] = HANDS.map(at); return b.g > a.g ? b : a;
}
/** Screens over the 3D set keep their place when they are drawn again after a change. */
const again = (root: HTMLElement, name: string) => `s-${name}${root.querySelector(`.s-${name}`) ? " again" : ""}`;
const signed = (x: number) => (x > 0 ? `+${n(x)}` : x < 0 ? `-${n(-x)}` : "0");
/** A tilted green or brass mark in a corner: something here can go up. */
const arrow = (cls = "") => h("span.grise", { class: cls }, ic("up", 16)); // "down" turns it over: weaker than what is worn

// ------------------------------------------------------------------ gear
interface Plan { steps: [number, number][]; cost: number; gain: number }
/** Levels for what is worn that your scrap pays for, most Power for the scrap first. keep is scrap to leave alone. */
export function plan(app: App, keep = 0): Plan {
  const c = copy(app.save), start = power(c, app.hall), worn = SLOT_IDS.map((x) => item(c, x)).filter((x): x is Item => !!x), up = new Map<number, number>();
  const fine = () => { const t = computeStats(c, app.hall); return powerOf({ ...t, dmg: t.dmg * 1e4, hp: t.hp * 1e4 }); };
  let cost = 0, now = fine(); c.scrap = Math.max(0, c.scrap - keep);
  for (let k = 0; k < 400; k++) {
    let best: Item | null = null, rate = 0;
    for (const it of worn) { if (it.lv >= levelCap(it.tier)) continue; const p = levelCost(it.lv, app.hall.discount); if (p > c.scrap) continue; it.lv++; const r = (fine() - now) / p; it.lv--; if (r > rate) { rate = r; best = it; } }
    if (!best) break;
    const p = levelCost(best.lv, app.hall.discount); c.scrap -= p; cost += p; best.lv++; up.set(best.id, (up.get(best.id) ?? 0) + 1); now = fine();
  }
  return { steps: [...up], cost, gain: power(c, app.hall) - start };
}
let shown = 0, wholeBag = false, weakAsk = false, /** the building whose scrap stays aside when levels are raised */ saving: BuildingId | "" | "none" = "", /** what the last press changed, in words */ did = "";
/** Things in the bag that were never looked at: everything newer than the last visit, until it is opened. The number of the newest item seen is kept on the device. */
const fresh = new Set<number>(), SEEN = "deadbell.bagseen", START = newSave(1, "x").nextItem - 1; let freshOf = "";
function news(s: Save): Set<number> {
  if (freshOf !== s.id) { fresh.clear(); freshOf = s.id; } let top = -1; try { const [who, k] = (localStorage.getItem(SEEN) ?? "").split("|"); if (who === s.id) top = Number(k); } catch { /* no storage: nothing is new */ }
  if (top < 0 && s.stats.runs < 3) top = START;
  if (top >= 0) for (const i of s.items) if (i.id > top) fresh.add(i.id); try { if (top !== s.nextItem - 1) localStorage.setItem(SEEN, `${s.id}|${s.nextItem - 1}`); } catch { /* the same */ }
  return fresh;
}
/** Several changes one after another, with the screen drawn once at the end. Stops at the first refusal, which has then been said. True when all went through. say is what changed, for the line under the number. */
async function many(root: HTMLElement, app: App, good: string, say: string, redo: () => void, steps: [Parameters<App["provider"]["change"]>[2], ...(string | number)[]][]): Promise<boolean> {
  const here = still(root); let ok = true;
  for (const [i, [name, ...args]] of steps.entries()) if (!(await change(root, app, i === steps.length - 1 ? good : "", () => {}, name, ...args))) { ok = false; break; }
  if (!here()) return false; did = ok ? say : ""; redo(); return ok;
}
const wornSets = (s: Save) => setCounts(SLOT_IDS.map((x) => item(s, x))), small = (t: string) => t.replace(/^[A-Z]/, (c) => c.toLowerCase());
/** The bonus a change of clothes just switched on, in words, or "". */
export function setWon(was: ReturnType<typeof wornSets>, s: Save): string {
  for (const [id, k] of Object.entries(wornSets(s)) as [SetId, number][]) { const b = was[id] ?? 0; if (k >= 4 && b < 4) return `Full ${SETS[id].name} set. ${SETS[id].four}`; if (k >= 2 && b < 2) return `Two ${SETS[id].name} pieces. ${SETS[id].two}`; }
  return "";
}
/** The set bonus that takes the fewest more pieces, and a piece for it from the bag when there is one. */
export function nextSet(s: Save, spare: Item[]): { id: SetId; need: number; gives: string; piece?: Item } | null {
  const all = (Object.entries(wornSets(s)) as [SetId, number][]).filter(([, k]) => k < 4).map(([id, k]) => ({ id, need: (k >= 2 ? 4 : 2) - k, gives: k >= 2 ? SETS[id].four : SETS[id].two, piece: spare.find((i) => i.set === id && item(s, i.slot)?.set !== id) }));
  return all.sort((a, b) => a.need - b.need || Number(!!b.piece) - Number(!!a.piece))[0] ?? null;
}
function setChips(s: Save): HTMLElement | null {
  const c = Object.entries(wornSets(s)).sort((a, b) => b[1]! - a[1]!) as [SetId, number][]; if (!c.length) return null;
  const some = c.filter(([, k]) => k >= 2), list = some.length ? some : c.slice(0, 2);
  return h("ul.sets", null, list.map(([id, k]) => { const d = SETS[id]; return h("li", { class: k >= 2 ? "lit" : "" }, h("div.sethead", null, h("h3.withq", null, d.name, mark(`set:${id}`)), h("span.pips", { role: "img", "aria-label": `${k} of 4 worn` }, [0, 1, 2, 3].map((i) => h("i", { class: i < k ? "y" : "" })))), h("p", { class: k >= 2 ? "good" : "muted" }, k >= 2 ? d.two : `Wear one more for: ${d.two}`), k >= 2 && h("p", { class: k >= 4 ? "good" : "muted" }, k >= 4 ? d.four : `Wear four for: ${d.four}`)); }));
}
const pieces = (k: number, of: string) => `${k} more ${of} ${k === 1 ? "piece" : "pieces"}`;

export function mountGear(root: HTMLElement, app: App): void {
  const s = app.save, now = power(s, app.hall), wornIds = new Set(Object.values(s.equipped)), d = app.hall.discount, redo = () => mountGear(root, app); if (!root.querySelector(".s-gear")) { did = ""; saving = ""; }
  const spare = s.items.filter((i) => !wornIds.has(i.id)).map((it) => ({ it, ...goes(app, it, now) })).sort((a, b) => b.g - a.g || b.it.tier - a.it.tier || b.it.lv - a.it.lv), isNew = news(s);
  const bestOf = (x: SlotId) => spare.find((q) => q.slot === x && q.g > 0), best = gearNow(app), swaps = best.worn > 0 ? best.wear.map((w) => ({ it: s.items.find((i) => i.id === w.id)!, slot: w.slot })) : [], next = buildOrder(s).find((x) => x.can), kept = next && (saving === next.d.id || (!saving && next.d.id === "workshop" && !s.depot.workshop)) ? next : null, p = plan(app, kept?.c.scrap), any = kept ? plan(app) : p;
  const swapGain = best.worn;
  const slot = (id: SlotId) => {
    const it = item(s, id), better = bestOf(id), name = slotName(id);
    const can = it && (it.lv < levelCap(it.tier) ? s.scrap >= levelCost(it.lv, d) : it.tier < 5 && s.bronze >= tierCost(it.tier, d).bronze && s.cores >= tierCost(it.tier, d).cores);
    return h("button.gslot", { [it || better ? "data-hint" : "data-why"]: `slot:${id}`, "aria-label": `${name}: ${it ? `${itemName(it)}, level ${it.lv}` : "empty"}${better ? ", a better one is in your bag" : can ? ", can be raised" : ""}`, onclick: () => (it ? app.go("item", it.id) : better ? app.go("item", better.it.id) : undefined) },
      h("span.gpic.plate", { class: it ? `t${it.tier}` : "t0 none" }, it ? itemArt(it, 74) : ic(id, 34), it && h("b.lv", null, it.lv), better ? arrow("brass") : can ? arrow() : null), h("span.gname", null, name), !it && !better && h("span.gname.gempty", null, "Empty"));
  };
  const num = h("b.pownum", null, n(now)), from = shown || now; shown = now;
  const goBest = async () => { const was = wornSets(s); if (await many(root, app, `${signed(swapGain)} Power`, `Now worn: ${swaps.map((w) => itemName(w!.it)).join(", ")}`, redo, swaps.map((w) => ["equip", w!.it.id, w!.slot]))) { app.stage?.play("equip"); const won = setWon(was, s); beat(app, root.querySelector(".s-gear .powline"), won ? "newbest" : "upgrade", won); } };
  const goAll = async () => {
    const up = p.steps.map(([id, k]) => { const it = s.items.find((i) => i.id === id)!; return `${small(slotName(it.slot))} to ${it.lv + k}`; }), levels = p.steps.reduce((a, [, k]) => a + k, 0);
    if (await many(root, app, `${signed(p.gain)} Power`, `${levels} ${levels === 1 ? "level" : "levels"} for ${n(p.cost)} scrap: ${up.join(", ")}`, redo, p.steps.map(([id, k]) => ["levelItem", id, k]))) { app.stage?.play("levelup"); beat(app, root.querySelector(".s-gear .powline"), "powerup"); }
  };
  const bad = new Set(worseGuns(s).map((i) => i.id)), weak = spare.filter((q) => (isTool(q.it) ? bad.has(q.it.id) : q.g <= 0 && q.it.tier <= (item(s, q.it.slot)?.tier ?? -1))).map((q) => q.it).slice(0, 400) /* as many as one change takes */, back = weak.reduce((a, i) => a + salvageValue(i), 0), cap = wholeBag ? spare.length : 25;
  const pool = gadgetPool(s), all = gadgetPool({ ...s, lineOpen: 31 } as Save), set = nextSet(s, spare.map((q) => q.it)), ready = SLOT_IDS.map((x) => item(s, x)).find((it) => it && it.tier < 5 && it.lv >= levelCap(it.tier) && s.bronze >= tierCost(it.tier, d).bronze && s.cores >= tierCost(it.tier, d).cores);
  screen(root, app, { title: "Gear", tab: "gear", purse: true, cls: `see gearscr ${again(root, "gear")}` },
    h("div.doll", null, h("div.gcol", null, (["tool", "bell", "coat"] as SlotId[]).map(slot)),
      h("div.mid.air", { "aria-hidden": "true" }, app.stage ? null : art(`ringer_${s.ringer}`, 200, "person")),
      h("div.gcol", null, (["tool2", "charm", "boots"] as SlotId[]).map(slot))),
    h("div.panel.fr-screws.powpanel", null,
      h("div.powline", null, art("power", 46, "damage"), num, h("span.powword.withq", null, "Power", mark("word:power")), h("button.side.tiny", { "aria-label": "See what adds to your Power", onclick: () => app.go("power") }, "See why")),
      did && h("p.small.good.did", { role: "status" }, ic("check", 18), h("span", null, did)),
      swaps.length > 0 && h("button.main", { onclick: () => void goBest() }, `Wear the best, ${signed(swapGain)} Power`),
      p.gain > 0 && h(swaps.length ? "button.side.gbig" : "button.main", { onclick: () => void goAll(), "aria-label": `Raise all for ${n(p.cost)} scrap, ${signed(p.gain)} Power` }, h("span", null, `Raise all, ${n(p.cost)} scrap`), h("span.gplus", null, signed(p.gain))),
      !swaps.length && p.gain <= 0 && (kept ? h("button.main", { onclick: () => toBuilding(app, kept.d.id) }, `Go and build the ${kept.d.name}`) : ready ? h("button.main", { onclick: () => app.go("item", ready.id) }, `Raise your ${small(slotName(ready.slot))} to ${TIERS[ready.tier + 1].name}`) : [h("p.small.muted.gunder", null, "Nothing to raise right now. A cleared stop pays scrap and one item"), h("button.side.gbig", { onclick: () => app.go("home") }, "Go for a ride")]),
      next && any.gain > 0 && s.scrap - any.cost < next.c.scrap && h("button.keepfor", { role: "switch", "aria-checked": String(!!kept), class: kept ? "yes" : "", onclick: () => { saving = kept ? "none" : next.d.id; redo(); } }, h("span.grow", null, `Keep ${n(next.c.scrap)} for the ${next.d.name}`), h("span.toggle"))),
    set && h("button.nextset", { onclick: () => (set.piece ? app.go("item", set.piece.id) : app.go("guide", `set:${set.id}`)) }, h("span.pips", { "aria-hidden": "true" }, [0, 1, 2, 3].map((i) => h("i", { class: i < (wornSets(s)[set.id] ?? 0) ? "y" : "" }))), h("span.grow", null, h("b", null, `${pieces(set.need, SETS[set.id].name)}: `), small(set.gives), h("small", null, set.piece ? `Your ${itemName(set.piece)} is one. Take a look` : "Open an item to see which set it is from")), ic("next", 20)),
    h("div.bagtop", null, h("h2.withq", null, spare.length ? `Bag, ${spare.length}` : "Bag", mark("word:drop")), weak.length > 1 && !weakAsk && h("button.side.tiny", { onclick: () => { weakAsk = true; redo(); } }, "Scrap the weaker")),
    weakAsk && weak.length > 0 && h("div.panel.fr-red", null, sure(`Scrap ${weak.length} weaker ${weak.length === 1 ? "item" : "items"} for ${n(back)} scrap?`, "Scrap them", () => { weakAsk = false; void change(root, app, `${n(back)} scrap back`, redo, "salvageAll", ...weak.map((i) => i.id)); }, () => { weakAsk = false; redo(); })),
    spare.length ? h("div.bag", null, spare.slice(0, cap).map(({ it, g }) => { const nw = isNew.has(it.id); return h("button.plate", { class: `t${it.tier}${g > 0 ? "" : " worse"}`, "aria-label": `${nw ? "New. " : ""}${itemName(it)}, ${slotName(it.slot)}, level ${it.lv}, ${g > 0 ? `${signed(g)} Power` : g < 0 ? "weaker than yours" : "as strong as yours"}`, onclick: () => app.go("item", it.id) }, itemArt(it, 58), h("b.lv", null, it.lv), g > 0 ? arrow("brass") : g < 0 ? arrow("down") : null, nw && h("span.dot")); })) : h("div.panel.fr-dark.empty", null, art("chest", 56, "vault"), h("p", null, "Nothing spare yet. Every cleared stop pays one item, and its ticket shows which kind.")),
    spare.length > cap && h("div.act", null, h("button.side", { style: "width:100%", onclick: () => { wholeBag = true; redo(); } }, `Show all ${spare.length}`)),
    setChips(s) && [h("h2.withq", null, "Sets", mark("word:sets")), setChips(s)],
    h("h2.withq", null, "Gadget, pick one"),
    h("div.panel.gadgets", null, h("div.grow6", null, all.map((g, k) => { const own = pool.includes(g), on = s.gadget === g; return h("button.plate", { "data-hint": `gadget:${g}`, class: on ? "t3 picked" : "t0", "aria-pressed": on, "aria-label": own ? `${GADGETS[g].name}. ${GADGETS[g].line}` : `${GADGETS[g].name}, opens at line ${2 * k - 1}`, onclick: () => (own ? void change(root, app, "", redo, "gadget", g) : app.toast(`${GADGETS[g].name} opens at line ${2 * k - 1}`)) }, h("span", { class: own ? "" : "gshut" }, art(g, 50)), !own && h("span.lockb", null, ic("lock", 16)), on && h("span.tickb", null, ic("check", 14))); })),
      h("div.gadline", null, h("h3.withq", null, GADGETS[s.gadget].name, mark(`gadget:${s.gadget}`)), h("p.small", null, `${GADGETS[s.gadget].line}. ${GADGETS[s.gadget].count} ${GADGETS[s.gadget].count === 1 ? "use" : "uses"} a zone`))));
  app.stage?.view("gear", { ringer: s.ringer });
  if (from !== now) { count(app, num, from, now, 900); kick(app, num, "pop"); }
}

// ------------------------------------------------------------------ one item
/** What an item does, in numbers, with it worn. kinds: two different weapons side by side, where only strength can be compared fairly. */
function facts(app: App, it: Item, kinds = false, slot: SlotId = it.slot): [string, string][] {
  return wearing(app.save, it, () => {
    const t = computeStats(app.save, app.hall), pct = (x: number) => `${(x * 100).toFixed(x >= 1 ? 0 : 1).replace(/\.0$/, "")}%`, out: [string, string][] = [["Your Power", n(powerOf(t))]];
    if (isTool(it)) { const w = gunOf(buildOf(it)); if (kinds) out.push(["Tool strength", pct(attackValue(it))]); else out.push(["Damage a second", n(w.dmg * w.rate * w.pellets * t.dmg)]); }
    else if (it.slot === "bell") { const b = BELLS[it.kind as BellId]; if (b) out.push(["Rings for", `${(b.time * t.bellTime).toFixed(1)} s`], ["Heard within", `${(b.reach * t.bellReach).toFixed(1)} m`], ["Hazard damage", `+${pct(t.hazard / t.dmg - 1)}`]); }
    else if (it.slot === "coat") out.push(["Health", n(100 * t.hp)], ["Damage blocked", pct(t.resist)], ["Blast blocked", pct(t.blast ?? 0)], ["Running speed", `${t.run < 1 ? "−" : "+"}${pct(Math.abs(t.run - 1))}`]);
    else if (it.slot === "boots") out.push(["Health", n(100 * t.hp)], ["Running speed", `${t.run < 1 ? "−" : "+"}${pct(Math.abs(t.run - 1))}`], ["Blast blocked", pct(t.blast ?? 0)]);
    else out.push(["Critical chance", pct(t.crit)], ["Critical damage", pct(t.critDmg)]);
    return out;
  }, slot);
}
const padLine = (it: Item): string => { const p = PAD[it.slot]!; return `Blasts, acid bursts and fire hurt ${Math.round(p.blast * 100)}% less. You run ${Math.round(p.run * 100)}% slower and are heard a little further`; };
/** Which numbers need a word of explanation. */
const FACT_WHY: Record<string, string> = { "Your Power": "word:power", "Damage blocked": "word:resist", "Blast blocked": "word:padded", "Hazard damage": "word:hazard", "Critical chance": "word:crit" };
/** Two columns of the same facts, the second one colored by whether it is better. */
function versus(a: [string, string][], b: [string, string][] | null, left: string, right: string): HTMLElement {
  const val = (x: string) => parseFloat(x.replace(/[,+]/g, "").replace("−", "-"));
  return h("table.gvs", null, h("thead", null, h("tr", null, h("th", null, ""), h("th", null, left), b && h("th", null, right))), h("tbody", null, a.map(([k, v], i) => { const w = b?.[i]?.[1]; return h("tr", null, h("th", { scope: "row" }, FACT_WHY[k] ? h("span.withq", null, k, mark(FACT_WHY[k])) : k), h("td", null, v), b && h("td", { class: !w || val(w) === val(v) ? "same" : val(w) > val(v) ? "good" : "bad" }, w && val(w) !== val(v) ? w : "same")); })));
}
let scrapAsk = 0;
export function mountItem(root: HTMLElement, app: App, id: number): void {
  const find = () => app.save.items.find((i) => i.id === id), first = find();
  if (!first) return mountGear(root, app);
  fresh.delete(id); const redo = () => mountItem(root, app, id), top = h("div.itemtop"), under = h("div.itemunder"), label = h("span.lab"), go = h("button.main") as HTMLButtonElement, hint = h("p.small.muted.gunder");
  let kind = "", holding = 0, held = false, to: SlotId = first.slot; go.append(label);
  const paint = (hit = false) => {
    const s = app.save, it = find(); if (!it) return mountGear(root, app);
    to = isTool(it) && !inHand(s, it) ? weakHand(s).slot : it.slot; const worn = item(s, to), on = worn?.id === it.id, d = app.hall.discount, cap = levelCap(it.tier), max = it.lv >= cap, w = isTool(it) ? WEAPONS[it.kind as WeaponId] : null, gun = w && gunOf(buildOf(it)), kinds = !!worn && (worn.kind !== it.kind || JSON.stringify(worn.weld) !== JSON.stringify(it.weld)), b = it.slot === "bell" ? BELLS[it.kind as BellId] : null, mast = w ? masteryFrom(s.mastery[w.id] ?? 0) : null;
    const eq = on ? 0 : wearing(s, it, () => power(s, app.hall), to) - power(s, app.hall), lc = levelCost(it.lv, d), tc = tierCost(it.tier, d), rc = refineCost(it.refine, d);
    kind = !on ? "equip" : !max ? "level" : it.tier < 5 ? "tier" : "refine";
    const next = (f: (i: Item) => void) => { const keep = { ...it }; f(it); const r = facts(app, it); Object.assign(it, keep); return r; };
    const after = kind === "level" ? next((i) => i.lv++) : kind === "tier" ? next((i) => { i.tier = (i.tier + 1) as Item["tier"]; }) : kind === "refine" ? next((i) => i.refine++) : null;
    const stand = h("div.stand", { class: `lit${it.tier}` }, h("div.plate.bigpic", { class: `t${it.tier}` }, itemArt(it, 138)), h("div.grow", null, h("p.tierword.withq", { style: `color:${TIERS[it.tier].color}` }, TIERS[it.tier].name, mark(`tier:${it.tier}`)), h("p.lvline", null, "Level ", h("b", null, it.lv), h("span.muted", null, ` of ${cap}`)), bar(it.lv / cap, "b", `Level ${it.lv} of ${cap}`), it.refine > 0 && h("p.small.gold.withq", null, `Refined ${it.refine} times`, mark("word:refine")), h("p.small.does", null, gun?.line ?? b?.line ?? SLOTS.find((x) => x.id === it.slot)!.does, " ", mark(w ? `tool:${w.id}` : b ? `bell:${b.id}` : `slot:${it.slot}`))));
    top.replaceChildren(h("div.panel.fr-screws", null, stand,
      !on && h("p.delta", { class: eq > 0 ? "good" : eq < 0 ? "bad" : "" }, h("b", null, signed(eq)), worn ? ` Power against your ${itemName(worn)}` : " Power. The slot is empty"),
      !on ? (worn ? versus(facts(app, worn, kinds), facts(app, it, kinds, to), isTool(it) ? "In hand" : "Worn", "This one") : versus(facts(app, it, false, to), null, "This one", "")) : versus(facts(app, it), after, "Now", kind === "level" ? `Level ${it.lv + 1}` : kind === "tier" ? TIERS[it.tier + 1].name : "Refined"),
      gun && h("p.small.muted.extra", null, mark("word:mastery"), " ", `${gun.pellets > 1 ? `${gun.pellets} pellets, ` : ""}${Math.round(gun.rate * 10) / 10} shots a second, reaches ${Math.round(gun.range)} m, heard ${Math.round(gun.noise)} m away. Mastery ${mast!.rank} of 20`),
      b && h("p.small.muted.extra", null, `${b.charges > 1 ? `${b.charges} rings, then ` : ""}${b.charges > 1 ? "ready" : "Ready"} again in ${(b.cd * computeStats(s, app.hall).bellCd * (s.ringer === "mara" ? 0.8 : 1)).toFixed(1)} s`)));
    go.className = kind === "equip" && eq < 0 ? "side gbig" : "main";
    label.replaceChildren(...(kind === "equip" ? [h("span", null, w ? `Take in hand ${to === "tool" ? 1 : 2}` : "Equip"), h("span.gplus", null, signed(eq))] : kind === "level" ? [h("span", null, "Level up"), h("span.price", null, art("scrap", 34), n(lc))] : kind === "tier" ? [h("span", null, `Raise to ${TIERS[it.tier + 1].name}`)] : [h("span", null, "Refine")]));
    go.setAttribute("aria-label", kind === "equip" ? `${w ? `Take in hand ${to === "tool" ? 1 : 2}` : "Equip"}, ${signed(eq)} Power` : kind === "level" ? `Level up for ${n(lc)} scrap` : kind === "tier" ? `Raise to ${TIERS[it.tier + 1].name} for ${n(tc.bronze)} bronze and ${tc.cores} boss cores` : `Refine for ${n(rc.scrap)} scrap and ${n(rc.bronze)} bronze`);
    go.disabled = kind === "level" ? s.scrap < lc : kind === "tier" ? s.bronze < tc.bronze || s.cores < tc.cores : kind === "refine" ? s.scrap < rc.scrap || s.bronze < rc.bronze : false;
    hint.replaceChildren(...(kind === "level" ? [go.disabled ? h("span.bad", null, `You need ${n(lc - s.scrap)} more scrap`) : `You have ${n(s.scrap)}. Hold to keep going`] : kind === "tier" ? [costs(app, tc)] : kind === "refine" ? [costs(app, rc)] : [w && worn ? `In place of your ${bare(worn)}, which stays at home` : "Your old one goes to the bag"]));
    const set = SETS[it.set], c = setCounts(SLOT_IDS.map((x) => item(s, x)))[it.set] ?? 0, ask = scrapAsk === it.id;
    under.replaceChildren(...([
      w && h("div.act", null, h("button.side", { class: "wide1", onclick: () => app.go("bench", it.id) }, ic("bench", 22), "Open it on the bench")),
      kind === "level" && it.tier < 5 && h("div.panel.fr-dark.nexttier", null, h("div.grow", null, h("h3", null, `${TIERS[it.tier + 1].name} at level ${cap}`), costs(app, tc), h("p.small.muted", null, "It always works. Boss cores come from the terminus")), h("button.side", { disabled: true, "aria-label": `Raise tier. Reach level ${cap} first` }, "Raise tier")),
      kind === "tier" && h("p.note", null, "It always works. Boss cores come from the terminus boss"),
      !on && worn && (worn.tier > it.tier || Math.min(worn.lv, cap) > it.lv || worn.refine > it.refine) && h("div.panel.fr-dark.nexttier", null, h("div.grow", null, h("h3", null, "Move your levels here"), h("p.small.muted", null, `Uses up your ${itemName(worn)}, level ${worn.lv}. No scrap is lost`)), h("button.side", { onclick: () => void change(root, app, "Levels moved across", redo, "move", worn.id, it.id) }, "Move")),
      !on && (ask ? h("div.panel.fr-red", null, sure(`Scrap this for ${n(salvageValue(it))} scrap? It is gone for good.`, "Scrap it", () => { scrapAsk = 0; void change(root, app, `${n(salvageValue(it))} scrap back`, () => app.go("gear"), "salvage", it.id); }, () => { scrapAsk = 0; paint(); })) : h("div.act", null, h("button.side", { class: "wide1", onclick: () => { scrapAsk = it.id; paint(); } }, `Scrap it and get ${n(salvageValue(it))}`))),
      canPad(it) && (it.pad ? h("div.panel.fr-dark.nexttier", null, h("div.grow", null, h("h3.withq", null, "Padded", mark("word:padded")), h("p.small.muted", null, padLine(it))), h("button.side", { onclick: () => void change(root, app, "Padding taken out", redo, "unpad", it.id) }, "Take out"))
        : h("div.panel.fr-dark.nexttier", null, h("div.grow", null, h("h3.withq", null, "Add padding", mark("word:padded")), h("p.small.muted", null, padLine(it)), s.depot.workshop < 1 ? h("p.small.muted", null, "Build the Workshop first") : costs(app, { scrap: padCost(it) })), h("button.side", { disabled: s.depot.workshop < 1 || s.scrap < padCost(it), "aria-label": `Pad it for ${n(padCost(it))} scrap` , onclick: () => void change(root, app, "Padded", redo, "pad", it.id) }, "Pad it"))),
      on && b && lookRack(root, app, "bell", "gear", redo),
      h("div.panel.fr-dark.setbox", null, h("div.sethead", null, h("h3.withq", null, `${set.name} set`, mark(`set:${it.set}`)), h("span.pips", { role: "img", "aria-label": `${c} of 4 worn` }, [0, 1, 2, 3].map((i) => h("i", { class: i < c ? "y" : "" })))), h("p", { class: c >= 2 ? "good" : "muted" }, `Two: ${set.two}`), h("p", { class: c >= 4 ? "good" : "muted" }, `Four: ${set.four}`)),
    ].filter(Boolean) as Node[]));
    if (hit) { root.querySelector(".purse")?.replaceWith(purse(app)); kick(app, top.querySelector(".bigpic"), "ghit"); kick(app, top.querySelector(".lvline b"), "pop"); if (lively(app)) top.querySelector(".stand")!.append(h("span.gburst", { "aria-hidden": "true" }, Array.from({ length: 8 }, (_, i) => h("i", { style: `--a:${i * 45 + 12}deg` })))); }
  };
  const step = async (): Promise<boolean> => {
    const it = find(); if (!it) return false;
    if (kind === "level") { const ok = await change(root, app, "", () => paint(true), "levelItem", it.id, 1); if (ok) app.stage?.play("levelup", app.save.ringer); return ok; }
    if (kind === "equip") { const was = wornSets(app.save), here = still(root); if (await change(root, app, isTool(it) ? `${itemName(it)} is in hand ${to === "tool" ? 1 : 2}` : `${itemName(it)} equipped`, () => {}, "equip", it.id, to)) app.stage?.play("equip"); if (here()) { redo(); const won = setWon(was, app.save); if (won) beat(app, root.querySelector(".bigpic"), "newbest", won); } return false; }
    const tier = kind === "tier"; if (await change(root, app, tier ? `Now ${TIERS[it.tier + 1].name}` : `Refined to ${it.refine + 1}`, kind === "tier" ? redo : () => paint(true), kind === "tier" ? "raiseTier" : "refine", it.id)) { app.stage?.play("levelup", app.save.ringer); beat(app, root.querySelector(".bigpic"), tier ? "newbest" : "upgrade"); }
    return false;
  };
  // the button stays the same element while its words change, so a held finger keeps working
  const stop = () => { clearTimeout(holding); holding = 0; };
  const more = async () => { if (!holding || !go.isConnected) return; held = true; const ok = await step(); if (!ok || kind !== "level" || go.disabled || !holding) return stop(); holding = setTimeout(more, 110) as unknown as number; };
  go.addEventListener("pointerdown", () => { held = false; stop(); if (kind === "level" && !go.disabled) holding = setTimeout(more, 420) as unknown as number; });
  for (const e of ["pointerup", "pointercancel", "pointerleave"]) go.addEventListener(e, stop);
  go.addEventListener("contextmenu", (e) => e.preventDefault());
  go.addEventListener("click", () => { stop(); if (held) { held = false; return; } void step(); });
  if (scrapAsk !== id) scrapAsk = 0;
  screen(root, app, { title: itemName(first), sub: isTool(first) ? (inHand(app.save, first) ? `In hand ${inHand(app.save, first)}` : "On the rack at home") : `${slotName(first.slot)}${item(app.save, first.slot)?.id === id ? ", worn" : ", in your bag"}`, back: "gear", tab: "gear", purse: true, cls: `itemscr ${again(root, `item${id}`)}` }, top, h("div.act.golden", null, go, hint), under);
  paint();
}

// ------------------------------------------------------------------ depot
export const priced = (s: Save, id: BuildingId) => { const lv = s.depot[id], c = depotCost(id, lv + 1), full = lv >= DEPOT_MAX; return { lv, c, full, can: !full && s.scrap >= c.scrap && s.bronze >= c.bronze && s.meds >= c.meds }; };
function helpers(root: HTMLElement, app: App, redo: () => void): HTMLElement {
  const s = app.save, slots = helperSlots(s), next = HELPERS.find((x) => s.rescued < x.at), home = HELPERS.filter((x) => s.rescued >= x.at);
  return h("div.helpers", null, h("div.sethead", null, h("h3.withq", null, slots ? `Helping: ${s.helpers.length} of ${slots}` : "Rescued people", mark("mat:survivors")), h("span.small.muted", null, `${n(s.rescued)} brought home`)),
    home.map((x) => { const on = s.helpers.includes(x.id); return h("button.helper", { "data-hint": `help:${x.id}`, class: on ? "yes" : "", role: "switch", "aria-checked": String(on), onclick: () => void change(root, app, "", redo, "helper", x.id) }, h("div.grow", null, h("h3", null, x.name), h("p.small.muted", null, x.line)), h("span.toggle")); }),
    next && h("p.small.muted", null, `${next.name} arrives after ${next.at} survivors${slots ? "" : ". Build this first"}`));
}
/** Buildings in the order to look at them. The Workshop leads while nothing stands. Then what can be paid for, lowest level first, then what is closest to it. Full ones come last. */
export function buildOrder(s: Save) {
  const none = DEPOT.every((d) => !s.depot[d.id]), share = (have: number, take: number) => (take ? Math.min(1, have / take) : 1);
  return DEPOT.map((d) => { const q = priced(s, d.id); return { d, ...q, near: Math.min(share(s.scrap, q.c.scrap), share(s.bronze, q.c.bronze), share(s.meds, q.c.meds)), lead: none && d.id === "workshop" }; })
    .sort((a, b) => Number(b.lead) - Number(a.lead) || Number(a.full) - Number(b.full) || Number(b.can) - Number(a.can) || (a.can ? a.lv - b.lv : b.near - a.near));
}
let aim: BuildingId | null = null;
/** Opens the depot at one building. */
export function toBuilding(app: App, id: BuildingId): void { aim = id; app.go("depot"); }
async function build(root: HTMLElement, app: App, id: BuildingId, redo: () => void): Promise<void> {
  const d = DEPOT.find((x) => x.id === id)!, lv = app.save.depot[id]; if (!(await change(root, app, `${d.name} is level ${lv + 1}. ${d.step(lv + 1)}`, redo, "build", id))) return;
  app.stage?.play("build", id); beat(app, root.querySelector(`[data-b="${id}"] .plate`) ?? root.querySelector(".purse"));
}
/** What to do here now, as the one big button: the first building, or the best one your things pay for. While nothing can be paid for it says what is missing. */
function nowDo(root: HTMLElement, app: App, redo: () => void): HTMLElement {
  const s = app.save, x = buildOrder(s)[0], lack = ([["scrap", x.c.scrap - s.scrap], ["bronze", x.c.bronze - s.bronze], ["medicine", x.c.meds - s.meds]] as const).filter((q) => q[1] > 0).map(([w, k]) => `${n(k)} more ${w}`).join(" and ");
  if (x.full) return h("div.panel.fr-screws.nowdo", null, h("h3", null, "Everything here is fully built"), h("p.small.muted", null, s.lineOpen >= LAND_LINE ? "The landmarks still need hands." : "Nothing more to do here for now."));
  return h("div.panel.fr-screws.nowdo", { "data-b": x.d.id }, h("div.r", null, h("span.plate", { class: x.lv ? `t${Math.min(5, Math.ceil(x.lv / 2))}` : "t0" }, art(`build_${x.d.id}`, 64, x.d.id)), h("div.grow", null, h("h3", null, x.lead ? `Start with the ${x.d.name}` : `${x.can ? "Next" : "Closest"}: ${x.d.name}, level ${x.lv + 1}`), h("p.small", null, x.d.step(x.lv + 1)))),
    x.can ? h("button.main", { "aria-label": `${x.lv ? "Improve" : "Build"} ${x.d.name} for ${n(x.c.scrap)} scrap, ${n(x.c.bronze)} bronze${x.c.meds ? ` and ${n(x.c.meds)} medicine` : ""}`, onclick: () => void build(root, app, x.d.id, redo) }, h("span", null, x.lv ? "Improve" : "Build it"), h("span.price", null, (["scrap", "bronze", "meds"] as const).filter((k) => x.c[k]).map((k) => [art(k, 30), h("b", null, n(x.c[k]))])))
      : [bar(x.near, "b", `${Math.round(x.near * 100)}% of what it takes`), h("p.small", null, `Needs ${lack}. `, h("span.muted", null, "Rides bring it."))]);
}
/** All six, what can be paid for first: what the next level gives and what it takes. */
const buildList = (app: App, choose: (id: BuildingId) => void) => h("div.rows.blist", { role: "group", "aria-label": "Buildings" }, buildOrder(app.save).map(({ d, lv, c, full, can }) => h("button.brow1", { "data-hint": `build:${d.id}`, class: can ? "can" : "", "aria-label": `${d.name}, ${lv ? `level ${lv}` : "not built"}${full ? ", fully built" : `. Level ${lv + 1}: ${d.step(lv + 1)}`}${can ? ". You can pay for it" : ""}`, onclick: () => choose(d.id) },
  h("span.plate", { class: lv ? `t${Math.min(5, Math.ceil(lv / 2))}` : "t0 worse" }, art(`build_${d.id}`, 58, d.id), can && arrow("brass")), h("div.grow", null, h("h3", null, d.name, h("small", null, lv ? `Level ${lv}` : "Not built")), full ? h("p.small.gold", null, "Fully built") : [h("p.small", null, h("b", null, `Level ${lv + 1}: `), d.step(lv + 1)), costs(app, { scrap: c.scrap, bronze: c.bronze, meds: c.meds })]), ic("next", 18))));
/** What the bench in the street does, as one picture, and the way to its page in the field book. */
export function weldCard(app: App): HTMLElement {
  const q = HYBRIDS[0], have = HYBRIDS.filter((x) => standing(app.save, ENTRY[`pair:${x.id}`]).have > 0).length;
  return h("button.panel.fr-dark.weldway", { "aria-label": `Weld bench. Two guns become one. ${have} of ${HYBRIDS.length} made. Open it`, onclick: () => app.go("bench") }, h("span.weldeq", { "aria-hidden": "true" }, art(q.body, 52), h("b", null, "+"), art(q.with, 52), h("b", null, "="), gunArt({ ...plain(q.body), b: q.with }, 66)),
    h("div.r", null, h("div.grow", null, h("h3", null, "Weld bench"), h("p.small", null, `Join two guns into one, for good. A ${small(WEAPONS[q.body].name)} and a ${small(WEAPONS[q.with].name)} make the ${q.name}.`), h("p.small.muted", null, `${have} of ${HYBRIDS.length} pairs made. Your guns and junk are here`)), ic("next", 22)));
}
/** The faces of everyone who came home, and who rides along. Null while the beds are empty. */
function peopleCard(app: App): HTMLElement | null {
  const l = app.save.people, m = mateOf(app), rest = l.filter((p) => p.hurt).length; if (!l.length) return null;
  return h("button.panel.fr-dark.ppcard", { "data-hint": "word:people", onclick: () => app.go("people", "depot"), "aria-label": `People at the depot, ${l.length}. ${m ? `${m.name} rides with you` : "You ride alone"}. Open` }, h("span.pp-faces", null, l.slice(0, 5).map((p) => personFace(p, 40))), h("span.grow", null, h("b", null, `${l.length} ${l.length === 1 ? "person" : "people"} at home`), h("span.small", null, `${m ? `${m.name} rides with you` : "You ride alone"}${rest ? `. ${rest} hurt` : ""}`)), ic("next", 20));
}
/** The way to the landmarks, with a mark when a stage can be paid for. Before their line it only says when they open. */
const toLands = (app: App) => app.save.lineOpen >= LAND_LINE && h("button.side.tiny.tolands", { onclick: () => app.go("landmarks") }, "Landmarks", landReady(app) && h("span.dot", { "aria-label": "A stage is ready" }));
const landsLater = (app: App) => app.save.lineOpen < LAND_LINE && h("p.landlock", null, ic("lock", 20), `Landmarks open at line ${LAND_LINE}. You are on line ${app.save.lineOpen}`);
export function mountDepot(root: HTMLElement, app: App, pick: BuildingId | null = null): void {
  if (aim) { pick = aim; aim = null; }
  const s = app.save, st = app.stage, redo = () => mountDepot(root, app, pick), choose = (id: BuildingId | null) => mountDepot(root, app, id);
  // home points here once, the first time something can be built
  if (!s.told.includes("depot") && DEPOT.some((d) => priced(s, d.id).can)) { s.told.push("depot"); app.persist(); }
  const plate = (id: BuildingId, lone: boolean) => {
    const d = DEPOT.find((x) => x.id === id)!, { lv, c, full, can } = priced(s, id);
    return h("div.panel.bplate", { "data-b": id, class: lone ? "fr-screws lone" : "" },
      h("div.bhead", null, h("div.plate", { class: lv ? `t${Math.min(5, Math.ceil(lv / 2))}` : "t0 none" }, art(`build_${id}`, lone ? 92 : 78, id)), h("div.grow", null, h("h2.withq", null, d.name, mark(`build:${id}`)), h("p.small.muted", null, lv ? `Level ${lv} of ${DEPOT_MAX}` : "Not built"), ticks(lv, DEPOT_MAX)), lone && h("button.iconbtn", { "aria-label": "Close", onclick: () => choose(null) }, ic("close", 20))),
      h("div.nownext", null, h("div", null, h("span", null, "Now"), h("p", null, gives(s, id, lv))), !full && h("div.nx", null, h("span", null, `Level ${lv + 1}`), h("p", null, d.step(lv + 1)))),
      full ? h("p.gold", null, "Fully built") : h("div.buy", null, costs(app, { scrap: c.scrap, bronze: c.bronze, meds: c.meds }), h(lone ? "button.main" : "button.side", { disabled: !can, "aria-label": `${lv ? "Improve" : "Build"} ${d.name}`, onclick: () => void build(root, app, id, redo) }, lv ? "Improve" : "Build")),
      id === "bunkhouse" && [peopleCard(app), helpers(root, app, redo)]);
  };
  if (!st) { screen(root, app, { title: "Depot", sub: "Everything here finishes at once", tab: "depot", extra: toLands(app), purse: true, cls: `depotscr ${again(root, "depot")}` }, nowDo(root, app, redo), shopCard(app), peopleCard(app), h("div.bplates", null, buildOrder(s).map((x) => plate(x.d.id, false))), weldCard(app), lookRack(root, app, "tram", "depot", redo), landsLater(app)); return; }
  // over the 3D depot: a tag on each building, and a plate for the one you tapped
  const pins = h("div.pins", null, DEPOT.map((d) => { const { lv, can } = priced(s, d.id); return h("button.pin", { "data-pin": d.id, "data-hint": `build:${d.id}`, class: `${pick === d.id ? "picked" : ""}${lv ? "" : " bare"}`, style: "visibility:hidden", "aria-label": `${d.name}, ${lv ? `level ${lv}` : "not built"}${can ? ", you can pay for the next level" : ""}`, onclick: () => choose(pick === d.id ? null : d.id) }, h("span.pinname", null, d.name), lv > 0 && h("b.pinlv", null, lv), can && arrow("brass")); }));
  const el = screen(root, app, { title: "Depot", sub: pick ? undefined : "Tap a building", tab: "depot", extra: toLands(app), purse: true, cls: `see depotscr stagey ${pick ? "picking" : ""} ${again(root, "depot")}` }, pins, h("div.air.pass"),
    pick ? plate(pick, true) : [nowDo(root, app, redo), shopCard(app), peopleCard(app), buildList(app, choose), weldCard(app), lookRack(root, app, "tram", "depot", redo), landsLater(app)]);
  st.view("depot", pick ? { focus: pick } : {});
  st.onPick = (id) => { if (el.isConnected && DEPOT.some((d) => d.id === id)) choose(pick === id ? null : (id as BuildingId)); };
  pinned(el, pins, (id) => st.at(id));
}
/** Keeps tags over their places in the 3D set, inside the window and off each other, until the screen is gone. */
function pinned(el: HTMLElement, pins: HTMLElement, at: (id: string) => { x: number; y: number } | null): void {
  const tags = [...pins.children].map((t) => ({ t: t as HTMLElement, id: t.getAttribute("data-pin")!, w: 0, hh: 0 })), W = () => window.innerWidth || 390, H = () => window.innerHeight || 844;
  const put = () => {
    const top = el.querySelector(".purse")?.getBoundingClientRect().bottom || 90, end = H() - 90, box = el.querySelector(".nowdo, .bplate")?.getBoundingClientRect(), low = Math.min(end, box?.top || H()), side = box?.right || W(); // beside the plates of a wide window tags may stand lower
    const seen = tags.map((q) => ({ ...q, p: at(q.id) })).filter((q) => { if (!q.p) q.t.style.visibility = "hidden"; return q.p; }).sort((a, b) => a.p!.y - b.p!.y), done: { x: number; y: number; w: number; hh: number }[] = [];
    for (const q of seen) {
      const w = q.t.offsetWidth || 120, hh = q.t.offsetHeight || 48, x = Math.max(w / 2 + 6, Math.min(W() - w / 2 - 6, q.p!.x)); let y = Math.max(top + hh + 4, q.p!.y);
      for (const o of done) if (Math.abs(o.x - x) < (o.w + w) / 2 + 4 && y - hh < o.y + 4 && y > o.y - o.hh) y = o.y + hh + 4;
      done.push({ x, y, w, hh }); q.t.style.transform = `translate(${(x - w / 2).toFixed(1)}px, ${(y - hh).toFixed(1)}px)`; q.t.style.visibility = y > (x - w / 2 > side ? end : low) ? "hidden" : "visible";
    }
  };
  const frame = typeof requestAnimationFrame === "function" ? (f: () => void) => void requestAnimationFrame(f) : (f: () => void) => void setTimeout(f, 100);
  const loop = () => { if (!pins.isConnected) return; put(); frame(loop); };
  put(); frame(loop);
}

// ------------------------------------------------------------------ ringers
export function mountRingers(root: HTMLElement, app: App, id: RingerId = app.save.ringer): void {
  const s = app.save, st = app.stage, r = RINGERS[id], own = s.ringersOwned.includes(id), x = levelFromXp(s.ringerXp[id]), on = s.ringer === id, k = RINGER_IDS.indexOf(id), top = Math.max(...Object.values(s.ringerXp)), to = (q: RingerId) => mountRingers(root, app, q), side = (d: number) => to(RINGER_IDS[(k + d + RINGER_IDS.length) % RINGER_IDS.length]);
  const swipe = drag(h("div.mid.air", { "aria-hidden": "true" }, st ? null : h("span", { class: own ? "" : "gshut" }, art(`ringer_${id}`, 260, "person"))), () => {}, (t) => { if (!st && Math.abs(t) > 45) side(t < 0 ? 1 : -1); });
  // with a 3D set main.ts turns the character with a drag, so a quick swipe on the name changes who is shown
  const name = drag(h("div.rname", null, h("h2.withq", null, r.name, mark(`ringer:${id}`)), h("p.small", null, r.line)), () => {}, (t) => { if (Math.abs(t) > 40) side(t < 0 ? 1 : -1); });
  screen(root, app, { title: "Ringers", back: "home", tab: "home", cls: `see ringscr ${again(root, "ring")}` },
    h("div.parade", null, h("button.iconbtn", { "aria-label": "Previous Ringer", onclick: () => side(-1) }, ic("back", 22)), swipe, h("button.iconbtn", { "aria-label": "Next Ringer", onclick: () => side(1) }, ic("next", 22))),
    h("div.panel.fr-screws.rpanel", null, name, h("p.trait", null, r.trait),
      h("div.kitrow", null, h("div", null, why(`tool:${r.weapon}`, "plate t0", art(r.weapon, 50)), h("span", null, WEAPONS[r.weapon].name)), h("div", null, why(`bell:${r.bell}`, "plate t0", art(r.bell, 50)), h("span", null, BELLS[r.bell].name)), own && h("div.rpow", null, h("b", null, n(power(s, app.hall, id))), h("span", null, "Power"))),
      own ? [h("div.sethead.rlv", null, h("h3.withq", null, `Level ${x.lv}`, mark("word:level")), h("span.small.muted", null, x.lv < 60 ? `Trait grows at level ${Math.min(60, (Math.floor(x.lv / 10) + 1) * 10)}` : "At full strength")), bar(x.need ? x.into / x.need : 1, "b", `Level ${x.lv}`), s.ringerXp[id] < top * 0.9 && h("p.small.good", null, "Earns double experience until close to your best")] : null,
      on ? h("p.riding", null, ic("check", 22), "Riding now") : own ? h("button.main", { onclick: async () => { if (await change(root, app, `${r.name} is ready`, () => to(id), "ringer", id)) app.stage?.play("cheer", id); } }, `Ride as ${r.name}`) : h("p.riding.locked", null, ic("lock", 22), `Joins when you open line ${RINGER_AT[id]}. You are on line ${s.lineOpen}`)),
    h("div.faces", { role: "group", "aria-label": "Ringers" }, RINGER_IDS.map((q) => h("button.plate", { class: `${q === id ? "t3 picked" : "t0"}`, "aria-pressed": q === id, "aria-label": `${RINGERS[q].name}${s.ringersOwned.includes(q) ? "" : ", not here yet"}`, onclick: () => to(q) }, h("span", { class: s.ringersOwned.includes(q) ? "" : "gshut" }, art(`face_${q}`, 64, "person")), !s.ringersOwned.includes(q) && h("span.lockb", null, ic("lock", 16)), s.ringer === q && h("span.tickb", null, ic("check", 14))))),
    lookRack(root, app, "outfit", "ringers", () => to(id), id));
  st?.view("ringers", { ringer: id, focus: id });
  if (st) st.onPick = (q) => { if (root.querySelector(".s-ring") && (RINGER_IDS as string[]).includes(q)) to(q as RingerId); };
}
export type { SlotId };
