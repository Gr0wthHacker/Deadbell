/** vite-node tools/map_audit.ts [maps] [plans]: what the maps hold, by place, by line, by mood and, with "plans", by street plan. */
import { buildZone, walk } from "../src/core/gen/build";
import { isTrigger, target } from "../src/core/gen/hazards";
import type { Zone, ZoneSpec } from "../src/core/gen/zone";
import { LAYOUTS, MOOD_IDS } from "../src/core/levels";
const N = Number(process.argv.find((a) => /^\d+$/.test(a)) ?? 30);
const B = ["oldtown","rows","port","switchyard","pinewood","galleria"] as const, J = ["power","escort","vault","cell","nest","still","gather","hunt","boss","endless"] as const;
for (const b of B) { const t0 = Date.now(), c: Record<string, number> = {}; let n = 0, tries = 0, un = 0, walkIn = 0, blds = 0, wallable = 0, far = 0, minH = 99, cover = 0, area = 0, thin = 0; const near: number[] = []; let withRoom = 0, rooms = 0, sleepers = 0, trig = 0, size = 0, south = 0;
  for (let s = 0; s < N; s++) { const z = buildZone({ seed: 1000 + s * 77, biome: b, job: J[s % 10], rules: [], line: 1 + (s % 12), mix: 0, time: 0 }); n++; tries += z.tries; area += z.w * z.h; for (const h of z.hazards) c[h.k] = (c[h.k] ?? 0) + 1; minH = Math.min(minH, z.hazards.length); c.rail = (c.rail ?? 0) + z.rails.length;
    const f = walk(z.solid, z.w, z.h, Math.floor(z.start.x), Math.floor(z.start.y)); const R = (q: { x: number; y: number }) => { for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) if (f[(Math.floor(q.y) + oy) * z.w + Math.floor(q.x) + ox] < 65535) return true; return false; };
    for (const q of [...z.gathers, ...z.sites, ...z.sides, ...z.caches.filter((c) => !c.sealed), ...z.hazards, z.exit, ...z.edges]) if (!R(q)) un++;
    for (const q of z.buildings) { blds++; if (q.open) walkIn++; }
    // sealed rooms: shut now, in reach once their wall is open, with something close by to open it
    if (z.sealed.length) withRoom++; rooms += z.sealed.length; { const open = z.solid.slice(); for (const r of z.sealed) for (const c of z.hazards[r.wall].cells!) open[c] = 0; const g = walk(open, z.w, z.h, Math.floor(z.start.x), Math.floor(z.start.y)), I = (q: { x: number; y: number }) => Math.floor(q.y) * z.w + Math.floor(q.x); for (const c of z.caches) if (c.sealed && (f[I(c)] < 65535 || g[I(c)] === 65535)) un++; for (const r of z.sealed) { const q = z.hazards[r.wall]; size += (r.w - 2) * (r.h - 2); if (q.r && q.y > r.y + r.h / 2) south++; if (!z.hazards.some((o) => (o.k === "drum" || o.k === "car") && (o.x - q.x) ** 2 + (o.y - q.y) ** 2 < 36)) trig++; sleepers += z.foes.filter((o) => o.x > r.x && o.x < r.x + r.w && o.y > r.y && o.y < r.y + r.h).length; } }
    // share of street more than 12 m from any hazard
    let st = 0, fa = 0; for (let y = 2; y < z.h - 2; y += 3) for (let x = 2; x < z.w - 2; x += 3) if (f[y * z.w + x] < 65535) { st++; if (!z.hazards.some((h) => h.k !== "wall" && (h.x - x) ** 2 + (h.y - y) ** 2 < 144)) fa++; } far += fa / st; near.push(z.hazards.length);
    for (let y = 1; y < z.h - 1; y++) for (let x = 1; x < z.w - 1; x++) { const i = y * z.w + x; if (z.solid[i] === 1 && ((f[i - 1] < 65535 && f[i + 1] < 65535) || (f[i - z.w] < 65535 && f[i + z.w] < 65535))) thin++; } }
  console.log(b.padEnd(11), "haz/zone", (Object.entries(c).filter(([k]) => k !== "rail").reduce((a, [, v]) => a + v, 0) / n).toFixed(1), "min", minH, JSON.stringify(Object.fromEntries(Object.entries(c).map(([k, v]) => [k, +(v / n).toFixed(1)]))), "far street", (far / n * 100).toFixed(0) + "%", "unreach", un, "| sealed maps", (withRoom / n * 100).toFixed(0) + "%", "rooms", (rooms / n).toFixed(2), "floor", (size / Math.max(1, rooms)).toFixed(0), "sleepers", (sleepers / Math.max(1, rooms)).toFixed(1), "south", (south / Math.max(1, rooms) * 100).toFixed(0) + "%", "no trigger", trig, "|", "bld", (blds / n).toFixed(0), "open", (walkIn / n).toFixed(1), "thin wall cells", (thin / n).toFixed(0), "tries", (tries / n).toFixed(1), "ms", ((Date.now() - t0) / n) | 0, "size", (area / n) ** 0.5 | 0); }

// how many things to set off, which, and how close rivals stand
const lost = (z: Zone) => { const f = walk(z.solid, z.w, z.h, Math.floor(z.start.x), Math.floor(z.start.y)); let n = 0; for (const q of [...z.sites, ...z.sides, ...z.hazards, z.exit]) { let ok = false; for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) if (f[(Math.floor(q.y) + oy) * z.w + Math.floor(q.x) + ox] < 65535) ok = true; if (!ok) n++; } return n; };
function row(name: string, specs: ZoneSpec[]) {
  const c: Record<string, number> = {}, near: number[] = []; let sum = 0, min = 99, max = 0, close = 0, un = 0, want = 0, tries = 0; const t0 = performance.now();
  const zones = specs.map(buildZone), ms = (performance.now() - t0) / zones.length;
  for (const z of zones) {
    const use = z.hazards.filter((h) => h.k !== "wall"), trig = use.filter((h) => isTrigger(h.k)); for (const h of z.hazards) c[h.k] = (c[h.k] ?? 0) + 1;
    sum += use.length; min = Math.min(min, use.length); max = Math.max(max, use.length); un += lost(z); want += target(z.spec, z.w * z.h); tries += z.tries;
    let m = 99; for (const a of trig) { let v = 99; for (const b of trig) if (a !== b) v = Math.min(v, Math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2)); near.push(v); m = Math.min(m, v); } if (m < 3) close++;
  }
  near.sort((a, b) => a - b); const n = zones.length;
  console.log(name.padEnd(26), "avg", (sum / n).toFixed(1).padStart(4), "of", (want / n).toFixed(1).padStart(4), "min", String(min).padStart(2), "max", String(max).padStart(2), "| rivals p5", (near[Math.floor(near.length * 0.05)] ?? 0).toFixed(1), "min", (near[0] ?? 0).toFixed(1), "under 3 m", Math.round((close / n) * 100) + "%", "| unreach", un, "tries", (tries / n).toFixed(1), "ms", ms.toFixed(0), "|", Object.entries(c).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${(v / n).toFixed(1)}`).join(", "));
}
const FROM = { oldtown: 1, rows: 1, pinewood: 2, port: 3, switchyard: 4, galleria: 5 }, WORK = J.filter((j) => j !== "gather" && j !== "boss" && j !== "endless");
const make = (k: number, over: Partial<ZoneSpec>): ZoneSpec => { const line = over.line ?? 10, at = B.filter((b) => FROM[b] <= line); return { seed: 20000 + k * 91, biome: at[k % at.length], job: WORK[(k * 3) % WORK.length], rules: [], line, mix: 0, time: 0, stop: k % 3, ...over }; };
const list = (over: Partial<ZoneSpec>, n = N) => Array.from({ length: n }, (_, k) => make(k, over));
console.log("\nBY LINE"); row("line 1 stop 0", list({ line: 1, stop: 0 })); for (const line of [1, 2, 3, 5, 8, 12, 20, 30]) row(`line ${line}`, list({ line }));
console.log("\nBY JOB, LINE 10"); for (const job of ["gather", "boss", "endless"] as const) row(job, list({ job }));
console.log("\nBY MOOD, LINE 10"); for (const mood of MOOD_IDS) row(mood, list({ mood }).map((s) => (mood !== "plain" && s.biome === "pinewood" && mood !== "live" && mood !== "bare" && mood !== "loaded" && mood !== "loose" && mood !== "fuel" ? { ...s, biome: "rows" as const } : s)));
if (process.argv.includes("plans")) { console.log("\nBY PLAN"); for (const l of LAYOUTS) row(`${l.biome} ${l.id}`, list({ biome: l.biome, layout: l.id }, Math.min(N, 20)).map((s, k) => ({ ...s, line: Math.max(l.at, 1 + ((k * 5) % 30)) }))); }
