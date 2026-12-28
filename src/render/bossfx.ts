/** The six late bosses in the street: which clip they are in, what they carry, what they leave on the ground. Reads core/bosses.ts, never changes it.
 *  One sheet of quads for everything flat, one box for all parcels, one rod for the ride's chains, one cone for the stage light. All of it lies under the danger rings. */
import * as THREE from "three";
import type { BossState, Lane } from "../core/bosses";
import { NEWT, TURN, type Blow } from "../core/turns";
import type { WeaponId } from "../core/data";
import { St, type Ev, type FoeE, type Sim } from "../core/sim";
import type { ClipName } from "./anim";
import type { AddOpts, Crowd } from "./crowd";
import type { Hands } from "./armfx";

const TAU = Math.PI * 2, yaw = (a: number) => Math.PI / 2 - a, clamp = (v: number, a = 0, b = 1) => (v < a ? a : v > b ? b : v), ease = (k: number) => { k = clamp(k); return k * k * (3 - 2 * k); };
const PRE = { transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor } as const;
const NOISE = /* glsl */ `float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}`;
export type LateId = "postmaster" | "carousel" | "diver" | "understudy" | "signalman" | "hush";
/** how large each is drawn */
const SIZE: Record<LateId, number> = { postmaster: 1.32, carousel: 1.32, diver: 1.34, understudy: 1.3, signalman: 1.26, hush: 1.3 };
/** the main color of each Ringer's coat, for the half of a coat the Understudy wears */
const COAT: Record<string, number> = { mara: 0xc4762e, wren: 0xa8643c, odell: 0xb03c30, ash: 0xa86a2c, juno: 0x2f9aa0, bram: 0x8a8254, tilda: 0x9a5488, hollis: 0x3f72a8, vesper: 0x5a55b8, cass: 0xd0c8b8 };
/** seconds the last fall takes, and how long they lie there */
const FALL = 2.4, LIE = 6.2;
const POOL = 0, LANE = 1, SPOT = 2, PRINT = 3, GRAY = 4, STILL = 5, FUSE = 6, STAMP = 7, BAND = 8, SLICE = 9, SAFE = 10, HOLE = 11, RED = 0xff4a2c, AMBER = 0xffb23c;

class Pads {
  n = 0; mesh: THREE.Mesh; private g = new THREE.InstancedBufferGeometry(); private at: THREE.InstancedBufferAttribute[]; u = { uT: { value: 0 } };
  constructor(scene: THREE.Object3D, private max: number) {
    this.g.setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); this.g.setIndex([0, 1, 2, 0, 2, 3]); this.at = ["aP", "aS", "aC"].map((k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); a.setUsage(THREE.DynamicDrawUsage); this.g.setAttribute(k, a); return a; });
    this.mesh = new THREE.Mesh(this.g, new THREE.ShaderMaterial({ ...PRE, uniforms: this.u, polygonOffset: true, polygonOffsetFactor: -10, polygonOffsetUnits: -10, vertexShader: `
      attribute vec4 aP; attribute vec4 aS; attribute vec4 aC; varying vec2 vP; varying vec4 vS; varying vec4 vC; varying float vR; // aP: x, height, z, size. aS: kind, turn, half depth or its own number, how far along
      void main(){ vC=aC; vS=aS; vR=aP.w; float c=cos(aS.y),s=sin(aS.y); bool lng=abs(aS.x-1.)<.5||abs(aS.x-8.)<.5; vec2 q=position.xy*vec2(aP.w,lng?aS.z:aP.w); vP=lng?q:position.xy; q=vec2(c*q.x-s*q.y,s*q.x+c*q.y); gl_Position=projectionMatrix*viewMatrix*vec4(aP.x+q.x,aP.y,aP.z+q.y,1.); }`, fragmentShader: NOISE + `
      uniform float uT; varying vec2 vP; varying vec4 vS; varying vec4 vC; varying float vR;
      void main(){ float d=length(vP),a=0.,add=.28; vec3 c=vC.rgb; int k=int(vS.x+.5); float an=atan(vP.y,vP.x);
        if(k==0){ // standing water. vS.y: ice 0 to 1, vS.z: seed, vS.w: how near something is to the surface
          vec2 q=vP/max(d,.001); float rim=.86+.09*sin(an*3.+vS.z)+.05*sin(an*5.-vS.z*2.3); float in_=smoothstep(rim,rim-.05,d); vec2 w=vP*vR; float rip=n2(w*1.6+vec2(uT*.25,-uT*.18))*.6+n2(w*3.9-vec2(uT*.4,uT*.12))*.4; float gl=smoothstep(.63,.7,rip)*.55+smoothstep(.5,.0,abs(fract(d*vR*.55-uT*.22)-.5)*9.)*.1;
          vec3 wat=mix(vec3(.012,.055,.075),vec3(.03,.17,.2),rip)+vec3(.35,.7,.75)*gl*.5; float sh=vS.w; vec2 e=vP*vR/vec2(1.15,.95); float body=smoothstep(1.,.55,length(e)+.12*sin(an*4.+uT*2.))*sh; wat*=1.-.85*body; float eye=exp(-dot(w-vec2(0.,.15),w-vec2(0.,.15))*9.)*sh; wat+=vec3(.55,1.,.3)*eye*1.6;
          vec3 ice=vec3(.55,.75,.85)*(.65+.35*n2(w*2.3))+vec3(.5)*smoothstep(.04,.0,abs(n2(w*1.4+3.)-.5))*.9; c=mix(wat,ice,vS.y); float foam=smoothstep(rim-.1,rim-.03,d)*in_*(.35+.65*n2(w*5.+uT*.4)); c+=vec3(.5,.72,.74)*foam*.6; a=in_*.86*vC.a; add=1.; }
        else if(k==1){ // a lit road for a tram. along x. vS.w: 0 to 1 while it waits, then 1 and where its front is, m
          float x=vP.x+vR,y=abs(vP.y),L=2.*vR,W=vS.z,on=min(1.,vS.w),at=vS.w-1.; float ed=smoothstep(.13,.04,abs(y-W+.13)),rail=smoothstep(.07,.03,abs(y-.72)),tie=smoothstep(.17,.12,abs(fract(x/.95)-.5)*.95)*step(y,1.05)*.35; float beat=.55+.45*sin(uT*(5.+16.*on*on)); float run=fract((x-uT*(5.+9.*on))/2.6),chev=smoothstep(.16,.08,abs(run-.5+.18*(y/W)*1.-.09))*smoothstep(W,W*.7,y)*step(.12,y);
          float back=smoothstep(0.,.8,x)*smoothstep(0.,.8,L-x); a=(ed*(.55+.6*beat*on)+rail*.5+tie*.5+chev*(.25+.55*on)*step(at,0.)+.1+.1*beat*on)*back*vC.a; float under=vS.w>1.?exp(-abs(x-at)*.35):0.; a+=under*.5*back*step(y,W); c=mix(c,vec3(1.,.95,.75),under*.8); add=.35; }
        else if(k==2){ float e=smoothstep(1.,.93,d); a=(e*.2+smoothstep(.05,.0,abs(d-.93))*.5+e*.1*n2(vP*9.+uT*.3)+e*.12*smoothstep(.9,0.,d))*vC.a; add=.05; } // the stage light
        else if(k==3){ // a wet foot. vS.z: which one, vS.w: how fresh
          vec2 q=vec2(vP.x,vP.y*vS.z); float s=length((q-vec2(.18,.04))/vec2(.42,.3))-1.; s=min(s,length((q-vec2(-.42,-.02))/vec2(.24,.21))-1.); s=min(s,(length((q-vec2(-.1,.1))/vec2(.4,.15))-1.)); for(int i=0;i<5;i++){ float f=float(i); s=min(s,(length(q-vec2(.68-.055*f*f*.35,-.2+.125*f))/(.09-.008*f)-1.)*.4); } float in_=smoothstep(.1,-.12,s); float gl=smoothstep(.55,.75,n2(vP*7.+vec2(uT*.2)))*.8; c=mix(vec3(.01,.03,.045),vC.rgb,.25+gl*.75); a=in_*vC.a*vS.w; float fro=smoothstep(.35,.05,s)*(1.-in_)*(.4+.6*n2(vP*16.)); c=mix(c,vec3(.7,.9,1.),fro); a=max(a,fro*.5*vC.a*vS.w); add=.8; }
        else if(k==4){ float r=n2(vP*3.+vec2(uT*.12,-uT*.1))*.35; a=smoothstep(1.,.25,d+r*.6)*vC.a; add=1.; } // the color goes out of the ground
        else if(k==5){ // a patch where no bell rings: rings that die before they reach the edge
          float r=fract(uT*.35),q=smoothstep(.05,0.,abs(d-r*.92))*(1.-r)*.5; float dots=step(.5,fract(an/6.2832*36.+uT*.15)); a=(smoothstep(.035,.012,abs(d-.95))*dots*.9+q+.2*smoothstep(.96,.3,d))*vC.a*vS.w; add=.55; }
        else if(k==6){ // the time a parcel has left, going round. vS.w: share left, vS.z: 1 when it is about to go
          float g=mod(an+1.5708+6.2832,6.2832)/6.2832,band=smoothstep(.1,.06,abs(d-.84)); a=band*(step(g,vS.w)*.95+.2); a+=smoothstep(.03,.01,abs(fract(g*12.+.5)-.5)/12.*6.)*step(.6,d)*step(d,.72)*.5; a+=vS.z*.35*step(d,.76)*(.5+.5*sin(uT*30.)); a*=vC.a; add=.45; }
        else if(k==8){ // a strip something is about to come down. along x. vS.z: half its width, vS.w: how soon, 1 and more once it is there
          float x=vP.x+vR,L=2.*vR,W=vS.z,y=abs(vP.y),on=min(1.,vS.w); float ed=max(smoothstep(.16,.05,W-y),smoothstep(.16,.05,L-x)); float run=fract((x-uT*(2.+5.*on))/1.5),chev=smoothstep(.2,.1,abs(run-.5+.3*(y/W)))*step(y,W*.8); float full=step(x,L*on); a=(.2+.3*full+ed*.75+chev*.3*(.4+.6*on)+step(1.001,vS.w)*.25)*smoothstep(0.,.7,x)*vC.a; add=.5; }
        else if(k==9){ // round shapes. vS.z: the part of the middle that is free, and 100 times the angle to each side, vS.w: how soon
          float in0=fract(vS.z),w=floor(vS.z)/100.,on=min(1.,vS.w),aa=abs(an); if(aa>w||d>1.||d<in0)discard; float e=min((1.-d)*vR,in0>.01?(d-in0)*vR:9.); if(w<3.1)e=min(e,d*vR*sin(min(w-aa,1.57))); float ed=smoothstep(.17,.05,e),full=step(d,mix(in0,1.,on)),str=smoothstep(.62,.5,abs(fract((d*vR-uT*1.6)/1.3)-.5)*2.); a=(.17+.26*full+ed*.8+str*.1)*vC.a; add=.5; }
        else if(k==10){ // the one place it does not reach. vS.w: how soon
          float e=smoothstep(.1,.04,abs(d-.93)),q=smoothstep(.07,.02,abs(d-fract(uT*-.9)*.9))*.5,cl=smoothstep(.96,.9,d); a=(cl*.34+e+q*cl)*vC.a; add=.55; }
        else if(k==11){ // an open grave: a dark mouth, the near wall of it in light, loose earth round it
          vec2 q=vP*vec2(1.,1.12); float b=.74+.07*sin(an*5.+vS.z)+.05*sin(an*9.-vS.z*2.); float in_=smoothstep(b,b-.04,d),rim=smoothstep(1.,b+.02,d+.12*n2(vP*9.+vS.z))*(1.-in_); float wall=smoothstep(b-.3,b-.05,d)*step(vP.y,.12)*in_; c=mix(vec3(.004,.006,.008),vec3(.17,.1,.055)*(.5+.7*n2(vP*12.)),wall); c=mix(c,vec3(.3,.19,.1)*(.5+.8*n2(vP*14.)),rim); c+=vec3(.9,.16,.06)*smoothstep(.06,.0,abs(d-b))*.55; a=max(in_,rim)*vC.a*vS.w; add=1.; }
        else { // the mark his maul leaves: a round postmark with wavy lines through it
          float s=smoothstep(.05,.02,abs(d-.9))+smoothstep(.04,.015,abs(d-.6)); s=max(s,smoothstep(.05,.02,abs(vP.y-.09*sin(vP.x*14.)-.16*floor(vP.y/.16+.5)))*step(d,.56)*step(abs(vP.y),.33)); float t=fract(an/6.2832*22.); s=max(s,step(.25,t)*step(t,.7)*step(.69,d)*step(d,.81)); a=s*(.45+.55*n2(vP*13.))*vC.a*vS.w; add=.9; }
        if(a<.004)discard; a=min(a,1.4); gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
        gl_FragColor=vec4(gl_FragColor.rgb*a,min(1.,a*add)); }` })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 1; this.mesh.visible = false; scene.add(this.mesh);
  }
  put(x: number, y: number, z: number, r: number, kind: number, turn: number, p: number, q: number, col: number, a: number) { if (this.n >= this.max || a <= 0) return; const c = COL.setHex(col); this.at[0].setXYZW(this.n, x, y, z, r); this.at[1].setXYZW(this.n, kind, turn, p, q); this.at[2].setXYZW(this.n, c.r, c.g, c.b, a); this.n++; }
  end() { const n = this.n; this.n = 0; this.g.instanceCount = n; this.mesh.visible = n > 0; if (n) for (const a of this.at) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; } }
  dispose() { this.mesh.removeFromParent(); this.g.dispose(); (this.mesh.material as THREE.Material).dispose(); }
}
const COL = new THREE.Color(), M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), H = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P3 = new THREE.Vector3(), S3 = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);

/** a parcel tied up with cord, made of colored boxes in one piece */
function parcelShape(): THREE.BufferGeometry {
  const P: number[] = [], N: number[] = [], C: number[] = [], I: number[] = []; const box = (x: number, y: number, z: number, w: number, h: number, d: number, col: number, dark = 0.7) => { const g = new THREE.BoxGeometry(w, h, d), p = g.attributes.position, n = g.attributes.normal, b = P.length / 3, c = COL.setHex(col); for (let i = 0; i < p.count; i++) { P.push(p.getX(i) + x, p.getY(i) + y, p.getZ(i) + z); N.push(n.getX(i), n.getY(i), n.getZ(i)); const k = p.getY(i) > 0 ? 1 : dark; C.push(c.r * k, c.g * k, c.b * k); } for (let i = 0; i < g.index!.count; i++) I.push(b + g.index!.getX(i)); g.dispose(); };
  box(0, 0.24, 0, 0.62, 0.44, 0.5, 0xb98a55); box(0, 0.468, 0, 0.6, 0.02, 0.48, 0xcda06a); box(0, 0.24, 0, 0.055, 0.47, 0.53, 0xf2e6c4, 0.8); box(0, 0.24, 0, 0.65, 0.47, 0.055, 0xf2e6c4, 0.8); for (const g of [1, -1]) { box(g * 0.07, 0.5, 0.03 * g, 0.12, 0.05, 0.05, 0xf2e6c4); box(g * 0.13, 0.485, 0.09, 0.04, 0.03, 0.1, 0xf2e6c4); }
  box(0.17, 0.483, 0.14, 0.2, 0.012, 0.13, 0xfff6dc); box(-0.2, 0.483, -0.14, 0.11, 0.012, 0.12, 0xc23a2c); box(0.17, 0.2, 0.255, 0.18, 0.14, 0.012, 0xfff6dc); box(-0.19, 0.3, 0.255, 0.1, 0.11, 0.012, 0xc23a2c); // a dial on the front: it is a clock in there
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g;
}

interface Mem { k: LateId; at: number; clip: ClipName; t: number; was: ClipName; wasT: number; cut: number; rise: number; brk: number; cast: number; hit: number; st: St; wind: number; far: boolean; ph: number; ghost: number; mode: string; mAt: number; bow: number; x: number; z: number; yaw: number; seen: number; stage: number; spin: number; step: number }
interface Fallen { k: string; x: number; z: number; yaw: number; t: number; stage: number; spin: number; tint: number; vx: number; vz: number; s: number; ghost: number }
interface Rider { t: number; up: number; x: number; z: number; a: number; ph: number }

export class BossFx {
  private pads: Pads; private parcels: THREE.InstancedMesh; private rods: THREE.InstancedMesh; private cone: THREE.Mesh; private mem = new Map<number, Mem>(); private fallen: Fallen[] = []; private riders = new Map<number, Rider>(); private stamps: { x: number; z: number; a: number; t: number }[] = []; /** 0 to 1: how much color the Hush has taken from the street */ gray = 0; private np = 0; private nr = 0; private light = 0;
  constructor(scene: THREE.Scene, private flare: (x: number, z: number, col: number, p: number, T: number) => void, private low: boolean) {
    this.pads = new Pads(scene, 140); const mat = (o: THREE.MeshStandardMaterialParameters) => (low ? new THREE.MeshLambertMaterial({ vertexColors: o.vertexColors, color: o.color }) : new THREE.MeshStandardMaterial(o));
    const inst = (g: THREE.BufferGeometry, m: THREE.Material, n: number) => { const q = new THREE.InstancedMesh(g, m, n); q.frustumCulled = false; q.castShadow = true; q.receiveShadow = true; q.count = 0; q.visible = false; scene.add(q); return q; };
    this.parcels = inst(parcelShape(), mat({ vertexColors: true, roughness: 0.8 }), 12); this.parcels.setColorAt(0, COL.setHex(0xffffff)); this.rods = inst(new THREE.CylinderGeometry(0.022, 0.022, 1, 5, 1, true).translate(0, 0.5, 0), mat({ color: 0xb08a48, roughness: 0.35, metalness: 0.6 }), 40);
    this.cone = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 1, 1, 24, 1, true).translate(0, 0.5, 0), new THREE.ShaderMaterial({ ...PRE, uniforms: { uK: { value: 0 } }, vertexShader: `varying float vY; varying vec3 vN; varying vec3 vV; void main(){ vY=position.y; vec4 w=modelMatrix*vec4(position,1.); vN=normalize(mat3(modelMatrix)*normal); vV=normalize(cameraPosition-w.xyz); gl_Position=projectionMatrix*viewMatrix*w; }`, fragmentShader: `uniform float uK; varying float vY; varying vec3 vN; varying vec3 vV; void main(){ float f=abs(dot(normalize(vN),vV)); float a=pow(f,1.6)*(.1+.3*vY*vY)*smoothstep(0.,.08,vY)*uK; if(a<.004)discard; gl_FragColor=vec4(vec3(1.,.93,.76)*a,a*.04); }` })); this.cone.renderOrder = 7; this.cone.visible = false; this.cone.frustumCulled = false; scene.add(this.cone);
  }
  clear() { this.snags = []; this.mem.clear(); this.fallen = []; this.riders.clear(); this.stamps = []; this.gray = 0; this.light = 0; this.pads.end(); this.parcels.visible = this.rods.visible = this.cone.visible = false; }
  /** draws one of each far below the floor, so no shader is built in the middle of a fight */
  warm(x: number, z: number) { this.pads.put(x, -60, z, 1, POOL, 0, 0, 0, 0xffffff, 1); this.pads.end(); M.makeTranslation(x, -60, z); for (const m of [this.parcels, this.rods]) { m.setMatrixAt(0, M); m.count = 1; m.visible = true; m.instanceMatrix.needsUpdate = true; } this.cone.position.set(x, -60, z); this.cone.visible = !this.low; }
  owns(k: string): k is LateId { return k in SIZE; }
  /** nobody can see where it is: no mark over it, no bar on it */
  unseen(f: FoeE) { return !!f.b && (f.b.under || (f.k === "hush" && f.b.seen <= 0 && f.st !== St.sleep)); }

  // ------------------------------------------------------------------ what happened
  event(e: Ev, s: Sim, o: Hands): boolean {
    const x = e.x ?? 0, z = e.y ?? 0, { fx, T } = o, n = (q: number) => Math.max(1, Math.round(q * o.k)), a = e.a ?? 0, r = e.r ?? 2, m = this.mem.get(e.id ?? -1); if (this.fresh(e, s, o)) return true;
    switch (e.t) {
      case "boss": if (this.owns(e.k!)) { const q = this.of(e.id!, e.k as LateId, T); q.rise = T; this.entrance(e.k as LateId, x, z, o, n); } return false;
      case "phase": if (m) { m.brk = T; m.stage = e.n ?? 0; o.shake(0.5); fx.ring(x, z, 0.4, 7, 0xfff0d0, 0.5, 0.9, 4); this.breakOff(m.k, x, z, o, n, e.n ?? 1); } return false;
      case "kill": if (!this.owns(e.k!)) return false; this.fall(e, s, o); return true;
      case "wind": if (m) { m.far = Math.hypot(s.x - x, s.y - z) > 3.6; } return false;
      case "slam": { const f = [...this.mem.values()].find((q) => q.k === "postmaster" && Math.hypot(q.x - x, q.z - z) < 2.6 && T - q.hit < 0.35); if (f) { this.stamps.push({ x, z, a: f.yaw, t: T }); if (this.stamps.length > 6) this.stamps.shift(); fx.burst(x, 0.4, z, n(10), 5, 0xc23a2c, { up: 4, s0: 0.07, life: 0.5 }); this.paper(o, x, 0.4, z, n(7), 4); } else if ([...this.mem.values()].some((q) => q.k === "diver" && Math.hypot(q.x - x, q.z - z) < 12)) this.splash(o, x, z, r * 0.6, n(8)); return false; }
      // parcels
      case "parcel": if (e.a === undefined) fx.ring(x, z, 1, 0.3, 0xe8d8b0, 0.25, 0.6); return true; case "parcelkick": fx.burst(x, 0.3, z, n(8), 5, 0xf2e6c4, { ang: a, cone: 1, up: 2, s0: 0.07, life: 0.35 }); fx.ring(x, z, 0.2, 1.4, 0xffe0b0, 0.25, 0.9, 4); return true;
      case "foryou": fx.ring(x, z, 0.3, 2.4, 0xff5a40, 0.5, 1, 4); this.paper(o, x, 1, z, n(5), 3); return true;
      case "parcelpop": { fx.ring(x, z, 0.3, r * 1.4, 0xffd8a0, 0.35, 1, 4); fx.burst(x, 0.5, z, n(20), 6, 0xffa850, { up: 4, g: 8, s0: 0.14, life: 0.5 }); fx.p(x, 0.6, z, 0, 0, 0, 0, 0xfff0d0, o.flash ? 0.9 : 0.3, r * 0.5, r * 0.8, 0.12); this.paper(o, x, 0.6, z, n(14), 6); for (let i = 0; i < n(7); i++) { const q = Math.random() * TAU; fx.bit(x, 0.4, z, Math.cos(q) * 5, 4 + Math.random() * 3, Math.sin(q) * 5, 0.22, 0.02, 0.16, 0xb98a55, 3, 0.05); } fx.scorch(x, z, r * 0.6, 0.5, 40); o.light(x, z, r * 1.8, 0xffa040, 0.6, 0.3); o.shake(0.3 * o.near(x, z)); return true; }
      case "parcelhit": fx.ring(x, z, 0.5, 3.6, 0xffe0a0, 0.5, 1, 4); this.paper(o, x, 1.6, z, n(16), 5); if (m) m.brk = T - 0.02; return true; case "parcelend": this.paper(o, x, 0.4, z, n(5), 2); return true;
      // the ride
      case "whirl": fx.ring(x, z, 2.8, r, 0xffd070, e.n ?? 1, 0.8, 3); fx.ring(x, z, 0.5, r, 0xffd070, 0.7, 0.5); return true;
      case "horsedown": { const h = this.riders.get(e.id!); if (h) h.t = T; fx.ring(x, z, 0.3, 3.4, 0xffe0a0, 0.45, 1, 4); fx.burst(x, 1.2, z, n(18), 5, 0xffd070, { up: 3, s0: 0.08, life: 0.6 }); for (let i = 0; i < n(12); i++) { const q = Math.random() * TAU; fx.bit(x, 1, z, Math.cos(q) * 4, 3 + Math.random() * 4, Math.sin(q) * 4, 0.12, 0.05, 0.3, [0xefe3c8, 0x8a5a34, 0xc02c38, 0xe2a93a][i % 4], 4, 0.05); } o.shake(0.45 * o.near(x, z)); return true; }
      case "remount": for (const h of this.riders.values()) if (h.t > 0) { h.up = T; h.t = -9; } fx.ring(x, z, 0.5, 5, 0xffd070, 0.7, 0.9); return true;
      case "trip": fx.burst(x, 0.4, z, n(9), 4, 0xffe0b0, { up: 2, s0: 0.07, life: 0.35 }); { const h = this.riders.get(e.id!); if (h) h.ph += 0.3; } return true; case "lean": case "leanbell": fx.burst(x, 1.8, z, n(5), 2, 0xc8ff80, { s0: 0.07, life: 0.4 }); return true;
      // the water
      case "dive": this.splash(o, x, z, 1.5, n(20)); return true; case "surface": this.splash(o, x, z, 2.4, n(44)); fx.ring(x, z, 0.4, 5, 0xbfeaf0, 0.6, 0.9, 4); o.shake(0.55 * o.near(x, z)); if (m) m.rise = T - 0.62; return true;
      case "bubbles": for (let i = 0; i < n(e.n ? 16 : 5); i++) { const q = Math.random() * TAU, R = Math.random() * (e.r ?? 0.6); fx.p(x + Math.cos(q) * R, 0.06, z + Math.sin(q) * R, 0, 0.5 + Math.random() * 0.6, 0, 0, 0xb8f0f0, 0.8, 0.05, 0.14, 0.4 + Math.random() * 0.4, 0, 1, Math.random() * (e.n ?? 0.2) * 0.8); } fx.ring(x, z, 0.1, e.r ? e.r * 0.8 : 0.9, 0x9fe0e8, 0.6, 0.5); return true;
      case "bonk": o.shake(0.6); fx.ring(x, z, 0.4, 4.5, e.k === "ice" ? 0xd8f6ff : 0xffe0a0, 0.5, 1, 4); fx.burst(x, 2, z, n(26), 6, e.k === "wire" ? 0x9fdcff : e.k === "ice" ? 0xe8fbff : 0xffd890, { up: 4, g: 8, s0: 0.09, life: 0.7 }); return true;
      case "pool": return true; case "poolend": fx.ring(x, z, 1.4, 0.3, 0x7fc0c8, 0.5, 0.5); return true; case "poolice": fx.ring(x, z, 0.3, r, 0xe0f8ff, 0.4, 0.9, 4); return true;
      // the stage
      case "copy": { fx.ring(x, z, 0.4, 2.8, 0xfff0c8, 0.5, 0.9, 4); this.pages(o, x, 1.6, z, n(8)); if (m) m.cast = -9; return true; }
      case "act": if (m) { if (e.k === "bell") { m.bow = T; } else if (e.n && e.n > 1) { m.cast = T; } this.pages(o, x, 1.4, z, n(3)); } if (e.k === "crowd") fx.ring(x, z, 3, 0.5, 0xff8a60, 0.6, 1, 2); return true;
      case "bossdash": for (let i = 1; i < 7; i++) fx.p(x + Math.cos(a) * i * 0.45, 0.8 + 0.2 * i, z + Math.sin(a) * i * 0.45, 0, 0.3, 0, 0, i & 1 ? 0x9c2434 : 0xd8a63c, 0.5, 0.35, 0.1, 0.25 + i * 0.03); this.pages(o, x, 1.2, z, n(5)); return true;
      // the line
      case "signal": case "points": fx.ring(x, z, 0.4, 2.2, 0xff4a30, 0.6, 0.9); if (e.t === "points") { fx.ring(x, z, 0.3, 3.4, 0xffc040, 0.5, 1, 4); fx.burst(x, 0.2, z, n(14), 4, 0xffd080, { up: 2, s0: 0.07, life: 0.4 }); } return true;
      case "trams": o.shake(0.4 * o.near(x + Math.cos(a) * r * 0.5, z + Math.sin(a) * r * 0.5)); fx.ring(x, z, 0.5, 4, 0xfff0c0, 0.4, 0.9, 4); return true; case "ownlane": o.shake(0.9); fx.burst(x, 1.4, z, n(40), 8, 0xffd080, { up: 4, g: 8, s0: 0.1, life: 0.7 }); fx.ring(x, z, 0.4, 5, 0xfff0c0, 0.5, 1, 4); return true; case "laneend": return true;
      // nothing there
      case "breath": for (let i = 0; i < n(3); i++) fx.p(x + Math.cos(a) * 0.4, 1.9 + Math.random() * 0.4, z + Math.sin(a) * 0.4, Math.cos(a) * 0.9 + (Math.random() - 0.5) * 0.4, 0.25, Math.sin(a) * 0.9 + (Math.random() - 0.5) * 0.4, -0.1, 0xd0ecf8, e.n ? 0.2 : 0.42, 0.14, 0.75, 0.9 + Math.random() * 0.4, 0, 1.4); return true;
      case "gasp": for (let i = 0; i < n(26); i++) { const q = Math.random() * TAU, R = 1.4 + Math.random() * 1.8; fx.p(x + Math.cos(q) * R, 0.4 + Math.random() * 2, z + Math.sin(q) * R, -Math.cos(q) * R * 1.5, 0.3, -Math.sin(q) * R * 1.5, 0, 0xc8f0ff, 0.75, 0.08, 0.03, 0.6, 1, 0.3, Math.random() * 0.2); } fx.ring(x, z, 3, 0.4, 0xbfe8ff, 0.6, 0.7, 2); if (m) m.cast = T; return true;
      case "seen": fx.ring(x, z, 0.4, 5, 0xeaf8ff, 0.5, 1, 4); fx.p(x, 1.6, z, 0, 0, 0, 0, 0xe8f6ff, o.flash ? 0.7 : 0.25, 0.8, 3, 0.22); for (let i = 0; i < n(18); i++) { const q = Math.random() * TAU; fx.bit(x + Math.cos(q) * 0.6, 0.6 + Math.random() * 2, z + Math.sin(q) * 0.6, Math.cos(q) * 2, 1 + Math.random() * 2, Math.sin(q) * 2, 0.07, 0.01, 0.09, 0xb3aecb, 2 + Math.random(), 0.4); } o.shake(0.2); return true;
      case "quieted": fx.ring(x, z, r, 0.3, 0x9fc4d8, 0.6, 0.7, 2); return true;
      case "openup": if (this.owns(e.k!)) { fx.ring(x, z, 2.2, 0.5, 0xffe08a, 0.4, 0.9); if (m) m.bow = T; return true; } return false;
    }
    return false;
  }
  /** hooks that hold fast in a wall, and what the first four do in a turn and with what is new. They are drawn by view.ts, so this keeps no memory of them */
  private snags: { x: number; z: number; id: number; t: number }[] = [];
  private fresh(e: Ev, s: Sim, o: Hands): boolean {
    const x = e.x ?? 0, z = e.y ?? 0, { fx, T } = o, n = (q: number) => Math.max(1, Math.round(q * o.k)), a = e.a ?? 0, R = e.r ?? 2, near = o.near(x, z);
    switch (e.t) {
      case "blow": if (e.k === "sweep" || e.k === "note") fx.ring(x, z, 0.4, 3, e.k === "note" ? 0x9fb8ff : 0xff4030, 0.6, 0.9, 4); if (e.k === "dark") fx.ring(x, z, R, 0.5, 0x9fc4d8, 1.2, 0.8, 2); if (e.k === "listen") fx.ring(x, z, 6, R, 0xdff4ff, 0.7, 0.9, 2); return true;
      case "blowland": switch (e.k) {
        case "hook": this.snags.push({ x: x + Math.cos(a) * R, z: z + Math.sin(a) * R, id: -1, t: T }); for (let i = 1; i < 8; i++) fx.burst(x + (Math.cos(a) * R * i) / 7, 0.7, z + (Math.sin(a) * R * i) / 7, 2, 3, 0xffd8a0, { s0: 0.07, life: 0.25, ang: a, cone: 0.8 }); o.shake(0.35 * near); break;
        case "note": for (let i = 0; i < 3; i++) fx.ring(x, z, NEWT.note.near, R, 0xa9c0ff, 0.35 + i * 0.12, 1, i ? 0 : 4); for (let i = 0; i < n(30); i++) { const q = Math.random() * TAU; fx.p(x + Math.cos(q) * 3, 0.5 + Math.random(), z + Math.sin(q) * 3, Math.cos(q) * 13, 0.4, Math.sin(q) * 13, 0, 0xbccbff, 0.7, 0.16, 0.05, 0.4, 1, 1.2); } o.shake(0.5 * near); break;
        case "gas": for (let d = 1; d < R; d += 1) fx.burst(x + Math.cos(a) * d, 0.3, z + Math.sin(a) * d, n(5), 2.2, d % 2 ? 0x7fc8ff : 0xffa040, { up: 5, s0: 0.2, life: 0.45 }); o.light(x + Math.cos(a) * R * 0.5, z + Math.sin(a) * R * 0.5, 6, 0xffa040, 0.7, 0.4); o.shake(0.3 * near); break;
        case "dig": fx.rubble(x, z, n(12), 4, 0x5a3a22, 0.2); fx.ring(x, z, 0.3, R * 1.3, 0xd8a878, 0.35, 0.8, 4); o.shake(0.3 * near); break;
        case "quarter": for (let i = 0; i < n(18); i++) { const q = a + (Math.random() - 0.5) * 1.5, d = 1.5 + Math.random() * (R - 2); fx.p(x + Math.cos(q) * d, 0.1, z + Math.sin(q) * d, 0, 3 + Math.random() * 4, 0, 0, i & 1 ? 0xffd070 : 0xff7a40, 1, 0.2, 0.05, 0.4, 1, 1); } o.shake(0.25 * near); break;
        case "gush": this.splash(o, x, z, R * 0.7, n(16)); fx.p(x, 1.2, z, 0, 7, 0, 9, 0xd8f6fa, 0.8, 0.7, 1.4, 0.5, 0.3, 0.5); break;
        case "tide": for (let i = 0; i < 9; i++) { const q = (i / 9) * TAU, d = 3 + (i % 3) * 2.6; this.splash(o, x + Math.cos(q) * d, z + Math.sin(q) * d, 1.7, n(9)); } fx.ring(x, z, 1, R, 0xbfeaf0, 0.6, 1, 4); o.shake(0.7); break;
        case "bag": fx.rubble(x, z, n(14), 4, 0xc9a86a, 0.18); fx.burst(x, 0.4, z, n(18), 5, 0xe0c48a, { add: 0, a: 0.7, s0: 0.25, s1: 0.8, life: 0.7, up: 2, g: 2 }); fx.ring(x, z, 0.3, R * 1.4, 0xffe6b0, 0.35, 1, 4); o.shake(0.5 * near); break;
        case "dark": fx.ring(x, z, R, 0.4, 0xbfe0f0, 0.5, 0.8, 4); o.shake(0.4); break; } return true;
      case "snag": { const q = this.snags[this.snags.length - 1]; if (q) q.id = e.id!; fx.burst(x, 0.9, z, n(14), 5, 0xffd8a0, { up: 2, s0: 0.09, life: 0.4 }); fx.rubble(x, z, n(6), 3, 0x9a8a78, 0.16); return true; }
      case "blowhit": case "blowend": return true; case "hush4": fx.ring(x, z, 0.4, 5, 0xffe08a, 0.5, 1, 4); fx.burst(x, 1.6, z, n(18), 5, 0xffe08a, { up: 3, s0: 0.1, life: 0.5 }); return true;
      case "pit": case "pitend": fx.rubble(x, z, n(7), 2.4, 0x5a3a22, 0.18); return true; case "pitfall": fx.ring(x, z, 0.3, 3.4, 0xffe0a0, 0.45, 1, 4); fx.rubble(x, z, n(18), 5, 0x6a4628, 0.24); o.shake(0.6); return true;
      case "bagged": fx.ring(x, z, 0.4, 4.5, 0xffe0a0, 0.5, 1, 4); this.pages(o, x, 1.8, z, n(20)); return true; case "heard": fx.ring(x, z, 0.3, 3, 0xff6048, 0.4, 1, 4); return true; case "unheard": fx.ring(x, z, 0.4, 4, 0xc8f0a0, 0.6, 0.9); return true;
      case "phase": if (this.owns(e.k!)) return false; o.shake(0.6); fx.ring(x, z, 0.4, TURN.push, 0xfff0d0, 0.6, 1, 4); fx.ring(x, z, 0.4, 5, 0xff8a50, 0.8, 0.8); fx.rubble(x, z, n(16), 5.5, { haulback: 0x8a8f94, choir: 0x7a86b8, lamplighter: 0x5a5248, sexton: 0x5a3a22 }[e.k!] ?? 0x807060, 0.22); o.light(x, z, 5, 0xfff0c0, 0.5, 0.5); return true;
    }
    return false;
  }
  /** a new attack on the ground, in its exact shape */
  private blow(q: Blow, s: Sim, o: Hands) {
    const { T, G, fx } = o, S = this.pads, w = clamp(1 - q.left / q.n), up = q.left <= 0 ? 1.2 : w, f = s.foes.find((e) => e.id === q.by), bx = f?.x ?? q.x, bz = f?.y ?? q.y;
    const round = (a: number, wide: number, col: number, al: number, on = up) => S.put(q.x, 0.115, q.y, q.r, SLICE, a, Math.floor(wide * 100) + clamp(q.r0 / q.r, 0, 0.98), on, col, al);
    switch (q.k) {
      case "hook": S.put(q.x + (Math.cos(q.a) * q.r) / 2, 0.115, q.y + (Math.sin(q.a) * q.r) / 2, q.r / 2, BAND, q.a, q.r0, up, RED, 1); if (q.left > 0) { const h = T * (9 + 9 * w), R = 1.5, x1 = bx + Math.cos(h) * R, z1 = bz + Math.sin(h) * R; this.rod(bx, 2, bz, x1, 2.9, z1); G.add(x1, 2.9, z1, 0.5, 0xffd8a0, 0.8); } else this.rod(bx, 1.2, bz, s.x, 0.9, s.y); break;
      case "gas": S.put(q.x + (Math.cos(q.a) * q.r) / 2, 0.115, q.y + (Math.sin(q.a) * q.r) / 2, q.r / 2, BAND, q.a, q.r0, up, RED, 1); for (let d = 1.2; d < q.r; d += 0.9) if (d < q.r * (w * 1.6)) G.add(q.x + Math.cos(q.a) * d, 0.22, q.y + Math.sin(q.a) * d, 0.42 + 0.1 * Math.sin(T * 20 + d * 3), 0x5fb0ff, 0.85); break;
      case "gallop": S.put(q.x + (Math.cos(q.a) * q.r) / 2, 0.115, q.y + (Math.sin(q.a) * q.r) / 2, q.r / 2, BAND, q.a, q.r0, up, RED, 1); break;
      case "note": round(0, 3.15, RED, 1); S.put(q.x, 0.12, q.y, q.r0, SAFE, 0, 0, w, 0xb8f0a0, 0.85); if (o.on(14)) fx.ring(q.x, q.y, q.r0 + 0.2, q.r, 0xa9c0ff, 0.6, 0.45); break;
      case "quarter": round(q.a, q.wide, q.left > 1.25 ? AMBER : RED, q.left > 1.25 ? 0.4 : 1); break;
      case "dig": round(0, 3.15, RED, 1); if (o.on(8)) fx.rubble(q.x, q.y, 2, 1.8, 0x5a3a22, 0.13); break;
      case "gush": round(0, 3.15, RED, 1); if (o.on(3)) { const a = Math.random() * TAU, R = Math.random() * q.r * 0.8; fx.p(q.x + Math.cos(a) * R, 0.08, q.y + Math.sin(a) * R, 0, 1 + 2 * w, 0, 0, 0xd0f8f8, 0.9, 0.06, 0.16, 0.35, 0, 0); } break;
      case "tide": S.put(q.x, 0.115, q.y, q.r * 1.12, POOL, 0, 2.4, 0, 0xffffff, 0.25 + 0.75 * ease(w * 1.3)); round(0, 3.15, RED, 0.3, w); for (const h of q.holes) { S.put(h.x, 0.125, h.y, h.r, SAFE, 0, 0, w, 0xeaffc0, 0.8); S.put(h.x, 0.122, h.y, h.r * 0.95, SPOT, 0, 0, 0, 0xffe0a0, 0.6); G.add(h.x, 0.3, h.y, 1.7, 0xd8f090, 0.3 + 0.2 * Math.sin(T * 8), true); } break;
      case "dark": S.put(q.x, 0.115, q.y, q.r * 1.15, GRAY, 0, 0, 0, 0x04060c, 0.85 + 0.6 * w); round(0, 3.15, 0x5a78a8, 0.35, w); for (const h of q.holes) { S.put(h.x, 0.125, h.y, h.r, SAFE, 0, 0, w, 0xffeaa8, 1); G.add(h.x, 0.3, h.y, h.r * 1.2, 0xffd880, 0.42 + 0.12 * Math.sin(T * 7), true); } break;
      case "bag": { const lock = q.left < NEWT.bag.lock, k = clamp(1 - q.left / NEWT.bag.lock); S.put(q.x, 0.115, q.y, q.r, SPOT, 0, 0, 0, 0xfff2d0, 1.5); round(0, 3.15, lock ? RED : AMBER, lock ? 1 : 0.55, lock ? k : 0); G.add(q.x, 0.2, q.y, q.r * 1.3, 0xfff0c8, 0.35, true); if (lock && k > 0.4 && this.np < 12) { const y = 9 * (1 - (k - 0.4) / 0.6); M.compose(P3.set(q.x, y, q.y), Q.setFromEuler(E.set(0.3, T * 3, 0.2)), S3.set(3, 3.4, 3)); this.parcels.setMatrixAt(this.np, M); this.parcels.setColorAt(this.np, COL.setHex(0xe8d8b0)); this.np++; } break; }
      case "sweep": { round(q.a, q.wide, RED, 1); if (q.left > 0) for (let i = 1; i < 4; i++) round(q.a + Math.sign(q.spin) * i * 0.75, 0.1, AMBER, 0.55 * (Math.sin(T * 10 - i * 1.3) > 0 ? 1 : 0.35), 0); for (let d = 1.4; d < q.r; d += 1.5) G.add(q.x + Math.cos(q.a) * d, 0.12, q.y + Math.sin(q.a) * d, 0.5 + d * 0.13, 0xff4030, 0.4, true); break; }
      case "listen": { const live = q.left <= 0; S.put(s.x, 0.115, s.y, 2.2, STILL, 0, 0, 1, live ? 0xffffff : 0x9fd8f0, 1.4); S.put(s.x, 0.118, s.y, live ? 1.1 : 1.1 + 4.4 * (1 - w), SLICE, 0, 315 + 0.9, 0, live ? 0xff5a40 : 0xdff4ff, 1); break; }
    }
  }
  private entrance(k: LateId, x: number, z: number, o: Hands, n: (q: number) => number) {
    const { fx } = o; o.shake(0.4); switch (k) { case "postmaster": this.paper(o, x, 2.4, z, n(26), 5); break; case "carousel": fx.ring(x, z, 0.5, 6, 0xffd070, 0.8, 1, 4); for (let i = 0; i < 12; i++) fx.p(x + Math.cos(i * 0.5236) * 2, 0.4, z + Math.sin(i * 0.5236) * 2, 0, 3.4, 0, 2, 0xffd884, 1, 0.12, 0.06, 1.1, 1, 0.4); break; case "diver": this.splash(o, x, z, 2.4, n(44)); break; case "understudy": this.pages(o, x, 2.4, z, n(14)); break; case "signalman": for (let i = 0; i < 3; i++) fx.ring(x, z, 0.4, 4 + i * 2, i & 1 ? 0x3fe070 : 0xff4030, 0.5 + i * 0.2, 0.8); break; case "hush": for (let i = 0; i < n(20); i++) { const q = Math.random() * TAU; fx.p(x + Math.cos(q) * 2.4, 0.2, z + Math.sin(q) * 2.4, -Math.cos(q) * 1.6, 1.2, -Math.sin(q) * 1.6, 0, 0xb8dcea, 0.4, 0.3, 0.9, 1.1, 0, 0.8); } break; } }
  private breakOff(k: LateId, x: number, z: number, o: Hands, n: (q: number) => number, stage: number) {
    const C: Record<LateId, number[]> = { postmaster: [0x7a4c2a, 0x94602f, 0xd8a440], carousel: [0xc02c38, 0xf5e8c6, 0xe2a93a], diver: [0xd49a3c, 0x4f9a80, 0xc08a3e], understudy: [0xf3efe4, 0xe6dfd0, 0x9c2434], signalman: [0xd2362a, 0xf2ecdc, 0x6a6560], hush: [0xb3aecb, 0x7f8fb0, 0xc9d2d4] };
    for (let i = 0; i < n(18); i++) { const q = Math.random() * TAU, v = 2.5 + Math.random() * 4; o.fx.bit(x + Math.cos(q) * 0.4, 1.4 + Math.random(), z + Math.sin(q) * 0.4, Math.cos(q) * v, 3 + Math.random() * 4, Math.sin(q) * v, 0.12 + Math.random() * 0.2, 0.04, 0.1 + Math.random() * 0.16, C[k][i % 3], 5, k === "diver" ? 0.2 : 0.05); } if (k === "postmaster") this.paper(o, x, 1.6, z, n(18), 6); if (k === "diver") this.splash(o, x, z, 1.6, n(20)); if (k === "understudy") this.pages(o, x, 1.8, z, n(10)); o.light(x, z, 5, 0xfff0c0, 0.4 + stage * 0.1, 0.5);
  }
  /** loose letters: they flutter down slowly */
  private paper(o: Hands, x: number, y: number, z: number, n: number, v: number) { for (let i = 0; i < n; i++) { const q = Math.random() * TAU, w = v * (0.3 + Math.random() * 0.7); o.fx.bit(x + Math.cos(q) * 0.3, y, z + Math.sin(q) * 0.3, Math.cos(q) * w, 2 + Math.random() * v * 0.7, Math.sin(q) * w, 0.26, 0.012, 0.17, i % 5 ? 0xf6efd8 : 0xc23a2c, 3.5 + Math.random() * 3, 0.45); } }
  private pages(o: Hands, x: number, y: number, z: number, n: number) { for (let i = 0; i < n; i++) { const q = Math.random() * TAU, w = 1 + Math.random() * 2.4; o.fx.bit(x + Math.cos(q) * 0.3, y, z + Math.sin(q) * 0.3, Math.cos(q) * w, 1.5 + Math.random() * 3, Math.sin(q) * w, 0.2, 0.01, 0.27, 0xf4edd6, 3 + Math.random() * 2, 0.5); } }
  private splash(o: Hands, x: number, z: number, r: number, n: number) { for (let i = 0; i < n; i++) { const q = Math.random() * TAU, v = r * (0.7 + Math.random() * 1.6); o.fx.p(x + Math.cos(q) * 0.4, 0.2, z + Math.sin(q) * 0.4, Math.cos(q) * v, 2.5 + Math.random() * 3.4 * Math.min(1.6, r), Math.sin(q) * v, 11, i % 3 ? 0x9fd8e0 : 0xe8fbff, 0.75, 0.1 + Math.random() * 0.1, 0.05, 0.7 + Math.random() * 0.3, 0.4, 0.6); } o.fx.ring(x, z, 0.3, r * 1.5, 0xaee4ea, 0.5, 0.7); }
  private fall(e: Ev, s: Sim, o: Hands) {
    const m = this.mem.get(e.id!), k = e.k as LateId, x = m?.x ?? e.x!, z = m?.z ?? e.y!; this.fallen.push({ k, x, z, yaw: m?.yaw ?? yaw(e.a ?? 0), t: o.T, stage: m?.stage ?? 2, spin: k === "carousel" ? 5 : 0, tint: COAT[s.cfg.ringer] ?? 0xffffff, vx: 0, vz: 0, s: SIZE[k], ghost: 0 });
    if (k === "carousel") for (const h of this.riders.values()) { if (h.t > 0) { this.fallen.push({ k: "ridehorse", x: h.x, z: h.z, yaw: yaw(h.a), t: o.T - FALL, stage: 0, spin: 0, tint: 0xffffff, vx: 0, vz: 0, s: 1.02, ghost: 0 }); continue; } const q = Math.atan2(h.z - z, h.x - x); this.fallen.push({ k: "ridehorse", x: h.x, z: h.z, yaw: yaw(h.a), t: o.T, stage: 0, spin: 0, tint: 0xffffff, vx: Math.cos(q) * 3.4, vz: Math.sin(q) * 3.4, s: 1.02, ghost: 0 }); }
    this.riders.clear(); this.mem.delete(e.id!); const n = (q: number) => Math.round(q * o.k); if (k === "postmaster") this.paper(o, x, 2, z, n(50), 7); if (k === "understudy") this.pages(o, x, 1.8, z, n(24)); if (k === "diver") this.splash(o, x, z, 2, n(30)); if (this.fallen.length > 12) this.fallen.splice(0, this.fallen.length - 12);
  }
  private of(id: number, k: LateId, T: number): Mem { let m = this.mem.get(id); if (!m) this.mem.set(id, (m = { k, at: T, clip: "idle", t: 0, was: "idle", wasT: 0, cut: -9, rise: -9, brk: -9, cast: -9, hit: -9, st: St.idle, wind: 0, far: false, ph: 0, ghost: k === "hush" ? 0.88 : 0, mode: "", mAt: T, bow: -9, x: 0, z: 0, yaw: 0, seen: T, stage: 0, spin: 0, step: 0 })); return m; }

  // ------------------------------------------------------------------ the bosses themselves
  /** Draws one of the six. x, z: where, turn: which way it faces, sp: how fast it goes. Comes with the usual flash and tint. */
  show(f: FoeE, s: Sim, o: Hands, c: Crowd, x: number, z: number, turn: number, sp: number, q: AddOpts): void {
    const { T, dt, fx, G } = o, k = f.k as LateId, b = f.b as BossState, m = this.of(f.id, k, T), asleep = f.st === St.sleep; m.seen = T; m.x = x; m.z = z; m.yaw = turn; m.stage = b.phase; q.scale = SIZE[k]; if (q.flash) q.flash = Math.min(q.flash, k === "carousel" ? 0.12 : 0.2); if (m.mode !== b.mode) { m.mode = b.mode; m.mAt = T; }
    if (f.st === St.wind && m.st !== St.wind) m.wind = Math.max(0.1, f.t); if (f.st !== St.wind && m.st === St.wind) m.hit = T; m.st = f.st;
    let clip: ClipName = "idle", t: number; m.ph += dt * (sp > 0.25 ? sp / (k === "hush" ? 2.2 : k === "signalman" ? 2 : 1.75) : 1); t = m.ph; if (sp > 0.25) clip = sp > 3.4 ? "rush" : "walk"; const w = f.st === St.wind ? 1 - f.t / m.wind : 0, held = T - m.hit, D = (n: ClipName) => c.dur(k, n);
    if (T - m.rise < D("rise") - 0.05) { clip = "rise"; t = T - m.rise; } else if (T - m.brk < D("brk") - 0.04) { clip = "brk"; t = T - m.brk; } else if (f.stun > 0 || (k !== "understudy" && f.vuln > 0.3 && k !== "carousel" && b.mode !== "lunge")) { clip = "reel"; t = T; }
    else if (f.st === St.wind) { const far = (k === "diver" && m.far); clip = far ? "cast" : "windup"; t = far ? w * 0.56 : w * D("windup") * 0.98; } else if (held < 0.44) { const far = k === "diver" && m.far; clip = far ? "cast" : "strike"; t = far ? 0.56 + held : held; }
    let twist = 0;
    switch (k) {
      case "postmaster": if (clip === "brk" || clip === "reel" || clip === "rise") break; if (b.mode === "throw") { clip = "cast"; t = 0.52 * (1 - Math.max(0, b.t) / 0.55); m.cast = T; } else if (T - m.cast < 0.48) { clip = "cast"; t = 0.52 + T - m.cast; } else if (b.mode === "work") { clip = "bow"; t = 0.3 * (1 - Math.max(0, b.t) / 0.3); m.bow = T; } else if (T - m.bow < 0.28) { clip = "bow"; t = 0.3 + T - m.bow; } break;
      case "diver": if (b.mode === "dive") { clip = "bow"; t = 0.6 * (1 - Math.max(0, b.t) / 0.55); } else if (b.under) return; break;
      case "carousel": { if (clip === "walk" || clip === "idle" || clip === "rush") { clip = b.mode === "work" ? "windup" : b.mode === "whirl" ? "rush" : "walk"; t = b.mode === "work" ? 0.5 * clamp((T - m.mAt) / 1) : T; } const up = s.horses.some((h) => h.by === f.id); m.spin = asleep || !up ? m.spin + dt * 0.35 : -b.ang; turn = m.spin; break; }
      case "signalman": if (clip === "brk" || clip === "reel" || clip === "rise") break; if (b.mode === "work") { clip = "cast"; t = 0.4 * (1 - Math.max(0, b.t) / 0.7); m.cast = T; } else if (T - m.cast < 0.58) { clip = "cast"; t = 0.4 + T - m.cast; } break;
      case "hush": { const seen = b.seen > 0 || asleep; if (b.mode === "lunge") { const u = T - m.cast; clip = u < 0.7 ? "windup" : "strike"; t = u < 0.7 ? (u / 0.7) * D("windup") * 0.98 : Math.min(0.38, u - 0.7); } const want = seen ? 0 : b.mode === "lunge" ? 0.8 : 0.9; m.ghost += (want - m.ghost) * Math.min(1, dt * (seen ? 9 : 3)); q.fade = m.ghost < 0.02 ? 0 : m.ghost; q.flash = (q.flash ?? 0) * (1 - m.ghost); break; }
      case "understudy": {
        q.tint = COAT[s.cfg.ringer] ?? 0xffffff; m.stage = b.phase ? b.phase + 1 : b.mode === "bell" || b.mode === "act" ? 1 : 0; const open = f.vuln > 0.05; if (clip === "brk" || clip === "rise") break;
        if (T - m.cast < 0.98 * 1.4) { clip = "cast"; t = (T - m.cast) / 1.4; } else if (b.mode === "bell") { clip = "rise"; t = 0.45 * clamp(1 - b.t / 0.9) * 1.8; } else if (open && T - m.bow < 0.6) { clip = "bow"; t = T - m.bow; } else if (open || f.stun > 0) { clip = "reel"; t = T; } else { clip = sp > 0.4 ? (sp > 5 ? "rush" : "walk") : "idle"; t = m.ph; if (b.gun) { const to = Math.atan2(s.y - z, s.x - x); twist = yaw(to) - turn; twist -= TAU * Math.round(twist / TAU); twist = clamp(twist, -1.4, 1.4); q.upper = "aim"; q.timeU = T % 1.6; q.twist = twist; } }
        if (b.mode === "dash") q.fade = 0.35; if (b.gun) { const uc = q.upper ?? clip, ut = q.upper ? q.timeU! : t; c.handMatrix(k, uc, ut, 10, H, q.upper ? twist : 0); M.makeRotationY(turn).setPosition(x, 0, z).multiply(M2.makeScale(SIZE[k], SIZE[k], SIZE[k])).multiply(H).multiply(M2.makeScale(1.4, 1.4, 1.4).setPosition(0, 0, -0.14 * clamp(1 - held / 0.18))); o.d(b.gun as WeaponId).mat(M); }
        const K = asleep ? 0 : 1; this.light += (K - this.light) * Math.min(1, dt * 3); if (!o.low) { this.cone.visible = this.light > 0.02; this.cone.position.set(x, 0, z); this.cone.scale.set(1.7, 9, 1.7); this.cone.rotation.set(0.12 * Math.sin(T * 0.7), 0, -0.16); (this.cone.material as THREE.ShaderMaterial).uniforms.uK.value = this.light * (0.8 + 0.06 * Math.sin(T * 9)); } this.pads.put(x, 0.045, z, 1.75, SPOT, 0, 0, 0, 0xfff0c8, 1.1 * this.light); break;
      }
    }
    // a turn begins with something breaking off and ends in a roar. What is new after it is one long gesture, held until it lands
    if (b.mode === "turn" && clip !== "brk") { clip = "rise"; t = 0.55 * D("rise") + 0.4 * D("rise") * clamp((T - m.mAt - 0.8) / 0.8); } else if (b.mode === "new" && f.stun <= 0 && clip !== "brk") { const own = s.blows.find((e) => e.by === f.id), left = own ? own.left : 0; if (k === "carousel") clip = own?.k === "quarter" ? "rush" : clip; else { clip = "cast"; t = left > 0 || own ? Math.min(0.5, T - m.mAt) : Math.min(D("cast") - 0.02, 0.56 + (T - m.mAt) * 0.3); } }
    if (asleep && clip !== "rise") { clip = k === "hush" ? "idle" : "reel"; t = T * 0.35; if (k === "carousel" || k === "understudy") clip = "idle"; }
    // one clip melts into the next
    if (clip !== m.clip) { m.was = m.clip; m.wasT = m.t; m.cut = T; m.clip = clip; } m.t = t; const bl = 1 - (T - m.cut) / 0.13; if (bl > 0) { q.clipB = m.was; q.timeB = m.wasT; q.blend = bl; } q.stage = m.stage;
    c.add(k, x, 0, z, turn, clip, t, q);

    // light on it and air around it
    const cs = Math.cos(turn), sn = Math.sin(turn), at = (px: number, pz: number): [number, number] => [x + cs * px + sn * pz, z - sn * px + cs * pz], joint = (bn: number): THREE.Vector3 => { c.handMatrix(k, clip, t, bn, H); return P3.setFromMatrixPosition(H).multiplyScalar(SIZE[k]); };
    if (sp > 0.3 && (k === "postmaster" || k === "diver")) { const st = Math.floor(m.ph / 0.7); if (st !== m.step) { m.step = st; o.shake(0.05 * o.near(x, z)); const c0 = o.loose(x, z); for (let i = 0; i < 4 * o.k; i++) { const a = Math.random() * TAU; fx.p(x + Math.cos(a) * 0.5, 0.08, z + Math.sin(a) * 0.5, Math.cos(a), 0.4, Math.sin(a), 0, k === "diver" ? 0x9fd0d8 : c0, 0.4, 0.14, 0.5, 0.5, 0, 2); } } }
    if (k === "postmaster") { const [a, d] = at(0, 0.62); G.add(a, 2.1, d, 0.4, 0x9ae84a, 0.35); if (o.on(asleep ? 90 : 34)) this.paper(o, x, 2.8, z, 1, 1.4); }
    else if (k === "diver") { const j = joint(4); const [a, d] = at(j.x, j.z + 0.42); G.add(a, j.y + 0.2, d, 0.95, 0x9cf050, 0.6 + 0.1 * Math.sin(T * 5)); const [g, h] = at(0, 1.7); G.add(g, 0.06, h, 1.5, 0x7be030, 0.3, true); if (o.on(7)) { const r = Math.random() * TAU; fx.p(x + Math.cos(r) * 0.5, 1 + Math.random(), z + Math.sin(r) * 0.4, 0, 0, 0, 9, 0xa8e4ea, 0.85, 0.06, 0.05, 0.42, 0, 0); } if (o.on(26)) fx.stain(x, z, 0.5 + Math.random() * 0.4, 0x0c1c22, 0.5, 9); }
    else if (k === "carousel") this.ride(f, b, s, o, x, z, m);
    else if (k === "signalman") { const live = s.lanes.some((l) => l.own === f.id && l.wait > 0), red = 0xff4028, grn = 0x40f078; for (const bn of [12, 13, 15, 16]) { const j = joint(bn), [a, d] = at(j.x, j.z + 0.1); G.add(a, j.y, d, 0.62, (bn % 3 === 0) !== live ? red : grn, live ? 0.7 + 0.25 * Math.sin(T * 14 + bn) : 0.5); } const j = joint(7), [a, d] = at(j.x, j.z), col = live ? red : grn; G.add(a, Math.max(0.4, j.y - 0.5), d, 0.75, col, 0.75); G.add(a, 0.06, d, 2.3, col, 0.34, true); if (live && !asleep) this.flare(a, d, col, 14, 0.2); }
    else if (k === "hush") { const near = clamp(1.15 - Math.hypot(s.x - x, s.y - z) / 9), g = m.ghost; if (!asleep) { this.want = Math.max(this.want, near * g * 0.8); this.pads.put(x, 0.04, z, 3.4, GRAY, 0, 0, 0, 0x2a323c, 0.42 * clamp(g * 1.2)); } if (g < 0.5) { G.add(x, 0.06, z, 2.2, 0xcfe4ff, 0.3 * (1 - g), true); } if (o.on(g > 0.5 ? 12 : 20)) { const a = Math.random() * TAU; fx.p(x + Math.cos(a) * 0.8, 0.15 + Math.random() * 0.4, z + Math.sin(a) * 0.8, Math.cos(a) * 0.3, 0.12, Math.sin(a) * 0.3, 0, 0xc4e0ee, 0.22, 0.25, 0.8, 1.4, 0, 0.6); } }
  }
  private want = 0;
  /** bulbs that run round the rim and give up one by one, and the chains the horses fly on */
  private ride(f: FoeE, b: BossState, s: Sim, o: Hands, x: number, z: number, m: Mem) {
    const { T, G } = o, S = SIZE.carousel, dead = b.phase * 0.22, n = o.low ? 8 : 16, asleep = f.st === St.sleep, open = f.stun > 0; for (let i = 0; i < n; i++) { const a = -m.spin + (i / n) * TAU, run = ((i / n) * 4 - T * (b.mode === "whirl" ? 3 : 1.4)) % 1, k = Math.sin(i * 12.9) * 0.5 + 0.5 < dead ? 0.12 * (Math.random() < 0.08 ? 5 : 1) : asleep ? 0.16 : open ? (Math.sin(T * 24 + i) > 0 ? 0.5 : 0.1) : 0.42 + 0.5 * Math.max(0, 1 - Math.abs(((run + 1) % 1) - 0.5) * 4); G.add(x + Math.cos(a) * 1.69 * S, 2.84 * S, z + Math.sin(a) * 1.69 * S, 0.34, i & 1 ? 0xffd070 : 0xff9a50, k); }
    G.add(x, 0.07, z, 3.6, 0xffb850, asleep ? 0.1 : 0.34 - dead * 0.3, true); for (let i = 0; i < 4; i++) { const a = -m.spin + (i * TAU) / 4; G.add(x + Math.cos(a) * 0.78 * S, 1.9 * S, z + Math.sin(a) * 0.78 * S, 0.42, 0xb8f070, 0.4); } if (!asleep) this.flare(x, z, 0xffc070, 16, 0.2);
    for (const h of s.horses) if (h.by === f.id && !h.down) { const r = this.riders.get(h.id); if (!r) continue; const a = Math.atan2(r.z - z, r.x - x); this.rod(x + Math.cos(a) * 1.6 * S, 2.74 * S, z + Math.sin(a) * 1.6 * S, r.x, 2.62, r.z); }
  }
  private rod(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number) { let px = x0, py = y0, pz = z0; for (let i = 1; i <= 4; i++) { const k = i / 4, x = x0 + (x1 - x0) * k, y = y0 + (y1 - y0) * k - 0.3 * Math.sin(k * Math.PI), z = z0 + (z1 - z0) * k; if (this.nr >= 40) return; P3.set(x - px, y - py, z - pz); const L = P3.length() || 0.01; Q.setFromUnitVectors(UP, P3.multiplyScalar(1 / L)); this.rods.setMatrixAt(this.nr++, M.compose(S3.set(px, py, pz), Q, P3.set(1, L, 1))); px = x; py = y; pz = z; } }

  // ------------------------------------------------------------------ everything else that is a body. Between the crowd's begin and end
  people(s: Sim, al: number, o: Hands, c: Crowd): void {
    const { T, dt, G } = o, L = (a: number, b: number) => a + (b - a) * al; for (const h of s.horses) {
      let r = this.riders.get(h.id); if (!r) this.riders.set(h.id, (r = { t: -9, up: T, x: h.x, z: h.y, a: h.a, ph: h.id * 0.31 })); r.x = L(h.px, h.x); r.z = L(h.py, h.y); if (!h.down) { let d = h.a - r.a; d -= TAU * Math.round(d / TAU); r.a += d * Math.min(1, dt * 14); } const sp = Math.hypot(h.x - h.px, h.y - h.py) * 30; r.ph += dt * (0.25 + sp / 3.4); const f = s.foes.find((q) => q.id === h.by), dir = f?.b?.dir ?? 1;
      let clip: ClipName = "rush", t = r.ph * 0.62; if (h.down) { const u = T - (r.t > 0 ? r.t : T - 3); clip = u < 1.6 ? "bfall" : "reel"; t = u < 1.6 ? u * 1.5 : T; } else if (h.lean > 0) { clip = dir > 0 ? "windup" : "cast"; t = 0.45; } const o2: AddOpts = { scale: 1.02, flash: h.bump < 0.12 ? (o.flash ? 0.5 : 0.18) * (1 - h.bump / 0.12) : 0, stage: 0 }; const u = (T - r.up) / 0.6; if (u < 1) o2.fade = 1 - ease(u);
      c.add("ridehorse", r.x, 0, r.z, yaw(r.a), clip, t, o2); if (!h.down) { G.add(r.x + Math.cos(r.a) * 0.8, 1.9, r.z + Math.sin(r.a) * 0.8, 0.42, 0xff7038, h.lean > 0 ? 0.95 : 0.55); G.add(r.x, 0.06, r.z, 0.95, h.hp < 0.45 ? 0xff7040 : 0xffb850, 0.26, true); if (h.hp < 0.45 && o.on(14)) o.fx.p(r.x, 1.4, r.z, 0, 0.8, 0, 0, 0x5a4a40, 0.35, 0.2, 0.7, 0.8, 0, 1); }
    }
    if (this.riders.size && !s.horses.length) this.riders.clear();
    for (let i = this.fallen.length - 1; i >= 0; i--) {
      const q = this.fallen[i], u = T - q.t; if (u > LIE + (q.k === "ridehorse" ? FALL : 0)) { this.fallen.splice(i, 1); continue; } const k = ease(u / 1.2); q.x += q.vx * dt; q.z += q.vz * dt; q.vx *= 1 - Math.min(1, dt * 3); q.vz *= 1 - Math.min(1, dt * 3); if (q.spin) { q.spin *= 1 - Math.min(1, dt * 1.6); q.yaw += q.spin * dt; }
      const end = LIE - 1.2, op: AddOpts = { scale: q.s, stage: q.k === "understudy" ? 3 : q.stage, tint: q.tint, fade: u > end ? clamp((u - end) / 1.1) : 0, flash: u < 0.12 ? (o.flash ? 0.6 : 0.2) * (1 - u / 0.12) : 0 }; if (q.k === "diver") op.squash = u < 0.55 ? -0.12 * Math.sin((u / 0.55) * Math.PI) : 0.42 * ease((u - 0.7) / 1.3); if (q.k === "hush") op.squash = 0.62 * ease((u - 1) / 1); const land = q.k === "hush" ? 1.9 : q.k === "ridehorse" ? 1.1 : 1.5;
      c.add(q.k, q.x, u > end ? -(u - end) * 0.15 : 0, q.z, q.yaw, "bfall", Math.min(FALL - 0.03, u), op); if (u - dt < land && u >= land && q.t + land <= T) { o.shake(q.k === "ridehorse" || q.k === "hush" ? 0.12 : 0.6); const c0 = o.loose(q.x, q.z); for (let j = 0; j < 14 * o.k; j++) { const a = (j / 14) * TAU; o.fx.p(q.x + Math.cos(a) * 0.8, 0.2, q.z + Math.sin(a) * 0.8, Math.cos(a) * 3, 0.6, Math.sin(a) * 3, 0, c0, 0.4, 0.3, 1.2, 0.9, 0, 2.2); } if (q.k === "postmaster") this.paper(o, q.x, 0.8, q.z, Math.round(24 * o.k), 5); if (q.k === "diver") { this.splash(o, q.x, q.z, 2, 30 * o.k); o.fx.stain(q.x, q.z, 2.4, 0x0c1c22, 0.7, 60); } }
      if (q.k === "diver" && u > 0.7 && u < 2.2 && o.many(1)) o.fx.p(q.x + (Math.random() - 0.5) * 0.6, 1.4 * (1 - k) + 0.4, q.z, (Math.random() - 0.5) * 2, 1.6, (Math.random() - 0.5) * 2, 0, 0xc8e8e0, 0.4, 0.15, 0.6, 0.6, 0, 1.5); if (q.k === "signalman" && u < 2.4) for (let j = 0; j < 3; j++) if (Math.sin(T * 30 + j * 2) > 0.2 + u * 0.3) G.add(q.x + (j - 1) * 0.8, 1.6 * (1 - k) + 0.3, q.z, 0.6, j & 1 ? 0x40f078 : 0xff4028, 0.6); if (q.k === "carousel" && u < 3) for (let j = 0; j < 8; j++) if (Math.random() > u / 3) G.add(q.x + Math.cos(j * 0.785) * 2, 3.2 - 1.6 * k, q.z + Math.sin(j * 0.785) * 2, 0.4, 0xffc060, 0.5);
    }
    for (const [id, m] of this.mem) if (T - m.seen > 4) this.mem.delete(id);
  }

  // ------------------------------------------------------------------ the ground, and what stands on it
  draw(s: Sim, al: number, o: Hands): void {
    const { T, dt, G, fx } = o, S = this.pads; S.u.uT.value = T % 600; const L = (a: number, b: number) => a + (b - a) * al;
    for (const p of s.pools) { const ice = clamp(p.ice); S.put(p.x, 0.034, p.y, p.r * 1.12, POOL, ice, p.id % 7, 0, 0xffffff, 1); if (p.live > 0 && o.on(4)) { const a = Math.random() * TAU, d = Math.random() * TAU; fx.beam(p.x + Math.cos(a) * p.r * 0.7, 0.12, p.y + Math.sin(a) * p.r * 0.7, p.x + Math.cos(d) * p.r * 0.7, 0.12, p.y + Math.sin(d) * p.r * 0.7, 0.16, 0x9fdcff, 0.14, 1, 1); } if (!ice && o.on(22) && Math.random() < 0.5) { const a = Math.random() * TAU, R = Math.random() * p.r * 0.7; fx.p(p.x + Math.cos(a) * R, 0.05, p.y + Math.sin(a) * R, 0, 0.3, 0, 0, 0xb8ecf0, 0.7, 0.03, 0.09, 0.4, 0, 0); } }
    // where it swims: a dark shape with one light in it, on dry ground too
    for (const f of s.foes) if (f.k === "diver" && f.b?.under) { const x = L(f.px, f.x), z = L(f.py, f.y), up = f.b.mode === "rise"; S.put(x, 0.04, z, up ? 1.9 : 1.35, POOL, 0, 3, up ? 1 : 0.75, 0xffffff, 1); G.add(x, 0.1, z, up ? 0.7 : 0.4, 0xa8f060, 0.7 + 0.25 * Math.sin(T * 9), true); if (up && o.on(3)) { const a = Math.random() * TAU, R = Math.random() * 1.5; fx.p(x + Math.cos(a) * R, 0.06, z + Math.sin(a) * R, 0, 1.2, 0, 0, 0xd0f8f8, 0.85, 0.05, 0.13, 0.35, 0, 0); } const m = this.mem.get(f.id); if (m) { m.seen = T; m.x = x; m.z = z; } }
    for (const l of s.lanes) this.lane(l, o);
    for (const p of s.prints) { const age = p.until - s.t; S.put(p.x - Math.sin(p.a) * (p.left ? 0.2 : -0.2), 0.042, p.y + Math.cos(p.a) * (p.left ? 0.2 : -0.2), 0.36, PRINT, p.a, p.left ? 1 : -1, clamp(age / 1.4) * (age > 3.1 ? 1 : 0.9), p.fake ? 0x8a9aa4 : 0xc8ecfa, p.fake ? 0.6 : 1.1); }
    for (const p of s.pits) S.put(p.x, 0.1, p.y, p.r * 1.35, HOLE, 0, p.id % 6, clamp(Math.min((s.t - p.from) / 0.3, (p.until - s.t) / 0.6)), 0xffffff, 1);
    for (const p of s.quiets) S.put(p.x, 0.045, p.y, p.r, STILL, 0, 0, clamp((p.until - s.t) / 1), 0x9fc8e0, 0.9);
    for (let i = this.stamps.length - 1; i >= 0; i--) { const q = this.stamps[i], u = T - q.t; if (u > 7) { this.stamps.splice(i, 1); continue; } S.put(q.x, 0.04, q.z, 1.7, STAMP, -q.a, 0, clamp((7 - u) / 2), 0xb0302a, 0.85); }
    // parcels: they tick, they swell, and the ring says how long
    this.np = 0; for (const p of s.parcels) {
      const fly = p.air, x = p.x + (p.sx - p.x) * fly, z = p.y + (p.sy - p.y) * fly, y = fly > 0 ? 2.2 * fly + 2.4 * Math.sin(fly * Math.PI) : 0, k = clamp(p.left / p.n), hot = p.root ? 1 : 0, beat = Math.max(0, Math.sin(T * (6 + 26 * (1 - k)))), sw = (p.big ? 2.3 : 1) * (hot ? 1.15 + 0.45 * (1 - p.left / 0.95) + 0.08 * beat : 0.98 + 0.05 * beat), v = Math.hypot(p.vx, p.vy); if (this.np >= 12) break;
      M.compose(P3.set(x, y + (v > 1 ? Math.abs(Math.sin(T * 14 + p.id)) * 0.12 : 0), z), Q.setFromEuler(E.set(fly * 5 + Math.sin(T * 9 + p.id) * 0.05 * (v > 1 ? 3 : 1), p.id * 1.3 + fly * 4 + v * 0.1 * T, Math.sin(T * 31) * 0.06 * (hot + 0.2), "YXZ")), S3.set(sw * 1.12, sw * 1.12, sw * 1.12)); this.parcels.setMatrixAt(this.np, M); this.parcels.setColorAt(this.np, COL.setHex(p.you ? 0xffb0a0 : 0xffffff).lerp(COL2.setHex(0xff5030), hot * (0.35 + 0.45 * beat))); this.np++;
      if (p.big) S.put(p.x, 0.115, p.y, p.r, SLICE, 0, 315, 1 - k, k < 0.45 ? RED : AMBER, k < 0.45 ? 1 : 0.7); if (fly <= 0) { S.put(p.x, 0.05, p.y, p.big ? 1.7 : p.you ? 1.05 : 0.85, FUSE, 0, hot, k, k < 0.35 ? 0xff5030 : p.you ? 0xff9a50 : 0xffd070, 0.95); G.add(x, 0.62, z, 0.35 + 0.3 * beat, 0xff6a38, 0.3 + 0.6 * beat * (1.2 - k)); }
      if (p.you && o.on(8)) fx.ring(p.x, p.y, 0.2, 1, 0xff7a50, 0.3, 0.5);
    }
    for (const q of s.blows) this.blow(q, s, o); this.snags = this.snags.filter((q) => { const f = s.foes.find((e) => e.id === q.id); if (f && f.stun > 0) this.rod(f.x, 1.3, f.y, q.x, 0.8, q.z); return T - q.t < 0.2 || (!!f && f.stun > 0); });
    this.parcels.count = this.np; this.parcels.visible = this.np > 0; if (this.np) { this.parcels.instanceMatrix.needsUpdate = true; this.parcels.instanceColor!.needsUpdate = true; }
    this.rods.count = this.nr; this.rods.visible = this.nr > 0; if (this.nr) this.rods.instanceMatrix.needsUpdate = true; this.nr = 0;
    if (![...this.mem.values()].some((m) => m.k === "understudy" && T - m.seen < 0.3)) { this.light *= 1 - Math.min(1, dt * 3); if (this.light < 0.02) this.cone.visible = false; else (this.cone.material as THREE.ShaderMaterial).uniforms.uK.value = this.light * 0.8; }
    this.gray += (this.want - this.gray) * Math.min(1, dt * 3); if (this.gray < 0.01) this.gray = 0; this.want = 0; S.end();
  }
  /** a lit road, lamps along it, and what comes down it */
  private lane(l: Lane, o: Hands) {
    const { G, T } = o, S = this.pads, on = clamp(1 - l.wait / l.n), go = l.at >= 0, two = l.len2 > 0, part = (x: number, z: number, a: number, len: number, off: number) => { if (len < 0.5) return; const c = Math.cos(a), n = Math.sin(a); S.put(x + (c * len) / 2, 0.048, z + (n * len) / 2, len / 2, LANE, a, l.half, go ? 1 + Math.max(0.01, l.at - off) : on, 0xff5a30, 1); const st = o.low ? 4 : 2.4; for (let d = st / 2; d < len; d += st) for (const w of [-1, 1]) { const run = Math.sin(T * (6 + 12 * on) - (d + off) * 0.9) > 0.3; G.add(x + c * d - n * w * l.half, 0.08, z + n * d + c * w * l.half, 0.42, run ? 0xffc040 : 0xff3a20, run ? 0.95 : 0.4, true); } };
    part(l.x, l.y, l.a, l.len, 0); if (two) part(l.bx, l.by, l.a2, l.len2, l.len);
    if (!go) { if (on > 0.4) { const f = (on - 0.4) / 0.6; G.add(l.x, 1.3, l.y, 1.6 * f, 0xfff0c0, 0.8 * f); G.add(l.x + Math.cos(l.a) * 1.5, 0.08, l.y + Math.sin(l.a) * 1.5, 2.6 * f, 0xfff0c0, 0.5 * f, true); } return; }
    const run = (l.at > l.len && two), a = run ? l.a2 : l.a, d = run ? l.at - l.len : l.at, bx = run ? l.bx : l.x, bz = run ? l.by : l.y, c = Math.cos(a), n = Math.sin(a), nx = bx + c * d, nz = bz + n * d, end = run ? l.len2 : l.len; o.d("tram_plow").add(nx - c * 5.6, 0, nz - n * 5.6, -a, 0.98); if (d < end + 1) { G.add(nx + c * 1.8, 0.1, nz + n * 1.8, 4.6, 0xfff0c0, 0.85, true); G.add(nx + c * 0.4, 1.2, nz + n * 0.4, 1.9, 0xfff4d0, 0.95); this.flare(nx + c * 2, nz + n * 2, 0xfff0c0, 46, 0.16); }
    if (o.on(2)) for (const w of [-0.7, 0.7]) o.fx.burst(nx - c * 4 - n * w, 0.15, nz - n * 4 + c * w, 2, 4, 0xffc070, { s0: 0.07, up: 2, life: 0.35 }); if (o.on(4)) o.shake(0.16 * o.near(nx, nz));
  }
  dispose() { this.pads.dispose(); for (const m of [this.parcels, this.rods, this.cone]) { m.removeFromParent(); m.geometry.dispose(); (m.material as THREE.Material).dispose(); } }
}
const COL2 = new THREE.Color();
