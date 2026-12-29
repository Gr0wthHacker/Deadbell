import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { GameAudio, ruleFor, VOICES } from "../src/audio/audio";
import { dullAt, impulse, ROOMS, STREETS, tapFor, TAPS, wetAt } from "../src/audio/space";
import { FLAT_STATS } from "../src/core/contract";
import { BIOMES, DT, FOE_IDS, FOES, WEAPON_IDS, type FoeId, type WeaponId } from "../src/core/data";
import { PART_IDS, plain } from "../src/core/parts";
import { NO_INPUT } from "../src/core/replay";
import { Sim, type Ev } from "../src/core/sim";
import { BEATS, rackAt } from "../src/play/beats";
import { Sounds } from "../src/play/sound";
import { HEARD } from "../src/play/soundmarks";
import { pressName } from "../src/ui/menusound";

const DIR = join(__dirname, "../public/assets/audio"), bank = JSON.parse(readFileSync(join(DIR, "sfx.json"), "utf8")), real = new GameAudio(); real.setBank(bank);
const dur = (n: string): number => bank.sfx[n][2];
const world = (w: WeaponId = "repeater", rules: string[] = []) => { const s = new Sim({ spec: { seed: 5, biome: "oldtown", job: "power", rules, line: 14, mix: 0, time: 0 }, ringer: "mara", weapons: [w], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: FLAT_STATS, foeHp: 40, foeDmg: 0, ranked: false, pool: [], kit: { builds: [plain(w)], bell: null, gadget: null, parts: [], guns: [] } } as unknown as ConstructorParameters<typeof Sim>[0]); s.foes = []; const g = s.zone.gathers[0]; s.x = s.px = g.x; s.y = s.py = g.y; return s; };
interface Said { n: string; t: number; o: { delay?: number; dip?: boolean; vol?: number } }
const ear = (clock: () => number = () => 0) => { const said: Said[] = [], loops = new Set<string>(), a = new Proxy({}, { get: (_, k) => (k === "play" || k === "bell" ? (n: string, o: Said["o"] = {}) => { said.push({ n, t: clock(), o }); } : k === "loop" ? (n: string) => { loops.add(n); } : k === "tone" || k === "gust" ? () => { said.push({ n: "~made", t: clock(), o: {} }); } : k === "score" ? null : () => {}) }) as unknown as GameAudio; return { said, loops, q: new Sounds(a) }; };

describe("every event of the street", () => {
  // what has no sound, and why: said once for each, so a new event cannot be forgotten
  const QUIET = new Set(["work", "caltrops", "arc", "wet", "sweep", "bash", "tune", "tarend", "pool", "poolend", "laneend", "points", "hit", "wind", "streetwon", "streetlost", "poweron", "fetch", "telegraph", /* these follow what goes on, from frame() */ "reload", "doors", "hook", "streettick", /* a word on screen says it, or the blow itself is heard */ "leftgun", "noneed", "strange", "blow", "blowend", "pitend", "blowhit", "blowland"]);
  it("is heard, or is on the list of those that need not be", () => {
    const types = new Set<string>(); for (const f of readdirSync(join(__dirname, "../src/core")).filter((x) => x.endsWith(".ts"))) for (const m of readFileSync(join(__dirname, "../src/core", f), "utf8").matchAll(/emit\(\{ t: "([a-z]+)"/g)) types.add(m[1]);
    const s = world(), dumb: string[] = []; expect(types.size).toBeGreaterThan(150); const kinds = ["", "slab", "repeater", "saw", "lamp", "event|x|boss", "ash", "bronze", "postmaster"];
    for (const t of types) { if (QUIET.has(t)) continue; let ok = false; for (const k of kinds) for (const n of [0, 1, 9]) { const { said, q } = ear(); try { q.events([{ t, k: k || undefined, n, r: 1, a: 1, id: 1, x: s.x + 1, y: s.y } as Ev], s); } catch { /* this kind does not go with it */ } if (said.length) ok = true; } if (!ok) dumb.push(t); }
    expect(dumb).toEqual([]);
  });
});

describe("the guns", () => {
  it("each has a shot, a hit, a dry trigger and every step of its reload, all its own", () => {
    for (const w of WEAPON_IDS) { expect(real.has(`hit_${w}`), w).toBe(true); expect(real.has(`dr_${w}`), w).toBe(true); for (const b of BEATS[w].reload) expect(real.has(`rl_${w}_${b.what}`), `${w} ${b.what}`).toBe(true); if (BEATS[w].rack) expect(real.has(`rk_${w}`), w).toBe(true); }
    for (const p of PART_IDS) expect(real.has(`wl_${p}`), p).toBe(true);
  });
  it("sound their reloads and racks when the hand gets there", () => {
    for (const w of ["scattergun", "crossbow", "hose", "spiker"] as WeaponId[]) {
      const s = world(w), { said, q } = ear(() => s.t); s.ammo[0] = 0; (s as unknown as { startReload(): void }).startReload(); const t0 = s.t, all = s.reload; for (let i = 0; i < 120 && s.reload > 0; i++) { s.hp = s.maxHp; s.step(NO_INPUT); q.frame(s, DT); }
      const got = said.filter((e) => e.n.startsWith("rl_")); expect(got.map((e) => e.n)).toEqual(BEATS[w].reload.map((b) => `rl_${w}_${b.what}`)); got.forEach((e, i) => expect(Math.abs(e.t - t0 - BEATS[w].reload[i].at * all), `${w} ${i}`).toBeLessThan(DT * 1.6));
    }
    const s = world("scattergun"), { said, q } = ear(); s.fireCd = 1 / 1.25; q.events([{ t: "fire", k: "scattergun", x: s.x, y: s.y, a: 0 } as Ev], s); expect(said.find((e) => e.n === "rk_scattergun")!.o.delay).toBeCloseTo(rackAt("scattergun", 1.25), 3);
  });
  it("let welded junk and a second gun be heard, one word at a time", () => {
    const s = world("repeater"), { said, q } = ear(); s.kit.builds[0].parts = ["saw", "frost"]; s.sync(); for (let i = 0; i < 6; i++) { s.t += 0.3; q.events([{ t: "fire", k: "repeater", x: s.x, y: s.y } as Ev], s); } const w = said.filter((e) => e.n.startsWith("wl_")).map((e) => e.n); expect(new Set(w)).toEqual(new Set(["wl_saw", "wl_frost"])); expect(w.length).toBe(6);
  });
});

describe("the Hushed", () => {
  it("draw breath for as long as their blow takes to come", () => { for (const k of FOE_IDS) { if (k === "nest") continue; expect(real.has(`wu_${k}`), k).toBe(true); expect(Math.abs(dur(`wu_${k}`) - FOES[k].wind), k).toBeLessThan(0.09); } });
  it("go out with the warnings, and the small ones make nothing step back", () => {
    expect(ruleFor("wu_slab").bus).toBe("warn"); expect(ruleFor("crowd").bus).toBe("sfx"); expect(ruleFor("sp_gull").bus).toBe("amb"); expect(ruleFor("uitap").bus).toBe("ui"); const s = world(); for (const [k, dip] of [["slab", true], ["drifter", false]] as [FoeId, boolean][]) { const { said, q } = ear(); q.events([{ t: "wind", k, x: s.x + 2, y: s.y, id: 1 } as Ev], s); expect(said.find((e) => e.n === `wu_${k}`)!.o.dip).toBe(dip); }
  });
  it("become a crowd when there are many", () => { const s = world(); for (let i = 0; i < 90; i++) { const o = s.landing(s.x + Math.cos(i) * (4 + i * 0.1), s.y + Math.sin(i) * (4 + i * 0.1)); s.addFoe("drifter", o.x, o.y, 3); } const { loops, q } = ear(); for (let i = 0; i < 60; i++) q.frame(s, DT); expect(loops.has("crowd") || loops.has("crowdmad")).toBe(true); });
});

describe("the space", () => {
  it("rings long in the street, briefly in a room, and always with the same strength", () => {
    const gone = (d: Float32Array, r: number) => { let e = 0; for (const v of d) e += v * v; let q = 0; for (let i = 0; i < d.length; i++) { q += d[i] * d[i]; if (q > e * 0.99) return i / r; } return 9; };
    for (const b of BIOMES) { const [l, r] = impulse(24000, STREETS[b.id]), [m] = impulse(24000, ROOMS[b.id]); let e = 0; for (let i = 0; i < l.length; i++) e += (l[i] ** 2 + r[i] ** 2) / 2; expect(Math.sqrt(e), b.id).toBeCloseTo(STREETS[b.id].wet, 1); expect(gone(l, 24000), b.id).toBeGreaterThan(gone(m, 24000) * 1.15); expect(Math.abs(l[l.length - 1])).toBeLessThan(1e-3); }
    expect(impulse(8000, STREETS.port)[0]).toEqual(impulse(8000, STREETS.port)[0]);
  });
  it("makes far things duller and wetter", () => { expect(dullAt(0.05)).toBe(20000); expect(dullAt(0.9)).toBeLessThan(dullAt(0.4)); const wetter = (d: number) => wetAt(d, 6, 40) / Math.max(1e-6, (1 - (d - 6) / 34) ** 2); expect(wetter(30)).toBeGreaterThan(wetter(10) * 2); expect(tapFor(0)).toBe(-1); expect(TAPS[tapFor(1)]).toBeCloseTo(1.1, 1); expect(ruleFor("bigbell").wet).toBeGreaterThan(ruleFor("step_stone_soft").wet * 10); });
});

// a stand-in that counts
class Param { value = 0; setTargetAtTime(v: number) { this.value = v; } setValueAtTime(v: number) { this.value = v; } linearRampToValueAtTime() {} exponentialRampToValueAtTime() {} cancelScheduledValues() {} }
class Node0 { gain = new Param(); pan = new Param(); frequency = new Param(); Q = new Param(); threshold = new Param(); knee = new Param(); ratio = new Param(); attack = new Param(); release = new Param(); type = ""; connect() {} disconnect() {} }
let made: Src[] = []; class Src extends Node0 { buffer: unknown; loop = false; playbackRate = new Param(); onended = null; dead = false; args: number[] = []; start(...a: number[]) { this.args = a; made.push(this); } stop() { this.dead = true; } }
class Ctx { state = "suspended"; currentTime = 1; sampleRate = 8000; destination = {}; createGain() { return new Node0(); } createStereoPanner() { return new Node0(); } createBiquadFilter() { return new Node0(); } createDynamicsCompressor() { return new Node0(); } createWaveShaper() { return new Node0(); } createConvolver() { return new Node0(); } createOscillator() { return new Src(); } createBufferSource() { return new Src(); } createBuffer(_: number, n: number) { return { getChannelData: () => new Float32Array(n) }; } async resume() { this.state = "running"; } async suspend() { this.state = "suspended"; } decodeAudioData(_: ArrayBuffer, ok: (b: unknown) => void) { ok({ sampleRate: 8000, getChannelData: () => new Float32Array(8000) }); } }
describe("the mixer", () => {
  afterEach(() => { vi.unstubAllGlobals(); made = []; });
  const boot = async (tap = true) => { vi.stubGlobal("AudioContext", Ctx); vi.stubGlobal("OfflineAudioContext", Ctx); vi.stubGlobal("fetch", async () => ({ ok: true, json: async () => bank, arrayBuffer: async () => new ArrayBuffer(8) })); const a = new GameAudio(); if (tap) a.unlock(); await a.load("x"); await new Promise((r) => setTimeout(r, 5)); made = []; return a; };
  it("is silent before the first tap", async () => { const a = await boot(false); a.play("nailer"); a.tone({ f0: 200, dur: 1, vol: 1 }); a.gust({ f0: 200, f1: 900, dur: 1, vol: 1 }); a.loop("fire", "f"); a.rumble(1); expect(made.length).toBe(0); });
  it("never has more voices than it may, and gives one up for a warning", async () => {
    const a = await boot(); const all = Object.keys(bank.sfx).filter((n) => !bank.sfx[n][3] && !/^(wu|al|wn)_/.test(n) && bank.sfx[n][0] !== "bosses6.mp3").slice(0, 140); for (const n of all) a.play(n, { vol: 0.8 }); expect(a.busy).toBeLessThanOrEqual(VOICES); expect(a.busy).toBeGreaterThan(VOICES - 8); const was = made.length; a.play("wu_slab", { vol: 1 }); expect(made.length).toBe(was + 1); expect(a.busy).toBeLessThanOrEqual(VOICES);
  });
  it("keeps place sound at the level of the effects until it has its own", async () => { const a = await boot(); a.volumes.amb = 0.25; expect(a.volumes.amb).toBe(0.25); expect(a.volumes.sfx).toBe(1); a.reduceLoud = true; expect(a.reduceLoud).toBe(true); });
  it("fetches a file nobody asked for yet, so no boss stays silent", async () => {
    const a = await boot(); a.play("postmaster_roar"); expect(made.length).toBe(0); await new Promise((r) => setTimeout(r, 5)); a.play("postmaster_roar"); expect(made.length).toBe(1); a.want("hush_roar"); a.want("not a sound");
  });
  it("does without a file that is missing", async () => { vi.stubGlobal("AudioContext", Ctx); vi.stubGlobal("fetch", async (u: string) => (u.endsWith("json") ? { ok: true, json: async () => bank } : { ok: false })); const a = new GameAudio(); a.unlock(); await a.load("x"); a.play("nailer"); a.loop("fire", "f"); a.music("zone"); a.ambience("port", "rain"); await new Promise((r) => setTimeout(r, 5)); expect(made.length).toBe(0); });
});

describe("what is heard can be seen", () => {
  it("marks harm that starts out of sight", () => { for (const t of ["horde", "boss", "scream", "horn", "siege", "twosides", "line"]) expect(HEARD[t], t).toBe("harm"); });
  it("answers each press in the menus with the right thing", () => { const el = (c: string, at: Record<string, string> = {}, text = "") => ({ classList: { contains: (x: string) => c.split(" ").includes(x) }, getAttribute: (k: string) => at[k] ?? null, hasAttribute: (k: string) => k in at, textContent: text }) as unknown as Element; expect(pressName(el("main"))).toBe("uiconfirm"); expect(pressName(el("back"))).toBe("uiback"); expect(pressName(el("", { role: "switch" }))).toBe("uitab"); expect(pressName(el(""))).toBe("uitap"); for (const n of ["uitap", "uitab", "uiconfirm", "uiback", "uiopen"]) expect(real.has(n)).toBe(true); });
});
