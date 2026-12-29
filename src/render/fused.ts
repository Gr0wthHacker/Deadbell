/** Fused guns: every pair of guns welded together is one new model with parts that move. See art/FUSED.md for the words used in public/assets/fused.json.
 *  fusedOf(build) is the only question anyone asks: the model when it is here, or null, and then the pair is drawn the old way, one gun on the side of the other. Asking also sends for it.
 *  Nothing here is made while a frame is drawn. */
import * as THREE from "three";
import type { WeaponId } from "../core/data";
import { HYBRIDS, type Build, type PartId } from "../core/parts";
import { BEATS, rackAt } from "../play/beats";
import { packed } from "./bytes";
import type { Fx, Glows } from "./fx";
import { HOLDS, type Grip, type HoldDef } from "./holds";
import { Pack, type PackJson } from "./pack";

type V3 = [number, number, number];
export interface MoveJson { kind: string; axis?: string | V3; idle?: number; fire?: number; by?: V3; back?: number; angle?: number; time?: number; when?: string; size?: number; also?: MoveJson }
export interface FxJson { kind: string; at: V3; to?: V3; when?: string; col?: string; n?: number }
export interface FusedJson extends Omit<Partial<HoldDef>, "R" | "L"> { n: string; parts: ({ n: string; at: V3 } & MoveJson)[]; muzzle: V3 | V3[]; R?: Partial<Grip>; L?: Partial<Grip>; junk?: V3[]; flash?: { kind: string; col?: string; size?: number }; fx?: FxJson[]; /** models of its own for what it sends into the street: the name of the piece in the kit, and the model that takes its place */ loose?: Record<string, string>; /** the color of the line that goes out: lash, rope, wire, thread, water, cold */ line?: string }
/** fused.json as art/fuse.py writes it, or as tools/pack64.mjs leaves it: only which file each pair is in */
export interface FusedIndex { meshes?: PackJson["meshes"]; guns?: Record<string, FusedJson>; files?: Record<string, string> }
/** one gun in its own file */
interface FusedFile { g: FusedJson; meshes: PackJson["meshes"]; /** the lighter model for the ground */ low?: string; bytes: number; b: string }
/** every model a gun has, in the order they are made ready */
const models = (g: FusedJson, low?: string): string[] => [...new Set([g.n, ...g.parts.map((p) => p.n), ...Object.values(g.loose ?? {}), ...(low ? [low] : [])])];

/** how junk looks lying in the street: a model from the kit and its size. On a plain gun it is two fifths of that */
export const JUNK: Record<PartId, [string, number]> = { saw: ["sawblade", 1.9], battery: ["cell", 0.55], petrol: ["g_firebomb", 1.3], spring: ["spool", 0.42], magnet: ["gas_valve", 0.42], frost: ["tank", 0.24], nails: ["g_caltrops", 1.1], fireworks: ["bell_flare", 1.2], pillow: ["sofa", 0.3], dice: ["crate", 0.42], mirror: ["dish", 0.4], clock: ["bell_tin", 1.2], chain: ["cable_pole", 0.16], soap: ["cache_scrap", 0.4], glue: ["g_smoke", 1.1], paint: ["barrel", 0.42], honey: ["plant_pot", 0.6], foghorn: ["bell_siren", 1.1], scope: ["radio_set", 0.6], flywheel: ["spool", 0.5], piggy: ["mailbox", 0.4], fangs: ["g_medkit", 0.7], balloon: ["lamp_street", 0.16], anvil: ["quay_bollard", 0.6], boomerang: ["g_mine", 0.9], disco: ["bigbell", 0.18], candle: ["campfire", 0.45], vane: ["antenna", 0.3], ivy: ["plant_pot", 0.7], domino: ["bookshelf", 0.25] };

const enum K { spin, slide, swing, step, open, pull, drop, beat, lag, tick, lash }
const KIND: Record<string, K> = { spin: K.spin, slide: K.slide, swing: K.swing, step: K.step, open: K.open, pull: K.pull, drop: K.drop, beat: K.beat, lag: K.lag, tick: K.tick, lash: K.lash };
export const MOVES = Object.keys(KIND), FX_KINDS = ["arc", "spark", "flame", "smoke", "steam", "frost", "ember", "glow", "drip"], FX_WHEN = ["always", "fire", "reload", "hot"], FLASHES = ["star", "bloom", "fan", "spit", "ring", "none"];
interface Move { k: K; ax: THREE.Vector3; by: THREE.Vector3; a: number; b: number; reload: boolean }
interface Part { at: THREE.Vector3; m: Move[] }
interface Puff { k: string; at: THREE.Vector3; to: THREE.Vector3; when: string; col: number; n: number }
/** A gun that is here, worked out once so that drawing it only reads */
export interface Fused { pair: string; body: WeaponId; info: FusedJson; hold: HoldDef; pack: Pack; /** the body, then its parts */ names: string[]; /** its own models for what it sends out, by the name of the kit's piece they stand for */ loose: Record<string, string>; /** one still, light model of all of it, for the ground. Not there where the pack was not cut */ low: string | null; /** the color of its line, or -1: as the plain gun has it */ line: number; parts: Part[]; muzzle: V3[]; junk: V3[]; fx: Puff[]; flash: { kind: string; col: number; size: number }; /** from end to end, m, how high it is, and its middle */ len: number; high: number; mid: THREE.Vector3; /** when a part opens, comes out, goes in and shuts, through a reload */ out: number; in_: number; shut: number; /** the last frame that asked for it */ used: number; lords: Map<string, string[]> }

const AXES: Record<string, V3> = { x: [1, 0, 0], y: [0, 1, 0], z: [0, 0, 1], "-x": [-1, 0, 0], "-y": [0, -1, 0], "-z": [0, 0, -1] }, hex = (s: string | undefined, or: number) => (s ? parseInt(s.replace("#", "").slice(0, 6), 16) : or), v = (a: V3 | undefined) => new THREE.Vector3(...(a ?? [0, 0, 0]));
const movesOf = (q: MoveJson): Move[] => [...(q.kind in KIND ? [{ k: KIND[q.kind], ax: v(typeof q.axis === "string" ? AXES[q.axis] ?? AXES.y : q.axis ?? AXES.y).normalize(), by: v(q.by), a: q.kind === "spin" ? q.idle ?? 0 : q.kind === "beat" ? q.size ?? 0.05 : q.angle ?? 0, b: q.kind === "spin" ? q.fire ?? q.idle ?? 0 : q.back ?? q.time ?? 0.15, reload: q.when === "reload" }] : []), ...(q.also ? movesOf(q.also) : [])];
const WITH: Record<string, string> = Object.fromEntries(HYBRIDS.map((q) => [q.id, q.body]));
/** the gun whose body it keeps, with whatever the pair says for itself laid over it */
export function holdOf(body: WeaponId, q: FusedJson): HoldDef { let h = HOLDS[body]; if (q.butt && !h.butt) { /* it has grown a stock: it goes to the shoulder and not before the chin */ const k = HOLDS.repeater; h = { ...h, aim: k.aim, low: k.low, run: k.run, load: k.load, blade: k.blade, lean: k.lean, elbowR: k.elbowR, elbowL: k.elbowL, heavy: k.heavy, freeRun: false }; } const o: HoldDef = { ...h, R: { ...h.R, ...q.R }, L: { ...h.L, ...q.L } }; for (const k of ["s", "sight", "butt", "mag", "off", "act", "back", "item", "turn", "load"] as const) if (q[k] !== undefined) (o as unknown as Record<string, unknown>)[k] = q[k]; return o; }
/** the back and the top of it, thinned to one point in every few centimeters: what could end up in a face */
function nearFace(pack: Pack, info: FusedJson): Float64Array { const seen = new Map<number, number[]>(), C = 0.035; for (const p of [{ n: info.n, at: [0, 0, 0] }, ...info.parts]) { const a = pack.geometry(p.n).getAttribute("position").array as Float32Array; for (let i = 0; i < a.length; i += 3) { const x = a[i] + p.at[0], y = a[i + 1] + p.at[1], z = a[i + 2] + p.at[2]; if (y < -0.12 || z > 0.42) continue; const k = (Math.round(x / C) + 64) * 65536 + (Math.round(y / C) + 64) * 256 + Math.round(z / C) + 64; const was = seen.get(k); if (!was) seen.set(k, [x, y, z]); else if (y > was[1]) { was[0] = x; was[1] = y; was[2] = z; } } } return Float64Array.from([...seen.values()].flat()); }
export function fuse(pair: string, info: FusedJson, pack: Pack, low: string | null = null): Fused {
  const body = WITH[pair] as WeaponId, B = BEATS[body].reload, at = (w: string[], or: number, last = false) => (last ? [...B].reverse() : B).find((q) => w.includes(q.what))?.at ?? or, box = new THREE.Box3(), names = [info.n, ...info.parts.map((p) => p.n)], q = new THREE.Vector3();
  names.forEach((n, i) => { const m = pack.info(n), o = i ? info.parts[i - 1].at : [0, 0, 0]; box.expandByPoint(q.set(m.min[0] + o[0], m.min[1] + o[1], m.min[2] + o[2])); box.expandByPoint(q.set(m.max[0] + o[0], m.max[1] + o[1], m.max[2] + o[2])); }); const size = box.getSize(new THREE.Vector3());
  const hold = holdOf(body, info); hold.skull = nearFace(pack, info); return { pair, body, info, hold, pack, names, loose: { ...info.loose }, low, line: hex(info.line, -1), parts: info.parts.map((p) => ({ at: v(p.at), m: movesOf(p) })), muzzle: (Array.isArray(info.muzzle[0]) ? info.muzzle : [info.muzzle]) as V3[], junk: info.junk?.length ? info.junk : [[-0.065, 0, 0.12], [0.065, 0, 0.25], [-0.065, 0, 0.38], [0.065, 0, 0.5]], fx: (info.fx ?? []).map((f) => ({ k: f.kind, at: v(f.at), to: v(f.to ?? f.at), when: f.when ?? "always", col: hex(f.col, 0xffd8a0), n: f.n ?? 4 })), flash: { kind: info.flash?.kind ?? "star", col: hex(info.flash?.col, 0xffe0a0), size: info.flash?.size ?? 0.4 }, len: Math.max(size.x, size.y, size.z), high: size.y, mid: box.getCenter(new THREE.Vector3()), out: at(["out"], 0.16), in_: at(["in", "pour"], 0.6, true), shut: at(["close"], 0.88, true), used: 0, lords: new Map() };
}
/** its models in the paint of a Lord set */
export function lordNames(f: Fused, finish: string): string[] { if (!finish) return f.names; let n = f.lords.get(finish); if (!n) f.lords.set(finish, (n = f.names.map((q) => `${q}@${finish}`))); return n; }

/** how many guns are kept ready, and how long one nobody asks for stays, in frames */
const KEEP = 10, LINGER = 240;
/** Which pairs have a model, and the models that are here. One file for each gun, fetched when someone asks for it; a whole .bin where the pack was not cut, as on the dev server */
export class FusedStore {
  private known: Record<string, string> = {}; private plain: FusedIndex | null = null; private bin: Promise<ArrayBuffer> | null = null; private here = new Map<string, Fused>(); private raw: { pair: string; g: FusedJson; pack: Pack; low?: string; i: number }[] = []; private asked = new Map<string, number>(); private frame = 1; private byGuns: Record<string, Record<string, string>> = {}; private begun: Promise<void> | null = null; private calls: (() => void)[] = [];
  /** called with a gun that is let go, so whoever made copies of it can drop them too */ onGone = new Set<(f: Fused) => void>();
  constructor(private base = "assets/fused") {}
  /** Fetches the list. Not before home is up: nothing needs it to start */
  load(base = this.base): Promise<void> { this.base = base; return (this.begun ??= fetch(`${base}.json`).then(async (r) => { if (r.ok) this.know((await r.json()) as FusedIndex); }).catch(() => { this.begun = null; })); }
  /** the list itself. bin: the whole pack, for tools and tests */
  know(j: FusedIndex, bin?: ArrayBuffer) {
    this.clear(); this.plain = j.files ? null : j; this.known = j.files ?? Object.fromEntries(Object.keys(j.guns ?? {}).map((k) => [k, ""])); this.byGuns = {}; this.bin = bin ? Promise.resolve(bin) : null; this.begun ??= Promise.resolve();
    for (const id in this.known) { if (!WITH[id]) { delete this.known[id]; continue; } const [a, b] = id.split("+"); (this.byGuns[a] ??= {})[b] = id; (this.byGuns[b] ??= {})[a] = id; } for (const f of this.calls) f();
    if (bin) for (const id in this.known) this.raw.push(this.cut(id, bin));
  }
  /** calls back when a gun has come, for what is only drawn once */
  onCome(f: () => void) { this.calls.push(f); }
  get pairs(): string[] { return Object.keys(this.known); }
  /** the pair these two make, when it has a model at all */
  pair(a: string, b: string | null | undefined): string | null { return b ? this.byGuns[a]?.[b] ?? null : null; }
  get(pair: string | null): Fused | null { if (!pair) return null; const f = this.here.get(pair); if (f) { f.used = this.frame; return f; } this.want(pair); return null; }
  private want(pair: string) { const t = this.asked.get(pair); if (t !== undefined && this.frame < t) return; this.asked.set(pair, Infinity); this.fetch(pair).then((q) => { this.raw.push(q); }).catch(() => { this.asked.set(pair, this.frame + 600); /* asked for again a while later */ }); }
  private cut(pair: string, bin: ArrayBuffer) { const g = this.plain!.guns![pair], meshes: PackJson["meshes"] = {}; for (const n of models(g)) meshes[n] = this.plain!.meshes![n]; this.asked.set(pair, Infinity); return { pair, g, pack: new Pack({ meshes }, bin), i: 0 }; }
  private async fetch(pair: string) {
    if (this.plain) { this.bin ??= fetch(`${this.base}.bin`).then((r) => { if (!r.ok) throw new Error("the fused guns did not load"); return r.arrayBuffer(); }); this.bin.catch(() => { this.bin = null; }); return this.cut(pair, await this.bin); }
    const r = await fetch(this.base.slice(0, this.base.lastIndexOf("/") + 1) + this.known[pair]); if (!r.ok) throw new Error(`${pair} did not load`); const q = (await r.json()) as FusedFile; return { pair, g: q.g, pack: new Pack({ meshes: q.meshes }, await packed(q.b, q.meshes, 3, q.bytes)), low: q.low, i: 0 };
  }
  /** Once a frame. Makes the shapes of one gun at most, a few models at a time, and lets go of what has not been asked for in a while */
  tick() {
    this.frame++; const q = this.raw[0]; if (q) { const L = models(q.g, q.low), t = performance.now(); while (q.i < L.length && performance.now() - t < 3) q.pack.geometry(L[q.i++]); if (q.i >= L.length) { this.raw.shift(); const f = fuse(q.pair, q.g, q.pack, q.low); f.used = this.frame; this.here.set(q.pair, f); for (const c of this.calls) c(); } return; }
    if (this.here.size > KEEP) { let old: Fused | null = null; for (const f of this.here.values()) if (f.used < this.frame - LINGER && (!old || f.used < old.used)) old = f; if (old) this.drop(old); }
  }
  /** everything that was sent for is ready now: for tools and tests */
  async settle() { for (let i = 0; i < 400; i++) { this.tick(); if (!this.raw.length && ![...this.asked].some(([k, t]) => t === Infinity && !this.here.has(k))) return; await new Promise((r) => setTimeout(r, 0)); } }
  private drop(f: Fused) { this.here.delete(f.pair); this.asked.delete(f.pair); for (const g of this.onGone) g(f); for (const n of models(f.info, f.low ?? undefined)) f.pack.geometry(n).dispose(); }
  clear() { for (const f of [...this.here.values()]) this.drop(f); this.raw = []; this.asked.clear(); this.known = {}; }
  get size() { return this.here.size; }
}
export const fusedGuns = new FusedStore();
/** The model for a build, or null: it is one gun, the pair has none, or it has not come yet. Then it is on its way */
export const fusedOf = (b: { a: string; b: string | null } | null | undefined): Fused | null => (b && b.b ? fusedGuns.get(fusedGuns.pair(b.a, b.b)) : null);
/** the same for a gun as the street knows it: whatever it left there keeps that gun, so it keeps its look too */
export const fusedGun = (g: { id: string; mate: string | null } | null | undefined): Fused | null => (g && g.mate ? fusedGuns.get(fusedGuns.pair(g.id, g.mate)) : null);
/** what a shape of that gun is called in the street, by the piece of the kit it stands in for, or null */
export const looseOf = (f: Fused | null, piece: string): string | null => f?.loose[piece] ?? null;
/** how a gun is held: as its pair says once the model is here */
export const heldAs = (b: Build): HoldDef | null => fusedOf(b)?.hold ?? null;

// ------------------------------------------------------------------ how its parts move
/** What the gun is told each frame. */
export interface Use { t: number; dt: number; /** how many shots there have been */ shots: number; /** shots a second */ rate: number; /** how far through a reload, or -1 */ reload: number; /** what it has built up, 0 to 1 */ wound: number; /** over the ground, m/s */ speed: number; /** nothing moves by itself */ still: boolean; /** seconds since its lash was thrown out */ swing: number }
export const useNow = (): Use => ({ t: 0, dt: 0, shots: 0, rate: 2, reload: -1, wound: 0, speed: 0, still: false, swing: 9 });
export interface Puts { put(name: string, m: THREE.Matrix4): void }
/** how long a lash is out, and how long it takes to settle on the gun again */
export const LASH = { out: 0.42, settle: 0.24 } as const;
/** where something that ticks stands, from -1 to 1: across in most of a beat, and a moment of rest at each end */
export const tock = (beats: number): number => { const n = Math.floor(beats), u = (beats - n) / 0.86; return (n % 2 ? -1 : 1) * (2 * ease(u) - 1); };
const TAU = Math.PI * 2, ease = (t: number) => { t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); }, MOST = 32, P = new THREE.Vector3(), Q = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), S = new THREE.Vector3(), LM = new THREE.Matrix4(), OM = new THREE.Matrix4(), A = new THREE.Vector3(), Z = new THREE.Vector3(), D = new THREE.Vector3();

/** The state of one gun somewhere: in a hand, on a bench. One for each that is moving; all that lie about share one */
export class Motion {
  private x = new Float64Array(MOST); private v = new Float64Array(MOST); private owe = new Float64Array(MOST); private seen = -1; private was = ""; private phase = 0; private sp = 0; private t = 0; private dt = 0; private gap = 0.5; private reload = -1; private still = false; private speedUp = 0; private draw_ = 0; private n = 0; private swing = 9;
  /** seconds since the last shot, whether it was this frame, and how hot it is from firing, 0 to 1 */ shotT = 9; fresh = false; heat = 0; /** which end the next shot leaves by */ turn = 0;
  step(f: Fused, u: Use) {
    if (this.was !== f.pair) { this.was = f.pair; this.x.fill(0); this.v.fill(0); this.owe.fill(0); this.seen = u.shots; this.shotT = 9; this.heat = 0; this.turn = 0; }
    const dt = Math.min(0.1, Math.max(0, u.dt)); this.t = u.t; this.dt = dt; this.gap = 1 / Math.max(0.05, u.rate); this.fresh = u.shots !== this.seen; if (this.fresh) { this.seen = u.shots; this.shotT = 0; this.n++; } else this.shotT += dt; this.reload = u.reload; this.still = u.still; this.swing = u.swing;
    const on = this.shotT < Math.max(0.16, this.gap * 1.35); this.heat = Math.min(1, Math.max(0, this.heat + (on ? dt / 2.2 : -dt / 2.8))); const push = u.speed - this.sp; this.sp = u.speed; this.phase = (this.phase + (u.speed > 0.3 ? TAU * dt * (0.9 + u.speed * 0.45) : 0)) % TAU;
    // a string or a spring is let go by the shot and drawn again when the hand works the action, or a little before the next shot
    const rack = rackAt(f.body, u.rate), at = rack > 0 ? rack : Math.min(0.9, this.gap * 0.62), w = Math.min(0.24, at * 0.6); this.draw_ = u.reload >= 0 ? (u.reload < f.shut - 0.14 ? 0 : ease((u.reload - f.shut + 0.14) / 0.12)) : this.shotT < at - w ? 0 : ease((this.shotT - at + w) / w); if (this.shotT < 0.03 && u.reload < 0) this.draw_ = 1 - this.shotT / 0.03;
    this.speedUp += ((on ? 1 : u.wound) - this.speedUp) * (1 - Math.exp(-dt * (on || u.wound > this.speedUp ? 14 : 2.2))); let i = 0;
    for (const p of f.parts) for (const m of p.m) { if (i >= MOST) return; // only what has a memory of its own; the rest is worked out from the time of the shot
      if (m.k === K.spin) this.x[i] = (this.x[i] + TAU * dt * (u.still ? 0 : m.a) + TAU * dt * (m.b - (u.still ? 0 : m.a)) * this.speedUp) % TAU;
      else if (m.k === K.open && !m.reload) this.x[i] += ((on ? 1 : 0) - this.x[i]) * (1 - Math.exp(-dt * (on ? 34 : 9)));
      else if (m.k === K.lag) { if (u.still) this.x[i] = this.v[i] = 0; else { const goal = m.a * Math.min(1, u.speed / 4.6) * Math.sin(this.phase); if (this.fresh) this.v[i] -= m.a * 7; this.v[i] -= push * m.a * 1.4; for (let k = 0; k < 2; k++) { const h = dt / 2; this.v[i] += ((goal - this.x[i]) * 190 - this.v[i] * 7) * h; this.x[i] += this.v[i] * h; } const top = m.a * 1.25; this.x[i] = Math.min(top, Math.max(-top, this.x[i])); } }
      i++; }
  }
  /** nobody holds it: only what goes by itself, worked out from the time, so any number of guns can share this one */
  rest(f: Fused, t: number, dt: number, still: boolean) { this.t = t; this.dt = Math.min(0.1, dt); this.still = still; this.shotT = 9; this.fresh = false; this.heat = 0; this.reload = -1; this.draw_ = 1; this.n = 0; this.swing = 9; let i = 0; for (const p of f.parts) for (const m of p.m) if (i < MOST) this.x[i++] = still ? 0 : m.k === K.spin ? (TAU * m.a * t) % TAU : m.k === K.lag ? m.a * 0.12 * Math.sin(t * 1.7) : 0; }
  /** Where part k is against the gun, or false while it is out of the gun altogether */
  place(f: Fused, k: number, i: number, o: THREE.Matrix4): boolean {
    const p = f.parts[k]; P.copy(p.at); Q.identity(); let s = 1; const t = this.shotT, r = this.reload;
    for (const m of p.m) { const x = i < MOST ? this.x[i] : 0; i++; switch (m.k) {
      case K.spin: case K.lag: Q.multiply(Q2.setFromAxisAngle(m.ax, x)); break;
      case K.slide: { const back = Math.min(m.b, this.gap * 0.92); P.addScaledVector(m.by, t < 0.028 ? t / 0.028 : 1 - ease((t - 0.028) / Math.max(0.02, back - 0.028))); break; }
      case K.swing: { const T = Math.min(m.b, this.gap * 0.95), q = t / T; if (q < 1) Q.multiply(Q2.setFromAxisAngle(m.ax, m.a * (q < 0.35 ? ease(q / 0.35) : 1 - ease((q - 0.35) / 0.65)))); break; }
      case K.step: Q.multiply(Q2.setFromAxisAngle(m.ax, (m.a * (this.n - 1 + ease(t / Math.min(m.b, this.gap * 0.9)))) % TAU)); break;
      case K.open: Q.multiply(Q2.setFromAxisAngle(m.ax, m.a * (m.reload ? (r < 0 ? 0 : ease((r - f.out + 0.09) / 0.09) * (1 - ease((r - f.shut + 0.05) / 0.06))) : x))); break;
      case K.pull: P.addScaledVector(m.by, this.draw_); break;
      case K.drop: if (r >= 0) { if (r > f.out + 0.09 && r < f.in_ - 0.1) return false; P.addScaledVector(m.by, r < f.in_ - 0.1 ? ease((r - f.out + 0.02) / 0.11) : 1 - ease((r - f.in_ + 0.1) / 0.1)); } break;
      case K.tick: if (!this.still) Q.multiply(Q2.setFromAxisAngle(m.ax, m.a * tock(this.t / Math.max(0.1, m.b)))); break;
      case K.lash: { const q = (this.swing - LASH.out) / LASH.settle; if (q < 0) return false; if (q < 1 && !this.still) { const l = 1 - q; P.y += 0.055 * Math.abs(Math.cos(q * 7.85)) * l * l; s *= 1 - 0.22 * l * l * l; } break; } // it falls onto its hook, hops once and lies still
      case K.beat: s *= 1 + m.a * (this.still ? 0 : 0.5 + 0.5 * Math.sin(this.t * 2.3)) + m.a * 1.3 * Math.exp(-t * 7); break;
    } }
    o.compose(P, Q, S.setScalar(s)); return true;
  }
  /** Hands out the body and every part. M: where the gun is, with its size */
  draw(f: Fused, M: THREE.Matrix4, names: string[], out: Puts) { out.put(names[0], M); let i = 0; for (let k = 0; k < f.parts.length; k++) { if (this.place(f, k, i, LM)) out.put(names[k + 1], OM.multiplyMatrices(M, LM)); i += f.parts[k].m.length; } }

  /** What comes off it: sparks, steam, drips. k: how much of it, 1 in the hand */
  air(f: Fused, M: THREE.Matrix4, a: Air, k = 1) {
    if (a.still) { for (const q of f.fx) if (q.k === "glow" && (q.when === "always" || q.when === "hot")) this.glow(q, M, a, q.when === "hot" ? this.heat * 0.6 : 0.5); return; }
    const less = (a.low ? 0.45 : 1) * a.k * k, r = this.reload, hot = Math.max(0, (this.heat - 0.3) / 0.7); Z.set(M.elements[8], M.elements[9], M.elements[10]).normalize();
    for (let i = 0; i < f.fx.length && i < MOST; i++) { const q = f.fx[i];
      if (q.k === "glow") { const g = q.when === "always" ? 0.5 + 0.08 * Math.sin(this.t * 3.1 + i) : q.when === "fire" ? Math.exp(-this.shotT * 9) * (a.flash ? 1 : 0.5) : q.when === "hot" ? hot : r > 0.08 && r < 0.9 ? 0.6 : 0; if (g > 0.03) this.glow(q, M, a, g); continue; }
      let n = 0; if (q.when === "fire") { if (this.fresh) n = q.n * Math.min(1, Math.max(0.2, this.gap * 4)) * less + Math.random(); } else { this.owe[i] += this.dt * less * (q.when === "always" ? q.n * 1.3 : q.when === "hot" ? q.n * 4 * hot : r > 0.08 && r < 0.88 ? q.n * 4 : 0) * (q.k === "arc" ? 0.8 : 1); n = this.owe[i]; if (n >= 1) this.owe[i] -= Math.floor(n); }
      if (q.k === "arc") n = Math.min(n, q.when === "fire" ? 3 : 1); if (n >= 1) puff(q, M, a, Math.floor(n)); }
  }
  private glow(q: Puff, M: THREE.Matrix4, a: Air, g: number) { A.copy(q.at).applyMatrix4(M); a.G.add(A.x, A.y, A.z, (0.1 + q.n * 0.028) * (a.size ?? 1), q.col, Math.min(1, g)); }
}
export interface Air { fx: Fx; G: Glows; low: boolean; /** bright flashes are fine */ flash: boolean; still: boolean; /** share of the usual number of bits */ k: number; /** how big the bits are, 1 in the street */ size?: number }
function puff(q: Puff, M: THREE.Matrix4, a: Air, n: number) {
  const fx = a.fx, z = a.size ?? 1, R = Math.random; if (q.k === "arc") { A.copy(q.at).applyMatrix4(M); D.copy(q.to).applyMatrix4(M); for (let i = 0; i < n; i++) fx.beam(A.x, A.y, A.z, D.x + (R() - 0.5) * 0.05 * z, D.y + (R() - 0.5) * 0.05 * z, D.z + (R() - 0.5) * 0.05 * z, 0.075 * z, q.col, a.flash ? 0.12 : 0.2, a.flash ? 0.95 : 0.4, 1); if (a.flash) fx.p(D.x, D.y, D.z, 0, 0, 0, 0, q.col, 0.7, 0.07 * z, 0.02, 0.12); return; }
  for (let i = 0; i < n; i++) { const u = q.to === q.at ? 0 : R(); A.copy(q.at).lerp(q.to, u).applyMatrix4(M); const x = A.x, y = A.y, w = A.z, p = R() - 0.5, s = R() - 0.5, f = q.when === "fire" ? 1 : 0.3; switch (q.k) {
    case "spark": fx.p(x, y, w, (Z.x * 2.6 * f + p * 3) * z, (0.7 + R() * 1.6) * z, (Z.z * 2.6 * f + s * 3) * z, 7 * z, q.col, 1, 0.05 * z, 0.012 * z, 0.22 + R() * 0.2); break;
    case "flame": fx.p(x, y, w, Z.x * 1.2 * f + p * 0.4, 0.9 + R() * 0.8, Z.z * 1.2 * f + s * 0.4, -0.8, q.col, 0.9, (0.1 + R() * 0.05) * z, 0.05 * z, 0.26 + R() * 0.2, 2, 0.8); break;
    case "smoke": fx.p(x, y, w, p * 0.35, 0.5 + R() * 0.4, s * 0.35, -0.15, q.col, 0.26, 0.07 * z, 0.34 * z, 0.8 + R() * 0.5, 0, 1); break;
    case "steam": fx.p(x, y, w, p * 0.8 + Z.x * 0.5 * f, 1.1 + R() * 0.9, s * 0.8 + Z.z * 0.5 * f, -0.2, q.col, 0.34, 0.06 * z, 0.32 * z, 0.4 + R() * 0.3, 0, 2); break;
    case "frost": fx.p(x, y, w, p * 0.3, -0.25 - R() * 0.3, s * 0.3, 0, q.col, 0.4, 0.06 * z, 0.26 * z, 0.7 + R() * 0.4, 0, 0.8); break;
    case "ember": fx.p(x, y, w, p * 0.7 + Z.x * 0.6 * f, 0.6 + R() * 0.8, s * 0.7 + Z.z * 0.6 * f, -0.3, q.col, 0.95, 0.035 * z, 0.012 * z, 0.6 + R() * 0.5, 1, 1); break;
    case "drip": fx.p(x, y, w, p * 0.1, -0.2, s * 0.1, 8, q.col, 0.95, 0.045 * z, 0.035 * z, 0.45, 0, 0); break;
  } }
}
/** What leaves the end of the barrel with a shot, at x, y, z and the way a. col: what gold bullets make of it, or -1 */
export function flashOut(f: Fused, x: number, y: number, z: number, a: number, o: Air, col = -1) {
  const q = f.flash, fx = o.fx, c = col < 0 ? q.col : col, dx = Math.cos(a), dz = Math.sin(a), s = q.size * (o.size ?? 1), bright = o.flash && !o.still; if (q.kind === "none") return;
  fx.p(x, y, z, dx * 1.5, 0, dz * 1.5, 0, c, bright ? 1 : 0.4, s * 0.62, s * 0.2, 0.08); if (!bright) return;
  if (q.kind === "star") { fx.beam(x - dx * 0.1, y, z - dz * 0.1, x + dx * s * 1.7, y, z + dz * s * 1.7, s * 0.2, 0xfff4d8, 0.06, 1); for (let i = -1; i < 2; i += 2) { const w = a + i * 1.25; fx.beam(x, y, z, x + Math.cos(w) * s * 0.85, y, z + Math.sin(w) * s * 0.85, s * 0.12, c, 0.06, 1); fx.beam(x, y, z, x + dx * s * 0.3, y + i * s * 0.75, z + dz * s * 0.3, s * 0.12, c, 0.06, 1); } }
  else if (q.kind === "bloom") { fx.p(x + dx * s * 0.4, y, z + dz * s * 0.4, dx * 3, 0.2, dz * 3, 0, c, 0.9, s * 0.35, s * 1.05, 0.12, 1, 3); fx.p(x + dx * s * 0.2, y, z + dz * s * 0.2, dx * 4, 0, dz * 4, 0, 0xfff4e0, 0.9, s * 0.3, s * 0.5, 0.07, 1, 3); }
  else if (q.kind === "fan") for (let i = -2; i < 3; i++) { const w = a + i * 0.3, l = s * (1.5 - Math.abs(i) * 0.22); fx.beam(x, y, z, x + Math.cos(w) * l, y, z + Math.sin(w) * l, s * 0.15, i ? c : 0xfff4d8, 0.07, 1); }
  else if (q.kind === "spit") for (let i = 0; i < 5; i++) { const w = a + (Math.random() - 0.5) * 0.5, l = 4 + Math.random() * 6; fx.p(x, y, z, Math.cos(w) * l, Math.random() * 0.8, Math.sin(w) * l, 3, c, 1, s * 0.2, s * 0.04, 0.12 + Math.random() * 0.06); }
  else if (q.kind === "ring") for (let i = 0; i < 12; i++) { const w = (i / 12) * TAU, u = Math.cos(w) * 4.5 * s, h = Math.sin(w) * 4.5 * s; fx.p(x, y, z, -dz * u + dx * 1.4, h, dx * u + dz * 1.4, 0, c, 1, s * 0.16, s * 0.07, 0.16, 1, 5); }
}
/** where a piece of welded junk sits on it. size: of that junk lying in the street. Smaller than on a plain gun, so that it hides nothing */
export function junkAt(f: Fused, i: number, size: number, o: THREE.Matrix4): THREE.Matrix4 { const s = size * 0.28, p = f.junk[i % f.junk.length]; return o.makeScale(s, s, s).setPosition(p[0], p[1], p[2]); }
/** how big it is drawn lying in the street */
export const lyingSize = (f: Fused): number => Math.min(1.9, Math.max(1.15, 1.2 / f.len));
/** moves for a gun that nobody holds: only what goes by itself */
export const idle = new Motion();
