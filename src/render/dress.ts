/** Turns the looks in outfits.ts into meshes, and repaints the tram. */
import * as THREE from "three";
import type { PeopleMesh, PeoplePack } from "./crowd";
import { Shape } from "./bells";
import { CHEST, facing, HEAD, NECK, noise, OUTFITS, type Dye, type Outfit, type V3 } from "./outfits";
import { padding, TRADE_WEAR, type Pad } from "./padded";
import { bareUnder, suit, type Forge } from "./lords";
import { setOf, TONES } from "./lordmat";
import { lordTram } from "./lordkit";

/** The outfits a save is wearing, as ids for dress(). */
export const worn = (s: { cosmetics: { outfit: Partial<Record<string, string>> } }): string[] => Object.entries(s.cosmetics.outfit).filter(([r, id]) => id && (OUTFITS[id]?.ringer === r)).map(([, id]) => id!);

/** combed hair counts as hair, and an eye as the skin round it, for whatever leaves parts of a head out */
const like = (k: number) => (k === 12 ? 5 : k === 11 ? 1 : k);
const rgb = (h: number): V3 => [(h >> 16) & 255, (h >> 8) & 255, h & 255];
/** Repaints a color array in place. at(i) gives the point's height and bone. */
export function dye(col: Uint8Array, n: number, dyes: Dye[], y: (i: number) => number, bone?: (i: number) => number, mat?: Uint8Array, kind?: (i: number) => number): void {
  const D = dyes.map((d) => { const f = rgb(d.from), m = Math.max(...f); return { d, m, f: f.map((v) => v / m), to: rgb(d.to), tol: d.tol ?? 0.11, bones: d.bones && new Set(d.bones) }; });
  for (let i = 0; i < n; i++) {
    const k = i * 4, r = col[k], g = col[k + 1], b = col[k + 2], m = Math.max(r, g, b, 1), h = y(i);
    for (const q of D) {
      if (Math.abs(r / m - q.f[0]) > q.tol || Math.abs(g / m - q.f[1]) > q.tol || Math.abs(b / m - q.f[2]) > q.tol) continue;
      if (q.d.y && (h < q.d.y[0] || h > q.d.y[1])) continue; if (q.bones && !q.bones.has(bone!(i))) continue; if (q.d.kind !== undefined && kind && kind(i) !== q.d.kind) continue;
      const s = Math.min(1.12, m / q.m); for (let c = 0; c < 3; c++) col[k + c] = Math.min(255, q.to[c] * s);
      if (mat && !(kind && kind(i) > 10)) { if (q.d.rough !== undefined) mat[k] = q.d.rough * 255; if (q.d.metal !== undefined) mat[k + 1] = q.d.metal * 255; }
      break;
    }
  }
}

/** An outfit, with what goes over it and which of the person's own points that hides */
interface Dressing extends Pick<Outfit, "dyes" | "props" | "soot"> { cut?: (x: number, y: number, z: number, bone: number, kind: number) => boolean; /** finished pieces that bring their own paint: a Lord's armor */ more?: Forge; /** gloves over the hands that stay, in this color */ glove?: number }
const mix = (a: number, b: number, t: number) => a + (b - a) * t;

/** Points that are the same in place, facing and color become one: a prop then costs a third of the points */
function weld(g0: THREE.BufferGeometry): { g: THREE.BufferGeometry; n: number; ix: number[] } {
  const A = (["position", "normal", "color"] as const).map((k) => g0.getAttribute(k)).filter(Boolean), n0 = A[0].count, seen = new Map<string, number>(), first: number[] = [], ix: number[] = [];
  for (let i = 0; i < n0; i++) { let k = ""; for (const a of A) k += Math.round(a.getX(i) * 4000) + "," + Math.round(a.getY(i) * 4000) + "," + Math.round(a.getZ(i) * 4000) + ";"; let v = seen.get(k); if (v === undefined) { seen.set(k, (v = first.length)); first.push(i); } ix.push(v); }
  const g = new THREE.BufferGeometry(); (["position", "normal", "color"] as const).forEach((k) => { const a = g0.getAttribute(k); if (!a) return; const o = new Float32Array(first.length * 3); first.forEach((i, q) => o.set([a.getX(i), a.getY(i), a.getZ(i)], q * 3)); g.setAttribute(k, new THREE.BufferAttribute(o, 3)); }); g0.dispose(); return { g, n: first.length, ix };
}
function dressMesh(m: PeopleMesh, bin: ArrayBuffer, o: Dressing, joints: number[][]): { head: Omit<PeopleMesh, "v" | "i">; vert: Uint8Array; index: Uint16Array } {
  const n0 = m.nv, q0 = new Uint16Array(bin, m.v, n0 * 4), part = (k: number) => new Uint8Array(bin, m.v + n0 * (8 + k * 4), n0 * 4);
  const geos = o.props(joints).map((p) => { const g = facing(p.geo, p.both), M = new THREE.Matrix4().compose(new THREE.Vector3(...p.at), new THREE.Quaternion().setFromEuler(new THREE.Euler(...(p.turn ?? [0, 0, 0]))), new THREE.Vector3(...(p.size ?? [1, 1, 1]))); g.applyMatrix4(M); return { p, ...weld(g) }; });
  const w = o.more, nw = w ? w.pos.length / 3 : 0, n = n0 + geos.reduce((a, g) => a + g.n, 0) + nw, pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint8Array(n * 4), mat = new Uint8Array(n * 4), jo = new Uint8Array(n * 4), we = new Uint8Array(n * 4), idx: number[] = Array.from(new Uint16Array(bin, m.i, m.ni));
  for (let i = 0; i < n0; i++) for (let a = 0; a < 3; a++) pos[i * 3 + a] = m.min[a] + (q0[i * 4 + a] / 65535) * (m.max[a] - m.min[a]);
  nor.set(new Int8Array(bin, m.v + n0 * 8, n0 * 4)); col.set(part(1)); mat.set(part(2)); jo.set(part(3)); we.set(part(4));
  const main = (i: number) => { let b = 0; for (let k = 1; k < 3; k++) if (we[i * 4 + k] > we[i * 4 + b]) b = k; return jo[i * 4 + b]; };
  dye(col, n0, o.dyes, (i) => pos[i * 3 + 1], main, mat, (i) => jo[i * 4 + 3]);
  if (o.cut) { const gone = new Uint8Array(n0); for (let i = 0; i < n0; i++) gone[i] = o.cut(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2], main(i), like(jo[i * 4 + 3])) ? 1 : 0; let k = 0; for (let i = 0; i < idx.length; i += 3) if (w ? !(gone[idx[i]] || gone[idx[i + 1]] || gone[idx[i + 2]]) : !(gone[idx[i]] && gone[idx[i + 1]] && gone[idx[i + 2]])) { idx[k] = idx[i]; idx[k + 1] = idx[i + 1]; idx[k + 2] = idx[i + 2]; k += 3; } idx.length = k; }
  let at = n0;
  for (const { p, g, n: c, ix } of geos) {
    const P = g.getAttribute("position"), N = g.getAttribute("normal"), K = g.getAttribute("color"), C = rgb(p.color), kind = p.kind ?? ((p.metal ?? 0) >= 0.3 ? 6 : (p.glow ?? 0) > 0.1 || (p.rough ?? 0.6) < 0.5 ? 0 : (p.rough ?? 0.6) >= 0.8 ? 2 : 4), lit = p.glow ?? 0;
    for (let i = 0; i < c; i++) { const k = at + i, sh = (0.93 + 0.1 * noise(P.getX(i) * 3, P.getY(i) * 3, P.getZ(i) * 3)) * mix(0.88 + 0.16 * N.getY(i), 1, lit); if (K) { C[0] = K.getX(i) * 255; C[1] = K.getY(i) * 255; C[2] = K.getZ(i) * 255; } pos.set([P.getX(i), P.getY(i), P.getZ(i)], k * 3); nor.set([N.getX(i) * 127, N.getY(i) * 127, N.getZ(i) * 127, 0], k * 4); col.set([Math.min(255, C[0] * sh), Math.min(255, C[1] * sh), Math.min(255, C[2] * sh), 255], k * 4); mat.set([(p.rough ?? 0.6) * 255, (p.metal ?? 0) * 255, (p.glow ?? 0) * 255, 0], k * 4); jo.set([p.bone, 0, 0, kind], k * 4); we.set([255, 0, 0, 0], k * 4); if (p.skin) { const S = p.skin(P.getX(i), P.getY(i), P.getZ(i)).slice(0, 3), t = S.reduce((a, q) => a + q[1], 0); let left = 255; S.forEach(([b, w], q) => { const v = q === S.length - 1 ? left : Math.round((w / t) * 255); left -= v; jo[k * 4 + q] = b; we[k * 4 + q] = v; }); } }
    for (const i of ix) idx.push(at + i);
    at += c; g.dispose();
  }
  if (w) { pos.set(w.pos, at * 3); nor.set(w.nor, at * 4); col.set(w.col, at * 4); mat.set(w.mat, at * 4); jo.set(w.jo, at * 4); we.set(w.we, at * 4); for (const i of w.idx) idx.push(at + i); at += nw; }
  if (o.glove !== undefined) { const C = rgb(o.glove); for (let i = 0; i < n0; i++) { const b = main(i); if (b !== 7 && b !== 10) continue; const k = i * 4, L = Math.max(col[k], col[k + 1], col[k + 2]) / 150; for (let c = 0; c < 3; c++) col[k + c] = Math.min(255, C[c] * (0.8 + L)); mat[k] = 150; mat[k + 1] = 40; jo[k + 3] = 4; } }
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

/** Paint for the player's tram. glow: how strongly the painted part shines. */
export type Paint = Dye & { glow?: number };
const BODY = 0xb4aa94, PANEL = 0x34746c, PALE = 0x988f78, STEEL = 0x888c88, LIT = 0xf0bb73, GLASS = 0x8fb4c0, TRIM = 0xb0844a, BOX = 0xb44838, LAMP = 0xfcdba5, WOOD = 0x9a7858;
const body = (upper: number, lower: number, trim: number, o: Partial<Paint> = {}, steel = trim): Paint[] => [{ from: PANEL, to: lower, tol: 0.16, rough: 0.35, ...o }, { from: BODY, to: upper, tol: 0.055, rough: 0.35, ...o }, { from: PALE, to: upper, tol: 0.045, rough: 0.35, ...o }, { from: STEEL, to: steel, tol: 0.05, y: [0.5, 3.4], metal: 0.4, rough: 0.35 }, { from: TRIM, to: trim, tol: 0.13, metal: 0.4, rough: 0.35 }];
export const TRAMS: Record<string, Paint[]> = {
  tram_night: [{ from: 0x34746c, to: 0x12503a, tol: 0.14, rough: 0.35 }, { from: 0xd4c8b0, to: 0x123a2e, tol: 0.07, rough: 0.35 }, { from: 0xa8a088, to: 0x123a2e, tol: 0.05, rough: 0.35 }, { from: 0x888c88, to: 0xc8923e, tol: 0.05, y: [0.5, 3.4], metal: 0.6, rough: 0.35 }, { from: 0xb44838, to: 0xd8a040, tol: 0.12, metal: 0.5, rough: 0.35 }],
  tram_sea: [{ from: LIT, to: LIT, tol: 0.1 }, ...body(0xfff0cc, 0x58b0dc, 0xf0c468, {}, 0xf4efe0), { from: BOX, to: 0xf0866a, tol: 0.14 }, { from: WOOD, to: 0xf0866a, tol: 0.1, y: [2.7, 4] }],
  tram_market: [{ from: LIT, to: LIT, tol: 0.1 }, ...body(0xd0603a, 0x2f7f78, 0xf0c050), { from: BOX, to: 0xe8b040, tol: 0.14 }],
  tram_ghost: [{ from: LIT, to: 0xd4f4f4, tol: 0.2, glow: 0.95 }, { from: LAMP, to: 0xe4ffff, tol: 0.14, glow: 1 }, { from: 0xfbb74d, to: 0xc8f0f0, tol: 0.2, glow: 0.9, y: [2.4, 2.7] }, ...body(0xeef2e6, 0xb4c4c0, 0xdce6e2, { rough: 0.7 }, 0xa4b4b2), { from: GLASS, to: 0xa8ccd4, tol: 0.12, glow: 0.22 }, { from: BOX, to: 0xc8d2cc, tol: 0.14 }, { from: WOOD, to: 0xb8c0b8, tol: 0.12 }],
  tram_opera: [{ from: LIT, to: 0xffc05a, tol: 0.1 }, ...body(0x231b20, 0x160f14, 0xf0bc4c, { rough: 0.2 }), { from: BOX, to: 0x9a1f34, tol: 0.14 }, { from: WOOD, to: 0x9a1f34, tol: 0.1, y: [2.7, 4] }],
  tram_ember: [{ from: LIT, to: 0xffa040, tol: 0.2, glow: 1 }, { from: LAMP, to: 0xffc070, tol: 0.14, glow: 1 }, ...body(0x2a2628, 0x1c191b, 0x7a6460), { from: GLASS, to: 0x5e2412, tol: 0.12, glow: 0.25 }, { from: BOX, to: 0x3a2a26, tol: 0.14 }, { from: WOOD, to: 0x2a2220, tol: 0.12 }],
  tram_tide: [{ from: LIT, to: 0x9ffff0, tol: 0.2, glow: 0.9 }, { from: LAMP, to: 0xc8fff4, tol: 0.14, glow: 1 }, ...body(0x3f8a78, 0x1d5058, 0xc09450), { from: GLASS, to: 0x1f9a9a, tol: 0.12, glow: 0.35 }, { from: BOX, to: 0x8a6434, tol: 0.14 }, { from: WOOD, to: 0x245a58, tol: 0.12 }],
  tram_thorn: [{ from: LIT, to: 0xd8ff80, tol: 0.2, glow: 0.85 }, { from: LAMP, to: 0xe8ffb0, tol: 0.14, glow: 1 }, ...body(0x5e4a32, 0x38451f, 0xd8c8a0, { rough: 0.85 }), { from: GLASS, to: 0x5a8a20, tol: 0.12, glow: 0.35 }, { from: BOX, to: 0xcab890, tol: 0.14 }, { from: WOOD, to: 0x4a3826, tol: 0.12 }],
  tram_storm: [{ from: LIT, to: 0xc8b8ff, tol: 0.2, glow: 0.95 }, { from: LAMP, to: 0xe4dcff, tol: 0.14, glow: 1 }, ...body(0x4a546e, 0x272b44, 0xb8c0d8), { from: GLASS, to: 0x352c80, tol: 0.12, glow: 0.3 }, { from: BOX, to: 0x5a4a9a, tol: 0.14 }, { from: WOOD, to: 0x343a54, tol: 0.12 }],
  tram_dawn: [{ from: LIT, to: 0xffe9a8, tol: 0.2, glow: 1 }, { from: LAMP, to: 0xfff4d0, tol: 0.14, glow: 1 }, ...body(0xf8f0e0, 0xe8dcc0, 0xe8ac38), { from: GLASS, to: 0xffd880, tol: 0.12, glow: 0.35 }, { from: BOX, to: 0xe8ac38, tol: 0.14 }, { from: WOOD, to: 0xd8a040, tol: 0.12 }],
  tram_hollow: [{ from: LIT, to: 0xb8e8ff, tol: 0.2, glow: 0.8 }, { from: LAMP, to: 0xd8f4ff, tol: 0.14, glow: 1 }, ...body(0x1c1e26, 0x101218, 0xd8cfb8, { rough: 0.6 }), { from: GLASS, to: 0x6aa8c8, tol: 0.12, glow: 0.3 }, { from: BOX, to: 0xc8bfa8, tol: 0.14 }, { from: WOOD, to: 0x1a1c22, tol: 0.12 }],
  tram_rust: [{ from: LIT, to: 0xe0a050, tol: 0.1 }, ...body(0x8a5a44, 0x74442e, 0x7c6450, { rough: 0.95 }, 0x6a5446), { from: BOX, to: 0x74402a, tol: 0.14 }],
};
/** The color of a tram's own lamps and the light from its windows, where it is not the usual warm one. */
export const TRAM_LIGHT: Record<string, number> = { tram_ghost: 0xbfeef4, tram_ember: 0xffa860, tram_tide: 0x7fe8e0, tram_thorn: 0xc8f080, tram_storm: 0xb0a0ff, tram_dawn: 0xffe6a8, tram_hollow: 0xb8e4ff };
/** What a paint job adds along the sides. */
const EXTRA: Record<string, (s: Shape) => void> = {
  // striped awnings over every window, with fruit on ledges below
  tram_market(s) {
    const box = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d), C = [0xf6ead0, 0xd8402c], D = [0xf6ead0, 0x2f8a80];
    for (const q of [-1, 1]) for (let b = 0; b < 4; b++) { const x0 = -4.55 + b * 2.42, P = b % 2 ? D : C, N = 8, w = 2.1 / N; for (let i = 0; i < N; i++) { const x = x0 + (i + 0.5) * w; s.add(box(w, 0.035, 0.56), { c: P[i % 2], r: 0.9, at: [x, 2.52, q * 1.46], turn: [q * 0.5, 0, 0], low: 0.1 }); s.add(new THREE.CylinderGeometry(w / 2, w / 2, 0.03, 10, 1, false, 0, Math.PI).rotateX(Math.PI / 2).rotateZ(-Math.PI / 2), { c: P[i % 2], r: 0.9, at: [x, 2.375, q * 1.715], low: 0.1 }); }
      s.add(box(2.06, 0.05, 0.3), { c: 0xa8743e, r: 0.9, at: [x0 + 1.05, 1.36, q * 1.36] }); for (let i = 0; i < 9; i++) { const F = [0xf09a2c, 0xc8342c, 0x86b03c, 0xf0cc4c][(b + Math.floor(i / 3)) % 4]; s.add(new THREE.SphereGeometry(0.085, 6, 4), { c: F, r: 0.5, at: [x0 + 0.18 + i * 0.217, 1.455 + (i % 3 === 1 ? 0.03 : 0), q * (1.36 + (i % 2) * 0.05)] }); } }
    for (const q of [-1, 1]) for (let i = 0; i < 24; i++) s.add(new THREE.ConeGeometry(0.11, 0.2, 3, 1).rotateX(Math.PI), { c: [0xf0c050, 0xd8402c, 0x2f8a80, 0xf6ead0][i % 4], r: 0.9, at: [-5.1 + i * 0.41, 2.9 - Math.sin(((i % 7) / 6) * Math.PI) * 0.07, q * 1.3], size: [1, 1, 0.14] });
  },
  // red velvet looped over the windows, and a gold bead under the roof
  tram_opera(s) {
    for (const q of [-1, 1]) { for (let i = 0; i < 9; i++) { const x = -4.5 + i * 1.1; for (const [r, c] of [[0.05, 0xb02440], [0.032, 0x8a1830]] as const) s.add(new THREE.TorusGeometry(r > 0.04 ? 0.5 : 0.4, r, 5, 12, Math.PI).rotateX(Math.PI), { c, r: 0.8, at: [x, 2.6, q * 1.285], size: [1, 0.46, 0.8], low: 0.1 }); s.add(new THREE.OctahedronGeometry(0.075), { c: 0xf0c050, r: 0.3, m: 0.4, at: [x - 0.55, 2.6, q * 1.31], size: [1, 1.4, 0.6] }); } for (let i = 0; i < 40; i++) s.add(new THREE.OctahedronGeometry(0.045), { c: 0xf0c050, r: 0.3, m: 0.4, at: [-5.0 + i * 0.255, 2.98, q * 1.28] }); }
  },
};
/** sets one geometry in kit format behind another */
function join(a: THREE.BufferGeometry, b: THREE.BufferGeometry): THREE.BufferGeometry {
  const o = new THREE.BufferGeometry(), n = a.getAttribute("position").count; for (const [k, C, s, N] of [["position", Float32Array, 3, false], ["normal", Int8Array, 4, true], ["color", Uint8Array, 4, true], ["mat", Uint8Array, 4, true]] as const) { const A = a.getAttribute(k).array, B = b.getAttribute(k).array, r = new C(A.length + B.length); r.set(A); r.set(B, A.length); o.setAttribute(k, new THREE.BufferAttribute(r, s, N)); }
  const A = a.index!.array, B = b.index!.array, ix = new Uint16Array(A.length + B.length); ix.set(A); for (let i = 0; i < B.length; i++) ix[A.length + i] = B[i] + n; o.setIndex(new THREE.BufferAttribute(ix, 1)); o.computeBoundingBox(); o.computeBoundingSphere(); return o;
}
/** A repainted copy of the kit's tram, for the kit material. Returns the same geometry when the id is unknown. */
export function skinTram(geo: THREE.BufferGeometry, id: string): THREE.BufferGeometry {
  const d = TRAMS[id]; if (!d) return geo;
  let g = geo.clone(); const p = g.getAttribute("position"), col = g.getAttribute("color").array as Uint8Array, mat = g.getAttribute("mat").array as Uint8Array;
  if (d.some((q) => q.glow !== undefined)) { const was = col.slice(), D = d.filter((q) => q.glow !== undefined), one = new Uint8Array(4); for (let i = 0; i < p.count; i++) for (const q of D) { one.set(was.subarray(i * 4, i * 4 + 4)); const m = Math.max(one[0], one[1], one[2], 1), f = rgb(q.from), F = Math.max(...f), y = p.getY(i); if (f.every((v, c) => Math.abs(one[c] / m - v / F) <= (q.tol ?? 0.11)) && !(q.y && (y < q.y[0] || y > q.y[1]))) { if (mat[i * 4 + 2] > 60 || q.from === GLASS) mat[i * 4 + 2] = q.glow! * 255; break; } } }
  dye(col, p.count, d, (i) => p.getY(i), undefined, mat);
  if (id === "tram_rust") for (let i = 0; i < p.count; i++) { if (mat[i * 4 + 2] > 60) continue; const x = p.getX(i), y = p.getY(i), z = p.getZ(i), n = noise(x * 0.13, y * 0.11, z * 0.2), m = noise(z * 0.31 + 4, x * 0.23, y * 0.17), c = n > 0.64 ? [186, 96, 44] : m > 0.7 ? [132, 128, 116] : m < 0.24 ? [66, 40, 30] : null; if (c) { const L = Math.max(col[i * 4], col[i * 4 + 1], col[i * 4 + 2]) / 150; for (let j = 0; j < 3; j++) col[i * 4 + j] = Math.min(255, col[i * 4 + j] * 0.3 + c[j] * Math.min(1.1, L) * 0.7); } }
  const add = EXTRA[id]; if (add) { const s = new Shape(); add(s); const e = s.build(), j = join(g, e); g.dispose(); e.dispose(); g = j; } if (setOf(id)) { const j = lordTram(g, id); g.dispose(); g = j; } g.name = id; return g;
}
/** What one person has on besides their own clothes: an outfit from the store, padded clothes over it, or the things of a trade. */
export interface Wear { wear?: string; pad?: Pad; trade?: string }
/** One name for each way to be dressed. Empty: just as they are */
export const wearKey = (w: Wear): string => (w.wear ?? "") + (w.pad?.coat || w.pad?.boots ? `+${w.pad.coat ? "coat" : ""}${w.pad.boots ? "boots" : ""}${w.pad.only ? "only" : ""}` : "") + (w.trade ? `@${w.trade}` : "");
/** a finished mesh in a small buffer of its own, without the points nothing uses any more */
function packed(r: ReturnType<typeof dressMesh>): { m: PeopleMesh; bin: ArrayBuffer } { const i = (r.vert.byteLength + 3) & ~3, bin = new ArrayBuffer(i + r.index.byteLength); new Uint8Array(bin).set(r.vert); new Uint16Array(bin, i, r.index.length).set(r.index); return { m: { ...r.head, v: 0, i }, bin }; }
/** One person's mesh with all of that on, with its own small buffer. null when there is nothing to put on, or nobody by that name. lo: the lighter mesh. A Lord's armor fits every Ringer and leaves no room for padded clothes to show: it is worn over them. */
export function dressAs(pack: PeoplePack, who: string, w: Wear, lo = false): { m: PeopleMesh; bin: ArrayBuffer } | null {
  const base = pack.json.meshes[who], m = pack.json.meshes[who + (lo && !w.wear?.startsWith("lord_") ? "_lo" : "")], o = w.wear && OUTFITS[w.wear]?.ringer === who ? OUTFITS[w.wear] : null, trade = w.trade && Object.hasOwn(TRADE_WEAR, w.trade) && who.startsWith("survivor") ? TRADE_WEAR[w.trade as keyof typeof TRADE_WEAR] : null; if (!base?.joints || !m) return null;
  const set = w.wear?.startsWith("lord_") && !w.pad?.only && !who.startsWith("survivor") ? setOf(w.wear) : ""; if (set) return packed(dressMesh(m, pack.bin, { dyes: [], props: () => [], cut: bareUnder(set, who, base.joints), glove: TONES[set].under, more: suit(set, who, base.joints, lo) }, base.joints));
  const J = base.joints, p = w.pad?.coat || w.pad?.boots ? padding(J, who, w.pad) : null; if (!o && !p && !trade) return null;
  const all: Dressing = { dyes: o?.dyes ?? [], soot: o?.soot, cut: p?.cut, props: () => [...(w.pad?.only ? [] : o?.props(J) ?? []).filter((q) => q.keep || !w.pad?.coat || !(q.bone === HEAD || q.bone === NECK || q.bone === CHEST)), ...(p?.props ?? []), ...(trade?.(J, who) ?? [])] };
  return packed(dressMesh(m, pack.bin, all, J));
}
/** A Ringer in a store outfit, or null when there is no such outfit. */
export const dressOne = (pack: PeoplePack, id: string, lo = false) => (OUTFITS[id] ? dressAs(pack, OUTFITS[id].ringer, { wear: id }, lo) : null);
