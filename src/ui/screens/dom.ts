import type { Change, ChangeArg } from "../../core/boards";
import { canDo } from "../../core/guild";
import { icon } from "../icons";
import { pic } from "../pics";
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
  const t = document.createElement("span"); t.style.display = "inline-flex"; t.innerHTML = icon(name, size, label);
  return t;
}
export const n = (x: number) => Math.round(x).toLocaleString("en-US");
export function bar(share: number, kind = "", label = ""): HTMLElement {
  return h("div.bar", { class: kind, role: "img", "aria-label": label || `${Math.round(share * 100)}%` }, h("i", { style: `width:${Math.max(0, Math.min(100, share * 100)).toFixed(1)}%` }));
}
export function ticks(have: number, of: number): HTMLElement { return h("div.ticks", { role: "img", "aria-label": `${have} of ${of}` }, Array.from({ length: of }, (_, i) => h("i", { class: i < have ? "y" : "" }))); }

const TABS: [ScreenId, string, string][] = [["home", "Ride", "ride"], ["gear", "Gear", "gear"], ["depot", "Depot", "depot"], ["guild", "Guild", "guild"], ["boards", "Boards", "boards"]];
/** A screen: heading, content and the bottom navigation. */
export function screen(root: HTMLElement, app: App, o: { title?: string; sub?: string; back?: ScreenId; tab?: ScreenId; purse?: boolean; extra?: Kid; lead?: Kid; line?: string; cls?: string }, ...kids: Kid[]): HTMLElement {
  const s = app.save;
  const shut = s.lineOpen < 3;
  const el = h("div.scr", { class: o.cls },
    o.title && h("header.top", null, o.back && h("button.iconbtn", { onclick: () => app.go(o.back!), "aria-label": "Back" }, ic("back", 22)), o.lead, h("div.grow", null, h("h1", null, o.title), o.sub && h("p.sub", null, o.sub), o.line && h("p.sub", null, o.line)), o.extra),
    o.purse && purse(app), kids,
    o.tab && h("nav.nav", { "aria-label": "Main" }, TABS.filter(([id]) => !(id === "guild" && shut)).map(([id, name, i]) => h("button", { class: o.tab === id ? "sel" : "", "aria-current": o.tab === id ? "page" : undefined, onclick: () => app.go(id) }, pic("tab_" + i, 46), name, (app.badge?.(id) || (id === "guild" && guildNews(app))) && h("span.dot", { "aria-label": "Something new" })))));
  root.replaceChildren(el);
  return el;
}
/** Someone is waiting for an answer, or a prize is waiting. */
export function guildNews(app: App): boolean { const g = app.guild, m = g?.members.find((x) => x.id === app.save.id); return !!g && (!!g.owed?.[app.save.id] || (g.requests.length > 0 && canDo(m, "invite"))); }
export function purse(app: App): HTMLElement {
  const s = app.save;
  return h("div.purse", { "aria-label": "Materials" }, [["scrap", s.scrap, "scrap"], ["bronze", s.bronze, "bronze"], ["meds", s.meds, "medicine"], ["core", s.cores, "cores"]].map(([i, v, w]) => h("div", null, ic(i as string, 20), h("div", null, h("b", null, n(v as number)), h("span.w", null, w as string)))));
}
export function until(ms: number): string { const m = Math.max(1, Math.floor(ms / 6e4)), hr = Math.floor(m / 60), d = Math.floor(hr / 24); return d > 1 ? `${d} days` : hr > 0 ? `${hr} h ${m % 60} min` : `${m} min`; }
/** True while root still shows what it shows now, so a slow answer never pulls someone back to a screen they left. */
export function still(root: HTMLElement): () => boolean { const at = root.firstChild; return () => root.firstChild === at; }
let busy = false;
/** Makes one gear, depot or looks change through the provider, says how it went and draws the screen again. */
export async function change(root: HTMLElement, app: App, good: string, redo: () => void, name: Change, ...args: ChangeArg[]): Promise<void> {
  if (busy) return;
  busy = true; const here = still(root); let why = "";
  try { why = await app.provider.change(app.save, app.hall, name, ...args); } catch (e) { why = (e as Error).message; } finally { busy = false; }
  app.toast(why || good); if (!why) app.persist(); if (here()) redo();
}
/** A message with one way forward, for when something could not load. */
export function trouble(why: string, again: () => void): HTMLElement { return h("div", { style: "display:block" }, h("p", null, why), h("button.side", { style: "margin-top:10px", onclick: again }, "Try again")); }
/** Asks before something that can't be undone. */
export function sure(text: string, yes: string, go: () => void, no: () => void): HTMLElement { return h("div.sure", { role: "alertdialog", "aria-label": text }, h("p", null, text), h("div.acts", null, h("button.side.danger", { onclick: go }, yes), h("button.side", { onclick: no }, "Cancel"))); }
