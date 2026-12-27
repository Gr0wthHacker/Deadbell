/** Turns the simulation into pictures. Reads the sim, never changes it. */
import * as THREE from "three";
import type { Ev, FoeE, Sim } from "../core/sim";
import { St } from "../core/sim";
import { BELLS, WEAPONS } from "../core/data";
import type { ClipName } from "./anim";
import { Crowd, type AddOpts, type PeoplePack } from "./crowd";
import { Fx, Glows } from "./fx";
import { kitMaterial, kitUniforms, type Pack } from "./pack";
import { buildWorld, type World } from "./world";
import type { Canvasish } from "./ground";

export interface Quality { shadows: 0 | 1 | 2; lights: number; ppm: number; particles: number; low: boolean; dpr: number }
export const QUALITY: Record<"low" | "medium" | "high", Quality> = {
  low: { shadows: 0, lights: 2, ppm: 16, particles: 0.5, low: true, dpr: 1 },
  medium: { shadows: 1, lights: 4, ppm: 22, particles: 0.8, low: false, dpr: 1.5 },
  high: { shadows: 2, lights: 6, ppm: 26, particles: 1, low: false, dpr: 2 },
};
interface Env { hemi: [number, number, number]; sun: [number, number]; dir: [number, number, number]; fog: number; exp: number; glow: number; lan: number }
/** dusk, night, gray dawn, deep night */
const TIMES: Env[] = [
  { hemi: [0x8fb4c8, 0x4a4038, 1.25], sun: [0xffb27a, 2.5], dir: [-7, 9, 5], fog: 0x3d4a52, exp: 1.12, glow: 1.25, lan: 7 },
  { hemi: [0x6d92b8, 0x2c3038, 1.05], sun: [0x9cc4f0, 1.45], dir: [6, 11, 4], fog: 0x1c2a36, exp: 1.18, glow: 1.4, lan: 13 },
  { hemi: [0xb4c4c8, 0x585248, 1.55], sun: [0xf0e4d0, 1.9], dir: [-5, 12, 6], fog: 0x7a8688, exp: 1.02, glow: 1.0, lan: 3 },
  { hemi: [0x4c6c92, 0x22262e, 0.8], sun: [0x86acdc, 0.95], dir: [7, 10, 3], fog: 0x121b24, exp: 1.25, glow: 1.5, lan: 18 },
];
const LAMP = [0xffc478, 0xff8a3a, 0xd8ecff, 0xff5a48];
const FTINT = [0xa9b4ba, 0xb8a48e, 0x8f9f88, 0xa88f96, 0x8c98a6, 0xb0a87e, 0x9aa89c];
const APRON: Record<string, number> = { oldtown: 0x34302c, rows: 0x2c3a24, port: 0x203844, switchyard: 0x3c3832, pinewood: 0x22301e, galleria: 0x24282c };
const HEAD: Record<string, number> = { low: 0.45, slab: 1.75, gob: 1.6, dog: 0.7, sexton: 2.5, haulback: 2.1, choir: 2, lamplighter: 2.4, marked: 1.85 };
const yaw = (a: number) => Math.PI / 2 - a;

/** A small set of moving copies of one kit model. */
class Dyn {
  n = 0; mesh: THREE.InstancedMesh; private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(); private p = new THREE.Vector3(); private s = new THREE.Vector3(); private c = new THREE.Color();
  constructor(g: THREE.BufferGeometry, mat: THREE.Material, max: number, scene: THREE.Object3D, tint: boolean) { this.mesh = new THREE.InstancedMesh(g, mat, max); this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.count = 0; if (tint) this.mesh.setColorAt(0, new THREE.Color(1, 1, 1)); scene.add(this.mesh); }
  add(x: number, y: number, z: number, ry = 0, s = 1, rx = 0, rz = 0, tint?: number) { if (this.n >= this.mesh.instanceMatrix.count) return; this.m.compose(this.p.set(x, y, z), this.q.setFromEuler(this.e.set(rx, ry, rz, "YXZ")), this.s.set(s, s, s)); this.mesh.setMatrixAt(this.n, this.m); if (tint !== undefined) this.mesh.setColorAt(this.n, this.c.setHex(tint)); this.n++; }
  mat(m: THREE.Matrix4) { if (this.n >= this.mesh.instanceMatrix.count) return; this.mesh.setMatrixAt(this.n++, m); }
  end() { this.mesh.count = this.n; this.mesh.visible = this.n > 0; if (this.n) { this.mesh.instanceMatrix.needsUpdate = true; if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true; } this.n = 0; }
}
interface Vis { ph: number; st: number; at: number; yaw: number; seen: number }
interface Body { k: string; x: number; y: number; yaw: number; t: number; tint: number; s: number; burn: boolean; clip: ClipName; low: boolean }

export class View {
  scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(40, 1, 0.5, 140); crowd: Crowd; fx: Fx; glows: Glows; world: World | null = null; q: Quality;
  private hemi = new THREE.HemisphereLight(); private sun = new THREE.DirectionalLight(); private rim = new THREE.DirectionalLight(0x86b8d8, 0.7); private lantern = new THREE.PointLight(0xffc890, 8, 11, 1.7); private pool: THREE.PointLight[] = []; private fog = new THREE.Fog(0, 20, 60);
  private dyn = new Map<string, Dyn>(); private mat: THREE.MeshStandardMaterial; private vis = new Map<number, Vis>(); private bodies: Body[] = []; private t = 0; private env = TIMES[0]; private shake = 0; private shakeA = 0; private zoom = 1; private vx = 0; private vz = 0; private cx = 0; private cz = 0; private lightT = 0; private roofA = new Map<number, number>(); private frame = 0;
  private wm = new THREE.Matrix4(); private hm = new THREE.Matrix4(); private pUp = { clip: "" as string, at: -9 }; private pYaw = 0; private rain: THREE.LineSegments | null = null; private trails = 0; private flashT = 0; shakeOn = 1; private boom = 0; private pend: { at: number; f: () => void }[] = []; private water: THREE.Mesh | null = null; private puddle: THREE.Mesh[] = []; private danger = new Map<object, boolean>();
  width = 1; height = 1; private halo: THREE.Mesh; private apron: THREE.Mesh | null = null; private arrow: THREE.Mesh; private reticle: THREE.Mesh; guide: number | null = null; aim: { x: number; y: number; r: number } | null = null;

  constructor(public r: THREE.WebGLRenderer, private kit: Pack, people: PeoplePack, quality: Quality, private canvas: { make: (w: number, h: number) => Canvasish; tex: (c: Canvasish) => THREE.Texture }) {
    this.q = quality; r.toneMapping = THREE.ACESFilmicToneMapping; r.shadowMap.enabled = quality.shadows > 0; r.shadowMap.type = THREE.PCFShadowMap;
    this.scene.fog = this.fog; this.scene.add(this.hemi, this.sun, this.sun.target, this.rim, this.lantern); this.rim.position.set(-4, 5, -9);
    this.sun.castShadow = quality.shadows > 0; const sz = quality.shadows > 1 ? 2048 : 1024; this.sun.shadow.mapSize.set(sz, sz); Object.assign(this.sun.shadow.camera, { left: -15, right: 15, top: 17, bottom: -17, near: 1, far: 50 }); this.sun.shadow.normalBias = 0.035; this.sun.shadow.bias = -0.0004;
    for (let i = 0; i < quality.lights; i++) { const l = new THREE.PointLight(0xffc478, 0, 12, 1.6); this.pool.push(l); this.scene.add(l); }
    this.crowd = new Crowd(this.scene, people, 230, { low: quality.low }); this.fx = new Fx(this.scene, quality.particles); this.glows = new Glows(this.scene, 260); this.halo = new THREE.Mesh(new THREE.RingGeometry(0.46, 0.54, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffe2a8, transparent: true, opacity: 0.75, depthTest: false, depthWrite: false })); this.halo.renderOrder = 5; this.scene.add(this.halo);
    { const sh = new THREE.Shape(); sh.moveTo(0.5, 0); sh.lineTo(-0.1, 0.42); sh.lineTo(0.06, 0); sh.lineTo(-0.1, -0.42); sh.closePath(); const flat = (c: number, o: number) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false, transparent: true, opacity: o, depthTest: false, depthWrite: false, side: THREE.DoubleSide }); this.arrow = new THREE.Mesh(new THREE.ShapeGeometry(sh).rotateX(-Math.PI / 2), flat(0xffab2e, 1)); this.arrow.renderOrder = 7; this.reticle = new THREE.Mesh(new THREE.RingGeometry(0.86, 1, 48).rotateX(-Math.PI / 2), flat(0xffe2a8, 0.9)); this.reticle.renderOrder = 7; this.arrow.visible = this.reticle.visible = false; this.scene.add(this.arrow, this.reticle); } this.mat = kitMaterial({ key: "dyn", fade: false }); kitUniforms.uFade.value = 1; kitUniforms.uFadeR.value = 1.7;
  }
  private d(name: string, max = 24): Dyn { let q = this.dyn.get(name); if (!q) { q = new Dyn(this.kit.geometry(name), this.mat, max, this.scene, /^(car|container|crane_load|banner)/.test(name)); this.dyn.set(name, q); } return q; }
  resize(w: number, h: number) {
    this.width = w; this.height = h; this.cam.aspect = w / h; this.cam.updateProjectionMatrix();
  }
  /** how far back the camera sits: at least 12.4 m across in portrait, 13 m deep in landscape */
  private dist() { const t = Math.tan((this.cam.fov * Math.PI) / 360); return Math.max(11.3 / (2 * t * this.cam.aspect), 12.6 / (2 * t)) * this.zoom; }
  setZone(s: Sim) {
    this.world?.dispose(); this.vis.clear(); this.bodies = []; this.fx.clear(); this.roofA.clear(); this.pend = []; for (const p of this.puddle) p.removeFromParent(); this.puddle = []; this.rain?.removeFromParent(); this.rain = null; this.water?.removeFromParent();
    this.world = buildWorld(s.zone, this.kit, { makeCanvas: this.canvas.make, toTexture: this.canvas.tex, ppm: this.q.ppm, low: this.q.low }); this.scene.add(this.world.group);
    const e = (this.env = TIMES[s.zone.spec.biome === "galleria" ? (s.zone.spec.time === 2 ? 0 : 1) : s.zone.spec.time]); this.hemi.color.setHex(e.hemi[0]); this.hemi.groundColor.setHex(e.hemi[1]); this.hemi.intensity = e.hemi[2]; this.sun.color.setHex(e.sun[0]); this.sun.intensity = e.sun[1] * (s.zone.spec.biome === "galleria" ? 0.75 : 1); this.r.toneMappingExposure = e.exp; kitUniforms.uGlow.value = e.glow; this.lantern.intensity = e.lan;
    if (s.on("blackout")) { this.hemi.intensity *= 0.42; this.sun.intensity *= 0.3; this.lantern.intensity = 26; this.lantern.distance = 14; } else this.lantern.distance = 11;
    const fg = new THREE.Color(e.fog); if (s.on("spores")) fg.lerp(new THREE.Color(0x6a7a3a), 0.35); if (s.on("whiteout")) fg.lerp(new THREE.Color(0xc4d0d6), 0.55); this.fog.color.copy(fg); this.scene.background = fg.clone().multiplyScalar(0.8);
    for (const h of s.haz) if (h.k === "cable") { const m = new THREE.Mesh(new THREE.CircleGeometry(s.on("downpour") ? 3.3 : 2.5, 40).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x24465a, roughness: 0.06, metalness: 0.5, transparent: true, opacity: 0.62, depthWrite: false })); const p = m.geometry.attributes.position; for (let i = 1; i < p.count; i++) { const g0 = (i / (p.count - 1)) * Math.PI * 2, k = 0.86 + 0.1 * Math.sin(g0 * 3 + h.i) + 0.06 * Math.sin(g0 * 5 + h.i * 2.3); p.setXYZ(i, p.getX(i) * k, 0, p.getZ(i) * k); } p.setXYZ(p.count - 1, p.getX(1), 0, p.getZ(1)); m.position.set(h.x, 0.025, h.y); m.renderOrder = 1; m.receiveShadow = true; this.scene.add(m); this.puddle.push(m); }
    if (s.on("downpour") || s.on("whiteout")) { const n = this.q.low ? 260 : 620, a = new Float32Array(n * 6), snow = s.on("whiteout"); for (let i = 0; i < n; i++) { const x = Math.random() * 26 - 13, y = Math.random() * 13, z = Math.random() * 30 - 15, L = snow ? 0.05 : 0.55; a.set([x, y, z, x + (snow ? 0.05 : 0.06), y + L, z], i * 6); } const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(a, 3)); this.rain = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: snow ? 0xf0f6fa : 0x9fc0d4, transparent: true, opacity: snow ? 0.85 : 0.34 })); this.rain.frustumCulled = false; this.scene.add(this.rain); }
    { const c = APRON[s.zone.spec.biome] ?? 0x3a3a38; if (!this.apron) { this.apron = new THREE.Mesh(new THREE.PlaneGeometry(400, 400).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ roughness: 1 })); this.apron.position.y = -0.06; this.apron.receiveShadow = true; this.scene.add(this.apron); } (this.apron.material as THREE.MeshStandardMaterial).color.setHex(c); }
    this.cx = s.x; this.cz = s.y; this.zoom = 1; this.shake = 0; this.pYaw = yaw(s.face);
  }
  private later(sec: number, f: () => void) { this.pend.push({ at: this.t + sec, f }); }
  addShake(v: number) { this.shake = Math.min(1, this.shake + v * this.shakeOn); }
  /** screen position of a point on the ground, in CSS pixels */
  project(x: number, y: number, h = 0): { x: number; y: number; ok: boolean } { const v = new THREE.Vector3(x, h, y).project(this.cam); return { x: (v.x * 0.5 + 0.5) * this.width, y: (-v.y * 0.5 + 0.5) * this.height, ok: v.z < 1 }; }

  // ================================================================ things that happened
  consume(evs: Ev[], s: Sim) {
    const fx = this.fx;
    for (const e of evs) {
      const x = e.x ?? 0, z = e.y ?? 0;
      switch (e.t) {
        case "fire": {
          const a = e.a ?? 0, dx = Math.cos(a), dz = Math.sin(a), mx = x + dx * 0.95, mz = z + dz * 0.95; this.pUp = { clip: "aim", at: this.t }; this.flashT = 0.07;
          if (e.k === "burner") { for (let i = 0; i < 3; i++) fx.p(mx, 0.95, mz, dx * 11 + (Math.random() - 0.5) * 3, 0.5, dz * 11 + (Math.random() - 0.5) * 3, -1.5, i ? 0xff8a2a : 0xffd070, 0.8, 0.12, 0.62, 0.42, 1, 1.2); break; }
          fx.burst(mx, 1, mz, e.k === "scattergun" ? 12 : 5, e.k === "scattergun" ? 9 : 5, 0xffd48a, { ang: a, cone: e.k === "scattergun" ? 0.9 : 0.5, up: 0.4, g: 2, s0: 0.09, life: 0.14 }); fx.p(mx, 1, mz, dx, 0, dz, 0, 0xffe0a0, 1, e.k === "scattergun" ? 0.55 : 0.32, 0.1, 0.07); fx.p(mx, 1, mz, dx * 1.4, 0.7, dz * 1.4, 0, 0xb0b0b0, 0.22, 0.1, 0.42, 0.6, 0);
          if (e.r) fx.ring(x, z, 0.4, e.r, 0xf2c27a, 0.55, e.r > 12 ? 0.34 : 0.22); this.addShake(e.k === "scattergun" ? 0.2 : e.k === "thumper" ? 0.16 : e.k === "nailer" ? 0.02 : 0.05); break;
        }
        case "allyfire": { const a = e.a!, r = e.r!; fx.beam(x + Math.cos(a) * 0.7, 1, z + Math.sin(a) * 0.7, x + Math.cos(a) * r, 0.9, z + Math.sin(a) * r, 0.05, 0xffe0a0, 0.12); break; }
        case "step": if (e.n === 2) { fx.ring(x, z, 0.3, e.r!, 0xb8d0d0, 0.5, 0.12); fx.p(x, 0.08, z, 0, 0.5, 0, 0, 0xa09888, 0.22, 0.1, 0.34, 0.5, 0); } break;
        case "dash": fx.ring(x, z, 0.4, 3, 0xe8f0f0, 0.35, 0.4); fx.burst(x, 0.2, z, 9, 4, 0xb0a898, { add: 0, a: 0.3, s0: 0.14, s1: 0.5, life: 0.5, up: 0.4, g: 0 }); break;
        case "ring": { const c = e.k === "siren" ? 0xff6a4a : e.k === "musicbox" ? 0x8fd8c8 : 0xffc46a; fx.ring(x, z, 0.5, e.r!, c, 1.1, 0.9); this.later(0.25, () => fx.ring(x, z, 0.5, e.r!, c, 1.1, 0.5)); fx.burst(x, 0.4, z, 12, 5, c, { life: 0.5 }); break; }
        case "bellend": fx.burst(x, 0.3, z, 8, 3, 0xc89a5a, { add: 0, a: 0.8, s0: 0.06, s1: 0.05 }); break;
        case "clang": fx.ring(x, z, 0.4, e.r!, 0xffe6b0, 0.4, 1); this.addShake(0.12); break;
        case "bigring": fx.ring(x, z, 1, 30, 0xffb45a, 1.8, 0.8); this.later(0.5, () => fx.ring(x, z, 1, 30, 0xffb45a, 1.8, 0.5)); this.addShake(0.15); break;
        case "hit": if (e.k === "shot" || e.k === "blade" || e.k === "hazard" || e.k === "blast") { fx.burst(x, 0.95, z, e.k === "shot" ? 3 : 5, 2.6, 0x6c8a3a, { add: 0, a: 0.9, s0: 0.09, s1: 0.03, up: 1.6, g: 9, life: 0.4 }); } else if (e.k === "volt") fx.burst(x, 1, z, 3, 2.5, 0x9fe0ff, { s0: 0.07, life: 0.22 }); break;
        case "clank": fx.burst(x, 1.1, z, 4, 4, 0xffe0a0, { s0: 0.05, life: 0.2 }); break;
        case "kill": this.onKill(e, s); break;
        case "takedown": fx.burst(x, 1.1, z, 9, 2.6, 0x7c9a44, { add: 0, a: 0.9, s0: 0.1, s1: 0.04, up: 2, g: 9 }); this.pUp = { clip: "takedown", at: this.t }; fx.ring(x, z, 0.3, 1.5, 0xe8dcc0, 0.3, 0.6); break;
        case "throw": this.pUp = { clip: "throw", at: this.t }; break;
        case "blast": {
          const r = e.r!, big = e.k === "drum" || e.k === "car"; this.addShake(big ? 0.75 : 0.45); this.boom = 1; fx.ring(x, z, 0.5, r * 1.15, 0xffd08a, 0.42, 1); fx.p(x, 0.9, z, 0, 0.5, 0, 0, 0xfff0c8, 1, r * 0.35, r * 0.75, 0.16);
          const n = Math.round((big ? 34 : 20) * this.q.particles); for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, d = Math.random() * r * 0.4, v = 3 + Math.random() * r * 1.5; fx.p(x + Math.cos(a) * d, 0.4 + Math.random(), z + Math.sin(a) * d, Math.cos(a) * v, 1 + Math.random() * 4, Math.sin(a) * v, 1, i % 3 ? 0xff8428 : 0xffc85a, 0.95, 0.32 + Math.random() * 0.3, 0.9 + Math.random() * 0.7, 0.35 + Math.random() * 0.35, 1, 3.2); }
          for (let i = 0; i < n * 0.8; i++) { const a = Math.random() * 6.28, v = Math.random() * r * 0.9; fx.p(x, 0.6, z, Math.cos(a) * v, 1.3 + Math.random() * 2, Math.sin(a) * v, -0.4, 0x57504a, 0.3, 0.4, 1.4 + Math.random(), 0.9 + Math.random() * 0.9, 0, 2.2, 0.1 + Math.random() * 0.15); }
          fx.burst(x, 0.6, z, Math.round(14 * this.q.particles), r * 2.6, 0xffb060, { s0: 0.07, s1: 0.02, up: 6, g: 14, life: 0.8, drag: 0.6 }); fx.stain(x, z, r * 0.56, 0x2e2620, 0.42, 70); break;
        }
        case "acid": fx.ring(x, z, 0.3, e.r!, 0xb8e04a, 0.4, 1); fx.burst(x, 0.7, z, 22, 6, 0x9ac83a, { add: 0, a: 0.85, s0: 0.17, s1: 0.06, up: 3, g: 10 }); fx.burst(x, 0.7, z, 9, 3, 0xc8f060, { s0: 0.3, s1: 0.7, life: 0.35 }); fx.stain(x, z, 1.7, 0x5c7a1e, 0.6, 40); this.addShake(0.18); break;
        case "zap": for (let i = 0; i < 5; i++) { const a = Math.random() * 6.28, b = Math.random() * 6.28, r = (e.r ?? 2.4) * 0.9; fx.beam(x + Math.cos(a) * r * Math.random(), 0.1, z + Math.sin(a) * r * Math.random(), x + Math.cos(b) * r, 0.12, z + Math.sin(b) * r, 0.22, 0x8fdcff, 0.2, 1, 1); } fx.ring(x, z, 0.4, e.r ?? 2.4, 0x7fd0ff, 0.25, 0.5); break;
        case "arc": fx.beam(x, 1, z, e.a!, 1, e.r!, 0.3, 0x9fe4ff, 0.2, 1, 1); fx.beam(x, 1, z, e.a!, 1, e.r!, 0.16, 0xffffff, 0.12, 1, 1); fx.burst(e.a!, 1, e.r!, 5, 3, 0xaee8ff, { s0: 0.08, life: 0.25 }); break;
        case "bolt": fx.beam(x + 1, 13, z - 1, x, 0, z, 0.6, 0xc8f0ff, 0.28, 1, 1); fx.beam(x + 1, 13, z - 1, x, 0, z, 0.25, 0xffffff, 0.2, 1, 1); fx.ring(x, z, 0.3, 2.4, 0xaee8ff, 0.35, 1); fx.stain(x, z, 0.8, 0x15181c, 0.6, 30); this.addShake(0.2); break;
        case "burst": case "whoosh": for (let i = 0; i < 26; i++) { const a = Math.random() * 6.28, v = 2 + Math.random() * 6; fx.p(x, 0.3, z, Math.cos(a) * v, 1 + Math.random() * 3, Math.sin(a) * v, -1, i % 3 ? 0xff7a20 : 0xffc050, 0.9, 0.3, 0.9, 0.5, 1, 3); } this.addShake(0.2); break;
        case "crash": this.addShake(0.85); fx.ring(x, z, 0.5, 4.5, 0xe0d8c8, 0.5, 0.9); fx.burst(x, 0.3, z, 26, 6, 0x9a9080, { add: 0, a: 0.55, s0: 0.4, s1: 1.5, life: 1, up: 1, g: -0.4 }); break;
        case "slam": this.addShake(0.35); fx.ring(x, z, 0.3, e.r! * 1.1, 0xffe0b0, 0.35, 1); fx.burst(x, 0.2, z, 14, 4, 0x8a8478, { add: 0, a: 0.5, s0: 0.25, s1: 0.8, life: 0.6, up: 1.2, g: 0 }); fx.stain(x, z, e.r! * 0.6, 0x1a1816, 0.4, 25); break;
        case "telegraph": fx.ring(x, z, 0, e.r!, 0xff5436, e.n!, 0.85, 1); break;
        case "chargewarn": fx.ring(x + Math.cos(e.a!) * 7, z + Math.sin(e.a!) * 7, 1.1, 7, 0xff5436, e.n!, 0.8, 3, e.a!); break;
        case "hurt": this.addShake(0.22); fx.burst(s.x, 1.1, s.y, 6, 2.5, 0xb02a20, { add: 0, a: 0.85, s0: 0.09, s1: 0.03, up: 1.5, g: 9 }); break;
        case "heal": if (e.n! > 2) for (let i = 0; i < 9; i++) fx.p(s.x + (Math.random() - 0.5), 0.3, s.y + (Math.random() - 0.5), 0, 1.4 + Math.random(), 0, 0, 0x8fe0a0, 0.9, 0.09, 0.03, 0.9, 1, 0.5); break;
        case "scream": fx.ring(x, z, 0.4, 13, 0xd0f080, 0.9, 0.8); this.later(0.18, () => fx.ring(x, z, 0.4, 13, 0xd0f080, 0.9, 0.6)); this.later(0.36, () => fx.ring(x, z, 0.4, 13, 0xd0f080, 0.9, 0.4)); this.addShake(0.2); break;
        case "echo": fx.ring(x, z, 0.4, e.r!, 0xc89ae0, 0.9, 0.7); break;
        case "song": for (let k = 0; k < 3; k++) this.later(k * 0.22, () => fx.ring(x, z, 0.8, e.r!, 0x9fb8ff, 1.1, 0.6)); break;
        case "raise": fx.burst(x, 0.1, z, 14, 1.6, 0xb0e060, { up: 2.4, g: -1, s0: 0.12, life: 0.9 }); fx.ring(x, z, 0.2, 1.4, 0xb0e060, 0.6, 0.9); break;
        case "spit": break;
        case "wall": if (e.k === "shot") fx.burst(x, 1, z, 3, 2, 0xffe0b0, { s0: 0.05, life: 0.16 }); break;
        case "bounce": fx.burst(x, 0.9, z, 6, 4, 0xffe0a0, { s0: 0.06, life: 0.25 }); break;
        case "cache": case "pickup": fx.burst(x, 0.6, z, e.t === "cache" ? 14 : 5, 2, e.k === "meds" ? 0xff9a90 : e.k === "find" ? 0x9fe0d0 : 0xffd890, { up: 2.4, g: 3, s0: 0.08, life: 0.7 }); break;
        case "breaker": case "radio": case "poweron": fx.burst(x, 1.4, z, 16, 3, 0xaee0ff, { s0: 0.08, up: 2 }); break;
        case "gadget": if (e.k === "smoke") for (let i = 0; i < 40; i++) { const a = Math.random() * 6.28, r = Math.random() * 3.2; fx.p(x + Math.cos(a) * r * 0.3, 0.4, z + Math.sin(a) * r * 0.3, Math.cos(a) * r * 0.8, 0.25, Math.sin(a) * r * 0.8, 0, 0xc2ccd0, 0.34, 0.9, 2, 7 + Math.random() * 2, 0, 1.4, Math.random() * 1.2); } else if (e.k === "firebomb") fx.burst(x, 0.3, z, 24, 5, 0xff8a30, { s0: 0.3, s1: 0.8, up: 2, g: 0, life: 0.45 }); break;
        case "jobdone": case "chime": case "laststand": case "secondwind": fx.ring(s.x, s.y, 0.5, 7, 0xffdf9a, 0.8, 1); fx.burst(s.x, 0.6, s.y, 26, 5, 0xffd48a, { up: 3, s0: 0.1, life: 0.9 }); break;
        case "stagger": fx.burst(x, 2, z, 12, 2, 0xffe8a0, { up: 1.5, s0: 0.1, life: 1, g: 1 }); break;
        case "bossdown": this.addShake(1); for (let k = 0; k < 4; k++) this.later(k * 0.2, () => { fx.ring(x, z, 0.5, 6 + k * 2, 0xc8f080, 0.7, 0.9); fx.burst(x, 1, z, 20, 6, 0xb0e060, { up: 4, s0: 0.14, life: 0.9 }); }); break;
        case "relight": fx.burst(x, 2.6, z, 10, 1.5, 0xffd48a, { s0: 0.08, up: 0.5 }); break;
        case "dodge": fx.ring(x, z, 0.3, 1.6, 0xaee0e8, 0.3, 0.9); break;
        case "tram": this.addShake(0.4); break;
      }
    }
  }
  private onKill(e: Ev, s: Sim) {
    const x = e.x!, z = e.y!, fx = this.fx, k = e.k!, id = e.id!; if (k === "nest") { fx.burst(x, 0.7, z, 40, 6, 0x86a83a, { add: 0, a: 0.9, s0: 0.25, s1: 0.1, up: 4, g: 10, life: 0.9 }); fx.stain(x, z, 2.2, 0x4a5c22, 0.7); this.addShake(0.4); return; }
    const v = this.vis.get(id); this.bodies.push({ k: this.meshOf(k, id), x, y: z, yaw: v?.yaw ?? yaw(e.a ?? 0), t: this.t, tint: FTINT[id % FTINT.length], s: 0.95 + ((id * 37) % 13) / 100, burn: !!e.n, clip: (id & 1 ? "fall" : "fallf") as ClipName, low: k === "low" }); if (this.bodies.length > 70) this.bodies.shift();
    fx.burst(x, 0.8, z, 6, 3, 0x6c8a3a, { add: 0, a: 0.9, s0: 0.12, s1: 0.04, up: 2, g: 9 }); fx.stain(x + (Math.random() - 0.5) * 0.5, z + (Math.random() - 0.5) * 0.5, 0.45 + Math.random() * 0.45, 0x3c4a20, 0.55, 45); void s;
  }
  private meshOf(k: string, id: number) { return k === "drifter" ? ["drifter_a", "drifter_b", "drifter_c"][id % 3] : k; }

  // ================================================================ one frame
  render(s: Sim, al: number, dt: number) {
    this.t += dt; this.frame++; const L = (a: number, b: number) => a + (b - a) * al, x = L(s.px, s.x), z = L(s.py, s.y), fx = this.fx, T = this.t;
    for (let i = this.pend.length - 1; i >= 0; i--) if (T >= this.pend[i].at) { this.pend[i].f(); this.pend.splice(i, 1); }
    // camera: leans toward where the player is heading, eases out as the crowd grows
    const kf = 1 - Math.exp(-dt * 6), look = this.cam.aspect < 0.8 ? -1.3 : 0.5; this.cx += (x + Math.max(-1.6, Math.min(1.6, s.vx * 0.22)) - this.cx) * kf; this.cz += (z - look + Math.max(-2, Math.min(2, s.vy * 0.3)) - this.cz) * kf;
    { const mx = Math.min(5.2, s.zone.w / 2), z0 = 6, z1 = s.zone.h - (this.cam.aspect < 0.8 ? 1.6 : 4.6); this.vx = Math.max(mx, Math.min(s.zone.w - mx, this.cx)); this.vz = Math.max(z0, Math.min(z1, this.cz)); }
    let near = 0, boss = false; for (const f of s.foes) { if (f.d.boss && f.st !== St.sleep) boss = true; if ((f.x - x) ** 2 + (f.y - z) ** 2 < 120) near++; } const want = 1 + Math.min(0.16, near * 0.0025) + (boss ? 0.12 : 0); this.zoom += (want - this.zoom) * (1 - Math.exp(-dt * 1.2));
    const D = this.dist(), P = (56 * Math.PI) / 180; this.shake = Math.max(0, this.shake - dt * 1.9); this.shakeA += dt * 34; const sh = this.shake * this.shake * 0.55; const ox = Math.sin(this.shakeA * 1.1) * sh, oz = Math.cos(this.shakeA * 1.7) * sh;
    this.cam.position.set(this.vx + ox, Math.sin(P) * D, this.vz + Math.cos(P) * D + oz); this.cam.lookAt(this.vx + ox * 0.6, 0, this.vz + oz * 0.6); this.fog.near = D * 1.05; this.fog.far = D + (s.on("fog") ? 9 : s.on("whiteout") ? 15 : 30);
    kitUniforms.uPlayer.value.set(x, 0, z); kitUniforms.uCam.value.copy(this.cam.position);
    const e = this.env; this.sun.target.position.set(this.cx, 0, this.cz - 1); this.sun.position.set(this.cx + e.dir[0] * 2, e.dir[1] * 2, this.cz + e.dir[2] * 2);
    this.lantern.position.set(x + Math.cos(s.face) * 0.5, 2.1, z + Math.sin(s.face) * 0.5); if (this.flashT > 0) this.flashT -= dt;

    // roofs lift where the player is
    const room = s.zone.room[s.cell(x, z)] || 0; for (const [id, m] of this.world!.roofs) { const b = s.zone.buildings[id - 1], inside = room === id && b.open; let o = this.roofA.get(id) ?? 1; o += ((inside ? 0 : 1) - o) * (1 - Math.exp(-dt * 9)); if (o > 0.995) o = 1; this.roofA.set(id, o); const mt = m.material as THREE.MeshStandardMaterial; mt.transparent = o < 1; mt.opacity = o; mt.depthWrite = o > 0.6; m.visible = o > 0.03; }

    this.drawPeople(s, al, dt, x, z); this.drawThings(s, al, x, z); this.drawLights(s, x, z, dt);
    if (this.rain) { const p = this.rain.geometry.attributes.position as THREE.BufferAttribute, a = p.array as Float32Array, snow = s.on("whiteout"), v = snow ? 2.6 : 17; for (let i = 0; i < a.length; i += 6) { let d = v * dt; a[i + 1] -= d; a[i + 4] -= d; if (snow) { d = Math.sin(T * 1.3 + i) * dt * 0.8 + dt * 2.2; a[i] += d; a[i + 3] += d; if (a[i] > 13) { a[i] -= 26; a[i + 3] -= 26; } } if (a[i + 1] < 0) { a[i + 1] += 13; a[i + 4] += 13; } } p.needsUpdate = true; this.rain.position.set(this.cx, 0, this.cz); }
    this.arrow.visible = this.guide !== null && s.over === ""; if (this.guide !== null) { const r = 1.35 + Math.sin(T * 5) * 0.1; this.arrow.scale.setScalar(1.25); this.arrow.position.set(x + Math.cos(this.guide) * r, 0.06, z + Math.sin(this.guide) * r); this.arrow.rotation.y = -this.guide; } this.reticle.visible = !!this.aim; if (this.aim) { this.reticle.position.set(this.aim.x, 0.07, this.aim.y); this.reticle.scale.setScalar(this.aim.r); }
    this.halo.position.set(x, 0.05, z); (this.halo.material as THREE.MeshBasicMaterial).color.setHex(s.hurtT < 0.2 ? 0xff5a3a : s.mag < 0.62 ? 0x9fd8d0 : 0xffe2a8); this.halo.visible = s.over !== "down";
    fx.tick(T); this.r.render(this.scene, this.cam);
  }
  private drawPeople(s: Sim, al: number, dt: number, x: number, z: number) {
    const c = this.crowd, T = this.t, L = (a: number, b: number) => a + (b - a) * al; c.begin(T); c.focusX = x; c.focusZ = z;
    const seeX = 12 * this.zoom, seeZ = 17 * this.zoom;
    for (const f of s.foes) {
      if (f.k === "nest") continue; const fx = L(f.px, f.x), fz = L(f.py, f.y); let v = this.vis.get(f.id); if (!v) this.vis.set(f.id, (v = { ph: Math.random() * 3, st: f.st, at: T, yaw: yaw(f.face), seen: 0 })); v.seen = this.frame;
      if (v.st !== f.st) { v.st = f.st; v.at = T; } let dy = yaw(f.face) - v.yaw; dy -= Math.PI * 2 * Math.round(dy / (Math.PI * 2)); v.yaw += dy * Math.min(1, dt * 14);
      if (Math.abs(fx - this.cx) > seeX || fz - this.cz > seeZ * 0.75 || this.cz - fz > seeZ * 1.4) continue;
      const m = this.meshOf(f.k, f.id), sp = Math.sqrt(f.vx * f.vx + f.vy * f.vy); let clip: ClipName = "idle", t = v.ph; const o: AddOpts = { tint: FTINT[f.id % FTINT.length], scale: (f.k === "marked" ? 1.12 : f.d.boss ? 1.1 : 0.95) + ((f.id * 37) % 13) / 100 };
      if (f.stun > 0) { clip = f.d.boss ? "stagger" : "sway"; t = f.d.boss ? Math.min(0.5, T - v.at) : T * 2.4 + f.id; }
      else if (f.st === St.wind) { clip = f.k === "crier" ? "scream" : f.k === "gob" ? "spit" : "windup"; t = (1 - Math.max(0, f.t) / f.d.wind) * c.dur(m, clip) * 0.98; }
      else if (f.k === "haulback" && f.ai === 3) { clip = "charge"; v.ph += dt; t = v.ph; }
      else if (f.cd > f.d.cd - 0.38 && f.st === St.hunt && f.d.reach < 5) { clip = "strike"; t = f.d.cd - f.cd; }
      else if (sp > 0.25) { clip = f.k === "low" ? "crawl" : sp > 2.5 ? "rush" : "walk"; v.ph += (dt * sp) / (clip === "rush" ? 3.6 : clip === "crawl" ? 2.4 : 1.35); t = v.ph; }
      else if (f.st === St.lure && f.prio >= 2.9) { clip = this.attrSlow(s, f) ? "sway" : f.id % 3 === 0 ? "sway" : "idle"; v.ph += dt * 1.3; t = v.ph; } else { v.ph += dt * (f.st === St.sleep ? 0.35 : 1); t = v.ph; if (f.k === "low") { clip = "crawl"; t = 0.2; } }
      if (this.env.glow > 1.3 && f.st !== St.sleep) o.flash = f.st === St.wind ? 0.22 : 0.1; if (f.hitT < 0.1) o.flash = 1 - f.hitT * 10; if (f.burn > 0) o.burn = Math.min(1, f.burn); if (f.k === "choir" && f.vuln <= 0) o.tint = 0x8090c0;
      c.add(m, fx, 0, fz, v.yaw, clip, t, o);
    }
    if (this.frame % 120 === 0) for (const [id, v] of this.vis) if (v.seen < this.frame - 60) this.vis.delete(id);
    for (let i = this.bodies.length - 1; i >= 0; i--) { const b = this.bodies[i], a = T - b.t; if (a > 5) { this.bodies.splice(i, 1); continue; } if (Math.abs(b.x - this.cx) > seeX) continue; const d = c.dur(b.k, b.clip) - 0.02; c.add(b.k, b.x, a > 3.5 ? -(a - 3.5) * 0.12 : 0, b.y, b.yaw, b.clip, Math.min(d, a * 1.25), { tint: b.tint, scale: b.s, fade: a > 3.6 ? Math.min(1, (a - 3.6) / 1.3) : 0, burn: b.burn ? Math.max(0, 1 - a / 3) : 0, flash: a < 0.06 ? 0.8 : 0 }); }
    for (const a of s.allies) { if (a.dead || (a.safe && !s.tramHere)) continue; const ax = L(a.px, a.x), ay = L(a.py, a.y), sp = a.found ? a.sp : 0, m = a.k === "ringer" ? "wren" : a.k; let v = this.vis.get(a.id); if (!v) this.vis.set(a.id, (v = { ph: 0, st: 0, at: T, yaw: 0, seen: 0 })); v.seen = this.frame; let dy = yaw(a.face) - v.yaw; dy -= Math.PI * 2 * Math.round(dy / (Math.PI * 2)); v.yaw += dy * Math.min(1, dt * 10); const clip: ClipName = !a.found && a.k !== "ringer" ? "sit" : sp > 1 ? "run" : "idle"; v.ph += clip === "run" ? (dt * sp) / 4.4 : dt; c.add(m === (s.cfg.ringer as string) ? "mara" : m, ax, 0, ay, v.yaw, clip, v.ph, { flash: a.hurtT < 0.1 ? 1 : 0, ...(a.k === "ringer" && a.cd > 0 ? { upper: "aim" as ClipName, timeU: 0.1 } : {}) }); }
    // the player
    const me = s.cfg.ringer, sp = Math.sqrt(s.vx * s.vx + s.vy * s.vy); let pv = this.vis.get(-1); if (!pv) this.vis.set(-1, (pv = { ph: 0, st: 0, at: 0, yaw: this.pYaw, seen: 0 })); pv.seen = this.frame;
    const aiming = s.lastShot < 0.9 && !s.carry, face = yaw(s.face), aim = yaw(s.aimA); let body = sp > 0.4 ? face : aiming ? aim : face, tw = 0;
    if (aiming) { tw = aim - body; tw -= Math.PI * 2 * Math.round(tw / (Math.PI * 2)); if (Math.abs(tw) > 1.25) { body += tw - Math.sign(tw) * 1.25; tw = Math.sign(tw) * 1.25; } }
    let dy = body - this.pYaw; dy -= Math.PI * 2 * Math.round(dy / (Math.PI * 2)); this.pYaw += dy * Math.min(1, dt * 16); if (aiming) { tw = aim - this.pYaw; tw -= Math.PI * 2 * Math.round(tw / (Math.PI * 2)); tw = Math.max(-1.6, Math.min(1.6, tw)); }
    let clip: ClipName = "idle"; const o: AddOpts = {}; if (s.over === "down") { clip = "fall"; pv.ph = Math.min(0.88, pv.st === 9 ? pv.ph + dt : 0); pv.st = 9; } else if (s.dashT > 0) { clip = "dash"; pv.ph = (0.2 - s.dashT) * 1.4; } else if (sp > 3.1) { clip = "run"; pv.ph += (dt * sp) / 4.6; } else if (sp > 0.3) { clip = "creep"; pv.ph += (dt * sp) / 2.1; } else pv.ph += dt;
    const upAge = T - this.pUp.at; if (s.carry) { o.upper = "carry"; o.timeU = T; } else if ((this.pUp.clip === "throw" || this.pUp.clip === "takedown") && upAge < 0.42) { o.upper = this.pUp.clip as ClipName; o.timeU = upAge; } else if (aiming || s.reload > 0) { o.upper = "aim"; o.timeU = T % 1.6; o.twist = tw; }
    if (s.hurtT < 0.12) o.flash = 0.9; if (s.iT > 0 && s.over === "" && s.dashT <= 0 && Math.floor(T * 20) % 2) o.flash = 0.35; c.add(me, x, 0, z, this.pYaw, clip, pv.ph, o);
    if (!s.carry && s.over !== "down") { const uc = (o.upper ?? clip) as ClipName, ut = o.upper ? o.timeU! : pv.ph; c.handMatrix(me, uc, ut, 10, this.hm, o.twist ?? 0); this.wm.makeRotationY(this.pYaw).setPosition(x, 0, z).multiply(this.hm); const rec = s.lastShot < 0.1 ? -0.09 * (1 - s.lastShot * 10) : 0; this.wm.multiply(new THREE.Matrix4().makeScale(1.35, 1.35, 1.35).setPosition(0, 0, rec)); if (uc !== "throw") this.d(s.weapon.id, 4).mat(this.wm); }
    else if (s.carry) this.d("cell", 3).add(x + Math.sin(this.pYaw) * 0.45, 0.85, z + Math.cos(this.pYaw) * 0.45, this.pYaw, 0.9);
    c.end();
  }
  private readable(s: Sim, al: number, x: number, z: number) {
    const G = this.glows, near = 17 * 17; let n = 0; for (const f of s.foes) { if (f.k === "nest") continue; const fx = f.px + (f.x - f.px) * al, fz = f.py + (f.y - f.py) * al; if ((fx - x) ** 2 + (fz - z) ** 2 > near || n++ > 90) continue; const h = (HEAD[f.k] ?? 1.52) * 0.97, r = f.d.r * 0.55 + 0.1, col = f.st === St.wind ? 0xff4a2a : f.st === St.lure ? 0xffd27a : f.st === St.hunt ? 0xff7a48 : 0x9fc8b8; G.add(fx + Math.cos(f.face) * r * 0.5, h, fz + Math.sin(f.face) * r * 0.5, f.st === St.wind ? 0.36 : 0.2, col, f.st === St.sleep ? 0.22 : 0.75); }
  }
  private attrSlow(s: Sim, f: FoeE) { const a = s.attrById(f.attr); return !!a && a.slow < 1; }
  private drawThings(s: Sim, al: number, x: number, z: number) {
    const T = this.t, fx = this.fx, G = this.glows; G.begin(); const L = (a: number, b: number) => a + (b - a) * al;
    this.readable(s, al, x, z);
    for (const h of s.haz) {
      if (h.k === "drum") { if (h.st < 2) this.d("drum", 40).add(h.x, 0, h.y, h.i, h.st === 1 ? 1.06 : 1); }
      else if (h.k === "car") { const tint = [0x4a86a0, 0xc05038, 0xd0a048, 0x6a7a58, 0xb8b0a4][(h.i * 3 + h.v) % 5], n = ["car_a", "car_b", "car_c"][h.v % 3]; this.d(n, 14).add(h.x, h.st === 4 ? -0.08 : 0, h.y, -h.r, 1, h.st === 4 ? 0.03 : 0, h.st === 4 ? 0.05 : 0, h.st === 4 ? 0x1c1a18 : tint); if (h.st === 1 && Math.floor(T * 4) % 2) for (const q of [-1, 1]) for (const w of [-1, 1]) { const lx = h.x + Math.cos(h.r) * 2.1 * q - Math.sin(h.r) * 0.7 * w, ly = h.y + Math.sin(h.r) * 2.1 * q + Math.cos(h.r) * 0.7 * w; G.add(lx, 0.7, ly, 1.1, 0xff9a3a, 0.9); } if (h.st === 1 && this.frame % 40 === 0) fx.ring(h.x, h.y, 1, 9, 0xff9a4a, 0.9, 0.6); if (h.st === 4 && this.frame % 7 === 0) fx.p(h.x + (Math.random() - 0.5), 1.1, h.y + (Math.random() - 0.5), 0.3, 1.3, 0, -0.2, 0x4a4642, 0.28, 0.3, 1.2, 1.8, 0, 0.4); }
      else if (h.k === "cable") { this.d("cable_pole", 14).add(h.x, 0, h.y, h.i * 1.3); if (h.st === 0) { G.add(h.x, 0.06, h.y, 3.2, 0x58b8f0, 0.28 + Math.random() * 0.14, true); if (Math.random() < 0.09) { const a = Math.random() * 6.28, r = 2; fx.beam(h.x, 0.3, h.y, h.x + Math.cos(a) * r, 0.08, h.y + Math.sin(a) * r, 0.16, 0x9fe4ff, 0.15, 0.9, 1); fx.burst(h.x, 0.5, h.y, 3, 3, 0xc8f0ff, { s0: 0.05, up: 2, life: 0.3 }); } } }
      else if (h.k === "gas") { this.d("gas_valve", 10).add(h.x, 0, h.y, -h.r); if (h.st === 1) { const dx = Math.cos(h.r), dz = Math.sin(h.r); for (let i = 0; i < 3; i++) fx.p(h.x + dx * 0.5, 0.6, h.y + dz * 0.5, dx * 12 + (Math.random() - 0.5) * 2, 0.4 + Math.random(), dz * 12 + (Math.random() - 0.5) * 2, -1, i ? 0xff8a2a : 0x8fc8ff, 0.85, 0.16, 0.75, 0.6, 1, 0.7); G.add(h.x + dx * 3, 0.1, h.y + dz * 3, 5, 0xff7a2a, 0.6, true); } }
      else if (h.k === "crane") { const y = h.st === 0 ? 4.3 + Math.sin(T * 0.7 + h.i) * 0.06 : h.st === 1 ? Math.max(0, 4.3 * (1 - ((-h.t) / 0.85) ** 2)) : 0; this.d(h.st === 0 ? "crane_load" : "container", 8).add(h.x, y, h.y, 0, 1, 0, h.st === 0 ? Math.sin(T * 0.7 + h.i) * 0.012 : 0, [0xb5482f, 0x3d7d8c, 0xc89a3a][h.i % 3]); }
    }
    if (s.hint && s.over === "") { const h = s.haz[s.hint.i]; const r = h.k === "drum" ? 4.5 * s.mods.blastR : h.k === "car" ? (h.st ? 5.5 * s.mods.blastR : 2.6) : h.k === "gas" ? 1.2 : 3; if (s.hint.n > 0 || s.hint.label === "alarm") { if (this.frame % 22 === 0) fx.ring(h.x, h.y, 0, r, s.hint.n >= 4 ? 0xffb03a : 0xd8c8a0, 0.62, s.hint.n >= 4 ? 0.95 : 0.4, 2); } }
    for (const q of s.fires) { G.add(q.x, 0.08, q.y, q.r * 1.7, 0xff7428, 0.75 + Math.sin(T * 13 + q.x) * 0.1, true); const n = Math.max(1, Math.round(q.r * 1.1 * this.q.particles)); for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, r = Math.sqrt(Math.random()) * q.r * 0.92; fx.p(q.x + Math.cos(a) * r, 0.1, q.y + Math.sin(a) * r, 0, 1.2 + Math.random() * 1.4, 0, -1.2, Math.random() < 0.6 ? 0xff7a1e : 0xffc04a, 0.8, 0.24 + Math.random() * 0.18, 0.06, 0.55 + Math.random() * 0.3, 1, 0.4); } if (Math.random() < 0.25) fx.p(q.x + (Math.random() - 0.5) * q.r, 1, q.y + (Math.random() - 0.5) * q.r, 0, 1.4, 0, -0.3, 0x4a4642, 0.2, 0.35, 1.2, 1.5, 0, 0.4); }
    for (const f of s.foes) { if (f.k === "nest") this.d("nest", 6).add(f.x, 0, f.y, f.id, (f.hitT < 0.1 ? 1.08 : 1) + Math.sin(T * 2 + f.id) * 0.03); if (f.k === "nest") G.add(f.x, 0.1, f.y, 3, 0x9ad03a, 0.35 + Math.sin(T * 2) * 0.1, true); if (f.burn > 0 && Math.random() < 0.3) fx.p(f.x + (Math.random() - 0.5) * 0.4, 0.8 + Math.random() * 0.6, f.y + (Math.random() - 0.5) * 0.4, 0, 1.4, 0, -1, 0xff8a2a, 0.8, 0.18, 0.04, 0.45, 1, 0.5); if (f.k === "blister") G.add(f.x, 0.9, f.y, 0.8, 0xb8e04a, 0.25); }
    for (const q of s.thrown) { const k = q.t / q.T, y = 1.1 + Math.sin(k * Math.PI) * (1.2 + q.T * 2) - k * 0.9; this.d(q.k === "bell" ? "bell_" + q.bell : "g_" + q.k, 8).add(q.x, y, q.y, T * 9, 1.4, T * 7); }
    for (const b of s.bells) { const w = Math.sin(b.t * 17) * 0.5, n = "bell_" + b.b; this.d(n, 8).add(b.x, 0.12 + Math.abs(Math.sin(b.t * 17)) * 0.1, b.y, 0, b.small ? 1.4 : 2, 0, w); const c = b.b === "siren" ? 0xff5a3a : b.b === "musicbox" ? 0x7fd8c4 : b.b === "flare" ? 0xff7a3a : 0xffc062; G.add(b.x, 0.5, b.y, 1.6, c, 0.9); G.add(b.x, 0.07, b.y, 4.2, c, 0.55, true); if (Math.floor(b.t / 0.7) !== Math.floor((b.t - 1 / 30) / 0.7) && this.trails !== s.tick) { this.trails = s.tick; fx.ring(b.x, b.y, 0.4, 5, c, 0.8, 0.8); } const left = 1 - b.t / (b.until - (s.t - b.t)); void left; }
    for (const q of s.traps) { if (q.k === "smoke") { if (Math.random() < 0.2) { const a = Math.random() * 6.28, r = Math.random() * q.r; fx.p(q.x + Math.cos(a) * r, 0.5, q.y + Math.sin(a) * r, 0, 0.15, 0, 0, 0xc2ccd0, 0.26, 1, 1.7, 2, 0, 0.5); } } else this.d("g_" + q.k, 8).add(q.x, 0, q.y, q.k === "barricade" && q.r ? Math.PI / 2 : 0, q.k === "caltrops" ? 2.6 : q.k === "mine" ? 1.5 : 1.3); if (q.k === "mine") G.add(q.x, 0.25, q.y, 0.4, 0xff4a3a, Math.floor(T * 3) % 2 ? 0.9 : 0.1); }
    for (const p of s.shots) { const px = L(p.px, p.x), pz = L(p.py, p.y); if (p.k === "shot") { const v = Math.sqrt(p.vx * p.vx + p.vy * p.vy) || 1, len = p.w === "crossbow" ? 0.9 : 1.1; fx.beam(px - (p.vx / v) * len, 0.98, pz - (p.vy / v) * len, px, 0.98, pz, p.w === "crossbow" ? 0.045 : 0.06, p.crit ? 0xff9a5a : p.w === "nailer" ? 0xd8e8f0 : 0xffdf9a, 0.06, 0.9); } else if (p.k === "saw") { this.d("sawblade", 8).add(px, 0.8, pz, T * 30, 1.5); G.add(px, 0.8, pz, 0.7, 0xffd8a0, 0.35); } else if (p.k === "lob") { const k = p.age / p.T; this.d("g_smoke", 8).add(px, 1 + Math.sin(k * Math.PI) * 2.4 - k, pz, T * 8, 0.9, T * 6); if (this.frame % 2 === 0) fx.p(px, 1 + Math.sin(k * Math.PI) * 2.4 - k, pz, 0, 0.2, 0, 0, 0xffb870, 0.7, 0.13, 0.03, 0.3); } else if (p.k === "spit") { G.add(px, 0.95, pz, 0.6, 0xb8e84a, 1); if (this.frame % 2 === 0) fx.p(px, 0.95, pz, 0, 0, 0, 4, 0x9ac83a, 0.8, 0.12, 0.03, 0.35, 0); } }
    for (const q of s.picks) { const n = q.k === "scrap" ? "cache_scrap" : q.k === "bronze" ? "bell_hand" : q.k === "meds" ? "g_medkit" : "cache_find"; this.d(n, 30).add(q.x, 0.18 + Math.abs(Math.sin(T * 3 + q.id)) * 0.12, q.y, T * 1.6 + q.id, q.k === "bronze" ? 1.1 : q.k === "scrap" ? 0.42 : 0.7); G.add(q.x, 0.3, q.y, 0.7, q.k === "bronze" ? 0xffb04a : 0xe8dcc0, 0.4); }
    for (const c of s.caches) { const n = c.k === "meds" ? "cache_meds" : c.k === "find" ? "cache_find" : "cache_scrap"; if (!c.open) { this.d(n, 12).add(c.x, 0, c.y, c.x * 3, 1.15); const dd = (c.x - x) ** 2 + (c.y - z) ** 2; if (dd < 60 || s.revealed) G.add(c.x, 0.6, c.y, 1.1, c.k === "meds" ? 0xff7a6a : c.k === "find" ? 0x7fe0cc : 0xffd08a, 0.4 + Math.sin(T * 4) * 0.18); } }
    for (const q of s.sites) {
      const act = !q.done; if (q.k === "breaker") { this.d("breaker", 4).add(q.x, 0, q.y); G.add(q.x, 1.5, q.y + 0.4, q.done ? 1 : 0.8, q.done ? 0x6fe08a : 0xffb03a, act ? 0.5 + Math.sin(T * 5) * 0.3 : 0.7); if (q.done && s.t < q.on && this.frame % 26 === 0) fx.ring(q.x, q.y, 0.6, 8, 0xffd070, 0.8, 0.6); }
      else if (q.k === "vault") { this.d("vault", 2).add(q.x, 0, q.y); if (q.on && act) { if (!q.foe && this.frame % 3 === 0) fx.burst(q.x, 1.1, q.y + 0.6, 2, 4, 0xffd080, { ang: 1.57, cone: 2, up: 1.5, s0: 0.05, life: 0.3 }); if (this.frame % 40 === 0) fx.ring(q.x, q.y, 0.6, 9, q.foe ? 0xff5a3a : 0xffd070, 0.9, 0.6); } }
      else if (q.k === "cell") { if (act && !s.carry) { this.d("cell", 3).add(q.x, 0.05, q.y, T * 0.7, 1.2); G.add(q.x, 0.5, q.y, 1.7, 0x6fd8ff, 0.6); } }
      else if (q.k === "bigbell") { this.d("bigbell", 2).add(q.x, 0, q.y, 0, 1, 0, q.on && act ? Math.sin(T * 5) * 0.05 : 0); G.add(q.x, 1.2, q.y, 2.4, 0xffb45a, q.on && act ? 0.7 : 0.25); } else if (q.k === "stash") { this.d("stash", 3).add(q.x, 0, q.y); if (act) G.add(q.x, 0.6, q.y, 1.2, 0x7fe0cc, 0.45); } else if (q.k === "radio") { this.d("radio_set", 3).add(q.x, 0, q.y); if (act) G.add(q.x, 1.2, q.y, 0.9, 0x8fc8ff, 0.5); }
      if (act && (q.k === "breaker" || q.k === "stash" || q.k === "radio" || q.k === "bigbell" || (q.k === "vault" && !q.on)) && (q.x - x) ** 2 + (q.y - z) ** 2 < 80 && this.frame % 34 === 0) fx.ring(q.x, q.y, 0, q.k === "bigbell" ? 2.6 : 2.1, 0xffdf9a, 0.95, 0.6, 2);
    }
    if (s.trader) { this.d("trader_cart", 2).add(s.trader.x, 0, s.trader.y); G.add(s.trader.x, 1.4, s.trader.y, 2, 0xffc070, 0.5); }
    if (s.supply) { const k = Math.max(0, s.supply.at - s.t); this.d("supply_drop", 2).add(s.supply.x, k * 2.6, s.supply.y, T * 0.4); if (this.frame % 30 === 0) fx.ring(s.supply.x, s.supply.y, 0, 2, 0x8fe0d0, 0.9, 0.9, 2); }
    // trams on the rails and the one that takes you home
    for (const q of s.trams) { const tx = q.x + (al - 1) * q.dir * 22 / 30; this.d("tram_plow", 4).add(tx, 0, q.y, q.dir > 0 ? 0 : Math.PI, 0.98); G.add(tx + q.dir * 8, 0.1, q.y, 6, 0xfff0c0, 0.9, true); G.add(tx + q.dir * 6.3, 1.2, q.y, 2.2, 0xfff0c0, 1); if (this.frame % 2 === 0) fx.burst(tx - q.dir * 5, 0.2, q.y, 2, 3, 0xffc070, { s0: 0.06, up: 1.5, life: 0.4 }); if (this.frame % 5 === 0) this.addShake(0.07); }
    s.zone.rails.forEach((r, i) => { const w = s.nextTram[i] - s.t; if (w < 3 && w > 0 && Math.floor(T * 5) % 2) for (const q of [-6, 0, 6]) G.add(x + q, 0.08, r.y, 2.4, 0xff4a30, 0.6, true); });
    const ex = s.zone.exit; if (s.exitOpen) { if (this.frame % 44 === 0) fx.ring(ex.x, ex.y, 0, 3, 0xffc46a, 1.2, 0.9, 2); G.add(ex.x, 0.08, ex.y, 4.4, 0xffb45a, 0.35, true); } if (s.tramAt > 0) { const w = s.tramAt - s.t; if (w < 4) { const off = w > 0 ? w * w * 2.2 : 0; this.d("tram", 2).add(ex.x - off, 0, ex.y - 3.7, 0, 1); G.add(ex.x - off + 7, 1.2, ex.y - 3.7, 2.4, 0xfff0c0, 1); G.add(ex.x - off, 0.1, ex.y - 2, 5, 0xffd890, 0.5, true); } }
    for (const q of s.spores) { if (Math.random() < 0.35) { const a = Math.random() * 6.28, r = Math.random() * 3.6; fx.p(q.x + Math.cos(a) * r, 0.5 + Math.random(), q.y + Math.sin(a) * r, q.vx, 0.15, q.vy, 0, 0x8aa03a, 0.24, 1.1, 1.9, 3, 0, 0.2); fx.p(q.x + Math.cos(a) * r, Math.random() * 2, q.y + Math.sin(a) * r, q.vx, 0.3, q.vy, 0, 0xd0e860, 0.8, 0.05, 0.03, 2, 1, 0.2); } }
    s.zone.lamps.forEach((l, i) => { if (!s.lampsOn[i] || Math.abs(l.x - this.cx) > 16 || Math.abs(l.y - this.cz) > 26) return; const c = LAMP[l.c] ?? LAMP[0], f = l.c === 1 ? 0.85 + Math.sin(T * 11 + i) * 0.1 + Math.random() * 0.08 : 1, hx = l.c === 0 && l.ht > 3 ? 0.4 : 0; G.add(l.x + hx, l.ht, l.y, l.c === 1 ? 1.5 : 1.1, c, 0.8 * f); G.add(l.x + hx, 0.06, l.y, l.c === 3 ? 2.5 : 4.6, c, (l.c === 2 ? 0.13 : 0.34) * f, true); if (l.c === 1 && Math.random() < 0.3) fx.p(l.x, l.ht, l.y, 0, 1.1, 0, -0.8, 0xff9a3a, 0.8, 0.13, 0.03, 0.6, 1, 0.3); });
    if (s.marker) { if (this.frame % 40 === 0) fx.ring(s.marker.x, s.marker.y, 0, 2.2, 0x8fe0d0, 1, 0.9, 2); }
    for (const d of this.dyn.values()) d.end(); G.end();
  }
  private drawLights(s: Sim, x: number, z: number, dt: number) {
    // hand the few real lights to whatever matters most nearby
    this.lightT -= dt; if (this.lightT <= 0) {
      this.lightT = 0.16; const c: { x: number; y: number; h: number; col: number; i: number; v: number; r: number }[] = []; const add = (X: number, Y: number, h: number, col: number, i: number, w: number, r = 12) => { const d = (X - x) ** 2 + (Y - z) ** 2; if (d < 340) c.push({ x: X, y: Y, h, col, i, v: d / w, r }); };
      s.zone.lamps.forEach((l, i) => { if (s.lampsOn[i]) add(l.x + (l.c === 0 && l.ht > 3 ? 0.4 : 0), l.y, Math.max(1.4, l.ht - 0.4), LAMP[l.c] ?? LAMP[0], l.c === 3 ? 6 : l.c === 1 ? 17 : l.c === 2 ? 11 : 20, 1); }); for (const f of s.fires) add(f.x, f.y, 1.4, 0xff7a2a, 30, 4, 11); for (const b of s.bells) add(b.x, b.y, 1.2, b.b === "siren" ? 0xff5a3a : 0xffc062, 18, 3, 9); for (const h of s.haz) if (h.k === "cable" && h.st === 0) add(h.x, h.y, 1, 0x58b8f0, 7, 0.6, 7); for (const q of s.trams) add(q.x + q.dir * 7, q.y, 1.4, 0xfff0c0, 40, 6, 14); for (const f of s.foes) if (f.k === "nest") add(f.x, f.y, 1.2, 0x9ad03a, 9, 1, 7);
      c.sort((a, b) => a.v - b.v); this.pool.forEach((l, k) => { const q = c[k]; if (!q) { l.userData.i = 0; return; } l.position.set(q.x, q.h, q.y); l.color.setHex(q.col); l.userData.i = q.i; l.distance = q.r; });
    }
    this.boom = Math.max(0, this.boom - dt * 4); for (const l of this.pool) l.intensity += ((l.userData.i ?? 0) - l.intensity) * Math.min(1, dt * 12); const base = s.on("blackout") ? 26 : this.env.lan; this.lantern.intensity = base + (this.flashT > 0 ? 22 : 0) + this.boom * 60; void BELLS; void WEAPONS;
  }
  private cap = 0;
  /** fits the drawing to the window */
  resizeTo() { const w = innerWidth, h = innerHeight; if (!this.cap) this.cap = Math.min(this.q.dpr, devicePixelRatio || 1); this.r.setPixelRatio(this.cap); this.r.setSize(w, h); this.resize(w, h); }
  slower() { if (this.cap > 1.01) { this.cap = Math.max(1, this.cap - 0.4); this.resizeTo(); return; } if (this.soften()) return; if (this.cap > 0.7) { this.cap -= 0.12; this.resizeTo(); } }
  /** puts the camera on the player at once */
  snap(s: Sim) { this.cx = s.x; this.cz = s.y + 1.3; }
  /** ground point under a screen point */
  pick(cx: number, cy: number): { x: number; y: number } { const v = new THREE.Vector3((cx / this.width) * 2 - 1, 1 - (cy / this.height) * 2, 0.5).unproject(this.cam).sub(this.cam.position), k = -this.cam.position.y / v.y; return { x: this.cam.position.x + v.x * k, y: this.cam.position.z + v.z * k }; }
  /** turns detail down when the device can't keep up */
  soften() { if (this.r.shadowMap.enabled && this.q.shadows > 1) { this.q = { ...this.q, shadows: 1 }; this.sun.shadow.mapSize.set(1024, 1024); this.sun.shadow.map?.dispose(); this.sun.shadow.map = null; return true; } if (this.r.shadowMap.enabled) { this.sun.castShadow = false; this.q = { ...this.q, shadows: 0 }; this.r.shadowMap.enabled = false; this.scene.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material | undefined; if (m && !Array.isArray(m)) m.needsUpdate = true; }); return true; } return false; }
  dispose() { this.world?.dispose(); this.crowd.dispose(); this.fx.dispose(); }
}
