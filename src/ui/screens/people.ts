/** Everyone who came home, what they can do, and who rides along. Also the small face and the chip that other screens show. */
import { PEOPLE_ROOM, PERSON_MAX, personNeed, TRADES, type Person } from "../../core/people";
import { part } from "../../play/art";
import "../look-bench.css";
import { mark } from "../tips";
import type { App } from "./app";
import { art, bar, change, h, ic, screen } from "./dom";

/** a person's picture: how their trade dresses them in the street */
export function personFace(p: Pick<Person, "trade">, size: number): HTMLElement { return h("span.coin.pface", { style: `width:${size}px;height:${size}px` }, art(`mate_${p.trade}`, size, "person")); }
/** what a trade works with, as a picture */
export const tradeArt = (t: Person["trade"], size: number): HTMLElement => { const p = TRADES[t].pic; return p === "scope" ? part("scope", size) : p === "junk" ? part("chain", size) : art(p, size, "person"); };
/** Who rides along now, or null when nobody can. */
export const mateOf = (app: App): Person | null => app.save.people.find((p) => p.id === app.save.mate && !p.hurt) ?? null;
/** The one who would help most of those who could come and are not coming. */
export const freeHand = (app: App): Person | null => (mateOf(app) ? null : [...app.save.people].filter((p) => !p.hurt).sort((a, b) => b.lv - a.lv)[0] ?? null);
/** A small face and a few words, the way to the people. Null while nobody has come home. */
export function mateChip(app: App, cls = ""): HTMLElement | null {
  if (!app.save.people.length) return null; const m = mateOf(app);
  return h("button.matechip", { class: `${cls}${m ? "" : " alone"}`, "data-hint": "word:mate", onclick: () => app.go("people"), "aria-label": m ? `${m.name}, ${TRADES[m.trade].name.toLowerCase()}, rides with you. Change` : "You ride alone. Choose who comes along" }, m ? personFace(m, 34) : h("span.coin.pface", { style: "width:34px;height:34px" }, ic("person", 20)), h("span", null, h("small", null, m ? "With" : "You ride"), h("b", null, m ? m.name : "alone")));
}

export function mountPeople(root: HTMLElement, app: App, from?: unknown): void {
  const s = app.save, was = !!root.querySelector(".peoplescr"), redo = () => mountPeople(root, app, from), now = mateOf(app), list = [...s.people].sort((a, b) => Number(b.id === s.mate) - Number(a.id === s.mate) || Number(a.hurt) - Number(b.hurt) || b.lv - a.lv || a.id - b.id);
  const choose = async (id: number, name: string) => { const at = (document.activeElement as HTMLElement | null)?.dataset?.b; if (await change(root, app, id ? `${name} rides with you` : "You ride alone", redo, "mate", id)) app.sound?.("rally", { vol: 0.5 }); if (at) root.querySelector<HTMLElement>(`[data-b="${at}"]`)?.focus?.({ preventScroll: true }); };
  const row = (p: Person) => { const on = now?.id === p.id, t = TRADES[p.trade], top = p.lv >= PERSON_MAX, need = personNeed(p.lv), left = need - p.xp;
    return h("button.pp", { class: `${on ? "on" : ""}${p.hurt ? " hurt" : ""}`, "data-b": `p${p.id}`, "data-hint": `trade:${p.trade}`, "aria-pressed": String(on), disabled: p.hurt, onclick: () => void choose(on ? 0 : p.id, p.name), "aria-label": `${p.name}, ${t.name.toLowerCase()}, level ${p.lv}. ${t.line}. ${p.hurt ? "Hurt, and sits out the next ride" : on ? "Rides with you. Press to leave them home" : "Press to take them along"}` },
      personFace(p, 58), h("span.grow", null, h("span.pp-name", null, h("b", null, p.name), h("i", null, `${t.name}, level ${p.lv}`)), h("span.pp-line", null, t.line), h("span.pp-num", null, t.at(p.lv)), top ? h("small", null, "At the top level") : [bar(p.xp / need, "b", `${left} more ${left === 1 ? "stop" : "stops"} to level ${p.lv + 1}`), h("small", null, `${left} more ${left === 1 ? "stop" : "stops"} together to level ${p.lv + 1}`)]),
      h("span.pp-side", null, tradeArt(p.trade, 40), p.hurt ? h("span.pp-tag.rest", null, "Hurt") : on ? h("span.pp-tag.yes", null, ic("check", 16), "Riding") : h("span.pp-tag", null, "Bring"))); };
  screen(root, app, { title: "Bunkhouse", sub: s.people.length ? `${s.people.length} of ${PEOPLE_ROOM} beds taken` : undefined, why: "word:people", back: from === "depot" ? "depot" : "home", tab: from === "depot" ? "depot" : "home", cls: `see peoplescr${was ? " again" : ""}` },
    s.people.length ? [h("p.pp-how", null, "One of them can ride with you. They help at every stop and learn as they go. If they fall, they rest for one ride.", mark("word:mate")),
      h("div.pp-list", null, list.map(row), h("button.pp.solo", { class: now ? "" : "on", "data-b": "p0", "aria-pressed": String(!now), onclick: () => { if (now) void choose(0, ""); } }, h("span.coin.pface", { style: "width:58px;height:58px" }, ic("person", 30)), h("span.grow", null, h("span.pp-name", null, h("b", null, "Ride alone")), h("span.pp-line", null, "Nobody to look after")), h("span.pp-side", null, h("span.pp-tag", { class: now ? "" : "yes" }, now ? "Choose" : [ic("check", 16), "Chosen"]))))]
      : h("div.panel.fr-screws.pp-none", null, art("build_bunkhouse", 120, "bunkhouse"), h("h3", null, "The beds are empty"), h("p", null, "People you save at a stop come home with you when it is cleared. Each has a trade, and one can ride along."), h("button.main", { onclick: () => app.go("home") }, "Go for a ride")));
  app.stage?.view("depot", { focus: "bunkhouse" });
}
