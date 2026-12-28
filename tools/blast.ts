/** What carrying an explosive gun is worth, played by stand-ins: npx vite-node tools/blast.ts [runs] [average|good] [which of the list, such as 5,6]. For each gun alone in hand: zones cleared, kills, and health lost by cause, a zone. */
import { FLAT_STATS } from "../src/core/contract"; import { HumanBot, HUMANS } from "../src/core/bot"; import { buildZone } from "../src/core/gen/build"; import { emptyMemory, pickZone } from "../src/core/route"; import { Rng } from "../src/core/rng"; import { Sim } from "../src/core/sim"; import { nameOf, plain, type Build } from "../src/core/parts";
const N = Number(process.argv[2] ?? 40), who = (process.argv[3] ?? "average") as "average" | "good", P = (a: any, b: any = null, ...parts: any[]): Build => ({ a, b, parts });
const list: Build[] = [plain("nailer"), plain("repeater"), plain("scattergun"), plain("arcrod"), plain("sawcaster"), plain("thumper"), P("thumper", "burner"), P("thumper", "arcrod"), P("thumper", "thumper"), P("nailer", "thumper"), P("crossbow", "thumper"), P("scattergun", "thumper"), P("thumper", null, "petrol", "fireworks")], jobs = ["power", "nest", "hold", "gather", "escort"] as const;
const only = process.argv[4]?.split(",").map(Number);
for (const [nr, b] of list.entries()) {
  if (only && !only.includes(nr)) continue;
  let ok = 0, kills = 0, t = 0; const by: Record<string, number> = {};
  for (let i = 0; i < N; i++) {
    const spec = { ...pickZone(new Rng(90 + i, "blast"), emptyMemory(), 6, [], { job: jobs[i % jobs.length] }), line: 6, rules: [] }; const s = new Sim({ spec, ringer: "mara", weapons: [b.a], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: { ...FLAT_STATS, dmg: 1.5, hp: 1.5 }, foeHp: 1.5, foeDmg: 1.5, ranked: false, pool: [], kit: { builds: [{ ...b, parts: [...b.parts] }], bell: null, gadget: null, parts: [], guns: [] } } as any, buildZone(spec)), q = s as any; const bot = new HumanBot(HUMANS[who], i + 1);
    for (let k = 0; k < 30 * 420 && !s.over; k++) { q.picks = s.picks.filter((p) => p.k !== "gun" && p.k !== "part"); s.step(bot.input(s)); for (const e of s.ev) if (e.t === "hurt") by[e.k!] = (by[e.k!] ?? 0) + (e.n ?? 0) / s.maxHp; }
    if (s.over === "cleared") ok++; kills += s.kills; t += s.t;
  }
  console.log(nameOf(b).padEnd(26), `cleared ${((ok / N) * 100).toFixed(0)}%`.padEnd(13), `kills ${(kills / N).toFixed(0)}`.padEnd(10), `${(t / N).toFixed(0)}s`.padEnd(6), "lost % of health:", Object.entries(by).sort((a, c) => c[1] - a[1]).map(([k, v]) => `${k} ${((v / N) * 100).toFixed(0)}`).join(", "));
}
