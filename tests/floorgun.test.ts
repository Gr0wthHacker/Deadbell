/** A gun on the ground: traded with the one in hand, bagged, or left alone, and the run replays the same. */
import { describe, expect, it } from "vitest";
import { NO_INPUT, readInputs, Recorder } from "../src/core/replay";
import type { Input } from "../src/core/contract";
import { Sim } from "../src/core/sim";
import { gunOf } from "../src/core/parts";
import { plain } from "../src/core/parts";
import { goodFor } from "../src/core/compare";
import { setup } from "./play_kit";

const ask = (aim: number): Input => ({ ...NO_INPUT, pick: 7, aim });
const world = () => { const s = new Sim(setup(77, "power", [], {}, 3)); if (s.kit.builds.length < 2) s.kit.builds.push({ a: "crossbow", b: null, parts: [] }); while (s.ammo.length < 2) s.ammo.push(6); s.foes.length = 0; s.picks.length = 0; const o = s.landing(s.x + 1, s.y); s.picks.push({ id: 900, k: "gun", gun: { a: "thumper", b: null, parts: ["nails"] }, x: o.x, y: o.y, n: 1, t: 1 }); for (let i = 0; i < 20; i++) s.step(NO_INPUT); return s; };

describe("a gun on the ground", () => {
  it("stays there while both hands are full, and is offered", () => { const s = world(); expect(s.kit.guns.length).toBe(0); expect(s.floor?.id).toBe(900); });
  it("trades places with the one in hand, junk and all, and back again", () => {
    const s = world(), old = JSON.stringify(s.kit.builds[s.wi]), wi = s.wi; s.step(ask(254)); expect(s.kit.builds[wi].a).toBe("thumper"); expect(s.kit.builds[wi].parts).toEqual(["nails"]); expect(s.ammo[wi]).toBe(gunOf(s.kit.builds[wi]).mag); expect(JSON.stringify(s.picks[0].gun)).toBe(old); expect(s.floor).toBe(null);
    for (let i = 0; i < 15; i++) s.step(NO_INPUT); expect(s.floor?.id).toBe(900); s.step(ask(254)); expect(JSON.stringify(s.kit.builds[wi])).toBe(old);
  });
  it("goes in the bag on request, and not when the bag is full", () => {
    const s = world(); s.step(ask(255)); expect(s.kit.guns.map((g) => g.a)).toEqual(["thumper"]); expect(s.picks.length).toBe(0);
    const f = world(); f.kit.guns.push({ a: "nailer", b: null, parts: [] }, { a: "nailer", b: null, parts: [] }); f.step(ask(255)); expect(f.kit.guns.length).toBe(2); expect(f.picks.length).toBe(1); expect(f.bag).toBe(true); f.step({ ...NO_INPUT, pick: 5 }); expect(f.bag).toBe(false); f.step(ask(254)); expect(f.kit.builds[f.wi].a).toBe("thumper");
  });
  it("does nothing out of reach", () => { const s = world(); s.picks[0].x += 6; s.step(NO_INPUT); const old = s.kit.builds[s.wi].a; s.step(ask(254)); expect(s.kit.builds[s.wi].a).toBe(old); });
  it("is kept in a recording", () => { const r = new Recorder(); for (const i of [ask(254), ask(255), NO_INPUT]) r.add(i); expect([...readInputs(r.text())].slice(0, 2).map((i) => [i.pick, i.aim])).toEqual([[7, 254], [7, 255]]); });
  it("goes in the hand that was picked, which is then the one in use", () => { const s = world(), keep = s.kit.builds[0].a, was = s.kit.builds[1].a; s.wi = 0; s.step({ ...ask(254), dist: 2 }); expect(s.kit.builds.map((b) => b.a)).toEqual([keep, "thumper"]); expect(s.wi).toBe(1); expect(s.picks[0].gun!.a).toBe(was); });
  it("waits on the ground with a hand free, and is taken without leaving one behind", () => { const s = world(); s.kit.builds.length = 1; for (let i = 0; i < 40; i++) s.step(NO_INPUT); expect(s.kit.builds.length).toBe(1); expect(s.floor?.id).toBe(900); s.step(ask(254)); expect(s.kit.builds.map((b) => b.a)[1]).toBe("thumper"); expect(s.wi).toBe(1); expect(s.picks.length).toBe(0); });
  it("keeps the offer on one of two until the other is clearly closer", () => { const s = world(); s.picks[0].x = s.x + 1; s.picks[0].y = s.y; s.picks.push({ ...s.picks[0], id: 901, x: s.x - 0.9 }); s.floor = s.picks[0]; s.step(NO_INPUT); expect(s.floor!.id).toBe(900); expect(s.ground().map((q) => q.id)).toEqual([900, 901]); s.picks[1].x = s.x - 0.4; s.step(NO_INPUT); expect(s.floor!.id).toBe(901); });
  it("is not offered while carrying", () => { const s = world(); s.carry = true; s.step(NO_INPUT); expect(s.floor).toBe(null); expect(s.ground()).toEqual([]); });
  it("says what it is good for", () => { expect(goodFor(gunOf(plain("burner")))).toBe("Good against crowds up close"); expect(goodFor(gunOf(plain("crossbow")))).toContain("Hardly heard"); });
});
