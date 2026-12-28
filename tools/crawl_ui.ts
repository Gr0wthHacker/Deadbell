/** Opens every menu screen with many saves and presses every button once from every state it finds. Says which presses did nothing, which broke and which screens have no way back. Used by tests/hunt_ui.test.ts, needs jsdom. */
import { LocalProvider, type KV } from "../src/core/boards";
import { hallBonus } from "../src/core/guild";
import { RINGER_IDS, WEAPON_IDS } from "../src/core/data";
import { DEPOT, JUNK_ROOM, loadSave, newSave, NO_HALL, type Save } from "../src/core/meta";
import { SET_IDS, SLOT_IDS, type Item } from "../src/core/gear";
import { PART_IDS } from "../src/core/parts";
import { newPerson, PEOPLE_ROOM } from "../src/core/people";
import { Rng } from "../src/core/rng";
import { applyResult, bank, pickOffer, startRun, type Run } from "../src/core/route";
import { mount, mountHaul, mountRingers, mountRoute, type App, type ScreenId } from "../src/ui/screens/index";
import { Seen } from "../src/ui/screens/next";
import { fakeZone } from "../tests/meta_fake";

export const NOW = Date.UTC(2026, 11, 28, 12);
export const SCREENS: [ScreenId, unknown?][] = [["home"], ["lines"], ["gear"], ["item", 1], ["depot"], ["ringers"], ["power"], ["guild"], ["findguild"], ["members"], ["guildset"], ["events"], ["war"], ["raid"], ["boards"], ["contracts"], ["store"], ["season"], ["wardrobe"], ["settings"], ["profile"], ["book"], ["guide"], ["shop"], ["bench"], ["press"], ["people"], ["sides"], ["landmarks"]];
const gun = (id: number, kind: string, lv: number, o: Partial<Item> = {}): Item => ({ id, slot: "tool", kind, tier: 0, lv, refine: 0, set: "longcase", spent: 0, found: 2, ...o } as Item);
function at(line: number, o: (s: Save) => void = () => {}): Save {
  const s = newSave(3, "Jack"); s.lineOpen = line; s.stats.runs = line * 2; s.stats.zones = line * 5; s.stats.kills = line * 300; s.tutorial = 1; for (let i = 1; i < line; i++) { s.linesDone[i] = 4000 + i * 900; s.lineMarks[i] = i % 3 ? 1 : 7; }
  for (const i of s.items) { i.lv = Math.max(1, line - 1); i.tier = Math.min(5, line >> 2) as Item["tier"]; }
  s.scrap = line * 300; s.bronze = line * 20; s.meds = line * 12; s.cores = line >> 1; s.marks = line * 25; s.rescued = line * 3; o(s); return loadSave(JSON.stringify(s))!;
}
const crew = (s: Save, k: number) => { const g = new Rng(5, "crew"); for (let i = 0; i < k; i++) s.people.push({ ...newPerson(g, s.nextPerson++, s.lineOpen, s.people), hurt: i === 1 }); s.crew = [s.people[0].id]; };
const more = (s: Save, k = 8) => { let id = Math.max(...s.items.map((i) => i.id)) + 1; for (let i = 0; i < k; i++) s.items.push(gun(id++, WEAPON_IDS[(i * 3) % WEAPON_IDS.length], 1 + (i % s.lineOpen))); const sl = SLOT_IDS.filter((q) => !q.startsWith("tool")); for (let i = 0; i < k; i++) s.items.push({ id: id++, slot: sl[i % sl.length], kind: "", tier: (i % 5) as Item["tier"], lv: 1 + (i % s.lineOpen), refine: 0, set: SET_IDS[i % SET_IDS.length], spent: 0 } as Item); s.nextItem = id; };
/** Every kind of player the menus have to work for. */
export const SAVES: Record<string, () => Save> = {
  fresh: () => newSave(3, "Jack"),
  one: () => at(1, (s) => { s.stats.runs = 1; s.linesDone = {}; s.told = ["scrap", "bronze"]; s.scrap = 90; }),
  five: () => at(5, (s) => { more(s, 3); s.junk = ["battery", "pillow", "nails", "saw"]; }),
  twelve: () => at(12, (s) => { more(s); s.junk = PART_IDS.slice(0, 9); for (const d of DEPOT) s.depot[d.id] = 2; crew(s, 2); }),
  broke: () => at(12, (s) => { more(s); s.scrap = s.bronze = s.meds = s.cores = s.marks = 0; s.junk = PART_IDS.slice(0, 6); }),
  late: () => at(22, (s) => { more(s, 14); s.junk = PART_IDS.slice(0, 12); s.scrap = 21000; for (const d of DEPOT) s.depot[d.id] = 6; crew(s, 4); s.contractsDone = 20; }),
  rich: () => at(31, (s) => { more(s, 30); s.junk = Array.from({ length: JUNK_ROOM }, (_, i) => PART_IDS[i % PART_IDS.length]); s.scrap = 9_876_543; s.bronze = 123_456; s.meds = 99_999; s.cores = 999; s.marks = 98_765; for (const d of DEPOT) s.depot[d.id] = 10; s.ringersOwned = [...RINGER_IDS]; for (const r of RINGER_IDS) s.ringerXp[r] = 200_000; crew(s, PEOPLE_ROOM); s.deepest = 3; for (const i of s.items) i.lv = 31; }),
  bare: () => at(8, (s) => { s.items = s.items.filter((i) => i.slot !== "tool"); s.equipped.tool = null; s.junk = []; }),
};
export interface World { app: any; root: HTMLElement; said: string[]; played: unknown[]; went: unknown[]; errors: string[]; at: string }
const KVS = (m = new Map<string, string>()): KV => ({ get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) });
export const wait = (ms = 0) => new Promise<void>((r) => setTimeout(r, ms));
export async function world(save: Save, guild = true): Promise<World> {
  const kv = KVS(), provider = new LocalProvider(kv), root = document.createElement("div"); document.body.replaceChildren(root);
  const seen = new Seen(null, () => {}), w: World = { app: null, root, said: [], played: [], went: [], errors: [], at: "" };
  const app = w.app = { save, provider, guild: null, hall: NO_HALL, now: () => NOW, go(id: ScreenId, arg?: unknown) { w.at = id; w.went.push([id, arg]); seen.open(app as App, id); mount(root, app as App, id, arg); }, play(o: unknown, p?: boolean) { w.played.push([o, !!p]); }, persist() {}, async reload() { const g = await provider.guild(save, NOW), m = g?.members.find((x) => x.id === save.id); (app as any).guild = g; (app as any).hall = g && m ? hallBonus(g, m, NOW) : NO_HALL; }, toast(t: string) { if (t) w.said.push(t); }, badge: (id: ScreenId) => seen.badge(app as App, id), once: (k: string) => seen.once(k), applySettings() { w.went.push("settings"); }, relearn() { w.went.push("relearn"); }, sound() {}, music(t: unknown) { w.went.push(["music", t]); }, stage: null, shop: null, watch() { w.went.push("watch"); } } as any;
  if (guild && save.lineOpen >= 3) await provider.act(save, { a: "create", name: "Night Ferry" } as any, NOW); await app.reload(); return w;
}
const cfgOf = (run: Run): any => ({ spec: run.current!.spec, finds: run.finds, level: run.lv, rerolls: run.rerolls, weapons: run.weapons, bell: run.bell, gadget: run.gadget });
export const ride = (s: Save, zones: string[], o: any = {}): Run => { const run = startRun(s, { mode: "line", now: NOW, seed: 7, ...o }); for (const z of zones) { if (run.over) break; pickOffer(run, 0); applyResult(run, fakeZone(cfgOf(run), z)); } return run; };
/** The screens of a ride, which no screen id opens. */
export const SHEETS: Record<string, (w: World) => void> = {
  route0: (w) => { const run = ride(w.app.save, []); mountRoute(w.root, w.app, run, (i) => w.went.push(["zone", i]), () => w.went.push("home"), () => w.went.push("swap")); },
  route2: (w) => { const run = ride(w.app.save, ["win", "win"]); if (run.over) return; mountRoute(w.root, w.app, run, (i) => w.went.push(["zone", i]), () => w.went.push("home"), () => w.went.push("swap")); },
  swap: (w) => { const run = ride(w.app.save, ["win"]); mountRingers(w.root, w.app, run.ringer, { run, back: () => w.went.push("route") }); },
  haulwin: (w) => { const run = ride(w.app.save, ["win", "win", "win", "win", "win", "win"]); mountHaul(w.root, w.app, run, bank(w.app.save, run, w.app.hall), () => w.went.push("done")); },
  haullose: (w) => { const run = ride(w.app.save, ["win", "lose"]); mountHaul(w.root, w.app, run, bank(w.app.save, run, w.app.hall), () => w.went.push("done")); },
};
export const nameOf = (b: Element) => (b.getAttribute("aria-label") ?? b.textContent ?? "").replace(/\s+/g, " ").trim();
const plain = (t: string) => t.replace(/[\d,.]+/g, "#");
const buttons = (r: HTMLElement) => { const over = [...r.querySelectorAll<HTMLElement>("[role=dialog],[role=alertdialog]")].pop(); return [...(over ?? r).querySelectorAll<HTMLElement>("button,[role=button],[role=switch],input[type=range],select")].filter((b) => !b.closest("[hidden]")); };
const sig = (w: World, start: string) => `${w.at || start}|${w.root.querySelector("h1")?.textContent}|${[...new Set(buttons(w.root).map((b) => plain(nameOf(b)) + (b.className.includes("sel") || b.getAttribute("aria-pressed") === "true" ? "*" : "") + ((b as HTMLButtonElement).disabled ? "-" : "")))].sort().join("|")}`;
/** what a player could see or keep: the page without what was typed by the crawl, and the save */
const look = (w: World) => w.root.innerHTML + w.root.querySelectorAll("input").length + JSON.stringify(w.app.save) + JSON.stringify(w.app.guild) + w.said.length + w.went.length + w.played.length;
export interface Found { kind: "nothing" | "error" | "trapped" | "stuck"; save: string; start: string; path: string[]; what: string }
export interface Dead { save: string; screen: string; label: string; say: string }
export async function crawl(saveName: string, starts: [string, (w: World) => void | Promise<void>][], o: { depth?: number; states?: number; same?: number; /** presses of one button of one screen, over all its states */ ever?: number; guild?: boolean; until?: number } = {}): Promise<{ found: Found[]; presses: number; states: number; off: Dead[]; toasts: Set<string> }> {
  const found: Found[] = [], seen = new Set<string>(), off = new Map<string, Dead>(), toasts = new Set<string>(); const all = new Map<string, number>(); let presses = 0; const text = JSON.stringify(SAVES[saveName]());
  const errs: string[] = [], onErr = (e: ErrorEvent) => { errs.push(e.error?.stack?.split("\n").slice(0, 3).join(" ") ?? e.message); e.preventDefault(); }; window.addEventListener("error", onErr);
  const open = async (start: [string, (w: World) => void | Promise<void>], path: number[]): Promise<World | null> => { errs.length = 0; const w = await world(JSON.parse(text), o.guild); try { await start[1](w); } catch (e) { errs.push(String((e as Error).stack?.split("\n").slice(0, 3).join(" "))); } await wait(); for (const k of path) { const b = buttons(w.root)[k]; if (!b) return null; (b as HTMLElement).click(); await wait(); } return w; };
  for (const start of starts) {
    const todo: { path: number[]; names: string[] }[] = [{ path: [], names: [] }]; let states = 0;
    while (todo.length && states < (o.states ?? 30)) {
      if (o.until && Date.now() > o.until) break; const t = todo.shift()!, w0 = await open(start, t.path); if (!w0) continue; const where = (kind: Found["kind"], names: string[], what: string) => void found.push({ kind, save: saveName, start: start[0], path: names, what });
      if (errs.length) { where("error", t.names, errs[0]); continue; } const k = sig(w0, start[0]); if (seen.has(k)) continue; seen.add(k); states++;
      const bs = buttons(w0.root); if (!bs.some((b) => /^(Back|Close|Cancel|Ride|Home|Done|To |Take|Carry|Depot)/.test(nameOf(b)) || b.closest(".nav")) && w0.root.innerHTML) where("trapped", t.names, bs.map(nameOf).join(" | ").slice(0, 300));
      for (const b of bs) if ((b as HTMLButtonElement).disabled || b.getAttribute("aria-disabled") === "true") { const id = `${w0.at || start[0]}|${plain(nameOf(b))}`; if (!off.has(id)) off.set(id, { save: saveName, screen: w0.at || start[0], label: nameOf(b), say: (b.closest("li,.row,.panel,.dock,div") as HTMLElement)?.textContent?.replace(/\s+/g, " ").slice(0, 140) ?? "" }); }
      const count = new Map<string, number>(); let w: World | null = w0, fresh = true;
      for (let i = 0; i < bs.length; i++) {
        const b0 = bs[i] as HTMLButtonElement; if (b0.disabled || /\b(sel|on|picked)\b/.test(b0.className) || b0.getAttribute("aria-pressed") === "true") continue; const lab = nameOf(b0), pl = plain(lab), c = count.get(pl) ?? 0, ever = `${w0.at || start[0]}|${w0.root.querySelector("[role=dialog]")?.getAttribute("aria-label")}|${pl}`; if (c >= (o.same ?? 2) || (all.get(ever) ?? 0) >= (o.ever ?? 2)) continue; count.set(pl, c + 1); all.set(ever, (all.get(ever) ?? 0) + 1);
        if (!fresh) w = await open(start, t.path); if (!w) break; fresh = false; const b = buttons(w.root)[i]; if (!b || nameOf(b) !== lab) { continue; }
        const before = look(w), said = w.said.length; errs.length = 0; if (b.matches("input,select")) { fresh = true; continue; } b.click(); presses++; await wait(); await wait();
        w.said.slice(said).forEach((x) => toasts.add(x)); const names = [...t.names, lab]; if (errs.length) { where("error", names, errs[0]); continue; }
        if (look(w) === before) { where("nothing", names, `${b.className} ${b.getAttribute("aria-pressed") ?? b.getAttribute("aria-current") ?? ""}`); fresh = true; continue; }
        if (t.path.length + 1 < (o.depth ?? 3) && (w.at || start[0]) === (w0.at || start[0]) && w.played.length === 0 && !seen.has(sig(w, start[0]))) todo.push({ path: [...t.path, i], names });
      }
    }
  }
  window.removeEventListener("error", onErr); return { found, presses, states: seen.size, off: [...off.values()], toasts };
}
export const MENUS = SCREENS.map(([id, arg]) => [id, (w: World) => w.app.go(id, arg)] as [string, (w: World) => void]);
export const RIDES = Object.entries(SHEETS) as [string, (w: World) => void][];
