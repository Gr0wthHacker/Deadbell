/** Draws every character. One draw call per character mesh, skinned on the GPU from the bone texture. */
import { bytes } from "./bytes";
import * as THREE from "three";
import { dressOne } from "./dress";
import { bake, BONES, CLIPS, frameAt, PER_ROW, type Baked, type ClipName } from "./anim";

export interface PeoplePack { json: { meshes: Record<string, PeopleMesh> }; bin: ArrayBuffer }
export interface PeopleMesh { v: number; nv: number; i: number; ni: number; min: number[]; max: number[]; joints?: number[][]; h?: number; skin?: boolean }

export async function loadPeople(base: string): Promise<PeoplePack> {
  const [json, bin] = await Promise.all([fetch(base + ".json").then((r) => r.json()), bytes(base)]);
  return { json, bin };
}

export interface AddOpts {
  /** crossfade: blend 0 shows the main clip, 1 shows clipB */
  clipB?: ClipName; timeB?: number; blend?: number;
  /** upper body plays this clip while the legs keep the main one. twist turns the torso against the legs, radians */
  upper?: ClipName; timeU?: number; upperW?: number; twist?: number;
  scale?: number; tint?: number; flash?: number; burn?: number;
  /** always the lighter mesh */
  far?: boolean;
  /** 0 solid to 1 gone */
  fade?: number;
  /** tips the whole body about its feet, forward is positive, radians */
  pitch?: number;
  /** the outfit this Ringer wears, from outfits.ts. One that does not exist or is someone else's gives the usual look */
  wear?: string;
  /** above 0 flattens and widens, below 0 stretches */
  squash?: number;
}

const VERT_PARS = /* glsl */ `
uniform highp sampler2D uBones;
attribute vec4 aMat; attribute vec4 aJoint; attribute vec4 aWeight;
attribute vec4 iPos; attribute vec4 iAnim; attribute vec4 iUpper; attribute vec4 iFx; attribute vec3 iTint;
varying vec4 vSurf; varying vec3 vFx; varying vec3 vTintC; varying vec3 vRest;
void bRows(float fr, float b, out vec4 a, out vec4 c, out vec4 d) {
  int f = int(fr + 0.5); int y = f / ${PER_ROW}; int x = (f - y * ${PER_ROW}) * ${BONES * 3} + int(b + 0.5) * 3;
  a = texelFetch(uBones, ivec2(x, y), 0); c = texelFetch(uBones, ivec2(x + 1, y), 0); d = texelFetch(uBones, ivec2(x + 2, y), 0);
}
void bSkin(out vec4 R0, out vec4 R1, out vec4 R2) {
  R0 = R1 = R2 = vec4(0.0);
  for (int k = 0; k < 3; k++) {
    float w = aWeight[k]; if (w <= 0.0) continue;
    float b = floor(aJoint[k] + 0.5);
    vec4 a, c, d; bRows(iAnim.x, b, a, c, d);
    if (iAnim.z > 0.001) { vec4 a2, c2, d2; bRows(iAnim.y, b, a2, c2, d2); a = mix(a, a2, iAnim.z); c = mix(c, c2, iAnim.z); d = mix(d, d2, iAnim.z); }
    if (iUpper.y > 0.001 && b > 0.5 && b < 10.5) {
      vec4 a2, c2, d2; bRows(iUpper.x, b, a2, c2, d2);
      float t = iUpper.z * (b < 1.5 ? 0.5 : 1.0), cs = cos(t), sn = sin(t);
      vec4 ar = cs * a2 + sn * d2; d2 = -sn * a2 + cs * d2;
      a = mix(a, ar, iUpper.y); c = mix(c, c2, iUpper.y); d = mix(d, d2, iUpper.y);
    }
    R0 += w * a; R1 += w * c; R2 += w * d;
  }
}
vec4 gR0, gR1, gR2;
vec3 bPitch(vec3 p) { if (iUpper.w == 0.0) return p; float c = cos(iUpper.w), s = sin(iUpper.w); return vec3(p.x, c * p.y - s * p.z, s * p.y + c * p.z); }
vec3 bTurn(vec3 p) { float c = cos(iPos.w), s = sin(iPos.w); return vec3(c * p.x + s * p.z, p.y, -s * p.x + c * p.z); }
`;
const VERT_NORMAL = /* glsl */ `
bSkin(gR0, gR1, gR2);
vec3 objectNormal = bTurn(bPitch(normalize(vec3(dot(gR0.xyz, normal), dot(gR1.xyz, normal), dot(gR2.xyz, normal)))));
`;
const VERT_POS = /* glsl */ `
#ifndef HAS_SKIN_ROWS
bSkin(gR0, gR1, gR2);
#endif
vec4 bp = vec4(position, 1.0);
vec3 transformed = bTurn(bPitch(vec3(dot(gR0, bp), dot(gR1, bp), dot(gR2, bp)) * iAnim.w * vec3(1.0 + iFx.w * 0.6, 1.0 - iFx.w, 1.0 + iFx.w * 0.6))) + iPos.xyz;
vSurf = aMat; vFx = iFx.xyz; vTintC = iTint; vRest = position;
`;
const FRAG_PARS = /* glsl */ `
uniform float uTime; uniform vec3 uRim; uniform float uGlow;
varying vec4 vSurf; varying vec3 vFx; varying vec3 vTintC; varying vec3 vRest;
float bHash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float bNoise(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(bHash(i), bHash(i + vec3(1,0,0)), f.x), mix(bHash(i + vec3(0,1,0)), bHash(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(bHash(i + vec3(0,0,1)), bHash(i + vec3(1,0,1)), f.x), mix(bHash(i + vec3(0,1,1)), bHash(i + vec3(1,1,1)), f.x), f.y), f.z); }
`;

/** wraps one mesh's instance buffers */
class Batch {
  n = 0; /** for outfits: when it was last drawn, and the name it was made from */ used = 0; lo: Batch | null = null; mesh: THREE.Mesh; geo: THREE.InstancedBufferGeometry; cap: number;
  pos: Float32Array; anim: Float32Array; upper: Float32Array; fx: Float32Array; tint: Float32Array;
  attrs: THREE.InstancedBufferAttribute[];
  constructor(geo: THREE.InstancedBufferGeometry, mat: THREE.Material, depth: THREE.Material, dist: THREE.Material, cap: number) {
    this.geo = geo; this.cap = cap;
    this.pos = new Float32Array(cap * 4); this.anim = new Float32Array(cap * 4); this.upper = new Float32Array(cap * 4); this.fx = new Float32Array(cap * 4); this.tint = new Float32Array(cap * 3);
    this.attrs = [["iPos", this.pos, 4], ["iAnim", this.anim, 4], ["iUpper", this.upper, 4], ["iFx", this.fx, 4], ["iTint", this.tint, 3]].map(([k, a, s]) => {
      const at = new THREE.InstancedBufferAttribute(a as Float32Array, s as number); at.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(k as string, at); return at;
    });
    geo.instanceCount = 0;
    this.mesh = new THREE.Mesh(geo, mat);
    this.mesh.customDepthMaterial = depth; this.mesh.customDistanceMaterial = dist;
    this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.frustumCulled = false; this.mesh.visible = false;
  }
}

export interface CrowdOptions {
  /** cheaper lighting for slow phones */
  low?: boolean; half?: boolean;
  /** the lighter meshes cast no shadow */
  flatFar?: boolean;
  /** extra shader work added by the scene, such as fog of war */
  onCompile?: (s: THREE.WebGLProgramParametersWithUniforms) => void;
  /** meshes that can only appear a few times (Ringers, bosses) */
  few?: string[];
}
const FEW = ["mara", "wren", "odell", "ash", "survivor_a", "survivor_b", "sexton", "haulback", "choir", "lamplighter", "marked", "dog"];
const WARM = new Set(["mara", "wren", "odell", "ash", "survivor_a", "survivor_b", "dog"]);

export class Crowd {
  baked: Baked; private batches = new Map<string, Batch>(); private order: Batch[] = [];
  private uTime = { value: 0 }; private joints: Record<string, number[][]> = {}; private grips: Record<string, THREE.Matrix4[]> = {};
  group = new THREE.Group();
  /** common foes further than this from the focus point use their lighter mesh. 0 = always lighter */
  lodDist = 8; focusX = 0; focusZ = 0;
  private c = new THREE.Color(); private turn = 0; /** meshes of worn outfits, by id. null: there is no such outfit */ private worn = new Map<string, Batch | null>(); private flatFar = false;

  constructor(scene: THREE.Object3D, private pack: PeoplePack, max = 220, opts: CrowdOptions = {}) {
    const defs: Record<string, { joints: number[][]; lie: number }> = {};
    for (const k in pack.json.meshes) { if (k.endsWith("_lo")) continue; const m = pack.json.meshes[k]; if (m.joints) { this.joints[k] = m.joints; defs[k] = { joints: m.joints, lie: Math.min(0.6, Math.max(0.12, (m.max[2] - m.min[2]) * 0.3)) }; } }
    this.baked = bake(defs, opts.half ?? true);
    this.flatFar = !!opts.flatFar; const few = new Set(opts.few ?? FEW);
    for (const k in defs) {
      const m = pack.json.meshes[k], warm = WARM.has(k);
      const mats = this.materials(warm, opts);
      const b = new Batch(geometry(m, pack.bin), mats[0], mats[1], mats[2], few.has(k) ? 12 : max);
      b.mesh.name = k; this.batches.set(k, b); this.order.push(b); this.group.add(b.mesh);
      const l = pack.json.meshes[k + "_lo"];
      if (l) { b.lo = new Batch(geometry(l, pack.bin), mats[0], mats[1], mats[2], max); b.lo.mesh.name = k + "_lo"; if (opts.flatFar) b.lo.mesh.castShadow = false; this.order.push(b.lo); this.group.add(b.lo.mesh); }
    }
    if (opts.low) this.lodDist = 0;
    scene.add(this.group);
  }

  private materials(warm: boolean, opts: CrowdOptions): THREE.Material[] {
    const uniforms = { uBones: { value: this.baked.tex }, uTime: this.uTime, uRim: { value: new THREE.Color(warm ? 0xffb066 : 0x4f7d86).multiplyScalar(warm ? 0.55 : 0.5) }, uGlow: { value: 1.15 } };
    const main = opts.low ? new THREE.MeshLambertMaterial() : new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 });
    main.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, uniforms);
      s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n#define HAS_SKIN_ROWS\nattribute vec4 aCol; varying vec3 vCol;\n" + VERT_PARS)
        .replace("#include <beginnormal_vertex>", VERT_NORMAL)
        .replace("#include <begin_vertex>", VERT_POS + "\nvCol = pow(aCol.rgb, vec3(2.2));");
      s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vCol;\n" + FRAG_PARS)
        .replace("#include <color_fragment>", `
  float bn = bNoise(vRest * 26.0);
  if (vFx.z > 0.0 && bn * 0.7 + bHash(floor(vRest * 90.0)) * 0.3 < vFx.z * 1.02) discard;
  diffuseColor.rgb = vCol * mix(vec3(1.0), vTintC, vSurf.w);
  diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 0.22, vFx.y * 0.8);
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.0, 0.94, 0.86), vFx.x * 0.75);`)
        .replace("#include <roughnessmap_fragment>", "float roughnessFactor = vSurf.x;")
        .replace("#include <metalnessmap_fragment>", "float metalnessFactor = vSurf.y;")
        .replace("#include <emissivemap_fragment>", `
  totalEmissiveRadiance += vCol * vSurf.z * uGlow * (1.0 - vFx.z);
  totalEmissiveRadiance += vec3(1.0, 0.9, 0.74) * vFx.x * 0.16;
  if (vFx.y > 0.0) { float fl = bNoise(vec3(vRest.x * 15.0, vRest.y * 7.0 - uTime * 6.0, vRest.z * 15.0)) * 0.75 + (1.0 - saturate(vRest.y * 0.55)) * 0.3; totalEmissiveRadiance += vFx.y * mix(vec3(0.75, 0.07, 0.0), vec3(1.0, 0.42, 0.05), smoothstep(0.6, 0.95, fl)) * smoothstep(0.42, 0.85, fl) * 1.4; }
  { float rf = 1.0 - saturate(dot(normal, normalize(vViewPosition))); totalEmissiveRadiance += uRim * rf * rf * rf * (0.35 + 0.65 * saturate(normal.y)); }`);
      opts.onCompile?.(s);
    };
    main.customProgramCacheKey = () => "crowd" + (opts.low ? "L" : "S") + (opts.onCompile ? "x" : "");
    const shadow = (m: THREE.Material) => {
      m.onBeforeCompile = (s) => {
        Object.assign(s.uniforms, uniforms);
        s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + VERT_PARS).replace("#include <begin_vertex>", VERT_POS);
        s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + FRAG_PARS).replace("#include <map_fragment>", "if (vFx.z > 0.0 && bNoise(vRest * 26.0) * 0.7 + bHash(floor(vRest * 90.0)) * 0.3 < vFx.z * 1.02) discard;");
      };
      m.customProgramCacheKey = () => "crowdshadow";
      return m;
    };
    return [main, shadow(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking })), shadow(new THREE.MeshDistanceMaterial())];
  }

  names() { return [...this.batches.keys()]; }
  has(name: string) { return this.batches.has(name); }
  height(name: string) { return this.joints[name]?.[4][1] ?? 1.6; }
  /** seconds one pass of a clip takes for this mesh */
  dur(name: string, clip: ClipName) { return this.baked.tracks[name]?.[clip]?.dur ?? CLIPS[clip].dur; }

  /** The mesh of a Ringer in an outfit. Built the first time it is asked for: a few milliseconds, no new shader. Past KEEP of them, those not drawn for a while are let go. */
  private outfit(name: string, id: string): Batch | null {
    const hit = this.worn.get(id); if (hit !== undefined) return hit && hit.mesh.name.startsWith(name + "_") ? hit : null;
    const base = this.batches.get(name); if (!base || !id.startsWith(name + "_")) return null; let b: Batch | null = null;
    try {
      const make = (lo: boolean, like: Batch) => { const d = dressOne(this.pack, id, lo); if (!d) return null; const m = like.mesh, q = new Batch(geometry(d.m, d.bin), m.material as THREE.Material, m.customDepthMaterial!, m.customDistanceMaterial!, 12); q.mesh.name = id; q.mesh.castShadow = m.castShadow; this.order.push(q); this.group.add(q.mesh); return q; };
      b = make(false, base); if (b && base.lo) b.lo = make(true, base.lo);
    } catch (e) { console.error("outfit", id, e); }
    this.worn.set(id, b); if (b) { b.used = this.turn; this.tidy(); } return b;
  }
  private tidy() { const L = [...this.worn].filter(([, b]) => b && b.used < this.turn - 120).sort((a, b) => a[1]!.used - b[1]!.used); let n = [...this.worn.values()].filter(Boolean).length; for (const [id, b] of L) { if (n-- <= KEEP) break; for (const q of [b!, b!.lo]) if (q) { q.mesh.removeFromParent(); q.geo.dispose(); this.order.splice(this.order.indexOf(q), 1); } this.worn.delete(id); } }
  /** makes an outfit's mesh ahead of time. True when this Ringer can wear it */
  ready(name: string, id: string | undefined): boolean { return !!id && !!this.outfit(name, id); }
  /** how many outfits are held in memory */
  get outfits(): number { let n = 0; for (const b of this.worn.values()) if (b) n++; return n; }

  begin(time = 0) { this.uTime.value = time; this.turn++; for (const b of this.order) b.n = 0; }
  add(name: string, x: number, y: number, z: number, yaw: number, clip: ClipName, time: number, o?: AddOpts) {
    let b = this.batches.get(name); if (!b) return; if (o?.wear) { const w = this.outfit(name, o.wear); if (w) { b = w; b.used = this.turn; } }
    if (b.lo) { const dx = x - this.focusX, dz = z - this.focusZ; if (o?.far || dx * dx + dz * dz >= this.lodDist * this.lodDist) b = b.lo; }
    if (b.n >= b.cap) return;
    const t = this.baked.tracks[name], i = b.n++, k = i * 4;
    b.pos[k] = x; b.pos[k + 1] = y; b.pos[k + 2] = z; b.pos[k + 3] = yaw;
    b.anim[k] = frameAt(t[clip]!, time); b.anim[k + 1] = 0; b.anim[k + 2] = 0; b.anim[k + 3] = 1;
    b.upper[k + 1] = b.upper[k + 3] = 0; b.fx[k] = b.fx[k + 1] = b.fx[k + 2] = b.fx[k + 3] = 0; b.tint[i * 3] = b.tint[i * 3 + 1] = b.tint[i * 3 + 2] = 1;
    if (!o) return;
    if (o.clipB && o.blend) { b.anim[k + 1] = frameAt(t[o.clipB]!, o.timeB ?? 0); b.anim[k + 2] = o.blend; }
    if (o.scale) b.anim[k + 3] = o.scale;
    if (o.upper) { b.upper[k] = frameAt(t[o.upper]!, o.timeU ?? 0); b.upper[k + 1] = o.upperW ?? 1; b.upper[k + 2] = o.twist ?? 0; }
    if (o.flash) b.fx[k] = o.flash; if (o.burn) b.fx[k + 1] = o.burn; if (o.fade) b.fx[k + 2] = o.fade; if (o.pitch) b.upper[k + 3] = o.pitch; if (o.squash) b.fx[k + 3] = o.squash;
    if (o.tint !== undefined) { const c = this.c.setHex(o.tint); b.tint[i * 3] = c.r; b.tint[i * 3 + 1] = c.g; b.tint[i * 3 + 2] = c.b; }
  }
  end() {
    for (const b of this.order) {
      b.geo.instanceCount = b.n; b.mesh.visible = b.n > 0; if (!b.n) continue;
      for (const a of b.attrs) { a.clearUpdateRanges(); a.addUpdateRange(0, b.n * a.itemSize); a.needsUpdate = true; }
    }
  }

  /** Where a held object goes, in the character's own space (before yaw and position).
   *  In the aim clip it is level and points straight ahead. Otherwise its +Z points along the forearm and +Y is the back of the hand when the arm is raised.
   *  twist must match the twist given to add() when the clip is played as an upper body clip. */
  handMatrix(name: string, clip: ClipName, time: number, bone = 10, out = new THREE.Matrix4(), twist = 0): THREE.Matrix4 {
    const t = this.baked.tracks[name]?.[clip]; if (!t) return out.identity();
    const d = this.baked.data, o = (frameAt(t, time) * BONES + bone) * 12;
    out.set(d[o], d[o + 1], d[o + 2], d[o + 3], d[o + 4], d[o + 5], d[o + 6], d[o + 7], d[o + 8], d[o + 9], d[o + 10], d[o + 11], 0, 0, 0, 1);
    out.multiply(this.grip(name, bone));
    if (clip === "aim") { const e = out.elements, x = e[12], y = e[13], z = e[14]; out.makeTranslation(x, y, z); } // held level, pointing dead ahead
    return twist ? out.premultiply(TW.makeRotationY(twist)) : out;
  }
  private grip(name: string, bone: number): THREE.Matrix4 {
    const g = (this.grips[name] ??= []); if (g[bone]) return g[bone];
    const J = this.joints[name], h = new THREE.Vector3(...(J[bone] as [number, number, number])), e = new THREE.Vector3(...(J[Math.max(0, bone - 1)] as [number, number, number]));
    const z = h.clone().sub(e).normalize(), y = new THREE.Vector3(0, 0, 1).addScaledVector(z, -z.z).normalize(), x = y.clone().cross(z);
    return (g[bone] = new THREE.Matrix4().makeBasis(x, y, z).setPosition(h.addScaledVector(z, 0.06)));
  }
  dispose() { for (const b of this.order) { b.geo.dispose(); (b.mesh.material as THREE.Material).dispose(); } this.baked.tex.dispose(); this.group.removeFromParent(); }
}
const TW = new THREE.Matrix4(), /** outfits kept at once by one crowd */ KEEP = 6;

function geometry(m: PeopleMesh, bin: ArrayBuffer): THREE.InstancedBufferGeometry {
  const g = new THREE.InstancedBufferGeometry(), n = m.nv;
  const q = new Uint16Array(bin, m.v, n * 4), p = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) for (let a = 0; a < 3; a++) p[i * 3 + a] = m.min[a] + (q[i * 4 + a] / 65535) * (m.max[a] - m.min[a]);
  let o = m.v + n * 8;
  const next = () => { const r = o; o += n * 4; return r; };
  g.setAttribute("position", new THREE.BufferAttribute(p, 3));
  g.setAttribute("normal", new THREE.BufferAttribute(new Int8Array(bin, next(), n * 4), 4, true));
  g.setAttribute("aCol", new THREE.BufferAttribute(new Uint8Array(bin, next(), n * 4), 4, true));
  g.setAttribute("aMat", new THREE.BufferAttribute(new Uint8Array(bin, next(), n * 4), 4, true));
  g.setAttribute("aJoint", new THREE.BufferAttribute(new Uint8Array(bin, next(), n * 4), 4, false));
  g.setAttribute("aWeight", new THREE.BufferAttribute(new Uint8Array(bin, next(), n * 4), 4, true));
  g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin, m.i, m.ni), 1));
  return g;
}
