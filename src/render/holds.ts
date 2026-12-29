/** How a Ringer carries and works each weapon. The one in front is not played from clips: every frame the body is posed, the gun is put where that hold wants it,
 *  and then both arms and both legs are bent so the palms are on the gun and the feet stay where they were set down. The bones go to the graphics card as one short row, see Crowd.rig.
 *  Reads the time of a shot and of a reload, never changes them. Places are for a body with arms as long as Mara's and grow with the arms. */
import * as THREE from "three";
import { WEAPONS, type WeaponId } from "../core/data";
import { BEATS, rackAt } from "../play/beats";
import { BONES, G, Pose, solve, STYLES, upright, type ClipName } from "./anim";
import { bodyOf } from "./bodies";

const HIPS = 0, SPINE = 1, CHEST = 2, NECK = 3, HEAD = 4, ARML = 5, ARMR = 8, THIGHL = 11, FOOTL = 13, THIGHR = 14, FOOTR = 16, TAU = Math.PI * 2;
const { sin, cos, abs, min, max, sqrt, exp, PI } = Math, cl = (v: number, a = 0, b = 1) => (v < a ? a : v > b ? b : v), ease = (t: number) => { t = cl(t); return t * t * (3 - 2 * t); }, mixN = (a: number, b: number, t: number) => a + (b - a) * t, wrap = (a: number) => a - TAU * Math.round(a / TAU), bell = (t: number, a: number, b: number, c: number) => ease((t - a) / (b - a)) * (1 - ease((t - b) / (c - b)));

type V3 = readonly [number, number, number];
/** One hand on a gun. p: middle of what it closes round, in the gun's own space. n: where the palm faces. d: from the wrist to the knuckles. The hand bends toward the forearm by itself */
export interface Grip { p: V3; n: V3; d: V3; /** how far back along the barrel it may slide when the arm is short */ slip?: number }
/** Where the gun is, from the point between the shoulders: across (left is above 0), up, ahead, then turned to the left, muzzle up, top to the right */
export type Place = readonly [number, number, number, number, number, number];
type Rack = "pump" | "lever" | "string" | "crank";
export interface HoldDef {
  /** how it is drawn, 1 is the size of the model */ s: number; R: Grip; L: Grip;
  /** pointed at them, carried while standing, while running, and over the reload */ aim: Place; low: Place; run: Place; load: Place;
  /** the body behind it while aiming: turned away from the target, bent forward, sunk */ blade: number; lean: number; sink: number;
  /** 0 a toy to 1 all one can carry */ heavy: number;
  /** what a shot does: back in meters, muzzle up and body back in radians */ kick: V3;
  /** the left hand lets go while running */ freeRun?: boolean; /** and hangs free always */ one?: boolean;
  /** where the elbows point: across (outward is above 0), up, ahead */ elbowR?: V3; elbowL?: V3;
  /** for the reload: what is opened or filled, which way it comes out, the handle that is turned (with how far round) and which hand does it all */ mag: V3; off: V3; act: V3; turn?: number; by?: "R";
  rack?: Rack; /** a string or bolt is drawn back to here from act */ back?: V3;
  /** what the hand brings from the belt: a kit model, its size, and whether the empty one comes off the same way */ item?: readonly [string, number, boolean?];
  /** where the other half of a welded pair sits, and its size there */ mate?: readonly [number, number, number];
  /** leans into it and shakes for as long as it runs */ runs?: number;
  /** what the eye looks along, in the gun's own space: with it the gun comes up to the eye and not to the chest */ sight?: V3; /** the end of the stock, which goes into the shoulder. Without one it is held out before the face */ butt?: V3;
  /** how quickly it is back on target after a shot, 1 is plain. Light guns snap, heavy ones roll */ snap?: number;
  /** points of the gun that could get into a face, x y z after each other: a big one is held far enough off. The twenty plain guns are placed by eye and have none */ skull?: Float64Array;
  /** may be carried in one hand, over the shoulder or at the side, by those who do that */ long?: boolean;
}
const D = (s: number, o: Partial<HoldDef> & Pick<HoldDef, "R" | "L" | "aim" | "low" | "run">): HoldDef => ({ s, load: [-0.02, -0.26, 0.24, 0.5, 0.32, -0.35], blade: 0.35, lean: 0.1, sink: 0.05, heavy: 0.3, kick: [0.05, 0.08, 0.05], mag: [0, -0.1, 0.1], off: [0, -0.18, 0.02], act: [0, 0.08, 0.02], ...o });
/** right hand round an upright grip, round the neck of a stock, on a bar that points ahead; left hand under, round an upright front grip, over a bar that lies across */
const pistol = (y = -0.058, z = 0): Grip => ({ p: [0, y, z], n: [0.98, 0.05, -0.1], d: [0.1, -0.18, 1] }), neck = (z: number): Grip => ({ p: [0, -0.005, z], n: [0.92, -0.38, 0], d: [0.2, -0.42, 0.9] }), bar = (x: number, y: number, z: number): Grip => ({ p: [x, y, z], n: [0.9, -0.2, 0.1], d: [0, -0.62, 0.78] });
const under = (y: number, z: number, x = 0, slip = 0.05): Grip => ({ p: [x, y, z], n: [-0.18, 0.98, 0.05], d: [-0.74, -0.1, 0.66], slip }), post = (y: number, z: number, x = 0): Grip => ({ p: [x, y, z], n: [-0.98, 0.06, -0.1], d: [-0.12, 0.05, 1] }), over = (x: number, y: number, z: number): Grip => ({ p: [x, y, z], n: [0, -0.98, 0.15], d: [-0.12, 0.12, 0.98] });

export const HOLDS: Record<WeaponId, HoldDef> = {
  // light, in both hands before the chin, one hand when running
  nailer: D(1.25, { sight: [0, 0.12, -0.02], snap: 1.5, item: ["cell", 0.19, true], R: pistol(), L: post(-0.065, 0.15), aim: [-0.06, -0.02, 0.42, 0, 0, 0], low: [-0.1, -0.3, 0.3, 0.42, -0.42, 0.1], run: [-0.16, -0.24, 0.24, 0.2, 0.75, 0.1], load: [-0.04, -0.12, 0.3, 0.6, 0.7, -0.6], blade: 0.2, lean: 0.12, heavy: 0.05, kick: [0.022, 0.05, 0.02], freeRun: true, mag: [0, -0.13, 0.16], off: [0.02, -0.2, 0.06], act: [0.03, 0.06, 0.02] }),
  // stock in the shoulder
  crossbow: D(1.2, { sight: [0, 0.085, 0.05], butt: [0, 0.0, -0.33], elbowR: [0.8, -1, -0.3], elbowL: [0.3, -1, 0.05], snap: 1.2, item: ["x_spike", 0.55], R: pistol(-0.055, -0.02), L: under(-0.03, 0.17), aim: [-0.13, 0.0, 0.42, 0.02, 0, 0], low: [-0.1, -0.3, 0.26, 0.5, -0.5, 0], run: [-0.1, -0.32, 0.24, 0.72, 0.55, -0.35], load: [-0.04, -0.3, 0.26, 0.3, -0.75, 0], blade: 0.6, lean: 0.12, heavy: 0.25, kick: [0.05, 0.05, 0.045], mag: [0, 0.075, 0.24], off: [0.1, 0.12, -0.05], act: [0, 0.075, 0.27], back: [0, 0.075, 0.04], rack: "string" }),
  repeater: D(1.2, { sight: [0, 0.095, 0.04], butt: [0, -0.03, -0.37], elbowR: [0.8, -1, -0.3], elbowL: [0.3, -1, 0.05], snap: 1.25, long: true, item: ["g_smoke", 0.36], R: neck(-0.06), L: under(-0.02, 0.19), aim: [-0.135, 0.02, 0.47, 0.02, 0, 0], low: [-0.12, -0.31, 0.24, 0.6, -0.52, 0], run: [-0.12, -0.33, 0.22, 0.86, 0.6, -0.15], load: [-0.07, -0.22, 0.28, 0.5, 0.62, -0.8], blade: 0.6, lean: 0.13, heavy: 0.25, kick: [0.05, 0.06, 0.05], mag: [0.03, 0.0, 0.1], off: [0.12, -0.1, -0.04], act: [0.02, -0.02, 0.06], rack: "lever" }),
  scattergun: D(1.2, { sight: [0, 0.062, 0.02], butt: [0, -0.045, -0.33], elbowR: [0.8, -1, -0.3], elbowL: [0.3, -1, 0.05], snap: 0.8, long: true, item: ["g_smoke", 0.42], R: neck(-0.05), L: under(-0.028, 0.22, 0, 0.08), aim: [-0.13, 0.0, 0.42, 0.02, 0, 0], low: [-0.12, -0.32, 0.24, 0.62, -0.5, 0], run: [-0.12, -0.34, 0.22, 0.86, 0.6, -0.15], load: [-0.07, -0.22, 0.28, 0.5, 0.62, -0.8], blade: 0.55, lean: 0.17, sink: 0.07, heavy: 0.35, kick: [0.13, 0.26, 0.17], mag: [0.03, -0.02, 0.08], off: [0.12, -0.1, -0.04], act: [0.02, 0.05, 0.04], rack: "pump" }),
  // at the hip, the tank hanging under it
  burner: D(1.3, { item: ["g_firebomb", 0.62, true], R: pistol(), L: under(-0.03, 0.27, 0.012, 0.06), aim: [-0.1, -0.24, 0.3, 0.04, 0.02, 0], low: [-0.1, -0.35, 0.24, 0.5, -0.22, 0], run: [-0.09, -0.33, 0.22, 0.62, 0.2, -0.1], load: [-0.04, -0.24, 0.28, 0.5, 0.3, -0.55], blade: 0.42, lean: 0.08, heavy: 0.4, kick: [0.008, 0.01, 0.006], runs: 0.5, mag: [0.02, -0.16, 0.2], off: [0.16, -0.12, 0.02], act: [0.03, -0.1, 0.3], turn: 0.035 }),
  // a staff: one hand by the foot, one at the collar
  arcrod: D(1.3, { long: true, snap: 1.1, item: ["cell", 0.2, true], R: bar(0, 0, -0.12), L: under(-0.02, 0.13, 0, 0.06), aim: [-0.11, -0.2, 0.3, 0.05, 0.12, 0], low: [-0.13, -0.42, 0.2, 0.5, 0.75, 0], run: [-0.12, -0.36, 0.22, 0.8, 0.5, 0], load: [-0.04, -0.24, 0.3, 0.6, 0.7, 0], blade: 0.55, lean: 0.12, heavy: 0.2, kick: [0.05, 0.14, 0.06], mag: [0, -0.02, -0.17], off: [0.1, -0.1, -0.1], act: [0.02, 0.0, 0.2], turn: 0.05 }),
  sawcaster: D(1.3, { snap: 0.85, item: ["sawblade", 0.9], R: pistol(), L: under(-0.02, 0.13, 0.012, 0.03), aim: [-0.09, -0.21, 0.3, 0.02, 0, 0], low: [-0.1, -0.36, 0.23, 0.4, -0.25, 0.1], run: [-0.1, -0.34, 0.22, 0.55, 0.15, -0.1], load: [-0.05, -0.25, 0.25, 0.35, 0.2, -0.3], blade: 0.45, lean: 0.13, sink: 0.07, heavy: 0.5, kick: [0.1, 0.12, 0.1], mag: [0.03, 0.06, 0.26], off: [0.18, 0.06, -0.02], act: [0.06, 0.12, -0.02], back: [0.06, 0.09, 0.08], rack: "crank", turn: 0.04 }),
  // a short fat barrel, stock in the shoulder
  thumper: D(1.14, { sight: [0, 0.13, 0.1], butt: [0, -0.03, -0.29], elbowR: [0.8, -1, -0.3], elbowL: [0.3, -1, 0.05], snap: 0.62, long: true, item: ["g_smoke", 0.55], R: pistol(-0.056, -0.02), L: post(-0.055, 0.3), aim: [-0.13, 0.02, 0.4, 0.02, 0.02, 0], low: [-0.1, -0.33, 0.24, 0.62, -0.35, 0], run: [-0.1, -0.31, 0.2, 0.8, 0.5, -0.1], load: [-0.07, -0.26, 0.26, 0.5, 0.45, -0.5], blade: 0.72, lean: 0.06, sink: 0.09, heavy: 0.6, kick: [0.14, 0.3, 0.2], mag: [0.06, 0.03, 0.13], off: [0.18, 0.0, -0.03], act: [0.06, 0.06, 0.12], rack: "crank", turn: 0.05 }),
  // the hilt in one hand, the other out for balance
  whip: D(1.3, { R: bar(0, 0, -0.03), L: under(0, 0), aim: [-0.34, -0.14, 0.26, -0.5, 0.35, 0], low: [-0.31, -0.42, 0.14, 0.0, 0.1, 0], run: [-0.33, -0.3, 0.12, -0.1, 0.35, 0], load: [-0.16, -0.24, 0.3, 0.5, 0.35, 0], blade: 0.25, lean: 0.12, sink: 0.08, heavy: 0.3, kick: [0, 0, 0], one: true, mag: [0.05, -0.1, 0.2], off: [0.1, -0.1, 0.1], act: [0.08, -0.12, 0.16], turn: 0.1 }),
  // both bars, behind the glass
  tramdoor: D(1.2, { R: { p: [0, 0, 0], n: [0.75, 0, 0.6], d: [-0.4, 0.1, 0.9] }, L: { p: [0.27, -0.02, 0.05], n: [-0.75, 0, 0.6], d: [0.4, 0.1, 0.9] }, aim: [-0.16, -0.16, 0.36, 0, 0, 0], low: [-0.16, -0.3, 0.3, 0.12, -0.05, 0.05], run: [-0.16, -0.24, 0.3, 0.3, 0.05, 0.1], load: [-0.16, -0.36, 0.32, 0.1, -0.25, -0.12], blade: 0.12, lean: 0.2, sink: 0.12, heavy: 0.75, kick: [0, 0, 0], elbowR: [0.5, -1, -0.1], elbowL: [0.5, -1, -0.1], mag: [0.27, 0.12, 0.1], off: [0.08, 0.05, -0.12], act: [0.27, 0.16, 0.1], turn: 0.05, mate: [0.13, 0.1, 0.02] }),
  // slung low, held from above by its handle
  icebox: D(1.25, { item: ["tank", 0.16], R: pistol(-0.06, -0.06), L: { ...over(0.02, 0.235, -0.085), n: [0.1, -0.95, 0.1] }, aim: [-0.13, -0.33, 0.3, 0.02, 0.02, 0], low: [-0.15, -0.42, 0.26, 0.28, -0.18, 0.05], run: [-0.15, -0.4, 0.24, 0.35, 0, 0.05], load: [-0.12, -0.4, 0.27, 0.35, 0.25, 0], blade: 0.4, lean: 0.03, sink: 0.08, heavy: 0.8, kick: [0.006, 0.008, 0.006], runs: 0.7, mag: [0.0, 0.24, 0.03], off: [0.1, 0.12, 0.02], act: [0.02, 0.22, 0.05], mate: [0, 0.16, 0.24] }),
  wiregun: D(1.2, { item: ["spool", 0.2], R: pistol(), L: under(-0.02, 0.17, 0.01, 0.05), aim: [-0.1, -0.13, 0.36, 0.02, 0, 0], low: [-0.1, -0.33, 0.26, 0.45, -0.3, 0], run: [-0.1, -0.32, 0.24, 0.6, 0.35, 0], load: [-0.08, -0.26, 0.28, 0.5, 0.2, 0], blade: 0.35, lean: 0.1, heavy: 0.4, kick: [0.05, 0.1, 0.05], mag: [0.05, 0.14, 0.06], off: [0.18, 0.02, 0.0], act: [0.15, 0.2, 0.02], turn: 0.06, rack: "crank", mate: [0.02, -0.02, 0.3] }),
  // an armful
  treadle: D(1.25, { item: ["spool", 0.12], R: pistol(-0.1), L: under(-0.045, 0.16, 0.045, 0.02), aim: [-0.07, -0.33, 0.33, 0.05, 0, 0], low: [-0.07, -0.42, 0.28, 0.35, -0.05, 0], run: [-0.07, -0.38, 0.27, 0.45, 0.12, 0], load: [-0.05, -0.36, 0.3, 0.45, 0.1, 0], blade: 0.15, lean: -0.05, sink: 0.06, heavy: 0.7, kick: [0.02, 0.03, 0.02], mag: [0.01, 0.26, 0.03], off: [0.1, 0.12, 0.0], act: [0.02, 0.15, -0.12], turn: 0.07, mate: [0, 0.27, 0.12] }),
  // stock in the shoulder, a hand below the tub
  harpoon: D(1.2, { sight: [0, 0.09, -0.06], butt: [0, -0.055, -0.29], elbowR: [0.8, -1, -0.3], snap: 0.75, item: ["x_harpoon", 0.85], R: pistol(-0.07), L: under(-0.13, 0.2, 0.01, 0.02), aim: [-0.17, -0.13, 0.3, 0.03, 0, 0], low: [-0.12, -0.34, 0.26, 0.5, -0.35, 0], run: [-0.12, -0.32, 0.22, 0.75, 0.42, 0], load: [-0.1, -0.24, 0.28, 0.45, 0.35, 0], blade: 0.55, lean: 0.12, sink: 0.07, heavy: 0.55, kick: [0.11, 0.18, 0.12], mag: [0, 0.05, 0.3], off: [0.08, 0.06, 0.24], act: [0.09, 0.0, 0.2], turn: 0.06, rack: "crank", mate: [0.0, 0.1, 0.02] }),
  hose: D(1.25, { R: pistol(-0.078), L: post(-0.08, 0.2), aim: [-0.1, -0.26, 0.3, 0.03, 0.03, 0], low: [-0.12, -0.36, 0.24, 0.45, -0.3, 0], run: [-0.1, -0.33, 0.22, 0.6, 0.25, 0], load: [-0.08, -0.3, 0.26, 0.5, 0.2, 0], blade: 0.5, lean: 0.2, sink: 0.1, heavy: 0.6, kick: [0.02, 0.012, 0.012], runs: 1, mag: [0.0, 0.0, -0.05], off: [0.12, -0.12, -0.12], act: [0.04, 0.06, 0.05], turn: 0.07, mate: [0, 0.14, 0.14] }),
  // hugged from below, a hand on the crank
  gramophone: D(1.2, { R: { p: [-0.115, -0.05, 0.02], n: [0.9, -0.1, 0.2], d: [0.2, 0.15, 0.96] }, L: under(-0.135, 0.06, 0.16, 0.02), aim: [-0.14, -0.27, 0.33, 0, 0, 0], low: [-0.15, -0.36, 0.3, 0.12, -0.04, 0], run: [-0.15, -0.34, 0.3, 0.2, 0.06, 0.06], load: [-0.15, -0.34, 0.3, 0.3, 0.05, 0], blade: 0.05, lean: -0.1, sink: 0.07, heavy: 0.75, kick: [0.006, 0.015, 0.012], mag: [0.1, 0.05, 0.02], off: [0.14, 0.12, 0], act: [-0.115, -0.05, 0.02], turn: 0.055, mate: [0.1, 0.05, 0.12] }),
  kegler: D(1.2, { snap: 0.6, item: ["x_ball", 0.34], R: pistol(-0.1), L: under(-0.06, 0.25, 0.06, 0.05), aim: [-0.09, -0.34, 0.28, 0.02, 0.03, 0], low: [-0.1, -0.4, 0.24, 0.4, -0.12, 0], run: [-0.1, -0.37, 0.22, 0.5, 0.25, 0], load: [-0.08, -0.36, 0.26, 0.4, 0.22, 0], blade: 0.42, lean: 0.02, sink: 0.11, heavy: 0.95, kick: [0.13, 0.16, 0.15], mag: [0.02, 0.12, 0.14], off: [0.12, 0.05, 0.0], act: [0.12, 0.13, 0.05], back: [0.12, 0.13, -0.08], rack: "string", mate: [0, 0.22, 0.02] }),
  // by the pan handle and the bail, like soup
  tarpot: D(1.2, { R: { p: [0, -0.02, -0.075], n: [0.9, 0.3, 0], d: [0.15, -0.5, 0.85] }, L: over(0.0, 0.258, 0.08), aim: [-0.08, -0.36, 0.28, 0, 0.0, 0], low: [-0.09, -0.46, 0.25, 0.25, 0, 0], run: [-0.09, -0.43, 0.24, 0.3, 0.05, 0.05], load: [-0.08, -0.42, 0.26, 0.3, 0.1, 0], blade: 0.25, lean: 0.0, sink: 0.07, heavy: 0.75, kick: [-0.05, -0.32, 0.03], mag: [0.05, 0.22, 0.12], off: [0.12, 0.1, 0.05], act: [0.03, 0.2, 0.1], turn: 0.05, mate: [0.0, 0.1, 0.3] }),
  // out before the chest like a lantern
  flock: D(1.2, { item: ["x_bird", 0.6], R: pistol(-0.06, -0.04), L: under(-0.03, 0.12, 0.03, 0.03), aim: [-0.06, -0.24, 0.38, 0.02, 0.05, 0], low: [-0.07, -0.36, 0.3, 0.3, -0.05, 0], run: [-0.07, -0.34, 0.27, 0.4, 0.1, 0], load: [-0.04, -0.28, 0.3, 0.35, 0.12, 0], blade: 0.12, lean: 0.0, sink: 0.04, heavy: 0.46, kick: [-0.03, 0.12, 0.02], mag: [0.06, 0.1, 0.24], off: [0.12, 0.05, 0.05], act: [0.02, 0.02, -0.16], turn: 0.035, mate: [0.0, 0.0, 0.26] }),
  // braced against the hip
  spiker: D(1.2, { snap: 0.55, item: ["x_spike", 1], R: pistol(-0.11), L: post(-0.075, 0.34), aim: [-0.13, -0.29, 0.2, 0.03, 0.01, 0], low: [-0.12, -0.38, 0.18, 0.5, -0.28, 0], run: [-0.12, -0.35, 0.16, 0.7, 0.38, 0], load: [-0.1, -0.33, 0.2, 0.5, 0.25, 0], blade: 0.6, lean: 0.1, sink: 0.11, heavy: 0.9, kick: [0.18, 0.2, 0.22], mag: [0, 0.07, 0.36], off: [0.12, 0.05, 0.04], act: [0.07, 0.17, -0.2], turn: 0.07, mate: [0, 0.14, 0.1] }),
};
const NONE = HOLDS.nailer;

/** What sets one Ringer apart. bounce: spring in the step. stand: feet wide. sway: hips. out: elbows out. loose: how far the gun lags. sure: how quickly it comes up. tip: head to the side. chin: chin up. roll: gun canted. dy: carried higher or lower. arc: how big gestures are. knee: how high feet are picked up */
interface Own { bounce: number; stand: number; sway: number; out: number; loose: number; sure: number; tip: number; chin: number; roll: number; dy: number; arc: number; knee: number; lean: number; /** how a lighter gun is carried while standing, against the plain way: across, up, turned to the left, muzzle up */ rest: readonly [number, number, number, number]; /** how far side on they stand behind a gun, and how deep they go down behind it, m */ blade: number; crouch: number; /** a long gun in one hand once nothing is happening */ ease: "" | "shoulder" | "hip" | "side"; /** the other hand is on the hip then */ akimbo: boolean }
const O = (o: Partial<Own>): Own => ({ blade: 1, crouch: 0, ease: "", akimbo: false, rest: [0, 0, 0, 0], bounce: 1, stand: 1, sway: 1, out: 0, loose: 1, sure: 1, tip: 0, chin: 0, roll: 0, dy: 0, arc: 1, knee: 1, lean: 0, ...o });
/** the one-handed ways: the gun, from the point between the shoulders, for the hand on the neck of the stock */
const EASY: Record<string, Place> = { shoulder: [-0.235, -0.085, 0.235, -0.1, 2.3, 0.1], hip: [-0.25, -0.31, 0.2, -0.42, 1.05, 0], side: [-0.3, -0.5, 0.06, 0.06, -0.3, 0] };
export const OWN: Record<string, Own> = {
  mara: O({}), wren: O({ blade: 1.25, crouch: 0.02, rest: [0.01, 0.06, -0.25, 0.05], bounce: 0.8, stand: 0.9, sure: 1.25, loose: 0.8, lean: 0.05, tip: -0.03, knee: 1.1, out: 0.1 }), odell: O({ blade: 1.3, crouch: -0.03, rest: [0, 0.02, 0.2, 0.8], bounce: 0.7, stand: 1.08, chin: 0.07, dy: 0.02, lean: -0.05, arc: 1.15, sure: 0.85 }), ash: O({ blade: 0.7, crouch: 0.035, ease: "side", rest: [-0.02, -0.06, -0.1, -0.1], stand: 1.12, lean: 0.04, out: 0.12, loose: 0.9 }),
  juno: O({ blade: 0.75, crouch: 0.02, ease: "hip", rest: [-0.03, 0.04, -0.15, 0.6], bounce: 1.7, sway: 1.8, loose: 1.5, roll: 0.16, tip: 0.07, arc: 1.25, knee: 1.2, sure: 1.1, dy: 0.02 }), bram: O({ blade: 0.5, crouch: 0.0, ease: "shoulder", rest: [0.02, -0.03, 0.15, 0.35], bounce: 0.4, stand: 1.28, sway: 0.7, loose: 0.5, sure: 0.75, dy: -0.05, lean: 0.03, knee: 0.8, out: 0.1 }), tilda: O({ blade: 0.8, crouch: 0.01, rest: [0.03, 0.09, 0.1, -0.12], bounce: 0.55, stand: 0.85, sway: 0.6, loose: 0.55, sure: 1.15, out: -0.2, dy: 0.02, arc: 0.7, knee: 0.75, tip: 0.05 }), hollis: O({ blade: 1.15, crouch: -0.02, rest: [0, -0.05, 0.1, 1.05], bounce: 0.55, stand: 1.05, sway: 0.6, loose: 0.7, chin: 0.05, sure: 0.85, lean: -0.02, arc: 0.85 }),
  vesper: O({ blade: 1.35, crouch: -0.03, ease: "hip", akimbo: true, rest: [-0.05, 0.04, -0.35, 1.2], bounce: 1.15, stand: 0.92, sway: 1.7, loose: 1.25, roll: 0.3, tip: -0.1, chin: 0.08, dy: 0.05, out: 0.45, arc: 1.5, knee: 1.25, lean: -0.05 }), cass: O({ blade: 0.7, crouch: 0.05, ease: "shoulder", rest: [-0.02, 0.02, 0.25, 0.2], bounce: 1.5, stand: 1.1, sway: 1.2, loose: 1.3, tip: 0.04, out: 0.15, arc: 1.2, sure: 1.15, knee: 1.1, dy: 0.01 }),
};

/** What the body is told each frame. Times are seconds since, far above 1 when it is not going on */
export interface RigIn {
  t: number; dt: number; /** where it stands and the way the hips face, turned as the crowd turns it */ x: number; z: number; yaw: number; vx: number; vz: number;
  gun: WeaponId | ""; /** a fused gun is held its own way, but worked and swung as the gun whose body it keeps */ hold?: HoldDef | null; aiming: boolean; /** standing to be looked at, in the menus: the muzzle is down across the body and never before the face */ show?: boolean; /** from the hips to the target, to the left above 0 */ twist: number; /** how many shots there have been */ shots: number; rate: number; /** how far through a reload, or -1 */ reload: number;
  stroke: "" | "swing" | "swingb" | "shove" | "place"; strokeT: number; throwT: number; /** the arm is back, ready to throw */ cock: boolean; toll: boolean; downT: number; hurtT: number; /** a power cell in both arms */ carry: boolean; /** what the gun has built up, 0 to 1 */ wound: number; dash: number; sneak: boolean; /** stands for a picture: no breath, no steps */ still?: boolean;
}
export const rigIn = (): RigIn => ({ t: 0, dt: 0, x: 0, z: 0, yaw: 0, vx: 0, vz: 0, gun: "", aiming: false, twist: 0, shots: 0, rate: 1, reload: -1, stroke: "", strokeT: 9, throwT: 9, cock: false, toll: false, downT: 9, hurtT: 9, carry: false, wound: 0, dash: -1, sneak: false });

// ------------------------------------------------------------------ small vectors, nothing is made while playing
const v3 = () => new Float64Array(3), set = (o: Float64Array, x: number, y: number, z: number) => { o[0] = x; o[1] = y; o[2] = z; return o; }, len = (a: Float64Array) => sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]), unit = (a: Float64Array) => { const l = len(a) || 1; a[0] /= l; a[1] /= l; a[2] /= l; return a; }, dot = (a: Float64Array, b: Float64Array) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (o: Float64Array, a: Float64Array, b: Float64Array) => set(o, a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]), off = (a: Float64Array, n: Float64Array) => { const k = dot(a, n); a[0] -= n[0] * k; a[1] -= n[1] * k; a[2] -= n[2] * k; return unit(a); }, copy = (o: Float64Array, a: Float64Array) => { o[0] = a[0]; o[1] = a[1]; o[2] = a[2]; return o; }, lerp = (o: Float64Array, b: Float64Array, t: number) => { for (let i = 0; i < 3; i++) o[i] += (b[i] - o[i]) * t; return o; };
const mul = (o: Float64Array, m: Float64Array, x: number, y: number, z: number) => set(o, m[0] * x + m[1] * y + m[2] * z, m[3] * x + m[4] * y + m[5] * z, m[6] * x + m[7] * y + m[8] * z);
/** turn to the left, then muzzle up, then top to the right */
const turned = (m: Float64Array, yaw: number, pitch: number, roll: number) => { const cy = cos(yaw), sy = sin(yaw), cx = cos(-pitch), sx = sin(-pitch), cz = cos(-roll), sz = sin(-roll); m[0] = cy * cz + sy * sx * sz; m[1] = -cy * sz + sy * sx * cz; m[2] = sy * cx; m[3] = cx * sz; m[4] = cx * cz; m[5] = -sx; m[6] = -sy * cz + cy * sx * sz; m[7] = sy * sz + cy * sx * cz; m[8] = cy * cx; return m; };

/** a weight on a spring. w: how fast it answers, z: how soon it settles */
class Spring { x = 0; v = 0; /** how quick against its own pace */ k = 1; constructor(private w: number, private z: number) {} hit(a: number) { this.x += a * 0.55; this.v += a * this.w * this.k * 1.1; } to(goal: number, dt: number) { const w = this.w * this.k; for (let k = Math.ceil(dt * 90), h = dt / k; k > 0; k--) { this.v += (-(this.x - goal) * w * w - 2 * this.z * w * this.v) * h; this.x += this.v * h; } return this.x; } still(x = 0) { this.x = x; this.v = 0; } }

interface Limb { a: number; m: number; b: number; la: number; lb: number; u0: Float64Array; w0: Float64Array; n0: Float64Array; m0: Float64Array; w1: Float64Array; /** hand: along it, toward the thumb, out of the back of it */ f0: Float64Array; p0: Float64Array }
interface Foot { x: number; z: number; yaw: number; down: boolean; /** where the step began */ fx: number; fz: number; fyaw: number; /** 0 to 1 through a single step taken on the spot */ s: number; /** how far into the swing it was when it left the ground, and how high */ e0: number; y0: number; y: number; pitch: number; ax: number; ay: number; az: number }

/** along, up from the palm to the middle of what it holds, m */
const REACH = 0.068, DEEP = 0.028;
const A = v3(), B = v3(), C = v3(), E = v3(), N = v3(), F = v3(), U = v3(), W = v3(), P = v3(), Q = v3(), S0 = v3(), T1 = v3(), T2 = v3(), T3 = v3(), M = new Float64Array(9), GM = new Float64Array(9), GO = v3(), HL = { p: v3(), n: v3(), d: v3() }, HR = { p: v3(), n: v3(), d: v3() }, BOTH = [HL, HR], PL = [0, 0, 0, 0, 0, 0], PA = new Pose(), PB = new Pose();

/** One posed body. step() poses it, rows are its bones and gun is where its weapon goes, both before the body is turned and moved */
export class Rig {
  rows = new Float32Array(BONES * 12); gun = new THREE.Matrix4(); /** what the left hand has brought from the belt, and whether it has it */ item = new THREE.Matrix4(); holding = false; /** the way the chest faces against the hips, and how high the shoulders are against Mara's: for what hangs on the back */ facing = 0; tall = 1; /** how far the palms are from what they should hold, m. -1: that hand is free */ missL = 0; missR = 0; /** the soles, for the tests: place in the street, height, and whether it bears weight */ feet: Foot[];
  /** arms against Mara's */ k: number; private arms: Limb[]; private legs: Limb[]; private own: Own; private hip: number; private clear: number; private ankle: number; private pocket: number;
  private wRun = 0; private wGo = 0; private wAim = 0; private wLoad = 0; private wL = 1; private wCarry = 0; private wThrow = 0; private g = 0; private seen = -1; private shotT = 9; private side = 1; private wasGun = ""; private lastX = 0; private lastZ = 0; private lastYaw = 0; private tw = 0; private reload = -1; private hurt = 9; private vx = 0; private vz = 0; private ax = 0; private az = 0; private pelvis = 0; private born = true; private sw = 1; private ph = 0; private raise = 1; private wDash = 0; private place = [0, 0, 0, 0, 0, 0]; private went = false; /** the way it goes, eased, for where the next step lands */ private sx = 0; private sz = 0; private fwd = 0; /** at rest for a while: 0 to 1 */ private wEase = 0; private calmT = 0; private shrug = 0; private eye: Float64Array;
  private back = new Spring(19, 0.6); private up = new Spring(16, 0.5); private body = new Spring(11, 0.5); private twistB = new Spring(12, 0.5); private lagX = new Spring(13, 0.5); private lagY = new Spring(15, 0.45); private lagR = new Spring(11, 0.45); private tail = new Spring(9, 0.35); private tailR = new Spring(8, 0.35); private leanF = new Spring(10, 0.8); private leanS = new Spring(10, 0.8);
  constructor(private J: number[][], public who: string) {
    const d = (a: number, b: number) => Math.hypot(J[a][0] - J[b][0], J[a][1] - J[b][1], J[a][2] - J[b][2]), limb = (a: number): Limb => {
      const v = (p: number, q: number) => unit(set(v3(), J[q][0] - J[p][0], J[q][1] - J[p][1], J[q][2] - J[p][2])), u0 = v(a, a + 1), w0 = v(a + 1, a + 2), n0 = off(cross(v3(), u0, set(v3(), 0, 0, 1)), u0), w1 = off(copy(v3(), n0), w0), f0 = off(set(v3(), 0, 0, 1), w0); return { a, m: a + 1, b: a + 2, la: d(a, a + 1), lb: d(a + 1, a + 2), u0, w0, n0, m0: cross(v3(), u0, n0), w1, f0, p0: cross(v3(), w0, f0) };
    };
    this.arms = [limb(ARML), limb(ARMR)]; this.legs = [limb(THIGHL), limb(THIGHR)]; this.k = (this.arms[1].la + this.arms[1].lb) / 0.513; this.own = OWN[who] ?? O({}); this.hip = J[THIGHL][1]; this.ankle = J[FOOTL][1]; const b = bodyOf(who); this.clear = max(0, b.chest[1] + b.chest[2] - 0.158 * this.k); this.pocket = b.arm * 0.85; this.eye = set(v3(), -b.head.w * 0.33, b.head.y, b.head.z + b.head.d * 0.9);
    this.feet = [0, 1].map(() => ({ x: 0, z: 0, yaw: 0, down: true, fx: 0, fz: 0, fyaw: 0, s: 1, e0: 0, y0: 0, y: 0, pitch: 0, ax: 0, ay: 0, az: 0 }));
  }
  /** something struck what it holds: the arms give and the feet brace */
  jolt(k = 1) { this.back.hit(0.1 * k); this.body.hit(0.1 * k); this.up.hit(0.1 * k); }
  /** forgets how it stood: a new street, another room */
  reset() { this.born = true; }

  step(i: RigIn) {
    const dt = cl(i.dt, 0, 0.1), J = this.J, s = STYLES[this.who] ?? STYLES.mara, o = this.own, h = i.gun ? i.hold ?? HOLDS[i.gun] : NONE, k = this.k, near = (w: number, to: number, r: number) => w + (to - w) * (1 - exp(-dt * r)), armed = !!i.gun && !i.carry, load = armed && i.reload >= 0, skate = !!s.skate, T = i.still ? 1 : i.t;
    const fresh = this.born || Math.hypot(i.x - this.lastX, i.z - this.lastZ) > 1.6; const sp = Math.hypot(i.vx, i.vz), going = sp > 0.3;
    if (fresh) { this.vx = i.vx; this.vz = i.vz; this.ax = this.az = 0; this.tw = i.twist; this.shotT = 9; this.seen = i.shots; this.wRun = sp > (i.sneak ? 4.4 : 3.1) ? 1 : 0; this.wGo = going ? 1 : 0; this.wAim = i.aiming ? 1 : 0; this.wLoad = 0; this.raise = 1; this.hurt = 9; this.lastYaw = i.yaw; for (const q of [this.back, this.up, this.body, this.twistB, this.lagX, this.lagY, this.lagR, this.tail, this.tailR, this.leanF, this.leanS]) q.still(); }
    // ---------------------------------------------------------------- what is going on, eased
    if (i.shots !== this.seen) { this.seen = i.shots; this.shotT = 0; if (armed) { const q = h.runs ? 1 : 1 / sqrt(k); this.back.hit(h.kick[0] * q); this.up.hit(h.kick[1] * q); this.body.hit(h.kick[2] * q * (h.kick[2] > 0.1 ? 1.45 : 1.15)); this.sw = -this.sw; this.twistB.hit(h.kick[2] * 0.55 + (h.runs ? this.sw * 0.004 : 0)); this.wAim = max(this.wAim, 0.75); } } else this.shotT += dt;
    if (i.hurtT < this.hurt - 0.01 && i.hurtT < 0.2) { this.body.hit(0.16); this.leanS.hit((this.sw = -this.sw) * 0.1); this.lagY.hit(-0.05); } this.hurt = i.hurtT;
    if (i.gun !== this.wasGun) { this.wasGun = i.gun; if (!fresh) this.raise = 0; } this.raise = near(this.raise, 1, 9 * o.sure);
    this.wRun = near(this.wRun, sp > (i.sneak ? 4.4 : 3.1) ? 1 : 0, 11); this.wGo = near(this.wGo, going ? 1 : 0, 12); this.wAim = near(this.wAim, i.aiming && !load ? 1 : 0, (i.aiming ? 17 - 5 * h.heavy : 7) * o.sure); this.wLoad = near(this.wLoad, load ? 1 : 0, load ? 15 : 11); this.wCarry = near(this.wCarry, i.carry ? 1 : 0, 14); this.wDash = near(this.wDash, i.dash >= 0 ? 1 : 0, i.dash >= 0 ? 30 : 16);
    const busy = i.throwT < 0.3 || i.cock; this.wThrow = near(this.wThrow, busy ? 1 : 0, busy ? 45 : 9); { const q = h.snap ?? 1; this.back.k = this.up.k = this.body.k = this.twistB.k = q; } this.calmT = armed && !i.aiming && !going && !load && !busy && !i.stroke && i.dash < 0 && !i.sneak ? this.calmT + dt : 0; { const on = h.long && o.ease && (this.calmT > 1.1 || (i.show && this.calmT > 0)); this.wEase = i.still || (fresh && i.show) ? (on ? 1 : 0) : near(this.wEase, on ? 1 : 0, on ? 5 : 16); } this.tw = near(this.tw, i.aiming || i.stroke || busy ? i.twist : 0, 21); const wA = this.wAim, wR = this.wRun, wG = this.wGo, wS = wG * (1 - wR), rest = 1 - wG;
    { const e = dt > 0 ? 1 / dt : 0, c = cos(i.yaw), n = sin(i.yaw), q = 1 - exp(-dt * 14), dx = (i.vx - this.vx) * e, dz = (i.vz - this.vz) * e; this.vx = i.vx; this.vz = i.vz; this.ax += ((c * dx - n * dz) - this.ax) * q; this.az += ((n * dx + c * dz) - this.az) * q; }
    let dYaw = wrap(i.yaw - this.lastYaw); this.lastYaw = i.yaw; const spin = dt > 0 ? cl(dYaw / dt, -12, 12) : 0; if (fresh) this.lagR.still(); const lf = this.leanF.to(cl(this.az * 0.011, -0.24, 0.24), dt), ls = this.leanS.to(cl(-this.ax * 0.011, -0.2, 0.2), dt);
    if (abs(spin) > 0.2) { this.lagR.v += -spin * dt * 1.6; this.tailR.v += -spin * dt * 0.5; }

    // ---------------------------------------------------------------- the walk: a foot on the ground stays there, the other swings to where it will be needed
    const cy = cos(i.yaw), sy = sin(i.yaw), leg = this.hip, steer = going ? Math.atan2(cy * i.vx - sy * i.vz, sy * i.vx + cy * i.vz) : 0, rev = ease((abs(steer) - 1.45) / 0.5), /** backward: 0 to 1 */ hopK = leg / 0.89, stay = mixN(0.57, 0.34, wR), T0 = going ? mixN(0.64, 0.62, wR) * (1 - 0.13 * wA * wR) * (1 - 0.14 * rev) * hopK * cl(mixN(2.4, 4.8, wR) / sp, 0.4, 2.4) ** 0.62 : 1;
    if (going && !this.went && !fresh) { // the foot that is further behind goes first
      const a = this.feet[0], b = this.feet[1], ka = (a.x - i.x) * i.vx + (a.z - i.z) * i.vz, kb = (b.x - i.x) * i.vx + (b.z - i.z) * i.vz; this.g = (ka < kb ? stay : stay + 0.5) % 1; for (const f of this.feet) if (!f.down) { f.fx = f.x; f.fz = f.z; f.fyaw = f.yaw; f.e0 = -1; f.y0 = f.y; }
    } else if (!going && this.went) for (const f of this.feet) if (!f.down) { f.fx = f.x; f.fz = f.z; f.fyaw = f.yaw; f.y0 = f.y; f.s = 0; } this.went = going;
    if (going && dt > 0) this.g = (this.g + dt / T0) % 1; if (skate) this.ph += dt * (wR > 0.4 ? sp / 4.6 : wG ? sp / 2.1 : 1);
    const wide = (mixN(mixN(1.12, 0.92, wS), 0.5 + 0.3 * wA, wR) + (i.aiming && !going ? 0.12 : 0) + h.heavy * 0.1 * rest) * o.stand; { const q = fresh || !this.went ? 1 : 1 - exp(-dt * 16); this.sx += (i.vx - this.sx) * q; this.sz += (i.vz - this.sz) * q; this.fwd += wrap((abs(steer) < 1.9 ? steer : wrap(steer + PI)) - this.fwd) * q; } const fwd = this.fwd;
    for (let q = 0; q < 2; q++) {
      const f = this.feet[q], m = q ? -1 : 1, hx = J[q ? THIGHR : THIGHL][0] * wide, toe = m * (going ? 0.08 : 0.2);
      // where it belongs when nobody walks: apart, one before the other behind a gun
      const bl = wA * h.blade * o.blade * rest, ox = hx + m * bl * 0.03, oz = (q ? -1 : 1) * (0.03 + 0.24 * bl + 0.05 * h.heavy) * hopK, ry = i.yaw + this.tw * 0.35 * wA + toe - (q ? bl * 0.75 : bl * 0.1), c = cos(i.yaw + this.tw * 0.3 * wA), n = sin(i.yaw + this.tw * 0.3 * wA), hxw = i.x + c * ox + n * oz, hzw = i.z - n * ox + c * oz;
      if (fresh) { f.x = f.fx = hxw; f.z = f.fz = hzw; f.yaw = f.fyaw = ry; f.down = true; f.s = 1; f.y = f.pitch = 0; }
      if (going) {
        const p = (this.g + q * 0.5) % 1, walkYaw = i.yaw + cl(fwd, -0.7, 0.7) * 0.8 + toe, gx = i.x + cy * hx * 1, gz = i.z - sy * hx;
        if (p < stay) { if (!f.down) { f.down = true; if (fresh || dt > 0.05) { f.x = gx + i.vx * T0 * (stay / 2 - p); f.z = gz + i.vz * T0 * (stay / 2 - p); f.yaw = walkYaw; } } { const o = wrap(walkYaw - f.yaw); if (abs(o) > 0.8) f.yaw += o - (o > 0 ? 0.8 : -0.8); } /* turned on the ball when the hips come round */ const e = p / stay, up = ease((e - 0.5) / 0.5); f.y = near(f.y, 0, 40); f.pitch = mixN(-(1 - ease(e / 0.22)) * mixN(0.1, 0.26, 1 - wR) * (i.sneak ? -0.8 : 1) + up * up * mixN(0.6, 1.0, wR), (1 - ease(e / 0.35)) * 0.4 - up * up * 0.12, rev); /* backward it comes down on the ball and leaves from the heel */ f.s = 1; }
        else { const e1 = (p - stay) / (1 - stay); if (f.down || f.e0 < 0) { if (f.down) f.y0 = 0; f.down = false; f.fx = f.x; f.fz = f.z; f.fyaw = f.yaw; f.e0 = e1 < 0.12 ? 0 : min(0.9, e1); } const e = cl((e1 - f.e0) / (1 - f.e0)), left = (1 - p) * T0 + T0 * stay * 0.5, tx = gx + this.sx * left, tz = gz + this.sz * left, m = ease(e * 0.94 + 0.03) ; f.x = mixN(f.fx, tx, m); f.z = mixN(f.fz, tz, m); f.yaw = f.fyaw + wrap(walkYaw - f.fyaw) * m; f.y = f.y0 * (1 - e) + sin(PI * e ** 0.8) * mixN(0.13 * o.knee, 0.27 * (0.5 + 0.5 * o.knee), wR) * hopK * (1 - f.e0 * 0.7); f.pitch = near(f.pitch, mixN(mixN(mixN(0.6, 1.0, wR), mixN(-0.26, -0.1, wR), ease(e * 1.1)), mixN(0, 0.42, ease(e * 1.2)), rev), 45); f.s = 0; }
      } else {
        const other = this.feet[1 - q], far = Math.hypot(hxw - f.x, hzw - f.z), turn = abs(wrap(ry - f.yaw)); if (f.s < 1 && !f.down) { f.s = min(1, f.s + dt / 0.2); const e = ease(f.s); f.x = mixN(f.fx, hxw, e); f.z = mixN(f.fz, hzw, e); f.yaw = f.fyaw + wrap(ry - f.fyaw) * e; f.y = f.y0 * (1 - e) + sin(PI * f.s) * 0.06 * o.knee; f.pitch = near(f.pitch, sin(PI * f.s) * 0.25, 30); if (f.s >= 1) { f.down = true; f.y = f.pitch = 0; } }
        else if ((far > 0.09 || turn > 0.5 || f.y > 0.01) && other.down) { f.down = false; f.fx = f.x; f.fz = f.z; f.fyaw = f.yaw; f.y0 = f.y; f.s = 0; } else { f.down = true; f.s = 1; f.y = near(f.y, 0, 20); f.pitch = near(f.pitch, 0, 20); }
      }
    }
    this.lastX = i.x; this.lastZ = i.z;

    // ---------------------------------------------------------------- the body, from the walks this Ringer has, and what the gun does to it
    const p = PA, u = (this.g - stay / 2 + 0.5 + 1) % 1, clip: ClipName = i.dash >= 0 ? "dash" : wR > 0.5 ? "run" : wG > 0.5 ? "creep" : "idle"; p.clear();
    if (this.wDash > 0.5 && i.dash >= 0) upright(p, "dash", cl(i.dash), s, J[0][1]);
    else if (skate) { upright(p, clip, ((clip === "run" ? this.ph / 0.62 : clip === "creep" ? this.ph : T / 2.4) % 1 + 1) % 1, s, J[0][1]); }
    else { upright(p, "idle", (T / 2.4) % 1, s, J[0][1]); if (wS > 0.01) { PB.clear(); upright(PB, "creep", u, s, J[0][1]); p.mix(PB, wR > 0.99 ? 0 : wS / max(0.001, 1 - wR)); } if (wR > 0.01) { PB.clear(); upright(PB, "run", u, s, J[0][1]); p.mix(PB, wR); } }
    const r = p.r, two = armed ? (h.one ? 0.35 : 1) : this.wCarry, calm = 1 - 0.62 * two * (1 - this.wDash); // both hands on something: the shoulders turn less
    const wH = armed ? 1 : 0, aim = wA * wH, tw = this.tw, sway = o.sway - 1, bnc = o.bounce; r[SPINE * 3 + 1] *= calm; r[CHEST * 3 + 1] *= calm; r[NECK * 3 + 1] *= mixN(1, 0.25, aim); r[HEAD * 3 + 1] *= mixN(1, 0.12, aim); r[HEAD * 3] *= mixN(1, 0.6, aim);
    if (wG > 0.01) { const w = TAU * u; p.a(HIPS, 0, sway * 0.08 * sin(w) * wG, sway * 0.045 * cos(w) * wG); p.a(SPINE, 0, 0, -sway * 0.045 * cos(w) * wG); }
    if (skate && aim > 0.01) { const q = aim * (1 - wR * 0.7); p.a(THIGHL, -0.42 * q, 0.1 * q, 0.06 * q); p.a(THIGHL + 1, 0.55 * q); p.a(FOOTL, -0.14 * q); p.a(THIGHR, 0.02 * q, -0.25 * q, -0.1 * q); p.a(THIGHR + 1, 0.4 * q); p.a(FOOTR, -0.4 * q); }
    // turning after them: the head first, then the chest, the hips a little, the feet last
    const back = this.back.to(0, dt), up = this.up.to(0, dt), bod = this.body.to(0, dt), tb = this.twistB.to(0, dt), hx = this.lagX.to(0, dt), hy = this.lagY.to(0, dt), hr = this.lagR.to(0, dt), wL = this.wLoad * wH, heavy = h.heavy * wH, twA = tw * max(aim, this.wThrow, i.stroke ? 1 : 0), blade = h.blade * o.blade, turnA = -blade * aim, sg = h.sight ? aim * (1 - wL) * (1 - this.wThrow) * (1 - 0.2 * wR) : 0;
    const hq = (twA * 0.14 + turnA * 0.25) * (1 - 0.85 * wG); p.a(HIPS, 0, hq); p.a(SPINE, bod * -0.35, twA * 0.46 + turnA * 0.55 - hq - tb * 0.4); p.a(CHEST, bod * -0.65, twA * 0.54 + turnA * 0.45 - tb * 0.6);
    { const lean = h.lean * aim + o.lean * (1 - wG) - heavy * 0.1 * (1 - aim) * (1 - wR) + (h.runs && this.shotT < 0.25 ? 0.05 * h.runs : 0) - heavy * 0.04 * wR + 0.2 * two * wR * (1 - 0.5 * aim) + 0.04 * wS; p.a(SPINE, lean * 0.5); p.a(CHEST, lean * 0.5); p.a(NECK, -lean * 0.35); p.a(HEAD, -lean * 0.4); p.a(HIPS, lf * 0.45, 0, ls * 0.45); p.a(SPINE, lf * 0.45, 0, ls * 0.45); p.a(HEAD, -lf * 0.5 - o.chin + bod * 0.35, -turnA * 0.5, o.tip * (1 - aim) - ls * 0.4); p.a(NECK, -lf * 0.3, -turnA * 0.45); }
    // the head comes forward and down to the sights; where it looks is settled below, once the chest is where it will be
    const stock = h.butt ? sg : 0; if (sg > 0.01) { p.a(CHEST, 0.06 * stock); p.a(NECK, mixN(0.14, 0.36, h.butt ? 1 : 0) * sg, 0, 0.19 * stock); }
    if (this.wCarry > 0.01) { p.a(SPINE, -0.12 * this.wCarry); p.a(CHEST, -0.06 * this.wCarry); }
    // swung and shoved, thrown, put down, brought down on someone
    let th = 0, bash = 0, put = 0, chop = 0; const st = i.strokeT;
    if (i.gun === "whip") { if (i.stroke === "swing" || i.stroke === "swingb") { const q = i.stroke === "swing" ? 1 : -1; th = st < 0.04 ? mixN(-1.05, -1.25, st / 0.04) : st < 0.2 ? mixN(-1.25, 1.35, ease((st - 0.02) / 0.18)) : mixN(1.35, 1.0, ease((st - 0.2) / 0.16)); th *= q; this.side = q; } else th = this.side * 1.0; th *= max(aim, i.stroke ? 1 : 0); const f = i.stroke ? bell(st, 0, 0.1, 0.36) : 0; p.a(HIPS, 0, th * 0.2); p.a(SPINE, 0.12 * f, th * 0.22); p.a(CHEST, 0.12 * f, th * 0.24, -0.06 * th); p.a(NECK, 0, -th * 0.28); p.a(HEAD, -0.12 * f, -th * 0.34); }
    if (i.stroke === "shove") { bash = st < 0.09 ? ease(st / 0.09) : st < 0.17 ? 1 : 1 - ease((st - 0.17) / 0.2); p.a(SPINE, 0.16 * bash); p.a(CHEST, 0.12 * bash); p.a(HEAD, -0.2 * bash); p.oz += 0.1 * bash; }
    if (i.stroke === "place") { put = bell(st, 0, 0.16, 0.45); p.a(HIPS, 0.2 * put); p.a(SPINE, 0.4 * put); p.a(CHEST, 0.3 * put); p.a(HEAD, -0.3 * put); }
    if (i.downT < 0.45) { const t = i.downT; chop = t < 0.05 ? -ease(t / 0.05) : t < 0.13 ? mixN(-1, 1, ease((t - 0.05) / 0.08)) : 1 - ease((t - 0.16) / 0.28); p.a(SPINE, 0.22 * chop); p.a(CHEST, 0.26 * chop, 0.2 * -chop); p.a(HEAD, -0.2 * chop); p.oz += 0.1 * max(0, chop); }
    let fling = 0; if (this.wThrow > 0.01) { const t = i.throwT; fling = i.cock || t < 0 ? -1 : t < 0.03 ? -ease(t / 0.03) : t < 0.09 ? mixN(-1, 1, ease((t - 0.03) / 0.06)) : t < 0.45 ? 1 - ease((t - 0.14) / 0.3) : 0; const q = fling * this.wThrow * o.arc ** 0.5; p.a(HIPS, 0.03 * q, -q * 0.22); p.a(SPINE, 0.17 * max(0, q) + 0.03 * min(0, q), -q * 0.26); p.a(CHEST, -0.02 + (q > 0 ? 0.18 : 0.05) * q, -q * 0.36, q * 0.08); p.oz += 0.06 * q; p.a(NECK, 0, q * 0.3); p.a(HEAD, 0, q * 0.36); }
    // winding up, humming along, shaking with the stream
    const run = !!h.runs && this.shotT < 0.2, wind = i.wound * wH; if (wind > 0.01) { const q = wind * wind; p.a(SPINE, i.gun === "gramophone" ? -0.1 * q : 0.08 * q); p.a(HEAD, -0.04 * q, 0, i.gun === "gramophone" ? 0.1 * sin(T * 6.3) * q : 0); if (i.gun === "gramophone") { p.a(HIPS, 0, 0, 0.05 * sin(T * 6.3) * q); p.a(CHEST, 0, 0, -0.05 * sin(T * 6.3) * q); } }
    const buzz = i.still ? 0 : (run ? 0.0035 * h.runs! : 0) + (i.gun === "spiker" ? 0.005 * wind : 0);
    // the coat hangs from the hips, a beat late
    const tail = this.tail.to(cl(-this.az * 0.006, -0.2, 0.2), dt), tailR = this.tailR.to(cl(this.ax * 0.005, -0.15, 0.15), dt); p.a(HIPS, -tail, 0, tailR); p.a(SPINE, tail, 0, -tailR);

    // ---------------------------------------------------------------- how high the hips are: sunk behind a gun, low when sneaking, never higher than the standing leg allows
    const fk = skate || this.wDash > 0.5; if (!fk) { p.oy = 0; p.oz *= 0.5; } solve(J, p, this.rows, 0);
    if (fk) this.fromClip(p); else {
      let drop = (0.012 + (h.sink + o.crouch) * aim * (1 - wG * 0.5) + 0.03 * heavy + 0.075 * wS + 0.05 * wR + 0.1 * bash + 0.16 * put + 0.05 * max(0, chop) + 0.05 * (i.gun === "spiker" ? wind : 0) + 0.03 * wL * rest + min(0.09, abs(this.az) * 0.0035)) * hopK; if (wG > 0.01) { const w = 2 * TAU * (this.g - stay / 2); drop += (0.022 * wR + 0.012 * wS) * bnc * cos(w) * hopK; } else if (this.who === "cass" || this.who === "juno") drop -= 0.008 * abs(sin(T * 5.2)) * rest; drop += abs(bod) * 0.12;
      let most = 1e9; for (let q = 0; q < 2; q++) { const f = this.feet[q], l = this.legs[q]; this.footAt(f, i, q); const d = Math.hypot(G[l.a * 12 + 3] - f.ax, G[l.a * 12 + 11] - f.az), L = (l.la + l.lb) * 0.992; if (f.down) most = min(most, f.ay + sqrt(max(0.05, L * L - d * d)) - G[l.a * 12 + 7]); }
      let y = min(-drop, most); if (fresh) this.pelvis = y; { const was = this.pelvis; this.pelvis = near(was, y, 26); if (this.pelvis > most) this.pelvis = max(most, min(this.pelvis, was) - 3.4 * dt); } this.sink(this.pelvis);
    }
    for (let q = 0; q < 2; q++) this.leg(q, i, fk);

    // ---------------------------------------------------------------- where the head looks: along the gun, at the hands in a reload with a look up before it is done
    let ga = tw * max(aim, i.stroke ? 1 : 0); if (!i.aiming && wA > 0.02) ga = tw * aim;
    if (this.wThrow > 0.01) this.look(this.wThrow * 0.8, tw, 0.02, 0);
    { const see = i.reload < 0 ? 0 : i.reload < 0.8 ? 1 - 0.75 * bell(i.reload, 0.24, 0.31, 0.38) * (h.heavy < 0.5 ? 1 : 0.4) : 1 - ease((i.reload - 0.8) / 0.12), wl = wL * see, w = max(aim * (1 - wL) * (h.sight ? 0.96 : 0.8), wl * 0.85) * (1 - this.wThrow) * (1 - this.wDash); if (w > 0.01) this.look(w, ga + 0.12 * wl, mixN(-0.03 * (1 - sg) - bod * 0.25, -0.5, wl), stock * 0.24 + o.tip * -0.5 * (1 - stock) * (1 - wl)); }

    // ---------------------------------------------------------------- the gun, then the arms to it
    set(C, (G[ARML * 12 + 3] + G[ARMR * 12 + 3]) / 2, (G[ARML * 12 + 7] + G[ARMR * 12 + 7]) / 2, (G[ARML * 12 + 11] + G[ARMR * 12 + 11]) / 2);
    this.facing = Math.atan2(G[CHEST * 12 + 2], G[CHEST * 12 + 10]); this.tall = C[1] / 1.36; const gs = h.s * k ** 0.85, low = this.place, wrS = wR * (1 - aim), wl = wL, breathe = i.still ? 0 : sin(T * 2.1) * 0.006 * rest;
    for (let q = 0; q < 6; q++) { let v = mixN(h.low[q], h.run[q], wR); if (i.sneak) v = mixN(v, h.aim[q], 0.55 * wS); v = mixN(v, h.aim[q], aim); PL[q] = mixN(v, h.load[q], wl); low[q] = v; }
    const ez = this.wEase * (1 - aim) * (1 - wl) * (1 - wG); if (ez > 0.99) {} else if (i.show && !h.one && PL[4] > 0.12) { const q = (1 - aim) * (1 - wl); PL[3] = mixN(PL[3], 0.92, q); PL[4] = mixN(PL[4], -0.46, q); PL[1] += 0.045 * q; PL[2] += 0.02 * q; }
    else if (h.heavy < 0.45) { const q = (1 - aim) * (1 - wR) * (1 - wl) * (1 - 0.6 * wS) * (h.one ? 0.2 : 1), e = o.rest; PL[0] += e[0] * q; PL[1] += e[1] * q; PL[3] += e[2] * q; PL[4] = min(max(PL[4], 0.8), PL[4] + e[3] * q); }
    if (ez > 0.001) { const e = EASY[o.ease], up = i.gun === "thumper" ? 0.03 : 0; for (let q = 0; q < 6; q++) PL[q] = mixN(PL[q], e[q], ease(ez)); PL[1] += up * ez; if (o.ease !== "side") PL[0] -= max(0, bodyOf(this.who).shoulder - 0.255) * 0.55 * ez; else PL[0] -= max(0, bodyOf(this.who).belly[0] - 0.17) * ez; }
    if (wl > 0.01) this.work(h, i, wl);
    PL[1] += (o.dy * (1 - aim * 0.6)) + breathe; PL[5] += o.roll * (h.sight || i.gun === "tramdoor" ? mixN(1, 0.2, aim) : 1) * (1 - wl) * (1 - ez); PL[0] += -0.02 * heavy * wrS;
    { const w = TAU * u, b = (wR * 0.016 + wS * 0.007) * o.loose * (1 - 0.5 * aim) * (1 - h.heavy * 0.3); PL[1] += b * cos(2 * w + 0.7); PL[0] += b * sin(w - 0.5) * 1.3; PL[4] += b * 1.8 * sin(2 * w + 0.4); PL[3] += b * 1.6 * sin(w - 0.4); }
    PL[2] += this.clear / k - back - 0.0 + 0.28 * bash; PL[4] += up - 0.5 * hy; PL[3] += hr * 0.35 * o.loose - tb * 0.4; PL[1] += hy * o.loose - 0.25 * (1 - this.raise) * 1.2; PL[4] -= (1 - this.raise) * 0.7; PL[0] += hx;
    if (buzz) { PL[0] += buzz * sin(T * 97); PL[1] += buzz * sin(T * 83 + 1); PL[4] += buzz * 2 * sin(T * 71); } if (i.gun === "spiker") PL[2] -= 0.06 * wind;
    if (i.gun === "gramophone") PL[5] += 0.08 * sin(T * 6.3) * wind; if (i.gun === "tarpot" && this.shotT < 0.5) PL[4] -= 0.5 * bell(this.shotT, -0.02, 0.05, 0.4);
    const ro = this.rack(h, i); // working the action nods the gun
    if (ro > 0) { if (h.rack === "lever") PL[4] += 0.16 * ro; else if (h.rack === "pump") { PL[2] += 0.02 * ro; PL[4] += 0.04 * ro; } else PL[4] += 0.05 * ro; }
    if (put) { PL[1] = mixN(PL[1], -0.62, put); PL[2] = mixN(PL[2], 0.52, put); PL[4] = mixN(PL[4], 0, put); PL[3] = mixN(PL[3], 0, put); }
    if (chop) { const q = chop < 0 ? -chop : 0, d = max(0, chop); PL[0] = mixN(PL[0], -0.12, q + d); PL[1] = mixN(mixN(PL[1], 0.18, q), -0.2, d); PL[2] = mixN(mixN(PL[2], 0.18, q), 0.5, d); PL[4] = mixN(mixN(PL[4], 1.5, q), -0.5, d); PL[3] = mixN(PL[3], 0.1, q + d); }
    if (this.wThrow > 0.01 && !h.one) { const q = this.wThrow * (1 - (i.toll ? 0 : 0)); PL[0] = mixN(PL[0], -0.24, q); PL[1] = mixN(PL[1], -0.36, q * 0.8); PL[2] = mixN(PL[2], 0.12 + this.clear, q * 0.7); PL[3] = mixN(PL[3], 0.1, q); PL[4] = mixN(PL[4], -0.35 * (1 - h.heavy * 0.6), q); }
    // which way the gun is meant: ahead of the hips when it is carried, at the target when it is not
    const base = ga + (1 - aim) * (r[SPINE * 3 + 1] + r[CHEST * 3 + 1] + r[HIPS * 3 + 1]) * 0.6;
    if (i.gun === "whip" && abs(th) > 0.001) { const a = base + th * 1.0, rr = mixN(0.36, 0.44, i.stroke ? bell(st, 0, 0.1, 0.36) : 0), q = min(1, abs(th)); PL[0] = mixN(PL[0], -0.1, q); PL[1] = mixN(PL[1], -0.1 + (th > 0 ? 0.05 : 0), q); turned(M, a, 0, 0); mul(GO, M, PL[0] * k * 0.8, PL[1] * k, rr * k); turned(GM, a + th * 0.35, 0.15, PL[5]); }
    else { turned(M, base, 0, 0); mul(GO, M, PL[0] * k, PL[1] * k, PL[2] * k); turned(GM, base + PL[3], PL[4], PL[5]); }
    for (let q = 0; q < 3; q++) GO[q] += C[q];
    // up to the eye: the sights on the line it looks along, the stock in the shoulder, and a shot turns the gun about the shoulder and not about the hand
    this.shrug = sg * (h.butt ? 1 : 0.4); const su = sg * (1 - bash) * (1 - put) * (1 - abs(chop)); if (su > 0.001) {
      const e = HEAD * 12, d = this.rows, v = this.eye, S = h.sight!, bt = h.butt, piv = bt ?? h.R.p; turned(M, base, 0, 0); // eye and shoulder, seen along the barrel
      for (let q = 0; q < 3; q++) T1[q] = d[e + q * 4] * v[0] + d[e + q * 4 + 1] * v[1] + d[e + q * 4 + 2] * v[2] + d[e + q * 4 + 3]; const o8 = ARMR * 12, sx = G[o8 + 3], syy = G[o8 + 7], sz = G[o8 + 11];
      const ex = M[0] * T1[0] + M[6] * T1[2], ez2 = M[2] * T1[0] + M[8] * T1[2], hx2 = M[0] * sx + M[6] * sz, hz2 = M[2] * sx + M[8] * sz, cz2 = M[2] * C[0] + M[8] * C[2];
      // where the pivot goes: across, up, ahead
      let ax = ex + (piv[0] - S[0]) * gs, ay = T1[1] - 0.004 + (piv[1] - S[1]) * gs, az = bt ? hz2 + this.pocket + this.clear * 0.3 : cz2 + (h.aim[2] + this.clear) * k + (piv[2]) * gs; if (bt) { ay = min(ay, syy + 0.105 * k); ax -= cl(ax - hx2 - 0.07 * k, 0, 0.09 * k) * 0.45; } void ez2;
      az -= back * (bt ? 0.45 : 1); set(T2, M[0] * ax + M[2] * az, ay + breathe * 0.4, M[6] * ax + M[8] * az); mul(T3, GM, piv[0] * gs, piv[1] * gs, piv[2] * gs); for (let q = 0; q < 3; q++) GO[q] += (T2[q] - T3[q] - GO[q]) * su;
    }

    // the hands: where each belongs, in the space of the body
    const by = h.by === "R"; this.wL = near(this.wL, h.one || (h.freeRun && wR > 0.5 && !i.aiming && !load) ? 0 : 1, 12); const lone = ez > 0.001 ? 1 - ease(ez * 1.6) : 1; let lw = armed ? this.wL * (1 - this.wThrow) * lone : 0; void by;
    this.grip(HR, h.R, gs); this.grip(HL, h.L, gs);
    if (armed) { // the gun comes closer when an arm is too short for it
      for (let n = 0; n < 5; n++) { if (h.skull && !(n & 1)) this.offFace(h.skull, gs, h.butt ? 0.22 : 0.06); this.pull(1, HR, h, gs, 1); if (lw > 0.5) this.pull(0, HL, h, gs, lw); }
      if (h.rack === "pump" && ro > 0) { HL.p[0] -= GM[2] * 0.085 * gs * ro; HL.p[1] -= GM[5] * 0.085 * gs * ro; HL.p[2] -= GM[8] * 0.085 * gs * ro; }
      else if (ro > 0 && (h.rack === "string" || h.rack === "crank")) { this.act(h, gs, ro, h.rack === "crank" ? this.shotT * 11 : -1); }
      if (h.rack === "lever" && ro > 0) { HR.p[1] -= 0.045 * gs * ro * GM[4]; mul(T1, GM, 0, -0.035 * ro * gs, 0.05 * ro * gs); for (let q = 0; q < 3; q++) HR.p[q] += T1[q]; }
      if (wl > 0.02) lw = this.reloading(h, i, gs, lw, wl);
    }
    if (this.wCarry > 0.01) { set(T1, 0.17, 0.93, 0.44 + this.clear); set(HL.p, T1[0], T1[1], T1[2]); set(HL.n, -0.95, 0.3, 0); set(HL.d, 0, 0.1, 1); set(HR.p, -T1[0], T1[1], T1[2]); set(HR.n, 0.95, 0.3, 0); set(HR.d, 0, 0.1, 1); lw = max(lw, this.wCarry * (1 - this.wThrow)); }
    // the free arm: from the clip, thrown, or out for balance
    const L = this.arms[0], R0 = this.arms[1]; this.freeArm(L, 1);
    if (h.one && armed) { const q = (0.35 + 0.65 * max(aim, i.stroke ? 1 : 0)) * (1 - 0.5 * wR); set(T1, (0.36 + 0.1 * o.arc * abs(th)) * k, -0.2 * k + 0.05 * abs(th), (0.16 - 0.2 * th) * k); for (let n = 0; n < 3; n++) T1[n] += C[n]; lerp(P, T1, q); }
    if (this.wThrow > 0.01) { const q = o.arc, a = tw; if (i.toll) set(T1, 0.2 * k, (0.34 + 0.12 * fling) * k, 0.2 * k); else if (fling < 0) set(T1, (0.26 + 0.06 * q) * k, 0.12 * k * q, -0.14 * k); else { const t = i.throwT, z = t < 0.09 ? ease((t - 0.03) / 0.06) : 1, dn = ease((t - 0.09) / 0.12); set(T1, mixN(0.3, mixN(0.08, -0.1, dn), z) * k, mixN(0.16, mixN(0.22, -0.18, dn), z) * k, mixN(-0.14, mixN(0.58, 0.46, dn), z) * k); } turned(M, a, 0, 0); mul(T2, M, T1[0], T1[1], T1[2]); for (let n = 0; n < 3; n++) T2[n] += C[n]; lerp(P, T2, this.wThrow); }
    if (o.akimbo && ez > 0.3 && lone < 0.05) { const q = bodyOf(this.who), hy2 = this.hip + this.pelvis + 0.1 * k; set(HL.p, q.waist[0] - 0.02, hy2, 0.03); set(HL.n, -0.9, -0.1, -0.2); set(HL.d, -0.3, -0.45, 0.8); lw = ease((ez - 0.3) / 0.5); this.arm(L, HL, lw, [1, -0.1, -0.55], -1); this.missL = -1; } else this.missL = armed && lw > 0.99 && wl < 0.02 && !ro && !put ? this.arm(L, HL, 1, h.elbowL, -1) : (this.arm(L, HL, lw, h.elbowL, -1), -1);
    this.freeArm(R0, -1); const rw = armed ? 1 : this.wCarry; this.missR = armed ? this.arm(R0, HR, rw, h.elbowR, 1) : (this.arm(R0, HR, rw, h.elbowR, 1), -1);
    if (!armed && !i.carry) this.missR = -1;
    this.gun.set(GM[0] * gs, GM[1] * gs, GM[2] * gs, GO[0], GM[3] * gs, GM[4] * gs, GM[5] * gs, GO[1], GM[6] * gs, GM[7] * gs, GM[8] * gs, GO[2], 0, 0, 0, 1);
    if (!load) this.holding = false; this.reload = i.reload; this.born = false;
  }

  /** Moves the gun out of the head it reached into: away and down, never up. let: how far it may touch, 0 to 1, as a stock does a cheek */
  private offFace(P3: Float64Array, gs: number, let_: number) {
    const o = HEAD * 12, d = this.rows, h = bodyOf(this.who).head, rx = h.w * 0.95, ry = (h.top - h.y) * 0.95, rz = h.d * 0.95;
    for (let n = 0; n < 6; n++) {
      let deep = let_, X = 0, Y = 0, Z = 0; for (let q = 0; q < P3.length; q += 3) { const px = P3[q] * gs, py = P3[q + 1] * gs, pz = P3[q + 2] * gs, x = GM[0] * px + GM[1] * py + GM[2] * pz + GO[0] - d[o + 3], y = GM[3] * px + GM[4] * py + GM[5] * pz + GO[1] - d[o + 7], z = GM[6] * px + GM[7] * py + GM[8] * pz + GO[2] - d[o + 11], a = (d[o] * x + d[o + 4] * y + d[o + 8] * z) / rx, b = (d[o + 1] * x + d[o + 5] * y + d[o + 9] * z - h.y) / ry, c = (d[o + 2] * x + d[o + 6] * y + d[o + 10] * z - h.z) / rz, e = 1 - sqrt(a * a + b * b + c * c); if (e > deep) { deep = e; X = a; Y = b; Z = c; } }
      if (deep <= let_ + 1e-4) return; const x = X / rx, y = min(0, Y / ry) - 0.6 / ry, z = max(Z, 0.25) / rz, l = sqrt(x * x + y * y + z * z) || 1, m = (deep - let_) * 0.13; set(T1, x / l, y / l, z / l); for (let q = 0; q < 3; q++) { const v = (d[o + q * 4] * T1[0] + d[o + q * 4 + 1] * T1[1] + d[o + q * 4 + 2] * T1[2]) * m; GO[q] += v; HL.p[q] += v; HR.p[q] += v; }
    }
  }
  /** turns the head to look a way, and keeps it on its neck */
  private look(w: number, yaw: number, pitch: number, roll: number) {
    const o = HEAD * 12, j = this.J[HEAD], d = this.rows; turned(M, yaw, pitch, roll); set(F, G[o + 2], G[o + 6], G[o + 10]); set(T1, M[2], M[5], M[8]); unit(lerp(F, T1, w)); set(U, G[o + 1], G[o + 5], G[o + 9]); set(T1, M[1], M[4], M[7]); off(lerp(U, T1, w), F); cross(N, U, F);
    for (let q = 0; q < 3; q++) { const p = o + q * 4; d[p] = G[p] = N[q]; d[p + 1] = G[p + 1] = U[q]; d[p + 2] = G[p + 2] = F[q]; d[p + 3] = G[p + 3] - (N[q] * j[0] + U[q] * j[1] + F[q] * j[2]); }
  }
  /** what the gun does in the hands over a reload: rolled to show the empty side, drawn in while the hand is at the belt, lifted to meet the full one, turned with the crank, then thrown home */
  private work(h: HoldDef, i: RigIn, wl: number) {
    const b = BEATS[i.gun as WeaponId].reload, p = i.reload < 0 ? 1 : i.reload, m = wl * (1 - 0.55 * h.heavy) * this.own.arc ** 0.5;
    for (const q of b) { const t = p - q.at; if (t < -0.16 || t > 0.16) continue; const a = bell(t, -0.13, -0.01, 0.12), s = bell(t, -0.015, 0.012, 0.08);
      if (q.what === "out") { PL[5] -= 0.34 * a * m; PL[4] += 0.14 * a * m; PL[1] += 0.02 * a * m; PL[4] -= 0.22 * s * m; }
      else if (q.what === "in") { PL[1] += 0.03 * a * m; PL[5] += 0.12 * a * m; PL[1] -= 0.035 * s * m; PL[4] += 0.1 * s * m; }
      else if (q.what === "pour") { PL[5] += 0.2 * a * m; PL[4] += 0.12 * a * m; }
      else if (q.what === "close") { PL[4] -= 0.26 * a * m; PL[5] += 0.3 * a * m; PL[1] -= 0.045 * s * m; PL[2] += 0.05 * s * m; }
      else { const w = (t / 0.12) * TAU; PL[4] += 0.035 * a * sin(w) * m; PL[5] += 0.06 * a * cos(w) * m; PL[1] -= 0.01 * a * sin(w) * m; } }
  }

  /** 0 to 1 while the action is worked by hand after a shot */
  private rack(h: HoldDef, i: RigIn): number { if (!h.rack || !i.gun || i.reload >= 0) return 0; const at = rackAt(i.gun, i.rate); if (at < 0) return 0; const w = h.rack === "lever" ? min(0.09, at * 0.9) : h.rack === "pump" ? min(0.13, at * 0.8) : min(0.2, at * 0.7), t = this.shotT; return t < at - w || t > at + w ? 0 : bell(t, at - w, at, at + w); }
  /** the left hand goes to what is drawn back or turned */
  private act(h: HoldDef, gs: number, w: number, turn: number) { const a = h.act, b = h.back; let x = a[0], y = a[1], z = a[2]; if (turn >= 0) { const r = h.turn ?? 0; y += sin(turn) * r; z += cos(turn) * r; } else if (b) { const q = ease((w - 0.35) / 0.65); x = mixN(a[0], b[0], q); y = mixN(a[1], b[1], q); z = mixN(a[2], b[2], q); } this.gunPoint(T1, x, y, z, gs); lerp(HL.p, T1, ease(w * 1.8)); }
  private gunPoint(o: Float64Array, x: number, y: number, z: number, gs: number) { mul(o, GM, x * gs, y * gs, z * gs); o[0] += GO[0]; o[1] += GO[1]; o[2] += GO[2]; }
  private grip(o: { p: Float64Array; n: Float64Array; d: Float64Array }, g: Grip, gs: number) { this.gunPoint(o.p, g.p[0], g.p[1], g.p[2], gs); unit(mul(o.n, GM, g.n[0], g.n[1], g.n[2])); unit(mul(o.d, GM, g.d[0], g.d[1], g.d[2])); }
  /** an arm that cannot reach brings the gun in, after the hand has slid back as far as it may */
  private pull(q: number, g: typeof HL, h: HoldDef, gs: number, w: number) {
    const l = this.arms[q], o = l.a * 12, far = (l.la + l.lb) * 0.985 + REACH * 0.5 * this.k; let x = g.p[0] - G[o + 3], y = g.p[1] - G[o + 7], z = g.p[2] - G[o + 11], d = sqrt(x * x + y * y + z * z), most = far + 0.03 * this.k; if (d <= most) return;
    const slip = q ? 0 : (h.L.slip ?? 0); if (slip) { const used = (h.L.p[2] - 0) * gs, can = min(slip * gs, d - most), b = -can; void used; g.p[0] += GM[2] * b; g.p[1] += GM[5] * b; g.p[2] += GM[8] * b; x = g.p[0] - G[o + 3]; y = g.p[1] - G[o + 7]; z = g.p[2] - G[o + 11]; d = sqrt(x * x + y * y + z * z); if (d <= most) return; }
    const e = ((d - most) / d) * w; GO[0] -= x * e; GO[1] -= y * e; GO[2] -= z * e; for (const s of BOTH) { s.p[0] -= x * e; s.p[1] -= y * e; s.p[2] -= z * e; }
  }
  /** the hand through a reload, beat by beat: to the gun, away with the empty, down to the belt, back with a full one, a turn of the handle, home */
  private reloading(h: HoldDef, i: RigIn, gs: number, lw: number, wl: number): number {
    const p = i.reload < 0 ? 1 : i.reload, b = BEATS[i.gun as WeaponId].reload, kk = this.k; if (p < 0) return lw; let n = 0; while (n < b.length && b[n].at < p) n++;
    // from: where the hand was at the last beat; to: where it is at the next one
    const prev = n ? b[n - 1] : null, next = n < b.length ? b[n] : null, t0 = prev ? prev.at : 0, t1 = next ? next.at : 0.97, e = cl((p - t0) / max(0.001, t1 - t0)), spot = (o: Float64Array, w: string | undefined, at: number) => { if (!w) copy(o, HL.p); else if (w === "out" || w === "in") this.gunPoint(o, h.mag[0], h.mag[1], h.mag[2], gs); else if (w === "pour") this.gunPoint(o, h.mag[0], h.mag[1] + 0.1, h.mag[2], gs); else { const a = (p - at) * 26, r = w === "close" ? 0 : (h.turn ?? 0.04); this.gunPoint(o, h.act[0], h.act[1] + sin(a) * r, h.act[2] + cos(a) * r, gs); } };
    copy(A, HL.p); spot(T1, prev?.what, t0); spot(T2, next?.what, t1);
    // by way of: away with the empty one, then the belt. A crank to a crank stays on it
    this.holding = !!h.item && next?.what !== undefined && (next.what === "in" || next.what === "pour") && (e > (prev?.what === "out" ? 0.55 : 0.45) || (!!h.item[2] && prev?.what === "out" && e < 0.5));
    const viaBelt = next?.what === "in" || next?.what === "pour", off1 = prev?.what === "out", turning = (prev?.what === "crank" || prev?.what === "wind") && (next?.what === "crank" || next?.what === "wind");
    if (turning) { const a = t0 + (p - t0), q = ((a - b[0].at) / 0.12) * TAU, r = h.turn ?? 0.05; this.gunPoint(T3, h.act[0], h.act[1] + sin(q) * r, h.act[2] + cos(q) * r, gs); }
    else if (viaBelt) { set(T3, 0.33 * kk, G[7] + 0.09 * kk, 0.16 * kk + this.clear); const m = off1 ? 0.55 : 0.45; if (off1 && e < 0.28) { this.gunPoint(Q, h.mag[0] + h.off[0], h.mag[1] + h.off[1], h.mag[2] + h.off[2], gs); lerp(copy(P, T1), Q, ease(e / 0.28)); copy(T3, P); } else if (e < m) { if (off1) this.gunPoint(T1, h.mag[0] + h.off[0], h.mag[1] + h.off[1], h.mag[2] + h.off[2], gs); lerp(copy(P, T1), T3, ease((e - (off1 ? 0.28 : 0)) / (m - (off1 ? 0.28 : 0)))); copy(T3, P); } else { lerp(T3, T2, ease((e - m) / (1 - m))); } }
    else { const m = ease(prev ? (next ? e : e * 1.5) : e * 1.15); lerp(copy(T3, T1), T2, m); T3[1] += sin(PI * m) * 0.03; }
    if (prev?.what === "pour" && next) { this.gunPoint(Q, h.mag[0], h.mag[1] + 0.1, h.mag[2], gs); lerp(copy(T3, Q), T2, ease((e - 0.6) / 0.4)); }
    lerp(HL.p, T3, wl); const away = min(1, sqrt((HL.p[0] - A[0]) ** 2 + (HL.p[1] - A[1]) ** 2 + (HL.p[2] - A[2]) ** 2) / 0.1); if (away > 0.01) { set(T1, -0.7, 0.1, 0.5); set(T2, -0.35, 0.05, 0.93); unit(lerp(HL.n, unit(T1), away * 0.8)); unit(lerp(HL.d, unit(T2), away * 0.6)); }
    if (this.holding) { const q = h.item![1] * kk ** 0.85, y = h.item![0] === "cell" ? -0.07 : h.item![0][1] === "_" && h.item![0][0] === "x" ? 0 : -0.06; this.item.set(GM[0] * q, GM[1] * q, GM[2] * q, HL.p[0] + GM[1] * y, GM[3] * q, GM[4] * q, GM[5] * q, HL.p[1] + GM[4] * y, GM[6] * q, GM[7] * q, GM[8] * q, HL.p[2] + GM[7] * y, 0, 0, 0, 1); }
    // each beat is felt in the gun
    if (this.reload >= 0 && prev && this.reload < prev.at && p >= prev.at) { this.up.hit(prev.what === "close" ? 0.12 : prev.what === "in" ? 0.09 : 0.05); this.lagY.hit(prev.what === "in" ? 0.022 : -0.012); this.body.hit(prev.what === "close" ? 0.03 : 0.012); }
    return max(lw, h.one ? wl : lw);
  }

  /** the hand where the clip has it, kept in P with the way it points in N and F */
  private freeArm(l: Limb, _side: number) { const o = l.b * 12, m = l.m * 12; set(P, G[o + 3], G[o + 7], G[o + 11]); set(E, G[m + 3], G[m + 7], G[m + 11]); this.dir(F, o, l.w0); this.dir(U, o, l.f0); }
  private dir(o: Float64Array, g: number, v: Float64Array) { return set(o, G[g] * v[0] + G[g + 1] * v[1] + G[g + 2] * v[2], G[g + 4] * v[0] + G[g + 5] * v[1] + G[g + 6] * v[2], G[g + 8] * v[0] + G[g + 9] * v[1] + G[g + 10] * v[2]); }
  /** Bends an arm so the palm is at g. w: 0 follows the clip (P, E, F, U), 1 the grip. side: 1 for the right one. Returns how far off the palm still is */
  private arm(l: Limb, g: typeof HL, w: number, el: V3 | undefined, side: number): number {
    const o = l.a * 12, kk = this.k, re = REACH * kk, de = DEEP * kk; set(S0, G[o + 3], G[o + 7], G[o + 11]); if (this.shrug > 0.01) { S0[1] += 0.022 * kk * this.shrug; if (side < 0) { S0[2] += 0.02 * kk * this.shrug; S0[0] -= 0.012 * kk * this.shrug; } }
    // a hand turns toward its forearm as far as the palm allows
    copy(N, g.n); copy(B, g.d); set(W, g.p[0] - S0[0], g.p[1] - S0[1] + 0.12, g.p[2] - S0[2]); unit(W); lerp(B, W, 0.3); off(B, N); const tx = g.p[0] - B[0] * re - N[0] * de, ty = g.p[1] - B[1] * re - N[1] * de, tz = g.p[2] - B[2] * re - N[2] * de;
    // thumb side, from the palm and the knuckles
    if (side > 0) cross(Q, B, N); else cross(Q, N, B);
    set(A, tx, ty, tz); if (w < 1) { lerp(A, P, 1 - w); unit(lerp(B, F, 1 - w)); lerp(Q, U, 1 - w); off(Q, B); }
    // the shoulder gives a few centimeters
    let x = A[0] - S0[0], y = A[1] - S0[1], z = A[2] - S0[2], d = sqrt(x * x + y * y + z * z); const L = (l.la + l.lb) * 0.985, give = cl(d - L * 0.93, 0, 0.06 * kk); if (give > 0) { S0[0] += (x / d) * give; S0[1] += (y / d) * give; S0[2] += (z / d) * give; x = A[0] - S0[0]; y = A[1] - S0[1]; z = A[2] - S0[2]; d = sqrt(x * x + y * y + z * z); }
    const far = d > L ? d - L : 0; if (d > L) { x *= L / d; y *= L / d; z *= L / d; d = L; } set(W, x / d, y / d, z / d);
    // the elbow: down and out, more so for some; or where the clip has it
    const ow = this.own.out; if (el) set(T1, -side * el[0], el[1], el[2]); else set(T1, -side * ((side > 0 ? 0.55 : 0.4) + ow), -1, -0.25); if (w < 1) { set(T2, E[0] - S0[0], E[1] - S0[1], E[2] - S0[2]); off(T2, W); off(T1, W); lerp(T1, T2, 1 - w); } off(T1, W);
    const m = cl((l.la * l.la - l.lb * l.lb + d * d) / (2 * d), -l.la, l.la), hh = sqrt(max(0, l.la * l.la - m * m)); set(E, S0[0] + W[0] * m + T1[0] * hh, S0[1] + W[1] * m + T1[1] * hh, S0[2] + W[2] * m + T1[2] * hh);
    set(U, E[0] - S0[0], E[1] - S0[1], E[2] - S0[2]); unit(U); set(F, S0[0] + x - E[0], S0[1] + y - E[1], S0[2] + z - E[2]); unit(F); cross(N, W, T1); unit(N); if (dot(cross(T2, U, F), N) < 0 && hh > 0.004) { N[0] = -N[0]; N[1] = -N[1]; N[2] = -N[2]; }
    this.bone(l.a, U, N, l.u0, l.n0, S0); // the forearm shares the twist between elbow and hand
    cross(T2, B, Q); set(T3, F[0], F[1], F[2]); copy(C, T2); off(C, T3); copy(T1, N); off(T1, T3); const near = dot(C, T1) < -0.6 ? 0.3 : 0.5; lerp(T1, C, near); off(T1, T3); this.bone(l.m, F, T1, l.w0, l.w1, E);
    set(T3, S0[0] + x, S0[1] + y, S0[2] + z); this.hand(l, T3); set(C, (G[ARML * 12 + 3] + G[ARMR * 12 + 3]) / 2, (G[ARML * 12 + 7] + G[ARMR * 12 + 7]) / 2, (G[ARML * 12 + 11] + G[ARMR * 12 + 11]) / 2); return far;
  }
  /** the hand: B along it, Q toward the thumb */
  private hand(l: Limb, at: Float64Array) { this.bone(l.b, B, Q, l.w0, l.f0, at); }
  /** turns a bone so that u0 points along u and n0 along n, with its joint at p */
  private bone(b: number, u: Float64Array, n: Float64Array, u0: Float64Array, n0: Float64Array, p: Float64Array) {
    const m0 = u0[1] * n0[2] - u0[2] * n0[1], m1 = u0[2] * n0[0] - u0[0] * n0[2], m2 = u0[0] * n0[1] - u0[1] * n0[0], k0 = u[1] * n[2] - u[2] * n[1], k1 = u[2] * n[0] - u[0] * n[2], k2 = u[0] * n[1] - u[1] * n[0], o = b * 12, d = this.rows, j = this.J[b];
    for (let r = 0; r < 3; r++) { const a = r === 0 ? k0 : r === 1 ? k1 : k2, x = u[r] * u0[0] + n[r] * n0[0] + a * m0, y = u[r] * u0[1] + n[r] * n0[1] + a * m1, z = u[r] * u0[2] + n[r] * n0[2] + a * m2, q = o + r * 4; d[q] = x; d[q + 1] = y; d[q + 2] = z; d[q + 3] = p[r] - (x * j[0] + y * j[1] + z * j[2]); }
  }

  /** where the ankle is for a foot that stands or swings there, in the space of the body */
  private footAt(f: Foot, i: RigIn, q: number) {
    const c = cos(i.yaw), n = sin(i.yaw), dx = f.x - i.x, dz = f.z - i.z, x = c * dx - n * dz, z = n * dx + c * dz, a = f.yaw - i.yaw, h = this.ankle, ball = h * 1.25, heel = h * 0.45, p = f.pitch; void q;
    // it rolls over the ball going up and over the heel coming down
    let y = f.y + h, fw = 0; if (p > 0) { y = f.y + ball * sin(p) + h * cos(p); fw = ball - ball * cos(p) + h * sin(p); } else if (p < 0) { y = f.y + heel * sin(-p) + h * cos(p); fw = -heel + heel * cos(p) + h * sin(p); }
    f.ax = x + sin(a) * fw; f.az = z + cos(a) * fw; f.ay = y;
  }
  /** wheels and lunges keep the legs of the clip, lowered until a foot touches */
  private fromClip(p: Pose) { let low = 9; for (const b of [FOOTL, FOOTR]) { const o = b * 12 + 4, d = this.rows, j = this.J[b]; for (const z of [j[2] - 0.04, j[2] + j[1] * 1.5]) low = min(low, d[o] * j[0] + d[o + 2] * z + d[o + 3]); } this.pelvis = -low; this.sink(-low); void p; for (let q = 0; q < 2; q++) { const f = this.feet[q], b = this.legs[q].b * 12; f.ax = G[b + 3]; f.ay = G[b + 7]; f.az = G[b + 11]; } }
  private sink(y: number) { for (let b = 0; b < BONES; b++) { G[b * 12 + 7] += y; this.rows[b * 12 + 7] += y; } }
  private leg(q: number, i: RigIn, fk: boolean) {
    if (fk) return; const l = this.legs[q], f = this.feet[q], o = l.a * 12; set(S0, G[o + 3], G[o + 7], G[o + 11]); let x = f.ax - S0[0], y = f.ay - S0[1], z = f.az - S0[2], d = sqrt(x * x + y * y + z * z); const L = (l.la + l.lb) * 0.999; if (d > L) { const e = L / d; x *= e; y *= e; z *= e; d = L; } const lo = abs(l.la - l.lb) + 0.12; if (d < lo) { const e = lo / d; x *= e; y *= e; z *= e; d = lo; }
    set(W, x / d, y / d, z / d); const a = cl(wrap(f.yaw - i.yaw), -0.95, 0.95) * 0.6 + G[2] * 0.4 + (q ? -0.12 : 0.12) * this.own.stand; set(T1, sin(a), 0.1, cos(a)); off(T1, W); const m = (l.la * l.la - l.lb * l.lb + d * d) / (2 * d), hh = sqrt(max(0, l.la * l.la - m * m)); set(E, S0[0] + W[0] * m + T1[0] * hh, S0[1] + W[1] * m + T1[1] * hh, S0[2] + W[2] * m + T1[2] * hh);
    set(U, E[0] - S0[0], E[1] - S0[1], E[2] - S0[2]); unit(U); set(F, S0[0] + x - E[0], S0[1] + y - E[1], S0[2] + z - E[2]); unit(F); cross(N, W, T1); unit(N); this.bone(l.a, U, N, l.u0, l.n0, S0); this.bone(l.m, F, N, l.w0, l.w1, E);
    turned(M, f.yaw - i.yaw, -f.pitch, 0); const j = this.J[l.b], r = this.rows, b = l.b * 12, X = S0[0] + x, Y = S0[1] + y, Z = S0[2] + z; for (let n = 0; n < 3; n++) { r[b + n * 4] = M[n * 3]; r[b + n * 4 + 1] = M[n * 3 + 1]; r[b + n * 4 + 2] = M[n * 3 + 2]; r[b + n * 4 + 3] = (n === 0 ? X : n === 1 ? Y : Z) - (M[n * 3] * j[0] + M[n * 3 + 1] * j[1] + M[n * 3 + 2] * j[2]); }
  }
}
