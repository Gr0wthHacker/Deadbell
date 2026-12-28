// @vitest-environment jsdom
/** The store, the season line and the wardrobe: nothing can be bought while there is no shop, everything else works, and none of it stands in the way of a ride. */
import { readFileSync } from "node:fs";
import { beforeEach, describe, expect, it } from "vitest";
import { LocalProvider, OFFLINE } from "../src/core/boards";
import { TITLES } from "../src/core/events";
import { addPoints, bought, dueSteps, FREE, give, LIMITS, LOOK, LOOKS, onShelf, owns, PACK, PAID, scrapFor, SEASON_ID, SHELVES, STEP, STEPS } from "../src/core/looks";
import { newSave, NO_HALL } from "../src/core/meta";
import { applyResult, bank, pickOffer, startRun } from "../src/core/route";
import { explain, lookFrom, stepOf } from "../src/ui/explain";
import { mount, mountHaul, mountRoute, type App, type ScreenId } from "../src/ui/screens/index";
import { progress } from "../src/ui/screens/season";
import { NOTICE, TRACKS } from "../src/ui/screens/store";
import { fakeZone } from "./meta_fake";

const NOW = Date.UTC(2026, 11, 28, 12), wait = (ms = 5) => new Promise((r) => setTimeout(r, ms));
let root: HTMLElement, app: App & { said: string[]; at: ScreenId }, seen: unknown[];
const stage = () => ({ view: (v: string, o?: { look?: string; ringer?: string }) => void seen.push([v, o?.look ?? "", o?.ringer ?? ""]), at: () => null, onPick: null, spin() {}, play() {} });
beforeEach(() => {
  seen = []; const save = newSave(3, "Jack"), m = new Map<string, string>(); save.stats.runs = 4; save.lineOpen = 9; root = document.createElement("div"); document.body.replaceChildren(root); document.documentElement.classList.add("still");
  app = { save, provider: new LocalProvider({ get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }), guild: null, hall: NO_HALL, said: [], at: "home", shop: null, now: () => NOW, go(id: ScreenId, arg?: unknown) { app.at = id; mount(root, app, id, arg); }, play() {}, persist() {}, async reload() {}, toast(t: string) { app.said.push(t); }, stage: stage() } as unknown as typeof app;
});
const say = (b: Element) => b.getAttribute("aria-label") ?? b.textContent!, buttons = () => [...root.querySelectorAll("button")], text = () => root.textContent!.replace(/\s+/g, " ");
const btn = (r: RegExp) => { const b = buttons().find((x) => r.test(say(x))); if (!b) throw new Error(`no ${r} in ${buttons().map(say).join(" | ")}`); return b; };
const click = async (r: RegExp) => { const b = btn(r); expect(b.disabled, say(b)).toBe(false); b.click(); await wait(); };

describe("while there is no shop", () => {
  it("every look shows both prices, scrap as the button and money as words, and no money can be spent", async () => {
    const all = SHELVES.flatMap((x) => onShelf(x.id)).filter((l) => l.cents); expect(all.length).toBe(LOOKS.filter((l) => scrapFor(l)).length); app.save.scrap = 12300;
    for (const l of all) {
      app.go("store", { look: l.id }); const k = scrapFor(l).toLocaleString("en-US"), b = btn(new RegExp(`^Buy ${l.name} for ${k} scrap$`)); expect(b.disabled, l.id).toBe(false); expect(root.querySelector(".mk-later")!.textContent).toBe(`$${(l.cents! / 100).toFixed(2)} opens with the store version`); expect(root.querySelectorAll(".scr .main").length, l.id).toBe(1); expect(buttons().some((x) => /^Buy .*\$/.test(say(x)))).toBe(false);
      expect(btn(new RegExp(`^${l.name}, ${k} scrap or \\$`)).classList.contains("sel"), l.id).toBe(true); expect((seen.at(-1) as string[])[1]).toBe(l.id);
    }
    for (const id of [SEASON_ID, "supporter"]) {
      app.go("store", { look: id }); const l = LOOK[id], price = btn(new RegExp(`^${l.name}, \\$[\\d.]+\\. Not on sale yet$`)); expect(price.disabled, id).toBe(true); expect(price.textContent).toBe(`$${(l.cents! / 100).toFixed(2)}`); expect(price.parentElement!.querySelector("p")!.textContent).toBe("Not on sale yet");
      expect(text().split(NOTICE).length, id).toBe(2); expect(buttons().some((b) => /^Buy /.test(say(b)))).toBe(false); price.click(); await wait(); if (l.kind !== "pack" && l.kind !== "season") expect(seen.at(-1)).toEqual(["fitting", id, l.ringer ?? ""]);
    }
    expect(app.save.cosmetics.owned).toEqual([]); expect(app.save.cosmetics.spend!.list).toEqual([]);
  });
  it("coats stand by Ringer with the usual one first, and a tap shows it", async () => {
    app.go("store", { shelf: "outfit" }); const tags = () => [...root.querySelectorAll(".mk-item:not(.lord)")].map(say); expect(tags()).toEqual(["Usual coat, Worn", "Harbor watch, 5,000 scrap or $2.99", "Bandmaster, 5,000 scrap or $3.99"]); await click(/^Odell$/); expect(tags()).toEqual(["Usual coat, Worn", "Closing night, 5,000 scrap or $3.99", "Deep diver, 5,000 scrap or $3.99"]);
    await click(/^Deep diver/); expect(seen.at(-1)).toEqual(["fitting", "odell_diver", "odell"]); expect(root.querySelector(".mk-counter h2")!.textContent).toContain("Deep diver"); expect(btn(/^Deep diver, 5,000 scrap or \$3\.99$/).getAttribute("aria-pressed")).toBe("true"); await click(/^Usual coat/); expect(seen.at(-1)).toEqual(["fitting", "", "odell"]);
  });
  it("has no tricks: no crossed-out prices, clocks, badges or boxes", async () => {
    for (const x of ["lord", "outfit", "gun", "bell", "tram", "decor", "people", "season"]) { app.go("store", { shelf: x }); expect(root.querySelector("s,del,.dot,.main.go")).toBeNull(); expect(text()).not.toMatch(/sale ends|left\b|was \$|save \d|% off|best value|popular|limited|hurry|mystery|only today/i); }
    app.go("season"); expect(text()).not.toMatch(/ends|days left|hurry|last chance/i);
  });
});
describe("with scrap", () => {
  it("asks once, with a way back, then hands it over, shown and one tap from worn", async () => {
    app.save.scrap = 12300; let cheers = 0; app.stage = { ...stage(), play: (k: string) => void (k === "cheer" && cheers++) } as never; app.go("store", { look: "lord_tide" }); await click(/^Wren$/); expect(seen.at(-1)).toEqual(["fitting", "lord_tide", "wren"]); await click(/^Buy Tide Lord for 10,000 scrap$/); expect(app.save.scrap).toBe(12300);
    const q = root.querySelector("[role=alertdialog]")!; expect(q.textContent).toMatch(/^Spend 10,000 scrap on Tide Lord\?You have 12,300\. The same scrap is \d+ levels for your gear\./); expect(document.activeElement!.textContent).toBe("Not now"); expect(root.querySelector(".sure .acts button:last-child")!.textContent).toBe("Not now"); await click(/^Not now$/); expect(root.querySelector("[role=alertdialog]")).toBeNull(); expect(app.save.scrap).toBe(12300); expect(app.save.cosmetics.owned).toEqual([]); expect(say(document.activeElement!)).toBe("Buy Tide Lord for 10,000 scrap");
    await click(/^Buy Tide Lord/); await click(/^Spend it$/); expect(app.save.scrap).toBe(2300); expect(owns(app.save, "lord_tide")).toBe(true); expect(app.said).toEqual(["Tide Lord is yours"]); expect(cheers).toBe(1); expect(seen.at(-1)).toEqual(["fitting", "lord_tide", "wren"]); const w = btn(/^Wear Tide Lord$/); expect(w.classList.contains("main")).toBe(true); expect(document.activeElement).toBe(w); await click(/^Wear Tide Lord$/); expect(app.save.cosmetics.outfit).toEqual({ wren: "lord_tide" }); await click(/^Mara$/); expect(btn(/^Wear Tide Lord$/)).toBeTruthy();
  });
  it("says how far off it is, and offers nothing else", () => { app.save.scrap = 2860; app.go("store", { look: "mara_harbor" }); const b = btn(/^Harbor watch, 5,000 scrap\. Needs 2,140 more scrap$/); expect(b.disabled).toBe(true); expect(text()).toMatch(/2,140 more scrap, about \d+ rides/); app.save.scrap = 4999; app.go("store", { look: "mara_harbor" }); expect(text()).toContain("1 more scrap, about 1 ride"); });
  it("Lords stand as whole sets, and the two earned ones say how and how far", () => { app.save.scrap = 1e6; app.go("store"); const sets = [...root.querySelectorAll(".mk-set")]; expect(sets.length).toBe(6); for (const x of sets) expect(x.querySelectorAll(".mk-item.lord").length).toBe(4); app.go("store", { look: "lord_dawn" }); expect(root.querySelector(".mk-counter")!.textContent).toMatch(/Finish line 25.*8 of 25/); expect(buttons().some((b) => /^Buy /.test(say(b)))).toBe(false); expect(btn(/^Dawn Lord, Earned$/).textContent).not.toMatch(/\d/); });
  it("a refusal is said, takes nothing and shows the price again", async () => { app.save.scrap = 9000; app.provider.change = async () => OFFLINE; app.go("store", { look: "bell_ship" }); await click(/^Buy Ship's bell/); await click(/^Spend it$/); expect(app.said).toEqual([OFFLINE]); expect(app.save.scrap).toBe(9000); expect(btn(/^Buy Ship's bell/).disabled).toBe(false); });
  it("the two people have a price in money alone, and lead to their free ride", async () => { app.save.scrap = 1e6; app.go("store", { shelf: "people" }); expect(text()).toContain("Not stronger than anyone else"); expect(text()).toContain("$4.99 Not on sale yet"); expect(buttons().some((b) => /^Buy |scrap/.test(say(b)))).toBe(false); await click(/^Cass, \$4\.99$/); expect(seen.at(-1)).toEqual(["fitting", "", "cass"]); await click(/^Try Cass for one ride$/); expect(app.at).toBe("ringers"); });
});
it("with a shop the button buys, and the monthly limit is kept", async () => {
  app.shop = { price: () => "£1", async buy(id) { bought(app.save, id, NOW); return ""; } }; app.go("store", { look: "bell_glass" }); expect(text()).not.toContain(NOTICE); await click(/^Buy Glass bell for £1$/); expect(app.save.cosmetics.owned).toContain("bell_glass"); await click(/^Wear Glass bell/); expect(app.save.cosmetics.bell).toBe("bell_glass");
  app.save.cosmetics.spend!.limit = 0; app.go("store", { look: "bell_ship" }); expect(btn(/^Ship's bell, £1\. Buying is switched off/).disabled).toBe(true);
});
describe("the supporter pack", () => {
  it("lists every single thing in it, with what each costs alone", () => {
    app.go("store", { look: "supporter" }); const rows = [...root.querySelectorAll(".mk-line")]; expect(rows.length).toBe(PACK.length); PACK.forEach((id, i) => { const l = LOOK[id], t = rows[i].textContent!; expect(t.toLowerCase()).toContain(l.name.toLowerCase()); expect(t).toContain(l.cents ? `$${(l.cents / 100).toFixed(2)} or 5,000 scrap on its own` : "Only in this pack"); expect(rows[i].querySelector(".lk")).not.toBeNull(); });
    const names = [...root.querySelectorAll(".mk-music li b")].map((x) => x.textContent); expect(names).toEqual(TRACKS.map((t) => t[1])); expect(root.querySelectorAll(".mk-music li button").length).toBe(0); for (const [f] of TRACKS) expect(readFileSync(`public/assets/audio/${f}.mp3`).length).toBeGreaterThan(1000);
  });
  it("its music plays only when it is owned", async () => { const got: (string | null)[] = []; app.music = (t) => void got.push(t); app.go("store", { look: "supporter" }); expect(root.querySelector(".mk-music button")).toBeNull(); give(app.save, "supporter"); app.go("store", { look: "supporter" }); await click(/^Play End of the line/); await click(/^Play Lights out/); await click(/^Stop Lights out/); expect(got).toEqual(["mus_boss", "mus_defeat", null]); });
  it("has one card in the store and one at the end of the scrap shop", () => { app.go("store"); expect(root.querySelectorAll(".mk-pack").length).toBe(1); app.go("shop"); const all = [...root.querySelectorAll(".scr > :not(.nav)")]; expect(all.at(-1)!.classList.contains("mk-pack")).toBe(true); expect(root.querySelectorAll(".mk-pack").length).toBe(1); give(app.save, "supporter"); app.go("shop"); expect(root.querySelector(".mk-pack")).toBeNull(); });
  it("Back leads to the screen it was opened from", async () => { app.go("shop"); await click(/^Supporter pack/); expect(app.at).toBe("store"); await click(/^Close$/); expect(app.at).toBe("shop"); app.go("store", { from: "depot" }); await click(/^Supporter pack/); await click(/^Close$/); await click(/^Back$/); expect(app.at).toBe("depot"); });
});
describe("wearing", () => {
  it("owned looks go on and come off, from the store and the wardrobe", async () => {
    const c = app.save.cosmetics; for (const id of ["mara_harbor", "bell_ship", "tram_night", "trail_moth", "plate_tin", "title:m_owl", "hall_lamps"]) give(app.save, id);
    app.go("store", { look: "mara_harbor" }); await click(/^Wear Harbor watch/); expect(c.outfit.mara).toBe("mara_harbor"); await click(/^Take off Harbor watch/); expect(c.outfit.mara).toBeUndefined();
    app.go("wardrobe"); expect(root.querySelectorAll(".wd-rack").length).toBe(7); expect(root.querySelectorAll(".mk-item").length).toBe(7); expect(root.querySelector(".mk-faces")).toBeNull();
    for (const [r, v] of [["Harbor watch", () => c.outfit.mara], ["Ship's bell", () => c.bell], ["Night mail", () => c.tram], ["Moths", () => c.trail], ["Tin plate", () => c.plate], ["Night Owl", () => c.title]] as [string, () => string][]) { await click(new RegExp(`^Wear ${r}`)); expect(v(), r).toBeTruthy(); expect(btn(new RegExp(`^Take off ${r}`)).classList.contains("on")).toBe(true); await click(new RegExp(`^Take off ${r}`)); expect(v() || "", r).toBe(""); }
    await click(/^Put up Lamplit/); expect(c.decor).toEqual(["hall_lamps"]); await click(/^Take down Lamplit/); expect(c.decor).toEqual([]);
  });
  it("a Lord outfit goes on whoever is chosen, and a finish on every gun", async () => { const c = app.save.cosmetics; app.save.ringersOwned = ["mara", "wren"]; give(app.save, "lord_storm"); give(app.save, "gun_storm"); app.go("wardrobe"); expect(root.querySelectorAll(".mk-faces button").length).toBe(2); await click(/^Wren$/); await click(/^Wear Storm Lord$/); expect(c.outfit).toEqual({ wren: "lord_storm" }); await click(/^Mara$/); await click(/^Wear Storm Lord$/); expect(c.outfit).toEqual({ wren: "lord_storm", mara: "lord_storm" }); await click(/^Take off Storm Lord$/); expect(c.outfit).toEqual({ wren: "lord_storm" }); await click(/^Wear Storm Lord's arms$/); expect(c.gun).toBe("gun_storm"); });
  it("a refusal changes nothing and is said", async () => { give(app.save, "bell_ship"); app.provider.change = async () => OFFLINE; app.go("wardrobe"); await click(/^Wear Ship/); expect(app.save.cosmetics.bell).toBe(""); expect(app.said).toEqual([OFFLINE]); });
  it("earned titles hang there too, and an empty wardrobe says where the first looks come from", async () => { app.go("wardrobe"); expect(text()).toContain("The first looks are free"); for (const n of [1, 3, 6]) expect(text()).toContain(LOOK[FREE[n]].name); await click(/^See the season line/); expect(app.at).toBe("season"); app.save.cosmetics.owned.push("title:daily"); app.go("wardrobe"); await click(new RegExp(`^Wear ${TITLES.daily.name}`)); expect(app.save.cosmetics.title).toBe("daily"); });
  it("stands beside the free ones: coats by the Ringers, bells by the bell, paint in the depot", async () => {
    give(app.save, "mara_harbor"); give(app.save, "bell_cow"); app.go("ringers"); await click(/^Wear: Harbor watch/); expect(app.save.cosmetics.outfit.mara).toBe("mara_harbor"); await click(/^Wear: Usual coat/); expect(app.save.cosmetics.outfit.mara).toBeUndefined(); await click(/^Bandmaster, see it in the store/); expect([app.at, root.querySelector(".mk-counter h2")!.textContent!.slice(0, 10)]).toEqual(["store", "Bandmaster"]); await click(/^Back$/); expect(app.at).toBe("ringers");
    app.go("item", app.save.equipped.bell); await click(/^Worn|^Wear: Cowbell/); expect(app.save.cosmetics.bell).toBe("bell_cow"); await click(/^Use: the usual one/); expect(app.save.cosmetics.bell).toBe(""); app.go("depot"); await click(/^Night mail, see it/); expect(app.at).toBe("store");
  });
  it("the hall room it dresses offers it", async () => { await app.provider.act(app.save, { a: "create", name: "Night Ferry" }, NOW); app.guild = await app.provider.guild(app.save, NOW); app.go("guild"); await click(/^Armory/); expect(text()).toContain("Lamplit armory"); give(app.save, "hall_lamps"); await click(/^Close$/); await click(/^Armory/); await click(/^Put up Lamplit/); expect(app.save.cosmetics.decor).toEqual(["hall_lamps"]); await click(/^Close$/); await click(/^Kitchen/); expect(root.querySelector(".lr-room")).toBeNull(); });
});
describe("the season line", () => {
  it("shows both rows on every step, and says how points come", () => { addPoints(app.save, 6 * STEP + 40); app.go("season"); expect(root.querySelectorAll(".sl-row").length).toBe(STEPS); expect(root.querySelectorAll(".sl-tick.withline").length).toBe(PAID.length); expect(root.querySelectorAll(".sl-tick.free").length).toBe(Object.keys(FREE).length); expect(text()).toContain("40 of 60 to step 7"); expect(text()).toMatch(/10 points for a cleared stop, 20 more for a finished line, 5 for any ride/); expect(text()).toContain("This line never closes"); expect(progress(STEP * STEPS)).toBe("You have reached every step"); expect(text().split(NOTICE).length).toBe(2); });
  it("free steps collect one by one, without the line", async () => { addPoints(app.save, 6 * STEP); app.go("season"); expect(buttons().filter((b) => /^Collect (?!all)/.test(say(b))).length).toBe(3); await click(/^Collect Tin plate/); expect(app.save.cosmetics.owned).toEqual(["plate_tin"]); expect(app.said).toEqual(["Tin plate is in your wardrobe"]); expect(root.querySelector('[data-step="free3"]')!.textContent).toContain("Yours"); });
  it("Collect all takes everything that is due in both rows", async () => { give(app.save, SEASON_ID); addPoints(app.save, 8 * STEP); const n = dueSteps(app.save).length; app.go("season"); await click(new RegExp(`^Collect all ${n}$`)); await wait(30); expect(dueSteps(app.save)).toEqual([]); expect(app.save.cosmetics.owned.length).toBe(n + 1); expect(app.said).toEqual([`${n} looks are in your wardrobe`]); expect(buttons().some((b) => /^Collect/.test(say(b)))).toBe(false); });
  it("a look opens big, can be collected and worn there, and Close goes back", async () => { addPoints(app.save, 8 * STEP); app.go("season"); await click(/^Step 8, free: Mara in gold/); expect(seen.at(-1)).toEqual(["fitting", "mara_gold", "mara"]); await click(/^Collect$/); await click(/^Wear Mara in gold/); expect(app.save.cosmetics.outfit.mara).toBe("mara_gold"); await click(/^Look after/); expect(text()).toContain("180 points away"); await click(/^Close$/); expect(root.querySelector(".sl-list")).not.toBeNull(); await click(/^Step 5, season line/); expect(text()).toContain("Comes with the season line"); });
  it("has a card in Contests with both rows", async () => { app.go("events"); await wait(); const c = root.querySelector(".sl-card")!; expect(c.querySelectorAll(".sl-peekrow.free .lk").length).toBe(3); expect(c.querySelectorAll(".sl-peekrow.withline .lk").length).toBe(3); expect(c.querySelector(".dot")).toBeNull(); await click(/^See the line$/); expect(app.at).toBe("season"); await click(/^Back$/); expect(app.at).toBe("events"); });
});
describe("where it never stands", () => {
  const WORDS = /\bstore\b|supporter|season line|night market|\$\d|wardrobe/i, ride = (zones: string[]) => { const run = startRun(app.save, { mode: "line", now: NOW, seed: 7 }); for (const z of zones) { pickOffer(run, 0); applyResult(run, fakeZone({ spec: run.current!.spec, finds: run.finds, level: run.lv, rerolls: run.rerolls, weapons: run.weapons, bell: run.bell, gadget: run.gadget } as any, z)); } return run; };
  it("not on the route, the results, or screens opened from them", async () => {
    const mid = ride(["win"]); mountRoute(root, app, mid, () => {}, () => {}); expect(text()).not.toMatch(WORDS); const run = ride(["win", "lose"]), haul = bank(app.save, run); mountHaul(root, app, run, haul, () => {}); await wait(20); expect(text()).not.toMatch(WORDS);
    const host = document.createElement("div"); const over = document.createElement("div"); over.className = "over1"; over.append(host); document.body.append(over); for (const id of ["gear", "shop", "depot", "ringers"] as ScreenId[]) { mount(host, app, id); expect([id, WORDS.exec(host.textContent!)?.[0]]).toEqual([id, undefined]); }
  });
  it("puts no mark on a tab, however much is due", () => { app.go("home"); const dots = () => root.querySelectorAll(".nav .dot").length, was = dots(); addPoints(app.save, 1800); give(app.save, "bell_ship"); app.go("home"); expect(dots()).toBe(was); app.go("events"); expect(root.querySelectorAll(".sl-card .dot").length).toBe(0); });
  it("not before the first ride", () => { app.save.stats.runs = 0; for (const id of ["home", "ringers", "depot", "shop", "profile"] as ScreenId[]) { app.go(id); expect([id, /\bstore\b|supporter/i.exec(text())?.[0]]).toEqual([id, undefined]); } });
});
it("the monthly limit is chosen in Settings and saved", async () => {
  app.go("settings"); expect(text()).toContain("Spent this month: $0.00"); expect(root.querySelectorAll(".limits button").length).toBe(LIMITS.length); expect(btn(/^\$30$/).getAttribute("aria-pressed")).toBe("true"); await click(/^Nothing, switch buying off/); expect(app.save.cosmetics.spend!.limit).toBe(0); await click(/^No limit/); expect(app.save.cosmetics.spend!.limit).toBeNull(); await click(/^\$5$/); expect(app.save.cosmetics.spend!.limit).toBe(500); expect(btn(/^\$5$/).getAttribute("aria-pressed")).toBe("true"); bought(app.save, "bell_ship", NOW); app.go("settings"); expect(text()).toContain("Spent this month: $0.99");
});
describe("name plates", () => {
  const css = readFileSync("src/ui/look-store.css", "utf8"), lum = (h: string) => { const [r, g, b] = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)); return 0.2126 * r + 0.7152 * g + 0.0722 * b; }, ratio = (a: string, b: string) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  it("every one is drawn and can be read", () => { for (const l of LOOKS.filter((x) => x.kind === "plate")) { const m = new RegExp(`\\.np-${l.id.slice(6)} \\{ --pi: (#\\w{6}); --pa: (#\\w{6}); --pb: (#\\w{6});`).exec(css); expect(m, l.id).not.toBeNull(); expect(ratio(m![1], m![2]), l.id).toBeGreaterThan(4.5); expect(ratio(m![1], m![3]), l.id).toBeGreaterThan(4.5); } expect(css).toMatch(/\.still[^{]*\.np-neon \.flick \{ animation: none/); });
  it("stand behind your name on the profile and home", () => { give(app.save, "plate_neon"); app.save.cosmetics.plate = "plate_neon"; for (const id of ["profile", "home"] as ScreenId[]) { app.go(id); expect(root.querySelector(".np-neon")!.textContent, id).toBe("Jack"); } });
});
it("every look says where it comes from, and no words are out of place", async () => {
  expect(stepOf("mara_gold")).toEqual({ n: 8, free: true }); expect(stepOf("bell_ship")).toBeNull(); expect(lookFrom("plate_gold")).toBe("The supporter pack"); expect(lookFrom("mara_harbor")).toBe("The store, or in the supporter pack"); for (const l of LOOKS) if (l.kind !== "title" && l.kind !== "season") expect(explain(`look:${l.id}`), l.id).not.toBeNull();
  give(app.save, "supporter"); addPoints(app.save, 500); for (const [id, arg] of [["store"], ["store", { look: "supporter" }], ["store", { shelf: "season" }], ["store", { shelf: "people" }], ["store", { shelf: "outfit" }], ["store", { look: "lord_hollow" }], ["store", { look: "gun_tide" }], ["season"], ["season", { look: { row: "paid", n: 10 } }], ["wardrobe"]] as [ScreenId, unknown?][]) { app.go(id, arg); expect([id, /[—–!]|undefined|NaN|\[object/.exec(text())?.[0]]).toEqual([id, undefined]); for (const x of root.querySelectorAll<HTMLElement>("[data-why],[data-hint]")) expect(explain(x.dataset.why ?? x.dataset.hint!), x.outerHTML).not.toBeNull(); }
});
