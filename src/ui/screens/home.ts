/** The title screen: whoever rides next, seen whole, and one big button to ride. Bench, Switch character and Store stand right over it. What there is to do today and everything used less often wait behind two buttons at the top. */
import "../look-home.css";
import { CONTRACT_BY_ID, DEPOT, levelFromXp, matchup, power, recommendedPower, yieldAt, type Save } from "../../core/meta";
import { stampsDue } from "../../core/book";
import { RAID_TRIES, WAR_TRIES } from "../../core/guild";
import { RINGERS } from "../../core/data";
import { benchNews } from "../../core/homebench";
import { lineOf } from "../../core/lines";
import { openModes } from "../../core/modes";
import { rankPay, rankView } from "../../core/ranks";
import { dayKey, startRun } from "../../core/route";
import type { App } from "./app";
import { priced } from "./depot";
import { art, bar, h, ic, n, nShort, planOf, screen, whatis } from "./dom";
import { deepName, landmarkAt } from "../../core/deep";
import { evenLine, gearNow, nearest } from "./next";
import { mateChip } from "./people";
import { chip, contractPic, HARD, inShort, openStep, powerNumber, rankPays, upgrades, type RideApp } from "./play";
import { guestChip } from "./ringers";
import { sideCard } from "./sides";
import { myName } from "./store";

/** The first building to point at: the Workshop when it can be paid for, else any that can. Null once the player has been told or has built something. */
function firstBuild(s: Save): (typeof DEPOT)[number] | null {
  if (!s.stats.runs || s.told.includes("depot") || DEPOT.some((d) => s.depot[d.id] > 0)) return null;
  const can = DEPOT.filter((d) => priced(s, d.id).can); return can.find((d) => d.id === "workshop") ?? can[0] ?? null;
}
/** What is owned, small. A tap says what each material is. */
const coins = (app: App) => h("button.hm-coins", { onclick: (e: Event) => whatis(app, e), "aria-label": `${n(app.save.scrap)} scrap, ${n(app.save.bronze)} bronze, ${n(app.save.meds)} medicine, ${n(app.save.cores)} boss cores. What are these?` }, chip("scrap", nShort(app.save.scrap), 26));
/** One thing worth doing, as a line across the top of the picture. */
const lead = (p: HTMLElement, text: string, gain: string, go: () => void, cls = "", say = text) => h("button.nextup.hm-lead", { class: cls, onclick: go, "aria-label": say }, p, h("span.grow", null, text), gain && h("b.gainy", null, gain), ic("next", 18));
/** A Power rank that was reached and not paid yet. It pays here, without leaving the screen. */
function collectStrip(root: HTMLElement, app: RideApp, after: () => HTMLElement | null): HTMLElement {
  const s = app.save, due = rankView(s, power(s, app.hall)), p = rankPay(due.due); let busy = false;
  const get = async () => { if (busy) return; busy = true; const why = await app.provider.change(s, app.hall, "rank").catch((e: Error) => e.message); busy = false; if (why) return app.toast(why); app.sound?.("buy"); app.stage?.play("cheer"); const here = !!el.isConnected || root.contains(el); if (here) { const k = after(); if (k) el.replaceWith(k); else el.remove(); root.querySelector(".hm-coins")?.replaceWith(coins(app)); } app.toast(`Collected for ${due.name}`); app.persist(); };
  const el = h("div.nextup.due", null, art("power", 40, "damage"), h("span.grow", null, h("small", null, "Power rank reward"), h("b", null, due.name), rankPays(p)), h("button.main.collect", { onclick: () => void get(), "aria-label": `Collect the reward for ${due.name}` }, "Collect")); return el;
}

/** One row on the Today sheet. ripe: worth doing before the day is over */
interface Todo { id: string; pic: string; glyph: string; name: string; line: string; go: () => void; share?: number; ripe?: boolean }
/** What the guild has waiting today: a prize first, then the war or the raid while tries are left. */
function guildToday(app: App): Todo | null {
  const g = app.guild, s = app.save, now = app.now(), day = (new Date(now).getUTCDay() + 6) % 7, tries = (x: number) => `${x} ${x === 1 ? "try" : "tries"} left`; if (!g) return null;
  const o = g.owed?.[s.id]; if (o) return { id: "guild", pic: "marks", glyph: "marks", name: "Guild prize", line: o.marks ? `${n(o.marks)} marks to collect` : "Ready to collect", go: () => app.go("guild"), ripe: true };
  if (g.war && !g.war.closed && day >= 3) { const left = WAR_TRIES - (g.war.tries[s.id] ?? 0); if (left > 0) return { id: "guild", pic: "mode_war", glyph: "swords", name: "Bell War", line: tries(left), go: () => app.go("war"), ripe: true }; }
  if (g.raid && !g.raid.broken && day <= 2) { const left = RAID_TRIES - (g.raid.tries[`${s.id}|${dayKey(now)}`] ?? 0); if (left > 0) return { id: "guild", pic: "mode_raid", glyph: "boss", name: "Raid", line: tries(left), go: () => app.go("raid"), ripe: true }; }
  return null;
}
/** Everything today holds, the things that end with the day first. */
function todayList(app: App, daily: number | null): Todo[] {
  const s = app.save, out: Todo[] = [], far = s.stats.runs >= 3, g = guildToday(app), next = nearest(app), gear = gearNow(app), up = gear.all > 0 ? undefined : upgrades(s, app.hall).find((u) => !u.short), day = 864e5 - (app.now() % 864e5);
  if (s.lineOpen >= 2) out.push({ id: "daily", pic: "mode_daily", glyph: "trophy", name: "Daily Bell", line: daily === 0 ? "Done for today. Practice as often as you like" : `Same street for all, ${inShort(day)}`, go: () => app.go("events"), ripe: far && !!daily });
  if (g && far) out.push(g);
  for (const c of [...s.contracts].sort((a, b) => b.n / CONTRACT_BY_ID[b.id].goal - a.n / CONTRACT_BY_ID[a.id].goal).slice(0, 1)) { const d = CONTRACT_BY_ID[c.id], [p, gl] = contractPic(c.id); out.push({ id: "contract", pic: p, glyph: gl, name: d.text, line: c.n ? `${n(Math.max(1, d.goal - c.n))} to go` : `Contract, pays ${n(Math.round(d.pay.scrap * yieldAt(s.lineOpen)))} scrap and more`, go: () => app.go("contracts"), share: c.n / d.goal, ripe: far && c.n >= d.goal * 0.7 }); }
  if (gear.all > 0) out.push({ id: "gear", pic: gear.wear.length ? "chest" : "tab_gear", glyph: "gear", name: `+${n(gear.all)} Power waits in Gear`, line: gear.wear.length ? "Better things are in your bag" : "Raise what you wear", go: () => app.go("gear") });
  else if (up) out.push({ id: "gear", pic: up.pic, glyph: up.glyph, name: `+${n(up.gain)} Power`, line: `${up.name}. ${up.what}`, go: () => openStep(app, up) });
  if (next) out.push({ id: "next", pic: next.pic, glyph: next.glyph, name: "Closest reward", line: next.text, go: next.go, share: next.share });
  if (openModes(s).length) out.push({ id: "sides", pic: "job_lamps", glyph: "star", name: "Side rides", line: `${openModes(s).length} open, each pays something of its own`, go: () => app.go("sides") });
  return out.sort((a, b) => Number(!!b.ripe) - Number(!!a.ripe));
}
/** A plate from the bottom edge, near the thumb. Close, Back, Escape or a tap beside it puts it away. */
function sheet(from: HTMLElement, title: string, ...kids: Parameters<typeof h>[2][]): void {
  const scr = from.closest(".scr"); if (!scr || scr.querySelector(".hm-sheet")) return;
  const shut = () => { el.remove(); from.focus?.({ preventScroll: true }); }, x = h("button.iconbtn", { "aria-label": "Close", onclick: shut }, ic("close", 22));
  const el = h("div.whatis.hm-sheet", { role: "dialog", "aria-modal": "true", "aria-label": title, onclick: (e: Event) => { if (e.target === el) shut(); } }, h("div.panel.fr-screws", null, h("div.whattop", null, h("h2", null, title), x), kids)); scr.append(el); x.focus?.({ preventScroll: true });
}

export function mountHome(root: HTMLElement, app: RideApp): void {
  const s = app.save, pw = power(s, app.hall), deep = s.lineOpen > 30, level = deep ? 31 + s.deepest : s.lineOpen, need = recommendedPower(level), m = matchup(pw, need), first = s.stats.runs === 0, back = app.resume ?? null, even = first || back ? null : evenLine(app), P = powerNumber(s.id, pw);
  // the run that would start now, so the picture is the real first stop
  const next = deep ? null : startRun(s, { mode: "line", level, hall: app.hall, now: app.now() }).offers[0], lv = levelFromXp(s.ringerXp[s.ringer]).lv;
  const go = () => (back ? back.go() : deep ? app.go("deep") : app.play({ mode: "line", level })), words = back ? back.title : deep ? (s.deepest ? "Choose a way down" : "Go down") : `Ride line ${level}`;
  const name = back ? "On the way" : next ? lineOf(level).name : `Depth ${level - 30}`;

  // ---- the one thing to look at first: a reward to collect, a first building, a side ride, Power that is waiting, or the closest reward
  const strip = (): HTMLElement | null => {
    const build = firstBuild(s); if (build) return lead(art(`build_${build.id}`, 36, build.id), `Build the ${build.name}`, "", () => app.go("depot"), "glow", `Build the ${build.name}. You can pay for it now`);
    const side = back ? null : sideCard(app); if (side) return side;
    const g = gearNow(app), up = g.all > 0 ? undefined : upgrades(s, app.hall).find((u) => !u.short);
    if (g.all > 0) return lead(art(g.wear.length ? "chest" : "tab_gear", 36, "gear"), g.wear.length ? "Better gear in your bag" : "Raise your gear", `+${n(g.all)} Power`, () => app.go("gear"), "up");
    if (up) return lead(art(up.pic, 36, up.glyph), up.kind === "build" ? `Build the ${up.name}` : up.name, `+${n(up.gain)} Power`, () => openStep(app, up), "up");
    const r = nearest(app); return r && h("button.nextup.hm-lead", { onclick: r.go, "aria-label": `Next: ${r.text}` }, art(r.pic, 34, r.glyph), h("span.grow", null, h("span", null, r.text), bar(r.share, "b", `${Math.round(r.share * 100)}% of the way`)), ic("next", 18));
  };

  // ---- behind the two buttons at the top
  let tries: number | null = null; const ripe = () => todayList(app, tries).filter((t) => t.ripe).length;
  const count = h("b.newn", { hidden: true }), tell = () => { const k = ripe(); count.textContent = String(k); count.hidden = !k; todayBtn.setAttribute("aria-label", k ? `Today, ${k} ${k === 1 ? "thing ends" : "things end"} today` : "Today"); };
  const todayBtn = h("button.hm-top", { onclick: () => sheet(todayBtn, "Today", todayList(app, tries).map((t) => h("button.hm-row", { class: t.ripe ? "ripe" : "", onclick: t.go }, h("span.plate.t0", null, art(t.pic, 46, t.glyph)), h("span.grow", null, h("b", null, t.name), h("small", null, t.line), t.share !== undefined && t.share > 0 && bar(t.share, "b", `${Math.round(t.share * 100)}% of the way`)), ic("next", 18)))) }, ic("clock", 22), h("span", null, "Today"), count);
  const stamps = stampsDue(s), way = (label: string, p: string, glyph: string, line: string | HTMLElement, f: () => void, dot = false) => h("button.hm-tile", { onclick: f, "aria-label": dot ? `${label}, something new` : label }, h("span.plate.t0", null, art(p, 54, glyph), dot && h("span.dot")), h("b", null, label), h("small", null, line));
  const menuBtn = first ? h("button.hm-top.alone", { onclick: () => app.go("settings"), "aria-label": "Settings" }, ic("settings", 22)) : h("button.hm-top", { onclick: () => sheet(menuBtn, "Menu", h("div.hm-tiles", null,
    way("Profile", `face_${s.ringer}`, "person", myName(app), () => app.go("profile")), way("Field book", "find_firstword", "contract", stamps ? "New stamps" : "All you have found", () => app.go("book"), stamps > 0), way("Scrap shop", "scrap", "scrap", "New things each day", () => app.go("shop")),
    way("Contracts", "marks", "contract", "Jobs that pay extra", () => app.go("contracts")), s.lineOpen >= 2 && way("Contests", "mode_war", "trophy", "Win marks", () => app.go("events")), way("Who comes along", "job_escort", "person", "People you found", () => app.go("people")), way("Wardrobe", "coat", "coat", "Clothes you own", () => app.go("wardrobe")), way("Settings", "treadle", "settings", "Sound, text, controls", () => app.go("settings"))) ), "aria-label": stamps ? "Menu, something new" : "Menu" }, ic("menu", 22), h("span", null, "Menu"), stamps > 0 && h("span.dot"));

  const quick = (cls: string, label: string, p: HTMLElement, hint: string, f: () => void, say: string, fresh = 0) => h("button.hm-q", { class: cls, "data-hint": hint, onclick: f, "aria-label": say }, p, h("b", null, label), fresh > 0 && h("b.newn", null, fresh > 9 ? "9+" : fresh)), fresh = first ? 0 : benchNews(s, app.hall);
  screen(root, app, { tab: first ? undefined : "home", point: firstBuild(s) ? "depot" : undefined, cls: `home see hm${first ? " first" : ""}${back ? " parked" : ""}` },
    h("header.hm-bar", null, h("button.hm-power", { "data-hint": "word:power", onclick: () => app.go("power"), "aria-label": `Power ${n(pw)}. See what adds to it` }, art("power", 50, "damage"), h("span", null, h("small", null, "Power", P.up > 0 && h("span.plus", null, `+${n(P.up)}`)), P.el)), !first && coins(app), h("span.grow"), !first && todayBtn, menuBtn),
    !first && (rankView(s, pw).due.length ? collectStrip(root, app, strip) : strip()),
    h("div.hm-stage", { "data-win": true }, !app.stage && art(`ringer_${s.ringer}`, 260, "person"), !first && !back && h("div.hm-with", null, guestChip(app), mateChip(app))),
    h("div.hm-dock", null,
      !first && h("div.hm-quick", null,
        quick("tobench", "Bench", art("build_workshop", 46, "bench"), "word:homebench", () => app.go("bench"), fresh ? `Bench, ${fresh} new ${fresh === 1 ? "thing" : "things"} to do` : "Bench", fresh),
        h("button.hm-q.hm-who.swapper", { onclick: () => app.go("ringers"), "data-hint": `ringer:${s.ringer}`, "aria-label": `Riding as ${RINGERS[s.ringer].name}. Switch character` }, h("small", null, `${RINGERS[s.ringer].name}, level ${lv}`), h("b", null, ic("swap", 20), "Switch character")),
        quick("tostore", "Store", art("ringer_lord_ember", 46, "store"), "word:store", () => app.go("store", { from: "home" }), "Store")),
      h("button.pullme.hm-ride", { "data-hint": back ? undefined : "word:danger", onclick: go, "aria-label": `${words}. ${back ? back.sub : `${m.word}, needs ${n(need)} Power`}` },
        h("span.hm-shot", null, art(next ? `plan_${planOf(next.spec).id}` : "mode_deep", 360, "map"), h("span.shade"), h("span.hm-where", { class: "where" }, h("b", null, name), h("span", null, back ? back.sub : next ? lineOf(level).line : s.deepest ? `${landmarkAt(level - 30) ? `${deepName(level - 30)}. ` : ""}Your deepest is ${s.deepest}` : "The Deep Line is open. It goes down from line 30, and it does not end")), !back && !first && h("span.stamp", { class: HARD[m.word].cls }, m.word)),
        h("span.main.go", null, ic("tram", 32), h("span.hm-words", null, h("b", null, words), h("small", null, back ? back.sub : first ? name : [h("span.hm-nm", null, `${name}. `), `${m.word}, needs ${n(need)} Power`])))),
      first ? h("p.hint", null, "The dead hunt by sound. Throw your bell to lead them away.")
        : back ? back.drop && h("button.side.letgo", { onclick: back.drop }, back.dropText ?? "Take it home now")
        : h("div.hm-alt", null, h("button.side.rides", { onclick: () => app.go("lines") }, ic("map", 20), "All rides"), even !== null && h("button.side.evenline", { onclick: () => app.play({ mode: "line", level: even }), "aria-label": `Ride line ${even} instead, ${matchup(pw, recommendedPower(even)).word === "Even" ? "an even fight" : "an easy one"}` }, ic("tram", 20), `Line ${even}, ${matchup(pw, recommendedPower(even)).word === "Even" ? "even fight" : "easy ride"}`))));
  if (!first) { tell(); if (s.lineOpen >= 2) void app.provider.triesLeft("daily", s, app.now()).then((k) => { tries = k; tell(); }).catch(() => {}); }
  app.stage?.view("home", { ringer: s.ringer }); if (app.stage && !first) app.stage.onPick = () => app.go("ringers");
}
