import { RINGERS } from "../../core/data";
import { exportSave, importSave, power, rankFromXp, type Settings } from "../../core/meta";
import { hasTitle, TITLES, titleOf } from "../../core/events";
import { stampsDue, stampsHeld } from "../../core/book";
import { plateOf } from "../../core/landmarks";
import { CONTROLS, PAD_NAME, type Pad } from "../controls";
import { WHY_KEYS } from "../explain";
import { mark } from "../tips";
import type { App } from "./app";
import { art, bar, change, h, ic, n, screen, still } from "./dom";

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
/** Which picture stands for each thing in the store. */
const LOOK: Record<string, string> = { supporter: "ringer_odell", season1: "tab_ride", mara_harbor: "ringer_mara_harbor", wren_frost: "ringer_wren_frost", odell_gala: "ringer_odell_gala", ash_forge: "ringer_ash_forge", bell_ship: "bell_ship", bell_glass: "bell_glass", tram_night: "tram_night", hall_lamps: "room_armory" };
export function mountStore(root: HTMLElement, app: App): void {
  const s = app.save, shop = app.shop;
  const card = (w: Ware) => {
    const own = s.cosmetics.owned.includes(w.id) || (w.kind === "outfit" && s.cosmetics.owned.includes("supporter")), big = w.kind === "pack" || w.kind === "season", cost = shop?.price(w.id) ?? w.usd;
    const buy = async () => { const here = still(root), why = await shop!.buy(w.id); app.toast(why || `${w.name} is yours`); if (!why) { app.persist(); if (here()) mountStore(root, app); } };
    return h("div.ware", { class: big ? "fr-ticket-gold wbig" : "fr-ticket" }, h("div.shelf", { style: `background-color:${w.tint}` }, big && w.kind === "pack" ? ["mara_harbor", "wren_frost", "odell_gala", "ash_forge"].map((r) => art(`ringer_${r}`, 92, "person")) : art(LOOK[w.id], big ? 104 : 112, w.icon)), h("div.wtext", null, h("h3", null, w.name), h("p.small.muted", null, w.what)),
      own && w.kind === "outfit" ? h("button.side", { onclick: async () => { const r = w.id.split("_")[0] as "mara", on = s.cosmetics.outfit[r] === w.id, why = await app.provider.change(s, app.hall, "look", w.id, on ? 0 : 1); app.toast(why || (on ? "Back to the usual coat next time you open the game" : "You wear it the next time you open the game")); if (!why) { app.persist(); mountStore(root, app); } } }, s.cosmetics.outfit[w.id.split("_")[0] as "mara"] === w.id ? "Take off" : "Wear") : own ? h("p.owned", null, ic("check", 20), "Yours") : h("button.side", { disabled: !shop, "aria-label": shop ? `Buy ${w.name} for ${cost}` : `${w.name}, ${cost}, not on sale yet`, onclick: () => void buy() }, cost));
  };
  screen(root, app, { title: "Store", sub: "Looks only, never Power", back: "home", tab: "home", cls: "storescr" },
    !shop && h("div.panel.fr-dark.opens", null, ic("lock", 28), h("div.grow", null, h("h3", null, "Opens with the store version"), h("p.small.muted", null, "Nothing can be bought yet."))),
    h("div.wares", null, WARES.map(card)),
    h("div.panel.fr-screws.never", null, h("h2", null, "Never sold"), h("div.nevers", null, ([["power", "Power"], ["nailer", "Gear"], ["scrap", "Materials"], ["xp", "Experience"], ["marks", "Marks"], ["chest", "Mystery boxes"]] as const).map(([p, t]) => h("div", null, h("span.gshut", null, art(p, 44, p === "power" ? "damage" : p === "xp" ? "up" : p === "chest" ? "vault" : p)), h("span", null, t)))), h("p.small.muted", null, "No extra tries and no paid revives either.")));
}

let pad: Pad | "" = "";
export function mountSettings(root: HTMLElement, app: App): void {
  const s = app.save.settings, set = <K extends keyof Settings>(k: K, v: Settings[K]) => { s[k] = v; app.persist(); app.applySettings?.(); };
  const slide = (k: "music" | "sfx" | "buttons" | "text", name: string, min: number, max: number, step: number) => { const out = h("b.num", null, `${Math.round(s[k] * 100)}%`), fill = (e: HTMLElement, v: number) => e.style.setProperty("--f", `${Math.round(((v - min) / (max - min)) * 100)}%`), i = h("input", { type: "range", id: `set-${k}`, min, max, step, value: s[k], oninput: (e: Event) => { const v = Number((e.target as HTMLInputElement).value); out.textContent = `${Math.round(v * 100)}%`; fill(i, v); set(k, v); } }); fill(i, s[k]); return h("div.slider", null, h("label", { for: `set-${k}` }, h("h3", null, name), out), i); };
  const flip = (k: "vibrate" | "shake" | "flashes" | "motion" | "left" | "oneThumb" | "slow" | "analytics" | "autoTouch" | "autoKeys", name: string, line: string) => { const b = h("button", { role: "switch", "aria-checked": String(s[k]), class: s[k] ? "yes" : "", onclick: () => { set(k, !s[k]); b.classList.toggle("yes", s[k]); b.setAttribute("aria-checked", String(s[k])); } }, h("div.grow", null, h("h3", null, name), h("p.small.muted", null, line)), h("span.toggle")); return b; };
  const pick = <K extends "colors" | "quality">(k: K, name: string, opts: [Settings[K], string][]) => { const bs = opts.map(([v, t]) => { const b = h("button", { "aria-pressed": String(s[k] === v), class: s[k] === v ? "sel" : "", onclick: () => { set(k, v); bs.forEach((x) => { x.classList.toggle("sel", x === b); x.setAttribute("aria-pressed", String(x === b)); }); } }, t); return b; }); return h("div.choice", null, h("h3", null, name), h("div.seg", null, bs)); };
  const group = (i: string, name: string, ...kids: HTMLElement[]) => h("section.panel.group", null, h("h2", null, ic(i, 26), name), h("div.lines", null, kids));
  const go = (pic: string, glyph: string, name: string, line: string, f: () => void, more: Record<string, unknown> = {}) => h("button", { ...more, onclick: f }, art(pic, 42, glyph), h("div.grow", null, h("h3", null, name), h("p.small.muted", null, line)), ic("next", 20));
  const list = h("div.ctl", { hidden: true }), paint = () => list.replaceChildren(h("div.seg", { role: "group", "aria-label": "Controls for" }, (Object.keys(CONTROLS) as Pad[]).map((k) => h("button", { "aria-pressed": String(k === pad), class: k === pad ? "sel" : "", onclick: () => { pad = k; paint(); } }, PAD_NAME[k]))), h("dl", null, CONTROLS[pad as Pad].map(([k, t]) => h("div", null, h("dt", null, k), h("dd", null, t))))), phone = typeof matchMedia !== "function" || matchMedia("(pointer: coarse)").matches; pad ||= phone ? "touch" : "keys"; paint();
  const controls = go("nailer", "hold", "Controls", "Touch, keyboard and mouse, gamepad", () => { list.hidden = !list.hidden; controls.setAttribute("aria-expanded", String(!list.hidden)); }, { "aria-expanded": "false", class: "opener" });
  /** main.ts keeps the list of things a zone has pointed out, so it clears that part. Without it the first-ride lessons alone come back. */
  const again = () => { app.save.tutorial = 0; app.relearn?.(); app.persist(); app.toast("The lessons show again on your next ride"); };
  screen(root, app, { title: "Settings", back: "home", tab: "home", cls: "setscr roomy" }, h("div.cols", null, h("div.col", null,
    group("star", "Help", go("chest", "star", "How it works", "What everything is and does, with a search", () => app.go("guide")), controls, list, go("mode_single", "replay", "Show the lessons again", "The short hints from your first ride", again)),
    group("loud", "Sound", slide("music", "Music", 0, 1, 0.05), slide("sfx", "Sounds", 0, 1, 0.05), flip("vibrate", "Vibration", "On hits and bells")),
    group("lock", "Privacy", flip("analytics", "Share play data", "Run lengths, choices and frame rate. No name attached"))), h("div.col", null,
    group("hold", "Controls", slide("buttons", "Button size", 0.8, 1.4, 0.05), flip("autoTouch", "Auto-fire on a touch screen", "Shoot whoever comes close. Off, you shoot only while you hold the gun"), flip("autoKeys", "Auto-fire with a mouse or gamepad", "The same with a mouse, keys or a gamepad"), flip("left", "Left-handed", "Swaps the stick and the buttons"), flip("oneThumb", "One-thumb play", "Tap the right side to throw the bell. Swipe to dash"), flip("slow", "Slower game", "80% speed. Not used in ranked runs")),
    group("setoff", "Picture", slide("text", "Text size", 0.9, 1.5, 0.05), flip("shake", "Screen shake", "When things explode"), flip("flashes", "Bright flashes", "Turn off for softer explosions"), flip("motion", "Motion", "Off gives calmer menus and effects. Warnings still show"), pick("colors", "Colors", [["standard", "Standard"], ["safe", "Color-safe"]]), pick("quality", "Detail", [["auto", "Automatic"], ["low", "Low"], ["high", "High"]])))));
}

let folded = true, allTitles = false;
export function mountProfile(root: HTMLElement, app: App): void {
  const s = app.save, r = rankFromXp(s.totalXp), name = h("input.field", { id: "pname", maxlength: 16, value: s.name, "aria-label": "Your name" }) as HTMLInputElement, box = h("textarea.field", { id: "savecode", rows: 3, "aria-label": "Save code", placeholder: "Paste a save code here", spellcheck: "false" }) as HTMLTextAreaElement;
  let sure = "";
  const load = h("button.side", { onclick: () => { const v = importSave(box.value); if (!v) return app.toast("That code is not complete"); if (sure !== box.value) { sure = box.value; load.textContent = "Tap again to replace this save"; return; } Object.assign(s, v); app.persist(); app.applySettings?.(); app.toast("Save loaded"); mountProfile(root, app); } }, "Load a code");
  const goB = h("button.main", { onclick: async () => { const here = still(root); (goB as HTMLButtonElement).disabled = true; goB.textContent = "Moving your save"; const why = await app.goOnline!(); app.toast(why || "You are online"); if (here()) mountProfile(root, app); } }, "Go online");
  const stat = (k: string, v: string, p: string, g = p, key = "") => h("div.pstat", key ? { "data-why": key, role: "button", tabindex: 0, class: "pwhy" } : null, art(p, 40, g), h("b", null, v), h("span", null, k));
  const titles = Object.entries(TITLES).filter(([id, t]) => !t.look || hasTitle(s, id)), mine = titles.filter(([id]) => hasTitle(s, id)).length;
  const fold = h("div.foldin", { hidden: folded }, app.provider.online ? h("p.small", null, "Your save is kept on the server. A code can't replace it.") : [h("p.small.muted", null, "Copy this code to another device and load it there. Keep it to yourself."), box, h("div.pair", null, h("button.side", { onclick: async () => { const c = exportSave(s); box.value = c; try { await navigator.clipboard.writeText(c); app.toast("Copied"); } catch { box.select(); app.toast("Select the code and copy it"); } } }, "Make a code"), load)]);
  const opener = h("button.foldhead", { "aria-expanded": String(!folded), onclick: () => { folded = !folded; fold.hidden = folded; opener.setAttribute("aria-expanded", String(!folded)); } }, ic("swap", 26), h("h3.grow", null, app.provider.online ? "Online record" : "Move your save"), ic("next", 20));
  screen(root, app, { title: "Profile", back: "home", tab: "home", cls: "profscr" },
    h("div.panel.fr-screws.pbadge", null, h("div.plate", { class: `t${plateOf(s).tier}`, title: plateOf(s).name }, art(`face_${s.ringer}`, 92, "person")), h("div.grow", null, h("h2", null, s.name), h("p.gold", null, titleOf(s) || "No title yet"), h("p.small.muted", null, `Experience rank ${r.rank}, riding as ${RINGERS[s.ringer].name}`), bar(r.into / r.need, "b", `Rank ${r.rank}`), h("p.small.muted", null, `${n(r.need - r.into)} experience to rank ${r.rank + 1} `, mark("word:rank")))),
    h("div.pstats", null, stat("Power", n(power(s, app.hall)), "power", "damage", "word:power"), stat("Furthest", s.lineOpen > 30 ? `Depth ${s.deepest}` : `Line ${s.lineOpen}`, "tab_ride", "ride", "mode:line"), stat("Best run", n(s.stats.bestScore), "job_boss", "trophy", "word:score"), stat("Runs", n(s.stats.runs), "mode_line", "tram"), stat("Zones", n(s.stats.zones), "place_oldtown", "map"), stat("Best peal", n(s.stats.bestPeal), "hand", "hand", "word:peal"), stat("Hushed down", n(s.stats.kills), "foe_drifter", "boss", "word:hushed"), stat("By hazards", n(s.stats.hazard), "firebomb", "firebomb", "word:hazard"), stat("Brought home", n(s.rescued), "job_escort", "escort", "mat:survivors")),
    h("button.fr-ticket.booktile", { onclick: () => app.go("book") }, art("find_encore", 58, "star"), h("div.grow", null, h("h3", null, "Field book"), h("p.small.muted", null, `${stampsHeld(s).have} of ${stampsHeld(s).of} stamps. What you met and how to beat it`), bar(stampsHeld(s).have / stampsHeld(s).of, "b", "Stamps in the field book")), stampsDue(s) > 0 ? h("b.wearing", null, `${stampsDue(s)} new`) : ic("next", 20), stampsDue(s) > 0 && h("span.dot")),
    h("button.fr-ticket.booktile", { onclick: () => app.go("guide") }, art("chest", 58, "star"), h("div.grow", null, h("h3", null, "How it works"), h("p.small.muted", null, `What everything is and does. ${WHY_KEYS.length} things, with a search`)), ic("next", 20)),
    h("h2", null, `Titles, ${mine} of ${titles.length}`),
    h("div.ptitles", null, titles.sort((a, b) => Number(hasTitle(s, b[0])) - Number(hasTitle(s, a[0]))).slice(0, allTitles ? titles.length : mine + 4).map(([id, t]) => { const own = hasTitle(s, id), on = own && s.cosmetics.title === id; return own ? h("button.fr-ticket", { class: on ? "fr-ticket-gold" : "", "aria-pressed": on, onclick: () => void change(root, app, on ? "Title taken off" : `You are now ${t.name}`, () => mountProfile(root, app), "title", on ? "" : id) }, h("div.grow", null, h("h3", null, t.name), h("p.small.muted", null, t.how)), h("b.wearing", null, on ? "Showing" : "Show")) : h("div.fr-dark", null, h("div.grow", null, h("h3", null, t.name), h("p.small.muted", null, t.how)), ic("lock", 20, "Not earned yet")); }), !allTitles && titles.length > mine + 4 && h("button.side", { onclick: () => { allTitles = true; mountProfile(root, app); } }, `Show the other ${titles.length - mine - 4}`)),
    h("h2", null, "Name"), h("div.pair", null, name, h("button.side.fix", { onclick: async () => { const why = await app.provider.setName(s, name.value); app.toast(why || "Name changed"); if (!why) { app.persist(); mountProfile(root, app); } } }, "Change")),
    !app.provider.online && app.goOnline && [h("h2", null, "Play online"), h("div.panel", null, h("p", null, "Boards and guilds with other players. This save moves to an online record, once."), h("p.small.muted", { style: "margin:8px 0 12px" }, "Gear, materials, levels and the depot move over if your runs could have earned them. Titles, board scores and practice guilds stay behind. A copy is kept here."), goB)],
    h("div.panel.fr-dark.movebox", null, opener, fold));
}
