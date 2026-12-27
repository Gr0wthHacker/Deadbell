/** Plays zones with bots and prints how they go. Usage: vite-node tools/sim.ts [perJob] [line] [bot|all] */
import { FLAT_STATS, type ZoneConfig } from "../src/core/contract";
import { BELL_IDS, BIOMES, GADGET_IDS, RINGER_IDS, ROUTE_JOBS, RULE_IDS, WEAPON_IDS, type JobId } from "../src/core/data";
import { Bot, BOTS } from "../src/core/bot";
import { Sim } from "../src/core/sim";
import { Rng } from "../src/core/rng";
const per = Number(process.argv[2] ?? 6), line = Number(process.argv[3] ?? 1), who = process.argv[4] ?? "mixed", only = process.argv[5];
export function cfg(seed: number, job: JobId, line: number, rules = true): ZoneConfig {
  const g = new Rng(seed, "cfg"); const w = g.shuffle([...WEAPON_IDS]);
  return { spec: { seed, biome: g.pick(BIOMES).id, job, rules: rules && g.chance(0.5) ? [g.pick(RULE_IDS)] : [], line, mix: g.int(0, 7), time: g.int(0, 3) }, ringer: g.pick(RINGER_IDS), weapons: [w[0], w[1]], bell: g.pick(BELL_IDS), gadget: g.pick(GADGET_IDS), finds: [], level: 0, xp: 0, rerolls: 1, hp: 1, stats: { ...FLAT_STATS }, foeHp: 1, foeDmg: 1, ranked: false, pool: WEAPON_IDS };
}
const t0 = Date.now(); let ticks = 0;
const pct = (n: number, d: number) => `${Math.round((100 * n) / Math.max(1, d))}%`;
for (const st of BOTS.filter((b) => who === "all" || b.name === who)) {
  console.log(`== ${st.name}, line ${line}`); const all: Record<string, number[]> = {}; const by: Record<string, [number, number]> = {}; const add = (k: string, win: boolean) => { const q = (by[k] ??= [0, 0]); q[1]++; if (win) q[0]++; };
  for (const job of [...ROUTE_JOBS, "boss", "endless"] as JobId[]) {
    if (only && only !== job) continue;
    let win = 0, dead = 0, stuck = 0, T = 0, k = 0, hz = 0, sm = 0, sc = 0, lv = 0, peal = 0, mx = 0, sp = 0, br = 0, td = 0, nz = 0;
    for (let i = 0; i < per; i++) {
      const c = cfg(1000 + i * 37 + job.length * 911, job, line); if (job === "boss") c.finds = ["bigbore", "thickcoat", "oiled", "quickhands"];
      const s = new Sim(c), b = new Bot(st, i + 1); let m = 0;
      while (!s.over && s.t < 720) { s.step(b.input(s)); ticks++; m = Math.max(m, s.foes.length); }
      const r = s.result(); const w = r.cleared; if (w) win++; else if (r.died) dead++; else stuck++; T += r.seconds; k += r.kills; hz += r.hazardKills; sm += r.stirMax; sc += r.score; lv += r.level; peal += r.bestPeal; mx += m; sp += r.scrap; br += r.bronze; td += r.takedowns; nz += r.noise;
      if (job !== "endless") { add("w:" + c.weapons[0], w); add("b:" + c.bell, w); add("p:" + c.spec.biome, w); for (const q of c.spec.rules) add("r:" + q, w); }
      if (!w && !r.died && job !== "endless" && process.env.V) console.log("stuck", job, c.spec, s.x.toFixed(1), s.y.toFixed(1), s.sites.filter((q) => !q.done));
    }
    console.log(job.padEnd(8), `clear ${pct(win, per)} down ${pct(dead, per)} stuck ${stuck} | ${(T / per).toFixed(0)}s kills ${(k / per).toFixed(0)} env ${pct(hz, k)} td ${(td / per).toFixed(0)} stir ${(sm / per).toFixed(1)} score ${(sc / per).toFixed(0)} lv ${(lv / per).toFixed(1)} peal ${(peal / per).toFixed(0)} crowd ${(mx / per).toFixed(0)} scrap ${(sp / per).toFixed(0)} bronze ${(br / per).toFixed(1)} noise ${(nz / per).toFixed(0)}`);
  }
  console.log(Object.entries(by).sort().map(([k, [a, b]]) => `${k} ${pct(a, b)}/${b}`).join("  ")); void all;
}
console.log(`${((Date.now() - t0) / 1000).toFixed(1)}s, ${((1000 * (Date.now() - t0)) / ticks / 1000).toFixed(3)} ms a step`);
