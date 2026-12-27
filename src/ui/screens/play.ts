import { BIOMES, FOE_LINE, FOES, GADGET_IDS, GADGETS, JOBS, MIXES, RINGERS, RULES, type FoeId, type RingerId, type RuleId } from "../../core/data";
import type { Prize } from "../../core/events";
import { TITLES, titleOf } from "../../core/events";
import { FAMILIES, FIND_BY_ID } from "../../core/finds";
import { RAID_TRIES, WAR_TRIES } from "../../core/guild";
import { itemName, levelCap, levelCost, SLOT_IDS, slotName, SLOTS, tierCost, tierOfLine, TIERS, type Item, type SlotId } from "../../core/gear";
import { Act, bronzeAt, CONTRACT_BY_ID, DEPOT, gadgetPool, item, levelFromXp, matchup, payFactor, power, POWER_ONE, powerSources, recommendedPower, RINGER_AT, routeSwaps, yieldAt, type BuildingId, type HallBonus, type Save } from "../../core/meta";
import { stampsDue } from "../../core/book";
import { rankPay, RANKS, rankView, type RankPay } from "../../core/ranks";
import { dayKey, deepRules, MODE_NAME, rerollRoute, runScore, startRun, type Haul, type Offer, type Run } from "../../core/route";
import { hasPic } from "../pics";
import { lesson as teaches, OWN } from "../../core/gen/hazards";
import type { ZoneSpec } from "../../core/gen/zone";
import { FIRST, LAYOUTS, type MoodId } from "../../core/levels";
import { explain, nameOf, PLACE_LINE } from "../explain";
import { mark, why } from "../tips";
import type { App } from "./app";
import { priced } from "./depot";
import { art, bar, h, ic, moodOf, n, planOf, screen, ticks, whatis } from "./dom";
import { countUp, fill, moves, sequence, soon, type Step } from "./motion";

/** A run that was left part way. main.ts may set app.resume; the big button on the title screen then goes on with it. */
export interface Resume { title: string; sub: string; go(): void; drop?(): void; dropText?: string }
type RideApp = App & { resume?: Resume | null };

// ------------------------------------------------------------------ small shared pieces
const HARD: Record<string, { n: number; cls: string }> = { Easy: { n: 1, cls: "easy" }, Even: { n: 2, cls: "even" }, Hard: { n: 3, cls: "hard" }, Reckless: { n: 4, cls: "wild" } };
const copy = (s: Save): Save => JSON.parse(JSON.stringify(s));
const place = (id: string) => BIOMES.find((b) => b.id === id)!.name;
/** Line icons for a street's character and for a zone rule. */
const MOOD_IC: Record<MoodId, string> = { plain: "map", bare: "quiet", loaded: "setoff", fuel: "fire", jam: "noise", live: "volt", wet: "stir", loose: "setoff", pipes: "fire" };
/** The hazard this stop is made to teach, if it is a new one. A street with a character teaches only what it is made of. */
const newHaz = (z: ZoneSpec): string | null => { const l = teaches(z); return l?.fresh && (!moodOf(z) || OWN[z.mood!]?.[l.k]) ? l.k : null; };
const small1 = (s: string) => s.charAt(0).toLowerCase() + s.slice(1);
const RULE_IC: Record<RuleId, string> = { blackout: "endless", downpour: "volt", whiteout: "fire", spores: "greenhouse", thinwalls: "noise", restless: "stir", fog: "smoke", runners: "dash", scarce: "medkit", lasttram: "clock" };
const BOSSES: FoeId[] = ["haulback", "choir", "lamplighter", "sexton"];
const bossOf = (o: Offer): FoeId => BOSSES[o.spec.seed % 4]; // the same pick as sim.ts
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
  const now = power(s, hall), out: Step1[] = [];
  const add = (o: Omit<Step1, "gain" | "short">, f: (c: Save) => string) => {
    const c = copy(s), why = f(c); let gain = power(c, hall) - now;
    if (why) { if (!why.startsWith("Needs")) return; const r = copy(s); r.scrap = r.bronze = r.meds = r.cores = 1e9; if (f(r)) return; gain = power(r, hall) - now; }
    if (gain > 0) out.push({ ...o, gain, short: why });
  };
  for (const sl of SLOT_IDS) {
    const it = item(s, sl), worn = new Set(Object.values(s.equipped));
    let best: Item | null = null, most = 0;
    for (const x of s.items) if (x.slot === sl && !worn.has(x.id)) { const was = s.equipped[sl]; s.equipped[sl] = x.id; const g = power(s, hall) - now; s.equipped[sl] = was; if (g > most) { most = g; best = x; } }
    if (best) { const b = best; add({ kind: "equip", id: b.id, pic: thing(b), glyph: thing(b), tier: b.tier, name: itemName(b), what: "Equip it from your bag" }, (c) => Act.equip(c, b.id)); }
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
/** What the guild has waiting today: a prize first, then the war or the raid while tries are left. */
function guildToday(app: App): { pic: string; glyph: string; name: string; line: string; go: () => void; gold?: boolean } | null {
  const g = app.guild, s = app.save, now = app.now(), day = (new Date(now).getUTCDay() + 6) % 7, tries = (x: number) => `${x} ${x === 1 ? "try" : "tries"} left`; if (!g) return null;
  const o = g.owed?.[s.id]; if (o) return { pic: "marks", glyph: "marks", name: "Prize", line: o.marks ? `${n(o.marks)} marks` : "Collect it", go: () => app.go("guild"), gold: true };
  if (g.war && !g.war.closed && day >= 3) { const left = WAR_TRIES - (g.war.tries[s.id] ?? 0); if (left > 0) return { pic: "mode_war", glyph: "swords", name: "Bell War", line: tries(left), go: () => app.go("war") }; }
  if (g.raid && !g.raid.broken && day <= 2) { const left = RAID_TRIES - (g.raid.tries[`${s.id}|${dayKey(now)}`] ?? 0); if (left > 0) return { pic: "mode_raid", glyph: "boss", name: "Raid", line: tries(left), go: () => app.go("raid") }; }
  return null;
}
export function mountHome(root: HTMLElement, app: RideApp): void {
  const s = app.save, pw = power(s, app.hall), deep = s.lineOpen > 30, level = deep ? 31 + s.deepest : s.lineOpen, need = recommendedPower(level), m = matchup(pw, need), first = s.stats.runs === 0, back = app.resume ?? null, rk = rankView(s, pw);
  const up = first ? undefined : upgrades(s, app.hall).find((u) => !u.short), P = powerNumber(s.id, pw), near = [...s.contracts].sort((a, b) => b.n / CONTRACT_BY_ID[b.id].goal - a.n / CONTRACT_BY_ID[a.id].goal)[0];
  // the run that would start now, so the picture is the real first stop
  const next = deep ? null : startRun(s, { mode: "line", level, hall: app.hall, now: app.now() }).offers[0], pay = payFactor(pw, need);
  const go = () => (back ? back.go() : deep ? app.go("lines") : app.play({ mode: "line", level }));
  const words = back ? back.title : deep ? "Choose the rule" : `Ride line ${level}`;
  const HINT: Record<string, string> = { Contests: "word:target", "Daily Bell": "board:daily", Contract: "word:contract", Contracts: "word:contract", "Bell War": "word:war", Raid: "word:raid", Ringers: `ringer:${s.ringer}` };
  const tile = (p: HTMLElement, name: string, line: string | HTMLElement, f: () => void, cls = "") => h("button.tile", { class: cls, "data-hint": HINT[name], onclick: f }, p, h("span.t1line", null, name), typeof line === "string" ? h("span.t2line", null, line) : line);
  // four places that never move. From the third run a place turns into a paper ticket while something there is worth doing today
  const today = s.stats.runs >= 3, build = firstBuild(s), left = near ? CONTRACT_BY_ID[near.id].goal - near.n : 0, gt = today ? guildToday(app) : null;
  const daily = tile(plate("mode_daily", 50, 0, "trophy"), "Contests", "Win marks", () => app.go("events"));
  if (!first) void app.provider.triesLeft("daily", s, app.now()).then((k) => { if (!k) return; if (today) daily.replaceWith(tile(plate("mode_daily", 50, 0, "trophy"), "Daily Bell", inShort(864e5 - (app.now() % 864e5)), () => app.go("events"), "today")); else daily.querySelector(".t2line")!.textContent = "Daily ready"; }).catch(() => {});
  screen(root, app, { tab: first ? undefined : "home", point: build ? "depot" : undefined, cls: `home see ride-home${first ? " first" : ""}` },
    h("header.who", null, h("div.name", null, h("button.myface", { onclick: () => app.go("ringers"), "aria-label": `Riding as ${RINGERS[s.ringer].name}. Choose a Ringer` }, face(s.ringer, 46)), h("button.nm", { onclick: () => app.go("profile"), "aria-label": `${s.name}, your profile` }, h("b", null, s.name), h("span", null, `Level ${levelFromXp(s.ringerXp[s.ringer]).lv}${titleOf(s) ? `, ${titleOf(s)}` : ""}`))),
      !first && h("div.iconcap", null, h("button.iconbtn.tobook", { onclick: () => app.go("book"), "data-hint": "word:book", "aria-label": stampsDue(s) ? "Field book, new stamps" : "Field book" }, ic("contract", 22), stampsDue(s) > 0 && h("span.dot")), h("span", { "aria-hidden": "true" }, "Book")), !first && h("div.iconcap", null, h("button.iconbtn", { onclick: () => app.go("store"), "data-hint": "word:store", "aria-label": "Store" }, ic("store", 22)), h("span", { "aria-hidden": "true" }, "Store")), h("div.iconcap", null, h("button.iconbtn", { onclick: () => app.go("settings"), "aria-label": "Settings" }, ic("settings", 22)), h("span", { "aria-hidden": "true" }, "Settings"))),
    h("button.emblem", { "data-hint": "word:power", onclick: () => app.go("power"), "aria-label": `Power ${n(pw)}. See what adds to it` }, art("power", 104, "damage"), h("span", null, h("span.cap", null, "Power"), P.el, !first && h("span.small.nextrank", null, rk.due.length ? `${rk.name}: reward ready` : rk.line.replace("Next: ", ""))), P.up > 0 && h("span.plus", null, `+${n(P.up)}`)),
    !first && h("button.coins", { onclick: (e: Event) => whatis(app, e), "aria-label": `${n(s.scrap)} scrap, ${n(s.bronze)} bronze, ${n(s.meds)} medicine, ${n(s.cores)} boss cores. What are these?` }, ([["scrap", s.scrap], ["bronze", s.bronze], ["meds", s.meds], ["core", s.cores]] as const).filter((x) => x[1] > 0).map(([p, v]) => chip(p, n(v), 24))),
    h("div.space"),
    h("div.base", null,
      h("div.lever", null,
        h("button.pullme", { "data-hint": back ? undefined : "word:danger", onclick: go, "aria-label": `${words}. ${back ? back.sub : `${m.word}, needs ${n(need)} Power`}` },
          h("span.strip", null, art(next ? `plan_${planOf(next.spec).id}` : "mode_deep", 360, "map"), h("span.shade"), h("span.where", { class: back ? "full" : "" }, h("b", null, back ? "On the way" : next ? planOf(next.spec).name : `Depth ${level - 30}`), h("span", null, back ? back.sub : first ? "Your first stop" : [h("i.fs", null, next ? `${place(next.spec.biome)}. ` : "First stop. "), `Needs ${n(need)} Power`])), !back && !first && h("span.stamp", { class: HARD[m.word].cls }, m.word)),
          h("span.main.go", null, ic("tram", 30), h("span", null, words)),
          !first && !back && h("span.pays", null, h("span", null, "Pays"), deep ? chip("core", "2 boss cores") : chip("core", "Boss core"), chip("chest", "4 gear"), pay >= 1.05 && h("b.good", null, `+${Math.round((pay - 1) * 100)}% for the risk`))),
        !first && !back && h("button.side.rides", { onclick: () => app.go("lines") }, ic("map", 20), "All rides")),
      back?.drop && h("button.text.letgo", { onclick: back.drop }, back.dropText ?? "Take it home now"),
      first ? h("p.hint", null, "The dead hunt by sound. Throw your bell to lead them away.") : h("div.tiles", { class: up || build ? "four" : "" },
        build ? h("button.tile.lit.glow", { onclick: () => app.go("depot"), "aria-label": `Build the ${build.name}. You can pay for it now` }, plate(`build_${build.id}`, 50, 0, build.id), h("span.t1line.two", null, "Build the ", h("br"), build.name))
          : up && tile(plate(up.pic, 50, up.tier, up.glyph), up.kind === "build" ? "Build" : up.kind === "equip" ? "Equip" : "Upgrade", h("span.t2line.gainy", null, `+${n(up.gain)} Power`), () => open(app, up), "lit"),
        daily,
        near && (today && near.n >= CONTRACT_BY_ID[near.id].goal * 0.7 ? tile(contractPlate(near.id, 50), "Contract", `${n(Math.max(1, left))} to go`, () => app.go("contracts"), "today")
          : tile(contractPlate(near.id, 50), "Contracts", h("span.t2line", null, bar(near.n / CONTRACT_BY_ID[near.id].goal, "b", `Closest contract, ${near.n} of ${CONTRACT_BY_ID[near.id].goal}`)), () => app.go("contracts"))),
        gt ? tile(plate(gt.pic, 50, 0, gt.glyph), gt.name, gt.line, gt.go, gt.gold ? "today gold" : "today")
          : tile(plate(`face_${s.ringer}`, 50, 0, "person"), "Ringers", `${s.ringersOwned.length} of 4`, () => app.go("ringers")))));
  app.stage?.view("home", { ringer: s.ringer }); if (app.stage && !first) app.stage.onPick = () => app.go("ringers");
}

/** Where today's Daily Bell or this week's line starts. The same for everyone, so it can be told before the ride. */
export function startsAt(app: App, mode: "daily" | "weekly"): { pic: string; text: string } { const z = startRun(app.save, { mode, hall: app.hall, now: app.now() }).offers[0].spec, p = planOf(z); return { pic: `plan_${p.id}`, text: `${mode === "daily" ? "Today" : "Starts"} at ${p.name.replace(/^The /, "the ")}, ${place(z.biome)}` }; }
// ------------------------------------------------------------------ every way to play: the route map
const WIND = [160, 226, 262, 230, 160, 94, 58, 90]; // where the line runs, on a map 320 wide
const ROW = 86;
type Pick = { k: "line"; l: number } | { k: "daily" | "weekly" | "night" | "single" | "deep" };
export function mountLines(root: HTMLElement, app: App): void {
  const s = app.save, pw = power(s, app.hall), deep = s.lineOpen > 30, top = Math.min(30, s.lineOpen), depth = s.deepest + 1;
  const last = Math.min(30, top + 3), at = (l: number) => ({ x: WIND[(l - 1) % WIND.length], y: 46 + (last - l) * ROW }), H = 46 + (last - 1) * ROW + 58;
  const dock = h("section.dock", { "aria-live": "polite" }), nodes = new Map<string, HTMLElement>();
  const tries: Partial<Record<"daily" | "weekly", number | null>> = {};
  let rule: RuleId | null = deep ? deepRules(s, depth)[0] : null, now: Pick = deep ? { k: "deep" } : { k: "line", l: top };
  const key = (p: Pick) => (p.k === "line" ? `l${p.l}` : p.k);
  const choose = (p: Pick, slide = true) => {
    nodes.get(key(now))?.classList.remove("sel"); now = p; const el = nodes.get(key(p)); el?.classList.add("sel");
    const t = ticket(p); if (slide && moves()) t.classList.add("slide"); dock.replaceChildren(t);
  };
  const ticket = (p: Pick): HTMLElement => {
    const card = (pics: HTMLElement, name: string, line: string, extra: (HTMLElement | false | null)[], label: string | null, go: () => void, stamp?: string, key = "mode:line") => h("div.fr-ticket.stub", null, h("div.r", null, pics, h("div.grow", null, h("h2.withq", null, name, mark(key)), h("p.small", null, line)), stamp && why("word:danger", `stamp ${HARD[stamp].cls}`, stamp)), extra, label && h("button.main.go", { onclick: go }, ic("tram", 26), label));
    if (p.k === "line") {
      const l = p.l, need = recommendedPower(l), isOpen = l <= s.lineOpen, best = s.linesDone[l], m = matchup(pw, need), of = l === s.lineOpen ? startRun(s, { mode: "line", level: l, hall: app.hall, now: app.now() }).offers[0] : null;
      if (!isOpen) return card(plate("job_boss", 60, 0, "lock"), `Line ${l}`, `Closed. Finish line ${l - 1} first`, [h("div", { class: "newhere" }, brings(l).map((b) => chip(b[0], b[2], 34))), pull(pw, need)], null, () => {});
      return card(of ? h("div.photo", null, art(`plan_${planOf(of.spec).id}`, 96, "map")) : plate("mode_line", 64, 0, "tram"), `Line ${l}`, best ? `Best ${n(best)} points` : of ? `First stop, ${planOf(of.spec).name}` : "Three stops and a boss",
        [pull(pw, need), h("div.pays", null, chip("chest", `4 ${TIERS[tierOfLine(l)].name} gear`), chip("core", "Boss core"))], `Ride line ${l}`, () => app.play({ mode: "line", level: l }), m.word);
    }
    if (p.k === "deep") { const need = recommendedPower(30 + depth); return card(plate("mode_deep", 60, 5, "noise"), `Deep Line ${depth}`, "Choose a rule", [pull(pw, need), h("div.ruleset", { role: "group", "aria-label": "Rule" }, deepRules(s, depth).map((r) => h("button", { class: r === rule ? "sel" : "", "data-hint": `rule:${r}`, "aria-pressed": r === rule ? "true" : "false", onclick: () => { rule = r; choose({ k: "deep" }, false); } }, art(`rule_${r}`, 40, RULE_IC[r]), h("b", null, RULES[r].name), h("span", null, `+${Math.round(RULES[r].score * 100)}%`)))), h("p.small", null, RULES[rule!].brief)], "Ride the Deep Line", () => app.play({ mode: "deep", level: 30 + depth, extraRule: rule }), matchup(pw, need).word, "board:deep"); }
    if (p.k === "night") return card(plate("mode_night", 60, 0, "endless"), "Long Night", "One zone. Last as long as you can", [], "Start the night", () => app.play({ mode: "night" }), undefined, "board:night");
    if (p.k === "single") return card(plate("mode_single", 60, 0, "tram"), "Single stop", `One zone at line ${top}, about 4 minutes`, [pull(pw, recommendedPower(top))], "Ride one stop", () => app.play({ mode: "single", level: top }), matchup(pw, recommendedPower(top)).word, "mode:single");
    const id = p.k as "daily" | "weekly", left = tries[id], on = startsAt(app, id);
    return card(plate(`mode_${id}`, 60, 0, id === "daily" ? "bell" : "flag"), id === "daily" ? "Daily Bell" : "Weekly Line", id === "daily" ? "One zone. Everyone gets the same kit" : "Three zones and a boss. Same kit for all", [h("div.onnow", null, h("div.photo", null, art(on.pic, 96, "map")), h("b", null, on.text)), h("p.small.tries", null, left === 0 ? "Ranked tries used. Practice as often as you like" : left ? `${left} ranked ${left === 1 ? "try" : "tries"} left` : "Your Power does not count here")], left === 0 ? "Practice" : "Ride ranked", async () => { const t = await app.provider.triesLeft(id, s, app.now()); app.play({ mode: id }, t === 0); }, undefined, `board:${id}`);
  };
  const mode = (p: Pick, pc: string, glyph: string, name: string, sub: string) => { const el = h("button.mode", { onclick: () => choose(p) }, h("span.shot", null, art(pc, 118, glyph)), h("b", null, name), h("span.under", null, sub)); nodes.set(key(p), el); return el; };
  const path = (a: number, b: number) => { let d = ""; for (let l = a; l <= b; l++) { const q = at(l); if (l === a) { d = `M${q.x} ${q.y}`; continue; } const o = at(l - 1), my = (o.y + q.y) / 2; d += `C${o.x} ${my} ${q.x} ${my} ${q.x} ${q.y}`; } return d; };
  const line = (cls: string, d: string, w: number, c: string, dash = "") => `<path class="${cls}" d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round"${dash ? ` stroke-dasharray="${dash}"` : ""}/>`;
  const rails = h("div.rails"); rails.innerHTML = `<svg viewBox="0 0 320 ${H}" width="320" height="${H}" aria-hidden="true">${line("bed", path(1, last), 20, "#0a1213")}${line("off", path(1, last), 12, "#33464a")}${top > 1 ? line("lit", path(1, top), 12, "#e0a03e") + line("shine", path(1, top), 3, "#ffe2a0") : ""}${line("ties", path(1, last), 2, "#0a1213", "2 14")}</svg>`;
  const map = h("ol.tram", { style: `height:${H}px`, "aria-label": "Lines" }, h("li.under", { "aria-hidden": "true" }, rails), Array.from({ length: last }, (_, i) => last - i).map((l) => {
    const q = at(l), isOpen = l <= s.lineOpen, done = !!s.linesDone[l], here = l === s.lineOpen, m = matchup(pw, recommendedPower(l)), right = q.x > 160 || (q.x === 160 && l % 16 === 1), gift = brings(l)[0], fade = isOpen ? 1 : Math.max(0.3, 1 - (l - top) * 0.24);
    const b = h("button.stop", { class: `${here ? "here" : done ? "done" : isOpen ? "open" : "shut"}`, style: `left:${q.x}px;top:${q.y}px;opacity:${fade}`, onclick: () => choose({ k: "line", l }), "aria-label": `Line ${l}, ${!isOpen ? "closed" : done ? `best ${n(s.linesDone[l])}` : m.word}` }, here ? face(s.ringer, 60) : isOpen ? h("b", null, String(l)) : ic("lock", 20));
    nodes.set(`l${l}`, b);
    return h("li", null, b, h("span.side1", { class: right ? "l" : "r", style: `${right ? `right:${320 - q.x + 42}px` : `left:${q.x + 42}px`};top:${q.y}px;opacity:${fade}` }, round(gift[0], here ? 50 : 42, gift[0] === "job_boss" ? "red" : "", gift[1]), h("span", null, h("b", null, here || !isOpen ? `Line ${l}` : gift[2]), h("i", { class: isOpen && !done ? HARD[m.word].cls : "" }, here ? m.word : !isOpen ? gift[2] : done ? n(s.linesDone[l]) : ""))));
  }));
  screen(root, app, { title: "All rides", sub: `Tap a stop, then ride. You have ${n(pw)} Power`, back: "home", tab: "home", cls: "ride-map" },
    h("div.modes", { role: "group", "aria-label": "Other rides" }, deep && mode({ k: "deep" }, "mode_deep", "noise", "Deep Line", `Depth ${depth}`), mode({ k: "daily" }, "mode_daily", "bell", "Daily Bell", "Same for all"), mode({ k: "weekly" }, "mode_weekly", "flag", "Weekly Line", "Same for all"), mode({ k: "night" }, "mode_night", "endless", "Long Night", "Your gear"), mode({ k: "single" }, "mode_single", "tram", "Single stop", "4 minutes"), h("button.mode", { onclick: () => app.go("events") }, h("span.shot", null, art("mode_war", 118, "trophy")), h("b", null, "Contests"), h("span.under", null, "See prizes"))),
    h("div.mapbox", null, map), dock);
  for (const id of ["daily", "weekly"] as const) void app.provider.triesLeft(id, s, app.now()).then((left) => { tries[id] = left; const u = nodes.get(id)?.querySelector(".under"); if (u && left !== null) u.textContent = left ? `${left} ${left === 1 ? "try" : "tries"} left` : "Practice"; if (now.k === id) choose({ k: id }, false); }).catch(() => {});
  choose(now, false);
  // once the caller has put the page at its top, bring the stop with your Ringer above the ticket
  if (!deep) void Promise.resolve().then(() => nodes.get(`l${top}`)?.scrollIntoView?.({ block: "nearest" }));
}
/** What a line opens, most exciting first: picture, line icon, words. Lines with nothing new show their boss. */
function brings(l: number): [string, string, string][] {
  const out: [string, string, string][] = [];
  for (const id of ["wren", "odell", "ash"] as const) if (RINGER_AT[id] === l) out.push([`face_${id}`, "person", RINGERS[id].name]);
  if (l === 3) out.push(["guildhall", "guild", "Guilds"]);
  for (const [p, at] of Object.entries(PLACE_LINE)) if (at === l && l > 1) out.push([`place_${p}`, "map", place(p)]);
  const a = gadgetPool({ lineOpen: l } as Save), b = gadgetPool({ lineOpen: l - 1 } as Save), g = a.find((x) => !b.includes(x)); if (g && l > 1) out.push([g, g, "New gadget"]);
  const t = tierOfLine(l); if (l > 1 && t > tierOfLine(l - 1)) out.push(["chest", "gear", `${TIERS[t].name} gear`]);
  for (const p of LAYOUTS) if (p.at === l && l > 1 && FIRST[p.biome] !== p.id) out.push([`plan_${p.id}`, "map", p.name]);
  out.push(["job_boss", "boss", "Boss"]); return out;
}

// ------------------------------------------------------------------ route tickets, between stops
const matchMedia1 = (q: string) => typeof matchMedia === "function" && matchMedia(q).matches;
const TIMES = ["Dusk", "Evening", "Midnight", "Before dawn"];
export function mountRoute(root: HTMLElement, app: App, run: Run, pick: (i: number) => void, home: () => void): void {
  const s = app.save, mast = s.depot.mast, swaps = routeSwaps(s, app.hall) - run.routeRerolls, last = run.stop === run.stops - 1 && run.stops > 1; let taken = false;
  const card = (o: Offer, i: number) => {
    const z = o.spec, plan = planOf(z), mood = moodOf(z), neu = newHaz(z), first = !s.director.seen[`l:${plan.id}`], m = matchup(run.power, o.rec || POWER_ONE), boss = z.job === "boss", foes: FoeId[] = boss ? [bossOf(o)] : (Object.keys(MIXES[z.mix].w) as FoeId[]).filter((f) => f !== "drifter" && (FOE_LINE[f] ?? 1) <= run.level), known = boss || mast >= 1 || run.equal;
    const pay = o.reward === "core" ? { p: "core", g: "core", t: 5, name: "Boss core", sub: "and gear" } : o.reward ? { p: slotPic[o.reward], g: o.reward, t: tierOfLine(Math.min(30, run.level)), name: slotName(o.reward), sub: `${TIERS[tierOfLine(Math.min(30, run.level))].name} or better` } : null;
    const el = h("button.fr-ticket.ride", { "aria-label": `${plan.name}, ${place(z.biome)}, ${TIMES[z.time]}. ${first ? "New street. " : ""}${plan.line}. ${mood ? `${mood.name}: ${small1(mood.line)}. ` : ""}${neu ? `New here: ${small1(nameOf(`haz:${neu}`))}. ` : ""}${JOBS[z.job].name}: ${JOBS[z.job].brief}. ${run.equal ? "" : `${m.word}. `}${z.rules.map((r) => `${RULES[r].name}: ${RULES[r].brief}. `).join("")}${pay ? `Pays ${pay.name}` : ""}`, onclick: () => { if (taken) return; taken = true; el.classList.add("punched"); soon(350, () => pick(i)); } },
      h("span.view", null, art(`plan_${plan.id}`, 360, "map"), h("span.shade"), first && h("span.newst", null, "New street"), h("b", null, plan.name), h("span.spot", null, place(z.biome)), h("span.when", null, TIMES[z.time]), !run.equal && h("span.danger", { "data-hint": "word:danger" }, skulls(m.word), h("i", { class: HARD[m.word].cls }, m.word))),
      h("span.planline", { "data-hint": `plan:${plan.id}` }, plan.line),
      (mood || neu) && h("span.ttags", null, mood && h("span.ttag", { class: `m-${mood.id}`, "data-hint": `mood:${mood.id}` }, ic(MOOD_IC[mood.id], 20), h("span", null, h("b", null, `${mood.name}: `), small1(mood.line))), neu && h("span.ttag.fresh", { "data-hint": `haz:${neu}` }, ic("star", 20), h("span", null, h("b", null, "New here: "), small1(nameOf(`haz:${neu}`))))),
      h("span.tear"),
      h("span.job", { "data-hint": boss ? `foe:${bossOf(o)}` : `job:${z.job}` }, art(boss ? `foe_${bossOf(o)}` : `job_${z.job}`, 60, z.job), h("span.grow", null, h("b", null, boss ? FOES[bossOf(o)].name : JOBS[z.job].name), h("span", null, boss ? FOES[bossOf(o)].line : JOBS[z.job].brief)), pay && h("span.pay", { "data-hint": o.reward === "core" ? "mat:cores" : `slot:${o.reward}` }, plate(pay.p, 58, pay.t, pay.g), h("i", null, pay.name))),
      z.rules.map((r) => h("span.seal", { "data-hint": `rule:${r}`, class: RULES[r].score >= 0.2 ? "red" : "" }, h("span.wax", null, art(`rule_${r}`, 50, RULE_IC[r])), h("span.grow", null, h("b", null, RULES[r].name), h("span", null, RULES[r].brief)), h("b.bonus", null, `+${Math.round(RULES[r].score * 100)}%`, h("i", null, "score")))),
      !boss && h("span.foes", null, known ? [h("span", null, "Expect"), foes.slice(0, 4).map((f) => { const c = round(`foe_${f}`, 40); c.setAttribute("data-hint", `foe:${f}`); return c; }), h("span.names", null, foes.slice(0, 3).map((f) => `${FOES[f].name}s`).join(", "))] : [h("span", null, "Expect"), h("span.coin.q", null, "?"), h("span.coin.q", null, "?"), h("span.names", null, "Your Radio Mast can show these")]),
      h("span.aboard", { "aria-hidden": "true" }, "Aboard"));
    return el;
  };
  const name = `${MODE_NAME[run.mode]}${run.mode === "line" ? ` ${run.level}` : run.mode === "deep" ? `, depth ${run.level - 30}` : ""}`;
  const track = h("div.track", { role: "img", "aria-label": `${run.stop} of ${run.stops} stops done` }, Array.from({ length: run.stops }, (_, i) => { const p = run.played[i], end = i === run.stops - 1; return h("span", { class: i < run.stop ? "done" : i === run.stop ? "here" : "" }, p ? round(`plan_${planOf(p.offer.spec).id}`, 38, "", "check") : end ? round("job_boss", 38, "red") : i === run.stop ? face(run.ringer, 38) : h("span.coin.q", { style: "width:38px;height:38px" }, String(i + 1))); }));
  screen(root, app, { title: last ? "The terminus" : run.stops > 1 ? `Stop ${run.stop + 1} of ${run.stops}` : name, sub: `${run.stops > 1 ? `${name}. ` : ""}${last ? "Win here and the line is clear" : run.offers.length > 1 ? "Pick your ticket" : "Ready when you are"}`, cls: "ride-route" },
    run.stops > 1 && h("div.sofar", null, track, h("div.vitals", null, ic("health", 22), bar(run.hp, "d", `Health ${Math.round(run.hp * 100)}%`), h("b", null, `${Math.round(run.hp * 100)}%`), run.stop > 0 && h("span.pts", null, h("b", null, n(runScore(run))), " points")),
      run.finds.length > 0 && h("div.gems", { role: "img", "aria-label": `Finds: ${run.finds.map((f) => FIND_BY_ID[f]?.name ?? f).join(", ")}` }, Object.entries(run.finds.reduce((a, f) => { const k = FIND_BY_ID[f]?.fam ?? "grit"; a[k] = (a[k] ?? 0) + 1; return a; }, {} as Record<string, number>)).map(([f, c]) => h("span", { class: `gem ${f}`, "data-hint": `chime:${f}` }, h("i", null, ic(f, 16)), h("b", null, `${c} ${FAMILIES[f as keyof typeof FAMILIES].name}`))))),
    h("div.hand", null, run.offers.map(card)), h("p.note.holdto", null, matchMedia1("(pointer: coarse)") ? "Press and hold a picture to see what it is" : "Point at a picture to see what it is"),
    h("div.pair", null, swaps > 0 && run.offers.length > 1 && h("button.side", { onclick: () => { if (!taken && rerollRoute(run, routeSwaps(s, app.hall))) mountRoute(root, app, run, pick, home); } }, ic("replay", 20), `New tickets (${swaps})`), run.stop > 0 && !run.equal ? h("button.side", { onclick: () => { if (!taken) home(); } }, ic("depot", 20), "Ride home now") : !run.stop && (run.board === null || run.board === "deep") && h("button.side", { onclick: () => { if (!taken) home(); } }, ic("depot", 20), "Not now")));
}

// ------------------------------------------------------------------ coming home
/** One concrete thing to do better, from how the run ended. */
function lesson(app: App, run: Run): { pic: string; glyph: string; head: string; text: string; go?: () => void; label?: string } {
  const p = run.played[run.played.length - 1], need = recommendedPower(run.level), r = p?.result, o = p?.offer, up = upgrades(app.save, app.hall).find((u) => !u.short);
  if (!run.equal && run.power < need * 0.92) return { pic: "power", glyph: "damage", head: `You had ${n(run.power)} Power of ${n(need)}`, text: up ? `${up.name} adds ${n(up.gain)} right now.` : "Ride an easier line once for scrap, then come back.", go: up && (() => open(app, up)), label: up?.kind === "build" ? "Build it" : up?.kind === "equip" ? "Equip it" : "Upgrade it" };
  if (o?.spec.job === "boss") { const b = bossOf(o), t: Record<string, string> = { sexton: "It follows the loudest thing. Throw your bell at a drum, then fire.", haulback: "It charges at noise. Ring a bell by a wall and step aside.", choir: "Shoot when it stops singing. Until then, keep moving.", lamplighter: "Stay by a lamp. It is weaker in the light." }; return { pic: `foe_${b}`, glyph: "boss", head: `${FOES[b].name} stopped you`, text: t[b] }; }
  if (r && r.stirMax >= 4) return { pic: "siren", glyph: "stir", head: "It got too loud", text: "Use a quiet tool or creep until Stir drops, then fight." };
  if (o?.spec.rules.length) { const k = o.spec.rules[0]; return { pic: `rule_${k}`, glyph: RULE_IC[k], head: `${RULES[k].name} is hard`, text: `${RULES[k].brief}. Pick a ticket without it next time.` }; }
  if (r && r.kills > 20 && r.hazardKills < r.kills * 0.2) return { pic: "firebomb", glyph: "firebomb", head: "Let the city do it", text: "Ring your bell beside a drum or a car, then shoot that." };
  const f = o && (Object.keys(MIXES[o.spec.mix].w) as FoeId[]).find((x) => x !== "drifter" && (FOE_LINE[x] ?? 1) <= run.level);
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
export function mountHaul(root: HTMLElement, app: App, run: Run, x: Haul, done: () => void, won?: Prize, leave = "Back to the depot"): void {
  const s = app.save, who = run.equal ? s.ringer : run.ringer, lv = levelFromXp(s.ringerXp[who]), down = run.over === "down", clear = run.over === "cleared";
  const words = clear ? (run.mode === "night" ? "The night is over" : run.stops > 1 ? "Line clear" : "Stop clear") : run.over === "home" ? "Home safe" : run.played.at(-1)?.result.died === false ? "You left the zone" : "You went down";
  const name = `${MODE_NAME[run.mode]}${run.mode === "line" ? ` ${run.level}` : run.mode === "deep" ? `, depth ${run.level - 30}` : ""}`, cleared = run.played.filter((p) => p.result.cleared).length;
  const steps: Step[] = [], top = x.ranks?.[x.ranks.length - 1], add = <T extends HTMLElement>(el: T, wait: number, show?: Step["show"]): T => { steps.push({ el, wait, show }); return el; };

  const banner = add(h("header.result", { class: down ? "lost" : "won" }, h("div.blind", null, h("h1", null, words), h("p", null, `${name}${run.stops > 1 ? `. ${cleared} of ${run.stops} stops` : ""}`))), 330);
  const pts = h("b.big", null, n(x.score)), score = add(h("div.score", null, pts, h("span.cap", null, "points"), x.best && h("span.stamp.best", null, "Best yet"), mark("word:score")), 420, () => countUp(pts, 0, x.score, { ms: 650 }));

  let shown = x.power.after; const pwEl = h("b.big", null, n(shown)), plus = h("span.plus", null, `+${n(x.power.after - x.power.before)}`); plus.hidden = x.power.after <= x.power.before;
  const lvBar = bar(lv.need ? lv.into / lv.need : 1, "b", "To the next level"), up = x.level.after > x.level.before, share = lv.need ? lv.into / lv.need : 1;
  const strength = add(h("div.panel.fr-screws.gain", null, h("div.r", null, art("power", 74, "damage"), h("div.grow", null, h("span.cap", null, "Power"), h("div.r", null, pwEl, plus))), h("div.r.lvl", null, face(who, 44), h("div.grow", null, h("div.r", null, h("b", null, `Level ${x.level.after}`), up && h("span.stamp.easy.flat", null, "Level up"), h("span.right", null, `+${n(x.xp)} xp`)), lvBar))), 420, () => { const a = countUp(pwEl, x.power.before, x.power.after), b = fill(lvBar, up ? 0 : Math.max(0, share - 0.35), share); return () => { a(); b(); }; });
  seen.set(s.id, x.power.after);

  const kept = down ? (() => { const t = lesson(app, run); return add(h("div.lesson", null, h("p.kept", null, ic("check", 20), cleared ? "All experience and gear is yours, and most of what you picked up." : "You keep all experience and most of what you picked up."), h("div.panel.fr-dark.tip", null, h("div.r", null, plate(t.pic, 64, 0, t.glyph), h("div.grow", null, h("h3", null, t.head), h("p.small", null, t.text))), t.go && h("button.side", { onclick: t.go }, ic("up", 20), t.label))), 300); })() : null;

  const gadget = (id: (typeof GADGET_IDS)[number]) => {
    const g = GADGETS[id], foot = h("div.gadfoot"), draw = () => foot.replaceChildren(s.gadget === id ? h("span.worn", null, ic("check", 20), "Equipped") : h("button.side", { "aria-label": `Equip ${g.name} in place of ${GADGETS[s.gadget].name}`, onclick: () => void put() }, "Equip"));
    const put = async () => { const why = await app.provider.change(s, app.hall, "gadget", id).catch((e: Error) => e.message); if (why) return app.toast(why); app.persist(); draw(); };
    draw(); return add(h("div.fr-ticket-gold.news.newgad", null, art(id, 64, id), h("div.grow", null, h("span.newcap", null, "New gadget"), h("b", null, g.name), h("p.small", null, g.line)), foot), 260);
  };
  const news = x.opened.map((t) => { const tool = GADGET_IDS.find((k) => t === `New gadget: ${GADGETS[k].name}`); if (tool) return gadget(tool); const r = (["wren", "odell", "ash"] as const).find((k) => t.startsWith(RINGERS[k].name)); return add(h("div.fr-ticket-gold.news", null, art(r ? `ringer_${r}` : t.startsWith("Guilds") ? "guildhall" : t.includes("Deep") || t.startsWith("Depth") ? "mode_deep" : "mode_line", 64, r ? "person" : t.startsWith("Guilds") ? "guild" : "tram"), h("b", null, t)), 230); });
  const rank = top && add(h("div.fr-ticket-gold.news.rankup", null, art("power", 64, "damage"), h("div.grow", null, h("b", null, `New rank: ${top.name}`), rankPays(rankPay(x.ranks)))), 300);
  const prize = won && add(h("div.fr-ticket-gold.news", null, art("marks", 64, "marks"), h("div.grow", null, h("b", null, `${n(won.marks)} marks won`), won.why.map((t) => h("p.small", null, t)), won.titles.map((t) => h("p.small", null, `New title: ${TITLES[t].name}`)))), 300);

  // loot: each card says what it would do to Power, and can be put on at once
  let busy = false; const redo: (() => void)[] = [];
  const loot = x.items.map((i) => {
    const it = i.item, foot = h("div.foot"), draw = () => {
      const on = s.equipped[it.slot] === it.id, c = copy(s); Act.equip(c, it.id); const g = power(c, app.hall) - power(s, app.hall);
      foot.replaceChildren(on ? h("span.worn", null, ic("check", 20), "Equipped") : g > 0 ? h("button.side", { "aria-label": `Equip ${i.name}, ${n(g)} more Power`, onclick: () => void equip() }, "Equip") : h("span.muted.small", null, "Weaker. In your bag"));
      tag.textContent = `+${n(g)} Power`; tag.hidden = on || g <= 0;
    }, tag = h("span.tag.good");
    const equip = async () => {
      if (busy) return; busy = true; let why = "";
      try { why = await app.provider.change(s, app.hall, "equip", it.id); } catch (e) { why = (e as Error).message; } finally { busy = false; }
      if (why) return app.toast(why);
      app.persist(); app.stage?.play("equip", it.slot); const p = power(s, app.hall); plus.hidden = p <= x.power.before; plus.textContent = `+${n(p - x.power.before)}`; countUp(pwEl, shown, p); shown = p; seen.set(s.id, p); redo.forEach((f) => f());
      if (moves()) el.classList.add("puton");
    };
    redo.push(draw); draw();
    const el = add(h("div.loot", { class: i.lucky ? "lucky" : "" }, h("button.see1", { onclick: () => app.go("item", it.id), "aria-label": `${i.name}, ${i.slot}, level ${it.lv}` }, plate(thing(it), 92, it.tier, thing(it)), h("b", null, i.name), h("span.small", null, `Level ${it.lv}`)), tag, foot, i.lucky && h("span.stamp.best", null, "Lucky"), h("span.cover", { "aria-hidden": "true" }, ic("tram", 40))), 170);
    return el;
  });
  const all = [["scrap", x.scrap, "Scrap", "scrap"], ["bronze", x.bronze, "Bronze", "bronze"], ["meds", x.meds, "Medicine", "meds"], ["core", x.cores, x.cores === 1 ? "Boss core" : "Boss cores", "cores"], ["marks", x.marks, "Marks", "marks"], ["face_wren", x.rescued, x.rescued === 1 ? "Survivor" : "Survivors", ""]] as const;
  // a material earned for the first time gets a line of its own instead of a pile. Contracts, ranks and prizes can bring one too
  const extra = (k: Stuff) => x.contracts.reduce((a, c) => a + (k === "cores" ? 0 : c.pay[k]), 0) + (k === "meds" ? 0 : x.ranks?.length ? rankPay(x.ranks)[k] : 0) + (k === "marks" ? won?.marks ?? 0 : 0), offered = new Set<string>();
  const fresh = all.filter((r) => r[3] && !s.told.includes(r[3]) && r[1] + extra(r[3]) > 0), learn = fresh.map(([p, v, a, k]) => { const m = meaning(app, k as Stuff), b = h("b", null, `${v > 0 ? `+${n(v)} ` : ""}${a}`), to = m.to && !offered.has(m.to) ? m.to : null; if (to) offered.add(to);
    return add(h("div.learn", null, art(p, 54, p), h("div.grow", null, b, h("p", null, m.text)), to && h("button.side", { "aria-label": `${a}: go to ${m.label}`, onclick: () => app.go(to) }, m.label)), 170); });
  if (fresh.length) { s.told.push(...fresh.map((r) => r[3])); app.persist(); }
  const stuff = all.filter((r) => r[1] > 0 && !fresh.includes(r)).map(([p, v, a]) => { const b = h("b", null, `+${n(v)}`); return add(h("div.pile", { class: "whypile", "data-why": p === "face_wren" ? "mat:survivors" : `mat:${p === "core" ? "cores" : p}`, role: "button", tabindex: 0 }, art(p === "face_wren" ? "job_escort" : p, 48, p === "face_wren" ? "person" : p), b, h("span", null, a)), 80, () => countUp(b, 0, v, { ms: 400, show: (q) => `+${n(q)}` })); });
  const jobs = x.contracts.map((c) => add(h("div.fr-ticket.pinned.paid", null, h("div.r", null, contractPlate(c.id, 54), h("div.grow", null, h("b", null, c.text), pays(s, c.pay))), h("span.stamp.best", null, "Done")), 230));

  const el = screen(root, app, { cls: "see ride-haul" }, banner, score, strength, rank, kept, news, prize,
    loot.length > 0 && h("div.loots", null, loot), loot.length > 0 && x.pity < 8 && h("p.pity", null, `Better gear is certain within ${8 - x.pity} more ${8 - x.pity === 1 ? "stop" : "stops"}`),
    learn.length > 0 && h("div.learns", { role: "group", "aria-label": "New materials" }, learn), stuff.length > 0 && h("div.piles", null, stuff), jobs.length > 0 && [h("h2", null, "Contracts done"), jobs],
    h("div.leave", null, h("button.main", { onclick: done }, leave)));
  // follow what arrives down to the gear and stop there, so the Equip buttons are on screen at the end
  let follow = moves(); const end = learn.length && (globalThis.innerHeight ?? 844) >= 700 ? learn[learn.length - 1] : loot[loot.length - 1], stop = end ? steps.findIndex((q) => q.el === end) : steps.length - 1;
  steps.forEach((q, i) => { if (i < 2 || i > stop) return; const show = q.show; q.show = () => { if (follow) q.el.scrollIntoView?.({ block: "nearest", behavior: "smooth" }); return show?.(); }; });
  const run1 = sequence(steps); for (const k of ["wheel", "touchmove"]) el.addEventListener(k, () => { follow = false; }, { passive: true });
  el.addEventListener("click", (e) => { if (!(e.target as HTMLElement).closest(".leave")) { follow = false; if (run1.hurry()) { e.stopPropagation(); e.preventDefault(); } } }, true);
  app.stage?.view("haul", { won: !down, ringer: who, loot: x.items.map((i) => ({ pic: thing(i.item), tier: i.item.tier })) });
  if (!down && moves()) app.stage?.play(up ? "levelup" : "cheer");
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
