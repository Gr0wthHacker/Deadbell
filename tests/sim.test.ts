import { B } from "../src/core/contract";
/** The promise the boards rest on: the same setup and the same inputs give the same run, everywhere. */
import { execFile } from "node:child_process";
import { readdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { JOBS, RULE_IDS, type JobId } from "../src/core/data";
import { FINDS } from "../src/core/finds";
import { MAX_TICKS, NO_INPUT, readInputs, Recorder, replayRun, replayZone } from "../src/core/replay";
import { Sim } from "../src/core/sim";
import { playLive, setup } from "./play_kit";
import { REPEAT } from "./repeat_list";

const root = join(dirname(fileURLToPath(import.meta.url)), ".."), ALL_JOBS = Object.keys(JOBS) as JobId[];
const child = () => new Promise<string>((ok, no) => execFile(process.execPath, [join(root, "node_modules/vite-node/vite-node.mjs"), join(root, "tests/repeat_child.ts")], { cwd: root, maxBuffer: 1e8 }, (e, out, err) => (e ? no(new Error(String(e) + err)) : ok(out.trim().split("\n").pop()!))));

/** Lets the test runner answer between long stretches of work. */
const breathe = () => new Promise((r) => setTimeout(r));
const quiet = (s: Sim) => { s.foes = s.foes.filter((f) => f.k === "nest"); s.hp = s.maxHp; };
describe("same setup, same inputs, same run", () => {
  it("in one process and in two others", async () => {
    const kids = Promise.all([child(), child()]);
    const here = () => JSON.stringify(REPEAT.map(([seed, job, rules]) => { const r = playLive(setup(seed, job, rules), seed, 15); return [r.hash, r.result, r.inputs.length]; }));
    const a = here(); expect(here()).toBe(a);
    const [x, y] = await kids; expect(x).toBe(a); expect(y).toBe(a);
  });
  it("two different seeds do not give the same run", () => { expect(playLive(setup(21, "power", []), 1, 10).hash).not.toBe(playLive(setup(22, "power", []), 1, 10).hash); });
});

describe("a record plays back to exactly what happened", () => {
  it("every job, played to its end", async () => {
    let drafts = 0, cleared = 0; const over = new Set<string>();
    for (const [k, job] of ALL_JOBS.entries()) {
      await breathe(); const cfg = setup(360 + k, job, k % 2 ? [RULE_IDS[k % RULE_IDS.length]] : [], job === "endless" ? { hp: 0.5, foeDmg: 1.6 } : { foeHp: 0.6, foeDmg: 0.6 }, 4), live = playLive(cfg, k, job === "endless" ? 45 : 110);
      expect(replayRun({ configs: [cfg], inputs: [live.inputs] })[0], job).toEqual(live.result);
      drafts += live.drafts; over.add(live.over); if (live.result.cleared) cleared++;
      expect(live.inputs.length).toBeLessThan(200_000); // what the server accepts
    }
    expect(drafts).toBeGreaterThan(10); expect(cleared).toBeGreaterThan(2);
  });
  it("every job with every rule, left early", async () => {
    for (const [j, job] of ALL_JOBS.entries()) {
      await breathe();
      const runs = RULE_IDS.map((r, k) => { const cfg = setup(1000 + j * 31 + k, job, k % 3 ? [r] : [r, RULE_IDS[(k + 3) % RULE_IDS.length]], { level: k % 4, xp: (k % 4) * 55 }); return { cfg, live: playLive(cfg, j + k, 4) }; });
      const back = replayRun({ configs: runs.map((q) => q.cfg), inputs: runs.map((q) => q.live.inputs) });
      runs.forEach((q, i) => { expect(back[i], `${job} ${q.cfg.spec.rules}`).toEqual(q.live.result); expect(["left", "down", "cleared"]).toContain(q.live.over); expect(back[i].cleared).toBe(q.live.over === "cleared"); });
    }
  });
  it("dying, by the dead and by the clock", () => {
    let died = 0; for (let k = 0; k < 12 && died < 3; k++) { const cfg = setup(41 + k, "power", [], { hp: 0.03, foeDmg: 40 }, 10), live = playLive(cfg, 2, 200); expect(replayZone(cfg, live.inputs)).toEqual(live.result); expect(live.result.died).toBe(live.over === "down"); if (live.over === "down") died++; }
    expect(died).toBe(3);
    const cfg = setup(50, "endless", ["lasttram"]), s = new Sim(cfg), rec = new Recorder(); // stand still, unhurt, until the last tram has gone
    while (!s.over) { s.hp = s.maxHp; const i = { ...NO_INPUT, pick: s.held ? 5 : 0 }; rec.add(i); s.step(i); }
    expect(s.over).toBe("down"); expect(s.t).toBeGreaterThan(269);
  });
  it("cards that come up as the zone ends are cleared away", () => {
    const s = new Sim(setup(60, "power", [])); s.openDraft(); s.hp = 0; s.step({ ...NO_INPUT, pick: 5 }); s.hp = 0; s.step(NO_INPUT); expect(s.over).toBe("down"); expect(s.draft).toBe(null);
  });
  it("leaving works while cards are up", () => { const s = new Sim(setup(61, "power", [])); s.openDraft(); expect(s.draft).not.toBe(null); s.step({ ...NO_INPUT, b: 64 }); expect(s.over).toBe("left"); });
  it("two sets of cards at once are both offered", () => { const s = new Sim(setup(62, "power", [])); s.openDraft(); s.openDraft(); s.step({ ...NO_INPUT, pick: 1 }); expect(s.draft).not.toBe(null); s.step({ ...NO_INPUT, pick: 1 }); expect(s.draft).toBe(null); expect(s.finds.length + (s.weapons.length - 2)).toBeGreaterThan(0); });
  it("nothing left to find gives no empty cards", () => { const c = setup(63, "power", []); c.finds = FINDS.flatMap((f) => Array(f.max).fill(f.id)); c.pool = []; const s = new Sim(c); s.openDraft(); expect(s.draft).toBe(null); });
});

describe("a player can always finish the job", () => {
  it("a friend who is walled in catches up", () => {
    const s = new Sim(setup(80, "escort", [])), a = s.allies[0], cx = Math.floor(a.x), cy = Math.floor(a.y); a.found = true;
    for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) if (x || y) s.solid[(cy + y) * s.w + cx + x] = 1;
    let back = false; for (let i = 0; i < 30 * 14 && !back; i++) { quiet(s); s.step({ ...NO_INPUT, pick: s.held ? 5 : 0 }); back = s.ev.some((e) => e.t === "rejoin"); }
    expect(back).toBe(true); expect(Math.hypot(a.x - s.x, a.y - s.y)).toBeLessThan(6); expect(s.solid[s.cell(a.x, a.y)]).toBe(0);
  });
  it("a gather still counts once every hazard is used up", () => {
    const s = new Sim(setup(81, "gather", [])); for (const h of s.haz) h.st = h.k === "car" ? 4 : h.k === "cable" ? 1 : 2;
    const run = (n: number) => { for (let i = 0; i < n; i++) { quiet(s); s.step({ ...NO_INPUT, pick: s.held ? 5 : 0 }); } };
    run(31); expect(s.spent).toBe(true); const before = s.gatherN; s.hurtFoe(s.addFoe("drifter", s.x + 3, s.y, 1)!, 1e6, "shot", null); expect(s.gatherN).toBe(before + 1);
  });
  it("a load dropped on the battery leaves it within reach", () => {
    let n = 0;
    for (let k = 0; k < 40 && n < 3; k++) {
      const s = new Sim(setup(900 + k, "cell", [], {}, 12, "port")), h = s.haz.find((q) => q.k === "crane"), cell = s.sites.find((q) => q.k === "cell")!; if (!h) continue; n++;
      cell.x = h.x; cell.y = h.y; s.hurtHaz(h, 999, 0); for (let i = 0; i < 40; i++) { quiet(s); s.step(NO_INPUT); }
      expect(h.st).toBe(2); expect(s.solid[s.cell(cell.x, cell.y)]).toBe(0); expect(s.playerField[s.cell(cell.x, cell.y)]).toBeLessThan(65535);
    }
    expect(n).toBe(3);
  });
  it("cold does not stop a hardy player from working", () => {
    const c = setup(83, "power", ["whiteout"]); c.stats.hp = 6; const s = new Sim(c), b = s.sites.find((q) => q.k === "breaker")!, o = s.landing(b.x, b.y); s.x = s.px = o.x; s.y = s.py = o.y;
    for (let i = 0; i < 30 * 8 && !b.done; i++) { quiet(s); s.step({ ...NO_INPUT, pick: s.held ? 5 : 0 }); } expect(b.done).toBe(true);
  });
});

describe("shooting by hand", () => {
  const still = (n: number, i: Partial<import("../src/core/contract").Input>, foe?: [number, number, number]) => {
    const s = new Sim(setup(71, "power", [])); const o = s.landing(s.zone.gathers[0]?.x ?? s.x, s.zone.gathers[0]?.y ?? s.y); s.x = s.px = o.x; s.y = s.py = o.y; quiet(s); const f = foe ? s.addFoe("drifter", s.x + foe[0], s.y + foe[1], foe[2]) : null; if (f) f.hp = f.max = 1e6; let fired = 0, a = 0;
    for (let k = 0; k < n; k++) { s.step({ ...NO_INPUT, ...i }); for (const e of s.ev) if (e.t === "fire") { fired++; a = e.a!; } } return { s, f, fired, a };
  };
  it("never fires while told to hold, even with one of them awake beside you", () => expect(still(40, { b: B.hold }, [3, 0, 3]).fired).toBe(0));
  it("fires where it is aimed with nobody there", () => { const r = still(40, { b: B.hold | B.fire, aim: 64 }); expect(r.fired).toBeGreaterThan(1); expect(Math.sin(r.a)).toBeCloseTo(1, 1); });
  it("hits a sleeper on the line, and helps a shot that is a little off", () => { for (const aim of [0, 3]) { const r = still(50, { b: B.hold | B.fire, aim }, [3.2, 0, 0]); expect(r.fired).toBeGreaterThan(0); expect(r.f!.hp).toBeLessThan(r.f!.max); } });
  it("does not turn toward someone well off the line", () => { const r = still(12, { b: B.hold | B.fire, aim: 128 }, [3.2, 0, 0]); expect(Math.cos(r.a)).toBeCloseTo(-1, 1); });
  it("reloads when asked", () => { const r = still(30, { b: B.hold | B.fire, aim: 64 }); const was = r.s.ammo[r.s.wi]; r.s.step({ ...NO_INPUT, b: B.hold, pick: 6 }); expect(r.s.reload).toBeGreaterThan(0); for (let k = 0; k < 120; k++) r.s.step({ ...NO_INPUT, b: B.hold }); expect(r.s.ammo[r.s.wi]).toBeGreaterThan(was); });
});

describe("a street that can be changed", () => {
  const find = (k: string, biome: string, from = 1) => { for (let q = from; q < from + 200; q++) { const c = setup(q, "power", []); c.spec.biome = biome as never; const s = new Sim(c), h = s.haz.find((z) => z.k === k && (k !== "hydrant" || !s.wet(z.x + 2, z.y))); if (h) { quiet(s); s.street.list = []; s.events = []; return { s, h }; } } throw new Error("none of " + k); };
  const run = (s: Sim, n: number, b: number = B.hold) => { const seen: string[] = []; for (let k = 0; k < n; k++) { s.hp = s.maxHp; s.step({ ...NO_INPUT, b, pick: s.held ? 5 : 0 }); for (const e of s.ev) seen.push(e.t); } return seen; };
  it("opens a cracked wall for good, and it is a real shortcut", () => {
    for (const biome of ["oldtown", "rows", "galleria", "pinewood"]) { const { s, h } = find("wall", biome); expect(h.cells.every((c) => s.solid[c] === 1)).toBe(true); s.x = s.px = s.zone.start.x; s.y = s.py = s.zone.start.y; s.blast(h.x, h.y, 4.5, 170, "drum"); expect(h.cells.every((c) => s.solid[c] === 0)).toBe(true); run(s, 20); expect(h.cells.every((c) => s.playerField[c] < 65535)).toBe(true); }
  });
  it("leaves a sound wall alone", () => { const { s } = find("wall", "oldtown"), i = s.zone.buildings.findIndex((b) => !b.open), b = s.zone.buildings[i], c = s.cell(b.x + 1, b.y + b.h - 1); s.blast(b.x + 1, b.y + b.h + 0.5, 4.5, 170, "drum"); expect(s.solid[c]).toBe(1); });
  it("brings something tall down on a crowd, and it stays as cover without cutting anything off", () => {
    for (const biome of ["rows", "pinewood", "port"]) { const { s, h } = find("fall", biome); s.x = s.px = s.zone.start.x; s.y = s.py = s.zone.start.y; const f = s.addFoe("drifter", h.x + Math.cos(h.r) * 2, h.y + Math.sin(h.r) * 2, 0)!; s.hurtHaz(h, 999, 0); run(s, 40); expect(f.dead).toBe(true); expect(h.st).toBe(2); expect(h.cells.every((c) => s.solid[c] > 0)).toBe(true); for (const q of [...s.sites, ...s.caches.filter((c) => !c.sealed), s.zone.exit]) { let ok = false; for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) if (s.playerField[s.cell(q.x + x, q.y + y)] < 65535) ok = true; expect(ok).toBe(true); } }
  });
  it("sends a drum rolling from a dash, and it can be shot where it stops", () => {
    let moved = 0; for (let from = 1; from < 90 && !moved; from += 10) { const { s, h } = find("drum", "port", from), o = s.landing(h.x - 1.2, h.y), was = { x: h.x, y: h.y }; if (Math.abs(o.y - h.y) > 0.3 || h.x - o.x < 0.8) continue; s.x = s.px = o.x; s.y = s.py = o.y; s.face = 0; const seen = run(s, 1, B.hold | B.dash).concat(run(s, 90)); if (!seen.includes("kick")) continue; expect(h.vx).toBe(0); moved = Math.hypot(h.x - was.x, h.y - was.y); expect(s.solid[s.cell(h.x, h.y)]).toBe(2); expect(s.solid[s.cell(was.x, was.y)]).toBe(0); s.x = s.px = s.zone.start.x; s.y = s.py = s.zone.start.y; s.hurtHaz(h, 999, 0); expect(run(s, 5)).toContain("blast"); } expect(moved).toBeGreaterThan(2);
  });
  it("floods the ground around a hydrant, slows them there, and dries out", () => { const { s, h } = find("hydrant", "oldtown"); s.x = s.px = s.zone.start.x; s.y = s.py = s.zone.start.y; expect(s.wet(h.x + 2, h.y)).toBe(false); s.hurtHaz(h, 999, 0); run(s, 120); expect(s.wet(h.x + 2, h.y)).toBe(true); const o = s.landing(h.x + 1.8, h.y), f = s.addFoe("drifter", o.x, o.y, 0)!; run(s, 8); expect(f.slow).toBeGreaterThan(0); run(s, 30 * 42); expect(s.wet(h.x + 2, h.y)).toBe(false); });
});

describe("bad records are turned away", () => {
  const cfg = setup(70, "power", []), live = playLive(cfg, 1, 5), good = live.inputs;
  const bad = (s: unknown) => expect(() => replayZone(cfg, s as string)).toThrow();
  it("plays the good one", () => expect(replayZone(cfg, good)).toEqual(live.result));
  it("wrong characters", () => { bad("!" + good.slice(1)); bad(good.slice(0, -1) + "="); bad(good.slice(0, -1) + "é"); bad(" ".repeat(8)); });
  it("cut or stretched", () => { bad(good.slice(0, -3)); bad(good + "A"); bad(good + "AAAA"); bad(""); bad(good.slice(0, -8)); bad(undefined); bad(null); bad(12); bad([]); });
  it("anything after the zone ended", () => { bad(good + "AAAAAAAB"); bad(good + good); });
  it("a step count of zero", () => bad("AAAAAAAA" + good));
  it("too long", () => { let n = 0; expect(() => { for (const _ of readInputs("AAAAAA__".repeat(Math.ceil(MAX_TICKS / 4095) + 1))) n++; }).toThrow("too long"); expect(n).toBe(MAX_TICKS); });
  it("setups and records that do not pair up", () => expect(() => replayRun({ configs: [cfg], inputs: [] })).toThrow());
  it("the recorder and the reader agree on every kind of input", () => {
    const rec = new Recorder(), put = []; for (let k = 0; k < 600; k++) { const i = { dir: (k * 7) & 63, mag: (k % 3) as 0 | 1 | 2, b: (k * 13) & 255, aim: (k * 11) & 255, dist: k & 63, pick: k % 6 }; put.push(i); rec.add(i); }
    for (let k = 0; k < 9000; k++) { put.push(NO_INPUT); rec.add(NO_INPUT); }
    expect([...readInputs(rec.text())]).toEqual(put);
  });
});

describe("no source of difference between devices", () => {
  const core = join(root, "src/core"), files = ["sim.ts", "rng.ts", "dmath.ts", "replay.ts", ...readdirSync(join(core, "gen")).map((f) => "gen/" + f)];
  const code = (f: string) => readFileSync(join(core, f), "utf8").replace(/\/\*[\s\S]*?\*\//g, "").replace(/(^|[^:])\/\/.*$/gm, "$1");
  it.each(files)("%s", (f) => {
    const src = code(f);
    expect(src.match(/Math\.(?!floor|ceil|round|abs|min|max|sqrt|imul|PI\b)\w+/g) ?? []).toEqual([]); // sin, pow and friends may round differently elsewhere
    expect(src.match(/\bDate\b|performance\b|crypto\b|toLocale\w*|Intl\b|localeCompare/g) ?? []).toEqual([]);
    expect(src.match(/\*\*(?!=?\s*2\b)/g) ?? []).toEqual([]); // squares are exact, other powers need not be
    expect(src.match(/\.sort\(\s*\)/g) ?? []).toEqual([]);
  });
});
