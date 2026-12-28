/** Turns the looks in outfits.ts into meshes, and repaints the tram. */
import * as THREE from "three";
import type { PeopleMesh, PeoplePack } from "./crowd";
import { facing, HEAD, noise, OUTFITS, type Dye, type Outfit, type V3 } from "./outfits";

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
