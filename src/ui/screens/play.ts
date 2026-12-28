import { isWall } from "../../core/climb";
import { bossOf as whoWaits, lineOf, mixOf } from "../../core/lines";
import { markCount, marksHeld } from "../../core/marks";
import { bringChip, brings, faceOf, lineList, marksRows, marksWon, pips, seenFoe } from "./map";
import { bestStep, fallPlate, type Step as Next } from "./fall";
import { BIOMES, FOE_LINE, FOES, GADGET_IDS, GADGETS, JOBS, JOIN, MIXES, RINGERS, RINGER_IDS, RULES, type FoeId, type RingerId, type RuleId } from "../../core/data";
import type { Prize } from "../../core/events";
import { TITLES, titleOf } from "../../core/events";
import { FAMILIES, FIND_BY_ID } from "../../core/finds";
import { RAID_TRIES, WAR_TRIES } from "../../core/guild";
import { buildOf, isTool, itemName, levelCap, levelCost, SLOT_IDS, slotName, SLOTS, tierCost, tierOfLine, TIERS, type Item, type SlotId } from "../../core/gear";
import { benchNews } from "../../core/homebench";
import { PLAYS } from "../../core/ringers";
import { Act, bestWear, bronzeAt, CONTRACT_BY_ID, DEPOT, gadgetPool, item, levelFromXp, matchup, payFactor, power, POWER_ONE, powerSources, recommendedPower, routeSwaps, yieldAt, type BuildingId, type HallBonus, type Save } from "../../core/meta";
import { stampsDue } from "../../core/book";
import { HYBRID, PARTS, RECIPE, type PartId } from "../../core/parts";
import { TRADES } from "../../core/people";
import { part } from "../../play/art";
import { isMode, MODES, modesOf, openModes, type ModeId } from "../../core/modes";
import { sideCard, sidePaid } from "./sides";
import { gunArt } from "../../play/bench";
import { badge } from "../../play/rating";
import { TRICKS, type TrickId } from "../../core/tricks";
import { rankPay, RANKS, rankView, type RankPay } from "../../core/ranks";
import { dayKey, deepRules, MODE_NAME, rerollRoute, runScore, startRun, type Haul, type Offer, type Run } from "../../core/route";
import { hasPic } from "../pics";
import { lesson as teaches, OWN } from "../../core/gen/hazards";
import type { ZoneSpec } from "../../core/gen/zone";
import { FIRST, LAYOUTS, TWISTS, twistOf, type MoodId, type TwistId } from "../../core/levels";
import { explain, nameOf, PLACE_LINE } from "../explain";
import { mark, useTips, why } from "../tips";
import type { App, ScreenId } from "./app";
import { evenLine, gearNow, helps, nearest } from "./next";
import { mountItem, priced } from "./depot";
import { art, bar, h, ic, moodOf, n, planOf, screen, ticks, whatis } from "./dom";
import { EARN, LOOK } from "../../core/looks";
import { countUp, fill, moves, sequence, soon, tween, type Step } from "./motion";
import { mountBench } from "./bench";
import { mountBook } from "./book";
import { bare, faceOff, idea, inHand, itemArt, weakHand } from "./guns";
import { mountGuide } from "./guide";
import { guestChip, riderChip } from "./ringers";
import { freeHand, mateChip, mateOf, mountPeople, personFace } from "./people";
import { mountShop } from "./shop";
import { myName } from "./store";

/** A run that was left part way. main.ts may set app.resume; the big button on the title screen then goes on with it. */
export interface Resume { title: string; sub: string; go(): void; drop?(): void; dropText?: string }
type RideApp = App & { resume?: Resume | null };

// ------------------------------------------------------------------ small shared pieces
const HARD: Record<string, { n: number; cls: string }> = { Easy: { n: 1, cls: "easy" }, Even: { n: 2, cls: "even" }, Hard: { n: 3, cls: "hard" }, Reckless: { n: 4, cls: "wild" } };
const copy = (s: Save): Save => JSON.parse(JSON.stringify(s));
const place = (id: string) => BIOMES.find((b) => b.id === id)!.name;
/** Line icons for a street's character and for a zone rule. */
const MOOD_IC: Record<MoodId, string> = { plain: "map", bare: "quiet", loaded: "setoff", fuel: "fire", jam: "noise", live: "volt", wet: "stir", loose: "setoff", pipes: "fire" };
const TWIST_IC: Record<TwistId, string> = { full: "person", open: "map", ends: "swords", echo: "noise", rich: "star", den: "boss" };
/** The hazard this stop is made to teach, if it is a new one. A street with a character teaches only what it is made of. */
const newHaz = (z: ZoneSpec): string | null => { const l = teaches(z); return l?.fresh && (!moodOf(z) || OWN[z.mood!]?.[l.k]) ? l.k : null; };
const small2 = (t: string) => t.charAt(0) + t.slice(1).toLowerCase();
const small1 = (s: string) => s.charAt(0).toLowerCase() + s.slice(1);
const RULE_IC: Record<RuleId, string> = { blackout: "endless", downpour: "volt", whiteout: "fire", spores: "greenhouse", thinwalls: "noise", restless: "stir", fog: "smoke", runners: "dash", scarce: "medkit", lasttram: "clock" };
const bossOf = (o: Offer): FoeId => whoWaits(o.spec);
/** "Line 5, Sawdust" */
const lineName = (l: number) => `Line ${l}, ${lineOf(l).name}`;
/** Picture of an item: the tool or bell itself, or its slot. */
const thing = (i: Item) => i.kind || i.slot;
const slotPic: Record<SlotId, string> = { tool: "nailer", tool2: "crossbow", bell: "hand", coat: "coat", boots: "boots", charm: "charm" };
const plate = (name: string, size = 56, tier = 0, glyph = name) => h("div.plate", { class: `t${tier}`, style: `width:${size}px;height:${size}px` }, art(name, size - 4, glyph));
const round = (name: string, size = 40, cls = "", glyph = "boss") => h("span.coin", { class: cls, style: `width:${size}px;height:${size}px` }, art(name, size, glyph));
const skulls = (word: string) => h("span.skulls", { class: HARD[word].cls, role: "img", "aria-label": `Danger ${HARD[word].n} of 4` }, [1, 2, 3, 4].map((i) => h("i", { class: i <= HARD[word].n ? "y" : "" })));
const chip = (name: string, text: string, size = 30) => h("span.chip", null, art(name, size, name), h("b", null, text));
const face = (id: RingerId, size: number, cls = "") => round(`face_${id}`, size, cls, "person");
/** What a contract asks about, so its paper can explain that word. */
function contractWhy(id: string): string {
  const [k, rest] = id.split("_"), w = k.replace(/[0-9.]+$/, ""); if (rest) return `${w}:${rest}`;
  return ({ quiet: "word:stir", loud: "word:stir", peal: "word:peal", take: "word:takedown", hazard: "word:hazard", rescue: "mat:survivors", score: "word:score", whole: "word:health", sexton: "foe:sexton", crowd: "job:gather" } as Record<string, string>)[w] ?? "word:contract";
}
const rankPays = (p: RankPay) => h("span.payrow", null, ([["scrap", p.scrap], ["bronze", p.bronze], ["marks", p.marks], ["core", p.cores]] as const).filter((x) => x[1] > 0).map(([k, v]) => chip(k, n(v), 26)));
/** Yours against what is needed, pulling from both sides. */
function pull(pw: number, need: number): HTMLElement {
  const k = Math.max(0.12, Math.min(0.88, pw / (pw + need))), m = matchup(pw, need);
  return h("div.pull", { role: "img", "aria-label": `Your Power ${n(pw)}, needed ${n(need)}. ${m.word}` }, h("div.ends", null, h("span", null, h("b", null, n(pw)), " yours"), h("span", null, h("b", null, n(need)), " needed")), h("div.rope", null, h("i.us", { style: `width:${(k * 100).toFixed(1)}%` }), h("i.them", { style: `width:${(100 - k * 100).toFixed(1)}%` }), h("u")));
}
/** Marks what the player has already seen, so only a change counts up. */
const seen = new Map<string, number>();
function powerNumber(id: string, now: number): { el: HTMLElement; up: number } {
  const el = h("b.big", null, n(now)), was = seen.get(id) ?? now; let up = now - was;
  if (up !== 0 && moves()) countUp(el, was, now, { ms: 650, seen: (v) => seen.set(id, v) }); else { seen.set(id, now); if (was === now) up = 0; }
  return { el, up };
}
interface Step1 { kind: "equip" | "level" | "tier" | "refine" | "build"; id: number | BuildingId; pic: string; glyph: string; tier: number; name: string; what: string; gain: number; short: string }
/** Everything that would add Power next, best first. short says what is missing. */
function upgrades(s: Save, hall: HallBonus): Step1[] {
  const now = power(s, hall), out: Step1[] = [], wear = bestWear(s, hall);
  const add = (o: Omit<Step1, "gain" | "short">, f: (c: Save) => string) => {
    const c = copy(s), why = f(c); let gain = power(c, hall) - now;
    if (why) { if (!why.startsWith("Needs")) return; const r = copy(s); r.scrap = r.bronze = r.meds = r.cores = 1e9; if (f(r)) return; gain = power(r, hall) - now; }
    if (gain > 0) out.push({ ...o, gain, short: why });
  };
  for (const sl of SLOT_IDS) {
    const it = item(s, sl);
    const w = wear.find((q) => q.slot === sl), b = w && s.items.find((q) => q.id === w.id);
    if (b) add({ kind: "equip", id: b.id, pic: thing(b), glyph: thing(b), tier: b.tier, name: itemName(b), what: isTool(b) ? "Take it in hand" : "Equip it from your bag" }, (c) => Act.equip(c, b.id, sl));
    if (!it) continue;
    const base = { id: it.id, pic: thing(it), glyph: thing(it), tier: it.tier, name: itemName(it) };
    add({ ...base, kind: "level", what: `Level ${it.lv + 1}` }, (c) => Act.levelItem(c, it.id, 1, hall));
    add({ ...base, kind: "tier", what: `Raise to ${TIERS[Math.min(5, it.tier + 1)].name}` }, (c) => Act.raiseTier(c, it.id, hall));
    add({ ...base, kind: "refine", what: "Refine it" }, (c) => Act.refine(c, it.id, hall));
  }
  for (const d of DEPOT) add({ kind: "build", id: d.id, pic: `build_${d.id}`, glyph: d.id, tier: 0, name: d.name, what: s.depot[d.id] ? `Build level ${s.depot[d.id] + 1}` : "Build it" }, (c) => Act.build(c, d.id));
  return out.sort((a, b) => Number(!!a.short) - Number(!!b.short) || b.gain - a.gain);
}
const open = (app: App, u: Step1) => (u.kind === "build" ? app.go("depot") : app.go("item", u.id));

function contractPic(id: string): [string, string] {
  const [k, rest] = id.split("_"), w = k.replace(/[0-9.]+$/, "");
  if (rest) return w === "place" ? [`place_${rest}`, "map"] : w === "foe" ? [`foe_${rest}`, "boss"] : w === "tool" ? [rest, rest] : [`rule_${rest}`, RULE_IC[rest as RuleId] ?? "contract"];
  const p: Record<string, [string, string]> = { quiet: ["foe_listener", "quiet"], peal: ["hand", "hand"], take: ["foe_drifter", "quiet"], hazard: ["firebomb", "firebomb"], fast: ["job_escort", "clock"], rescue: ["build_bunkhouse", "bunkhouse"], score: ["mode_weekly", "trophy"], loud: ["siren", "siren"], whole: ["medkit", "health"], sexton: ["foe_sexton", "boss"], crowd: ["job_gather", "gather"] };
  return p[w] ?? ["marks", "contract"];
}
const contractPlate = (id: string, size: number) => { const [p, g] = contractPic(id); return plate(p, size, 0, g); };

// ------------------------------------------------------------------ title screen. The depot shows behind it.
/** The first building to point at: the Workshop when it can be paid for, else any that can. Null once the player has been told or has built something. */
function firstBuild(s: Save): (typeof DEPOT)[number] | null {
  if (!s.stats.runs || s.told.includes("depot") || DEPOT.some((d) => s.depot[d.id] > 0)) return null;
  const can = DEPOT.filter((d) => priced(s, d.id).can); return can.find((d) => d.id === "workshop") ?? can[0] ?? null;
}
const inShort = (ms: number) => { const hr = Math.floor(ms / 36e5); return hr > 0 ? `${hr} h left` : `${Math.max(1, Math.floor(ms / 6e4))} min left`; };
/** The closest reward, as one line with a bar. A tap goes where it is earned. */
function nextStrip(app: App): HTMLElement | null {
  const r = nearest(app); if (!r) return null;
  return h("button.nextup", { onclick: r.go, "aria-label": `Next: ${r.text}` }, art(r.pic, 34, r.glyph), h("span.grow", null, h("span", null, r.text), bar(r.share, "b", `${Math.round(r.share * 100)}% of the way`)), ic("next", 18));
}
/** A Power rank that was reached and not paid yet. It pays here, without leaving the screen. */
function collectStrip(root: HTMLElement, app: RideApp): HTMLElement {
  const s = app.save, due = rankView(s, power(s, app.hall)), p = rankPay(due.due); let busy = false;
  const get = async () => { if (busy) return; busy = true; const why = await app.provider.change(s, app.hall, "rank").catch((e: Error) => e.message); busy = false; if (why) return app.toast(why); app.sound?.("buy"); app.stage?.play("cheer"); const here = !!el.isConnected || root.contains(el); if (here) { const k = nextStrip(app); if (k) el.replaceWith(k); else el.remove(); root.querySelector(".coins")?.replaceWith(coins(app)); } app.toast(`Collected for ${due.name}`); app.persist(); };
  const el = h("div.nextup.due", null, art("power", 40, "damage"), h("span.grow", null, h("small", null, "Power rank reward"), h("b", null, due.name), rankPays(p)), h("button.main.collect", { onclick: () => void get(), "aria-label": `Collect the reward for ${due.name}` }, "Collect")); return el;
}
const coins = (app: App) => h("button.coins", { onclick: (e: Event) => whatis(app, e), "aria-label": `${n(app.save.scrap)} scrap, ${n(app.save.bronze)} bronze, ${n(app.save.meds)} medicine, ${n(app.save.cores)} boss cores. What are these?` }, ([["scrap", app.save.scrap], ["bronze", app.save.bronze], ["meds", app.save.meds], ["core", app.save.cores]] as const).filter((x) => x[1] > 0).map(([p, v]) => chip(p, n(v), 24)));
/** What the guild has waiting today: a prize first, then the war or the raid while tries are left. */
function guildToday(app: App): { pic: string; glyph: string; name: string; line: string; go: () => void; gold?: boolean } | null {
  const g = app.guild, s = app.save, now = app.now(), day = (new Date(now).getUTCDay() + 6) % 7, tries = (x: number) => `${x} ${x === 1 ? "try" : "tries"} left`; if (!g) return null;
  const o = g.owed?.[s.id]; if (o) return { pic: "marks", glyph: "marks", name: "Prize", line: o.marks ? `${n(o.marks)} marks` : "Collect it", go: () => app.go("guild"), gold: true };
  if (g.war && !g.war.closed && day >= 3) { const left = WAR_TRIES - (g.war.tries[s.id] ?? 0); if (left > 0) return { pic: "mode_war", glyph: "swords", name: "Bell War", line: tries(left), go: () => app.go("war") }; }
  if (g.raid && !g.raid.broken && day <= 2) { const left = RAID_TRIES - (g.raid.tries[`${s.id}|${dayKey(now)}`] ?? 0); if (left > 0) return { pic: "mode_raid", glyph: "boss", name: "Raid", line: tries(left), go: () => app.go("raid") }; }
  return null;
}
export function mountHome(root: HTMLElement, app: RideApp): void {
  const s = app.save, pw = power(s, app.hall), deep = s.lineOpen > 30, level = deep ? 31 + s.deepest : s.lineOpen, need = recommendedPower(level), m = matchup(pw, need), first = s.stats.runs === 0, back = app.resume ?? null, rk = rankView(s, pw), even = first || back ? null : evenLine(app), open2 = s.lineOpen >= 2;
  const gear = first ? null : gearNow(app), up = first || gear!.all > 0 ? undefined : upgrades(s, app.hall).find((u) => !u.short), P = powerNumber(s.id, pw), near = [...s.contracts].sort((a, b) => b.n / CONTRACT_BY_ID[b.id].goal - a.n / CONTRACT_BY_ID[a.id].goal)[0];
  // the run that would start now, so the picture is the real first stop
  const next = deep ? null : startRun(s, { mode: "line", level, hall: app.hall, now: app.now() }).offers[0], pay = payFactor(pw, need);
  const go = () => (back ? back.go() : deep ? app.go("lines") : app.play({ mode: "line", level }));
  const words = back ? back.title : deep ? "Choose the rule" : `Ride line ${level}`;
  const HINT: Record<string, string> = { Gear: "word:itemlevel", Contests: "word:target", "Daily Bell": "board:daily", Contract: "word:contract", Contracts: "word:contract", "Bell War": "word:war", Raid: "word:raid", Ringers: `ringer:${s.ringer}` };
  /** the two places at home that have no tab: the bench, with how much is new there, and the scrap shop */
  const kit = (id: ScreenId, name: string, icon: string, hint: string, fresh: number) => h("div.iconcap", null, h("button.iconbtn", { class: `to${id}`, onclick: () => app.go(id), "data-hint": hint, "aria-label": fresh ? `${name}, ${fresh} new ${fresh === 1 ? "thing" : "things"} to do` : name }, ic(icon, 24), fresh > 0 && h("b.newn", null, fresh > 9 ? "9+" : fresh)), h("span", { "aria-hidden": "true" }, name));
  const tile = (p: HTMLElement, name: string, line: string | HTMLElement, f: () => void, cls = "") => h("button.tile", { class: cls, "data-hint": HINT[name], onclick: f }, p, h("span.t1line", null, name), typeof line === "string" ? h("span.t2line", null, line) : line);
  // four places that never move. From the third run a place turns into a paper ticket while something there is worth doing today
  const today = s.stats.runs >= 3, build = firstBuild(s), left = near ? CONTRACT_BY_ID[near.id].goal - near.n : 0, gt = today ? guildToday(app) : null;
  const daily = tile(plate("mode_daily", 50, 0, "trophy"), "Contests", "Win marks", () => app.go("events"));
  if (!first && open2) void app.provider.triesLeft("daily", s, app.now()).then((k) => { if (!k) return; if (today) daily.replaceWith(tile(plate("mode_daily", 50, 0, "trophy"), "Daily Bell", inShort(864e5 - (app.now() % 864e5)), () => app.go("events"), "today")); else daily.querySelector(".t2line")!.textContent = "Daily ready"; }).catch(() => {});
  screen(root, app, { tab: first ? undefined : "home", point: build ? "depot" : undefined, cls: `home see ride-home${first ? " first" : ""}${even !== null ? " twoways" : ""}` },
    h("header.who", null, h("div.name", null, h("button.myface", { onclick: () => app.go("ringers"), "aria-label": `Riding as ${RINGERS[s.ringer].name}. Choose a Ringer` }, face(s.ringer, 46)), h("button.nm", { onclick: () => app.go("profile"), "aria-label": `${s.name}, your profile` }, h("b", null, myName(app)), h("span", null, `${RINGERS[s.ringer].name}, level ${levelFromXp(s.ringerXp[s.ringer]).lv}`), titleOf(s) && h("span.mytitle", null, titleOf(s)))),
      !first && h("div.iconcap", null, h("button.iconbtn.tobook", { onclick: () => app.go("book"), "data-hint": "word:book", "aria-label": stampsDue(s) ? "Field book, new stamps" : "Field book" }, ic("contract", 22), stampsDue(s) > 0 && h("span.dot")), h("span", { "aria-hidden": "true" }, "Book")), !first && h("div.iconcap", null, h("button.iconbtn", { onclick: () => app.go("store", { from: "home" }), "data-hint": "word:store", "aria-label": "Store" }, ic("store", 22)), h("span", { "aria-hidden": "true" }, "Store")), h("div.iconcap", null, h("button.iconbtn", { onclick: () => app.go("settings"), "aria-label": "Settings" }, ic("settings", 22)), h("span", { "aria-hidden": "true" }, "Settings"))),
    h("button.emblem", { "data-hint": "word:power", onclick: () => app.go("power"), "aria-label": `Power ${n(pw)}. See what adds to it` }, art("power", 104, "damage"), h("span", null, h("span.cap", null, "Power"), P.el), P.up > 0 && h("span.plus", null, `+${n(P.up)}`)),
    !first && h("div.homekit", null, kit("bench", "Bench", "bench", "word:homebench", benchNews(s, app.hall)), kit("shop", "Shop", "scrap", "word:shop", 0)),
    !first && (rk.due.length ? collectStrip(root, app) : (!back && sideCard(app)) || nextStrip(app)),
    !first && coins(app),
    h("div.space", null, !first && h("button.swapper.athome", { onclick: () => app.go("ringers"), "aria-label": `Riding as ${RINGERS[s.ringer].name}. Switch character` }, ic("swap", 20), "Switch character")),
    h("div.base", null,
      h("div.lever", { "data-left": true },
        h("button.pullme", { "data-hint": back ? undefined : "word:danger", onclick: go, "aria-label": `${words}. ${back ? back.sub : `${m.word}, needs ${n(need)} Power`}` },
          h("span.strip", null, art(next ? `plan_${planOf(next.spec).id}` : "mode_deep", 360, "map"), h("span.shade"), h("span.where", { class: back ? "full" : "" }, h("b", null, back ? "On the way" : next ? lineOf(level).name : `Depth ${level - 30}`), h("span", null, back ? back.sub : next ? lineOf(level).line : "Choose a rule"), !back && !first && h("span.needs", null, `Needs ${n(need)} Power`)), !back && !first && h("span.stamp", { class: HARD[m.word].cls }, m.word)),
          h("span.main.go", null, ic("tram", 30), h("span", null, words)),
          !first && !back && h("span.pays", null, h("span", null, "Pays"), deep ? chip("core", "2 boss cores") : chip("core", "Boss core"), chip("chest", "4 gear"), pay >= 1.05 && h("b.good", null, `+${Math.round((pay - 1) * 100)}% for the risk`))),
        !first && !back && h("button.side.rides", { onclick: () => app.go("lines") }, ic("map", 20), "All rides"),
        !first && !back && guestChip(app), !first && !back && mateChip(app)),
      even !== null && h("button.side.evenline", { onclick: () => app.play({ mode: "line", level: even }), "aria-label": `Ride line ${even} instead, ${matchup(pw, recommendedPower(even)).word === "Even" ? "an even fight" : "an easy one"}` }, ic("tram", 22), `Line ${even}, ${matchup(pw, recommendedPower(even)).word === "Even" ? "even fight" : "easy ride"}`),
      back?.drop && h("button.text.letgo", { onclick: back.drop }, back.dropText ?? "Take it home now"),
      first ? h("p.hint", null, "The dead hunt by sound. Throw your bell to lead them away.") : h("div.tiles", { class: `n${[!!(up || build || gear!.all > 0), open2, !!near, true].filter(Boolean).length}` },
        build ? h("button.tile.lit.glow", { onclick: () => app.go("depot"), "aria-label": `Build the ${build.name}. You can pay for it now` }, plate(`build_${build.id}`, 50, 0, build.id), h("span.t1line.two", null, "Build the ", h("br"), build.name))
          : gear!.all > 0 ? tile(plate(gear!.wear.length ? "chest" : "tab_gear", 50, 0, "gear"), "Gear", h("span.t2line.gainy", null, `+${n(gear!.all)} Power`), () => app.go("gear"), "lit")
          : up && tile(plate(up.pic, 50, up.tier, up.glyph), up.kind === "build" ? "Build" : up.kind === "equip" ? "Equip" : "Upgrade", h("span.t2line.gainy", null, `+${n(up.gain)} Power`), () => open(app, up), "lit"),
        open2 && daily,
        near && (today && near.n >= CONTRACT_BY_ID[near.id].goal * 0.7 ? tile(contractPlate(near.id, 50), "Contract", `${n(Math.max(1, left))} to go`, () => app.go("contracts"), "today")
          : tile(contractPlate(near.id, 50), "Contracts", !near.n ? h("span.t2line.paysit", { "aria-label": `Pays ${n(Math.round(CONTRACT_BY_ID[near.id].pay.scrap * yieldAt(s.lineOpen)))} scrap and more` }, "Pays ", art("scrap", 20), n(Math.round(CONTRACT_BY_ID[near.id].pay.scrap * yieldAt(s.lineOpen)))) : h("span.t2line", null, bar(near.n / CONTRACT_BY_ID[near.id].goal, "b", `Closest contract, ${near.n} of ${CONTRACT_BY_ID[near.id].goal}`)), () => app.go("contracts"))),
        gt ? tile(plate(gt.pic, 50, 0, gt.glyph), gt.name, gt.line, gt.go, gt.gold ? "today gold" : "today")
          : tile(plate(`face_${s.ringer}`, 50, 0, "person"), "Ringers", `${s.ringersOwned.length} of ${RINGER_IDS.length}`, () => app.go("ringers")))));
  app.stage?.view("home", { ringer: s.ringer }); if (app.stage && !first) app.stage.onPick = () => app.go("ringers");
}

/** The words on a button that starts a ranked ride. The same everywhere, so nobody spends the only try unknowingly. */
export const rankedLabel = (left: number | null | undefined): string => (left === 0 ? "Practice" : left ? `Ride ranked, ${left} ${left === 1 ? "try" : "tries"}` : "Ride ranked");
/** Where today's Daily Bell or this week's line starts. The same for everyone, so it can be told before the ride. */
export function startsAt(app: App, mode: "daily" | "weekly"): { pic: string; text: string } { const z = startRun(app.save, { mode, hall: app.hall, now: app.now() }).offers[0].spec, p = planOf(z); return { pic: `plan_${p.id}`, text: `${mode === "daily" ? "Today" : "Starts"} at ${p.name.replace(/^The /, "the ")}, ${place(z.biome)}` }; }
// ------------------------------------------------------------------ every way to play: the route map
type Pick = { k: "line"; l: number } | { k: "daily" | "weekly" | "night" | "single" | "deep" };
export function mountLines(root: HTMLElement, app: App, arg?: unknown): void {
  const s = app.save, pw = power(s, app.hall), deep = s.lineOpen > 30, top = Math.min(30, s.lineOpen), depth = s.deepest + 1;
  const dock = h("section.dock", { "aria-live": "polite" }), nodes = new Map<string, HTMLElement>();
  const tries: Partial<Record<"daily" | "weekly", number | null>> = {};
  let rule: RuleId | null = deep ? deepRules(s, depth)[0] : null, now: Pick = typeof arg === "number" && arg >= 1 && arg <= s.lineOpen && arg <= 30 ? { k: "line", l: arg } : deep ? { k: "deep" } : { k: "line", l: top };
  const key = (p: Pick) => (p.k === "line" ? `l${p.l}` : p.k);
  const choose = (p: Pick, slide = true) => {
    nodes.get(key(now))?.classList.remove("sel"); now = p; const el = nodes.get(key(p)); el?.classList.add("sel");
    const t = ticket(p); if (slide && moves()) t.classList.add("slide"); dock.replaceChildren(t);
  };
  const ticket = (p: Pick): HTMLElement => {
    const card = (pics: HTMLElement, name: string, line: string, extra: (HTMLElement | false | null)[], label: string | null, go: () => void, stamp?: string, key = "mode:line", also: HTMLElement | null = null, kind = "") => h("div.fr-ticket.stub", null, h("div.r", null, pics, h("div.grow", null, h("h2.withq", null, name, mark(key)), h("p.small", null, line)), stamp && why("word:danger", `stamp ${HARD[stamp].cls}`, stamp)), extra, label && kind !== "same" && mateChip(app, "inrow"), label && h("div.gorow", null, also, h("button.main.go", { onclick: go }, ic("tram", 26), label)));
    if (p.k === "line") {
      const l = p.l, L = lineOf(l), need = recommendedPower(l), isOpen = l <= s.lineOpen, best = s.linesDone[l], m = matchup(pw, need), photo = h("div.photo", null, art(`plan_${L.first}`, 96, "map")), help = isOpen && modesOf(s).line === l && modesOf(s).falls >= 2;
      const waits = h("div.tkwho", { "aria-label": `${L.line}. ${seenFoe(s, L.boss) ? FOES[L.boss].name : "Someone new"} waits at the end` }, faceOf(s, L.foe, 32), faceOf(s, L.boss, 38, "red"), h("span", null, L.line)), sub = `Line ${l}${isWall(l) ? ", a hard one" : ""}`;
      if (!isOpen) return card(photo, L.name, `${sub}. Finish line ${l - 1} first`, [waits, h("div", { class: "newhere" }, brings(l).slice(0, 4).map((b) => bringChip(s, b)))], null, () => {}, undefined, isWall(l) ? "word:wall" : "mode:line");
      const rows = marksRows(s, l), marks = h("details.tkmarks", { open: (globalThis.innerHeight ?? 844) >= 900 }, h("summary", null, pips(s, l), `${markCount(s, l)} of 3 marks`, h("u", null, "Show")), rows);
      return card(photo, L.name, best ? `${sub}. Best ${n(best)}` : sub, [waits, pull(pw, need), help && h("div.tkbox", null, art("chest", 34, "chest"), h("span", null, "A box waits at the first stop. Take one of two"), mark("word:helpbox")), marks], `Ride line ${l}`, () => app.play({ mode: "line", level: l }), m.word, isWall(l) ? "word:wall" : "mode:line");
    }
    if (p.k === "deep") { const need = recommendedPower(30 + depth); return card(plate("mode_deep", 60, 5, "noise"), `Deep Line ${depth}`, "Choose a rule", [pull(pw, need), h("div.ruleset", { role: "group", "aria-label": "Rule" }, deepRules(s, depth).map((r) => h("button", { class: r === rule ? "sel" : "", "data-hint": `rule:${r}`, "aria-pressed": r === rule ? "true" : "false", onclick: () => { rule = r; choose({ k: "deep" }, false); } }, art(`rule_${r}`, 40, RULE_IC[r]), h("b", null, RULES[r].name), h("span", null, `+${Math.round(RULES[r].score * 100)}%`)))), h("p.small", null, RULES[rule!].brief)], "Ride the Deep Line", () => app.play({ mode: "deep", level: 30 + depth, extraRule: rule }), matchup(pw, need).word, "board:deep"); }
    if (p.k === "night") return card(plate("mode_night", 60, 0, "endless"), "Long Night", "One zone. Last as long as you can", [], "Start the night", () => app.play({ mode: "night" }), undefined, "board:night");
    if (p.k === "single") return card(plate("mode_single", 60, 0, "tram"), "Single stop", `One zone at line ${top}, about 4 minutes`, [pull(pw, recommendedPower(top))], "Ride one stop", () => app.play({ mode: "single", level: top }), matchup(pw, recommendedPower(top)).word, "mode:single");
    const id = p.k as "daily" | "weekly", left = tries[id], on = startsAt(app, id);
    return card(plate(`mode_${id}`, 60, 0, id === "daily" ? "bell" : "flag"), id === "daily" ? "Daily Bell" : "Weekly Line", id === "daily" ? "One zone. Same Ringer and kit for all" : "Three zones and a boss. Same Ringer and kit for all", [h("div.onnow", null, h("div.photo", null, art(on.pic, 96, "map")), h("b", null, on.text)), h("p.small.tries", null, left === 0 ? "Ranked tries used. Practice as often as you like" : left ? `${left} ranked ${left === 1 ? "try" : "tries"} left` : "Your Power does not count here")], rankedLabel(left), async () => { const t = await app.provider.triesLeft(id, s, app.now()); app.play({ mode: id }, t === 0); }, undefined, `board:${id}`, left ? h("button.side.practise", { onclick: () => app.play({ mode: id }, true) }, "Practice first") : null, "same");
  };
  const mode = (p: Pick, pc: string, glyph: string, name: string, sub: string) => { const el = h("button.mode", { onclick: () => choose(p) }, h("span.shot", null, art(pc, 118, glyph)), h("b", null, name), h("span.under", null, sub)); nodes.set(key(p), el); return el; };
  const map = lineList(app, pw, face(s.ringer, 42), (l) => choose({ k: "line", l }), nodes);
  screen(root, app, { title: "All rides", sub: marksHeld(s) ? `${n(pw)} Power. ${marksHeld(s)} of 90 marks` : `You have ${n(pw)} Power`, back: "home", tab: "home", cls: "ride-map" },
    h("div.modes", { role: "group", "aria-label": "Other rides" }, s.lineOpen < 2 ? null : [deep && mode({ k: "deep" }, "mode_deep", "noise", "Deep Line", `Depth ${depth}`), mode({ k: "daily" }, "mode_daily", "bell", "Daily Bell", "Same for all"), mode({ k: "weekly" }, "mode_weekly", "flag", "Weekly Line", "Same for all"), mode({ k: "night" }, "mode_night", "endless", "Long Night", "Your gear")], mode({ k: "single" }, "mode_single", "tram", "Single stop", "4 minutes"), openModes(s).length > 0 && h("button.mode", { onclick: () => app.go("sides") }, h("span.shot", null, art("job_lamps", 118, "star")), h("b", null, "Side rides"), h("span.under", null, `${openModes(s).length} open`)), s.lineOpen >= 2 && h("button.mode", { onclick: () => app.go("events") }, h("span.shot", null, art("mode_war", 118, "trophy")), h("b", null, "Contests"), h("span.under", null, "See prizes"))),
    h("div.mapwrap", null, map, dock));
  for (const id of ["daily", "weekly"] as const) void app.provider.triesLeft(id, s, app.now()).then((left) => { tries[id] = left; const u = nodes.get(id)?.querySelector(".under"); if (u && left !== null) u.textContent = left ? `${left} ${left === 1 ? "try" : "tries"} left` : "Practice"; if (now.k === id) choose({ k: id }, false); }).catch(() => {});
  choose(now, false);
  // once the caller has put the page at its top, bring the stop with your Ringer above the ticket
  if (now.k === "line") { const l = now.l; void Promise.resolve().then(() => nodes.get(`l${l}`)?.scrollIntoView?.({ block: "nearest" })); }
}
// ------------------------------------------------------------------ route tickets, between stops
const matchMedia1 = (q: string) => typeof matchMedia === "function" && matchMedia(q).matches;
const TIMES = ["Dusk", "Evening", "Midnight", "Before dawn"];
export function mountRoute(root: HTMLElement, app: App, run: Run, pick: (i: number) => void, home: () => void, swap?: () => void): void {
  const s = app.save, mast = s.depot.mast, swaps = routeSwaps(s, app.hall) - run.routeRerolls, last = run.stop === run.stops - 1 && run.stops > 1; let taken = false;
  const card = (o: Offer, i: number) => {
    const z = o.spec, plan = planOf(z), mood = moodOf(z), neu = newHaz(z), first = !s.director.seen[`l:${plan.id}`] && !run.played.some((p) => planOf(p.offer.spec).id === plan.id), m = matchup(run.power, o.rec || POWER_ONE), boss = z.job === "boss", foes: FoeId[] = boss ? [bossOf(o)] : (Object.keys(mixOf(z).w) as FoeId[]).filter((f) => f !== "drifter" && (FOE_LINE[f] ?? 1) <= run.level).sort((a, b) => Number(b === z.foe) - Number(a === z.foe)), known = boss || mast >= 1 || run.equal;
    const pay = o.reward === "core" ? { p: "core", g: "core", t: 5, name: "Boss core", sub: "and gear" } : o.reward ? { p: slotPic[o.reward], g: o.reward, t: tierOfLine(Math.min(30, run.level)), name: slotName(o.reward), sub: `${TIERS[tierOfLine(Math.min(30, run.level))].name} or better` } : null;
    const twist = twistOf(plan.id), tw = twist ? TWISTS[twist] : null, helpsWith = helps(s, o, known ? foes : []), chipOf = (cls: string, icon: string, text: string, hint: string) => h("span.ttag", { class: cls, "data-hint": hint }, ic(icon, 18), h("b", null, text));
    const go = () => { if (taken) return; taken = true; el.classList.add("punched"); app.sound?.("uiconfirm"); soon(350, () => { if (root.contains(el)) pick(i); }); };
    const more = h("div.tmore", { hidden: true },
      h("p.planline", { "data-hint": `plan:${plan.id}` }, `${plan.line}. ${TIMES[z.time]}.`),
      tw && h("p.tline", null, h("b", null, `${tw.name}: `), small1(tw.line)), mood && h("p.tline", { "data-hint": `mood:${mood.id}` }, h("b", null, `${mood.name}: `), small1(mood.line)), neu && h("p.tline", { "data-hint": `haz:${neu}` }, h("b", null, "New here: "), small1(nameOf(`haz:${neu}`))),
      h("p.tline", null, h("b", null, `${boss ? FOES[bossOf(o)].name : JOBS[z.job].name}: `), small1(boss ? FOES[bossOf(o)].line : JOBS[z.job].brief)), helpsWith && h("p.tline", null, h("b", null, "Contract: "), small1(helpsWith)),
      z.rules.map((r) => h("span.seal", { "data-hint": `rule:${r}`, class: RULES[r].score >= 0.2 ? "red" : "" }, h("span.wax", null, art(`rule_${r}`, 50, RULE_IC[r])), h("span.grow", null, h("b", null, RULES[r].name), h("span", null, RULES[r].brief)), h("b.bonus", null, `+${Math.round(RULES[r].score * 100)}%`, h("i", null, "score")))),
      !boss && h("span.foes", null, known ? [h("span", null, "Expect"), foes.slice(0, 4).map((f) => { const c = round(`foe_${f}`, 40); c.setAttribute("data-hint", `foe:${f}`); return c; }), h("span.names", null, foes.slice(0, 3).map((f) => `${FOES[f].name}s`).join(", "))] : [h("span", null, "Expect"), h("span.coin.q", null, "?"), h("span.coin.q", null, "?"), h("span.names", null, app.save.depot.mast ? "Your Radio Mast can show these" : "Build the Radio Mast to see who is here")]));
    const info = h("button.tinfo", { "aria-expanded": "false", "aria-label": `Details of ${plan.name}`, onclick: () => { const on = more.hidden === true; more.hidden = !on; info.setAttribute("aria-expanded", String(on)); el.classList.toggle("open", on); info.replaceChildren(on ? "Less" : "Details"); } }, "Details");
    const el = h("div.fr-ticket.tk", null, h("button.ride", { "aria-label": `${plan.name}, ${place(z.biome)}, ${TIMES[z.time]}. ${first ? "New street. " : ""}${plan.line}. ${tw ? `${tw.name}: ${small1(tw.line)}. ` : ""}${mood ? `${mood.name}: ${small1(mood.line)}. ` : ""}${neu ? `New here: ${small1(nameOf(`haz:${neu}`))}. ` : ""}${JOBS[z.job].name}: ${JOBS[z.job].brief}. ${run.equal ? "" : `${m.word}. `}${z.rules.map((r) => `${RULES[r].name}: ${RULES[r].brief}. `).join("")}${helpsWith ? `Helps a contract: ${small1(helpsWith)}. ` : ""}${pay ? `Pays ${pay.name}` : ""}`, onclick: go },
      h("span.view", null, art(`plan_${plan.id}`, 360, "map"), h("span.shade"), helpsWith ? h("span.newst.pact", null, "Contract") : first && h("span.newst", null, "New street"), h("b", null, plan.name), h("span.spot", null, place(z.biome)), !run.equal && h("span.danger", { "data-hint": "word:danger" }, skulls(m.word), h("i", { class: HARD[m.word].cls }, m.word))),
      h("span.job", { "data-hint": boss ? `foe:${bossOf(o)}` : `job:${z.job}` }, art(boss ? `foe_${bossOf(o)}` : `job_${z.job}`, 52, z.job), h("span.grow", null, h("b", null, boss ? FOES[bossOf(o)].name : JOBS[z.job].name), pay && h("span", null, pay.name === "Boss core" ? "Pays a boss core" : `Pays: ${small1(pay.name)}`)), pay && h("span.pay", { "data-hint": o.reward === "core" ? "mat:cores" : `slot:${o.reward}` }, plate(pay.p, 50, pay.t, pay.g))),
      h("span.ttags", null, tw && chipOf(`x-${twist}`, TWIST_IC[twist!], tw.name, `plan:${plan.id}`), mood && chipOf(`m-${mood.id}`, MOOD_IC[mood.id], mood.name, `mood:${mood.id}`), z.rules.map((r) => chipOf("r1", RULE_IC[r], RULES[r].name, `rule:${r}`)), neu && chipOf("fresh", "star", nameOf(`haz:${neu}`), `haz:${neu}`))),
      h("div.tfoot", null, info, h("button.board", { "aria-label": `Board for ${plan.name}`, onclick: go }, ic("tram", 22), "Board")), more, h("span.aboard", { "aria-hidden": "true" }, "Aboard"));
    return el;
  };
  const name = run.mode === "line" ? lineName(run.level) : `${MODE_NAME[run.mode]}${run.mode === "deep" ? `, depth ${run.level - 30}` : ""}`;
  const track = h("div.track", { role: "img", "aria-label": `${run.stop} of ${run.stops} stops done` }, Array.from({ length: run.stops }, (_, i) => { const p = run.played[i], end = i === run.stops - 1, end1 = end && run.mode === "line" ? faceOf(s, lineOf(run.level).boss, 38, "red") : null; return h("span", { class: i < run.stop ? "done" : i === run.stop ? "here" : "" }, p ? round(`plan_${planOf(p.offer.spec).id}`, 38, "", "check") : end ? end1 ?? round("job_boss", 38, "red") : i === run.stop ? face(run.ringer, 38) : h("span.coin.q", { style: "width:38px;height:38px" }, String(i + 1))); }));
  /** ending the ride is asked twice: it can't be taken back */
  const leaveNow = () => { let sure = false; const w = h("span", null, "End the ride here"), b = h("button.side.quiet1.endride", { onclick: () => { if (taken) return; if (sure) return home(); sure = true; b.classList.add("sure"); w.textContent = "Tap again to end the ride"; soon(3500, () => { sure = false; b.classList.remove("sure"); w.textContent = "End the ride here"; }); } }, ic("depot", 20), w); return b; };
  screen(root, app, { title: last ? "The terminus" : run.stops > 1 ? `Stop ${run.stop + 1} of ${run.stops}` : name, sub: `${run.stops > 1 ? `${name}. ` : ""}${last ? "Win here and the line is clear" : run.offers.length > 1 ? "Pick your ticket" : "Ready when you are"}`, cls: "ride-route" },
    run.stops > 1 && h("div.sofar", null, track, h("div.vitals", null, ic("health", 22), bar(run.hp, "d", `Health ${Math.round(run.hp * 100)}%`), h("b", null, `${Math.round(run.hp * 100)}%`), run.stop > 0 && h("span.pts", null, h("b", null, n(runScore(run))), " points")),
      run.finds.length > 0 && h("div.gems", { role: "img", "aria-label": `Finds: ${run.finds.map((f) => FIND_BY_ID[f]?.name ?? f).join(", ")}` }, Object.entries(run.finds.reduce((a, f) => { const k = FIND_BY_ID[f]?.fam ?? "grit"; a[k] = (a[k] ?? 0) + 1; return a; }, {} as Record<string, number>)).map(([f, c]) => h("span", { class: `gem ${f}`, "data-hint": `chime:${f}` }, h("i", null, ic(f, 16)), h("b", null, `${c} ${FAMILIES[f as keyof typeof FAMILIES].name}`))))),
    swap && riderChip(run, () => { if (!taken) swap(); }),
    run.mate && h("p.withyou", { "data-hint": "word:mate", class: run.mateDown ? "down" : "" }, personFace(run.mate, 34), h("span", null, h("b", null, run.mate.name), run.mateDown ? " is hurt and waits on the tram" : ` rides with you. ${TRADES[run.mate.trade].line}`)),
    h("div.hand", { class: `h${run.offers.length}` }, run.offers.map(card)), h("p.note.holdto", null, matchMedia1("(pointer: coarse)") ? "Press and hold a picture to see what it is" : "Point at a picture to see what it is"),
    h("div.pair", null, swaps > 0 && run.offers.length > 1 && h("button.side", { onclick: () => { if (!taken && rerollRoute(run, routeSwaps(s, app.hall))) mountRoute(root, app, run, pick, home, swap); } }, ic("replay", 20), `New tickets (${swaps})`), run.stop > 0 && !run.equal ? leaveNow() : !run.stop && (run.board === null || run.board === "deep") && h("button.side", { onclick: () => { if (!taken) home(); } }, ic("depot", 20), "Not now")));
}

// ------------------------------------------------------------------ coming home
/** One concrete thing to do better, from how the run ended. */
const TIP: Record<ModeId, { head: string; text: string }> = {
  junk: { head: "Weld before it runs dry", text: "Welding fills a gun again. Do it when the last shots are left, not after." }, watch: { head: "Shut one side, watch the other", text: "Put barricades and mines where the arrows point, and ring your bell far from the big one." },
  cavein: { head: "Run past them", text: "Dash through a gap and keep going. There is time to fight at every third lamp." }, quiet: { head: "Slower, and round the back", text: "Creep, and strike from behind. When one sees you, throw the bell and step out of sight." }, bosses: { head: "Keep the heal for the last one", text: "Lead each boss past the drums. The third is the toughest." },
};
function lesson(app: App, run: Run, item1: (id: number) => void = (id) => app.go("item", id)): { pic: string; glyph: string; head: string; text: string; go?: () => void; label?: string } {
  const p = run.played[run.played.length - 1], need = recommendedPower(run.level), r = p?.result, o = p?.offer, up = upgrades(app.save, app.hall).find((u) => !u.short);
  if (isMode(run.mode)) return { pic: MODES[run.mode].pic, glyph: MODES[run.mode].glyph, ...TIP[run.mode] };
  if (!run.equal && run.power < need * 0.92) return { pic: "power", glyph: "damage", head: `You had ${n(run.power)} Power of ${n(need)}`, text: up ? `${up.name} adds ${n(up.gain)} right now.` : "Ride an easier line once for scrap, then come back.", go: up && (() => (up.kind === "build" ? open(app, up) : item1(up.id as number))), label: up?.kind === "build" ? "Build it" : up?.kind === "equip" ? "Equip it" : "Upgrade it" };
  if (o?.spec.job === "boss") { const b = bossOf(o), t: Record<string, string> = { sexton: "It follows the loudest thing. Throw your bell at a drum, then fire.", haulback: "It charges at noise. Ring a bell by a wall and step aside.", choir: "Shoot when it stops singing. Until then, keep moving.", lamplighter: "Stay by a lamp. It is weaker in the light." }; return { pic: `foe_${b}`, glyph: "boss", head: `${FOES[b].name} stopped you`, text: t[b] }; }
  if (r && r.stirMax >= 4) return { pic: "siren", glyph: "stir", head: "It got too loud", text: "Use a quiet tool or creep until Stir drops, then fight." };
  if (o?.spec.rules.length) { const k = o.spec.rules[0]; return { pic: `rule_${k}`, glyph: RULE_IC[k], head: `${RULES[k].name} is hard`, text: run.equal ? `${RULES[k].brief}.` : `${RULES[k].brief}. Pick a ticket without it next time.` }; }
  if (r && r.kills > 20 && r.hazardKills < r.kills * 0.2) return { pic: "firebomb", glyph: "firebomb", head: "Let the city do it", text: "Ring your bell beside a drum or a car, then shoot that." };
  const f = o && (Object.keys(mixOf(o.spec).w) as FoeId[]).find((x) => x !== "drifter" && (FOE_LINE[x] ?? 1) <= run.level);
  return f && f !== "skitter" ? { pic: `foe_${f}`, glyph: "boss", head: `Watch for the ${FOES[f].name}`, text: `${FOES[f].line}.` } : { pic: "hand", glyph: "bell", head: "Bell first", text: "Throw it away from you, then walk the other way." };
}
type Stuff = "scrap" | "bronze" | "meds" | "cores" | "marks";
/** What a material is for, said once, with the place to use it when it can be used right now. */
function meaning(app: App, k: Stuff): { text: string; to?: "gear" | "depot" | "guild"; label?: string } {
  const s = app.save, d = app.hall.discount, worn = SLOT_IDS.map((q) => item(s, q)).filter((i): i is Item => !!i), pay = DEPOT.some((b) => priced(s, b.id).can), text = explain(`mat:${k}`, app)!.text;
  if (k === "scrap") return { text, ...(worn.some((i) => i.lv < levelCap(i.tier) && levelCost(i.lv, d) <= s.scrap) ? { to: "gear", label: "Gear" } : {}) };
  if (k === "bronze") return { text, ...(pay ? { to: "depot", label: "Depot" } : {}) };
  if (k === "meds") return { text, ...(priced(s, "infirmary").can || priced(s, "greenhouse").can ? { to: "depot", label: "Depot" } : {}) };
  if (k === "cores") return { text, ...(worn.some((i) => { const c = tierCost(i.tier, d); return i.tier < 5 && i.lv >= levelCap(i.tier) && s.cores >= c.cores && s.bronze >= c.bronze; }) ? { to: "gear", label: "Gear" } : {}) };
  return s.lineOpen >= 3 ? { text, to: "guild", label: "Guild" } : { text: `${text} Guilds open at line 3.` };
}
/** Another screen on top of the results. It closes back to them, so nothing is lost by looking. */
function sheetOver(under: HTMLElement, app: App, draw: (host: HTMLElement, a: App) => void, closed: () => void): void {
  under.querySelector(".over1")?.remove(); const from = document.activeElement as HTMLElement | null, host = h("div.over1in");
  const shut = () => { if (!box.isConnected) return; box.remove(); useTips(app); closed(); from?.focus?.({ preventScroll: true }); };
  const box = h("div.over1", { role: "dialog", "aria-modal": "true", "aria-label": "A closer look" }, host, h("div.over1foot", null, h("button.side", { "aria-label": "Close", onclick: shut }, ic("back", 20), "Back to results")));
  const inner: App = Object.create(app, { stage: { value: null }, go: { value: (id: ScreenId, arg?: unknown) => {
    if (id === "item") mountItem(host, inner, arg as number); else if (id === "book") mountBook(host, inner, arg as any); else if (id === "guide") mountGuide(host, inner, arg as string); else if (id === "shop") mountShop(host, inner); else if (id === "bench") mountBench(host, inner, arg); else if (id === "people") mountPeople(host, inner); else if (id === "gear" || id === "depot" || id === "home") return shut(); else { shut(); return app.go(id, arg); }
    host.scrollTop = 0;
  } } });
  under.append(box); draw(host, inner); app.sound?.("uitap", { vol: 0.5 });
}
const PART_NAME: [keyof Run["played"][number]["result"]["parts"], string][] = [["kills", "kills"], ["job", "the job"], ["peals", "peals"], ["tricks", "tricks"], ["side", "side jobs"], ["caches", "caches"], ["time", "speed"], ["health", "health"], ["rules", "rules"]];
/** Where the points came from: the four largest shares and the rest. */
function partsRow(run: Run): HTMLElement | null {
  const all = PART_NAME.map(([k, name]) => ({ name, v: run.played.reduce((a, p) => a + (p.result.parts[k] ?? 0), 0) })).filter((q) => q.v > 0).sort((a, b) => b.v - a.v); if (!all.length) return null;
  const top = all.slice(0, all.length > 4 ? 3 : 4), rest = all.slice(top.length).reduce((a, q) => a + q.v, 0); if (rest) top.push({ name: "the rest", v: rest });
  return h("div.ptrow", { "aria-label": "Where the points came from" }, top.map((q) => h("span", null, h("b", null, n(q.v)), ` ${q.name}`)));
}
/** Tricks landed and the bonus from holding the tram doors, over the whole ride. */
function featsRow(run: Run): HTMLElement | null {
  const t = new Map<TrickId, number>(); let door = 0; for (const p of run.played) { for (const [k, v] of Object.entries(p.result.tricks ?? {})) t.set(k as TrickId, (t.get(k as TrickId) ?? 0) + (v ?? 0)); door = Math.max(door, doorsOf(p.result)); }
  const list = [...t].filter(([k, v]) => v > 0 && TRICKS[k]).sort((a, b) => TRICKS[b[0]].score * b[1] - TRICKS[a[0]].score * a[1]); if (!list.length && !door) return null;
  return h("div.feats", { "aria-label": "Tricks" }, door > 0 && h("span.feat.door", null, ic("tram", 18), `Held the doors, +${n(door)}%`), list.slice(0, 4).map(([k, v]) => h("span.feat", { "data-hint": `trick:${k}` }, ic("star", 16), `${TRICKS[k].name}${v > 1 ? ` x${v}` : ""}`)), list.length > 4 && h("span.feat", null, `${list.length - 4} more`));
}
const doorsOf = (r: Run["played"][number]["result"]): number => { const v = r.doors ?? 0; return v > 0 ? v : 0; };
/** Pairs of guns and junk recipes made for the first time on this ride. */
function newRecipes(s: Save, run: Run): { id: string; name: string }[] {
  const times: Record<string, number> = {}; for (const p of run.played) for (const k of new Set(p.result.welds ?? [])) times[k] = (times[k] ?? 0) + 1;
  return Object.keys(times).filter((k) => (s.book.weld[k] ?? 0) <= times[k]).map((id) => ({ id, name: HYBRID[id]?.name ?? RECIPE[id]?.name ?? "" })).filter((q) => q.name);
}
/** The piece of the line map between a cleared line and the one it opened. The rail lights up, then its name and what is new there show. */
function railway(s: Save, from: number): { el: HTMLElement; light: () => () => void } {
  const to = from + 1, L = lineOf(to), d = "M54 40C120 -6 200 86 266 40", dot = (x: number, l: number, cls: string) => `<g class="${cls}"><circle cx="${x}" cy="40" r="24" fill="#fff3dc" stroke="${isWall(l) ? "#e2452a" : "#e0a03e"}" stroke-width="5"/><text x="${x}" y="49" text-anchor="middle" font-family="Barlow Condensed, sans-serif" font-weight="700" font-size="27" fill="#4a2a08">${l}</text></g>`;
  const map = h("div.railpic", { "aria-hidden": "true" }); map.innerHTML = `<svg viewBox="0 0 320 80" width="320" height="80"><path d="${d}" fill="none" stroke="#0a1213" stroke-width="18" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#33464a" stroke-width="11" stroke-linecap="round"/><path class="litrail" d="${d}" pathLength="100" stroke-dasharray="100 200" fill="none" stroke="#f0b24a" stroke-width="11" stroke-linecap="round"/>${dot(54, from, "a1")}${dot(266, to, "b1")}</svg>`;
  const gives = h("div.opens", null, h("div.nxcard", null, h("span.mshot", { "aria-hidden": "true" }, art(`plan_${L.first}`, 384, "map")), h("b", null, `Line ${to} is open`), h("p.nxname", null, L.name), h("p.nxline", null, `${L.line}${isWall(to) ? ". This one is hard" : ""}`)), h("span.opened", null, brings(to).slice(0, 4).map((g) => bringChip(s, g, 38)))), el = h("div.panel.fr-dark.railbox", null, map, gives), lit = map.querySelector<SVGPathElement>(".litrail")!, end = map.querySelector<SVGGElement>(".b1")!;
  return { el, light: () => { gives.style.visibility = "hidden"; end.style.opacity = ".3"; const stop = tween(650, (k) => { lit.setAttribute("stroke-dasharray", `${(k * 100).toFixed(1)} 200`); if (k >= 1) { gives.style.visibility = ""; end.style.opacity = "1"; gives.classList.add("come"); } }); return stop; } };
}
/** After a fall: the one step that helps most. */
function afterFall(app: App, run: Run, look: (id: ScreenId, arg?: unknown) => void): HTMLElement | null {
  const s = app.save, w = idea(s), u = upgrades(s, app.hall).find((q) => !q.short), other = w && typeof w.y === "number" ? s.items.find((i) => i.id === w.y)! : null, junk = w && !other ? s.junk[(w.y as { part: number }).part] : null;
  const weld: Next | null = w ? { pic: "", glyph: "scrap", text: other ? `Weld two guns into one: ${w.name}` : `Weld the ${PARTS[junk!].name.toLowerCase()} to your ${w.on}`, label: "Bench", go: () => look("bench", { on: [w.x, w.y] }) } : null;
  const up = u ? { pic: u.pic, glyph: u.glyph, text: `${u.name}: ${small1(u.what)}, +${n(u.gain)} Power`, label: u.kind === "build" ? "Depot" : "Open", share: u.gain / Math.max(1, power(s, app.hall)), go: () => (u.kind === "build" ? open(app, u) : look("item", u.id)) } : null, b = bestStep(app, run.level, { weld, up }); if (!b) return null;
  return h("button.helprow", { onclick: b.go, "aria-label": `What helps most now: ${b.text}. ${b.label}` }, b === weld ? (other ? gunArt(buildOf(other), 44) : part(junk!, 44)) : plate(b.pic, 48, b === up ? u!.tier : 0, b.glyph), h("span.grow", null, h("small", null, "What helps most now"), h("b", null, b.text)), h("span.hr-go", null, b.label, ic("next", 18)));
}
/** The one thing at home that would help most on the next ride and can be done now: a weld, someone to bring, or an upgrade. */
function helpRow(app: App, look: (id: ScreenId, arg?: unknown) => void, head = "Before you ride again"): HTMLElement | null {
  const s = app.save, w = idea(s), m = freeHand(app), up = upgrades(s, app.hall).find((u) => !u.short), row = (pic: HTMLElement, text: string, label: string, go: () => void) => h("button.helprow", { onclick: go, "aria-label": `${head}: ${text}. ${label}` }, pic, h("span.grow", null, h("small", null, head), h("b", null, text)), h("span.hr-go", null, label, ic("next", 18)));
  if (w) { const other = typeof w.y === "number" ? s.items.find((i) => i.id === w.y)! : null; return row(other ? gunArt(buildOf(other), 44) : part(s.junk[(w.y as { part: number }).part], 44), other ? `Weld two guns into one: ${w.name}` : `Weld the ${PARTS[s.junk[(w.y as { part: number }).part]].name.toLowerCase()} to your ${w.on}`, "Bench", () => look("bench", { on: [w.x, w.y] })); }
  if (m) return row(personFace(m, 44), `Bring ${m.name}. ${TRADES[m.trade].line}`, "People", () => look("people"));
  return up ? row(plate(up.pic, 48, up.tier, up.glyph), `${up.name}: ${small1(up.what)}, +${n(up.gain)} Power`, up.kind === "build" ? "Depot" : "Open", () => (up.kind === "build" ? open(app, up) : look("item", up.id))) : null;
}
/** The next ride from here, in words. leave is set for contests, which have their own way back. */
function onward(app: App, run: Run, done: () => void, leave?: string): { words: string; /** which ride, under Ride again */ again?: string; go: () => void } {
  const s = app.save, won = run.over === "cleared"; if (leave) return { words: leave, go: done };
  if (run.mode === "deep") return won ? { words: "Choose the next depth", go: () => app.go("lines") } : { words: "Ride again", again: `Depth ${run.level - 30}`, go: () => app.play({ mode: "deep", level: run.level, extraRule: run.extraRule }) };
  if (isMode(run.mode)) { const id = run.mode; return won ? { words: s.lineOpen > 30 ? "Choose the next ride" : `Ride line ${s.lineOpen}`, go: () => (s.lineOpen > 30 ? app.go("lines") : app.play({ mode: "line", level: s.lineOpen })) } : { words: `Try ${MODES[id].name} again`, go: () => app.play({ mode: id }) }; }
  if (run.over === "down") return run.mode === "single" ? { words: "Ride again", again: "The same stop", go: () => app.play({ mode: "single", level: run.level }) } : { words: "Ride again", again: `Line ${run.level}`, go: () => app.play({ mode: "line", level: run.level }) };
  if (s.lineOpen > 30) return { words: "Choose the next ride", go: () => app.go("lines") };
  return { words: `Ride line ${s.lineOpen}`, go: () => app.play({ mode: "line", level: s.lineOpen }) };
}
/** Places a new player is told about, one after each of the first rides. */
const FIRST_CARDS: { id: string; pic: string; glyph: string; head: string; text: string; go: ScreenId; arg?: string; label: string }[] = [
  { id: "bench", pic: "repeater", glyph: "scrap", head: "Join two guns at the bench", text: "Out on the street. It waits while you work.", go: "guide", arg: "word:bench", label: "How" },
  { id: "shop", pic: "tram_night", glyph: "tram", head: "A scrap shop has opened", text: "Six new things a day, in the depot.", go: "shop", label: "Look" },
  { id: "book", pic: "find_encore", glyph: "star", head: "Your field book fills itself", text: "Stamps in it pay, and add Power for good.", go: "book", label: "Open" },
];
export function mountHaul(root: HTMLElement, app: App, run: Run, x: Haul, done: () => void, won?: Prize, leave?: string, practice = false): void {
  const s = app.save, who = run.equal ? s.ringer : run.ringer, lv = levelFromXp(s.ringerXp[who]), down = run.over === "down", clear = run.over === "cleared", say = (name: string, quick: boolean, o?: { vol?: number; rate?: number; delay?: number }) => { if (!quick) app.sound?.(name, o); };
  const words = isMode(run.mode) && (clear || run.played.at(-1)?.result.died) ? (clear ? MODES[run.mode].won : MODES[run.mode].lost) : clear ? (run.mode === "night" ? "The night is over" : run.stops > 1 ? "Line clear" : "Stop clear") : run.over === "home" ? "Home safe" : run.played.at(-1)?.result.died === false ? "You left the zone" : "You went down";
  const name = run.mode === "line" ? lineName(run.level) : `${MODE_NAME[run.mode]}${run.mode === "deep" ? `, depth ${run.level - 30}` : ""}`, cleared = run.played.filter((p) => p.result.cleared).length;
  const steps: Step[] = [], top = x.ranks?.[x.ranks.length - 1], add = <T extends HTMLElement>(el: T, wait: number, show?: Step["show"]): T => { steps.push({ el, wait, show }); return el; };
  const redo: (() => void)[] = [], again = () => { const p = power(s, app.hall); plus.hidden = p <= x.power.before; plus.textContent = `+${n(p - x.power.before)}`; if (p !== shown) countUp(pwEl, shown, p); shown = p; seen.set(s.id, p); redo.forEach((f) => f()); }, look = (id: ScreenId, arg?: unknown) => sheetOver(el, app, (_, a) => a.go(id, arg), again);

  const banner = add(h("header.result", { class: down ? "lost" : "won" }, h("div.blind", null, h("h1", null, words), h("p", null, `${practice ? "Practice. " : ""}${name}${run.stops > 1 ? `. ${cleared} of ${run.stops} stops` : ""}`))), 330);
  const pts = h("b.big", null, n(x.score)), score = add(h("div.score", null, pts, h("span.cap", null, "points"), x.best && h("span.stamp.best", null, "Best yet"), mark("word:score")), 560, (quick) => { if (clear) say("answer:line", quick); else if (x.best) say("answer:best", quick); return countUp(pts, 0, x.score, { ms: 650 }); });
  const plate1 = down && !isMode(run.mode) ? fallPlate(app, run) : null, from = plate1 ? null : partsRow(run), feats = plate1 ? null : featsRow(run); if (from) add(from, 160); if (feats) add(feats, 160);

  // experience: the bar fills to its end, the number rolls, and the next level starts from nothing
  let shown = x.power.after; const pwEl = h("b.big", null, n(shown)), plus = h("span.plus", null, `+${n(x.power.after - x.power.before)}`); plus.hidden = x.power.after <= x.power.before;
  const share = lv.need ? lv.into / lv.need : 1, lvBar = bar(share, "b", "To the next level"), ups = x.level.after - x.level.before, had = [x.xp, x.xp * 2].map((q) => ({ q, l: levelFromXp(Math.max(0, s.ringerXp[who] - q)) })).find((q) => q.l.lv === x.level.before), at0 = had?.l.need ? had.l.into / had.l.need : 0;
  const byLevel = ups > 0 && had ? (() => { const c = copy(s); c.ringerXp[who] -= had.q; return power(s, app.hall, who) - power(c, app.hall, who); })() : 0, lvEl = h("b.lvnum", null, `Level ${x.level.after}`), lvUp = h("span.stamp.easy.flat", null, byLevel > 0 ? `+${n(byLevel)} Power` : "Level up"); lvUp.hidden = ups <= 0;
  const legs = [...(ups > 0 ? [{ lv: x.level.before, a: at0, b: 1 }] : []), ...Array.from({ length: Math.min(2, Math.max(0, ups - 1)) }, (_, i, ) => ({ lv: x.level.after - Math.min(2, ups - 1) + i, a: 0, b: 1 })), { lv: x.level.after, a: ups > 0 ? 0 : Math.min(at0, share), b: share }], LEG = 420;
  const climb = (quick: boolean) => {
    let over = false, t: ReturnType<typeof setTimeout> | undefined, stop = () => {}; const last = () => { over = true; clearTimeout(t); stop(); fill(lvBar, share, share, 0); lvEl.textContent = `Level ${x.level.after}`; lvUp.hidden = ups <= 0; };
    if (quick) { last(); return last; } lvUp.hidden = true;
    const leg = (i: number) => { if (over || i >= legs.length) return last(); lvEl.textContent = `Level ${legs[i].lv}`; if (i) { for (const [q, c] of [[lvEl, "roll1"], [lvBar, "flash1"]] as const) { q.classList.remove(c); void q.offsetWidth; q.classList.add(c); } say("levelup", false, { rate: 0.94 + 0.06 * i, vol: 0.8 }); lvUp.hidden = false; } stop = fill(lvBar, legs[i].a, legs[i].b, LEG - 60); t = setTimeout(() => leg(i + 1), LEG); };
    leg(0); return last;
  };
  const strength = add(h("div.panel.fr-screws.gain", null, h("div.r", null, art("power", 62, "damage"), h("div.grow", null, h("span.cap", null, "Power"), h("div.r", null, pwEl, plus))), h("div.r.lvl", null, face(who, 44), h("div.grow", null, h("div.r", null, lvEl, lvUp, h("span.right", null, `+${n(x.xp)} xp`)), lvBar))), 300 + legs.length * LEG, (quick) => { const a = countUp(pwEl, x.power.before, x.power.after), b = climb(quick); return () => { a(); b(); }; });
  seen.set(s.id, x.power.after);

  const openedLine = clear && run.mode === "line" && x.opened.some((t) => t === `Line ${run.level + 1} is open`) ? railway(s, run.level) : null; if (openedLine) add(openedLine.el, 900, (quick) => { say("tramarrive", quick, { vol: 0.5 }); const e = openedLine.light(); if (quick) e(); return e; });
  for (const id of x.lords ?? []) { const l = LOOK[`lord_${id}`]; add(h("div.panel.fr-screws.lordwon", { style: `--tint:${l.tint}`, role: "status" }, art(`ringer_lord_${id}`, 132, "star"), h("div.grow", null, h("span.cap", null, "Earned, never sold"), h("h2", null, `${l.name} is yours`), h("p.small", null, `${EARN[l.earn!].text}. Done. The armor, the arms, the bell and the car, for every Ringer you have.`), h("button.side", { onclick: () => look("store", l.id) }, ic("star", 20), "Look at it"))), 1100, (quick) => { say("peal_full", quick); return () => {}; }); }
  const kept = plate1 ? add(h("div.lesson", null, plate1, h("p.kept", null, ic("check", 20), `${cleared ? "All experience and gear is yours" : "You keep all experience"}, and most of the scrap. Everything at home is safe.`), afterFall(app, run, look)), 300) : down ? (() => { const t = lesson(app, run, (id) => look("item", id)); return add(h("div.lesson", null, h("p.kept", null, ic("check", 20), `${cleared ? "All experience and gear is yours" : "You keep all experience"}, and most of the scrap. Everything at home is safe.`), h("div.panel.fr-dark.tip1", null, h("div.r", null, plate(t.pic, 64, 0, t.glyph), h("div.grow", null, h("h3", null, t.head), h("p.small", null, t.text))), t.go && h("button.side", { onclick: t.go }, ic("up", 20), t.label)), t.go ? null : helpRow(app, look)), 300); })() : null;
  if (plate1 && kept) { const i = steps.findIndex((q) => q.el === kept), [q] = steps.splice(i, 1); steps.splice(steps.findIndex((o) => o.el === strength), 0, q); } // why it ended comes before the sums
  // what the ride brought home for good: guns, junk and people. After a fall, what stayed behind
  const mateOut = x.mate && (x.mate.up || x.mate.person.hurt) ? x.mate : null, weakNow = () => weakHand(s), MOST = 3;
  const keepGun = (g: Haul["guns"][number]) => {
    const it = g.item, foot = h("span.kg-side"), says = h("span.kg-say"), draw = () => { const it = s.items.find((q) => q.id === g.item.id) ?? g.item, k = inHand(s, it), w = weakNow(), here = s.items.includes(it); says.replaceChildren(...(!here ? [h("small", null, "Used up")] : k || !w.it ? [h("small", null, g.isNew ? `${TIERS[it.tier].name}, level ${it.lv}` : "Changed on this ride")] : [badge(faceOff(it, w.it)), h("small", null, faceOff(it, w.it).why)]));
      foot.replaceChildren(...(!here ? [] : k ? [h("span.worn", null, ic("check", 18), `In hand ${k}`)] : [h("button.side", { "aria-label": `Take ${bare(it)} in hand${w.it ? `, in place of ${bare(w.it)}` : ""}`, onclick: () => void take() }, "Take in hand")])); };
    const take = async () => { const why = await app.provider.change(s, app.hall, "equip", it.id, weakNow().slot).catch((e: Error) => e.message); if (why) return app.toast(why); app.persist(); app.sound?.("upgrade"); app.stage?.play("equip"); again(); };
    redo.push(draw); draw();
    return add(h("div.kg", null, h("button.kg-see", { onclick: () => look("bench", it.id), "aria-label": `${g.isNew ? "New gun" : "Your gun"}: ${bare(it)}. See it on the bench` }, h("span.plate", { class: `t${it.tier}` }, gunArt(buildOf(it), 56), g.isNew && h("span.dot")), h("span.grow", null, h("b", null, bare(it)), says)), foot), 220, (quick) => say("chime", quick, { rate: 1.1 }));
  };
  const shownGuns = [...x.guns].sort((a, b) => Number(b.better) - Number(a.better) || Number(b.isNew) - Number(a.isNew)), more = shownGuns.length - MOST, count1 = new Map<PartId, number>(); for (const q of x.junk) count1.set(q, (count1.get(q) ?? 0) + 1);
  const personRow = (p: Haul["people"][number]) => { const foot = h("span.kg-side"), draw = () => foot.replaceChildren(mateOf(app)?.id === p.id ? h("span.worn", null, ic("check", 18), "Riding") : h("button.side", { "aria-label": `Bring ${p.name} on the next ride`, onclick: () => void bring() }, "Bring along")), bring = async () => { const why = await app.provider.change(s, app.hall, "mate", p.id).catch((e: Error) => e.message); if (why) return app.toast(why); app.persist(); app.sound?.("rally", { vol: 0.5 }); again(); }; redo.push(draw); draw();
    return add(h("div.kg", null, h("span.kg-see", { "data-hint": `trade:${p.trade}` }, personFace(p, 56), h("span.grow", null, h("b", null, `${p.name} came home`), h("small", null, `${TRADES[p.trade].name}. ${TRADES[p.trade].line}`))), foot), 240, (quick) => say("rally", quick, { vol: 0.5 })); };
  const keptRows: HTMLElement[] = [...shownGuns.slice(0, MOST).map(keepGun), ...(count1.size ? [add(h("div.kg.kg-junk", null, h("span.kg-parts", null, [...count1].slice(0, 6).map(([q, k]) => h("span", { "data-hint": `junk:${q}`, title: PARTS[q].name }, part(q, 34), k > 1 && h("b", null, `x${k}`)))), h("span.grow", null, h("small", null, `${x.junk.length} ${x.junk.length === 1 ? "piece" : "pieces"} of junk for the bench`))), 180)] : []), ...x.people.slice(0, 3).map(personRow),
    ...(mateOut ? [add(h("div.kg", null, h("span.kg-see", null, personFace(mateOut.person, 56), h("span.grow", null, h("b", null, mateOut.person.hurt ? `${mateOut.person.name} is hurt` : `${mateOut.person.name} is level ${mateOut.person.lv}`), h("small", null, mateOut.person.hurt ? "They rest for one ride, then they can come again" : TRADES[mateOut.person.trade].at(mateOut.person.lv))))), 180)] : [])];
  const keptBox = keptRows.length ? h("section.keep", { "aria-label": "You kept" }, h("h2.withq", null, x.guns.length || x.junk.length ? "You kept" : "Your people", mark(x.guns.length || x.junk.length ? "word:kept" : "word:people")), keptRows, (x.guns.length > 0 || x.junk.length > 0) && add(h("button.side.kg-bench", { onclick: () => look("bench"), "aria-label": "Open the bench" }, ic("bench", 22), more > 0 ? `Bench, ${more} more ${more === 1 ? "gun" : "guns"}` : "Open the bench"), 120)) : null;
  const gone = x.lost.guns.length || x.lost.junk ? add(h("div.panel.fr-dark.gone", null, h("h3.withq", null, "Left behind", mark("word:kept")), h("p", null, [x.lost.guns.slice(0, 3).join(", ") + (x.lost.guns.length > 3 ? ` and ${x.lost.guns.length - 3} more` : ""), x.lost.junk ? `${x.lost.junk} ${x.lost.junk === 1 ? "piece" : "pieces"} of junk` : ""].filter(Boolean).join(", and ")), h("p.small.muted", null, "Only what you found since the last finished stop. Each stop you finish saves what you carry.")), 240) : null;
  const hardNext = clear && run.mode === "line" && s.lineOpen <= 30 && /Hard|Reckless/.test(matchup(power(s, app.hall), recommendedPower(s.lineOpen)).word), nextUp = hardNext ? helpRow(app, look, `Line ${s.lineOpen} is ${matchup(power(s, app.hall), recommendedPower(s.lineOpen)).word.toLowerCase()} for you`) : null; if (nextUp) add(nextUp, 160);

  const news1 = (pic: string, glyph: string, cap: string, head: string, text: string, foot: HTMLElement | null) => add(h("div.fr-ticket-gold.news.newgad", null, art(pic, 64, glyph), h("div.grow", null, h("span.newcap", null, cap), h("b", null, head), text && h("p.small", null, text)), foot), 260, (quick) => (cap === "New Ringer" ? say("answer:join", quick) : say("objective", quick, { vol: 0.6 })));
  /** a button that changes one thing and then says that it is done */
  const once = (go: string, label: string, on: () => boolean, did: string, change: ["gadget" | "ringer", string]) => { const foot = h("div.gadfoot"), draw = () => foot.replaceChildren(on() ? h("span.worn", null, ic("check", 20), did) : h("button.side", { "aria-label": label, onclick: () => void put() }, go)), put = async () => { const why = await app.provider.change(s, app.hall, change[0], change[1]).catch((e: Error) => e.message); if (why) return app.toast(why); app.persist(); app.sound?.("upgrade"); if (change[0] === "ringer") app.stage?.view("haul", { won: !down, ringer: change[1] }); draw(); }; draw(); return foot; };
  const news = x.opened.filter((t) => !(openedLine && t === `Line ${run.level + 1} is open`)).map((t) => {
    const g = GADGET_IDS.find((k) => t === `New gadget: ${GADGETS[k].name}`); if (g) return news1(g, g, "New gadget", GADGETS[g].name, GADGETS[g].line, once("Equip", `Equip ${GADGETS[g].name} in place of ${GADGETS[s.gadget].name}`, () => s.gadget === g, "Equipped", ["gadget", g]));
    const r = RINGER_IDS.find((k) => t === `${RINGERS[k].name} joins the depot`); if (r) return news1(`ringer_${r}`, "person", "New Ringer", t, `${RINGERS[r].trait}. Big move: ${PLAYS[r].big}`, once(`Ride as ${RINGERS[r].name}`, `Ride as ${RINGERS[r].name}`, () => s.ringer === r, "Riding now", ["ringer", r]));
    return add(h("div.fr-ticket-gold.news", null, art(t.startsWith("Guilds") ? "guildhall" : t.includes("Deep") || t.startsWith("Depth") ? "mode_deep" : "mode_line", 64, t.startsWith("Guilds") ? "guild" : "tram"), h("b", null, t)), 230); });
  if (x.opened.includes("Line 2 is open")) news.push(add(h("div.fr-ticket-gold.news", null, art("tab_boards", 64, "trophy"), h("div.grow", null, h("b", null, "Boards and contests are open"), h("p.small", null, "The Daily Bell is the same street for everyone."))), 230));
  const rank = top && add(h("div.fr-ticket-gold.news.rankup", null, art("power", 64, "damage"), h("div.grow", null, h("b", null, `New rank: ${top.name}`), rankPays(rankPay(x.ranks)))), 300, (quick) => say("rally", quick, { vol: 0.6 }));
  const mk = x.won ? add(marksWon(s, x.won), 320, (quick) => say("objective", quick, { vol: 0.6 })) : null;
  const paid = x.mode && add(sidePaid(x.mode), 420, (quick) => say("chime", quick, { vol: 0.7 }));
  const prize = won && add(h("div.fr-ticket-gold.news", null, art("marks", 64, "marks"), h("div.grow", null, h("b", null, `${n(won.marks)} marks won`), won.why.map((t) => h("p.small", null, t)), won.titles.map((t) => h("p.small", null, `New title: ${TITLES[t].name}`)))), 300);
  // small things earned, side by side
  const made = newRecipes(s, run), earned = [
    made.length > 0 && h("button.earn", { onclick: () => look("book", "bench"), "aria-label": `New ${made.length === 1 ? "recipe" : "recipes"}: ${made.map((q) => q.name).join(", ")}. See the field book` }, art("scrap", 40, "scrap"), h("span", null, h("i", null, made.length === 1 ? "New recipe" : `${made.length} new recipes`), h("b", null, made.slice(0, 2).map((q) => small2(q.name)).join(", ") + (made.length > 2 ? " and more" : "")))),
    x.stamps > 0 && h("button.earn", { onclick: () => look("book"), "aria-label": `${x.stamps} new ${x.stamps === 1 ? "stamp" : "stamps"}. Open the field book` }, art("find_encore", 40, "star"), h("span", null, h("i", null, "Field book"), h("b", null, `${x.stamps} new ${x.stamps === 1 ? "stamp" : "stamps"}`))),
    x.rank.after > x.rank.before && h("div.earn", { "data-hint": "word:rank" }, art("tab_boards", 40, "flag"), h("span", null, h("i", null, "Account rank"), h("b", null, `Now ${x.rank.after}`))),
  ].filter((q): q is HTMLElement => !!q).map((q) => add(q, 180, (quick) => say("chime", quick, { vol: 0.5 })));

  // loot: each card says what it would do to Power, and can be put on at once. The best one comes last, next to yours
  let busy = false; const gainOf = (it: Item) => { const c = copy(s); Act.equip(c, it.id, handFor(it)); return power(c, app.hall) - power(s, app.hall); }, handFor = (it: Item): SlotId => (isTool(it) && !inHand(s, it) ? weakHand(s).slot : it.slot);
  const order = x.items.map((i) => ({ i, g: gainOf(i.item) })).sort((a, b) => a.g - b.g || a.i.item.tier - b.i.item.tier || a.i.item.lv - b.i.item.lv).map((q) => q.i), bestAt = order.length - 1;
  const loot = order.map((i, at) => {
    const it = i.item, big = at === bestAt, yours = item(s, handFor(it)), foot = h("div.foot"), draw = () => {
      if (!s.items.some((q) => q.id === it.id)) { tag.hidden = true; foot.replaceChildren(h("span.muted.small", null, "Scrapped")); seeIt.disabled = true; return; }
      const on = s.equipped[it.slot] === it.id, g = gainOf(it); lvl.textContent = `Level ${it.lv}`;
      foot.replaceChildren(on ? h("span.worn", null, ic("check", 20), "Equipped") : g > 0 ? h("button.side", { "aria-label": `Equip ${i.name}, ${n(g)} more Power`, onclick: () => void equip() }, "Equip") : h("span.muted.small", null, "Weaker. In your bag"));
      tag.textContent = `+${n(g)} Power`; tag.hidden = on || g <= 0;
    }, tag = h("span.tag.good"), lvl = h("span.small", null, `Level ${it.lv}`);
    const equip = async () => {
      if (busy) return; busy = true; let why = "";
      try { why = await app.provider.change(s, app.hall, "equip", it.id, handFor(it)); } catch (e) { why = (e as Error).message; } finally { busy = false; }
      if (why) return app.toast(why);
      app.persist(); app.sound?.("upgrade"); app.stage?.play("equip", it.slot); again(); if (moves()) el1.classList.add("puton");
    };
    const pic = big && yours ? h("span.vs1", null, h("span.mine", null, h("div.plate", { class: `t${yours.tier}`, style: "width:62px;height:62px" }, itemArt(yours, 58)), h("i", null, "Yours")), ic("next", 22), h("span.fresh1", null, plate(thing(it), 112, it.tier, thing(it)), h("i", null, "New"))) : plate(thing(it), big ? 112 : 84, it.tier, thing(it));
    const seeIt = h("button.see1", { onclick: () => look("item", it.id), "aria-label": `${i.name}, ${i.slot}, level ${it.lv}. Look closer` }, pic, h("b", null, i.name), lvl) as HTMLButtonElement;
    redo.push(draw); draw();
    const el1 = add(h("div.loot", { class: `${i.lucky ? "lucky" : ""}${big ? " best1" : ""}`, style: `--glow:${TIERS[it.tier].color}` }, seeIt, tag, foot, i.lucky && h("span.stamp.best", null, "Lucky"), h("span.cover", { "aria-hidden": "true" }, ic("tram", big ? 60 : 40))), big ? 420 : 260, (quick) => { say("chime", quick, { rate: 0.8 + 0.13 * it.tier + 0.05 * at }); if (big && at > 0) say("newbest", quick, { vol: 0.6, delay: 0.12 }); });
    return el1;
  });
  const bestBtn = h("button.main.wearbest", { onclick: () => void wearAll() }), bestDraw = () => { const w = gearNow(app).worn; bestBtn.hidden = w <= 0 || !loot.length; bestBtn.replaceChildren("Wear the best", h("span.gplus", null, `+${n(w)}`)); bestBtn.setAttribute("aria-label", `Wear the best, ${n(w)} more Power`); };
  const wearAll = async () => { if (busy) return; busy = true; let why = ""; for (const w of gearNow(app).wear) { why = await app.provider.change(s, app.hall, "equip", w.id, w.slot).catch((e: Error) => e.message); if (why) break; } busy = false; if (why) app.toast(why); app.persist(); app.sound?.("powerup"); app.stage?.play("equip"); again(); };
  redo.push(bestDraw); bestDraw(); if (loot.length) add(bestBtn, 200);
  const all = [["scrap", x.scrap, "Scrap", "scrap"], ["bronze", x.bronze, "Bronze", "bronze"], ["meds", x.meds, "Medicine", "meds"], ["core", x.cores, x.cores === 1 ? "Boss core" : "Boss cores", "cores"], ["marks", x.marks, "Marks", "marks"], ["face_wren", x.rescued, x.rescued === 1 ? "Survivor" : "Survivors", ""]] as const;
  // a material earned for the first time gets a line of its own instead of a pile. Contracts, ranks and prizes can bring one too
  const extra = (k: Stuff) => x.contracts.reduce((a, c) => a + (k === "cores" ? 0 : c.pay[k]), 0) + (k === "meds" ? 0 : x.ranks?.length ? rankPay(x.ranks)[k] : 0) + (k === "marks" ? won?.marks ?? 0 : 0), offered = new Set<string>();
  const fresh = all.filter((r) => r[3] && !s.told.includes(r[3]) && r[1] + extra(r[3]) > 0), learn = fresh.map(([p, v, a, k]) => { const m = meaning(app, k as Stuff), b = h("b", null, `${v > 0 ? `+${n(v)} ` : ""}${a}`), to = m.to && !offered.has(m.to) ? m.to : null; if (to) offered.add(to);
    return add(h("div.learn", null, art(p, 54, p), h("div.grow", null, b, h("p", null, m.text)), to && h("button.side", { "aria-label": `${a}: go to ${m.label}`, onclick: () => app.go(to) }, m.label)), 170); });
  if (fresh.length) { s.told.push(...fresh.map((r) => r[3])); app.persist(); }
  const stuff = all.filter((r) => r[1] > 0 && !fresh.includes(r)).map(([p, v, a]) => { const b = h("b", null, `+${n(v)}`); return add(h("div.pile", { class: "whypile", "data-why": p === "face_wren" ? "mat:survivors" : `mat:${p === "core" ? "cores" : p}`, role: "button", tabindex: 0 }, art(p === "face_wren" ? "job_escort" : p, 48, p === "face_wren" ? "person" : p), b, h("span", null, a)), 80, () => countUp(b, 0, v, { ms: 400, show: (q) => `+${n(q)}` })); });
  const jobs = x.contracts.map((c) => add(h("div.fr-ticket.pinned.paid", null, h("div.r", null, contractPlate(c.id, 54), h("div.grow", null, h("b", null, c.text), pays(s, c.pay))), h("span.stamp.best", null, "Done")), 230));

  const card1 = s.stats.runs <= 6 && !leave ? FIRST_CARDS.find((c) => app.once?.(`card:${c.id}`)) : undefined, first1 = card1 && add(h("div.fr-ticket.news.newgad.first1", null, art(card1.pic, 56, card1.glyph), h("div.grow", null, h("b", null, card1.head), h("p.small", null, card1.text)), h("div.gadfoot", null, h("button.side", { onclick: () => look(card1.go, card1.arg), "aria-label": `${card1.head}. ${card1.label}` }, card1.label))), 200);
  const next = onward(app, run, done, leave), again1 = practice && (run.mode === "daily" || run.mode === "weekly" || run.mode === "night") ? { mode: run.mode } : null;
  const el = screen(root, app, { cls: "see ride-haul" }, banner, h("div.homecome", null, score, app.stage && h("div.hcwin", { "data-win": true, "aria-hidden": "true" })), from, feats, plate1 && kept, strength, openedLine?.el, mk, rank, gone, plate1 ? null : kept, nextUp, news, prize, paid, keptBox, earned.length > 0 && h("div.earns", null, earned),
    loot.length > 0 && h("div.wearrow", null, bestBtn), loot.length > 0 && h("div.loots", { class: loot.length === 4 ? "k3" : "" }, loot), loot.length > 0 && x.pity < 8 && h("p.pity", null, `Better gear is certain within ${8 - x.pity} more ${8 - x.pity === 1 ? "stop" : "stops"}`),
    learn.length > 0 && h("div.learns", { role: "group", "aria-label": "New materials" }, learn), stuff.length > 0 && h("div.piles", null, stuff), jobs.length > 0 && [h("h2", null, "Contracts done"), jobs], first1,
    h("div.leave", null, again1 && h("button.side", { onclick: () => app.play(again1, true) }, ic("replay", 20), "Practice again"), !leave && h("button.side.quiet1", { onclick: done }, "Home"), h("button.main", { class: leave ? "" : "go", onclick: next.go, "aria-label": next.again ? `${next.words}: ${small1(next.again)}` : undefined }, !leave && ic(next.again ? "replay" : "tram", 26), next.again ? h("span.hb-two", null, h("b", null, next.words), h("small", null, next.again)) : next.words)));
  // follow what arrives down to the gear and stop there, so the Equip buttons are on screen at the end
  let follow = moves(); const end = learn.length && (globalThis.innerHeight ?? 844) >= 700 ? learn[learn.length - 1] : loot[loot.length - 1], stop = end ? steps.findIndex((q) => q.el === end) : steps.length - 1;
  steps.forEach((q, i) => { if (i < 2 || i > stop) return; const show = q.show; q.show = (quick) => { if (follow && !quick) q.el.scrollIntoView?.({ block: "nearest", behavior: "smooth" }); return show?.(quick); }; });
  const run1 = sequence(steps); for (const k of ["wheel", "touchmove"]) el.addEventListener(k, () => { follow = false; }, { passive: true });
  el.addEventListener("click", (e) => { if (!(e.target as HTMLElement).closest(".leave")) { follow = false; if (run1.hurry()) { e.stopPropagation(); e.preventDefault(); } } }, true);
  app.stage?.view("haul", { won: !down, ringer: who, loot: x.items.map((i) => ({ pic: thing(i.item), tier: i.item.tier })) });
  if (!down && moves()) app.stage?.play(ups > 0 ? "levelup" : "cheer");
}

// ------------------------------------------------------------------ power, contracts
const SOURCE: Record<string, [string, string]> = { gear: ["tab_gear", "gear"], level: ["", "person"], mastery: ["repeater", "star"], depot: ["build_workshop", "depot"], rank: ["tab_boards", "flag"], hall: ["guildhall", "guild"], book: ["find_encore", "star"] };
const SOURCE_WHY: Record<string, string> = { gear: "word:itemlevel", level: "word:level", mastery: "word:mastery", depot: "build:workshop", rank: "word:rank", hall: "word:guild", book: "word:stamps" };
export function mountPower(root: HTMLElement, app: App): void {
  const s = app.save, pw = power(s, app.hall), src = powerSources(s, app.hall), sum = Math.max(1, src.reduce((a, x) => a + x.power, 0)), go: Record<string, () => void> = { gear: () => app.go("gear"), level: () => app.go("ringers"), mastery: () => app.go("gear"), depot: () => app.go("depot"), rank: () => app.go("profile"), hall: () => app.go(s.lineOpen >= 3 ? "guild" : "lines"), book: () => app.go("book") };
  const level = s.lineOpen > 30 ? 31 + s.deepest : s.lineOpen, need = recommendedPower(level), m = matchup(pw, need), best = new Map<string, Step1>(); for (const u of upgrades(s, app.hall)) if (!best.has(`${u.kind === "build"}${u.id}`)) best.set(`${u.kind === "build"}${u.id}`, u); const todo = [...best.values()].slice(0, 3), P = powerNumber(s.id, pw), rk = rankView(s, pw);
  const collect = async () => { const why = await app.provider.change(s, app.hall, "rank").catch((e: Error) => e.message); if (why) return app.toast(why); app.persist(); app.toast(`Collected for ${rk.name}`); app.go("power"); };
  const stack = h("div.stack", { role: "img", "aria-label": src.map((x) => `${x.name} ${n(x.power)}`).join(", ") }, src.filter((x) => x.power > 0).map((x) => h("i", { class: `c-${x.id}`, style: `width:${((100 * x.power) / sum).toFixed(1)}%` }))); stack.hidden = !src.some((x) => x.power > 0);
  screen(root, app, { title: "Power", sub: "How strong you are", why: "word:power", back: "home", tab: "home", cls: "ride-power" },
    h("div.panel.fr-screws.gain", null, h("div.r", null, art("power", 96, "damage"), h("div.grow", null, h("span.cap", null, "Your Power"), P.el)), pull(pw, need), h("p.small.vs", null, h("b", null, level > 30 ? `Depth ${level - 30}` : `Line ${level}`), " is ", h("b", { class: HARD[m.word].cls }, m.word.toLowerCase()), " for you. ", m.word === "Easy" || m.word === "Even" ? "Ride it now" : "Raise your Power below, or ride an easier line", mark("word:danger"))),
    rk.due.length > 0 && h("div.fr-ticket-gold.news.rankup", null, art("power", 64, "damage"), h("div.grow", null, h("b", null, `New rank: ${rk.name}`), rankPays(rankPay(rk.due))), h("button.side", { onclick: () => void collect(), "aria-label": `Collect the reward for ${rk.name}` }, "Collect")),
    h("div.panel.standing", null, h("span.cap", null, "Your Power rank"), h("h2.withq", null, rk.name || "Newcomer", rk.next && mark(`rank:${RANKS.indexOf(rk.next)}`)), rk.next && bar(rk.share, "b", `${n(pw)} of ${n(rk.next.at)} Power`), rk.next && h("p.small", null, h("b", null, rk.next.name), ` at ${n(rk.next.at)} Power pays`), rk.next && rankPays(rk.next.pay)),
    todo.length > 0 && [h("h2", null, todo[0].short ? "Save up for these" : "Do this next"), h("div.todo", null, todo.map((u, i) => h("button.fr-ticket.step", { class: u.short ? "later" : "", onclick: () => open(app, u) }, plate(u.pic, 58, u.tier, u.glyph), h("span.grow", null, h("b", null, u.name), h("span", null, u.short || u.what)), h("span.adds", null, h("b", null, `+${n(u.gain)}`), h("i", null, "Power")), ic("next", 20))))],
    h("h2", null, "Where it comes from"), stack,
    h("div.sources", null, src.map((x) => { const [p, g] = SOURCE[x.id]; return h("button", { "data-hint": SOURCE_WHY[x.id], class: `c-${x.id}${x.power > 0 ? "" : " none"}`, onclick: go[x.id] }, art(p || `face_${s.ringer}`, 52, g), h("span.grow", null, h("b", null, x.name), h("span", null, x.detail)), h("b.num", null, x.power > 0 ? n(x.power) : "0")); })),
    h("p.note", null, "Power never counts on the Daily Bell or Weekly Line."));
}
function pays(s: Save, p: { scrap: number; bronze: number; meds: number; marks: number }): HTMLElement {
  return h("span.payrow", null, ([["scrap", Math.round(p.scrap * yieldAt(s.lineOpen))], ["bronze", Math.round(p.bronze * bronzeAt(s.lineOpen))], ["meds", p.meds], ["marks", p.marks]] as const).filter((x) => x[1] > 0).map(([k, v]) => chip(k, n(v), 26)));
}
export function mountContracts(root: HTMLElement, app: App): void {
  const s = app.save;
  screen(root, app, { title: "Contracts", sub: "Do these on any ride for extra pay", why: "word:contract", back: "home", tab: "home", cls: "ride-contracts" },
    h("div.board", null, s.contracts.map((c) => { const d = CONTRACT_BY_ID[c.id], small = d.goal > 1 && d.goal <= 10; return h("div.fr-ticket.pinned", null, h("div.r", null, contractPlate(c.id, 72), h("div.grow", null, h("h3", null, d.text, " ", mark(contractWhy(c.id))), h("div.r.prog", null, h("div.grow", null, d.goal === 1 ? h("span.small", null, "Any one ride") : small ? ticks(c.n, d.goal) : bar(c.n / d.goal, "b", `${n(c.n)} of ${n(d.goal)}`)), h("b", null, d.goal > 1 ? `${n(c.n)} of ${n(d.goal)}` : "To do")))), h("span.tear"), h("div.r", null, h("span.small", null, "Pays"), pays(s, d.pay))); })),
    h("p.note", null, `${n(s.contractsDone)} finished so far. They have no time limit, and a new one goes up each time.`));
}
export { SLOTS, itemName };
