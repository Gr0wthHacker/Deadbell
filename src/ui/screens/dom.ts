import type { Change, ChangeArg } from "../../core/boards";
import type { ZoneSpec } from "../../core/gen/zone";
import { canDo } from "../../core/guild";
import { FIRST, LAYOUT, MOODS, type Layout, type Mood } from "../../core/levels";
import { explain } from "../explain";
import { icon } from "../icons";
import { hasPic, pic } from "../pics";
import { closeTip, mark, useTips } from "../tips";
import type { App, ScreenId } from "./app";

type Kid = Node | string | number | null | undefined | false | Kid[];
type Attrs = Record<string, unknown>;
/** h("button.main", { onclick }, "Ride") */
export function h<K extends string>(tag: K, attrs?: Attrs | null, ...kids: Kid[]): HTMLElement {
  const [name, ...cls] = tag.split("."), e = document.createElement(name || "div");
  if (cls.length) e.className = cls.join(" ");
  if (name === "button") (e as HTMLButtonElement).type = "button";
  for (const [k, v] of Object.entries(attrs ?? {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v as EventListener);
    else if (k === "class") e.className = `${e.className} ${v}`.trim();
    else if (k === "value") (e as HTMLInputElement).value = String(v);
    else e.setAttribute(k, v === true ? "" : String(v));
  }
  const add = (x: Kid) => { if (Array.isArray(x)) x.forEach(add); else if (x || x === 0) e.append(x instanceof Node ? x : String(x)); };
  kids.forEach(add);
  return e;
}
export function ic(name: string, size = 24, label = ""): HTMLElement {
  const t = document.createElement("span"); t.style.display = "inline-flex"; t.style.flexShrink = "0"; t.innerHTML = icon(name, size, label);
  return t;
}
export const n = (x: number) => Math.round(x).toLocaleString("en-US");
/** "is", or "are" for boots, shoes and soles. */
export const are = (name: string) => (/(boots|shoes|soles)$/i.test(name) ? "are" : "is");
/** A long word may break where a tile is narrower than it is. */
export const soft = (name: string) => name.replace("extinguisher", "extin\u00ADguisher");
/** The same number where there is little room: 128K, 9.9M. */
export const nShort = (v: number) => (v >= 1e6 ? `${(Math.floor(v / 1e5) / 10).toFixed(1)}M` : v >= 1e5 ? `${Math.floor(v / 1e3)}K` : n(v));
export function bar(share: number, kind = "", label = ""): HTMLElement {
  return h("div.bar", { class: kind, role: "img", "aria-label": label || `${Math.round(share * 100)}%` }, h("i", { style: `width:${Math.max(0, Math.min(100, share * 100)).toFixed(1)}%` }));
}
export function ticks(have: number, of: number): HTMLElement { return h("div.ticks", { role: "img", "aria-label": `${have} of ${of}` }, Array.from({ length: of }, (_, i) => h("i", { class: i < have ? "y" : "" }))); }

const TABS: [ScreenId, string, string][] = [["home", "Ride", "ride"], ["gear", "Gear", "gear"], ["depot", "Depot", "depot"], ["guild", "Guild", "guild"], ["boards", "Boards", "boards"]];
/** A screen: heading, content and the bottom navigation. */
export function screen(root: HTMLElement, app: App, o: { title?: string; sub?: string; back?: ScreenId; tab?: ScreenId; purse?: boolean; extra?: Kid; lead?: Kid; line?: string; cls?: string; /** a tab to point at */ point?: ScreenId; /** explains what the screen is about, from its heading */ why?: string }, ...kids: Kid[]): HTMLElement {
  useTips(app); const s = app.save;
  const shut = s.lineOpen < 3;
  const el = h("div.scr", { class: `${o.cls ?? ""}${app.stage && /\bsee\b/.test(o.cls ?? "") ? " over3d" : ""}` },
    o.title && h("header.top", null, o.back && h("button.iconbtn", { onclick: () => app.go(o.back!), "aria-label": "Back" }, ic("back", 22)), o.lead, h("div.grow", null, h("h1", null, o.title), o.sub && h("p.sub", null, o.sub), o.line && h("p.sub", null, o.line)), o.why && mark(o.why), o.extra),
    o.purse && purse(app), kids,
    o.tab && h("nav.nav", { "aria-label": "Main" }, TABS.filter(([id]) => !(id === "guild" && shut) && !(id === "boards" && s.lineOpen < 2)).map(([id, name, i]) => h("button", { class: o.tab === id ? "sel" : o.point === id ? "point" : "", "aria-current": o.tab === id ? "page" : undefined, onclick: () => app.go(id) }, h("span.tabpic", null, art("tab_" + i, 46, i)), h("span.tabname", null, name), (app.badge?.(id) || (id === "guild" && guildNews(app))) && h("span.dot", { "aria-label": "Something new" })))));
  root.replaceChildren(el);
  return el;
}
/** Someone is waiting for an answer, or a prize is waiting. */
export function guildNews(app: App): boolean { const g = app.guild, m = g?.members.find((x) => x.id === app.save.id); return !!g && (!!g.owed?.[app.save.id] || (g.requests.length > 0 && canDo(m, "invite"))); }
/** The four materials: the picture, and where the save keeps it. What each one is called and does comes from explain.ts. */
const STUFF: [string, "scrap" | "bronze" | "meds" | "cores"][] = [["scrap", "scrap"], ["bronze", "bronze"], ["meds", "meds"], ["core", "cores"]];
const called = (k: string) => explain(`mat:${k}`)!.name.toLowerCase();
/** What you own, as a strip of pictures and numbers. A tap says what each one is. */
export function purse(app: App): HTMLElement {
  return h("button.purse", { "aria-label": `Materials: ${STUFF.map(([, k]) => `${n(app.save[k])} ${called(k)}`).join(", ")}. What are these?`, onclick: (e: Event) => whatis(app, e), oncontextmenu: (e: Event) => { e.preventDefault(); whatis(app, e); } }, STUFF.map(([i, k]) => { const v = app.save[k]; return h("div", null, art(i, 34, i), h("b", null, nShort(v))); }));
}
/** A small plate over the screen that names the materials. It goes with a tap anywhere, with Close, Back or Escape. */
export function whatis(app: App, e: Event): void {
  const from = e.currentTarget as HTMLElement, scr = from.closest(".scr"); if (!scr || scr.querySelector(".whatis")) return; closeTip();
  const shut = () => { el.remove(); from.focus?.({ preventScroll: true }); }, x = h("button.iconbtn", { "aria-label": "Close", onclick: shut }, ic("close", 22));
  const el = h("div.whatis", { role: "dialog", "aria-modal": "true", "aria-label": "Materials", onclick: shut }, h("div.panel.fr-screws", null, h("div.whattop", null, h("h2", null, "Materials"), x),
    [...STUFF, ["marks", "marks"] as const].map(([i, k]) => { const w = explain(`mat:${k}`, app)!; return h("div.whatrow", null, art(i, 54, i), h("div.grow", null, h("h3", null, w.name, h("span", null, n(app.save[k]))), h("p", null, w.text), h("p.small.muted", null, `From: ${w.rows.find((r) => r[0] === "From")![1].replace(/^[A-Z]/, (c) => c.toLowerCase())}`))); })));
  scr.append(el); x.focus?.({ preventScroll: true });
}
/** Which street a stop is. One from before there were several counts as the first of its place. */
export const planOf = (z: Pick<ZoneSpec, "biome" | "layout">): Layout => LAYOUT[z.layout ?? ""] ?? LAYOUT[FIRST[z.biome]];
/** The character of a stop, or null when it is a plain street. */
export const moodOf = (z: Pick<ZoneSpec, "mood">): Mood | null => (z.mood && z.mood !== "plain" ? MOODS[z.mood] ?? null : null);
/** A picture of a thing. While the picture is missing, the line icon stands in for it. */
export function art(name: string, size: number, glyph = name, alt = ""): HTMLElement {
  if (!hasPic(name) && !/^(plan_[a-z]+|job_(hold|lamps|cart|pit|quiet))$/.test(name)) return ic(glyph, Math.round(size * 0.6), alt);
  const p = pic(name, size, alt); p.onerror = () => p.replaceWith(ic(glyph, Math.round(size * 0.6), alt)); return p;
}
/** What something costs, as pictures with what you have over what it takes. Red when short. */
export function costs(app: App, c: { scrap?: number; bronze?: number; meds?: number; cores?: number }): HTMLElement {
  return h("div.costs", null, STUFF.filter(([, k]) => c[k]).map(([i, k]) => { const w = called(k), take = c[k]!, have = app.save[k]; return h("span", { class: have < take ? "short" : "", role: "img", "aria-label": `${n(take)} ${w}, you have ${n(have)}` }, art(i, 30, i), have < take ? h("b", null, h("em", null, `${n(have)}/`), n(take)) : h("b", null, n(take))); }));
}
/** True when menus may move: the setting is on, the phone does not ask for less motion, and there are frames to draw. */
export function lively(app: App): boolean { return app.save.settings.motion && typeof requestAnimationFrame === "function" && !(typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches); }
/** Counts a number up or down in place. Without motion it is simply set. */
export function count(app: App, el: HTMLElement, from: number, to: number, ms = 550): void {
  el.textContent = n(to); if (from === to || !lively(app)) return;
  const t0 = performance.now(), go = (t: number) => { const k = Math.min(1, Math.max(0, (t - t0) / ms)), e = 1 - (1 - k) ** 3; el.textContent = n(from + (to - from) * e); if (k < 1 && el.isConnected) requestAnimationFrame(go); };
  el.textContent = n(from); requestAnimationFrame(go); el.classList.add(to > from ? "rose" : "fell");
}
/** Plays a short CSS movement on an element again. */
export function kick(app: App, el: Element | null, cls: string): void { if (!el || !lively(app)) return; el.classList.remove(cls); void (el as HTMLElement).offsetWidth; el.classList.add(cls); }
/** Plays one of the game's sounds, where main.ts lets menus do so. */
export function ring(app: App, name: string): void { app.sound?.(name); }
/** A short bright beat for something earned: at jumps, sparks fly off it, a sound plays, and words may pass over the screen. Nothing at all when motion is off, so what happened is also said elsewhere. */
export function beat(app: App, at: Element | null, sound = "upgrade", words = ""): void {
  if (!lively(app)) return; ring(app, sound); if (!at) return; kick(app, at, "ghit");
  const b = h("span.gburst.gbeat", { "aria-hidden": "true" }, Array.from({ length: 10 }, (_, i) => h("i", { style: `--a:${i * 36 + 9}deg` }))); at.append(b); setTimeout(() => b.remove(), 700);
  const scr = at.closest(".scr"); if (!words || !scr) return; const w = h("p.beat", { role: "status" }, words); scr.append(w); setTimeout(() => w.remove(), 1900);
}
/** Follows a finger on an element: every move, and how far it went in all. */
export function drag(el: HTMLElement, move: (dx: number) => void, end?: (total: number) => void): HTMLElement {
  let x = 0, start = 0, on = false;
  el.addEventListener("pointerdown", (e) => { on = true; x = start = e.clientX; });
  el.addEventListener("pointermove", (e) => { if (!on) return; move(e.clientX - x); x = e.clientX; });
  const stop = (e: PointerEvent) => { if (!on) return; on = false; end?.(e.clientX - start); };
  el.addEventListener("pointerup", stop); el.addEventListener("pointerleave", stop); el.addEventListener("pointercancel", () => { on = false; });
  return el;
}
export function until(ms: number): string { const m = Math.max(1, Math.floor(ms / 6e4)), hr = Math.floor(m / 60), d = Math.floor(hr / 24); return d > 1 ? `${d} days` : hr > 0 ? `${hr} h ${m % 60} min` : `${m} min`; }
/** True while root still shows what it shows now, so a slow answer never pulls someone back to a screen they left. */
export function still(root: HTMLElement): () => boolean { const at = root.firstChild; return () => root.firstChild === at; }
let busy = false;
/** Makes one gear, depot or looks change through the provider, says how it went (an empty good says nothing) and draws the screen again. */
export async function change(root: HTMLElement, app: App, good: string, redo: () => void, name: Change, ...args: ChangeArg[]): Promise<boolean> {
  if (busy) return false;
  busy = true; const here = still(root); let why = "";
  try { why = await app.provider.change(app.save, app.hall, name, ...args); } catch (e) { why = (e as Error).message; } finally { busy = false; }
  if (why || good) app.toast(why || good); if (!why) app.persist(); if (here()) redo();
  return !why;
}
/** A message with one way forward, for when something could not load. */
export function trouble(why: string, again: () => void): HTMLElement { return h("div", { style: "display:block" }, h("p", null, why), h("button.side", { style: "margin-top:10px", onclick: again }, "Try again")); }
/** Asks before something that can't be undone. */
export function sure(text: string, yes: string, go: () => void, no: () => void): HTMLElement { return h("div.sure", { role: "alertdialog", "aria-label": text }, h("p", null, text), h("div.acts", null, h("button.side.danger", { onclick: go }, yes), h("button.side", { onclick: no }, "Cancel"))); }
