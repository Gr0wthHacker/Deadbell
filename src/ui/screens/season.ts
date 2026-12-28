/** The season line: thirty stops on a tram line, with a paid row on one side and a free row on the other. It never closes. A look opens over the 3D set, and Back returns to its stop. */
import { dueSteps, FREE, LOOK, owns, SEASON_ID, SEASON_NAME, seasonOf, STEP, stepAt, stepLook, STEPS, type Look, type Row } from "../../core/looks";
import { RINGERS } from "../../core/data";
import { mark } from "../tips";
import type { App, ScreenId } from "./app";
import { bar, beat, change, h, ic, screen, still } from "./dom";
import { cameFrom, keepPlace, lookArt, notice, show, till, wearButton, windowOf, type Came } from "./store";

export interface SeasonArg extends Came { /** opens the line at this step */ step?: number; /** opens a look over the line */ look?: { row: Row; n: number } }
export const HOW = "10 points for a cleared stop, 20 more for a finished line, 5 for any ride";
/** "40 of 60 to step 7", or that the whole line is done. */
export function progress(p: number): string { const at = stepAt(p); return at >= STEPS ? "You have reached every step" : `${p - at * STEP} of ${STEP} to step ${at + 1}`; }
const KIND: Record<Look["kind"], string> = { outfit: "Outfit", gun: "Gun finish", bell: "Bell", tram: "Tram paint", trail: "Trail", plate: "Name plate", decor: "Hall", title: "Title", pack: "", season: "" };
export const kindOf = (l: Look) => (l.dye ? "Dyed coat" : l.kind === "outfit" ? `Outfit for ${RINGERS[l.ringer!].name}` : KIND[l.kind]);
const mine = (app: App, row: Row, n: number) => seasonOf(app.save)[row].includes(n);

export function mountSeason(root: HTMLElement, app: App, arg?: unknown): void {
  const a = (arg && typeof arg === "object" ? arg : {}) as SeasonArg; if (a.from) cameFrom.season = a.from;
  if (a.look) peek(root, app, a.look.row, a.look.n); else line(root, app, a.step ?? Math.max(1, Math.min(STEPS, dueSteps(app.save)[0]?.n ?? stepAt(seasonOf(app.save).p) + 1)));
}
/** Collects steps one after another, and stops at the first refusal. */
async function collect(root: HTMLElement, app: App, list: { row: Row; n: number }[], redo: () => void): Promise<void> {
  const here = still(root); let got = 0; for (const x of list) { if (!(await change(root, app, "", () => {}, "step", x.row, x.n))) break; got++; }
  if (!got) return void (here() && redo()); app.toast(got === 1 ? `${LOOK[stepLook(list[0].row, list[0].n)].name} is in your wardrobe` : `${got} looks are in your wardrobe`); app.sound?.("buy"); if (here()) { redo(); beat(app, root.querySelector(`[data-step="${list[0].row}${list[0].n}"]`), "upgrade"); }
}
/** at: the step to scroll to. Left out, the list stays where it was. */
function line(root: HTMLElement, app: App, at?: number): void {
  const s = app.save, q = seasonOf(s), have = owns(s, SEASON_ID), now = stepAt(q.p), due = dueSteps(s), redo = () => keepPlace(root, ".sl-list", () => line(root, app));
  const stop = (row: Row, n: number): HTMLElement => {
    const id = stepLook(row, n); if (!id) return h("span.sl-gap"); const l = LOOK[id], got = mine(app, row, n), ready = due.some((d) => d.row === row && d.n === n);
    return h("div.sl-tick", { "data-step": `${row}${n}`, class: `${row === "free" ? "free" : "withline"} ${row === "free" ? (got ? "fr-ticket-used" : ready ? "fr-ticket-gold" : "fr-ticket") : got ? "fr-plate" : ready ? "fr-ticket-gold" : have ? "fr-lit" : "fr-dark"} ${got ? "got" : ready ? "due" : ""}` },
      h("button.sl-look", { "aria-label": `Step ${n}, ${row === "free" ? "free" : "season line"}: ${l.name}, ${kindOf(l)}${got ? ", yours" : ready ? ", ready to collect" : ""}`, onclick: () => peek(root, app, row, n) }, lookArt(l, s.name), h("b", null, l.name), h("span", null, got ? h("i.sl-got", null, ic("check", 16), "Yours") : kindOf(l))),
      ready && h("button.side.sl-take", { "aria-label": `Collect ${l.name}`, onclick: () => void collect(root, app, [{ row, n }], redo) }, "Collect"));
  };
  const share = (n: number) => (n <= now ? 1 : n === now + 1 ? (q.p - now * STEP) / STEP : 0);
  screen(root, app, { title: SEASON_NAME, sub: "This line never closes", back: cameFrom.season ?? "store", tab: "home", cls: `sl s-season${root.querySelector(".s-season") ? " again" : ""}`, extra: h("button.iconbtn", { "aria-label": "Wardrobe", onclick: () => app.go("wardrobe", { from: "season" }) }, ic("coat", 24)) },
    h("section.sl-head", { "aria-label": "Your points" }, h("div.sl-now", null, h("b.sl-big", null, now), h("div.grow", null, h("h2.withq", null, progress(q.p), mark("word:season")), bar(now >= STEPS ? 1 : (q.p - now * STEP) / STEP, "b", progress(q.p)))), h("div.sl-how", null, h("p.small", null, `${HOW}.`), due.length > 1 && h("button.main.sl-all", { "aria-label": `Collect all ${due.length}`, onclick: () => void collect(root, app, due, redo) }, "Collect all"))),
    h("div.sl-cols", null, h("b", null, have ? "Season line, yours" : "Season line"), h("span"), h("b.free", null, "Free for everyone")),
    h("div.sl-list", null,
      !have && h("section.fr-ticket.mk-counter.sl-buy", { "aria-label": "The season line" }, h("div.grow", null, h("h3", null, "The left side comes with the season line"), h("p", null, "Steps you have reached open at once. The right side is free either way.")), till(root, app, LOOK[SEASON_ID], redo)),
      !have && notice(app),
      h("ol.sl-line", null, Array.from({ length: STEPS }, (_, i) => { const n = i + 1; return h("li.sl-row", { class: `${n <= now ? "past" : n === now + 1 ? "next" : ""} ${FREE[n] ? "both" : ""}`, "data-n": n }, stop("paid", n), h("div.sl-rail", null, h("i", { style: `height:${Math.round(share(n) * 100)}%`, "aria-hidden": "true" }), h("b", null, n)), stop("free", n)); })),
      h("p.note", null, "The last stop. Everything here stays yours")));
  if (at) { const list = root.querySelector<HTMLElement>(".sl-list")!, el = list.querySelector<HTMLElement>(`[data-n="${at}"]`); if (el && at > 1) list.scrollTop = Math.max(0, el.offsetTop - list.offsetTop - 40); }
}
/** One look from the line, big, with its neighbors on the same side one press away. */
function peek(root: HTMLElement, app: App, row: Row, n: number): void {
  const s = app.save, l = LOOK[stepLook(row, n)]; if (!l) return line(root, app, n);
  const redo = () => peek(root, app, row, n), have = owns(s, SEASON_ID), got = mine(app, row, n) || owns(s, l.id), at = stepAt(seasonOf(s).p), steps = Array.from({ length: STEPS }, (_, i) => i + 1).filter((x) => stepLook(row, x)), k = steps.indexOf(n), to = (d: number) => peek(root, app, row, steps[(k + d + steps.length) % steps.length]), close = () => line(root, app, n);
  const act = got ? wearButton(root, app, l, redo) : (row === "free" || have) && at >= n ? h("button.main", { onclick: () => void collect(root, app, [{ row, n }], redo) }, "Collect") : null, ahead = n * STEP - seasonOf(s).p;
  const say = got ? "" : row === "paid" && !have ? "Comes with the season line" : at < n ? `${ahead} points away` : "";
  screen(root, app, { title: `Step ${n}`, sub: row === "free" ? "Free for everyone" : "Season line", tab: "home", cls: `see mk s-peek${root.querySelector(".s-peek") ? " again" : ""}`, lead: h("button.iconbtn", { "aria-label": "Close", onclick: close }, ic("back", 22)) },
    windowOf(app, l, h("button.iconbtn.mk-prev", { "aria-label": "Look before", onclick: () => to(-1) }, ic("back", 22)), h("button.iconbtn.mk-next", { "aria-label": "Look after", onclick: () => to(1) }, ic("next", 22))),
    h("section.mk-counter", { class: row === "free" ? "fr-ticket" : "fr-plate fr-screws", "aria-live": "polite", "aria-label": l.name }, h("div.grow", null, h("p.small.muted", null, kindOf(l)), h("h2.withq", null, l.name, mark(l.kind === "title" ? l.id : `look:${l.id}`)), h("p", null, l.kind === "title" ? "Shown under your name" : l.line), say && h("p.small.muted", null, say)), act));
  show(root, app, l);
}
/** The season line in Contests: how far you are, and what comes next in both rows. */
export function seasonCard(app: App, from: ScreenId): HTMLElement | null {
  const s = app.save; if (!s.stats.runs) return null; const q = seasonOf(s), at = stepAt(q.p), next = (row: Row) => Array.from({ length: STEPS }, (_, i) => i + 1).filter((n) => stepLook(row, n) && !q[row].includes(n) && (row === "free" || n > at || owns(s, SEASON_ID))).slice(0, 3);
  const row = (r: Row, name: string) => { const l = next(r); return l.length > 0 && h("div.sl-peekrow", { class: r === "free" ? "free" : "withline" }, h("b", null, name), h("div", null, l.map((n) => h("span", null, lookArt(LOOK[stepLook(r, n)], s.name), h("small", null, `Step ${n}`))))); };
  return h("section.sl-card.fr-plate", { "aria-label": `Season line, ${SEASON_NAME}` }, h("div.sl-now", null, h("b.sl-big", null, at), h("div.grow", null, h("h2.withq", null, SEASON_NAME, mark("word:season")), bar(at >= STEPS ? 1 : (q.p - at * STEP) / STEP, "b", progress(q.p)), h("p.small", null, `${progress(q.p)}. It never closes`))),
    row("free", "Free for everyone"), row("paid", "Season line"), h("button.side", { onclick: () => app.go("season", { from }) }, "See the line"));
}
