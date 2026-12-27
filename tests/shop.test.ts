// @vitest-environment jsdom
/** The scrap shop: fair prices, the same stock all day, one sale each, one restock, supplies for one line ride only, and the server's word on all of it. */
import { describe, expect, it } from "vitest";
import { handle, type Ctx } from "../server/service";
import { moveSave } from "../server/move";
import { MemoryStore } from "../server/store";
import { applyChange, GAME_VERSION, LocalProvider } from "../src/core/boards";
import { levelCost, salvageValue, tierOfLine } from "../src/core/gear";
import { Act, computeStats, item, loadSave, newSave, NO_HALL, power, type Save } from "../src/core/meta";
import { applyResult, bank, dayKey, pickOffer, startRun, type Mode, type Run } from "../src/core/route";
import { goodName, newShop, readShop, refOf, rideScrap, shopOn, stockOf, SUPPLIES } from "../src/core/shop";
import { mountDepot } from "../src/ui/screens/depot";
import { bestOffer, mountShop } from "../src/ui/screens/shop";
import type { App } from "../src/ui/screens/app";
import { fakeZone, replay } from "./meta_fake";

const NOW = Date.UTC(2026, 11, 28, 12), DAY = 864e5, D = dayKey(NOW);
const at = (line: number, seed = 5): Save => { const s = newSave(seed, "Test"); s.lineOpen = line; s.depot.workshop = Math.min(8, line >> 1); s.depot.foundry = Math.min(5, line >> 2); s.scrap = 1e6; s.bronze = 1e5; return s; };
const buy = (s: Save, i: number, now = NOW) => applyChange(s, NO_HALL, "shopBuy", [refOf(shopOn(s, dayKey(now)), i)], now), swap = (s: Save, now = NOW) => { const st = shopOn(s, dayKey(now)); return applyChange(s, NO_HALL, "shopRestock", [`${st.day}.${st.turn}`], now); };

describe("prices", () => {
  it("no way round the shop makes scrap", () => {
    for (const line of [1, 3, 8, 15, 22, 27, 31]) {
      const s = at(line);
      for (let d = 0; d < 40; d++) for (let t = 0; t < 2; t++) {
        const now = NOW + d * DAY, before = s.scrap, st = shopOn(s, dayKey(now)), cost = stockOf(s, st).reduce((n, g) => n + g.price.scrap, 0) - stockOf(s, st).filter((g) => g.kind === "supply" && st.kit.includes(g.id)).reduce((n, g) => n + g.price.scrap, 0);
        for (let i = 0; i < 6; i++) buy(s, i, now); expect(before - s.scrap).toBe(cost); s.shop.kit = [];
        const fresh = s.items.filter((i) => !Object.values(s.equipped).includes(i.id)); // wear or move onto one, break the rest down
        if (d % 2 && item(s, fresh[0].slot)) Act.move(s, item(s, fresh[0].slot)!.id, fresh[0].id); else Act.equip(s, fresh[0].id);
        for (const i of [...s.items]) Act.salvage(s, i.id);
        expect(before - s.scrap).toBeGreaterThan(cost * 0.6); if (!t) expect(swap(s, now)).toBe("");
      }
    }
  });
  it("gear costs more than leveling a dropped piece, gives little back, and is never the best there is", () => {
    for (let line = 1; line <= 31; line++) for (let d = 0; d < 30; d++) {
      const s = at(line), l = Math.min(30, line), g2 = stockOf(s, shopOn(s, dayKey(NOW + d * DAY)));
      for (const g of g2) if (g.kind === "gear") {
        let c = 0; for (let k = Math.max(1, Math.floor(l * 0.9) - 1); k < g.item.lv; k++) c += levelCost(k);
        expect(g.price.scrap).toBeGreaterThan(c); expect(salvageValue(g.item)).toBeLessThan(g.price.scrap * 0.2); expect(g.item.refine).toBe(0); expect(g.item.lv).toBeLessThan(31);
        expect(g.item.tier).toBeLessThanOrEqual(l < 29 ? 4 : 5); expect(g.item.tier - tierOfLine(l)).toBeLessThanOrEqual(1); expect(g.price.bronze > 0).toBe(g.item.tier > tierOfLine(l));
      }
      const all = g2.reduce((n, g) => n + g.price.scrap, 0) / rideScrap(l); expect(all).toBeGreaterThan(1.9); expect(all).toBeLessThan(4.6);
      expect(new Set(g2.map((g) => (g.kind === "gear" ? g.item.slot : g.kind === "supply" ? g.id : g.gives))).size).toBe(6);
    }
  });
});
describe("one day", () => {
  it("the stock is the same all day, for the same save, and changes with the day and the save", () => {
    const s = at(9), a = JSON.stringify(stockOf(s, shopOn(s, D))); applyChange(s, NO_HALL, "shopOpen", [], NOW);
    s.lineOpen = 14; s.depot.workshop = 8; s.scrap = 3; s.nextItem = 77; Act.equip(s, 4); expect(JSON.stringify(stockOf(s, shopOn(s, D)))).toBe(a);
    const b = at(9); expect(JSON.stringify(stockOf(b, shopOn(b, D)))).toBe(a); expect(JSON.stringify(stockOf(b, shopOn(b, "2026-12-29")))).not.toBe(a); const c = at(9, 6); expect(JSON.stringify(stockOf(c, shopOn(c, D)))).not.toBe(a);
  });
  it("each thing sells once, what you get is what was shown, and a refusal changes nothing", () => {
    const s = at(9), g = stockOf(s, shopOn(s, D)); for (let i = 0; i < 6; i++) { expect(buy(s, i)).toBe(""); const was = JSON.stringify(s); expect(buy(s, i)).not.toBe(""); expect(JSON.stringify(s)).toBe(was); }
    const shown = g.filter((x) => x.kind === "gear").map((x) => x.kind === "gear" && x.item), got = s.items.slice(-2); got.forEach((it, i) => { const { id, ...rest } = it, { id: look, ...want } = shown[i] as typeof it; expect(rest).toEqual(want); expect(id % 4).toBe(look); }); expect(new Set(s.items.map((i) => i.id)).size).toBe(s.items.length);
    const poor = at(9); poor.scrap = 0; const was = JSON.stringify(poor); expect(buy(poor, 0)).toMatch(/more scrap/); for (const r of ["", "x", `${D}.0.6`, `${D}.0.-1`, `${D}.1.0`, "2026-12-27.0.0", `${D}.0.0.1`, `${D}.0.0x`]) expect(applyChange(poor, NO_HALL, "shopBuy", [r], NOW)).toMatch(/New stock/); expect(JSON.stringify(poor)).toBe(was);
  });
  it("one restock a day, with new things on every shelf that can differ", () => {
    const s = at(9), a = stockOf(s, shopOn(s, D)); buy(s, 0); expect(swap(s)).toBe(""); const b = stockOf(s, s.shop), packs = (l: typeof a) => l.flatMap((g) => (g.kind === "supply" ? [g.id] : [])); expect(packs(a).some((x) => packs(b).includes(x))).toBe(false);
    expect(buy(s, 0)).toBe(""); expect(swap(s)).toMatch(/One restock/); expect(swap(s, NOW + DAY)).toBe(""); expect(s.shop.sold).toEqual([]);
  });
});
describe("saves", () => {
  it("older saves load with an empty shop, broken ones are mended", () => {
    const s = at(9), o = JSON.parse(JSON.stringify(s)); delete o.shop; expect(loadSave(JSON.stringify(o))!.shop).toEqual(newShop());
    buy(s, 2); expect(loadSave(JSON.stringify(s))!.shop).toEqual(s.shop);
    for (const bad of [null, 5, [], { day: 4 }, { day: D, weak: "nose" }, { kit: "meal" }]) expect(readShop(bad)).toEqual(newShop()); expect(readShop({ ...s.shop, line: 900, turn: 9, sold: [1, 1, 7, "2"], kit: ["meal", "gun", "meal"] })).toMatchObject({ line: 30, turn: 1, sold: [1], kit: ["meal"] });
  });
  it("a save that shopped moves online whole", () => {
    const s = newSave(8, "Mover", NOW - 3 * DAY); s.stats.runs = 3; s.lineOpen = 3; s.scrap = 900; for (let d = 0; d < 4; d++) { s.bronze = 60; buy(s, 0, NOW + (d - 3) * DAY); buy(s, 1, NOW + (d - 3) * DAY); swap(s, NOW + (d - 3) * DAY); buy(s, 1, NOW + (d - 3) * DAY); } s.scrap = Math.min(s.scrap, 100); s.shop.kit = ["meal"];
    const n = s.items.length, r = moveSave(s, newSave(9, "Own", NOW), NOW)!; expect(r.trimmed).toBe(false); expect(r.save.items.length).toBe(n); expect(r.save.nextItem).toBe(s.nextItem); expect(r.save.shop).toEqual({ ...newShop(), kit: ["meal"] });
  });
});
describe("supplies", () => {
  const packed = () => { const s = at(31); s.shop.kit = SUPPLIES.map((x) => x.id); return s; };
  it("work on the next line ride, leave Power and pay alone, and are used up when it ends", () => {
    const s = packed(), bare = at(31), a = startRun(bare, { mode: "line", level: 9, now: NOW, seed: 4 }), r = startRun(s, { mode: "line", level: 9, now: NOW, seed: 4 });
    expect(r.stats.hp).toBeCloseTo(a.stats.hp * 1.1); expect(r.stats.gadget).toBe(a.stats.gadget + 1); expect(r.rerolls).toBe(a.rerolls + 1); expect(r.heal).toBeCloseTo(a.heal + 0.1); expect(r.stats.bellCd).toBeLessThan(a.stats.bellCd); expect(r.stats.run).toBeGreaterThan(a.stats.run); expect(r.power).toBe(a.power); expect(r.offers).toEqual(a.offers); expect(power(s)).toBe(power(bare)); expect(computeStats(s)).toEqual(computeStats(bare));
    expect(s.shop.kit.length).toBe(6); s.shop.kit = ["meal", "oil"]; const q = startRun(s, { mode: "line", level: 9, now: NOW, seed: 4 }); s.shop.kit = ["meal", "oil", "soles"]; applyResult(q, fakeZone(pickOffer(q, 0), "lose")); bank(s, q); expect(s.shop.kit).toEqual(["soles"]);
  });
  it("never reach a contest, a board or any other ride", () => {
    for (const mode of ["daily", "weekly", "night", "deep", "single"] as Mode[]) { const s = packed(), r = startRun(s, { mode, now: NOW, seed: 4 }); expect(r).toEqual(startRun(at(31), { mode, now: NOW, seed: 4 })); while (!r.over) applyResult(r, fakeZone(pickOffer(r, 0))); bank(s, r); expect(s.shop.kit.length).toBe(6); }
  });
});
describe("the server", () => {
  it("makes a purchase from its own record and clock, the same as the phone", async () => {
    let now = NOW; const store = new MemoryStore(), c: Ctx = { store, replay, now: () => now, version: GAME_VERSION }, call = (token: string, path: string, body: unknown) => handle(c, { method: "POST", path, token, ip: "a", body });
    const a = (await call("", "/account", { name: "Ada" })).body as { id: string; token: string }, p = store.players.get(a.id)!; p.save.scrap = 2000; const mine: Save = JSON.parse(JSON.stringify(p.save)), act = (name: string, ...args: unknown[]) => call(a.token, "/act", { do: name, args });
    expect((await act("shopOpen", "2030-01-01")).status).toBe(200); expect(store.players.get(a.id)!.save.shop.day).toBe(D);
    const phone = new LocalProvider({ get: () => null, set() {} }, "k", () => now); await phone.change(mine, NO_HALL, "shopOpen"); const g = stockOf(mine, mine.shop), i = g[0].price.bronze ? 1 : 0;
    for (const k of [i, 2, 4]) { const r = await act("shopBuy", refOf(mine.shop, k)); expect(await phone.change(mine, NO_HALL, "shopBuy", refOf(mine.shop, k))).toEqual(g[k].price.bronze ? expect.stringMatching(/bronze/) : ""); if (r.status === 200) expect((r.body as { save: Save }).save).toEqual(mine); }
    expect((await act("shopBuy", refOf(mine.shop, 2))).status).toBe(400); expect((await act("shopBuy", "2026-12-29.0.3")).status).toBe(400); expect((await act("shopBuy", `${D}.1.3`)).status).toBe(400);
    const kit = store.players.get(a.id)!.save.shop.kit; expect(kit.length).toBe(1); const daily = (await call(a.token, "/run/start", { mode: "daily" })).body as { run: Run }; expect(daily.run.pack).toBeUndefined();
    const t = (await call(a.token, "/run/start", { mode: "line", level: 1 })).body as { ticket: string; run: Run }; expect(t.run.pack).toEqual(kit); now += 8e5; const done = await call(a.token, "/run/submit", { ticket: t.ticket, picked: [0], inputs: ["lose"] }); expect(done.status).toBe(200); expect((done.body as { save: Save }).save.shop.kit).toEqual([]);
    now += DAY; expect((await act("shopBuy", `${D}.0.3`)).body).toEqual({ why: "New stock has come in. Take another look" });
  });
});
describe("the screen", () => {
  const setup = () => { const root = document.createElement("div"); document.body.replaceChildren(root); const save = at(9); save.scrap = 5000; save.stats.runs = 3; const said: string[] = [], went: unknown[] = [];
    const app = { save, provider: new LocalProvider({ get: () => null, set() {} }, "k", () => NOW), guild: null, hall: NO_HALL, now: () => NOW, go: (...a: unknown[]) => void went.push(a), play() {}, persist() {}, async reload() {}, toast: (t: string) => void said.push(t) } as unknown as App;
    const click = async (r: RegExp) => { const b = [...root.querySelectorAll("button")].find((x) => r.test(x.getAttribute("aria-label") ?? x.textContent!)); if (!b) throw new Error(`no ${r} in ${root.textContent}`); b.click(); await new Promise((f) => setTimeout(f, 5)); }; return { root, app, save, said, went, click }; };
  it("buys, says so, compares, restocks after asking, and uses plain words", async () => {
    const { root, app, save, said, went, click } = setup(); mountShop(root, app); await new Promise((f) => setTimeout(f, 5)); expect(save.shop.day).toBe(D); expect(root.querySelectorAll(".till").length).toBe(6);
    await click(/^Compare/); expect(root.querySelector(".cmp")!.textContent).toContain("This one"); const had = save.scrap, g = stockOf(save, save.shop); await click(/^Buy/); expect(save.scrap).toBe(had - g[0].price.scrap); expect(said.at(-1)).toContain("in your bag"); await click(/^See .* in your gear/); expect(went.at(-1)).toEqual(["item", save.items.at(-1)!.id]);
    for (let i = 0; i < 5; i++) await click(/^Buy/); expect(root.querySelectorAll(".till").length).toBe(0); expect(root.textContent).toContain("Packed"); await click(/^See other stock/); expect(save.shop.turn).toBe(0); await click(/^Swap it/); expect(save.shop.turn).toBe(1); expect(root.textContent).toMatch(/New stock comes at \d+(:\d\d)? [AP]M/); expect(root.textContent).not.toMatch(/[—–!]/);
    save.scrap = 0; mountShop(root, app); expect([...root.querySelectorAll<HTMLButtonElement>(".till")].every((b) => b.disabled)).toBe(true); expect(root.textContent).toContain("scrap short");
  });
  it("opens from one card in the depot, after the first ride", async () => { const { root, app, save, went, click } = setup(); mountDepot(root, app); expect(root.textContent).toContain("New stock"); const o = bestOffer(app)!; expect(root.querySelector(".offer")!.textContent).toContain(goodName(o.good)); if (o.up > 0) expect(root.querySelector(".offer")!.textContent).toContain("Power"); await click(/^.*Scrap shop/); expect(went).toEqual([["shop"]]); save.stats.runs = 0; mountDepot(root, app); expect(root.querySelector(".shopway")).toBeNull(); });
});
