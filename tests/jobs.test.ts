/** The five later jobs: each can be finished, each has its own danger, and each replays exactly. */
import { describe, expect, it } from "vitest";
import { HumanBot, HUMANS } from "../src/core/bot";
import { NO_INPUT, Recorder, replayZone } from "../src/core/replay";
import { BIOMES, JOBS, ROUTE_JOBS, type JobId } from "../src/core/data";
import { buildZone } from "../src/core/gen/build";
import { jobPoint, jobText, PIT, RING } from "../src/core/jobs";
import { LAYOUTS } from "../src/core/levels";
import { emptyMemory, pickZone } from "../src/core/route";
import { Rng } from "../src/core/rng";
import { Sim } from "../src/core/sim";
import { drawJob } from "../src/render/jobview";
import { target } from "../src/play/guide";
import { playLive, setup } from "./play_kit";

const FIVE: [JobId, number][] = [["hold", 2], ["lamps", 3], ["cart", 4], ["pit", 8], ["quiet", 6]], D = (a: { x: number; y: number }, b: { x: number; y: number }) => Math.hypot(a.x - b.x, a.y - b.y);
const calm = (job: JobId, seed = 400) => { const s = new Sim(setup(seed, job, [], {}, 8)); s.events = []; s.street.list = []; return s; };
const put = (s: Sim, p: { x: number; y: number }) => { const o = s.landing(p.x, p.y); s.x = s.px = o.x; s.y = s.py = o.y; };
/** steps with nobody about, unless someone is kept */
const run = (s: Sim, secs: number, each: () => void = () => {}, keep = new Set<number>()) => { const seen: string[] = []; for (let i = 0; i < secs * 30 && !s.jobDone; i++) { s.foes = s.foes.filter((f) => keep.has(f.id)); s.hp = s.maxHp; each(); s.step({ ...NO_INPUT, b: 32, pick: s.held ? 5 : 0 }); for (const e of s.ev) seen.push(e.t); } return seen; };
const site = (s: Sim, k: string) => s.sites.filter((q) => q.k === k);
/** a crowd of n around a point, asleep to the rest of the world */
const crowd = (s: Sim, p: { x: number; y: number }, n: number, r = 1.2) => new Set(Array.from({ length: n }, (_, i) => { const f = s.addFoe("drifter", p.x + Math.cos(i * 2.4) * r * Math.sqrt((i + 0.5) / n), p.y + Math.sin(i * 2.4) * r * Math.sqrt((i + 0.5) / n), 0)!; f.hp = f.max = 1e6; return f.id; }));

describe("where they turn up", () => {
  it("each from its own line on, and all are part of the route", () => {
    for (const [j] of FIVE) { expect(ROUTE_JOBS).toContain(j); expect(JOBS[j].name.length).toBeLessThan(20); expect(JOBS[j].brief).not.toMatch(/\u2014/); }
    for (const l of [1, 2, 3, 4, 5, 6, 7, 8]) { const got = new Set<JobId>(); for (let i = 0; i < 500; i++) got.add(pickZone(new Rng(i * 7 + l, "t"), emptyMemory(), l, []).job); for (const [j, at] of FIVE) expect(got.has(j), `${j} on line ${l}`).toBe(l >= at); }
  });
  it("on every street plan there is room for all five, within reach", () => {
    for (const [n, L] of LAYOUTS.entries()) for (const [k, [job, at]] of FIVE.entries()) {
      if ((n + k) % 2) continue; const z = buildZone({ seed: 8800 + n * 17 + k, biome: L.biome, layout: L.id, job, rules: [], line: Math.max(at, L.at), mix: 0, time: 0 }), of = (q: string) => z.sites.filter((s) => s.k === q), name = `${job} ${L.id}`;
      if (job === "hold") { expect(of("ring").length, name).toBe(2); expect(D(of("ring")[0], of("ring")[1]), name).toBeGreaterThanOrEqual(18); }
      if (job === "lamps") { expect(of("lamp").length, name).toBe(5); for (const l of of("lamp")) expect(z.lamps.some((q) => !q.on && D(q, l) < 0.1), name).toBe(true); }
      if (job === "cart") expect(of("cart").length, name).toBe(1);
      if (job === "pit") { const [p] = of("pit"), [l] = of("lever"); expect(D(p, l), name).toBeGreaterThanOrEqual(7); expect(D(p, l), name).toBeLessThanOrEqual(11); for (const h of z.hazards) if (h.k !== "wall") expect(D(h, p), `${name} ${h.k}`).toBeGreaterThan(2.9); }
      if (job === "quiet") { expect(of("keep").length, name).toBe(4); let beds = 0; for (const q of of("keep")) beds += Math.min(5, z.foes.filter((f) => f.sleep && D(f, q) < 6.5).length); expect(beds, name).toBeGreaterThanOrEqual(8); }
    }
  });
});
describe("hold the platform", () => {
  it("runs only with someone in the ring and few of the dead, moves once and ends with the horn", () => {
    const s = calm("hold"), [a, b] = site(s, "ring"), h = s.jb.hold!; run(s, 1); expect(h.kept).toBe(0); expect(jobPoint(s)).toBe(a);
    put(s, a); run(s, 3); expect(h.kept).toBeGreaterThan(2.5); expect(jobText(s)!.t).toMatch(/^Hold on \d+ s$/);
    const was = h.kept, ids = crowd(s, a, 10, 3); expect(run(s, 1, undefined, ids)).toContain("holdoff"); expect(h.kept - was).toBeLessThan(0.1); expect(jobText(s)!.t).toBe("Too many in the ring");
    put(s, a); expect(run(s, 26)).toContain("holdmove"); expect(a.done).toBe(true); expect(jobPoint(s)).toBe(b); expect(D(s, b)).toBeGreaterThan(RING); const t = h.kept; run(s, 2); expect(h.kept).toBe(t);
    put(s, b); expect(run(s, 40)).toContain("holdhorn"); expect(s.jobDone).toBe(true); expect(s.exitOpen).toBe(true); expect(s.jobFail).toBe(false); expect(jobText(s)).toBe(null);
  });
  it("sends them from more than one side", () => { const s = calm("hold", 401), a = site(s, "ring")[0], from: number[] = []; for (let i = 0; i < 30 * 26; i++) { put(s, a); s.foes = []; s.hp = s.maxHp; s.step({ ...NO_INPUT, b: 32, pick: s.held ? 5 : 0 }); for (const e of s.ev) if (e.t === "wave") from.push(Math.atan2(e.y! - a.y, e.x! - a.x)); } expect(from.length).toBeGreaterThan(2); expect(new Set(from.map((v) => Math.round(v))).size).toBeGreaterThan(1); });
});
describe("light the way", () => {
  it("five lamps in any order finish it, and each one shines", () => {
    const s = calm("lamps"), ls = site(s, "lamp"); for (const [n, q] of [...ls].reverse().entries()) { put(s, q); const seen = run(s, 4, () => { s.waveB = 0; }); if (n < 4) { expect(seen).toContain("lampon"); expect(q.done).toBe(true); expect(s.lampsOn[s.zone.lamps.findIndex((l) => D(l, q) < 0.1)]).toBe(true); } } expect(s.jobDone).toBe(true);
  });
  it("a lit one holds them off", () => { const s = calm("lamps", 402), q = site(s, "lamp")[0]; put(s, q); const f = s.addFoe("drifter", s.x + 3, s.y, 3)!; f.hp = f.max = 1e6; let near = 99; run(s, 6, () => { if (q.done && s.t < s.jb.lamps!.shy[0] && s.t > s.jb.lamps!.shy[0] - 4) near = Math.min(near, D(f, s)); }, new Set([f.id])); expect(q.done).toBe(true); expect(near).toBeGreaterThan(2); });
  it("a crowd against one puts it out, but only once", () => {
    const s = calm("lamps", 403), q = site(s, "lamp")[0], l = s.jb.lamps!; put(s, q); run(s, 2.5); expect(q.done).toBe(true); put(s, s.zone.start); run(s, 9); const ids = crowd(s, s.landing(q.x + 0.6, q.y), 9, 1), seen = run(s, 9, () => { for (const f of s.foes) { f.stun = 9; f.x = f.px; f.y = f.py; } }, ids); expect(seen).toContain("lampweak"); expect(seen).toContain("lampout"); expect(q.done).toBe(false); expect(l.once[0]).toBe(true);
    put(s, q); run(s, 3); expect(q.done).toBe(true); put(s, s.zone.start); expect(run(s, 12, undefined, crowd(s, q, 9, 1))).not.toContain("lampout");
  });
});
describe("push the cart", () => {
  it("rolls to the tram with someone beside it, and stops once for a repair", () => {
    for (const seed of [404, 405, 406]) { const s = calm("cart", seed), q = site(s, "cart")[0], c = s.jb.cart!, from = { x: q.x, y: q.y }; put(s, s.zone.start); run(s, 2); expect(D(q, from)).toBe(0); let last = { x: q.x, y: q.y }, jump = 0; const seen = run(s, 150, () => { put(s, q); jump = Math.max(jump, D(q, last)); last = { x: q.x, y: q.y }; expect(s.solid[s.cell(q.x, q.y)]).toBe(0); }); for (const e of ["cartgo", "squeak", "cartbroke", "cartfixed", "carthome"]) expect(seen, `${seed}`).toContain(e); expect(s.jobDone).toBe(true); expect(D(q, s.zone.exit)).toBeLessThan(2.6); expect(jump).toBeLessThan(0.2); expect(c.fix).toBe(2); }
  });
  it("four of them on it push it back a little", () => { const s = calm("cart", 404), q = site(s, "cart")[0], c = s.jb.cart!; run(s, 6, () => put(s, q)); const was = c.gone, ids = crowd(s, q, 6, 0.7); const seen = run(s, 3, () => { for (const f of s.foes) { f.x = f.px; f.y = f.py; } }, ids); expect(seen).toContain("cartjam"); expect(c.gone).toBeLessThan(was); expect(c.gone).toBeGreaterThan(was - 3.2); });
  it("finds another way when the street is blocked", () => { const s = calm("cart", 405), q = site(s, "cart")[0], c = s.jb.cart!; run(s, 2, () => put(s, q)); const p = c.path[Math.min(c.path.length - 3, c.at.findIndex((m) => m > c.gone + 4))], i = s.cell(p.x, p.y); s.solid[i] = 2; run(s, 150, () => { put(s, q); expect(s.cell(q.x, q.y)).not.toBe(i); }); expect(s.jobDone).toBe(true); });
});
describe("feed the pit", () => {
  it("drops everyone on it, counts them as the street's work, and shuts again", () => {
    const s = calm("pit"), q = site(s, "pit")[0], l = site(s, "lever")[0], p = s.jb.pit!; put(s, l); run(s, 2); expect(p.n).toBe(0); const ids = crowd(s, q, 24, 2.6), seen = run(s, 3, undefined, ids); expect(seen).toContain("pitopen"); expect(seen).toContain("pitdrop"); expect(seen).toContain("peal"); expect(p.n).toBeGreaterThan(20); expect(s.hazardKills).toBe(s.kills); expect(p.shut).toBeGreaterThan(5);
    const n = p.n; crowd(s, q, 5); run(s, 2, undefined, new Set(s.foes.map((f) => f.id))); expect(p.n).toBe(n); expect(run(s, 9)).toContain("pitready"); for (let k = 0; k < 6 && !s.jobDone; k++) run(s, 12, () => { if (!p.shut && !p.open && s.foes.length < 4) for (const i of crowd(s, q, 20, 2.6)) ids.add(i); }, ids); expect(s.jobDone).toBe(true);
  });
  it("never swallows the player, and big ones only get hurt", () => { const s = calm("pit", 407), q = site(s, "pit")[0], p = s.jb.pit!; const b = s.addFoe("sexton", q.x + 1, q.y, 1)!, hp = b.hp; put(s, q); s.hp = s.maxHp; p.open = 1; s.step({ ...NO_INPUT, b: 32 }); expect(D(s, q)).toBeGreaterThan(PIT - 0.4); expect(s.hp).toBeLessThan(s.maxHp); expect(s.hp).toBeGreaterThan(s.maxHp * 0.85); expect(b.dead).toBe(false); expect(b.hp).toBeLessThan(hp); expect(s.over).toBe(""); });
});
describe("not a sound", () => {
  it("each keepsake is taken standing or creeping, and silence pays", () => {
    const pay = [true, false].map((silent) => { const s = calm("quiet", 408), qs = site(s, "keep"); for (const q of qs) { put(s, q); const f = silent ? null : s.addFoe("drifter", s.x + 6, s.y, 3)!; run(s, 2, () => { if (f) { f.x = q.x + 6; f.y = q.y; f.stun = 9; f.st = 3; } }, new Set(f ? [f.id] : [])); expect(q.done).toBe(true); } expect(s.jobDone).toBe(true); expect(s.jb.quiet!.silent).toBe(silent ? 4 : 0); return s.sc.job; }); expect(pay[0]).toBeGreaterThan(pay[1] + 800);
    const s = calm("quiet", 409), q = site(s, "keep")[0]; for (let i = 0; i < 60; i++) { put(s, q); s.foes = []; s.step({ ...NO_INPUT, mag: 2, b: 32 }); } expect(q.done).toBe(false);
  });
  it("the floor creaks: a step wakes the room, standing still does not", () => { for (const mag of [0, 1] as const) { const s = calm("quiet", 411), q = site(s, "keep")[0]; put(s, q); const f = s.addFoe("drifter", s.x + 2.2, s.y, 0)!; let creak = false, woke = false; for (let i = 0; i < 40 && !q.done; i++) { s.foes = [f]; s.step({ ...NO_INPUT, mag: creak ? mag : 0, b: 32 }); for (const e of s.ev) { if (e.t === "creak") creak = true; if (e.t === "woke") woke = true; } } expect(creak).toBe(true); expect(woke).toBe(mag === 1); } });
});
describe("all five", () => {
  it("records play back to the same result, whoever plays", () => {
    for (const [k, [job, at]] of FIVE.entries()) {
      const cfg = setup(420 + k, job, k % 2 ? ["downpour"] : [], {}, at + 1), live = playLive(cfg, k, 90); expect(replayZone(cfg, live.inputs), job).toEqual(live.result);
      const c2 = setup(440 + k, job, [], {}, at), s = new Sim(c2), b = new HumanBot(HUMANS.average, k), rec = new Recorder(); while (!s.over) { const i = { ...b.input(s) }; if (s.t > 60) i.b |= 64; rec.add(i); s.step(i); } expect(replayZone(c2, rec.text()), job).toEqual(s.result());
    }
  });
  it("someone who has read the job gets it done", () => {
    for (const [k, [job, at]] of FIVE.entries()) { let won = 0; for (let i = 0; i < 3; i++) { const s = new Sim(setup(460 + k * 9 + i, job, [], { foeDmg: 0.35 }, Math.min(5, at))), b = new HumanBot(HUMANS.good, i + 1); while (!s.over && s.t < 480) s.step(b.input(s)); if (s.jobDone) won++; } expect(won, job).toBeGreaterThanOrEqual(2); }
  });
  it("the arrow, the line of text and the drawing hold up at every moment", () => {
    for (const [k, [job]] of FIVE.entries()) { const s = new Sim(setup(480 + k, job, [], { foeDmg: 0.1 }, 8)), b = new HumanBot(HUMANS.good, 2); let n = 0; const add = (...a: any[]) => { n++; for (const v of a) if (typeof v === "number") expect(Number.isFinite(v)).toBe(true); }, fx = { ring: add, burst: add };
      while (!s.over && s.t < 100) { s.step(b.input(s)); if (s.tick % 20 || s.over) continue; drawJob({ d: () => ({ add }), G: { add }, fx, T: s.t, low: k % 2 === 0 }, s); const t = jobText(s); if (s.exitOpen) { expect(t).toBe(null); continue; } expect(t!.t.length).toBeLessThan(40); expect(t!.t).not.toMatch(/NaN|undefined|\u2014/); if (t!.p !== undefined) { expect(t!.p).toBeGreaterThanOrEqual(0); expect(t!.p).toBeLessThanOrEqual(1); } expect(target(s)).toBeTruthy(); } expect(n).toBeGreaterThan(50); }
  });
});
void BIOMES;
