import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { GameAudio } from "../src/audio/audio";
import { FLAT_STATS } from "../src/core/contract";
import { LATE } from "../src/core/late";
import { NO_INPUT } from "../src/core/replay";
import { Sim, type Ev } from "../src/core/sim";
import { LateSound } from "../src/play/latesound";

const bank = JSON.parse(readFileSync(join(__dirname, "../public/assets/audio/sfx.json"), "utf8"));
const world = () => { const s = new Sim({ spec: { seed: 5, biome: "oldtown", job: "power", rules: [], line: 14, mix: 0, time: 0 }, ringer: "mara", weapons: ["nailer"], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: FLAT_STATS, foeHp: 40, foeDmg: 0, ranked: false, pool: [] } as unknown as ConstructorParameters<typeof Sim>[0]); s.foes = []; const g = s.zone.gathers[0]; s.x = s.px = g.x; s.y = s.py = g.y; return s; };
const ear = () => { const said: string[] = [], a = new Proxy({}, { get: (_, k) => (k === "play" ? (n: string) => { said.push(n); } : () => {}) }) as GameAudio; return { said, q: new LateSound(a) }; };

describe("the later eight are heard", () => {
  it("each has its own sound when it is near", () => {
    for (const k of LATE) {
      const s = world(), { said, q } = ear(); for (let i = 0; i < 4; i++) { const o = s.landing(s.x + 4 + i, s.y); s.addFoe(k, o.x, o.y, 3); }
      for (let i = 0; i < 90; i++) { s.hp = s.maxHp; s.step(NO_INPUT); q.frame(s, 1 / 30); } expect(said, k).toContain(k);
    }
  });
  it("asks only for sounds that exist, for all they do", () => {
    const real = new GameAudio(); real.setBank(bank); const s = world(), { said, q } = ear(), at = { x: s.x, y: s.y, id: 1 };
    for (const k of LATE) for (const t of ["wind", "strike", "kill"]) for (const n of [0, 1]) q.event({ t, k, n, ...at } as Ev, s);
    for (const t of ["deaf", "led", "leadlost", "line", "lineon", "lineoff", "boil", "scald", "over", "trip", "flutter", "split", "reach", "snuffed", "darkrun", "siege", "twosides"]) expect(q.event({ t, n: 1, ...at } as Ev, s), t).toBe(true);
    q.event({ t: "boil", n: 0.5, ...at } as Ev, s); expect(new Set(said).size).toBeGreaterThan(24); for (const n of said) expect(real.resolve(n), n).toBeTruthy();
  });
  it("leaves the others to the usual sounds", () => { const { q } = ear(); expect(q.event({ t: "wind", k: "slab", x: 1, y: 1 } as Ev, world())).toBe(false); });
});
