/** What the odd guns do in the street: chain, wire, thread, water, frost, sound, tar, birds. Reads the simulation, never changes it.
 *  Three pools of its own, one draw call each: lines (rope, wire, thread, water), sheets that lie on the ground (tar, wet, sweep, sound) and the ice round whoever is frozen. The rest are kit models drawn through View's own copies. */
import * as THREE from "three";
import type { Ev, Sim } from "../core/sim";
import { ARM } from "../core/arms";
import type { Gun } from "../core/parts";
import { fusedGun } from "./fused";
import type { Fx, Glows } from "./fx";
import type { Pack } from "./pack";

/** a stroke the arms make with a gun, see holds.ts. swingb comes back the other way */
export type Stroke = "swing" | "swingb" | "shove" | "place";
export const STROKE: Record<string, Stroke> = { whip: "swing", tramdoor: "shove", treadle: "place" };
/** seconds each stroke takes the arms for */
export const STROKES: Partial<Record<string, number>> = { swing: 0.36, swingb: 0.36, shove: 0.34, place: 0.45 };
/** how big a gun is drawn where it lies in the street, and welded to the side of another */
export const LYING: Record<string, number> = { tramdoor: 1.15, gramophone: 1.45, flock: 1.55, tarpot: 1.55, kegler: 1.6, hose: 1.5, spiker: 1.5, harpoon: 1.6, whip: 1.8 };
export const WELDED: Record<string, number> = { tramdoor: 0.5, gramophone: 0.62, flock: 0.66, tarpot: 0.66, kegler: 0.62, hose: 0.62, harpoon: 0.66 };
/** loose pieces, built once while the loading words are up */
export const PIECES = ["x_hilt", "x_link", "x_hook", "x_treadle", "x_tread_head", "x_tread_wheel", "x_tread_needle", "x_harpoon", "x_hosereel", "x_ball", "x_tar", "x_bird", "x_wing", "x_spike", "x_peg"];
/** the ones that belong to a gun and wear its finish. true: small ones that come many at a time, painted but with no ornament on each */
export const WORN: Record<string, boolean> = { x_hilt: false, x_link: true, x_hook: true, x_hosereel: true, x_treadle: false, x_tread_head: true, x_tread_wheel: true, x_harpoon: true, x_spike: true, x_bird: true, x_wing: true, x_blade: true, x_bomb: true };
/** pieces the kit has no model of its own for: what flies where a pair has none, the blade of a sawcaster and the charge of a thumper */
export const INSTEAD: Record<string, string> = { x_blade: "sawblade", x_bomb: "g_smoke" };

/** how many of a piece there can be at once, one more for the hand that loads it, and one that is drawn out of sight to make it ready. The rest fly in numbers only the street limits, and get as many as any model */
export const MOST: Record<string, number> = { x_link: 18, x_hook: 2, x_harpoon: 3, x_hosereel: 2, x_treadle: ARM.sentries + 2, x_tread_head: ARM.sentries + 2, x_tread_wheel: ARM.sentries + 2, x_tread_needle: ARM.sentries + 2, x_bird: ARM.birds + 2, x_wing: ARM.birds * 2 + 1, x_peg: (ARM.wires + 2) * 2 + 1, x_blade: 40, x_bomb: 24 };

interface Copies { add(x: number, y: number, z: number, ry?: number, s?: number, rx?: number, rz?: number, tint?: number): void; mat(m: THREE.Matrix4): void }
export interface Hands { d(name: string): Copies; /** a piece that gun sent out: the pair's own model once it is here, the kit's until then */ piece(name: string, g: Gun | null): Copies; fx: Fx; G: Glows; T: number; dt: number; low: boolean; flash: boolean; /** share of the usual number of bits */ k: number; on(n: number): boolean; many(n: number): number; fit(n: number): number; shake(v: number): void; kick(a: number, m: number): void; light(x: number, z: number, r: number, col: number, a: number, T: number): void; near(x: number, z: number): number; loose(x: number, z: number): number }

const TAU = Math.PI * 2, yaw = (a: number) => Math.PI / 2 - a, clamp = (v: number, a: number, b: number) => (v < a ? a : v > b ? b : v), ease = (k: number) => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
const PRE = { transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor } as const;
const NOISE = /* glsl */ `float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}`;

/** Copies of one flat shape, dealt out again each frame. */
class Deal {
  n = 0; mesh: THREE.Mesh; private g = new THREE.InstancedBufferGeometry(); private at: THREE.InstancedBufferAttribute[]; private shown = 0;
  constructor(scene: THREE.Object3D, base: THREE.BufferGeometry, private max: number, names: string[], mat: THREE.ShaderMaterial, order: number) {
    this.g.index = base.index; this.g.setAttribute("position", base.attributes.position); this.at = names.map((k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); a.setUsage(THREE.DynamicDrawUsage); this.g.setAttribute(k, a); return a; });
    this.mesh = new THREE.Mesh(this.g, mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = order; scene.add(this.mesh);
  }
  put(...v: [number, number, number, number][]) { if (this.n >= this.max) return; for (let i = 0; i < v.length; i++) this.at[i].setXYZW(this.n, ...v[i]); this.n++; }
  end() { const n = this.n; this.n = 0; if (this.shown < 3) { this.shown++; if (!n) { this.at.forEach((a, i) => { a.setXYZW(0, 0, -60, 0, i ? 1 : 0); a.needsUpdate = true; }); this.g.instanceCount = 1; this.mesh.visible = true; return; } } this.g.instanceCount = n; this.mesh.visible = n > 0; if (!n) return; for (const a of this.at) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; } }
  ready() { this.shown = 0; }
  dispose() { this.mesh.removeFromParent(); this.g.dispose(); (this.mesh.material as THREE.Material).dispose(); }
}
const strip = (n: number) => { const p: number[] = [], ix: number[] = []; for (let i = 0; i <= n; i++) p.push(i / n, -1, 0, i / n, 1, 0); for (let i = 0; i < n; i++) ix.push(i * 2, i * 2 + 1, i * 2 + 3, i * 2, i * 2 + 3, i * 2 + 2); const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); return g; };
const quad = () => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };

/** kinds of line */
const ROPE = 0, WIRE = 1, THREAD = 2, WATER = 3, MIST = 4, TRACER = 5;
/** kinds of sheet */
const TAR = 0, WET = 1, SWEEP = 2, SOUND = 3, GUST = 4, RIME = 5;

interface Lash { x: number; y: number; a: number; r: number; half: number; side: number; t: number; g: Gun | null }
interface Beat { a: number; r: number; n: number; t: number }
interface Line { x: number; y: number; x2: number; y2: number; t: number; hit: boolean; back: number; g: Gun | null }
interface Stitch { x: number; y: number; z: number; x2: number; z2: number; t: number; g: Gun | null; /** out of the gun in hand: it starts at the needle, once that is known */ hand: boolean }
interface Puff { k: number; x: number; y: number; r: number; a: number; w: number; t: number; T: number; col: number }

export class ArmFx {
  private lines: Deal; private sheets: Deal; private ice: THREE.InstancedMesh; private u = { uT: { value: 0 }, uL: { value: 1 } }; private c = new THREE.Color(); private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(); private p = new THREE.Vector3(); private s3 = new THREE.Vector3(); private v = new THREE.Vector3();
  private lash: Lash | null = null; private beats: Beat[] = []; /** when this record began to play */ private first = 0; private line: Line | null = null; private threads: Stitch[] = []; private puffs: Puff[] = []; private twang = new Map<number, { at: number; x: number; y: number }>(); private jump = new Map<number, number>(); private spin = new Map<number, number>(); private stuck: { x: number; y: number; a: number; t: number; g: Gun | null }[] = []; private trace: { x: number; y: number; x2: number; y2: number; t: number; full: boolean; g: Gun | null }[] = []; private wound = 0; private built = 0; private sprayed = { hose: -9, icebox: -9 }; private struck = new Map<number, number>();
  private nose = new THREE.Vector3(); private hasNose = false; /** the gun whose lash was last out, and since when */ private swung: { g: Gun | null; t: number } = { g: null, t: -9 }; /** balls and birds a second gun let go: they carry a plain gun, so whose they are is noted when they are first seen */ private strays = new Map<number, Gun | null>();
  constructor(private scene: THREE.Object3D, kit: Pack, low: boolean) {
    this.lines = new Deal(scene, strip(low ? 12 : 22), 40, ["aA", "aB", "aC", "aK"], new THREE.ShaderMaterial({ ...PRE, uniforms: this.u, vertexShader: `
      uniform float uT; attribute vec4 aA; attribute vec4 aB; attribute vec4 aC; attribute vec4 aK; varying vec2 vUv; varying vec4 vC; varying float vKind; varying float vL; varying float vE;
      vec3 at(float u){ vec3 p=mix(aA.xyz,aB.xyz,u); float b=4.*u*(1.-u); p.y-=aB.w*b; vec3 d=normalize(aB.xyz-aA.xyz+1e-4), n=vec3(-d.z,0.,d.x); // aK.y: how hard it shakes, aK.z: since when
        if(aK.y>0.){ float s=sin(aK.z*(aK.x<.5?26.:74.))*exp(-aK.z*(aK.x<.5?5.:4.5))*aK.y; p+=(n+vec3(0.,.8,0.))*s*sin(u*3.1416*(aK.x<.5?3.:2.)); }
        if(aK.x>2.5&&aK.x<4.5) p.y+=.10*b; return p; }
      void main(){ float u=position.x, y=position.y; vKind=aK.x; vC=aC; vE=aK.w; vL=length(aB.xyz-aA.xyz); vUv=vec2(u,y); vec3 p=at(u), q=at(min(1.,u+.04)), o=at(max(0.,u-.04)); float w=aA.w; if(aK.x>2.5&&aK.x<3.5)w*=mix(.55,1.9,u*u); else if(aK.x>3.5&&aK.x<4.5)w*=mix(.09,1.,pow(u,.8));
        vec4 m=viewMatrix*vec4(p,1.), a=viewMatrix*vec4(o,1.), b=viewMatrix*vec4(q,1.); vec2 d=normalize(b.xy-a.xy+1e-5); m.xy+=vec2(-d.y,d.x)*y*w; gl_Position=projectionMatrix*m; }`,
      fragmentShader: NOISE + `uniform float uT, uL; varying vec2 vUv; varying vec4 vC; varying float vKind; varying float vL; varying float vE; void main(){ float y=vUv.y, u=vUv.x, x=u*vL; vec3 c=vC.rgb; float a=1.;
        if(vKind<.5){ float t=fract(x*7.+y*.55); c*=(.45+.75*smoothstep(0.,.35,t)*smoothstep(1.,.75,t))*(1.-.5*y*y)*mix(uL,1.,.3); a=1.; }
        else if(vKind<1.5){ float core=smoothstep(.55,.2,abs(y)), run=exp(-pow(fract(u*.9-uT*.55)-.5,2.)*160.); c=mix(vec3(.02,.03,.04),c*(.85+1.6*run),core); a=max(core,.55*smoothstep(1.,.5,abs(y))); if(vE>0.)c=mix(c,vec3(1.,.92,.7),core*vE); }
        else if(vKind<2.5){ float st=step(.3,fract(x*2.6+.15)); float core=smoothstep(.8,.35,abs(y)); a=core*(.35+.65*st)*vE; c=mix(vec3(.12,.0,.0),c,.4+.6*st); }
        else if(vKind<3.5){ // a jet: glassy in the middle, broken into foam further out
          float f=n2(vec2(x*2.6-uT*26.,y*2.2+7.)), g=n2(vec2(x*7.-uT*44.,y*4.)); float edge=1.-abs(y); a=smoothstep(0.,.35,edge+(f-.5)*(.35+.7*u)); float foam=smoothstep(.45,.8,g*.7+f*.5+u*.35-.1); c=mix(c*(.75+.35*f),vec3(.93,.98,1.),foam*.85+.25*smoothstep(.5,0.,abs(y+.25))); a*=mix(.86,.7,u)*vC.a*smoothstep(1.,.9,u); c*=mix(uL,1.,.45); }
        else if(vKind<4.5){ // cold air: streaks and curls that thin out
          float f=n2(vec2(x*1.5-uT*8.,y*2.+u*2.)), g=n2(vec2(x*4.2-uT*13.,y*5.)); a=smoothstep(1.,.35,abs(y))*(.2+.9*f*g+.35*smoothstep(.6,.9,g))*smoothstep(0.,.12,u)*smoothstep(1.,.55,u)*vC.a; c=mix(c,vec3(1.),smoothstep(.62,.85,g)*.8); }
        else { float k=smoothstep(1.,0.,abs(y)); a=0.; c=c*k*k*smoothstep(0.,.9,u)*vE+vec3(1.)*smoothstep(.3,0.,abs(y))*vE*smoothstep(.2,1.,u); }
        if(vKind<4.5&&a<.02)discard; gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\ngl_FragColor=vKind>4.5?vec4(gl_FragColor.rgb,0.):vec4(gl_FragColor.rgb*a,a); }` }), 11);
    this.sheets = new Deal(scene, quad(), 60, ["aP", "aC", "aK"], new THREE.ShaderMaterial({ ...PRE, uniforms: this.u, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, vertexShader: `
      attribute vec4 aP; attribute vec4 aC; attribute vec4 aK; varying vec2 vP; varying vec4 vC; varying vec4 vK; varying float vR; void main(){ vP=position.xy*1.08; vC=aC; vK=aK; vR=aP.w; gl_Position=projectionMatrix*viewMatrix*vec4(aP.x+vP.x*aP.w,aP.y,aP.z+vP.y*aP.w,1.); }`,
      // aK: kind, how far along 0 to 1, the way it faces, half its width or a seed
      fragmentShader: NOISE + `uniform float uT, uL; varying vec2 vP; varying vec4 vC; varying vec4 vK; varying float vR; float ad(float a,float b){ float d=a-b; return d-6.28318*floor(d/6.28318+.5); }
      void main(){ float d=length(vP), k=vK.y, a=0.; vec3 c=vC.rgb; vec2 w=vP*vR; float th=atan(vP.y,vP.x);
        if(vK.x<.5){ // tar: a thick lip, slow bubbles, lamps swimming in it
          vec2 q=vP/max(d,.01); float e=.8+.2*n2(q*1.9+vK.w*9.)+.07*sin(th*7.+vK.w*20.), in_=e*k-d; if(in_<0.)discard; float lip=smoothstep(.0,.03,in_)*smoothstep(.13,.05,in_); vec2 z=w*1.5+vec2(vK.w*7.,0.);
          float n=n2(z+vec2(uT*.12,uT*.07)), nx=n2(z+vec2(.12+uT*.12,uT*.07))-n, ny=n2(z+vec2(uT*.12,.12+uT*.07))-n; float gl=pow(clamp(.4+nx*3.-ny*4.,0.,1.),9.)*1.5+smoothstep(.7,.72,n2(z*.8+vec2(-uT*.05,3.)))*.03;
          vec2 b=fract(w*1.15+vK.w*3.)-.5, bi=floor(w*1.15+vK.w*3.); float hb=h2(bi+1.7), bt=fract(uT*(.28+.3*hb)+hb), br=.26*bt*step(.45,hb), bd=length(b+vec2(hb-.5,.5-hb)*.4); float bub=smoothstep(br,br-.05,bd)*smoothstep(br-.16,br-.03,bd)*step(bt,.9);
          c=vec3(.012,.009,.014)+vec3(.075,.06,.085)*lip+vec3(.75,.78,.95)*gl*uL*.55+vec3(.2,.17,.22)*bub*uL+vC.rgb*vC.a*(.35*lip+.3*bub+.2*gl); a=.95*smoothstep(0.,.02,in_); }
        else if(vK.x<1.5){ float n=n2(w*1.3+vK.w*11.), e=.62+.42*n2(vP/max(d,.01)*2.2+vK.w*5.); a=smoothstep(e,e*.55,d)*vC.a*k; float r1=n2(w*1.7+vec2(uT*.35,-uT*.25)), r2=n2(w*2.9-vec2(uT*.3,uT*.22)), sh=pow(clamp(1.-abs(r1-r2)*3.4,0.,1.),5.)*(.35+.65*n); c=c*.3+vec3(.5,.74,.9)*sh*.3*uL; a*=.55+.2*sh; }
        else if(vK.x<2.5){ // where the chain has just been: bright at the front, streaked behind it
          float s=sign(vK.w), h=abs(vK.w), f=mix(-h,h,k)*s, o=ad(th,vK.z)*s, fr=f*s-o, on=smoothstep(-.02,.04,fr)*smoothstep(-h-.1,-h+.1,o); if(d>1.02)discard; float tr=exp(-max(fr,0.)*mix(1.1,3.4,k)), st=.5+.8*n2(vec2(d*22.,o*1.5+vK.z)); a=on*tr*st*smoothstep(.12,.55,d)*smoothstep(1.02,.97,d); float rim=smoothstep(.86,.95,d)*smoothstep(1.02,.97,d); a=min(.9,a*.85+on*tr*rim)*vC.a; c=mix(c,vec3(1.,.98,.92),max(rim*tr,.75*tr*tr)); }
        else if(vK.x<3.5){ // sound out of the horn: arcs that travel, closer and fatter the longer it has played
          float h=abs(vK.w), o=abs(ad(th,vK.z)); if(d>1.||o>h)discard; float n=vC.a, m=mix(5.,8.5,n), sh=d+.007*n*sin(o*30.+uT*38.), t=fract(sh*m-uT*mix(2.6,4.6,n)); float ln=smoothstep(.5-.16*n,.6,t)*smoothstep(1.,.93,t)*(.4+.6*t), env=smoothstep(.12,.24,d)*smoothstep(1.,.7,d)*smoothstep(h,h*.86,o)*k; a=env*(ln*mix(.62,.95,n)+.03+.05*n); c=mix(vC.rgb,vec3(1.,.95,.85),ln*n*.5); }
        else if(vK.x<4.5){ float h=abs(vK.w), o=abs(ad(th,vK.z)), f=1.-pow(1.-k,3.); if(o>h||d>1.)discard; float w0=.34, on=smoothstep(f-w0,f,d)*smoothstep(f+.03,f,d); a=on*(.45+.55*n2(vec2(th*9.,d*5.-k*4.)))*smoothstep(h,h*.7,o)*(1.-k)*vC.a; }
        else { // rime on the ground: spokes of frost
          vec2 q=vP/max(d,.01); float sp=n2(q*9.+vK.w*7.)*.5+n2(q*23.+vK.w)*.5, e=.45+.6*sp; a=smoothstep(e,e*.4,d)*(.35+.65*smoothstep(.45,.75,n2(w*6.+vK.w*3.)*.5+n2(w*13.)*.5+.3*(1.-d)))*vC.a*k; c=mix(c,vec3(1.),.5*smoothstep(.55,.8,n2(w*9.))); c*=mix(uL,1.,.5); }
        if(a<.012)discard; gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\ngl_FragColor=vec4(gl_FragColor.rgb*a,vK.x>1.5&&vK.x<3.5?a*.62:a); }` }), 3);
    const g = kit.has("x_ice") ? kit.geometry("x_ice").clone() : new THREE.OctahedronGeometry(0.5); g.deleteAttribute("color"); g.deleteAttribute("mat");
    this.ice = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ color: 0xbfeeff, roughness: 0.12, metalness: 0.05, transparent: true, opacity: 0.66, emissive: 0x4fb4e0, emissiveIntensity: 0.32, depthWrite: false }), 70); this.ice.frustumCulled = false; this.ice.renderOrder = 4; this.ice.count = 0; scene.add(this.ice);
  }
  ready() { this.lines.ready(); this.sheets.ready(); }
  clear() { this.lash = this.line = null; this.beats = []; this.threads = []; this.puffs = []; this.stuck = []; this.trace = []; this.twang.clear(); this.jump.clear(); this.spin.clear(); this.struck.clear(); this.strays.clear(); this.swung = { g: null, t: -9 }; this.wound = this.built = 0; this.sprayed = { hose: -9, icebox: -9 }; this.ready(); }
  dispose() { this.lines.dispose(); this.sheets.dispose(); this.ice.removeFromParent(); this.ice.geometry.dispose(); (this.ice.material as THREE.Material).dispose(); }
  /** The gun that made something just now: the one in hand, or the other one if only that can. Events do not name it */
  private maker(s: Sim, can: (g: Gun) => boolean): Gun | null { const w = s.weapon; return w && can(w) ? w : s.guns.find(can) ?? w ?? null; }
  /** whose ball or bird it is */
  private stray(s: Sim, id: number, g: Gun | null | undefined, k: "ball" | "bird"): Gun | null { if (!g || g.mate) return g ?? null; let q = this.strays.get(id); if (q === undefined) { const w = s.weapon; q = w && w.id === g.id && !w.mate ? g : w && w[k] ? w : s.guns.find((o) => o[k] > 0) ?? g; this.strays.set(id, q); if (this.strays.size > 80) for (const o of this.strays.keys()) { this.strays.delete(o); break; } } return q; }
  /** the color of a gun's line, or what the plain one has. white: how far toward white */
  private tint(g: Gun | null | undefined, or: number, white = 0): number { const F = fusedGun(g); return F && F.line >= 0 ? (white ? mixHex(F.line, 0xffffff, white) : F.line) : or; }
  /** seconds since that gun threw its lash out */
  since(g: Gun, T: number): number { const q = this.swung.g; return q && (q === g || (q.id === g.id && q.mate === g.mate)) ? T - this.swung.t : 9; }
  private rgb(h: number): [number, number, number] { const c = this.c.setHex(h); return [c.r, c.g, c.b]; }
  private rope(k: number, ax: number, ay: number, az: number, bx: number, by: number, bz: number, w: number, col: number, o: { sag?: number; a?: number; amp?: number; since?: number; e?: number } = {}) { this.lines.put([ax, ay, az, w], [bx, by, bz, o.sag ?? 0], [...this.rgb(col), o.a ?? 1], [k, o.amp ?? 0, o.since ?? 0, o.e ?? 0]); }
  private sheet(k: number, x: number, z: number, r: number, col: number, a: number, t: number, way = 0, half = 0, y = 0.045) { this.sheets.put([x, y, z, r], [...this.rgb(col), a], [k, t, way, half]); }
  /** which way the arms go for the stroke just made */
  stroke(e: Ev): Stroke | null { return e.t === "sweep" ? ((e.id ?? 1) > 0 ? "swingb" : "swing") : null; }

  /** True when the event was one of these guns' own. */
  event(e: Ev, s: Sim, v: Hands): boolean {
    const x = e.x ?? 0, z = e.y ?? 0, fx = v.fx, T = v.T;
    switch (e.t as string) {
      case "sweep": { const r = e.r ?? 3.6, a = e.a ?? 0; this.lash = { x, y: z, a, r, half: e.n ?? 1.15, side: (e.id ?? 1) > 0 ? 1 : -1, t: T, g: this.maker(s, (g) => g.kind === "sweep" || g.lash > 0) }; this.swung = { g: this.lash.g, t: T }; v.kick(a + this.lash.side * 1.2, 0.16); v.shake(0.05); return true; }
      case "bash": {
        const a = e.a ?? 0, r = e.r ?? 2.6, c = Math.cos(a), n = Math.sin(a), hit = Math.min(5, e.n ?? 0); this.puffs.push({ k: GUST, x, y: z, r: r * 1.25, a, w: 0.95, t: T, T: 0.32, col: 0xffeccc }); v.kick(a, 0.26 + hit * 0.05); v.shake(0.14 + hit * 0.05); if (hit) v.light(x + c * 1.4, z + n * 1.4, 2.4, 0xfff0d0, 0.34, 0.12);
        for (let i = 0; i < 12 * v.k; i++) { const b = a + (i / (12 * v.k) - 0.5) * 1.7, q = 5 + Math.random() * 4; fx.p(x + Math.cos(b) * 0.9, 0.2 + Math.random() * 0.4, z + Math.sin(b) * 0.9, Math.cos(b) * q, 0.7, Math.sin(b) * q, 0, 0xb8ab94, 0.4, 0.22, 0.95, 0.5, 0, 3.4); }
        if (hit) { fx.burst(x + c * 1.1, 1.1, z + n * 1.1, 7, 6, 0xffe6b0, { ang: a, cone: 1.8, s0: 0.07, up: 1.6, life: 0.2 }); fx.rubble(x + c, z + n, 3, 5, v.loose(x + c, z + n), 0.12, a, 1.4); } return true;
      }
      case "slamwall": { const n = e.n ?? 1; fx.ring(x, z, 0.15, 1.3, 0xffe6c0, 0.22, 0.9, 4); if (v.fit(6)) { fx.burst(x, 0.8, z, 6, 3.4, 0xb8ab92, { add: 0, a: 0.55, s0: 0.18, s1: 0.6, life: 0.45, up: 1.4, g: 0 }); fx.burst(x, 0.9, z, 4, 5, 0xffe8b8, { s0: 0.08, life: 0.16 }); fx.rubble(x, z, 2, 3, v.loose(x, z), 0.13); } v.shake(0.06 * n * v.near(x, z)); return true; }
      case "guard": fx.burst(x, 1.1, z, 8, 5, 0xffe2a0, { ang: e.a, cone: 2, s0: 0.07, up: 1.5, life: 0.22 }); fx.ring(x, z, 0.3, 1.2, 0xffe2a0, 0.2, 0.8); v.kick((e.a ?? 0) + Math.PI, 0.14); return true;
      case "wire": { const X = e.a ?? x, Z = e.r ?? z; this.twang.set(e.id!, { at: T, x: 0.5, y: 0.16 }); for (const [a, b] of [[x, z], [X, Z]]) { fx.burst(a, 0.6, b, 7, 3, 0xffd8a0, { s0: 0.06, up: 2.4, life: 0.3 }); fx.p(a, 0.25, b, 0, 0.4, 0, 0, 0x9a9080, 0.4, 0.2, 0.7, 0.5, 0); } return true; }
      case "wirehit": this.twang.set(e.id!, { at: T, x: 0, y: 0.34 }); if (v.fit(6)) fx.burst(x, 0.8, z, 6, 4.5, 0xfff0c8, { s0: 0.07, up: 2, life: 0.24 }); fx.ring(x, z, 0.1, 0.9, 0xe8f6ff, 0.2, 0.9); return true;
      case "wireend": this.twang.delete(e.id!); fx.burst(x, 0.6, z, 8, 3.5, 0xd8e4ea, { s0: 0.05, up: 2, g: 9, life: 0.35 }); return true;
      case "sentry": fx.ring(x, z, 0.2, 1.7, 0xffdca0, 0.35, 0.8, 4); fx.burst(x, 0.15, z, 9, 2.6, 0xa89c88, { add: 0, a: 0.45, s0: 0.2, s1: 0.7, life: 0.5, up: 0.5, g: 0 }); v.shake(0.1); this.jump.set(e.id!, T); return true;
      case "stitch": {
        const a = e.a ?? 0, r = e.r ?? 3, own = !!e.id, h = own ? 0.72 : 1.05, o = own ? 0.32 : 0.7, X = x + Math.cos(a) * r, Z = z + Math.sin(a) * r; if (own) this.jump.set(e.id!, T); this.threads.push({ x: x + Math.cos(a) * o, y: h, z: z + Math.sin(a) * o, x2: X, z2: Z, t: T, g: own ? s.sentries.find((q) => q.id === e.id)?.gun ?? this.maker(s, (g) => g.kind === "sentry") : this.maker(s, (g) => g.aside > 0), hand: !own }); if (this.threads.length > 14) this.threads.shift();
        if (v.fit(2)) fx.p(x + Math.cos(a) * o, h, z + Math.sin(a) * o, 0, 0, 0, 0, 0xfff0d0, 0.9, 0.24, 0.06, 0.07); if (v.on(4) && v.fit(2)) fx.p(x - Math.cos(a) * 0.2, 1.05, z - Math.sin(a) * 0.2, 0, 0.7, 0, -0.2, 0xd8dcd8, 0.26, 0.1, 0.34, 0.6, 0); return true;
      }
      case "sentryend": this.jump.delete(e.id!); this.spin.delete(e.id!); fx.burst(x, 0.7, z, 10, 3, 0xffc890, { s0: 0.07, up: 2.4, life: 0.35 }); fx.rubble(x, z, Math.round(9 * v.k), 4, e.n ? 0x3a3d4a : 0x8a4a2c, 0.17); fx.burst(x, 0.6, z, 6, 1.4, 0x6a645e, { add: 0, a: 0.4, s0: 0.35, s1: 1, life: 0.9, up: 1, g: -0.3 }); return true;
      case "hook": { const X = e.a ?? x, Z = e.r ?? z; this.line = { x, y: z, x2: X, y2: Z, t: T, hit: s.foes.some((f) => f.reel > 0), back: 0, g: this.maker(s, (g) => g.kind === "hook") }; const a = Math.atan2(Z - z, X - x); v.kick(a + Math.PI, 0.2); fx.burst(X, 1, Z, 9, 5, 0xffe8c0, { ang: a, cone: 1.4, s0: 0.08, life: 0.2 }); fx.ring(X, Z, 0.1, 1, 0xfff0d0, 0.2, 0.9); return true; }
      case "reel": if (e.n) { v.shake(0.08); fx.ring(x, z, 0.2, 1.4, 0xffe0b0, 0.24, 0.9, 4); fx.burst(x, 0.3, z, 7, 2.6, 0xa89c88, { add: 0, a: 0.45, s0: 0.2, s1: 0.7, life: 0.5, up: 0.8, g: 0 }); } else if (v.fit(2)) { fx.p(x, 0.15, z, (Math.random() - 0.5) * 2, 0.6, (Math.random() - 0.5) * 2, 0, 0xa89c88, 0.42, 0.2, 0.75, 0.5, 0); } return true;
      case "tune": this.first ||= T; this.beats.push({ a: e.a ?? 0, r: e.r ?? 8, n: e.n ?? 0, t: T }); if (this.beats.length > 5) this.beats.shift();  this.built = e.n ?? 0; if (this.built > 0.6) { v.shake(0.03 + 0.05 * this.built); v.kick((e.a ?? 0) + Math.PI, 0.05 * this.built); } return true;
      case "tarred": { const r = e.r ?? 2.3; v.shake(0.12 * v.near(x, z)); fx.ring(x, z, 0.2, r * 1.15, 0x5a4a58, 0.3, 0.5, 4); for (let i = 0; i < 20 * v.k; i++) { const a = Math.random() * TAU, q = r * (0.9 + Math.random() * 1.5); fx.bit(x, 0.4, z, Math.cos(a) * q, 2.5 + Math.random() * 3.5, Math.sin(a) * q, 0.12 + Math.random() * 0.12, 0.08, 0.14, i % 4 ? 0x17131a : 0x3a323e, 1.1 + Math.random(), 0.4); } fx.burst(x, 0.4, z, 5, 2, 0x4a4048, { add: 0, a: 0.24, s0: 0.3, s1: 1.1, up: 1.4, g: -0.3, life: 0.9 }); this.jump.set(e.id!, T); return true; }
      case "tarend": this.jump.delete(e.id!); return true;
      case "wet": if (v.fit(4)) fx.burst(x, 0.1, z, 4, 2.4, 0xd8f0fa, { add: 0, a: 0.6, s0: 0.1, s1: 0.03, up: 2.6, g: 9, life: 0.4 }); return true;
      case "wind": if (e.id !== undefined || e.n === undefined) return false; if (this.wound < 1 && e.n >= 1) { fx.ring(x, z, 1.5, 0.3, 0xffb060, 0.25, 1); v.light(x, z, 2.6, 0xffa040, 0.5, 0.2); } this.wound = e.n; return true;
      case "shatter": {
        if (e.k !== "ice") return false; const P = v.k; fx.ring(x, z, 0.2, 1.9, 0xd8f6ff, 0.3, 1, 4); v.shake(0.1 * v.near(x, z)); v.light(x, z, 2.6, 0xa0e4ff, 0.42, 0.2); const n = v.fit(Math.round(15 * P)); for (let i = 0; i < n; i++) { const a = Math.random() * TAU, q = 2.4 + Math.random() * 5, k = 0.1 + Math.random() * 0.2; fx.bit(x, 0.4 + Math.random() * 1.1, z, Math.cos(a) * q, 2 + Math.random() * 5, Math.sin(a) * q, k * 0.5, k * 0.4, k * 1.5, i % 3 ? 0xa8e4f8 : 0xf0fdff, 1.4 + Math.random() * 1.2, 0.75); }
        fx.burst(x, 0.9, z, Math.round(7 * P), 2.4, 0xe8faff, { add: 0, a: 0.5, s0: 0.3, s1: 1, up: 1, g: 0, life: 0.6 }); this.puffs.push({ k: RIME, x, y: z, r: 1.3, a: 0, w: Math.random(), t: T, T: 5, col: 0xc4ecfa }); return true;
      }
      case "peck": if (v.fit(6)) { fx.burst(x, 1.2, z, 5, 3.6, 0xffd34a, { s0: 0.09, up: 1.6, life: 0.24 }); for (let i = 0; i < 2; i++) fx.bit(x, 1.2, z, (Math.random() - 0.5) * 4, 3, (Math.random() - 0.5) * 4, 0.13, 0.02, 0.07, i ? 0x39a7a0 : 0xf2b93a, 1.1, 0.5); } return true;
      case "birdend": fx.burst(x, 1.1, z, 6, 2.2, 0xc8ced0, { s0: 0.06, up: 1.4, g: 8, life: 0.4 }); for (let i = 0; i < 3; i++) fx.bit(x, 1.1, z, (Math.random() - 0.5) * 3, 2, (Math.random() - 0.5) * 3, 0.14, 0.03, 0.09, [0x39a7a0, 0xf2b93a, 0xc2452f][i], 1.6, 0.4); return true;
      case "wall": if (e.k === "spike") { const q = this.trace[this.trace.length - 1], a = q ? Math.atan2(q.y2 - q.y, q.x2 - q.x) : Math.atan2(z - s.y, x - s.x); this.stuck.push({ x, y: z, a, t: T, g: q?.g ?? this.maker(s, (g) => g.kind === "drive") }); if (this.stuck.length > 5) this.stuck.shift(); fx.burst(x, 1, z, 12, 5, 0xffd890, { ang: a + Math.PI, cone: 1.6, s0: 0.08, up: 1.6, life: 0.3 }); fx.rubble(x, z, 5, 4, 0x9a8c7c, 0.17, a + Math.PI, 1.2); v.shake(0.16 * v.near(x, z)); return true; }
        if (e.k === "roll") { fx.ring(x, z, 0.2, 1.7, 0xffe0b0, 0.26, 0.9, 4); fx.rubble(x, z, 6, 4, 0x9a8c7c, 0.17); fx.burst(x, 0.4, z, 8, 2.6, 0xa89c88, { add: 0, a: 0.5, s0: 0.3, s1: 0.9, life: 0.6, up: 1, g: 0 }); v.shake(0.18 * v.near(x, z)); return true; }
        if (e.k === "spray") { if (v.fit(4)) fx.burst(x, 0.8, z, 4, 2.6, 0xe0f4fc, { add: 0, a: 0.6, s0: 0.16, s1: 0.4, up: 1.6, g: 6, life: 0.4 }); return true; } return false;
      default: return false;
    }
  }

  /** The gun as it is held right now. m: where the fist has it, with its size. Draws what belongs to the hand and the back; true when the plain model should not be drawn. */
  held(s: Sim, v: Hands, m: THREE.Matrix4, id: string, x: number, z: number, turn: number, stroke: string, age: number, tall = 1, /** where the shots of a fused gun leave: its own shape is drawn then, and only the stroke is kept */ own?: readonly number[]): boolean {
    const T = v.T, tip = (X: number, Y: number, Z: number) => (own ? this.nose.set(own[0], own[1], own[2]) : this.nose.set(X, Y, Z)).applyMatrix4(m); this.hasNose = true;
    if (id === "whip") { tip(0, 0, 0.2); if (own) return false; if (this.lash && T - this.lash.t < 0.42 && (stroke === "swing" || stroke === "swingb")) { v.d("x_hilt").mat(m); return true; } return false; }
    if (id === "treadle" && stroke === "place" && age < 0.42) { tip(0, 0.02, 0.4); return true; }
    if (id === "hose") { tip(0, 0, 0.5); this.m.compose(this.p.set(x - Math.sin(turn) * 0.3 + Math.cos(turn) * 0.02, 1.16 * tall, z - Math.cos(turn) * 0.3 - Math.sin(turn) * 0.02), this.q.setFromEuler(this.e.set(-0.12, turn, 0, "YXZ")), this.s3.setScalar(1.02)); v.piece("x_hosereel", s.weapon).mat(this.m); return false; }
    if (id === "icebox") { tip(0, 0.03, 0.46); if (T - this.sprayed.icebox > 0.2 && v.on(7)) v.fx.p(this.nose.x, this.nose.y, this.nose.z, 0, -0.35, 0, 0, 0xe4f8ff, 0.4, 0.1, 0.4, 0.8, 0, 0.6); return false; }
    if (id === "gramophone") { tip(0.1, 0.24, 0.36); if (this.beats.length && T - this.beats[this.beats.length - 1].t < 0.3) v.G.add(this.nose.x, this.nose.y, this.nose.z, 0.5 + 0.5 * this.built, 0xff9ac0, 0.35 + 0.4 * this.built); return false; }
    if (id === "spiker") { tip(0, 0.03, 0.9); if (this.wound > 0.02) { const k = this.wound; v.G.add(this.nose.x, this.nose.y, this.nose.z, 0.3 + 0.55 * k, k >= 1 ? 0xffd890 : 0xff7a2a, (k >= 1 ? 0.85 + 0.15 * Math.sin(T * 30) : 0.7 * k) * (v.flash ? 1 : 0.6)); if (!v.low && k < 1 && v.many(1.1 * k)) { const a = Math.random() * TAU; v.fx.p(this.nose.x + Math.cos(a) * 0.6, this.nose.y + (Math.random() - 0.5) * 0.5, this.nose.z + Math.sin(a) * 0.6, -Math.cos(a) * 2.6, 0, -Math.sin(a) * 2.6, 0, 0xffb060, 0.9, 0.07, 0.02, 0.24, 1, 0.2); } } return false; }
    if (id === "tarpot") { tip(0, 0.06, 0.38); if (v.on(26)) v.fx.p(this.nose.x, this.nose.y - 0.15, this.nose.z, 0, -0.4, 0, 9, 0x1c181f, 0.95, 0.055, 0.05, 0.42, 0, 0); if (v.on(18)) v.fx.p(this.nose.x - Math.sin(turn) * 0.3, 1.25, this.nose.z - Math.cos(turn) * 0.3, 0, 0.7, 0, -0.1, 0x6a626c, 0.24, 0.16, 0.5, 1, 0, 0.4); return false; }
    if (id === "harpoon") { tip(0, 0.035, 0.44); return !own && !!this.line && this.line.back < 1 && T - this.line.t > 1.4; }
    tip(0, 0.02, 0.4); return false;
  }

  /** Everything of theirs that stands or flies in the street this frame. al: how far between two steps of the simulation */
  draw(s: Sim, al: number, v: Hands, x: number, z: number) {
    const T = v.T, fx = v.fx, G = v.G, L = (a: number, b: number) => a + (b - a) * al, N = this.nose; this.u.uT.value = T % 500; this.u.uL.value = Math.min(1.1, fx.lit.value); if (!this.hasNose) N.set(x, 1, z); if (!s.weapon || s.weapon.kind !== "drive") this.wound = 0;

    // chain: thrown out as the arm comes round, the far end always late
    const w = this.lash; if (w) {
      const k = (T - w.t) / 0.34; if (k > 1.25) this.lash = null; else {
        const f = ease(clamp(k * 1.12, 0, 1)), out = Math.sin(clamp(k * 1.1, 0, 1) * Math.PI) ** 0.55, n = v.low ? 12 : 17, H = w.half + 0.12, long = fusedGun(w.g) ? 1 : 0; /* the end of a fused gun is an arm's length out: the first links stay by it, or the chain would hang in the air beside it */ this.sheet(SWEEP, x, z, w.r, this.tint(w.g, 0xffd9a0), (v.flash ? 1 : 0.6) * (1 - clamp((k - 0.8) / 0.45, 0, 1)), clamp(f * 1.02 - 0.08, 0, 1), w.a, w.side * H, 0.06);
        let px = N.x, py = N.y, pz = N.z; const ox = N.x - x, oz = N.z - z, link = v.piece("x_link", w.g); for (let i = 1; i <= n + 1; i++) {
          const u = Math.min(1, i / n), lag = 0.62 * u * u * (1 - f * 0.55), a = w.a + w.side * (-H + 2 * H * clamp(f - lag * 0.5 + 0.02, -0.1, 1)), r = 0.45 + (w.r - 0.4) * u * clamp(out, 0.12, 1), h = 1 - u, q = long * h ** 3, X = (x + Math.cos(a) * r + ox * h * h) * (1 - q) + N.x * q, Y = N.y * h + (0.7 + 0.25 * Math.sin(u * 5 - k * 9)) * u, Z = (z + Math.sin(a) * r + oz * h * h) * (1 - q) + N.z * q, dx = X - px, dy = Y - py, dz = Z - pz, d = Math.hypot(dx, dy, dz) || 1;
          this.m.compose(this.p.set((X + px) / 2, (Y + py) / 2, (Z + pz) / 2), this.q.setFromEuler(this.e.set(-Math.asin(clamp(dy / d, -1, 1)), Math.atan2(dx, dz), i % 2 ? 0.2 : 1.4, "YXZ")), this.s3.set(2.3, 2.3, clamp(d / 0.13, 0.8, 2.4))); if (i <= n) link.mat(this.m); else { v.piece("x_hook", w.g).mat(this.m.compose(this.p.set(px, py, pz), this.q, this.s3.setScalar(2.4))); if (k < 1 && !v.low) fx.p(px, py, pz, 0, 0, 0, 0, this.tint(w.g, 0xfff0c8, 0.4), 0.8, 0.16, 0.04, 0.14); } px = X; py = Y; pz = Z;
        }
      }
    }
    for (let i = this.puffs.length - 1; i >= 0; i--) { const q = this.puffs[i], k = (T - q.t) / q.T; if (k >= 1) { this.puffs.splice(i, 1); continue; } if (q.k === RIME) this.sheet(RIME, q.x, q.y, q.r, q.col, 0.8, 1 - k * k, 0, q.w, 0.035); else this.sheet(q.k, q.x, q.y, q.r, q.col, 1, k, q.a, q.w, 0.07); }

    // wires: bright, tight, with a peg wherever there was no wall to hold them
    for (const q of s.wires) {
      const t = this.twang.get(q.id), since = t ? T - t.at : 9, left = q.until - s.t, dim = left < 2 ? 0.55 + 0.45 * Math.sin(T * 14) : 1, col = this.tint(q.gun, -1); this.rope(WIRE, q.x, 0.52, q.y, q.x2, 0.52, q.y2, 0.06, q.left < 2 ? 0xffc890 : col < 0 ? 0xf0f8ff : mixHex(col, 0xffffff, 0.25), { a: dim, amp: since < 1.4 ? t!.y : 0, since, e: Math.max(0, 1 - since * 4) }); this.rope(WIRE, q.x, 0.26, q.y, q.x2, 0.26, q.y2, 0.036, col < 0 ? 0xb8cad4 : mixHex(col, 0, 0.2), { amp: since < 1.4 ? t!.y * 0.6 : 0, since });
      G.add((q.x + q.x2) / 2, 0.05, (q.y + q.y2) / 2, Math.min(2.6, Math.hypot(q.x2 - q.x, q.y2 - q.y) * 0.5), col < 0 ? 0xbfe0ff : col, 0.1 + 0.4 * Math.max(0, 1 - since * 3), true); const peg = v.piece("x_peg", q.gun); peg.add(q.x, 0, q.y, q.id, q.peg[0] ? 1.4 : 1.15); peg.add(q.x2, 0, q.y2, q.id + 1, q.peg[1] ? 1.4 : 1.15); const g = (T * 0.6 + q.id * 0.3) % 1.4; if (g < 1) G.add(L2(q.x, q.x2, g), 0.54, L2(q.y, q.y2, g), 0.34 * Math.sin(g * Math.PI), 0xffffff, 0.9);
    }

    // the sewing machine on its own table: the head turns to its work, the wheel spins, the needle bobs
    for (const q of s.sentries) {
      const j = this.jump.get(q.id) ?? -9, hot = T - j, in_ = clamp((s.t - q.born) / 0.22, 0, 1), busy = hot < 0.3 ? 1 : 0, sp = (this.spin.get(q.id) ?? 0) + v.dt * (busy ? 24 : 2.2); this.spin.set(q.id, sp); const ty = yaw(q.a), S = 1.12, y = (1 - in_) * 0.5, bob = busy ? Math.sin(T * 70) * 0.012 : 0, c = Math.sin(ty), n = Math.cos(ty), rec = hot < 0.08 ? -0.05 * (1 - hot / 0.08) : 0;
      v.piece("x_treadle", q.gun).add(q.x, y, q.y, (q.id * 2.4) % 0.5 - 0.25, S, 0, bob * 0.8); const hy = 0.79 * S + y + bob; v.piece("x_tread_head", q.gun).add(q.x + c * rec, hy, q.y + n * rec, ty, S); const k = 1.5 * S, wo = -0.215 * k + rec, no = 0.162 * k + rec; v.piece("x_tread_wheel", q.gun).add(q.x + c * wo, hy + 0.19 * k, q.y + n * wo, ty, S, 0, sp); v.piece("x_tread_needle", q.gun).add(q.x + c * no, hy + 0.115 * k + Math.abs(Math.sin(sp * 1.5)) * 0.05 * k * (busy || 0.25), q.y + n * no, ty, S);
      G.add(q.x, 0.05, q.y, 1.5, q.hp < 0.35 ? 0xff5a30 : q.fed ? 0xffe08a : 0xffb86a, 0.15 + 0.08 * busy, true); if (q.hp < 0.45 && v.on(9)) fx.p(q.x, 1.3, q.y, 0.2, 1.1, 0, -0.2, 0x5a544e, 0.36, 0.2, 0.8, 1, 0, 0.4); if (q.until - s.t < 2.5 && Math.floor(T * 6) % 2) G.add(q.x, 1.4, q.y, 0.5, 0xff8a4a, 0.8);
    }
    for (let i = this.threads.length - 1; i >= 0; i--) { const q = this.threads[i], k = (T - q.t) / 0.2; if (k >= 1) { this.threads.splice(i, 1); continue; } if (q.hand) { q.hand = false; if (this.hasNose && fusedGun(q.g)) { q.x = N.x; q.y = N.y - 0.1; q.z = N.z; } } this.rope(THREAD, q.x, q.y + 0.1, q.z, q.x2, 0.95, q.z2, 0.055, this.tint(q.g, 0xff5a4a), { e: 1 - k * k, sag: k * 0.12, amp: 0.07, since: T - q.t }); }

    // harpoon: the line runs out slack, snaps tight on whoever it holds, and drops when it lets go
    const h = this.line; if (h) {
      const t = T - h.t, f = s.foes.reduce<(typeof s.foes)[number] | null>((b, q) => (q.reel > 0 && (!b || (q.x - s.x) ** 2 + (q.y - s.y) ** 2 > (b.x - s.x) ** 2 + (b.y - s.y) ** 2) ? q : b), null), D = Math.hypot(h.x2 - h.x, h.y2 - h.y), fly = Math.max(0.06, D / 75); let X: number, Z: number, tight = 0, y = 1;
      if (t < fly) { const k = t / fly; X = N.x + (h.x2 - N.x) * k; Z = N.z + (h.y2 - N.z) * k; } else if (f) { X = L(f.px, f.x); Z = L(f.py, f.y); tight = 1; h.back = 0; h.x2 = X; h.y2 = Z; } else { if (t > fly + 0.06) h.back = Math.min(1, h.back + v.dt / 0.3); const k = h.back * h.back; X = h.x2 + (N.x - h.x2) * k; Z = h.y2 + (N.z - h.y2) * k; y = 1 - Math.sin(k * Math.PI) * 0.7; }
      const a = Math.atan2(Z - N.z, X - N.x), sag = tight ? 0.02 : t < fly ? 0.1 : 0.35 * (1 - h.back); this.rope(ROPE, N.x, N.y, N.z, X, y, Z, 0.05, tight ? this.tint(h.g, 0xffe0a0, 0.35) : this.tint(h.g, 0xd8bd84), { sag, amp: tight ? 0.1 : 0.3, since: tight ? (T * 0.9) % 0.4 : t }); v.piece("x_harpoon", h.g).add(X - Math.cos(a) * 0.1, y, Z - Math.sin(a) * 0.1, yaw(a), 1.25, tight ? 0.12 : 0); if (t < fly) { fx.p(X, y, Z, 0, 0, 0, 0, 0xfff4d8, 0.8, 0.22, 0.05, 0.14); } if (h.back >= 1) this.line = null;
    }

    // jets: one body of water or cold from the nozzle to the farthest drop, and what flies off it
    for (const k of ["hose", "icebox"] as const) {
      let far = 0, fa = 0, n = 0, own: Gun | null = null, drop = -1; for (const p of s.shots) if (p.k === "spray" && p.w === k) { if (own !== p.gun) { own = p.gun; drop = this.tint(own, -1, 0.5); } const px = L(p.px, p.x), pz = L(p.py, p.y), dx = px - N.x, dz = pz - N.z, d = dx * dx + dz * dz; n++; if (d > far) { far = d; fa = Math.atan2(dz, dx); } if (k === "hose") { if (v.fit(1)) fx.p(px, 0.75 + Math.random() * 0.3, pz, p.vx * 0.2 + (Math.random() - 0.5) * 3, 1 + Math.random() * 1.8, p.vy * 0.2 + (Math.random() - 0.5) * 3, 9, Math.random() < 0.4 ? 0xffffff : drop < 0 ? 0xb8e2f4 : drop, 0.7, 0.12, 0.05, 0.42, 0, 0.6); } else if (v.on(2) && v.fit(1)) { fx.p(px + (Math.random() - 0.5) * p.r, 0.5 + Math.random() * 0.8, pz + (Math.random() - 0.5) * p.r, p.vx * 0.35, 0.1, p.vy * 0.35, 0.6, Math.random() < 0.35 ? 0xf4fdff : drop < 0 ? 0xa8e2f8 : drop, 0.42, 0.14, 0.5, 0.45, 0, 2.4); } }
      if (!n) continue; if (T - this.sprayed[k] > 0.3) this.puffs.push({ k: GUST, x, y: z, r: 2.2, a: fa, w: 0.5, t: T, T: 0.25, col: k === "hose" ? 0xd8f0ff : 0xe8fbff }); this.sprayed[k] = T; const d = Math.sqrt(far), X = N.x + Math.cos(fa) * d, Z = N.z + Math.sin(fa) * d;
      if (k === "hose") { this.rope(WATER, N.x, N.y, N.z, X, 0.62, Z, 0.19, this.tint(own, 0x6fbfe6), { a: 1 }); if (v.fit(2)) fx.burst(X, 0.6, Z, v.low ? 1 : 3, 3.4, 0xf0faff, { add: 0, a: 0.7, s0: 0.12, s1: 0.05, up: 2.6, g: 8, life: 0.36, ang: fa, cone: 2.2 }); } else { this.rope(MIST, N.x, N.y, N.z, X, 0.7, Z, 1.0, this.tint(own, 0x8fd8f6), { a: 0.8 }); this.rope(MIST, N.x, N.y, N.z, X, 0.7, Z, 0.42, this.tint(own, 0xd8f6ff, 0.6), { a: 0.7 }); G.add(N.x, N.y, N.z, 0.5, this.tint(own, 0xb0ecff), 0.6); if (!v.low && v.on(9)) this.puffs.length < 16 && this.puffs.push({ k: RIME, x: X, y: Z, r: 0.9, a: 0, w: Math.random(), t: T, T: 1.6, col: 0xc4ecfa }); }
    }
    for (const q of s.wets) this.sheet(WET, q.x, q.y, q.r * 1.15, 0x3d6a80, 0.85, clamp((q.until - s.t) / 1.5, 0, 1), 0, (q.id * 0.37) % 1, 0.03);

    // frozen ones stand in ice; those on their way there have it round their feet
    let n = 0; for (const f of s.foes) {
      const k = f.frz > 0 ? 1 : f.ice; if (!(k > 0.18) || n >= 70 || Math.abs(f.x - x) > 12 || Math.abs(f.y - z) > 16) continue; const S = f.d.r * 1.9 + 0.22, low = f.frz > 0 ? 1 + (f.frz < 0.5 ? Math.sin(T * 50) * 0.03 : 0) : 0.12 + 0.5 * k; this.ice.setMatrixAt(n++, this.m.compose(this.p.set(L(f.px, f.x), 0, L(f.py, f.y)), this.q.setFromEuler(this.e.set(0, f.id * 2.1, 0)), this.s3.set(S * (0.7 + 0.3 * k), S * low * (f.k === "low" || f.k === "dog" as string ? 0.5 : 1), S * (0.7 + 0.3 * k)))); if (f.frz > 0 && v.on(20) && v.fit(1)) fx.p(f.x + (Math.random() - 0.5) * 0.7, 0.7 + Math.random(), f.y + (Math.random() - 0.5) * 0.7, 0, 0.1, 0, 0, 0xffffff, 0.9, 0.09, 0.02, 0.5);
    } this.ice.count = n; this.ice.visible = n > 0; if (n) this.ice.instanceMatrix.needsUpdate = true;

    // music
    while (this.beats.length && T - this.beats[0].t > 0.5) this.beats.shift(); { const q = this.beats[this.beats.length - 1]; if (q) { const f = this.first && T - this.first < 0.3 ? (T - this.first) / 0.3 : 1; this.sheet(SOUND, x, z, q.r * (0.4 + 0.6 * f), mixHex(0xffb03c, 0xff3f88, q.n), 0.1 + 0.9 * q.n, 1 - clamp((T - q.t - 0.26) / 0.24, 0, 1), q.a, 0.6, 0.08); } else this.first = 0; } if (this.beats.length && this.built > 0.3 && v.on(16)) { const q = this.beats[this.beats.length - 1], a = q.a + (Math.random() - 0.5) * 0.7, r = 1 + Math.random() * 2; fx.p(x + Math.cos(a) * r, 1.2, z + Math.sin(a) * r, Math.cos(a) * 3, 0.9, Math.sin(a) * 3, 0, 0xffe0a0, 0.9, 0.12, 0.05, 0.6, 1, 1); }

    // what rolls, flies and pierces
    for (const p of s.shots) {
      const px = L(p.px, p.x), pz = L(p.py, p.y); if (p.k === "roll") {
        const a = Math.atan2(p.vy, p.vx), S = 1.15 * (p.r / 0.5), r = 0.3 * S, sp = Math.hypot(p.vx, p.vy); v.piece("x_ball", this.stray(s, p.id, p.gun, "ball")).add(px, r, pz, yaw(a), S, (p.age * sp) / r); G.shade(px, pz, r * 1.5, 0.5); if (v.on(2)) fx.p(px - Math.cos(a) * 0.35, 0.12, pz - Math.sin(a) * 0.35, -Math.cos(a) * 0.8, 0.5, -Math.sin(a) * 0.8, 0, 0xb0a48e, 0.42, 0.2, 0.75, 0.55, 0, 1); if (v.on(5) && !v.low) fx.burst(px, 0.05, pz, 2, 2.4, 0xffc878, { s0: 0.05, up: 1.2, life: 0.22 });
        for (const f of s.foes) if (f.hitT < 0.05 && (f.x - p.x) ** 2 + (f.y - p.y) ** 2 < 1.4 && T - (this.struck.get(f.id) ?? -9) > 0.4) { this.struck.set(f.id, T); this.pins(f.x, f.y, a, v); }
      } else if (p.k === "tar") { const k = clamp(p.age / (p.T || 1), 0, 1), y = 1 + Math.sin(k * Math.PI) * (0.8 + p.T * 2.4) - k * 0.9; v.piece("x_tar", p.gun).add(px, y, pz, yaw(Math.atan2(p.vy, p.vx)), 1.25, T * 5); G.shade(px, pz, 0.35, 0.45); if (v.on(2)) fx.p(px, y, pz, 0, 0, 0, 9, 0x1c181f, 0.95, 0.1, 0.05, 0.5, 0, 0); }
      else if (p.k === "spike") { const a = Math.atan2(p.vy, p.vx), full = p.T > 0, q = this.trace.find((t) => t.full === full && T - t.t < 0.6 && Math.hypot(t.x2 - px, t.y2 - pz) < 5 && Math.abs(Math.atan2(t.y2 - t.y, t.x2 - t.x) - a) < 0.03); if (q) { q.x2 = px; q.y2 = pz; q.t = T; } else this.trace.push({ x: N.x, y: N.z, x2: px, y2: pz, t: T, full, g: p.gun }); v.piece("x_spike", p.gun).add(px, 1, pz, yaw(a), full ? 1.7 : 1.15); G.add(px, 1, pz, full ? 1.1 : 0.5, 0xffb060, 0.8); if (full && !v.low) fx.p(px, 1, pz, -Math.sin(a) * 1.4 * (v.on(1) ? 1 : -1), 0.3, Math.cos(a) * 1.4, 0, 0xffd8a0, 0.8, 0.12, 0.03, 0.3); }
    }
    for (let i = this.trace.length - 1; i >= 0; i--) { const q = this.trace[i], k = (T - q.t) / 0.3; if (k >= 1) { this.trace.splice(i, 1); continue; } this.rope(TRACER, q.x, 1, q.y, q.x2, 1, q.y2, (q.full ? 0.3 : 0.12) * (1 - 0.5 * k), 0xff9a40, { e: (v.flash ? 1 : 0.55) * (1 - k) ** 1.5 }); }
    for (let i = this.stuck.length - 1; i >= 0; i--) { const q = this.stuck[i], a = T - q.t; if (a > 7) { this.stuck.splice(i, 1); continue; } v.piece("x_spike", q.g).add(q.x + Math.cos(q.a) * 0.15, 1 - Math.max(0, a - 6.4) * 1.8, q.y + Math.sin(q.a) * 0.15, yaw(q.a), 1.5, 0, Math.sin(a * 40) * Math.exp(-a * 6) * 0.2); if (a < 1.4) G.add(q.x, 1, q.y, 0.45, 0xff8a40, 0.7 * (1 - a / 1.4)); }

    for (const q of s.tars) { const in_ = clamp((s.t - q.born) / 0.35, 0, 1), out = clamp((q.until - s.t) / 1.2, 0, 1); this.sheet(TAR, q.x, q.y, q.r * 1.08, 0xff7a24, 0.06 + 0.04 * Math.sin(T * 3 + q.id), (0.3 + 0.7 * ease(in_)) * (0.6 + 0.4 * out), 0, (q.id * 0.371) % 1, 0.032 + (q.id % 4) * 0.002); }

    // tin birds: they beat hard while they chase and glide home
    if (s.birds.length) { for (const b of s.birds) {
      const g = this.stray(s, b.id, b.gun, "bird"), body = v.piece("x_bird", g), wing = v.piece("x_wing", g);
      const bx = L(b.px, b.x), bz = L(b.py, b.y), ry = yaw(b.a), go = b.tgt ? 1 : 0, y = 1.45 + Math.sin(T * 5 + b.id) * 0.12 - go * 0.18, f = Math.sin(T * (go ? 34 : 20) + b.id) * 0.85, S = 1.75, c = Math.cos(ry), n2 = Math.sin(ry); body.add(bx, y, bz, ry, S, go * 0.16, Math.sin(T * 3 + b.id) * 0.2);
      for (const k of [1, -1]) { this.q.setFromEuler(this.e.set(0, ry, k > 0 ? f : Math.PI - f, "YXZ")); this.m.compose(this.p.set(bx + c * 0.03 * k, y + 0.02, bz - n2 * 0.03 * k), this.q, this.s3.setScalar(S * 1.12)); wing.mat(this.m); }
      G.shade(bx, bz, 0.26, 0.4); const trail = [0x5fe0d4, 0xffd34a, 0xff7a5a][b.id % 3]; G.add(bx, y, bz, 0.42, trail, 0.3); if (v.on(v.low ? 4 : 2)) fx.p(bx - Math.cos(b.a) * 0.2, y, bz - Math.sin(b.a) * 0.2, 0, 0, 0, 0, trail, 0.8, 0.12, 0.02, 0.42, 1, 0);
    } }
    this.lines.end(); this.sheets.end(); this.hasNose = false;
    if (this.struck.size > 90) for (const [k, t] of this.struck) if (T - t > 1) this.struck.delete(k);
  }
  /** a row goes down: splinters of white and red, thrown the way the ball runs */
  private pins(x: number, z: number, a: number, v: Hands) { const n = v.fit(6); v.fx.ring(x, z, 0.2, 1.5, 0xffffff, 0.22, 0.9, 4); for (let i = 0; i < n; i++) { const b = a + (Math.random() - 0.5) * 1.8, q = 3 + Math.random() * 5; v.fx.bit(x, 0.8, z, Math.cos(b) * q, 3 + Math.random() * 4, Math.sin(b) * q, 0.09, 0.09, 0.22, i % 3 ? 0xf4f0e6 : 0xc2452f, 1.5, 0.5); } v.fx.p(x, 0.8, z, 0, 0, 0, 0, 0xffffff, v.flash ? 0.9 : 0.3, 0.2, 0.7, 0.09); v.shake(0.07 * v.near(x, z)); }
}
const L2 = (a: number, b: number, k: number) => a + (b - a) * k;
const mixHex = (a: number, b: number, k: number) => { let o = 0; for (const s of [16, 8, 0]) o |= Math.round(((a >> s) & 255) + (((b >> s) & 255) - ((a >> s) & 255)) * k) << s; return o; };
