import { existsSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { GameAudio, falloff, layerGains, ruleFor } from "../src/audio/audio";
import { FLAT_STATS } from "../src/core/contract";
import { WEAPON_IDS } from "../src/core/data";
import { plain } from "../src/core/parts";
import { NO_INPUT } from "../src/core/replay";
import { Sim } from "../src/core/sim";
import { Sounds } from "../src/play/sound";

const DIR = join(__dirname, "../public/assets/audio");
const bank = JSON.parse(readFileSync(join(DIR, "sfx.json"), "utf8"));

const NEEDED = ["nailer", "crossbow", "repeater", "scattergun", "arcrod", "sawcaster", "sawbounce", "thumper", "reload", "dry", "blast", "blast_far", "flareburst",
  "handbell", "tinalarm", "flarebell", "bigbell", "trambell", "terminusbell", "bellthrow", "bellland", "lastring", "bellbreak", "glass", "metal", "cranechain", "cranedrop", "zap",
  "tramhorn", "trampass", "tramarrive", "groan", "rush", "strike", "hitwet", "hitdry", "fall", "crier", "gob", "blister", "slab", "sexton_step", "sexton_drag", "sexton_roar",
  "haulback_roar", "choir_roar", "lamplighter_roar", "hurt", "dash", "takedown", "pickup", "cacheopen", "levelup", "find", "peal_ring", "peal_chorus", "peal_full",
  "stir_1", "stir_2", "stir_3", "stir_4", "stir_5", "objective", "jobdone", "breaker", "uitap", "uiconfirm", "uiback", "buy", "upgrade", "powerup",
  ...["stone", "grass", "wood", "gravel", "tile"].flatMap((s) => [`step_${s}_soft`, `step_${s}_hard`])];
const LOOPS = ["musicbox", "siren", "fuse", "bellring", "bigbellring", "fire", "burner", "caralarm", "gas", "cable", "generator", "drill", "saw", "heartbeat", "beacon", "tramidle", "icespray", "hosejet", "ballroll", "shellac"];
const GUNS = ["whip", "tramdoor", "wiregun", "wiretwang", "treadle", "stitch", "harpoon", "reel", "gramophone", "kegler", "pins", "tarpot", "tarplop", "flock", "chirp", "peck", "spiketick", "spikeready", "spiker", "spikestuck", "freeze", "iceshatter"];

describe("audio files", () => {
  it("has every sound the game asks for", () => {
    const a = new GameAudio();
    a.setBank(bank);
    for (const n of NEEDED) expect(a.resolve(n), n).toBeTruthy();
    for (const n of GUNS) expect(a.resolve(n), n).toBeTruthy();
    for (const n of LOOPS) expect(bank.sfx[n]?.[3], n).toBe(1);
    for (const p of ["oldtown", "rows", "port", "switchyard", "pinewood", "galleria", "rain", "blizzard", "spores"]) expect(bank.amb[p], p).toBeTruthy();
    for (const m of ["title", "zone_drone", "zone_pulse", "zone_perc", "zone_full", "boss", "draft", "victory", "defeat"]) expect(bank.music[m], m).toBeTruthy();
  });
  it("points only at files that exist, and stays under 7 MB", () => {
    const files = new Set<string>();
    for (const g of ["sfx", "amb", "music"]) for (const v of Object.values(bank[g]) as [string][]) files.add(v[0]);
    let total = 0;
    for (const f of files) { expect(existsSync(join(DIR, f)), f).toBe(true); total += statSync(join(DIR, f)).size; }
    expect(total).toBeLessThan(7_000_000);
  });
  it("keeps the zone layers the same length", () => {
    const d = ["zone_drone", "zone_pulse", "zone_perc", "zone_full"].map((n) => bank.music[n][2]);
    expect(new Set(d).size).toBe(1);
  });
  it("does not overlap sprites", () => {
    const by: Record<string, [number, number][]> = {};
    for (const [f, s, d] of Object.values(bank.sfx) as [string, number, number][]) (by[f] ??= []).push([s, s + d]);
    for (const list of Object.values(by)) { list.sort((a, b) => a[0] - b[0]); for (let i = 1; i < list.length; i++) expect(list[i][0]).toBeGreaterThan(list[i - 1][1]); }
  });
});

describe("every gun", () => {
  it("is heard in a fight, asks only for sounds that exist, and no two sound the same", () => {
    const real = new GameAudio(); real.setBank(bank); const own = new Map<string, string>();
    for (const w of WEAPON_IDS) {
      const said = new Set<string>(), a = new Proxy({}, { get: (_, k) => (k === "play" || k === "loop" ? (n: string) => { said.add(n); } : () => {}) }) as GameAudio;
      const s = new Sim({ spec: { seed: 5, biome: "oldtown", job: "power", rules: [], line: 4, mix: 0, time: 0 }, ringer: "mara", weapons: [w], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: FLAT_STATS, foeHp: 4, foeDmg: 0, ranked: false, pool: [], kit: { builds: [plain(w)], bell: null, gadget: null, parts: [], guns: [] } } as unknown as ConstructorParameters<typeof Sim>[0]), q = new Sounds(a);
      s.foes = []; const g = s.zone.gathers[0]; s.x = s.px = g.x; s.y = s.py = g.y; for (let i = 0; i < 20; i++) { const o = s.landing(s.x + Math.cos(i) * (3 + i * 0.2), s.y + Math.sin(i) * (3 + i * 0.2)); s.addFoe("drifter", o.x, o.y, 3); }
      for (let i = 0; i < 150; i++) { s.hp = s.maxHp; s.step(NO_INPUT); q.events(s.ev, s); q.frame(s, 1 / 30); }
      for (const n of said) expect(real.resolve(n) || bank.sfx[n], `${w}: ${n}`).toBeTruthy(); const voice = [...said].filter((n) => n === w || ["icespray", "hosejet", "shellac", "stitch"].includes(n)).join(); expect(voice, w).not.toBe(""); expect(own.get(voice), w).toBeUndefined(); own.set(voice, w);
    }
  }, 60000);
});

describe("without web audio", () => {
  it("does nothing, quietly", async () => {
    const a = new GameAudio();
    a.unlock(); await a.load("nowhere/");
    a.play("nailer", { x: 1, y: 2 }); a.loop("fire", "f1", { x: 0, y: 0 }); a.listener(1, 1); a.music("zone"); a.setStir(3); a.setHidden(true);
    a.duck(0.5, 1); a.ambience("oldtown", "rain"); a.sting("victory"); a.stopLoop("f1"); a.stopLoops(); a.volumes.music = 2; a.suspend(); a.resume();
    expect(a.available).toBe(false);
    expect(a.volumes.music).toBe(1);
  });
});

describe("rules", () => {
  it("fades with distance", () => {
    expect(falloff(2, 4, 30)).toBe(1);
    expect(falloff(30, 4, 30)).toBe(0);
    expect(falloff(10, 4, 30)).toBeGreaterThan(falloff(20, 4, 30));
  });
  it("adds layers as the zone wakes, and thins them while hidden", () => {
    let last = -1;
    for (let s = 0; s <= 5; s++) { const g = layerGains(s, false); const sum = g[0] + g[1] + g[2] + g[3]; expect(sum).toBeGreaterThan(last); last = sum; }
    expect(layerGains(0, false).slice(1)).toEqual([0, 0, 0]);
    expect(layerGains(4, true)[2]).toBeLessThan(layerGains(4, false)[2]);
  });
  it("never repeats a variant back to back", () => {
    const a = new GameAudio(); a.setBank(bank);
    let p = "";
    for (let i = 0; i < 60; i++) { const n = a.resolve("nailer")!; expect(n).not.toBe(p); p = n; }
  });
  it("lets blasts carry further than steps", () => expect(ruleFor("blast").far).toBeGreaterThan(ruleFor("step_stone_hard").far));
});

// ---- a small stand-in for Web Audio that records what was started
class Param { value = 0; setTargetAtTime(v: number) { this.value = v; } setValueAtTime(v: number) { this.value = v; } cancelScheduledValues() {} }
class Node0 { gain = new Param(); pan = new Param(); frequency = new Param(); Q = new Param(); threshold = new Param(); knee = new Param(); ratio = new Param(); attack = new Param(); release = new Param(); type = ""; connect() {} disconnect() {} }
const started: Src[] = [];
class Src extends Node0 { buffer: unknown; loop = false; loopStart = 0; loopEnd = 0; playbackRate = new Param(); onended: (() => void) | null = null; args: number[] = []; stopped = false; start(...a: number[]) { this.args = a; started.push(this); } stop() { this.stopped = true; } }
const LEAD = 0.026; // as if this browser kept the encoder's lead-in
class Ctx {
  state = "suspended"; currentTime = 1; destination = {};
  createGain() { return new Node0(); } createStereoPanner() { return new Node0(); } createBiquadFilter() { return new Node0(); } createDynamicsCompressor() { return new Node0(); } createBufferSource() { return new Src(); }
  async resume() { this.state = "running"; } async suspend() { this.state = "suspended"; }
  decodeAudioData(_: ArrayBuffer, ok: (b: unknown) => void) { const d = new Float32Array(44100); d[Math.round((bank.cal + LEAD) * 44100)] = 0.8; ok({ sampleRate: 44100, getChannelData: () => d }); }
}
describe("with web audio", () => {
  afterEach(() => { vi.unstubAllGlobals(); started.length = 0; });
  const boot = async () => {
    vi.stubGlobal("AudioContext", Ctx);
    vi.stubGlobal("OfflineAudioContext", Ctx);
    vi.stubGlobal("fetch", async (u: string) => ({ ok: true, json: async () => bank, arrayBuffer: async () => new ArrayBuffer(8), url: u }));
    const a = new GameAudio();
    a.music("title"); a.loop("fire", "f1", { x: 0, y: 0 });
    a.unlock(); await a.load("assets/audio");
    await new Promise((r) => setTimeout(r, 5));
    return a;
  };
  it("starts what was asked for before the first tap", async () => {
    await boot();
    expect(started.filter((s) => s.loop).length).toBe(2);
  });
  it("corrects for the decoder's lead-in", async () => {
    const a = await boot(); started.length = 0;
    a.play("uitap");
    expect(started[0].args[1]).toBeCloseTo(bank.sfx.uitap[1] + LEAD, 3);
  });
  it("limits voices and drops far sounds", async () => {
    const a = await boot(); started.length = 0;
    a.play("step_stone_hard", { x: 60, y: 0 });
    expect(started.length).toBe(0);
    const c = (a as unknown as { ctx: Ctx }).ctx;
    for (let i = 0; i < 10; i++) { c.currentTime += 0.05; a.play("terminusbell"); }
    expect(started.filter((s) => !s.stopped).length).toBe(2);
  });
  it("starts all zone layers at one moment", async () => {
    const a = await boot(); started.length = 0;
    a.music("zone"); await new Promise((r) => setTimeout(r, 5));
    expect(started.length).toBe(4);
    expect(new Set(started.map((s) => s.args.join())).size).toBe(1);
    a.music("draft"); await new Promise((r) => setTimeout(r, 5));
    expect(started.length).toBe(5);
    expect(started.slice(0, 4).every((s) => s.stopped)).toBe(true);
  });
});
