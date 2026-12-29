// @vitest-environment jsdom
/** The people who ride along, as the player sees and presses them: the seats, the chip at home, the tram, the street and the results. */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { LocalProvider } from "../src/core/boards";
import { newSave, NO_HALL, type Save } from "../src/core/meta";
import { newKit, plain } from "../src/core/parts";
import { LOOK_IDS, newPerson, PEOPLE_ROOM, type Mate, type TradeId } from "../src/core/people";
import { Rng } from "../src/core/rng";
import { applyResult, bank, crewNow, pickOffer, rideHome, startRun, type Run } from "../src/core/route";
import { Sim } from "../src/core/sim";
import { Bench, Table } from "../src/play/bench";
import { Hud } from "../src/play/hud";
import { Controls } from "../src/play/input";
import type { View } from "../src/render/view";
import { explain } from "../src/ui/explain";
import { mount, mountHaul, mountRoute, type App, type ScreenId } from "../src/ui/screens/index";
import { freeHand, tradeNow } from "../src/ui/screens/people";
import { fakeZone } from "./meta_fake";
import { setup } from "./play_kit";

HTMLCanvasElement.prototype.getContext = (() => null) as never;
const wait = (ms = 12) => new Promise((r) => setTimeout(r, ms)), NOW = 1e12;
let root: HTMLElement, app: App & { said: string[]; at: string; arg: unknown };
/** Ada, Hugo, Kit and so on: gunner, gunner, hauler, medic */
const people = (n: number, trades: TradeId[] = ["gunner", "gunner", "hauler", "medic"]): Save["people"] => { const g = new Rng(3, "p"), l: Save["people"] = []; for (let i = 1; i <= n; i++) l.push({ ...newPerson(g, i, 5, l), trade: trades[(i - 1) % trades.length], lv: 5 }); return l; };
beforeEach(() => {
  vi.stubGlobal("matchMedia", () => ({ matches: false, addEventListener() {} })); localStorage.clear(); document.documentElement.classList.add("still"); const save = newSave(3, "Jack"), m = new Map<string, string>(); save.stats.runs = 4; save.lineOpen = 12; root = document.createElement("div"); document.body.replaceChildren(root);
  app = { save, provider: new LocalProvider({ get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }), guild: null, hall: NO_HALL, said: [], at: "", arg: null, now: () => 0, go(id: ScreenId, arg?: unknown) { app.at = id; app.arg = arg; mount(root, app, id, arg); }, play() {}, persist() {}, async reload() {}, toast(t) { app.said.push(t); } } as typeof app;
});
const have = (bunk: number, n = 4, crew: number[] = []) => { app.save.depot.bunkhouse = bunk; app.save.people = people(n); app.save.nextPerson = n + 1; app.save.crew = crew; return app.save; };
const name = (b: Element) => b.getAttribute("aria-label") ?? b.textContent!, all = () => [...root.querySelectorAll<HTMLButtonElement>("button")], q = (s: string) => root.querySelector<HTMLElement>(s), press = async (s: string) => { const b = q(s); if (!b) throw new Error(`no ${s}`); b.click(); await wait(); };
const click = async (r: RegExp) => { const b = all().find((x) => r.test(name(x))); if (!b) throw new Error(`no ${r} in ${all().map(name).join(" | ")}`); b.click(); await wait(); };
const seats = () => [...root.querySelectorAll(".seat")].map((e) => (e.classList.contains("in") ? e.querySelector("b")!.textContent : ["free", "shut", "rest"].find((k) => e.classList.contains(k)))), who = (id: number) => app.save.people.find((p) => p.id === id)!.name;

describe("the three seats in the Bunkhouse", () => {
  it("say which are free, which are locked and what opens them, and lead to the upgrade", async () => {
    have(0); app.go("people"); expect(seats()).toEqual(["free", "shut", "shut"]); expect(q(".seatrow")!.textContent).toContain("level 4"); expect(q(".seatrow")!.textContent).toContain("level 7"); expect(q(".pushback:nth-of-type(2)")).toBeNull();
    await press(".seat.shut"); expect([app.at, app.arg]).toEqual(["depot", "bunkhouse"]); expect(q('.bplate[data-b="bunkhouse"]')!.textContent).toContain("Rides with you: 0 of 1"); have(4); app.go("people"); expect(seats()).toEqual(["free", "free", "shut"]); have(7); app.go("people"); expect(seats()).toEqual(["free", "free", "free"]); expect(root.textContent).toContain("On hard lines the dead push back a little against a bigger crew");
  });
  it("one press brings someone or leaves them home, and everyone can stay home", async () => {
    const s = have(7); app.go("people"); await press('[data-b="p1"]'); await press('[data-b="p3"]'); expect(s.crew).toEqual([1, 3]); expect(seats()).toEqual([who(1), who(3), "free"]); await press('[data-b="p1"]'); expect(s.crew).toEqual([3]); await press('[data-b="s0"]'); expect(s.crew).toEqual([]);
    await press('[data-b="p2"]'); await click(/^Everyone stays home/); expect(s.crew).toEqual([]); expect(app.said.at(-1)).toBe("You ride alone");
  });
  it("asks in place who stays home when it is full, and takes an answer there or on a seat", async () => {
    const s = have(4, 4, [1, 2]); app.go("people"); await press('[data-b="p3"]'); expect(s.crew).toEqual([1, 2]); expect(q(".pp-ask")!.textContent).toContain(`Who stays home for ${who(3)}?`); await click(/^Never mind/); expect(q(".pp-ask")).toBeNull();
    await press('[data-b="p3"]'); await press('[data-b="o1"]'); expect(s.crew).toEqual([2, 3]); expect(app.said.at(-1)).toBe(`${who(3)} rides with you. ${who(1)} stays home`); await press('[data-b="p4"]'); await press('[data-b="s0"]'); expect(s.crew).toEqual([3, 4]); expect(q(".pp-ask")).toBeNull();
  });
  it("with one seat a press simply changes who has it", async () => { const s = have(0, 4, [1]); app.go("people"); await press('[data-b="p2"]'); expect(s.crew).toEqual([2]); expect(q(".pp-ask")).toBeNull(); });
  it("someone hurt says so and when they are back, and their seat can be taken", async () => { const s = have(0, 4, [1]); s.people[0].hurt = true; app.go("people"); expect(seats()[0]).toBe("rest"); const b = q('[data-b="p1"]') as HTMLButtonElement; expect(b.disabled).toBe(true); expect(b.textContent).toContain("Back after one ride"); await press('[data-b="p2"]'); expect(s.crew).toEqual([2]); });
  it("a second one of a trade shows the smaller number", () => { have(7, 4, [1]); app.go("people"); expect(q('[data-b="p2"]')!.textContent).toContain("50% beside another gunner"); expect(q('[data-b="p1"]')!.textContent).not.toContain("beside"); expect(q('[data-b="p2"]')!.textContent).toContain(tradeNow("gunner", 5, 1)); expect(parseFloat(tradeNow("gunner", 5, 1)) / parseFloat(tradeNow("gunner", 5, 0))).toBeCloseTo(0.5, 1); });
  it("a full house of twelve still works", async () => { const s = have(7, 12, [1, 2, 3]); app.go("people"); expect(root.querySelectorAll(".pp")).toHaveLength(12); await press('[data-b="p12"]'); expect(root.querySelectorAll(".pp-who .side")).toHaveLength(4); await press('[data-b="o2"]'); expect(s.crew).toEqual([1, 3, 12]); });
});
describe("elsewhere at home", () => {
  it("the chip shows every face and says who", () => { have(7, 4, [1, 3, 4]); app.go("home"); const c = q(".hm-with .matechip")!; expect(c.querySelectorAll(".pface")).toHaveLength(3); expect(c.textContent).toContain("3 with you"); expect(name(c)).toContain(who(3)); app.save.crew = []; app.go("home"); expect(q(".hm-with .matechip")!.textContent).toBe("You ridealone"); });
  it("offers a free seat to a new trade first, and nobody once it is full", () => { have(4, 4, [1]); expect(freeHand(app)!.trade).not.toBe("gunner"); app.save.crew = [1, 2]; expect(freeHand(app)).toBeNull(); });
  it("keeps who rides along and who helps at home apart", () => { const s = have(5, 4, [1]); expect(explain("word:mate", app)!.rows.find((r) => r[0] === "Places")![1]).toContain("2 of 3"); expect(explain("build:bunkhouse", app)!.rows.flat().join()).toMatch(/can ride with you, and 2 helpers can work at home/); s.rescued = 3; app.go("depot", "bunkhouse"); const t = q('.bplate[data-b="bunkhouse"]')!.textContent!; expect(t).toContain("Rides with you: 1 of 2"); expect(t).toContain("Helps at home: 0 of 2"); expect(t).toContain("Third seat at level 7"); });
});
describe("on the tram between stops", () => {
  const ride = (crew: number[], over = {}) => { const s = have(7, 5, crew), run = startRun(s, { mode: "line", now: NOW }), draw = () => mountRoute(root, app, run, () => {}, () => {}); applyResult(run, { ...fakeZone(pickOffer(run, 0)), ...over } as never); draw(); return { s, run }; };
  it("shows who is ready and who is hurt, and lets someone else on", async () => {
    const { s, run } = ride([1, 2], { crewDown: [2] }), t = q(".crewbar")!; expect(t.textContent).toContain(`${who(1)}Ready`); expect(t.textContent).toContain(`${who(2)}Hurt`); expect(t.textContent).toContain(`${who(2)} waits on the tram`); await click(/Change crew$/); expect((q('[data-b="p2"]') as HTMLButtonElement).disabled).toBe(true);
    await press('[data-b="p4"]'); expect(crewNow(run).map((m) => m.id)).toEqual([1, 4]); expect(s.crew).toEqual([1, 4]); await click(/^Back to your tickets/); expect(q(".crewbar")!.textContent).toContain(who(4));
  });
  it("says that a hauler's load stays on the tram", async () => { const { run } = ride([3]); run.kit = { ...(run.kit ?? newKit(["nailer"])), sack: { parts: ["saw"], guns: [plain("whip")] } }; await click(/Change crew$/); await press('[data-b="p3"]'); expect(app.said.at(-1)).toBe(`${who(3)} gets off. The load stays on the tram`); expect(run.kit!.sack!.parts).toEqual(["saw"]); await click(/^Back to your tickets/); expect(q(".cbsay")!.textContent).toContain("stays on the tram and goes home with you"); });
  it("follows who is on the tram, not what home was changed to meanwhile", async () => { const { s, run } = ride([1, 2]); s.crew = [5]; await click(/Change crew$/); await press('[data-b="p1"]'); expect(crewNow(run).map((m) => m.id)).toEqual([2]); expect(s.crew).toEqual([2]); });
  it("has no way to change before the first stop or on a board where all are equal", () => { const s = have(7, 4, [1]), a = startRun(s, { mode: "line", now: NOW }); mountRoute(root, app, a, () => {}, () => {}); expect(q(".crewbar")).not.toBeNull(); expect(q(".cbgo")).toBeNull(); mountRoute(root, app, startRun(s, { mode: "weekly", now: NOW }), () => {}, () => {}); expect(q(".crewbar")).toBeNull(); });
});
describe("in the street", () => {
  const mate = (id: number, trade: TradeId): Mate => ({ id, name: ["Ada", "Hugo", "Kit"][id - 1], look: LOOK_IDS[id], trade, lv: 5 }), view = { width: 390, height: 844, project: (x: number, y: number) => ({ x: 195 + (x - 20) * 30, y: 380 + (y - 20) * 26 }) } as unknown as View;
  const rig = (crew: Mate[], over = {}) => { const host = document.createElement("div"); document.body.append(host); const s = new Sim(setup(5, "power", [], { crew, ...over }, 6, "oldtown")), hud = new Hud(host, new Controls(document.createElement("div")), { left: false, teach: false, met: [], buttons: 1 }); hud.start(s); let now = 0; return { s, hud, host, tick: (n = 1) => { for (let i = 0; i < n; i++) { now += 0.1; hud.frame(s, now, 0.1, null, view, null); } } }; };
  it("shows a chip each, with health, a flash when hit and a clear mark when hurt", () => {
    const { s, host, tick } = rig([mate(1, "gunner"), mate(2, "medic"), mate(3, "hauler")]); tick(); const c = [...host.querySelectorAll<HTMLElement>(".cm")], bar = (i: number) => c[i].querySelector<HTMLElement>(".cmb i")!.style.width; expect(c.map((e) => e.querySelector("b")!.textContent)).toEqual(["Ada", "Hugo", "Kit"]); expect(bar(0)).toBe("100%"); tick(8);
    s.crew[0].hp = s.crew[0].max * 0.5; tick(); expect(bar(0)).toBe("50%"); expect(c[0].classList.contains("hit")).toBe(true); expect(c[1].classList.contains("hit")).toBe(false); s.crew[1].dead = true; s.crew[1].hp = 0; tick(); expect(c[1].classList.contains("down")).toBe(true); expect(c[1].getAttribute("aria-label")).toContain("hurt");
  });
  it("touches the page only when a value changes", async () => { const { s, host, tick } = rig([mate(1, "gunner")]); tick(12); let n = 0; const o = new MutationObserver((l) => { n += l.length; }); o.observe(host.querySelector(".crew")!, { subtree: true, attributes: true, childList: true, characterData: true }); tick(30); await wait(); expect(n).toBe(0); s.crew[0].hp -= 20; tick(); await wait(); expect(n).toBeGreaterThan(0); o.disconnect(); });
  it("is not there when you are alone", () => { const { host } = rig([]); expect((host.querySelector(".crew") as HTMLElement).hidden).toBe(true); expect(host.querySelector(".crewed")).toBeNull(); });
  it("says why a press did nothing", () => { const { s, hud, host, tick } = rig([]), said = (e: object) => { hud.events([e as never], s); tick(3); const t = host.querySelector(".call")!.textContent!; tick(60); return t; }; tick(30); expect(said({ t: "noneed", k: "medkit" })).toContain("Your health is full"); expect(said({ t: "noneed", k: "toll" })).toContain("big move is ready"); expect(said({ t: "short", k: "heal", n: 7 })).toContain("You need 7 more"); expect(said({ t: "leftgun", k: "Crossbow" })).toContain("Crossbow is on the ground"); expect(said({ t: "senthome", k: "Crossbow" })).toMatch(/Sent home$/); });
  it("the trader's button is gray when it would do nothing, with the reason", () => { const { s } = rig([]); s.scrap = 99; s.deal = [{ kind: "heal", cost: 12, name: "Bandages", line: "", sold: false }, { kind: "toll", cost: 18, name: "A tuning fork", line: "", sold: false }]; s.toll = 0; const t = new Table(s, () => {}), b = [...t.el.querySelectorAll<HTMLButtonElement>(".dc")]; expect(b[0].disabled).toBe(true); expect(b[0].textContent).toContain("Your health is full"); expect(b[1].disabled).toBe(false); });
  it("the bench says before the weld what comes off again", () => {
    const { s } = rig([]); s.kit.bell = "soap"; s.kit.parts = ["saw"]; const b = new Bench(s, () => {}), tiles = [...b.el.querySelectorAll<HTMLButtonElement>("button.wt")]; tiles.find((x) => x.classList.contains("part"))!.click(); [...b.el.querySelectorAll<HTMLButtonElement>("button.wt.hot:not(.gun)")][0].click(); expect(b.el.querySelector(".backoff")!.textContent).toMatch(/^Comes off: .*It goes in your bag/);
  });
});
describe("coming home", () => {
  const home = (run: Run) => { rideHome(run); const x = bank(app.save, run); mountHaul(root, app, run, x, () => {}); return x; };
  it("has a line for each of the crew, for people without a bed and for junk that was sold", () => {
    const s = have(7, PEOPLE_ROOM - 1, [1, 2, 3]); s.people[0].xp = 11; s.junk = Array(400).fill("saw"); const run = startRun(s, { mode: "line", now: NOW }); applyResult(run, { ...fakeZone(pickOffer(run, 0)), rescued: 3, crewDown: [2] } as never); run.kit!.parts.push("dice", "soap"); const x = home(run), t = q(".keep")!.textContent!;
    expect(t).toContain(`${who(1)} is now level 6`); expect(t).toContain(`${who(2)} is hurt`); expect(t).toContain(`${who(3)} rode with you`); expect(x.noBed).toBe(2); expect(t).toContain("2 people found no bed"); expect(x.sold).toBeGreaterThan(0); expect(t).toContain("The box at home is full");
  });
  it("brings someone new along while a seat is free, and asks who stays home when none is", async () => {
    const s = have(4, 1, [1]), run = startRun(s, { mode: "line", now: NOW }); applyResult(run, { ...fakeZone(pickOffer(run, 0)), rescued: 2 } as never); const x = home(run), [a, b] = x.people; await click(new RegExp(`^Bring ${a.name} on the next ride`)); expect(s.crew).toEqual([1, a.id]);
    await click(new RegExp(`^Bring ${b.name} on the next ride`)); expect(s.crew).toEqual([1, a.id]); expect(q(".over1 .pp-ask")!.textContent).toContain(`Who stays home for ${b.name}?`); await press('.over1 [data-b="o1"]'); expect(s.crew).toEqual([a.id, b.id]);
  });
});
