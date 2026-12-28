/** What the later eight look like at work: which clip each shows and what it does to the air around it. Reads core/late.ts, never changes it.
 *  Everything is pooled: one sheet of floor marks and one mesh for every thrown line, a draw call each. Sparks and steam go through Fx, lights through Glows. */
import * as THREE from "three";
import { DT } from "../core/data";
import { L8 } from "../core/late";
import { St, type Ev, type FoeE, type Sim } from "../core/sim";
import type { ClipName } from "./anim";
import type { Hands } from "./armfx";
import type { AddOpts } from "./crowd";

const TAU = Math.PI * 2, clamp = (v: number, a = 0, b = 1) => (v < a ? a : v > b ? b : v), R = Math.random;
/** kinds of floor mark */
const SOOT = 0, LED = 1, LEADER = 2, AIM = 3, HEAT = 4;
const CABLE = [0xf07a2a, 0x9a3c10], STEEL = 0xc8d2d6, RED = 0xff3a30, /** the pack's own color. Red on the floor means danger, and this is not that */ BRONZE = 0xffbe6e;
/** height of a neck, for marks and the light in their eyes */
export const LATE_HEAD: Record<string, number> = { waxer: 1.98, wether: 2.12, tether: 1.8, kettle: 1.7, stilt: 2.62, moth: 1.16, halves: 1.72, snuffer: 2.4 };
/** how tall it stands just now */
export const lateHead = (f: FoeE, h: number) => (f.half ? 1.42 : f.down > 0 && f.stun > 0 ? 0.5 : h);
export const LATE_WEIGHT: Record<string, number> = { kettle: 0.55, wether: 0.7, stilt: 0.85, moth: 1.5, snuffer: 0.9 };

/** what is changed about one of them before it is drawn */
export interface Look { m: string; clip: ClipName; t: number; x: number; y: number; z: number; yaw: number }
interface Who { m: string; /** when it let fly */ threw: number; over: boolean; ph: number; seen: number; foot: number }

/** Thrown and hauled lines: round cable with a hook, rebuilt each frame while one is out */
class Ropes {
  mesh: THREE.Mesh; private n = 0; private i = 0; private p: THREE.BufferAttribute; private c: THREE.BufferAttribute; private ix: THREE.BufferAttribute; private g = new THREE.BufferGeometry(); private col = new THREE.Color(); private q = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
  constructor(scene: THREE.Object3D, max = 900) {
    this.p = new THREE.BufferAttribute(new Float32Array(max * 3), 3); this.c = new THREE.BufferAttribute(new Float32Array(max * 3), 3); this.ix = new THREE.BufferAttribute(new Uint16Array(max * 6), 1); for (const a of [this.p, this.c, this.ix]) a.setUsage(THREE.DynamicDrawUsage);
    this.g.setAttribute("position", this.p); this.g.setAttribute("color", this.c); this.g.setIndex(this.ix); this.mesh = new THREE.Mesh(this.g, new THREE.MeshBasicMaterial({ vertexColors: true, fog: false })); this.mesh.frustumCulled = false; this.mesh.visible = false; scene.add(this.mesh);
  }
  /** a tube through n points. at(k, v) gives the point k of the way along, r its thickness, col two colors in turn */
  tube(n: number, at: (k: number, v: THREE.Vector3) => void, r: (k: number) => number, col: number[], lit: number) {
    const S = 5, [a, b, d, u] = this.q, P = this.p.array as Float32Array, C = this.c.array as Float32Array, I = this.ix.array as Uint16Array; if (this.n + n * S > this.p.count) return; const o = this.n;
    for (let i = 0; i < n; i++) {
      const k = i / (n - 1); at(k, a); at(Math.min(1, k + 0.02), b); at(Math.max(0, k - 0.02), d); b.sub(d).normalize(); u.set(0, 1, 0).addScaledVector(b, -b.y).normalize(); d.crossVectors(b, u); this.col.setHex(col[i % col.length]); const w = r(k);
      for (let j = 0; j < S; j++) { const t = (j / S) * TAU, c = Math.cos(t), s = Math.sin(t), v = (this.n++) * 3; P[v] = a.x + (u.x * c + d.x * s) * w; P[v + 1] = a.y + (u.y * c + d.y * s) * w; P[v + 2] = a.z + (u.z * c + d.z * s) * w; const l = lit * (0.55 + 0.45 * c); C[v] = this.col.r * l; C[v + 1] = this.col.g * l; C[v + 2] = this.col.b * l; }
    }
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < S; j++) { const p = o + i * S + j, q = o + i * S + ((j + 1) % S); I[this.i++] = p; I[this.i++] = q; I[this.i++] = p + S; I[this.i++] = q; I[this.i++] = q + S; I[this.i++] = p + S; }
  }
  end() { this.mesh.visible = this.i > 0; if (this.i) { this.g.setDrawRange(0, this.i); for (const a of [this.p, this.c]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n * 3); a.needsUpdate = true; } this.ix.clearUpdateRanges(); this.ix.addUpdateRange(0, this.i); this.ix.needsUpdate = true; } this.n = this.i = 0; }
}
/** flat marks on the floor, dealt out again each frame */
class Floor {
  mesh: THREE.Mesh; private n = 0; private g = new THREE.InstancedBufferGeometry(); private at: THREE.InstancedBufferAttribute[]; private col = new THREE.Color(); u = { uT: { value: 0 } };
  constructor(scene: THREE.Object3D, private max = 150) {
    this.g.setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); this.g.setIndex([0, 1, 2, 0, 2, 3]);
    this.at = ["aP", "aS", "aC"].map((k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); a.setUsage(THREE.DynamicDrawUsage); this.g.setAttribute(k, a); return a; });
    this.mesh = new THREE.Mesh(this.g, new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, uniforms: this.u,
      vertexShader: `attribute vec4 aP; attribute vec4 aS; attribute vec4 aC; varying vec2 vP; varying vec4 vS; varying vec4 vC; varying float vR; void main(){ vP=position.xy; vS=aS; vC=aC; vR=aP.w; float c=cos(aS.y),s=sin(aS.y); vec2 q=position.xy*vec2(aP.w,aS.z); q=vec2(c*q.x-s*q.y,s*q.x+c*q.y); gl_Position=projectionMatrix*viewMatrix*vec4(aP.x+q.x,aP.y,aP.z+q.y,1.); }`,
      fragmentShader: `uniform float uT; varying vec2 vP; varying vec4 vS; varying vec4 vC; varying float vR;
        float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
        void main(){ float d=length(vP),a=0.; int k=int(vS.x+.5); vec3 c=vC.rgb;
          if(k==${SOOT}){ if(d>1.)discard; vec2 q=vP/max(d,.01); float n=n2(q*3.+vec2(uT*.5,vS.w))*.55+n2(vP*5.-uT*.35)*.45; a=smoothstep(1.,.12,d+n*.42-.1)*vC.a; gl_FragColor=vec4(c*a,a); return; }
          if(k==${LED}){ if(d>1.)discard; float w=atan(vP.y,vP.x); a=smoothstep(.13,.05,abs(d-.84))*smoothstep(1.02,.86,abs(w)); a=max(a,smoothstep(.12,.05,abs(abs(vP.y)*.8+vP.x-1.02))*step(abs(vP.y),.26)); } // an open bow, its point toward the leader
          else if(k==${LEADER}){ if(d>1.)discard; float w=atan(vP.y,vP.x)/6.2832; a=smoothstep(.055,.02,abs(d-.93)); float n=abs(fract(w*8.+uT*.12)-.5)*2.; a=max(a,step(.64,d)*step(d,.86)*smoothstep(.1,.02,abs(n-(.86-d)*2.4))); }
          else if(k==${AIM}){ float x=(vP.x*.5+.5)*vR*2., e=abs(vP.y); a=smoothstep(.3,.18,e)*step(.42,fract(x*1.3-uT*3.))*.9+smoothstep(.12,.0,abs(e-.86))*.75+.1; a*=smoothstep(0.,.05,vP.x*.5+.5)*(.5+.5*vS.w); }
          else { if(d>1.)discard; float n=n2(vP*4.+uT*.8); a=(1.-d)*(1.-d)*(.7+.6*n); }
          a*=vC.a; gl_FragColor=vec4(c*a,1.);
          #include <colorspace_fragment>
          gl_FragColor.a=a*(k==${AIM}?.75:.45); }`.replace(/\n\s+#include/g, "\n#include") })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 4; this.mesh.visible = false; scene.add(this.mesh);
  }
  /** w: half width where it is not round */
  put(k: number, x: number, z: number, r: number, col: number, a: number, turn = 0, w = r, own = 0) { if (this.n >= this.max || a < 0.01) return; const c = this.col.setHex(col), i = this.n++; this.at[0].setXYZW(i, x, 0.045 + k * 0.002, z, r); this.at[1].setXYZW(i, k, turn, w, own); this.at[2].setXYZW(i, c.r, c.g, c.b, a); }
  end() { const n = this.n; this.n = 0; this.g.instanceCount = n; this.mesh.visible = n > 0; if (n) for (const a of this.at) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; } }
}

export class LateFx {
  private who = new Map<number, Who>(); private ropes: Ropes; private floor: Floor; private frame_ = 0; /** a line that let go: it whips back */ private loose: { x: number; y: number; id: number; t: number }[] = []; private hookAt = -9; private reach: { x: number; y: number; id: number; t: number }[] = []; private out: { x: number; y: number; t: number }[] = []; k: Look = { m: "", clip: "idle", t: 0, x: 0, y: 0, z: 0, yaw: 0 };
  constructor(scene: THREE.Object3D) { this.ropes = new Ropes(scene); this.floor = new Floor(scene); }
  clear() { this.who.clear(); this.loose = []; this.reach = []; this.out = []; }
  /** builds its shaders while the loading words still cover the street */
  ready(x: number, z: number) { this.floor.put(SOOT, x, z, 0.1, 0, 0.02); this.floor.end(); this.ropes.tube(3, (k, v) => v.set(x + k, -60, z), () => 0.01, [0], 1); this.ropes.end(); }
  private w(id: number): Who { let q = this.who.get(id); if (!q) this.who.set(id, (q = { m: "", threw: -9, over: false, ph: R() * 9, seen: 0, foot: 0 })); q.seen = this.frame_; return q; }
  /** the mesh of one of two halves, if it is one */
  mesh(id: number): string { return this.who.get(id)?.m ?? ""; }
  /** steam or dust, n a second */
  private some(H: Hands, n: number) { return R() < n * H.dt * H.k; }
  private steam(H: Hands, x: number, y: number, z: number, vx: number, vy: number, vz: number, a: number, s: number, life: number, col = 0xe8f0f0) { H.fx.p(x, y, z, vx, vy, vz, -0.6, col, a, s, s * 3.2, life, 0, 1.6); }

  /** Before it is drawn: its clip, where it stands, how hot it is. In H the clock of the picture, q what the common rules chose. */
  look(f: FoeE, s: Sim, H: Hands, o: AddOpts, q: Look, sp: number, dt: number) {
    const T = H.T, w = this.w(f.id), fx = H.fx, frozen = f.frz > 0, c = Math.cos(f.face), n = Math.sin(f.face);
    if (o.flash && f.hitT >= 0.1) o.flash = Math.min(o.flash, f.k === "snuffer" ? 0.15 : 0.25); // about to strike they brighten, but keep their colors
    switch (f.k) {
      case "waxer": if (this.some(H, 0.7) && f.st !== St.sleep) { fx.p(q.x + (R() - 0.5) * 0.5, 1.2, q.z + (R() - 0.5) * 0.4, 0, -0.2, 0, 7, 0xffd860, 1, 0.05, 0.03, 0.55, 0, 0.2); if (R() < 0.35) fx.stain(q.x, q.z, 0.2 + R() * 0.12, 0xb88a2c, 0.75, 14); } break;
      case "wether": if (f.rung && f.stun > 0) { q.clip = "scream"; q.t = 1.35 * (1 - clamp(f.stun / 0.7)); } break;
      case "tether": {
        if (frozen) break; if (f.pulls) { q.clip = "haul"; w.ph += dt; q.t = w.ph; } else if (T - w.threw < 0.4 && f.st !== St.wind) { q.clip = "strike"; q.t = T - w.threw; } break;
      }
      case "kettle": {
        const h = f.heat; o.hot = h + (h > 0.55 ? Math.sin(T * 26 + f.id) * 0.09 * h : 0); if (frozen) break;
        if (f.act === 1) { const k = 1 - clamp(f.actT / L8.swell); q.clip = "boil"; q.t = T; o.hot = 1 + 0.35 * k; o.scale = (o.scale ?? 1) * (1 + 0.13 * k); o.squash = 0.05 * Math.sin(T * 44) * k; }
        if (h > 0.4) { q.x += Math.sin(T * 61 + f.id) * 0.022 * h * h; q.yaw += Math.sin(T * 47) * 0.05 * h * h; }
        const X = q.x + c * 0.42, Z = q.z + n * 0.42, full = f.act === 1; if (this.some(H, 1.2 + 13 * h * h + (full ? 10 : 0))) this.steam(H, X, 1.66, Z, c * (0.5 + 1.8 * h) + (R() - 0.5) * 0.5, 0.9 + 2.2 * h, n * (0.5 + 1.8 * h) + (R() - 0.5) * 0.5, 0.16 + 0.12 * h, 0.07 + 0.06 * h, 0.6 + 0.35 * h);
        if (h > 0.5 && this.some(H, 16 * h)) { const a = R() * TAU; this.steam(H, q.x + Math.cos(a) * 0.42, 0.75 + (R() < 0.5 ? 0.42 : 0), q.z + Math.sin(a) * 0.42, Math.cos(a) * 2, 0.25, Math.sin(a) * 2, 0.26, 0.05, 0.4); } // out of the seams
        break;
      }
      case "stilt": {
        if (f.down > s.t) { const left = f.down - s.t; q.clip = "fall"; q.t = left > 0.5 ? Math.min(0.86, (L8.lie - left) * 1.7) : 0.86 * (left / 0.5); w.over = false; break; } if (frozen) break;
        if (f.act === 1) { w.over = true; w.ph += dt * 1.25; q.clip = "over"; q.t = w.ph; q.y = 0.55 * f.up; }
        else if (w.over) { w.over = false; this.landed(q.x, q.z, H); } else if (f.up > 0) q.y = 0.55 * f.up;
        if (sp > 0.6 && f.act !== 1 && (w.foot -= dt * sp) < 0) { w.foot = 1.2; if (H.fit(1)) fx.p(q.x + (R() - 0.5) * 0.6, 0.08, q.z + (R() - 0.5) * 0.6, 0, 0.4, 0, 0, 0xa8a090, 0.3, 0.12, 0.45, 0.5, 0); }
        break;
      }
      case "moth": {
        if (frozen) break; const st = q.clip; if (st !== "strike" && st !== "windup") { w.ph += dt * (1 + 0.03 * (f.id % 7)); q.clip = sp > 4.2 && f.act !== 1 ? "rush" : "walk"; q.t = w.ph; }
        const d = f.act === 1 ? Math.hypot(f.ox - f.x, f.oy - f.y) : 9; q.y = (f.act === 1 ? clamp(1.5 - d * 0.32) * 1.1 : 0) + Math.sin(T * 2.3 + f.id * 1.7) * 0.16; o.scale = 1.12 + ((f.id * 37) % 13) / 60; if (f.st === St.sleep) { q.clip = "fall"; q.t = 0.88; q.y = 0; }
        if (this.some(H, 0.7)) fx.p(q.x, q.y + 1.05, q.z, (R() - 0.5) * 0.5, -0.2, (R() - 0.5) * 0.5, 0.1, 0xe8cf9a, 0.42, 0.05, 0.2, 1.1, 0, 1); break;
      }
      case "halves": {
        if (!f.half) break; w.m ||= f.id & 1 ? "half_a" : "half_b"; q.m = w.m; o.scale = (o.scale ?? 1) * 0.84; if (f.stun > 0 && !w.over) { q.clip = "stagger"; q.t = 0.68 * (1 - clamp(f.stun / 0.45)); if (q.t > 0.6) w.over = true; } else w.over = true; break;
      }
      case "snuffer": {
        if (frozen) break; if (f.act === 1) { q.clip = "snuff"; q.t = L8.snuff - f.actT; } else if (f.actT > 0) { q.clip = "windup"; q.t = 0.42 * (1 - clamp(f.actT / 0.42)); }
        const fast = sp > 3; if (this.some(H, fast ? 26 : 8)) fx.p(q.x + (R() - 0.5) * 0.5 - c * 0.2, 0.15 + R() * (fast ? 1.5 : 0.8), q.z + (R() - 0.5) * 0.4 - n * 0.2, -c * sp * 0.15, 0.5 + R() * 0.6, -n * sp * 0.15, -0.3, R() < 0.3 ? 0x3c3c48 : 0x0c0c10, 0.5, 0.14, 0.42, 0.8 + R() * 0.5, 0, 1); break;
      }
    }
  }
  private landed(x: number, z: number, H: Hands) { for (let i = H.fit(9); i > 0; i--) { const a = R() * TAU, v = 1.4 + R() * 1.6; H.fx.p(x + Math.cos(a) * 0.2, 0.12, z + Math.sin(a) * 0.2, Math.cos(a) * v, 0.7, Math.sin(a) * v, 0.2, 0xb4a892, 0.42, 0.22, 0.85, 0.7, 0, 2.4); } H.fx.ring(x, z, 0.2, 1.4, 0xe8d8b8, 0.28, 0.4); H.shake(0.1 * H.near(x, z)); }

  /** true: it was one of these, and nothing else needs to draw it */
  event(e: Ev, s: Sim, H: Hands, bodies: { k: string; x: number; y: number; t: number }[]): boolean {
    const x = e.x ?? 0, z = e.y ?? 0, fx = H.fx, T = H.T, k = H.k;
    switch (e.t) {
      case "deaf": fx.ring(x, z, 0.35, 0.95, 0xffd860, 0.45, 0.6, 2); if (H.fit(3)) for (let i = 0; i < 3; i++) fx.p(x + (R() - 0.5) * 0.4, 1.7, z, (R() - 0.5) * 1.5, 1.3, (R() - 0.5), 7, 0xffd860, 1, 0.06, 0.03, 0.6, 0); return true;
      case "led": { const l = this.boss(s, e.id!); if (l) fx.beam(l.x, 1.5, l.y, x, 1.2, z, 0.05, RED, 0.35, 0.8); fx.burst(x, 1.4, z, H.fit(3), 1.4, 0xff5040, { up: 2, s0: 0.06, life: 0.4 }); return true; }
      case "leadlost": fx.ring(x, z, 6, 0.4, BRONZE, 0.5, 0.75); fx.ring(x, z, 0.4, 7, 0xe8dcc0, 0.7, 0.6, 2); for (let i = 0; i < 8 * k; i++) { const a = R() * TAU, v = 1.5 + R() * 3; fx.bit(x, 1.3, z, Math.cos(a) * v, 3 + R() * 3, Math.sin(a) * v, 0.05, 0.02, 0.34, i % 3 ? 0xc82028 : 0xf0e6d0, 3); } return true;
      case "line": this.w(e.id!).threw = T; fx.burst(x, 1.5, z, H.fit(4), 3, 0xffb070, { ang: Math.atan2(e.r! - z, e.a! - x), cone: 0.5, s0: 0.06, life: 0.25 }); return true;
      case "lineon": this.hookAt = T; fx.ring(x, z, 1.5, 0.3, 0xff8a3a, 0.3, 1, 4); fx.burst(x, 1.1, z, 10, 3.4, 0xffc890, { s0: 0.08, up: 2, life: 0.35 }); H.shake(0.3); { const f = s.foes.find((q) => q.id === e.id); if (f) H.kick(Math.atan2(f.y - z, f.x - x), 0.35); } return true;
      case "lineoff": if (this.loose.length < 4) this.loose.push({ x, y: z, id: e.id!, t: T }); if (T - this.hookAt > 0.05 && Math.hypot(x - s.x, z - s.y) < 0.3) fx.burst(x, 1, z, 6, 2.5, 0xffb070, { s0: 0.07, life: 0.3 }); return true;
      case "boil": { const h = e.n ?? 0, f = s.foes.find((q) => q.id === e.id), a = f?.face ?? 0; for (let i = H.fit(Math.round(3 + 6 * h)); i > 0; i--) this.steam(H, x + Math.cos(a) * 0.42, 1.68, z + Math.sin(a) * 0.42, Math.cos(a) * 2.4 + (R() - 0.5), 2 + 2 * h * R(), Math.sin(a) * 2.4 + (R() - 0.5), 0.5, 0.12, 0.6); fx.ring(x, z, 0.4, 0.8 + 0.8 * h, h > 0.7 ? 0xff5a2a : 0xffa050, 0.35, 0.5 + 0.4 * h); return true; }
      case "scald": {
        const r = e.r ?? L8.steam, nr = H.near(x, z); fx.ring(x, z, 0.4, r * 1.3, 0xffffff, 0.45, H.flash ? 0.9 : 0.5, 4); fx.ring(x, z, 0.4, r, 0xffd8c0, 0.7, 0.7); H.light(x, z, r * 1.3, 0xffb080, 0.6, 0.3); H.shake(0.4 * nr); H.kick(Math.atan2(s.y - z, s.x - x), 0.3 * nr);
        for (let i = 0; i < 34 * k; i++) { const a = (i / (34 * k)) * TAU + R() * 0.3, v = r * (1.5 + R() * 1.5); this.steam(H, x + Math.cos(a) * 0.4, 0.5 + R() * 0.9, z + Math.sin(a) * 0.4, Math.cos(a) * v, 0.6 + R() * 1.4, Math.sin(a) * v, 0.55, 0.28, 0.8 + R() * 0.6, i % 3 ? 0xf2f6f6 : 0xffd9c4); }
        for (let i = 0; i < 14 * k; i++) { const a = R() * TAU, v = 2 + R() * 4; fx.p(x, 1, z, Math.cos(a) * v, 2 + R() * 3, Math.sin(a) * v, 10, 0xffe0c0, 0.9, 0.06, 0.03, 0.6); } fx.stain(x, z, r * 0.7, 0x1c2022, 0.35, 12); return true;
      }
      case "over": return true;
      case "trip": this.landed(x, z, H); H.fx.rubble(x, z, Math.round(4 * k), 3, 0xb08a54, 0.14); H.shake(0.14 * H.near(x, z)); return true;
      case "flutter": for (let i = 0; i < 9 * k; i++) { const a = R() * TAU, r = 0.6 + R() * 0.9; fx.p(x + Math.cos(a) * r, 1.6 + R(), z + Math.sin(a) * r, -Math.sin(a) * 1.4, -0.15, Math.cos(a) * 1.4, 0.05, 0xf0d8a4, 0.4, 0.07, 0.4, 1.6, 0, 0.5); } return true;
      case "split": {
        for (let i = bodies.length - 1; i >= 0; i--) if (bodies[i].k === "halves" && T - bodies[i].t < 0.2 && Math.hypot(bodies[i].x - x, bodies[i].y - z) < 0.5) { bodies.splice(i, 1); break; } // it does not lie down: it comes apart
        const a0 = Math.atan2(z - s.y, x - s.x) + Math.PI / 2, c = Math.cos(a0), n = Math.sin(a0); for (let i = 0; i < 6; i++) { const h = 0.5 + i * 0.22; fx.beam(x - c * 0.7, h, z - n * 0.7, x + c * 0.7, h + (R() - 0.5) * 0.3, z + n * 0.7, 0.045, 0xff3a30, 0.16 + i * 0.03, 1); }
        for (let i = 0; i < 12 * k; i++) { const v = (1 + R() * 2.6) * (i & 1 ? 1 : -1); fx.bit(x, 0.5 + R(), z, c * v, 2.5 + R() * 3, n * v, 0.03, 0.03, 0.22, 0xe2332c, 3.5, 0.4); } for (let i = 0; i < 8 * k; i++) { const g = i & 1 ? 1 : -1, v = g * (0.8 + R() * 1.6); fx.p(x, 0.8 + R() * 0.6, z, c * v, 1.2, n * v, 2, g > 0 ? 0xeee8da : 0x24242e, 0.8, 0.16, 0.1, 0.9, 0, 1.5); }
        fx.ring(x, z, 0.2, 1.3, 0xf4e4d4, 0.28, 0.6); H.shake(0.12 * H.near(x, z)); return true;
      }
      case "reach": if (this.reach.length < 6) { const l = s.foes.find((q) => q.id === e.id); if (l) this.reach.push({ x: l.ox, y: l.oy, id: l.id, t: T }); } return true;
      case "snuffed": {
        this.out.push({ x, y: z, t: T }); if (this.out.length > 5) this.out.shift(); fx.ring(x, z, 4.5, 0.3, 0xffc478, 0.45, 0.8); for (let i = 0; i < 26 * k; i++) { const a = R() * TAU, v = 0.6 + R() * 2; fx.p(x + Math.cos(a) * 0.2, 2.4, z + Math.sin(a) * 0.2, Math.cos(a) * v, 0.8 - R() * 2.4, Math.sin(a) * v, 0.8, i % 4 ? 0x0a0a0e : 0x34343e, 0.72, 0.2, 0.95, 1.2 + R() * 0.8, 0, 1.4); }
        for (let i = 0; i < 6; i++) fx.p(x, 2.5, z, (R() - 0.5) * 0.3, 0.9, (R() - 0.5) * 0.3, -0.1, 0x8a8a94, 0.4, 0.08, 0.7, 2, 0, 0.3, i * 0.16); fx.burst(x, 2.4, z, 6, 1.4, 0xffb050, { s0: 0.06, up: 0.6, life: 0.6 }); return true;
      }
      case "darkrun": for (let i = 0; i < 14 * k; i++) { const a = R() * TAU, v = 1 + R() * 2; fx.p(x, 0.3 + R() * 1.4, z, Math.cos(a) * v, 0.6, Math.sin(a) * v, -0.2, 0x08080c, 0.7, 0.25, 0.8, 0.7, 0, 2); } return true;
      case "siege": fx.ring(x, z, 0.5, 5, 0xff6a3a, 0.6, 0.7, 4); H.shake(0.18); return true; case "twosides": { const a = Math.atan2(z - s.y, x - s.x); fx.ring(s.x + Math.cos(a) * 7, s.y + Math.sin(a) * 7, 0.6, 6, 0xff7a4a, 0.6, 0.5, 4); return true; }
      case "kill": if (e.k && e.k in LATE_HEAD) this.gone(e.k, x, z, H); return false;
    }
    return false;
  }
  /** what each leaves in the air when it drops */
  private gone(k: string, x: number, z: number, H: Hands) {
    const fx = H.fx, q = H.k; const bits = (n: number, c: number[], sx: number, sy: number, sz: number, v0 = 3) => { for (let i = H.fit(Math.round(n * q)); i > 0; i--) { const a = R() * TAU, v = v0 * (0.4 + R()); fx.bit(x, 0.9, z, Math.cos(a) * v, 2.4 + R() * 3, Math.sin(a) * v, sx, sy, sz, c[i % c.length], 5); } };
    if (k === "waxer") { bits(8, [0xffd458, 0xe8a828, 0xfff0b8], 0.12, 0.06, 0.09); fx.stain(x, z, 0.95, 0xc8962c, 0.8, 40); for (let i = 0; i < 4; i++) fx.p(x, 1.4, z, (R() - 0.5) * 0.5, 0.8, (R() - 0.5) * 0.5, -0.2, 0xc8c8c0, 0.3, 0.06, 0.5, 1.2, 0, 0.6, i * 0.1); }
    else if (k === "kettle") { for (let i = H.fit(Math.round(12 * q)); i > 0; i--) { const a = R() * TAU; this.steam(H, x, 0.8, z, Math.cos(a) * 2.2, 1.4 + R() * 1.6, Math.sin(a) * 2.2, 0.5, 0.2, 1.1); } bits(7, [0xc8733a, 0x7a3e1e, 0x6fa58c], 0.16, 0.03, 0.13, 4); }
    else if (k === "moth") for (let i = H.fit(6); i > 0; i--) fx.p(x, 1.1, z, (R() - 0.5) * 2, 0.5 * R(), (R() - 0.5) * 2, 0.2, 0xf0d8a4, 0.55, 0.1, 0.5, 0.9, 0, 1.6);
    else if (k === "snuffer") { for (let i = H.fit(Math.round(24 * q)); i > 0; i--) { const a = R() * TAU, v = R() * 2.4; fx.p(x + Math.cos(a) * 0.2, 0.3 + R() * 1.7, z + Math.sin(a) * 0.2, Math.cos(a) * v, 0.5 + R() * 1.4, Math.sin(a) * v, -0.2, i % 4 ? 0x0b0b10 : 0x3a3a46, 0.75, 0.3, 1.1, 1 + R() * 0.7, 0, 1.5); } fx.stain(x, z, 1.1, 0x0a0a0c, 0.75, 40); }
    else if (k === "stilt") bits(7, [0xc89a5a, 0x8a6236, 0x7b5a86], 0.06, 0.06, 0.4, 3.4); else if (k === "wether") bits(9, [0xc8202a, 0xe8dcc0, 0xd18a30], 0.07, 0.02, 0.3, 3.4); else if (k === "tether") bits(5, [0xe8722a, 0x9a7444], 0.05, 0.05, 0.3); else if (k === "halves") bits(5, [0xe2332c, 0xeee8da, 0x24242e], 0.04, 0.03, 0.2);
  }
  private boss(s: Sim, id: number) { const f = s.foes.find((q) => q.id === id); return f && s.foes.find((q) => q.id === f.ledBy && q.k === "wether"); }

  /** once a frame, after the glows have begun: lines, floor marks, light and the lack of it */
  frame(s: Sim, al: number, H: Hands, x: number, z: number) {
    const T = H.T, dt = H.dt, fx = H.fx, G = H.G, F = this.floor, L = (a: number, b: number) => a + (b - a) * al, lit = clamp(fx.lit.value * 1.15, 0.55, 1); F.u.uT.value = T; if (++this.frame_ % 180 === 0) for (const [id, w] of this.who) if (w.seen < this.frame_ - 90) this.who.delete(id);
    let led = 0, glow = 0; for (const f of s.foes) {
      if (!f.late && !f.led) continue; const X = L(f.px, f.x), Z = L(f.py, f.y), d2 = (X - x) ** 2 + (Z - z) ** 2; if (d2 > 380) continue;
      if (f.led && f.stun <= 0 && led++ < 60) { const l = s.foes.find((q) => q.id === f.ledBy && q.k === "wether"); F.put(LED, X, Z, f.d.r + 0.24, BRONZE, 0.5, l ? Math.atan2(l.y - Z, l.x - X) : f.face); }
      if (f.k === "wether") { const on = f.act > 0 && f.stun <= 0; F.put(LEADER, X, Z, 1.15, BRONZE, on ? 0.95 : 0.4); if (on) { const p = (T * 0.55 + f.id * 0.3) % 1; if (p < dt * 0.55) fx.ring(X, Z, 1.1, L8.led * 0.62, 0xe0a050, 1, 0.3); } G.add(X, 1.25, Z, 0.5, 0xffa040, 0.22); }
      else if (f.k === "waxer") { if (glow++ < 26 && d2 < 260) G.add(X, 2.02, Z, 0.42, 0xffa030, (0.24 + 0.07 * Math.sin(T * 11 + f.id * 3)) * (f.st === St.sleep ? 0.6 : 1)); }
      else if (f.k === "kettle") { const h = f.act === 1 ? 1.2 : f.heat; G.add(X + Math.cos(f.face) * 0.3, 0.72, Z + Math.sin(f.face) * 0.3, 0.4 + 0.5 * h, h > 0.6 ? 0xff6a24 : 0xff9040, 0.2 + 0.42 * h * h); if (h > 0.2) F.put(HEAT, X, Z, 0.9 + 1.1 * h, 0xff5a1c, 0.42 * h * h); }
      else if (f.k === "snuffer") { const deep = f.lit ? 0.45 : 0.86; F.put(SOOT, X, Z, 1.55, 0x050508, deep, 0, 1.55, f.id); if (f.act === 1) F.put(SOOT, f.ox, f.oy, 1 + 2.4 * (1 - clamp(f.actT / L8.snuff)), 0x050508, 0.8, 0, 1 + 2.4 * (1 - clamp(f.actT / L8.snuff)), f.id); }
      else if (f.k === "tether" && f.st === St.wind && f.act === 1) { const k = 1 - clamp(f.t / f.d.wind), len = L8.throwV * L8.throwLife * 0.5, c = Math.cos(f.wa), n = Math.sin(f.wa); let r = 0.8; while (r < len * 2 && s.sol(Math.floor(f.x + c * r), Math.floor(f.y + n * r)) !== 1) r += 0.4; F.put(AIM, X + c * r * 0.5, Z + n * r * 0.5, r * 0.5, f.t < 0.34 ? 0xff3a20 : 0xff8a3a, 0.45 + 0.5 * k, f.wa, 0.34, f.t < 0.34 ? 1 : 0.3); }
    }
    // the lamp runs down into the brass
    for (let i = this.reach.length - 1; i >= 0; i--) { const q = this.reach[i], f = s.foes.find((o) => o.id === q.id); if (!f || f.act !== 1 || T - q.t > 1.4) { this.reach.splice(i, 1); continue; } if (R() < 40 * dt * H.k) { const a = R() * TAU, r = 0.6 + R() * 1.2; fx.p(q.x + Math.cos(a) * r, 2.2 + (R() - 0.5) * r, q.y + Math.sin(a) * r, -Math.cos(a) * r * 2.4, 0.1, -Math.sin(a) * r * 2.4, 0, 0xffc060, 0.9, 0.07, 0.02, 0.4, 1, 0.2); } }
    for (const q of this.out) { const a = T - q.t; if (a < 9) F.put(SOOT, q.x, q.y, 2.3 * Math.min(1, 0.4 + a * 1.5), 0x07070a, 0.7 * clamp((9 - a) / 3), 0, 2.3 * Math.min(1, 0.4 + a * 1.5), q.x); }
    // lines
    for (const q of s.late.lines) { const f = s.foes.find((o) => o.id === q.id); if (f) this.line(L(f.px, f.x), L(f.py, f.y), f.face, q.x - q.vx * DT * (1 - al), q.y - q.vy * DT * (1 - al), 1.05, 0.55, T, lit, true); }
    if (s.late.hooked) { const f = s.foes.find((o) => o.id === s.late.hooked); if (f) { const X = L(f.px, f.x), Z = L(f.py, f.y), pull = 0.5 + 0.5 * Math.sin(this.w(f.id).ph * (TAU / 0.45)), age = T - this.hookAt; this.line(X, Z, f.face, x, z, 1.02, 0.1 + 0.16 * (1 - pull) + Math.max(0, 0.4 - age), T, lit, true, age < 0.3 ? 0.12 : 0.03); G.add(x, 1.05, z, 0.5, 0xff9040, 0.35 + 0.2 * pull); F.put(AIM, (X + x) / 2, (Z + z) / 2, Math.hypot(X - x, Z - z) / 2, 0xff7a30, 0.28, Math.atan2(z - Z, x - X), 0.16, 0.6); const a = Math.atan2(Z - z, X - x); if (R() < 14 * dt) fx.p(x - Math.cos(a) * 0.3, 0.08, z - Math.sin(a) * 0.3, (R() - 0.5), 0.4, (R() - 0.5), 0, 0xb0a48e, 0.4, 0.15, 0.6, 0.6, 0); } }
    for (let i = this.loose.length - 1; i >= 0; i--) { const q = this.loose[i], k = (T - q.t) / 0.3, f = s.foes.find((o) => o.id === q.id); if (k >= 1 || !f) { this.loose.splice(i, 1); continue; } const X = L(f.px, f.x), Z = L(f.py, f.y); this.line(X, Z, f.face, q.x + (X - q.x) * k, q.y + (Z - q.y) * k, 1 - 0.7 * k, 0.9 * (1 - k), T, lit, true, 0.3); }
    F.end(); this.ropes.end();
  }
  /** cable from its hand to a point, with sag, a ripple and the hook on the end */
  private line(fx: number, fz: number, face: number, x: number, z: number, h: number, sag: number, T: number, lit: number, hook: boolean, wave = 0.09) {
    const ax = fx + Math.cos(face) * 0.5 - Math.sin(face) * 0.2, az = fz + Math.sin(face) * 0.5 + Math.cos(face) * 0.2, dx = x - ax, dz = z - az, l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l, y0 = 1.4, n = Math.min(26, 6 + Math.round(l * 2.6)), sg = Math.min(sag, l * 0.2), r = 0.042;
    this.ropes.tube(n, (k, v) => { const e = Math.sin(k * Math.PI), w = Math.sin(k * 9 - T * 34) * wave * e; v.set(ax + dx * k + nx * w, y0 + (h - y0) * k - sg * 4 * k * (1 - k) + w * 0.6, az + dz * k + nz * w); }, () => r, CABLE, lit);
    if (!hook) return; const c = dx / l, s = dz / l; this.ropes.tube(8, (k, v) => { const a = -1.2 + k * 4.3, q = 0.12; v.set(x + c * (0.02 + Math.cos(a) * q), h - 0.02 + Math.sin(a) * q, z + s * (0.02 + Math.cos(a) * q)); }, (k) => 0.036 * (1 - k * 0.65), [STEEL], lit);
  }
  dispose() { for (const m of [this.ropes.mesh, this.floor.mesh]) { m.removeFromParent(); m.geometry.dispose(); (m.material as THREE.Material).dispose(); } }
}
