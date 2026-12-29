/** The map of the thirty lines: five districts, each with its own ground, and a postcard for every line. Also what a line's ticket says about it: who waits, who walks there, its marks. */
import "../look-map.css";
import { isWall } from "../../core/climb";
import { FOE_LINE, FOES, GADGETS, JOBS, JOIN, RINGER_IDS, RINGERS, RULES, WEAPONS, type FoeId, type WeaponId } from "../../core/data";
import { MODE_IDS, MODES } from "../../core/modes";
import { DISTRICTS, JOB_AT, lineOf, LINES, metOn, RULE_AT } from "../../core/lines";
import { GUN_AT } from "../../core/loot";
import { hasMark, manyOf, markCount, markPay, MARKS, markText, type Won } from "../../core/marks";
import { gadgetPool, matchup, recommendedPower, type Save } from "../../core/meta";
import { tierOfLine, TIERS } from "../../core/gear";
import { LAYOUTS, MOODS, MOOD_IDS } from "../../core/levels";
import { PARTS, PART_IDS } from "../../core/parts";
import { part } from "../../play/art";
import { mark } from "../tips";
import type { App } from "./app";
import { art, h, ic, n } from "./dom";

/** has this one been seen in the street? */
export const seenFoe = (s: Save, id: FoeId): boolean => s.met.includes(id) || (s.book.foe[id] ?? 0) > 0;
/** Someone's face in a ring. A dark shape until you have met. */
export function faceOf(s: Save, id: FoeId, size: number, cls = ""): HTMLElement {
  const met = seenFoe(s, id); return h("span.coin.fc", { class: `${cls}${met ? "" : " dark"}`, style: `width:${size}px;height:${size}px`, ...(met ? { "data-hint": `foe:${id}` } : {}) }, art(`foe_${id}`, size, "boss"));
}
/** three punched holes, one for each mark */
export const pips = (s: Save, l: number): HTMLElement => h("span.pips", { role: "img", "aria-label": `${markCount(s, l)} of ${MARKS} marks` }, [0, 1, 2].map((k) => h("i", { class: hasMark(s, l, k) ? "y" : "" })));

/** What a line has that no line before it had, most exciting first: picture, line icon, words, and whom it shows. The boss comes last when there is nothing else. */
export type Bring = [pic: string, glyph: string, text: string, foe?: FoeId];
export function brings(l: number): Bring[] {
  const L = lineOf(l), out: Bring[] = []; if (l < 2) return [["job_boss", "boss", FOES[L.boss].name, L.boss]];
  for (const id of RINGER_IDS) { const j = JOIN[id]; if ("line" in j && j.line === l) out.push([`face_${id}`, "person", RINGERS[id].name]); }
  if (l === 3) out.push(["guildhall", "guild", "Guilds"]);
  for (const m of MODE_IDS) if (MODES[m].at === l) out.push([MODES[m].pic, MODES[m].glyph, MODES[m].name]);
  if (metOn(L.boss) === l) out.push([`foe_${L.boss}`, "boss", FOES[L.boss].name, L.boss]);
  for (const f of (Object.keys(FOE_LINE) as FoeId[]).filter((q) => FOE_LINE[q] === l).sort((a, b) => Number(b === L.foe) - Number(a === L.foe))) out.push([`foe_${f}`, "boss", manyOf(f), f]);
  for (const w of Object.keys(GUN_AT) as WeaponId[]) if (GUN_AT[w] === l) out.push([w, w, WEAPONS[w].name]);
  const a = gadgetPool({ lineOpen: l } as Save), b = gadgetPool({ lineOpen: l - 1 } as Save), g = a.find((x) => !b.includes(x)); if (g) out.push([g, g, GADGETS[g].name]);
  for (const p of LAYOUTS) if (p.at === l) out.push([`plan_${p.id}`, "map", p.name]);
  const t = tierOfLine(l); if (t > tierOfLine(l - 1)) out.push(["chest", "gear", `${TIERS[t].name} gear`]);
  for (const r of Object.keys(RULE_AT) as (keyof typeof RULE_AT)[]) if (RULE_AT[r] === l) out.push([`rule_${r}`, "contract", RULES[r].name]);
  for (const m of MOOD_IDS) if (m !== "plain" && MOODS[m].at === l) out.push(["job_gather", "setoff", MOODS[m].name]);
  for (const j of Object.keys(JOB_AT) as (keyof typeof JOBS)[]) if (JOB_AT[j] === l) out.push([`job_${j}`, j, JOBS[j].name]);
  for (const q of PART_IDS) if (PARTS[q].at === l && PARTS[q].tier === "rare") out.push(["scrap", "scrap", PARTS[q].name]);
  if (!out.some((q) => q[3] === L.boss)) out.push([`foe_${L.boss}`, "boss", FOES[L.boss].name, L.boss]); return out;
}
/** one thing a line brings, as a small picture and its name */
export const bringChip = (s: Save, b: Bring, size = 34): HTMLElement => h("span.chip.bring", { class: b[3] && !seenFoe(s, b[3]) ? "dark" : "" }, b[0].startsWith("plan_") ? h("span.coin.pl", { style: `width:${size}px;height:${size}px` }, art(b[0], size, b[1])) : art(b[0], size, b[1]), h("b", null, b[2]));

const COLORS: Record<string, string> = { Easy: "easy", Even: "even", Hard: "hard", Reckless: "wild" };
/** The list. Every line is a button that opens its ticket. nodes gets one entry for each, "l7". */
export function lineList(app: App, pw: number, ringer: HTMLElement, choose: (l: number) => void, nodes: Map<string, HTMLElement>): HTMLElement {
  const s = app.save, top = Math.min(30, s.lineOpen);
  const row = (l: number): HTMLElement => {
    const L = lineOf(l), open = l <= s.lineOpen, done = !!s.linesDone[l], here = l === s.lineOpen, wall = isWall(l), m = matchup(pw, recommendedPower(l)), full = markCount(s, l) === MARKS, soon = l === top + 1 && !open;
    const who = `${seenFoe(s, L.boss) ? FOES[L.boss].name : "Someone you have not met"} waits at the end`;
    const b = h("button.mrow", { class: `${here ? "here" : done ? "done" : open ? "open" : "shut"}${wall ? " wall" : ""}${full ? " full" : ""}`, onclick: () => choose(l), "aria-label": `Line ${l}, ${L.name}, ${!open ? "closed" : done ? `best ${n(s.linesDone[l])}` : m.word}. ${L.line}. ${wall ? "A hard one. " : ""}${done ? `${markCount(s, l)} of ${MARKS} marks. ` : ""}${who}` },
      h("span.mshot", { "aria-hidden": "true" }, shot(L.first)), h("span.mveil"),
      h("span.mnum", null, here ? ringer : open ? h("b", null, String(l)) : ic("lock", 17)),
      h("span.mtext", null, h("b", null, L.name), h("span.mline", null, open || soon ? L.line : `Line ${l}`),
        h("span.mfoot", null, done ? [pips(s, l), h("span.mbest", null, n(s.linesDone[l]))] : here ? h("span", { class: COLORS[m.word] }, m.word === "Even" ? "An even fight" : `${m.word} for you`) : null, wall && h("span.mhard", null, "Hard one"))),
      h("span.mwho", null, faceOf(s, L.foe, 34, "sm"), faceOf(s, L.boss, 54, "red")), full && h("span.mstamp", { "aria-hidden": "true" }, "All done"));
    nodes.set(`l${l}`, b); return h("li", null, b);
  };
  return h("div.lines5", { role: "group", "aria-label": "Lines" }, DISTRICTS.map((d) => { const ls = LINES.slice(d.from - 1, d.to), clear = ls.filter((l) => s.linesDone[l.n]).length, all = d.to - d.from + 1;
    return h("section.dist", { class: `d-${d.id}${s.lineOpen < d.from ? " later" : ""}`, "aria-label": d.name }, h("header.dhead", null, h("span.mshot", { "aria-hidden": "true" }, shot(d.pic)), h("div", null, h("h2", null, d.name), h("p", null, d.line)), h("span.dcount", { "aria-label": `${clear} of ${all} clear` }, h("b", null, `${clear}/${all}`), h("small", null, "clear"))), h("ol", null, ls.map((l) => row(l.n)))); }), h("button.side.dp-end", { onclick: () => app.go("deep"), "aria-label": s.lineOpen > 30 ? "The Deep Line. Choose a way down" : "The Deep Line. Opens when line 30 is finished" }, ic(s.lineOpen > 30 ? "tram" : "lock", 20), s.lineOpen > 30 ? "And down: the Deep Line" : "The rails go on past line 30"));
}
/** a street's picture, fetched when it is near the screen */
function shot(id: string): HTMLElement { const p = art(`plan_${id}`, 384, "map") as HTMLImageElement; if (p.tagName === "IMG") { p.setAttribute("loading", "lazy"); p.removeAttribute("width"); p.removeAttribute("height"); } return p; }

/** The three marks on a ticket: what each asks, and what it pays or that it is yours. */
export function marksRows(s: Save, l: number): HTMLElement {
  return h("ul.mkrows", { "aria-label": "Marks" }, [0, 1, 2].map((k) => { const has = hasMark(s, l, k), p = markPay(l, k); return h("li", { class: has ? "y" : "" }, h("i.punch", null, has && ic("check", 14)), h("span.grow", null, markText(l, k)), has ? h("small", null, "Done") : h("span.mkpay", null, p.part ? [part(p.part, 24), h("small", null, PARTS[p.part].name)] : [art(p.bronze ? "bronze" : "scrap", 22, p.bronze ? "bronze" : "scrap"), h("b", null, n(p.bronze || p.scrap))])); }));
}
/** What a ride earned toward the marks of its line. */
export function marksWon(s: Save, w: Won): HTMLElement {
  const pays = [w.pay.bronze ? `${n(w.pay.bronze)} bronze` : "", w.pay.scrap ? `${n(w.pay.scrap)} scrap` : "", ...w.pay.parts.map((p) => PARTS[p].name.toLowerCase())].filter(Boolean).join(", "), all = markCount(s, w.line) === MARKS;
  return h("div.fr-ticket.mkwon", null, h("div.r", null, h("div.grow", null, h("h3.withq", null, all ? `${lineOf(w.line).name}: all three marks` : `${w.got.length === 1 ? "A new mark" : `${w.got.length} new marks`}`, mark("word:marks3")), h("p.small", null, `Paid ${pays}`)), h("span.pips.big3", null, [0, 1, 2].map((k) => h("i", { class: `${hasMark(s, w.line, k) ? "y" : ""}${w.got.includes(k) ? " new" : ""}` })))), h("ul.mkrows", null, [0, 1, 2].map((k) => h("li", { class: hasMark(s, w.line, k) ? "y" : "" }, h("i.punch", null, hasMark(s, w.line, k) && ic("check", 14)), h("span.grow", null, markText(w.line, k)), w.got.includes(k) && h("small", null, "New")))));
}
