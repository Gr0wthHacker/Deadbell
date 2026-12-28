/** The twelve later guns: each one does its own thing, every weld of them holds together, and all of it replays the same. */
import { describe, expect, it } from "vitest";
import { ARM } from "../src/core/arms";
import { Bot, BOTS } from "../src/core/bot";
import { goodFor, might, powers } from "../src/core/compare";
import { AIM, B, FAR, FLAT_STATS, type Input } from "../src/core/contract";
import { WEAPON_IDS, type WeaponId } from "../src/core/data";
import { buildZone } from "../src/core/gen/build";
import { GUN_AT } from "../src/core/loot";
import { newSave, weaponPool } from "../src/core/meta";
import { gunOf, HYBRIDS, isArm, merge, nameOf, PART_IDS, pairId, plain, RECIPES, type Build, type PartId } from "../src/core/parts";
import { PAIRS } from "../src/core/pairs";
import { NO_INPUT, readInputs, Recorder } from "../src/core/replay";
import { Rng } from "../src/core/rng";
import { emptyMemory, pickZone } from "../src/core/route";
import { Sim, St, type FoeE } from "../src/core/sim";
import { setup } from "./play_kit";

const LATE = WEAPON_IDS.filter((w) => isArm(gunOf(plain(w)))), spec = { ...pickZone(new Rng(5, "arms"), emptyMemory(), 6, [], { job: "power" }), line: 6, rules: [] as [] }, zone = buildZone(spec);
/** an empty street with room to every side */
function street(b: Build | WeaponId, more: Build[] = [], foeHp = 50) {
  const g = typeof b === "string" ? plain(b) : b, s = new Sim({ spec, ringer: "mara", weapons: [g.a], bell: "hand", gadget: null, finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: { ...FLAT_STATS }, foeHp, foeDmg: 1, ranked: true, pool: [], kit: { builds: [g, ...more], bell: null, gadget: null, parts: [], guns: [] } }, structuredClone(zone)), q = s as any;
  q.foes = []; q.events = []; q.haz = []; q.allies = []; q.picks = []; q.hordeDue = 1e9; s.solid.fill(0); s.zone.rails.length = 0; s.x = s.px = 22; s.y = s.py = 22; (s as any).refreshField(true); return s;
}
const foe = (s: Sim, dx: number, dy = 0, k: FoeE["k"] = "drifter", still = true) => { const f = s.addFoe(k, s.x + dx, s.y + dy, still ? St.stun : St.hunt)!; if (still) f.stun = 99; f.x = s.x + dx; f.y = s.y + dy; (s as any).hashFoes(); return f; };
const fire = (a = 0, share = 0.5): Input => ({ ...NO_INPUT, b: B.fire, aim: ((Math.round((a / 6.283185) * AIM) % AIM) + AIM) % AIM, dist: Math.round(share * FAR) }), HOLD: Input = { ...NO_INPUT, b: B.hold };
/** steps on with nobody new coming. Gives what was heard */
function run(s: Sim, secs: number, inp: (i: number) => Input = () => HOLD): Record<string, number> { const n: Record<string, number> = {}; for (let i = 0; i < Math.round(secs * 30); i++) { (s as any).waveB = 0; s.step(inp(i)); for (const e of s.ev) n[e.t] = (n[e.t] ?? 0) + 1; if (s.held) s.draft = null; } return n; }
const drum = (s: Sim, dx: number, dy = 0, k = "drum") => { const h = { i: s.haz.length, k, x: s.x + dx, y: s.y + dy, r: 0, hp: k === "car" ? 70 : 18, st: 0, t: 0, charge: 40, v: 0, uses: 1, vx: 0, vy: 0, cells: [] } as any; s.haz.push(h); return h; };
const once = (i: number) => (i === 0 ? fire() : HOLD);

describe("each of the twelve", () => {
  it("chain whip: one sweep takes the whole front row and drags it sideways, and taps a drum", () => {
    const s = street("whip"), row = [-1.4, -0.7, 0, 0.7, 1.4].map((y) => foe(s, 2, y)), back = foe(s, -2), n = run(s, 0.3, once); expect(n.sweep).toBe(1); for (const f of row) expect(f.hp).toBeLessThan(f.max); expect(back.hp).toBe(back.max); expect(row.some((f, i) => Math.abs(f.y - s.y - [-1.4, -0.7, 0, 0.7, 1.4][i]) > 0.3)).toBe(true);
    const q = street("whip"), h = drum(q, 2); run(q, 0.2, once); expect(h.hp).toBe(12); expect(h.st).toBe(0);
  });
  it("tram door: stops most of a blow from the front, none from behind, and slams them into a wall or a cable", () => {
    const hit = (dx: number, w: WeaponId) => { const s = street(w), f = foe(s, dx); s.face = 0; s.iT = 0; const was = s.hp; s.damage(20, f, "drifter"); return was - s.hp; }; expect(hit(1, "tramdoor")).toBeLessThan(hit(1, "nailer") * 0.3); expect(hit(-1, "tramdoor")).toBeCloseTo(hit(-1, "nailer"), 5);
    const shove = (wall: boolean) => { const s = street("tramdoor"), f = foe(s, 1.4); if (wall) for (let y = 19; y < 26; y++) s.solid[y * s.w + 26] = 1; const n = run(s, 0.8, once); return { lost: f.max - f.hp, far: f.x - s.x, n }; }, open = shove(false), wall = shove(true); expect(open.far).toBeGreaterThan(3.5); expect(wall.n.slamwall).toBe(1); expect(wall.lost).toBeGreaterThan(open.lost * 1.8);
    const s = street("tramdoor"), h = drum(s, 3.6); foe(s, 1.4); run(s, 1, once); expect(h.st).toBeGreaterThan(0);
  });
  it("icebox: they set solid, stay so under the cold, and shatter when anything else hits", () => {
    const s = street("icebox"), f = foe(s, 3), n = run(s, 2, () => fire()); expect(n.frost).toBeGreaterThan(0); expect(f.frz).toBeGreaterThan(0); expect(n.shatter ?? 0).toBe(0); const beside = foe(s, 3, 1), was = f.hp, w2 = beside.hp; (s as any).hashFoes(); s.ev.length = 0; s.hurtFoe(f, 5, "shot", 0); expect(s.ev.some((e) => e.t === "shatter")).toBe(true); expect(was - f.hp).toBeGreaterThan(40); expect(beside.hp).toBeLessThan(w2); expect(f.frz).toBe(0);
  });
  it("wire gun: strings from wall to wall, or between pegs, and holds whoever runs into it", () => {
    const s = street("wiregun"); for (let x = 20; x < 32; x++) { s.solid[19 * s.w + x] = 1; s.solid[25 * s.w + x] = 1; } run(s, 0.1, (i) => (i ? HOLD : fire(0, 0.4))); expect(s.wires.length).toBe(1); const w = s.wires[0]; expect(w.peg).toEqual([false, false]); expect(Math.abs(w.y - w.y2)).toBeGreaterThan(4.4);
    const f = foe(s, 7, 0, "drifter", false), n = run(s, 3); expect(n.wirehit).toBeGreaterThan(0); expect(f.hp).toBeLessThan(f.max); expect(f.x - s.x).toBeGreaterThan(1.4);
    const q = street("wiregun"); for (let k = 0; k < 6; k++) run(q, 1.3, (i) => (i ? HOLD : fire(k, 0.4))); expect(q.wires.length).toBe(ARM.wires); expect(q.wires[0].peg).toEqual([true, true]); run(q, ARM.wireLife + 0.2); expect(q.wires.length).toBe(0);
  });
  it("treadle: sews on its own while the other gun works, two at most, and can be knocked over", () => {
    const s = street("treadle", [plain("nailer")]); for (let k = 0; k < 4; k++) run(s, 1.3, (i) => (i ? HOLD : fire(k, 0.2))); expect(s.sentries.length).toBe(ARM.sentries); s.step({ ...HOLD, b: B.hold | B.swap }); const f = foe(s, 4), was = f.hp, n = run(s, 2); expect(n.stitch).toBeGreaterThan(10); expect(f.hp).toBeLessThan(was - 40);
    for (let i = 0; i < 8; i++) { const c = s.sentries[0], o = foe(s, c.x - s.x + 0.3 * (i % 3), c.y - s.y + 0.3 * (i >> 2)); o.st = St.hunt; o.sp = 0; } let over = 0; for (let i = 0; i < 300; i++) { for (const q of s.foes) q.st = St.hunt; s.step(HOLD); s.hp = s.maxHp; over += s.ev.filter((e) => e.t === "sentryend" && e.n === 1).length; } expect(over).toBeGreaterThan(0);
  });
  it("harpoon: reels a small one in through whoever stands between, and only staggers a big one", () => {
    const s = street("harpoon"), f = foe(s, 9), n = run(s, 1.2, once); expect(n.hook).toBe(1); expect(n.reel).toBeGreaterThan(1); expect(f.x - s.x).toBeLessThan(2.2); expect(f.x - s.x).toBeGreaterThan(0.4);
    const q = street("harpoon"), b = foe(q, 6, 0, "slab"); run(q, 1, once); expect(b.x - q.x).toBeGreaterThan(5); expect(b.hp).toBeLessThan(b.max - 40);
    const t = street("harpoon"); foe(t, 9); const side = foe(t, 5, 0.75); side.x = t.x + 5; const h = drum(t, 4, -0.7); run(t, 1.2, once); expect(side.hp).toBeLessThan(side.max); expect(h.hp).toBeLessThan(18);
  });
  it("fire hose: washes them back, wets the ground, puts fires out and carries a cable's current", () => {
    const s = street("hose"), f = foe(s, 3, 0, "drifter", false); s.fire(s.x + 5, s.y, 1.5, 9, 10); const n = run(s, 2.2, () => fire()); expect(f.x - s.x).toBeGreaterThan(4.5); expect(n.wet).toBeGreaterThan(0); expect(f.soak).toBeGreaterThan(0); expect(s.wets.length).toBeLessThanOrEqual(ARM.wets); expect(s.fires.length).toBe(0); expect(s.wet(s.wets[0].x, s.wets[0].y)).toBe(true);
    const q = street("hose"), far = foe(q, 6); drum(q, 9.4, 0, "cable"); const was = far.hp; run(q, 1, () => fire()); const wet = was - far.hp; run(q, 1.5); expect(was - far.hp).toBeGreaterThan(wet + 15); expect(q.hp).toBe(q.maxHp);
  });
  it("gramophone: grows while it plays, shakes them, keeps its tune through a short pause and starts over after a long one", () => {
    const s = street("gramophone"), f = foe(s, 3); const seen: number[] = [], lost: number[] = []; let was = f.hp; for (let i = 0; i < 110; i++) { s.step(fire()); for (const e of s.ev) if (e.t === "tune") { seen.push(e.n!); lost.push(was - f.hp); was = f.hp; } } expect(seen[0]).toBe(0); expect(Math.max(...seen)).toBe(1); expect(lost.at(-1)!).toBeGreaterThan(lost[1] * 3); run(s, 1); s.step(fire()); expect(s.arm.tune).toBe(1); run(s, 1.6); s.step(fire()); expect(s.arm.tune).toBe(0);
  });
  it("kegler: goes through a row, turns back from a wall, and sets off what it rolls into", () => {
    const s = street("kegler"), row = [2, 3.5, 5, 6.5].map((d) => foe(s, d)); for (let y = 18; y < 27; y++) s.solid[y * s.w + 32] = 1; const n = run(s, 2, once); for (const f of row) expect(f.hp).toBeLessThan(f.max); expect(n.bounce).toBeGreaterThan(0); const q = street("kegler"), h = drum(q, 6); run(q, 1, once); expect(h.st).toBeGreaterThan(0);
  });
  it("tar pot: slows them, leaves you alone, and burns when fire touches it", () => {
    const s = street("tarpot"); run(s, 0.6, (i) => (i ? HOLD : fire(0, 0.02))); expect(s.tars.length).toBe(1); s.x = s.tars[0].x; s.y = s.tars[0].y; run(s, 1); expect(s.hp).toBe(s.maxHp);
    const q = street("tarpot"); run(q, 0.8, (i) => (i ? HOLD : fire(0, 0.55))); const t = q.tars[0], f = q.addFoe("drifter", t.x + 1.6, t.y, St.hunt)!, dry = street("nailer"), g = dry.addFoe("drifter", dry.x + (t.x + 1.6 - q.x), dry.y, St.hunt)!; run(q, 1); run(dry, 1); expect(f.x - q.x).toBeGreaterThan(g.x - dry.x + 0.5); q.fire(t.x, t.y, 1, 1, 5); const n = run(q, 0.2); expect(n.tarend).toBe(1); expect(q.fires.some((x) => x.r > 2)).toBe(true);
  });
  it("tin flock: each bird takes someone else, and circles you when there is nobody", () => {
    const s = street("flock"), all = [0, 1.2, 2.4, 3.6].map((a) => { const f = foe(s, 5 * Math.cos(a), 5 * Math.sin(a)); f.st = St.hunt; return f; }); for (let i = 0; i < 70; i++) { for (const f of all) { f.st = St.hunt; f.stun = 0; f.vx = f.vy = 0; f.sp = 0; } s.step(fire()); } expect(all.filter((f) => f.hp < f.max).length).toBeGreaterThan(2);
    const q = street("flock"); run(q, 2, (i) => (i < 20 ? fire() : HOLD)); expect(q.birds.length).toBeGreaterThan(0); for (const b of q.birds) expect(Math.hypot(b.x - q.x, b.y - q.y)).toBeLessThan(5); run(q, ARM.birdLife); expect(q.birds.length).toBe(0);
  });
  it("spike driver: wound up it goes through everyone and a cracked wall, on the move it is weak", () => {
    const row = (walk: boolean) => { const s = street("spiker"), r = [3, 5, 7, 9].map((d) => foe(s, d)); let shot = 0; for (let i = 0; i < 60 && !shot; i++) { s.step({ ...fire(), ...(walk ? { dir: 16, mag: 1 as const } : {}) }); shot += s.ev.filter((e) => e.t === "fire").length; } run(s, 0.3); return r.map((f) => f.max - f.hp); }, still = row(false), moving = row(true); for (const v of still) expect(v).toBeGreaterThan(100); expect(moving[0]).toBeLessThan(80); expect(moving[3]).toBe(0);
    const s = street("spiker"), h = drum(s, 8.5, 0, "wall"); h.cells = []; for (let y = 20; y < 25; y++) { const c = y * s.w + 30; s.solid[c] = 1; h.cells.push(c); } run(s, 2, () => fire()); expect(h.st).toBe(1); expect(s.solid[h.cells[2]]).toBe(0);
  });
  it("fire on their own, and by a press, with every way of aiming", () => { for (const w of LATE) { const s = street(w), f = foe(s, 2, 0, "drifter", false); let n = 0; for (let i = 0; i < 90; i++) { if (i === 45) { f.x = s.x + 2; f.y = s.y; } f.sp = 0; s.step(NO_INPUT); n += s.ev.filter((e) => e.t === "fire" && e.k === w).length; } expect(n, w).toBeGreaterThan(0); const q = street(w); let m = 0; for (let i = 0; i < 60; i++) { q.step(fire(1, i % 2)); m += q.ev.filter((e) => e.t === "fire").length; } expect(m, w).toBeGreaterThan(0); } });
});

const sound = (s: Sim, what: string) => {
  const bad = (v: unknown): boolean => typeof v === "number" && !Number.isFinite(v); for (const l of [s.foes, s.shots, s.wires, s.sentries, s.tars, s.birds, s.wets, s.fires] as object[][]) for (const o of l) for (const [k, v] of Object.entries(o)) if (bad(v)) throw new Error(`${what}: ${k} is ${v}`);
  if (bad(s.hp) || bad(s.x) || s.shots.length > 260 || s.wires.length > 6 || s.sentries.length > 4 || s.tars.length > ARM.tars || s.birds.length > ARM.birds || s.wets.length > ARM.wets || s.arm.flung.length > 60 || s.fires.length > 60 || s.traps.length > 24) throw new Error(`${what}: ${s.shots.length} shots, ${s.wires.length} wires, ${s.fires.length} fires, ${s.traps.length} traps`);
};
const crowd = (b: Build, secs = 5) => { const s = street(b, [], 2), name = nameOf(b); drum(s, 5, 2); drum(s, -5, 3, "car"); drum(s, 3, -5, "cable"); for (let i = 0; i < 14; i++) { const a = (i / 14) * 6.28; foe(s, 5 * Math.cos(a), 5 * Math.sin(a), i % 7 === 6 ? "slab" : i % 5 === 4 ? "skitter" : "drifter", false); } let did = 0; for (let i = 0; i < secs * 30; i++) { (s as any).waveB = 0; s.hp = s.maxHp; s.step({ ...NO_INPUT, dir: (i >> 4) & 63, mag: i % 60 > 40 ? 2 : 0 }); did += s.ev.filter((e) => e.t === "hit" || e.t === "kill").length; if (s.held) s.draft = null; if (i % 10 === 0) sound(s, name); } return did; };
describe("welded", () => {
  it("every one of the 210 pairs does harm and stays in bounds", () => { expect(HYBRIDS.length).toBe(210); for (const q of HYBRIDS) expect(crowd({ a: q.body, b: q.with, parts: [] }, 4), q.name).toBeGreaterThan(3); }, 120000);
  it("so does every piece of junk on every later gun, and three at once", () => { for (const w of LATE) for (const p of PART_IDS) expect(crowd({ a: w, b: null, parts: [p] }, 2.5), `${w} ${p}`).toBeGreaterThan(0); const g = new Rng(4, "junk"); for (let i = 0; i < 80; i++) { const b = merge(plain(g.pick(LATE)), plain(g.pick([...WEAPON_IDS]))); b.parts = [g.pick([...PART_IDS]), g.pick([...PART_IDS]), g.pick([...PART_IDS])] as PartId[]; expect(crowd(b, 3), nameOf(b)).toBeGreaterThan(0); } }, 120000);
  it("each pair has a name of its own and one short line", () => {
    const names = HYBRIDS.map((q) => q.name.toLowerCase()), taken = new Set([...RECIPES.map((r) => r.name.toLowerCase()), ...WEAPON_IDS.map((w) => gunOf(plain(w)).name.toLowerCase())]); expect(new Set(names).size).toBe(210); for (const n of names) expect(taken.has(n), n).toBe(false); expect(PAIRS.length).toBe(174); expect(new Set(PAIRS.map(([a, b]) => pairId(a, b))).size).toBe(174);
    for (const q of HYBRIDS) { expect(q.line.length, q.name).toBeGreaterThan(6); expect(q.line.length, q.name).toBeLessThan(60); expect(q.name.length, q.name).toBeLessThan(20); expect(q.name + q.line).not.toMatch(/[—–!]|\.$/); expect(goodFor(gunOf({ a: q.body, b: q.with, parts: [] })).length).toBeGreaterThan(8); } for (const [a, b, n] of PAIRS) expect(powers(gunOf({ a, b, parts: [] })).length, n).toBeGreaterThan(0); expect(new Set(PAIRS.map((q) => q[3])).size).toBe(174);
  });
  it("are worth about what the first eight are", () => { const v = (l: readonly WeaponId[]) => l.map((w) => might(gunOf(plain(w)))), a = v(WEAPON_IDS.slice(0, 8)), b = v(LATE), mean = (q: number[]) => q.reduce((x, y) => x + y, 0) / q.length; expect(Math.abs(mean(a) - mean(b))).toBeLessThan(0.2); expect(Math.min(...b)).toBeGreaterThan(Math.min(...a) - 0.2); expect(Math.max(...b)).toBeLessThan(Math.max(...a) + 0.3); });
});
describe("in a whole stop", () => {
  it("replays to the last bit, with any of them in hand", () => {
    for (let i = 0; i < LATE.length; i++) { const cfg = setup(40 + i, "power", [], { kit: { builds: [plain(LATE[i]), merge(plain(LATE[(i + 5) % 12]), plain(WEAPON_IDS[(i * 3) % 20]))], bell: null, gadget: null, parts: [], guns: [] } }, 6), s = new Sim(cfg), bot = new Bot(BOTS[2], i + 1), rec = new Recorder(); while (!s.over && s.t < 60) { const q = { ...bot.input(s) }; if (s.tick % 200 === 150) q.b |= B.swap; if (s.tick % 90 < 20) { q.b |= B.fire; q.aim = (s.tick * 7) % AIM; q.dist = 60; } rec.add(q); s.step(q); } sound(s, LATE[i]); const r = new Sim(cfg); for (const q of readInputs(rec.text())) r.step(q); expect(r.hash(), LATE[i]).toBe(s.hash()); }
  }, 60000);
  it("turn up one after another, on lines and from the workshop", () => { const at = WEAPON_IDS.map((w) => GUN_AT[w]).sort((a, b) => a - b); for (let i = 1; i < at.length; i++) expect(at[i] - at[i - 1]).toBeLessThanOrEqual(4); expect(at.at(-1)!).toBeLessThanOrEqual(26); const s = newSave(1, "a"); let was = 0; for (let l = 0; l <= 10; l++) { s.depot.workshop = l; const n = weaponPool(s).length; expect(n).toBeGreaterThanOrEqual(was + (l > 0 ? 1 : 0)); was = n; } expect(was).toBe(20); });
});

describe("prying in the street", () => {
  it("takes a piece off a gun in hand for scrap from the ride, and drops it at your feet when the bag is full", () => {
    const cfg = setup(31, "power", [], { kit: { builds: [{ a: "nailer", b: "sawcaster", parts: ["battery", "spring"] }, plain("crossbow")], bell: null, gadget: null, parts: ["saw", "dice", "soap", "glue", "saw"], guns: [] } }, 3), s = new Sim(cfg), act = (aim: number, dist: number): Input => ({ dir: 0, mag: 0, b: 0, aim, dist, pick: 6 });
    s.bench = true; s.scrap = 3; s.step(act(0, 0)); expect(s.kit.builds[0].parts).toEqual(["battery", "spring"]);
    s.scrap = 14; s.step(act(0, 0)); expect(s.kit.builds[0].parts).toEqual(["spring"]); expect(s.kit.parts).toHaveLength(6); expect(s.kit.parts).toContain("battery"); expect(s.scrap).toBe(8);
    const n = s.picks.length; s.step(act(0, 0)); expect(s.kit.builds[0].parts).toEqual([]); expect(s.picks.length).toBe(n + 1); expect(s.scrap).toBe(2); s.step(act(0, 9)); s.step(act(7, 0));
  });
});
