import fs from "node:fs";
import { describe, expect, it } from "vitest";
import * as THREE from "three";
import { GameAudio } from "../src/audio/audio";
import { FLAT_STATS } from "../src/core/contract";
import { RINGER_IDS, WEAPON_IDS } from "../src/core/data";
import { buildZone } from "../src/core/gen/build";
import { Sim } from "../src/core/sim";
import { TollSound } from "../src/play/tollsound";
import { BODIES } from "../src/render/bodies";
import { Crowd, type PeoplePack } from "../src/render/crowd";
import { hasPic } from "../src/ui/pics";

const A = "public/assets/", buf = fs.readFileSync(A + "people.bin"), people: PeoplePack = { json: JSON.parse(fs.readFileSync(A + "people.json", "utf8")), bin: buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length) as ArrayBuffer }, meshes = people.json.meshes;
const bank = JSON.parse(fs.readFileSync("public/assets/audio/sfx.json", "utf8")), real = new GameAudio(); real.setBank(bank);

describe("the ten Ringers", () => {
  it("each has a body of 17 bones under 12,000 triangles, a fine mesh under 40,000 with the same bones, its measures and its pictures", () => {
    expect(Object.keys(BODIES).sort()).toEqual([...RINGER_IDS].sort());
    for (const id of RINGER_IDS) {
      const m = meshes[id], b = BODIES[id]; expect(m.ni / 3, id).toBeLessThan(12000); expect(m.joints, id).toHaveLength(17); const f = JSON.parse(fs.readFileSync(`${A}hd/${id}.json`, "utf8")).meshes[id]; expect(f.ni / 3, id).toBeLessThan(40000); expect(f.nv, id).toBeLessThan(30000); expect(f.joints).toEqual(m.joints); expect(fs.statSync(`${A}hd/${id}.bin`).size, id).toBeLessThan(0.95e6); expect(Math.abs(m.max[1] - b.h), id).toBeLessThan(0.03); expect(b.chest[0], id).toBeGreaterThan(Math.abs(m.joints![5][0])); expect(b.head.y, id).toBeGreaterThan(m.joints![4][1]); expect(b.head.top, id).toBeLessThanOrEqual(b.h);
      for (const p of ["face_", "ringer_"]) { expect(hasPic(p + id), id).toBe(true); expect(fs.existsSync(`${A}pic/${p}${id}.webp`), id).toBe(true); }
    }
    expect(fs.statSync(A + "people.bin").size).toBeLessThan(10.3e6);
  });
  it("a dozen tin dogs are one draw call and few triangles", () => {
    const c = new Crowd(new THREE.Group(), people, 20); c.begin(0); for (let i = 0; i < 12; i++) c.add("button", i, 0, 0, 0, i % 2 ? "run" : "strike", i * 0.1, { far: true } as never); c.end(); const on = c.group.children.filter((m) => m.visible) as THREE.InstancedMesh[]; expect(on).toHaveLength(1); expect(meshes.button_lo.ni / 3).toBeLessThan(600); c.dispose();
  });
  it("every big move of the new six makes its own sounds, all of them in the bank, and the old four keep theirs", () => {
    for (const id of RINGER_IDS) {
      const said = new Set<string>(); let made = 0; const a = new Proxy({}, { get: (_, k) => (k === "play" || k === "loop" ? (n: string) => { said.add(n); } : () => { made++; }) }) as GameAudio, spec = { seed: 21, biome: "oldtown", job: "power", rules: [], line: 4, mix: 0, time: 1 } as never, t = new TollSound(a);
      const s = new Sim({ spec, ringer: id, weapons: ["repeater", "scattergun"], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 1, hp: 1, stats: { ...FLAT_STATS, hp: 3 }, foeHp: 1, foeDmg: 1, ranked: false, pool: WEAPON_IDS } as never, buildZone(spec)), inp = { dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 }; s.maxHp = s.hp = 1e5; s.toll = 1; (s as unknown as { ring(i: unknown): void }).ring(inp); let mine = 0; const hear = () => { for (const e of s.ev) if (t.event(e, s)) mine++; t.frame(s); }; hear(); for (let i = 0; i < 260; i++) { s.step(inp as never); hear(); }
      if (["mara", "wren", "odell", "ash"].includes(id)) expect(mine, id).toBe(0); else { expect(mine, id).toBeGreaterThan(1); expect(said.size + made, id).toBeGreaterThan(3); } for (const n of said) expect(real.resolve(n) || bank.sfx[n], `${id}: ${n}`).toBeTruthy();
    }
  });
});
