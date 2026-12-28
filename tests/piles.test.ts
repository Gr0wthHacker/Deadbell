/** Piles: whatever lies on one spot is taken or stays in view. Nothing is lost, with any bag, by walking, pressing, swapping, dropping, scrapping or buying. */
import { describe, expect, it } from "vitest";
import { AT, BAG_PARTS, plain, PART_IDS, type Build, type PartId } from "../src/core/parts";
import { B, type Input } from "../src/core/contract";
import { NO_INPUT, Recorder, replayZone } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { Sim, type Pick } from "../src/core/sim";
import { setup } from "./play_kit";

const calm = (s: Sim, n = 30, inp: Input = NO_INPUT) => { const ev: string[] = []; for (let i = 0; i < n; i++) { s.foes.length = 0; s.step(i ? NO_INPUT : inp); ev.push(...s.ev.map((e) => e.t)); } return ev; };
const street = (parts: PartId[] = [], guns: Build[] = [], hands: Build[] = [plain("nailer"), plain("crossbow")]) => { const s = new Sim(setup(77, "power", [], {}, 3)); (s as any).events = []; calm(s, 5); s.picks.length = 0; s.kit.builds.splice(0, 9, ...hands); s.kit.guns.splice(0, 9, ...guns); s.kit.parts.splice(0, 9, ...parts); (s as any).sync(); s.ammo = s.guns.map((g) => g.mag); return s; };
const lay = (s: Sim, q: Partial<Pick>) => s.picks.push({ id: (s as any).nid++, k: q.gun ? "gun" : q.part ? "part" : "scrap", x: s.x, y: s.y, n: 1, t: 1, ...q });
const act = (pick: number, aim = 0, dist = 0): Input => ({ ...NO_INPUT, pick, aim, dist });
const junk = (s: Sim) => [...s.kit.parts, ...s.picks.flatMap((q) => (q.part ? [q.part] : [])), ...s.kit.builds.concat(s.kit.guns, s.picks.flatMap((q) => (q.gun ? [q.gun] : []))).flatMap((b) => b.parts)].sort().join();
const guns = (s: Sim) => [...s.kit.builds, ...s.kit.guns, ...s.picks.flatMap((q) => (q.gun ? [q.gun] : []))].map((b) => b.a).sort().join();
const six = Array<PartId>(6).fill("saw");

describe("a pile", () => {
  it("is all picked up when there is room", () => { const s = street(); for (const part of ["dice", "nails", "soap", "spring"] as PartId[]) lay(s, { part }); lay(s, { n: 3 }); lay(s, { k: "bronze", n: 2 }); lay(s, { k: "meds" }); calm(s); expect([...s.kit.parts].sort()).toEqual(["dice", "nails", "soap", "spring"]); expect([s.scrap, s.bronze, s.meds, s.picks.length]).toEqual([3, 2, 1, 0]); });
  it("leaves what does not fit where it lies, and never turns it into scrap", () => {
    for (const had of [5, 6]) { const s = street(six.slice(0, had)); for (const part of ["dice", "nails", "soap"] as PartId[]) lay(s, { part }); lay(s, { n: 2 }); const at = [s.x, s.y], ev = calm(s, 90); expect(s.kit.parts.length).toBe(BAG_PARTS); expect(s.picks.length).toBe(had === 5 ? 2 : 3); expect(s.scrap).toBe(2); expect(s.picks.every((q) => q.x === at[0] && q.y === at[1])).toBe(true); expect(ev.filter((e) => e === "bagfull").length).toBe(1); }
  });
  it("is picked up as soon as there is room", () => { const s = street([...six]); lay(s, { part: "dice" }); lay(s, { part: "nails" }); calm(s); calm(s, 1, act(7, 1, 1)); calm(s, 1, act(3, AT.part)); calm(s, 1, act(3, AT.part)); calm(s, 1, act(5)); calm(s); expect(s.kit.parts).toContain("dice"); expect(s.kit.parts).toContain("nails"); expect(s.picks.length).toBe(0); });
  it("of guns shows each one in turn, and every one can be taken", () => {
    const s = street(), ids = ["thumper", "burner", "repeater"] as const; for (const a of ids) lay(s, { gun: plain(a) }); calm(s, 2); const seen: string[] = []; for (let i = 0; i < 3; i++) { seen.push(s.floor!.gun!.a); calm(s, 9, act(7, 254, 3)); } expect([...seen].sort()).toEqual([...ids].sort()); expect(s.floor!.gun!.a).toBe(seen[0]);
    calm(s, 9, act(7, 254, 3)); const second = s.floor!.gun!.a; calm(s, 20, act(7, 254, 1)); expect(s.kit.builds[0].a).toBe(second); calm(s, 20, act(7, 255)); calm(s, 20, act(7, 255)); expect(s.kit.guns.length).toBe(2); expect(s.picks.length).toBe(1); expect(guns(s)).toBe("burner,crossbow,nailer,repeater,thumper");
  });
  it("bought or taken off a gun with a full bag lies at your feet", () => {
    const s = street([...six]); s.scrap = 100; (s as any).trader = { x: s.x, y: s.y, p: 0, used: false, away: true, goods: [] }; s.deal = [{ kind: "junk", cost: 26, name: "", line: "", part: "dice", sold: false }, { kind: "heal", cost: 1, name: "", line: "", sold: false }]; calm(s, 1, act(1)); calm(s, 1, act(5)); calm(s, 60); expect(s.scrap).toBe(74); expect(s.picks.map((q) => q.part)).toEqual(["dice"]);
    const t = street([...six], [{ a: "burner", b: null, parts: ["dice", "nails"] }]); calm(t, 1, act(7, 1, 1)); calm(t, 1, act(3, AT.spare)); expect(t.scrap).toBe(7); calm(t, 1, act(5)); calm(t, 60); expect(t.picks.map((q) => q.part).sort()).toEqual(["dice", "nails"]);
  });
  it("of two on offer says what became of the other", () => { const s = street(), q = s as any; q.either(s.x, s.y, { part: "saw" }, { gun: plain("thumper") }); const p = s.picks.find((o) => o.part)!; s.x = p.x; s.y = p.y; s.foes.length = 0; let paid = 0; for (let i = 0; i < 20; i++) { s.foes.length = 0; s.step(NO_INPUT); for (const e of s.ev) if (e.t === "shut") paid += e.n!; } expect(s.kit.parts).toEqual(["saw"]); expect(paid).toBe(2); expect(s.scrap).toBe(2); });
});
describe("what falls", () => {
  it("lies apart, in the open and within a few steps", () => {
    let close = 0, all = 0; for (let k = 0; k < 24; k++) { const s = new Sim(setup(k, "power", [], {}, 3)), g = new Rng(k, "spot"); for (let n = 0; n < 12; n++) { let x = 0, y = 0; do { x = g.int(2, s.w - 3) + 0.5; y = g.int(2, s.h - 3) + 0.5; } while ((s as any).playerField[s.cell(x, y)] === 65535); s.picks.length = 0; for (let i = 0; i < 6; i++) { if (i % 2) s.dropGun(x, y); else s.dropPart(x, y); s.drop("scrap", x, y, 1); }
      for (const q of s.picks) { expect((s as any).playerField[s.cell(q.x, q.y)]).toBeLessThan(65535); expect(s.los(x, y, q.x, q.y)).toBe(true); expect(Math.hypot(q.x - x, q.y - y)).toBeLessThan(4); } const big = s.picks.filter((q) => q.k !== "scrap"); for (const a of big) for (const b of big) if (a.id < b.id) { all++; if (Math.hypot(a.x - b.x, a.y - b.y) < 0.8) close++; } } } expect(close / all).toBeLessThan(0.02);
  });
});
describe("nothing is lost", () => {
  it("in a thousand presses on piles of everything", () => {
    for (let k = 0; k < 12; k++) {
      const g = new Rng(k, "pile"), G = (): Build => ({ a: g.pick(["nailer", "crossbow", "thumper", "burner", "repeater"] as const), b: null, parts: g.f() < 0.4 ? [g.pick(PART_IDS)] : [] }), s = street(PART_IDS.slice(0, g.int(0, 6)), Array.from({ length: g.int(0, 2) }, G), Array.from({ length: g.int(1, 2) }, G)); for (let i = 0; i < 9; i++) lay(s, g.f() < 0.45 ? { gun: G() } : { part: g.pick(PART_IDS) }); const j = junk(s), n = guns(s), scrap = s.scrap;
      for (let i = 0; i < 90; i++) { const r = g.f(); calm(s, 14, s.bag ? (r < 0.3 ? act(5) : act(r < 0.7 ? 1 : 2, g.int(0, 40), g.int(0, 40))) : r < 0.25 ? act(7, 254, g.int(0, 3)) : r < 0.5 ? act(7, 255) : r < 0.75 ? act(7, 1, 1) : { ...NO_INPUT, dir: g.int(0, 63), mag: 1 }); expect(junk(s), `pile ${k}, press ${i}`).toBe(j); expect(guns(s), `pile ${k}, press ${i}`).toBe(n); } expect(s.scrap).toBe(scrap);
    }
  }, 60000);
  it("and it plays back exactly, Next and all", () => { const cfg = setup(31, "power", [], { kit: { builds: [plain("nailer"), plain("crossbow")], bell: null, gadget: null, parts: [...six], guns: [plain("burner"), plain("thumper")] } }, 3), s = new Sim(cfg), r = new Recorder(), go = (i: Input) => { r.add(i); s.step(i); }; go(act(7, 1, 1)); go(act(2, AT.spare)); go(act(2, AT.spare)); go(act(2, AT.part)); go(act(5)); for (let i = 0; i < 20; i++) go(NO_INPUT); const a = s.floor?.id; go(act(7, 254, 3)); expect(s.floor?.id).not.toBe(a); go(act(7, 254, 1)); for (let i = 0; i < 40; i++) go({ ...NO_INPUT, dir: 8, mag: 1 }); go({ ...NO_INPUT, b: B.quit }); expect(replayZone(cfg, r.text())).toEqual(s.result()); });
});
