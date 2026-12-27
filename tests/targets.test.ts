/** Which thing goes off: the choice itself, where its sign stands, and that a run played this way replays the same. */
import { describe, expect, it } from "vitest";
import { NO_INPUT, readInputs, Recorder } from "../src/core/replay";
import { Sim, type Target } from "../src/core/sim";
import { place, type Sign } from "../src/play/marks";
import { area, choose, next, Picker, pointed, spots, type Spot } from "../src/play/targets";
import { setup } from "./play_kit";

const T = (i: number, n: number, dx: number, dy: number, label = "drum", near = false): Spot => ({ i, n, label, d: Math.hypot(dx, dy), near, dx, dy, ex: 0, ey: 0 });
const hint = (l: Spot[]): Target | null => l.reduce<Spot | null>((b, q) => (!b || q.n > b.n ? q : b), null);

describe("the chosen thing", () => {
  const drum = T(3, 5, 4, 0), car = T(7, 2, 4, 3, "alarm"), bare = T(9, 0, -4, 0);
  it("is the game's best guess when nobody points, and never one that would catch nobody", () => {
    expect(choose([drum, car, bare], drum, null, null)?.i).toBe(3); expect(choose([bare], bare, null, null)).toBe(null); expect(choose([], null, null, null)).toBe(null);
    const quiet = T(7, 0, 4, 3, "alarm"); expect(choose([bare, quiet], bare, null, null)?.i).toBe(7);
  });
  it("is what the player points at, even with nobody near it", () => {
    const l = [drum, car, bare]; expect(choose(l, drum, null, { k: "at", dx: -3.5, dy: 0.5, r: 2.2 })?.i).toBe(9); expect(choose(l, drum, null, { k: "at", dx: 4, dy: 2.4, r: 2.2 })?.i).toBe(7);
    expect(choose(l, drum, null, { k: "at", dx: 0, dy: -9, r: 2.2 })?.i).toBe(3); expect(choose(l, drum, null, { k: "way", a: Math.PI, wide: 0.6 })?.i).toBe(9); expect(choose(l, drum, null, { k: "way", a: -1.5, wide: 0.6 })?.i).toBe(3); expect(choose(l, drum, null, { k: "way", a: -1.5, wide: 0.6, only: true })).toBe(null);
  });
  it("tells two in one line apart by how far the drag goes", () => { const l = [T(1, 1, 3, 0), T(2, 1, 9, 0.2)]; expect(pointed(l, { k: "way", a: 0, wide: 1.2, far: 0.2 })?.i).toBe(1); expect(pointed(l, { k: "way", a: 0, wide: 1.2, far: 1 })?.i).toBe(2); });
  it("knows a long car by its whole length", () => { const c = { ...T(1, 0, 0, 0, "car"), ex: 1.4 }; expect(pointed([c, T(2, 0, 4.5, 0)], { k: "at", dx: 2.6, dy: 0, r: 2.2 })?.i).toBe(1); });
  it("does not flicker while the counts move by one or two", () => {
    const p = new Picker(); let a = 5, b = 5, changes = 0, was = -1, seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
    for (let t = 0; t < 600; t++) { if (t % 5 === 0) { a = 5 + Math.round(rnd() * 2 - 1); b = 5 + Math.round(rnd() * 2 - 1); } const l = [T(1, a, 4, 0), T(2, b, 4, 2)], c = p.run(l, hint(l), null, 1 / 60)!; if (c.i !== was) changes++; was = c.i; } expect(changes).toBe(1);
    // one that comes and goes at the edge of the blast neither
    changes = 0; const q = new Picker(); was = -1; for (let t = 0; t < 300; t++) { const l = [T(1, Math.floor(t / 10) % 2, 4, 0)], c = q.run(l, l[0], null, 1 / 60), i = c?.i ?? -1; if (t && i !== was) changes++; was = i; } expect(changes).toBeLessThan(2);
  });
  it("gives way to a clearly better one, and lets go of an empty one", () => {
    const p = new Picker(), run = (n1: number, n2: number, dt = 0.1) => { const l = [T(1, n1, 4, 0), T(2, n2, 4, 2)]; return p.run(l, hint(l), null, dt)?.i ?? -1; }; expect(run(4, 1)).toBe(1); expect(run(4, 6)).toBe(1); expect(run(4, 9)).toBe(2); expect(run(7, 5)).toBe(2); expect(run(0, 0)).toBe(2); for (let i = 0; i < 10; i++) run(0, 0); expect(run(0, 0)).toBe(-1);
  });
  it("leaves one the player stands too close to for one as good", () => { const l = [T(1, 4, 2, 0, "drum", true), T(2, 4, 8, 0)]; expect(choose(l, l[1], { i: 1, idle: 0 }, null)?.i).toBe(2); });
  it("steps round with a key and stays there, and holds a stick's choice while the thumb goes to the button", () => {
    const l = [drum, car, bare], p = new Picker(); p.run(l, drum, null, 0.1); const seen = [p.step(l)!.i, p.step(l)!.i, p.step(l)!.i]; expect([...seen].sort()).toEqual([3, 7, 9]); expect(next(l, 3)?.i).toBe(seen[0]); while (p.last!.i !== 9) p.step(l); for (let i = 0; i < 50; i++) expect(p.run(l, drum, null, 0.1)?.i).toBe(9);
    const q = new Picker(); expect(q.run(l, drum, { k: "way", a: Math.PI, wide: 0.61 }, 0.1)?.i).toBe(9); expect(q.run(l, drum, null, 0.5)?.i).toBe(9); expect(q.run(l, drum, null, 2)?.i).toBe(3);
  });
});
describe("signs over things", () => {
  const S = (x: number, y: number, big = false): Sign => ({ x, y, w: big ? 90 : 36, h: big ? 70 : 36, big, ox: 0, oy: 0 }), box = (s: Sign, o: { ox: number; oy: number }) => ({ x0: s.x + o.ox - s.w / 2, x1: s.x + o.ox + s.w / 2, y0: s.y + o.oy - s.h, y1: s.y + o.oy });
  it("stand clear of the player and of each other", () => {
    const me = { x0: 176, x1: 214, y0: 380, y1: 440 }, signs = [S(195, 400, true), S(205, 395), S(230, 410), S(150, 402)], at = place(signs, [me], 390, 844), all = [me, ...signs.flatMap((s, i) => (at[i] ? [box(s, at[i]!)] : []))]; expect(at[0]).not.toBe(null); expect(all.length).toBeGreaterThan(3);
    for (let i = 0; i < all.length; i++) for (let j = 0; j < i; j++) { const a = all[i], b = all[j], w = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0), h = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0); expect(w > 3 && h > 3).toBe(false); }
  });
  it("keep the chosen one on the glass when its thing is out of the picture", () => { const s = S(-80, 300, true), o = place([s], [], 390, 844)[0]!, b = box(s, o); expect(b.x0).toBeGreaterThanOrEqual(0); expect(b.x1).toBeLessThan(200); });
});
describe("in the street", () => {
  /** a zone with a drum and a car close together, and a crowd round both */
  const stage = () => { const s = new Sim(setup(5, "endless", [], { weapons: ["nailer", "crossbow"], hp: 1 }, 3)); for (let i = 0; i < 5; i++) s.step(NO_INPUT); return s; };
  it("numbers every thing low enough to fit in one step of input", () => { for (let seed = 1; seed < 9; seed++) expect(new Sim(setup(seed, "gather", [], {}, 12)).haz.length + 6).toBeLessThan(254); });
  it("knows what each one covers", () => { const s = stage(), h = { ...s.haz[0], x: 10, y: 10, r: 0, cells: [1, 2, 3] }; expect(area(h, "drum", 1.25).r).toBeCloseTo(5.625); const f = area(h, "fall", 1); expect([f.r, f.x, f.l]).toEqual([0, 11.8, 1.8]); });
  it("sets off exactly the one that was asked for, and the record replays the same", () => {
    const run = (tape?: string) => {
      const s = new Sim(setup(5, "power", [], {}, 3)), rec = new Recorder(), feed = tape ? readInputs(tape) : null, blown: number[] = []; const p = new Picker(); let wait = 0;
      for (let t = 0; t < 1500 && !s.over; t++) {
        let i = { ...NO_INPUT }; if (feed) { const v = feed.next(); if (v.done) break; i = v.value; } else if (s.draft) i.pick = 1; else {
          i = { ...NO_INPUT, dir: (t >> 6) * 13 & 63, mag: 2 }; const l = spots(s), c = p.run(l, s.hint, l.length > 1 ? { k: "one", i: l[l.length - 1].i } : null, 1 / 30); if (c && !wait) { i.pick = 7; i.aim = c.i + 2; wait = 60; } else if (wait) wait--; }
        const target = i.pick === 7 ? i.aim - 2 : -1, before = s.haz.map((h) => h.st); rec.add(i); s.step(i); if (target >= 0) { expect(s.haz[target].st).toBeGreaterThan(before[target]); blown.push(target); }
      }
      return { hash: s.hash(), blown, text: rec.text() };
    };
    const a = run(), b = run(a.text); expect(a.blown.length).toBeGreaterThan(1); expect(b.hash).toBe(a.hash); expect(b.blown).toEqual(a.blown);
  });
});
