/** What Lord gear does to the air round it: light at rest, an arrival, marks where it steps, a streak behind a dash, and what the last foe of a peal leaves.
 *  Sparks and rings go through the pools of fx.ts, so all of it adds one draw call: the circle of signs on the ground.
 *  Light on the ground takes the set's `ground` color, which is none of the colors that warn, and everything fades when many foes are near. */
import * as THREE from "three";
import type { Fx, Glows } from "./fx";
import { LORD_SETS, lordU, runeTexture, setOf, TONES, type LordSet } from "./lordmat";

const TAU = Math.PI * 2, cl = (x: number) => Math.min(1, Math.max(0, x)), R = Math.random;
export const ENTER = 1.4;
/** soft light behind someone: the heart, the crown and both shoulders. k: how much of it. bx, by, bz: a step away from the camera, so the light never fogs the armor */
export function shineOn(g: Glows, s: string, x: number, y: number, z: number, yaw: number, t: number, h: number, k = 1, bx = 0, by = -0.1, bz = -0.75) {
  if (!(LORD_SETS as readonly string[]).includes(s)) return; x += bx; y += by; z += bz; const T = TONES[s as LordSet], c = Math.cos(yaw), n = Math.sin(yaw), w = 1 + 0.1 * Math.sin(t * 2.1) * lordU.uLive.value;
  g.add(x + n * 0.1, y + h * 0.78, z + c * 0.1, 0.8 * w, T.hue, 0.24 * k); g.add(x, y + h + 0.24, z, 0.62 * w, T.hue, 0.28 * k); for (const q of [-1, 1]) g.add(x + c * q * 0.3, y + h * 0.93, z - n * q * 0.3, 0.46, T.hue, 0.2 * k);
}
/** where the player is and what they do this frame */
export interface LordFrame { t: number; dt: number; x: number; y?: number; z: number; yaw: number; /** height of the top of the neck */ h: number; vx: number; vz: number; /** foes close by */ foes: number; dash?: boolean; /** nobody to see: down, or gone */ off?: boolean; /** the camera looks level, not from above */ level?: boolean }

export class LordFx {
  set: LordSet | "" = ""; /** reduced effects: the look stays, but nothing pulses, sparks, trails or arrives */ calm = false;
  private sig: THREE.Mesh; private u = { uR: { value: 1 }, uA: { value: 0 }, uC: { value: new THREE.Color() }, uS: { value: 0 }, uT: { value: 0 }, uRunes: { value: null as THREE.Texture | null }, uY: { value: 0 } }; private born = -99; private back = 0; private side = 0; private vb = 0; private vs = 0; private turn = 0; private was = 0; private lit = 1; private stepX = 0; private stepZ = 0; private foot = 1; private due = 0; private wave = { x: 0, z: 0, r: 0, t: -99 }; private rest = 0; private flashed = false;
  constructor(scene: THREE.Object3D, private fx: Fx, private glow: Glows) {
    this.sig = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, uniforms: this.u,
      vertexShader: "varying vec2 vP; uniform float uR; uniform float uY; void main(){ vP=position.xz; gl_Position=projectionMatrix*viewMatrix*vec4(modelMatrix[3].x+vP.x*uR,uY,modelMatrix[3].z+vP.y*uR,1.); }",
      fragmentShader: "varying vec2 vP; uniform float uR; uniform float uA; uniform float uS; uniform float uT; uniform vec3 uC; uniform sampler2D uRunes; void main(){ float d=length(vP); if(d>1.||uA<.004)discard; float w=.012/uR+.004, a=smoothstep(w*2.,w,abs(d-.97))+smoothstep(w*1.6,w*.6,abs(d-.72))*.8, n=floor(clamp(uR*11.,10.,48.)), g=atan(vP.y,vP.x)/6.2832+uT*.02; float v=(d-.75)/.19; if(v>0.&&v<1.){ vec2 r=textureGrad(uRunes,vec2(g*n/16.,(uS+clamp(v,.03,.97))/6.),vec2(dFdx(vP.x),0.)*n/16./4.,vec2(0.,dFdy(vP.y))/1.2).rg; a+=r.x*1.1+r.y*.22; } float k=6., q=abs(fract((atan(vP.y,vP.x)/6.2832-uT*.015)*k)-.5)*6.2832/k*d; a+=smoothstep(w*1.4,w*.5,q)*step(.34,d)*step(d,.7)*.6; a+=.05*smoothstep(1.,.3,d); a*=uA; gl_FragColor=vec4(uC*a,1.);\n#include <colorspace_fragment>\n gl_FragColor.a=a*.35; }" }));
    this.sig.frustumCulled = false; this.sig.renderOrder = 3; this.sig.visible = false; scene.add(this.sig);
  }
  /** what is worn: an outfit id. Anything but a Lord's armor switches all of this off */
  wear(id: string | undefined) { const s = id?.startsWith("lord_") ? setOf(id) : ""; if (s === this.set) return; this.set = s; if (s) { this.u.uRunes.value = runeTexture(); /* a quarter of a second of work, so only for those who wear them */ this.u.uC.value.setHex(TONES[s].ground); this.u.uS.value = LORD_SETS.indexOf(s); } this.sig.visible = false; this.born = -99; lordU.uRise.value = 1; }
  /** someone arrives. Costs no time: they can move at once */
  enter(t: number) { this.back = this.side = this.vb = this.vs = 0; this.wave.t = -99; if (!this.set || this.calm) { this.born = -99; return false; } this.born = t; this.flashed = false; return true; }
  /** the set's own sparks. n: how many, k: how wide */
  private puff(x: number, y: number, z: number, n: number, k: number) {
    const f = this.fx, T = TONES[this.set as LordSet]; n = Math.round(n * (0.3 + 0.7 * this.lit)); for (let i = 0; i < n; i++) { const a = R() * TAU, r = k * (0.3 + R() * 0.7), c = Math.cos(a), s = Math.sin(a), X = x + c * r * 0.4, Z = z + s * r * 0.4; switch (this.set) {
      case "ember": f.p(X, y, Z, c * r, 1.6 + R() * 2.6, s * r, -0.4, i % 3 ? 0xffb060 : 0xffe8b8, 1, 0.045, 0.012, 0.7 + R() * 0.8, 1, 0.9); break;
      case "tide": f.p(X, y + 0.5, Z, c * r * 1.8, 1.4 + R() * 2.4, s * r * 1.8, 7, i % 3 ? T.hue : 0xd0fff8, 0.9, 0.06, 0.03, 0.6 + R() * 0.4, 1, 0.6); break;
      case "thorn": f.p(X, y + 0.2, Z, c * r * 1.6, 1 + R() * 2.2, s * r * 1.6, 1.6, i % 2 ? 0x4f9a3a : 0xa8d860, 0.95, 0.085, 0.05, 0.9 + R() * 0.7, 0, 1.4); break;
      case "storm": if (i % 4) f.p(X, y + 0.4, Z, c * r * 2.4, R() * 2.4, s * r * 2.4, 0, i % 2 ? T.hue : 0xf0eaff, 1, 0.05, 0.01, 0.35 + R() * 0.3, 1, 2); else f.beam(x, y + 0.6 + R(), z, x + c * r * 1.7, y + 0.1 + R() * 0.8, z + s * r * 1.7, 0.09, T.hue, 0.16 + R() * 0.1, 0.9, 1); break;
      case "dawn": f.p(X, y, Z, c * r * 0.6, 1.8 + R() * 2.2, s * r * 0.6, -0.3, i % 2 ? 0xffe28a : 0xfffaf0, 0.9, 0.07, 0.015, 0.9 + R() * 0.7, 1, 0.7); break;
      default: f.p(X, y + 0.1, Z, c * r * 0.7, 0.9 + R() * 1.6, s * r * 0.7, -0.5, i % 2 ? 0x6aa4c4 : 0x8fc4dc, 0.22, 0.05, 0.15, 0.8 + R() * 0.7, 1, 1.2);
    } }
  }
  /** a pillar for an arrival, or for a great foe that falls */
  private pillar(x: number, y: number, z: number, h: number, a: number, T: number) { const c = TONES[this.set as LordSet].hue, f = this.fx; f.beam(x, y, z, x, y + h, z, 0.34, c, T, a * 0.5); if (this.set === "storm") { f.beam(x + 0.7, y + h + 2, z - 0.6, x, y, z, 0.42, c, T * 0.7, a, 1); f.beam(x - 0.5, y + h + 2, z - 0.4, x, y, z, 0.24, 0xf0eaff, T * 0.5, a, 1); } else for (let i = 0; i < 6; i++) { const q = (i / 6) * TAU; f.beam(x + Math.cos(q) * 0.5, y, z + Math.sin(q) * 0.5, x + Math.cos(q) * 0.62, y + h * 0.72, z + Math.sin(q) * 0.62, 0.03, c, T * 0.9, a * 0.7); } }
  dash(x: number, z: number, a: number, h = 1.5) { if (!this.set || this.calm) return; const T = TONES[this.set], c = Math.cos(a), s = Math.sin(a), k = 0.4 + 0.6 * this.lit; for (const [o, y] of [[-0.24, h * 0.95], [0.24, h * 0.95], [0, h * 0.62]]) this.fx.beam(x - s * o - c * 0.6, y, z + c * o - s * 0.6, x - s * o + c * 2.3, y, z + c * o + s * 2.3, 0.075, T.hue, 0.36, 0.8 * k, this.set === "storm" ? 1 : 0); this.puff(x, 0.3, z, 9, 1); }
  /** the last foe of a peal, or a great one. big 1 to 2 */
  finish(x: number, z: number, big = 1) { if (!this.set || this.calm) return; const k = 0.4 + 0.6 * this.lit, T = TONES[this.set]; this.pillar(x, 0, z, 2.4 * big, 0.9 * k, 0.5); this.fx.ring(x, z, 0.3, 2.2 * big, T.ground, 0.55, 0.7 * k, 0); this.puff(x, 0.5, z, Math.round(18 * big), 1.3 * big); }
  /** the big move goes out as a circle of the set's own signs */
  toll(t: number, x: number, z: number, r: number) { if (!this.set) return; this.wave = { x, z, r: Math.min(r, 9), t }; if (!this.calm) { this.pillar(x, 0, z, 3.4, 0.9, 0.6); this.puff(x, 0.4, z, 26, 2); } }
  frame(o: LordFrame) {
    const S = this.set; if (!S) return; const T = TONES[S], U = lordU, y = o.y ?? 0, dt = Math.min(0.05, Math.max(0.0001, o.dt)), age = o.t - this.born; this.lit += (1 - 0.62 * cl((o.foes - 10) / 28) - this.lit) * Math.min(1, dt * 3); U.uNow.value = o.t % 997; U.uLive.value = this.calm ? 0 : 1; U.uLit.value = this.lit;
    // the cape: a weight on a spring, pulled by the way they move and turn
    const n = Math.sin(o.yaw), c = Math.cos(o.yaw), vf = o.vx * n + o.vz * c, vs = o.vx * c - o.vz * n; let dy = o.yaw - this.was; dy -= TAU * Math.round(dy / TAU); this.was = o.yaw; this.turn += (Math.max(-9, Math.min(9, dy / dt)) - this.turn) * Math.min(1, dt * 9); const sp = Math.hypot(o.vx, o.vz), tb = Math.max(-0.1, Math.min(0.62, vf * 0.095 + (o.dash ? 0.28 : 0))) + Math.min(0.2, Math.abs(this.turn) * 0.03), ts = Math.max(-0.42, Math.min(0.42, -vs * 0.075 - this.turn * 0.055)); this.vb += ((tb - this.back) * 62 - this.vb * 9) * dt; this.vs += ((ts - this.side) * 50 - this.vs * 7.5) * dt; this.back = Math.max(-0.12, Math.min(0.8, this.back + this.vb * dt)); this.side = Math.max(-0.5, Math.min(0.5, this.side + this.vs * dt)); const wind = Math.min(1, 0.1 + sp * 0.12 + (o.dash ? 0.4 : 0) + (age >= 0 && age < ENTER ? (1 - age / ENTER) * 0.7 : 0)); U.uSway.value.set(this.back + (age >= 0 && age < 1 ? 0.3 * (1 - age) : 0), this.side, U.uSway.value.z + (wind - U.uSway.value.z) * Math.min(1, dt * 4), Math.max(-0.5, Math.min(0.5, this.turn * 0.05)));
    const inn = !this.calm && age >= 0 && age < ENTER; U.uRise.value = inn ? cl(age / (ENTER * 0.72)) : 1; let r = 0.95, a = 0, sx = o.x, sz = o.z;
    if (!o.off) shineOn(this.glow, S, o.x, y, o.z, o.yaw, o.t, o.h, (inn ? 0.3 + 1.5 * cl(age * 1.4) * (1 - 0.45 * age / ENTER) : 1) * (0.35 + 0.65 * this.lit), 0, o.level ? -0.1 : -0.55, o.level ? -0.75 : -0.55);
    if (inn) { const k = age / ENTER; r = 0.5 + 1.75 * (1 - (1 - Math.min(1, k * 1.5)) ** 3); a = 1.1 * Math.min(1, k * 6) * (1 - k * k * k * k * 0.75); this.due += dt * 46; while (this.due > 1) { this.due--; const q = R() * TAU, w = r * 0.86; this.puff(o.x + Math.cos(q) * w, y + 0.05, o.z + Math.sin(q) * w, 1, 0.25); } if (!this.flashed && k > 0.62) { this.flashed = true; this.pillar(o.x, y, o.z, 2.9, 1, 0.55); this.puff(o.x, y + 0.7, o.z, 26, 1.5); this.fx.ring(o.x, o.z, 0.4, 3.2, T.ground, 0.5, y > 0.02 ? 0 : 0.9, 0); } }
    else { this.rest += ((sp < 0.4 && !o.off ? 1 : 0) - this.rest) * Math.min(1, dt * 2.6); a = 0.42 * this.rest; const w = (o.t - this.wave.t) / 0.9; if (w >= 0 && w < 1) { sx = this.wave.x; sz = this.wave.z; r = 0.6 + (this.wave.r - 0.6) * (1 - (1 - w) ** 3); a = (1 - w) * 1.3; } }
    this.sig.visible = a > 0.02 && !o.off; if (this.sig.visible) { this.sig.position.set(sx, 0, sz); this.u.uY.value = y + 0.045; this.u.uR.value = r; this.u.uA.value = a * (0.35 + 0.65 * this.lit); this.u.uT.value = this.calm ? 0 : o.t; }
    if (this.calm || o.off || inn) return;
    // at rest: what falls from the armor or rises off it. On the move: a mark for every step
    this.due += dt * (sp > 1 ? 7 : 5) * (S === "storm" ? 1.1 : 1) * (0.3 + 0.7 * this.lit); if (this.due > 1) { this.due -= 1; const q = R() * TAU, w = 0.34, X = o.x + Math.cos(q) * w, Z = o.z + Math.sin(q) * w; if (S === "tide") this.fx.p(X, y + 0.5 + R() * 0.9, Z, 0, 0, 0, 8, 0x9ff8f0, 0.9, 0.032, 0.026, 0.5, 1, 0); else if (S === "storm") { const p = (s: number): [number, number, number] => [o.x + c * s * 0.36 + n * -0.02, y + o.h * 0.94 + 0.27, o.z - n * s * 0.36 + c * -0.02], A = p(1), B = p(-1); if (R() < 0.55) { this.fx.beam(A[0], A[1], A[2], B[0], B[1] + (R() - 0.5) * 0.1, B[2], 0.13, T.hue, 0.13, 1, 1); this.fx.beam(A[0], A[1], A[2], B[0], B[1], B[2], 0.07, 0xf4f0ff, 0.09, 1, 1); } } else this.puff(X, y + (S === "ember" || S === "dawn" ? 0.4 + R() * 0.8 : 0.6), Z, 1, 0.22); }
    if (sp > 1.2 && y < 0.02 && (o.x - this.stepX) ** 2 + (o.z - this.stepZ) ** 2 > 0.62) { this.stepX = o.x; this.stepZ = o.z; this.foot = -this.foot; const X = o.x + c * this.foot * 0.13 - n * 0.2, Z = o.z - n * this.foot * 0.13 - c * 0.2; this.fx.stain(X, Z, 0.19, T.ground, 0.34 * (0.4 + 0.6 * this.lit), 2.2); this.puff(X, 0.05, Z, this.lit > 0.6 ? 2 : 1, 0.3); }
  }
  /** true while someone is arriving */
  get arrived() { return this.born > -90; }
  hide() { this.sig.visible = false; }
}
/** what a Lord's arrival sounds like, from the tones and gusts the game already makes. a: GameAudio */
interface Tones { tone(o: { f0: number; f1?: number; dur: number; vol: number; type?: OscillatorType; delay?: number; attack?: number }): void; gust(o: { f0: number; f1: number; dur: number; vol: number; attack?: number; delay?: number }): void }
export function lordSound(a: Tones, set: string) {
  const rise = (f: number[], type: OscillatorType, vol = 0.12) => f.forEach((v, i) => a.tone({ f0: v, dur: 0.9 - i * 0.1, vol, type, delay: i * 0.13, attack: 0.03 })); switch (set) {
    case "ember": a.gust({ f0: 160, f1: 1500, dur: 1.0, vol: 0.4, attack: 0.5 }); a.tone({ f0: 55, f1: 82, dur: 1.3, vol: 0.4, attack: 0.3 }); a.gust({ f0: 3200, f1: 400, dur: 0.5, vol: 0.35, delay: 0.85 }); rise([147, 220], "sawtooth", 0.05); break;
    case "tide": a.gust({ f0: 300, f1: 900, dur: 1.2, vol: 0.32, attack: 0.6 }); a.gust({ f0: 1400, f1: 260, dur: 0.8, vol: 0.3, delay: 0.7 }); rise([196, 233, 330, 392], "sine", 0.13); break;
    case "thorn": for (let i = 0; i < 6; i++) a.gust({ f0: 2600 - i * 260, f1: 700, dur: 0.07, vol: 0.22, delay: i * 0.12 }); a.tone({ f0: 98, f1: 131, dur: 1.2, vol: 0.3, attack: 0.3 }); rise([262, 294, 392], "triangle", 0.1); break;
    case "storm": a.gust({ f0: 5200, f1: 900, dur: 0.16, vol: 0.5, delay: 0.82 }); a.tone({ f0: 90, f1: 30, dur: 1.0, vol: 0.6, delay: 0.84 }); a.gust({ f0: 420, f1: 120, dur: 1.3, vol: 0.4, delay: 0.88 }); rise([220, 233], "sawtooth", 0.04); break;
    case "dawn": rise([262, 330, 392, 523, 659], "triangle", 0.12); a.tone({ f0: 131, dur: 1.6, vol: 0.22, attack: 0.2 }); break;
    case "hollow": a.gust({ f0: 520, f1: 760, dur: 1.5, vol: 0.26, attack: 0.8 }); a.tone({ f0: 208, f1: 196, dur: 1.6, vol: 0.14, attack: 0.5 }); a.tone({ f0: 311, f1: 294, dur: 1.6, vol: 0.1, attack: 0.6, delay: 0.1 }); a.tone({ f0: 1245, dur: 1.2, vol: 0.05, delay: 0.85 }); break; }
}
