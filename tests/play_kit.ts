/** Helpers for the zone tests: setups, and playing a zone the way the game screen does. */
import { FLAT_STATS, type Input, type ZoneConfig, type ZoneResult } from "../src/core/contract";
import { BELL_IDS, BIOMES, GADGET_IDS, RINGER_IDS, WEAPON_IDS, type BiomeId, type JobId, type RuleId } from "../src/core/data";
import { Bot, BOTS } from "../src/core/bot";
import { NO_INPUT, Recorder } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { Sim } from "../src/core/sim";
import { B } from "../src/core/contract";

export function setup(seed: number, job: JobId, rules: RuleId[], over: Partial<ZoneConfig> = {}, line = 1 + (seed % 14), biome?: BiomeId): ZoneConfig {
  // the first eight are shuffled as they always were, so each number still gives the same street; every other one then hands out later guns too
  const g = new Rng(seed, "test"), w = g.shuffle(WEAPON_IDS.slice(0, 8)), late = new Rng(seed, "late").shuffle(WEAPON_IDS.slice(8)); if (seed % 2) w[0] = late[0]; if (seed % 3 === 0) w[1] = late[1];
  return {
    spec: { seed: g.u32(), biome: biome ?? g.pick(BIOMES).id, job, rules, line, mix: g.int(0, 7), time: g.int(0, 3) }, ringer: g.pick(RINGER_IDS), weapons: [w[0], w[1]], bell: g.pick(BELL_IDS), gadget: g.pick(GADGET_IDS),
    finds: [], level: 0, xp: 0, rerolls: 1, hp: 1, stats: { ...FLAT_STATS }, foeHp: 1, foeDmg: 1, ranked: false, pool: WEAPON_IDS, ...over,
  };
}
export interface Live { result: ZoneResult; inputs: string; hash: number; over: Sim["over"]; drafts: number; ticks: number }
/** Same order of events as src/play/session.ts: no steps while cards are up, and a choice is one input with only pick set. */
export function playLive(cfg: ZoneConfig, bot = 1, quitAt = Infinity, max = 900): Live {
  const s = new Sim(cfg), rec = new Recorder(), b = new Bot(BOTS[bot % BOTS.length], cfg.spec.seed & 1023); let drafts = 0;
  while (!s.over) {
    if (s.draft) { drafts++; const i: Input = { ...NO_INPUT, pick: drafts % 7 === 6 ? 5 : drafts % 5 === 4 && s.rerolls ? 4 : b.input(s).pick }; rec.add(i); s.step(i); continue; }
    const i = { ...b.input(s) }; if (s.t >= quitAt || s.t >= max) i.b |= B.quit;
    rec.add(i); s.step(i);
  }
  return { result: s.result(), inputs: rec.text(), hash: s.hash(), over: s.over, drafts, ticks: rec.ticks };
}
