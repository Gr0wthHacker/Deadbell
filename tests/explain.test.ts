// @vitest-environment jsdom
/** Every thing in the game data has a plain explanation, and the plate that shows it opens, stays on the screen and goes away. */
import { existsSync } from "node:fs";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { BOARDS, LocalProvider, type KV } from "../src/core/boards";
import { ENTRIES } from "../src/core/book";
import { BELL_IDS, BIOMES, FOE_IDS, GADGET_IDS, JOBS, RINGER_IDS, ROUTE_JOBS, RULE_IDS, WEAPON_IDS } from "../src/core/data";
import { TITLES } from "../src/core/events";
import { FAMILIES, FINDS } from "../src/core/finds";
import { SET_IDS, SLOT_IDS, TIERS } from "../src/core/gear";
import { ROOM_IDS } from "../src/core/guild";
import { LAND_IDS } from "../src/core/landmarks";
import { LAYOUTS, MOOD_IDS, TWISTS, twistOf } from "../src/core/levels";
import { DEPOT, HELPERS, newSave, NO_HALL } from "../src/core/meta";
import { RANKS } from "../src/core/ranks";
import { Rng } from "../src/core/rng";
import { emptyMemory, pickZone } from "../src/core/route";
import { SUPPLIES } from "../src/core/shop";
import { STREET_IDS } from "../src/core/street";
import { clockOf, explain, turnsAt, GROUPS, HAZ_IDS, JOB_LINE, PLACE_LINE, WHY_KEYS } from "../src/ui/explain";
import { search } from "../src/ui/screens/guide";
import { mount, type App, type ScreenId } from "../src/ui/screens/index";
import { closeTip, openTip, place } from "../src/ui/tips";

const strong = () => { const s = newSave(4, "Jack"); s.lineOpen = 31; s.rescued = 90; s.totalXp = 4e5; s.ringerXp.mara = 3e5; for (const i of s.items) { i.tier = 5; i.lv = 60; } for (const b of DEPOT) s.depot[b.id] = 10; for (const l of LAND_IDS) s.land[l] = 8; return s; };
describe("the words", () => {
  it("cover every id in the game data", () => {
    const want: [string, readonly (string | number)[]][] = [["slot", SLOT_IDS], ["tier", TIERS.map((_, i) => i)], ["set", SET_IDS], ["tool", WEAPON_IDS], ["bell", BELL_IDS], ["gadget", GADGET_IDS], ["find", FINDS.map((f) => f.id)], ["chime", Object.keys(FAMILIES)], ["foe", FOE_IDS], ["job", Object.keys(JOBS)], ["rule", RULE_IDS], ["haz", ["drum", "car", "cable", "oil", "crane", "gas", "wall", "fall", "hydrant", "tram"]], ["street", STREET_IDS], ["place", BIOMES.map((b) => b.id)], ["plan", LAYOUTS.map((l) => l.id)], ["mood", MOOD_IDS.filter((m) => m !== "plain")], ["twist", Object.keys(TWISTS)], ["word", ["shatter", "encore", "lastbox", "doors", "tripped", "staying", "floorgun"]], ["build", DEPOT.map((d) => d.id)], ["help", HELPERS.map((x) => x.id)], ["supply", SUPPLIES.map((x) => x.id)], ["land", LAND_IDS], ["ringer", RINGER_IDS], ["board", BOARDS.map((b) => b.id)], ["room", ROOM_IDS], ["rank", RANKS.map((_, i) => i)], ["title", Object.keys(TITLES)], ["mat", ["scrap", "bronze", "meds", "cores", "marks", "xp", "survivors"]]];
    for (const [k, ids] of want) for (const id of ids) { expect(WHY_KEYS, `${k}:${id}`).toContain(`${k}:${id}`); expect(explain(`${k}:${id}`), `${k}:${id}`).not.toBeNull(); }
    for (const x of ENTRIES) if (!["jobs", "pair", "recipe"].includes(x.kind)) expect(WHY_KEYS, x.key).toContain(x.key.replace(/^boss:/, "foe:")); expect(HAZ_IDS.length).toBe(10); expect(new Set(WHY_KEYS).size).toBe(WHY_KEYS.length); expect(explain("tool:nothing")).toBeNull(); expect(explain("odd")).toBeNull(); expect(explain("mood:plain")).toBeNull();
  });
  it("every street says what works there, where it is and when it opens, and has its picture", () => { for (const l of LAYOUTS) { const w = explain(`plan:${l.id}`)!, row = (k: string) => w.rows.find((r) => r[0] === k)?.[1]; expect(w.name).toBe(l.name); expect(row("Do this")!.length, l.id).toBeGreaterThan(20); expect(row("Where")).toBe(BIOMES.find((b) => b.id === l.biome)!.name); expect(row("Opens")).toBe(l.at === 1 ? "From the start" : `From line ${l.at}`); expect(existsSync(`public/assets/pic/plan_${l.id}.webp`), l.id).toBe(true); } for (const j of Object.keys(JOBS)) { expect(explain(`job:${j}`)!.rows[0][0], j).toBe("Do this"); expect(existsSync(`public/assets/pic/job_${j}.webp`), j).toBe(true); } });
  it("are short, whole and plain, for a new player and a strong one", () => {
    for (const save of [undefined, strong()]) for (const k of WHY_KEYS) {
      const w = explain(k, save && { save })!, all = [w.name, w.text, ...w.rows.flat()]; expect(GROUPS.some((g) => g.id === w.group), k).toBe(true); expect(w.name.length, k).toBeGreaterThan(2); expect(w.name.length, k).toBeLessThan(33); expect(w.text.length, k).toBeGreaterThan(12); expect([k, w.text.length > 125]).toEqual([k, false]);
      expect(w.rows.length, k).toBeGreaterThan(0); expect(w.rows.length, k).toBeLessThan(8); for (const [a, b] of w.rows) { expect([k, a, a.length > 30, b.length > 110, !a || !b]).toEqual([k, a, false, false, false]); } for (const t of all) expect([k, /[—–!]|undefined|NaN|Infinity|\[object|\b(simply|just)\b/.exec(t)?.[0]]).toEqual([k, undefined]);
      expect([k, /[.?]$/.test(w.text)]).toEqual([k, true]);
    }
  });
  it("say how each street plays, and times on the player's own clock", () => {
    for (const l of LAYOUTS) { const k = twistOf(l.id), rows = explain(`plan:${l.id}`)!.rows.map((r) => r[0]); if (k) { expect(rows).toContain(TWISTS[k].name); expect(explain(`twist:${k}`)!.rows.find((r) => r[0] === "Streets")![1]).toContain(l.name); } }
    for (const k of WHY_KEYS) { const w = explain(k)!; expect([k, /\bUTC\b|Account rank/.test([w.name, w.text, ...w.rows.flat()].join(" "))]).toEqual([k, false]); } expect(clockOf(Date.UTC(2026, 11, 28))).toMatch(/^\d+(:\d\d)? [AP]M$/); expect(turnsAt(3)).toMatch(/^\w+day \d+(:\d\d)? [AP]M$/); expect(explain("word:rank")!.name).toBe("Experience rank");
  });
  it("name the line where a place and a job really start", () => {
    for (let l = 1; l <= 6; l++) { const b = new Set<string>(), j = new Set<string>(); for (let i = 0; i < 400; i++) { const z = pickZone(new Rng(i * 7 + l, "t"), emptyMemory(), l, []); b.add(z.biome); j.add(z.job); } expect([...b].sort(), `places on line ${l}`).toEqual(BIOMES.map((x) => x.id).filter((x) => PLACE_LINE[x] <= l).sort()); expect([...j].sort(), `jobs on line ${l}`).toEqual(ROUTE_JOBS.filter((x) => JOB_LINE[x]! <= l).sort()); }
  });
});

let root: HTMLElement, app: App;
beforeEach(() => {
  const m = new Map<string, string>(), kv: KV = { get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }, save = newSave(3, "Jack"); save.lineOpen = 9; save.stats.runs = 4; document.body.replaceChildren(); root = document.createElement("div"); document.body.append(root);
  app = { save, provider: new LocalProvider(kv), guild: null, hall: NO_HALL, now: () => Date.UTC(2026, 11, 28, 12), go(id, arg) { at = id; mount(root, app, id, arg); }, play() {}, persist() {}, async reload() {}, toast() {} };
});
let at: ScreenId = "home";
const tip = () => document.querySelector<HTMLElement>(".tip"), down = (e: Element, type = "touch") => { const p = new MouseEvent("pointerdown", { bubbles: true, cancelable: true }); Object.defineProperty(p, "pointerType", { value: type }); e.dispatchEvent(p); }, tap = (e: Element) => { down(e); e.dispatchEvent(new MouseEvent("pointerup", { bubbles: true })); e.dispatchEvent(new MouseEvent("click", { bubbles: true, cancelable: true })); };
describe("the plate", () => {
  it("is never off the screen and never on the thing it explains", () => {
    for (const [W, H] of [[390, 844], [1280, 720], [320, 568]]) for (let x = 0; x < W; x += 37) for (let y = 0; y < H - 30; y += 41) for (const hh of [120, 260, 460]) { const w = Math.min(340, W - 20), a = { left: x, top: y, right: x + 44, bottom: y + 44 }, p = place(a, w, hh, W, H), tall = Math.min(hh, p.max); expect(p.x).toBeGreaterThanOrEqual(10); expect(p.x + w).toBeLessThanOrEqual(W - 10); expect(p.y).toBeGreaterThanOrEqual(10); expect(p.y + tall).toBeLessThanOrEqual(H - 9); expect(p.y + tall <= a.top || p.y >= a.bottom, `${W} ${x} ${y} ${hh}`).toBe(true); }
  });
  it("opens with a tap, and a tap away only closes it", () => {
    app.go("gear"); const m = root.querySelector(".powword .why")!; tap(m); expect(tip()!.textContent).toContain("One number for how strong you are"); at = "gear"; tap(root.querySelector(".gslot")!); expect(tip()).toBeNull(); expect(at).toBe("gear"); tap(root.querySelector(".gslot")!); expect(at).toBe("item");
    app.go("gear"); tap(root.querySelector(".powword .why")!); tap(root.querySelector(".powword .why")!); expect(tip()).toBeNull();
  });
  it("moves to another thing, closes with Escape and goes with its screen", () => {
    app.go("gear"); const all = root.querySelectorAll(".why"); tap(all[0]); const one = tip()!.dataset.tip; tap(all[1]); expect(document.querySelectorAll(".tip").length).toBe(1); expect(tip()!.dataset.tip).not.toBe(one); document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true })); expect(tip()).toBeNull(); tap(root.querySelector(".why")!); app.go("depot"); expect(tip()).toBeNull();
  });
  it("a long press on a button explains it and does not press it", () => {
    vi.useFakeTimers(); app.go("gear"); at = "gear"; const b = root.querySelector('[data-hint="slot:tool"]')!; down(b); vi.advanceTimersByTime(500); expect(tip()!.dataset.tip).toBe("slot:tool"); b.dispatchEvent(new MouseEvent("click", { bubbles: true, cancelable: true })); expect(at).toBe("gear"); expect(tip()).not.toBeNull(); tap(b); expect(tip()).toBeNull(); vi.useRealTimers();
  });
  it("works outside the menus with a key and an element", () => { app.go("home"); const e = document.createElement("i"); document.body.append(e); expect(openTip(e, "haz:drum")).toBe(true); expect(tip()!.textContent).toContain("Fuel drum"); expect(tip()!.querySelector(".tipmore")).toBeNull(); closeTip(); expect(openTip(e, "haz:none")).toBe(false); });
  it("leads to its place in the guide", () => { app.go("gear"); tap(root.querySelector(".powword .why")!); (tip()!.querySelector(".tipmore") as HTMLElement).click(); expect(at).toBe("guide"); expect(root.querySelector('.gline.on[data-key="word:power"] dl')).not.toBeNull(); });
});
describe("the guide", () => {
  it("lists everything by group and finds things by name", () => {
    app.go("guide"); expect(root.querySelectorAll(".ggroup").length).toBe(GROUPS.length); const all = WHY_KEYS.map((k) => explain(k, app)!); for (const g of GROUPS) expect(all.some((w) => w.group === g.id), g.id).toBe(true);
    expect(search(all, "slab")[0].key).toBe("foe:slab"); expect(search(all, "BOSS core")[0].key).toBe("mat:cores"); expect(search(all, "zzz")).toEqual([]); const box = root.querySelector("#guidefind") as HTMLInputElement; box.value = "music"; box.dispatchEvent(new Event("input")); expect(root.querySelector(".gline h3")!.textContent).toBe("Music Box");
  });
  it("every mark on every screen has an explanation", async () => {
    for (const id of ["home", "lines", "gear", "item", "depot", "ringers", "power", "guild", "findguild", "events", "boards", "contracts", "profile", "book", "landmarks"] as ScreenId[]) { app.go(id, id === "item" ? 1 : undefined); await new Promise((r) => setTimeout(r, 5)); const keys = [...root.querySelectorAll<HTMLElement>("[data-why],[data-hint]")].map((x) => x.dataset.why ?? x.dataset.hint!); expect(keys.length, id).toBeGreaterThan(0); for (const k of keys) expect([id, k, !!explain(k)]).toEqual([id, k, true]); }
  });
});
