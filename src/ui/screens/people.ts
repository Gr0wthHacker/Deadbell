/** Everyone who came home, what they can do, and who rides along. Also the small faces and the chip that other screens show. */
import { crewOf, crewSlots } from "../../core/meta";
import { BELLHOP, CREW_AT, GUNNER, HAULER, LOOKOUT, MEDIC, PEOPLE_ROOM, PERSON_MAX, personNeed, SAME_TRADE, TRADES, type Person, type TradeId } from "../../core/people";
import { canCrew, crewNow, swapCrew, type Run } from "../../core/route";
import { part } from "../../play/art";
import "../look-bench.css";
import "../look-crew.css";
import { mark } from "../tips";
import type { App } from "./app";
import { art, bar, h, ic, kick, screen, still } from "./dom";

/** a small sign for each trade, for a corner of a face */
const SIGN: Record<TradeId, string> = { gunner: "damage", medic: "heart", lookout: "map", hauler: "bag", bellhop: "hand" };
/** A person's own face, with their trade as a small sign on its edge. While there is no portrait, their trade's picture stands in. */
export function personFace(p: Pick<Person, "trade"> & { look?: string }, size: number, sign = true): HTMLElement {
  const k = p.look ? `town_${p.look.slice(-1)}` : "", f = art(k || `mate_${p.trade}`, size, "person"); if (k && f.tagName === "IMG") f.onerror = () => f.replaceWith(art(`mate_${p.trade}`, size, "person"));
  const b = Math.max(16, Math.round(size * 0.4)); return h("span.pfw", { style: `width:${size}px;height:${size}px` }, h("span.coin.pface", { style: `width:${size}px;height:${size}px` }, f), sign && h("i.psign", { class: p.trade, "aria-hidden": "true", style: `width:${b}px;height:${b}px` }, ic(SIGN[p.trade], Math.round(b * 0.74))));
}
/** what a trade works with, as a picture */
export const tradeArt = (t: Person["trade"], size: number): HTMLElement => { const p = TRADES[t].pic; return p === "scope" ? part("scope", size) : p === "junk" ? part("chain", size) : art(p, size, "person"); };
/** "Ada", "Ada and Kit", "Ada, Kit and Hugo" */
export const namesOf = (l: readonly { name: string }[]): string => (l.length < 2 ? l[0]?.name ?? "" : `${l.slice(0, -1).map((p) => p.name).join(", ")} and ${l[l.length - 1].name}`);
const verb = (l: readonly unknown[], one: string, more: string) => (l.length === 1 ? one : more);
/** "Ada and Kit ride with you", or that you ride alone */
export const crewSay = (l: readonly { name: string }[]): string => (l.length ? `${namesOf(l)} ${verb(l, "rides", "ride")} with you` : "You ride alone");
/** The one who would help most of those who could come, while a place on the tram is free. */
export const freeHand = (app: App): Person | null => { const c = crewOf(app.save); return c.length >= crewSlots(app.save) ? null : [...app.save.people].filter((p) => !p.hurt && !c.includes(p)).sort((a, b) => Number(c.some((q) => q.trade === a.trade)) - Number(c.some((q) => q.trade === b.trade)) || b.lv - a.lv)[0] ?? null; };
/** What someone adds in the street, less when others of their trade are along already. */
export function tradeNow(t: TradeId, lv: number, same: number): string {
  const k = SAME_TRADE ** same, n1 = (x: number) => String(Math.round(x * 10) / 10); if (!same) return TRADES[t].at(lv);
  return t === "gunner" ? `${n1((GUNNER.hit(lv) / GUNNER.every) * k)} damage a second` : t === "medic" ? `Up to ${Math.round(MEDIC.most(lv) * k)} health a stop` : t === "lookout" ? `Calls hordes ${n1(LOOKOUT.warn(lv) * k)} s sooner on top` : t === "hauler" ? `One more gun and ${Math.round(HAULER.junk(lv) * k)} more junk` : `Every ${Math.round(BELLHOP.every(lv) / k)} seconds`;
}
const lessSay = (t: TradeId, same: number) => `${Math.round(SAME_TRADE ** same * 100)}% beside ${same === 1 ? "another" : "two other"} ${TRADES[t].name.toLowerCase()}${same === 1 ? "" : "s"}`;
/** Several faces in a row, each a little over the one before. */
export const faces = (l: readonly (Pick<Person, "trade"> & { look?: string })[], size: number, sign = true, over = 0.3): HTMLElement => h("span.pp-faces", { style: `width:${Math.round(size * (1 + (l.length - 1) * (1 - over)))}px;--over:-${Math.round(size * over)}px` }, l.map((p) => personFace(p, size, sign)));
/** The faces of who rides along and a few words, the way to the people. Null while nobody has come home. */
export function mateChip(app: App, cls = ""): HTMLElement | null {
  if (!app.save.people.length) return null; const c = crewOf(app.save), wide = cls.includes("inrow"), free = crewSlots(app.save) - c.length;
  return h("button.matechip", { class: `${cls}${c.length ? "" : " alone"}${c.length > 1 ? " many" : ""}`, "data-hint": "word:mate", onclick: () => app.go("people"), "aria-label": c.length ? `${c.map((m) => `${m.name}, ${TRADES[m.trade].name.toLowerCase()}`).join(", ")}${c.length === 1 ? "," : ""} ${verb(c, "rides", "ride")} with you. Change` : "You ride alone. Choose who comes along" },
    c.length ? faces(c, c.length > 1 && !wide ? 32 : 34, wide || c.length === 1) : h("span.coin.pface", { style: "width:34px;height:34px" }, ic("person", 20)), c.length > 1 && !wide ? h("b.mc-n", null, `${c.length} with you`) : h("span.mc-t", null, h("small", null, c.length ? "With" : "You ride"), h("b", null, c.length ? namesOf(c) : "alone")), wide && h("span.mc-go", null, free > 0 && c.length > 0 ? "Add" : c.length ? "Change" : "Choose", ic("next", 16)));
}

/** A ride that waits between two stops while people get on and off. */
export interface CrewTram { run: Run; back: () => void }
export interface PeopleArg { from?: string; /** this person wants a place, and someone has to give it up */ ask?: number; tram?: CrewTram }
/** what a hauler has loaded and would go home with */
export const loadOf = (run: Run): number => (run.kit?.sack ? run.kit.sack.parts.length + run.kit.sack.guns.length : 0);

/** On the tickets: who gets off with you at the next stop, who was hurt on this ride, and the way to change it. Null on a ride nobody can join. */
export function crewBar(app: App, run: Run, change: (() => void) | null): HTMLElement | null {
  if (run.equal || run.mode === "quiet" || !app.save.people.length) return null; const now = crewNow(run), out = (run.crew ?? []).filter((m) => run.crewDown?.includes(m.id)), load = !now.some((m) => m.trade === "hauler") && loadOf(run) > 0, swap = change && canCrew(run) && app.save.people.some((p) => !run.crewDown?.includes(p.id) && !p.hurt) ? change : null; if (!now.length && !out.length && !swap) return null;
  const one = (m: { name: string; look?: string; trade: TradeId }, bad: boolean) => h("span.cb1", { class: bad ? "down" : "", "data-hint": bad ? "word:hurt" : `trade:${m.trade}` }, personFace(m, 40), h("b", null, m.name), h("small", null, bad ? "Hurt" : "Ready"));
  return h("section.crewbar", { "aria-label": "Your crew" }, h("div.cbrow", null, h("div.cbwho", null, now.length || out.length ? [now.map((m) => one(m, false)), out.slice(0, Math.max(0, 3 - now.length)).map((m) => one(m, true))] : h("span.cb1.none", null, h("span.coin.pface", { style: "width:40px;height:40px" }, ic("person", 22)), h("b", null, "You ride alone"))), swap && h("button.side.cbgo", { onclick: swap, "aria-label": `${now.length ? crewSay(now) : "You ride alone"}. Change crew` }, ic("swap", 20), now.length ? "Change crew" : "Bring someone")),
    (out.length > 0 || load) && h("p.cbsay", null, [out.length > 0 && `${namesOf(out)} ${verb(out, "waits", "wait")} on the tram and ${verb(out, "rests", "rest")} for one ride.`, load && "What the hauler loaded stays on the tram and goes home with you."].filter(Boolean).join(" ")));
}

let busy = false;
export function mountPeople(root: HTMLElement, app: App, arg?: unknown): void {
  const o: PeopleArg = typeof arg === "string" ? { from: arg } : ((arg as PeopleArg | undefined) ?? {}), run = o.tram?.run, s = app.save, was = !!root.querySelector(".peoplescr"), slots = crewSlots(s), down = run?.crewDown ?? [], now: Person[] = run ? crewNow(run).map((m) => s.people.find((p) => p.id === m.id)).filter((p): p is Person => !!p) : crewOf(s);
  const hurt = (p: Person) => p.hurt || down.includes(p.id), on = (p: Person) => now.includes(p), draw = (ask?: number) => mountPeople(root, app, { ...o, ask }), stay = run ? "gets off" : "stays home", full = now.length >= slots;
  const list = [...s.people].sort((a, b) => Number(hurt(a)) - Number(hurt(b)) || b.lv - a.lv || a.id - b.id), asker = o.ask ? s.people.find((p) => p.id === o.ask && !hurt(p) && !on(p)) ?? null : null;
  /** Makes the changes one after the other, and says it once. On the tram the ride follows what home now says. */
  const act = async (steps: number[], good: string) => {
    if (busy) return; busy = true; const here = still(root), at = (document.activeElement as HTMLElement | null)?.dataset?.b, more = steps.some((q) => q > 0), ids = now.map((p) => p.id), all = run ? [...s.crew.filter((q) => !ids.includes(q) && (more || !down.includes(q))).map((q) => -q), ...ids.filter((q) => !s.crew.includes(q)), ...steps] : steps; let why = ""; // home may have been changed while the ride waited: the tram counts
    try { for (const id of all) if (!why) why = await app.provider.change(s, app.hall, "mate", id); } catch (e) { why = (e as Error).message; } finally { busy = false; }
    if (!why && run) why = swapCrew(run, s, steps[steps.length - 1]); app.toast(why || good); if (!why) { app.persist(); app.sound?.(more ? "rally" : "uiconfirm", { vol: 0.5 }); }
    if (here()) { draw(); if (at) root.querySelector<HTMLElement>(`[data-b="${at}"]`)?.focus?.({ preventScroll: true }); }
  };
  const left = (p: Person) => (run && p.trade === "hauler" && loadOf(run) ? `${p.name} gets off. The load stays on the tram` : `${p.name} ${stay}`);
  const add = (p: Person) => { if (!full) return void act([p.id], `${p.name} rides with you`); if (slots === 1 && !o.ask) return void act([-now[0].id, p.id], `${p.name} rides with you. ${left(now[0])}`); draw(o.ask === p.id ? undefined : p.id); };
  const swap = (out: Person) => void act([-out.id, asker!.id], `${asker!.name} rides with you. ${left(out)}`);
  const beside = (p: Person) => { const i = now.indexOf(p); return (i < 0 ? now : now.slice(0, i)).filter((q) => q.trade === p.trade).length; };
  // ---- the three places on the tram
  const could = list.some((p) => !hurt(p) && !on(p)), rests = run ? [] : s.crew.map((id) => s.people.find((p) => p.id === id)).filter((p): p is Person => !!p && p.hurt), point = () => { const el = root.querySelector<HTMLElement>(".pp.can"); el?.scrollIntoView?.({ block: "center", behavior: "smooth" }); el?.focus?.({ preventScroll: true }); for (const q of root.querySelectorAll(".pp.can")) kick(app, q, "ask1"); };
  const seat = (i: number): HTMLElement => {
    const p = now[i]; if (p) return h("button.seat.in", { class: asker ? "choose" : "", "data-b": `s${i}`, "data-hint": `trade:${p.trade}`, onclick: () => (asker ? swap(p) : void act([-p.id], left(p))), "aria-label": asker ? `${p.name} ${stay}, and ${asker.name} takes the place` : `${p.name}, ${TRADES[p.trade].name.toLowerCase()}, rides with you. Press and ${p.name} ${stay}` }, personFace(p, 58, false), h("span.seatt", null, h("b", null, p.name), h("small", null, TRADES[p.trade].name)), h("i.seatx", { "aria-hidden": "true" }, ic(asker ? "swap" : "close", 15)));
    if (i >= slots) { const at = CREW_AT[i], words = [h("span.coin.pface.shut", { style: "width:58px;height:58px" }, ic("lock", 26)), h("span.seatt", null, h("b", null, "Bunkhouse"), h("small", null, `level ${at}`))]; return run ? h("div.seat.shut", { "aria-label": `Opens at Bunkhouse level ${at}` }, words) : h("button.seat.shut", { "data-b": `s${i}`, "aria-label": `This place opens at Bunkhouse level ${at}. You have level ${s.depot.bunkhouse}. Go to the Bunkhouse`, onclick: () => app.go("depot", "bunkhouse") }, words); }
    const r = rests[i - now.length]; if (r) return h("div.seat.rest", { "aria-label": `${r.name} is hurt and rests for one ride. The place is free until then` }, personFace(r, 58, false), h("span.seatt", null, h("b", null, r.name), h("small", null, "Resting")));
    return h("button.seat.free", { "data-b": `s${i}`, disabled: !could, onclick: point, "aria-label": could ? "A free place. Pick someone from the list" : "A free place. Nobody can take it now" }, h("span.coin.pface", { style: "width:58px;height:58px" }, ic("plus", 28)), h("span.seatt", null, h("b", null, "Free seat"), h("small", null, could ? "Pick someone" : "Nobody free")));
  };
  // ---- everyone
  const row = (p: Person) => { const in1 = on(p), t = TRADES[p.trade], top = p.lv >= PERSON_MAX, need = personNeed(p.lv), more = need - p.xp, bad = hurt(p), same = bad ? 0 : beside(p), ask = asker === p, rest = run && down.includes(p.id) ? "Hurt. Waits on the tram until you are home" : run ? "Hurt. Stays home on this ride" : "Hurt. Back after one ride";
    return [h("button.pp", { class: `${in1 ? "on" : ""}${bad ? " hurt" : ""}${!in1 && !bad ? " can" : ""}${ask ? " asks" : ""}`, "data-b": `p${p.id}`, "data-hint": `trade:${p.trade}`, "aria-pressed": String(in1), disabled: bad, onclick: () => (in1 ? void act([-p.id], left(p)) : add(p)), "aria-label": `${p.name}, ${t.name.toLowerCase()}, level ${p.lv}. ${t.line}. ${tradeNow(p.trade, p.lv, same)}${same ? `, ${lessSay(p.trade, same)}` : ""}. ${bad ? rest : in1 ? `Rides with you. Press and ${p.name} ${stay}` : full && slots > 1 ? "Press to take them along in someone's place" : "Press to take them along"}` },
      personFace(p, 58), h("span.grow", null, h("span.pp-name", null, h("b", null, p.name), h("i", null, `${t.name}, level ${p.lv}`)), bad ? h("span.pp-line.pp-rest", null, rest) : [h("span.pp-line", null, t.line), h("span.pp-num", null, tradeNow(p.trade, p.lv, same), same > 0 && h("em", null, lessSay(p.trade, same)))], top ? h("small", null, "At the top level") : [bar(p.xp / need, "b", `${more} more ${more === 1 ? "stop" : "stops"} to level ${p.lv + 1}`), h("small", null, `${more} more ${more === 1 ? "stop" : "stops"} together to level ${p.lv + 1}`)]),
      h("span.pp-side", null, tradeArt(p.trade, 40), bad ? h("span.pp-tag.rest", null, "Hurt") : in1 ? h("span.pp-tag.yes", null, ic("check", 16), "Riding") : h("span.pp-tag", null, full && slots > 1 ? "Swap in" : "Bring"))),
      ask && h("div.pp-ask", { role: "group", "aria-label": `Who ${stay} for ${p.name}?` }, h("b", null, `Who ${stay} for ${p.name}?`), h("div.pp-who", { class: now.length === 2 ? "two" : "" }, now.map((q) => h("button.side", { "data-b": `o${q.id}`, onclick: () => swap(q), "aria-label": `${q.name} ${stay}` }, personFace(q, 38, false), h("span", null, q.name, h("small", null, TRADES[q.trade].name)))), h("button.side.quiet1", { onclick: () => draw() }, "Never mind")))]; };
  const many = ["", "One of them", "Two of them", "Three of them"][slots], how = run ? "Between stops people can get on and off. Finds and loads stay on the tram." : `${many} can ride with you. They help at every stop and learn as they go. If they fall, they rest for one ride.`;
  screen(root, app, { title: run ? "Change crew" : "Bunkhouse", sub: run ? `Before stop ${run.stop + 1} of ${run.stops}` : s.people.length ? `${s.people.length} of ${PEOPLE_ROOM} beds taken` : undefined, why: "word:people", ...(o.tram ? { lead: h("button.iconbtn", { onclick: o.tram.back, "aria-label": "Back to your tickets" }, ic("back", 22)) } : { back: o.from === "depot" ? "depot" as const : "home" as const, tab: o.from === "depot" ? "depot" as const : "home" as const }), cls: `see peoplescr${was ? " again" : ""}${run ? " ontram" : ""}` },
    s.people.length ? [h("section.seats", { class: asker ? "asking" : "", "aria-label": "Who rides with you" }, h("div.seathead", null, h("h2.withq", null, asker ? `Who ${stay}?` : `With you: ${now.length} of ${slots}`, mark("word:mate")), now.length > 0 && !asker && h("button.side.tiny", { "data-b": "p0", onclick: () => void act([0], "You ride alone") }, run ? "Everyone gets off" : "Everyone stays home")), h("div.seatrow", null, [0, 1, 2].map(seat)), h("p.pushback", null, how), slots > 1 && h("p.pushback", null, "On hard lines the dead push back a little against a bigger crew.")),
      h("div.pp-list", null, list.map(row)), o.tram && h("button.main.crewdone", { onclick: o.tram.back }, "Back to your tickets")]
      : h("div.panel.fr-screws.pp-none", null, art("build_bunkhouse", 120, "bunkhouse"), h("h3", null, "The beds are empty"), h("p", null, "People you save at a stop come home with you when it is cleared. Each has a trade, and can ride along."), h("button.main", { onclick: () => app.go("home") }, "Go for a ride")));
  app.stage?.view("depot", { focus: "bunkhouse" }); if (asker && !was) root.querySelector<HTMLElement>(".pp-ask")?.scrollIntoView?.({ block: "nearest" });
}
