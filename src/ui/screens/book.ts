/** The field book and the landmarks: what was met, and what is being rebuilt. */
import { BELLS, BIOMES, FOES, GADGETS, JOBS, ROUTE_JOBS, WEAPON_IDS, WEAPONS, type BellId, type BiomeId, type FoeId, type GadgetId, type WeaponId } from "../../core/data";
import { bookBonus, ENTRIES, ENTRY, FOE_NOTES, metal, PLACE_JOBS, PAGES, stampPay, stampsDue, stampsHeld, STAMP_NAME, standing, STREET_HINT, type Entry, type PageId, type Standing } from "../../core/book";
import { ODDS, type OddId } from "../../core/deep";
import { FAMILIES, FIND_BY_ID, type Family } from "../../core/finds";
import { LAND, LAND_LINE, LAND_MAX, landAt, landCost, LANDMARKS, landTotal, plateOf, type LandCost, type LandId } from "../../core/landmarks";
import { LAYOUTS, TWISTS, twistOf } from "../../core/levels";
import { power } from "../../core/meta";
import { HYBRID, PARTS, plain, RECIPE } from "../../core/parts";
import { STREET, type StreetId } from "../../core/street";
import { TRICKS, type TrickId } from "../../core/tricks";
import { part } from "../../play/art";
import { gunArt, later } from "../../play/bench";
import { chimePic, explain, PLACE_LINE, streetPic, sum } from "../explain";
import { mark, why } from "../tips";
import type { App } from "./app";
import { art, bar, beat, change, h, ic, kick, n, screen, ticks } from "./dom";

// ------------------------------------------------------------------ what each entry is called and looks like
/** What to do with it, from the shared explanations. */
const tip = (key: string) => explain(key)?.rows.find((r) => r[0] === "Use it")?.[1] ?? "";
function picOf(e: Entry): string {
  if (e.kind === "foe" || e.kind === "boss") return `foe_${e.id}`; if (e.kind === "place" || e.kind === "jobs") return `place_${e.id}`; if (e.kind === "find") return `find_${e.id}`;
  if (e.kind === "odd") return ODDS[e.id as OddId].pic; return e.kind === "chime" ? chimePic(e.id as Family) : e.kind === "street" ? streetPic(e.id as StreetId) : e.id;
}
/** its picture: a made gun shows both guns, a recipe both pieces of junk */
function look(e: Entry, size: number): HTMLElement {
  if (e.kind === "pair") { const q = HYBRID[e.id]; return gunArt({ ...plain(q.body), b: q.with }, size); }
  if (e.kind === "recipe") { const q = RECIPE[e.id], k = Math.round(size * 0.62); return h("span.duo", { style: `width:${size}px;height:${size}px` }, part(q.a, k), part(q.b, k)); }
  return e.kind === "trick" ? h("span.trk", { style: `width:${size}px;height:${size}px` }, art(TRICK_PIC[e.id as TrickId], size)) : art(picOf(e), size);
}
const TRICK_PIC: Record<TrickId, string> = { house: "firebomb", chain: "job_gauntlet", dinner: "hand", alarm: "siren", strike: "job_boss", timber: "place_pinewood", crane: "place_port", doors: "mode_line", bath: "arcrod", knock: "chest", goal: "foe_haulback", fry: "burner", ghost: "find_keenedge", weld: "scrap" };
/** name, one line about it, one line of use, how to meet it, and what its number counts */
interface Words { name: string; line: string; use: string; hint: string; unit: string }
function wordsOf(e: Entry): Words {
  switch (e.kind) {
    case "foe": case "boss": { const q = FOE_NOTES[e.id as FoeId]; return { name: FOES[e.id as FoeId].name, line: q.lore, use: q.weak, hint: q.hint, unit: "put down" }; }
    case "place": case "jobs": { const p = BIOMES.find((b) => b.id === e.id)!, at = PLACE_LINE[p.id]; return { name: p.name, line: p.line, use: "", hint: `On route cards from line ${at}`, unit: e.kind === "jobs" ? "kinds of job done" : "stops cleared" }; }
    case "find": { const f = FIND_BY_ID[e.id]; return { name: f.name, line: f.line, use: "", hint: `A ${FAMILIES[f.fam].name} find. Level up in a zone and pick it`, unit: "times picked" }; }
    case "chime": { const f = FAMILIES[e.id as Family]; return { name: f.chime, line: f.chimeLine, use: "", hint: `Carry three ${f.name} finds at once`, unit: "times rung" }; }
    case "street": { const d = STREET[e.id as StreetId]; return { name: d.name, line: d.line, use: "", hint: STREET_HINT[e.id as StreetId], unit: "times won" }; }
    case "pair": { const q = HYBRID[e.id], a = WEAPONS[q.body].name, b = WEAPONS[q.with].name; return { name: q.name, line: q.line, use: q.body === q.with ? `Two ${a}s` : `${a} and ${b}`, hint: q.body === q.with ? "Find the same weapon twice, then join them" : `Take a ${b} to the bench and try it on something`, unit: "times made" }; }
    case "recipe": { const q = RECIPE[e.id], late = PARTS[q.a].at >= PARTS[q.b].at ? q.a : q.b, soon = late === q.a ? q.b : q.a; return { name: q.name, line: q.line, use: `${PARTS[q.a].name} and ${PARTS[q.b].name.toLowerCase()} on one gun`, hint: `One half is a ${PARTS[soon].name.toLowerCase()}. The other turns up from ${PARTS[late].at > 1 ? `line ${PARTS[late].at}` : "the start"}`, unit: "times made" }; }
    case "trick": { const q = TRICKS[e.id as TrickId]; return { name: q.name, line: q.line, use: `Pays ${q.score} points, less each time in the same zone`, hint: q.line, unit: "times done" }; }
    case "odd": { const o = ODDS[e.id as OddId]; return { name: o.name, line: o.line, use: o.tip, hint: `In the Deep Line, from depth ${o.at}`, unit: "stops cleared with it" }; }
    case "bell": { const b = BELLS[e.id as BellId]; return { name: b.name, line: b.line, use: tip(`bell:${e.id}`), hint: "Improve the Bell Foundry, then ride with it", unit: "stops cleared with it" }; }
    case "gadget": { const g = GADGETS[e.id as GadgetId]; return { name: g.name, line: g.line, use: tip(`gadget:${e.id}`), hint: "New gadgets come with new lines", unit: "stops cleared with it" }; }
    default: { const w = WEAPONS[e.id as WeaponId]; return { name: w.name, line: w.line, use: tip(`tool:${e.id}`), hint: "Improve the Workshop, then ride with it", unit: "mastery rank" }; }
  }
}
/** "stops cleared" for one of them reads "stop cleared" */
const one = (k: number, unit: string) => (k === 1 ? unit.replace(/^(stop|time|kind)s\b/, "$1") : unit);
/** A stamp as it looks in the book: a struck metal disc, a waiting one glows, an empty one is a ring. */
const disc = (m: 0 | 1 | 2, st: "in" | "due" | "none", big = false) => h("i.stampd", { class: `m${m} ${st}${big ? " big" : ""}` }, big && st !== "none" ? ic(st === "due" ? "up" : "check", 20) : null);
const discs = (e: Entry, t: Standing) => h("span.discs", null, e.steps.map((_, i) => disc(metal(e, i), i < t.paid ? "in" : i < t.reached ? "due" : "none")));
const pct = (x: number) => `${x ? (x * 100).toFixed(x < 0.001 ? 2 : 1) : 0}%`;

/** The bench page is long, so it shows one kind at a time. */
type BenchTab = "pair" | "recipe" | "trick";
const BENCH: [BenchTab, string, string, string][] = [["pair", "Guns", "word:bench", "Two guns in one"], ["recipe", "Recipes", "word:junk", "Two pieces of junk on one gun"], ["trick", "Tricks", "word:tricks", "Clever kills that have a name"]];
/** the gun whose pairs are on show: 210 of them on one page is too many to look through */
let gun: WeaponId | "" = "", gunAt = 0;
const inPair = (e: Entry, w: string) => HYBRID[e.id].body === w || HYBRID[e.id].with === w;
let bench: BenchTab = "pair", from: "profile" | "depot" = "profile";
let open: PageId = "foes"; const chosen = new Map<PageId, string>(); let fresh = new Set<string>();
/** The entry worth looking at first: a waiting stamp, else the one closest to its next. */
function pickFirst(app: App, page: PageId, kind = ""): string {
  const list = ENTRIES.filter((e) => e.page === page && e.kind !== "jobs" && (e.kind !== "odd" || app.save.lineOpen > 30) && (!kind || e.kind === kind)).map((e) => ({ e, t: standing(app.save, e) })), due = list.find((x) => x.t.reached > x.t.paid); if (due) return due.e.key;
  return (list.filter((x) => x.t.known && x.t.next !== null).sort((a, b) => b.t.share - a.t.share)[0] ?? list.find((x) => x.t.known) ?? list[0]).e.key;
}
export function mountBook(root: HTMLElement, app: App, arg?: PageId): void {
  if (arg && PAGES.some((p) => p.id === arg)) { open = arg; if (arg === "bench") { from = root.querySelector(".depotscr") ? "depot" : "profile"; const k = ENTRY[pickFirst(app, arg)]; if (stampsDue(app.save, arg) > 0) { bench = k.kind as BenchTab; chosen.set(arg, k.key); } } } else if (!root.querySelector(".scr.book")) from = "profile";
  const s = app.save, page = PAGES.find((p) => p.id === open)!, all = stampsHeld(s), due = stampsDue(s), redo = () => mountBook(root, app), sel = ENTRY[chosen.get(open) ?? ""] ?? ENTRY[pickFirst(app, open, open === "bench" ? bench : "")], news = fresh; fresh = new Set();
  const collect = async () => {
    const was = power(s, app.hall), keys = ENTRIES.filter((e) => { const t = standing(s, e); return t.reached > t.paid; }).map((e) => e.key), had = new Set(s.cosmetics.owned); fresh = new Set(keys);
    const ok = await change(root, app, "", () => { const up = power(s, app.hall) - was, title = PAGES.find((p) => s.cosmetics.owned.includes(`title:${p.title}`) && !had.has(`title:${p.title}`)); redo(); app.toast(title ? `Page full. New title: ${title.titleName}` : `${due} ${due === 1 ? "stamp" : "stamps"} in the book${up > 0 ? `, +${n(up)} Power` : ""}`); beat(app, root.querySelector(".book .gives"), title ? "newbest" : "upgrade", title ? `Page full: ${title.name}` : ""); }, "stamp"); if (!ok) fresh = new Set();
  };
  const cell = (e: Entry) => {
    const t = standing(s, e), w = wordsOf(e), on = sel.key === e.key, wait = t.reached > t.paid || (e.kind === "place" && (() => { const j = standing(s, ENTRY[`jobs:${e.id}`]); return j.reached > j.paid; })());
    return h("button.bcell", { class: `${on ? "on" : ""}${t.known ? "" : " unmet"}${news.has(e.key) ? " fresh" : ""}`, "aria-pressed": on, "aria-label": t.known ? `${w.name}, ${n(t.have)} ${w.unit}, ${t.paid} of ${e.steps.length} stamps${wait ? ", a new one is ready" : ""}` : `Not met yet. ${w.hint}`, onclick: () => { chosen.set(open, e.key); redo(); root.querySelector(".detail")?.scrollIntoView?.({ block: "nearest" }); } },
      h("span.plate", { class: on ? "t3" : "t0" }, h("span.shape", null, later(look(e, 62))), !t.known && h("b.q", { "aria-hidden": "true" }, "?"), wait && h("span.dot")), discs(e, t));
  };
  const group = (kinds: Entry["kind"][], cls = "") => h("div.bgrid", { class: cls }, ENTRIES.filter((e) => e.page === open && kinds.includes(e.kind)).map(cell));
  /** pick a gun, see its twenty pairs, the same gun twice first */
  const pairs = (on: Entry) => {
    const all = ENTRIES.filter((e) => e.kind === "pair"); if (!gun || (on.kind === "pair" && !inPair(on, gun))) gun = on.kind === "pair" ? HYBRID[on.id].body : "nailer"; const g = gun, mine = all.filter((e) => inPair(e, g)).sort((a, b) => +(HYBRID[b.id].body === HYBRID[b.id].with) - +(HYBRID[a.id].body === HYBRID[a.id].with));
    const row = h("div.gunpick", { role: "group", "aria-label": "Pairs with" }, WEAPON_IDS.map((w) => { const l = all.filter((e) => inPair(e, w)), got = l.filter((e) => standing(s, e).known).length, wait = l.some((e) => { const t = standing(s, e); return t.reached > t.paid; }); return h("button", { "aria-pressed": String(w === g), "aria-label": `${WEAPONS[w].name}, ${got} of ${l.length} pairs made${wait ? ", a new stamp is ready" : ""}`, class: w === g ? "sel" : "", onclick: () => { gunAt = row.scrollLeft; gun = w; const first = l.find((e) => standing(s, e).known) ?? l[0]; chosen.set("bench", first.key); redo(); } }, art(w, 44), h("small", null, got), wait && h("span.dot")); }));
    queueMicrotask(() => { row.scrollLeft = gunAt; }); return [row, h("h3.pairsof", null, `${WEAPONS[g].name} and another`), h("div.bgrid", null, mine.map(cell))];
  };
  const pageBody = () => {
    if (open === "foes") return [group(["foe"]), h("h2", null, "At the end of the line"), group(["boss"])];
    if (open === "places") return [group(["place"], "wide"), h("h2", null, "Streets"), BIOMES.map((b) => streets(app, b.id))];
    if (open === "street") return [group(["street"]), s.lineOpen > 30 && [h("h2.withq", null, "Strange things in the Deep Line", mark("board:deep")), group(["odd"])]];
    if (open === "tools") return [h("h2", null, "Tools"), group(["tool"]), h("h2", null, "Bells"), group(["bell"]), h("h2", null, "Gadgets"), group(["gadget"])];
    if (open === "bench") { const mine = (k: BenchTab) => ENTRIES.filter((e) => e.kind === k), b = BENCH.find((x) => x[0] === bench)!; return [h("div.seg.benchseg", { role: "group", "aria-label": "Show" }, BENCH.map(([k, name]) => { const l = mine(k), got = l.filter((e) => standing(s, e).known).length; return h("button", { "aria-pressed": String(k === bench), class: k === bench ? "sel" : "", onclick: () => { bench = k; chosen.delete("bench"); redo(); } }, name, h("small", null, `${got} of ${l.length}`)); })), h("h2.withq", null, b[3], mark(b[2])), bench === "pair" ? pairs(sel) : group([bench])]; }
    return (Object.keys(FAMILIES) as Family[]).map((f) => [h("h2.withq", null, FAMILIES[f].name, mark(`chime:${f}`)), h("div.bgrid", null, ENTRIES.filter((e) => e.kind === "find" && FIND_BY_ID[e.id].fam === f).map(cell), cell(ENTRY[`chime:${f}`]))]);
  };
  const held = stampsHeld(s, open), tip1 = nextStamp(app, open);
  screen(root, app, { title: "Field book", why: "word:book", back: from, tab: from === "depot" ? "depot" : "home", cls: `book roomy pg-${open}${news.size || root.querySelector(".scr.book") ? " again" : ""}` },
    h("div.panel.fr-screws.tally", null, h("div.r", null, h("div.grow", null, h("p.count", null, h("b", null, n(all.have)), ` of ${all.of} stamps`), bar(all.have / all.of, "b", `${all.have} of ${all.of} stamps`)), h("div.gives", null, h("b", null, `+${pct(bookBonus(s))}`), h("span", null, "Power"))),
      due > 0 && h("button.main", { onclick: () => void collect() }, `Collect ${due} ${due === 1 ? "stamp" : "stamps"}`)),
    h("div.pagetiles", { role: "tablist", "aria-label": "Pages" }, PAGES.map((p) => { const q = stampsHeld(s, p.id); return h("button", { role: "tab", "aria-selected": p.id === open, class: p.id === open ? "sel" : "", onclick: () => { open = p.id; redo(); } }, h("b", null, p.name), h("small", null, `${q.have} of ${q.of}`), bar(q.have / q.of, "b", `${q.have} of ${q.of} stamps`), stampsDue(s, p.id) > 0 && h("span.dot", { "aria-label": "New stamps" })); })),
    tip1 && h("button.hintrow", { onclick: () => { chosen.set(open, tip1.e.key); if (open === "bench") bench = tip1.e.kind as BenchTab; redo(); } }, h("span.shape", null, look(tip1.e, 44)), h("span.grow", null, h("b", null, "Next: "), tip1.text), ic("next", 18)),
    h("div.cols", null, detail(app, sel, news, tip1?.e === sel), h("div.col.pagebody", null, pageBody())),
    h("p.note", null, held.have >= held.of ? `Page full. The title ${page.titleName} is yours` : `Fill this page, ${held.have} of ${held.of}, for the title ${page.titleName}`));
  if (news.size) root.querySelectorAll(".fresh .discs, .detail .big.in").forEach((x) => kick(app, x, "pop"));
}
/** The stamp of a page that is closest, or the first thing on it that was never met, with what to do for it. */
export function nextStamp(app: App, page: PageId): { e: Entry; text: string } | null {
  const left = ENTRIES.filter((e) => e.page === page && e.kind !== "jobs" && e.kind !== "odd").map((e) => ({ e, t: standing(app.save, e) })).filter((x) => x.t.next !== null), kind = page === "bench" ? bench : "", all = left.filter((x) => !kind || x.e.kind === kind), pool = all.length ? all : left;
  const x = pool.filter((q) => q.t.known && q.t.share > 0).sort((a, b) => b.t.share - a.t.share)[0] ?? pool.find((q) => !q.t.known) ?? pool[0]; if (!x) return null; const w = wordsOf(x.e);
  return { e: x.e, text: x.t.known ? (x.e.kind === "tool" ? `${w.name}, mastery rank ${n(x.t.next!)}` : `${w.name}, ${n(x.t.next! - x.t.have)} more ${one(x.t.next! - x.t.have, w.unit)}`) : w.hint };
}
/** The five street plans of a place. No stamps, only which ones were walked. */
function streets(app: App, b: BiomeId): HTMLElement {
  const saw = (id: string) => app.save.director.seen[`l:${id}`] ?? 0, all = LAYOUTS.filter((l) => l.biome === b), got = all.filter((l) => saw(l.id)).length;
  return h("section.streets", { "aria-label": `${BIOMES.find((x) => x.id === b)!.name}, ${got} of ${all.length} streets seen` }, h("div.r", null, h("h3.grow", null, BIOMES.find((x) => x.id === b)!.name), h("span.small.muted", null, `${got} of ${all.length}`)),
    h("div.strow", null, all.map((l) => { const c = saw(l.id), k = twistOf(l.id), tw = k && TWISTS[k], el = why(`plan:${l.id}`, `st1${c ? "" : " unseen"}`, h("span.stpic", null, art(`plan_${l.id}`, 76, "map")), h("b", null, l.name), c ? tw && h("i.tw", null, tw.name) : h("i", null, `From line ${l.at}`)); el.setAttribute("aria-label", c ? `${l.name}, ridden ${n(c)} ${c === 1 ? "time" : "times"}${tw ? `. ${tw.name}: ${tw.line}` : ""}` : `${l.name}, not seen yet. From line ${l.at}`); return el; })));
}
function steps(app: App, e: Entry, news: Set<string>): HTMLElement {
  const t = standing(app.save, e), w = wordsOf(e), name = e.kind === "tool" ? "Rank " : "";
  return h("div.steps", null, e.steps.map((at, i) => { const m = metal(e, i), p = stampPay(e, i), st = i < t.paid ? "in" : i < t.reached ? "due" : "none"; return h("div.step", { class: `${st}${news.has(e.key) ? " fresh" : ""}`, role: "group", "aria-label": `${STAMP_NAME[m]} stamp at ${n(at)} ${w.unit}. Pays ${p.scrap} scrap, ${p.bronze} bronze, ${p.marks} marks${p.cores ? `, ${p.cores} boss cores` : ""}. ${st === "in" ? "Collected" : st === "due" ? "Ready" : "Not yet"}` },
    disc(m, st, true), h("b", null, name, n(at)), st === "in" ? h("span.small.muted", null, "Stamped") : h("span.pay", null, p.cores ? [art("core", 22), h("em", null, p.cores)] : [art("marks", 22), h("em", null, p.marks)], art("bronze", 22), h("em", null, p.bronze))); }));
}
function detail(app: App, e: Entry, news: Set<string>, told = false): HTMLElement {
  const s = app.save, t = standing(s, e), w = wordsOf(e), boss = e.kind === "boss";
  if (!t.known) return h("div.panel.fr-dark.detail.unmet", null, h("div.r", null, h("span.plate.t0", null, h("span.shape", null, look(e, 108)), h("b.q", { "aria-hidden": "true" }, "?")), h("div.grow", null, h("h2", null, "Not met yet"), !told && h("p", null, w.hint), h("p", { class: told ? "" : "small muted" }, e.steps[0] === 1 && e.page === "bench" ? (e.kind === "trick" ? "Do it once for the first stamp" : "Make it once for its stamp") : `First stamp at ${n(e.steps[0])} ${w.unit}`))));
  const place = e.kind === "place" ? s.book.place[e.id as BiomeId] : undefined;
  const big = e.kind === "pair" || e.kind === "recipe" || e.kind === "trick";
  return h("div.panel.detail", { class: boss ? "fr-red" : big ? "bigpic1" : "" },
    h("div.r", null, h("span.plate", { class: `t${Math.min(5, t.paid * 2 - (t.paid ? 1 : 0))}` }, look(e, big ? 150 : 108)), h("div.grow", null, h("h2", null, w.name), h("p.small.lore", null, w.line), h("p.num1", null, h("b", null, n(t.have)), ` ${one(t.have, w.unit)}`))),
    w.use && h("p.weak", null, ic("star", 20), h("span", null, w.use)),
    place && place.best > 0 && h("p.weak", null, ic("trophy", 20), h("span", null, `Best stop here: ${n(place.best)}`)),
    steps(app, e, news),
    t.next !== null && bar(t.share, "", `${n(t.have)} of ${n(t.next)}`),
    e.kind === "place" && h("div.jobs", null, h("div.r", null, h("h3.grow", null, `Jobs done here, ${place?.jobs.length ?? 0} of ${PLACE_JOBS}`), discs(ENTRY[`jobs:${e.id}`], standing(s, ENTRY[`jobs:${e.id}`]))), h("div.jobrow", null, ROUTE_JOBS.map((j) => { const did = !!place?.jobs.includes(j); return h("span", { class: did ? "" : "notyet", role: "img", "aria-label": `${JOBS[j].name}, ${did ? "done" : "not yet"}`, title: JOBS[j].name }, art(`job_${j}`, 40, j)); })), jobHint(place?.jobs.length ?? 0, ROUTE_JOBS.filter((j) => !place?.jobs.includes(j)).map((j) => JOBS[j].name))));
}
const jobHint = (done: number, left: string[]) => (left.length && done && left.length < 5 ? h("p.small.muted", null, `Still to do: ${left.join(", ")}`) : null);

// ------------------------------------------------------------------ landmarks
const MONEY: [keyof LandCost, string, string][] = [["bronze", "bronze", "bronze"], ["cores", "core", "boss cores"], ["marks", "marks", "marks"]];
/** What a stage takes, each as a meter that fills with what you have, so saving up shows. */
const price = (app: App, c: LandCost) => h("div.savings", null, MONEY.filter(([k]) => c[k] > 0).map(([k, p, w]) => { const have = app.save[k], ok = have >= c[k]; return h("div.save1", { class: ok ? "ok" : "" }, art(p, 38), h("div.grow", null, h("p", null, h("b", null, n(Math.min(have, c[k]))), ` of ${n(c[k])} ${w}`), bar(have / c[k], "b", `${n(have)} of ${n(c[k])} ${w}`)), ok && ic("check", 22)); }));
const ready = (app: App, id: LandId) => { const at = landAt(app.save, id), c = landCost(id, at + 1); return app.save.lineOpen >= LAND_LINE && at < LAND_MAX && app.save.bronze >= c.bronze && app.save.cores >= c.cores && app.save.marks >= c.marks; };
/** Something in the depot's long projects can be paid for right now. */
export const landReady = (app: App): boolean => LANDMARKS.some((l) => ready(app, l.id));
let site: LandId | "" = "";
export function mountLandmarks(root: HTMLElement, app: App, arg?: LandId): void {
  const s = app.save, st = app.stage; if (arg && LAND[arg]) site = arg;
  const id = (site || (LANDMARKS.find((l) => ready(app, l.id)) ?? [...LANDMARKS].filter((l) => landAt(s, l.id) < LAND_MAX).sort((a, b) => landAt(s, b.id) - landAt(s, a.id))[0] ?? LANDMARKS[0]).id) as LandId; site = id;
  const l = LAND[id], at = landAt(s, id), done = at >= LAND_MAX, shut = s.lineOpen < LAND_LINE, plate = plateOf(s), redo = () => mountLandmarks(root, app), next = Object.entries(l.big).map(([k, v]) => ({ k: Number(k), v })).find((x) => x.k > at);
  const build = async () => { if (await change(root, app, at + 1 >= LAND_MAX ? `${l.name} is finished. New title: ${l.titleName}` : `${l.built[at]}: done`, redo, "landmark", id)) { st?.play("build", id); kick(app, root.querySelector(".site .plate"), "ghit"); } };
  screen(root, app, { title: "Landmarks", sub: `${landTotal(s)} of ${LANDMARKS.length * LAND_MAX} stages built`, back: "depot", tab: "depot", cls: `book lands${st ? " see stagey" : ""}${root.querySelector(".lands") ? " again" : ""}` },
    st && h("div.air.pass"),
    h("div.panel.fr-screws.site", null, h("div.r", null, h("span.plate", { class: at ? `t${Math.min(5, Math.ceil(at / 1.6))}` : "t0" }, art(l.pic, 88)), h("div.grow", null, h("h2.withq", null, l.name, mark(`land:${id}`)), h("p.small.muted", null, l.line), ticks(at, LAND_MAX))),
      done ? h("p.gold.fin", null, `Finished. ${l.titleName} is your title to wear`) : [
        h("div.nownext", null, h("div", null, h("span", null, at ? `Stage ${at}` : "Now"), h("p", null, at ? sum(l.each, at) : "An empty lot")), h("div.nx", null, h("span", null, `Stage ${at + 1}`), h("p", null, l.built[at]), h("p", null, l.big[at + 1] ?? l.each))),
        next && next.k > at + 1 && h("p.small.later", null, ic("flag", 20), `Stage ${next.k}: ${next.v}`),
        shut ? h("p.shut", null, ic("lock", 22), `Building starts at line ${LAND_LINE}`) : [price(app, landCost(id, at + 1)), h("button.main", { disabled: !ready(app, id), onclick: () => void build() }, `Build stage ${at + 1}`)]]),
    h("div.sites", { role: "group", "aria-label": "Landmarks" }, LANDMARKS.map((x) => { const k = landAt(s, x.id); return h("button", { class: x.id === id ? "on" : "", "aria-pressed": x.id === id, "aria-label": `${x.name}, stage ${k} of ${LAND_MAX}${ready(app, x.id) ? ", you can pay for the next" : ""}`, onclick: () => { site = x.id; redo(); } }, h("span.plate", { class: x.id === id ? "t3" : "t0" }, art(x.pic, 50), ready(app, x.id) && h("span.grise.brass", null, ic("up", 16))), h("b", null, `${k}/${LAND_MAX}`)); })),
    h("div.panel.fr-dark.platebox", null, h("span.plate", { class: `t${plate.tier}` }, art(`face_${s.ringer}`, 50, "person")), h("div.grow", null, h("h3", null, plate.name), h("p.small.muted", null, plate.next ? `${plate.next.name} at ${plate.next.at} stages. It frames your face on the profile` : "The best there is"))));
  st?.view("depot", { focus: id });
}
