import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { GameAudio, type MusicState, type Port } from "../src/audio/audio";
import { AMP, BELL_KINDS, BELL_RATE, Bells, CASTS, HZ, NAMES, casting, near, thirdOf, type BellKind } from "../src/audio/bells";
import { A7, AREAS, Am, Bb, C, Conductor, DM, Dm, DOWN, Eb, F, Gm, SONGS, Score, UP, chordOf, dangerOf, fit, inKey } from "../src/audio/score";
import { Bot, BOTS } from "../src/core/bot";
import type { JobId } from "../src/core/data";
import { Sim } from "../src/core/sim";
import { PARTS4 } from "../src/play/bosssound";
import { Sounds } from "../src/play/sound";
import { setup } from "./play_kit";

const bank = JSON.parse(readFileSync(join(__dirname, "../public/assets/audio/sfx.json"), "utf8")), CHORDS = { Dm, Bb, Gm, F, C, A7, Eb, Am, DM };
const seeded = (s: number) => () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
const calm = (o: Partial<MusicState> = {}): MusicState => ({ stir: 0, hunt: 0, hush: false, hidden: false, thin: 1, hurt: false, ...o });

// ---- Web Audio on paper: every node, every order it was given, and a clock that is moved by hand
class Param { ev: [string, number, number, number][] = []; private v = 1; get value() { return this.v; } set value(x: number) { this.v = x; this.ev.push(["set", x, -1, 0]); } setTargetAtTime(v: number, t: number, c: number) { this.ev.push(["to", v, t, c]); } setValueAtTime(v: number, t: number) { this.ev.push(["set", v, t, 0]); } linearRampToValueAtTime(v: number, t: number) { this.ev.push(["lin", v, t, 0]); } exponentialRampToValueAtTime(v: number, t: number) { this.ev.push(["exp", v, t, 0]); } cancelScheduledValues(t: number) { this.ev.push(["cut", 0, t, 0]); } }
class Nod { static live = new Set<Nod>(); gain = new Param(); pan = new Param(); frequency = new Param(); Q = new Param(); type = ""; on = 0; constructor(readonly kind: string) {} connect() { this.on++; Nod.live.add(this); } disconnect() { this.on = 0; Nod.live.delete(this); } }
class Src extends Nod { buffer: { duration: number } | null = null; loop = false; loopStart = 0; loopEnd = 0; playbackRate = new Param(); onended: (() => void) | null = null; from = -1; to = 1e9; done = false; start(t: number, _o = 0, d = 0) { this.from = t; if (!this.loop) this.to = Math.min(this.to, t + (d || this.buffer?.duration || 1e9) / (this.playbackRate.value || 1)); } stop(t: number) { this.to = Math.min(this.to, t); } }
class Ctx {
  currentTime = 0; state = "running"; sampleRate = 48000; src: Src[] = []; all = 0; private mk(k: string) { this.all++; return new Nod(k); }
  createGain() { return this.mk("gain"); } createStereoPanner() { return this.mk("pan"); } createBiquadFilter() { return this.mk("filter"); }
  createBufferSource() { const s = new Src("src"); this.src.push(s); return s; } createOscillator() { const s = new Src("osc"); this.src.push(s); return s; }
  createBuffer(_: number, n: number, r: number) { const d = new Float32Array(n); return { duration: n / r, getChannelData: () => d, copyToChannel: (x: Float32Array) => d.set(x) }; }
  get sounding() { return this.src.filter((s) => s.from <= this.currentTime && s.to > this.currentTime && s.kind === "src").length; }
  move(dt: number) { this.currentTime += dt; for (const s of this.src) if (!s.done && s.to <= this.currentTime) { s.done = true; s.onended?.(); } if (this.src.length > 400) this.src = this.src.filter((s) => !s.done); }
}
interface Log { what: string; at: number; v: number; vol?: number }
function stage(seed = 5) {
  const c = new Ctx(), log: Log[] = [], n = () => new Nod("bus") as unknown as AudioNode; Nod.live.clear();
  const p: Port = { ctx: c as unknown as AudioContext, music: n(), send: n(), bells: n(), ring: n(), place: () => [1, 0, 0.3], slice: (name) => { const q = bank.sfx[name] ?? bank.music[name]; return q ? { buf: { duration: 100, name } as unknown as AudioBuffer, start: q[1], dur: q[2], loop: !!q[3] } : null; } };
  const s = new Score(seeded(seed)); s.log = (what, at, v, vol) => log.push({ what, at, v, vol }); s.ready(p); s.stop(); let most = 0; while (s.bells!.cast()) { /* cast them all */ }
  const run = (sec: number, each?: (t: number) => void) => { const end = c.currentTime + sec; while (c.currentTime < end) { each?.(c.currentTime); s.tick(); c.move(0.08); most = Math.max(most, c.sounding); } };
  return { c, s, log, run, get most() { return most; } };
}
afterEach(() => vi.useRealTimers());

// ---- pitch, by measuring
function pitch(d: Float32Array, rate: number, f0: number, from = 0.15, sec = 0.9): number { // the strongest tone within a half step of f0, in cents from it
  const a = Math.floor(from * rate), n = Math.min(d.length - a, Math.floor(sec * rate)); let best = 0, at = 0; const lvl = (f: number) => { const w = (2 * Math.PI * f) / rate, k = 2 * Math.cos(w); let p = 0, q = 0; for (let i = 0; i < n; i++) { const x = d[a + i] * (0.5 - 0.5 * Math.cos((2 * Math.PI * i) / n)) + k * p - q; q = p; p = x; } return p * p + q * q - k * p * q; };
  for (let c = -60; c <= 60; c += 4) { const e = lvl(f0 * 2 ** (c / 1200)); if (e > best) { best = e; at = c; } } const mid = at; for (let c = mid - 4; c <= mid + 4; c += 0.5) { const e = lvl(f0 * 2 ** (c / 1200)); if (e > best) { best = e; at = c; } } return at;
}
const cast = (k: BellKind) => { const g = casting(k); let r = g.next(); while (!r.done) r = g.next(); return r.value; };

describe("bells", () => {
  it("ten of them, each in tune within 3 cents, none clips, each rings on and dies away", () => {
    expect(BELL_KINDS.length).toBe(10); const rows: string[] = [], ring: Partial<Record<BellKind, number>> = {};
    for (const k of BELL_KINDS) {
      const d = cast(k), q = CASTS[k], f = HZ(q.at), cents = pitch(d, BELL_RATE, f, 0.05, Math.min(0.9, q.sec * 0.4)); let pk = 0; for (const x of d) pk = Math.max(pk, Math.abs(x)); const rms = (a: number, b: number) => { let s = 0; const i = Math.floor(a * BELL_RATE), j = Math.floor(b * BELL_RATE); for (let x = i; x < j; x++) s += d[x] * d[x]; return 10 * Math.log10(s / (j - i) + 1e-12); };
      const parts = q.parts.filter((x) => x[1] > 0.15 && x[2] > 0.12 && x[0] < 4.5).map((x) => `${x[0]}:${pitch(d, BELL_RATE, f * x[0], 0.02, 0.4)}`), t60 = [...Array(75)].findIndex((_, i) => (i + 1.1) / 10 < q.sec && rms(i / 10, (i + 1) / 10) < rms(0, 0.1) - 40) / 10; ring[k] = t60 < 0 ? q.sec : t60;
      rows.push(`${k.padEnd(9)} note ${q.at} off ${cents} cents  peak ${pk.toFixed(2)}  first ${rms(0, 0.1).toFixed(1)} dB  down 40 dB after ${ring[k]!.toFixed(1)} s  partials ${parts.join(" ")}`);
      expect(Math.abs(cents), k).toBeLessThanOrEqual(3); expect(pk, k).toBeLessThan(0.9); expect(Math.abs(d[d.length - 1]), k).toBeLessThan(0.001); expect(rms(0, 0.1), k).toBeGreaterThan(rms(0.5, 0.6));
    }
    if (process.env.SCORE_DUMP) console.log(rows.join("\n")); expect(ring.hand!).toBeGreaterThan(2); expect(ring.big!).toBeGreaterThan(4.5); expect(ring.tin!).toBeLessThan(1.6);
  }, 60000);
  it("always rings a tone of the chord, never the one it just rang, and its third belongs to the key", () => {
    const b = new Bells({ ctx: {} } as Port); for (const [n, c] of Object.entries(CHORDS)) for (const k of BELL_KINDS) { let was = -1; for (let i = 0; i < 40; i++) { const m = b.walk(k, c); expect(c.tones, `${k} over ${n}: ${m}`).toContain(m % 12); expect(m).not.toBe(was); expect(m).toBeGreaterThanOrEqual(CASTS[k].lo); expect(m).toBeLessThanOrEqual(CASTS[k].hi); expect(c.scale.includes((m + thirdOf(m, c)) % 12) || c.tones.includes((m + thirdOf(m, c)) % 12), `${k} ${n} ${m}`).toBe(true); was = m; } }
  });
  it("every name the game uses leads to one, and a peal climbs", () => {
    for (const n of ["handbell", "tinalarm", "flarebell", "bigbell", "trambell", "terminusbell", "lastring", "peal_ring", "peal_chorus", "peal_full"]) expect(NAMES[n], n).toBeTruthy();
    const { c, s } = stage(), hit = () => { c.src = []; s.bell({ k: "peal_ring", vol: 1, rate: 1 }); return c.src.filter((q) => q.kind === "src").map((q) => q.playbackRate.value); }; const a = hit(); c.move(3); const b = hit(); for (let i = 1; i < a.length; i++) expect(a[i]).toBeGreaterThan(a[i - 1]); expect(b[0]).toBeGreaterThan(a[0]);
  });
});

describe("harmony", () => {
  it("keeps every written note inside the chord or its scale", () => {
    for (const [n, A] of Object.entries(AREAS)) for (const c of SONGS.zone.chords) for (const x of A.cells) for (const [t, m] of x) { const s = t % 1 === 0, q = fit(m, c, s, A.lo, A.hi); expect((s ? c.tones : c.scale).includes(q % 12), `${n} ${m} ${q}`).toBe(true); }
    expect(near(74, Eb, 60, 84)).toBe(75);
  });
  it("gives kill runs five rising notes that fit", () => { let last = 0; for (let i = 0; i < 15; i++) { const f = inKey(i); expect(f).toBeGreaterThan(last); last = f; } expect(inKey(0)).toBeGreaterThan(380); });
  it("has chords for the whole of each song, and layers that are as long as it is", () => {
    for (const s of Object.values(SONGS)) expect(s.chords.length * s.per).toBe(s.beats); const len = (n: string) => bank.music[n][2] as number, L = (k: keyof typeof SONGS) => (SONGS[k].beats * 60) / SONGS[k].bpm;
    for (const n of ["zone_drone", "zone_pulse", "zone_perc", "zone_full", "area_rows", "area_port", "area_switchyard", "area_pinewood", "area_galleria"]) expect(len(n), n).toBeCloseTo(L("zone"), 5); for (const n of ["rows", "port", "switchyard", "pinewood", "galleria"]) expect(len(`perc_${n}`) * 2, n).toBeCloseTo(L("zone"), 5);
    expect(len("depot")).toBeCloseTo(L("depot"), 5); expect(len("title")).toBeCloseTo(L("title"), 5); expect(len("boss")).toBeCloseTo(L("boss"), 4); expect(len("boss_more")).toBe(len("boss")); expect(chordOf(SONGS.zone, 63)).toBe(A7); expect(chordOf(SONGS.zone, 64)).toBe(Dm);
  });
});

describe("danger", () => {
  it("rises with who is on you, less with the street, and is nothing while you creep", () => {
    expect(dangerOf(calm({ hush: true, stir: 4 }))).toBe(0); expect(dangerOf(calm({ stir: 5 }))).toBeLessThan(UP[3]); expect(dangerOf(calm({ stir: 2, hunt: 1 }))).toBeGreaterThan(UP[4]); expect(dangerOf(calm({ stir: 1, hunt: 0.5 }))).toBeGreaterThan(UP[3]); expect(dangerOf(calm({ hunt: 1, thin: 0.12 }))).toBeLessThan(DOWN[1]);
    let l = -1; for (let h = 0; h <= 12; h++) { const d = dangerOf(calm({ hunt: h / 12, stir: 2 })); expect(d).toBeGreaterThan(l); l = d; }
  });
  /** a stop on paper: 80 bpm, looked at every 80 ms */
  const ride = (curve: (t: number) => MusicState, sec: number, seed = 3) => { const c = new Conductor(seeded(seed)), out: { b: number; l: number }[] = []; let was = c.level as number; for (let t = 0; t < sec; t += 0.08) { const b = Math.floor((t + 0.1) / 0.75) + 1; c.beat(b, dangerOf(curve(t)), 0.08); if (c.level !== was) { out.push({ b, l: c.level }); was = c.level; } } return { out, c }; };
  it("does not flicker when danger shakes around a step", () => {
    const r = seeded(9); for (const h of [0.2, 0.3, 0.42, 0.5, 0.75, 0.83, 0.92]) { const { out } = ride(() => calm({ stir: 2.2, hunt: Math.max(0, Math.round((h + (r() - 0.5) * 0.25) * 12) / 12) }), 240); expect(out.length, `around ${h}: ${JSON.stringify(out)}`).toBeLessThanOrEqual(5); }
  });
  it("goes up on the next beat, comes down on a bar line and not within two bars", () => {
    const { out } = ride((t) => { const p = t % 40; return calm({ stir: Math.min(5, t / 50), hunt: p > 12 && p < 24 ? 1 : p > 24 && p < 30 ? 0.4 : 0 }); }, 240); expect(out.length).toBeGreaterThan(10); let at = -99, l = 1; for (const q of out) { if (q.l < l) { expect(q.b % 4).toBe(0); expect(q.b - at).toBeGreaterThanOrEqual(8); } l = q.l; at = q.b; }
    const first = out.find((q) => q.l >= 3)!; expect(first.b * 0.75 - 12).toBeLessThan(2.4); // a crowd is in the music within about two seconds
  });
  it("a long fight is set out anew instead of standing still", () => { const c = new Conductor(seeded(4)), t = new Set<string>(); for (let b = 0; b < 160; b++) { c.beat(b, 1, 0.75); if (b > 8) t.add(c.gains(false, false, []).map((x) => x.toFixed(2)).join()); } expect(t.size).toBeGreaterThanOrEqual(3); });
});

/** a four-minute stop: creeping, looking round, a chase, a horde with its warning, the release, and so on to the tram */
export const STOP = (t: number): MusicState => { const p = t % 80; return calm({ stir: Math.min(5, t / 45), hush: p < 12, hunt: p < 12 ? 0 : p < 24 ? 0.08 : p < 38 ? 0.5 : p < 58 ? 1 : 0, thin: p >= 58 && p < 66 ? 0.12 : 1, hurt: p > 50 && p < 57 }); };
const onBeat = (t: number, t0: number, spb: number) => Math.abs((t - t0) / spb - Math.round((t - t0) / spb)) < 1e-4;
describe("a real street", () => {
  /** the whole engine on paper, a bot at the stick, and the clock moved a frame at a time */
  const live = async (job: JobId, line: number, sec: number, hp = false) => {
    const c = new Ctx(), files = { ok: true, json: async () => bank, arrayBuffer: async () => new ArrayBuffer(8) }; Object.assign(c, { destination: {}, resume: async () => {}, suspend: async () => {}, createDynamicsCompressor: () => Object.assign(new Nod("comp"), { threshold: new Param(), knee: new Param(), ratio: new Param(), attack: new Param(), release: new Param() }), decodeAudioData: (_: ArrayBuffer, ok: (b: unknown) => void) => ok({ duration: 999, sampleRate: 44100, getChannelData: () => new Float32Array(4410) }) });
    vi.stubGlobal("AudioContext", function () { return c; }); vi.stubGlobal("OfflineAudioContext", function () { return c; }); vi.stubGlobal("fetch", async () => files);
    const a = new GameAudio(), log: Log[] = [], score = new Score(seeded(3)); a.score = score; score.log = (what, at, v, vol) => log.push({ what, at, v, vol }); await a.load("x"); a.unlock(); score.stop(); while (score.bells!.cast()) { /* all of them */ }
    const s = new Sim(setup(77, job, [], { foeDmg: hp ? 0.05 : 0.4, bell: "hand" }, line)), b = new Bot(BOTS[1], 5), q = new Sounds(a), levels = new Set<number>(); a.music("title"); let most = 0, held = false; q.start(s); const settle = () => new Promise((r) => setTimeout(r, 0)); for (let i = 0; i < 8; i++) { await settle(); score.tick(); c.move(0.08); }
    for (let i = 0; i < sec * 30 && !s.over; i++) { if (s.held !== held) { held = !!s.held; a.music(held ? "draft" : s.foes.some((f) => f.d.boss && f.st > 0) || job === "boss" ? "boss" : "zone"); } const o = { ...b.input(s) }; if (hp) s.hp = s.maxHp; s.step(o); q.events(s.ev, s); q.frame(s, 1 / 30); if (i % 3 === 0) score.tick(); if (i % 30 === 0) await settle(); c.move(1 / 30); levels.add(score.con.level); most = Math.max(most, score.busy); }
    vi.unstubAllGlobals(); return { log, levels, most, score, s, c, a };
  };
  it("is followed by the music from its first step to its last, on the beat, and every bell is in the key", async () => {
    const { log, levels, most, s } = await live("power", 9, 150); expect(s.t).toBeGreaterThan(30); const at = log.filter((l) => l.what.startsWith("song:zone")); expect(at.length).toBe(1); expect([...levels].length, [...levels].join()).toBeGreaterThanOrEqual(3); expect(most).toBeLessThanOrEqual(13);
    const g = log.filter((l) => l.what.startsWith("gain:zone_") || l.what.startsWith("gain:area") || l.what.startsWith("gain:perc")); for (const l of g) expect(onBeat(l.at, at[0].at, 0.75), l.what).toBe(true); const n = log.filter((l) => l.what.startsWith("level:")).length; expect(n / (s.t / 60), "changes a minute").toBeLessThan(16);
    const r = log.filter((l) => l.what.startsWith("ring:")); expect(r.length).toBeGreaterThan(3); for (const l of r) if (l.at > at[0].at) expect(chordOf(SONGS.zone, (l.at - at[0].at) / 0.75 + 0.02).tones, l.what).toContain(l.v % 12); if (process.env.SCORE_DUMP) console.log(`street: ${s.t.toFixed(0)} s, ${n} changes of level, ${r.length} blows of a bell, ${log.filter((l) => l.what.startsWith("note:")).length} live notes, at most ${most} of them at once`);
  }, 90000);
  it("gives a boss its own player, and more music with each part of the fight", async () => {
    const { log, s, score } = await live("boss", 5, 60, true); expect(log.some((l) => l.what === "song:boss"), JSON.stringify(log.slice(0, 5))).toBe(true); const f = s.foes.find((q) => q.d.boss)!; expect(f).toBeTruthy(); if (PARTS4[f.k]) expect(log.filter((l) => l.what.startsWith("note:") || l.what.startsWith("cast:")).length, f.k).toBeGreaterThan(10); const k = log.filter((l) => l.what === "gain:boss_more").length; score.phase(2); for (let i = 0; i < 40; i++) score.tick(); expect(k).toBeGreaterThan(0);
  }, 90000);
});
describe("the score as it plays", () => {
  it("changes layers only on beats, in every area, for four minutes, and never sounds more than 24 of its own", () => {
    for (const area of Object.keys(AREAS)) {
      const q = stage(11), { s, log, run, c } = q; s.mode("zone", area); let was = ""; run(240, (t) => { const st = STOP(t), k = JSON.stringify(st); if (k !== was) { was = k; s.level(st); } });
      const t0 = log.find((l) => l.what === `song:zone:${area}`)!.at, g = log.filter((l) => l.what.startsWith("gain:")); expect(g.length, area).toBeGreaterThan(20); for (const l of g) expect(onBeat(l.at, t0, 0.75), `${area} ${l.what} ${l.at}`).toBe(true); expect(log.some((l) => l.what === `gain:${area === "oldtown" ? "zone_pulse" : `area_${area}`}`)).toBe(true);
      const levels = new Set(log.filter((l) => l.what.startsWith("level:")).map((l) => l.what)); for (const n of [0, 1, 3, 4]) expect(levels.has(`level:${n}`), `${area} level ${n}`).toBe(true); expect(q.most, area).toBeLessThanOrEqual(24); expect(log.filter((l) => l.what === "release").length).toBe(3);
      expect(c.src.filter((x) => x.done && x.on > 0).length, "everything that ended is unplugged").toBe(0);
    }
  }, 60000);
  it("leaves room: nothing but breath while you creep, and only the warm chord after a crowd", () => {
    const { s, log, run } = stage(21); s.mode("zone", "rows"); run(30, (t) => s.level(calm({ hush: t > 4, stir: 1 }))); const quiet = log.filter((l) => l.what.startsWith("note:") && l.at > 9); expect(quiet.length).toBeLessThan(14); for (const n of quiet) expect(["note:piano", "note:choir", "note:cello"]).toContain(n.what); const now = (n: string) => log.filter((l) => l.what === `gain:${n}`).at(-1)?.v ?? 0; expect(now("area_rows")).toBe(0); expect(now("perc_rows")).toBe(0); expect(now("zone_drone")).toBeLessThan(0.5);
    log.length = 0; s.level(calm({ hunt: 1, stir: 3 })); run(12); expect(now("perc_rows")).toBeGreaterThan(0.2); s.level(calm({ stir: 3, thin: 0.12 })); run(8); const r = log.find((l) => l.what === "release")!.at, after = log.filter((l) => l.what.startsWith("note:") && l.at > r + 0.5); expect(log.filter((l) => l.what === "note:choir" && l.at >= r && l.at < r + 0.5).length).toBe(4); for (const n of after) expect(["note:choir", "note:cello"]).toContain(n.what);
  });
  it("hands over on a beat: street to boss, boss to street, street to the end, and nothing is cut", () => {
    const { s, log, run, c } = stage(31); s.mode("title"); run(9); s.mode("zone", "port"); run(20); s.mode("boss"); run(25); s.phase(1); run(8); s.phase(2); run(8); s.mode("zone", "port"); run(15); s.mode("none"); s.sting("victory"); run(9); s.mode("depot"); run(10); s.mode("title"); run(10);
    const songs = log.filter((l) => l.what.startsWith("song:")), bpm: Record<string, number> = { title: 72, depot: 72, zone: 80, boss: 132 }; expect(songs.map((l) => l.what.split(":")[1])).toEqual(["title", "zone", "boss", "zone", "depot", "title"]);
    for (let i = 1; i < songs.length; i++) { const a = songs[i - 1], b = songs[i]; if (b.what === "song:depot") continue; expect(onBeat(b.at, a.at, 60 / bpm[a.what.split(":")[1]]), `${a.what} to ${b.what}`).toBe(true); } const end = log.find((l) => l.what.startsWith("sting"))!; expect(onBeat(end.at, songs[3].at, 0.75)).toBe(true);
    const more = log.filter((l) => l.what === "gain:boss_more").map((l) => l.v); expect(more[0]).toBe(0); expect(more).toContain(0.5); expect(more).toContain(0.9); for (const x of c.src.filter((q) => q.loop && q.done)) expect(x.to - x.from).toBeGreaterThan(1);
    expect(s.songTime()).toBe(-1);
  });
  it("fades what it stops: every layer is asked down to nothing before it ends", () => { const { s, run, c } = stage(41), gains: Nod[] = []; const mk = c.createGain.bind(c); c.createGain = () => { const g = mk(); gains.push(g); return g; }; s.mode("zone", "oldtown"); run(12, () => s.level(calm({ hunt: 1, stir: 3 }))); const live = c.src.filter((x) => x.loop); expect(live.length).toBe(4); s.mode("boss"); run(4); expect(live.every((x) => x.done)).toBe(true); expect(gains.filter((g) => { const e = g.gain.ev.at(-1)!; return e[0] === "to" && e[1] === 0 && e[3] > 0; }).length).toBeGreaterThanOrEqual(4); });
  it("does not play the same tune twice over", () => {
    const tune = (seed: number) => { const { s, log, run } = stage(seed); s.mode("zone", "galleria"); run(200, () => s.level(calm({ stir: 0.6 }))); return log.filter((l) => l.what === "note:vibes" || l.what === "note:tine").map((l) => [l.at, l.v] as const); }; const a = tune(7), b = tune(8); expect(a.length).toBeGreaterThan(25); expect(JSON.stringify(a)).not.toBe(JSON.stringify(b));
    const pass = (i: number) => a.filter(([t]) => t >= i * 48 && t < (i + 1) * 48).map(([t, m]) => `${((t % 48) / 0.75).toFixed(0)}:${m}`); for (let i = 1; i < 4; i++) { const x = pass(i), y = new Set(pass(i - 1)); expect(x.filter((q) => y.has(q)).length / x.length, `pass ${i}`).toBeLessThan(0.5); }
  });
  it("rings a bell in the street on the beat, on the chord, up and down, until it stops, and the band leans back", () => {
    const { s, log, run, c } = stage(51); s.mode("zone", "oldtown"); run(10, () => s.level(calm({ stir: 2.5 }))); const t = c.currentTime, bells = [{ id: 1, b: "hand", x: 3, y: 0, until: t + 6, small: false }], sim = { t, bells }; s.bell({ k: "handbell", x: 3, y: 0, vol: 1, rate: 1 }); const lean = log.length; run(7, (now) => { sim.t = now; if (now > t + 6) sim.bells = []; s.frame(sim); });
    const r = log.filter((l) => l.what === "ring:hand" && l.at > t + 0.05), t0 = log.find((l) => l.what.startsWith("song:"))!.at; expect(r.length).toBeGreaterThanOrEqual(6); for (const q of r) { expect(onBeat(q.at, t0, 0.75)).toBe(true); expect(chordOf(SONGS.zone, (q.at - t0) / 0.75 + 0.02).tones).toContain(q.v % 12); } for (let i = 1; i < r.length; i++) expect(r[i].v).not.toBe(r[i - 1].v); expect(new Set(r.map((q) => q.v)).size).toBeGreaterThan(2);
    expect(log.slice(lean).some((l) => l.what === "gain:zone_pulse" && l.v < 0.7)).toBe(true); expect([0.95, 0.285]).toContain(+log.filter((l) => l.what === "gain:zone_pulse").at(-1)!.v.toFixed(3));
  });
  it("answers from the menus, holds its breath for a card, and waits for a file that is not there yet", () => {
    const { s, log, run } = stage(61); s.mode("depot"); run(4); for (const k of ["join", "lord", "best"]) { expect(s.answer(`answer:${k}`)).toBe(true); run(4); expect(log.some((l) => l.what === `answer:${k}`), k).toBe(true); } s.answer("answer:line"); run(9); expect(log.filter((l) => l.what === "gain:depot").map((l) => Math.round(l.v))).toEqual([1, 0, 1]); expect(s.answer("buy")).toBe(false);
    s.mode("zone", "pinewood"); run(6); const n = log.filter((l) => l.what.startsWith("song:")).length; s.mode("draft"); run(8); s.mode("zone", "pinewood"); run(4); expect(log.filter((l) => l.what.startsWith("song:")).length, "a card does not start the music over").toBe(n);
  });
  it("writes one stop down for the checker", () => { if (!process.env.SCORE_DUMP) return; for (const k of BELL_KINDS) writeFileSync(join(process.env.SCORE_DUMP, `bell_${k}.f32`), Buffer.from(cast(k).buffer)); writeFileSync(join(process.env.SCORE_DUMP, "bells.json"), JSON.stringify({ rate: BELL_RATE, at: Object.fromEntries(BELL_KINDS.map((k) => [k, CASTS[k].at])), third: Object.fromEntries(BELL_KINDS.map((k) => [k, [CASTS[k].third[0] * AMP[k]!, CASTS[k].third[1]]])) })); for (const area of Object.keys(AREAS)) { const { s, log, run } = stage(11); s.mode("zone", area); const sim = { t: 0, bells: [] as { id: number; b: string; x: number; y: number; until: number; small: boolean }[] }; let n = 0; run(240, (t) => { s.level(STOP(t)); sim.t = t; sim.bells = sim.bells.filter((q) => q.until > t); if (t > 26 + n * 19) { const b = ["hand", "flare", "musicbox", "tin", "siren"][n++ % 5]; sim.bells.push({ id: n, b, x: 3, y: 0, until: t + 6, small: false }); s.bell({ k: b === "hand" ? "handbell" : b === "tin" ? "tinalarm" : b === "flare" ? "flarebell" : b, x: 3, y: 0, vol: 1, rate: 1 }); } s.frame(sim); }); writeFileSync(join(process.env.SCORE_DUMP, `stop_${area}.json`), JSON.stringify(log)); } for (const [n, st] of [["calm", calm({ stir: 0.8 })], ["fight", calm({ stir: 3, hunt: 1 })]] as const) { const { s, log, run } = stage(11); s.mode("zone", "rows"); run(240, () => s.level(st)); writeFileSync(join(process.env.SCORE_DUMP, `stop_rows-${n}.json`), JSON.stringify(log)); } });
});
