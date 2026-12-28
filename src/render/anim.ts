/** Character animation. Clips are written as code over a 17-bone body, solved with forward
 *  kinematics on each mesh's own joints, and stored as bone matrices in one texture. */
import * as THREE from "three";
import * as BA from "./bossanim";
import { LATE_ACT, moth, type Act } from "./anim_late";

export const BONES = 17;
const TAU = Math.PI * 2;
const PARENT = [-1, 0, 1, 2, 3, 2, 5, 6, 2, 8, 9, 0, 11, 12, 0, 14, 15];
const HIPS = 0, SPINE = 1, CHEST = 2, NECK = 3, HEAD = 4, ARML = 5, FOREL = 6, HANDL = 7, ARMR = 8, FORER = 9, HANDR = 10, THIGHL = 11, SHINL = 12, FOOTL = 13, THIGHR = 14, SHINR = 15, FOOTR = 16;

export type ClipName =
  | "idle" | "creep" | "run" | "dash" | "aim" | "throw" | "takedown" | "hurt" | "fall" | "fallf" | "walk" | "rush" | "windup" | "strike"
  | "crawl" | "scream" | "spit" | "sway" | "burn" | "stagger" | "charge" | "carry" | "work" | "sit"
  // how the odd guns are held: at the hip, behind a shield, in the crook of the arm; and their own strokes
  | "hip" | "shield" | "cradle" | "shove" | "swing" | "swingb" | "place"
  // the later ones: pulling a line in, near boiling, stepping over a wall, lowering the brass over a lamp
  | "haul" | "boil" | "over" | "snuff"
  // the late bosses, see bossanim.ts
  | "rise" | "cast" | "bow" | "reel" | "brk" | "bfall";
interface ClipDef { dur: number; fps: number; loop: boolean }
export const CLIPS: Record<ClipName, ClipDef> = {
  idle: { dur: 2.4, fps: 15, loop: true }, creep: { dur: 1.0, fps: 30, loop: true }, run: { dur: 0.62, fps: 30, loop: true },
  dash: { dur: 0.3, fps: 30, loop: false }, aim: { dur: 1.6, fps: 15, loop: true }, throw: { dur: 0.45, fps: 30, loop: false },
  takedown: { dur: 0.55, fps: 30, loop: false }, hurt: { dur: 0.35, fps: 30, loop: false }, fall: { dur: 0.9, fps: 30, loop: false },
  fallf: { dur: 0.9, fps: 30, loop: false }, walk: { dur: 1.4, fps: 24, loop: true }, rush: { dur: 0.62, fps: 30, loop: true },
  windup: { dur: 0.5, fps: 30, loop: false }, strike: { dur: 0.4, fps: 30, loop: false }, crawl: { dur: 0.95, fps: 24, loop: true },
  scream: { dur: 1.4, fps: 24, loop: false }, spit: { dur: 0.8, fps: 24, loop: false }, sway: { dur: 2.4, fps: 15, loop: true },
  burn: { dur: 0.7, fps: 24, loop: true }, stagger: { dur: 0.7, fps: 24, loop: false }, charge: { dur: 0.5, fps: 30, loop: true },
  carry: { dur: 1.6, fps: 15, loop: true }, work: { dur: 1.0, fps: 24, loop: true }, sit: { dur: 3.0, fps: 12, loop: true },
  hip: { dur: 1.6, fps: 10, loop: true }, shield: { dur: 1.6, fps: 10, loop: true }, cradle: { dur: 1.6, fps: 10, loop: true }, shove: { dur: 0.36, fps: 30, loop: false }, swing: { dur: 0.42, fps: 30, loop: false }, swingb: { dur: 0.42, fps: 30, loop: false }, place: { dur: 0.45, fps: 30, loop: false },
  haul: { dur: 0.9, fps: 24, loop: true }, boil: { dur: 0.4, fps: 30, loop: true }, over: { dur: 1.3, fps: 24, loop: true }, snuff: { dur: 1.1, fps: 20, loop: false },
  rise: { dur: 1.8, fps: 24, loop: false }, cast: { dur: 1.0, fps: 30, loop: false }, bow: { dur: 0.6, fps: 24, loop: false }, reel: { dur: 2.0, fps: 15, loop: true }, brk: { dur: 0.95, fps: 24, loop: false }, bfall: { dur: 2.4, fps: 24, loop: false },
};
const HUMAN: ClipName[] = ["idle", "creep", "run", "dash", "aim", "throw", "takedown", "hurt", "fall", "stagger", "carry", "work", "sit", "hip", "shield", "cradle", "shove", "swing", "swingb", "place"];
const FOE: ClipName[] = ["idle", "walk", "rush", "windup", "strike", "hurt", "fall", "fallf", "sway", "burn", "stagger"];
const ALIAS: Partial<Record<ClipName, ClipName[]>> = {
  creep: ["walk"], run: ["rush", "walk"], dash: ["rush"], aim: ["idle"], throw: ["strike"], takedown: ["strike"], carry: ["idle"], work: ["strike", "idle"],
  sit: ["idle"], walk: ["creep", "crawl"], rush: ["run", "crawl"], windup: ["throw"], strike: ["throw"], crawl: ["walk", "creep"], scream: ["windup", "hurt"], spit: ["windup", "hurt"],
  sway: ["idle"], burn: ["stagger"], charge: ["rush", "run"], fallf: ["fall"], stagger: ["hurt"],
  hip: ["aim"], shield: ["aim"], cradle: ["aim"], shove: ["strike"], swing: ["strike"], swingb: ["strike"], place: ["strike"], haul: ["strike"], boil: ["stagger"], over: ["walk"], snuff: ["windup"],
  rise: ["scream", "windup"], cast: ["scream", "windup"], bow: ["windup"], reel: ["stagger", "sway"], brk: ["stagger", "hurt"], bfall: ["fall"],
};

/** How one body carries itself. Angles in radians. */
export interface Style {
  /** moves it itself and returns true, or leaves the clip to the usual body */ play?: BA.Play; /** what each bone hangs from, when that is not a person */ tree?: number[]; /** its feet do not stand on the ground */ free?: boolean;
  /** changes a clip once the common part is set */ act?: Act; /** how high one leg can hop, in hip heights */ hop?: number; kind?: "human" | "foe" | "crawl" | "choir" | "dog" | "moth";
  hunch: number; head: number; headRoll: number; armF: [number, number]; armOut: number; elbow: [number, number];
  limp: number; lurch: number; twitch: number; stride: number; heavy: number; /** 0 loose knees to 1 locked */ stiff: number; extra?: ClipName[]; pole?: boolean;
  /** knee lift, 1 is usual */ high: number; /** how far each arm swings behind the body's own motion */ dangle: [number, number]; /** how loosely the head hangs and follows late, radians */ loll: number;
  /** side to side waddle, radians */ roll: number; /** a sudden jerk of the head once a cycle, radians */ tic: number; /** crouch added to every step */ low: number;
  /** on wheels: runs in long pushes to the side */ skate?: boolean; /** what a Ringer adds to the plain idle, u is how far through it */ own?: (p: Pose, u: number) => void;
}
const S = (o: Partial<Style>): Style => ({ hunch: 0.2, head: 0, headRoll: 0, armF: [0.2, 0.2], armOut: -0.25, elbow: [0.4, 0.4], limp: 0, lurch: 0.12, twitch: 0, stride: 1, heavy: 0, stiff: 0, high: 1, dangle: [0.7, 0.7], loll: 0.12, roll: 0, tic: 0, low: 0, kind: "foe", ...o });
const H = S({ kind: "human", hunch: 0.04, armF: [0.05, 0.05], elbow: [0.35, 0.35], armOut: -0.3 });
export const STYLES: Record<string, Style> = {
  mara: S({ ...H, hunch: 0.02 }), wren: S({ ...H, hunch: 0.1, head: -0.03, stride: 1.06 }), odell: S({ ...H, hunch: -0.05, heavy: 0.5, stride: 0.9, armOut: -0.14, roll: 0.05 }), ash: S({ ...H, hunch: 0.05, armOut: -0.2, heavy: 0.2 }),
  // on wheels: rolls to and fro, one hand on the strap of the bag
  juno: S({ ...H, hunch: 0.09, stride: 1.08, armOut: -0.2, skate: true, own: (p, u) => { const a = sin(TAU * u); p.oz += a * 0.045; p.a(HIPS, -a * 0.05); p.a(THIGHL, a * 0.11 - 0.06, 0.1); p.a(THIGHR, -a * 0.11 - 0.06, -0.1); p.a(SHINL, 0.1); p.a(SHINR, 0.14); p.a(ARML, -0.35, 0, -0.12); p.a(FOREL, -1.2, -0.75); p.a(HEAD, 0, 0, a * 0.05); } }),
  // slow and wide, thumbs by the belt
  bram: S({ ...H, hunch: 0.06, head: 0.04, heavy: 0.95, stride: 0.84, armOut: 0.0, roll: 0.085, own: (p, u) => { const b = sin(TAU * u - 0.6); p.a(CHEST, -b * 0.035); p.a(THIGHL, 0, 0.08, 0.06); p.a(THIGHR, 0, -0.08, -0.06); p.a(ARML, -0.12, 0, -0.02); p.a(FOREL, -0.55, -0.5); } }),
  // small steps, bent a little, and now and then a look at the watch on the wrist
  tilda: S({ ...H, hunch: 0.24, head: 0.02, stride: 0.86, armOut: -0.16, roll: 0.05, low: 0.05, own: (p, u) => { const k = key(u, [[0, 0], [0.4, 0], [0.54, 1], [0.8, 1], [0.94, 0]]); p.a(ARML, -0.62 * k, -0.25 * k, -0.05 * k); p.a(FOREL, -1.25 * k, -0.7 * k); p.a(HANDL, 0, 0.3 * k); p.a(NECK, 0.12 * k, 0.12 * k); p.a(HEAD, 0.2 * k, 0.2 * k, 0.06 * k); } }),
  // tall and still, looks far off
  hollis: S({ ...H, hunch: -0.02, head: -0.05, stride: 1.02, armOut: -0.16, heavy: 0.3, own: (p, u) => { const a = sin(TAU * u); p.a(HEAD, -0.05, a * 0.16); p.a(CHEST, 0, a * 0.06); p.a(ARML, -0.28, 0.1, -0.02); p.a(FOREL, -1.0, -0.6); } }),
  // a performer: hip out, the hand with the cards held up
  vesper: S({ ...H, hunch: -0.07, head: -0.02, stride: 1.05, armOut: -0.18, own: (p, u) => { const a = sin(TAU * u), k = 0.75 + 0.25 * sin(TAU * u - 1); p.a(HIPS, 0, 0.05, 0.05); p.a(SPINE, 0, 0, -0.07); p.a(CHEST, -0.03, 0.12, 0.03); p.a(HEAD, -0.03, 0, -0.08 + a * 0.03); p.a(ARML, -0.42 * k, 0.12, 0.3); p.a(FOREL, -1.75 * k, 0.2); p.a(HANDL, 0.25 * a, 0.25); p.a(THIGHR, -0.05, -0.1, -0.05); } }),
  // never still: bounces on the toes, the brass hand opens and shuts
  cass: S({ ...H, hunch: 0.05, stride: 1.04, armOut: -0.12, roll: 0.035, own: (p, u) => { const b = Math.abs(sin(TAU * u * 2)), a = sin(TAU * u * 2); p.oy += 0.012 * b; p.a(CHEST, 0, a * 0.05); p.a(HEAD, -0.03, 0, a * 0.05); p.a(ARML, -0.3, 0.05, 0.04); p.a(FOREL, -1.15 - b * 0.12, -0.35); p.a(HANDL, 0, 0, a * 0.3); } }),
  survivor_a: S({ ...H, hunch: 0.12 }), survivor_b: S({ ...H, hunch: 0.16 }),
  // one good leg: throws itself forward on it and drags the other, one arm out, one arm dead
  drifter_a: S({ hunch: 0.3, headRoll: 0.35, armF: [1.05, 0.15], elbow: [0.5, 0.25], limp: 0.88, lurch: 0.17, dangle: [0.25, 1.35], loll: 0.24, tic: 0.3 }),
  // a sleepwalker: stiff knees, both arms held out, head back
  drifter_b: S({ hunch: 0.16, head: -0.3, headRoll: -0.15, armF: [1.3, 1.12], elbow: [0.25, 0.4], limp: 0.2, lurch: 0.12, stiff: 0.7, stride: 0.92, dangle: [0.3, 0.3], loll: 0.1, roll: 0.1, tic: 0.2 }),
  // folded at the waist, both arms swinging like rope
  drifter_c: S({ hunch: 0.62, head: -0.38, headRoll: -0.5, armF: [0.62, 0.7], elbow: [0.45, 0.22], limp: 0.45, lurch: 0.22, twitch: 0.2, dangle: [1.5, 1.2], loll: 0.26, low: 0.08, tic: 0.4 }),
  skitter: S({ hunch: 0.85, head: -0.75, armF: [0.35, 0.35], armOut: 0.25, elbow: [1.5, 1.5], lurch: 0.08, twitch: 1, stride: 1.35, high: 1.35, low: 0.22, dangle: [0.9, 0.9], loll: 0.06, tic: 0.6 }),
  // picks its feet up like a heron, and stops its head dead to hear
  listener: S({ hunch: 0.42, head: -0.2, headRoll: 0.25, armF: [0.75, 0.75], armOut: 0.1, elbow: [1.5, 1.5], lurch: 0.05, twitch: 0.25, high: 1.75, stride: 0.9, dangle: [0.2, 0.2], loll: 0.05, tic: 0.55 }),
  blister: S({ hunch: -0.05, head: 0.15, armF: [0.2, 0.2], armOut: 0.5, elbow: [0.45, 0.45], lurch: 0.2, heavy: 0.6, stride: 0.65, roll: 0.17, dangle: [0.5, 0.5], loll: 0.18 }),
  slab: S({ hunch: 0.2, head: 0.1, armF: [0.75, 0.55], armOut: 0.0, elbow: [1.35, 1.0], lurch: 0.1, heavy: 1, stride: 0.75, high: 1.25, roll: 0.09, dangle: [0.25, 0.4], loll: 0.05 }),
  gob: S({ hunch: 0.35, head: -0.35, armF: [0.1, 0.1], armOut: 0.15, elbow: [0.7, 0.7], lurch: 0.13, dangle: [1, 1], loll: 0.3, extra: ["spit"] }),
  // glides upright on short steps, arms trailing
  crier: S({ hunch: -0.12, head: -0.45, armF: [-0.22, -0.3], armOut: -0.05, elbow: [0.25, 0.2], lurch: 0.09, twitch: 0.3, stride: 0.68, high: 0.6, dangle: [0.45, 0.45], loll: 0.2, extra: ["scream"] }),
  low: S({ kind: "crawl", hunch: 0.1, twitch: 0.3, extra: ["crawl"] }),
  echo: S({ hunch: 0.3, headRoll: 0.6, armF: [0.3, 0.7], elbow: [0.6, 1.1], limp: 0.4, twitch: 0.7, dangle: [1.2, 0.5], loll: 0.2, tic: 0.7, extra: ["scream"] }),
  mender: S({ hunch: 0.75, head: -0.55, armF: [0.55, 0.7], armOut: 0.0, elbow: [1.3, 1.5], limp: 0.3, lurch: 0.08, stride: 0.72, low: 0.12, dangle: [0.3, 0.3], loll: 0.12, extra: ["scream"] }),
  waxer: S({ hunch: 0.1, head: 0.04, armF: [0.55, 0.42], armOut: 0.08, elbow: [0.75, 0.6], lurch: 0.09, stiff: 0.6, stride: 0.82, roll: 0.08, dangle: [0.25, 0.25], loll: 0.02, heavy: 0.2, act: LATE_ACT.waxer }),
  wether: S({ hunch: -0.08, head: 0.02, armF: [0.2, 0.2], armOut: 0.12, elbow: [0.7, 0.7], lurch: 0.05, stride: 0.95, high: 1.2, heavy: 0.3, dangle: [0.4, 0.4], loll: 0.05, act: LATE_ACT.wether, extra: ["scream"] }),
  tether: S({ hunch: 0.16, head: -0.05, armF: [0.15, 0.2], armOut: -0.02, elbow: [0.2, 0.25], lurch: 0.12, stride: 0.95, dangle: [1.25, 1.1], loll: 0.12, limp: 0.12, act: LATE_ACT.tether, extra: ["haul"] }),
  kettle: S({ hunch: 0.02, head: 0.08, armF: [0.3, 0.3], armOut: 0.3, elbow: [0.85, 0.85], lurch: 0.12, heavy: 0.7, stride: 0.7, roll: 0.15, low: 0.04, dangle: [0.5, 0.5], loll: 0.06, act: LATE_ACT.kettle, extra: ["boil"] }),
  stilt: S({ hunch: 0.62, head: -0.12, armF: [0.55, 0.5], armOut: 0.05, elbow: [0.45, 0.5], lurch: 0.05, stiff: 0.45, stride: 0.72, high: 1.1, roll: 0.03, dangle: [0.8, 0.8], loll: 0.14, act: LATE_ACT.stilt, extra: ["over"] }),
  moth: S({ kind: "moth" }),
  halves: S({ hunch: 0.16, head: -0.1, headRoll: 0.12, armF: [0.95, 0.35], elbow: [0.35, 0.8], limp: 0.4, lurch: 0.2, roll: 0.06, dangle: [0.6, 1.3], loll: 0.2, tic: 0.4, act: LATE_ACT.halves }),
  half_a: S({ hunch: 0.25, head: -0.1, armF: [0.6, 0.6], elbow: [0.4, 0.4], lurch: 0.1, dangle: [1, 1], loll: 0.25, hop: 0.2, act: LATE_ACT.half_a }), half_b: S({ hunch: 0.25, head: -0.1, armF: [0.6, 0.6], elbow: [0.4, 0.4], lurch: 0.1, dangle: [1, 1], loll: 0.25, hop: 0.2, act: LATE_ACT.half_b }),
  snuffer: S({ hunch: 0.2, head: 0.1, armF: [0.95, 0.12], armOut: -0.02, elbow: [0.5, 0.15], lurch: 0.04, stride: 0.6, high: 0.5, dangle: [0.3, 0.4], loll: 0.05, act: LATE_ACT.snuffer, extra: ["snuff"] }),
  sexton: S({ hunch: 0.32, head: -0.1, armF: [0.3, 0.45], armOut: 0.05, elbow: [0.5, 0.75], limp: 0.15, lurch: 0.14, heavy: 1, stride: 0.95, roll: 0.06, dangle: [0.8, 0.5], loll: 0.1, extra: ["scream"] }),
  haulback: S({ hunch: 0.55, head: -0.4, armF: [0.35, 0.35], armOut: 0.25, elbow: [0.55, 0.55], lurch: 0.16, heavy: 1, stride: 0.8, roll: 0.1, dangle: [0.9, 0.9], loll: 0.08, extra: ["charge", "scream"] }),
  choir: S({ kind: "choir", hunch: 0.05, lurch: 0.1, heavy: 0.6, stride: 0.5, extra: ["scream"] }),
  lamplighter: S({ hunch: 0.3, head: -0.1, armF: [0.15, 0.95], armOut: -0.1, elbow: [0.3, 1.1], limp: 0.1, lurch: 0.08, stride: 0.95, stiff: 0.35, dangle: [1.1, 0.12], loll: 0.14, extra: ["scream"], pole: true }),
  marked: S({ hunch: 0.45, head: -0.3, armF: [0.35, 0.35], armOut: 0.2, elbow: [0.8, 0.8], lurch: 0.14, heavy: 0.5, stride: 1.1, dangle: [0.9, 0.9], loll: 0.12, tic: 0.3, extra: ["scream"] }),
  postmaster: S({ play: BA.postmaster, hunch: 0.78, head: 0.1, armF: [0.35, 0.3], armOut: 0.12, elbow: [0.6, 0.45], limp: 0.2, lurch: 0.12, heavy: 1, stride: 0.85, roll: 0.09, dangle: [0.5, 0.35], loll: 0.1 }),
  diver: S({ play: BA.diver, hunch: 0.26, head: 0.05, armF: [0.3, 0.35], armOut: 0.14, elbow: [0.45, 0.3], limp: 0.15, lurch: 0.12, heavy: 1, stride: 0.75, roll: 0.13, dangle: [0.6, 1.0], loll: 0.06 }),
  understudy: S({ play: BA.understudy, hunch: 0.02, head: 0.02, headRoll: 0.12, armF: [0.35, 0.3], armOut: 0.18, elbow: [0.9, 0.7], lurch: 0.05, stride: 1.05, high: 1.5, roll: 0.03, dangle: [0.5, 0.5], loll: 0.14, tic: 0.35, extra: ["aim"] }),
  carousel: S({ play: BA.carousel, free: true, tree: [-1, 0, 1, 2, 3, 2, 5, 6, 2, 8, 9, 2, 11, 12, 2, 14, 15] }), ridehorse: S({ play: BA.horse, free: true, tree: [-1, 0, 0, 2, 3, 0, 5, 6, 0, 8, 9, 0, 11, 12, 0, 14, 15] }),
  signalman: S({ play: BA.signalman, free: true, tree: [-1, 0, 1, 2, 3, 2, 5, 6, 2, 8, 9, 2, 11, 11, 2, 14, 14] }), hush: S({ play: BA.hush, free: true }),
  dog: S({ kind: "dog", hunch: 0 }), button: S({ kind: "dog", hunch: 0, extra: ["strike"] }),
};
const FALLBACK = S({});

/** Joint angles for one frame: x, y, z per bone, plus a root shift. */
export class Pose {
  r = new Float32Array(BONES * 3); ox = 0; oy = 0; oz = 0;
  clear() { this.r.fill(0); this.ox = this.oy = this.oz = 0; }
  a(b: number, x: number, y = 0, z = 0) { const i = b * 3; this.r[i] += x; this.r[i + 1] += y; this.r[i + 2] += z; }
  mix(o: Pose, t: number) { for (let i = 0; i < this.r.length; i++) this.r[i] += (o.r[i] - this.r[i]) * t; this.ox += (o.ox - this.ox) * t; this.oy += (o.oy - this.oy) * t; this.oz += (o.oz - this.oz) * t; }
}
const sin = Math.sin, cos = Math.cos;
const ease = (t: number) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
const bump = (t: number, a: number, b: number, c: number) => ease((t - a) / (b - a)) * (1 - ease((t - b) / (c - b)));
const key = (t: number, ks: [number, number][]) => {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) return ks[i - 1][1] + (ks[i][1] - ks[i - 1][1]) * ease((t - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0]));
  return ks[ks.length - 1][1];
};

/** relaxed stance shared by every upright clip */
export function stance(p: Pose, s: Style, k = 1) {
  p.a(SPINE, s.hunch * 0.45 * k); p.a(CHEST, s.hunch * 0.55 * k);
  p.a(NECK, -s.hunch * 0.35 * k + s.head * 0.4, 0, s.headRoll * 0.4); p.a(HEAD, -s.hunch * 0.35 * k + s.head * 0.6, 0, s.headRoll * 0.6);
  p.a(ARML, -s.armF[0], 0, s.armOut); p.a(ARMR, -s.armF[1], 0, -s.armOut);
  p.a(FOREL, -s.elbow[0]); p.a(FORER, -s.elbow[1]);
}
/** two legs through one cycle. amp in radians, knee lift, u in [0,1) */
export function legs(p: Pose, u: number, amp: number, knee: number, crouch: number, limp = 0, h = 1) {
  for (let i = 0; i < 2; i++) {
    const ph = TAU * (u + i * 0.5), T = i ? THIGHR : THIGHL, K = i ? SHINR : SHINL, F = i ? FOOTR : FOOTL;
    const drag = i ? 1 - limp * 0.65 : 1, dk = i ? 1 - limp * 0.85 : 1;
    const sw = sin(ph) * amp * drag;
    const lift = Math.max(0, cos(ph)); // foot is off the ground while swinging forward
    const kn = crouch * 1.9 + knee * lift * lift * dk + 0.08;
    p.a(T, -sw - crouch - knee * 0.28 * lift * dk, i ? -limp * 0.35 : 0, i ? -limp * 0.1 : 0);
    p.a(K, kn);
    p.a(F, -kn + crouch + sw * 0.55 + knee * 0.35 * lift);
  }
  p.oy -= h * (0.5 * (1 - cos(crouch)) + 0.5 * (1 - cos(crouch * 0.9)) + (1 - cos(amp * 0.8 * Math.abs(sin(TAU * u)))) * 0.42);
}
const jit = (u: number, n: number) => sin(TAU * u * n) * 0.6 + sin(TAU * u * (n * 2 + 1) + 1.7) * 0.4;

function upright(p: Pose, c: ClipName, u: number, s: Style, hip: number) {
  const w = TAU * u, hv = s.heavy;
  const human = s.kind === "human";
  switch (c) {
    case "idle": {
      stance(p, s); const b = sin(w);
      if (human) { // weight on one hip, breath in the chest and shoulders, a look to each side and back
        const sh = sin(w - 0.7), br = sin(w * 2 - 0.4) * 0.5 + b * 0.5, look = key(u, [[0, 0], [0.12, 0], [0.24, 0.26], [0.42, 0.24], [0.56, -0.2], [0.76, -0.2], [0.92, 0], [1, 0]]);
        p.ox = sh * 0.014 * hip; p.a(HIPS, 0, 0.06, 0.035 + sh * 0.03); p.a(SPINE, br * 0.012, -0.02 + look * 0.1, -0.035 - sh * 0.028); p.a(CHEST, -0.02 - br * 0.03, look * 0.14, -0.012); p.a(NECK, br * 0.012, look * 0.35); p.a(HEAD, 0.02 + br * 0.012, look * 0.6, look * -0.14 + 0.02);
        p.a(ARML, br * 0.03 - 0.02, 0, 0.03 + br * 0.03); p.a(ARMR, -br * 0.02 + 0.05, 0, -0.03 - br * 0.03); p.a(FOREL, -0.08 - br * 0.03, -0.1); p.a(FORER, -0.02 + br * 0.03, 0.1);
        p.a(THIGHL, -0.13, 0.2, 0.07 - sh * 0.03); p.a(THIGHR, 0.09, -0.2, -0.13 - sh * 0.03); p.a(SHINL, 0.2 - sh * 0.03); p.a(SHINR, 0.05 + sh * 0.02); p.a(FOOTL, -0.07, 0, -0.06); p.a(FOOTR, -0.14, 0, 0.08); p.oy = -0.01 * hip; s.own?.(p, u);
        break;
      }
      const late = sin(w - 1.1);
      p.a(CHEST, b * 0.04); p.a(HEAD, -b * 0.03 + s.loll * 0.35 * sin(w * 2 - 1), sin(w + 1) * 0.16, late * (0.05 + s.loll * 0.7));
      p.a(ARML, sin(w - 0.8) * 0.06 * s.dangle[0] + b * 0.02, 0, b * 0.03); p.a(ARMR, -sin(w - 0.8) * 0.06 * s.dangle[1] - b * 0.02, 0, -b * 0.03); p.a(HANDL, late * 0.14); p.a(HANDR, -late * 0.14);
      p.a(HIPS, 0, 0, sin(w) * s.lurch * 0.4); p.a(SPINE, 0, sin(w + .5) * 0.05, -sin(w) * s.lurch * 0.3); p.ox = -b * s.lurch * 0.09 * hip;
      p.a(THIGHL, -0.08, 0.14, 0.05 - b * s.lurch * 0.3); p.a(THIGHR, 0.08, -0.14, -0.05 - b * s.lurch * 0.3); p.a(SHINL, 0.12 + s.low * 0.8); p.a(SHINR, 0.05 + s.low * 0.8); p.a(FOOTL, -0.04); p.a(FOOTR, -0.12);
      p.oy = -0.006 * hip + b * 0.004;
      { const t = bump(u, 0.55, 0.59, 0.74) * Math.max(s.twitch, s.tic * 1.2); if (t) { p.a(HEAD, 0.1 * t, -0.5 * t, 0.35 * t); p.a(ARMR, -0.3 * t); p.a(CHEST, 0, 0.08 * t); } }
      break;
    }
    case "creep": {
      stance(p, s); legs(p, u, 0.42, 0.75, 0.42, 0, hip);
      p.a(SPINE, 0.22); p.a(CHEST, 0.22 + sin(2 * w) * 0.02); p.a(NECK, -0.2); p.a(HEAD, -0.2, sin(w - 0.6) * 0.17, sin(w - 0.6) * -0.04); p.ox = -cos(w) * 0.016 * hip;
      p.a(HIPS, 0, sin(w) * 0.12, 0); p.a(SPINE, 0, -sin(w) * 0.16);
      p.a(ARML, -0.35 - sin(w) * -0.18, 0, 0.18); p.a(ARMR, -0.55 - sin(w) * 0.18, 0, -0.18); p.a(FOREL, -0.85); p.a(FORER, -0.95);
      break;
    }
    case "run": {
      if (s.skate) { // each leg in turn: knee bent under the body, then pushed out behind to the side. The body leans over the foot that carries it
        const a = sin(w), c2 = cos(w), late = sin(w - 0.4); stance(p, s);
        for (let i = 0; i < 2; i++) { const o = i ? -1 : 1, q = a * o, push = Math.max(0, q), carry = Math.max(0, -q), sw = Math.max(0, c2 * o); p.a(i ? THIGHR : THIGHL, -0.5 * carry + 0.62 * push - 0.32 - 0.25 * sw, o * (0.1 + 0.35 * push), o * (0.12 + 0.5 * push)); p.a(i ? SHINR : SHINL, 0.62 * carry + 0.18 * push + 0.42 + 0.5 * sw); p.a(i ? FOOTR : FOOTL, -0.1 * carry - 0.22 + 0.25 * push, 0, -o * 0.4 * push); }
        p.ox = -a * 0.075 * hip; p.a(HIPS, 0.12, -a * 0.14, a * 0.1); p.a(SPINE, 0.2, a * 0.2, -a * 0.06); p.a(CHEST, 0.16, late * 0.2, -a * 0.05); p.a(NECK, -0.14, -late * 0.12); p.a(HEAD, -0.24, -late * 0.1, -a * 0.04);
        p.a(ARML, -late * 0.75 + 0.05, 0, 0.18 + 0.18 * Math.max(0, late)); p.a(ARMR, late * 0.75 + 0.05, 0, -0.18 - 0.18 * Math.max(0, -late)); p.a(FOREL, -0.75 + late * 0.2, -0.2); p.a(FORER, -0.75 - late * 0.2, 0.2);
        break;
      }
      // the coat hangs from the hips: they tip back a little and swing late, and the thighs take it out again
      const tail = 0.13 + 0.07 * sin(2 * w - 1.2), a = sin(w), late = sin(w - 0.35), fl = (k: number) => -1.02 - 0.34 * k;
      stance(p, s); legs(p, u, 0.84 * s.stride, 1.4, 0.15, 0, hip);
      p.oy += Math.abs(cos(w)) * 0.05 * hip - 0.01; p.ox = -cos(w) * (0.012 + s.roll * 0.2) * hip;
      p.a(HIPS, tail, a * 0.27, cos(w) * (0.06 + s.roll)); p.a(THIGHL, -tail, -a * 0.2); p.a(THIGHR, -tail, -a * 0.2);
      p.a(SPINE, 0.13 + hv * 0.05 - tail, -a * 0.3, -cos(w) * (0.05 + s.roll)); p.a(CHEST, 0.12, -late * 0.33, -cos(w) * 0.03); p.a(NECK, -0.04, late * 0.2); p.a(HEAD, -0.13 + cos(2 * w) * 0.02, late * 0.15, cos(w) * 0.02);
      p.a(ARML, late * 0.92 + 0.14, -0.12, 0.08 - Math.max(0, -late) * 0.16); p.a(ARMR, -late * 0.92 + 0.14, 0.12, -0.08 + Math.max(0, late) * 0.16); p.a(FOREL, fl(-late), -0.25); p.a(FORER, fl(late), 0.25); p.a(HANDL, -0.12); p.a(HANDR, -0.12);
      break;
    }
    case "dash": {
      const t = u, k = bump(t, 0, 0.45, 1.0) * 0.9 + 0.1;
      stance(p, s); p.a(SPINE, 0.45 * k); p.a(CHEST, 0.4 * k); p.a(HEAD, -0.55 * k);
      p.a(THIGHL, -1.15 * k); p.a(SHINL, 1.25 * k); p.a(THIGHR, 0.75 * k); p.a(SHINR, 0.6 * k); p.a(FOOTR, 0.4 * k);
      p.a(ARML, 1.0 * k, 0, 0.35 * k); p.a(ARMR, 0.8 * k, 0, -0.35 * k); p.a(FOREL, -0.4 * k); p.a(FORER, -0.4 * k); p.oy = -0.22 * k * hip;
      break;
    }
    case "aim": case "carry": {
      const b = sin(w) * 0.015;
      stance(p, { ...s, armF: [0, 0], armOut: 0, elbow: [0, 0] });
      if (c === "aim") { // leans into the gun, cheek down to it. Right hand on the grip, left hand forward under the barrel
        p.a(SPINE, 0.07, -0.08); p.a(CHEST, 0.09 + b, -0.32); p.a(NECK, 0.03, 0.2, -0.05); p.a(HEAD, 0.02 - b, 0.19, -0.1);
        p.a(ARMR, -0.8 + b, 0.2, 0.17); p.a(FORER, -0.92, 0.46); p.a(HANDR, -0.02, -0.1);
        p.a(ARML, -1.22 + b, -0.5, -0.42); p.a(FOREL, -0.42, -0.5); p.a(HANDL, -0.2);
        p.a(HIPS, 0, -0.1); p.a(THIGHL, -0.3, 0.22, 0.06); p.a(SHINL, 0.36); p.a(FOOTL, -0.06); p.a(THIGHR, 0.2, -0.32, -0.1); p.a(SHINR, 0.16); p.a(FOOTR, -0.3);
      } else {
        p.a(CHEST, -0.12 + b); p.a(ARML, -0.75 + b, -0.35, -0.2); p.a(ARMR, -0.75 + b, 0.35, 0.2); p.a(FOREL, -0.95, -0.35); p.a(FORER, -0.95, 0.35); p.a(HEAD, -0.05);
      }
      break;
    }
    case "hip": case "shield": case "cradle": case "shove": {
      const b = sin(w) * 0.012, go = c === "shove" ? key(u, [[0, -0.5], [0.3, 1], [0.55, 0.9], [1, 0]]) : 0;
      stance(p, { ...s, armF: [0, 0], armOut: 0, elbow: [0, 0] });
      if (c === "hip") { // leans back against the weight, elbow behind, both hands low
        p.a(SPINE, -0.02, -0.12); p.a(CHEST, 0.04 + b, -0.34); p.a(NECK, 0.02, 0.24); p.a(HEAD, 0.02, 0.22, -0.04); p.a(ARMR, 0.22 + b, 0.1, -0.02); p.a(FORER, -1.28, 0.36); p.a(ARML, -0.7, -0.4, -0.2); p.a(FOREL, -0.8, -0.4);
      } else if (c === "cradle") { p.a(SPINE, -0.05, -0.04); p.a(CHEST, -0.03 + b, -0.1); p.a(NECK, 0.05, 0.06); p.a(HEAD, 0.05, 0.1, -0.09); p.a(ARMR, -0.28 + b, 0.2, 0.04); p.a(FORER, -1.3, 0.5); p.a(ARML, -0.5, -0.4, -0.2); p.a(FOREL, -1.1, -0.5); }
      else { // braced behind it, chin tucked, and thrown forward from the back foot
        p.a(SPINE, 0.12 + go * 0.16, -0.05); p.a(CHEST, 0.12 + b + go * 0.14, -0.12 - go * 0.1); p.a(NECK, -0.08); p.a(HEAD, -0.12 - go * 0.14, 0.12); p.a(ARMR, -0.72 - go * 0.62, 0.3, 0.14); p.a(FORER, -1.12 + go * 0.86, 0.34); p.a(ARML, -0.9 - go * 0.5, -0.4, -0.2); p.a(FOREL, -0.8 + go * 0.5, -0.4); p.oz = go * 0.12;
      }
      const k = c === "cradle" ? 0.5 : 1; p.a(HIPS, 0, -0.1 * k); p.a(THIGHL, -0.36 * k - go * 0.34, 0.2, 0.08); p.a(SHINL, 0.44 * k + go * 0.12); p.a(FOOTL, -0.08); p.a(THIGHR, 0.24 * k + go * 0.26, -0.3, -0.12); p.a(SHINR, 0.2 * k); p.a(FOOTR, -0.3 * k);
      break;
    }
    // a wide flat stroke that starts behind the shoulder and carries the whole body round. swingb comes back the other way
    case "swing": case "swingb": {
      stance(p, s); const q = c === "swing" ? 1 : -1, t = key(u, [[0, -0.75], [0.12, -1], [0.55, 1], [0.75, 1.08], [1, 0.45]]) * q, f = bump(u, 0.1, 0.38, 0.9);
      p.a(HIPS, 0, t * 0.32); p.a(SPINE, 0.14 * f, t * 0.36, -0.06 * t); p.a(CHEST, 0.12 * f, t * 0.5); p.a(NECK, 0, -t * 0.4); p.a(HEAD, -0.12 * f, -t * 0.5);
      p.a(ARMR, -1.3 - 0.12 * f, t * 0.75 + 0.15, -0.1); p.a(FORER, -0.55 + 0.42 * f, t * 0.3); p.a(HANDR, 0, t * 0.5); p.a(ARML, -0.2 - 0.25 * t, 0, 0.5 + 0.2 * f); p.a(FOREL, -0.8);
      p.a(THIGHL, -0.42 * f - 0.1, 0.2 - t * 0.3, 0.08); p.a(SHINL, 0.5 * f + 0.1); p.a(FOOTL, -0.08 * f); p.a(THIGHR, 0.34 * f, -0.26 - t * 0.3, -0.12); p.a(SHINR, 0.24 * f); p.a(FOOTR, -0.42 * f); p.oz = 0.08 * f;
      break;
    }
    // sets something down in front and lets go
    case "place": {
      stance(p, s); const g = bump(u, 0, 0.42, 1); p.a(SPINE, 0.62 * g); p.a(CHEST, 0.4 * g); p.a(NECK, -0.2 * g); p.a(HEAD, -0.3 * g); p.a(ARML, -0.95 * g, 0.16 * g, 0.1); p.a(ARMR, -0.95 * g, -0.16 * g, -0.1); p.a(FOREL, -0.3 * g); p.a(FORER, -0.3 * g); p.a(THIGHL, -0.9 * g); p.a(THIGHR, -0.35 * g); p.a(SHINL, 1.15 * g); p.a(SHINR, 0.9 * g); p.a(FOOTL, -0.25 * g); p.a(FOOTR, -0.55 * g); p.oy = -0.2 * g * hip;
      break;
    }
    case "throw": {
      stance(p, s);
      const pull = bump(u, 0, 0.35, 0.55), fling = bump(u, 0.35, 0.6, 1);
      p.a(ARMR, 0.6 * pull - 2.3 * fling - 0.9 * pull, 0, -0.9 * pull - 0.1 * fling); p.a(FORER, -1.5 * pull - 0.1 * fling);
      p.a(CHEST, -0.12 * pull + 0.3 * fling, -0.55 * pull + 0.6 * fling); p.a(SPINE, 0.12 * fling, -0.2 * pull + 0.25 * fling); p.a(HEAD, 0, 0.35 * pull - 0.4 * fling);
      p.a(ARML, -0.7 * pull + 0.35 * fling, 0, 0.3 * pull); p.a(THIGHL, -0.3 * fling - 0.2 * pull); p.a(SHINL, 0.3 * fling); p.a(THIGHR, 0.25 * fling); p.oy = -0.03 * fling;
      break;
    }
    case "takedown": {
      stance(p, s);
      const g = bump(u, 0, 0.3, 1.0), st = bump(u, 0.25, 0.5, 0.95);
      legs(p, 0.25, 0.5 * g, 0, 0.35 * g, 0, hip); p.oz = 0.12 * g;
      p.a(SPINE, 0.25 * g + 0.15 * st); p.a(CHEST, 0.15 * g + 0.2 * st, 0.5 * g - 0.9 * st); p.a(HEAD, -0.3 * g);
      p.a(ARML, -1.5 * g, -0.7 * g, 0.1); p.a(FOREL, -0.9 * g, -0.4 * g); p.a(ARMR, 0.4 * g - 1.9 * st, 0, -0.35 * g + 0.3 * st); p.a(FORER, -1.7 * g + 1.3 * st);
      break;
    }
    case "hurt": {
      stance(p, s); const k = bump(u, 0, 0.25, 1);
      p.a(SPINE, -0.28 * k, 0.25 * k); p.a(CHEST, -0.25 * k, 0.2 * k); p.a(HEAD, -0.35 * k, 0, 0.25 * k); p.a(ARML, 0.4 * k, 0, 0.55 * k); p.a(ARMR, 0.3 * k, 0, -0.55 * k);
      p.a(THIGHL, 0.2 * k); p.a(THIGHR, -0.2 * k); p.a(SHINR, 0.35 * k); p.oy = -0.03 * k; p.oz = -0.06 * k;
      break;
    }
    case "stagger": {
      stance(p, s); const k = Math.sin(Math.PI * Math.min(1, u)) , q = sin(u * 9);
      p.a(HIPS, 0, 0.2 * q * k); p.a(SPINE, -0.3 * k, 0.3 * q * k, 0.2 * q * k); p.a(CHEST, -0.2 * k); p.a(HEAD, 0.3 * k * q, 0.2 * k, 0.3 * k);
      p.a(ARML, 0.2 * k, 0, 1.0 * k); p.a(ARMR, 0.2 * k, 0, -0.9 * k); legs(p, u * 0.7, 0.42 * k, 0.4 * k, 0.14 * k, 0, hip); p.oz = -0.1 * k;
      break;
    }
    case "walk": {
      stance(p, s); legs(p, u, 0.42 * s.stride, 0.62 * (1 - hv * 0.35) * (1 - s.stiff * 0.75) * s.high, (0.1 + hv * 0.08) * (1 - s.stiff * 0.8) + s.low, s.limp, hip);
      const lr = sin(w), step = Math.abs(sin(w)), cr = cos(w), late = sin(w - 1), later = sin(w - 1.9), fall = s.limp * Math.max(0, sin(w + 0.35)) ** 2, thud = hv * Math.max(0, cos(2 * w - 2.4)) ** 3;
      p.a(HIPS, 0, lr * 0.1, -cr * (s.lurch * 0.5 + s.roll)); p.a(SPINE, step * s.lurch * 0.5 + fall * 0.12 + thud * 0.05, -lr * 0.12, cr * (s.lurch * 0.9 - s.roll * 0.4)); p.a(CHEST, step * s.lurch * 0.4 + fall * 0.1 + thud * 0.05, -lr * 0.08, cr * s.lurch * 0.6);
      p.a(NECK, 0, lr * 0.05, -cr * s.lurch * 0.4 + late * s.loll * 0.35); p.a(HEAD, -step * s.lurch * 0.6 - fall * 0.1 + thud * 0.1 + sin(2 * w - 2) * s.loll * 0.45, lr * 0.08, -cos(w - 0.6) * s.lurch * 0.7 + late * s.loll * 0.8);
      p.a(THIGHL, 0, s.roll * 1.6, cr * s.roll * 0.8); p.a(THIGHR, 0, -s.roll * 1.6, cr * s.roll * 0.8);
      p.ox = -cr * (s.lurch * 0.18 + s.roll * 0.35) * hip; p.oy -= s.limp * 0.035 * Math.max(0, -lr) * hip;
      // arms are pulled along: the upper arm comes after the body, the forearm and hand after that
      const [dl, dr] = s.dangle; p.a(ARML, late * 0.34 * dl + fall * 0.1, 0, cos(w - 1) * 0.1 * dl); p.a(ARMR, -late * 0.34 * dr - fall * 0.16, 0, cos(w - 1) * 0.1 * dr);
      p.a(FOREL, later * Math.min(0.24, s.elbow[0] * 0.8) * dl); p.a(FORER, -later * Math.min(0.24, s.elbow[1] * 0.8) * dr); p.a(HANDL, sin(w - 2.7) * 0.3 * dl); p.a(HANDR, -sin(w - 2.7) * 0.3 * dr);
      if (s.twitch) { p.a(HEAD, jit(u, 3) * 0.12 * s.twitch, jit(u, 2) * 0.16 * s.twitch, jit(u, 4) * 0.1 * s.twitch); p.a(HANDL, jit(u, 5) * 0.4 * s.twitch); p.a(HANDR, jit(u, 4) * 0.4 * s.twitch); }
      if (s.tic) { const t = bump(u, 0.6, 0.64, 0.8) * s.tic; p.a(HEAD, -0.2 * t, t, 0.5 * t); p.a(ARMR, 0, 0, -0.25 * t); }
      break;
    }
    case "rush": case "charge": {
      const ch = c === "charge";
      stance(p, s, ch ? 1.35 : 1.15); legs(p, u, (ch ? 0.8 : 0.72) * s.stride, (1.15 - hv * 0.3) * (1 - s.stiff * 0.35), 0.2 + hv * 0.06 + s.low * 0.6, s.limp * 0.45, hip);
      const lr = sin(w), late = sin(w - 0.8), [dl, dr] = s.dangle; p.ox = -cos(w) * (s.lurch * 0.12 + s.roll * 0.3) * hip; p.a(NECK, 0, 0, late * s.loll * 0.5); p.a(HEAD, sin(2 * w - 1.6) * s.loll * 0.5, 0, late * s.loll * 0.7); p.a(HANDL, sin(w - 2) * 0.3 * dl); p.a(HANDR, -sin(w - 2) * 0.3 * dr);
      p.oy += Math.abs(cos(w)) * (0.05 - hv * 0.02) * hip;
      p.a(SPINE, 0.16 + (ch ? 0.25 : 0), -lr * 0.2); p.a(CHEST, 0.1, -lr * 0.12, cos(w) * s.lurch * 0.5); p.a(HIPS, 0, lr * 0.2, -cos(w) * (s.lurch * 0.4 + s.roll * 0.8)); p.a(HEAD, -0.2 - (ch ? 0.15 : 0), lr * 0.14, cos(w) * 0.08);
      if (ch) { p.a(ARML, -0.35 + lr * 0.12, 0, -0.1); p.a(ARMR, -0.35 - lr * 0.12, 0, 0.1); p.a(FOREL, -0.4); p.a(FORER, -0.4); }
      else if (s.armF[0] < 0.6 || s.twitch > 0.6) { p.a(ARML, late * (0.45 + 0.35 * dl) - 0.25, 0, 0.1 + cos(w - 0.8) * 0.08 * dl); p.a(ARMR, -late * (0.45 + 0.35 * dr) - 0.25, 0, -0.1 + cos(w - 0.8) * 0.08 * dr); }
      else { p.a(ARML, -0.35 + late * 0.22); p.a(ARMR, -0.55 - late * (0.2 + 0.35 * dr), 0, cos(w - 0.8) * 0.12 * dr); p.a(FORER, -sin(w - 1.6) * 0.2 * dr); }
      if (s.twitch) p.a(HEAD, jit(u, 2) * 0.12 * s.twitch, 0, jit(u, 3) * 0.14 * s.twitch);
      break;
    }
    case "windup": {
      stance(p, s); const k = ease(u / 0.85), q = sin(u * 40) * 0.02 * k;
      p.a(SPINE, -0.28 * k + q); p.a(CHEST, -0.32 * k, -0.35 * k); p.a(HEAD, -0.1 * k + q, 0.25 * k);
      p.a(ARMR, -1.55 * k - 0.4 * hv * k, 0, -0.5 * k); p.a(FORER, -0.55 * k); p.a(ARML, -0.7 * k - 0.5 * hv * k, 0, 0.4 * k); p.a(FOREL, -0.5 * k);
      p.a(THIGHR, 0.25 * k); p.a(SHINR, 0.2 * k); p.a(THIGHL, -0.25 * k); p.a(SHINL, 0.3 * k); p.oy = -0.04 * k * hip; p.oz = -0.06 * k;
      break;
    }
    case "strike": {
      upright(p, "windup", 1, s, hip); const e = POSE2; e.clear(); stance(e, s);
      e.a(SPINE, 0.38); e.a(CHEST, 0.42, 0.55); e.a(HEAD, -0.35, -0.3); e.a(ARMR, -0.95, 0, 0.35); e.a(FORER, 0.25); e.a(ARML, -0.75, 0, -0.15); e.a(FOREL, 0.15);
      e.a(THIGHL, -0.55); e.a(SHINL, 0.45); e.a(THIGHR, 0.45); e.a(SHINR, 0.2); e.oy = -0.1 * hip; e.oz = 0.22 * hip;
      p.mix(e, ease(u / 0.38)); const r = POSE2; r.clear(); stance(r, s); p.mix(r, ease((u - 0.6) / 0.4));
      break;
    }
    case "scream": {
      stance(p, s); const k = key(u, [[0, 0], [0.18, -0.5], [0.32, 1], [0.8, 1], [1, 0]]), q = u > 0.28 && u < 0.85 ? sin(u * 110) * 0.03 : 0;
      p.a(SPINE, -0.25 * k + q); p.a(CHEST, -0.38 * k + q); p.a(NECK, -0.25 * k); p.a(HEAD, -0.45 * k + q * 2, q * 2); p.a(ARML, 0.55 * k, 0, 0.75 * k + q); p.a(ARMR, 0.55 * k, 0, -0.75 * k - q);
      p.a(FOREL, 0.1 * k); p.a(FORER, 0.1 * k); p.a(THIGHL, -0.15 * k, 0.2 * k, 0.15 * k); p.a(THIGHR, -0.05 * k, -0.2 * k, -0.15 * k); p.a(SHINL, 0.25 * k); p.a(SHINR, 0.2 * k); p.oy = -0.03 * k * hip;
      break;
    }
    case "spit": {
      stance(p, s); const a = bump(u, 0, 0.45, 0.6), b = bump(u, 0.48, 0.62, 1);
      p.a(SPINE, -0.35 * a + 0.3 * b); p.a(CHEST, -0.4 * a + 0.4 * b); p.a(NECK, -0.35 * a + 0.3 * b); p.a(HEAD, -0.35 * a + 0.1 * b); p.a(ARML, 0.4 * a + 0.5 * b, 0, 0.5 * a); p.a(ARMR, 0.4 * a + 0.5 * b, 0, -0.5 * a);
      p.a(THIGHL, -0.25 * b); p.a(SHINL, 0.3 * b); p.oz = -0.05 * a + 0.08 * b; p.oy = -0.03 * b;
      break;
    }
    case "sway": {
      stance(p, { ...s, armF: [0.05, 0.05], elbow: [0.15, 0.15], hunch: s.hunch * 0.6 }); const a = sin(w), b = cos(w);
      p.a(HIPS, 0, b * 0.05, a * 0.08); p.a(SPINE, 0, 0, a * 0.1); p.a(CHEST, 0, b * 0.08, a * 0.1); p.a(HEAD, 0.12, b * 0.1, -a * 0.28 + s.headRoll * 0.3);
      p.a(ARML, a * 0.1, 0, a * 0.12); p.a(ARMR, a * 0.1, 0, a * 0.12); p.ox = -a * 0.06 * hip; p.a(THIGHL, 0, 0.1, -a * 0.1); p.a(THIGHR, 0, -0.1, -a * 0.1); p.a(SHINL, 0.06); p.a(SHINR, 0.06);
      break;
    }
    case "burn": {
      stance(p, s); legs(p, u, 0.6, 0.9, 0.15, 0, hip); const a = sin(w), b = cos(w * 2);
      p.a(SPINE, -0.1 + b * 0.12, a * 0.35, a * 0.12); p.a(CHEST, b * 0.1, a * 0.3); p.a(HEAD, -0.3 + b * 0.2, -a * 0.5, a * 0.3);
      p.a(ARML, -1.7 + s.armF[0] + sin(w * 2 + 1) * 0.7, 0, 0.7 + a * 0.4); p.a(ARMR, -1.7 + s.armF[1] + sin(w * 2 + 3) * 0.7, 0, -0.7 + a * 0.4); p.a(FOREL, -0.5 + b * 0.4); p.a(FORER, -0.5 - b * 0.4);
      break;
    }
    case "work": {
      stance(p, s); legs(p, 0.25, 0.12, 0, 0.5, 0, hip); const a = sin(w);
      p.a(SPINE, 0.3); p.a(CHEST, 0.25 + a * 0.05, a * 0.06); p.a(HEAD, -0.05); p.a(ARML, -0.85 + a * 0.2, -0.2, -0.05); p.a(ARMR, -0.85 - a * 0.25, 0.2, 0.05); p.a(FOREL, -0.75 - a * 0.2); p.a(FORER, -0.75 + a * 0.25);
      break;
    }
    case "sit": {
      const b = sin(w); stance(p, s); p.a(THIGHL, -1.5, 0.15); p.a(THIGHR, -1.5, -0.15); p.a(SHINL, 1.45); p.a(SHINR, 1.35); p.a(SPINE, 0.18 + b * 0.01); p.a(CHEST, 0.12 + b * 0.02);
      p.a(ARML, -0.5, 0, 0.05); p.a(ARMR, -0.5, 0, -0.05); p.a(FOREL, -0.5); p.a(FORER, -0.5); p.a(HEAD, -0.05, sin(w) * 0.14); p.oy = -hip * 0.52;
      break;
    }
    case "fall": case "fallf": {
      // knees give, the body tips, then settles flat on the ground
      const back = c === "fall", dir = back ? -1 : 1;
      const buckle = bump(u, 0, 0.28, 0.75), tip = key(u, [[0, 0], [0.18, 0.12], [0.62, 1.03], [0.74, 0.96], [0.86, 1], [1, 1]]);
      stance(p, s, 1 - ease(u * 1.6)); const down = key(u, [[0, 0], [0.62, 1], [0.72, 0.95], [0.85, 1], [1, 1]]);
      p.a(HIPS, dir * tip * Math.PI * 0.5 * 0.98, 0.15 * tip, 0);
      p.oy = -(hip - LIE) * down; p.oz = dir * -0.35 * hip * tip * 0.4 + (back ? 0.12 : -0.1);
      p.a(THIGHL, -buckle * 0.9 - (back ? 0.12 : -0.1) * tip, 0.2 * tip, 0.18 * tip); p.a(SHINL, buckle * 1.3 + (back ? 0.35 : 0.1) * tip); p.a(THIGHR, -buckle * 0.6, -0.2 * tip, -0.16 * tip); p.a(SHINR, buckle * 1.0 + 0.1 * tip);
      p.a(ARML, s.armF[0] * tip - buckle * 0.6, 0, (0.9 - s.armOut) * tip); p.a(ARMR, s.armF[1] * tip - buckle * 0.4, 0, (-0.6 + s.armOut) * tip); p.a(FOREL, s.elbow[0] * tip * 0.7); p.a(FORER, s.elbow[1] * tip * 0.5);
      p.a(HEAD, (back ? -0.05 : -0.15) * tip, 0.5 * tip, 0); p.a(SPINE, 0, 0, 0.08 * tip); p.a(FOOTL, 0.4 * tip); p.a(FOOTR, 0.4 * tip);
      break;
    }
    default: stance(p, s);
  }
}
const POSE2 = new Pose();
let LIE = 0.16;

/** Belly to the ground, dragging itself along. reach 1 = arm stretched ahead, -1 = hand by the ribs */
function crawler(p: Pose, c: ClipName, u: number, hip: number) {
  const w = TAU * u;
  const prone = (lift: number) => { p.a(HIPS, 1.45 - lift * 0.2); p.oy = -(hip - 0.16); p.oz = -0.35; p.a(SPINE, -0.1 - lift * 0.25); p.a(CHEST, -0.15 - lift * 0.4); p.a(NECK, -0.4); p.a(HEAD, -0.5 - lift * 0.1); };
  const arm = (left: boolean, reach: number, out = 0.35) => { p.a(left ? ARML : ARMR, -1.62 - reach * 0.55, 0, (left ? 1 : -1) * out); p.a(left ? FOREL : FORER, -0.6 + reach * 0.5); };
  if (c === "fall" || c === "fallf") {
    prone(0.5 * (1 - ease(u * 1.5))); p.a(HIPS, 0, 0, u * 0.25); arm(true, 0.4 + u * 0.6, 0.5); arm(false, -0.6, 0.3 + u * 0.5); p.a(HEAD, 0.75 * ease(u * 1.4), 0.4 * u); p.a(CHEST, 0.12 * u); return;
  }
  if (c === "idle" || c === "sway") {
    const k = c === "sway" ? 0.22 : 0.35; prone(0.45 + sin(w) * 0.12); arm(true, 0.15); arm(false, 0.05); p.a(HEAD, 0, sin(w) * k, sin(w) * 0.15); p.a(CHEST, 0, sin(w) * 0.08, sin(w) * 0.06); p.a(THIGHL, 0, 0, 0.1); return;
  }
  if (c === "windup") { const k = ease(u); prone(0.4 + 0.5 * k); p.oz -= 0.22 * k; arm(true, 0.3 - 0.9 * k, 0.45); arm(false, 0.3 - 0.9 * k, 0.45); p.a(HEAD, 0.1 * k); return; }
  if (c === "strike") { const k = bump(u, 0, 0.35, 1), b = 1 - ease(u / 0.35); prone(0.4 + 0.5 * b + 0.35 * k); p.oz += 0.5 * k - 0.22 * b; arm(true, 0.2 - 0.8 * b + 1.3 * k, 0.4); arm(false, 0.2 - 0.8 * b + 1.3 * k, 0.4); p.a(HEAD, -0.15 * k); return; }
  const fast = c === "rush" || c === "burn" ? 1.25 : 1, a = sin(w), hurt = c === "hurt" || c === "stagger" ? bump(u, 0, 0.3, 1) : 0;
  prone(0.4 + 0.15 * Math.abs(cos(w)) + hurt * 0.5); p.a(HIPS, 0, 0, a * 0.12 * fast); p.a(SPINE, 0, a * 0.12, a * 0.16 * fast); p.a(CHEST, 0, a * 0.14, a * 0.22 * fast); p.a(HEAD, 0, -a * 0.18, -a * 0.3);
  arm(true, a, 0.35 + cos(w) * 0.15); arm(false, -a, 0.35 - cos(w) * 0.15);
  p.a(HANDL, 0.5 * Math.max(0, cos(w))); p.a(HANDR, 0.5 * Math.max(0, -cos(w)));
  p.a(THIGHL, a * 0.12, 0, 0.12); p.a(THIGHR, -a * 0.12, 0, -0.12); p.a(SHINL, 0.12 + a * 0.12); p.a(SHINR, 0.12 - a * 0.12);
}

/** Three bodies on one skirt. The arm chains are the two outer singers. */
function choir(p: Pose, c: ClipName, u: number, hip: number) {
  const w = TAU * u, a = sin(w), b = cos(w);
  const sing = (k: number, q = 0) => { p.a(CHEST, -0.12 * k + q); p.a(HEAD, -0.5 * k + q * 2); p.a(ARML, -0.1 * k, 0, 0.12 * k); p.a(ARMR, -0.1 * k, 0, -0.12 * k); p.a(HANDL, -0.45 * k - q * 2); p.a(HANDR, -0.45 * k + q * 2); };
  if (c === "fall" || c === "fallf") { const k = ease(u / 0.8); p.a(HIPS, -1.45 * k); p.oy = -(hip - 0.35) * k; p.a(ARML, 0.2 * k, 0, 0.75 * k); p.a(ARMR, 0.1 * k, 0, -0.7 * k); p.a(HANDL, 0.4 * k); p.a(HANDR, 0.5 * k); p.a(HEAD, -0.3 * k, 0.4 * k); return; }
  if (c === "scream") { const k = key(u, [[0, 0], [0.2, 0.9], [0.85, 1], [1, 0]]); sing(1.1 * k, u > 0.15 && u < 0.9 ? sin(u * 100) * 0.03 : 0); return; }
  if (c === "windup") { const k = ease(u); p.a(SPINE, -0.3 * k); p.a(CHEST, -0.25 * k); p.a(ARML, 0.3 * k, 0, 0.35 * k); p.a(ARMR, 0.3 * k, 0, -0.35 * k); sing(0.4 * k); return; }
  if (c === "strike") { const k = bump(u, 0, 0.35, 1), i = 1 - ease(u / 0.35); p.a(SPINE, 0.4 * k - 0.3 * i); p.a(CHEST, 0.35 * k - 0.25 * i); p.a(ARML, -0.7 * k + 0.3 * i, 0, -0.15 * k + 0.35 * i); p.a(ARMR, -0.7 * k + 0.3 * i, 0, 0.15 * k - 0.35 * i); p.oz = 0.25 * k; return; }
  const mv = c === "walk" || c === "rush" || c === "burn" || c === "charge" ? 1 : c === "stagger" || c === "hurt" ? 0.5 : 0.25, k = c === "rush" || c === "burn" ? 1.5 : 1;
  if (mv === 1) { legs(p, u, 0.3, 0.3, 0.08, 0, hip); p.oy += Math.abs(b) * 0.03; }
  p.a(HIPS, 0, a * 0.06 * mv, b * 0.06 * mv); p.a(SPINE, 0.06 * mv, 0, a * 0.06 * k); p.a(CHEST, sin(w * 2) * 0.03, a * 0.05, a * 0.05); p.a(HEAD, -0.15 + b * 0.06, a * 0.1, a * 0.16);
  p.a(ARML, sin(w + 1) * 0.1 * k, 0, sin(w + 2) * 0.1 * k); p.a(ARMR, sin(w + 3.5) * 0.1 * k, 0, sin(w + 4.4) * 0.1 * k); p.a(FOREL, sin(w + 0.4) * 0.12, 0, 0); p.a(FORER, sin(w + 2.6) * 0.12, 0, 0);
  p.a(HANDL, -0.15 + sin(w + 2.5) * 0.14, 0, sin(w + 1) * 0.2); p.a(HANDR, -0.15 + sin(w + 5) * 0.14, 0, sin(w + 4) * 0.2);
}

/** Four legs: the arm bones are the front pair. */
function dog(p: Pose, c: ClipName, u: number) {
  const w = TAU * u, a = sin(w), b = cos(w);
  if (c === "run" || c === "rush" || c === "dash") { // gallop: spine folds and opens
    p.a(HIPS, -a * 0.16); p.a(SPINE, a * 0.2); p.a(CHEST, a * 0.14); p.a(NECK, -a * 0.12 + 0.15); p.oy = 0.05 * b;
    p.a(THIGHL, a * 0.95); p.a(THIGHR, sin(w + 0.35) * 0.95); p.a(SHINL, 0.35 + Math.max(0, -b) * 0.8); p.a(SHINR, 0.35 + Math.max(0, -cos(w + 0.35)) * 0.8);
    p.a(ARML, -a * 0.95); p.a(ARMR, -sin(w + 0.4) * 0.95); p.a(FOREL, -0.1 - Math.max(0, b) * 1.0); p.a(FORER, -0.1 - Math.max(0, cos(w + 0.4)) * 1.0); return;
  }
  if (c === "walk" || c === "creep") {
    const g = (o: number) => sin(w + o) * 0.42, l = (o: number) => Math.max(0, cos(w + o)) * 0.6;
    p.a(THIGHL, -g(0)); p.a(SHINL, l(0)); p.a(ARMR, -g(1.57)); p.a(FORER, -l(1.57)); p.a(THIGHR, -g(3.14)); p.a(SHINR, l(3.14)); p.a(ARML, -g(4.71)); p.a(FOREL, -l(4.71));
    p.a(HEAD, sin(w * 2) * 0.05 + (c === "creep" ? 0.2 : 0)); p.a(NECK, c === "creep" ? 0.45 : 0.05); p.a(HIPS, 0, a * 0.05); p.oy = -0.01 + sin(w * 2) * 0.008; return;
  }
  if (c === "fall" || c === "fallf") { const k = ease(u); p.a(HIPS, 0, 0, 1.45 * k); p.oy = -0.36 * k; return; }
  if (c === "strike") { // springs up on the hind legs, snaps, and drops back
    const k = bump(u, 0, 0.35, 1), q = bump(u, 0.2, 0.42, 0.7); p.a(HIPS, -0.6 * k); p.oz = 0.16 * k; p.oy = 0.05 * k; p.a(THIGHL, 0.75 * k); p.a(THIGHR, 0.7 * k); p.a(ARML, -0.75 * k); p.a(ARMR, -0.55 * k); p.a(FOREL, 0.7 * k); p.a(FORER, 0.5 * k); p.a(NECK, -0.25 * k + 0.9 * q); p.a(HEAD, -0.35 * k + 0.75 * q, 0, 0.35 * q); return;
  }
  if (c === "sit" || c === "work" || c === "carry") { p.a(HIPS, -0.62); p.oy = -0.2; p.a(THIGHL, -0.95); p.a(THIGHR, -0.95); p.a(SHINL, 1.5); p.a(SHINR, 1.5); p.a(ARML, 0.62); p.a(ARMR, 0.62); p.a(NECK, 0.4); p.a(HEAD, 0.15 + a * 0.05, sin(w) * 0.2); return; }
  p.a(HEAD, a * 0.05, sin(w) * 0.25, 0); p.a(CHEST, b * 0.02); p.a(NECK, sin(w) * 0.05);
  if (c === "hurt" || c === "stagger") { const k = bump(u, 0, 0.3, 1); p.oy = -0.1 * k; p.a(NECK, 0.5 * k); p.a(HIPS, 0, 0.3 * k); }
}

// ------------------------------------------------------------------ solve and bake
const G = new Float64Array(BONES * 12);
function solve(J: number[][], p: Pose, out: Float32Array, at: number, tree = PARENT) {
  for (let b = 0; b < BONES; b++) {
    const x = p.r[b * 3], y = p.r[b * 3 + 1], z = p.r[b * 3 + 2];
    const cx = cos(x), sx = sin(x), cy = cos(y), sy = sin(y), cz = cos(z), sz = sin(z);
    // R = Ry * Rx * Rz
    const r00 = cy * cz + sy * sx * sz, r01 = -cy * sz + sy * sx * cz, r02 = sy * cx;
    const r10 = cx * sz, r11 = cx * cz, r12 = -sx;
    const r20 = -sy * cz + cy * sx * sz, r21 = sy * sz + cy * sx * cz, r22 = cy * cx;
    const P = tree[b], o = b * 12;
    let tx: number, ty: number, tz: number;
    if (P < 0) {
      tx = J[0][0] + p.ox; ty = J[0][1] + p.oy; tz = J[0][2] + p.oz;
      G[o] = r00; G[o + 1] = r01; G[o + 2] = r02; G[o + 4] = r10; G[o + 5] = r11; G[o + 6] = r12; G[o + 8] = r20; G[o + 9] = r21; G[o + 10] = r22;
    } else {
      const q = P * 12, lx = J[b][0] - J[P][0], ly = J[b][1] - J[P][1], lz = J[b][2] - J[P][2];
      tx = G[q] * lx + G[q + 1] * ly + G[q + 2] * lz + G[q + 3]; ty = G[q + 4] * lx + G[q + 5] * ly + G[q + 6] * lz + G[q + 7]; tz = G[q + 8] * lx + G[q + 9] * ly + G[q + 10] * lz + G[q + 11];
      for (let r = 0; r < 3; r++) {
        const a = G[q + r * 4], c = G[q + r * 4 + 1], d = G[q + r * 4 + 2];
        G[o + r * 4] = a * r00 + c * r10 + d * r20; G[o + r * 4 + 1] = a * r01 + c * r11 + d * r21; G[o + r * 4 + 2] = a * r02 + c * r12 + d * r22;
      }
    }
    G[o + 3] = tx; G[o + 7] = ty; G[o + 11] = tz;
  }
  for (let b = 0; b < BONES; b++) {
    const o = b * 12, k = at + o, j = J[b];
    for (let r = 0; r < 3; r++) {
      const a = G[o + r * 4], c = G[o + r * 4 + 1], d = G[o + r * 4 + 2];
      out[k + r * 4] = a; out[k + r * 4 + 1] = c; out[k + r * 4 + 2] = d;
      out[k + r * 4 + 3] = G[o + r * 4 + 3] - (a * j[0] + c * j[1] + d * j[2]);
    }
  }
}

/** clips where at least one foot is on the ground, with how high the body leaves it mid-stride */
const PLANT: Partial<Record<ClipName, number>> = { idle: 0, creep: 0, run: 0.06, rush: 0.045, charge: 0.03, dash: 0, aim: 0, throw: 0, takedown: 0, hurt: 0, hip: 0, shield: 0, cradle: 0, shove: 0, swing: 0, swingb: 0, place: 0, walk: 0, windup: 0, strike: 0, scream: 0, spit: 0, sway: 0, burn: 0.03, stagger: 0, carry: 0, work: 0, haul: 0, boil: 0.02, over: 0, snuff: 0, rise: 0, cast: 0, bow: 0, reel: 0, brk: 0 };
/** moves the whole body so its lowest foot rests on the ground */
function plant(J: number[][], d: Float32Array, at: number, dog: boolean, air: number) {
  let low = 9;
  for (const b of dog ? [FOOTL, FOOTR, HANDL, HANDR] : [FOOTL, FOOTR]) {
    const o = at + b * 12 + 4, x = J[b][0];
    for (const z of [J[b][2] - 0.04, J[b][2] + J[b][1] * 1.5]) low = Math.min(low, d[o] * x + d[o + 2] * z + d[o + 3]);
  }
  for (let b = 0; b < BONES; b++) d[at + b * 12 + 7] += air - low;
}

/** settles a crawling body on its hands and belly */
function rest(J: number[][], d: Float32Array, at: number) {
  let low = 9;
  const pt = (b: number, x: number, y: number, z: number, r: number) => { const o = at + b * 12 + 4; low = Math.min(low, d[o] * x + d[o + 1] * y + d[o + 2] * z + d[o + 3] - r); };
  for (const b of [HANDL, HANDR]) pt(b, J[b][0] * 1.08, J[b][1] - 0.13, J[b][2] + 0.02, 0.02);
  pt(HIPS, 0, J[0][1], 0, 0.11); pt(SPINE, 0, J[1][1], 0.02, 0.1); pt(FOOTL, J[FOOTL][0], J[FOOTL][1], 0, 0.04);
  for (let b = 0; b < BONES; b++) d[at + b * 12 + 7] -= low;
}

/** the palm sits a little past the wrist */
const PALM = 0.06;
/** how far ahead of the trigger hand the other one holds the gun, m. Every weapon model has something to hold there */
export const FOREGRIP = 0.27;
/** Aiming: bends the left arm so its palm really meets the underside of the gun. The gun is held level, pointing straight ahead from the right palm. */
function support(J: number[][], d: Float32Array, at: number, to3: [number, number, number] = [0.015, -0.05, FOREGRIP]) {
  type V = [number, number, number];
  const pt = (b: number, v: V): V => { const o = at + b * 12; return [0, 4, 8].map((r) => d[o + r] * v[0] + d[o + r + 1] * v[1] + d[o + r + 2] * v[2] + d[o + r + 3]) as V; };
  const sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add = (a: V, b: V, k: number): V => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = (a: V) => Math.sqrt(dot(a, a)), norm = (a: V): V => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, cross = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const j = (b: number) => J[b] as V, palm = pt(HANDR, add(j(HANDR), norm(sub(j(HANDR), j(FORER))), PALM)), S = pt(ARML, j(ARML)), goal: V = [palm[0] + to3[0], palm[1] + to3[1], palm[2] + to3[2]];
  const u0 = norm(sub(j(FOREL), j(ARML))), w0 = norm(sub(j(HANDL), j(FOREL))), a = len(sub(j(FOREL), j(ARML))), b = len(sub(j(HANDL), j(FOREL))) + PALM, to = sub(goal, S), D = Math.min(len(to), (a + b) * 0.985), dir = norm(to);
  // the elbow hangs down and a little out
  const k = (a * a - b * b + D * D) / (2 * D), h = Math.sqrt(Math.max(0, a * a - k * k)), down: V = [0.55, -1, 0], pole = norm(add(down, dir, -dot(down, dir))), E = add(add(S, dir, k), pole, h), W = add(S, dir, D), u = norm(sub(E, S)), w = norm(sub(W, E)), n = norm(cross(u, w));
  const turn = (bone: number, from: V, dst: V, where: V, joint: V) => { const n0 = norm(cross(from, [0, 0, 1])), m0 = cross(n0, from), m1 = cross(n, dst), o = at + bone * 12, R = [0, 1, 2].map((r) => [0, 1, 2].map((c) => dst[r] * from[c] + n[r] * n0[c] + m1[r] * m0[c])); for (let r = 0; r < 3; r++) { for (let c = 0; c < 3; c++) d[o + r * 4 + c] = R[r][c]; d[o + r * 4 + 3] = where[r] - (R[r][0] * joint[0] + R[r][1] * joint[1] + R[r][2] * joint[2]); } };
  turn(ARML, u0, u, S, j(ARML)); turn(FOREL, w0, w, E, j(FOREL)); turn(HANDL, w0, w, add(W, w, -PALM), j(HANDL));
}

/** where the left palm goes for each hold, from the right one: across, up, ahead */
export const OTHER: Partial<Record<ClipName, [number, number, number]>> = { aim: [0.015, -0.05, FOREGRIP], hip: [0.02, -0.04, 0.27], shield: [0.34, -0.03, 0.07], shove: [0.34, -0.03, 0.07], cradle: [0.27, -0.12, 0.14] };
export interface Track { start: number; n: number; fps: number; dur: number; loop: boolean }
export interface Baked {
  tex: THREE.DataTexture; data: Float32Array; perRow: number; frames: number;
  tracks: Record<string, Partial<Record<ClipName, Track>>>;
}
/** animation frames per texture row */
export const PER_ROW = 20;

export function clipsFor(name: string): ClipName[] {
  const s = STYLES[name] ?? FALLBACK;
  if (s.kind === "human") return HUMAN; if (s.play) return s.extra ? [...BA.BOSS_CLIPS, ...s.extra] : BA.BOSS_CLIPS;
  if (s.kind === "moth") return ["idle", "walk", "rush", "windup", "strike", "hurt", "fall"];
  if (s.kind === "dog") return ["idle", "creep", "run", "sit", "hurt", "fall", ...(s.extra ?? [])];
  const base = s.kind === "crawl" ? FOE.filter((c) => c !== "walk") : FOE;
  return s.extra ? [...base, ...s.extra] : base;
}

export function bake(meshes: Record<string, { joints: number[][]; lie?: number }>, half = true): Baked {
  const tracks: Baked["tracks"] = {};
  let total = 0;
  for (const name in meshes) {
    const t: Partial<Record<ClipName, Track>> = (tracks[name] = {});
    for (const c of clipsFor(name)) {
      const d = CLIPS[c], n = Math.max(2, Math.round(d.dur * d.fps));
      t[c] = { start: total, n, fps: n / d.dur, dur: d.dur, loop: d.loop }; total += n;
    }
  }
  const rows = Math.ceil(total / PER_ROW), W = PER_ROW * BONES * 3;
  const data = new Float32Array(W * rows * 4), p = new Pose();
  for (const name in meshes) {
    const s = STYLES[name] ?? FALLBACK, J = meshes[name].joints, hip = J[0][1];
    LIE = meshes[name].lie ?? 0.16;
    for (const c in tracks[name]) {
      const t = tracks[name][c as ClipName]!;
      for (let f = 0; f < t.n; f++) {
        const u = t.loop ? f / t.n : f / (t.n - 1);
        p.clear();
        if (s.play?.(p, c as ClipName, u, hip, s)) { /* it moved itself */ }
        else if (s.kind === "crawl") crawler(p, c as ClipName, u, hip);
        else if (s.kind === "choir") choir(p, c as ClipName, u, hip);
        else if (s.kind === "dog") dog(p, c as ClipName, u);
        else if (s.kind === "moth") moth(p, c as ClipName, u);
        else { upright(p, c as ClipName, u, s, hip); s.act?.(p, c as ClipName, u, hip, { stance: (k) => stance(p, s, k), legs: (a, b, d, e) => legs(p, a, b, d, e, 0, hip), ease, bump, key }); }
        const at = (t.start + f) * BONES * 12;
        solve(J, p, data, at, s.tree); if ((s.kind === "human" || c === "aim") && OTHER[c as ClipName]) support(J, data, at, OTHER[c as ClipName]);
        const air = (s.skate && c === "run" ? 0 : PLANT[c as ClipName]) ?? (s.kind === "dog" && c === "sit" ? 0 : undefined);
        if (s.kind === "crawl") rest(J, data, at);
        else if (air !== undefined && s.kind !== "choir" && s.kind !== "moth" && !s.free && !(s.play === BA.diver && (c === "rise" || c === "bow"))) plant(J, data, at, s.kind === "dog", s.hop && t.loop ? (c === "walk" || c === "rush" ? s.hop * hip * Math.max(0, -cos(2 * TAU * u)) : 0) : air * hip * sin(TAU * u) ** 2);
      }
    }
    // clips a mesh lacks fall back to the nearest one it has
    for (const c of Object.keys(CLIPS) as ClipName[]) if (!tracks[name][c]) for (const a of ALIAS[c] ?? []) if (tracks[name][a]) { tracks[name][c] = tracks[name][a]; break; }
    for (const c of Object.keys(CLIPS) as ClipName[]) tracks[name][c] ??= tracks[name].idle;
  }
  let arr: Float32Array | Uint16Array = data;
  if (half) { const h = new Uint16Array(data.length); for (let i = 0; i < h.length; i++) h[i] = THREE.DataUtils.toHalfFloat(data[i]); arr = h; }
  const tex = new THREE.DataTexture(arr as any, W, rows, THREE.RGBAFormat, half ? THREE.HalfFloatType : THREE.FloatType);
  tex.minFilter = tex.magFilter = THREE.NearestFilter; tex.generateMipmaps = false; tex.needsUpdate = true;
  return { tex, data, perRow: PER_ROW, frames: total, tracks };
}
/** frame number inside the texture for a clip at a time */
export function frameAt(t: Track, time: number): number {
  const f = Math.floor(time * t.fps);
  return t.start + (t.loop ? ((f % t.n) + t.n) % t.n : f < 0 ? 0 : f >= t.n ? t.n - 1 : f);
}
