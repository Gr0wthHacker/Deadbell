/** Plays the side rides with stand-ins: how long they take and how often they are cleared. vite-node tools/modes.ts [tries] [line,line] [mode] [V] */
import { Bot, GHOST, HUMANS, HumanBot } from "../src/core/bot";
import { MODE_IDS, type ModeId } from "../src/core/modes";
import { foeDmg, foeHp } from "../src/core/meta";
import { FLAT_STATS } from "../src/core/contract";
import { Sim } from "../src/core/sim";
import { BIOMES } from "../src/core/data";
import { MODES } from "../src/core/modes";
import { emptyMemory, pickZone } from "../src/core/route";
import { Rng } from "../src/core/rng";
const per = Number(process.argv[2] ?? 8), lines = (process.argv[3] ?? "4,10,18").split(",").map(Number), only = process.argv[4]; void BIOMES;
for (const m of MODE_IDS) { if (only && only !== "-" && only !== m) continue; for (const line of lines) { if (line < MODES[m].at) continue; const cells: string[] = []; for (const who of ["novice", "average", "good", ...(m === "quiet" ? ["ghost"] : [])] as ("novice" | "average" | "good" | "ghost")[]) {
  let win = 0, T = 0, W = 0, got = 0, kills = 0; const ends: string[] = []; for (let i = 0; i < per; i++) {
    const g = new Rng(7700 + i * 31 + line, "m" + m), z = pickZone(g, emptyMemory(), line, [], { job: MODES[m].job }); z.rules = []; z.play = m;
    const p = Math.sqrt(foeHp(line) * foeDmg(line)), s = new Sim({ spec: z, ringer: "mara", weapons: ["repeater", "crossbow"], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: { ...FLAT_STATS, dmg: p, hp: p }, foeHp: foeHp(line), foeDmg: foeDmg(line), ranked: false, pool: [] }), b = who === "ghost" ? new Bot(GHOST, i + 1) : new HumanBot(HUMANS[who], i + 1); // an even fight
    while (!s.over && s.t < 480) s.step(b.input(s)); const r = s.result(); if (r.cleared) { win++; W += r.seconds; } T += r.seconds; got += r.goal ?? 0; kills += r.kills; ends.push(`${r.cleared ? "W" : s.hp <= 0 ? "x" : "t"}${Math.round(r.seconds)}`);
  }
  cells.push(`${who} ${Math.round((100 * win) / per)}% ${(T / per).toFixed(0)}s${win ? ` (won ${(W / win).toFixed(0)}s)` : ""} got ${(got / per).toFixed(2)} k${(kills / per).toFixed(0)}`); if (process.argv[5]) cells.push(ends.join(" ")); }
  console.log(m.padEnd(7), `line ${line}`.padEnd(8), cells.join(" | ")); } }
