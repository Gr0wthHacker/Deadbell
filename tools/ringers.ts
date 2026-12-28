/** The ten Ringers on the same streets with the same kit: how often each one gets home, and what they score.
 *  Usage: vite-node tools/ringers.ts [seeds] [line] [from] [all|juno,bram...]   prints a table, and JSON=file adds the raw rows to a file */
import { appendFileSync } from "node:fs";
import { FLAT_STATS, type ZoneConfig } from "../src/core/contract";
import { BELL_IDS, BIOMES, GADGET_IDS, RINGER_IDS, ROUTE_JOBS, type RingerId, type WeaponId } from "../src/core/data";
import { Bot, BOTS } from "../src/core/bot";
import { Rng } from "../src/core/rng";
import { Sim } from "../src/core/sim";
const n = Number(process.argv[2] ?? 20), line = Number(process.argv[3] ?? 8), from = Number(process.argv[4] ?? 0), who = !process.argv[5] || process.argv[5] === "all" ? RINGER_IDS : (process.argv[5].split(",") as RingerId[]);
const GUNS: WeaponId[] = ["nailer", "crossbow", "repeater", "scattergun", "burner", "arcrod", "sawcaster", "thumper"];
const setup = (seed: number, ringer: RingerId): ZoneConfig => { const g = new Rng(seed, "ten"), w = g.shuffle([...GUNS]); return { spec: { seed: g.u32(), biome: g.pick(BIOMES).id, job: ROUTE_JOBS[seed % ROUTE_JOBS.length], rules: [], line, mix: g.int(0, 7), time: g.int(0, 3) }, ringer, weapons: [w[0], w[1]], bell: g.pick(BELL_IDS), gadget: g.pick(GADGET_IDS), finds: [], level: 0, xp: 0, rerolls: 1, hp: 1, stats: { ...FLAT_STATS }, foeHp: 1, foeDmg: 1, ranked: true, pool: GUNS }; };
const T: Record<string, { win: number; score: number; tolls: number; secs: number; kills: number; peak: number }> = {};
for (const r of who) T[r] = { win: 0, score: 0, tolls: 0, secs: 0, kills: 0, peak: 0 };
for (let i = from; i < from + n; i++) for (const r of who) { const q = T[r], c = setup(9000 + i * 13, r), s = new Sim(c), b = new Bot(BOTS[i % 3], i + 1); while (!s.over && s.t < 700) { s.step(b.input(s)); q.peak = Math.max(q.peak, s.pups.length + s.decoys.length + s.graves.length + s.express.length + s.beam.length); } const o = s.result(); if (o.cleared) q.win++; q.score += o.score; q.tolls += s.tolls; q.secs += o.seconds; q.kills += o.kills; if (process.env.JSON) appendFileSync(process.env.JSON, JSON.stringify({ r, i, line, win: o.cleared ? 1 : 0, score: o.score, tolls: s.tolls, kills: o.kills }) + "\n"); }
const mid = (v: number[]) => { const s = [...v].sort((a, b) => a - b), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; }, ms = mid(who.map((r) => T[r].score / n)), mw = mid(who.map((r) => T[r].win / n));
for (const r of who) { const q = T[r]; console.log(r.padEnd(8), `score ${Math.round(q.score / n)} (${((q.score / n / ms - 1) * 100).toFixed(1)}%) clear ${((q.win / n) * 100).toFixed(1)}% (${((q.win / n - mw) * 100).toFixed(1)}) big moves ${(q.tolls / n).toFixed(1)} kills ${(q.kills / n).toFixed(0)} ${(q.secs / n).toFixed(0)} s, most lasting things ${q.peak}`); }
