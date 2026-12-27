/** The tram stops at stops: a platform beside a track that runs right across the map, with a shelter and a sign. */
import { describe, expect, it } from "vitest";
import { buildZone } from "../src/core/gen/build";
import { LAYOUTS } from "../src/core/levels";
import { VOID, WALL, type ZoneSpec } from "../src/core/gen/zone";

const spec = (l: (typeof LAYOUTS)[number], seed: number): ZoneSpec => ({ seed, biome: l.biome, layout: l.id, job: "power", rules: [], line: Math.max(3, l.at), mix: 0, time: 0, mood: "plain", stop: 1 }) as unknown as ZoneSpec;
describe("tram stops", () => {
  it("every street plan ends at one, and the track is clear from edge to edge", () => {
    let starts = 0; for (const l of LAYOUTS) for (const seed of [11, 212]) {
      const z = buildZone(spec(l, seed)), st = z.stops!; expect(st, l.id).toBeTruthy(); if (st.start) { starts++; expect(z.start.x).toBeCloseTo(st.start.x, 0); expect(Math.hypot(st.start.x - st.exit.x, st.start.y - st.exit.y), l.id).toBeGreaterThan(30); }
      expect(Math.hypot(z.exit.x - st.exit.x, z.exit.y - st.exit.y), l.id).toBeLessThan(1);
      for (const q of [st.start, st.exit]) if (q) {
        expect(Math.abs(q.y - q.ry), l.id).toBeCloseTo(3, 5); for (let x = 0; x < z.w; x++) { const c = z.solid[Math.floor(q.ry) * z.w + x]; expect(c !== WALL && c !== VOID, `${l.id} track at ${x}`).toBe(true); }
        const near = (k: string, r: number) => z.props.some((p) => p.k === k && Math.hypot(p.x - q.x, p.y - q.y) < r); expect(near("bus_stop", 6.5), l.id).toBe(true); expect(near("tram_post", 5), l.id).toBe(true); expect(z.props.filter((p) => p.k === "rail" && p.y === q.ry).length).toBeGreaterThan(z.w / 4 - 2);
      }
    } expect(starts).toBeGreaterThan(LAYOUTS.length);
  });
});
