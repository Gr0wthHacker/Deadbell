/** Store looks. An outfit repaints one Ringer's own mesh and adds a few small props that move with a bone.
 *  All of it happens once, when the people pack is loaded: no extra draw calls and nothing to update each frame.
 *
 *    const people = dress(await loadPeople("assets/people"), worn(save));   // then new Crowd(scene, people)
 *
 *  The dressed Ringer keeps its name ("mara"), so everything else in the game stays the same. */
import * as THREE from "three";

export type V3 = [number, number, number];
/** Every point whose hue is close to `from` moves to `to` and keeps its own light and shade. First match wins. */
export interface Dye { from: number; to: number; tol?: number; y?: [number, number]; bones?: number[]; /** only what is made of this: KIND in art/peoplelib.py */ kind?: number; metal?: number; rough?: number }
export interface Prop { geo: THREE.BufferGeometry; color: number; bone: number; at: V3; turn?: V3; size?: V3; rough?: number; metal?: number; glow?: number; both?: boolean; /** what it is made of, KIND in art/peoplelib.py. Without it dress.ts goes by shine and roughness */ kind?: number; /** moves with more than one bone: bone and share for a point */ skin?: (x: number, y: number, z: number) => [number, number][]; /** stays when padded clothes go over the outfit */ keep?: boolean }
export interface Outfit { ringer: string; dyes: Dye[]; props: (j: number[][]) => Prop[]; soot?: (x: number, y: number, z: number, bone: number) => number }

export const lathe = (p: [number, number][], n = 14) => new THREE.LatheGeometry(p.map(([x, y]) => new THREE.Vector2(x, y)), n);
const ball = (r: number, d = 1) => new THREE.IcosahedronGeometry(r, d);
const box = (x: number, y: number, z: number) => new THREE.BoxGeometry(x, y, z);
export const HIPS = 0, CHEST = 2, NECK = 3, HEAD = 4, FORE_L = 6, FORE_R = 9;
export const noise = (x: number, y: number, z: number) => 0.5 + 0.5 * Math.sin(x * 23 + Math.sin(z * 31) * 2) * Math.cos(y * 19 + z * 11);

/** Makes every triangle face the way its normals point. both adds the back, for brims and visors that are open shells. */
export function facing(g0: THREE.BufferGeometry, both = false): THREE.BufferGeometry {
  const g = g0.index ? g0.toNonIndexed() : g0, p = g.getAttribute("position"), n = g.getAttribute("normal"), k0 = g.getAttribute("color"), c = p.count, P: number[] = [], N: number[] = [], K: number[] = [], a = new THREE.Vector3(), b = new THREE.Vector3(), d = new THREE.Vector3(), m = new THREE.Vector3();
  const put = (i: number, s: number) => { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(s * n.getX(i), s * n.getY(i), s * n.getZ(i)); if (k0) K.push(k0.getX(i), k0.getY(i), k0.getZ(i)); };
  for (let i = 0; i < c; i += 3) { a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1).sub(a); d.fromBufferAttribute(p, i + 2).sub(a); b.cross(d); if (b.lengthSq() < 1e-14) continue; m.set(n.getX(i) + n.getX(i + 1) + n.getX(i + 2), n.getY(i) + n.getY(i + 1) + n.getY(i + 2), n.getZ(i) + n.getZ(i + 1) + n.getZ(i + 2)); const o = b.dot(m) < 0 ? [i, i + 2, i + 1] : [i, i + 1, i + 2]; for (const k of o) put(k, 1); if (both) for (const k of [o[0], o[2], o[1]]) put(k, -1); }
  const out = new THREE.BufferGeometry(); out.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); out.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); if (k0) out.setAttribute("color", new THREE.Float32BufferAttribute(K, 3)); g0.dispose(); return out;
}
const tuft = (r: number, seed: number) => { const g = ball(r, 1), p = g.getAttribute("position"); for (let i = 0; i < p.count; i++) { const x = p.getX(i) / r, y = p.getY(i) / r, z = p.getZ(i) / r, k = 0.72 + 0.62 * noise(x * 1.9 + seed, y * 2.3, z * 2.1 + seed); p.setXYZ(i, x * r * k, y * r * k, z * r * k); } g.computeVertexNormals(); return g; };
/** A roll of fur along a closed path: lumpy, in locks that lean along it. r: how thick. */
const FUR = 7, fur = (color: number, bone: number, n: number, r: number, at: (a: number) => V3, sides = 7): Prop => { const c = Array.from({ length: n }, (_, i) => new THREE.Vector3(...at((i / n) * TAU))), mid = c.reduce((a, q) => a.add(q), new THREE.Vector3()).divideScalar(n), P: number[] = [], C: number[] = [], I: number[] = [], rgb = [(color >> 16) & 255, (color >> 8) & 255, color & 255];
  c.forEach((q, i) => { const d = c[(i + 1) % n].clone().sub(c[(i + n - 1) % n]).normalize(), o = q.clone().sub(mid); o.addScaledVector(d, -o.dot(d)).normalize(); const u = d.clone().cross(o); for (let k = 0; k < sides; k++) { const a = (k / sides) * TAU, w = Math.sin(i * 2.6 + k * 1.9) * 0.16 + Math.sin(i * 1.1 - k * 2.3) * 0.13, R = r * (1 + w), v = q.clone().addScaledVector(o, Math.cos(a) * R).addScaledVector(u, Math.sin(a) * R).addScaledVector(d, w * r * 0.8); P.push(v.x, v.y, v.z); C.push(...rgb.map((x) => (x / 255) * (0.92 + w * 0.7))); const e = i * sides + k, f = i * sides + ((k + 1) % sides), g = ((i + 1) % n) * sides + k, h = ((i + 1) % n) * sides + ((k + 1) % sides); I.push(e, f, h, e, h, g); } });
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); const N = g.getAttribute("normal"); let s = 0; for (let i = 0; i < N.count; i++) { const q = c[Math.floor(i / sides)]; s += N.getX(i) * (P[i * 3] - q.x) + N.getY(i) * (P[i * 3 + 1] - q.y) + N.getZ(i) * (P[i * 3 + 2] - q.z); } if (s < 0) for (let i = 0; i < N.count; i++) N.setXYZ(i, -N.getX(i), -N.getY(i), -N.getZ(i)); return { geo: g, color, bone, at: [0, 0, 0], rough: 1, kind: FUR }; };
/** A cuff that runs down the forearm to the wrist. */
const cuff = (j: number[][], el: number, color: number, r0: number, r1: number, from = 0.35): Prop => { const a = new THREE.Vector3(...(j[el] as V3)), b = new THREE.Vector3(...(j[el + 1] as V3)), d = b.clone().sub(a), L = d.length() * (1 - from), e = new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); const c = a.addScaledVector(d, L * from / (1 - from)); return { geo: lathe([[r0 * 0.8, 0], [r0, 0.0], [r0 * 1.02, 0.02], [r1, L], [r1 * 0.8, L]], 12), color, bone: el, at: [c.x, c.y, c.z], turn: [e.x, e.y, e.z], rough: 0.7 }; };
const BODY = [0, 1, 2, 3, 5, 6, 8, 9, 11, 14], HANDS = [6, 7, 9, 10], LEGS = [11, 12, 13, 14, 15, 16], GOLD = 0xe3b04b, TAU = Math.PI * 2;
const CLOTH = 2, KNIT = 3, LEATHER = 4;
/** What Mara's, Wren's, Odell's and Ash's own clothes are painted with, by part. A look says where each goes. */
const MARA = {
  cap: (to: number): Dye => ({ from: 0xc4532c, to, tol: 0.13, y: [1.6, 2], bones: [HEAD], kind: CLOTH }), brim: (to: number): Dye => ({ from: 0x4a2a1c, to, y: [1.72, 1.8], tol: 0.07, bones: [HEAD] }), coat: (to: number, o: Partial<Dye> = {}): Dye => ({ from: 0xd8983a, to, tol: 0.12, bones: BODY, kind: CLOTH, ...o }),
  /** hems, cuffs, collar and shoulder tabs */ trim: (to: number): Dye => ({ from: 0x6e3a20, to, tol: 0.12, y: [0.48, 1.66], bones: BODY, kind: CLOTH }), scarf: (to: number, stripe: number): Dye[] => [{ from: 0xc4532c, to: stripe, tol: 0.17, kind: KNIT }, { from: 0xf0e0b8, to, tol: 0.24, kind: KNIT }], legs: (to: number): Dye => ({ from: 0x5a4c3c, to, tol: 0.12, y: [0.2, 1], bones: LEGS, kind: CLOTH }), shaft: (to: number): Dye => ({ from: 0x8a4524, to, y: [0.2, 0.52], bones: LEGS, kind: LEATHER }) };
const WREN = {
  red: (to: number, o: Partial<Dye> = {}): Dye => ({ from: 0xb8432a, to, tol: 0.13, kind: CLOTH, ...o }), legs: (to: number, bones = LEGS): Dye => ({ from: 0x6b5a48, to, tol: 0.12, y: [0, 0.95], bones, kind: CLOTH }), sleeve: (to: number, bones = [5, 6, 8, 9]): Dye => ({ from: 0xa8926a, to, tol: 0.17, y: [0.7, 1.42], bones, kind: CLOTH }), tunic: (to: number): Dye => ({ from: 0xe6d6b0, to, tol: 0.17, y: [0.5, 1.4], bones: BODY, kind: CLOTH }),
  /** the hem of the tunic and the patch on the cape */ hem: (to: number): Dye => ({ from: 0x8c5a30, to, tol: 0.09, y: [0.6, 1.3], bones: [0, 1, CHEST, 5, 8, 11, 14], kind: CLOTH }), knees: (to: number): Dye => ({ from: 0x7a4a28, to, tol: 0.12, y: [0.385, 0.56], bones: LEGS, kind: LEATHER }), belts: (to: number): Dye => ({ from: 0x643d21, to, tol: 0.13, y: [0.76, 0.98], bones: [0, 1, 11, 14], kind: LEATHER }) };
const ODELL = {
  lining: (to: number): Dye => ({ from: 0x4a1f1d, to, tol: 0.03, bones: BODY, y: [0.8, 1.6], kind: CLOTH }), coat: (to: number, o: Partial<Dye> = {}): Dye => ({ from: 0x8e3430, to, tol: 0.15, bones: BODY, kind: CLOTH, ...o }), hat: (to: number): Dye => ({ from: 0x4a2b2c, to, tol: 0.12, y: [1.8, 2.2], bones: [HEAD], kind: CLOTH }), band: (to: number, o: Partial<Dye> = {}): Dye => ({ from: 0xd99a3e, to, tol: 0.14, y: [1.84, 2.0], bones: [HEAD], kind: CLOTH, ...o }), vest: (to: number, o: Partial<Dye> = {}): Dye => ({ from: 0xa8772e, to, tol: 0.13, y: [0.9, 1.56], bones: [0, 1, CHEST, 5, 8], kind: CLOTH, ...o }), cuffs: (to: number): Dye => ({ from: 0xd6a24a, to, tol: 0.19, bones: [6, 9], y: [0.9, 1.2], kind: CLOTH }), legs: (to: number): Dye[] => [{ from: 0x4a4342, to, tol: 0.12, y: [0.16, 1.03], bones: [0, ...LEGS], kind: CLOTH }, { from: 0x4a352c, to, tol: 0.1, y: [0.17, 0.5], bones: LEGS }] };
const ASH = {
  neck: (to: number): Dye => ({ from: 0xb8a47c, to, tol: 0.045, y: [1.42, 1.57], bones: [CHEST, NECK], kind: CLOTH }), coat: (to: number): Dye => ({ from: 0xd9c9a4, to, tol: 0.19, y: [0.6, 1.56], bones: BODY, kind: CLOTH }), hem: (to: number): Dye => ({ from: 0x5a4634, to, tol: 0.11, y: [0.58, 0.72], bones: [0, 11, 14], kind: CLOTH }), apron: (to: number): Dye => ({ from: 0x7a4424, to, tol: 0.12, y: [0.45, 1.36], bones: [0, 1, CHEST, 11, 14], kind: LEATHER }), glove: (to: number): Dye => ({ from: 0xa35a26, to, tol: 0.12, y: [0.7, 1.4], bones: HANDS, kind: LEATHER }), legs: (to: number): Dye => ({ from: 0x5b4a3a, to, tol: 0.11, y: [0.2, 0.97], bones: LEGS, kind: CLOTH }),
  /** the band in the hair, and the two round the sleeves */ band: (to: number, arms = to): Dye[] => [{ from: 0xe07a28, to, tol: 0.12, y: [1.56, 1.8], bones: [HEAD], kind: CLOTH }, { from: 0xc4562a, to: arms, tol: 0.14, y: [1.1, 1.36], bones: [5, 8], kind: CLOTH }] };
/** A round cord through some points. */
export const cord = (pts: V3[], r: number, n = 8, sides = 5, closed = false) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), closed), n, r, sides, closed);
/** Angles that turn a flat piece so its face (+z) looks along n and its top (+y) points as near to up as it can. */
export const face = (n: V3, up: V3 = [0, 1, 0]): V3 => { const z = new THREE.Vector3(...n).normalize(), x = new THREE.Vector3(...up).cross(z).normalize(), y = z.clone().cross(x), e = new THREE.Euler().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); return [e.x, e.y, e.z]; };
const tris = (L: V3[][]) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(L.flat(2), 3)); g.computeVertexNormals(); return g; };
/** A leaf or feather that hangs from its top: w wide, l long, with a ridge down the middle. */
const leaf = (w: number, l: number, ridge = 0.22) => { const a: V3 = [-w * 0.32, 0, 0], b: V3 = [w * 0.32, 0, 0], c: V3 = [-w / 2, -l * 0.55, 0], d: V3 = [w / 2, -l * 0.55, 0], t: V3 = [0, -l, 0], m: V3 = [0, 0, w * ridge], q: V3 = [0, -l * 0.6, w * ridge]; return tris([[a, c, q], [a, q, m], [m, q, d], [m, d, b], [c, t, q], [q, t, d]]); };
/** A lick of fire standing on its base and leaning along +z. */
const lick = (r: number, h: number, lean = 0.3) => { const g = lathe([[0, 0], [r * 0.85, h * 0.1], [r, h * 0.28], [r * 0.72, h * 0.52], [r * 0.32, h * 0.78], [0, h]], 6), p = g.getAttribute("position"); for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) + lean * h * (p.getY(i) / h) ** 2); g.computeVertexNormals(); return g; };
/** The surface of Wren's shoulder cape: angle a from the front, d below the neck. s pushes it out. */
const CAPE = [[0.035, 0.165, 0.125], [0.085, 0.225, 0.155], [0.2, 0.262, 0.185], [0.3, 0.285, 0.21], [0.335, 0.29, 0.216], [0.6, 0.31, 0.236]];
const cape = (j: number[][], a: number, d: number, s = 1): V3 => { let i = 1; while (i < CAPE.length - 1 && d > CAPE[i][0]) i++; const p = CAPE[i - 1], q = CAPE[i], t = Math.max(0, (d - p[0]) / (q[0] - p[0])), u = Math.min(1, Math.max(0, (d + 0.03) / 0.365)), b = a < 0 ? a + TAU : a, o = 0.02 * u * Math.sin(7 * b + 0.6), rx = p[1] + (q[1] - p[1]) * t, rz = p[2] + (q[2] - p[2]) * t; return [Math.sin(a) * (rx + o) * s, j[NECK][1] - d, Math.cos(a) * (rz + o) * s]; };
/** A piece of cloth sewn onto a surface: at(u, v) with both from -1 to 1 gives the surface and the way it faces. t: how far it stands off */
const sewn = (at: (u: number, v: number) => [V3, V3], t: number, color: number, bone: number, n = 4): Prop => { const P: number[] = [], C: number[] = [], I: number[] = [], rgb = [(color >> 16) & 255, (color >> 8) & 255, color & 255], S = [-1, -0.9, ...Array.from({ length: n - 1 }, (_, i) => -0.9 + (1.8 * (i + 1)) / n), 0.9, 1], m = S.length; for (const v of S) for (const u of S) { const [p, q] = at(u, v), e = Math.max(Math.abs(u), Math.abs(v)), h = e > 0.95 ? -0.003 : t, L = Math.hypot(...q); P.push(p[0] + (q[0] / L) * h, p[1] + (q[1] / L) * h, p[2] + (q[2] / L) * h); C.push(...rgb.map((x) => (x / 255) * (e > 0.95 ? 0.55 : e > 0.8 ? 0.86 : 1))); } for (let i = 0; i < m - 1; i++) for (let k = 0; k < m - 1; k++) { const a = i * m + k; I.push(a, a + 1, a + m + 1, a, a + m + 1, a + m); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); const N = g.getAttribute("normal"), k = Math.floor((m * m) / 2), z = at(0, 0)[1]; if (N.getX(k) * z[0] + N.getY(k) * z[1] + N.getZ(k) * z[2] < 0) for (let i = 0; i < N.count; i++) N.setXYZ(i, -N.getX(i), -N.getY(i), -N.getZ(i)); return { geo: g, color, bone, at: [0, 0, 0], rough: 0.95, kind: CLOTH }; };
/** A paper lantern that hangs from its top ring. */
const lantern = (r: number, h: number, color: number, bone: number, at: V3, cap = 0x4a2a1c, glow = 0.38): Prop[] => { const n = 4, p: [number, number][] = [[r * 0.45, -h]]; for (let i = 0; i <= n * 2; i++) { const t = i / (n * 2), k = Math.sin((0.16 + 0.68 * t) * Math.PI); p.push([r * k * (i % 2 ? 1 : 0.9), -h + h * t]); } p.push([r * 0.45, 0]); return [
  { geo: lathe(p, 9), color, bone, at, glow, rough: 0.9 }, ...[-h, 0].map((y) => ({ geo: lathe([[0, -0.014], [r * 0.5, -0.014], [r * 0.52, 0.012], [0, 0.014]], 7), color: cap, bone, at: [at[0], at[1] + y, at[2]] as V3, rough: 0.6 })),
  { geo: cord([[at[0], at[1], at[2]], [at[0], at[1] + 0.035, at[2]], [at[0], at[1] + 0.07, at[2]]], 0.004, 2, 3), color: cap, bone, at: [0, 0, 0] }, { geo: lathe([[0, -0.075], [0.014, -0.075], [0.012, -0.02], [0.004, 0]], 5), color: 0xd8402c, bone, at: [at[0], at[1] - h - 0.01, at[2]] } ]; };
/** The usual clothes in new colors. */
const maraDye = (coat: number, trim: number, cap: number, brim: number, scarf: number, legs: number, metal?: number, rough?: number): Outfit => ({ ringer: "mara", props: () => [], dyes: [MARA.cap(cap), MARA.brim(brim), MARA.coat(coat, { metal, rough }), MARA.trim(trim), ...MARA.scarf(scarf, cap), MARA.legs(legs), MARA.shaft(legs)] });
const wrenDye = (hood: number, tunic: number, hem: number, sleeve: number, legs: number): Outfit => ({ ringer: "wren", props: () => [], dyes: [WREN.red(hood), WREN.hem(hem), WREN.knees(hem), WREN.legs(legs), WREN.sleeve(sleeve), WREN.tunic(tunic)] });
const odellDye = (coat: number, lining: number, hat: number, vest: number, legs: number): Outfit => ({ ringer: "odell", props: () => [], dyes: [ODELL.lining(lining), ODELL.coat(coat), ODELL.hat(hat), ODELL.vest(vest), ...ODELL.legs(legs)] });
const ashDye = (apron: number, coat: number, trim: number, band: number, glove: number, neck: number): Outfit => ({ ringer: "ash", props: () => [], dyes: [ASH.neck(neck), ASH.hem(trim), ASH.coat(coat), ASH.apron(apron), ...ASH.band(band), ASH.glove(glove)] });

export const OUTFITS: Record<string, Outfit> = {
  // oilskin coat, sou'wester, storm lamp on the belt
  mara_harbor: {
    ringer: "mara",
    dyes: [MARA.cap(0xf0b92c), MARA.coat(0x3f78a8, { rough: 0.42 }), MARA.trim(0xf0b92c), ...MARA.scarf(0xd8402c, 0xf4e8cc), MARA.legs(0x3a4652), { from: 0x8a4524, to: 0xe0a828, tol: 0.12, y: [-0.1, 0.4], bones: LEGS, kind: LEATHER }],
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
    dyes: [WREN.red(0xf2f4f4, { rough: 0.95 }), WREN.hem(0xc9d3da), WREN.knees(0x8fa3b2), WREN.belts(0x54687c), WREN.legs(0x46586a), WREN.sleeve(0x5f7a90), WREN.tunic(0x6f8ba2)],
    props: (j) => { const h = j[HEAD], g = 0x8d969c; return [
      fur(g, HEAD, 38, 0.03, (a) => [0.108 * Math.sin(a), h[1] + 0.105 + 0.132 * Math.cos(a), 0.098 - 0.035 * Math.cos(a)]),
      fur(0xa3abb0, NECK, 44, 0.05, (a) => [0.178 * Math.sin(a), j[NECK][1] - 0.022 - 0.03 * Math.cos(a), -0.002 + 0.156 * Math.cos(a)]),
      fur(g, CHEST, 60, 0.03, (a) => { const p = cape(j, a, 0.318, 1.0); return [p[0], p[1], p[2]]; }),
      ...[FORE_L, FORE_R].map((b) => { const p = j[b], q = j[b + 1], d = new THREE.Vector3(q[0] - p[0], q[1] - p[1], q[2] - p[2]), z = new THREE.Vector3(0, 0, 1), x = d.clone().cross(z).normalize(); z.crossVectors(x, d).normalize(); return fur(g, b, 18, 0.024, (a) => [0, 1, 2].map((k) => p[k] + d.getComponent(k) * 0.86 + (x.getComponent(k) * Math.sin(a) + z.getComponent(k) * Math.cos(a)) * 0.05) as V3, 6); }),
    ]; },
  },
  // plum tailcoat with scorched tails over a silk waistcoat, a rose and feathers in the hat
  odell_gala: {
    ringer: "odell",
    dyes: [ODELL.lining(0x3c2348), ODELL.coat(0x5e2a56), ODELL.hat(0x3a2f44), ODELL.band(0xc03a5c), ODELL.vest(0x8d7f9c), ODELL.cuffs(0xd9c4d4)],
    soot: (x, y, z, b) => (b === HIPS || b === 1 || b === 11 || b === 14) && z < 0.12 && y < 1 ? Math.max(0, (0.86 + 0.2 * (noise(x * 1.4, 0, z) - 0.5) - y) / 0.14) : 0,
    props: (j) => { const n = j[NECK], h = j[HEAD]; return [
      ...[0, 1, 2, 3, 4].map((i) => ({ geo: ball(0.027), color: i === 4 ? 0xff5a48 : 0xd8261e, bone: CHEST, at: [0.15 + (i < 4 ? 0.024 * Math.sin(i * 1.57) : 0), n[1] - 0.17 + (i < 4 ? 0.024 * Math.cos(i * 1.57) : 0), 0.175 + (i === 4 ? 0.018 : 0)] as V3, rough: 0.7 })),
      { geo: box(0.05, 0.016, 0.03), color: 0x4f8a3c, bone: CHEST, at: [0.165, n[1] - 0.215, 0.18], turn: [0, 0, 0.7] },
      ...[0, 1, 2].map((i) => ({ geo: lathe([[0, 0], [0.022, 0.03], [0.05, 0.12], [0.056, 0.2], [0.036, 0.29], [0, 0.35]], 8), color: [0xf4d9e4, 0xe890b0, 0xfdf4f6][i], bone: HEAD, at: [0.142 + i * 0.004, h[1] + 0.2, -0.0 - i * 0.03] as V3, size: [0.32, 1 - i * 0.16, 0.95] as V3, turn: [-0.25 - i * 0.42, 0, -0.12 - i * 0.05] as V3, rough: 0.95 })),
    ]; },
  },
  // dark work shirt, bright leather apron, long gauntlets, a raised welding visor and soot
  ash_forge: {
    ringer: "ash",
    dyes: [ASH.neck(0x6c4634), ASH.hem(0x33302f), ASH.coat(0x5a5c62), ASH.apron(0xa9602c), ASH.glove(0x7a4a2a), ...ASH.band(0x8c3a24)],
    soot: (x, y, z, b) => (b === HEAD ? (y < 1.66 && noise(x * 2.2, y * 2, z) > 0.72 ? 0.5 : 0) : y < 1.4 && y > 0.4 && noise(x * 0.8, y * 0.7, z) > 0.78 ? 0.45 : 0),
    props: (j) => { const h = j[HEAD]; return [
      cuff(j, FORE_L, 0x9c5226, 0.098, 0.062, 0.12), cuff(j, FORE_R, 0x9c5226, 0.098, 0.062, 0.12), { ...cuff(j, FORE_L, 0x59301a, 0.104, 0.1, 0.1), size: [1, 0.16, 1] }, { ...cuff(j, FORE_R, 0x59301a, 0.104, 0.1, 0.1), size: [1, 0.16, 1] },
      { geo: new THREE.CylinderGeometry(0.15, 0.135, 0.2, 9, 1, true, -1.15, 2.3), color: 0x7d878c, bone: HEAD, at: [0, h[1] + 0.24, 0.014], turn: [-0.62, 0, 0], metal: 0.5, rough: 0.4, both: true },
      { geo: new THREE.CylinderGeometry(0.158, 0.152, 0.065, 9, 1, true, -0.62, 1.24), color: 0x2f7a5c, bone: HEAD, at: [0, h[1] + 0.243, 0.018], turn: [-0.62, 0, 0], glow: 0.35, rough: 0.2 },
      ...[-1, 1].map((s) => ({ geo: new THREE.CylinderGeometry(0.03, 0.03, 0.02, 10), color: 0xd29a48, bone: HEAD, at: [s * 0.128, h[1] + 0.2, 0.0] as V3, turn: [0, 0, Math.PI / 2] as V3, metal: 0.6, rough: 0.35 })),
    ]; },
  },
  // red tunic with gold frogging, white belts, a tall black hat with a plume
  mara_band: {
    ringer: "mara",
    dyes: [MARA.cap(0x23262e), { from: 0x5e381e, to: 0xf4eedf, tol: 0.13, y: [0.9, 1.5], bones: [0, 1, 2, 3, 11, 14], kind: LEATHER }, MARA.coat(0xc22f25), { ...MARA.trim(0x86201c), bones: [0, 1, 2, 11, 14], y: [0.48, 1.3] }, MARA.trim(GOLD), ...MARA.scarf(0xf6f1e4, 0xc22f25), { from: 0x6b442a, to: 0xf4eedf, tol: 0.13, y: [0.7, 1.3], bones: [7, 10], kind: LEATHER }, MARA.legs(0x2b3454), MARA.shaft(0x2b3454), { from: 0x8a4524, to: 0x2e2a2c, y: [-0.1, 0.2], bones: LEGS, rough: 0.35, kind: LEATHER }],
    props: (j) => { const y = j[HEAD][1] + 0.195, c = j[CHEST][1], sh = j[5], g = { color: GOLD, metal: 0.55, rough: 0.35 }, ov: V3 = [1, 1, 1.07]; return [
      { geo: lathe([[0.146, 0], [0.171, 0.03], [0.168, 0.09], [0.174, 0.2], [0.186, 0.3], [0.184, 0.315], [0.15, 0.32], [0, 0.322]], 18), color: 0x262932, bone: HEAD, at: [0, y, -0.006], turn: [-0.06, 0, 0], size: ov, rough: 0.8 },
      { geo: lathe([[0.16, -0.004], [0.178, 0.012], [0.18, 0.05], [0.17, 0.056]], 18), ...g, bone: HEAD, at: [0, y, -0.006], turn: [-0.06, 0, 0], size: ov },
      { geo: lathe([[0.178, 0.268], [0.189, 0.27], [0.196, 0.322], [0.182, 0.33], [0.172, 0.322]], 18), ...g, bone: HEAD, at: [0, y, -0.006], turn: [-0.06, 0, 0], size: ov },
      { geo: cord([[-0.178, 0.27, 0.05], [-0.13, 0.17, 0.135], [0, 0.105, 0.192], [0.13, 0.17, 0.135], [0.178, 0.27, 0.05]], 0.011, 12, 5), ...g, bone: HEAD, at: [0, y, 0] },
      { geo: new THREE.CylinderGeometry(0.05, 0.058, 0.02, 8), ...g, bone: HEAD, at: [0, y + 0.17, 0.19], turn: [Math.PI / 2 - 0.06, 0, 0] }, { geo: ball(0.024, 1), color: 0xd8301f, bone: HEAD, at: [0, y + 0.17, 0.2], rough: 0.3 },
      { geo: lathe([[0, 0], [0.024, 0.0], [0.03, 0.04], [0, 0.045]], 8), ...g, bone: HEAD, at: [0, y + 0.31, 0.14] },
      { geo: ball(0.034, 1), color: 0xd8301f, bone: HEAD, at: [0, y + 0.355, 0.155], rough: 0.9 }, { geo: lick(0.05, 0.27, -0.22), color: 0xf8f4ea, bone: HEAD, at: [0, y + 0.36, 0.15], rough: 1 }, ...[-1, 1].map((k) => ({ geo: lick(0.036, 0.19, -0.1), color: 0xe9e2d0, bone: HEAD, at: [k * 0.02, y + 0.36, 0.15] as V3, turn: [0, 0, -k * 0.22] as V3, rough: 1 })),
      ...[0, 1, 2, 3, 4].flatMap((i) => { const h = c + 0.13 - i * 0.056, w = 0.112 - i * 0.009, z = 0.152; return [{ geo: cord([[-w, h + 0.008, z - 0.026], [0, h - 0.004, z + 0.004], [w, h + 0.008, z - 0.026]], 0.0095, 4, 4), ...g, bone: CHEST, at: [0, 0, 0] as V3 }, ...[-1, 1].map((s) => ({ geo: box(0.026, 0.026, 0.022), ...g, bone: CHEST, at: [s * w, h + 0.008, z - 0.02] as V3 }))]; }),
      ...[-1, 1].flatMap((s) => [{ geo: lathe([[0.084, -0.045], [0.088, 0], [0.07, 0.022], [0, 0.03]], 12), ...g, bone: CHEST, at: [s * (sh[0] + 0.0), sh[1] + 0.078, 0] as V3, turn: [0, 0, -s * 0.3] as V3, size: [1, 1, 0.88] as V3 }]),
    ]; },
  },
  // a hood of feathers with two round eyes and ears, and three rows of feathers over the cape
  wren_owl: {
    ringer: "wren",
    dyes: [WREN.red(0x7d6448, { rough: 1 }), WREN.hem(0x5d4a38), WREN.knees(0xb08c60), WREN.legs(0x463c34), WREN.sleeve(0x5d4a38), WREN.tunic(0xb79f78)],
    props: (j) => { const h = j[HEAD], C = [0x8c6e4c, 0x6a5038, 0xb08c60, 0x7a5e42], out: Prop[] = [], hc: V3 = [0, h[1] + 0.115, -0.012];
      [[0.25, 21, 0.09, 0.15], [0.165, 19, 0.088, 0.14], [0.075, 17, 0.084, 0.14]].forEach(([d, n, w, l], r) => { for (let i = 0; i < n; i++) { const a = ((i + (r % 2) * 0.5) / n) * TAU - Math.PI, p = cape(j, a, d, 1.02), q = cape(j, a, d + l, 1.06 + 0.03 * noise(i, r, 0)), t: V3 = [p[0] - q[0], p[1] - q[1], p[2] - q[2]], up = new THREE.Vector3(...t).normalize(), N = new THREE.Vector3(Math.sin(a) / 0.26, 0, Math.cos(a) / 0.19).cross(up).cross(up).negate(); out.push({ geo: leaf(w, l, 0.16), color: r === 0 && i % 2 ? 0xe2cfa4 : C[(i * 3 + r) % 4], bone: CHEST, at: p, turn: face([N.x, N.y, N.z], t), rough: 1 }); } });
      for (const [th, n, w, l] of [[0.55, 9, 0.085, 0.12], [1.05, 13, 0.08, 0.12], [1.55, 14, 0.078, 0.12]]) for (let i = 0; i < n; i++) { const a = ((i + 0.5) / n) * TAU; if (Math.cos(a) > (th < 1 ? 0.0 : 0.35)) continue; const N: V3 = [Math.sin(th) * Math.sin(a), Math.cos(th), Math.sin(th) * Math.cos(a)], T: V3 = [-Math.cos(th) * Math.sin(a), Math.sin(th) + 0.12, -Math.cos(th) * Math.cos(a)]; out.push({ geo: leaf(w, l, 0.2), color: C[(i * 2 + n) % 4], bone: HEAD, at: [hc[0] + N[0] * 0.136, hc[1] + N[1] * 0.158, hc[2] + N[2] * 0.158], turn: face([N[0], N[1] - 0.1, N[2]], T), rough: 1 }); }
      for (const s of [-1, 1]) { const e: V3 = [s * 0.062, h[1] + 0.262, 0.112], t: V3 = [-0.62, s * 0.3, 0];
        out.push({ geo: lathe([[0.066, -0.03], [0.066, 0], [0.05, 0.012], [0, 0.012]], 14), color: 0xe9dab4, bone: HEAD, at: e, turn: [t[0] + Math.PI / 2, 0, -t[1]], rough: 0.9 }, { geo: lathe([[0.046, 0], [0.046, 0.01], [0.034, 0.022], [0, 0.024]], 14), color: 0xf2a52a, bone: HEAD, at: e, turn: [t[0] + Math.PI / 2, 0, -t[1]], rough: 0.25, glow: 0.35 }, { geo: lathe([[0.024, 0.01], [0.024, 0.022], [0.016, 0.029], [0, 0.03]], 12), color: 0x15110f, bone: HEAD, at: e, turn: [t[0] + Math.PI / 2, 0, -t[1]], rough: 0.15 });
        for (const [k, len, c] of [[0, 0.17, 0x5a4330], [1, 0.12, 0xd8bc88]]) out.push({ geo: leaf(0.085 - k * 0.02, len, 0.35), color: c, bone: HEAD, at: [s * (0.095 + k * 0.004), h[1] + 0.235, 0.02 + k * 0.022], turn: face([s * 0.15, 0.25, 1], [-s * 1.1, -1, 0.35]), rough: 1, both: true });
      }
      out.push({ geo: new THREE.ConeGeometry(0.022, 0.07, 5), color: 0xe0a03a, bone: HEAD, at: [0, h[1] + 0.215, 0.135], turn: [Math.PI - 0.5, 0, 0], rough: 0.4 }); return out; },
  },
  // canvas suit, lead weights, and a riveted copper helmet with round windows
  odell_diver: {
    ringer: "odell",
    dyes: [{ from: 0xc28439, to: 0x8a6c42, tol: 0.1, y: [1.42, 1.68], bones: [2, 5, 8], metal: 0, rough: 0.9 }, { ...ODELL.lining(0x8a6c42), y: [0.4, 1.6] }, ODELL.coat(0xc9ab74, { rough: 0.95 }), ODELL.hat(0x1c2426), ODELL.band(0x1c2426, { metal: 0 }), ODELL.vest(0xb8986a, { rough: 0.95 }), ODELL.cuffs(0x8c3b2a), { from: 0xecdfc0, to: 0xd6ba84, tol: 0.16, y: [0.9, 1.5], bones: [0, 1, 2], kind: CLOTH }, { from: 0xecdfc0, to: 0x8c3b2a, tol: 0.16, y: [0.7, 1.3], bones: [7, 10] }, ...ODELL.legs(0xbb9d68), { from: 0x33241f, to: 0xb0703c, tol: 0.16, y: [-0.1, 0.17], bones: LEGS, metal: 0.4, rough: 0.4, kind: LEATHER }],
    props: (j) => { const h = j[HEAD], n = j[NECK], Y = h[1] + 0.15, R = 0.275, cu = { color: 0xc87a42, metal: 0.55, rough: 0.36 }, br = { color: 0xe3b04b, metal: 0.6, rough: 0.32 }, pole = (t0: number) => new THREE.SphereGeometry(R, 16, 9, 0, TAU, t0, Math.PI - t0 - 0.02);
      const win = (at: V3, turn: V3, r: number): Prop[] => [{ geo: new THREE.TorusGeometry(r, 0.022, 5, r > 0.1 ? 16 : 10), ...br, bone: HEAD, at, turn }];
      return [
      { geo: pole(0.56), ...cu, bone: HEAD, at: [0, Y, -0.004], turn: [Math.PI / 2 + 0.16, 0, 0], size: [1, 1, 1.16], both: true },
      ...win([0, Y - 0.037, 0.228], [0.16, 0, 0], 0.146),
      ...[-1, 1].flatMap((s) => [...win([s * 0.262, Y + 0.0, 0.03], [0, s * 1.45, 0], 0.07), { geo: lathe([[0.07, 0], [0.05, 0.012], [0, 0.02]], 12), color: 0x2c5a60, bone: HEAD, at: [s * 0.26, Y, 0.03] as V3, turn: [0, 0, -s * Math.PI / 2] as V3, rough: 0.1, metal: 0.2, glow: 0.12 }]),
      { geo: lathe([[0.05, 0], [0.05, 0.03], [0.034, 0.035], [0.03, 0.07], [0, 0.074]], 10), ...br, bone: HEAD, at: [0, Y + R * 1.16 - 0.01, -0.02] },
      { geo: cord([[0, 0.1, -0.24], [0, 0.17, -0.35], [0.06, 0.02, -0.42], [0.1, -0.16, -0.36], [0.1, -0.3, -0.24]], 0.026, 10, 5), color: 0x2f3a3c, bone: HEAD, at: [0, Y, 0], rough: 0.7 },
      { geo: lathe([[0.3, -0.14], [0.335, -0.12], [0.305, -0.06], [0.232, 0.0], [0.215, 0.02], [0.21, 0.05]], 18), ...cu, bone: CHEST, at: [0, n[1] + 0.03, 0.0], size: [1, 1, 0.76] },
      ...Array.from({ length: 8 }, (_, i) => { const a = ((i + 0.5) / 8) * TAU; return { geo: lathe([[0.018, 0], [0.015, 0.012], [0, 0.016]], 6), ...br, bone: CHEST, at: [Math.sin(a) * 0.318, n[1] - 0.042, Math.cos(a) * 0.242] as V3, turn: [Math.cos(a) * 0.7, 0, -Math.sin(a) * 0.7] as V3 }; }),
      { geo: box(0.17, 0.12, 0.05), color: 0x7a868c, bone: CHEST, at: [0, n[1] - 0.225, 0.225], metal: 0.4, rough: 0.5, turn: [-0.05, 0, 0] },
      ...[-3, -2, -1, 1, 2, 3].map((i) => { const a = i * 0.52 + (i > 0 ? -0.1 : 0.1); return { geo: box(0.1, 0.1, 0.05), color: 0x7a868c, bone: HIPS, at: [Math.sin(a) * 0.268, j[HIPS][1] + 0.0, Math.cos(a) * 0.215] as V3, turn: [0, Math.atan2(Math.sin(a) / 0.268, Math.cos(a) / 0.215), 0] as V3, metal: 0.4, rough: 0.5 }; }),
      { geo: new THREE.CylinderGeometry(0.258, 0.262, 0.05, 18, 1, true), color: 0x5b3a24, bone: HIPS, at: [0, j[HIPS][1] + 0.0, 0.0], size: [1, 1, 0.8] },
    ]; },
  },
  // white linen, a straw hat, a veil that opens to a net in front, a smoker and a jar of honey
  ash_bees: {
    ringer: "ash",
    dyes: [ASH.neck(0xe9c24c), ASH.hem(0xe0a83c), ASH.coat(0xf4f0e4), ASH.apron(0xe2b03c), ASH.glove(0xc89a5c), ASH.legs(0xb8ab90), { from: 0x4b3226, to: 0xb8ab90, tol: 0.1, y: [0.16, 0.6], bones: LEGS }, { from: 0xb04e20, to: 0xe8c878, tol: 0.14, y: [1.72, 2], bones: [HEAD] }, ...ASH.band(0xf4f0e4, 0xe2b03c)],
    props: (j) => { const y = j[HEAD][1] + 0.215, out: Prop[] = [], gap = 0.82, top = y - 0.012, P = (a: number, t: number): V3 => { const r = 0.205 + 0.045 * t + 0.03 * t * t + 0.006 * Math.sin(a * 9) * t; return [Math.sin(a) * r, top - t * (0.27 + 0.05 * (1 - Math.cos(a))), Math.cos(a) * r * 0.94 + 0.006]; };
      const cloth: V3[][] = [], N = 20, K = 3; for (let i = 0; i < N; i++) for (let k = 0; k < K; k++) { const a = gap + (i / N) * (TAU - 2 * gap), b = gap + ((i + 1) / N) * (TAU - 2 * gap), p = P(a, k / K), q = P(b, k / K), r = P(b, (k + 1) / K), s = P(a, (k + 1) / K); cloth.push([p, s, r], [p, r, q]); }
      out.push({ geo: tris(cloth), color: 0xf1ebda, bone: HEAD, at: [0, 0, 0], both: true, rough: 1 });
      for (let i = 0; i <= 8; i++) { const a = -gap + (i / 8) * 2 * gap; out.push({ geo: cord([P(a, 0), P(a, 0.5), P(a, 1)], i % 8 ? 0.0028 : 0.007, 3, 3), color: i % 8 ? 0x3a3630 : 0xf1ebda, bone: HEAD, at: [0, 0, 0] }); }
      for (let k = 1; k <= 6; k++) out.push({ geo: cord([-1, -0.5, 0, 0.5, 1].map((s) => P(s * gap, k / 6)), k < 6 ? 0.0028 : 0.007, 6, 3), color: k < 6 ? 0x3a3630 : 0xf1ebda, bone: HEAD, at: [0, 0, 0] });
      out.push({ geo: lathe([[0.166, 0.0], [0.166, 0.06], [0.156, 0.115], [0.112, 0.145], [0, 0.152]], 16), color: 0xe8c878, bone: HEAD, at: [0, y, -0.012], turn: [-0.06, 0, 0], size: [1, 1, 1.05], rough: 0.95 },
        { geo: lathe([[0.15, 0.012], [0.25, 0.004], [0.335, -0.028], [0.34, -0.018], [0.25, 0.018], [0.15, 0.028]], 22), color: 0xdcb85f, bone: HEAD, at: [0, y, -0.012], turn: [-0.06, 0, 0], size: [1, 1, 1.02], rough: 0.95, both: true },
        { geo: lathe([[0.166, 0.018], [0.173, 0.02], [0.172, 0.056], [0.163, 0.058]], 16), color: 0x4a3222, bone: HEAD, at: [0, y, -0.012], turn: [-0.06, 0, 0], size: [1, 1, 1.05] });
      const S: V3 = [0.255, j[HIPS][1] - 0.2, 0.1]; out.push({ geo: lathe([[0, 0], [0.056, 0], [0.056, 0.12], [0.05, 0.13], [0.018, 0.19], [0.016, 0.21], [0, 0.21]], 12), color: 0x9aa6a8, bone: HIPS, at: S, metal: 0.5, rough: 0.35 }, { geo: box(0.03, 0.12, 0.085), color: 0x8a4a2a, bone: HIPS, at: [S[0] + 0.02, S[1] + 0.065, S[2] - 0.07] });
      const J: V3 = [-0.26, j[HIPS][1] - 0.17, 0.09]; out.push({ geo: lathe([[0, 0], [0.05, 0], [0.056, 0.02], [0.056, 0.085], [0.044, 0.1]], 12), color: 0xf2a020, bone: HIPS, at: J, rough: 0.12, glow: 0.12 }, { geo: lathe([[0.05, 0.098], [0.05, 0.125], [0, 0.128]], 12), color: 0xf4f0e4, bone: HIPS, at: J, rough: 0.7 }); return out; },
  },
  // a quilted coat and round quilted hat, and a pole of paper lanterns over the shoulder
  mara_lantern: {
    ringer: "mara",
    dyes: [MARA.cap(0x1f5c62), MARA.coat(0xd0502a, { rough: 0.95 }), MARA.trim(0x1f5c62), ...MARA.scarf(0xf2c04c, 0x1f5c62), MARA.legs(0x3a3f4c), MARA.shaft(0x3a3f4c)],
    props: (j) => { const y = j[HEAD][1] + 0.2, c = j[CHEST][1], z = -0.27, A: V3 = [-0.12, c - 0.3, z], out: Prop[] = [];
      // quilted waistcoat, close over the coat: [height, half width, half depth]
      const Q = [[c - 0.235, 0.158, 0.128], [c - 0.15, 0.164, 0.132], [c - 0.02, 0.186, 0.14], [c + 0.06, 0.192, 0.142], [c + 0.115, 0.178, 0.134], [c + 0.165, 0.136, 0.104]], K = 7, N = 24, T = [[0, 0.004, 0.62], [0.3, 0.0135, 1], [0.72, 0.0135, 1.05]], P: number[] = [], L: number[] = [], I: number[] = [];
      for (let k = 0; k <= K * 3; k++) { const [t, o, sh] = T[k % 3], y = Q[0][0] + ((Math.floor(k / 3) + t) / K) * 0.4; let i = 1; while (i < Q.length - 1 && y > Q[i][0]) i++; const f = Math.min(1, (y - Q[i - 1][0]) / (Q[i][0] - Q[i - 1][0])); for (let n = 0; n < N; n++) { const a = (n / N) * TAU, sx = Math.sin(a), cz = Math.cos(a), e = 2 / 2.3, st = n % 4 === 2 ? 0.8 : 1; P.push(Math.sign(sx) * Math.abs(sx) ** e * (Q[i - 1][1] + (Q[i][1] - Q[i - 1][1]) * f + o), y, Math.sign(cz) * Math.abs(cz) ** e * (Q[i - 1][2] + (Q[i][2] - Q[i - 1][2]) * f + o) + 0.006); L.push(0.867 * sh * st, 0.384 * sh * st, 0.188 * sh * st); if (k < K * 3) { const p = k * N + n, q = k * N + ((n + 1) % N); I.push(p, q, q + N, p, q + N, p + N); } } }
      const V = new THREE.BufferGeometry(); V.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); V.setAttribute("color", new THREE.Float32BufferAttribute(L, 3)); V.setIndex(I); V.computeVertexNormals();
      out.push({ geo: V, color: 0xdd6230, bone: CHEST, at: [0, 0, 0], rough: 1, skin: (_x, y) => { const t = Math.min(1, Math.max(0, (y - c + 0.22) / 0.2)); return [[1, 1 - t], [CHEST, t]]; } }, ...[0, 1, 2, 3].map((i) => ({ geo: box(0.07, 0.016, 0.016), color: 0xf0dcae, bone: CHEST, at: [0, c - 0.15 + i * 0.07, 0.152 + i * 0.003] as V3, rough: 0.7 })));
      out.push({ geo: lathe([[0.16, 0.03], [0.19, 0.05], [0.184, 0.092], [0.19, 0.104], [0.158, 0.15], [0.158, 0.158], [0.1, 0.188], [0, 0.198]], 14), color: 0x2a7076, bone: HEAD, at: [0, y, -0.002], turn: [-0.1, 0, 0], size: [1, 1, 1.08], rough: 1 }, { geo: new THREE.TorusGeometry(0.158, 0.036, 5, 15), color: 0xf0dcae, bone: HEAD, at: [0, y + 0.034, -0.008], turn: [Math.PI / 2 - 0.08, 0, 0], size: [1, 1.06, 1], rough: 1 }, { geo: tuft(0.04, 6), color: 0xf2c04c, bone: HEAD, at: [0, y + 0.212, -0.02], rough: 1 });
      const path: V3[] = [A, [0.06, c + 0.12, z], [0.24, c + 0.55, z + 0.02], [0.4, c + 0.85, z + 0.1], [0.56, c + 0.93, z + 0.22]];
      out.push({ geo: cord(path, 0.016, 9, 5), color: 0xc9a050, bone: CHEST, at: [0, 0, 0], rough: 0.5, keep: true });
      out.push(...lantern(0.13, 0.2, 0xff7a2a, CHEST, [0.55, c + 0.85, z + 0.215]), ...lantern(0.095, 0.15, 0xffc44a, CHEST, [0.33, c + 0.66, z + 0.05]), ...lantern(0.075, 0.12, 0xf0503a, CHEST, [0.2, c + 0.37, z + 0.01])); for (const q of out.slice(-16)) if (q.bone === CHEST) q.keep = true; return out; },
  },
  // a crimson vest and gold sash over bare arms, war paint, fire for hair and two torches on the back
  ash_eater: {
    ringer: "ash",
    dyes: [{ ...ASH.coat(0xd29a72), y: [0.8, 1.5], bones: [5, 6, 8, 9] }, ASH.neck(0x3c1c2a), ASH.hem(GOLD), ASH.coat(0x5c1f2c), ASH.apron(0xb8302c), ASH.glove(0x5c1f2c), ...ASH.band(GOLD), ASH.legs(0x2e2838), { from: 0x4b3226, to: 0x2e2838, tol: 0.08, y: [0.2, 0.6], bones: LEGS }, { from: 0xd29a72, to: 0xc8281e, tol: 0.1, y: [1.65, 1.76], bones: [HEAD], kind: 1 }, { from: 0xd29a72, to: 0xf4e9da, tol: 0.1, y: [1.5, 1.8], bones: [HEAD], kind: 1 }],
    props: (j) => { const h = j[HEAD], w = j[HIPS][1] + 0.05, g = { color: 0xf0b838, rough: 0.55, metal: 0.15 }, out: Prop[] = [], F = [0xff5a1c, 0xff8a24, 0xffc23e];
      [[0.075, 0.2, 0.055], [0.02, 0.27, 0.062], [-0.045, 0.24, 0.058], [-0.095, 0.17, 0.05]].forEach(([z, l, r], i) => { out.push({ geo: lick(r, l, -0.35), color: F[i % 2], bone: HEAD, at: [0, h[1] + 0.21 - Math.abs(z) * 0.5, z], turn: [-0.25 - i * 0.28, 0, 0], size: [0.72, 1, 1], glow: 0.4, rough: 0.9 }); });
      out.push({ geo: lathe([[0.2, -0.064], [0.226, -0.05], [0.222, -0.02], [0.232, 0.0], [0.224, 0.026], [0.226, 0.05], [0.2, 0.062]], 20), ...g, bone: HIPS, at: [0, w, 0.012], size: [1, 1, 0.84] }, { geo: tuft(0.05, 2), ...g, bone: HIPS, at: [0.15, w - 0.01, 0.155] },
        { geo: leaf(0.11, 0.36, 0.12), ...g, bone: HIPS, at: [0.175, w - 0.02, 0.18], turn: [-0.32, 0.6, 0.12], both: true }, { geo: leaf(0.09, 0.28, 0.12), color: 0xd99a28, bone: HIPS, at: [0.13, w - 0.02, 0.2], turn: [-0.3, 0.35, -0.1], both: true });
      for (const s of [-1, 1]) { const a: V3 = [-s * 0.2, h[1] - 0.52, -0.325], b: V3 = [s * 0.3, h[1] + 0.2, -0.325], tip = face([0, 0, 1], [b[0] - a[0], b[1] - a[1], 0]);
        out.push({ geo: cord([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] - s * 0.012], b], 0.017, 2, 6), color: 0x5a3622, bone: CHEST, at: [0, 0, 0] }, { geo: lathe([[0.018, -0.07], [0.036, -0.05], [0.05, 0.02], [0.054, 0.03], [0, 0.032]], 9), color: 0xe3b04b, metal: 0.55, rough: 0.35, bone: CHEST, at: b, turn: tip });
        [[0.072, 0.27, 0, 0, 0, -0.2], [0.05, 0.17, 0, 0.034, 0.0, -0.62], [0.046, 0.16, 1, -0.03, 0.012, 0.25], [0.046, 0.17, 2, 0.004, 0.04, -0.12]].forEach(([r, l, k, x, z, t]) => out.push({ geo: lick(r, l, 0.1), color: F[k], bone: CHEST, at: [b[0] + s * (0.012 + x), b[1] + 0.02, b[2] + z], turn: [0, 0, s * t], glow: 0.45 }));
        out.push({ ...cuff(j, s > 0 ? 5 : 8, 0xe3b04b, 0.09, 0.088, 0.5), size: [1, 0.3, 1], metal: 0.5, rough: 0.35 }, { ...cuff(j, s > 0 ? FORE_L : FORE_R, 0xe3b04b, 0.082, 0.08, 0.42), size: [1, 0.25, 1], metal: 0.5, rough: 0.35 }); }
      for (const q of out) if (q.bone === CHEST) q.keep = true; return out; },
  },
  // a long pointed hood sewn from scraps, odd sleeves, and pockets on everything
  wren_patch: {
    ringer: "wren",
    dyes: [WREN.red(0x5f7f58, { bones: [NECK, HEAD], y: [1.38, 1.9] }), WREN.red(0xc98a3c), WREN.hem(0x4a7c7a), WREN.knees(0xe0c070), WREN.legs(0x7a5a78, [11, 12, 13]), WREN.legs(0x6a6440, [14, 15, 16]), WREN.sleeve(0xa8483a, [5, 6]), WREN.sleeve(0x4f7a78, [8, 9]), WREN.tunic(0x5b7c94)],
    props: (j) => { const h = j[HEAD], out: Prop[] = [], C = [0xa04438, 0x4a7c7a, 0xc9a04c, 0x6e5478, 0xd8caa8, 0x667f4a, 0x425c80, 0xb8683e];
      const spine = new THREE.CatmullRomCurve3([[0, 0.17, -0.01], [0, 0.31, -0.06], [0.05, 0.38, -0.15], [0.14, 0.31, -0.25], [0.2, 0.13, -0.27]].map((p) => new THREE.Vector3(p[0], h[1] + p[1], p[2]))), B = [0x5f7f58, 0xc9a04c, 0xa04438, 0x425c80, 0xd8caa8];
      const ring = (t: number, s: number): V3[] => { const o = spine.getPoint(t), d = spine.getTangent(t), x = new THREE.Vector3(1, 0, 0), y = d.clone().cross(x).normalize(), r = (0.142 - 0.142 * 0.78 * Math.min(1, t) ** 0.8) * s; x.crossVectors(y, d); return Array.from({ length: 11 }, (_, i) => { const a = (i / 10) * TAU, v = o.clone().addScaledVector(x, Math.cos(a) * r).addScaledVector(y, Math.sin(a) * r); return [v.x, v.y, v.z] as V3; }); };
      for (let i = 0; i < 5; i++) { const L: V3[][] = [], R = [ring(i / 5, 1), ring((i + 0.45) / 5, 1.08), ring((i + 1) / 5, 1)]; for (let k = 0; k < 2; k++) for (let n = 0; n < 10; n++) L.push([R[k][n], R[k][n + 1], R[k + 1][n + 1]], [R[k][n], R[k + 1][n + 1], R[k + 1][n]]); out.push({ geo: tris(L), color: B[i], bone: HEAD, at: [0, 0, 0], rough: 1 }); }
      const tip = spine.getPoint(1); out.push({ geo: tuft(0.05, 4), color: 0xb8683e, bone: HEAD, at: [tip.x, tip.y - 0.03, tip.z], rough: 1 });
      // pockets and patches lie on the cloth. The model's own patch on the cape sits at -0.72, so none goes there
      const onCape = (a: number, d: number, w: number, l: number, r = 0) => (u: number, v: number): [V3, V3] => { const c = Math.cos(r), s = Math.sin(r), x = (u * c - v * s) * w * 0.5, y = (u * s + v * c) * l * 0.5, b = a + x / 0.25; return [cape(j, b, d - y, 1.0), [Math.sin(b) / 0.262, 1.2, Math.cos(b) / 0.185]]; };
      const onHip = (a: number, w: number, l: number) => (u: number, v: number): [V3, V3] => { const b = a + (u * w * 0.5) / 0.165, d = 0.085 - v * l * 0.5, k = 0.146 + 0.36 * d; return [[Math.sin(b) * (k + 0.012), j[HIPS][1] - d, Math.cos(b) * (k * 0.78 + 0.014)], [Math.sin(b) / 0.18, 1.2, Math.cos(b) / 0.146]]; };
      const pocket = (at: (w: number, l: number, up: number) => (u: number, v: number) => [V3, V3], w: number, l: number, k: number, bone: number) => { const flap = at(w * 1.12, l * 0.4, l * 0.34), [p, q] = flap(0, -0.4), L = Math.hypot(...q); out.push(sewn(at(w, l, 0), 0.011, C[k % 8], bone, 3), sewn(flap, 0.017, C[(k + 3) % 8], bone, 2), { geo: ball(0.0105, 0), color: 0xf0e4c4, bone, at: [p[0] + (q[0] / L) * 0.02, p[1] + (q[1] / L) * 0.02, p[2] + (q[2] / L) * 0.02] }); };
      [[0.72, 0.21], [-1.75, 0.2], [1.75, 0.19], [2.6, 0.2]].forEach(([a, d], i) => pocket((w, l, up) => onCape(a, d - up, w, l), 0.1, 0.105, i * 3 + 1, CHEST));
      [[-0.5, 0.085], [0.45, 0.09], [1.25, 0.085], [-1.3, 0.09], [3.14, 0.085], [2.2, 0.09], [-2.2, 0.085]].forEach(([a, w], i) => pocket((W, l, up) => (u, v) => { const L = 0.095; return onHip(a, W, L)(u, (up * 2) / L + (v * l) / L); }, w, 0.095, i * 5 + 2, HIPS));
      [[1.2, 0.125, 0.3, 0.075], [-1.15, 0.13, -0.25, 0.08], [0.35, 0.27, 0.2, 0.08], [3.05, 0.14, 0.15, 0.09], [-2.7, 0.25, -0.2, 0.085], [-0.3, 0.13, 0.4, 0.07], [1.25, 0.28, -0.3, 0.075], [-1.25, 0.28, 0.2, 0.07]].forEach(([a, d, r, w], i) => out.push(sewn(onCape(a, d, w, w * 0.95, r), 0.006, C[(i * 3 + 2) % 8], CHEST, 3)));
      return out; },
  },
  // the usual clothes, dyed
  mara_teal: maraDye(0x2f8a86, 0x15434c, 0x2f8a86, 0x15343c, 0xf0a848, 0x3a4248),
  mara_plum: maraDye(0x7a3f70, 0xd98e9c, 0x54294f, 0x2c1a2e, 0xf4d4d4, 0x3c3340),
  mara_gold: maraDye(0xecb93a, 0x26211f, 0x2c2826, 0xb88a2c, 0xfaf4e6, 0x2c2826, 0.45, 0.36),
  wren_moss: wrenDye(0x64803c, 0xd2bc8a, 0xb8562c, 0x8a7448, 0x55492f),
  wren_ink: wrenDye(0x33477a, 0x93a8c6, 0xd08a3c, 0x6a7ea0, 0x38405a),
  odell_navy: odellDye(0x2f4a7c, 0x17233f, 0x1f2d4c, 0xecdfc0, 0x343a4a),
  odell_ivory: odellDye(0xe0d4b8, 0x6a3a2c, 0xd8ccb0, 0x5f8a80, 0x8a7458),
  ash_slate: ashDye(0x5a6c80, 0xd4dadc, 0x3c4a58, 0xf0c040, 0x3c4a58, 0x8a9aa6),
  ash_rose: ashDye(0xc25a6c, 0xf4e0d4, 0x8a3e50, 0xa83a54, 0x8a3e50, 0xe4a8a4),
  ash_mint: ashDye(0x74b89c, 0xf2ecd8, 0x2f7a6c, 0x2f8a7a, 0x2f7a6c, 0xb4d8c0),
};
