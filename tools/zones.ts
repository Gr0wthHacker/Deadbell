/** Builds many zones of each place type and reports on the fairness checks. Usage: vite-node tools/zones.ts [count] [--draw] */
import { BIOMES, ROUTE_JOBS } from "../src/core/data";
import { attempt } from "../src/core/gen/build";
const N = Number(process.argv[2] ?? 60), draw = process.argv.includes("--draw");
for (const b of BIOMES) {
  const t0 = Date.now(); const why: Record<string, number> = {}; let tries = 0, fail = 0, narrow = 0, open = 0, wl = 0, haz = 0, foes = 0, bld = 0; const wls: number[] = [];
  for (let s = 0; s < N; s++) {
    let ok = false;
    for (let t = 0; t < 12 && !ok; t++) {
      const { zone, rep } = attempt({ seed: s * 7919 + 13, biome: b.id, job: ROUTE_JOBS[s % 8], rules: [], line: 1 + (s % 12), mix: s % 8, time: 0 }, t); tries++;
      if (rep.ok) { ok = true; if (rep.narrow) narrow++; open += rep.openShare; wl += rep.walkLen; wls.push(rep.walkLen); haz += zone.hazards.length; foes += zone.foes.length; bld += zone.buildings.filter((q) => q.open).length;
        if (draw && s < 1) for (let y = 0; y < zone.h; y++) { let l = ""; for (let x = 0; x < zone.w; x++) { const i = y * zone.w + x; const hz = zone.hazards.find((q) => Math.floor(q.x) === x && Math.floor(q.y) === y); l += Math.floor(zone.start.x) === x && Math.floor(zone.start.y) === y ? "@" : Math.floor(zone.exit.x) === x && Math.floor(zone.exit.y) === y ? "E" : zone.sites.some((q) => Math.floor(q.x) === x && Math.floor(q.y) === y) ? "J" : hz ? hz.k[0].toUpperCase() : zone.solid[i] === 1 ? "#" : zone.solid[i] === 2 ? "o" : zone.solid[i] === 3 ? "~" : zone.room[i] ? "." : zone.tall[i] ? '"' : " "; } console.log(l); } }
      else why[rep.why] = (why[rep.why] ?? 0) + 1;
    }
    if (!ok) fail++;
  }
  const k = N - fail; wls.sort((a, c) => a - c);
  console.log(b.id.padEnd(11), `fail ${fail}/${N} tries/zone ${(tries / N).toFixed(2)} narrow ${((narrow / k) * 100).toFixed(0)}% open ${(open / k).toFixed(2)} walk ${(wl / k).toFixed(0)}m (${wls[Math.floor(k * 0.05)]?.toFixed(0)}-${wls[Math.floor(k * 0.95)]?.toFixed(0)}) hazards ${(haz / k).toFixed(1)} foes ${(foes / k).toFixed(0)} rooms ${(bld / k).toFixed(1)} ${((Date.now() - t0) / tries).toFixed(0)}ms`, JSON.stringify(why));
}
