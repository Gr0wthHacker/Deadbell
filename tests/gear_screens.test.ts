// @vitest-environment jsdom
/** Gear, item, depot and Ringer screens: with and without the 3D set, one press and a held finger. */
import { beforeEach, expect, it } from "vitest";
import { LocalProvider, OFFLINE } from "../src/core/boards";
import { newSave, NO_HALL, power } from "../src/core/meta";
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

it("Raise levels does exactly what its label says", async () => {
  app.go("gear"); const m = /for ([\d,]+) scrap, \+([\d,]+) Power/.exec(btn(/^Raise levels/).getAttribute("aria-label")!)!, num = (x: string) => Number(x.replace(/,/g, "")), was = power(app.save), had = app.save.scrap;
  await click(/^Raise levels/); await wait(20); expect(had - app.save.scrap).toBe(num(m[1])); expect(power(app.save) - was).toBe(num(m[2])); expect(app.said).toEqual([`+${m[2]} Power`]);
});
it("Raise levels stops at the first refusal and does not pull a player back", async () => {
  app.provider.change = async () => OFFLINE; app.go("gear"); btn(/^Raise levels/).click(); app.go("settings"); await wait(20); expect(app.said).toEqual([OFFLINE]); expect(root.querySelector("h1")!.textContent).toBe("Settings");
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
  st.onPick!("workshop"); expect(views.at(-1)).toBe("depot:workshop"); await click(/^Build Workshop/); expect(app.save.depot.workshop).toBe(1); expect(plays).toContain("build:workshop"); await click(/^Close/); expect(root.querySelector(".bplate")).toBeNull();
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
