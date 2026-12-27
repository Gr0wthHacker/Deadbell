import { BELLS, GADGETS, RINGERS, RINGER_IDS, WEAPONS, type BellId, type WeaponId } from "../../core/data";
import { itemName, levelCap, levelCost, refineCost, salvageValue, setCounts, SETS, SLOTS, slotName, tierCost, TIERS, SLOT_IDS, type Item, type SlotId } from "../../core/gear";
import { Act, DEPOT, DEPOT_MAX, depotCost, gadgetPool, HELPERS, helperSlots, item, levelFromXp, masteryFrom, power, RINGER_AT, type Save } from "../../core/meta";
import type { Change, ChangeArg } from "../../core/boards";
import type { App } from "./app";
import { bar, change, h, ic, n, screen, ticks } from "./dom";

const copy = (s: Save): Save => JSON.parse(JSON.stringify(s));
/** Power gained by a change, tried on a copy. */
export function gain(app: App, f: (s: Save) => string): number { const c = copy(app.save); f(c); return power(c, app.hall) - power(app.save, app.hall); }
const glyph = (it: Item) => it.kind || it.slot;
const tierStyle = (it: Item | null) => (it ? `--tier:${TIERS[it.tier].color}` : "");

export function mountGear(root: HTMLElement, app: App): void {
  const s = app.save, worn = SLOT_IDS.map((x) => item(s, x)), sets = Object.entries(setCounts(worn)).filter(([, c]) => c! >= 2), wornIds = new Set(Object.values(s.equipped));
  const spare = s.items.filter((i) => !wornIds.has(i.id)).sort((a, b) => b.tier - a.tier || b.lv - a.lv);
  screen(root, app, { title: "Gear", sub: `${n(power(s, app.hall))} Power`, tab: "gear", purse: true },
    h("div.gap"),
    h("div.slots", null, SLOTS.map((d) => {
      const it = item(s, d.id), better = spare.find((x) => x.slot === d.id && gain(app, (c) => Act.equip(c, x.id)) > 0), can = it && it.lv < levelCap(it.tier) && s.scrap >= levelCost(it.lv, app.hall.discount), raise = it && it.lv >= levelCap(it.tier) && it.tier < 5;
      return h("button.slot", { style: tierStyle(it), onclick: () => (it ? app.go("item", it.id) : better ? app.go("item", better.id) : app.toast(`Pick a route card that pays a ${d.name.toLowerCase()}`)) },
        h("div.r", null, ic(it ? glyph(it) : d.id, 28), h("div.grow", null, h("h3", null, d.name), h("p.small.muted", null, it ? `Level ${it.lv} of ${levelCap(it.tier)}` : "Empty"))),
        h("p", { style: "margin-top:6px" }, it ? itemName(it) : d.does), h("p.up", null, better ? "A better one is in your bag" : can ? "Can level up" : raise ? "Ready for a new tier" : ""));
    })),
    sets.length > 0 && [h("h2", null, "Set bonuses"), h("div.rows", null, sets.map(([id, c]) => { const d = SETS[id as keyof typeof SETS]; return h("div", null, h("div.grow", null, h("h3", null, `${d.name}, ${c} pieces`), h("p.small.good", null, d.two), h("p.small", { class: c! >= 4 ? "good" : "muted" }, c! >= 4 ? d.four : `At four: ${d.four}`))); }))],
    h("h2", null, spare.length ? `In your bag (${spare.length})` : "Your bag is empty"),
    spare.length ? h("div.rows", null, spare.slice(0, 40).map((it) => { const g = gain(app, (c) => Act.equip(c, it.id)); return h("button", { onclick: () => app.go("item", it.id) }, h("div.plate.t", { style: tierStyle(it) }, ic(glyph(it))), h("div.grow", null, h("h3", null, itemName(it)), h("p.small.muted", null, `${slotName(it.slot)}, level ${it.lv}. ${SETS[it.set].name} set`)), h("div.right.small", { class: g > 0 ? "good" : "muted" }, g > 0 ? `+${g} Power` : "Weaker")); })) : h("p.note", { style: "margin-top:0" }, "Every cleared stop pays one item. The route card shows which slot."),
    spare.length > 3 && h("div.act", null, h("button.side", { style: "width:100%", onclick: () => { const weak = spare.filter((i) => gain(app, (c) => Act.equip(c, i.id)) <= 0 && i.tier <= (item(s, i.slot)?.tier ?? -1)); const v = weak.reduce((a, i) => a + salvageValue(i), 0); if (!weak.length) return app.toast("Nothing here is weaker than what you wear"); void change(root, app, `${weak.length} ${weak.length === 1 ? "item" : "items"} became ${n(v)} scrap`, () => mountGear(root, app), "salvageAll", ...weak.map((i) => i.id)); } }, "Break down everything weaker")),
    h("h2", null, "Gadget"),
    h("div.rows", null, gadgetPool(s).map((g) => h("button", { class: s.gadget === g ? "on" : "", "aria-pressed": s.gadget === g, onclick: () => void change(root, app, `Carrying the ${GADGETS[g].name}`, () => mountGear(root, app), "gadget", g) }, h("div.plate", null, ic(g)), h("div.grow", null, h("h3", null, GADGETS[g].name), h("p.small.muted", null, GADGETS[g].line)), s.gadget === g ? ic("check", 22, "Carried") : null))),
    h("p.note", null, "More gadgets turn up as you open lines."));
}

export function mountItem(root: HTMLElement, app: App, id: number): void {
  const s = app.save, it = s.items.find((i) => i.id === id);
  if (!it) return mountGear(root, app);
  const worn = item(s, it.slot), on = worn === it, d = app.hall.discount, cap = levelCap(it.tier), redo = () => mountItem(root, app, it.id), max = it.lv >= cap;
  const eq = gain(app, (c) => Act.equip(c, it.id)), one = gain(app, (c) => (Act.equip(c, it.id), Act.levelItem(c, it.id, 1, app.hall))) - eq;
  let tenCost = 0, ten = 0; for (let l = it.lv; l < cap && ten < 10 && tenCost + levelCost(l, d) <= s.scrap; l++) { tenCost += levelCost(l, d); ten++; }
  const tc = tierCost(it.tier, d), rc = refineCost(it.refine, d), w = it.slot === "tool" || it.slot === "tool2" ? WEAPONS[it.kind as WeaponId] : null, b = it.slot === "bell" ? BELLS[it.kind as BellId] : null, mast = w ? masteryFrom(s.mastery[w.id] ?? 0) : null;
  const step = (good: string, name: Change, ...args: ChangeArg[]) => void change(root, app, good, redo, name, ...args);
  const main = !on ? h("button.main", { onclick: () => step(`${itemName(it)} equipped`, "equip", it.id) }, eq >= 0 ? `Equip, +${eq} Power` : `Equip, ${eq} Power`)
    : !max ? h("button.main", { disabled: s.scrap < levelCost(it.lv, d), onclick: () => step(`Level ${it.lv + 1}`, "levelItem", it.id, 1) }, `Level up for ${n(levelCost(it.lv, d))} scrap`)
    : it.tier < 5 ? h("button.main", { disabled: s.bronze < tc.bronze || s.cores < tc.cores, onclick: () => step(`Now ${TIERS[it.tier + 1].name}`, "raiseTier", it.id) }, `Raise to ${TIERS[it.tier + 1].name}`)
    : h("button.main", { disabled: s.scrap < rc.scrap || s.bronze < rc.bronze, onclick: () => step(`Refined to ${it.refine + 1}`, "refine", it.id) }, "Refine, 1.5% stronger");
  screen(root, app, { title: itemName(it), sub: `${slotName(it.slot)}${on ? ", equipped" : ""}`, back: "gear", tab: "gear", purse: true },
    h("div.gap"),
    h("div.panel", { style: `border-left:4px solid ${TIERS[it.tier].color}` }, h("div", { style: "display:flex;gap:14px;align-items:center" }, ic(glyph(it), 52), h("div.grow", null, h("h2", { style: "margin:0" }, `Level ${it.lv}${it.refine ? `, refined ${it.refine}` : ""}`), h("p.muted.small", null, max ? (it.tier < 5 ? `${TIERS[it.tier].name} stops here. Raise the tier to go on` : "Top level") : `${TIERS[it.tier].name} goes to level ${cap}`))), bar(it.lv / cap, "b"),
      h("p", { style: "margin-top:12px" }, w ? `${w.line}. Heard ${w.noise} meters away.` : b ? `${b.line}. Reaches ${b.reach} meters.` : SLOTS.find((x) => x.id === it.slot)!.does + "."), mast && h("p.small.muted", null, `Mastery ${mast.rank} of 20. Use it to improve it`)),
    h("div.act", null, main, on && !max && h("p.note", { style: "margin:8px 0 0" }, `Adds ${one} Power.${s.scrap < levelCost(it.lv, d) ? ` You need ${n(levelCost(it.lv, d) - s.scrap)} more scrap` : ""}`), on && max && it.tier < 5 && h("p.note", { style: "margin:8px 0 0" }, `Costs ${tc.bronze} bronze and ${tc.cores} boss ${tc.cores === 1 ? "core" : "cores"}. It always works. Cores come from the terminus boss`), on && max && it.tier === 5 && h("p.note", { style: "margin:8px 0 0" }, `Costs ${n(rc.scrap)} scrap and ${n(rc.bronze)} bronze. It always works`)),
    on && ten > 1 && h("div.act", null, h("button.side", { style: "width:100%", onclick: () => step(`Level ${it.lv + ten}`, "levelItem", it.id, ten) }, `Level up ${ten} times for ${n(tenCost)} scrap`)),
    h("h2", null, `${SETS[it.set].name} set`), h("div.panel", null, (() => { const c = setCounts(SLOT_IDS.map((x) => item(s, x)))[it.set] ?? 0; return [h("p", { class: c >= 2 ? "good" : "muted" }, `Two pieces: ${SETS[it.set].two}`), h("p", { class: c >= 4 ? "good" : "muted" }, `Four pieces: ${SETS[it.set].four}`), h("p.small.muted", { style: "margin-top:6px" }, `You wear ${c}`)]; })()),
    !on && [worn && h("div.act", null, h("button.side", { style: "width:100%", onclick: () => step("Level moved across", "move", worn.id, it.id) }, `Move level ${worn.lv} here from your ${itemName(worn)}`), h("p.note", { style: "margin:8px 0 0" }, "The old item is used up. Nothing you spent is lost.")),
      h("div.act", null, h("button.side.danger", { style: "width:100%", onclick: () => void change(root, app, `${n(salvageValue(it))} scrap back`, () => app.go("gear"), "salvage", it.id) }, `Break down for ${n(salvageValue(it))} scrap`))]);
}

export function mountDepot(root: HTMLElement, app: App): void {
  const s = app.save, slots = helperSlots(s), home = HELPERS.filter((x) => s.rescued >= x.at), nextHelp = HELPERS.find((x) => s.rescued < x.at);
  screen(root, app, { title: "Terminus Nine", sub: "Your depot. Everything here finishes at once", tab: "depot", purse: true },
    h("div.gap"),
    h("div.rows", null, DEPOT.map((d) => {
      const lv = s.depot[d.id], c = depotCost(d.id, lv + 1), full = lv >= DEPOT_MAX, can = !full && s.scrap >= c.scrap && s.bronze >= c.bronze && s.meds >= c.meds, short = full ? "" : [s.scrap < c.scrap && `${n(c.scrap - s.scrap)} scrap`, s.bronze < c.bronze && `${n(c.bronze - s.bronze)} bronze`, s.meds < c.meds && `${n(c.meds - s.meds)} medicine`].filter(Boolean).join(", ");
      return h("div.fold", { style: "align-items:flex-start;--w:165px" }, h("div.plate", null, ic(d.id)), h("div.grow", null, h("h3", null, d.name), h("p.small.muted", null, lv ? `Level ${lv}. ${d.does}` : `Not built. ${d.does}`), ticks(lv, DEPOT_MAX), !full && h("p.small.good", { style: "margin-top:7px" }, `Next: ${d.step(lv + 1)}`), !full && h("p.small", null, `Costs ${n(c.scrap)} scrap, ${n(c.bronze)} bronze${c.meds ? `, ${n(c.meds)} medicine` : ""}`), short && h("p.small.bad", null, `Need ${short} more`)), full ? h("span.small.muted", null, "Complete") : h("button.side", { disabled: !can, onclick: () => void change(root, app, `${d.name} is level ${lv + 1}`, () => mountDepot(root, app), "build", d.id), "aria-label": `${lv ? "Improve" : "Build"} ${d.name}` }, lv ? "Improve" : "Build"));
    })),
    h("h2", null, "Bunkhouse"),
    h("p.note", { style: "margin:0 16px 10px" }, slots ? `${s.helpers.length} of ${slots} helping. ${n(s.rescued)} survivors brought home.` : `Build the Bunkhouse so rescued people can help. ${n(s.rescued)} brought home so far.`),
    home.length > 0 && h("div.rows", null, home.map((x) => { const on = s.helpers.includes(x.id); return h("button", { class: on ? "on" : "", "aria-pressed": on, onclick: () => void change(root, app, on ? `${x.name} is resting` : `${x.name} is helping`, () => mountDepot(root, app), "helper", x.id) }, h("div.plate", null, ic("person")), h("div.grow", null, h("h3", null, x.name), h("p.small.muted", null, x.line)), on ? ic("check", 22, "Helping") : h("span.small.muted", null, "Resting")); })),
    nextHelp && h("p.note", null, `Next to arrive: ${nextHelp.name}, after ${nextHelp.at} survivors.`));
}

export function mountRingers(root: HTMLElement, app: App): void {
  const s = app.save, top = Math.max(...Object.values(s.ringerXp));
  screen(root, app, { title: "Ringers", sub: "Each one levels up by riding", back: "home", tab: "home" },
    RINGER_IDS.map((id) => {
      const r = RINGERS[id], own = s.ringersOwned.includes(id), x = levelFromXp(s.ringerXp[id]), on = s.ringer === id, next = Math.min(60, (Math.floor(x.lv / 10) + 1) * 10);
      return h("div.panel", { style: on ? "outline:2px solid #d99a4e" : "" }, h("div", { style: "display:flex;gap:12px;align-items:center" }, h("div.plate", null, ic(own ? "person" : "lock")), h("div.grow", null, h("h2", { style: "margin:0" }, r.name), h("p.small.muted", null, r.line)), own && h("div.right", null, h("div.num", null, `Level ${x.lv}`), h("div.small.muted", null, `${n(power(s, app.hall, id))} Power`))),
        h("p", { style: "margin:10px 0 0" }, r.trait), own && h("p.small.muted", null, x.lv < 60 ? `Grows stronger at level ${next}` : "At full strength"), own && bar(x.need ? x.into / x.need : 1, "b"),
        own && s.ringerXp[id] < top * 0.9 && h("p.small.good", { style: "margin-top:8px" }, "Earns double experience until level with your best"),
        h("div", { style: "margin-top:12px" }, on ? h("p.gold.num", null, "Riding now") : own ? h("button.side", { style: "width:100%", onclick: () => void change(root, app, `${r.name} is ready`, () => mountRingers(root, app), "ringer", id) }, `Ride as ${r.name}`) : h("p.muted", null, `Joins when you open line ${RINGER_AT[id]}`)));
    }));
}
export type { SlotId };
