/** The six late bosses as seen and heard: shapes that break where they should, motion that stays a body, sounds that exist, a part that keeps to the music. */
import fs from "node:fs";
import { describe, expect, it } from "vitest";
import * as THREE from "three";
import { GameAudio } from "../src/audio/audio";
import { FLAT_STATS } from "../src/core/contract";
import { BOSS_IDS, WEAPON_IDS, type FoeId } from "../src/core/data";
import { buildZone } from "../src/core/gen/build";
import { St, Sim } from "../src/core/sim";
import { BossSound, PARTS6, ROUND } from "../src/play/bosssound";
import { bake, BONES, CLIPS } from "../src/render/anim";
import { BOSS_CLIPS } from "../src/render/bossanim";
import { Crowd, type PeoplePack } from "../src/render/crowd";
import { hasPic } from "../src/ui/pics";

const A = "public/assets/", buf = fs.readFileSync(A + "people.bin"), people: PeoplePack = { json: JSON.parse(fs.readFileSync(A + "people.json", "utf8")), bin: buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length) as ArrayBuffer }, meshes = people.json.meshes;
const bank = JSON.parse(fs.readFileSync(A + "audio/sfx.json", "utf8")), real = new GameAudio(); real.setBank(bank);
const SIX = ["postmaster", "carousel", "diver", "understudy", "signalman", "hush"] as FoeId[], ALL = [...SIX, "ridehorse"];

describe("the six late bosses", () => {
  it("each has a big shape of its own within budget, and a picture like the other four", () => {
    for (const id of ALL) { const m = meshes[id]; expect(m, id).toBeTruthy(); expect(m.joints, id).toHaveLength(BONES); expect(m.ni / 3, id).toBeLessThan(17000); expect(m.max[1], id).toBeGreaterThan(2.7); }
    for (const id of BOSS_IDS) { expect(hasPic(`foe_${id}`), id).toBe(true); expect(fs.existsSync(`${A}pic/foe_${id}.webp`), id).toBe(true); }
  });
  it("moves through every clip without a bone flying off or a number going wrong", () => {
    const b = bake(Object.fromEntries(ALL.map((k) => [k, meshes[k]])) as never, false);
    for (const id of ALL) for (const c of BOSS_CLIPS) {
      const t = b.tracks[id][c]!, J = meshes[id].joints as number[][]; expect(t.dur, `${id} ${c}`).toBe(CLIPS[c].dur); let far = 0, first = "", moved = false;
      for (let f = 0; f < t.n; f++) { let sum = ""; for (let k = 0; k < BONES; k++) { const o = (t.start + f) * BONES * 12 + k * 12, q = J[k] ?? J[0]; for (let r = 0; r < 3; r++) { const v = b.data[o + r * 4] * q[0] + b.data[o + r * 4 + 1] * q[1] + b.data[o + r * 4 + 2] * q[2] + b.data[o + r * 4 + 3]; far = Math.max(far, Number.isFinite(v) ? Math.abs(v) : 1e9); sum += v.toFixed(3); } for (let r = 0; r < 12; r++) if (r < 3) sum += b.data[o + r].toFixed(3); } if (!f) first = sum; else if (sum !== first) moved = true; }
      expect(far, `${id} ${c}`).toBeLessThan(7); expect(moved, `${id} ${c} stands still`).toBe(true);
    }
  });
  it("is one draw call for the boss and one for its shadow at most", () => {
    const c = new Crowd(new THREE.Group(), people, 20); for (const id of ALL) { c.begin(0); c.add(id, 0, 0, 0, 0, "idle", 0.2, { stage: 2 }); c.end(); expect(c.group.children.filter((m) => m.visible).length, id).toBeLessThanOrEqual(2); } c.dispose();
  });
  it("plays a part of its own that stays inside the round and near the note it was made at", () => {
    expect(Object.keys(PARTS6).sort()).toEqual([...SIX].sort());
    for (const [id, p] of Object.entries(PARTS6)) { expect(bank.sfx[p.n], id).toBeTruthy(); expect(p.part.length, id).toBeGreaterThan(20); for (const [b, m, v] of p.part) { expect(b, id).toBeGreaterThanOrEqual(0); expect(b, id).toBeLessThan(ROUND); expect(Math.abs(m - p.at), `${id} ${m}`).toBeLessThanOrEqual(26); expect(v, id).toBeLessThanOrEqual(1); } }
  });
  it("roars, warns and falls out loud, with every sound in the bank", () => {
    for (const id of SIX) {
      const said = new Set<string>(); let song = 0; const a = new Proxy({}, { get: (_, k) => (k === "play" ? (n: string) => { said.add(n); } : k === "songTime" ? () => song : () => {}) }) as GameAudio, snd = new BossSound(a), spec = { seed: 21, biome: "oldtown", job: "boss", rules: [], line: 20, mix: 0, time: 1, boss: id } as never;
      const s = new Sim({ spec, ringer: "mara", weapons: ["repeater", "scattergun"], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 1, hp: 1, stats: { ...FLAT_STATS, hp: 3 }, foeHp: 1, foeDmg: 1, ranked: false, pool: WEAPON_IDS } as never, buildZone(spec)), inp = { dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 };
      s.foes = s.foes.filter((f) => f.k === id); const f = s.foes[0], g = s.landing(s.zone.gathers[0]?.x ?? s.x, s.zone.gathers[0]?.y ?? s.y), q = s.landing(g.x + 4, g.y); s.x = s.px = g.x; s.y = s.py = g.y; f.x = f.px = q.x; f.y = f.py = q.y; f.st = St.hunt; let own = 0;
      const hear = () => { for (const e of s.ev) if (snd.event(e, s)) own++; song += 1 / 30; snd.frame(s, 1 / 30); };
      for (let i = 0; i < 900; i++) { s.hp = s.maxHp; s.step(inp as never); hear(); }
      f.b!.room = 1e9; f.b!.phase = 2; f.hp = 1; f.vuln = 5; s.hurtFoe(f, 1e9, "shot", 0); hear();
      expect(said.has(`${id}_roar`), id).toBe(true); expect(said.has(PARTS6[id].n), id).toBe(true); expect(own, id).toBeGreaterThan(4); for (const n of said) expect(real.resolve(n) || bank.sfx[n], `${id}: ${n}`).toBeTruthy();
    }
  });
});
