/** Bell skins: shapes for the player's own bells, built in code in the kit material's format. Each stands on its mouth like bell_hand, about 0.4 m tall.
 *  Every one carries a ribbon in white with full tint, so the kind of bell (siren, flare, music box) can still be read from its color. */
import * as THREE from "three";
import { lordBell } from "./lordkit";
import { LORD_SETS, TONES } from "./lordmat";

export type P3 = [number, number, number];
interface Look { c: number; /** roughness */ r?: number; /** metal */ m?: number; glow?: number; /** 1: takes the color it is drawn with */ tint?: number; at?: P3; turn?: P3; size?: P3; /** darker toward the bottom by this much */ low?: number }
/** Puts painted shapes together into one indexed mesh for kitMaterial. */
export class Shape {
  private pos: number[] = []; private nor: number[] = []; private col: number[] = []; private mat: number[] = []; private idx: number[] = []; private M = new THREE.Matrix4(); private base = new THREE.Matrix4();
  /** everything after this is placed relative to here */
  from(at: P3 = [0, 0, 0], turn: P3 = [0, 0, 0], k = 1) { this.base.compose(new THREE.Vector3(...at), new THREE.Quaternion().setFromEuler(new THREE.Euler(...turn)), new THREE.Vector3(k, k, k)); return this; }
  add(g: THREE.BufferGeometry, o: Look): this {
    this.M.compose(new THREE.Vector3(...(o.at ?? [0, 0, 0])), new THREE.Quaternion().setFromEuler(new THREE.Euler(...(o.turn ?? [0, 0, 0]))), new THREE.Vector3(...(o.size ?? [1, 1, 1]))).premultiply(this.base); g.applyMatrix4(this.M);
    const p = g.getAttribute("position"), n = g.getAttribute("normal"), v0 = this.pos.length / 3, C = [(o.c >> 16) & 255, (o.c >> 8) & 255, o.c & 255], low = o.low ?? 0.22; g.computeBoundingBox(); const b = g.boundingBox!, H = Math.max(1e-6, b.max.y - b.min.y);
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = (o.glow ?? 0) > 0.4 ? 1 : 1 - low + low * 1.35 * ((y - b.min.y) / H) + 0.03 * Math.sin(x * 190 + z * 130 + y * 90); this.pos.push(x, y, z); this.nor.push(n.getX(i), n.getY(i), n.getZ(i)); this.col.push(...C.map((q) => Math.max(0, Math.min(255, q * k))), 255); this.mat.push((o.r ?? 0.6) * 255, (o.m ?? 0) * 255, (o.glow ?? 0) * 255, (o.tint ?? 0) * 255); }
    // every triangle faces the way its normals point, whichever way the shape was drawn
    const ix = g.index ? Array.from(g.index.array) : Array.from({ length: p.count }, (_, i) => i), A = new THREE.Vector3(), B = new THREE.Vector3(), D = new THREE.Vector3(), N = new THREE.Vector3();
    for (let i = 0; i < ix.length; i += 3) { const [a, c, d] = [ix[i], ix[i + 1], ix[i + 2]]; A.fromBufferAttribute(p, a); B.fromBufferAttribute(p, c).sub(A); D.fromBufferAttribute(p, d).sub(A); B.cross(D); if (B.lengthSq() < 1e-16) continue; N.set(n.getX(a) + n.getX(c) + n.getX(d), n.getY(a) + n.getY(c) + n.getY(d), n.getZ(a) + n.getZ(c) + n.getZ(d)); if (B.dot(N) < 0) this.idx.push(v0 + a, v0 + d, v0 + c); else this.idx.push(v0 + a, v0 + c, v0 + d); }
    g.dispose(); return this;
  }
  build(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry(), N = Int8Array.from(this.nor.flatMap((v, i) => (i % 3 === 2 ? [v * 127, 0] : [v * 127]))); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(this.pos), 3)); g.setAttribute("normal", new THREE.BufferAttribute(N, 4, true)); g.setAttribute("color", new THREE.BufferAttribute(Uint8Array.from(this.col), 4, true)); g.setAttribute("mat", new THREE.BufferAttribute(Uint8Array.from(this.mat, (v) => Math.min(255, v)), 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(this.idx), 1)); g.computeBoundingBox(); g.computeBoundingSphere(); return g;
  }
}
/** a turned shape. Points run from the bottom up */
const lathe = (p: [number, number][], n = 22) => new THREE.LatheGeometry(p.map(([x, y]) => new THREE.Vector2(x, y)), n);
/** small ones get fewer sides */
const ball = (r: number, d = r < 0.021 ? 0 : r < 0.03 ? 0.4 : 1) => new THREE.SphereGeometry(r, Math.round(6 + d * 5), Math.round(4 + d * 4));
const hoop = (R: number, r: number, n = 22, k = 6) => new THREE.TorusGeometry(R, r, k, n).rotateX(Math.PI / 2);
const box = (x: number, y: number, z: number) => new THREE.BoxGeometry(x, y, z);
const rod = (r: number, h: number, n = 8) => new THREE.CylinderGeometry(r, r, h, n);
const tube = (p: P3[], r: number, n = 14, k = 6) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p.map((q) => new THREE.Vector3(...q))), n, r, k);
const GOLD: Look = { c: 0xd29a3e, r: 0.34, m: 0.4 }, DARK: Look = { c: 0x8a5a26, r: 0.42, m: 0.35 };

/** a tied ribbon: two loops, a knot and two tails */
function bow(s: Shape, [x, y, z]: P3, k = 1) {
  k *= 0.72;   const o = { c: 0xffffff, r: 0.75, tint: 1 }; for (const q of [-1, 1]) { s.add(ball(0.034 * k), { ...o, at: [x + q * 0.036 * k, y + 0.006 * k, z], size: [1.1, 0.72, 0.5], turn: [0, 0, q * 0.35] }); s.add(box(0.02 * k, 0.075 * k, 0.008 * k), { ...o, at: [x + q * 0.022 * k, y - 0.042 * k, z + 0.004], turn: [0.15, 0, q * 0.38], low: 0.1 }); } s.add(ball(0.016 * k), { ...o, at: [x, y, z + 0.012 * k] });
}
/** a flower painted flat on something: petals and a middle, turned by a */
function flower(s: Shape, at: P3, turn: P3, R: number, n: number, c: number, mid: number, glow = 0) {
  const e = new THREE.Euler(...turn), v = new THREE.Vector3(); for (let i = 0; i < n; i++) { const a = (i / n) * 6.283; v.set(Math.cos(a) * R, Math.sin(a) * R, 0).applyEuler(e); s.add(ball(R * 0.62), { c, r: 0.55, glow, at: [at[0] + v.x, at[1] + v.y, at[2] + v.z], turn, size: [1, 1, 0.28], low: 0.06 }); } v.set(0, 0, R * 0.1).applyEuler(e); s.add(ball(R * 0.5), { c: mid, r: 0.5, at: [at[0] + v.x, at[1] + v.y, at[2] + v.z], turn, size: [1, 1, 0.5], low: 0.06 });
}

const MAKE: Record<string, (s: Shape) => void> = {
  // bronze under a wooden headstock, with a ring of blue enamel
  bell_ship(s) {
    s.add(lathe([[0.146, 0], [0.156, 0.01], [0.153, 0.026], [0.127, 0.062], [0.108, 0.108]], 26), GOLD).add(lathe([[0.104, 0.126], [0.097, 0.168], [0.09, 0.204], [0.07, 0.234], [0.034, 0.25], [0, 0.254]], 26), { ...GOLD, low: 0.12 }).add(lathe([[0, 0.012], [0.14, 0.004]], 18), { c: 0x3a2414 });
    s.add(lathe([[0.108, 0.104], [0.122, 0.107], [0.124, 0.117], [0.12, 0.127], [0.102, 0.13]], 26), { c: 0x3b8ad0, r: 0.3 }).add(hoop(0.141, 0.006, 26, 5), { ...DARK, at: [0, 0.047, 0] }).add(hoop(0.092, 0.005, 24, 5), { ...DARK, at: [0, 0.2, 0] });
    s.add(new THREE.TorusGeometry(0.03, 0.011, 7, 14), { ...DARK, at: [0, 0.274, 0] }).add(box(0.23, 0.044, 0.066), { c: 0xa8743e, r: 0.85, at: [0, 0.322, 0] }).add(box(0.02, 0.05, 0.072), { ...GOLD, at: [-0.085, 0.322, 0] }).add(box(0.02, 0.05, 0.072), { ...GOLD, at: [0.085, 0.322, 0] });
    bow(s, [0, 0.346, 0.042], 0.9);
  },
  // cast in pale blue glass, light in the hand
  bell_glass(s) {
    const G = { c: 0x7ccce8, r: 0.08, m: 0.1, glow: 0.15 }; s.add(lathe([[0.132, 0.012], [0.128, 0.03], [0.112, 0.062], [0.098, 0.11], [0.09, 0.16], [0.076, 0.196], [0.046, 0.216], [0, 0.222]], 26), G).add(lathe([[0.128, 0], [0.141, 0.004], [0.143, 0.014], [0.132, 0.02]], 26), { c: 0xf4fcff, r: 0.2, glow: 0.1 }).add(lathe([[0, 0.012], [0.128, 0.004]], 16), { c: 0x4f8aa0, glow: 0.1 });
    for (const [y, r] of [[0.06, 0.1145], [0.165, 0.0895]]) s.add(hoop(r, 0.0045, 26, 5), { c: 0xe0f6ff, r: 0.2, glow: 0.12, at: [0, y, 0] }); s.add(hoop(0.026, 0.01, 14), { ...GOLD, at: [0, 0.226, 0] });
    s.add(lathe([[0.016, 0.228], [0.03, 0.25], [0.018, 0.276], [0.026, 0.312], [0.035, 0.352], [0.024, 0.382], [0, 0.392]], 12), { ...G, glow: 0.2 }); bow(s, [0, 0.24, 0.034], 0.8);
  },
  // beaten iron painted meadow green, with a daisy and a leather strap
  bell_cow(s) {
    const body = (h0: number, h1: number, a0: number, a1: number, cap = false) => { const g = new THREE.CylinderGeometry(1, 1, h1 - h0, 28, 3, !cap), p = g.getAttribute("position"), pw = (v: number) => Math.sign(v) * Math.abs(v) ** 0.55; for (let i = 0; i < p.count; i++) { const k = p.getY(i) / (h1 - h0) + 0.5, w = a0 + (a1 - a0) * k; p.setXYZ(i, pw(p.getX(i)) * w, h0 + (h1 - h0) * k, pw(p.getZ(i)) * w * 0.66); } g.computeVertexNormals(); return g; };
    s.add(body(0.018, 0.236, 0.146, 0.082, true), { c: 0x86ac54, r: 0.42, m: 0.12, low: 0.3 }).add(body(0, 0.022, 0.156, 0.152), { ...GOLD }).add(body(0.0, 0.003, 0.14, 0.14, true), { c: 0x2c2a1c }).add(body(0.226, 0.246, 0.09, 0.078, true), { ...DARK });
    for (const q of [-1, 1]) { for (let i = 0; i < 4; i++) s.add(ball(0.008, 0), { ...GOLD, at: [q * (0.143 - i * 0.0145), 0.05 + i * 0.05, 0] }); s.add(box(0.008, 0.21, 0.04), { c: 0x6f8f46, r: 0.5, at: [q * 0.117, 0.126, 0], turn: [0, 0, q * 0.286] }); const tip: P3 = [q > 0 ? -0.186 : 0.186 + Math.PI, 0, 0]; flower(s, [0, 0.118, q * 0.085], q > 0 ? tip : [0.186, Math.PI, 0], 0.03, 8, 0xfdf6e4, 0xf0b03a); }
    s.add(tube([[-0.062, 0.235, 0], [-0.07, 0.29, 0], [-0.04, 0.34, 0], [0.04, 0.34, 0], [0.07, 0.29, 0], [0.062, 0.235, 0]], 0.014, 18), { c: 0x7a4526, r: 0.8, size: [1, 1, 1.9] }).add(box(0.036, 0.03, 0.062), { ...GOLD, at: [0, 0.35, 0] }); bow(s, [0, 0.262, 0.062], 0.95);
  },
  // a bronze disc in a small red frame
  bell_gong(s) {
    const L = { c: 0xa8302a, r: 0.4 }; for (const q of [-1, 1]) { s.add(rod(0.012, 0.32), { ...L, at: [q * 0.142, 0.17, 0] }).add(box(0.032, 0.022, 0.15), { ...L, at: [q * 0.142, 0.011, 0] }).add(ball(0.017), { ...GOLD, at: [q * 0.142, 0.346, 0] }).add(box(0.05, 0.018, 0.026), { ...L, at: [q * 0.17, 0.331, 0], turn: [0, 0, q * 0.35] }).add(rod(0.004, 0.06, 5), { c: 0xe8d8b0, at: [q * 0.05, 0.29, 0] }); }
    s.add(box(0.31, 0.024, 0.03), { ...L, at: [0, 0.322, 0] }).add(box(0.28, 0.014, 0.022), { ...L, at: [0, 0.03, 0] }); const D = [Math.PI / 2, 0, 0] as P3, at: P3 = [0, 0.168, 0];
    s.add(lathe([[0, -0.014], [0.1, -0.014], [0.114, -0.006], [0.114, 0.008]], 30), { ...DARK, at, turn: D }).add(lathe([[0.114, 0.006], [0.106, 0.016], [0.092, 0.01], [0.05, 0.012]].reverse() as [number, number][], 30), { ...GOLD, c: 0xb87c30, at, turn: D, low: 0.1 });
    for (const z of [1, -1]) s.add(new THREE.CylinderGeometry(0.104, 0.112, 0.016, 30), { ...GOLD, c: 0xc98a34, at: [0, 0.168, z * 0.012], turn: [z * Math.PI / 2, 0, 0], low: 0.12 }).add(ball(0.036, 2), { ...GOLD, c: 0xf0c060, at: [0, 0.168, z * 0.02], size: [1, 1, 0.5] }).add(new THREE.TorusGeometry(0.078, 0.004, 5, 28), { ...DARK, at: [0, 0.168, z * 0.021] }).add(new THREE.TorusGeometry(0.05, 0.003, 5, 24), { ...DARK, at: [0, 0.168, z * 0.021] });
    s.add(rod(0.006, 0.15, 6), { c: 0xc79a5c, at: [0.085, 0.075, 0.066], turn: [0.1, 0, 1.0] }).add(ball(0.022), { c: 0xf0e2c0, r: 0.95, at: [0.02, 0.036, 0.06] }); bow(s, [0, 0.33, 0.024], 1);
  },
  // ribbed orange paper with a light inside
  bell_lantern(s) {
    const pts: [number, number][] = []; for (let i = 0; i <= 28; i++) { const k = i / 28, b = Math.sin(Math.PI * (0.13 + k * 0.74)); pts.push([0.132 * b ** 0.75 + (i % 4 === 0 ? 0.004 : i % 4 === 2 ? -0.004 : 0), 0.036 + k * 0.236]); } s.add(lathe(pts, 24), { c: 0xff9a3e, r: 0.85, glow: 0.62 });
    for (let i = 1; i < 7; i++) { const q = pts[i * 4]; s.add(hoop(q[0] + 0.0015, 0.0028, 24, 4), { c: 0xb8561c, glow: 0.25, at: [0, q[1], 0] }); }
    const C = { c: 0x4a2a1c, r: 0.5 }; s.add(lathe([[0, 0], [0.072, 0], [0.078, 0.012], [0.074, 0.034], [0, 0.034]], 18), C).add(lathe([[0, 0.27], [0.076, 0.27], [0.08, 0.284], [0.066, 0.302], [0, 0.306]], 18), C).add(hoop(0.077, 0.005, 18, 5), { ...GOLD, at: [0, 0.284, 0] }).add(hoop(0.077, 0.005, 18, 5), { ...GOLD, at: [0, 0.014, 0] });
    s.add(tube([[-0.06, 0.296, 0], [-0.058, 0.36, 0], [0, 0.394, 0], [0.058, 0.36, 0], [0.06, 0.296, 0]], 0.006, 16), GOLD); for (const q of [1, -1]) { const m = q > 0 ? 0 : Math.PI; for (let i = 0; i < 15; i++) { const a = 0.9 + i * 0.29, w = 0.003 + 0.01 * Math.sin((i / 14) * Math.PI); s.add(ball(w, 0), { c: 0xb03418, glow: 0.3, at: [Math.cos(a) * 0.032, 0.155 + Math.sin(a) * 0.032, q * 0.132], turn: [0, m, a], size: [1, 1.5, 0.5] }); } } bow(s, [0, 0.3, 0.07], 1.05);
  },
  // the good china
  bell_cup(s) {
    const W = { c: 0xfaf4ec, r: 0.22, low: 0.16 }, P = { c: 0xee88a6, r: 0.25, low: 0.1 }; s.add(lathe([[0, 0], [0.07, 0], [0.078, 0.008], [0.15, 0.026], [0.156, 0.034]], 28), W).add(lathe([[0, 0.014], [0.08, 0.014], [0.148, 0.032]].reverse() as [number, number][], 28), { ...W, low: 0 }).add(hoop(0.154, 0.005, 28, 5), { ...GOLD, at: [0, 0.034, 0] });
    s.add(lathe([[0.05, 0.02], [0.054, 0.032], [0.05, 0.04], [0.078, 0.062], [0.1, 0.1], [0.11, 0.15], [0.118, 0.2], [0.112, 0.202]], 28), W).add(lathe([[0.112, 0.202], [0.103, 0.15], [0.1, 0.13]].reverse() as [number, number][], 24), W).add(new THREE.CircleGeometry(0.106, 24).rotateX(-Math.PI / 2), { c: 0xa85a26, r: 0.12, at: [0, 0.18, 0], low: 0 });
    s.add(hoop(0.1155, 0.0045, 28, 5), { ...GOLD, at: [0, 0.201, 0] }).add(lathe([[0.1125, 0.162], [0.1165, 0.182]], 28), P).add(lathe([[0.071, 0.054], [0.0845, 0.068]], 28), P); s.add(tube([[0.108, 0.17, 0], [0.155, 0.176, 0], [0.17, 0.13, 0], [0.14, 0.092, 0], [0.098, 0.092, 0]], 0.01, 18, 7), W);
    for (let i = 0; i < 5; i++) { const a = -1.9 + i * 0.95; flower(s, [Math.sin(a) * 0.1085, 0.12, Math.cos(a) * 0.1085], [-0.14 * Math.cos(a), a, 0], 0.013, 5, i % 2 ? 0x8ab4e0 : 0xee7898, 0xf4c64a); }
    s.add(tube([[-0.03, 0.17, -0.02], [-0.07, 0.24, -0.045], [-0.11, 0.315, -0.07]], 0.0055, 10), { ...GOLD, c: 0xe8c070 }).add(ball(0.017), { ...GOLD, c: 0xe8c070, at: [-0.113, 0.322, -0.072], size: [1, 1.4, 0.5], turn: [0, 0, 0.5] }); bow(s, [0.118, 0.186, 0.032], 0.85);
  },
  // sugar and icing, with marigolds
  bell_skull(s) {
    const S = { c: 0xf8f0e6, r: 0.6, low: 0.2 }, V = 0x5a3a8a; s.add(ball(0.13, 3), { ...S, at: [0, 0.205, -0.012], size: [0.98, 0.92, 1.04] }).add(ball(0.082, 2), { ...S, at: [0, 0.082, 0.036], size: [0.98, 0.98, 0.9] }).add(ball(0.036, 1), { ...S, at: [-0.077, 0.146, 0.076], size: [1.1, 0.8, 0.9] }).add(ball(0.036, 1), { ...S, at: [0.077, 0.146, 0.076], size: [1.1, 0.8, 0.9] });
    for (const q of [-1, 1]) { const at: P3 = [q * 0.05, 0.192, 0.1165], turn: P3 = [-0.06, q * 0.34, 0]; for (let i = 0; i < 10; i++) { const a = (i / 10) * 6.283; s.add(ball(0.0115), { c: i % 2 ? 0xe8588a : 0x58b8c8, r: 0.5, at: [at[0] + Math.cos(a) * 0.036, at[1] + Math.sin(a) * 0.036, at[2] - q * Math.cos(a) * 0.012 - 0.001], size: [1, 1, 0.6], low: 0 }); } s.add(ball(0.031, 2), { c: V, r: 0.35, at, turn, size: [1, 1, 0.35] }).add(ball(0.009), { c: 0xc8a0ff, glow: 0.7, at: [at[0] - 0.004, at[1] + 0.004, at[2] + 0.011] }); for (let i = 0; i < 3; i++) s.add(ball(0.0065, 0), { c: 0x8a5ad0, at: [q * (0.092 + i * 0.008), 0.15 + i * 0.013, 0.106 - i * 0.014] }); s.add(ball(0.012), { c: V, at: [q * 0.009, 0.148, 0.124], size: [0.8, 1.35, 0.5], turn: [0, 0, q * 0.3] }); }
    for (let i = 0; i < 6; i++) s.add(box(0.017, 0.026, 0.012), { c: 0xffffff, r: 0.4, at: [(i - 2.5) * 0.018, 0.082, 0.108 - (i - 2.5) ** 2 * 0.0026], turn: [0, (i - 2.5) * 0.17, 0] }); for (let i = 0; i < 7; i++) s.add(ball(0.0055, 0), { c: V, at: [(i - 3) * 0.0185, 0.082, 0.1155 - (i - 3) ** 2 * 0.0028] });
    flower(s, [0, 0.258, 0.106], [-0.5, 0, 0], 0.017, 6, 0x8a5ad0, 0xf4c64a); for (let i = 0; i < 5; i++) { const a = (i - 2) * 0.52, at: P3 = [Math.sin(a) * 0.1, 0.206 + Math.cos(a) * 0.112, 0.03]; for (const [r, c] of [[0.034, 0xe8761c], [0.024, 0xffa62e]] as const) for (let k = 0; k < 7; k++) { const b = (k / 7) * 6.283 + r * 30; s.add(ball(r * 0.42, 0), { c, r: 0.8, at: [at[0] + Math.cos(b) * r * 0.62, at[1] + (r < 0.03 ? 0.012 : 0) * Math.cos(a), at[2] + Math.sin(b) * r * 0.62] }); } } bow(s, [0, 0.03, 0.1], 0.9);
  },
  // tips, kept in a jam jar
  bell_jar(s) {
    const G = { c: 0xb8e4e4, r: 0.08, glow: 0.2, low: 0.06 }, C = [0xf0b83a, 0xd89a2c, 0xffd05a, 0xc07a34]; s.add(lathe([[0, 0], [0.104, 0], [0.113, 0.01], [0.112, 0.024]], 24), G).add(lathe([[0.1105, 0.022], [0.112, 0.05], [0.112, 0.168]], 24), { c: 0xb8782a, r: 0.12, m: 0.1 }).add(lathe([[0.112, 0.166], [0.111, 0.2], [0.1, 0.226], [0.078, 0.246]], 24), { ...G, c: 0xa4d4d8, glow: 0.12 });
    const coin = (at: P3, turn: P3, i: number) => s.add(new THREE.CylinderGeometry(0.024, 0.024, 0.006, 11), { c: C[i % 4], r: 0.22, m: 0.3, at, turn, low: 0.12 }); for (let i = 0; i < 52; i++) { const a = i * 2.399, y = 0.046 + (i / 52) * 0.13; coin([Math.sin(a) * 0.1105, y, Math.cos(a) * 0.1105], [Math.PI / 2 + 0.05 * Math.sin(i * 5), 0, -a], i); }
    for (const a of [-0.62, 0.95, 2.9]) { const S = Math.sin(a), K = Math.cos(a); s.add(tube([[S * 0.116, 0.05, K * 0.116], [S * 0.1165, 0.11, K * 0.1165], [S * 0.115, 0.19, K * 0.115], [S * 0.105, 0.222, K * 0.105]], 0.0035, 10, 5), { c: 0xffffff, r: 0.1, glow: 0.5 }); } s.add(lathe([[0.072, 0.244], [0.08, 0.246], [0.08, 0.266], [0.072, 0.268]], 22), { ...G, c: 0xd8f4f0 });
    s.add(lathe([[0.084, 0.262], [0.09, 0.266], [0.09, 0.296], [0.082, 0.304], [0, 0.306]], 24), { c: 0xb8442e, r: 0.4, m: 0.15 }).add(hoop(0.09, 0.004, 24, 5), { ...GOLD, at: [0, 0.268, 0] }).add(box(0.066, 0.004, 0.013), { c: 0x241410, at: [0, 0.306, 0] }); s.add(new THREE.CylinderGeometry(0.03, 0.03, 0.007, 14), { c: 0xffd05a, r: 0.3, m: 0.35, at: [0, 0.322, 0], turn: [Math.PI / 2, 0, 0] }); bow(s, [0, 0.252, 0.082], 1);
  },
};
export const BELL_SKINS = [...Object.keys(MAKE), ...LORD_SETS.map((s) => `bell_${s}`)];
/** The color of the rings a plain hand bell sends out while it is worn. Kept clear of the reds and yellow greens that warn. */
export const BELL_RING: Record<string, number> = { bell_ship: 0x5aa8f4, bell_glass: 0xd4f0ff, bell_cow: 0x7fd078, bell_gong: 0xe0486a, bell_lantern: 0xff9438, bell_cup: 0xff9cc4, bell_skull: 0x9c7cff, bell_jar: 0xffd23c, ...Object.fromEntries(LORD_SETS.map((s) => [`bell_${s}`, TONES[s].ring])) };
export const RING = 0xffc46a;
export const ringOf = (id: string | undefined): number => BELL_RING[id ?? ""] ?? RING;
/** The ribbon tells the kinds of bell apart. */
export const RIBBON: Record<string, number> = { siren: 0xff4a34, flare: 0xff8a2a, musicbox: 0x4fd0b8, tin: 0xb8c4cc };
const made = new Map<string, THREE.BufferGeometry>();
/** The shape for a bell skin, or null when there is none. Shared: do not change it. ribbon paints the bow for meshes that are not tinted when drawn. */
export function bellSkin(id: string, ribbon?: number): THREE.BufferGeometry | null {
  if (!BELL_SKINS.includes(id)) return null; const k = `${id}|${ribbon ?? ""}`; let g = made.get(k); if (g) return g; if (MAKE[id]) { const s = new Shape(); MAKE[id](s); g = s.build(); } else g = lordBell(id)!; g.name = id;
  if (ribbon !== undefined) { const m = g.getAttribute("mat").array as Uint8Array, c = g.getAttribute("color").array as Uint8Array, R = [(ribbon >> 16) & 255, (ribbon >> 8) & 255, ribbon & 255]; for (let i = 0; i < m.length; i += 4) if (m[i + 3] > 200) for (let j = 0; j < 3; j++) c[i + j] = (c[i + j] * R[j]) / 255; } made.set(k, g); return g;
}
