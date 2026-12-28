/** The pieces of Terminus Nine that stand still: platform, yard, plots, guild hall. Built from the kit plus painted shapes. */
import * as THREE from "three";
import type { BuildingId } from "../core/meta";
import type { RoomId } from "../core/guild";
import type { LandId } from "../core/landmarks";
import type { Pack } from "./pack";
import { Merge, paint } from "./world";
import { Shape } from "./bells";

/** height of the platform floor above the yard */
export const PY = 0.42;
export const HERO = { x: 0, z: 1.5 }, FIRE = { x: -1.75, z: -0.35 }, TRAM = { x: -7.6, z: -4.7 };
/** where the platform bell hangs */
export const BELL_X = -0.72;
export const PLOTS: { id: BuildingId; model: string; x: number; z: number; r: number; h: number; chimney?: [number, number, number] }[] = [
  { id: "bunkhouse", model: "depot_bunkhouse", x: -6.9, z: -14.6, r: 0.2, h: 5.9, chimney: [1.5, 6, -0.9] }, { id: "infirmary", model: "depot_infirmary", x: 6.9, z: -14.6, r: -0.2, h: 5.3, chimney: [2.2, 5.4, -1] },
  { id: "workshop", model: "depot_workshop", x: -7.2, z: -25.4, r: 0.2, h: 5.5, chimney: [2.8, 5.6, 0.4] }, { id: "foundry", model: "depot_foundry", x: 7.2, z: -25.4, r: -0.2, h: 7.5, chimney: [2.5, 7.6, -1.2] },
  { id: "greenhouse", model: "depot_greenhouse", x: -6.6, z: -36, r: 0.16, h: 4.1 }, { id: "mast", model: "depot_mast", x: 5.8, z: -36, r: -0.2, h: 12.8 },
];
/** a small light: where, how wide, color, strength, and whether it also lights the floor */
export interface Lamp { x: number; y: number; z: number; r: number; c: number; a: number; floor?: number; fy?: number }
export const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

/** Puts kit models and painted shapes together, then makes one mesh of them. */
export class Build {
  m = new Merge(); /** pieces added while this is on cast no shadow */ flat = false; lamps: Lamp[] = []; private M = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(); private base = new THREE.Matrix4(); private p = new THREE.Vector3(); private s = new THREE.Vector3(); private boxes = new Map<string, THREE.BufferGeometry>();
  constructor(private kit: Pack) {}
  /** everything after this is placed relative to here */
  at(x = 0, y = 0, z = 0, r = 0) { this.base.makeRotationY(r).setPosition(x, y, z); return this; }
  private mat(x: number, y: number, z: number, rx: number, ry: number, rz: number, a: number, b: number, c: number) { this.M.compose(this.p.set(x, y, z), this.q.setFromEuler(this.e.set(rx, ry, rz, "YXZ")), this.s.set(a, b, c)); return this.M.premultiply(this.base); }
  put(n: string, x: number, y: number, z: number, r = 0, s = 1, tint: number | null = null, rx = 0, rz = 0) { if (this.kit.has(n)) this.m.add(this.kit.geometry(n), this.mat(x, y, z, rx, r, rz, s, s, s), tint, !this.flat); return this; }
  geo(g: THREE.BufferGeometry, x: number, y: number, z: number, r = 0, s = 1, rx = 0, rz = 0) { this.m.add(g, this.mat(x, y, z, rx, r, rz, s, s, s)); return this; }
  /** a painted box standing on y */
  box(w: number, h: number, d: number, col: number, x: number, y: number, z: number, o: { r?: number; rx?: number; rz?: number; glow?: number; rough?: number } = {}) { const k = `${col}|${o.glow ?? 0}|${o.rough ?? 0.9}`; let g = this.boxes.get(k); if (!g) { g = bevel(col, o.rough ?? 0.9, o.glow ?? 0); this.boxes.set(k, g); } this.m.add(g, this.mat(x, y + h / 2, z, o.rx ?? 0, o.r ?? 0, o.rz ?? 0, w, h, d), null, !this.flat); return this; }
  /** a thin round bar from one point to another */
  bar(a: [number, number, number], b: [number, number, number], r: number, col: number, glow = 0) { const v = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), L = v.length(), k = `c${col}|${glow}`; let g = this.boxes.get(k); if (!g) { g = paint(new THREE.CylinderGeometry(1, 1, 1, 6, 1), col, 0.7, glow, 0.03); this.boxes.set(k, g); } this.M.compose(this.p.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), this.q.setFromUnitVectors(UP, v.normalize()), this.s.set(r, L, r)); this.m.add(g, this.M.premultiply(this.base), null, !this.flat && r > 0.03); return this; }
  lamp(x: number, y: number, z: number, r: number, c = 0xffc478, a = 0.8, floor = 0, fy = 0.06) { const v = new THREE.Vector3(x, y, z).applyMatrix4(this.base); this.lamps.push({ x: v.x, y: v.y, z: v.z, r, c, a, floor, fy }); return this; }
  /** a sagging wire with small bulbs */
  string(a: [number, number, number], b: [number, number, number], sag: number, n: number, cols = [0xffc878]) {
    const P = (k: number): [number, number, number] => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - sag * 4 * k * (1 - k), a[2] + (b[2] - a[2]) * k];
    const was = this.flat; this.flat = true; for (let i = 0; i < n; i++) { this.bar(P(i / n), P((i + 1) / n), 0.012, 0x2b2f30); if (!i) continue; const p = P(i / n), c = cols[i % cols.length]; this.box(0.07, 0.1, 0.07, c, p[0], p[1] - 0.11, p[2], { glow: 1 }); this.lamp(p[0], p[1] - 0.06, p[2], 0.26, c, 0.5); }
    this.flat = was; return this;
  }
  street(x: number, z: number, r: number, y = 0, floor = 3.6) { this.put("lamp_street", x, y, z, r); return this.lamp(x + 0.6 * Math.cos(r), y + 3.42, z - 0.6 * Math.sin(r), 1.15, 0xffc478, 0.85, floor, y + 0.05); }
  /** a small ring on a cord, for charms */
  ring(r: number, c: number) { return paint(new THREE.TorusGeometry(r, r * 0.28, 8, 16), c, 0.5, 0.25); }
  mesh(mat: THREE.Material, cast = true, grade?: Grade): THREE.Mesh | null { const g = this.m.build(); if (!g) return null; if (grade) regrade(g, grade); const m = new THREE.Mesh(g, mat), n = this.m.castN; m.castShadow = cast && n > 0; m.receiveShadow = true; if (n && n < g.index!.count) { m.onBeforeShadow = () => g.setDrawRange(0, n); m.onAfterShadow = () => g.setDrawRange(0, Infinity); } for (const b of this.boxes.values()) b.dispose(); this.boxes.clear(); return m; }
}
const UP = new THREE.Vector3(0, 1, 0);
/** unit box with a darker underside, so plain shapes still show form in the dark */
function bevel(col: number, rough: number, glow: number) { const g = paint(new THREE.BoxGeometry(1, 1, 1), col, rough, glow, 0.03), n = g.attributes.normal, c = g.attributes.color.array as Uint8Array, p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = glow ? 1 : n.getY(i) > 0.5 ? 1.06 : n.getY(i) < -0.5 ? 0.6 : p.getY(i) < 0 ? 0.76 : 0.96; for (let j = 0; j < 3; j++) c[i * 4 + j] = Math.min(255, c[i * 4 + j] * k); } return g; }
/** changes color and glow by place: returns red, green, blue and glow factors */
export type Grade = (x: number, y: number, z: number) => [number, number, number, number];
export function regrade(g: THREE.BufferGeometry, f: Grade) { const p = g.attributes.position.array as Float32Array, c = g.attributes.color.array as Uint8Array, m = g.attributes.mat.array as Uint8Array; for (let i = 0; i < p.length / 3; i++) { const k = f(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]); for (let j = 0; j < 3; j++) c[i * 4 + j] = Math.max(0, Math.min(255, c[i * 4 + j] * k[j])); m[i * 4 + 2] = Math.min(255, m[i * 4 + 2] * k[3]); } }

/** a bell that can swing: hangs from its own origin */
export function bellGeometry(r = 0.3): THREE.BufferGeometry {
  const pts = [[0.02, 0], [0.22, -0.02], [0.4, -0.1], [0.5, -0.32], [0.55, -0.7], [0.66, -1.0], [0.86, -1.24], [0.98, -1.34], [0.98, -1.4], [0.84, -1.38], [0.6, -1.1]].map(([x, y]) => new THREE.Vector2(x * r, y * r));
  const g = paint(new THREE.LatheGeometry(pts, 20), 0xc98434, 0.42, 0, 0.03), p = g.attributes.position, c = g.attributes.color.array as Uint8Array, m = g.attributes.mat.array as Uint8Array;
  for (let i = 0; i < p.count; i++) { const y = -p.getY(i) / r, band = (y > 0.95 && y < 1.05) || (y > 0.2 && y < 0.3) ? 1.25 : y > 1.33 ? 1.15 : 1; for (let j = 0; j < 3; j++) c[i * 4 + j] = Math.min(255, c[i * 4 + j] * band); m[i * 4 + 1] = 90; }
  const clap = paint(new THREE.SphereGeometry(r * 0.17, 8, 6).translate(0, -r * 1.45, 0), 0x6b5236, 0.6), top = paint(new THREE.TorusGeometry(r * 0.16, r * 0.05, 6, 10).translate(0, r * 0.12, 0), 0x8a5c2a, 0.5), k = new Merge(), I = new THREE.Matrix4(); for (const x of [g, clap, top]) k.add(x, I); return k.build()!;
}

export function groundGeometry(town = true): THREE.BufferGeometry {
  const g0 = new THREE.PlaneGeometry(150, 110, 84, 62).rotateX(-Math.PI / 2).translate(0, 0, -28), p = g0.attributes.position, wave = (x: number, z: number) => Math.sin(x * 0.55 + Math.sin(z * 0.4) * 1.7) * Math.cos(z * 0.47 + 1), out = (x: number, z: number) => (z > -7 ? -9 : Math.max(Math.abs(x) - 12.5, -z - 41));
  if (town) for (let i = 0; i < p.count; i++) { const e = out(p.getX(i), p.getZ(i)); if (e > 4) p.setY(i, Math.min(3.4, (e - 4) * 0.16) * Math.min(1, (-7 - p.getZ(i)) / 4) + wave(p.getX(i), p.getZ(i)) * 0.2); } g0.computeVertexNormals();
  const g = paint(g0, 0x808080, 0.96, 0, 0.05), c = g.attributes.color.array as Uint8Array, mix = (a: number[], b: number[], k: number) => a.map((v, i) => v + (b[i] - v) * Math.max(0, Math.min(1, k)));
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), n = hash(Math.round(x * 3) + Math.round(z * 3) * 57), big = wave(x, z); let k = [126, 112, 90];
    k = mix(k, [96, 112, 68], out(x, z) / 3 + big * 0.3); k = mix(k, [104, 120, 72], (big - 0.35) * 1.3 * (Math.abs(x) > 2.4 ? 1 : 0)); if (town) { k = mix(k, [138, 126, 108], 1 - Math.abs(x) / 3.2); if (z > -7.4) k = mix(k, [112, 108, 102], 1); if (z > -2) k = [84, 92, 84]; } else k = mix([98, 112, 74], [140, 126, 104], 1.1 - Math.hypot(x, (z + 24) * 0.8) / 9);
    for (let j = 0; j < 3; j++) c[i * 4 + j] = Math.max(30, k[j] * (0.92 + n * 0.14 + big * 0.05));
  }
  return g;
}

/** the platform where the Ringer waits */
export function platform(b: Build) {
  const x0 = -28, x1 = 13, z0 = -2.75;
  b.at().box(x1 - x0, PY - 0.03, 9.6, 0x6d6459, (x0 + x1) / 2, 0, z0 + 4.8);
  b.flat = true; let i = 0; for (let x = x0; x < x1 - 0.1; x += 1.25) for (let k = 0; k < 7; k++) { const z = z0 + 0.42 + k * 1.25 + 0.6, t = hash(++i), c = [0x7f7a72, 0x746f69, 0x88827a, 0x6b6763, 0x7c746a][Math.floor(t * 5)]; b.box(1.226, 0.05 + (t > 0.93 ? 0.012 : 0), 1.226, c, x + 0.62, PY - 0.045, z, { r: (t - 0.5) * 0.012 }); }
  for (let x = x0; x < x1; x += 1.1) { b.box(1.07, 0.07, 0.42, Math.round((x - x0) / 1.1) % 2 ? 0xd9a53a : 0xcb9630, x + 0.54, PY - 0.045, z0 + 0.2); b.box(1.04, 0.3, 0.05, 0x7c4c3a, x + 0.54, 0.05, z0 - 0.02); }
  b.flat = false;
  // the fire and the people around it
  const { x, z } = FIRE; for (let k = 0; k < 9; k++) { const a = (k / 9) * 6.283; b.box(0.3, 0.16, 0.2, k % 2 ? 0x8f5a44 : 0x7d6a5c, x + Math.cos(a) * 0.62, PY, z + Math.sin(a) * 0.62, { r: -a + 1.57 }); }
  b.put("campfire", x, PY, z, 0, 0.95); b.put("log", x - 0.2, PY, z - 1.15, 0.05, 0.8).put("crate", x - 1.35, PY, z + 0.1, 0.3, 0.72).put("sofa", x - 1.3, PY, z - 1.2, 0.9, 1);
  b.put("radio_set", x - 2.4, PY, z - 1.1, 0.7, 0.9).put("woodpile", x - 2.3, PY, z + 0.4, 1.2, 0.8).put("plant_pot", x - 3.2, PY, z - 1.4).put("bench", x - 3.8, PY, z + 0.2, 1.3);
  // right side: luggage, lamp, sign and bell
  b.street(2.35, -1.7, Math.PI, PY, 3); b.put("crate", 2.5, PY, -0.6, 0.3).put("crate", 3.35, PY, -0.75, -0.2, 1.05).put("crate", 2.85, PY + 0.8, -0.7, 0.7, 0.8).put("barrel", 3.7, PY, 0.2).put("stash", 2.55, PY, 0.35, -0.5, 0.95).put("cache_scrap", 3.2, PY, 0.75, -0.2).put("handcart", 4.6, PY, -0.5, 0.8).put("plant_pot", 1.75, PY, -2, 0.4).put("bench", 5.6, PY, -1.6, 0.05).put("trader_cart", 7.6, PY, -0.9, -0.3).put("sign_post", 6.5, PY, -1.9, 0.1).put("phonebox", 9.6, PY, -1.7, -0.1).put("vending", 10.9, PY, -1.7, 0);
  b.bar([-3.2, PY, -2.2], [-3.2, PY + 3.4, -2.2], 0.06, 0x24564c).bar([-3.2, PY + 3.4, -2.2], [-3.2, PY + 3.75, -2.2], 0.03, 0xc98a3a);
  b.string([-3.2, PY + 3.3, -2.2], [2.35, PY + 3.9, -1.7], 0.5, 13, [0xffc878, 0xffb055, 0xffd9a0]); b.string([2.35, PY + 3.9, -1.7], [9.6, PY + 2.6, -1.7], 0.55, 12, [0xffc878, 0xffb055, 0xffd9a0]); b.string([-3.2, PY + 3.3, -2.2], [-12.4, PY + 3.5, -2], 0.6, 15, [0xffc878, 0xffb055, 0xffd9a0]);
  // bell gallows at the platform edge
  b.bar([BELL_X + 0.67, PY, -2.25], [BELL_X + 0.67, PY + 2.8, -2.25], 0.055, 0x2c6a5c).bar([BELL_X + 0.67, PY + 2.72, -2.25], [BELL_X - 0.05, PY + 2.72, -2.25], 0.04, 0x2c6a5c).bar([BELL_X + 0.67, PY + 2.3, -2.25], [BELL_X + 0.27, PY + 2.72, -2.25], 0.025, 0xc98a3a);
  b.box(0.95, 0.36, 0.06, 0x1d5348, 4.2, PY + 2.2, -2.2).box(0.85, 0.05, 0.08, 0xd9a24a, 4.2, PY + 2.48, -2.2).box(0.85, 0.05, 0.08, 0xd9a24a, 4.2, PY + 2.22, -2.2).bar([4.2, PY, -2.22], [4.2, PY + 2.3, -2.22], 0.05, 0x3c4644);
  // tracks and the tram
  b.flat = true; for (let q = -30; q <= 22; q += 4) { b.put("rail", q, 0, TRAM.z); b.put("rail", q + 1, 0, TRAM.z - 3.2); } b.put("signal", 4.4, 0, -6.2, 0.2).put("buffer", 16, 0, TRAM.z);
  b.flat = false; b.lamp(4.4, 3.3, -6.0, 0.7, 0xff5a3a, 0.7);
  // where the Ringers line up: a covered platform with plinths in front
  b.put("depot_platform", RING.x, PY - 0.3, -0.7, 0, 1); for (let k = 0; k < 7; k++) b.lamp(RING.x - 4.2 + k * 1.4, PY + 2.6, 0.2, 0.55, 0xffc878, 0.7); b.lamp(RING.x, PY + 0.4, 0.2, 0.01, 0xffb866, 0.01, 4.6, PY + 0.36);
  b.put("mannequin", RING.x - 4.6, PY, 2.2, 0.6).put("crate", RING.x + 4.6, PY, 2.3, 0.3).put("barrel", RING.x + 5.4, PY, 1.9);
}
/** the tram's own lights, measured from its middle */
export const TRAM_LAMPS: Lamp[] = [{ x: 5.98, y: 1.22, z: 0.7, r: 0.62, c: 0xffe6b0, a: 0.34 }, { x: 5.98, y: 1.22, z: -0.7, r: 0.62, c: 0xffe6b0, a: 0.34 }, { x: 8.9, y: 0.1, z: 0, r: 0.01, c: 0xffe2a8, a: 0, floor: 3.4, fy: 0.36 }, ...Array.from({ length: 6 }, (_, k) => ({ x: -4 + k * 1.7, y: 2, z: 1.7, r: 1.5, c: 0xffb866, a: 0.1, floor: 1.7, fy: PY + 0.05 }))];
export const RING = { x: -20, gap: 1.3, z: 2.6 };
/** the round stand a Ringer waits on */
export function plinth(b: Build, x: number, y: number, z: number, own: boolean) { const g = paint(new THREE.CylinderGeometry(0.56, 0.64, 0.2, 22).translate(0, 0.1, 0), own ? 0x2a6052 : 0x4a5150, 0.8), rim = paint(new THREE.TorusGeometry(0.565, 0.035, 6, 24).rotateX(Math.PI / 2).translate(0, 0.2, 0), own ? 0xe0a548 : 0x767c78, 0.5, own ? 0.25 : 0), top = paint(new THREE.CylinderGeometry(0.5, 0.5, 0.02, 22).translate(0, 0.205, 0), own ? 0xb3a88f : 0x6a6e6b, 0.9); b.geo(g, x, y, z).geo(rim, x, y, z).geo(top, x, y, z); }

/** lane, lamps and clutter between the buildings */
export function yard(b: Build) {
  b.at(); b.flat = true; let i = 0; for (let z = -8.6; z > -43; z -= 0.92) for (let k = -2; k <= 2; k++) { const t = hash(++i * 1.7); if (Math.abs(k) === 2 && t < 0.35) continue; b.box(0.86, 0.07 + t * 0.03, 0.78, [0x9a9080, 0x8b8274, 0xa69a86, 0x7f786c][Math.floor(t * 4)], k * 0.95 + (t - 0.5) * 0.14 + (i % 2 ? 0.1 : -0.1), 0, z + (t - 0.5) * 0.1, { r: (t - 0.5) * 0.24 }); }
  b.flat = false; for (const [z, s] of [[-10.6, 1], [-19.8, -1], [-20.4, 1], [-30.6, -1], [-31, 1], [-41, -1], [-41, 1]] as const) b.street(s * 3, z, s > 0 ? Math.PI : 0, 0, 3.8);
  b.street(-3, -9.4, 0, 0, 3.4);
  b.string([-3, 4, -9.4], [3, 4, -10.6], 0.5, 10).string([-3, 4, -19.8], [3, 4, -20.4], 0.5, 10).string([-3, 4, -30.6], [3, 4, -31], 0.5, 10);
  b.put("fountain", 0, 0, -25.4, 0, 0.62); b.lamp(0, 0.7, -25.4, 0.7, 0x9fd8e0, 0.3, 2);
  for (const [n, x, z, r, s] of [["bench", -1.9, -17.6, 1.57, 1], ["bench", 1.9, -28.4, -1.57, 1], ["planter", 2.1, -13, 0, 1], ["planter", -2.1, -23, 0, 1], ["planter", 2.1, -34, 0, 1], ["market_stall", -2.9, -31.9, 1.3, 0.9], ["handcart", 1.5, -18.8, 0.6, 1], ["barrel", 2.6, -30, 0, 1], ["crate", 2.5, -21.4, 0.2, 1], ["mailbox", -2.3, -11.4, 0.3, 1], ["swing", 11.4, -30.4, 0.5, 0.9], ["car_b", -12, -30.6, 1.2, 1], ["container", 12.6, -21, 1.45, 0.9], ["spool", -11.6, -20.2, 0.4, 1], ["pallet_goods", -10.6, -20.6, 0.2, 1], ["woodpile", 11.4, -10, 0.2, 1.2], ["tent", -12.4, -9.4, 0.7, 1], ["firebarrel", -10.4, -8.6, 0, 1]] as const) b.put(n, x, 0, z, r, s, n === "car_b" ? 0x3d7d8c : n === "container" ? 0xb5482f : null);
  b.lamp(-10.4, 1.05, -8.6, 0.9, 0xff8a3a, 0.8, 3);
  b.flat = true; for (let k = 0; k < 26; k++) { const s = k % 2 ? 1 : -1; b.put(["tallgrass", "fern", "bush", "tallgrass"][k % 4], s * (3.2 + hash(k) * 9), 0, -9 - hash(k + 40) * 32, k, 0.7 + hash(k + 9) * 0.5); }
  for (let z = -8; z > -42; z -= 1.42) for (const s of [-1, 1]) if (hash(z * s) > 0.1) b.put("fence", s * 13.6, 0, z, Math.PI / 2, 1.4, null, 0, (hash(z + s) - 0.5) * 0.08);
}
/** trees, wall and the dark town behind it all. Too far off for shadows */
export function backdrop(b: Build, guild: boolean) {
  b.at(); for (let i = 0; i < 24; i++) { const s = i % 2 ? 1 : -1, k = Math.floor(i / 2) * 1.6; b.put(["pine_a", "pine_c", "tree_oak", "pine_b"][(i * 3 + Math.floor(k)) % 4], s * (17 + hash(i) * 7 + (k < 3 ? 1 : 0)), 0.3, -6 - k * 2.25 - hash(i + 5) * 1.5, i, 1 + hash(i + 3) * 0.45); }
  for (let i = 0; i < 9; i++) { if (guild && i === 4) continue; const x = -26 + i * 6.5; b.box(6.4, 2.7, 0.2, i % 2 ? 0x6f6a62 : 0x7b756b, x, 0.2, -46.2).box(6.4, 0.7, 0.24, 0x23594c, x, 2.4, -46.2).box(0.3, 3.4, 0.4, 0x3d4a48, x - 3.2, 0.2, -46.2); if (i % 2) b.put("noisewall", x, 0.2, -46, 0, 1); }
  for (let i = 0; i < 7; i++) { const x = -27 + i * 9; if (guild && Math.abs(x) < 5) continue; b.put(["rimhouse_a", "rimhouse_c", "rimhouse_b"][i % 3], x, 0.5, -55 - (i % 2) * 5, (hash(i) - 0.5) * 0.3, 1.55); }
  if (guild) { b.put("guildhall", 0, 0.1, -49.5, 0, 1.15); b.lamp(0, 11.3, -48, 2.2, 0xffb45a, 0.6).lamp(-4, 2.4, -44, 2.4, 0xffc478, 0.5, 5).lamp(4, 2.4, -44, 2.4, 0xffc478, 0.5, 5); }
  b.put("tank", -15, 0.2, -44, 0, 1.6).put("crane", 25, 1, -40, 0.9, 1);
}

const BRICK = 0x94604a, WOOD = 0xa9794a, POLE = 0xb98a50, CREAM = 0xf0dfb8, BRASS = 0xe0a548;
/** a place where something could be built: footing, half a wall, scaffolding, materials and a sign */
export function plot(b: Build, id: BuildingId) {
  b.box(7.6, 0.07, 6.6, 0x7b6547, 0, 0, 0).box(5.6, 0.34, 0.32, BRICK, 0, 0.05, -2).box(5.6, 0.34, 0.32, BRICK, 0, 0.05, 1.7).box(0.32, 0.34, 3.7, BRICK, -2.7, 0.05, -0.1).box(0.32, 0.34, 3.7, BRICK, 2.7, 0.05, -0.1).box(5.1, 0.12, 3.4, 0x948a7a, 0, 0.05, -0.15);
  for (let i = 0; i < 4; i++) b.put(i === 1 ? "panel_brick_window" : i === 3 ? "panel_brick_worn" : "panel_brick_plain", -2.2 + i, 0.3, -2, 0); for (let r = 0; r < 5; r++) for (let i = 0; i < 5 - r; i++) b.box(0.42, 0.17, 0.26, i % 2 ? 0xa36a50 : 0x8a5844, 2.62 - 0.02 * r, 0.4 + r * 0.18, -1.6 + i * 0.46 + (r % 2) * 0.2, { r: 1.57 });
  // scaffolding: poles, planks, braces, ladder and a tarp
  for (const x of [-2.9, -0.6, 1.7]) for (const z of [-1.35, -0.25]) b.bar([x, 0.05, z], [x, 4.3, z], 0.055, POLE); for (const y of [1.55, 3.05]) { for (const z of [-1.1, -0.8, -0.5]) b.box(5, 0.07, 0.28, z === -0.8 ? 0xb98955 : WOOD, -0.6, y, z); b.bar([-3.1, y - 0.03, -0.25], [1.9, y - 0.03, -0.25], 0.04, POLE).bar([-3.1, y + 0.75, -0.25], [1.9, y + 0.75, -0.25], 0.035, POLE); }
  b.bar([-2.9, 0.1, -0.2], [-0.6, 1.55, -0.2], 0.035, POLE).bar([-0.6, 1.6, -0.2], [1.7, 3.05, -0.2], 0.035, POLE); for (const x of [1.95, 2.35]) b.bar([x, 0.05, 0.9], [x - 0.3, 3.4, -0.2], 0.035, 0xc79a5c); for (let k = 1; k < 9; k++) b.bar([1.95 - k * 0.033, k * 0.37, 0.9 - k * 0.122], [2.35 - k * 0.033, k * 0.37, 0.9 - k * 0.122], 0.026, 0xc79a5c);
  b.box(2.2, 0.05, 1.3, 0x3f7f8f, -1.8, 4.2, -0.8, { rx: 0.18 }).box(2.2, 1.0, 0.04, 0x37707f, -1.8, 3.25, -0.18, { rx: -0.05 });
  b.flat = true; b.put("crate", -2.4, 0.07, 2.4, 0.2).put("crate", -1.5, 0.07, 2.6, -0.3, 0.9).put("crate", -2.1, 0.85, 2.45, 0.7, 0.75).put("pallet_goods", 2.9, 0.07, 2.5, 0.2).put("woodpile", 1.3, 0.07, 2.6, 0.05, 0.95).put("barrel", -3.3, 0.07, 1.3).put("spool", -3.3, 0.07, 0, 0.5, 0.8);
  for (let k = 0; k < 7; k++) { b.put("fence", -3.7, 0.05, -2.7 + k, 1.57, 1.01); b.put("fence", 3.7, 0.05, -2.7 + k, 1.57, 1.01); if (k < 2 || k > 4) b.put("fence", -3.2 + k * 1.05, 0.05, 3.3, 0, 1.03); }
  for (const x of [-3.7, -1.2, 1.3, 3.7]) { b.box(0.14, 0.3, 0.14, 0xffab3a, x, 1.1, 3.3, { glow: 0.9 }); b.lamp(x, 1.28, 3.35, 0.75, 0xff9a34, 0.7, Math.abs(x) > 2 ? 2 : 0); }
  b.flat = false;
  // the sign: a picture of what belongs here
  b.box(0.12, 2.9, 0.12, WOOD, -0.85, 0, 2.9).box(0.12, 2.9, 0.12, WOOD, 0.85, 0, 2.9).box(2.5, 1.7, 0.1, 0x1d5a4c, 0, 1.35, 3).box(2.24, 1.44, 0.06, CREAM, 0, 1.48, 3.05, { glow: 0.1 }); b.lamp(0, 2.3, 3.6, 1.7, 0xffe0a8, 0.22);
  const z = 3.1, d = 0.05, k = (w: number, h: number, x: number, y: number, c: number, rz = 0) => b.box(w, h, d, c, x, 1.48 + y, z, { rz, glow: 0.12 });
  if (id === "infirmary") { k(0.36, 1.1, 0, 0.17, 0xc8402a); k(1.1, 0.36, 0, 0.54, 0xc8402a); } else if (id === "foundry") { k(0.3, 0.2, 0, 1.05, 0xb5742a); k(0.62, 0.5, 0, 0.58, 0xb5742a); k(0.8, 0.24, 0, 0.36, 0xb5742a); k(1.06, 0.14, 0, 0.24, 0x8a5418); k(0.2, 0.14, 0, 0.1, 0x5a3a18); }
  else if (id === "workshop") { k(0.2, 1.1, 0, 0.17, 0x7a4e28, -0.7); k(0.66, 0.32, 0.36, 0.88, 0x3e5560, -0.7); k(0.2, 1.1, 0, 0.17, 0x3e5560, 0.7); k(0.34, 0.3, -0.38, 0.92, 0x3e5560, 0.7); } else if (id === "mast") { k(0.12, 1.1, 0, 0.1, 0xb8402c); k(0.6, 0.1, 0, 0.32, 0xb8402c); k(0.36, 0.1, 0, 0.68, 0xb8402c); for (const s of [-1, 1]) { k(0.09, 0.34, s * 0.34, 0.96, 0x24705f, s * 0.35); k(0.09, 0.54, s * 0.6, 0.86, 0x24705f, s * 0.35); } }
  else if (id === "greenhouse") { k(0.1, 0.8, 0, 0.12, 0x3c6b2c); k(0.46, 0.46, 0.3, 0.66, 0x5f9a3a, 0.78); k(0.46, 0.46, -0.3, 0.48, 0x5f9a3a, 0.78); k(0.7, 0.16, 0, 0.1, 0x9a5a34); } else { k(1.5, 0.22, 0, 0.36, 0x9a5a34); k(1.1, 0.24, 0.18, 0.58, 0x3e6f86); k(0.36, 0.2, -0.52, 0.58, 0xffffff); k(0.12, 0.9, -0.78, 0.14, 0x7a4526); k(0.12, 0.56, 0.78, 0.14, 0x7a4526); }
}
/** a finished building and what gathers around it as it grows. Returns how strongly its windows glow */
export function building(b: Build, id: BuildingId, model: string, lv: number): number {
  b.put(model, 0, 0, 0); b.box(8, 0.06, 1.7, 0x9a9080, 0, 0, 4.1).box(7.4, 0.07, 0.2, 0x7d7466, 0, 0, 4.95); b.lamp(0, 1.5, 3.4, 2.6, 0xffc478, 0.22 + lv * 0.02, 3.4);
  const side = id === "mast" ? 2.6 : 4; b.flat = true; if (lv >= 2) b.put(id === "greenhouse" ? "planter" : id === "infirmary" ? "cache_meds" : "crate", -side + 0.2, 0.05, 3.9, 0.2).put(id === "foundry" ? "drum" : "barrel", side - 0.3, 0.05, 3.8);
  if (lv >= 4) { b.street(-side - 0.1, 4.6, 0.2, 0, 3).street(side + 0.1, 4.6, Math.PI - 0.2, 0, 3); b.put("bench", 1.3, 0.05, 4.4, 0.05).put(id === "workshop" ? "pallet_goods" : id === "mast" ? "radio_set" : id === "foundry" ? "woodpile" : "plant_pot", -1.6, 0.05, 4.5, 0.3); }
  if (lv >= 5) b.string([-side - 0.1, 3.9, 4.6], [side + 0.1, 3.9, 4.6], 0.5, 12, [0xffc878, 0xffa84a, 0xffe0a8]);
  if (lv >= 6) b.put(id === "foundry" ? "bigbell" : id === "workshop" ? "forklift" : id === "infirmary" ? "tent" : id === "mast" ? "dish" : id === "greenhouse" ? "market_stall" : "picnic", side + 0.6, 0, 2.2, -0.5, id === "foundry" ? 0.6 : 0.85);
  if (lv >= 7) { b.lamp(-1.8, 1.7, 3.5, 2.1, 0xffcf80, 0.5).lamp(1.9, 1.7, 3.5, 2.1, 0xffcf80, 0.5); if (id === "mast") b.lamp(0, 12.8, 0, 2.6, 0xff6a3a, 0.9); }
  if (lv >= 9) b.put("trophy", 0.1, 0.05, 5, 0, 0.8).put("planter", -2.8, 0.05, 5).put("planter", 2.8, 0.05, 5);
  return lv >= 7 ? 1.15 : lv >= 4 ? 0.85 : 0.6;
}

// ------------------------------------------------------------------ landmarks: long projects at the edges of the yard, see core/landmarks.ts
/** where each stands, how wide, high and deep a finished one is, and how the camera turns to it */
export const LAND_SPOTS: { id: LandId; x: number; z: number; r: number; w: number; h: number; d: number }[] = [
  { id: "clock", x: -4.4, z: -43.2, r: 0, w: 5, h: 11.5, d: 4 }, { id: "lamp", x: 10.6, z: -43, r: 0, w: 5, h: 11.5, d: 4 },
  { id: "garden", x: -7.6, z: -20, r: 0, w: 6, h: 3.4, d: 3.6 }, { id: "wall", x: 7.9, z: -20.1, r: 0, w: 6.4, h: 3.6, d: 3.4 },
  { id: "market", x: -8.2, z: -30.8, r: 0, w: 7, h: 3.4, d: 3.4 }, { id: "trams", x: -15.6, z: -22, r: Math.PI / 2, w: 27, h: 4.4, d: 3.6 },
];
/** the pieces a landmark has at a stage. Every stage adds something you can see */
export function landmark(b: Build, id: LandId, lv: number) {
  b.at(); if (lv < 1) return; const STONE = 0x9a9080, PALE = 0xb8ad98, GREEN = 0x2a6052, WARM = 0xffd890;
  const tube = (r0: number, r1: number, h: number, c: number, y: number, n = 14, glow = 0) => b.geo(paint(new THREE.CylinderGeometry(r1, r0, h, n).translate(0, h / 2, 0), c, 0.85, glow, 0.04), 0, y, 0);
  const small = (n: string, x: number, z: number) => { b.bar([x - 0.3, 0, z], [x - 0.3, 1.5, z], 0.045, GREEN).bar([x + 0.3, 0, z], [x + 0.3, 1.5, z], 0.045, GREEN).bar([x - 0.36, 1.5, z], [x + 0.36, 1.5, z], 0.05, BRASS); b.put(n, x, 0.72, z, 0.2, 1.9); };
  if (id === "clock") {
    b.box(4.4, 0.3, 3.8, STONE, 0, 0, 0).box(3.7, 0.3, 3.1, PALE, 0, 0.3, 0); if (lv === 1) { b.put("pallet_goods", 1, 0.6, 0.2, 0.3).put("crate", -1, 0.6, 0.4, 0.5); return; }
    b.box(2.4, 6.6, 2.4, 0x8f5d48, 0, 0.6, 0).box(2.7, 0.24, 2.7, PALE, 0, 3.1, 0).box(2.7, 0.24, 2.7, PALE, 0, 5, 0).box(0.9, 1.7, 0.1, 0x3b2b20, 0, 0.6, 1.2); for (const x of [-1.15, 1.15]) for (const z of [-1.15, 1.15]) b.box(0.34, 6.7, 0.34, PALE, x, 0.6, z); for (const y of [2.5, 3.9]) b.box(0.4, 0.55, 0.08, 0x2b3a40, 0, y - 0.1, 1.21);
    if (lv >= 3) { const g = lv >= 5 ? 0.9 : 0.12; const dial = (x: number, z: number, r: number) => { const f = paint(new THREE.CylinderGeometry(0.88, 0.88, 0.1, 24).rotateX(Math.PI / 2), 0xf6e8c0, 0.7, g, 0.02), rim = paint(new THREE.TorusGeometry(0.9, 0.08, 8, 26), BRASS, 0.5, 0.15); b.geo(f, x, 6.2, z, r).geo(rim, x, 6.2, z, r); }; dial(0, 1.26, 0); dial(1.26, 0, Math.PI / 2); b.box(0.08, 0.66, 0.05, 0x2a1c12, 0.02, 6.2, 1.34).box(0.07, 0.48, 0.05, 0x2a1c12, 0.17, 6.12, 1.35, { rz: -0.95 }); }
    if (lv >= 4) { b.box(2.9, 0.26, 2.9, PALE, 0, 7.2, 0); b.geo(paint(new THREE.ConeGeometry(2.05, 2.2, 4).rotateY(Math.PI / 4).translate(0, 1.1, 0), 0x4f8f7c, 0.7, 0, 0.04), 0, 7.46, 0); b.bar([0, 9.5, 0], [0, 10.6, 0], 0.05, BRASS); }
    if (lv >= 5) b.lamp(0, 6.2, 1.8, 2.4, 0xffe6a8, 0.5); if (lv >= 6) b.street(-2.5, 2.3, 0.2, 0, 3).street(2.5, 2.3, Math.PI - 0.2, 0, 3); if (lv >= 7) b.put("bigbell", 0, 0.3, 2.7, 0, 0.42); if (lv >= 8) { for (const x of [-1.35, 1.35]) b.string([x, 7.1, 1.35], [x, 0.8, 1.5], 0, 9, [WARM]); b.lamp(0, 10.4, 0, 1.8, 0xffb45a, 0.8); }
  } else if (id === "lamp") {
    tube(2.1, 2, 0.5, STONE, 0); if (lv === 1) { b.put("pallet_goods", 0.4, 0.5, 0.3, 0.4); return; } tube(1.6, 1.4, 2.6, 0xe9e2d2, 0.5); if (lv >= 3) { tube(1.4, 1.2, 1.5, 0xb8402c, 3.1); tube(1.2, 1.05, 2, 0xe9e2d2, 4.6); } b.box(0.8, 1.5, 0.16, 0x3b2b20, 0, 0.5, 1.5);
    if (lv >= 4) { tube(1.55, 1.55, 0.18, 0x2b3a40, 6.6); for (let k = 0; k < 10; k++) { const a = (k / 10) * 6.283; b.bar([Math.cos(a) * 1.45, 6.7, Math.sin(a) * 1.45], [Math.cos(a) * 1.45, 7.3, Math.sin(a) * 1.45], 0.03, BRASS); } b.geo(paint(new THREE.TorusGeometry(1.45, 0.05, 6, 24).rotateX(Math.PI / 2), BRASS, 0.5, 0.1), 0, 7.3, 0); }
    if (lv >= 5) { for (let k = 0; k < 6; k++) { const a = (k / 6) * 6.283; b.bar([Math.cos(a) * 0.8, 6.7, Math.sin(a) * 0.8], [Math.cos(a) * 0.8, 8.3, Math.sin(a) * 0.8], 0.05, 0x2b3a40); } b.geo(paint(new THREE.ConeGeometry(1.1, 0.9, 12).translate(0, 0.45, 0), 0xb8402c, 0.7, 0, 0.04), 0, 8.3, 0); }
    if (lv >= 6) { tube(0.42, 0.42, 1.1, 0xfff0c0, 6.95, 12, 1); b.lamp(0, 7.5, 0.6, 3.2, 0xffe6a0, 0.9); } const beam = (a: number, L: number) => { const x = Math.sin(a), z = Math.cos(a); for (let k = 1; k <= 7; k++) b.lamp(x * k * L * 0.14, 7.5 - k * 0.12, z * k * L * 0.14, 0.7 + k * 0.28, 0xffe6a0, 0.2 - k * 0.018); }; if (lv >= 7) { beam(-0.7, 11); beam(2.4, 9); } if (lv >= 8) { beam(-0.25, 15); beam(-1.25, 13); }
  } else if (id === "garden") {
    b.box(6, 0.1, 3.4, 0x5f7f42, 0, 0, 0).box(0.8, 0.12, 3.4, 0xa69a86, 0.7, 0.01, 0); const N = ["bell_hand", "bell_tin", "bell_flare", "bell_musicbox", "bell_siren", "bell_hand"]; for (let k = 0; k < (lv >= 4 ? 6 : lv >= 2 ? 3 : 0); k++) small(N[k], [-2.3, -1.3, -0.3, -2.3, -1.3, -0.3][k], k < 3 ? 0.9 : -0.6);
    if (lv >= 3) b.put("planter", 1.6, 0.05, 1.3).put("planter", 2.6, 0.05, 1.3); if (lv >= 5) b.string([-2.9, 2.6, 1.5], [2.9, 2.6, 1.5], 0.4, 11).string([-2.9, 2.6, -1.4], [2.9, 2.6, -1.4], 0.4, 11).bar([-2.9, 0, 1.5], [-2.9, 2.6, 1.5], 0.05, GREEN).bar([2.9, 0, 1.5], [2.9, 2.6, 1.5], 0.05, GREEN).bar([-2.9, 0, -1.4], [-2.9, 2.6, -1.4], 0.05, GREEN).bar([2.9, 0, -1.4], [2.9, 2.6, -1.4], 0.05, GREEN);
    if (lv >= 6) b.put("bigbell", 2.1, 0.08, -0.2, -0.2, lv >= 8 ? 0.95 : 0.6); if (lv >= 7) b.put("hedge", -2.6, 0.05, -1.4, 0, 0.7).put("hedge", -1.7, 0.05, -1.4, 0, 0.7).put("hedge", -0.8, 0.05, -1.4, 0, 0.7).put("bench", -1.2, 0.05, 1.6, 0, 0.8); if (lv >= 8) b.lamp(2.1, 1.4, 0.7, 1.9, 0xffc478, 0.55, 3);
  } else if (id === "wall") {
    b.box(6.2, 0.18, 2.2, STONE, 0, 0, 0.3); const n = lv >= 2 ? 6 : 1; for (let k = 0; k < n; k++) { const x = -2.5 + k; b.box(0.94, lv >= 2 ? 2.3 : 1.7, 0.34, k % 2 ? 0x6e7678 : 0x7b8385, x, 0.18, -0.4); for (let q = 0; q < 6; q++) b.box(0.3 + hash(k * 7 + q) * 0.36, 0.055, 0.03, 0xe8dcb8, x, 0.62 + q * 0.27, -0.21, { glow: lv >= 8 ? 0.5 : 0.12 }); } if (lv >= 2) b.box(6.3, 0.2, 0.5, PALE, 0, 2.48, -0.4);
    if (lv >= 3) for (let k = 0; k < 9; k++) { const x = -2.7 + k * 0.66 + hash(k) * 0.2, h = 0.14 + hash(k + 3) * 0.16; b.box(0.1, h, 0.1, 0xf4ead0, x, 0.18, 0.1 + hash(k + 8) * 0.3).box(0.05, 0.09, 0.05, 0xffb04a, x, 0.19 + h, 0.1 + hash(k + 8) * 0.3, { glow: 1 }); if (k % 2 === 0) b.lamp(x, 0.5, 0.4, 0.5, 0xffa040, 0.55, k % 4 ? 0 : 1.6); }
    if (lv >= 4) b.put("planter", -2.8, 0.05, 1.2).put("planter", 2.8, 0.05, 1.2); if (lv >= 5) b.put("statue", 0, 0.1, 0.85, 0, 0.72); if (lv >= 6) b.street(-3.3, 1.5, 0.2, 0, 3).street(3.3, 1.5, Math.PI - 0.2, 0, 3); if (lv >= 7) b.put("banner", -1.9, 0.1, -0.75, 0, 0.85).put("banner", 1.9, 0.1, -0.75, 0, 0.85); if (lv >= 8) { b.box(0.5, 0.5, 0.5, STONE, 1.7, 0.18, 0.9).box(0.24, 0.3, 0.24, 0xff9a3a, 1.7, 0.68, 0.9, { glow: 1 }); b.lamp(1.7, 0.95, 1, 1.3, 0xff8a3a, 0.8, 3); }
  } else if (id === "market") {
    b.box(6.8, 0.06, 3.2, 0x8b8274, 0, 0, 0); b.put("market_stall", -1.9, 0.05, -0.5, 0.1); b.lamp(-1.9, 1.7, 0.4, 0.9, 0xffc478, 0.6, 2); if (lv >= 2) { b.put("market_stall", 1.7, 0.05, -0.6, -0.12, 0.95, 0x4f8f9c); b.lamp(1.7, 1.7, 0.3, 0.9, 0xffc478, 0.6, 2); } if (lv >= 3) b.put("cafe_table", -0.2, 0.05, 1.2, 0.3, 0.9).put("cafe_table", 1.4, 0.05, 1.3, 1.2, 0.9); if (lv >= 4) { b.put("kiosk", -3.4, 0.05, 1, 0.7, 0.85); b.lamp(-3, 1.4, 1.5, 0.9, 0xffb050, 0.7, 2); }
    if (lv >= 5) b.bar([-3.3, 0, 1.7], [-3.3, 3.1, 1.7], 0.05, GREEN).bar([3.3, 0, 1.7], [3.3, 3.1, 1.7], 0.05, GREEN).string([-3.3, 3.1, 1.7], [3.3, 3.1, 1.7], 0.5, 13).string([-3.3, 3.1, 1.7], [3.3, 3, -1.4], 0.4, 13).bar([3.3, 0, -1.4], [3.3, 3, -1.4], 0.05, GREEN); if (lv >= 6) b.put("trader_cart", 3.3, 0.05, 0.6, -0.8, 0.9); if (lv >= 7) b.put("market_stall", 0, 0.05, -1.5, 0, 0.8, 0xd9a24a); if (lv >= 8) b.bar([-3.3, 0, -1.4], [-3.3, 3, -1.4], 0.05, GREEN).string([3.3, 3.1, 1.7], [-3.3, 3, -1.4], 0.4, 13, [0xff7a5a, 0x7ad0c0, 0xffd070]).string([-3.3, 3, -1.4], [3.3, 3, -1.4], 0.4, 13, [0x7ad0c0, 0xffd070, 0xff7a5a]);
  } else { // the fleet stands on its own siding outside the left fence, along the yard. Here x runs along the rails
    const flat = b.flat; b.flat = true; b.box(27, 0.1, 3.2, 0x6d6459, 0, -0.02, 0); for (let q = -12; q <= 12; q += 4) b.put("rail", q, 0.06, 0); b.put("buffer", 13.3, 0, 0); b.flat = flat; if (lv >= 2 && lv < 7) b.put("flatwagon", 6.6, 0.1, 0); if (lv >= 3) b.put("signal", -13.4, 0, 1.6, -1.57); if (lv >= 4) b.put(lv >= 6 ? "tram_plow" : "tram", -6.8, 0.1, 0); if (lv >= 7) b.put("tram", 6.4, 0.1, 0, 0, 1, 0xd8a08a);
    if (lv >= 5) for (const x of [-9, -3]) b.street(x, 2, Math.PI / 2, 0, 3); if (lv >= 8) { b.string([-13, 4.4, 1.7], [0, 4.4, 1.7], 0.4, 15).string([0, 4.4, 1.7], [13, 4.4, 1.7], 0.4, 15); for (const x of [-13, 0, 13]) b.bar([x, 0, 1.7], [x, 4.4, 1.7], 0.05, GREEN); for (const x of [-10, -7, -4, 3, 6, 9]) b.lamp(x, 2.1, 1.5, 1.4, 0xffb866, 0.2); }
  }
}

// ------------------------------------------------------------------ guild hall
export const HALL = { x: 200, z: 0, w: 3, h: 3, d: 3.3, shaft: 2.3 };
const ORDER: RoomId[][] = [["library", "kitchen", "maproom", "trophies"], ["armory", "infirmary", "belltower", "foundry"]];
/** middle of a room's floor, front to back */
export function roomAt(id: RoomId): { x: number; y: number; z: number; floor: number; i: number } { const floor = ORDER[1].includes(id) ? 1 : 0, i = ORDER[floor].indexOf(id); return { x: HALL.x + (i - 1.5) * HALL.w + (i < 2 ? -HALL.shaft / 2 : HALL.shaft / 2), y: 0.4 + floor * (HALL.h + 0.16), z: HALL.z, floor, i }; }
const WALL: Record<RoomId, [number, number]> = { armory: [0x9a5644, 0x8a6a48], infirmary: [0x86a89a, 0xb0a48c], belltower: [0x8f7a5c, 0x8a6a48], foundry: [0x8c5038, 0x746a60], library: [0x4f7466, 0x8a5f3c], kitchen: [0xb79458, 0xa69478], maproom: [0x587c8a, 0x8a6a48], trophies: [0x8a4440, 0x94683c] };
type Thing = [lv: number, name: string, x: number, y: number, z: number, r?: number, s?: number];
/** what stands in each room, and from which level */
const THINGS: Record<RoomId, Thing[]> = {
  armory: [[1, "table", 0.1, 0, -0.2, 0.1, 1.1], [1, "locker", -1.05, 0, -1.2], [1, "repeater", 0.05, 0.86, -0.2, 1.5, 1.4], [2, "locker", -0.3, 0, -1.2], [3, "crate", 1, 0, 0.6, 0.3], [4, "mannequin", 1.05, 0, -1, -0.3], [5, "scattergun", 0.2, 2.1, -1.45, 1.57, 1.8], [7, "sawcaster", 1, 0.8, 0.6, 0.6, 1.4], [8, "crossbow", 0.95, 2.2, -1.45, 1.57, 1.5], [10, "vault", -1, 0, 0.5, 0.6, 0.6], [12, "burner", 0.2, 1.7, -1.45, 1.57, 1.7]],
  infirmary: [[1, "bed", -0.85, 0, -0.5, 0.05], [1, "cache_meds", 0.2, 0, -1.1], [2, "bed", 0.95, 0, -0.5, -0.05], [3, "plant_pot", 0.15, 0, 0.7], [4, "shelf", 0.1, 0, -1.35, 0, 0.95], [5, "g_medkit", 0.95, 2, -1.5, 0, 1.6], [7, "desk", -0.95, 0, 0.9, 1.57, 0.9], [9, "bathtub", 1, 0, 0.9, 1.57, 0.7]],
  belltower: [[1, "table", 0.2, 0, -0.6, 0, 1.1], [1, "bell_hand", 0.05, 0.9, -0.6, 0, 1.6], [2, "bell_tin", 0.5, 0.9, -0.55, 0.4, 1.6], [3, "tram_post", -1, 0, -0.9, 0.3, 0.95], [4, "bell_siren", -0.3, 0.9, -0.6, 0, 1.6], [5, "cable_pole", 1.0, 0, -1, 0, 0.75], [6, "bell_flare", 0.75, 0.9, -0.7, 0, 1.6], [8, "bigbell", -0.4, 0, 0.7, 0.2, 0.42], [10, "spool", 1.05, 0, 0.7, 0.3, 0.8]],
  foundry: [[1, "stove", -0.9, 0, -1.1], [1, "firebarrel", 0.7, 0, -0.6], [2, "barrel", -0.1, 0, -1.15], [3, "woodpile", 0.8, 0, 0.8, 0.2, 0.8], [4, "gas_valve", 0.2, 0, -1.3, 0, 0.9], [5, "table", -0.8, 0, 0.5, 0.3], [6, "sawblade", -0.8, 0.85, 0.5, 0, 1.8], [8, "drum", 1.15, 0, -1.2], [10, "bigbell", 0, 0, -0.2, 0.3, 0.38]],
  library: [[1, "bookshelf", -1, 0, -1.3], [1, "chair", 0.3, 0, 0.1, 0.5], [1, "table", 0.3, 0, -0.5, 0.1], [2, "bookshelf", 0, 0, -1.3], [3, "bookshelf", 1, 0, -1.3], [4, "sofa", -0.9, 0, 0.2, 0.9, 1.05], [6, "plant_pot", 1.15, 0, 0.6], [8, "bookshelf", -1.3, 0, 0.9, 1.57], [10, "tv", 0.95, 0, -0.4, -0.5]],
  kitchen: [[1, "stove", -1.05, 0, -1.15], [1, "table", 0.2, 0, 0.1, 0.05, 1.15], [2, "counter", -0.2, 0, -1.2], [2, "chair", -0.6, 0, 0.3, 1.4], [3, "fridge", 1.1, 0, -1.15], [4, "chair", 0.95, 0, 0.3, -1.4], [5, "counter", 0.55, 0, -1.2], [6, "barrel", -1.15, 0, 0.7], [8, "plant_pot", 1.15, 0, 0.9], [10, "grill", 0.2, 0, 1.1, 0, 0.7]],
  maproom: [[1, "desk", 0, 0, -0.3, 0, 1.2], [1, "chair", 0.1, 0, 0.5, 3.1], [2, "radio_set", 1, 0, -1.1], [3, "sign_post", -1.15, 0, -1, 0.3, 0.9], [4, "tv", -1.05, 0, 0.3, 0.8], [6, "shelf", 1.05, 0, 0.3, -1.3, 0.9], [8, "phonebox", -1.05, 0, -1, 0.2, 0.85], [10, "dish", 0.3, 0.95, -0.4, 0.4, 0.7]],
  trophies: [[1, "trophy", 0, 0, -0.7, 0, 1.1], [2, "trophy", -0.95, 0, -0.9, 0.2, 0.85], [3, "trophy", 0.95, 0, -0.9, -0.2, 0.85], [5, "vault", 0, 0, -1.2, 0, 0.01], [6, "statue", 1.05, 0, 0.4, -0.4, 0.55], [8, "trophy", -1, 0, 0.5, 0.4, 0.7], [10, "nest", -0.1, 0, 0.7, 0, 0.35], [12, "statue", -1.05, 0, -0.2, 0.4, 0.6]],
};
const DUSTY = ["rubble", "crate", "trashbags", "sandbags", "barrel", "pallet", "sleepers", "chair"];
/** one room, already colored by its own lamp so eight rooms need no extra lights */
export function hallRoom(kit: Pack, id: RoomId, lv: number, mat: THREE.Material, decor: readonly string[] = []): { mesh: THREE.Mesh; lamps: Lamp[] } {
  const b = new Build(kit), p = roomAt(id), { w, h, d } = HALL, [wall, floor] = WALL[id]; b.at(p.x, p.y, p.z);
  for (let i = 0; i < 6; i++) b.box(w / 6 - 0.012, 0.05, d, floor, -w / 2 + (i + 0.5) * (w / 6), -0.05, 0, {}); b.box(w, h, 0.1, wall, 0, 0, -d / 2); for (let i = 0; i < 7; i++) b.box(0.03, h * 0.36, 0.03, 0x5b3c28, -w / 2 + (i + 0.5) * (w / 7), 0.05, -d / 2 + 0.06); b.box(w, 0.09, 0.07, 0x7a5232, 0, h * 0.38, -d / 2 + 0.07).box(w, 0.12, 0.08, 0x6a4529, 0, 0, -d / 2 + 0.07).box(w, 0.14, 0.1, 0x7a5232, 0, h - 0.14, -d / 2 + 0.07);
  if (lv > 0) { for (const [l, n, x, y, z, r, s] of THINGS[id]) if (lv >= l && (s ?? 1) > 0.05) b.put(n, x, y, z, r ?? 0, s ?? 1); const k = (ww: number, hh: number, x: number, y: number, c: number, rz = 0, g = 0) => b.box(ww, hh, 0.04, c, x, y, -d / 2 + 0.09, { rz, glow: g });
    if (id === "maproom") { k(1.9, 1.15, 0, 1.45, 0x6a4529); k(1.76, 1.02, 0, 1.51, 0xe9d8ae); b.at(p.x, p.y, p.z + 0.03); k(1.3, 0.05, 0, 1.8, 0xc8402a, 0.2); k(1.1, 0.05, 0.1, 2.1, 0x2f7f8f, -0.3); k(0.05, 0.8, -0.3, 1.6, 0x4f8a3a, 0.1); for (let i = 0; i < 6; i++) k(0.1, 0.1, -0.6 + i * 0.24, 1.66 + (i % 3) * 0.25, 0x33200f); b.at(p.x, p.y, p.z); }
    if (id === "armory") k(1.6, 0.8, 0.45, 1.5, 0x6a4529); if (id === "infirmary") { k(0.5, 0.16, 0.95, 1.82, 0xd0432c); k(0.16, 0.5, 0.95, 1.65, 0xd0432c); } if (id === "kitchen") { b.bar([-1.2, 2, -d / 2 + 0.2], [1.2, 2, -d / 2 + 0.2], 0.02, 0xc98a3a); for (let i = 0; i < Math.min(6, 1 + lv); i++) b.box(0.24, 0.24, 0.1, i % 2 ? 0xb8683a : 0x5e6b70, -0.9 + i * 0.36, 1.66, -d / 2 + 0.22); }
    if (id === "trophies") { for (let i = 0; i < Math.min(5, 1 + (lv >> 1)); i++) { k(0.42, 0.5, -1 + i * 0.5, 1.75, i % 2 ? 0xd9a24a : 0xc9ccd0); k(0.32, 0.4, -1 + i * 0.5, 1.8, 0x2f4f48); } } if (id === "foundry" || id === "belltower") { k(1.5, 0.06, 0, 2.1, 0x7a5232); for (let i = 0; i < 4; i++) k(0.07, 0.5, -0.5 + i * 0.32, 1.62, i % 2 ? 0x8a949a : 0xa9713a); }
    if (lv >= 5) b.box(1.7, 0.02, 1.2, [0x9c4632, 0x2f6b5c, 0x3f6478][p.i % 3], 0, 0.005, 0.5).box(1.5, 0.024, 1.0, [0xc98a4a, 0xb9a060, 0xc0a878][p.i % 3], 0, 0.005, 0.5);
    b.bar([0, h, 0.1], [0, h - 0.5, 0.1], 0.015, 0x33302a).box(0.34, 0.12, 0.34, 0x2a6052, 0, h - 0.6, 0.1).box(0.16, 0.12, 0.16, 0xffdf9a, 0, h - 0.71, 0.1, { glow: 1 }); b.lamp(0, h - 0.68, 0.15, 0.9 + Math.min(10, lv) * 0.03, 0xffc06a, 0.55); if (lv >= 6) b.lamp(0, 1.2, 0.6, 2, 0xffb45a, 0.16); if (id === "foundry") b.lamp(0.7, 1, -0.5, 1, 0xff7a2a, 0.8); if (id === "kitchen") b.lamp(-1.05, 0.9, -0.8, 0.5, 0xff8a3a, 0.6);
  } else { for (let i = 0; i < 4; i++) { const q = hash(i * 3 + p.i * 7 + p.floor * 13); b.put(DUSTY[Math.floor(q * DUSTY.length)], -1 + i * 0.68, 0, -0.9 + hash(q * 91) * 1.3, q * 6, 0.75); } b.box(1.5, 0.12, 0.05, 0x8a6a48, -0.3, 1.3, -d / 2 + 0.12, { rz: 0.2 }).box(1.4, 0.12, 0.05, 0x9a7850, 0.2, 1.7, -d / 2 + 0.12, { rz: -0.12 }).box(0.08, 1.9, 0.08, 0x8a6a48, 1.2, 0, -1.3, { rz: 0.35 }); }
  const lit = id === "armory" && decor.includes("hall_lamps"), green = id === "library" && decor.includes("hall_ivy"); if (lit) lampRows(b, [-1.1, -0.38, 0.38, 1.1], [-1.0, -0.1, 0.85], h, 0.62); if (green) ivy(b, { shelves: [[-1, 1.92, -1.12, 1], [0, 1.92, -1.12, 1], [1, 1.92, -1.12, 1]], w, h, back: -d / 2 + 0.12, side: d / 2 - 0.4, size: 1.3 });
  const L = Math.min(1, 0.62 + lv * 0.04), mesh = b.mesh(mat, false, (x, y, z) => { const dx = x - p.x, dy = y - (p.y + h - 0.7), dz = z - (p.z + 0.3); if (!lv && !lit && !green) return [0.4, 0.47, 0.52, 0]; const f = (lit ? 1.75 : 1.5) / (1 + (dx * dx + dy * dy * 0.7 + dz * dz) * 0.34) + 0.32; return [f * L * 1.12, f * L * 0.95, f * L * 0.74, 1]; })!; return { mesh, lamps: b.lamps };
}
/** rows of small lamps hung from the ceiling, each at its own height */
export function lampRows(b: Build, xs: number[], zs: number[], h: number, drop: number, size = 1) {
  const C = [0xffc45c, 0xff9a40, 0xffdc8c], geo = C.map((c) => { const s = new Shape(), L = (p: [number, number][], n = 9) => new THREE.LatheGeometry(p.map(([x, y]) => new THREE.Vector2(x, y)), n), T = { c: 0x6a4524, r: 0.5, m: 0.3 }; s.add(L([[0, -0.3], [0.05, -0.3], [0.055, -0.27], [0.03, -0.26]]), T).add(L([[0.036, -0.262], [0.078, -0.215], [0.084, -0.15], [0.064, -0.085], [0.04, -0.07]]), { c, r: 0.6, glow: 0.9 }).add(L([[0.09, -0.078], [0.05, -0.04], [0.018, -0.015], [0, -0.01]]), T); for (let i = 0; i < 4; i++) s.add(new THREE.BoxGeometry(0.008, 0.2, 0.008), { ...T, at: [Math.sin(i * 1.571) * 0.083, -0.17, Math.cos(i * 1.571) * 0.083] }); return s.build(); });
  b.flat = true; zs.forEach((z, j) => { b.bar([xs[0] - 0.3, h - 0.06, z], [xs[xs.length - 1] + 0.3, h - 0.06, z], 0.018 * size, 0x5a3a24); xs.forEach((x, i) => { const n = i + j * 5, y = h - 0.1 - drop * (0.35 + 0.65 * hash(n + 2)), c = (i + j) % 3; b.bar([x, h - 0.06, z], [x, y, z], 0.007 * size, 0x2b2620); b.geo(geo[c], x, y, z, n, size); b.lamp(x, y - 0.16 * size, z + 0.04, 0.34 * size, C[c], 0.5); }); }); b.flat = false; for (const g of geo) g.dispose();
}
interface Green { /** middle of each shelf's top edge, and how wide it is */ shelves: [number, number, number, number][]; w: number; h: number; back: number; side: number; size: number; walls?: boolean }
/** ivy over the shelves, down from the ceiling and up the walls, with a few pale flowers */
export function ivy(b: Build, o: Green) {
  const S = o.size, leaf = [0x3f7a34, 0x5c9a42, 0x2f6234, 0x86b454].map((c) => { const g = new THREE.BufferGeometry(), v = [[0, 0, 0], [0.5, 0.3, 0.16], [0.36, 0.72, 0.1], [0, 1.1, 0], [-0.36, 0.72, 0.1], [-0.5, 0.3, 0.16], [0, 0.45, -0.04]], P: number[] = []; for (const [i, j, k] of [[6, 0, 1], [6, 1, 2], [6, 2, 3], [6, 3, 4], [6, 4, 5], [6, 5, 0]]) P.push(...v[i], ...v[j], ...v[k]); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); const N = g.getAttribute("normal"); if (N.getZ(0) < 0) for (let i = 0; i < P.length; i += 9) for (let k = 0; k < 3; k++) { const t = P[i + 3 + k]; P[i + 3 + k] = P[i + 6 + k]; P[i + 6 + k] = t; } g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return paint(g, c, 0.7, 0.04, 0.14); }), bud = [0xfff4e0, 0xf4b8c8].map((c) => paint(new THREE.IcosahedronGeometry(0.5, 0), c, 0.8, 0.25));
  const was = b.flat; b.flat = true; let n = 0; const grow = (x: number, y: number, z: number, face: number, fat = 1) => { const q = hash(++n * 1.3), r = hash(n * 2.7), s = (0.075 + 0.055 * r) * S * fat; b.geo(leaf[Math.floor(q * 4)], x + (r - 0.5) * 0.05 * S, y, z, face + (q - 0.5) * 1.5, s, 0.35 + r * 0.5, Math.PI + (r - 0.5) * 1.6); if (n % 19 === 0) b.geo(bud[n % 2], x, y, z + 0.05 * S, 0, 0.05 * S); };
  /** one strand hanging L long, swaying a little to the side */
  const hang = (x: number, y: number, z: number, L: number, face = 0) => { const k = Math.ceil(L / (0.075 * S)), p = hash(x * 7 + z) * 6; let q: [number, number, number] = [x, y, z]; for (let i = 0; i <= k; i++) { const e = i / k, s = Math.sin(p + e * 5) * 0.06 * S * e, at: [number, number, number] = [x + (face ? 0 : s), y - L * e, z + (face ? s : 0.02)]; if (i === k || (i && i % 3 === 0)) { b.bar(q, at, 0.006 * S, 0x4a5a2c); q = at; } grow(at[0], at[1], at[2] + (face ? 0 : 0.015), face, 1 - e * 0.4); if (i % 2) grow(at[0] + 0.03 * S, at[1] + 0.02, at[2] + 0.02, face, 0.9 - e * 0.3); } };
  o.shelves.forEach(([x, y, z, w], j) => { const m = Math.round(w / (0.075 * S)); for (let i = 0; i <= m; i++) { const X = x - w / 2 + (i / m) * w; grow(X, y + 0.05, z - 0.05, 0, 1.25); grow(X, y + 0.02, z, 0, 1.1); if (i % 2) grow(X, y + 0.1 * S, z - 0.14, 0, 1.2); } for (let i = 0; i < 4; i++) hang(x - w * 0.42 + i * w * 0.28, y, z + 0.02, (0.25 + hash(j * 5 + i) * 1.15) * S, 0); });
  if (o.walls !== false) for (const s of [-1, 1]) for (let i = 0; i < 4; i++) hang(s * (o.w / 2 - 0.09), o.h - 0.1, o.back + 0.3 + i * ((o.side - o.back) / 4), (0.5 + hash(i + s * 3) * 1.4) * S, -s * Math.PI / 2);
  for (let i = 0; i < Math.round(o.w * 2.6); i++) hang(-o.w / 2 + 0.2 + (i + 0.5) * ((o.w - 0.4) / Math.round(o.w * 2.6)), o.h - 0.12, o.back + 0.06, (0.15 + hash(i * 3 + 1) * 0.5) * S, 0);
  b.flat = was; for (const g of [...leaf, ...bud]) g.dispose();
}
/** the shell around the rooms: walls, roof, tower and the ground it stands on */
export function hallShell(b: Build, lv: number) {
  const { w, h, d, shaft } = HALL, W = 4 * w + shaft, H = 2 * h + 0.32, y = 0.4, wood = 0x7a5232, stone = 0x9a9082, roof = 0x4d6a72; b.at(HALL.x, 0, HALL.z);
  b.box(W + 1.2, 0.34, d + 1.1, 0x857c70, 0, 0, 0); for (let i = 0; i < 16; i++) b.box(1, 0.3, 0.12, i % 2 ? 0x9c9284 : 0x8a8276, -W / 2 - 0.05 + i * 0.96, 0.02, d / 2 + 0.52); for (let k = 0; k < 3; k++) b.box(3 - k * 0.3, 0.13, 0.4, 0xa39a8a, 0, k * 0.12, d / 2 + 1.35 - k * 0.32);
  for (const s of [-1, 1]) { b.box(0.32, H + 0.1, d + 0.2, 0x8c5a46, (s * (W + 0.32)) / 2, y - 0.05, 0); for (let k = 0; k < 14; k++) b.box(0.42, 0.42, 0.34, k % 2 ? 0xb0a594 : 0x9c917f, (s * (W + 0.32)) / 2, y + k * 0.45 - 0.05, d / 2 - 0.02); b.box(0.14, H, d, 0x8c6a4a, (s * shaft) / 2, y, 0); b.box(0.14, H, d, 0x9a7a58, s * (shaft / 2 + w), y, 0); }
  b.box(W, 0.16, d, wood, 0, y + h, 0).box(W, 0.18, 0.1, 0x9a6a3e, 0, y + h - 0.01, d / 2 + 0.03).box(W + 0.7, 0.2, d + 0.2, wood, 0, y + H - 0.1, 0).box(W + 0.7, 0.2, 0.12, 0xb07c48, 0, y + H - 0.1, d / 2 + 0.12);
  // shaft: brick back wall, ladder, landing and a long carpet
  b.box(shaft, H + 1.6, 0.1, 0x7f4f3e, 0, y, -d / 2); for (let r = 0; r < 26; r++) for (let i = 0; i < 4; i++) if (hash(r * 4 + i) > 0.45) b.box(0.5, 0.22, 0.04, hash(r + i * 9) > 0.5 ? 0x96604a : 0x74463a, -0.85 + i * 0.56 + (r % 2) * 0.12, y + r * 0.3, -d / 2 + 0.06);
  for (const x of [-0.95, -0.6]) b.bar([x, y, -1.1], [x, y + H, -1.35], 0.035, 0xb98a50); for (let k = 1; k < 18; k++) b.bar([-0.95, y + k * 0.35, -1.1 - k * 0.014], [-0.6, y + k * 0.35, -1.1 - k * 0.014], 0.024, 0xb98a50); b.box(1.2, 0.02, d, 0x8f3e2e, 0.05, y, 0).box(1.0, 0.024, d, 0xb5653c, 0.05, y, 0);
  // roof cut open at the front, so the beams show
  const rise = 2.3, half = d / 2 + 0.35; for (const s of [-1, 1]) for (let k = 0; k < 6; k++) { const x = s * (shaft / 2 + 0.55 + k * 1.12); b.bar([x, y + H, half], [x, y + H + rise, 0], 0.06, wood).bar([x, y + H, -half], [x, y + H + rise, 0], 0.06, wood).bar([x, y + H + 0.05, 0], [x, y + H + rise, 0], 0.045, 0x9a6a3e); }
  for (const s of [-1, 1]) for (let k = 0; k < 7; k++) for (let j = 0; j < 6; j++) { const t = (j + 0.5) / 6, x = s * (shaft / 2 + 0.6 + k * 0.98), c = [roof, 0x456069, 0x55747c][Math.floor(hash(k * 7 + j + s * 3) * 3)]; b.box(0.96, 0.07, 0.58, c, x, y + H + rise * t + 0.02, -half * (1 - t), { rx: -0.92 }); if (t > 0.6) b.box(0.96, 0.07, 0.58, c, x, y + H + rise * t + 0.02, half * (1 - t), { rx: 0.92 }); }
  b.box(W + 0.8, 0.14, 0.2, 0xc98a3a, 0, y + H + rise, 0); for (const s of [-1, 1]) b.put("crate", s * 3.4, y + H, 0.2, 0.4, 0.8).put("crate", s * 4.3, y + H, 0, 0.1, 0.9).put(s > 0 ? "trashbags" : "barrel", s * 5.4, y + H, 0.2, 0, 0.8).put("spool", s * 2.4, y + H, 0.1, 0.4, 0.7);
  // tower over the shaft
  const ty = y + H + rise - 0.2; for (const sx of [-1, 1]) for (const sz of [-1, 1]) b.box(0.24, 2.2, 0.24, stone, sx * (shaft / 2 - 0.05), ty - 0.6, sz * 0.95); b.box(shaft + 0.5, 0.2, 2.5, 0xb0a594, 0, ty + 1.55, 0); const spire = paint(new THREE.ConeGeometry(1.75, 2.4, 4, 4).rotateY(Math.PI / 4), 0x3c7a68, 0.8, 0, 0.12); b.geo(spire, 0, ty + 2.95, 0).bar([0, ty + 4, 0], [0, ty + 4.9, 0], 0.035, 0xe0a548).box(0.5, 0.26, 0.03, 0xe0a548, 0.28, ty + 4.5, 0);
  const cy = ty + 0.35; b.geo(paint(new THREE.CylinderGeometry(0.55, 0.55, 0.12, 24).rotateX(Math.PI / 2), 0xe0a548, 0.5), 0, cy, 1.12).geo(paint(new THREE.CylinderGeometry(0.47, 0.47, 0.14, 24).rotateX(Math.PI / 2), 0xfff0cc, 0.8, lv ? 0.55 : 0.12, 0), 0, cy, 1.13).box(0.05, 0.36, 0.03, 0x33200f, 0, cy, 1.22).box(0.05, 0.26, 0.03, 0x33200f, 0.1, cy - 0.08, 1.22, { rz: -1.9 }); b.lamp(0, cy, 1.4, 1.3, 0xffd890, lv ? 0.5 : 0.12);
  // outside
  for (const s of [-1, 1]) { b.street(s * (W / 2 + 1.1), d / 2 + 0.6, s > 0 ? Math.PI : 0, 0, 3.4); b.put("planter", s * 2.4, 0, d / 2 + 1.3).put("bench", s * 4.6, 0, d / 2 + 1.5, 0).put("hedge", s * 6.6, 0, d / 2 + 1.2, 0, 0.8).put("pine_a", s * 11, 0, -3, s, 1.2).put("pine_c", s * 14, 0, -6, s, 1.3).put("pine_b", s * 17, 0, -1, s * 2, 1.2).put("tree_oak", s * 13, 0, 1.6, s, 1).put("rimhouse_a", s * 19, 0, -14, 0, 1.5).put("rimhouse_c", s * 11.5, 0, -17, 0, 1.6).put("rimhouse_b", s * 4, 0, -19, 0, 1.6); }
  if (lv) b.string([-W / 2 - 0.5, 3.9, d / 2 + 0.6], [-W / 2 - 0.4, y + H, d / 2 + 0.1], 0.1, 4).string([W / 2 + 0.5, 3.9, d / 2 + 0.6], [W / 2 + 0.4, y + H, d / 2 + 0.1], 0.1, 4).string([-W / 2, y + H + 0.1, d / 2 + 0.25], [0, y + H + 0.5, d / 2 + 0.25], 0.35, 16, [0xffc878, 0xffa84a]).string([0, y + H + 0.5, d / 2 + 0.25], [W / 2, y + H + 0.1, d / 2 + 0.25], 0.35, 16, [0xffc878, 0xffa84a]);
}
