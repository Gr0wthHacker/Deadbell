/** Builds everything in a zone that does not move, merged into 10 m squares so only what is on screen gets drawn. */
import * as THREE from "three";
import { LOW, VOID, WALL, type Building, type Zone } from "../core/gen/zone";
import { kitMaterial, type Pack } from "./pack";
import { paintGround, type Canvasish } from "./ground";

const Q = Math.PI / 2, CH = 10;
const SKIN = ["brick", "plaster", "siding", "metal", "shop", "concrete"];
const TINTS = [0x3d7d8c, 0xb5482f, 0xc89a3a, 0x5d6f7c, 0x7a8a4e, 0x9a5b34, 0x476a9a, 0xb8b0a0];
const hash = (x: number, y: number, s = 0) => { let h = (Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(s | 0, 2147483647)) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

/** Collects transformed copies of kit models and turns them into one mesh. */
export class Merge {
  pos: number[][] = []; private parts: { g: THREE.BufferGeometry; m: THREE.Matrix4; tint: number | null; cast: boolean }[] = []; nv = 0; ni = 0; /** how many of the first indices belong to things worth a shadow */ castN = 0;
  add(g: THREE.BufferGeometry, m: THREE.Matrix4, tint: number | null = null, cast = true) { this.parts.push({ g, m: m.clone(), tint, cast }); this.nv += g.attributes.position.count; this.ni += g.index!.count; }
  build(): THREE.BufferGeometry | null {
    if (!this.parts.length) return null;
    const P = new Float32Array(this.nv * 3), N = new Int8Array(this.nv * 4), C = new Uint8Array(this.nv * 4), M = new Uint8Array(this.nv * 4), I = new Uint32Array(this.ni);
    this.parts.sort((a, b) => Number(b.cast) - Number(a.cast)); this.castN = this.parts.reduce((k, p) => k + (p.cast ? p.g.index!.count : 0), 0);
    let v = 0, q = 0; const nm = new THREE.Matrix3(), c = new THREE.Color();
    for (const { g, m, tint } of this.parts) {
      const e = m.elements, p = g.attributes.position.array as Float32Array, n = g.attributes.normal.array as Int8Array, col = g.attributes.color.array as Uint8Array, mt = g.attributes.mat.array as Uint8Array, ix = g.index!.array, cnt = g.attributes.position.count;
      nm.getNormalMatrix(m); const k = nm.elements; if (tint !== null) c.setHex(tint, THREE.LinearSRGBColorSpace);
      for (let i = 0; i < cnt; i++) {
        const x = p[i * 3], y = p[i * 3 + 1], z = p[i * 3 + 2], o = (v + i) * 3, u = (v + i) * 4;
        P[o] = e[0] * x + e[4] * y + e[8] * z + e[12]; P[o + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; P[o + 2] = e[2] * x + e[6] * y + e[10] * z + e[14];
        const a = n[i * 4], b = n[i * 4 + 1], d = n[i * 4 + 2]; let X = k[0] * a + k[3] * b + k[6] * d, Y = k[1] * a + k[4] * b + k[7] * d, Z = k[2] * a + k[5] * b + k[8] * d; const L = 127 / (Math.sqrt(X * X + Y * Y + Z * Z) || 1); N[u] = X * L; N[u + 1] = Y * L; N[u + 2] = Z * L;
        const w = tint !== null ? mt[i * 4 + 3] / 255 : 0; C[u] = col[i * 4] * (1 - w + w * c.r); C[u + 1] = col[i * 4 + 1] * (1 - w + w * c.g); C[u + 2] = col[i * 4 + 2] * (1 - w + w * c.b); C[u + 3] = 255;
        M[u] = mt[i * 4]; M[u + 1] = mt[i * 4 + 1]; M[u + 2] = mt[i * 4 + 2];
      }
      for (let i = 0; i < ix.length; i++) I[q + i] = ix[i] + v; v += cnt; q += ix.length;
    }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.BufferAttribute(N, 4, true)); g.setAttribute("color", new THREE.BufferAttribute(C, 4, true)); g.setAttribute("mat", new THREE.BufferAttribute(M, 4, true)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); this.parts = []; return g;
  }
}
/** small colored shapes for roofs, wall tops and floors */
export function slab(w: number, h: number, d: number, col: number, rough = 0.9, seg = 1): THREE.BufferGeometry { return paint(new THREE.BoxGeometry(w, h, d, seg, 1, seg).translate(0, h / 2, 0), col, rough); }
export function paint(g: THREE.BufferGeometry, col: number, rough = 0.9, glow = 0, vary = 0.05): THREE.BufferGeometry {
  const n = g.attributes.position.count, C = new Uint8Array(n * 4), M = new Uint8Array(n * 4), N = new Int8Array(n * 4), no = g.attributes.normal; const r = (col >> 16) & 255, gg = (col >> 8) & 255, b = col & 255;
  for (let i = 0; i < n; i++) { const k = 1 + (hash(i, n, col) - 0.5) * vary * 2; C[i * 4] = Math.min(255, r * k); C[i * 4 + 1] = Math.min(255, gg * k); C[i * 4 + 2] = Math.min(255, b * k); C[i * 4 + 3] = 255; M[i * 4] = rough * 255; M[i * 4 + 2] = glow * 255; N[i * 4] = no.getX(i) * 127; N[i * 4 + 1] = no.getY(i) * 127; N[i * 4 + 2] = no.getZ(i) * 127; }
  g.setAttribute("color", new THREE.BufferAttribute(C, 4, true)); g.setAttribute("mat", new THREE.BufferAttribute(M, 4, true)); g.setAttribute("normal", new THREE.BufferAttribute(N, 4, true)); g.deleteAttribute("uv");
  if (!g.index) { const ix = new Uint16Array(n); for (let i = 0; i < n; i++) ix[i] = i; g.setIndex(new THREE.BufferAttribute(ix, 1)); } return g;
}
/** flat on a wall or the floor, or too fine to matter: these are skipped when shadows are drawn, which halves that work */
const NO_CAST = /^(panel_|rail$|sleepers$|tallgrass$|fern$|door_frame$|roofvent$|antenna$|rubble$)/;
/** draws only the shadow part of a merged mesh when the shadow map is made */
function castPart(m: THREE.Mesh, n: number) { const g = m.geometry; if (!n) { m.castShadow = false; return; } if (n >= g.index!.count) return; m.onBeforeShadow = () => g.setDrawRange(0, n); m.onAfterShadow = () => g.setDrawRange(0, Infinity); }
/** ground past the edge of the zone, close to what the zone's own floor averages out to */
const BEYOND: Record<string, number> = { oldtown: 0x524e4b, rows: 0x47502f, pinewood: 0x3f4730, port: 0x5e6062, switchyard: 0x5f5b55, galleria: 0x15191a };
/** One material for every still thing in every zone, so its shader is built once. */
let KIT: THREE.MeshStandardMaterial | null = null;
/** Roofs lift away by thinning out in the kit's dot pattern. Blending would need a second shader and a sort. */
const roofMat = () => kitMaterial({ key: "roof", extend: (s) => { s.fragmentShader = s.fragmentShader.replace("#include <clipping_planes_fragment>", "#include <clipping_planes_fragment>\nif (opacity < 0.995 && opacity <= kBayer(gl_FragCoord.xy)) discard;"); } });
const m4 = new THREE.Matrix4(), qt = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), v1 = new THREE.Vector3(), v2 = new THREE.Vector3();
const at = (x: number, y: number, z: number, r = 0, s = 1) => m4.compose(v1.set(x, y, z), qt.setFromAxisAngle(UP, r), v2.set(s, s, s));

/** What gives a weak wall away: dark cracks and bare brick on its face, a broken top, and bits of it on the floor. Two cells wide, seen from +z. lit: there is a lamp behind it, so the cracks shine. */
function cracks(seed: number, lit = false): THREE.BufferGeometry {
  const pos: number[] = [], shade: number[] = [], tri = (a: number[], b: number[], c: number[], k: number) => { pos.push(...a, ...b, ...c); shade.push(k, k, k); }, H = (k: number) => hash(seed, k, 17), Z = 0.56;
  const flat = (cx: number, cy: number, r: number, zz: number, k: number, n = 7) => { const p = Array.from({ length: n }, (_, i) => { const a = -(i / n) * Math.PI * 2, q = r * (0.7 + H(i + k * 31 + cx * 7) * 0.55); return [cx + Math.cos(a) * q, cy + Math.sin(a) * q * 0.8, zz]; }); for (let i = 0; i < n; i++) tri([cx, cy, zz], p[(i + 1) % n], p[i], k); };
  flat(-0.45 + H(1) * 0.3, 1.0 + H(2) * 0.4, 0.42, Z, 1); flat(0.5 - H(3) * 0.2, 1.75, 0.34, Z, 1); flat(0.2, 0.45, 0.3, Z, 1); // brick showing through
  for (let b = 0; b < 5; b++) { let x = (H(b + 10) - 0.5) * 0.7, y = 0.1 + H(b + 20) * 1.2; const dx = (b - 2) * 0.13; for (let s = 0; s < 7 && y < 2.6; s++) { const nx = Math.max(-0.95, Math.min(0.95, x + dx + (H(b * 9 + s) - 0.5) * 0.42)), ny = Math.min(2.6, y + 0.2 + H(b * 7 + s) * 0.24), w = (lit ? 0.09 : 0.075) - s * 0.006; tri([x - w, y, Z + 0.012], [x + w, y, Z + 0.012], [nx + w * 0.8, ny, Z + 0.012], 0); tri([x - w, y, Z + 0.012], [nx + w * 0.8, ny, Z + 0.012], [nx - w * 0.8, ny, Z + 0.012], 0); x = nx; y = ny; } }
  for (let b = 0; b < 4; b++) { const x = -0.8 + b * 0.5 + H(b + 40) * 0.2, w = 0.07 + H(b + 50) * 0.07; tri([x - w, 2.735, 0.5], [x + w, 2.735, 0.5], [x + (H(b + 60) - 0.5) * 0.3, 2.735, 0], 0); } // the top, seen from above
  for (let b = 0; b < 9; b++) { const x = (H(b + 70) - 0.5) * 2, zz = 0.68 + H(b + 80) * 0.5, r = 0.06 + H(b + 90) * 0.1, h = r * 1.2, c = [[x - r, 0, zz - r], [x + r, 0, zz - r * 0.6], [x + r * 0.7, 0, zz + r], [x - r * 0.8, 0, zz + r * 0.8]], t = [x, h, zz]; for (let i = 0; i < 4; i++) tri(c[(i + 1) % 4], c[i], t, 1.2 + H(b) * 0.3); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); paint(g, 0xb0603c, 0.95); const C = g.attributes.color.array as Uint8Array; shade.forEach((k, i) => { if (k) for (let q = 0; q < 3; q++) C[i * 4 + q] = Math.min(255, C[i * 4 + q] * k); else { C[i * 4] = 24; C[i * 4 + 1] = 17; C[i * 4 + 2] = 14; if (lit) { C[i * 4] = 255; C[i * 4 + 1] = 158; C[i * 4 + 2] = 62; (g.attributes.mat.array as Uint8Array)[i * 4 + 2] = 215; } } }); return g;
}
/** A board on top of a sealed room's wall: a painted box between two arrows, tipped back so it reads from above. */
function lootSign(): THREE.BufferGeometry[] {
  const box = (w: number, h: number, x: number, y: number, z: number, col: number, glow = 0, r = 0) => paint(new THREE.BoxGeometry(w, h, 0.07).rotateZ(r).translate(x, y, z).rotateX(-0.5).translate(0, 2.86, 0.98), col, 0.85, glow), Y = 0xffc85a, K = 0x3a2c1e;
  const parts = [box(0.1, 0.9, -0.62, 0.3, -0.07, 0x4a3826), box(0.1, 0.9, 0.62, 0.3, -0.07, 0x4a3826), box(1.9, 0.86, 0, 0.62, 0, 0x5d432b), box(1.76, 0.72, 0, 0.62, 0.02, 0x2d3f42), box(0.56, 0.26, 0, 0.5, 0.05, Y, 0.55), box(0.62, 0.15, 0, 0.74, 0.05, Y, 0.55), box(0.13, 0.17, 0, 0.61, 0.07, K)];
  for (const s of [-1, 1]) for (const q of [-1, 1]) parts.push(box(0.27, 0.085, s * 0.58, 0.62 + q * 0.085, 0.05, Y, 0.55, s * q * 0.75)); // pointing in at the box
  return parts;
}
/** Lamplight that falls out through the cracks, in uneven rays on the ground before the wall. Seen from +z. */
function crackLight(seed: number): THREE.BufferGeometry {
  const pos: number[] = [], col: number[] = [], N = 26; for (let i = 0; i < N; i++) {
    const a = i / N, b = (i + 1) / N, k = (0.25 + hash(seed, i, 5) * 0.75) * Math.sin(((i + 0.5) / N) * Math.PI) ** 0.7, L = 2.1 + hash(seed, i >> 1, 9) * 0.9, x = (t: number, d: number) => (t - 0.5) * (1.7 + d * 0.95);
    const P = [[x(a, 0), 0.52, k], [x(b, 0), 0.52, k], [x(b, L * 0.4), 0.5 + L * 0.4, k * 0.42], [x(a, L * 0.4), 0.5 + L * 0.4, k * 0.42], [x(b, L), 0.5 + L, 0], [x(a, L), 0.5 + L, 0]];
    for (const j of [0, 2, 1, 0, 3, 2, 3, 4, 2, 3, 5, 4]) { const p = P[j]; pos.push(p[0], 0.034, p[1]); col.push(p[2] * 0.8, p[2] * 0.47, p[2] * 0.18); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); return g;
}
/** Shingle or tin roof with two slopes. Ridge runs along the longer side. */
function gable(w: number, d: number, col: number, rows = 7): THREE.BufferGeometry {
  const along = w >= d, L = (along ? w : d) + 0.7, S2 = (along ? d : w) / 2 + 0.45, H = S2 * 0.62, pos: number[] = [], cols: number[] = [];
  const quad = (a: number[], b: number[], c: number[], e: number[], k: number) => { for (const p of [a, b, c, a, c, e]) { pos.push(...(along ? p : [p[2], p[1], -p[0]])); cols.push(k); } };
  const tiles = Math.max(4, Math.round(L / 0.62));
  for (const s of [1, -1]) for (let i = 0; i < rows; i++) {
    const t0 = i / rows, t1 = (i + 1) / rows, z0 = s * S2 * (1 - t0), z1 = s * S2 * (1 - t1), y0 = H * t0 + 0.07, y1 = H * t1;
    for (let j = 0; j < tiles; j++) { const x0 = -L / 2 + (L * j) / tiles, x1 = -L / 2 + (L * (j + 1)) / tiles, k = 0.78 + hash(j, i, s + rows) * 0.36; const A = [x0, y0, z0], B = [x1, y0, z0], C = [x1, y1, z1], D = [x0, y1, z1]; if (s > 0) quad(A, B, C, D, k); else quad(B, A, D, C, k); const lo = [x0, y0 - 0.1, z0], lo2 = [x1, y0 - 0.1, z0]; if (s > 0) quad(lo, lo2, B, A, k * 0.55); else quad(lo2, lo, A, B, k * 0.55); }
  }
  for (const s of [1, -1]) { const X = (s * (L - 0.5)) / 2, a = [X, 0, -S2 + 0.3], b = [X, 0, S2 - 0.3], c = [X, H - 0.1, 0]; const tri = s > 0 ? [b, a, c] : [a, b, c]; for (const p of tri) { pos.push(...(along ? p : [p[2], p[1], -p[0]])); cols.push(0.7); } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); paint(g, col, 0.85, 0, 0); const C = g.attributes.color.array as Uint8Array; for (let i = 0; i < cols.length; i++) for (let k = 0; k < 3; k++) C[i * 4 + k] = Math.min(255, C[i * 4 + k] * cols[i]); return g;
}

/** Things with a job of their own: nothing stands on their roofs. */
const BARE = new Set(["rampart", "tower", "pier", "ship", "funnel", "bridge"]);
/** A storage tank: riveted steel rings, a low cone on top, a rail, stairs up the side. One wide, stood on 0. */
function steelTank(): THREE.BufferGeometry[] {
  const R = 0.8, H = 1.05, out: THREE.BufferGeometry[] = []; const ring = (y: number, h: number, r: number, c: number, rough = 0.5) => out.push(paint(new THREE.CylinderGeometry(r, r, h, 22, 1, true).translate(0, y + h / 2, 0), c, rough, 0, 0.03));
  [0xa9b1b0, 0x9aa4a5, 0xb2b8b4].forEach((c, i) => ring((i * H) / 3, H / 3, R, c)); for (const y of [0, H / 3, (H * 2) / 3, H - 0.02]) ring(y, 0.03, R + 0.012, 0x6d6f6c, 0.7); ring(H * 0.36, 0.1, R + 0.006, 0x9c4a2c, 0.7);
  out.push(paint(new THREE.CylinderGeometry(0.1, R + 0.012, 0.13, 22, 1).translate(0, H + 0.075, 0), 0x8c9694, 0.55, 0, 0.03), paint(new THREE.CylinderGeometry(0.09, 0.09, 0.07, 8).translate(0, H + 0.17, 0), 0x5c5f5c, 0.7));
  for (let i = 0; i < 12; i++) { const a = -0.5 + i * 0.14; out.push(paint(new THREE.BoxGeometry(0.09, 0.02, 0.12).translate(0, 0.06 + (i / 12) * H, R + 0.06).rotateY(a), 0x4c4f4d, 0.8)); }
  return out;
}
/** A brick arch from pier to pier, thin so that it hides nobody walking below. w: the way across. */
function archRib(w: number, top: number, col: number): THREE.BufferGeometry[] {
  const n = 9, R = w / 2 + 0.35, rise = 2.5, out: THREE.BufferGeometry[] = []; for (let i = 0; i < n; i++) { const a = ((i + 0.5) / n) * Math.PI, L = (Math.PI * R) / n + 0.16, x = -Math.cos(a) * R, y = top - 0.95 - rise + Math.sin(a) * rise, t = Math.atan2(Math.cos(a) * rise, Math.sin(a) * R); out.push(paint(new THREE.BoxGeometry(L * (0.72 + 0.28 * Math.sin(a)), 0.5, 0.62).rotateZ(t).translate(x, y, 0), i % 2 ? col : col - 0x1a100c, 0.95)); }
  out.push(paint(new THREE.BoxGeometry(w + 0.2, 0.26, 0.5).translate(0, top - 0.13, 0), 0x6a625a, 0.95)); return out;
}

export interface World { group: THREE.Group; roofs: Map<number, THREE.Mesh>; /** cracked walls by hazard number, each its own mesh so it can go */ walls: Map<number, THREE.Mesh>; mats: THREE.Material[]; ground: THREE.Mesh; tris: number; dispose(): void }
export function buildWorld(z: Zone, pack: Pack, opts: { makeCanvas: (w: number, h: number) => Canvasish; ppm?: number; low?: boolean; /** thinner grass, for phones */ thin?: boolean; toTexture: (c: Canvasish) => THREE.Texture }): World {
  const group = new THREE.Group(), cells = new Map<number, Merge>(), W = Math.ceil(z.w / CH);
  const weak = new Map<number, number>(), parts = new Map<number, Merge>(); let into: Merge | null = null; z.hazards.forEach((q, i) => { if (q.k === "wall") { parts.set(i, new Merge()); for (const c of q.cells ?? []) weak.set(c, i); } });
  const put = (name: string | THREE.BufferGeometry, x: number, y: number, h: number, r = 0, s = 1, tint: number | null = null) => {
    const g = typeof name === "string" ? (pack.has(name) ? pack.geometry(name) : null) : name; if (!g) return;
    const k = Math.floor(Math.min(z.h - 0.01, Math.max(0, y)) / CH) * W + Math.floor(Math.min(z.w - 0.01, Math.max(0, x)) / CH); let c = cells.get(k); if (!c) cells.set(k, (c = new Merge())); (into ?? c).add(g, at(x, h, y, r, s), tint, y <= z.h && !(typeof name === "string" && NO_CAST.test(name)));
  };
  const sol = (x: number, y: number) => (x < 0 || y < 0 || x >= z.w || y >= z.h ? WALL : z.solid[y * z.w + x]), room = (x: number, y: number) => (x < 0 || y < 0 || x >= z.w || y >= z.h ? 0 : z.room[y * z.w + x]);
  const dark = z.spec.time, shut = new Set(z.sealed.map((r) => room(r.x, r.y))), glowing = new Set(z.sealed.map((r) => r.wall));
  const lit = (a: number) => a < (dark === 3 ? 0.1 : dark === 1 ? 0.3 : 0.2);

  // ---------------- buildings
  const capCol = [0x4a3a36, 0x57504a, 0x4c4238, 0x4a4744, 0x4a4038, 0x504c48], roofCol = [0x7c4636, 0x67625c, 0x6e4a38, 0x5e6460, 0x645d55, 0x706a62];
  const roofs = new Map<number, THREE.Mesh>(), kit = (KIT ??= kitMaterial({ side: THREE.FrontSide })), roofMats: THREE.Material[] = [];
  const face = (b: Building, x: number, y: number, r: number, along: number, span: number, h: number, level: number, door: boolean) => {
    const blind = shut.has(b.id), st = b.kind === "ship" || b.kind === "funnel" ? "metal" : z.spec.layout === "ramparts" && b.open && b.kind === "work" && Math.min(b.w, b.h) <= 6 ? "concrete" : blind && b.style === 4 ? "brick" : b.kind === "house" || b.kind === "home" || b.kind === "cabin" || b.kind === "shed" ? SKIN[b.style] : b.style === 4 && level > 0 ? "brick" : b.style === 4 && r !== 0 ? "plaster" : SKIN[b.style], a = hash(Math.floor(x * 7), Math.floor(y * 7), level + 3);
    let v = "plain"; const edge = along === 0 || along === span - 1;
    if (st === "shop") v = edge ? "trim" : a < 0.62 ? (lit(hash(x | 0, y | 0, 9)) ? "lit" : "window") : a < 0.8 ? "plain" : "worn"; else if (edge) v = a < 0.6 ? "trim" : "plain"; else if (!door && along % 2 === 1 && a < 0.72) v = lit(hash(x | 0, y | 0, 5)) ? "lit" : "window"; else v = a > 0.86 ? "worn" : "plain";
    if (b.kind === "pier" || b.kind === "rampart" || b.kind === "funnel") v = a > 0.8 ? "worn" : "plain";
    if (blind) v = edge ? "trim" : a < 0.3 ? "worn" : "plain"; // no windows on a room nobody could get into
    put(`panel_${st}_${v}`, x, y, h, r);
  };
  /** what stands on the top of the buildings that carry no machines */
  const crown = (b: Building, ht: number, into2: Merge | null = null) => {
    const { x, y, w, h } = b, cx = x + w / 2, cy = y + h / 2, out: [THREE.BufferGeometry, number, number][] = [];
    if (into2 || b.kind === "rampart" || (b.kind === "tower" && old)) { const c = 0x8a847a, n = Math.max(2, Math.round(w / 1.25)), m = Math.max(2, Math.round(h / 1.25)); // battlements
      const free = (a: number, q: number) => { const o = z.buildings[room(Math.floor(a), Math.floor(q)) - 1]; return !o || o.kind !== b.kind || o.ht < b.ht - 0.1; }; // none where the wall goes on
      for (let i = 0; i < n; i++) for (const e of [-1, 1]) { const a = x + ((i + 0.5) * w) / n, q = e < 0 ? y : y + h; if (free(a, q + e * 0.5)) out.push([slab(0.62, 0.62, 0.34, c), a, q - e * 0.12]); } for (let i = 0; i < m; i++) for (const e of [-1, 1]) { const a = e < 0 ? x : x + w, q = y + ((i + 0.5) * h) / m; if (free(a + e * 0.5, q)) out.push([slab(0.34, 0.62, 0.62, c), a - e * 0.12, q]); }
      for (const [g, a, q] of out) if (into2) into2.add(g, at(a, ht + 0.3, q)); else put(g, a, q, ht + 0.38);
      if (b.kind === "tower" && close) { const r = Math.min(w, h) * 0.6; put(paint(new THREE.ConeGeometry(r, r * 2.3, 4, 1).rotateY(Math.PI / 4).translate(0, r * 1.15, 0), 0x4c6468, 0.7), cx, cy, ht + 0.3); put(slab(0.12, 1.2, 0.12, 0xc9a850, 0.4), cx, cy, ht + r * 2.3); put(slab(0.66, 0.12, 0.12, 0xc9a850, 0.4), cx, cy, ht + r * 2.3 + 0.85); } }
    else if (b.kind === "funnel") { put(slab(w * 0.7, 1.5, h * 0.7, 0xb0432c, 0.6), cx, cy, ht); put(slab(w * 0.74, 0.4, h * 0.74, 0x1c1e20, 0.8), cx, cy, ht + 1.5); }
    else if (b.kind === "bridge") { put(slab(w * 0.6, 0.9, h * 0.3, 0xc8ccc8, 0.7), cx, cy, ht); put(slab(0.14, 3.2, 0.14, 0xc8ccc8), cx, cy, ht + 0.9); put(slab(0.12, 0.12, 2.4, 0xc8ccc8), cx, cy, ht + 2.9); }
    else if (b.kind === "pier") { put(slab(w + 0.5, 0.3, h + 0.5, 0x6a625a), cx, cy, ht + 0.1); put(slab(w - 0.6, 0.5, h - 0.4, 0x4e4a46), cx, cy, ht + 0.4); const o = z.buildings.find((q) => q.kind === "pier" && q.y === b.y && q.x > x + w && q.x - x - w < 9); if (o) for (const g of archRib(o.x - x - w, ht, 0x7a4636)) put(g, (x + w + o.x) / 2, cy, 0); }
  };
  // buildings of one kind that touch are one building, so they share a roof color
  const kin = z.buildings.map((_, i) => i), top = (i: number): number => (kin[i] === i ? i : (kin[i] = top(kin[i]))), many = new Map<number, number>();
  z.buildings.forEach((a, i) => { for (let j = 0; j < i; j++) { const b = z.buildings[j]; if (a.kind === b.kind && a.open === b.open && a.x <= b.x + b.w && b.x <= a.x + a.w && a.y <= b.y + b.h && b.y <= a.y + a.h) { const p = top(i), q = top(j); kin[Math.max(p, q)] = Math.min(p, q); } } }); z.buildings.forEach((_, i) => many.set(top(i), (many.get(top(i)) ?? 0) + 1));
  const old = z.spec.biome === "oldtown", close = z.spec.layout === "cathedral";
  for (const [bi, b] of z.buildings.entries()) {
    const { x, y, w, h } = b, cx = x + w / 2, cy = y + h / 2, st = b.style, g0 = hash(x, y, 1), k0 = z.buildings[top(bi)], g1 = hash(k0.x, k0.y, 1), keep = z.spec.layout === "ramparts" && b.open && b.kind === "work" && Math.min(w, h) <= 6, church = close && b.open && b.kind === "shed" && many.get(top(bi))! > 2, bare = BARE.has(b.kind);
    const gab = b.kind === "home" || b.kind === "house" || b.kind === "cabin" || b.kind === "shed" || (old && !bare && !keep && g0 < 0.4 && Math.min(w, h) <= 8);
    const levels = b.open ? 1 : Math.max(1, Math.round(b.ht / 2.7)), ht = levels * 2.7;
    if (b.open) {
      for (let q = y; q < y + h; q++) for (let p = x; p < x + w; p++) {
        if (sol(p, q) !== WALL || room(p, q) !== b.id) { continue; }
        into = parts.get(weak.get(q * z.w + p) ?? -1) ?? null;
        put(slab(1.001, 2.66, 1.001, 0x6a655c), p + 0.5, q + 0.5, 0); put(slab(1.02, 0.06, 1.02, capCol[st]), p + 0.5, q + 0.5, 2.66);
        const out = (ox: number, oy: number) => room(p + ox, q + oy) !== b.id && sol(p + ox, q + oy) !== WALL, inn = (ox: number, oy: number) => room(p + ox, q + oy) === b.id && sol(p + ox, q + oy) !== WALL;
        const edge = p === x || q === y || p === x + w - 1 || q === y + h - 1;
        if (edge && q === y + h - 1 && out(0, 1)) face(b, p + 0.5, q + 1, 0, p - x, w, 0, 0, false); else if (inn(0, 1)) put("panel_plaster_plain", p + 0.5, q + 1, 0, 0);
        if (edge && p === x && out(-1, 0)) face(b, p, q + 0.5, -Q, q - y, h, 0, 0, false); else if (inn(-1, 0)) put("panel_plaster_plain", p, q + 0.5, 0, -Q);
        if (edge && p === x + w - 1 && out(1, 0)) face(b, p + 1, q + 0.5, Q, q - y, h, 0, 0, false); else if (inn(1, 0)) put("panel_plaster_plain", p + 1, q + 0.5, 0, Q);
      }
      into = null;
      // roof on its own so it can lift away. The mall has none: from above you look down into every shop
      if (z.spec.biome === "galleria") continue;
      const mg = new Merge(); if (keep) { mg.add(slab(w, 0.16, h, 0x706a62, 0.95), at(cx, 2.7, cy)); crown(b, 2.7, mg); } else if (gab) mg.add(gable(w, h, church ? 0x4c6468 : b.kind === "cabin" ? 0x5b4a3a : [0x7c4636, 0x56656c, 0x6b5144][Math.floor(g1 * 3)], church ? 9 : 7), at(cx, 2.72, cy));
      else { mg.add(slab(w, 0.16, h, roofCol[st], 0.95), at(cx, 2.7, cy)); const rim = capCol[st]; mg.add(slab(w + 0.1, 0.3, 0.22, rim), at(cx, 2.8, y + 0.1)); mg.add(slab(w + 0.1, 0.3, 0.22, rim), at(cx, 2.8, y + h - 0.1)); mg.add(slab(0.22, 0.3, h, rim), at(x + 0.1, 2.8, cy)); mg.add(slab(0.22, 0.3, h, rim), at(x + w - 0.1, 2.8, cy)); for (let k = 0; k < Math.floor((w * h) / 26); k++) { const n = ["ac", "roofvent", "skylight", "antenna", "roofvent"][Math.floor(hash(k, x, y) * 5)]; if (pack.has(n)) mg.add(pack.geometry(n), at(x + 1.3 + hash(k, 1, x) * (w - 2.6), 2.86, y + 1.2 + hash(k, 2, y) * (h - 2.4), Math.floor(hash(k, 3, x) * 4) * Q)); } }
      if (church) { const L = Math.max(w, h), up = Math.min(w, h) * 0.31; for (const e of [-1, 1]) for (const [a, c, t] of [[0.16, 1.5, 0.8], [0.8, 0.16, 1]]) mg.add(slab(a, a > c ? 0.16 : c, 0.16, 0xc9a850, 0.4), at(cx + (w >= h ? e * (L / 2 - 0.1) : 0), 2.8 + up + (a > c ? t : 0), cy + (w >= h ? 0 : e * (L / 2 - 0.1)))); } // a cross on each gable
      if (gab && pack.has("chimney") && b.kind !== "shed") mg.add(pack.geometry("chimney"), at(cx + w * 0.22, 3.1 + Math.min(w, h) * 0.12, cy - h * 0.14));
      const rg = mg.build(); if (rg) { const mat = roofMat(); const mesh = new THREE.Mesh(rg, mat); mesh.castShadow = mesh.receiveShadow = true; roofs.set(b.id, mesh); roofMats.push(mat); group.add(mesh); }
    } else {
      put(slab(w - 0.02, ht, h - 0.02, 0x5f5a54), cx, cy, 0);
      for (let l = 0; l < levels; l++) { for (let p = x; p < x + w; p++) if (sol(p, y + h) !== WALL || l > 0 || room(p, y + h) === 0) face(b, p + 0.5, y + h, 0, p - x, w, l * 2.7, l, false); for (let q = y; q < y + h; q++) { if (sol(x - 1, q) !== WALL || l > 0) face(b, x, q + 0.5, -Q, q - y, h, l * 2.7, l, false); if (sol(x + w, q) !== WALL || l > 0) face(b, x + w, q + 0.5, Q, q - y, h, l * 2.7, l, false); } }
      if (gab && levels < 3) { put(gable(w, h, b.kind === "shed" ? 0x586066 : [0x7c4636, 0x56656c, 0x6b5144][Math.floor(g1 * 3)]), cx, cy, ht); if (b.kind !== "shed") put("chimney", cx - w * 0.2, cy - h * 0.12, ht + Math.min(w, h) * 0.14); }
      else {
        const ship = b.kind === "ship"; if (ship) put(slab(w + 0.14, 1.15, h + 0.14, 0x8c3324, 0.75), cx, cy, 0); put(slab(w, 0.1, h, ship ? 0x7d5f3e : roofCol[st], 0.95), cx, cy, ht); const rim = ship ? 0xb9bdb6 : capCol[st]; put(slab(w + 0.16, 0.42, 0.26, rim), cx, y + 0.08, ht); put(slab(w + 0.16, 0.42, 0.26, rim), cx, y + h - 0.08, ht); put(slab(0.26, 0.42, h, rim), x + 0.08, cy, ht); put(slab(0.26, 0.42, h, rim), x + w - 0.08, cy, ht);
        if (bare) crown(b, ht); else for (let k = 2.4; k < w - 1; k += 2.4) put(slab(0.09, 0.05, h - 0.4, capCol[st]), x + k, cy, ht + 0.1); if (!bare) for (let k = 0; k < 1 + Math.floor((w * h) / 13); k++) { const n = ["ac", "roofvent", "skylight", "tank", "antenna", "dish", "ac"][Math.floor(hash(k, x + 5, y) * 7)]; put(n, x + 1.2 + hash(k, 1, x) * (w - 2.4), y + 1.2 + hash(k, 2, y) * (h - 2.4), ht + 0.1, Math.floor(hash(k, 3, x) * 4) * Q); }
      }
    }
  }
  // bare walls with no building of their own (the mall's outer wall)
  const own = new Set<number>(); for (const p of z.props) if (p.k === "kiosk") for (const a of [-0.5, 0.5]) for (const c of [-0.5, 0.5]) own.add(Math.floor(p.y + a) * z.w + Math.floor(p.x + c)); // these are drawn by their own model
  if (z.spec.biome === "galleria") for (let y = 0; y < z.h; y++) for (let x = 0; x < z.w; x++) if (sol(x, y) === WALL && !room(x, y) && !own.has(y * z.w + x)) { put(slab(1.001, 3, 1.001, 0x5c5a56), x + 0.5, y + 0.5, 0); if (sol(x, y + 1) !== WALL) put("panel_concrete_plain", x + 0.5, y + 1, 0, 0); if (sol(x - 1, y) !== WALL) put("panel_concrete_plain", x, y + 0.5, 0, -Q); if (sol(x + 1, y) !== WALL) put("panel_concrete_plain", x + 1, y + 0.5, 0, Q); }

  // ---------------- props
  let rimI = 0;
  for (const p of z.props) {
    // the homebound tram pulls in here, so nothing of the zone's border may stand in its way
    if (p.y < 1.2 && p.y > z.exit.y - 6.4 && Math.abs(p.x - z.exit.x) < 10) continue;
    let r = -p.r, k = p.k, tint: number | null = null, h = 0, s = p.s, x = p.x, y = p.y;
    if (k === "doorway") { const v = Math.abs(p.r) > 0.1; put("door_frame", x, y + (v ? 0 : 0.5), 0, v ? Q : 0); continue; }
    if (k === "rimhouse") { const L = x < 1 ? Q : x > z.w - 1 ? -Q : y < 1 ? 0 : Math.PI; if (L === Math.PI) { continue; } const n = ["rimhouse_a", "rimhouse_b", "rimhouse_c"][rimI++ % 3]; put(n, x + (L === 0 ? 1.5 : L === Q ? -1.2 : 1.2), y + (L === 0 ? -1.3 : 1.5), 0, L); continue; }
    if (k === "noisewall") { const v = x < 1 || x > z.w - 1; put(k, x + (v ? 0 : 1.5), y + (v ? 1.5 : 0), 0, v ? (x < 1 ? Q : -Q) : y < 1 ? 0 : Math.PI); continue; }
    if (k === "container" || k === "container_open") { tint = TINTS[p.v % 8]; if (p.v >= 100) h = 2.62; const edge = x < 1 || y < 1 || x > z.w - 1 || y > z.h - 1; if (edge) { r = x < 1 || x > z.w - 1 ? Q : 0; if (y > z.h - 1) continue; x += r ? 0 : 2.5; y += r ? 2.5 : 0; if (hash(x, y) < 0.6) put(k, x, y, 2.62, r, 1, TINTS[(p.v + 3) % 8]); } }
    if (k === "tree_oak" && y > z.h - 1) s *= 0.8; if (k === "wagon" || k === "flatwagon") tint = null; if (k === "fence") r = p.r; if (k === "tallgrass") continue;
    if (k.startsWith("car_")) tint = 0x36312d; // burnt out: the ones with an alarm are hazards and keep their paint
    if (k === "tank" && z.spec.layout === "tankfarm") { for (const g of steelTank()) put(g, x, y, 0, r, s); continue; }
    if (opts.low && (k === "fern" || (k.startsWith("pine") && hash(x, y) < 0.3))) continue;
    if (k.startsWith("pine") || k === "tree_oak" || k === "bush") s *= 0.9 + hash(x, y, 4) * 0.25;
    put(k, x, y, h, r, s, tint);
  }
  for (let y = 0; y < z.h; y++) for (let x = 0; x < z.w; x++) { if (z.tall[y * z.w + x] && !z.solid[y * z.w + x]) for (let k = 0; k < (opts.thin ? 1 : 2); k++) put("tallgrass", x + 0.25 + hash(x, y, k) * 0.5, y + 0.25 + hash(y, x, k) * 0.5, 0, hash(x, y, k + 7) * 6.28, (opts.thin ? 1.05 : 0.8) + hash(x, y, k + 9) * 0.5); }
  // what lies beyond the near edge, kept low so it never hides the street
  { const far = z.h + 2.4, rc = [0x7c4636, 0x56656c, 0x6b5144, 0x5b4a3a]; const b = z.spec.biome;
    if (b === "oldtown" || b === "rows" || b === "galleria") for (let x = -6, i = 0; x < z.w + 6; i++) { const w = 6 + Math.floor(hash(i, 3) * 4), d = 6 + hash(i, 4) * 2; const f = b === "galleria" || (b === "oldtown" && hash(i, 6) < 0.4); put(slab(w - 0.3, 2.1, d, b === "galleria" ? 0x4a5054 : 0x5f5048), x + w / 2, far + d / 2, 0); if (f) { put(slab(w, 0.3, d + 0.2, roofCol[i % 6]), x + w / 2, far + d / 2, 2.1); put(["ac", "skylight", "roofvent", "tank"][i % 4], x + w * 0.4, far + d * 0.5, 2.4, 0); put("roofvent", x + w * 0.75, far + d * 0.35, 2.4); } else { put(gable(w - 0.3, d, rc[i % 4]), x + w / 2, far + d / 2, 2.1); put("chimney", x + w * 0.7, far + d * 0.36, 3.5); } x += w + (b === "rows" ? 2 : 0.2); }
    else if (b === "pinewood") for (let i = 0; i < z.w; i++) { const n = ["pine_a", "pine_b", "pine_c", "bush", "rock_a"][Math.floor(hash(i, 8) * 5)]; put(n, i + hash(i, 9), z.h + 2.6 + hash(i, 10) * 11, 0, i, n === "bush" ? 1.5 : 0.8); }
    else if (b === "port") for (let x = -4, i = 0; x < z.w + 4; x += 6.6, i++) { put("container", x + 3, far + 1.8, 0, 0, 1, TINTS[Math.floor(hash(i, 12) * 8)]); put("container", x + 3.4, far + 5, 0, 0, 1, TINTS[Math.floor(hash(i, 13) * 8)]); }
    else for (let x = -4; x < z.w + 6; x += 4) for (const q of [4, 8]) { put("rail", x, z.h + q, 0); if (hash(x, q) < 0.22) put("flatwagon", x, z.h + q, 0.1); }
  }
  let tris = 0;
  for (const c of cells.values()) { const g = c.build(); if (!g) continue; tris += g.index!.count / 3; const m = new THREE.Mesh(g, kit); m.castShadow = m.receiveShadow = true; castPart(m, c.castN); group.add(m); }

  const walls = new Map<number, THREE.Mesh>(); let beam: THREE.MeshBasicMaterial | null = null;
  for (const [i, c] of parts) { const q = z.hazards[i], a = q.r ? 0 : Q, lit = glowing.has(i); for (const s of [0, Math.PI]) c.add(cracks(i * 2 + (s ? 1 : 0), lit), at(q.x, 0, q.y, a + s), null, false); let fan: THREE.Mesh | null = null;
    if (lit) { const r = z.sealed.find((o) => o.wall === i)!, face2 = q.r ? 0 : q.x > r.x + r.w / 2 ? Q : -Q; const side = q.r ? 0 : face2 > 0 ? 1 : -1; for (const p of lootSign()) c.add(p, at(q.x + side * 1.45, 0, q.y - (side ? 1 : 0), 0), null, true); if (side) for (const o of [-0.12, 0.12]) c.add(slab(1.9, 0.09, 0.09, 0x4a3826), at(q.x + side * 1.2, 2.72, q.y + o, 0), null, false); /* hung out on an arm, clear of the roof */ fan = new THREE.Mesh(crackLight(i + z.spec.seed), (beam ??= new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false }))); fan.position.set(q.x, 0, q.y); fan.rotation.y = face2; fan.renderOrder = 2; }
    const g = c.build(); if (!g) continue; tris += g.index!.count / 3; const m = new THREE.Mesh(g, kit); m.castShadow = m.receiveShadow = true; if (fan) m.add(fan); /* goes with the wall */ walls.set(i, m); group.add(m); }

  // ---------------- ground
  const gp = paintGround(z, opts.makeCanvas, opts.ppm ?? 24), tex = opts.toTexture(gp.canvas); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const wet = z.spec.rules.includes("downpour"), gm = new THREE.MeshStandardMaterial({ map: tex, roughness: wet ? 0.35 : 0.92, metalness: wet ? 0.12 : 0 });
  const gg = new THREE.PlaneGeometry(z.w, z.h).rotateX(-Q); const ground = new THREE.Mesh(gg, gm); ground.position.set(z.w / 2, 0, z.h / 2); ground.receiveShadow = true; group.add(ground);
  const out = new THREE.Mesh(new THREE.PlaneGeometry(z.w + 90, z.h + 90).rotateX(-Q), new THREE.MeshStandardMaterial({ color: BEYOND[z.spec.biome] ?? 0x4c4a47, roughness: 1 })); out.position.set(z.w / 2, -0.07, z.h / 2); out.receiveShadow = true; group.add(out);
  const mats: THREE.Material[] = [gm, out.material as THREE.Material, ...roofMats, ...(beam ? [beam as THREE.Material] : [])]; void LOW; void VOID;
  return { group, roofs, walls, mats, ground, tris, dispose() { group.traverse((o) => { const m = o as THREE.Mesh; if (m.geometry) m.geometry.dispose(); }); for (const m of mats) m.dispose(); tex.dispose(); group.removeFromParent(); } };
}
