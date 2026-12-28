/** The Ringers: all ten faces on one screen, and for the one looked at how they play, their big move and what brings them here. */
import "../look-ringers.css";
import { BELLS, RINGERS, RINGER_IDS, WEAPONS, type RingerId } from "../../core/data";
import { levelFromXp, power } from "../../core/meta";
import { canTry, EVEN, HARD, isSold, nextRider, PLAYS, priceOf, wayTo } from "../../core/ringers";
import { canSwitch, switchRinger, type Run } from "../../core/route";
import { mark, why } from "../tips";
import type { App } from "./app";
import { again } from "./depot";
import { art, bar, change, drag, h, ic, n, screen } from "./dom";
import { lookRack } from "./wardrobe";

/** One face in a row of them. Shared by every screen that shows all ten. */
export const faceButton = (app: App, q: RingerId, picked: boolean, go: (q: RingerId) => void): HTMLElement => { const s = app.save, own = s.ringersOwned.includes(q); return h("button.plate", { class: `${picked ? "t3 picked" : "t0"}`, "aria-pressed": picked, "aria-label": `${RINGERS[q].name}${own ? "" : isSold(q) ? ", not on sale yet" : ", not here yet"}`, onclick: () => go(q) }, h("span", { class: own ? "" : "gshut" }, art(`face_${q}`, 64, "person")), !own && h("span.lockb", null, ic(isSold(q) ? "store" : "lock", 16)), s.ringer === q && h("span.tickb", null, ic("check", 14)), h("i.fname", null, RINGERS[q].name)); };

/** A ride that waits between two stops while someone takes over. */
export interface Tram { run: Run; back: () => void }
export function mountRingers(root: HTMLElement, app: App, id: RingerId = app.save.trial ?? app.save.ringer, tram?: Tram): void {
  const s = app.save, st = app.stage, r = RINGERS[id], p = PLAYS[id], own = s.ringersOwned.includes(id), x = levelFromXp(s.ringerXp[id]), on = tram ? tram.run.ringer === id : s.ringer === id && !s.trial, k = RINGER_IDS.indexOf(id), top = Math.max(...Object.values(s.ringerXp)), to = (q: RingerId) => mountRingers(root, app, q, tram), side = (d: number) => to(RINGER_IDS[(k + d + RINGER_IDS.length) % RINGER_IDS.length]), way = wayTo(s, id);
  const swipe = drag(h("div.mid.air", { "aria-hidden": "true" }, st ? null : h("span", { class: own ? "" : "gshut" }, art(`ringer_${id}`, 260, "person"))), () => {}, (t) => { if (!st && Math.abs(t) > 45) side(t < 0 ? 1 : -1); });
  // with a 3D set main.ts turns the character with a drag, so a quick swipe on the name changes who is shown
  const name = drag(h("div.rname", null, h("h2.withq", null, r.name, mark(`ringer:${id}`)), h("p.small", null, r.line), !own && h("p.rway", null, ic(way.cents ? "store" : "lock", 16), way.cents ? `${priceOf(way.cents)}. ${way.now}` : way.now.startsWith("You") ? way.text : way.now)), () => {}, (t) => { if (Math.abs(t) > 40) side(t < 0 ? 1 : -1); });
  /** on the tram: hand over, then back to the tickets. Whoever takes over is also who stands at the depot afterwards */
  const takeOver = async () => { const bad = switchRinger(tram!.run, s, app.hall, id); if (bad) return app.toast(bad); app.sound?.("uiconfirm"); await change(root, app, `${r.name} takes over`, tram!.back, "ringer", id); };
  const ride = async () => { if (await change(root, app, `${r.name} is ready`, () => to(id), "ringer", id)) app.stage?.play("cheer", id); };
  const foot = on ? h("p.riding", null, ic("check", 22), "Riding now") : own ? h("button.main", { onclick: () => void (tram ? takeOver() : ride()) }, tram ? `Switch to ${r.name}` : `Ride as ${r.name}`, tram && h("small.swpow", null, `${n(power(s, app.hall, id))} Power, now ${n(power(s, app.hall, tram.run.ringer))}`))
    : way.cents ? h("div.rsold", null, h("div.rtag", null, h("b", null, priceOf(way.cents)), h("span", null, way.now)), h("p.small", null, EVEN),
      s.trial === id ? [h("p.riding", null, ic("check", 22), "On your next line ride"), h("button.side", { onclick: () => void ride0() }, `Ride as ${RINGERS[s.ringer].name} after all`)]
        : canTry(s, id) && !tram ? h("button.main", { onclick: () => void change(root, app, `${r.name} rides once, on your next line ride`, () => to(id), "trial", id) }, "Try for one ride") : h("p.small.muted", null, canTry(s, id) ? "You can try them for one ride. Ask at the depot, before a line ride" : "You have had your free ride together"))
    : h("div.rjoin", null, h("p.riding.locked", null, ic("lock", 22), way.text), bar(way.have / way.of, "b", way.now), h("p.small", null, way.now));
  const ride0 = () => change(root, app, `${RINGERS[s.ringer].name} is ready`, () => to(id), "ringer", s.ringer);
  screen(root, app, { title: "Switch character", sub: tram ? "Guns, finds and wounds stay" : undefined, ...(tram ? { lead: h("button.iconbtn", { onclick: tram.back, "aria-label": "Back to your tickets" }, ic("back", 22)) } : { back: "home" as const, tab: "home" as const }), cls: `see ringscr ${again(root, "ring")}` },
    h("div.parade", { "data-win": true }, h("button.iconbtn", { "aria-label": "Previous Ringer", onclick: () => side(-1) }, ic("back", 22)), swipe, h("button.iconbtn", { "aria-label": "Next Ringer", onclick: () => side(1) }, ic("next", 22))),
    h("div.faces.ten", { role: "group", "aria-label": "Ringers" }, RINGER_IDS.map((q) => faceButton(app, q, q === id, to))),
    h("div.panel.fr-screws.rpanel", null, h("div.rhead", null, name, h("span.rhard", { "aria-label": HARD[p.hard] }, h("i", { "aria-hidden": "true" }, [1, 2, 3].map((i) => h("b", { class: i <= p.hard ? "on" : "" }))), HARD[p.hard])),
      h("p.trait", null, r.trait), h("p.rlike", null, p.like),
      h("div.rmid", null, h("div.rfoot", null, foot),
        h("div.rbig", null, h("span.plate.t0", null, art(p.pic, 50, "bell")), h("div.grow", null, h("b", null, h("i", null, "Big move"), p.big), h("p.small", null, p.bigLine)))),
      own ? [h("div.sethead.rlv", null, h("h3.withq", null, `Level ${x.lv}`, mark("word:level")), h("span.small.muted", null, x.lv < 60 ? `${p.grow} at level ${Math.min(60, (Math.floor(x.lv / 10) + 1) * 10)}` : "At full strength")), bar(x.need ? x.into / x.need : 1, "b", `Level ${x.lv}`), s.ringerXp[id] < top * 0.9 && h("p.small.good", null, "Earns double experience until close to your best")] : null,
      h("div.kitrow", null, h("div", null, why(`tool:${r.weapon}`, "plate t0", art(r.weapon, 50, r.weapon)), h("span", null, WEAPONS[r.weapon].name)), h("div", null, why(`bell:${r.bell}`, "plate t0", art(r.bell, 50)), h("span", null, BELLS[r.bell].name)), own && h("div.rpow", null, h("b", null, n(power(s, app.hall, id))), h("span", null, "Power")))),
    tram ? null : lookRack(root, app, "outfit", "ringers", () => to(id), id));
  { const row = root.querySelector<HTMLElement>(".faces.ten"), x = row?.querySelector<HTMLElement>(".picked"); if (row && x) row.scrollLeft = x.offsetLeft - (row.clientWidth - x.offsetWidth) / 2; } // on a short phone the faces are one row that slides
  st?.view("ringers", { ringer: id, focus: id });
  if (st) st.onPick = (q) => { if (root.querySelector(".s-ring") && (RINGER_IDS as string[]).includes(q)) to(q as RingerId); };
}
/** On the tickets between stops: who rides now, and the way to change it. */
export function riderChip(run: Run, open: () => void): HTMLElement | null { return canSwitch(run) ? h("button.swapper", { onclick: open, "aria-label": `Riding as ${RINGERS[run.ringer].name}. Switch character` }, h("span.coin.pface", { style: "width:40px;height:40px" }, art(`face_${run.ringer}`, 40, "person")), h("span.grow", null, h("small", null, "Riding as"), h("b", null, RINGERS[run.ringer].name)), h("span.sw", null, ic("swap", 20), "Switch")) : null; }
/** Beside the ride button while a free ride is set up: who rides, and the way to change it. */
export function guestChip(app: App): HTMLElement | null { const s = app.save, id = nextRider(s); return id === s.ringer ? null : h("button.matechip", { "data-hint": `ringer:${id}`, onclick: () => app.go("ringers", id), "aria-label": `${RINGERS[id].name} rides once, on the next line ride. Change` }, h("span.coin.pface", { style: "width:34px;height:34px" }, art(`face_${id}`, 34, "person")), h("span", null, h("small", null, "One ride as"), h("b", null, RINGERS[id].name))); }
