/** The eight of the later lines: each does its own thing, each can be beaten with what every player has, and crowds that think stay fair and replay the same. */
import { describe, expect, it } from "vitest";
import { Bot, BOTS, HumanBot, HUMANS } from "../src/core/bot";
import { AIM, B, FAR, FLAT_STATS, type Input } from "../src/core/contract";
import { FOE_LINE, FOES, MAX_FOES, MIXES, WEAPON_IDS, type FoeId } from "../src/core/data";
import { FOE_NOTES } from "../src/core/book";
import { buildZone } from "../src/core/gen/build";
import { LATE, L8, MOST } from "../src/core/late";
import { plain } from "../src/core/parts";
import { NO_INPUT, readInputs, Recorder } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { emptyMemory, pickZone } from "../src/core/route";
import { Sim, St, type FoeE } from "../src/core/sim";
import { setup } from "./play_kit";

const spec = { ...pickZone(new Rng(5, "arms"), emptyMemory(), 6, [], { job: "power" }), line: 6, rules: [] as [] }, zone = buildZone(spec);
/** an empty, open street at night with every lamp out */
function street(w: (typeof WEAPON_IDS)[number] = "nailer", foeHp = 20, line = 6) {
  const s = new Sim({ spec: { ...spec, line }, ringer: "mara", weapons: [w], bell: "hand", gadget: null, finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: { ...FLAT_STATS }, foeHp, foeDmg: 1, ranked: true, pool: [], kit: { builds: [plain(w)], bell: null, gadget: null, parts: [], guns: [] } }, structuredClone(zone)), q = s as any;
  q.foes = []; q.events = []; q.haz = []; q.allies = []; q.picks = []; q.hordeDue = 1e9; s.solid.fill(0); s.zone.rails.length = 0; s.zone.lamps.length = 0; s.lampsOn.length = 0; s.x = s.px = 22; s.y = s.py = 22; q.refreshField(true); return s;
}
const put = (s: Sim, k: FoeId, dx: number, dy = 0, st = St.hunt) => { const f = s.addFoe(k, s.x + dx, s.y + dy, st)!; f.face = Math.atan2(-dy, -dx); (s as any).hashFoes(); return f; };
const HOLD: Input = { ...NO_INPUT, b: B.hold }, at = (a: number, d = 0.5): Input => ({ ...NO_INPUT, b: B.fire, aim: ((Math.round((a / 6.283185) * AIM) % AIM) + AIM) % AIM, dist: Math.round(d * FAR) }), go = (dir: number, b = 0): Input => ({ ...NO_INPUT, dir, mag: 2, b: B.hold | b });
function run(s: Sim, secs: number, inp: (i: number) => Input = () => HOLD, till?: (n: Record<string, number>) => boolean) { const n: Record<string, number> = {}; for (let i = 0; i < Math.round(secs * 30); i++) { s.waveB = 0; s.step(inp(i)); for (const e of s.ev) n[e.t] = (n[e.t] ?? 0) + 1; if (s.held) s.draft = null; if (till?.(n)) break; } return n; }
const wall = (s: Sim, dx: number, y0 = -4, y1 = 4, v = 1, thick = 1) => { for (let q = 0; q < thick; q++) for (let y = y0; y <= y1; y++) s.solid[(22 + y) * s.w + 22 + dx + q] = v; (s as any).refreshField(true); };
const far = (s: Sim, f: FoeE) => Math.hypot(f.x - s.x, f.y - s.y);

describe("the eight", () => {
  it("each has a line it starts on, a mix that leans on it and words in the field book, and none comes before its line", () => {
    for (const k of LATE) { expect(MIXES.some((m) => (m.w[k] ?? 0) > 0), k).toBe(true); const n = FOE_NOTES[k]; for (const w of [n.lore, n.weak, n.hint]) { expect(w.length, k).toBeGreaterThan(8); expect(w).not.toContain("\u2014"); } }
    for (let mix = 0; mix < MIXES.length; mix++) for (const line of [1, 4, 7, 12]) for (const f of buildZone({ ...spec, seed: 90 + mix, line, mix, layout: undefined }).foes) expect(FOE_LINE[f.k as FoeId] ?? 0, `${f.k} on ${line}`).toBeLessThanOrEqual(line);
  });
  it("waxer: a bell that turns a Drifter does not turn it, it comes on sight, and a corner loses it", () => {
    const s = street(), w = put(s, "waxer", 8, 5, St.idle), d = put(s, "drifter", 8, 4, St.idle); w.face = d.face = 0; s.noise(s.x + 4, s.y + 10, 24, "bell", 3, 6, 0, { bell: "hand" }); expect(d.st).toBe(St.lure); expect(w.st).toBe(St.idle);
    s.foes.length = 0; const a = put(s, "waxer", 4, 0, St.idle); a.t = 99; a.wa = -99; run(s, 1); expect(a.st).toBe(St.hunt);
    a.x = s.x + 8; wall(s, 3, -20, 19); run(s, 4); expect(a.st).not.toBe(St.hunt); // out of sight, out of mind, however loud you were
    const q = street(), b = put(q, "waxer", 1.2, 0, St.hunt); b.stun = 1; b.face = 0; run(q, 0.6, () => ({ ...HOLD, dir: 0, mag: 1 })); expect(b.dead).toBe(true);
  });
  it("wether: the ones around it run, and when it drops they stand dazed. Its bell rings once, and only once", () => {
    const far0 = (lead: boolean) => { const s = street(), ds = [-1, 0, 1].map((y) => { const f = put(s, "drifter", 12, y); f.sp = 2.4; return f; }); if (lead) put(s, "wether", 12.6, 2); const n = run(s, 1.6); return { d: Math.min(...ds.map((f) => far(s, f))), n, ds, s }; }, a = far0(false), b = far0(true); expect(b.n.led).toBeGreaterThan(0); expect(b.ds.every((f) => f.led)).toBe(true); expect(b.d).toBeLessThan(a.d - 0.8);
    const s = b.s, w = s.foes.find((f) => f.k === "wether")!; s.hurtFoe(w, w.max * 0.3, "shot", 0); expect(w.rung).toBe(true); expect(s.attrs.filter((q) => q.kind === "bell").length).toBe(1); expect(b.ds.some((f) => f.st === St.lure)).toBe(true); s.hurtFoe(w, w.max * 0.1, "shot", 0); expect(s.attrs.filter((q) => q.kind === "bell").length).toBe(1);
    s.hurtFoe(w, 1e7, "shot", 0); expect(b.ds.every((f) => f.stun >= L8.dazed && !f.led)).toBe(true);
  });
  it("tether: warns, throws, has you, and lets go for a dash, a wall, a side step or its own death", () => {
    const hook = (before?: (s: Sim) => void) => { const s = street(), f = put(s, "tether", 5); f.sp = 0; s.maxHp = s.hp = 1e6; before?.(s); let warn = 0, thrown = 0; const n = run(s, 3, () => HOLD, (m) => { if (m.wind && !warn) warn = s.t; if (m.line && !thrown) thrown = s.t; return !!m.lineon; }); return { s, f, n, warn: thrown - warn }; };
    const a = hook(); expect(a.n.lineon).toBe(1); expect(a.warn).toBeGreaterThan(0.7); expect(a.f.pulls).toBe(1); const x = a.s.x; run(a.s, 0.6); expect(a.s.x).toBeGreaterThan(x + 0.6); // dragged its way
    const n = run(a.s, 0.3, (i) => go(32, i ? 0 : B.dash)); expect(n.lineoff).toBe(1); expect(a.s.late.hooked).toBe(0); expect(a.f.stun).toBeGreaterThan(0);
    const b = hook(); b.s.hurtFoe(b.f, 1e8, "shot", 0); run(b.s, 0.1); expect(b.s.late.hooked).toBe(0);
    const w = hook((s) => wall(s, 3)); expect(w.n.lineon).toBeUndefined();
    const c = hook(); wall(c.s, 3); run(c.s, 0.1); expect(c.s.late.hooked).toBe(0);
    const q = street(), t = put(q, "tether", 5); t.sp = 0; let since = 0; const m = run(q, 1.8, () => { since = t.st === St.wind && t.t < 0.3 ? 1 : since; return since ? go(16) : HOLD; }); expect(m.line).toBe(1); expect(m.lineon).toBeUndefined(); // two steps aside
    const cut = hook(); let l = 0; for (let i = 0; i < 40 && cut.s.late.hooked; i++) { cut.s.step(at(0, 0.9)); l++; } expect(cut.s.late.hooked).toBe(0); expect(l).toBeLessThan(40);
  });
  it("kettle: heats while it is shot, bursts when full, cools when left alone or wet, and hurts its own", () => {
    const s = street(), k = put(s, "kettle", 5); s.maxHp = s.hp = 1e6; const d = put(s, "drifter", 5, 1); d.hp = d.max; let hot = 0; const n = run(s, 6, () => { k.x = s.x + 5; k.y = s.y; d.x = k.x; d.y = k.y + 1; k.vx = k.vy = 0; if (s.tick % 6 === 0 && k.act !== 1 && !hot) s.hurtFoe(k, k.max * 0.02, "shot", 0); return HOLD; }, (m) => { hot = Math.max(hot, 0); return !!m.scald; }); expect(n.boil).toBeGreaterThan(3); expect(n.scald).toBe(1); expect(k.heat).toBe(0); expect(k.stun).toBeGreaterThan(1); expect(d.hp).toBeLessThan(d.max); expect(n.telegraph).toBe(1);
    const warm = () => { const q = street(), f = put(q, "kettle", 9); f.heat = 0.8; f.hitT = 9; f.sp = 0; return { q, f }; }, a = warm(); run(a.q, 2); expect(a.f.heat).toBeLessThan(0.3); const b = warm(); b.f.hitT = 0; b.f.soak = 3; run(b.q, 0.6); expect(b.f.heat).toBeLessThan(0.4);
    const c = warm(); c.f.heat = 0.99; c.f.hitT = 0; run(c.q, 0.4); expect(c.f.act).toBe(1); c.q.hurtFoe(c.f, 1e8, "shot", 0); const m = run(c.q, 1.2); expect(m.scald).toBeUndefined();
  });
  it("stilt: steps over a wall and a barricade, always comes down on open ground, and lies there after a shove or a dash", () => {
    for (const [v, thick] of [[1, 1], [1, 3], [2, 1]]) { const s = street(), f = put(s, "stilt", 7); wall(s, 3, -30 + 10, 20, v, thick); let top = 0; const n = run(s, 5, () => { top = Math.max(top, f.up); return HOLD; }, () => f.x < s.x + 2.9 && f.act !== 1); expect(n.over, `${v} ${thick}`).toBeGreaterThan(0); expect(top).toBeGreaterThan(0.8); expect(s.solid[s.cell(f.x, f.y)]).toBe(0); expect(f.x).toBeLessThan(s.x + 3); }
    const s = street(), f = put(s, "stilt", 1.6), was = f.hp; const n = run(s, 0.3, (i) => go(0, i ? 0 : B.dash)); expect(n.trip).toBe(1); expect(f.stun).toBeGreaterThan(1); s.hurtFoe(f, 10, "shot", 0); expect(was - f.hp).toBeCloseTo(20, 5);
    const w = street("whip"), g = put(w, "stilt", 2.4); expect(run(w, 0.4, (i) => (i ? HOLD : at(0))).trip).toBe(1); expect(g.down).toBeGreaterThan(w.t);
  });
  it("moth: the flash of a gun calls it, a fire calls louder, and a dark, quiet player is left alone", () => {
    const s = street("nailer", 1); for (let i = 0; i < 6; i++) put(s, "moth", 9, i - 3); s.lastShot = 9; s.fires.push({ x: s.x + 14, y: s.y, r: 0.2, until: 99, dps: 0, haz: false }); run(s, 4); const m = s.foes.filter((f) => f.k === "moth"); expect(m.length).toBe(6); expect(m.every((f) => f.act === 1)).toBe(true); expect(m.filter((f) => Math.hypot(f.x - s.x - 14, f.y - s.y) < 4).length).toBeGreaterThan(4);
    s.fires.length = 0; const near = m.map((f) => far(s, f)).reduce((a, b) => a + b) / 6; run(s, 2.2, () => { s.lastShot = 0; return HOLD; }); expect(m.map((f) => far(s, f)).reduce((a, b) => a + b) / 6).toBeLessThan(near - 4);
  });
  it("halves: gets up as two after a shot, and stays down after fire, a blast, a takedown, something heavy or ice", () => {
    const end = (how: "shot" | "fire" | "blast" | "take" | "blade", haz = false, ice = false) => { const s = street(), f = put(s, "halves", 6); if (ice) f.frz = 2; s.hurtFoe(f, 1e8, how, 0, haz); return s.foes.filter((q) => !q.dead); };
    const two = end("shot"); expect(two.length).toBe(2); for (const q of two) { expect(q.half).toBe(true); expect(q.max).toBeLessThan(FOES.halves.hp * 20 * 0.6); } expect(end("blade").length).toBe(2); expect(end("fire").length + end("blast").length + end("take").length + end("shot", true).length + end("take", false, true).length).toBe(0);
    const s = street(), f = put(s, "halves", 6); s.hurtFoe(f, 1e8, "shot", 0); for (const q of [...s.foes]) if (!q.dead) s.hurtFoe(q, 1e8, "shot", 0); expect(s.foes.filter((q) => !q.dead).length).toBe(0); // twice is all
  });
  it("snuffer: puts a lamp out with its hand on it, is quick in the dark and slow in light, and fears fire", () => {
    const s = street(); s.zone.lamps.push({ x: s.x + 9, y: s.y, c: 0, on: true, ht: 3 }); s.lampsOn.push(true); const f = put(s, "snuffer", 12); const n = run(s, 5, () => HOLD, (m) => !!m.snuffed); expect(n.reach).toBe(1); expect(n.snuffed).toBe(1); expect(s.lampsOn[0]).toBe(false);
    const pace = (lit: boolean) => { const q = street(); if (lit) { q.zone.lamps.push({ x: q.x + 5, y: q.y + 3, c: 1, on: true, ht: 3 }); q.lampsOn.push(true); } const g = put(q, "snuffer", 8); g.rest = 99; g.sp = 3.4; run(q, 1); return 8 - far(q, g); }; expect(pace(false)).toBeGreaterThan(pace(true) * 1.7);
    const q = street(), g = put(q, "snuffer", 6); q.fires.push({ x: q.x + 3.5, y: q.y, r: 2, until: 99, dps: 0, haz: false }); let near = 9; run(q, 3, () => { near = Math.min(near, Math.hypot(g.x - q.x - 3.5, g.y - q.y)); return HOLD; }); expect(near).toBeGreaterThan(2); void f;
  });
});

describe("crowds that think", () => {
  it("nothing of it before line 4, and more of it with every line", () => { const w = [1, 2, 3, 4, 8, 14, 20, 30].map((l) => street("nailer", 1, l).late.wit); expect(w.slice(0, 3)).toEqual([0, 0, 0]); for (let i = 3; i < w.length; i++) expect(w[i]).toBeGreaterThanOrEqual(w[i - 1]); expect(w[6]).toBe(1); });
  it("some of a queue walk round to the other side", () => {
    const s = street("nailer", 20, 20); for (let y = 0; y < s.h; y++) for (let x = 0; x < s.w; x++) if ((y === 20 || y === 24) && x > 23 && x < 34) s.solid[y * s.w + x] = 1; (s as any).refreshField(true); for (let i = 0; i < 24; i++) { const f = put(s, "drifter", 8 + (i % 8), (i % 3) - 1); void f; } s.maxHp = s.hp = 1e7; let west = 0; run(s, 15, () => { west = Math.max(west, s.foes.filter((f) => f.x < s.x - 0.5).length); return HOLD; }); expect(west).toBeGreaterThan(2);
  });
  it("someone who stays on one spot is found, from two sides, and something heavy comes. Walking on ends it", () => {
    const s = new Sim(setup(3, "power", [], { foeHp: 1 }, 14)); s.maxHp = s.hp = 1e7; let two = 0, siege = 0; for (let i = 0; i < 70 * 30; i++) { s.step(s.held ? { ...NO_INPUT, pick: 5 } : NO_INPUT); for (const e of s.ev) { if (e.t === "twosides") two++; if (e.t === "siege") siege++; } } expect(two).toBeGreaterThan(2); expect(siege).toBeGreaterThan(0); expect(s.late.calls).toBeGreaterThan(2); s.late.loop.x = -99; s.late.loop.y = -99; s.late.loop.t = 0.05; s.step(NO_INPUT); expect(s.late.calls).toBe(0);
  });
  it("counts stay in bounds, nothing goes wrong with a number, nobody ends in a wall, and all of it replays the same", () => {
    for (const [i, line] of [6, 9, 12, 14, 17, 20, 23, 28].entries()) {
      const cfg = setup(60 + i, "power", [], {}, line); cfg.spec.mix = Math.min(MIXES.length - 1, 8 + i); const s = new Sim(cfg), bot = i % 2 ? new HumanBot(HUMANS.good, i) : new Bot(BOTS[2], i), rec = new Recorder();
      while (!s.over && s.t < 90) { const q = { ...bot.input(s) }; rec.add(q); s.step(q); if (s.tick % 15) continue; expect(s.foes.length).toBeLessThanOrEqual(MAX_FOES + 4); const n: Record<string, number> = {}; for (const f of s.foes) { n[f.k] = (n[f.k] ?? 0) + (f.half ? 0.5 : 1); expect(Number.isFinite(f.x + f.y + f.vx + f.vy + f.hp + f.heat + f.up), f.k).toBe(true); if (f.act !== 1 || f.k !== "stilt") expect(s.solid[s.cell(f.x, f.y)], `${f.k} in a wall`).toBe(0); } for (const k in MOST) expect(n[k] ?? 0, k).toBeLessThanOrEqual(MOST[k as FoeId]! + 8); }
      const r = new Sim(cfg); for (const q of readInputs(rec.text())) r.step(q); expect(r.hash()).toBe(s.hash());
    }
  }, 60000);
});
