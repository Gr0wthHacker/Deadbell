import { RINGERS } from "../../core/data";
import { exportSave, importSave, power, rankFromXp, type Settings } from "../../core/meta";
import { hasTitle, TITLES, titleOf } from "../../core/events";
import type { App } from "./app";
import { bar, change, h, ic, n, screen, still } from "./dom";

export interface Ware { id: string; name: string; what: string; usd: string; kind: "outfit" | "bell" | "tram" | "hall" | "pack" | "season"; tint: string; icon: string }
/** Looks only. Nothing here changes a number in the game. */
export const WARES: Ware[] = [
  { id: "supporter", name: "Supporter pack", what: "Four outfits, a title, a gold name plate and the soundtrack. Once, for good", usd: "$4.99", kind: "pack", tint: "#d99a4e", icon: "star" },
  { id: "season1", name: "Season line", what: "30 cosmetic steps. Yours to finish at any time, even after the season", usd: "$4.99", kind: "season", tint: "#4fa394", icon: "tram" },
  { id: "mara_harbor", name: "Mara, harbor watch", what: "Oilskin coat and storm lamp", usd: "$2.99", kind: "outfit", tint: "#5b86a8", icon: "coat" },
  { id: "wren_frost", name: "Wren, first frost", what: "White wool and gray fur", usd: "$2.99", kind: "outfit", tint: "#cfd8dc", icon: "coat" },
  { id: "odell_gala", name: "Odell, closing night", what: "Tailcoat, a little singed", usd: "$3.99", kind: "outfit", tint: "#8d4a5b", icon: "coat" },
  { id: "ash_forge", name: "Ash, forge leathers", what: "Apron, gauntlets and soot", usd: "$1.99", kind: "outfit", tint: "#a8623a", icon: "coat" },
  { id: "bell_ship", name: "Ship's bell", what: "Deep tone, blue rings", usd: "$0.99", kind: "bell", tint: "#5b86a8", icon: "hand" },
  { id: "bell_glass", name: "Glass bell", what: "High tone, pale rings", usd: "$0.99", kind: "bell", tint: "#cfd8dc", icon: "hand" },
  { id: "tram_night", name: "Night mail tram", what: "Dark green with brass trim", usd: "$1.99", kind: "tram", tint: "#3f6b56", icon: "tram" },
  { id: "hall_lamps", name: "Lamplit armory", what: "A look for one guild room. Everyone in the guild sees it", usd: "$2.99", kind: "hall", tint: "#d9b64e", icon: "armory" },
];
export function mountStore(root: HTMLElement, app: App): void {
  const s = app.save, shop = app.shop;
  screen(root, app, { title: "Store", sub: "Looks only. Power is never for sale", back: "home", tab: "home" },
    !shop && h("div.panel", null, h("p", null, "Buying opens with the store release. You can look around now.")),
    h("div.rows", null, WARES.map((w) => { const own = s.cosmetics.owned.includes(w.id) || (w.kind === "outfit" && s.cosmetics.owned.includes("supporter")); return h("div", null, h("div.plate", { style: `background:${w.tint};color:#14201f` }, ic(w.icon)), h("div.grow", null, h("h3", null, w.name), h("p.small.muted", null, w.what)), own ? h("span.small.good", null, "Yours") : h("button.side", { disabled: !shop, "aria-label": `Buy ${w.name}`, onclick: async () => { const why = await shop!.buy(w.id); app.toast(why || `${w.name} is yours`); if (!why) { app.persist(); mountStore(root, app); } } }, shop?.price(w.id) ?? w.usd)); })),
    h("h2", null, "Never sold"), h("div.panel", null, h("p", null, "Weapons, gear, materials, experience, marks, extra tries, revives, or boxes with unknown contents.")));
}

export function mountSettings(root: HTMLElement, app: App): void {
  const s = app.save.settings, set = <K extends keyof Settings>(k: K, v: Settings[K]) => { s[k] = v; app.persist(); app.applySettings?.(); };
  const slide = (k: "music" | "sfx" | "buttons" | "text", name: string, min: number, max: number, step: number) => { const out = h("b.num", null, `${Math.round(s[k] * 100)}%`); return h("div", { style: "display:block" }, h("label", { for: `set-${k}`, style: "display:flex;justify-content:space-between" }, h("h3", null, name), out), h("input", { type: "range", id: `set-${k}`, min, max, step, value: s[k], oninput: (e: Event) => { const v = Number((e.target as HTMLInputElement).value); out.textContent = `${Math.round(v * 100)}%`; set(k, v); } })); };
  const flip = (k: "vibrate" | "shake" | "flashes" | "motion" | "left" | "oneThumb" | "slow" | "analytics", name: string, line: string) => { const b = h("button", { role: "switch", "aria-checked": String(s[k]), class: s[k] ? "yes" : "", onclick: () => { set(k, !s[k]); b.classList.toggle("yes", s[k]); b.setAttribute("aria-checked", String(s[k])); } }, h("div.grow", null, h("h3", null, name), h("p.small.muted", null, line)), h("span.toggle")); return b; };
  const pick = <K extends "colors" | "quality">(k: K, name: string, opts: [Settings[K], string][]) => { const row = h("div.pair", { style: "margin:8px 0 0" }, opts.map(([v, t]) => { const b = h("button.side", { "aria-pressed": String(s[k] === v), style: s[k] === v ? "border-color:var(--bronze);background:var(--raised)" : "border-color:var(--rule)", onclick: () => { set(k, v); mountSettings(root, app); } }, t); return b; })); return h("div", { style: "display:block" }, h("h3", null, name), row); };
  screen(root, app, { title: "Settings", back: "home", tab: "home" },
    h("h2", { style: "margin-top:4px" }, "Sound"), h("div.rows", null, slide("music", "Music", 0, 1, 0.05), slide("sfx", "Sounds", 0, 1, 0.05), flip("vibrate", "Vibration", "On hits and bells")),
    h("h2", null, "Controls"), h("div.rows", null, slide("buttons", "Button size", 0.8, 1.4, 0.05), flip("left", "Left-handed", "Swaps the stick and the buttons"), flip("oneThumb", "One-thumb play", "Tap the right side to throw the bell. Swipe to dash"), flip("slow", "Slower game", "80% speed. Not used in ranked runs")),
    h("h2", null, "Picture"), h("div.rows", null, slide("text", "Text size", 0.9, 1.5, 0.05), flip("shake", "Screen shake", "When things explode"), flip("flashes", "Bright flashes", "Turn off for softer explosions"), flip("motion", "Menu motion", "Turn off to keep menus still"), pick("colors", "Colors", [["standard", "Standard"], ["safe", "Color-safe"]]), pick("quality", "Detail", [["auto", "Automatic"], ["low", "Low"], ["high", "High"]])),
    h("h2", null, "Privacy"), h("div.rows", null, flip("analytics", "Share play data", "Run lengths, choices and frame rate. No name attached")));
}

export function mountProfile(root: HTMLElement, app: App): void {
  const s = app.save, r = rankFromXp(s.totalXp), name = h("input.field", { id: "pname", maxlength: 16, value: s.name, "aria-label": "Your name" }) as HTMLInputElement, box = h("textarea.field", { id: "savecode", rows: 3, "aria-label": "Save code", placeholder: "Paste a save code here", spellcheck: "false" }) as HTMLTextAreaElement;
  let sure = "";
  const load = h("button.side", { onclick: () => { const v = importSave(box.value); if (!v) return app.toast("That code is not complete"); if (sure !== box.value) { sure = box.value; load.textContent = "Tap again to replace this save"; return; } Object.assign(s, v); app.persist(); app.applySettings?.(); app.toast("Save loaded"); mountProfile(root, app); } }, "Load a code");
  const goB = h("button.main", { onclick: async () => { const here = still(root); (goB as HTMLButtonElement).disabled = true; goB.textContent = "Moving your save"; const why = await app.goOnline!(); app.toast(why || "You are online"); if (here()) mountProfile(root, app); } }, "Go online");
  const stat = (k: string, v: string) => h("div", null, h("div.k", null, k), h("div.v.num", null, v));
  screen(root, app, { title: s.name, sub: `${titleOf(s) ? `${titleOf(s)}. ` : ""}Account rank ${r.rank}, riding as ${RINGERS[s.ringer].name}`, back: "home", tab: "home" },
    h("div.panel", null, h("p.small.muted", null, `${n(r.need - r.into)} experience to rank ${r.rank + 1}. Each rank adds 0.3% damage and health`), bar(r.into / r.need, "b")),
    h("h2", null, "So far"), h("div.panel", null, h("div.facts", null, stat("Power", n(power(s, app.hall))), stat("Furthest", s.lineOpen > 30 ? `Depth ${s.deepest}` : `Line ${s.lineOpen}`), stat("Runs", n(s.stats.runs)), stat("Zones", n(s.stats.zones)), stat("Hushed dropped", n(s.stats.kills)), stat("By hazards", n(s.stats.hazard)), stat("Best peal", n(s.stats.bestPeal)), stat("Best run", n(s.stats.bestScore)))),
    h("h2", null, "Titles"), h("div.rows", null, Object.entries(TITLES).map(([id, t]) => { const own = hasTitle(s, id), on = own && s.cosmetics.title === id; return own ? h("button", { class: on ? "on" : "", "aria-pressed": on, onclick: () => void change(root, app, on ? "Title taken off" : `You are now ${t.name}`, () => mountProfile(root, app), "title", on ? "" : id) }, h("div.grow", null, h("h3", null, t.name), h("p.small.muted", null, t.how)), on ? ic("check", 22, "Shown") : h("span.small.muted", null, "Show")) : h("div", null, h("div.grow", null, h("h3.muted", null, t.name), h("p.small.muted", null, t.how)), ic("lock", 18, "Not earned yet")); })),
    h("h2", null, "Name"), h("div.pair", null, name, h("button.side.fix", { onclick: async () => { const why = await app.provider.setName(s, name.value); app.toast(why || "Name changed"); if (!why) { app.persist(); mountProfile(root, app); } } }, "Change")),
    !app.provider.online && app.goOnline && [h("h2", null, "Play online"), h("div.panel", null, h("p", null, "Boards and guilds with other players. This save moves to an online record, once."), h("p.small.muted", { style: "margin:8px 0 12px" }, "The server checks that your runs could have earned what you have. Gear, materials, levels and the depot move over. Titles, board scores and practice guilds stay behind. A copy of this save is kept here."), goB)],
    app.provider.online ? [h("h2", null, "Online record"), h("p.note", { style: "margin-top:0" }, "Your save is kept on the server. A code can't replace it.")] : [h("h2", null, "Move your save"), h("p.note", { style: "margin:0 16px 10px" }, "Copy this code to another device and load it there. Keep it to yourself."), h("div", { style: "margin:0 16px 10px" }, box),
    h("div.pair", null, h("button.side", { onclick: async () => { const c = exportSave(s); box.value = c; try { await navigator.clipboard.writeText(c); app.toast("Copied"); } catch { box.select(); app.toast("Select the code and copy it"); } } }, "Make a code"), load)]);
}
