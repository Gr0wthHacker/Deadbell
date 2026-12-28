/** Clothes that go over a person's own: padded blast clothes for the ten Ringers, and what each trade wears for the people who ride along.
 *  Same machinery as the store outfits (dress.ts): built once into the person's own mesh, no extra draw call. */
import * as THREE from "three";
import type { TradeId } from "../core/people";
import { CHEST, cord, face, FORE_L, FORE_R, HEAD, HIPS, lathe, NECK, noise, type Prop, type V3 } from "./outfits";

/** What to put on over the usual clothes or an outfit. only: the padding alone, with nobody in it, for pictures */
export interface Pad { coat?: boolean; boots?: boolean; only?: boolean }
const TAU = Math.PI * 2, mix = (a: number, b: number, t: number) => a + (b - a) * t, ss = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, add = (a: V3, b: V3, k = 1): V3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], lerp = (a: V3, b: V3, t: number): V3 => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)];
/** through [x, y] pairs, straight between them */
const at = (P: [number, number][], x: number) => { for (let i = 1; i < P.length; i++) if (x <= P[i][0]) return mix(P[i - 1][1], P[i][1], Math.max(0, (x - P[i - 1][0]) / (P[i][0] - P[i - 1][0]))); return P[P.length - 1][1]; };

type Paint = (i: number, j: number) => [number, number?];
/** Rows of points joined into one smooth sheet. paint gives each point a color and a shade. mid: a point the sheet faces away from */
export function grid(R: V3[][], paint: Paint, closed: boolean, mid: V3 | null = null): THREE.BufferGeometry {
  const n = R[0].length, P: number[] = [], C: number[] = [], I: number[] = [], w = closed ? n : n - 1;
  R.forEach((r, i) => r.forEach((p, j) => { const [c, k = 1] = paint(i, j); P.push(...p); C.push((((c >> 16) & 255) / 255) * k, (((c >> 8) & 255) / 255) * k, ((c & 255) / 255) * k); }));
  for (let i = 0; i < R.length - 1; i++) for (let j = 0; j < w; j++) { const a = i * n + j, b = i * n + ((j + 1) % n); I.push(a, b, b + n, a, b + n, a + n); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals();
  const N = g.getAttribute("normal"), m: V3 = mid ?? [0, 0, 0]; if (!mid) for (let i = 0; i < P.length; i++) m[i % 3] += P[i] / (P.length / 3);
  let s = 0; for (let i = 0; i < N.count; i++) s += N.getX(i) * (P[i * 3] - m[0]) + N.getY(i) * (P[i * 3 + 1] - m[1]) + N.getZ(i) * (P[i * 3 + 2] - m[2]);
  if (s < 0) for (let i = 0; i < N.count; i++) N.setXYZ(i, -N.getX(i), -N.getY(i), -N.getZ(i)); return g;
}
const CANVAS = 0x93815c, DARK = 0x6a5b40, RED = 0xc2321f, CREAM = 0xe6d8b4, BRASS = 0xd9a048, STEEL = 0x66705e, HIDE = 0x5a3a26, O: V3 = [0, 0, 0];
const cloth = { rough: 0.92, kind: 2 }, hide = { rough: 0.6, kind: 4 }, brass = { color: BRASS, rough: 0.34, metal: 0.6, kind: 6 };
/** a rivet: a low brass dome that looks along n */
const rivet = (p: V3, n: V3, r: number, bone: number, more: Partial<Prop> = {}): Prop => { const t = face(n, Math.abs(n[1]) > 0.9 ? [0, 0, 1] : [0, 1, 0]); return { geo: new THREE.SphereGeometry(r, 6, 2, 0, TAU, 0, Math.PI / 2).rotateX(Math.PI / 2).scale(1, 1, 0.7), ...brass, bone, at: p, turn: t, ...more }; };
/** a buckle and its strap end, flat on a surface */
const clasp = (p: V3, n: V3, w: number, h: number, more: Partial<Prop>): Prop[] => { const t = face(n); return [{ geo: new THREE.BoxGeometry(w, h, 0.012), color: HIDE, ...hide, bone: CHEST, at: p, turn: t, ...more }, { geo: new THREE.TorusGeometry(h * 0.62, 0.006, 4, 4).rotateZ(Math.PI / 4), ...brass, bone: CHEST, at: add(p, n, 0.01), turn: t, ...more }]; };

/** How wide and how deep each Ringer is over their own clothes, at the waist, belly and chest, and how big their boots are */
interface Fit { w: V3; d: V3; z: number; boot: number; arm: number; /** half width of the flap and how far it hangs */ fw?: number; fl?: number; /** collar and helmet, against Mara's */ cr?: number; m?: number; /** how high the crown of the helmet stands */ top?: number; /** what else of theirs lies under the coat */ off?: (x: number, y: number, z: number, b: number, k: number, j: number[][]) => boolean; /** things of theirs that stay */ keep?: (x: number, y: number, z: number, b: number, k: number, j: number[][]) => boolean }
const FIT: Record<string, Fit> = {
  mara: { w: [0.176, 0.176, 0.196], d: [0.146, 0.142, 0.158], z: 0.0, boot: 1.12, arm: 0.074 },
  wren: { w: [0.152, 0.158, 0.182], d: [0.13, 0.134, 0.146], z: 0.0, boot: 1.0, arm: 0.064 },
  odell: { w: [0.236, 0.236, 0.242], d: [0.196, 0.2, 0.188], z: 0.016, boot: 1.22, arm: 0.09 },
  ash: { w: [0.21, 0.206, 0.212], d: [0.172, 0.166, 0.164], z: 0.008, boot: 1.18, arm: 0.082 },
  juno: { w: [0.176, 0.172, 0.188], d: [0.144, 0.14, 0.15], z: 0, boot: 1.06, arm: 0.07, fw: 0.14, cr: 1.02, m: 1.04, off: (x, _y, z, b, k) => b === HEAD && (k === 7 || (k === 0 && Math.abs(x) > 0.085 && z < 0.1)) },
  bram: { w: [0.322, 0.322, 0.318], d: [0.262, 0.262, 0.236], z: 0.012, boot: 1.42, arm: 0.108, fw: 0.2, fl: 0.31, cr: 1.34, m: 1.12, top: 0.158, off: (x, y, _z, b, k, j) => (k === 2 || k === 3) && y > j[HIPS][1] + 0.08 && (b < 5 || ((b === 5 || b === 8) && (y > j[5][1] - 0.12 || Math.abs(x) < 0.34))), keep: (_x, _y, _z, _b, k) => k === 5 },
  tilda: { w: [0.182, 0.184, 0.176], d: [0.156, 0.156, 0.146], z: 0.006, boot: 0.94, arm: 0.064, fw: 0.14, fl: 0.2, cr: 1, m: 1.04, off: (x, y, z, b, k, j) => (b === HEAD && k === 6 && y > j[HEAD][1] + 0.15) || (b < HEAD && k !== 1 && z > -0.2 && y > j[CHEST][1] && Math.abs(x) < 0.18) },
  hollis: { w: [0.198, 0.198, 0.204], d: [0.164, 0.164, 0.16], z: 0.006, boot: 1.2, arm: 0.076, fw: 0.155, fl: 0.3, cr: 1.08, m: 1.04, off: (x, y, _z, b, k, j) => (k === 3 && b !== HIPS) || (k === 4 && y > j[HIPS][1] + 0.08 && (b < 5 || ((b === 5 || b === 8) && (y > j[5][1] - 0.13 || Math.abs(x) < 0.22)))), keep: (x, _y, _z, _b, k) => k === 5 || ((k === 6 || k === 9) && x > 0.17) },
  vesper: { w: [0.17, 0.17, 0.184], d: [0.142, 0.14, 0.146], z: 0.002, boot: 1.02, arm: 0.068, fw: 0.135, fl: 0.3, cr: 1.02, m: 1.04 },
  cass: { w: [0.198, 0.198, 0.202], d: [0.164, 0.164, 0.158], z: 0.006, boot: 1.2, arm: 0.08, fw: 0.15, cr: 1.02, m: 1.06, top: 0.155 },
};

/** the padded coat: a quilted vest with a stripe, a flap before the legs, pads on the shoulders, a high collar and a riveted helmet */
function coat(j: number[][], who: string): Prop[] {
  const F = FIT[who] ?? FIT.mara, hy = j[HIPS][1], ny = j[NECK][1], sy = j[5][1], cy = j[CHEST][1], h = j[HEAD], out: Prop[] = [], y0 = hy + 0.045, y1 = sy + 0.055;
  const W: [number, number][] = [[y0, F.w[0]], [mix(y0, cy, 0.5), F.w[1]], [cy, F.w[2]], [sy - 0.05, F.w[2] * 0.99], [sy + 0.01, F.w[2] * 0.9], [y1, F.w[2] * 0.68], [ny + 0.02, 0.11]], D: [number, number][] = [[y0, F.d[0]], [mix(y0, cy, 0.5), F.d[1]], [cy, F.d[2]], [sy - 0.05, F.d[2] * 0.98], [sy + 0.01, F.d[2] * 0.9], [y1, F.d[2] * 0.76], [ny + 0.02, 0.105]];
  /** a point on the vest: angle from the front, height, how far out */
  const S = (a: number, y: number, o = 0): V3 => { const s = Math.sin(a), c = Math.cos(a), q = 2 / 2.35; return [Math.sign(s) * Math.abs(s) ** q * (at(W, y) + o), y, Math.sign(c) * Math.abs(c) ** q * (at(D, y) + o) + F.z]; };
  const skin = (_x: number, y: number): [number, number][] => { const b = ss(hy + 0.03, j[1][1] + 0.04, y), t = ss(j[1][1], cy, y); return [[HIPS, (1 - b) * 0.8], [1, (1 - b) * 0.2 + b * (1 - t)], [CHEST, b * t]].filter((q) => q[1] > 0.02) as [number, number][]; }, body = { ...cloth, color: CANVAS, bone: CHEST, at: O, skin };
  const K = 7, N = 30, rows: V3[][] = [], tone: [number, number][] = [], step = (y1 - y0) / K;
  for (let k = 0; k < K; k++) { const c = k === K - 3 ? RED : CANVAS; for (const [t, o, sh] of [[0.0, 0.002, 0.5], [0.16, 0.019, 0.95], [0.5, 0.028, 1.08], [0.84, 0.019, 0.98]] as V3[]) { rows.push(Array.from({ length: N }, (_, i) => { const a = (i / N) * TAU, v = S(a, y0 + (k + t) * step, o + 0.004 * noise(i * 1.3, k * 2.1, t)); return v; })); tone.push([c, sh]); } }
  rows.unshift(rows[0].map((p) => [p[0] * 0.9, p[1] - 0.004, p[2] * 0.9] as V3)); tone.unshift([DARK, 0.4]); rows.push(Array.from({ length: N }, (_, i) => S((i / N) * TAU, y1, 0.01)), Array.from({ length: N }, (_, i) => S((i / N) * TAU, ny + 0.01, 0.012))); tone.push([CANVAS, 0.7], [DARK, 0.7]);
  out.push({ geo: grid(rows, (i, q) => [tone[i][0], tone[i][1] * (q % 5 ? 1 : 0.86)], true), ...body });
  const ry = y0 + (K - 2.5) * step; for (const s of [-1, 1]) out.push({ geo: cord(Array.from({ length: 15 }, (_, i) => S((i / 15) * TAU, ry + s * step * 0.5, 0.012)), 0.0055, 30, 4, true), ...body, color: CREAM });
  // closed in front with three clasps, brass all along the stripe
  for (const y of [y0 + step * 0.55, y0 + step * 2.05, y0 + step * 3.5]) out.push(...clasp(S(0, y, 0.032), [0, 0, 1], 0.11, 0.03, { skin }));
  for (let i = 0; i < 12; i++) { const a = ((i + 0.5) / 12) * TAU; if (Math.cos(a) < -0.6 && who !== "wren") continue; out.push(rivet(S(a, ry, 0.026), [Math.sin(a) / F.w[2], 0, Math.cos(a) / F.d[2]], 0.0115, CHEST, { skin })); }
  // the flap
  const fw = F.fw ?? (who === "odell" ? 0.17 : who === "wren" ? 0.128 : 0.145), hang = F.fl ?? 0.27, fl: V3[][] = [], ft: [number, number][] = [];
  for (let k = 0; k < 4; k++) for (const [t, o, sh] of [[0.02, 0.004, 0.55], [0.3, 0.02, 1], [0.72, 0.02, 1.04]] as V3[]) { const u = (k + t) / 4, y = y0 + 0.02 - u * hang, z = F.d[0] + F.z + 0.012 + u * 0.075; fl.push([-1, -0.86, -0.4, 0, 0.4, 0.86, 1].map((x) => [x * fw * (1 + u * 0.16), y, z + o * (Math.abs(x) === 1 ? -0.4 : 1) - x * x * (0.034 + fw * 0.16)] as V3)); ft.push([k === 3 ? RED : CANVAS, sh]); }
  fl.push(fl[fl.length - 1].map((p) => [p[0], p[1] - 0.012, p[2] - 0.016] as V3)); ft.push([DARK, 0.7]);
  out.push({ geo: grid(fl, (i, q) => [ft[i][0], ft[i][1] * (q % 6 ? 1 : 0.6)], false, [0, y0 - 0.1, -0.4]), ...cloth, color: CANVAS, bone: HIPS, at: O, both: true, skin: (x, y) => { const k = 0.6 * ss(y0 - 0.03, y0 - 0.25, y), l = ss(-0.1, 0.1, x); return [[HIPS, 1 - k], [11, k * l], [14, k * (1 - l)]]; } });
  for (const s of [-1, 1]) out.push(rivet([s * fw * 0.72, y0 - 0.008, F.d[0] + F.z + 0.03 - 0.52 * (0.034 + fw * 0.16)], [s * 0.5, 0, 1], 0.013, HIPS));
  // shoulder pads
  for (const s of [-1, 1]) { const b = s > 0 ? 5 : 8, a = j[b] as V3, e = j[b + 1] as V3, d = new THREE.Vector3(e[0] - a[0], e[1] - a[1], e[2] - a[2]).normalize(), x = new THREE.Vector3(0, 0, 1), o = x.clone().cross(d).multiplyScalar(s).normalize(), k = F.arm / 0.074, Q: V3[][] = [], T: [number, number][] = [];
    if (o.x * s < 0) o.negate();
    for (const [r, t, sh, c] of [[0.02, -0.088, 1.05, CANVAS], [0.06, -0.078, 1.05, CANVAS], [0.092, -0.045, 1.04, CANVAS], [0.103, -0.01, 1, CANVAS], [0.094, 0.014, 0.55, CANVAS], [0.107, 0.034, 1.02, CANVAS], [0.107, 0.062, 1, CANVAS], [0.097, 0.082, 0.55, CANVAS], [0.108, 0.098, 1.05, CANVAS], [0.105, 0.124, 0.98, CANVAS], [0.09, 0.136, 0.5, DARK]] as [number, number, number, number][]) { Q.push(Array.from({ length: 14 }, (_, i) => { const q = (i / 14) * TAU, R = r * k; return [a[0] + d.x * t * k + o.x * Math.cos(q) * R + x.x * Math.sin(q) * R, a[1] + d.y * t * k + o.y * Math.cos(q) * R, a[2] + d.z * t * k + o.z * Math.cos(q) * R + Math.sin(q) * R * 0.96] as V3; })); T.push([c, sh]); }
    out.push({ geo: grid(Q, (i) => T[i], true), ...cloth, color: CANVAS, bone: b, at: O, skin: (px, py) => { const q = 0.45 * ss(a[1] - 0.02, a[1] + 0.09, py) * ss(a[0] * s + 0.1, a[0] * s - 0.04, px * s); return [[b, 1 - q], [CHEST, q]]; } });
    for (const q of [-0.9, 0, 0.9]) { const n: V3 = [o.x * Math.cos(q), o.y * Math.cos(q), Math.sin(q)]; out.push(rivet([a[0] + d.x * 0.111 * k + n[0] * 0.108 * k, a[1] + d.y * 0.111 * k + n[1] * 0.108 * k, a[2] + n[2] * 0.104 * k], n, 0.0105, b)); } }
  // collar and neck guard: high behind and at the sides, low before the chin
  const H = (a: number) => mix(0.125, 0.05, Math.exp(-((Math.min(a, TAU - a) / 0.8) ** 2))), C: V3[][] = [], ct: [number, number][] = [], cr = F.cr ?? (who === "odell" ? 1.12 : who === "wren" ? 1.1 : 1);
  for (const [u, r, sh, c] of [[-0.25, 0.128, 0.6, DARK], [0.0, 0.147, 0.95, CANVAS], [0.24, 0.157, 1.05, CANVAS], [0.42, 0.15, 0.6, CANVAS], [0.62, 0.166, 1.04, CANVAS], [0.86, 0.17, 1.06, CANVAS], [1, 0.158, 1.0, HIDE], [0.97, 0.14, 0.8, HIDE], [0.5, 0.124, 0.45, DARK], [0, 0.116, 0.3, DARK], [-0.06, 0.05, 0.25, DARK]] as [number, number, number, number][]) { C.push(Array.from({ length: 24 }, (_, i) => { const a = (i / 24) * TAU; return [Math.sin(a) * r * cr, ny - 0.012 + u * H(a) - (u < 0.2 ? 0.02 * (0.5 + 0.5 * Math.cos(a)) : 0), Math.cos(a) * r * 0.97 * cr + 0.012] as V3; })); ct.push([c, sh]); }
  out.push({ geo: grid(C, (i) => ct[i], true), ...cloth, color: CANVAS, bone: CHEST, at: O, skin: (_x, y) => { const k = 0.5 * ss(ny, ny + 0.12, y); return [[CHEST, 1 - k], [NECK, k]]; } });
  for (let i = 0; i < 9; i++) { const a = 0.75 + (i / 8) * (TAU - 1.5); out.push(rivet([Math.sin(a) * 0.171 * cr, ny - 0.012 + 0.74 * H(a), Math.cos(a) * 0.166 * cr + 0.012], [Math.sin(a), 0, Math.cos(a)], 0.009, NECK, { skin: () => [[CHEST, 0.6], [NECK, 0.4]] })); }
  // helmet: a dome with a rolled rim, a stripe over the top, flaps over the ears
  const m = F.m ?? (who === "wren" ? 1.1 : who === "odell" ? 1.0 : 1.02), hx = 0.14 * m, hz = 0.158 * m, hb: V3 = [0, h[1] + 0.178, 0.018 - (who === "wren" ? 0.006 : 0)], top = F.top ?? (who === "wren" ? 0.158 : 0.148), rim = (a: number) => 0.026 * Math.cos(a) - 0.012, D3 = (a: number, t: number, o = 0): V3 => { const r = Math.max(0, Math.cos(t * 1.5708)) ** 0.82, y = Math.sin(t * 1.5708); return [Math.sin(a) * (hx + o) * r, hb[1] + rim(a) * (1 - t) + y * (top + o), hb[2] + Math.cos(a) * (hz + o) * r]; };
  const A = Array.from({ length: 22 }, (_, i) => (i / 22) * TAU), steel = { color: STEEL, rough: 0.42, metal: 0.35, kind: 6, bone: HEAD, at: O };
  out.push({ geo: grid([0, 0.14, 0.3, 0.46, 0.62, 0.78, 0.9, 0.985].map((t) => A.map((a) => D3(a, t))), (i) => [STEEL, 0.86 + i * 0.03], true), ...steel });
  out.push({ geo: grid([[0.0, -0.006], [-0.02, 0.012], [0.02, 0.02], [0.09, 0.014], [0.1, -0.002]].map(([t, o]) => A.map((a) => { const p = D3(a, Math.max(0, t), o); return [p[0], p[1] + Math.min(0, t) * 0.8, p[2]] as V3; })), (i) => [BRASS, [0.5, 0.8, 1.05, 1, 0.6][i]], true), ...brass, bone: HEAD, at: O });
  { const L: V3[][] = [], hw = 0.021; for (let i = 0; i <= 14; i++) { const u = 0.1 + (i / 14) * 1.8, t = u < 1 ? u : 2 - u, p = D3(u < 1 ? 0 : Math.PI, Math.min(0.995, t), 0.005); L.push([-1, -0.8, 0.8, 1].map((x) => [x * hw, p[1] - (Math.abs(x) === 1 ? 0.006 : 0), p[2]] as V3)); } out.push({ geo: grid(L, () => [RED], false, hb), ...steel, color: RED, metal: 0.1, rough: 0.5, kind: 0 }); for (const s of [-1, 1]) for (let i = 0; i < 5; i++) { const u = 0.3 + i * 0.35, t = u < 1 ? u : 2 - u, p = D3(u < 1 ? 0 : Math.PI, t, 0.0); out.push(rivet([s * 0.034, p[1] - 0.003, p[2]], [s * 0.3, p[1] - hb[1], p[2] - hb[2]], 0.0072, HEAD)); } }
  for (let i = 0; i < 12; i++) { const a = ((i + 0.5) / 12) * TAU, p = D3(a, 0.05, 0.018); out.push(rivet(p, [Math.sin(a), 0.1, Math.cos(a)], 0.0085, HEAD)); }
  for (const s of [-1, 1]) { const G: V3[][] = [], gt: [number, number][] = [], L = who === "wren" ? 0.135 : 0.15; for (const [t, o, sh] of [[0, 0.004, 0.6], [0.14, 0.019, 1], [0.34, 0.021, 1.02], [0.46, 0.008, 0.6], [0.6, 0.02, 1.02], [0.82, 0.018, 1.02], [0.95, 0.009, 0.9], [1, -0.002, 0.6]] as V3[]) { const half = 0.56 * (1 - 0.45 * t * t), y = hb[1] + 0.006 - t * L; G.push([-1, -0.84, -0.3, 0.3, 0.84, 1].map((x) => { const a = Math.PI / 2 + 0.12 + x * half, e = Math.abs(x) === 1 ? -0.006 : o; return [s * Math.sin(a) * (hx * (1 - 0.13 * t) + e), y, hb[2] + Math.cos(a) * (hz * (1 - 0.12 * t) + e)] as V3; })); gt.push([CANVAS, sh]); }
    out.push({ geo: grid(G, (i, q) => [gt[i][0], gt[i][1] * (q % 5 ? 1 : 0.6)], false, hb), ...cloth, color: CANVAS, bone: HEAD, at: O, both: true }, rivet([s * (hx * 0.94 + 0.02), hb[1] - L * 0.72, hb[2] - 0.02], [s, 0, 0], 0.0125, HEAD)); }
  return out;
}
/** heavy padded boots over the usual ones */
function boots(j: number[][], who: string): Prop[] {
  const k = (FIT[who] ?? FIT.mara).boot, out: Prop[] = []; for (const s of [-1, 1]) { const b = s > 0 ? 12 : 15, K = j[b] as V3, f = j[b + 1] as V3, top = Math.min(K[1] - 0.05, 0.365 * k ** 0.5), R: V3[][] = [], T: [number, number][] = [], n = 4, lo = 0.105 * k;
    const c = (y: number): V3 => lerp(f, K, (y - f[1]) / (K[1] - f[1])), ring = (y: number, r: number): V3[] => { const m = c(y); return Array.from({ length: 14 }, (_, i) => { const a = (i / 14) * TAU; return [m[0] + Math.sin(a) * r, y, m[2] + Math.cos(a) * r * 1.06 + 0.004] as V3; }); };
    for (let i = 0; i < n; i++) for (const [t, o, sh] of [[0, 0, 0.5], [0.22, 0.013, 1], [0.76, 0.014, 1.05]] as V3[]) { const u = (i + t) / n; R.push(ring(mix(lo, top, u), (mix(0.066, 0.078, u) + o) * k)); T.push([i === n - 1 ? RED : CANVAS, sh]); }
    R.push(ring(top + 0.004, 0.082 * k), ring(top - 0.004, 0.066 * k), ring(top - 0.05, 0.06 * k)); T.push([CREAM, 0.95], [DARK, 0.6], [DARK, 0.25]); const leg = (_x: number, y: number): [number, number][] => { const q = ss(0.17 * k, 0.08 * k, y); return [[b, 1 - q], [b + 1, q]]; };
    out.push({ geo: grid(R, (i) => T[i], true), ...cloth, color: CANVAS, bone: b, at: O, skin: leg });
    // the foot: rings from heel to toe, flat below
    const foot = (o: number, z0: number, z1: number, rows: number, lift = 0): V3[][] => Array.from({ length: rows }, (_, i) => { const u = mix(z0, z1, i / (rows - 1)), z = mix(-0.082, 0.182, u) * k, e = Math.sqrt(Math.max(0.02, 1 - Math.abs(2 * u - 1) ** 3.2)), w = (at([[0, 0.052], [0.3, 0.052], [0.7, 0.066], [1, 0.06]], u) + o) * e * k, h = (at([[0, 0.1], [0.32, 0.125], [0.55, 0.108], [0.8, 0.082], [1, 0.07]], u) + o) * mix(0.55, 1, e) * k; return Array.from({ length: 13 }, (_, q) => { const a = (q / 12) * Math.PI; return [f[0] + s * 0.004 - Math.cos(a) * w * (1 + 0.12 * Math.sin(a)), Math.max(0.014, lift + Math.sin(a) ** 0.75 * h), f[2] + z] as V3; }); }), mid: V3 = [f[0], 0.02, f[2] + 0.04 * k];
    out.push({ geo: grid(foot(0, 0, 1, 12), (i) => [CANVAS, i % 3 === 2 ? 0.66 : 1.02], false, mid), ...cloth, color: CANVAS, bone: b + 1, at: O }, { geo: grid(foot(0.006, 0.74, 1, 5), (i) => [HIDE, i ? 1.2 : 0.7], false, mid), ...hide, color: HIDE, bone: b + 1, at: O });
    const sole = Array.from({ length: 20 }, (_, i) => { const a = (i / 20) * TAU, z = -Math.cos(a), u = (z + 1) / 2; return [f[0] + s * 0.004 + Math.sin(a) * at([[0, 0.05], [0.4, 0.054], [0.75, 0.074], [1, 0.06]], u) * k * 1.06, 0, f[2] + mix(-0.092, 0.196, u) * k] as V3; }); out.push({ geo: grid([[0.0, 0.96], [0.006, 1], [0.028, 1], [0.034, 0.95], [0.034, 0.5]].map(([y, q]) => sole.map((p) => [mix(mid[0], p[0], q), y, mix(mid[2], p[2], q)] as V3)), () => [0x2c241e], true), rough: 0.8, kind: 4, color: 0x2c241e, bone: b + 1, at: O });
    // a strap over the instep, brass on the toe and the cuff
    { const L = foot(0.012, 0.44, 0.54, 2); out.push({ geo: grid([foot(0.002, 0.43, 0.43, 2)[0], L[0], L[1], foot(0.002, 0.55, 0.55, 2)[0]], () => [HIDE, 1.1], false, mid), ...hide, color: HIDE, bone: b + 1, at: O }); const p = foot(0.014, 0.49, 0.49, 2)[0]; for (const q of [3, 9]) out.push(rivet(p[q], [q < 6 ? -1 : 1, 0.9, 0], 0.011, b + 1)); const t = foot(0.007, 0.8, 0.8, 2)[0]; for (const q of [3, 6, 9]) out.push(rivet(t[q], [(q - 6) * 0.4, 1, 0.25], 0.0085, b + 1)); }
    for (let i = 0; i < 6; i++) { const a = (i / 6) * TAU, y = mix(lo, top, (n - 0.5) / n), q = c(y), r = 0.09 * k; out.push(rivet([q[0] + Math.sin(a) * r, y, q[2] + Math.cos(a) * r * 1.06 + 0.004], [Math.sin(a), 0, Math.cos(a)], 0.0105, b)); } }
  return out;
}
/** The props, and which of the person's own points are left out because padding covers them. */
export function padding(j: number[][], who: string, p: Pad): { props: Prop[]; cut: (x: number, y: number, z: number, bone: number, kind: number) => boolean } {
  const F = FIT[who] ?? FIT.mara, hy = j[HIPS][1], ny = j[NECK][1], sy = j[5][1], h = j[HEAD][1], bt = Math.min(0.33 * F.boot ** 0.5, j[12][1] - 0.06);
  return { props: [...(p.coat ? coat(j, who) : []), ...(p.boots ? boots(j, who) : [])], cut: (x, y, z, b, k) => {
    if (p.only) return true;
    if (p.boots && b > 11 && b !== 14 && y < bt && (k !== 2 || y < 0.26)) return true;
    if (!p.coat) return false;
    if (F.keep?.(x, y, z, b, k, j)) return false; if (F.off?.(x, y, z, b, k, j)) return true;
    if (b === HEAD || (b === NECK && y > h + 0.05)) return k !== 1 && y > h + (k === 5 || k === 0 ? (who === "ash" ? 0.16 : 0.205) : who === "wren" ? 0.23 : 0.175);
    if (k === 1 || b > 11 || b === 11 || b === 7 || b === 10 || b === 6 || b === 9) return false;
    if (k === 3 && who === "mara") return true; // her scarf, tails and all
    if (who === "wren" && k === 0 && y < ny && z > -0.12) return true; // stitches of the patch
    if (who === "wren" && k === 2 && y < ny + 0.1 && y > hy + 0.1) return b < 5 || y > sy - 0.16 || Math.abs(x) < 0.2; // the cape
    if (b < 5 && y > sy - 0.02 && y < ny + (who === "wren" ? 0.07 : 0.12) && Math.abs(z) < 0.19 && !(who === "odell" && k === 5)) return true;
    if ((b === 5 || b === 8 || b === CHEST) && y > sy + 0.045) return true;
    return b < 4 && y > hy + 0.075 && y < sy && Math.abs(x) < F.w[1] + 0.02 && z > -F.d[2] - 0.005 && (x / (F.w[1] + 0.02)) ** 2 + ((z - F.z) / (F.d[1] + 0.045)) ** 2 < 1.1;
  } };
}

// ------------------------------------------------------------------ people who ride along
/** Where things lie on the two people the player saves: half width and half depth of what they wear at the chest and the belly */
const BODY: Record<string, { w: number; d: number; hw: number; hd: number }> = { survivor_a: { w: 0.186, d: 0.138, hw: 0.186, hd: 0.14 }, survivor_b: { w: 0.2, d: 0.15, hw: 0.18, hd: 0.155 },
  survivor_c: { w: 0.214, d: 0.192, hw: 0.23, hd: 0.21 }, survivor_d: { w: 0.186, d: 0.148, hw: 0.186, hd: 0.152 }, survivor_e: { w: 0.176, d: 0.158, hw: 0.17, hd: 0.15 }, survivor_f: { w: 0.19, d: 0.166, hw: 0.196, hd: 0.172 } };
/** a flat strap that follows points on the body. n gives the way each point faces */
const strap = (P: V3[], N: V3[], w: number, color: number, o: Partial<Prop> = {}): Prop => { const R = P.map((p, i) => { const a = new THREE.Vector3(...P[Math.max(0, i - 1)]), b = new THREE.Vector3(...P[Math.min(P.length - 1, i + 1)]), n = new THREE.Vector3(...N[i]).normalize(), x = b.sub(a).cross(n).normalize(); return ([[-1, -0.003], [-0.9, 0.006], [0.9, 0.006], [1, -0.003]] as const).map(([q, l]) => [p[0] + x.x * q * w + n.x * l, p[1] + x.y * q * w + n.y * l, p[2] + x.z * q * w + n.z * l] as V3); }); return { geo: grid(R, (_i, q) => [color, q === 0 || q === 3 ? 0.6 : 1], false, [0, P[0][1] - 0.2, 0]), color, ...hide, bone: CHEST, at: O, both: true, ...o }; };
/** a loop from one shoulder to the other hip, in front and behind */
function sling(j: number[][], who: string, s: number, w: number, color: number, o: Partial<Prop> = {}): { p: Prop; P: V3[]; N: V3[] } {
  const B = BODY[who] ?? BODY.survivor_a, sy = j[5][1], hy = j[HIPS][1], P: V3[] = [], N: V3[] = [], cape = who === "survivor_b"; for (let i = 0; i <= 22; i++) { const a = (i / 22) * TAU, t = 0.5 + 0.5 * Math.cos(a), y = mix(hy + (cape ? 0.1 : 0.06), sy + 0.075, t ** 0.85), k = ss(sy - 0.02, sy + 0.09, y), u = ss(hy, sy - 0.12, y), W = mix(mix(B.hw, B.w, u), 0.12, k), D = mix(mix(B.hd, B.d, u), 0.075, k), x = s * mix(-W * 0.93, 0.105, t), z = Math.sign(Math.sin(a) || 1) * Math.sqrt(Math.max(0, 1 - (x / (W + 0.001)) ** 2)) * D * (Math.abs(Math.sin(a)) < 0.02 ? 0 : 1); const g = 0.012; P.push([x + (x / W) * g, y + k * g, z + (z / D) * g]); N.push([x / (W * W), k > 0.6 ? 14 : 0.4, z / (D * D)]); }
  return { p: strap(P, N, w, color, o), P, N };
}
const cross = (p: V3, n: V3, r: number, bone: number, o: Partial<Prop> = {}): Prop[] => [[0.34, 1], [1, 0.34]].map(([x, y]) => ({ geo: new THREE.BoxGeometry(r * 2 * x, r * 2 * y, 0.008), color: RED, rough: 0.8, kind: 2, bone, at: p, turn: face(n), ...o }));
const box = (w: number, h: number, d: number, color: number, p: V3, o: Partial<Prop> = {}): Prop => ({ geo: new THREE.BoxGeometry(w, h, d), color, bone: CHEST, at: p, rough: 0.75, kind: 4, ...o });
/** a band round a limb, from the bone's own joint to the next */
const band = (j: number[][], b: number, t: number, r: number, l: number, color: number): { p: Prop; c: V3 } => { const a = new THREE.Vector3(...(j[b] as V3)), e = new THREE.Vector3(...(j[b + 1] as V3)), c = a.clone().lerp(e, t), q = new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), e.sub(a).normalize())); return { p: { geo: lathe([[r * 0.9, -l], [r, -l], [r * 1.03, 0], [r, l], [r * 0.9, l]], 12), color, bone: b, at: [c.x, c.y, c.z], turn: [q.x, q.y, q.z], rough: 0.9, kind: 2 }, c: [c.x, c.y, c.z] }; };
/** a scarf wound round the neck with one tail in front */
const scarf = (j: number[][], color: number, who: string): Prop[] => { const n = j[NECK], q = who === "survivor_b" ? 0.02 : 0, T = (y: number, r: number, k: number): Prop => ({ geo: grid(Array.from({ length: 7 }, (_, i) => Array.from({ length: 20 }, (_, a) => { const A = (a / 20) * TAU, t = (i / 6) * TAU, R = r + 0.028 * Math.cos(t) * (1 + 0.14 * Math.sin(A * 6 + k)); return [Math.sin(A) * R, n[1] + y + 0.03 * Math.sin(t) - 0.02 * Math.cos(A), Math.cos(A) * R + 0.01] as V3; })), (_i, a) => [color, a % 5 ? 1 : 0.8], true, [0, n[1] + y, 0.01]), color, bone: NECK, at: O, rough: 1, kind: 3, both: true }); const tail: V3[] = [[0.05, n[1] + 0.02, 0.12], [0.075, n[1] - 0.06, 0.158 + q], [0.085, n[1] - 0.17, 0.168 + q], [0.08, n[1] - 0.29, 0.17 + q]]; return [T(0.0, 0.112 + q, 1), T(0.045, 0.098 + q, 3), strap(tail, tail.map(() => [0.15, 0.1, 1] as V3), 0.042, color, { rough: 1, kind: 3 })]; };
const bell = (r: number, p: V3, bone: number): Prop[] => [{ geo: lathe([[0.02 * r, 1.22 * r], [0.17 * r, 1.2 * r], [0.2 * r, 1.04 * r], [0.46 * r, 0.94 * r], [0.61 * r, 0.6 * r], [0.7 * r, 0.24 * r], [0.97 * r, 0], [0.86 * r, -0.02 * r], [0.58 * r, 0.24 * r], [0.4 * r, 0.8 * r]], 14), ...brass, bone, at: p, both: true }, { geo: new THREE.SphereGeometry(r * 0.2, 7, 5), color: 0x4a3a2a, rough: 0.5, metal: 0.6, kind: 6, bone, at: p }];

/** What each trade adds. Works on both of them. */
export const TRADE_WEAR: Record<TradeId, (j: number[][], who: string) => Prop[]> = {
  // two bands on the arms with a red cross, and a white bag with one more
  medic(j, who) {
    const b = who === "survivor_b", out: Prop[] = [], L = sling(j, who, 1, 0.017, HIDE); out.push(L.p); const at: V3 = [-(b ? 0.225 : 0.232), j[HIPS][1] - 0.02, 0.06], n: V3 = [-1, 0, 0.45];
    out.push(box(0.2, 0.165, 0.085, 0xf0e8d4, at, { bone: HIPS, turn: face(n), kind: 2, rough: 0.9 }), box(0.21, 0.075, 0.1, 0xd8ccb0, add(at, [0, 0.055, 0]), { bone: HIPS, turn: face(n), kind: 2 }), ...cross(add(at, [-0.046, -0.028, 0.021]), n, 0.036, HIPS));
    for (const e of b ? [FORE_L, FORE_R] : [5, 8]) { const q = band(j, e, b ? 0.3 : 0.52, b ? 0.066 : 0.082, 0.045, 0xf6f0e2), s = e < 8 ? 1 : -1, m: V3 = [s * 0.86, 0.5, 0], z: V3 = [0, 0, 1]; out.push(q.p, ...cross(add(q.c, m, b ? 0.067 : 0.083), m, 0.03, e), ...cross(add(q.c, z, b ? 0.066 : 0.082), z, 0.028, e)); }
    return out;
  },
  // a long scarf, and a brass spyglass slung across the front
  lookout(j, who) {
    const out = scarf(j, 0x2f8f94, who), B = BODY[who], y = j[HIPS][1] + 0.12, z = (who === "survivor_b" ? B.d + 0.012 : B.d) + 0.045, a: V3 = [-0.17, y - 0.035, z - 0.025], d: V3 = [0.3, 0.15, 0.02], L = Math.hypot(...d), q = new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...d).normalize())), t = { bone: CHEST, at: a, turn: [q.x, q.y, q.z] as V3 };
    out.push(sling(j, who, 1, 0.013, HIDE).p, { geo: lathe([[0, 0], [0.044, 0], [0.047, 0.012], [0.047, 0.03], [0.04, 0.036]], 14), ...brass, ...t }, { geo: lathe([[0.04, 0.03], [0.04, L * 0.44], [0.036, L * 0.45]], 14), color: 0x7a2f24, ...hide, ...t }, { geo: lathe([[0.04, L * 0.43], [0.043, L * 0.44], [0.043, L * 0.48], [0.032, L * 0.49], [0.032, L * 0.72], [0.035, L * 0.73], [0.035, L * 0.77], [0.025, L * 0.78], [0.025, L * 0.97], [0.034, L * 0.98], [0.034, L * 1.04], [0, L * 1.04]], 14), ...brass, ...t }); return out;
  },
  // a wooden frame on the back with a crate, a sack and a coil of rope
  hauler(j, who) {
    const c = j[CHEST][1], sy = j[5][1], z = who === "survivor_a" ? -0.36 : -0.23, W = 0x9a6c3c, out: Prop[] = [], wood = { rough: 0.8, kind: 0 }, rod = (p: V3[], r = 0.014) => out.push({ geo: cord(p, r, 4, 6), color: W, bone: CHEST, at: O, ...wood });
    for (const s of [-1, 1]) rod([[s * 0.17, c - 0.34, z - 0.01], [s * 0.175, c, z], [s * 0.165, sy + 0.4, z - 0.01]], 0.016); for (const y of [c - 0.3, c + 0.03, sy + 0.36]) rod([[-0.19, y, z - 0.016], [0, y, z - 0.02], [0.19, y, z - 0.016]], 0.012); rod([[-0.17, c - 0.3, z], [0, c - 0.3, z - 0.1], [0.17, c - 0.3, z]], 0.012);
    out.push(box(0.36, 0.2, 0.2, 0xb08048, [0, sy + 0.17, z - 0.09], { ...wood }), ...[-1, 1].map((s) => box(0.035, 0.215, 0.215, 0x7a5430, [s * 0.13, sy + 0.17, z - 0.09], { ...wood }))); { const R: V3[][] = [], m: V3 = [0, c - 0.06, z - 0.1]; for (let i = 0; i <= 8; i++) { const v = (i / 8) * Math.PI, r = Math.sin(v) ** 0.7; R.push(Array.from({ length: 14 }, (_, a) => { const A = (a / 14) * TAU, k = 1 + 0.06 * Math.sin(A * 5 + i); return [m[0] + Math.sin(A) * 0.155 * r * k, m[1] - Math.cos(v) * 0.15, m[2] + Math.cos(A) * 0.095 * r * k] as V3; })); } out.push({ geo: grid(R, (i, a) => [0x8d8a62, 0.86 + 0.16 * noise(i, a, 1)], true), color: 0x8d8a62, bone: CHEST, at: O, ...cloth }); }
    for (const x of [-0.07, 0.07]) out.push(strap([[x, sy + 0.285, z + 0.02], [x, sy + 0.285, z - 0.19], [x, sy + 0.17, z - 0.206], [x, c, z - 0.203], [x, c - 0.2, z - 0.12]], [[0, 1, 0], [0, 1, -1], [0, 0, -1], [0, 0, -1], [0, -0.6, -1]], 0.013, HIDE));
    for (const r of [0.062, 0.05]) out.push({ geo: new THREE.TorusGeometry(r, 0.0135, 5, 16), color: 0xd8bc80, rough: 1, kind: 3, bone: CHEST, at: [0.2, sy + 0.13, z - 0.09 + (r - 0.056)], turn: [0, Math.PI / 2, 0] });
    if (who !== "survivor_a") for (const s of [-1, 1]) out.push(strap([[s * 0.13, c - 0.1, z], [s * 0.15, sy + 0.03, -0.1], [s * 0.125, sy + 0.09, 0.0], [s * 0.13, sy - 0.0, 0.15], [s * 0.15, c - 0.03, 0.178]], [[0, 0, -1], [0, 1, -1], [0, 1, 0], [0, 0.6, 1], [0, 0, 1]], 0.02, HIDE)); return out;
  },
  // a bell on a long pole over the shoulder, a red sash with brass buttons
  bellhop(j, who) {
    const c = j[CHEST][1], sy = j[5][1], S = sling(j, who, -1, 0.034, 0xb8322a, { kind: 2, rough: 0.8 }), out: Prop[] = [S.p]; for (const i of [3, 5, 7]) out.push(rivet(add(S.P[i], S.N[i], 0.004 / Math.hypot(...S.N[i])), S.N[i], 0.014, CHEST));
    const z = who === "survivor_a" ? -0.34 : -0.24, p: V3[] = [[-0.1, c - 0.32, z], [0.06, sy + 0.05, z - 0.01], [0.2, sy + 0.55, z + 0.01], [0.27, sy + 0.74, z + 0.09], [0.34, sy + 0.78, z + 0.2]]; out.push({ geo: cord(p, 0.0155, 12, 6), color: 0x8a5a30, rough: 0.7, kind: 0, bone: CHEST, at: O }, { geo: cord([[0.34, sy + 0.79, z + 0.2], [0.345, sy + 0.74, z + 0.205], [0.34, sy + 0.7, z + 0.2]], 0.006, 3, 4), ...brass, bone: CHEST, at: O }, ...bell(0.115, [0.34, sy + 0.565, z + 0.2], CHEST), { geo: lathe([[0, 0.82], [0.02, 0.8], [0.02, 0.76], [0, 0.75]].map(([r, y]) => [r, y - 0.78] as [number, number]), 8), ...brass, bone: CHEST, at: [0.34, sy + 0.78, z + 0.2] });
    out.push(strap([[-0.12, c - 0.24, z + 0.03], [-0.1, c - 0.24, z - 0.03], [-0.06, c - 0.23, z - 0.02], [-0.04, c - 0.24, z + 0.03]], [[-1, 0, 0], [-0.4, 0, -1], [0.4, 0, -1], [1, 0, 0]], 0.02, HIDE)); return out;
  },
  // cartridges across the chest, a red kerchief
  gunner(j, who) {
    const S = sling(j, who, 1, 0.036, 0x5e381e), out: Prop[] = [S.p], T = new THREE.CatmullRomCurve3(S.P.slice(1, 10).map((p) => new THREE.Vector3(...p))), M = new THREE.CatmullRomCurve3(S.N.slice(1, 10).map((p) => new THREE.Vector3(...p).normalize()));
    for (let i = 0; i < 12; i++) { const u = 0.06 + (i / 11) * 0.9, p = T.getPoint(u), n = M.getPoint(u).normalize(), d = T.getTangent(u), x = d.clone().cross(n).normalize(), q = new THREE.Euler().setFromRotationMatrix(new THREE.Matrix4().makeBasis(d, x, d.clone().cross(x))), a: V3 = [p.x + n.x * 0.016 - x.x * 0.034, p.y + n.y * 0.016 - x.y * 0.034, p.z + n.z * 0.016 - x.z * 0.034]; out.push({ geo: lathe([[0, 0], [0.0125, 0], [0.0125, 0.046], [0.0095, 0.054], [0.0085, 0.068], [0, 0.078]], 7), ...brass, bone: CHEST, at: a, turn: [q.x, q.y, q.z] }); }
    const n = j[NECK], k = who === "survivor_b" ? 0.024 : 0, R: V3[][] = [[0.06, 0.088], [0.045, 0.108], [0.0, 0.122], [-0.03, 0.13]].map(([y, r], i) => Array.from({ length: 18 }, (_, a) => { const A = (a / 18) * TAU, f = Math.exp(-((Math.min(A, TAU - A) / 0.7) ** 2)); return [Math.sin(A) * (r + k), n[1] + y - f * i * 0.034, Math.cos(A) * (r + k) + 0.012 + f * i * 0.012] as V3; })); out.push({ geo: grid(R, (i, a) => [0xb8322a, [0.6, 1.1, 1, 0.85][i] * (a % 3 ? 1 : 0.88)], true), color: 0xb8322a, ...cloth, bone: NECK, at: O, both: true, skin: () => [[NECK, 0.5], [CHEST, 0.5]] }); return out;
  },
};
