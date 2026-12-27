/** Run by sim.test.ts in its own process: plays the shared list of zones and prints their fingerprints. */
import { playLive, setup } from "./play_kit";
import { REPEAT } from "./repeat_list";
console.log(JSON.stringify(REPEAT.map(([seed, job, rules]) => { const r = playLive(setup(seed, job, rules), seed, 15); return [r.hash, r.result, r.inputs.length]; })));
