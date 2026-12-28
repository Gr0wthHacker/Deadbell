/** The fitting room: a round turning floor before a curtain, a stand for bells, and a piece of track for trams. All of it is only seen in the "fitting" view of the stage. */
import * as THREE from "three";
import { LOOK, type LookKind } from "../core/looks";
import { hash, type Build, type Lamp } from "./stage_sets";
import { paint } from "./world";

export const FIT = { x: 400, z: 0, /** height of the turning floor */ y: 0.17, r: 1.36 }, RAIL = { x: 470, y: 0.12, z: 0 };
/** what one id shows: which kind, and who stands there */
export interface Shown { id: string; kind: LookKind | "none"; ringer: string; /** when it was put there */ t: number }
export const shownOf = (id: string | undefined, ringer: string, t: number): Shown => { const l = LOOK[id ?? ""]; return { id: l?.id ?? "", kind: l?.kind ?? "none", ringer: (l?.kind === "outfit" && l.ringer) || ringer, t }; };
/** how far the round floor is opened for each kind */
export const discSize = (k: Shown["kind"]) => (k === "trail" ? 1 : k === "pack" ? 1.24 : k === "bell" ? 0.6 : 0.58);

/** the room itself */
export function fitRoom(b: Build) {
  b.at(FIT.x, 0, FIT.z); b.flat = true; let n = 0; for (let i = 0; i < 38; i++) for (let k = 0; k < 5; k++) { const t = hash(++n); b.box(0.412, 0.06, 3.336, [0x6a4a36, 0x5e412f, 0x74523b, 0x65463a][Math.floor(t * 4)], i * 0.42 - 7.8, -0.06, k * 3.34 - 2.8 + (i % 3) * 0.9); } b.flat = false;
  // the curtain, in deep folds
  const W = 15, N = 230, g0 = new THREE.PlaneGeometry(W, 3.7, N, 5), p = g0.getAttribute("position"), fold = (x: number) => Math.sin(x * 8.2 + Math.sin(x * 1.7) * 1.6) * 0.1 + Math.sin(x * 17) * 0.02; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = [0, 0.03, 0.034, 0.3, 0.65, 1][Math.round((p.getY(i) / 3.7 + 0.5) * 5)], k = 1.15 - y * 0.35; p.setXYZ(i, x, y * 3.66 + 0.02, fold(x) * k - 1.72 + Math.max(0, Math.abs(x) - 2.6) ** 2 * 0.05); } g0.computeVertexNormals();
  const g = paint(g0, 0x1f555c, 0.95, 0, 0.02), c = g.getAttribute("color").array as Uint8Array; for (let i = 0; i < p.count; i++) { const f = fold(p.getX(i)), y = p.getY(i), k = (0.6 + f * 2.7) * (y < 0.2 ? 1 : 0.7 + 0.34 * Math.min(1, y / 2)), hem = y < 0.135 ? 1 : 0; for (let j = 0; j < 3; j++) c[i * 4 + j] = Math.min(255, (hem ? [0xc8, 0x96, 0x3e][j] : c[i * 4 + j]) * k); } b.geo(g, 0, 0, 0);
  b.bar([-7.4, 3.72, -1.7], [7.4, 3.72, -1.7], 0.035, 0xc98a3a); b.box(15, 0.5, 0.12, 0x173f46, 0, 3.72, -1.62).box(15, 0.05, 0.14, 0xd9a24a, 0, 3.74, -1.6);
  b.string([-6, 3.3, -1.1], [-0.2, 3.5, -1.2], 0.34, 15, [0xffc878, 0xffb055, 0xffd9a0]); b.string([-0.2, 3.5, -1.2], [6, 3.3, -1.1], 0.34, 15, [0xffc878, 0xffb055, 0xffd9a0]);
  // a tailor's things on both sides
  b.put("mannequin", -1.75, 0, -0.75, 0.5).put("stash", -2.7, 0, -0.5, 0.3).put("crate", 2.5, 0, -0.75, -0.25, 0.95).put("plant_pot", 3.3, 0, -0.6, 0.5, 1.1).put("bench", -4.4, 0, -0.9, 0.2);
  for (const [w, h, d, x, y, z, r, c] of [[0.5, 0.2, 0.5, 2.45, 0.8, -0.75, 0.3, 0xb8584a], [0.42, 0.18, 0.42, 2.48, 1.0, -0.75, 0.7, 0xe8d8b0], [0.3, 0.15, 0.3, 2.42, 1.18, -0.72, 0.1, 0x3f8a80]] as const) b.box(w, h, d, c, x, y, z, { r }).box(w + 0.02, 0.05, d + 0.02, 0xf0e4c4, x, y + h - 0.05, z, { r });
  // two standing lamps
  for (const s of [-1, 1]) { const x = s * 1.42, z = -0.98; b.box(0.3, 0.05, 0.3, 0x24564c, x, 0, z).bar([x, 0, z], [x, 1.75, z], 0.022, 0xc98a3a).geo(paint(new THREE.CylinderGeometry(0.1, 0.2, 0.26, 14, 1), 0xffdca0, 0.8, 0.85, 0.01), x, 1.86, z).geo(paint(new THREE.TorusGeometry(0.2, 0.012, 5, 18).rotateX(Math.PI / 2), 0xc98a3a, 0.5), x, 1.73, z); b.lamp(x, 1.84, z + 0.1, 0.85, 0xffc070, 0.55, 1.5, 0.03); }
}
/** the round floor, which turns under a walker. Its middle is its own zero */
export function fitDisc(b: Build) {
  b.at(); const R = FIT.r, h = FIT.y; b.geo(paint(new THREE.CylinderGeometry(R, R + 0.07, h - 0.02, 44).translate(0, h / 2 - 0.01, 0), 0x24584c, 0.7), 0, 0, 0).geo(paint(new THREE.CylinderGeometry(R - 0.03, R - 0.03, 0.02, 44).translate(0, h - 0.01, 0), 0x75604c, 0.85, 0, 0.03), 0, 0, 0).geo(paint(new THREE.TorusGeometry(R - 0.005, 0.03, 6, 48).rotateX(Math.PI / 2), 0xe0a548, 0.45, 0.12), 0, h - 0.012, 0);
  for (let i = 0; i < 16; i++) { const a = (i / 16) * 6.283; b.box(i % 2 ? 0.02 : 0.034, 0.004, 0.2, 0xd9a24a, Math.sin(a) * (R - 0.2), h, Math.cos(a) * (R - 0.2), { r: a }); } b.geo(paint(new THREE.TorusGeometry(R * 0.45, 0.012, 4, 36).rotateX(Math.PI / 2).scale(1, 0.3, 1), 0xd9a24a, 0.5), 0, h, 0);
}
/** a turned post with a cushion, for one bell. Returns how high the bell stands */
export const STAND = 0.74;
export function bellStand(b: Build) {
  b.at(); const L = (p: [number, number][], c: number, r = 0.6, glow = 0) => paint(new THREE.LatheGeometry(p.map(([x, y]) => new THREE.Vector2(x, y)), 26), c, r, glow, 0.03);
  b.geo(L([[0.3, 0], [0.31, 0.05], [0.22, 0.09], [0.13, 0.14], [0.1, 0.22], [0.14, 0.32], [0.15, 0.4], [0.11, 0.5], [0.16, 0.57], [0.34, 0.6], [0.35, 0.64], [0, 0.645]], 0x7a4a2c, 0.5), 0, 0, 0).geo(L([[0.3, 0.64], [0.35, 0.665], [0.35, 0.7], [0.29, 0.735], [0, 0.742]], 0x8a2c40, 0.95), 0, 0, 0); for (const [r, y] of [[0.352, 0.642], [0.155, 0.36], [0.305, 0.03]]) b.geo(paint(new THREE.TorusGeometry(r, 0.012, 6, 30).rotateX(Math.PI / 2), 0xe0a548, 0.4, 0.1), 0, y, 0); for (let i = 0; i < 4; i++) { const a = i * 1.571 + 0.785; b.box(0.035, 0.1, 0.035, 0xe0a548, Math.sin(a) * 0.35, 0.57, Math.cos(a) * 0.35, { r: a }); }
}
/** a stretch of track by a small platform */
export function fitTrack(b: Build) {
  b.at(RAIL.x, 0, RAIL.z); b.flat = true; b.box(60, 0.1, 3.8, 0x6d6459, 0, -0.03, 0); for (let q = -24; q <= 24; q += 4) b.put("rail", q, 0.02, 0); b.flat = false;
  b.box(44, 0.42, 4.4, 0x7a7068, 0, 0, -4.4); for (let i = 0; i < 36; i++) b.box(1.18, 0.05, 0.4, i % 2 ? 0xd9a53a : 0xcb9630, -21.4 + i * 1.22, 0.41, -2.4); b.put("depot_platform", 0.4, 0.12, -5.2, 0, 1); for (let k = 0; k < 7; k++) b.lamp(-3.8 + k * 1.4, 3, -4.2, 0.6, 0xffc878, 0.7);
  for (const x of [-9.6, 9.4, -17]) b.street(x, -3.3, -1.57, 0.42, 4.4); b.put("bench", -6.4, 0.42, -4.2, 0).put("planter", 6.6, 0.42, -4, 0).put("crate", 11, 0.42, -4.2, 0.3).put("trader_cart", 12.8, 0.42, -4.6, -0.4).put("signal", 13.5, 0, 2.2, -0.6).put("sign_post", -8, 0.42, -4.6, 0.1);
  for (let i = 0; i < 16; i++) b.put(["pine_a", "pine_c", "pine_b", "tree_oak"][i % 4], -27 + i * 3.6 + hash(i) * 1.6, 0, -10 - hash(i + 3) * 7, i, 1.1 + hash(i + 7) * 0.5); for (let i = 0; i < 22; i++) b.put(i % 3 ? "tallgrass" : "bush", -20 + hash(i) * 40, 0, 3 + hash(i + 5) * 4, i, 0.7 + hash(i + 2) * 0.4);
  b.string([-9.6, 4, -3.1], [9.4, 4, -3.1], 0.9, 24, [0xffc878, 0xffb055, 0xffd9a0]);
}
/** rings of light around the bell on the stand */
export class Pulse {
  group = new THREE.Group(); private m: THREE.Mesh[] = [];
  constructor(parent: THREE.Object3D) { const g = new THREE.RingGeometry(0.93, 1, 72).rotateX(-Math.PI / 2); for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); m.renderOrder = 6; m.frustumCulled = false; this.m.push(m); this.group.add(m); } this.group.visible = false; parent.add(this.group); }
  /** t: seconds since the bell was struck */
  set(t: number, col: number) { this.group.visible = false; this.m.forEach((m, i) => { const k = (t - i * 0.2) / 1.15; m.visible = k > 0 && k < 1; if (!m.visible) return; this.group.visible = true; m.scale.setScalar(0.3 + 1.05 * (1 - (1 - k) ** 2)); const M = m.material as THREE.MeshBasicMaterial; M.color.setHex(col); M.opacity = Math.min(1, (1 - k) * (1.5 - i * 0.35)); }); }
}
export type { Lamp };
