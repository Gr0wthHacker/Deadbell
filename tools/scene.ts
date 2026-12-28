/** What a street sounds like, written down: plays a scene through the real sound code on a stand-in for Web Audio and keeps every node, wire and turn of a knob. art/audio/hear.py renders that to a WAV and measures it.
 *  Usage: npx vite-node tools/scene.ts SCENE OUT_DIR [seconds]   Scenes: fight (120 foes around a player who holds the trigger), calm, guns (each of the twenty in turn), hurt, rain, blast, boss:<id>, port, pinewood, galleria and the other areas
 *  GUN=repeater picks the gun, MUTE=music leaves the music out, FOES=120 */
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { GameAudio } from "../src/audio/audio";
import { Score } from "../src/audio/score";
import { FLAT_STATS } from "../src/core/contract";
import { DT, WEAPON_IDS, type FoeId, type WeaponId } from "../src/core/data";
import { plain } from "../src/core/parts";
import { NO_INPUT } from "../src/core/replay";
import { Sim } from "../src/core/sim";
import { Sounds } from "../src/play/sound";

const [scene = "fight", out = "/tmp/mix", secs = "14"] = process.argv.slice(2), DIR = join(__dirname, "../public/assets/audio"); mkdirSync(out, { recursive: true });
let now = 0, id = 0; const nodes: Record<string, unknown>[] = [], wires: [number, number | string, number][] = [], ends: [number, () => void][] = [];
class Knob { ev: (string | number)[][] = []; constructor(private v0: number) { this.ev.push(["v", v0, 0]); } get value() { return this.v0; } set value(v: number) { this.v0 = v; this.ev.push(["v", v, now]); } setValueAtTime(v: number, t: number) { this.ev.push(["v", v, t]); this.v0 = v; } linearRampToValueAtTime(v: number, t: number) { this.ev.push(["l", v, t]); } exponentialRampToValueAtTime(v: number, t: number) { this.ev.push(["e", v, t]); } setTargetAtTime(v: number, t: number, c: number) { this.ev.push(["t", v, t, c]); this.v0 = v; } cancelScheduledValues(t: number) { this.ev.push(["c", 0, t]); } cancelAndHoldAtTime(t: number) { this.ev.push(["c", 0, t]); } }
class N { id = id++; [k: string]: unknown; constructor(public kind: string, knobs: Record<string, number> = {}) { for (const k in knobs) this[k] = new Knob(knobs[k]); nodes.push(this as Record<string, unknown>); } connect(to: N | Knob | "out") { if (to instanceof Knob) return; wires.push([this.id, to === "out" ? "out" : (to as N).id, now]); return to; } disconnect() { for (let i = wires.length - 1; i >= 0; i--) if (wires[i][0] === this.id && wires[i][2] === now && !this.began) wires.splice(i, 1); } }
class Src extends N { onended: (() => void) | null = null; loop = false; loopStart = 0; loopEnd = 0; buffer: Buf | null = null; at = -1; from = 0; len = 1e9; stopAt = 1e9; start(t = 0, from = 0, len = 1e9) { this.at = Math.max(t, now); this.from = from; this.len = len; this.began = true; const d = this.kind === "osc" || this.loop ? 1e9 : Math.min(len, (this.buffer?.duration ?? 9) - from) / (this.playbackRate as Knob).value; ends.push([this.at + d, () => this.onended?.()]); } stop(t = 0) { this.stopAt = Math.min(this.stopAt, Math.max(t, now)); ends.push([this.stopAt, () => this.onended?.()]); } }
class Buf { name = ""; duration: number; private ch: Float32Array[]; constructor(public numberOfChannels: number, public length: number, public sampleRate: number, public file = "") { this.duration = length / sampleRate; this.ch = Array.from({ length: numberOfChannels }, () => new Float32Array(file ? 32000 : length)); if (file) this.ch[0][Math.round(0.1 * sampleRate)] = 0.8; } getChannelData(i: number) { return this.ch[i] ?? this.ch[0]; } copyToChannel(d: Float32Array, i: number) { this.ch[i].set(d); } save() { if (this.file || this.name) return; this.name = `buf${id++}.f32`; const all = new Float32Array(this.length * this.numberOfChannels); this.ch.forEach((c, i) => all.set(c, i * this.length)); writeFileSync(join(out, this.name), Buffer.from(all.buffer)); } }
class Ctx {
  state = "running"; destination = "out"; sampleRate = 32000; onstatechange = null; get currentTime() { return now; } async resume() { /* it runs */ } async suspend() { /* never */ }
  createGain() { return new N("gain", { gain: 1 }); } createStereoPanner() { return new N("pan", { pan: 0 }); } createBiquadFilter() { return new N("biquad", { frequency: 350, Q: 1, gain: 0 }); } createDynamicsCompressor() { return new N("comp", { threshold: -24, knee: 30, ratio: 12, attack: 0.003, release: 0.25 }); } createWaveShaper() { return new N("shape"); } createConvolver() { return new N("conv"); } createDelay() { return new N("delay", { delayTime: 0 }); } createOscillator() { return new Src("osc", { frequency: 440, detune: 0 }); } createBufferSource() { return new Src("buf", { playbackRate: 1, detune: 0 }); } createBuffer(c: number, n: number, r: number) { return new Buf(c, n, r); }
  async decodeAudioData(d: ArrayBuffer & { file?: string }) { return new Buf(1, 60 * 32000 * 5, 32000, d.file); }
}
const g = globalThis as unknown as Record<string, unknown>; g.AudioContext = Ctx; g.OfflineAudioContext = Ctx; g.fetch = async (u: string) => { const f = u.split("/").pop()!; return { ok: true, json: async () => JSON.parse(readFileSync(join(DIR, f), "utf8")), arrayBuffer: async () => Object.assign(new ArrayBuffer(8), { file: f }) }; };
const nap = () => new Promise((r) => setTimeout(r, 1));

async function main() {
  const areas = ["oldtown", "rows", "port", "switchyard", "pinewood", "galleria"], biome = areas.includes(scene) ? scene : "oldtown", boss = scene.startsWith("boss:") ? scene.slice(5) : "", gun = (process.env.GUN ?? "repeater") as WeaponId;
  const a = new GameAudio(); if (process.env.MUTE !== "music") a.score = new Score(); else a.volumes.music = 0; a.volumes.sfx = 0.9; a.volumes.amb = 0.9; if (process.env.SOFT) a.reduceLoud = true; await a.load("x/"); a.unlock();
  const s = new Sim({ spec: { seed: 5, biome, job: boss ? "boss" : "power", rules: scene === "rain" ? ["downpour"] : [], line: 14, mix: 0, time: 0 }, ringer: "mara", weapons: [gun, "crossbow"], bell: "hand", gadget: "firebomb", finds: [], level: 0, xp: 0, rerolls: 0, hp: 1, stats: FLAT_STATS, foeHp: 6, foeDmg: scene === "hurt" ? 1 : 0, ranked: false, pool: [], kit: { builds: [plain(gun), plain("crossbow")], bell: null, gadget: null, parts: [], guns: [] } } as unknown as ConstructorParameters<typeof Sim>[0]);
  const q = new Sounds(a); q.start(s); const at = s.zone.gathers[0]; s.x = s.px = at.x; s.y = s.py = at.y; s.foes = []; const put = (k: FoeId, d: number, w: number, st = 3) => { const o = s.landing(s.x + Math.cos(w) * d, s.y + Math.sin(w) * d); return s.addFoe(k, o.x, o.y, st); };
  if (scene === "fight" || scene === "hurt") { const mix: FoeId[] = ["drifter", "drifter", "drifter", "skitter", "drifter", "listener", "slab", "gob", "drifter", "skitter", "kettle", "stilt", "moth", "halves", "snuffer", "tether", "waxer", "wether"] as FoeId[]; for (let i = 0; i < Number(process.env.FOES ?? 120); i++) put(mix[i % mix.length], 3.5 + (i % 40) * 0.3, i * 2.4); }
  if (boss) put(boss as FoeId, 6, 0.4); const log: string[] = []; const say = a.play.bind(a); a.play = (n, o) => { log.push(`${now.toFixed(3)} ${n}`); say(n, o); };
  let max = 0, sum = 0, k = 0, i = 0; const T = Number(secs), hist: number[] = [];
  for (let n = 0; n < 40; n++) { now += 0.05; q.frame(s, 0.05); await nap(); }
  const t0 = now; for (; now < t0 + T; i++) {
    if (scene === "guns") { const w = WEAPON_IDS[Math.floor((now - t0) / 3.2) % 20]; if (s.kit.builds[0].a !== w) { s.kit.builds[0] = plain(w); s.wi = 0; s.sync(); s.ammo[0] = 3; s.reload = 0; s.fireCd = 0; s.foes = []; put("slab", 2, 0); } }
    if (scene === "blast" && i % 75 === 20) q.events([{ t: "blast", x: s.x + 3 + i * 0.08, y: s.y, k: "drum" }], s);
    if (scene !== "calm" && !areas.includes(scene) && scene !== "rain" && scene !== "blast") { if (s.hp < s.maxHp * 0.2 || scene !== "hurt") s.hp = scene === "hurt" ? s.maxHp * 0.2 : s.maxHp; } if (scene === "fight" && s.foes.length < 100 && i % 3 === 0) put(i % 2 ? "drifter" : "skitter", 11, i);
    const shoot = scene === "fight" || scene === "guns" || scene === "hurt" || boss; s.step(shoot ? { ...NO_INPUT, b: 1, aim: scene === "guns" ? 0 : (i * 0.02) % 6 } as typeof NO_INPUT : NO_INPUT); q.events(s.ev, s); q.frame(s, DT); now += DT; for (let j = ends.length - 1; j >= 0; j--) if (ends[j][0] <= now) { const [, f] = ends[j]; ends.splice(j, 1); f(); }
    const b = a.busy, l = (a as unknown as { loops: Map<string, unknown> }).loops.size; hist.push(b); max = Math.max(max, b + l); sum += b; k++; if (i % 6 === 0) await nap();
  }
  for (const n of nodes) { const b = n.buffer as Buf | null | undefined; if (b?.save) b.save(); }
  const clean = nodes.map((n) => { const o: Record<string, unknown> = { id: n.id, kind: n.kind }; for (const key in n) { const v = n[key]; if (v instanceof Knob) o[key] = v.ev; else if (key === "buffer" && v) { const b = v as Buf; o.buf = [b.file || b.name, b.numberOfChannels, b.length, b.sampleRate]; } else if (key === "curve" && v) o.curve = [...(v as Float32Array)]; else if (["loop", "loopStart", "loopEnd", "at", "from", "len", "stopAt", "type"].includes(key)) o[key] = v; } return o; });
  writeFileSync(join(out, "scene.json"), JSON.stringify({ t0, end: now, nodes: clean, wires })); writeFileSync(join(out, "log.txt"), log.join("\n")); console.log(scene, "voices mean", (sum / k).toFixed(1), "max with loops", max, "sources", clean.filter((n) => n.at !== undefined).length, "foes", s.foes.length); process.exit(0);
}
void main();
