import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import * as THREE from "three";
import { describe, expect, it } from "vitest";
import { LATE } from "../src/core/late";
import { bake, clipsFor, STYLES } from "../src/render/anim";
import { LATE_HEAD } from "../src/render/latefx";
import { hasPic } from "../src/ui/pics";

const root = join(__dirname, ".."), meshes = JSON.parse(readFileSync(join(root, "public/assets/people.json"), "utf8")).meshes as Record<string, { ni: number; joints: number[][] }>;
const ALL = [...LATE, "half_a", "half_b"];
describe("the later eight are drawn", () => {
  it("each has a body, a light one for crowds, a way of moving and a picture", () => {
    for (const k of ALL) { expect(meshes[k], k).toBeTruthy(); expect(meshes[k].ni / 3, k).toBeLessThan(7000); expect(meshes[k + "_lo"].ni / 3, k).toBeLessThan(1000); expect(STYLES[k], k).toBeTruthy(); }
    for (const k of LATE) { expect(LATE_HEAD[k], k).toBeGreaterThan(0.5); expect(hasPic(`foe_${k}`), k).toBe(true); expect(existsSync(join(root, `public/assets/pic/foe_${k}.webp`)), k).toBe(true); }
    expect(meshes.moth_lo.ni / 3).toBeLessThan(130);
  });
  it("their own clips are theirs, and no pose is broken", () => {
    for (const [k, c] of [["tether", "haul"], ["kettle", "boil"], ["stilt", "over"], ["snuffer", "snuff"]] as const) expect(clipsFor(k)).toContain(c);
    const b = bake(Object.fromEntries(ALL.map((k) => [k, { joints: meshes[k].joints }])), false); for (const v of b.data) if (!Number.isFinite(v)) throw new Error("a pose is not a number"); expect(b.tex).toBeInstanceOf(THREE.DataTexture);
  });
});
