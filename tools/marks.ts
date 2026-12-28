/** What cleared lines look like, for the marks in core/marks.ts: score, minutes and how much of each second mark a skilled player does without trying.
 *  Usage: npx vite-node tools/marks.ts [rides per line, default 6] [lines] [average|ace] */
import { HumanBot, HUMANS } from "../src/core/bot";
import { tierOfLine } from "../src/core/gear";
import { might } from "../src/core/compare";
import { bellPool, gadgetPool, newSave, powerOf, weaponPool } from "../src/core/meta";
import { LINES } from "../src/core/lines";
import { targetOf, wayDone, wayOf } from "../src/core/marks";
import { gunOf, merge, newKit, partsAt, placesAt, plain, slotsOf, type Build } from "../src/core/parts";
import { ridersAt } from "../src/core/ringers";
import { Rng } from "../src/core/rng";
import { applyResult, pickOffer, runScore, startRun } from "../src/core/route";
import { Sim } from "../src/core/sim";
import { statsAt } from "./stats";

const N = Number(process.argv[2] ?? 6), LS = process.argv[3] ? process.argv[3].split(",").map(Number) : [1, 5, 10, 15, 20, 25, 30], who = process.argv[4] === "average" ? "average" : "ace";
const med = (a: number[]) => [...a].sort((x, y) => x - y)[Math.floor(a.length / 2)] ?? 0;
for (const line of LS) {
  const score: number[] = [], got: number[] = [], mins: number[] = [], foe: number[] = [], all1: number[] = []; let ok = 0, won = 0;
  for (let i = 0; i < N; i++) {
    const save = newSave(i * 31 + 5, "b"), g = new Rng(i * 7 + line, who); save.lineOpen = line; save.depot.workshop = Math.min(10, Math.floor(line * 0.8)); save.depot.foundry = Math.min(4, Math.floor(line * 0.5)); save.depot.infirmary = Math.min(8, Math.floor(line * 0.4));
    const run = startRun(save, { mode: "line", level: line, now: 1e12, seed: i * 7717 + 3 }), pool = weaponPool(save); run.stats = statsAt(line, who === "ace" ? 1.2 : 1); run.power = powerOf(run.stats); run.ringer = g.pick(ridersAt(line)); run.bell = g.pick(bellPool(save)); run.gadget = g.pick(gadgetPool(save));
    const make = (): Build => { const slots = placesAt(tierOfLine(line)), a = { ...plain(g.pick(pool)), slots }; let b: Build = a; if (line > 1 && g.f() < 0.85) b = merge(a, { ...plain(g.pick(pool)), slots }); while (line > 1 && b.parts.length < slotsOf(b)) b.parts.push(g.pick(partsAt(line))); return b; };
    const all = Array.from({ length: who === "ace" ? 40 : 6 }, make).sort((a, b) => might(gunOf(b)) - might(gunOf(a))), two = [all[0], all.find((b) => b.a !== all[0].a) ?? all[1]]; run.kit = { ...newKit([]), builds: two }; run.weapons = two.map((b) => b.a);
    while (!run.over) { const c = pickOffer(run, i % run.offers.length), s = new Sim(c), b = new HumanBot(HUMANS[who], i * 5 + run.stop); while (!s.over && s.t < 900) s.step(b.input(s)); applyResult(run, s.result()); }
    if (run.over !== "cleared") continue; won++; const w = wayDone(line, run.played.map((p) => p.result)); score.push(runScore(run)); got.push(w.have); mins.push(run.played.reduce((n, p) => n + p.result.seconds, 0) / 60); if (w.ok) ok++; foe.push(run.played.reduce((n, p) => n + (p.result.killsBy[LINES[line - 1].foe] ?? 0), 0)); all1.push(run.played.reduce((n, p) => n + p.result.kills, 0));
  }
  console.log(`line ${line}: won ${won}/${N}, score ${med(score)} (${Math.min(...score)} to ${Math.max(...score)}), target ${targetOf(line)} beaten ${score.filter((x) => x >= targetOf(line)).length}, minutes ${med(mins).toFixed(1)}. ${wayOf(line).text}: usual ${med(got).toFixed(1)}, done ${ok}. ${LINES[line - 1].foe} ${med(foe)} of ${med(all1)}`);
}
