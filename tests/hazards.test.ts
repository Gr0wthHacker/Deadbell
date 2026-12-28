/** How many things to set off a street has, which ones and since when, and how far apart they stand. */
import { beforeAll, describe, expect, it } from "vitest";
import { BIOMES, JOBS, type BiomeId, type JobId } from "../src/core/data";
import { buildZone } from "../src/core/gen/build";
import { curve, isTrigger, kindsAt, kindsFor, lesson, MENU, target } from "../src/core/gen/hazards";
import type { HazardDef, HazardKind, Zone, ZoneSpec } from "../src/core/gen/zone";
import { MOOD_IDS, MOODS, type MoodId } from "../src/core/levels";

const FROM: Record<BiomeId, number> = { oldtown: 1, rows: 1, pinewood: 2, port: 3, switchyard: 4, galleria: 5 }, WORK: JobId[] = ["power", "cell", "escort", "nest", "vault", "still", "hunt"], ALL = Object.keys(JOBS) as JobId[];
const spec = (k: number, over: Partial<ZoneSpec> = {}): ZoneSpec => { const line = over.line ?? 10, at = BIOMES.filter((b) => FROM[b.id] <= line); return { seed: 3100 + k * 59, biome: at[k % at.length].id, job: WORK[(k * 3) % WORK.length], rules: [], line, mix: 0, time: 0, stop: k % 3, ...over }; };
const zones = (n: number, over: Partial<ZoneSpec> = {}): Zone[] => Array.from({ length: n }, (_, k) => buildZone(spec(k, over)));
const used = (z: Zone) => z.hazards.filter((h) => h.k !== "wall"), of = (z: Zone, ...k: HazardKind[]) => z.hazards.filter((h) => k.includes(h.k)).length, mean = (v: number[]) => v.reduce((a, b) => a + b, 0) / v.length, away = (a: HazardDef, b: HazardDef) => Math.hypot(a.x - b.x, a.y - b.y);

describe("the curve", () => {
  it("rises with the line and a little within it", () => {
    for (let l = 1; l <= 30; l++) for (let s = 0; s < 4; s++) { if (s) expect(curve(l, s), `${l}.${s}`).toBeGreaterThan(curve(l, s - 1)); if (l > 1) expect(curve(l, s), `${l}.${s}`).toBeGreaterThan(curve(l - 1, s)); }
    expect(curve(1, 0)).toBe(8); expect(curve(2, 1)).toBeLessThan(12); expect(curve(5, 1)).toBeCloseTo(13, 0); expect(curve(10, 1)).toBeCloseTo(16, 0); expect(curve(20, 1)).toBeCloseTo(19, 0); expect(curve(30, 3)).toBeLessThanOrEqual(20.3);
  });
  it("shows on the maps", () => {
    let was = 0; for (const [line, lo, hi] of [[1, 9, 11.5], [3, 10.5, 13.5], [6, 12, 16], [10, 14, 18], [20, 16.5, 21]]) { const n = mean(zones(18, { line }).map((z) => used(z).length)); expect(n, `line ${line}`).toBeGreaterThan(Math.max(lo, was)); expect(n, `line ${line}`).toBeLessThan(hi); was = n; }
    for (const z of zones(12, { line: 1, stop: 0 })) { const n = used(z).length; expect(n).toBeGreaterThanOrEqual(6); expect(n).toBeLessThanOrEqual(10); }
  });
  it("gives a gather plenty, a boss a handful around it, and an endless night something between", () => {
    for (let line = 1; line < 31; line++) for (let k = 0; k < 9; k++) expect(target(spec(k, { line, job: "gather", mood: MOOD_IDS.filter((m) => m !== "bare")[k % 8] }))).toBeGreaterThanOrEqual(14);
    for (const z of zones(8, { job: "gather", line: 1 })) expect(used(z).length).toBeGreaterThanOrEqual(12);
    const boss = zones(12, { job: "boss", stop: 3 }), n = mean(boss.map((z) => used(z).length)); expect(n).toBeGreaterThan(8); expect(n).toBeLessThan(15);
    expect(mean(boss.map((z) => used(z).filter((h) => Math.hypot(h.x - z.sites[0].x, h.y - z.sites[0].y) < 20).length))).toBeGreaterThan(5);
    const night = target(spec(1, { job: "endless", line: 20 })); expect(night).toBeGreaterThan(target(spec(1, { job: "boss", line: 20 }))); expect(night).toBeLessThan(target(spec(1, { line: 20 })));
  });
});
describe("new kinds", () => {
  it("arrive one at a time, and all are in play by line 11", () => {
    expect(kindsAt(1, 0).sort()).toEqual(["car", "drum"]); let was = kindsAt(1, 0);
    for (let l = 1; l <= 11; l++) for (let s = 0; s < 4; s++) { const now = kindsAt(l, s); expect(now.length - was.length, `${l}.${s}`).toBeLessThanOrEqual(1); expect(was.every((k) => now.includes(k))).toBe(true); was = now; }
    expect(was.length).toBe(9);
  });
  it("are never on a map before their time, and the newest is easy to find", () => {
    for (const line of [1, 2, 3, 4, 5, 7, 9, 11]) for (let stop = 0; stop < 3; stop++) for (const b of BIOMES) {
      if (FROM[b.id] > line) continue; const list = [0, 1].map((k) => buildZone(spec(k, { line, stop, biome: b.id }))), name = `${b.id} ${line}.${stop}`;
      for (const z of list) for (const h of z.hazards) expect(kindsFor(z.spec), name).toContain(h.k);
      const l = lesson(list[0].spec); if (!l) { expect(line, name).toBe(1); continue; }
      expect(MENU[b.id][l.k], name).toBeGreaterThan(0); expect(mean(list.map((z) => of(z, l.k))), name).toBeGreaterThanOrEqual(l.k === "crane" || !l.fresh ? 1 : 2);
    }
    for (const z of zones(8, { line: 1, stop: 0 })) { expect(of(z, "car")).toBeGreaterThanOrEqual(1); expect(of(z, "car")).toBeLessThanOrEqual(2); expect(z.sealed.length).toBe(0); }
    for (const z of zones(8, { line: 1, stop: 1 })) expect(of(z, "wall")).toBeGreaterThan(1);
  });
});
describe("a street with a character", () => {
  const N = 15, list = {} as Record<MoodId, Zone[]>, at = (m: MoodId) => mean(list[m].map((z) => used(z).length)), share = (m: MoodId, ...k: HazardKind[]) => mean(list[m].map((z) => of(z, ...k) / used(z).length)), town = BIOMES.filter((b) => b.id !== "pinewood");
  beforeAll(() => { for (const m of MOOD_IDS) list[m] = Array.from({ length: N }, (_, k) => buildZone(spec(k, { mood: m, biome: m === "jam" ? (["oldtown", "rows", "port"] as const)[k % 3] : town[k % 5].id }))); });
  it("is as full or as empty as it says", () => {
    const n = at("plain"); expect(at("bare") / n).toBeGreaterThan(0.25); expect(at("bare") / n).toBeLessThan(0.45); expect(at("loaded") / n).toBeGreaterThan(1.35); expect(at("loaded") / n).toBeLessThan(1.75);
    for (const m of ["fuel", "jam", "live", "wet", "loose", "pipes"] as const) { expect(at(m) / n, m).toBeGreaterThan(1.03); expect(at(m) / n, m).toBeLessThan(1.4); }
  });
  it("is made mostly of its own kinds", () => {
    for (const [m, ...k] of [["fuel", "drum", "oil"], ["jam", "car"], ["live", "cable", "hydrant"], ["wet", "hydrant"], ["loose", "fall", "crane"], ["pipes", "gas"]] as [MoodId, ...HazardKind[]][]) { expect(share(m, ...k), m).toBeGreaterThan(0.5); expect(share("plain", ...k), m).toBeLessThan(share(m, ...k) * 0.85); }
    for (const z of list.jam) expect(of(z, "car")).toBeGreaterThanOrEqual(9);
    for (const z of list.live) { expect(of(z, "cable")).toBeGreaterThan(1); expect(of(z, "hydrant")).toBeGreaterThan(1); }
    for (const z of list.fuel) expect(of(z, "oil")).toBeGreaterThan(1);
  });
  it("can still open its sealed room when picked clean", () => { for (const z of list.bare) for (const r of z.sealed) expect(z.hazards.some((h) => (h.k === "drum" || h.k === "car") && away(h, z.hazards[r.wall]) < 6)).toBe(true); });
  it("never opens before its own kinds are known", () => { for (const m of MOOD_IDS) if (m !== "plain") for (const k of { bare: [], loaded: [], fuel: ["drum", "oil"], jam: ["car"], live: ["cable", "hydrant"], wet: ["hydrant"], loose: ["fall", "crane"], pipes: ["gas"], plain: [] }[m] as HazardKind[]) expect(kindsAt(MOODS[m].at, 0), m).toContain(k); });
});
describe("room for a thumb", () => {
  it("two things the trigger sets off never stand close together", () => {
    for (let k = 0; k < 90; k++) {
      const z = buildZone(spec(k, { line: 1 + ((k * 7) % 30), job: ALL[k % 10], mood: k % 2 ? MOOD_IDS[(k >> 1) % 9] : "plain" })), t = z.hazards.filter((h) => isTrigger(h.k));
      for (let i = 0; i < t.length; i++) for (let j = 0; j < i; j++) {
        const a = t[i], b = t[j], cars = a.k === "car" || b.k === "car", drum = [a, b].some((h) => h.k === "drum" && z.hazards.some((q) => q.k === "wall" && away(q, h) < 5.2)); // that one has to stand at its wall
        expect(away(a, b), `${k} ${a.k} ${b.k}`).toBeGreaterThanOrEqual(cars ? (drum ? 4 : 5) : 3.6);
      }
    }
  });
});
describe("the same spec", () => {
  it("gives the same things in the same places", () => { for (let k = 0; k < 9; k++) { const s = spec(k, { mood: MOOD_IDS[k], line: 9 }); expect(buildZone(s).hazards).toEqual(buildZone({ ...s }).hazards); } });
});
