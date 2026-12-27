import { describe, expect, it } from "vitest";
import { bookBonus, bookFrom, BOOK_BONUS, ENTRIES, EVENT_IDS, holdBook, PAGES, stampsDue, stampsHeld, STAMPS, standing, ENTRY } from "../src/core/book";
import { applyChange } from "../src/core/boards";
import { FOE_IDS, FOES, ROUTE_JOBS } from "../src/core/data";
import { TITLES } from "../src/core/events";
import { FINDS } from "../src/core/finds";
import { landCost, LANDMARKS, LAND_LINE, LAND_MAX, plateOf } from "../src/core/landmarks";
import { computeStats, exportSave, findRerolls, helperSlots, importSave, loadSave, newSave, NO_HALL, power, routeSwaps, type Save } from "../src/core/meta";
import { applyResult, bank, pickOffer, startRun } from "../src/core/route";
import { STREET_IDS } from "../src/core/street";
import { moveSave } from "../server/move";
import { simulate } from "../tools/power_sim";
import { fakeZone } from "./meta_fake";

const NOW = Date.UTC(2026, 11, 28, 12), take = (s: Save, name: string, ...a: string[]) => applyChange(s, NO_HALL, name, a);
const ride = (s: Save, extra: object = {}, input = "win") => { const r = startRun(s, { mode: "single", now: NOW, level: 4 }); applyResult(r, { ...fakeZone(pickOffer(r, 0), input), ...extra }); return { r, h: bank(s, r) }; };
describe("field book", () => {
  it("covers every foe, find, place and street event, with rising steps", () => {
    expect(EVENT_IDS).toEqual(STREET_IDS); for (const id of FOE_IDS) expect(ENTRY[`foe:${id}`].kind === "boss").toBe(!!FOES[id].boss); expect(ENTRIES.filter((e) => e.kind === "find").length).toBe(FINDS.length); expect(FINDS.length).toBe(42); expect(new Set(ENTRIES.map((e) => e.key)).size).toBe(ENTRIES.length);
    for (const e of ENTRIES) for (let i = 1; i < e.steps.length; i++) expect(e.steps[i]).toBeGreaterThan(e.steps[i - 1]); for (const p of PAGES) expect(TITLES[p.title].name).toBe(p.titleName);
  });
  it("is filled from finished zones, and a find counts once a run", () => {
    const s = newSave(3, "a"); s.lineOpen = 4; const { r } = ride(s, { killsBy: { drifter: 260, slab: 2 }, street: ["crate"], finds: ["softsoles", "keenedge", "longreach"] }), spec = r.played[0].offer.spec;
    expect(s.book.foe).toEqual({ drifter: 260, slab: 2 }); expect(s.book.street).toEqual({ crate: 1 }); expect(s.book.chime).toEqual({ quiet: 1 }); expect(s.book.find.softsoles).toBe(1); expect(s.book.place[spec.biome]).toEqual({ n: 1, best: 5000, jobs: [spec.job] }); expect(s.book.bell.hand).toBe(1);
    const line = startRun(s, { mode: "line", level: 1, now: NOW }); while (!line.over) applyResult(line, fakeZone(pickOffer(line, 0))); bank(s, line); expect(s.book.find.softsoles).toBe(2);
    const t = newSave(3, "a"); ride(t, { killsBy: { drifter: 9 } }, "lose"); expect(t.book.foe.drifter).toBe(9); expect(Object.values(t.book.place)[0]!.n).toBe(0); expect(t.book.bell).toEqual({});
  });
  it("any eight kinds of job fill a place, so new kinds never take a stamp away", () => {
    for (const from of [0, ROUTE_JOBS.length - 8]) { const s = newSave(3, "a"); s.book.place.rows = { n: 20, best: 1, jobs: ROUTE_JOBS.slice(from, from + 7) }; expect(standing(s, ENTRY["jobs:rows"]).reached).toBe(0); s.book.place.rows.jobs = ROUTE_JOBS.slice(from, from + 8); expect(standing(s, ENTRY["jobs:rows"]).reached).toBe(1); expect(loadSave(JSON.stringify(s))!.book.place.rows!.jobs.length).toBe(8); }
    const s = newSave(3, "a"); s.book.place.rows = { n: 20, best: 1, jobs: [...ROUTE_JOBS] }; expect(standing(s, ENTRY["jobs:rows"])).toMatchObject({ reached: 1, next: null });
  });
  it("pays a stamp once, when it is collected, and says how many wait", () => {
    const s = newSave(3, "a"), { h } = ride(s, { killsBy: { drifter: 260 } }); expect(h.stamps).toBe(stampsDue(s)); expect(h.stamps).toBeGreaterThan(1); expect(bookBonus(s)).toBe(0);
    const had = s.bronze; expect(take(s, "stamp")).toBe(""); expect(s.bronze).toBeGreaterThan(had); expect(stampsDue(s)).toBe(0); expect(standing(s, ENTRY["foe:drifter"]).paid).toBe(1); const now = s.bronze; expect(take(s, "stamp")).not.toBe(""); expect(s.bronze).toBe(now); expect(bookBonus(s)).toBeGreaterThan(0);
  });
  it("a full book adds five percent and a title for each page, no more", () => {
    const s = newSave(3, "a"), p = power(s); for (const e of ENTRIES) { const n = e.steps.at(-1)!; const b = s.book as any; if (e.kind === "tool") s.mastery[e.id as "nailer"] = 1e6; else if (e.kind === "place") b.place[e.id] = { n, best: 1, jobs: ["power", "escort", "vault", "cell", "nest", "still", "gather", "hunt"] }; else if (e.kind !== "jobs") b[e.kind === "boss" ? "foe" : e.kind === "pair" || e.kind === "recipe" ? "weld" : e.kind][e.id] = n; }
    const q = power(s); take(s, "stamp"); expect(stampsHeld(s)).toEqual({ have: STAMPS, of: STAMPS }); expect(bookBonus(s)).toBeCloseTo(BOOK_BONUS, 9); expect(power(s) / q).toBeCloseTo(1.05, 2); expect(q).toBeGreaterThanOrEqual(p); expect(s.cosmetics.owned.filter((x) => x.startsWith("title:book_")).length).toBe(6); s.book.paid["foe:drifter"] = 99; s.book.paid.junk = 1e9; expect(bookBonus(s)).toBeLessThanOrEqual(BOOK_BONUS + 1e-9);
  });
  it("gives an old save a book from what it knows, once, and mends a broken one", () => {
    const o: any = newSave(3, "a"); delete o.book; delete o.land; o.stats.kills = 10000; o.lineOpen = 12; o.director.seen = { "b:rows": 20, "b:port": 5, "m:0": 12, "m:4": 13, "j:boss": 8, "j:nest": 2 }; const s = loadSave(JSON.stringify(o))!;
    expect(s.book.foe.drifter).toBeGreaterThan(4000); expect(s.book.foe.slab).toBeGreaterThan(50); expect(s.book.place.rows!.n).toBe(16); expect(s.book.foe.sexton).toBe(1); expect(s.book.find).toEqual({}); expect(importSave(exportSave(s))).toEqual(s); expect(Object.values(s.land).every((n) => n === 0)).toBe(true); expect(bookFrom(newSave(1, "b"))).toEqual(newSave(1, "b").book);
    const bad = loadSave(JSON.stringify({ ...s, book: { foe: { drifter: "x", slab: -4, zed: 9 }, place: { rows: { n: 2.7, jobs: ["power", "nope"] } }, paid: { "foe:slab": 40, no: 3 } }, land: { clock: 99, zed: 4 } }))!; expect(bad.book.foe).toEqual({}); expect(bad.book.place.rows).toEqual({ n: 2, best: 0, jobs: ["power"] }); expect(bad.book.paid).toEqual({ "foe:slab": 3 }); expect(bad.land.clock).toBe(LAND_MAX); expect(loadSave(JSON.stringify({ ...s, book: 5 }))!.book.foe).toEqual({});
  });
  it("an edited book is cut to what its zones could give", () => {
    const s = newSave(3, "a"); s.stats.zones = 10; s.stats.kills = 900; const r = holdBook({ foe: { drifter: 1e9, sexton: 400 }, find: { oiled: 500 }, street: { crate: 900 }, place: { rows: { n: 99, best: 9e9, jobs: [] } }, paid: { "foe:slab": 3, "find:oiled": 2 } }, s);
    expect(r.cut).toBe(true); expect(s.book.foe.drifter).toBeLessThan(1000); expect(s.book.find.oiled).toBe(10); expect(s.book.street.crate).toBe(20); expect(s.book.place.rows!.n).toBe(10); expect(s.book.paid).toEqual({ "find:oiled": 1 });
  });
});
describe("screens", () => {
  it("open on every page, collect with one press and build a stage", async () => {
    const { JSDOM } = await import("jsdom" as string), w = new JSDOM("<!doctype html><body></body>").window; Object.assign(globalThis, { document: w.document, Node: w.Node, HTMLElement: w.HTMLElement }); const { mount } = await import("../src/ui/screens/index"), { LocalProvider } = await import("../src/core/boards");
    const s = newSave(3, "a"), root = document.createElement("div"), said: string[] = []; document.body.append(root); s.lineOpen = 9; s.bronze = s.cores = s.marks = 5000; ride(s, { killsBy: { drifter: 260 } });
    const app: any = { save: s, provider: new LocalProvider({ get: () => null, set() {} }), guild: null, hall: NO_HALL, now: () => NOW, go() {}, persist() {}, toast: (t: string) => said.push(t) };
    for (const p of PAGES) { mount(root, app, "book", p.id); expect(root.querySelectorAll(".bcell").length).toBeGreaterThan(5); for (const b of [...root.querySelectorAll<HTMLElement>(".bcell")].slice(0, 3)) { b.click(); expect(root.querySelector(".detail")).toBeTruthy(); } expect(root.textContent).not.toMatch(/undefined|NaN|\u2014/); }
    root.querySelector<HTMLElement>(".tally .main")!.click(); await new Promise((r) => setTimeout(r, 10)); expect(stampsDue(s)).toBe(0); expect(said.at(-1)).toMatch(/stamps in the book/); expect(root.querySelector(".tally .main")).toBeNull();
    mount(root, app, "landmarks", "garden"); expect(root.textContent).toContain("The Bell Garden"); root.querySelector<HTMLElement>(".site .main")!.click(); await new Promise((r) => setTimeout(r, 10)); expect(s.land.garden).toBe(1); expect(root.textContent).toContain("1 of 48 stages");
  });
});
describe("over months", () => {
  const line = (x: 0 | 1) => { let n = 0; for (const seed of [11, 48, 85, 122, 159, 196]) n += simulate("regular", 45, 0, 18, 30, seed, x).rows.find((r) => r.day === 30)!.line; return n / 6; };
  it("the book and the landmarks leave the climb as it was", () => { const a = line(0), b = line(1); expect(Math.abs(b - a)).toBeLessThan(1.2); });
  it("a heavy player spends most of what used to pile up, and still has stages to build after half a year", () => {
    const a = simulate("heavy", 120, 0.35, 28, 180, 11, 0).left.at(-1)!, b = simulate("heavy", 120, 0.35, 28, 180, 11, 1).left.at(-1)!; for (const k of ["bronze", "cores", "marks"] as const) expect(b[k]).toBeLessThan(a[k] * 0.45); expect(b.land).toBeGreaterThan(25); expect(b.land).toBeLessThan(47); expect(b.stamps).toBeLessThan(STAMPS);
  });
});
describe("landmarks", () => {
  const rich = () => { const s = newSave(5, "a"); s.lineOpen = 9; s.bronze = s.cores = s.marks = 1e6; return s; };
  it("cost more each stage, take only bronze, cores and marks, and end in a title", () => {
    for (const l of LANDMARKS) { const s = rich(), scrap = s.scrap; let was = 0; for (let i = 1; i <= LAND_MAX; i++) { const c = landCost(l.id, i), n = c.bronze + c.cores * 40 + c.marks; expect(n).toBeGreaterThan(was); was = n; expect(l.built[i - 1]).toBeTruthy(); const b = { ...s }; expect(take(s, "landmark", l.id)).toBe(""); expect([b.bronze - s.bronze, b.cores - s.cores, b.marks - s.marks]).toEqual([c.bronze, c.cores, c.marks]); } expect(s.scrap).toBe(scrap); expect(take(s, "landmark", l.id)).toBe("Finished"); expect(s.cosmetics.owned).toContain(`title:${l.title}`); expect(TITLES[l.title].name).toBe(l.titleName); }
  });
  it("give comforts and never Power", () => {
    const s = rich(), p = power(s), was = [routeSwaps(s), findRerolls(s), helperSlots(s), s.contracts.length, computeStats(s).gadget]; for (const l of LANDMARKS) for (let i = 0; i < LAND_MAX; i++) take(s, "landmark", l.id);
    expect(power(s)).toBe(p); expect([routeSwaps(s), findRerolls(s), helperSlots(s), s.contracts.length, computeStats(s).gadget].map((x, i) => x - was[i])).toEqual([2, 1, 1, 2, 2]); expect(plateOf(s)).toMatchObject({ tier: 5, next: null }); expect(new Set(s.contracts.map((c) => c.id)).size).toBe(5); expect(loadSave(JSON.stringify(s))!.contracts).toEqual(s.contracts);
  });
  it("refuse what can't be paid, what is unknown and what comes too early", () => { const s = rich(); s.bronze = 10; const t = JSON.stringify(s); expect(take(s, "landmark", "clock")).toMatch(/more bronze/); expect(take(s, "landmark", "toString")).not.toBe(""); expect(take(s, "landmark", "nope")).not.toBe(""); s.lineOpen = LAND_LINE - 1; expect(take(s, "landmark", "wall")).toMatch(/line 5/); s.lineOpen = 9; expect(JSON.stringify(s)).toBe(t); });
  it("a save that moves online keeps only the stages it could pay for", () => { const s = newSave(5, "a", NOW); s.stats.runs = 30; s.lineOpen = 9; s.land.clock = 8; s.land.market = 1; const m = moveSave(s, newSave(6, "b"), NOW + 864e6)!; expect(m.trimmed).toBe(true); expect(m.save.land.clock).toBeLessThan(5); expect(m.save.land.market).toBe(1); });
});
