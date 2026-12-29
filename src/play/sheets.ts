/** The two plates that stop play: the pause, and the ticket punched at the end of a zone. */
import { ODDS } from "../core/deep";
import { CONTROLS } from "../ui/controls";
import type { ZoneResult } from "../core/contract";
import { BIOMES, FOES, JOBS, RULES } from "../core/data";
import { FAMILIES, FIND_BY_ID, familyCount, type Family } from "../core/finds";
import type { Settings } from "../core/meta";
import { MODES } from "../core/modes";
import { gunArt } from "./bench";
import { nameOf, unsaved, type Build } from "../core/parts";
import type { Sim } from "../core/sim";
import { planOf } from "../ui/screens/dom";
import { h, ic, n } from "../ui/screens/dom";
import { findArt, thing } from "./art";
import { gems, numbers } from "./draft";

const fams = Object.keys(FAMILIES) as Family[];
/** What ending the ride in the middle of a stop costs: found or welded since the last finished stop. Nothing on equal-kit boards, where nothing comes home. */
export function atRisk(s: Sim): { guns: Build[]; junk: number; people: number } {
  if (!s.cfg.keeps) return { guns: [], junk: 0, people: 0 }; const u = unsaved(s.kit, s.cfg.kit); return { guns: u.guns, junk: u.parts.length, people: s.allies.filter((a) => a.k.startsWith("survivor") && a.found && !a.mate && !a.dead).length };
}
/** asked before the ride ends early: what would be lost by name, and what is kept */
function leaveSheet(s: Sim, d: PauseDeps, back: () => void): HTMLElement {
  const r = atRisk(s), some = r.guns.length + r.junk + r.people > 0, li = (pic: string, glyph: string, t: string, sub = "") => h("li", null, thing(pic, 34, glyph), h("span", null, h("b", null, t), sub ? h("small", null, sub) : null));
  return h("div.sheet.psheet.leaving", { role: "alertdialog", "aria-label": "End the ride?" }, h("h1", null, "End the ride?"),
    h("p.lead", null, `${d.ranked ? "The try is used, and points so far still count." : some ? "" : "This stop counts as lost."}${some ? `${d.ranked ? " " : ""}You would leave this behind:` : ""}`),
    some ? h("ul.losing", null, r.guns.slice(0, 5).map((g) => h("li", null, gunArt(g, 38), h("b", null, nameOf(g)))), r.guns.length > 5 ? li("chest", "chest", `${r.guns.length - 5} more guns`) : null, r.junk ? li("scrap", "scrap", `${r.junk} ${r.junk === 1 ? "piece" : "pieces"} of junk`) : null, r.people ? li("job_escort", "person", `${r.people} ${r.people === 1 ? "person" : "people"} you found`, "They only come home on the tram") : null) : null,
    s.cfg.keeps ? h("p.keeps", null, ic("check", 20), h("span", null, "You keep your experience, most of the scrap, and everything from finished stops.")) : null,
    h("button.main", { onclick: back }, "Keep riding"), h("button.side.danger", { onclick: d.leave }, "End the ride"));
}
export interface PauseDeps { set: Settings; touch: boolean; auto: boolean; ranked: boolean; resume(): void; leave(): void; /** opens the bag, when nothing else is open */ bag?: (() => void) | null; volume(k: "music" | "sfx" | "amb", v: number): void; setAuto(on: boolean): void }
export function pauseSheet(s: Sim, d: PauseDeps): HTMLElement {
  const sp = s.cfg.spec, info = h("p.finfo", { role: "status" }), have = [...new Set(s.finds)];
  const show = (id: string, b: HTMLElement) => { for (const q of grid.querySelectorAll(".sel")) q.classList.remove("sel"); b.classList.add("sel"); const f = FIND_BY_ID[id], c = s.finds.filter((q) => q === id).length; info.replaceChildren(h("b", null, f.name), " ", ...numbers(f.line), c > 1 ? `. Held ${c} times` : ""); };
  const grid = h("div.fgrid", null, have.sort((a, b) => fams.indexOf(FIND_BY_ID[a].fam) - fams.indexOf(FIND_BY_ID[b].fam)).map((id) => { const f = FIND_BY_ID[id], c = s.finds.filter((q) => q === id).length, b: HTMLElement = h("button.gem", { class: `f-${f.fam}`, "aria-label": f.name, onclick: () => show(id, b) }, findArt(f.id, f.fam, 44), c > 1 && h("b", null, String(c))); return b; }));
  const sets = fams.filter((f) => familyCount(s.finds, f) > 0).map((f) => h("div.fset", { class: `f-${f}${s.chimes.has(f) ? " lit" : ""}` }, gems(Math.min(3, familyCount(s.finds, f))), h("b", null, FAMILIES[f].chime), h("span", null, s.chimes.has(f) ? FAMILIES[f].chimeLine : `${3 - familyCount(s.finds, f)} more ${FAMILIES[f].name}`)));
  const vol = (k: "music" | "sfx" | "amb", t: string) => h("label", null, h("span.vl", null, t), h("input", { type: "range", min: "0", max: "1", step: "0.05", value: String(d.set[k] ?? d.set.sfx), oninput: (e: Event) => d.volume(k, Number((e.target as HTMLInputElement).value)) }));
  const quit = h("button.side.danger", { onclick: () => { const el = quit.closest(".over"); if (!el) return; el.replaceChildren(leaveSheet(s, d, d.resume)); el.querySelector<HTMLElement>(".main")?.focus(); } }, "End the ride");
  return h("div.over", null, h("div.sheet.psheet", { role: "dialog", "aria-label": "Paused" }, h("h1", null, "Paused"),
    h("button.main", { onclick: d.resume }, "Carry on"), d.bag && h("button.side.pbag", { onclick: d.bag }, ic("bag", 22), "Open your bag", h("b", null, String(s.kit.guns.length + s.kit.parts.length))),
    h("div.remind", null, thing(s.md ? MODES[s.md.id].pic : "job_" + sp.job, 52, sp.job), h("div", null, h("b", null, s.md ? MODES[s.md.id].name : JOBS[sp.job].name), h("span", null, s.md ? `${MODES[s.md.id].goal}. ${MODES[s.md.id].rule}` : s.exitOpen ? "Job done. Ride home from the tram stop" : JOBS[sp.job].brief))), sp.rules.map((r) => h("div.rulel", null, h("b", null, RULES[r].name), h("span", null, RULES[r].brief))), sp.odds?.map((o) => h("div.rulel", null, h("b", null, ODDS[o].name), h("span", null, ODDS[o].line))),
    h("h2", null, "Finds"), have.length ? [grid, info, sets] : h("p.none", null, "They come with each level and in blue caches"),
    !s.md?.quiet && h("label", null, h("input", { type: "checkbox", checked: d.auto, onchange: (e: Event) => d.setAuto((e.target as HTMLInputElement).checked) }), h("span", null, "Auto-fire: your gun shoots by itself")),
    h("details.how", null, h("summary", null, "Show all the controls"), d.touch ? h("div.keysl.wide", null, CONTROLS.touch.map(([k, t]) => h("span", null, h("b", null, k), t))) : h("div.keysl.wide", null, CONTROLS.keys.map(([k, t]) => h("span", null, h("kbd", null, k), t)))),
    h("h2", null, "Sounds"), vol("music", "Music"), vol("sfx", "Effects"), vol("amb", "Ambience"),
    quit));
}

const PARTS: [keyof ZoneResult["parts"], string][] = [["kills", "Hushed put down"], ["peals", "Peals"], ["job", "Job"], ["side", "Extra work"], ["caches", "Caches"], ["tricks", "Tricks"], ["time", "Time to spare"], ["health", "Health left"], ["rules", "Zone rule"]];
export interface Feats { hurts: number; caches: boolean; why: string; still: boolean }
export function resultSheet(s: Sim, r: ZoneResult, f: Feats, go: () => void): HTMLElement {
  const ok = r.cleared, night = s.job === "endless" && !s.md, rows = PARTS.filter(([k]) => r.parts[k] > 0), total = h("b", null, "0"), step = 0.13;
  const time = `${Math.floor(r.seconds / 60)}:${String(Math.floor(r.seconds % 60)).padStart(2, "0")}`, done = ok || night, place = planOf(s.cfg.spec).name;
  const stamps: [boolean, string, string][] = [[r.bestPeal >= 50, "Full peal", "50 in one chain"], [ok && f.hurts === 0, "Untouched", "Nothing hit you"], [ok && r.stirMax < 2, "Quiet", "Stir stayed low"], [ok && f.caches, "All caches", "None left behind"], [r.kills >= 20 && r.hazardKills * 2 >= r.kills, "City's work", "Hazards did most of it"]]; const got = stamps.filter((q) => q[0]);
  const vals: { e: HTMLElement; v: number }[] = [], line = (t: string, v: number, i: number) => { const e = h("b", null, "0"); vals.push({ e, v }); return h("div.line", { style: `--i:${i}` }, h("span", null, t), e); };
  const sheet = h("div.sheet.tally", { class: done ? "" : "lost", role: "dialog", "aria-label": "Zone result" }, h("div.th1", null, thing("plan_" + planOf(s.cfg.spec).id, 64, "tram"), h("div", null, h("h1", null, ok ? (s.md ? MODES[s.md.id].won : "On the tram") : s.md ? (s.hp <= 0 ? "You went down" : MODES[s.md.id].lost) : night ? "The night took you" : s.on("lasttram") && s.hp > 0 ? "The last tram left" : "You went down"), h("p", null, !ok && s.hp <= 0 && f.why ? `${place}. Last hit: ${f.why}` : place))),
    h("div.facts", null, h("span", null, h("b", null, String(r.kills)), "down"), h("span", null, h("b", null, String(r.hazardKills)), "by the city"), h("span", null, h("b", null, String(r.bestPeal)), "best peal"), h("span", null, h("b", null, time), "time")),
    h("div.lines", null, rows.map(([k, t], i) => line(t, r.parts[k], i))), h("div.total", null, h("span", null, "Score"), total),
    got.length ? h("div.stamps", null, got.map(([, a, b], i) => h("div.stamp", { style: `--i:${i};--n:${rows.length}` }, h("b", null, a), h("span", null, b)))) : null,
    h("button.main", { onclick: go }, "Continue"));
  const el = h("div.over", null, sheet), t0 = performance.now(), end = rows.length * step + 0.55; let shut = f.still;
  const paint = () => { const t = shut ? 99 : (performance.now() - t0) / 1000; let sum = 0; vals.forEach((q, i) => { const k = Math.max(0, Math.min(1, (t - 0.25 - i * step) / 0.35)); q.e.textContent = n(q.v * k); sum += q.v * k; }); total.textContent = n(t >= end ? r.score : Math.min(sum, r.score)); if (t < end + 0.3 && (el.isConnected || t < 0.2)) requestAnimationFrame(paint); };
  if (shut) el.classList.add("skip"); el.addEventListener("pointerdown", () => { if (!shut) { shut = true; el.classList.add("skip"); paint(); } }); paint(); return el;
}
const OTHER: Record<string, string> = { fire: "Fire", cave: "The falling street", shock: "A live cable", crush: "A falling crane load", tram: "A passing tram", runaway: "A runaway", boom: "A blast you stood too near", acid: "Acid from a Blister", spit: "Spit", spores: "Spores", cold: "The cold", slam: "A ground slam" };
export const why = (k: string) => FOES[k as keyof typeof FOES]?.name ?? OTHER[k] ?? "";
