/** Store looks. An outfit repaints one Ringer's own mesh and adds a few small props that move with a bone.
 *  All of it happens once, when the people pack is loaded: no extra draw calls and nothing to update each frame.
 *
 *    const people = dress(await loadPeople("assets/people"), worn(save));   // then new Crowd(scene, people)
 *
 *  The dressed Ringer keeps its name ("mara"), so everything else in the game stays the same. */
import * as THREE from "three";
import type { PeopleMesh, PeoplePack } from "./crowd";

type V3 = [number, number, number];
/** Every point whose hue is close to `from` moves to `to` and keeps its own light and shade. First match wins. */
export interface Dye { from: number; to: number; tol?: number; y?: [number, number]; bones?: number[]; metal?: number; rough?: number }
interface Prop { geo: THREE.BufferGeometry; color: number; bone: number; at: V3; turn?: V3; size?: V3; rough?: number; metal?: number; glow?: number; both?: boolean }
interface Outfit { ringer: string; dyes: Dye[]; props: (j: number[][]) => Prop[]; soot?: (x: number, y: number, z: number, bone: number) => number }

const lathe = (p: [number, number][], n = 14) => new THREE.LatheGeometry(p.map(([x, y]) => new THREE.Vector2(x, y)), n);
const ball = (r: number, d = 1) => new THREE.IcosahedronGeometry(r, d);
const box = (x: number, y: number, z: number) => new THREE.BoxGeometry(x, y, z);
const HIPS = 0, CHEST = 2, NECK = 3, HEAD = 4, FORE_L = 6, FORE_R = 9;
const noise = (x: number, y: number, z: number) => 0.5 + 0.5 * Math.sin(x * 23 + Math.sin(z * 31) * 2) * Math.cos(y * 19 + z * 11);

/** Makes every triangle face the way its normals point. both adds the back, for brims and visors that are open shells. */
function facing(g0: THREE.BufferGeometry, both = false): THREE.BufferGeometry {
  const g = g0.index ? g0.toNonIndexed() : g0, p = g.getAttribute("position"), n = g.getAttribute("normal"), c = p.count, P: number[] = [], N: number[] = [], a = new THREE.Vector3(), b = new THREE.Vector3(), d = new THREE.Vector3(), m = new THREE.Vector3();
  const put = (i: number, s: number) => { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(s * n.getX(i), s * n.getY(i), s * n.getZ(i)); };
  for (let i = 0; i < c; i += 3) { a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1).sub(a); d.fromBufferAttribute(p, i + 2).sub(a); b.cross(d); if (b.lengthSq() < 1e-14) continue; m.set(n.getX(i) + n.getX(i + 1) + n.getX(i + 2), n.getY(i) + n.getY(i + 1) + n.getY(i + 2), n.getZ(i) + n.getZ(i + 1) + n.getZ(i + 2)); const o = b.dot(m) < 0 ? [i, i + 2, i + 1] : [i, i + 1, i + 2]; for (const k of o) put(k, 1); if (both) for (const k of [o[0], o[2], o[1]]) put(k, -1); }
  const out = new THREE.BufferGeometry(); out.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); out.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g0.dispose(); return out;
}
const tuft = (r: number, seed: number) => { const g = ball(r, 1), p = g.getAttribute("position"); for (let i = 0; i < p.count; i++) { const x = p.getX(i) / r, y = p.getY(i) / r, z = p.getZ(i) / r, k = 0.72 + 0.62 * noise(x * 1.9 + seed, y * 2.3, z * 2.1 + seed); p.setXYZ(i, x * r * k, y * r * k, z * r * k); } g.computeVertexNormals(); return g; };
/** A tuft of fur at each step around a ring. */
const fur = (color: number, bone: number, n: number, r: number, at: (a: number) => V3): Prop[] => Array.from({ length: n }, (_, i) => { const a = (i / n) * Math.PI * 2; return { geo: tuft(r * (0.85 + 0.35 * noise(i * 1.7, i, 0)), i), color, bone, at: at(a), turn: [i * 0.9, i * 2, i * 0.4] as V3, rough: 1 }; });
/** A cuff that runs down the forearm to the wrist. */
const cuff = (j: number[][], el: number, color: number, r0: number, r1: number, from = 0.35): Prop => { const a = new THREE.Vector3(...(j[el] as V3)), b = new THREE.Vector3(...(j[el + 1] as V3)), d = b.clone().sub(a), L = d.length() * (1 - from), e = new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); const c = a.addScaledVector(d, L * from / (1 - from)); return { geo: lathe([[r0 * 0.8, 0], [r0, 0.0], [r0 * 1.02, 0.02], [r1, L], [r1 * 0.8, L]], 12), color, bone: el, at: [c.x, c.y, c.z], turn: [e.x, e.y, e.z], rough: 0.7 }; };

export const OUTFITS: Record<string, Outfit> = {
  // oilskin coat, sou'wester, storm lamp on the belt
  mara_harbor: {
    ringer: "mara",
    dyes: [{ from: 0xc4532c, to: 0xf0b92c, y: [1.6, 2], bones: [HEAD] }, { from: 0xd8983a, to: 0x3f78a8, rough: 0.42, bones: [0, 1, 2, 3, 5, 6, 8, 9, 11, 14] }, { from: 0x6e3a20, to: 0xf0b92c, tol: 0.09, y: [0.5, 1.62], bones: [0, 1, 3, 6, 9, 11, 14] }, { from: 0xf0e0b8, to: 0xd8402c, tol: 0.14, y: [1.1, 1.6], bones: [1, 2, 3] }, { from: 0x5a4c3c, to: 0x3a4652, y: [0, 1] }, { from: 0x8a4524, to: 0xe0a828, y: [-0.1, 0.33] }, { from: 0x8a4524, to: 0x5a6a76, y: [0.33, 0.52], bones: [11, 12, 14, 15] }],
    props: (j) => { const y = j[HEAD][1] + 0.2, L: V3 = [0.235, j[HIPS][1] - 0.3, 0.15]; return [
      { geo: lathe([[0.168, -0.01], [0.172, 0.03], [0.156, 0.1], [0.115, 0.165], [0.05, 0.2], [0, 0.206]], 16), color: 0xf0b92c, bone: HEAD, at: [0, y, 0.0], turn: [-0.12, 0, 0], size: [1, 1, 1.12], rough: 0.4 },
      { geo: lathe([[0.15, 0.03], [0.26, -0.035], [0.268, -0.03], [0.17, 0.045]], 18), color: 0xe0a51f, bone: HEAD, at: [0, y, -0.03], turn: [-0.2, 0, 0], size: [0.94, 1, 1.22], rough: 0.4, both: true },
      { geo: lathe([[0.176, 0.018], [0.18, 0.04], [0.174, 0.058]], 16), color: 0x2b4c6c, bone: HEAD, at: [0, y, 0.0], turn: [-0.12, 0, 0], size: [1, 1, 1.12] },
      { geo: lathe([[0, 0], [0.072, 0], [0.076, 0.03], [0.05, 0.05]], 12), color: 0xc8361f, bone: HIPS, at: L, metal: 0.2, rough: 0.4 },
      { geo: lathe([[0.05, 0.05], [0.066, 0.09], [0.064, 0.13], [0.046, 0.165]], 12), color: 0xffd070, bone: HIPS, at: L, glow: 1 },
      { geo: lathe([[0.064, 0.16], [0.068, 0.175], [0.036, 0.215], [0.03, 0.235], [0, 0.24]], 12), color: 0xc8361f, bone: HIPS, at: L, metal: 0.2, rough: 0.4 },
      { geo: new THREE.TorusGeometry(0.066, 0.009, 5, 14), color: 0xd29a48, bone: HIPS, at: [L[0], L[1] + 0.23, L[2]], metal: 0.6, rough: 0.35 },
      ...[0, 1, 2, 3].map((i) => ({ geo: box(0.009, 0.13, 0.009), color: 0xd29a48, bone: HIPS, at: [L[0] + 0.07 * Math.sin(i * 1.57 + 0.78), L[1] + 0.105, L[2] + 0.07 * Math.cos(i * 1.57 + 0.78)] as V3, metal: 0.6, rough: 0.35 })),
    ]; },
  },
  // white wool, a gray fur collar and a fur edge on the hood
  wren_frost: {
    ringer: "wren",
    dyes: [{ from: 0xb8432a, to: 0xf2f4f4, tol: 0.12, rough: 0.95 }, { from: 0xe6d6b0, to: 0x6f8ba2, tol: 0.1, y: [0.5, 1.42], bones: [0, 1, 2, 3, 5, 6, 8, 9, 11, 14] }, { from: 0x9a8768, to: 0x5f7a90, tol: 0.1, y: [0.7, 1.42], bones: [0, 1, 2, 3, 5, 6, 8, 9, 11, 14] }, { from: 0x643d21, to: 0x54687c, tol: 0.08, y: [0.68, 1.3], bones: [0, 11, 14] }, { from: 0x6b5d43, to: 0x46586a, tol: 0.07, y: [0, 0.95], bones: [11, 12, 13, 14, 15, 16] }],
    props: (j) => { const h = j[HEAD], g = 0x8d969c; return [
      ...fur(g, HEAD, 26, 0.038, (a) => [0.108 * Math.sin(a), h[1] + 0.105 + 0.132 * Math.cos(a), 0.098 - 0.035 * Math.cos(a)]),
      ...fur(0xa3abb0, NECK, 26, 0.066, (a) => [0.185 * Math.sin(a), j[NECK][1] - 0.02 + 0.015 * Math.cos(a * 3), -0.01 + 0.155 * Math.cos(a)]),
      ...fur(g, CHEST, 40, 0.042, (a) => [0.305 * Math.sin(a), 1.045, -0.005 + 0.215 * Math.cos(a)]),
      { ...cuff(j, FORE_L, g, 0.066, 0.062, 0.68), rough: 1 }, { ...cuff(j, FORE_R, g, 0.066, 0.062, 0.68), rough: 1 },
    ]; },
  },
  // plum tailcoat with scorched tails, white tie, a rose and a feather in the hat
  odell_gala: {
    ringer: "odell",
    dyes: [{ from: 0x782d29, to: 0x5e2a56, tol: 0.09, bones: [0, 1, 2, 3, 5, 6, 8, 9, 11, 14] }, { from: 0x2c1312, to: 0x3c2348, tol: 0.09, bones: [0, 1, 2, 3, 11, 14], y: [0.4, 1.56] }, { from: 0x472a2a, to: 0x3a2f44, tol: 0.12, y: [1.8, 2.2], bones: [HEAD] }, { from: 0xa77c39, to: 0xc03a5c, tol: 0.14, y: [1.86, 2.0], bones: [HEAD] }],
    soot: (x, y, z, b) => (b === HIPS || b === 1 || b === 11 || b === 14) && z < 0.12 && y < 1 ? Math.max(0, (0.86 + 0.2 * (noise(x * 1.4, 0, z) - 0.5) - y) / 0.14) : 0,
    props: (j) => { const n = j[NECK], h = j[HEAD]; return [
      { geo: lathe([[0, -0.075], [0.052, -0.07], [0.018, -0.012], [0.018, 0.012], [0.052, 0.07], [0, 0.075]], 8), color: 0xfbf8ee, bone: CHEST, at: [0, n[1] - 0.14, 0.215], turn: [0, 0, Math.PI / 2], size: [1, 1, 0.6], rough: 0.8 },
      ...[0, 1, 2, 3, 4].map((i) => ({ geo: ball(0.027), color: i === 4 ? 0xff5a48 : 0xd8261e, bone: CHEST, at: [0.15 + (i < 4 ? 0.024 * Math.sin(i * 1.57) : 0), n[1] - 0.17 + (i < 4 ? 0.024 * Math.cos(i * 1.57) : 0), 0.175 + (i === 4 ? 0.018 : 0)] as V3, rough: 0.7 })),
      { geo: box(0.05, 0.016, 0.03), color: 0x4f8a3c, bone: CHEST, at: [0.165, n[1] - 0.215, 0.18], turn: [0, 0, 0.7] },
      ...[0, 1, 2].map((i) => ({ geo: lathe([[0, 0], [0.022, 0.03], [0.05, 0.12], [0.056, 0.2], [0.036, 0.29], [0, 0.35]], 8), color: [0xf4d9e4, 0xe890b0, 0xfdf4f6][i], bone: HEAD, at: [0.142 + i * 0.004, h[1] + 0.2, -0.0 - i * 0.03] as V3, size: [0.32, 1 - i * 0.16, 0.95] as V3, turn: [-0.25 - i * 0.42, 0, -0.12 - i * 0.05] as V3, rough: 0.95 })),
    ]; },
  },
  // dark work shirt, bright leather apron, long gauntlets, a raised welding visor and soot
  ash_forge: {
    ringer: "ash",
    dyes: [{ from: 0xac9f82, to: 0x5a5c62, tol: 0.13, y: [0.6, 1.5], bones: [0, 1, 2, 3, 5, 6, 8, 9, 11, 14] }, { from: 0x9c8b69, to: 0x6c4634, tol: 0.1, y: [1.4, 1.57], bones: [2, 3] }, { from: 0x5f361e, to: 0xa9602c, tol: 0.09, y: [0.45, 1.36], bones: [0, 1, 2, 11, 14] }, { from: 0x7e461e, to: 0x7a4a2a, tol: 0.09, y: [0.7, 1.4], bones: [6, 7, 9, 10] }],
    soot: (x, y, z, b) => (b === HEAD ? (y < 1.66 && noise(x * 2.2, y * 2, z) > 0.72 ? 0.5 : 0) : y < 1.4 && y > 0.4 && noise(x * 0.8, y * 0.7, z) > 0.78 ? 0.45 : 0),
    props: (j) => { const h = j[HEAD]; return [
      cuff(j, FORE_L, 0x9c5226, 0.098, 0.062, 0.12), cuff(j, FORE_R, 0x9c5226, 0.098, 0.062, 0.12), { ...cuff(j, FORE_L, 0x59301a, 0.104, 0.1, 0.1), size: [1, 0.16, 1] }, { ...cuff(j, FORE_R, 0x59301a, 0.104, 0.1, 0.1), size: [1, 0.16, 1] },
      { geo: new THREE.CylinderGeometry(0.15, 0.135, 0.2, 9, 1, true, -1.15, 2.3), color: 0x7d878c, bone: HEAD, at: [0, h[1] + 0.24, 0.014], turn: [-0.62, 0, 0], metal: 0.5, rough: 0.4, both: true },
      { geo: new THREE.CylinderGeometry(0.158, 0.152, 0.065, 9, 1, true, -0.62, 1.24), color: 0x2f7a5c, bone: HEAD, at: [0, h[1] + 0.243, 0.018], turn: [-0.62, 0, 0], glow: 0.35, rough: 0.2 },
      ...[-1, 1].map((s) => ({ geo: new THREE.CylinderGeometry(0.03, 0.03, 0.02, 10), color: 0xd29a48, bone: HEAD, at: [s * 0.128, h[1] + 0.2, 0.0] as V3, turn: [0, 0, Math.PI / 2] as V3, metal: 0.6, rough: 0.35 })),
    ]; },
  },
};

/** The outfits a save is wearing, as ids for dress(). */
export const worn = (s: { cosmetics: { outfit: Partial<Record<string, string>> } }): string[] => Object.entries(s.cosmetics.outfit).filter(([r, id]) => id && OUTFITS[id]?.ringer === r).map(([, id]) => id!);

const rgb = (h: number): V3 => [(h >> 16) & 255, (h >> 8) & 255, h & 255];
/** Repaints a color array in place. at(i) gives the point's height and bone. */
export function dye(col: Uint8Array, n: number, dyes: Dye[], y: (i: number) => number, bone?: (i: number) => number, mat?: Uint8Array): void {
  const D = dyes.map((d) => { const f = rgb(d.from), m = Math.max(...f); return { d, m, f: f.map((v) => v / m), to: rgb(d.to), tol: d.tol ?? 0.11, bones: d.bones && new Set(d.bones) }; });
  for (let i = 0; i < n; i++) {
    const k = i * 4, r = col[k], g = col[k + 1], b = col[k + 2], m = Math.max(r, g, b, 1), h = y(i);
    for (const q of D) {
      if (Math.abs(r / m - q.f[0]) > q.tol || Math.abs(g / m - q.f[1]) > q.tol || Math.abs(b / m - q.f[2]) > q.tol) continue;
      if (q.d.y && (h < q.d.y[0] || h > q.d.y[1])) continue; if (q.bones && !q.bones.has(bone!(i))) continue;
      const s = Math.min(1.12, m / q.m); for (let c = 0; c < 3; c++) col[k + c] = Math.min(255, q.to[c] * s);
      if (mat) { if (q.d.rough !== undefined) mat[k] = q.d.rough * 255; if (q.d.metal !== undefined) mat[k + 1] = q.d.metal * 255; }
      break;
    }
  }
}

function dressMesh(m: PeopleMesh, bin: ArrayBuffer, o: Outfit, joints: number[][]): { head: Omit<PeopleMesh, "v" | "i">; vert: Uint8Array; index: Uint16Array } {
  const n0 = m.nv, q0 = new Uint16Array(bin, m.v, n0 * 4), part = (k: number) => new Uint8Array(bin, m.v + n0 * (8 + k * 4), n0 * 4);
  const geos = o.props(joints).map((p) => { const g = facing(p.geo, p.both), M = new THREE.Matrix4().compose(new THREE.Vector3(...p.at), new THREE.Quaternion().setFromEuler(new THREE.Euler(...(p.turn ?? [0, 0, 0]))), new THREE.Vector3(...(p.size ?? [1, 1, 1]))); g.applyMatrix4(M); return { p, g, n: g.getAttribute("position").count }; });
  const n = n0 + geos.reduce((a, g) => a + g.n, 0), pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint8Array(n * 4), mat = new Uint8Array(n * 4), jo = new Uint8Array(n * 4), we = new Uint8Array(n * 4), idx: number[] = Array.from(new Uint16Array(bin, m.i, m.ni));
  for (let i = 0; i < n0; i++) for (let a = 0; a < 3; a++) pos[i * 3 + a] = m.min[a] + (q0[i * 4 + a] / 65535) * (m.max[a] - m.min[a]);
  nor.set(new Int8Array(bin, m.v + n0 * 8, n0 * 4)); col.set(part(1)); mat.set(part(2)); jo.set(part(3)); we.set(part(4));
  const main = (i: number) => { let b = 0; for (let k = 1; k < 3; k++) if (we[i * 4 + k] > we[i * 4 + b]) b = k; return jo[i * 4 + b]; };
  dye(col, n0, o.dyes, (i) => pos[i * 3 + 1], main, mat);
  let at = n0;
  for (const { p, g, n: c } of geos) {
    const P = g.getAttribute("position"), N = g.getAttribute("normal"), C = rgb(p.color);
    for (let i = 0; i < c; i++) { const k = at + i, sh = 0.93 + 0.1 * noise(P.getX(i) * 3, P.getY(i) * 3, P.getZ(i) * 3); pos.set([P.getX(i), P.getY(i), P.getZ(i)], k * 3); nor.set([N.getX(i) * 127, N.getY(i) * 127, N.getZ(i) * 127, 0], k * 4); col.set([Math.min(255, C[0] * sh), Math.min(255, C[1] * sh), Math.min(255, C[2] * sh), 255], k * 4); mat.set([(p.rough ?? 0.6) * 255, (p.metal ?? 0) * 255, (p.glow ?? 0) * 255, 0], k * 4); jo.set([p.bone, 0, 0, 0], k * 4); we.set([255, 0, 0, 0], k * 4); }
    for (let i = 0; i < c; i++) idx.push(at + i);
    at += c; g.dispose();
  }
  if (o.soot) for (let i = 0; i < n0; i++) { const s = Math.min(1, o.soot(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2], main(i))); if (s > 0) { for (let c = 0; c < 3; c++) col[i * 4 + c] = col[i * 4 + c] * (1 - 0.8 * s) + [30, 24, 22][c] * 0.8 * s; } }
  const min = [1e9, 1e9, 1e9], max = [-1e9, -1e9, -1e9]; for (let i = 0; i < n; i++) for (let a = 0; a < 3; a++) { min[a] = Math.min(min[a], pos[i * 3 + a]); max[a] = Math.max(max[a], pos[i * 3 + a]); }
  const vert = new Uint8Array(n * 28), q = new Uint16Array(vert.buffer, 0, n * 4); for (let i = 0; i < n; i++) for (let a = 0; a < 3; a++) q[i * 4 + a] = Math.round(((pos[i * 3 + a] - min[a]) / (max[a] - min[a] || 1)) * 65535);
  [nor, col, mat, jo, we].forEach((b, k) => vert.set(new Uint8Array(b.buffer), n * (8 + k * 4)));
  return { head: { ...m, nv: n, ni: idx.length, min, max }, vert, index: new Uint16Array(idx) };
}

/** A copy of the pack in which each listed outfit has replaced that Ringer's usual look. Unknown ids are skipped. The pack given is not changed. */
export function dress(pack: PeoplePack, ids: readonly string[]): PeoplePack {
  const jobs: { k: string; r: ReturnType<typeof dressMesh> }[] = [];
  for (const id of ids) { const o = OUTFITS[id], base = o && pack.json.meshes[o.ringer]; if (!o || !base?.joints) continue; for (const k of [o.ringer, `${o.ringer}_lo`]) { const m = pack.json.meshes[k]; if (m) jobs.push({ k, r: dressMesh(m, pack.bin, o, base.joints) }); } }
  if (!jobs.length) return pack;
  const pad = (v: number) => (v + 3) & ~3; let end = pad(pack.bin.byteLength); const total = jobs.reduce((a, { r }) => a + pad(r.vert.byteLength) + pad(r.index.byteLength), end);
  const bin = new ArrayBuffer(total), all = new Uint8Array(bin), meshes = { ...pack.json.meshes }; all.set(new Uint8Array(pack.bin));
  for (const { k, r } of jobs) { const v = end, i = pad(v + r.vert.byteLength); all.set(r.vert, v); new Uint16Array(bin, i, r.index.length).set(r.index); end = pad(i + r.index.byteLength); meshes[k] = { ...r.head, v, i }; }
  return { json: { ...pack.json, meshes }, bin };
}

/** Paint for the player's tram. */
export const TRAMS: Record<string, Dye[]> = {
  tram_night: [{ from: 0x34746c, to: 0x12503a, tol: 0.14, rough: 0.35 }, { from: 0xd4c8b0, to: 0x123a2e, tol: 0.07, rough: 0.35 }, { from: 0xa8a088, to: 0x123a2e, tol: 0.05, rough: 0.35 }, { from: 0x888c88, to: 0xc8923e, tol: 0.05, y: [0.5, 3.4], metal: 0.6, rough: 0.35 }, { from: 0xb44838, to: 0xd8a040, tol: 0.12, metal: 0.5, rough: 0.35 }],
};
/** A repainted copy of the kit's tram, for the kit material. Returns the same geometry when the id is unknown. */
export function skinTram(geo: THREE.BufferGeometry, id: string): THREE.BufferGeometry {
  const d = TRAMS[id]; if (!d) return geo;
  const g = geo.clone(), p = g.getAttribute("position"); dye(g.getAttribute("color").array as Uint8Array, p.count, d, (i) => p.getY(i), undefined, g.getAttribute("mat").array as Uint8Array); return g;
}
