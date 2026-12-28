// @vitest-environment jsdom
/** Gear, item, depot and Ringer screens: with and without the 3D set, one press and a held finger. */
import { readFileSync } from "node:fs";
import { beforeEach, expect, it } from "vitest";
import { LocalProvider, OFFLINE } from "../src/core/boards";
import { LAND_LINE } from "../src/core/landmarks";
import { newSave, NO_HALL, power } from "../src/core/meta";
import { CONTROLS } from "../src/ui/controls";
import { buildOrder, nextSet, setWon } from "../src/ui/screens/depot";
import { mount, type App, type ScreenId } from "../src/ui/screens/index";

const wait = (ms = 5) => new Promise((r) => setTimeout(r, ms));
let root: HTMLElement, app: App & { said: string[] }, views: string[], plays: string[];
const stage = () => ({ view: (v: string, o?: { focus?: string }) => void views.push(`${v}:${o?.focus ?? ""}`), at: (id: string) => (id === "mast" ? null : { x: 100, y: 300 }), onPick: null as ((id: string) => void) | null, spin() {}, play: (w: string, id?: string) => void plays.push(`${w}:${id ?? ""}`) });
beforeEach(() => {
  views = []; plays = []; const save = newSave(3, "Jack"), m = new Map<string, string>(); save.scrap = 5000; save.bronze = 90; root = document.createElement("div"); document.body.replaceChildren(root);
  app = { save, provider: new LocalProvider({ get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }), guild: null, hall: NO_HALL, said: [], now: () => 0, go(id: ScreenId, arg?: unknown) { mount(root, app, id, arg); }, play() {}, persist() {}, async reload() {}, toast(t: string) { app.said.push(t); } };
});
const btn = (r: RegExp) => { const b = [...root.querySelectorAll("button")].find((x) => r.test(x.getAttribute("aria-label") ?? x.textContent!)); if (!b) throw new Error(`no ${r} in ${root.textContent}`); return b; };
const click = async (r: RegExp) => { btn(r).click(); await wait(); };

it("Raise all does exactly what its label says", async () => {
  app.go("gear"); const m = /for ([\d,]+) scrap, \+([\d,]+) Power/.exec(btn(/^Raise all/).getAttribute("aria-label")!)!, num = (x: string) => Number(x.replace(/,/g, "")), was = power(app.save), had = app.save.scrap;
  expect(btn(/^Raise all/).textContent).toContain(`${m[1]} scrap`); await click(/^Raise all/); await wait(20); expect(had - app.save.scrap).toBe(num(m[1])); expect(power(app.save) - was).toBe(num(m[2])); expect(app.said).toEqual([`+${m[2]} Power`]); expect(root.querySelector(".did")!.textContent).toMatch(new RegExp(`^\\d+ levels for ${m[1]} scrap: tool to \\d+`)); app.go("home"); app.go("gear"); expect(root.querySelector(".did")).toBeNull();
});
it("Raise all stops at the first refusal and does not pull a player back", async () => {
  app.provider.change = async () => OFFLINE; app.go("gear"); btn(/^Raise all/).click(); app.go("settings"); await wait(20); expect(app.said).toEqual([OFFLINE]); expect(root.querySelector("h1")!.textContent).toBe("Settings");
});
it("keeps the scrap for a building when asked, and says so on the button", async () => {
  app.save.scrap = 150; app.go("gear"); const set = btn(/^Raise all/).textContent!; expect(btn(/^Keep 72/).getAttribute("aria-checked")).toBe("true"); /* the first building is saved for until you say otherwise */ await click(/^Keep 72 for the Workshop/); const all = btn(/^Raise all/).textContent!; expect(all).not.toBe(set); await click(/^Keep 72 for the Workshop/); expect(btn(/^Raise all/).textContent).not.toBe(all); await click(/^Raise all/); await wait(20); expect(app.save.scrap).toBeGreaterThanOrEqual(72);
  expect(root.textContent).toContain("Go and build the Workshop"); await click(/^Go and build the Workshop/); expect(root.querySelector("h1")!.textContent).toBe("Depot"); await click(/^Build Workshop for/); expect(app.save.depot.workshop).toBe(1);
  app.save.scrap = 90000; app.go("gear"); expect(root.textContent).not.toContain("Keep "); // enough for both
});
it("the bag says which way each thing goes, and what is new until it is opened", async () => {
  localStorage.clear(); app.save.stats.runs = 1; const base = app.save.items[0]; app.save.items.push({ ...base, id: 90, lv: 9 }, { ...base, id: 91, lv: 1, tier: 0, set: "ironside" }); base.lv = 5; app.save.nextItem = 92; app.go("gear");
  const cell = (r: RegExp) => btn(r), up = cell(/^New\. .*level 9, \+/), down = cell(/^New\. .*level 1, weaker/); expect(up.querySelector(".grise.brass")).not.toBeNull(); expect(down.querySelector(".grise.down")).not.toBeNull(); expect(up.querySelector(".dot")).not.toBeNull();
  up.click(); app.go("gear"); expect(cell(/level 9, \+/).querySelector(".dot")).toBeNull(); expect(cell(/level 1, weaker/).querySelector(".dot")).not.toBeNull(); expect(root.querySelector(".powpanel .main")!.textContent).toMatch(/^Wear the best, \+\d+ Power$/); expect(root.querySelectorAll(".scr > :not(.nav) .main").length + root.querySelectorAll(".scr > .main").length).toBe(1);
});
it("names the set bonus that is nearest, and what a change of clothes switched on", () => {
  const s = app.save, it = s.items; it.forEach((i, k) => { i.set = (["lamplit", "lamplit", "lamplit", "ironside"] as const)[k]; }); expect(nextSet(s, [])).toMatchObject({ id: "lamplit", need: 1, gives: "10% more experience, better caches" }); app.go("gear"); expect(root.querySelector(".nextset")!.textContent).toContain("1 more Lamplit piece: 10% more experience");
  expect(setWon({ lamplit: 1 }, s)).toBe("Two Lamplit pieces. Heal 15% more"); expect(setWon({ lamplit: 3, ironside: 1 }, s)).toBe(""); it[3].set = "lamplit"; expect(setWon({ lamplit: 3 }, s)).toContain("Full Lamplit set");
});
it("the depot starts a new player at the Workshop, then lists what can be bought first", async () => {
  app.stage = stage() as never; app.save.scrap = 60; app.save.bronze = 90; app.go("depot"); expect(root.textContent).toContain("Start with the Workshop"); expect(root.textContent).toContain("Needs 12 more scrap"); expect(root.textContent).toContain(`Landmarks open at line ${LAND_LINE}`); expect(root.querySelector(".tolands")).toBeNull();
  app.save.scrap = 200; app.save.depot.workshop = 4; app.save.depot.mast = 2; const o = buildOrder(app.save); expect(o.findIndex((x) => !x.can)).toBe(o.filter((x) => x.can).length); app.go("depot"); const rows = [...root.querySelectorAll(".brow1")]; expect(rows.length).toBe(6); expect(rows.map((r) => r.classList.contains("can"))).toEqual(o.map((x) => x.can)); for (const r of rows) { expect(r.textContent).toMatch(/Level \d+: ./); expect(r.querySelector(".costs")).not.toBeNull(); }
  expect(root.querySelectorAll(".main").length).toBe(1); expect(root.querySelector(".weldway")!.textContent).toContain("Saw Gun"); app.save.lineOpen = LAND_LINE; app.go("depot"); expect(root.querySelector(".tolands")).not.toBeNull(); expect(root.textContent).not.toContain("Landmarks open at");
});
it("settings begin with help: the guide, the controls and the lessons again", async () => {
  app.save.tutorial = 1; let again = 0; (app as { relearn?: () => void }).relearn = () => { again++; }; app.go("settings"); expect(root.querySelector(".group h2")!.textContent).toBe("Help"); const list = root.querySelector<HTMLElement>(".ctl")!; expect(list.hidden).toBe(true); await click(/^Controls/); expect(list.hidden).toBe(false);
  for (const [name, some] of [["Touch", "Stand by it, then Swap"], ["Keyboard", "Hold to aim the bell"], ["Gamepad", "Right bumper"]]) { await click(new RegExp(`^${name}$`)); expect(list.textContent).toContain(some); }
  await click(/^Show the lessons again/); expect([app.save.tutorial, again]).toEqual([0, 1]); expect(root.textContent).toContain("Off gives calmer menus and effects. Warnings still show"); await click(/^How it works/); expect(root.querySelector("h1")!.textContent).toBe("How it works");
});
it("the list of controls names every key the game listens to", () => {
  const src = readFileSync("src/play/input.ts", "utf8"), said = CONTROLS.keys.map((x) => x[0]).join(" "); for (const [, k] of src.matchAll(/k === "Key([A-Z])"/g)) if (k !== "P" && k !== "H") expect([k, new RegExp(`\\b${k}\\b`).test(said)]).toEqual([k, true]);
  for (const l of Object.values(CONTROLS)) { expect(new Set(l.map((x) => x[0])).size).toBe(l.length); for (const [a, b] of l) expect(`${a} ${b}`).not.toMatch(/[—–!]/); }
});
it("Wear the best puts on better gear, and drawing the screen changes nothing", async () => {
  app.save.items.push({ ...app.save.items[0], id: 90, lv: 9, kind: "crossbow" }); const was = JSON.stringify(app.save); app.go("gear"); app.go("item", 90); app.go("item", 1); expect(JSON.stringify(app.save)).toBe(was); app.go("gear"); await click(/^Wear the best/); expect(app.save.equipped.tool).toBe(90);
});
it("scrapping asks first", async () => {
  app.save.items.push({ ...app.save.items[0], id: 90 }); app.go("item", 90); await click(/^Scrap it and/); expect(app.save.items.length).toBe(5); await click(/^Cancel/); await click(/^Scrap it and/); await click(/^Scrap it$/); expect(app.save.items.length).toBe(4);
});
it("holding Level up repeats, letting go stops it, and the click after it adds nothing", async () => {
  app.go("item", 1); const b = btn(/^Level up/); b.dispatchEvent(new Event("pointerdown")); await wait(800); b.dispatchEvent(new Event("pointerup")); b.click(); const lv = app.save.items[0].lv; expect(lv).toBeGreaterThan(2); await wait(300); expect(app.save.items[0].lv).toBe(lv); expect(b.isConnected).toBe(true); b.click(); await wait(); expect(app.save.items[0].lv).toBe(lv + 1); expect(app.said).toEqual([]);
});
it("the depot over the 3D set: tags, a plate and building", async () => {
  const st = stage(); app.stage = st as never; app.go("depot"); expect(views.at(-1)).toBe("depot:"); expect(root.querySelector(".scr")!.className).toMatch(/\bsee\b.*over3d/);
  const pin = (id: string) => root.querySelector<HTMLElement>(`[data-pin="${id}"]`)!; expect(pin("mast").style.visibility).toBe("hidden"); expect(pin("workshop").style.visibility).toBe("visible");
  st.onPick!("workshop"); expect(views.at(-1)).toBe("depot:workshop"); await click(/^Build Workshop$/); expect(app.save.depot.workshop).toBe(1); expect(plays).toContain("build:workshop"); await click(/^Close/); expect(root.querySelector(".bplate")).toBeNull();
  app.go("gear"); const seen = views.length; st.onPick!("workshop"); expect(views.length).toBe(seen);
});
it("Ringers: one at a time, locked ones say when they join", async () => {
  app.stage = stage() as never; app.go("ringers"); expect(root.textContent).toContain("Riding now"); await click(/^Next Ringer/); expect(views.at(-1)).toBe("ringers:wren"); expect(root.textContent).toContain("Joins when you open line 3"); app.save.ringersOwned.push("wren"); await click(/^Next Ringer/); await click(/^Previous Ringer/); await click(/^Ride as Wren/); expect(app.save.ringer).toBe("wren");
});
it("nothing in the store can be pressed until there is a shop", async () => {
  app.go("store"); const b = [...root.querySelectorAll<HTMLButtonElement>(".ware button")]; expect(b.length).toBe(10); expect(b.every((x) => x.disabled)).toBe(true); expect(root.textContent).toContain("Looks only, never Power");
  app.shop = { price: () => "£1", async buy(id) { app.save.cosmetics.owned.push(id); return ""; } }; app.go("store"); await click(/^Buy Glass bell/); expect(app.save.cosmetics.owned).toContain("bell_glass");
});
it("works without animation frames", async () => { const r = globalThis.requestAnimationFrame; (globalThis as any).requestAnimationFrame = undefined; try { app.stage = stage() as never; for (const x of ["gear", "depot", "ringers", "profile", "settings"] as ScreenId[]) app.go(x); app.go("item", 1); await click(/^Level up/); expect(app.save.items[0].lv).toBe(2); } finally { globalThis.requestAnimationFrame = r; } });
