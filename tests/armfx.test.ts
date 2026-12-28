import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import * as THREE from "three";
import { describe, expect, it } from "vitest";
import { FLAT_STATS } from "../src/core/contract";
import { WEAPON_IDS } from "../src/core/data";
import { plain } from "../src/core/parts";
import { NO_INPUT } from "../src/core/replay";
import { Sim } from "../src/core/sim";
import { CLIPS, OTHER } from "../src/render/anim";
import { ArmFx, HOLD, PIECES, STROKE, STROKES, type Hands } from "../src/render/armfx";
import { parsePack } from "../src/render/pack";
import { icon, iconNames } from "../src/ui/icons";
import { hasPic } from "../src/ui/pics";

const pub = (n: string) => join(__dirname, "../public/assets", n), json = JSON.parse(readFileSync(pub("kit.json"), "utf8")), raw = readFileSync(pub("kit.bin")), kit = parsePack(json, raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length) as ArrayBuffer);
const ODD = WEAPON_IDS.slice(8);

describe("the twelve odd guns, seen and held", () => {
  it("have a model, a picture and an icon each", () => { for (const w of WEAPON_IDS) { expect(kit.has(w), w).toBe(true); expect(hasPic(w), w).toBe(true); expect(existsSync(pub(`pic/${w}.webp`)), w).toBe(true); expect(iconNames(), w).toContain(w); } expect(new Set(WEAPON_IDS.map((w) => icon(w))).size).toBe(20); for (const p of [...PIECES, "x_ice"]) expect(kit.has(p), p).toBe(true); });
  it("are held in a way the arms know", () => { for (const w of ODD) if (w !== "whip") expect(OTHER[HOLD[w]], w).toBeTruthy(); for (const c of Object.values(STROKE)) { expect(CLIPS[c]).toBeTruthy(); expect(STROKES[c]).toBeLessThanOrEqual(CLIPS[c].dur); } });
  it("draw a whole fight without asking for more than their pools, and leave the simulation alone", () => {
    const no = () => {}, used = new Set<string>(), fx = new Proxy({ lit: { value: 1 } }, { get: (t, k) => (k === "lit" ? t.lit : no) });
    for (const w of ODD) {
      const cfg = { spec: { seed: 5, biome: "oldtown", job: "power", rules: [], line: 4, mix: 0, time: 0 }, ringer: "mara", weapons: [w], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: FLAT_STATS, foeHp: 3, foeDmg: 0, ranked: false, pool: [], kit: { builds: [plain(w)], bell: null, gadget: null, parts: [], guns: [] } } as unknown as ConstructorParameters<typeof Sim>[0];
      const run = (draw: boolean) => {
        const s = new Sim(cfg), scene = new THREE.Scene(), art = new ArmFx(scene, kit, false); let T = 0; const v = { d: (n: string) => { used.add(n); return { add: (...a: number[]) => { for (const q of a.slice(0, 7)) if (q !== undefined) expect(Number.isFinite(q), `${w} ${n}`).toBe(true); }, mat: (m: THREE.Matrix4) => expect(m.elements.every(Number.isFinite), `${w} ${n}`).toBe(true) }; }, fx, G: { add: no, shade: no }, get T() { return T; }, dt: 1 / 30, low: false, flash: true, k: 1, on: () => true, many: () => 1, fit: (n: number) => n, shake: no, kick: no, light: no, near: () => 1, loose: () => 0 } as unknown as Hands;
        s.foes = []; const g = s.zone.gathers[0]; s.x = s.px = g.x; s.y = s.py = g.y; for (let i = 0; i < 24; i++) { const o = s.landing(s.x + Math.cos(i) * (3 + i * 0.2), s.y + Math.sin(i) * (3 + i * 0.2)); s.addFoe("drifter", o.x, o.y, 3); }
        for (let i = 0; i < 150; i++) { s.hp = s.maxHp; s.step(NO_INPUT); T += 1 / 30; if (draw) { for (const e of s.ev) art.event(e, s, v); art.held(s, v, new THREE.Matrix4().setPosition(s.x, 1, s.y), w, s.x, s.y, 0, STROKE[w] ?? "", 0.1); art.draw(s, 0.5, v, s.x, s.y); } } art.dispose(); expect(scene.children.length).toBe(0); return JSON.stringify([s.x, s.y, s.kills, s.foes.map((f) => [f.x, f.y, f.hp])]);
      };
      expect(run(true), w).toBe(run(false));
    }
    for (const p of ["x_link", "x_treadle", "x_harpoon", "x_ball", "x_tar", "x_bird", "x_spike", "x_peg", "x_hosereel"]) expect(used, p).toContain(p);
  }, 60000);
});
