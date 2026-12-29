/** The moment two guns become one: they slide together over the bench, glow white, and the new gun rises out of the flash, turning, with its parts running once. Drawn in place of the street or of home while it lasts.
 *  It works for every pair: one without a model of its own shows as it is drawn everywhere else, one gun on the side of the other. */
import * as THREE from "three";
import { hybridOf, type Build as Gun } from "../core/parts";
import { WELDED } from "./armfx";
import { Fx, Glows } from "./fx";
import { flashOut, fusedOf, JUNK, junkAt, Motion, useNow, type Air, type Fused } from "./fused";
import { HOLDS } from "./holds";
import { kitMaterial, kitUniforms, type Pack } from "./pack";
import { Build } from "./stage_sets";

/** seconds: the guns touch, they are one, the first shot of the new one, the end. The sounds of the bench keep the same time, see "weld" in play/sound.ts */
export const WELD = { touch: 0.4, one: 0.62, fire: 0.98, end: 1.75 } as const;
const ease = (t: number) => { t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); }, cl = (t: number) => (t < 0 ? 0 : t > 1 ? 1 : t), TOP = 0.9;
/** one gun of a scene: its meshes, all in one group */
class Shown {
  group = new THREE.Group(); private pool: THREE.Mesh[] = []; private n = 0; F: Fused | null = null; motion = new Motion(); use = useNow(); private M = new THREE.Matrix4(); private J = new THREE.Matrix4(); private K = new THREE.Matrix4(); private box = new THREE.Box3(); mid = new THREE.Vector3(); len = 0.6; high = 0.3; private g: Gun | null = null;
  constructor(scene: THREE.Scene, private kit: Pack, private mat: THREE.Material) { scene.add(this.group); }
  put = (n: string, m: THREE.Matrix4) => { const g = n.startsWith("f_") ? this.F!.pack.geometry(n) : this.kit.has(n) ? this.kit.geometry(n) : null; if (!g) return; let q = this.pool[this.n]; if (!q) { q = this.pool[this.n] = new THREE.Mesh(g, this.mat); q.matrixAutoUpdate = false; q.castShadow = q.receiveShadow = true; q.frustumCulled = false; this.group.add(q); } this.n++; q.geometry = g; q.matrix.copy(m); q.matrixWorldNeedsUpdate = true; q.visible = true; };
  set(g: Gun | null) { this.g = g; this.F = null; this.group.visible = !!g; this.motion = new Motion(); if (g) this.size(); }
  private size() { const g = this.g!, F = (this.F = fusedOf(g)); if (F) { this.mid.copy(F.mid); this.len = F.len; this.high = F.high; return; } const hy = hybridOf(g), n = hy ? hy.body : g.a; if (!this.kit.has(n)) return; const m = this.kit.info(n); this.box.min.set(...m.min); this.box.max.set(...m.max); this.box.getCenter(this.mid); this.len = Math.max(m.max[0] - m.min[0], m.max[1] - m.min[1], m.max[2] - m.min[2]); this.high = m.max[1] - m.min[1]; }
  /** places its pieces round its own middle */
  draw() {
    const g = this.g; for (const m of this.pool) m.visible = false; this.n = 0; if (!g) return; this.size(); const F = this.F, M = this.M.makeTranslation(-this.mid.x, -this.mid.y, -this.mid.z);
    if (F) { this.motion.step(F, this.use); this.motion.draw(F, M, F.names, this); g.parts.forEach((p, i) => this.put(JUNK[p][0], this.K.multiplyMatrices(M, junkAt(F, i, JUNK[p][1], this.J)))); return; }
    const hy = hybridOf(g), a = hy ? hy.body : g.a; this.put(a, M); if (hy) { const m = HOLDS[a].mate, q = WELDED[hy.with] ?? 0.72; this.put(hy.with, this.K.multiplyMatrices(M, this.J.makeScale(q, q, q).setPosition(m?.[0] ?? 0.085, m?.[1] ?? 0.02, m?.[2] ?? 0.13))); }
    g.parts.forEach((p, i) => { const z = JUNK[p][1] * 0.4; this.put(JUNK[p][0], this.K.multiplyMatrices(M, this.J.makeScale(z, z, z).setPosition(i % 2 ? 0.065 : -0.065, 0, 0.12 + i * 0.13))); });
  }
  /** where a point of the gun is in the scene */
  at(p: readonly number[], o: THREE.Vector3) { return o.set(p[0] - this.mid.x, p[1] - this.mid.y, p[2] - this.mid.z).applyMatrix4(this.group.matrixWorld); }
}
export class WeldShow {
  on = false; /** false: no bright flashes, for people they bother */ bright = true; /** seconds until the new gun is there */ readonly one: number = WELD.one; private made: { scene: THREE.Scene; cam: THREE.PerspectiveCamera; mat: THREE.MeshStandardMaterial; hot: THREE.MeshStandardMaterial; a: Shown; b: Shown; n: Shown; fx: Fx; glow: Glows; ring: THREE.Mesh; heat: THREE.PointLight; back: THREE.ShaderMaterial; air: Air } | null = null; private r: THREE.WebGLRenderer | null = null; private kit: Pack | null = null; private low = false; private t = 0; private clock = 0; private calm = false; private flash = true; private shots = 0; private owe = 0; private done: (() => void) | null = null; private v = new THREE.Vector3(); private m4 = new THREE.Matrix4(); private mid4 = new THREE.Matrix4();
  /** whoever draws hands over the graphics card once */
  use(r: THREE.WebGLRenderer, kit: Pack, low: boolean) { if (this.r !== r || this.kit !== kit) this.made = null; this.r = r; this.kit = kit; this.low = low; }
  get able() { return !!this.r && !!this.kit; }
  private build() {
    if (this.made || !this.r || !this.kit) return this.made; const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, 0.1, 30), mat = kitMaterial({ key: "weld", fade: false }), hot = kitMaterial({ key: "weld", fade: false }), low = this.low;
    const back = new THREE.ShaderMaterial({ depthWrite: false, depthTest: false, uniforms: { k: { value: 0 }, w: { value: 1 } }, vertexShader: "varying vec2 v; void main(){ v=position.xy; gl_Position=vec4(position.xy,1.,1.); }", fragmentShader: "varying vec2 v; uniform float k,w; void main(){ vec2 q=(v-vec2(0.,.16))*vec2(min(w,1.6),1.); float d=length(q); vec3 c=mix(vec3(.105,.066,.036),vec3(.010,.013,.014),smoothstep(.05,1.15,d)); c+=vec3(1.,.52,.18)*k*exp(-d*d*7.)*.5; gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}" }), wall = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), back); wall.frustumCulled = false; wall.renderOrder = -10; scene.add(wall);
    const b = new Build(this.kit); for (let i = 0; i < 4; i++) b.box(2.6, 0.07, 0.235, [0x8a5c34, 0x7c5230, 0x91623a, 0x75492a][i], 0, -0.07, -0.36 + i * 0.24); b.box(2.6, 0.12, 0.05, 0x5c3a20, 0, -0.16, 0.5); for (const s of [-1, 1]) b.box(0.05, 0.11, 0.3, 0x5a646a, s * 0.95, 0, -0.1).box(0.16, 0.035, 0.05, 0xb9803a, s * 0.95, 0.06, 0.02); const bench = b.mesh(mat)!; bench.receiveShadow = true; scene.add(bench);
    scene.add(new THREE.HemisphereLight(0xa9c4d8, 0x5a4634, 1.5)); const key = new THREE.DirectionalLight(0xfff0dc, 2.7); key.position.set(-1.6, 3.4, 2.4); key.castShadow = !low; key.shadow.mapSize.set(1024, 1024); Object.assign(key.shadow.camera, { left: -1.3, right: 1.3, top: 1.4, bottom: -1.2, near: 0.5, far: 8 }); key.shadow.normalBias = 0.012; key.shadow.bias = -0.0008; const rim = new THREE.DirectionalLight(0x7fb8ff, 2.3); rim.position.set(2, 1.6, -2.4); const heat = new THREE.PointLight(0xff8a3a, 0, 4, 1.4); heat.position.set(0, 0.55, 0.35); scene.add(key, rim, heat);
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.965, 1, 96), new THREE.MeshBasicMaterial({ color: 0xffe2b0, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); ring.position.set(0, 0.42, 0); scene.add(ring);
    const fx = new Fx(scene, low ? 0.3 : 0.6), glow = new Glows(scene, 40), me = this; this.made = { scene, cam, mat, hot, a: new Shown(scene, this.kit, hot), b: new Shown(scene, this.kit, hot), n: new Shown(scene, this.kit, hot), fx, glow, ring, heat, back, air: { fx, G: glow, low, get flash() { return me.flash; }, get still() { return me.calm; }, k: 1, size: 0.62 } }; return this.made;
  }
  /** makes the shaders ahead of time: call it when a bench opens */
  ready() { const q = this.build(); if (!q || this.on) return; try { this.r!.compile(q.scene, q.cam); } catch { /* it is made when it is first drawn */ } }
  start(a: Gun, b: Gun, now: Gun, o: { calm: boolean; done: () => void }): boolean {
    const q = this.build(); if (!q) return false; q.a.set(a); q.b.set(b); q.n.set(now); this.t = 0; this.clock += 20; this.shots = 0; this.owe = 0; this.calm = o.calm; this.flash = this.bright; this.done = o.done; this.on = true; q.fx.clear(); for (const s of [q.a, q.b, q.n]) s.use.still = true; q.n.use.still = o.calm; return true;
  }
  /** over, or skipped */
  end() { if (!this.on) return; this.on = false; const d = this.done; this.done = null; d?.(); }
  frame(r: THREE.WebGLRenderer, dt: number, w: number, h: number) {
    const q = this.made; if (!q || !w || !h) { this.end(); return; } dt = Math.min(dt, 0.05); const t = (this.t += dt), C = (this.clock += dt), calm = this.calm, cam = q.cam, { a, b, n, fx, glow } = q; fx.at(C); glow.begin(); if (t >= WELD.end) { this.end(); return; }
    // the camera: as near as the longest gun allows, a little above the middle of the picture where the words leave room
    const wide = w / h > 1, near = calm ? 1 : ease((t - WELD.one) / 0.75), L = Math.max(0.5, a.len, b.len, n.len), need = L * 1.3 + (Math.max(0.4, n.len * 1.05) * 1.36 - L * 1.3) * near, /* it comes closer to the new gun, whatever its size */ T = Math.tan((cam.fov * Math.PI) / 360), up = Math.max(0, Math.max(n.high, (1 - near) * Math.max(a.high, b.high)) * 0.5 - 0.36), D = Math.max(need / (2 * T * (w / h)), Math.max(need * 0.66, n.high * 1.5) / (2 * T * (wide ? 0.72 : 0.5))); cam.aspect = w / h; cam.position.set(0, 0.44 + up + D * 0.24, D * 0.97); cam.lookAt(0, (wide ? 0.27 : 0.2) + up, 0); cam.setViewOffset(w, h, 0, h * (wide ? 0.05 : 0.04), w, h); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); q.back.uniforms.w.value = w / h;
    // white heat: up while they melt, down as the new one cools
    const heat = calm ? 0 : t < WELD.one ? ease((t - 0.26) / (WELD.one - 0.26)) : Math.exp(-(t - WELD.one) * 5.2), y = 0.42; q.hot.emissive.setRGB(1, 0.36 + 0.5 * heat, 0.1 + 0.62 * heat * heat); q.hot.emissiveIntensity = heat * heat * 3.4; q.heat.intensity = heat * 9; q.back.uniforms.k.value = heat;
    const one = calm || t >= WELD.one; a.group.visible = b.group.visible = !one; n.group.visible = one;
    if (!one) { const k = cl(t / WELD.touch) ** 2.4, gap = L * 1.35 * (1 - k), jit = t > WELD.touch ? 0.006 * Math.sin(t * 160) : 0; let s = -1; for (const g of [a, b]) { g.draw(); g.group.position.set(s * gap + jit * s, Math.max(y - s * 0.09 * (1 - k * 0.7) - 0.02, g.high * TOP * 0.52 + 0.02), s * 0.05); g.group.rotation.set(0, Math.PI / 2 - s * 0.25 * (1 - k), s * 0.22 * (1 - k), "YXZ"); g.group.scale.setScalar(TOP); s = 1; }
      if (t > WELD.touch - 0.04) { this.owe += dt * (this.low ? 70 : 170); for (; this.owe >= 1; this.owe--) { const e = Math.random() * 6.283, v = 0.8 + Math.random() * 2; fx.p((Math.random() - 0.5) * 0.3, y + (Math.random() - 0.5) * 0.12, 0.08, Math.cos(e) * v, Math.sin(e) * v + 0.7, Math.random() * 0.9, 6, Math.random() < 0.4 ? 0xfff2cc : 0xffa640, 1, 0.016, 0.004, 0.25 + Math.random() * 0.3, 1, 0.6); } glow.add(0, y, 0.12, 0.3 + heat * 0.4, 0xffc27a, heat * (this.flash ? 1 : 0.5)); } }
    else {
      const e = calm ? 1 : ease((t - WELD.one) / 0.5), k = t - WELD.one, U = n.use; if (!calm && this.shots === 0) { this.shots = 1; const f = this.flash; for (let i = 0; i < (this.low ? 26 : 60); i++) { const w0 = Math.random() * 6.283, v = 1 + Math.random() * 2.8; fx.p(0, y, 0.05, Math.cos(w0) * v, Math.sin(w0) * v + 0.4, Math.random() * 1.2, 4.5, i % 3 ? 0xffb050 : 0xfff2cc, 1, 0.02, 0.004, 0.35 + Math.random() * 0.45, 1, 1); } fx.p(0, y, 0.2, 0, 0, 0, 0, f ? 0xfff6e2 : 0xffc890, f ? 0.8 : 0.25, L * 0.3, L * 0.62, 0.13); for (let i = 0; i < 7; i++) fx.p((Math.random() - 0.5) * 0.5, y - 0.05, -0.05, (Math.random() - 0.5) * 0.3, 0.35, 0, -0.1, 0x9a9288, 0.2, 0.1, 0.34, 0.8, 0, 1, 0.16); }
      U.t = C; U.dt = dt; U.rate = 2.6; const fires = !calm && t > WELD.fire && this.shots === 1; if (fires) this.shots = 2; U.shots = this.shots; U.reload = !calm && t > WELD.fire + 0.22 ? Math.min(0.99, (t - WELD.fire - 0.22) / 0.5) : -1; U.speed = !calm && k < 0.5 ? 2 : 0;
      n.draw(); n.group.position.set(0, Math.max(y - 0.04 + 0.1 * e, n.high * 0.56 + 0.02 + 0.03 * e), 0.04); n.group.rotation.set(0.06, Math.PI / 2 + (calm ? -0.42 : -0.2 - 0.62 * k), 0, "YXZ"); n.group.scale.setScalar((0.92 + 0.12 * e) * (calm ? 1 : 1 + 0.08 * Math.exp(-k * 9))); n.group.updateMatrixWorld(true);
      if (n.F) { this.m4.multiplyMatrices(n.group.matrixWorld, this.mid4.makeTranslation(-n.mid.x, -n.mid.y, -n.mid.z)); n.motion.air(n.F, this.m4, q.air); if (fires) { const m = n.at(n.F.muzzle[0], this.v), E = n.group.matrixWorld.elements; flashOut(n.F, m.x, m.y, m.z, Math.atan2(E[10], E[8]), q.air); } }
      const rk = cl(k / 0.42), rm = q.ring.material as THREE.MeshBasicMaterial; q.ring.visible = !calm && rk < 1; q.ring.scale.setScalar(0.1 + L * 0.72 * (1 - (1 - rk) ** 3)); rm.opacity = (1 - rk) ** 2 * (this.flash ? 0.9 : 0.35); q.ring.lookAt(cam.position); if (!calm) glow.add(0, y + 0.02, -0.9, 0.7, 0xffb060, 0.55 * Math.exp(-k * 6));
    }
    if (!one) q.ring.visible = false; glow.end(); const fade = kitUniforms.uFade.value, shine = kitUniforms.uGlow.value, exp = r.toneMappingExposure; kitUniforms.uFade.value = 0; kitUniforms.uGlow.value = 1.4; r.toneMappingExposure = 1.15; fx.tick(C); r.render(q.scene, cam); kitUniforms.uFade.value = fade; kitUniforms.uGlow.value = shine; r.toneMappingExposure = exp;
  }
}
export const weldShow = new WeldShow();
