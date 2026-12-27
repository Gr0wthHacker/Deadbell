/** Every zone must be playable, and no input may break one. */
import { describe, expect, it } from "vitest";
import { BIOMES, JOBS, RULE_IDS, type JobId } from "../src/core/data";
import { datan2, TAU } from "../src/core/dmath";
import { FINDS } from "../src/core/finds";
import { attempt, buildZone, walk } from "../src/core/gen/build";
import { target } from "../src/core/gen/hazards";
import { OPEN, WALL, type Zone } from "../src/core/gen/zone";
import { Rng } from "../src/core/rng";
import { Sim } from "../src/core/sim";
import { setup } from "./play_kit";

const ALL_JOBS = Object.keys(JOBS) as JobId[];
/** Everything wrong with a zone, in words. */
function faults(z: Zone): string[] {
  const out: string[] = [], { w, h } = z, at = (x: number, y: number) => (x < 0 || y < 0 || x >= w || y >= h ? WALL : z.solid[Math.floor(y) * w + Math.floor(x)]);
  const sx = Math.floor(z.start.x), sy = Math.floor(z.start.y), f = walk(z.solid, w, h, sx, sy);
  if (at(sx, sy)) out.push("start in a wall");
  const way = (x: number, y: number, r = 1) => { let b = 65535; for (let oy = -r; oy <= r; oy++) for (let ox = -r; ox <= r; ox++) { const a = Math.floor(x) + ox, c = Math.floor(y) + oy; if (a >= 0 && c >= 0 && a < w && c < h) b = Math.min(b, f[c * w + a]); } return b; };
  if (at(z.exit.x, z.exit.y)) out.push("exit in a wall");
  if (f[Math.floor(z.exit.y) * w + Math.floor(z.exit.x)] < 440 || way(z.exit.x, z.exit.y, 0) === 65535) out.push(`exit ${way(z.exit.x, z.exit.y, 0)} from the start`);
  for (const s of [...z.sites, ...z.sides]) if (way(s.x, s.y) === 65535) out.push(`${s.k} out of reach`);
  for (const c of z.caches) if (!c.sealed && way(c.x, c.y, 0) === 65535) out.push("cache out of reach");
  // sealed rooms: shut until their wall is open, then all of it is in reach, and nothing the job needs is inside
  const opened = z.solid.slice(); for (const r of z.sealed) for (const c of z.hazards[r.wall].cells!) opened[c] = OPEN; const after = walk(opened, w, h, sx, sy), I = (q: { x: number; y: number }) => Math.floor(q.y) * w + Math.floor(q.x), inRoom = (q: { x: number; y: number }) => z.sealed.some((r) => q.x > r.x && q.x < r.x + r.w && q.y > r.y && q.y < r.y + r.h);
  for (const c of z.caches) if (c.sealed && (f[I(c)] !== 65535 || after[I(c)] === 65535 || !inRoom(c))) out.push("sealed cache not behind its wall");
  for (const r of z.sealed) {
    const q = z.hazards[r.wall], at2 = z.caches.filter((c) => c.sealed && c.x > r.x && c.x < r.x + r.w && c.y > r.y && c.y < r.y + r.h); if (q.k !== "wall" || q.cells!.length !== 2 || q.cells!.some((c) => z.solid[c] !== WALL)) out.push("sealed room without its wall");
    if (at2.length !== 2 || !at2.some((c) => c.k === "find")) out.push("sealed room without its loot");
    for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) if (f[y * w + x] < 65535) out.push("a way into a sealed room"); else if (!z.solid[y * w + x] && after[y * w + x] === 65535) out.push("part of a sealed room stays shut");
    if (!z.hazards.some((o) => (o.k === "drum" || o.k === "car") && !inRoom(o) && Math.hypot(o.x - q.x, o.y - q.y) < 6)) out.push("nothing to open a sealed room with");
  }
  for (const q of [z.start, z.exit, ...z.sites, ...z.sides, ...z.edges, ...z.gathers, ...z.caches.filter((c) => !c.sealed), ...z.hazards.filter((o) => o.k !== "wall")]) if (inRoom(q)) out.push("something needed is in a sealed room");
  for (const s of z.sites) for (const q of z.hazards) if ((q.k !== "wall" || z.sealed.some((r) => z.hazards[r.wall] === q)) && Math.hypot(s.x - q.x, s.y - q.y) < 2) out.push(`${q.k} on top of the ${s.k}`);
  for (const q of z.hazards) if (way(q.x, q.y) === 65535) out.push(`${q.k} out of reach`);
  for (const p of z.props) if (p.k === "doorway") {
    const up = Math.abs(p.r) > 0.1; // the wall runs up and down
    for (const o of [-0.5, 0.5]) for (const q of [-1, 0, 1]) { const x = up ? p.x + q : p.x + o, y = up ? p.y + o : p.y + q; if (at(x, y) !== OPEN || way(x, y, 0) === 65535) out.push(`doorway at ${p.x},${p.y} blocked`); }
  }
  for (const q of z.foes) { if (at(q.x, q.y) !== OPEN || (inRoom(q) ? !q.sleep || q.k !== "drifter" : way(q.x, q.y, 0) === 65535)) out.push(`${q.k} not on open floor`); if (z.spec.job !== "boss" && Math.hypot(q.x - z.start.x, q.y - z.start.y) < 12) out.push(`${q.k} too close to the start`); }
  for (const s of z.sites) if (["nest", "marked", "boss"].includes(s.k) && Math.hypot(s.x - z.start.x, s.y - z.start.y) < 12) out.push(`${s.k} too close to the start`);
  for (const e of z.edges) if (way(e.x, e.y, 0) === 65535) out.push("the dead would arrive where nobody can get to them");
  const n = { power: 3, escort: 2, vault: 1, cell: 1, nest: 3, still: 1, gather: 0, hunt: 1, boss: 1, endless: 0, hold: 2, lamps: 5, cart: 1, pit: 2, quiet: 4 }[z.spec.job];
  if (z.sites.length !== n) out.push(`${z.sites.length} sites`); if (z.edges.length < 5 || z.gathers.length < 2) out.push("no room for crowds");
  if (z.hazards.length + z.rails.length < 3 || !z.caches.some((c) => c.k === "find")) out.push("bare");
  // the load of a crane may never close a way or bury something
  for (const c of z.hazards) if (c.k === "crane") { const s2 = z.solid.slice(), cx = Math.floor(c.x), cy = Math.floor(c.y); for (let y = -1; y <= 1; y++) for (let x = -3; x <= 2; x++) s2[(cy + y) * w + cx + x] = WALL; const g = walk(s2, w, h, sx, sy); for (let i = 0; i < g.length; i++) if (f[i] < 65535 && !s2[i] && g[i] === 65535) { out.push("a crane cuts the zone in two"); break; } }
  // live cables always leave a dry way round to every job, cache and the tram
  const skip = new Uint8Array(w * h), R = z.spec.rules.includes("downpour") ? 3.4 : 2.5; for (const c of z.hazards) if (c.k === "cable") for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if ((x + 0.5 - c.x) ** 2 + (y + 0.5 - c.y) ** 2 < R * R) skip[y * w + x] = 1;
  const dry = walk(z.solid, w, h, sx, sy, undefined, skip), near = (x: number, y: number) => { for (let oy = -3; oy <= 3; oy++) for (let ox = -3; ox <= 3; ox++) { const a = Math.floor(x) + ox, c = Math.floor(y) + oy; if (a >= 0 && c >= 0 && a < w && c < h && dry[c * w + a] < 65535) return true; } return false; };
  for (const q of [...z.sites, ...z.caches.filter((c) => !c.sealed), z.exit]) if (!near(q.x, q.y)) out.push("only a live cable leads there");
  return out;
}

/** Lets the test runner answer between long stretches of work. */
const breathe = () => new Promise((r) => setTimeout(r));
describe("things to use in the street", () => {
  it("every map has about as many as its line calls for, with walls to open, and nothing is cut off once all of them are down", () => {
    for (const b of BIOMES) for (let k = 0; k < 12; k++) {
      const z = buildZone({ seed: 5000 + k * 31, biome: b.id, job: ALL_JOBS[k % ALL_JOBS.length], rules: [], line: 1 + k, mix: 0, time: 0 }), use = z.hazards.filter((h) => h.k !== "wall").length, want = target(z.spec, z.w * z.h), name = `${b.id} ${k}`; expect(use, name).toBeGreaterThanOrEqual(want * 0.75); expect(use, name).toBeLessThanOrEqual(want + 1); expect(z.hazards.filter((h) => h.k === "wall").length, name).toBeGreaterThan(0);
      const down = z.solid.slice(); for (const h of z.hazards) if (h.k === "fall") for (const c of h.cells!) down[c] = 2; const f = walk(z.solid, z.w, z.h, Math.floor(z.start.x), Math.floor(z.start.y)), g = walk(down, z.w, z.h, Math.floor(z.start.x), Math.floor(z.start.y)); let cut = 0; for (let i = 0; i < f.length; i++) if (f[i] < 65535 && !down[i] && g[i] === 65535) cut++; expect(cut, name).toBe(0);
    }
  });
});
describe("sealed rooms", () => {
  it.each(BIOMES.map((b) => b.id))("%s: most maps have one, and a blast at its wall lets a player in", async (biome) => {
    await breathe(); let have = 0; const N = 40;
    for (let k = 0; k < N; k++) {
      const z = buildZone({ seed: 9000 + k * 53, biome, job: ALL_JOBS[k % 10], rules: [], line: 1 + (k % 15), mix: 0, time: 0 }); if (z.sealed.length) have++; expect(z.sealed.length).toBeLessThan(3); expect(z.caches.filter((c) => c.sealed).length).toBe(z.sealed.length * 2); if (k > 3 || !z.sealed.length) continue;
      const s = new Sim({ ...setup(1, z.spec.job, [], {}, z.spec.line, biome), spec: z.spec }, z), q = z.hazards[z.sealed[0].wall], c = z.caches.find((o) => o.sealed)!;
      const field = () => walk(s.solid, s.w, s.h, Math.floor(s.x), Math.floor(s.y))[s.cell(c.x, c.y)]; expect(field()).toBe(65535); const drum = s.haz.find((o) => (o.k === "drum" || o.k === "car") && Math.hypot(o.x - q.x, o.y - q.y) < 6)!;
      s.hurtHaz(drum, 999, 0); for (let i = 0; i < 30; i++) s.step({ dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 }); expect(s.haz[z.sealed[0].wall].st, `${biome} ${k}`).toBe(1); expect(field()).toBeLessThan(65535);
    }
    expect(have / N).toBeGreaterThanOrEqual(0.85);
  });
});
describe("zones", () => {
  it.each(BIOMES.map((b) => b.id))("%s: every job and rule gives a playable zone", async (biome) => {
    await breathe();
    let seed = 1, tries = 0, n = 0; const bad: string[] = [];
    for (const job of ALL_JOBS) for (let k = 0; k < 7; k++) {
      const z = buildZone({ seed: Math.imul(seed++, 0x9e3779b1) ^ biome.length, biome, job, rules: k ? [RULE_IDS[(k + seed) % 10], RULE_IDS[(k * 3 + seed) % 10]] : ["runners"], line: 1 + ((k * 7 + seed) % 60), mix: seed % 8, time: 0 });
      tries += z.tries + 1; n++; for (const f of new Set(faults(z))) bad.push(`${job} ${z.spec.seed}: ${f}`);
    }
    expect(bad).toEqual([]); expect(tries / n).toBeLessThan(2);
  });
  it("the same seed gives the same zone, another seed another one", () => {
    for (const b of BIOMES) { const spec = { seed: 77, biome: b.id, job: "power" as const, rules: [], line: 3, mix: 1, time: 0 }, a = buildZone(spec), c = buildZone({ ...spec, seed: 78 }); expect(buildZone(spec)).toEqual(a); expect([...c.solid].join("")).not.toBe([...a.solid].join("")); expect(attempt(spec, a.tries).zone.solid).toEqual(a.solid); }
  });
});

describe("on foot", () => {
  it.each(BIOMES.map((b) => b.id))("%s: a player can walk to every job, cache and the tram", async (biome) => {
    await breathe();
    for (let k = 0; k < 5; k++) {
      const s = new Sim(setup(70000 + k, ALL_JOBS[(k * 3) % 10], [], {}, 5, biome));
      for (const g of [...s.sites.map((q) => ({ x: q.x, y: q.y, r: 1.9 })), ...s.caches.filter((q) => !(q as { sealed?: boolean }).sealed).map((q) => ({ x: q.x, y: q.y, r: 1.2 })), { ...s.zone.exit, r: 1.5 }]) {
        const o = s.landing(g.x, g.y), f = walk(s.solid, s.w, s.h, Math.floor(o.x), Math.floor(o.y)); let there = false;
        for (let i = 0; i < 2100 && !there && !s.over; i++) {
          s.foes = []; s.hp = s.maxHp; const cx = Math.floor(s.x), cy = Math.floor(s.y); let bv = f[cy * s.w + cx], bx = cx, by = cy;
          for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) if (!s.sol(cx + x, cy + y) && !(x && y && (s.sol(cx + x, cy) || s.sol(cx, cy + y)))) { const v = f[(cy + y) * s.w + cx + x]; if (v < bv) { bv = v; bx = cx + x; by = cy + y; } }
          s.step({ dir: Math.round((datan2(by + 0.5 - s.y, bx + 0.5 - s.x) / TAU) * 64) & 63, mag: 2, b: 32, aim: 0, dist: 0, pick: s.held ? 5 : 0 }); there = (g.x - s.x) ** 2 + (g.y - s.y) ** 2 < g.r * g.r;
        }
        expect(there || !!s.over, `${s.job} ${k} ${g.x},${g.y}`).toBe(true);
      }
    }
  });
});

describe("garbage input", () => {
  it.each([0, 1, 2, 3, 4, 5])("never breaks a zone (%i)", async (part) => {
    await breathe();
    for (let k = part; k < 300; k += 6) {
      const g = new Rng(k, "fuzz"), job = ALL_JOBS[k % 10], rich = k % 3 === 0;
      const cfg = setup(5000 + k, job, [RULE_IDS[(k / 6 | 0) % 10]], rich ? { finds: FINDS.map((f) => f.id), level: 6, foeHp: 0.5 } : { foeDmg: 0.4 }, 1 + (k % 40)), s = new Sim(cfg), tag = `${job} ${k} ${cfg.spec.biome}`;
      let dir = 0, mag: 0 | 1 | 2 = 2, calm = g.chance(0.5);
      for (let i = 0; i < 220 && !s.over; i++) {
        if (g.chance(calm ? 0.05 : 0.4)) { dir = g.int(0, 63); mag = g.int(0, 2) as 0 | 1 | 2; }
        if (i % 60 === 0 && s.hp < s.maxHp) s.hp = s.maxHp; // keep going long enough to be a test
        if (i === 60 && g.chance(0.5)) { const q = g.pick(s.zone.gathers); s.x = s.px = q.x; s.y = s.py = q.y; if (s.solid[s.cell(q.x, q.y)]) { const o = s.landing(q.x, q.y); s.x = s.px = o.x; s.y = s.py = o.y; } } // drop in among a crowd
        s.step({ dir, mag, b: g.int(0, 63) | (g.int(0, 2) ? 0 : 128), aim: g.int(0, 255), dist: g.int(0, 63), pick: g.int(0, 7) });
        if (!(s.x >= 0 && s.y >= 0 && s.x < s.w && s.y < s.h)) throw new Error(`${tag}: player at ${s.x},${s.y}`);
        if (s.solid[s.cell(s.x, s.y)]) throw new Error(`${tag}: player inside a wall, step ${i}`);
        if (!Number.isFinite(s.hp) || !Number.isFinite(s.stir) || !Number.isFinite(s.xp)) throw new Error(`${tag}: ${s.hp} ${s.stir} ${s.xp}`);
        if (i % 15 === 0) {
          for (const list of [s.foes, s.allies, s.picks, s.shots, s.bells, s.sites, s.thrown] as { x: number; y: number }[][]) for (const q of list) if (!Number.isFinite(q.x + q.y)) throw new Error(`${tag}: not a number`);
          for (const f of s.foes) if (f.k !== "nest" && s.solid[s.cell(f.x, f.y)]) throw new Error(`${tag}: ${f.k} inside a wall, step ${i}`);
          for (const a of s.allies) if (s.solid[s.cell(a.x, a.y)]) throw new Error(`${tag}: ${a.k} inside a wall`);
        }
      }
      const r = s.result(); expect(Object.values(r.parts).every(Number.isFinite) && Number.isFinite(r.score), tag).toBe(true);
    }
  });
});
