/** The big moves of Juno, Bram, Tilda, Hollis, Vesper and Cass, and what they leave in the street for a while. Reads core/tolls.ts, never changes it.
 *  Everything is pooled: two sheets of quads and roots with one draw call each, one ghost tram, one fan of light. Nothing here is drawn once per foe. */
import * as THREE from "three";
import type { Ev, Sim } from "../core/sim";
import type { Crowd } from "./crowd";
import type { Pad } from "./padded";
import type { Hands } from "./armfx";
import { drained } from "./drain";

const TAU = Math.PI * 2, yaw = (a: number) => Math.PI / 2 - a, clamp = (v: number, a = 0, b = 1) => (v < a ? a : v > b ? b : v), ease = (k: number) => { k = clamp(k); return k * k * (3 - 2 * k); };
const PRE = { transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor } as const;
const NOISE = /* glsl */ `float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}`;

const quad = () => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
const strip = (n: number) => { const p: number[] = [], ix: number[] = []; for (let i = 0; i <= n; i++) p.push(i / n, -1, 0, i / n, 1, 0); for (let i = 0; i < n; i++) ix.push(i * 2, i * 2 + 1, i * 2 + 3, i * 2, i * 2 + 3, i * 2 + 2); const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); return g; };
/** copies of one flat shape, dealt out again each frame */
class Deal {
  n = 0; mesh: THREE.Mesh; private g = new THREE.InstancedBufferGeometry(); private at: THREE.InstancedBufferAttribute[];
  constructor(scene: THREE.Object3D, base: THREE.BufferGeometry, private max: number, names: string[], mat: THREE.ShaderMaterial, order: number) { this.g.index = base.index; this.g.setAttribute("position", base.attributes.position); this.at = names.map((k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); a.setUsage(THREE.DynamicDrawUsage); this.g.setAttribute(k, a); return a; }); this.mesh = new THREE.Mesh(this.g, mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = order; this.mesh.visible = false; scene.add(this.mesh); }
  put(...v: [number, number, number, number][]) { if (this.n >= this.max) return; for (let i = 0; i < v.length; i++) this.at[i].setXYZW(this.n, ...v[i]); this.n++; }
  end() { const n = this.n; this.n = 0; this.g.instanceCount = n; this.mesh.visible = n > 0; if (n) for (const a of this.at) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; } }
  dispose() { this.mesh.removeFromParent(); this.g.dispose(); (this.mesh.material as THREE.Material).dispose(); }
}
/** kinds of sheet */
const PIT = 0, CLOCK = 1, RAIL = 2, STAR = 3, WAVE = 4;
/** rays in the fan of light */
const RAYS = 26;
type Flare = (x: number, z: number, col: number, p: number, secs: number) => void;

export class TollFx {
  private sheets: Deal; private roots: Deal; private u = { uT: { value: 0 } }; private tram: THREE.Mesh | null = null; private tu = { uT: this.u.uT, uA: { value: new THREE.Vector4() }, uL: { value: 1 } }; private fan: THREE.Mesh; private fp: THREE.BufferAttribute; private fu = { uT: this.u.uT, uK: { value: 0 } };
  /** 0 to 1, how much color is gone */ private drain = 0; private stop = { x: 0, y: 0, t: -9, T: 4 }; private go = { x: 0, y: 0, t: -9 };
  private line: { x: number; y: number; a: number; r: number; t: number; T: number } | null = null; private jaw = new Map<number, number>(); private ph = new Map<number, number>(); private open = new Map<number, number>(); private shut: { x: number; y: number; r: number; t: number }[] = []; private waves: { x: number; y: number; r: number; t: number; T: number; col: number }[] = [];
  constructor(private scene: THREE.Scene, private shape: (n: string) => THREE.BufferGeometry, private flare: Flare, low: boolean) {
    this.sheets = new Deal(scene, quad(), 40, ["aP", "aS", "aC"], new THREE.ShaderMaterial({ ...PRE, uniforms: this.u, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, vertexShader: `
      attribute vec4 aP; attribute vec4 aS; attribute vec4 aC; varying vec2 vP; varying vec4 vS; varying vec4 vC; varying float vR;
      void main(){ vC=aC; vS=aS; float c=cos(aS.y),s=sin(aS.y); vec2 q=position.xy*vec2(aP.w,aS.x==1.||aS.x==3.?aP.w:aS.z); vP=aS.x>1.5&&aS.x<2.5?q:position.xy; vR=aP.w; q=vec2(c*q.x-s*q.y,s*q.x+c*q.y); gl_Position=projectionMatrix*viewMatrix*vec4(aP.x+q.x,aP.y,aP.z+q.y,1.); }`, fragmentShader: NOISE + `
      uniform float uT; varying vec2 vP; varying vec4 vS; varying vec4 vC; varying float vR; // vS: kind, turn, half depth or its own number, how far along. vC: color, strength
      float bar(vec2 p,float a,float l,float w){ vec2 d=vec2(sin(a),-cos(a)); float u=dot(p,d),v=abs(dot(p,vec2(-d.y,d.x))); return smoothstep(w,w*.45,v)*step(-.09,u)*smoothstep(l,l-.012,u); }
      void main(){ float d=length(vP),a=0.; vec3 c=vC.rgb; int k=int(vS.x+.5); float e=0.;
        if(k==0){ // a hole: torn edge, earth walls that go down, a cold light far below, and black roots that crawl outward
          float an=atan(vP.y,vP.x),o=vS.w,sd=vS.y*3.1; vec2 q=vP/max(d,.001); float rim=.5*o*(.86+.3*n2(q*2.6+sd)+.1*n2(q*8.+sd));
          float in_=smoothstep(rim,rim-.035,d); vec2 far=vP+vec2(0.,.1*o); float dep=smoothstep(rim*.98,rim*.55,length(far)); vec3 wall=vec3(.2,.13,.085)*(.6+.8*n2(vec2(an*9.,d*22.)))*(1.-dep); vec3 deep=vC.rgb*(.05+1.5*pow(n2(vP*5.+vec2(uT*.35,-uT*.5)),4.))*smoothstep(rim*.7,0.,length(far))*(.75+.25*sin(uT*5.)); 
          float soil=smoothstep(rim+.1,rim+.02,d)*(1.-in_)*(.5+.6*n2(vP*24.+sd)); c=mix(vec3(.23,.165,.11)*(.7+.7*n2(vP*31.)),wall*.8+deep,in_); a=max(in_,soil*o); c+=vC.rgb*.8*exp(-pow((d-rim+.05)/.028,2.))*(.65+.35*sin(uT*4.+an*3.)); a*=vC.a; e=1.; }
        else if(k==1){ // a clock the size of a street corner. vS.z: minute hand
          float w=1.1/max(vR,1.),an=atan(vP.x,-vP.y); float t=fract(an/6.2832*60.+.5)-.5,h=fract(an/6.2832*12.+.5)-.5; a=smoothstep(w*.12,0.,abs(d-.97))+.6*smoothstep(w*.07,0.,abs(d-.84)); a=max(a,smoothstep(.09,.05,abs(t))*step(.9,d)*step(d,.96)*.8); a=max(a,smoothstep(.035,.02,abs(h))*step(.72,d)*step(d,.95)); 
          a=max(a,bar(vP,vS.z,.8,.02)*.95); a=max(a,bar(vP,vS.z*.0833+2.1,.52,.034)*.95); a=max(a,smoothstep(.05,.035,d)); float gone=mod(an+6.2832,6.2832)/6.2832; a+=step(gone,vS.w)*smoothstep(.84,.2,d)*0.+.12*step(gone,vS.w)*smoothstep(.835,.825,d); a*=vC.a; }
        else if(k==2){ // two rails and their sleepers, bright under the tram and just ahead of it. vS.w: where its front is
          float x=vP.x+vR,y=abs(vP.y),L=2.*vR; float r=smoothstep(.075,.03,abs(y-.72)),s=smoothstep(.17,.12,abs(fract(x/.95)-.5)*.95)*step(y,1.12)*.4; float f=vS.w-x; float on=smoothstep(-7.,-.5,-abs(f))*0.+(f>0.?exp(-f*.09):smoothstep(6.5,0.,-f)); a=(r+s*.8)*(.22+1.1*on)*smoothstep(0.,1.4,x)*smoothstep(0.,2.,L-x)*vC.a; a+=.2*smoothstep(1.3,.2,y)*on*vC.a*smoothstep(0.,2.,L-x)*smoothstep(0.,1.4,x); }
        else if(k==3){ // a five pointed star drawn in one line
          float an=atan(vP.x,-vP.y)+vS.z; float s5=cos(floor(.5+an/1.25664)*1.25664-an)*d; float n=abs(s5-.36); vec2 q=vP; float st=1e3; for(int i=0;i<5;i++){ float b=float(i)*1.25664+vS.z; vec2 nn=vec2(sin(b),-cos(b)); st=min(st,abs(dot(q,nn)-.31)+step(1.,d)*9.); } a=smoothstep(.022,.004,st)*step(d,.98)+smoothstep(.02,.006,abs(d-.97)); a*=vC.a; a+=.1*vC.a*step(d,.97); }
        else { float w=.05+.1*(1.-vS.w); a=smoothstep(w,0.,abs(d-.93+w))*vC.a*(1.-vS.w)*(1.-vS.w); a+=.18*smoothstep(0.,.93,d)*step(d,.93)*vC.a*(1.-vS.w)*(1.-vS.w); }
        if(a<.004)discard; a=min(a,1.6); gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
        gl_FragColor=e>.5?vec4(gl_FragColor.rgb*a,a):vec4(gl_FragColor.rgb*a,a*.28); }` }), 3);
    // roots of dark: thick at the hole, thin at the tip, bent over and feeling about
    this.roots = new Deal(scene, strip(low ? 7 : 12), 60, ["aA", "aB"], new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: this.u, vertexShader: `
      uniform float uT; attribute vec4 aA; attribute vec4 aB; varying float vU; varying float vV; // aA: foot x z, way it leans, seed. aB: length, thickness, how far out 0 to 1, middle of the hole's pull
      vec3 at(float u){ float s=aA.w*6.283,g=aB.z,L=aB.x*g; vec2 d=vec2(cos(aA.z),sin(aA.z)),n=vec2(-d.y,d.x); float up=sin(min(1.,u*1.15)*2.5)*.62*L, out_=(u*.35+u*u*.75)*L; float w=(sin(uT*3.1+s+u*4.5)*.16+sin(uT*1.7+s*2.3+u*8.)*.07)*u*L; return vec3(aA.x+d.x*out_+n.x*w,up+.03+sin(uT*2.3+s)*.06*u*L,aA.y+d.y*out_+n.y*w); }
      void main(){ vU=position.x; vV=position.y; vec4 a=viewMatrix*vec4(at(position.x),1.),b=viewMatrix*vec4(at(position.x+.04),1.); vec2 t=normalize(b.xy-a.xy+1e-5); a.xy+=vec2(-t.y,t.x)*position.y*aB.y*(1.-.93*position.x)*smoothstep(0.,.25,aB.z); gl_Position=projectionMatrix*a; }`,
      fragmentShader: `varying float vU; varying float vV; void main(){ float k=1.-abs(vV); vec3 c=mix(vec3(.012,.007,.02),vec3(.05,.028,.075),k*k)+vec3(.2,.09,.34)*smoothstep(.72,1.,abs(vV+.15))*(.35+.65*vU); gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}` }), 0);
    // the harbor light: a fan over the ground and a thinner one through the air, both cut off where walls stand
    const P = new Float32Array((RAYS + 1) * 4 * 3), U: number[] = [], ix: number[] = []; for (let s = 0; s < 2; s++) for (let i = 0; i <= RAYS; i++) { const b = (s * (RAYS + 1) + i) * 2; U.push(i / RAYS, 0, s, i / RAYS, 1, s); if (i < RAYS) ix.push(b, b + 1, b + 3, b, b + 3, b + 2); }
    const g = new THREE.BufferGeometry(); this.fp = new THREE.BufferAttribute(P, 3).setUsage(THREE.DynamicDrawUsage); g.setAttribute("position", this.fp); g.setAttribute("aU", new THREE.Float32BufferAttribute(U, 3)); g.setIndex(ix);
    this.fan = new THREE.Mesh(g, new THREE.ShaderMaterial({ ...PRE, uniforms: this.fu, vertexShader: `attribute vec3 aU; varying vec3 vU; varying vec3 vW; void main(){ vU=aU; vW=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`, fragmentShader: NOISE + `uniform float uT; uniform float uK; varying vec3 vU; varying vec3 vW;
      void main(){ float u=vU.x,v=vU.y,a; if(vU.z<.5){ float lead=smoothstep(1.,.965,u)*smoothstep(.74,.86,u),tail=pow(u,3.4)*.3*smoothstep(1.,.9,u); a=(lead*(1.15-.55*v)+tail)*smoothstep(1.,.93,v)*smoothstep(0.,.05,v); a*=.86+.2*n2(vW.xz*2.4+uT*.3); } else { a=exp(-pow((u-.5)*3.4,2.))*(1.-v)*(1.-v*.3)*.5*(.75+.5*n2(vW.xy*1.3+vec2(uT*.8,uT*.2))); }
        a*=uK; if(a<.004)discard; vec3 c=mix(vec3(1.,.78,.36),vec3(1.,.96,.82),clamp(a*1.1,0.,1.)); gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\ngl_FragColor=vec4(gl_FragColor.rgb*a,a*.1); }` })); this.fan.frustumCulled = false; this.fan.renderOrder = 7; this.fan.visible = false; scene.add(this.fan);
  }
  /** Makes ready what the Ringer of this ride will need, while the loading words are up. */
  ready(who: string) {
    this.clear(); if (who !== "juno" || this.tram) return; const m = new THREE.ShaderMaterial({ transparent: true, uniforms: this.tu, vertexShader: `attribute vec4 color; attribute vec4 mat; varying vec3 vN; varying vec3 vV; varying vec3 vC; varying float vG; varying float vX; varying float vY; uniform vec4 uA;
      void main(){ vec4 w=modelMatrix*vec4(position,1.); vX=dot(w.xz-uA.xy,uA.zw); vY=position.y; vN=normalize(mat3(modelMatrix)*normal.xyz); vV=normalize(cameraPosition-w.xyz); vC=color.rgb; vG=mat.z; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: NOISE + `uniform float uT; uniform float uL; varying vec3 vN; varying vec3 vV; varying vec3 vC; varying float vG; varying float vX; varying float vY;
      void main(){ float n=n2(vec2(vX*1.6-uT*6.,vY*2.2)),cut=min(vX,uL-vX)+(n-.5)*1.1; if(cut<0.)discard; float f=1.-max(0.,dot(normalize(vN),normalize(vV))),lum=dot(vC,vec3(.3,.59,.11)); vec3 c=mix(vec3(.004,.05,.07),vec3(.12,.47,.5),lum*lum*1.2+.12*n)*(.6+.4*max(0.,vN.y)); c+=vec3(.3,.95,.9)*pow(f,2.6)*1.1; c=mix(c,vec3(1.,.95,.72)*1.2,smoothstep(.2,.6,vG)); c+=vec3(.5,1.,.92)*smoothstep(.34,0.,cut)*1.1; gl_FragColor=vec4(c,clamp(.44+pow(f,2.)*.6+vG*.5+smoothstep(.34,0.,cut),0.,.97)*(.6+.4*smoothstep(0.,1.4,vY)));\n#include <colorspace_fragment>\n}` });
    this.tram = new THREE.Mesh(this.shape("tram_ghost"), m); this.tram.frustumCulled = false; this.tram.renderOrder = 8; this.tram.visible = false; this.scene.add(this.tram);
  }
  clear() { this.drain = 0; this.stop.t = this.go.t = -9; this.line = null; this.jaw.clear(); this.ph.clear(); this.open.clear(); this.shut = []; this.waves = []; this.sheets.end(); this.roots.end(); this.fan.visible = false; if (this.tram) this.tram.visible = false; }
  /** the exposure to draw with, colors drained or not */
  grade(exp: number, dt: number, s: Sim, least = 0) { const want = s.stopT > 0.12 ? 1 : 0; this.drain = clamp(this.drain + (want ? dt * 3.6 : -dt * 7)); return drained(exp, Math.max(least, ease(this.drain) * 0.93)); }
  private wave(x: number, y: number, r: number, T: number, col: number, t: number) { this.waves.push({ x, y, r, t, T, col }); if (this.waves.length > 10) this.waves.shift(); }

  event(e: Ev, s: Sim, o: Hands): void {
    const x = e.x ?? 0, z = e.y ?? 0, { fx, T } = o, n = (q: number) => Math.round(q * o.k), a = e.a ?? 0, r = e.r ?? 3;
    switch (e.t) {
      case "express": this.line = { x, y: z, a, r, t: T, T: e.n ?? 1.3 }; o.shake(0.5); fx.ring(x, z, 0.3, 3.4, 0x9ff4e8, 0.5, 0.6, 4); fx.burst(x, 1.4, z, n(14), 5, 0xb8fff4, { up: 3, s0: 0.12, life: 0.7, ang: a, cone: 2.2 }); break;
      case "aboardghost": if (o.fit(4)) { fx.ring(x, z, 0.3, 1.5, 0x9ff4e8, 0.28, 0.45); fx.burst(x, 1.1, z, 4, 7, 0xb8fff4, { up: 4, s0: 0.07, life: 0.5, ang: a, cone: 1.8 }); } break;
      case "nearmiss": fx.ring(x, z, 1.7, 0.4, 0x8ff0e4, 0.3, 0.9); fx.burst(x, 0.7, z, n(8), 4, 0xc8fff6, { s0: 0.07, life: 0.35 }); break;
      case "grave": { const c = o.loose(x, z); fx.rubble(x, z, n(5), 5, c, 0.17); for (let i = 0; i < n(9); i++) { const q = Math.random() * TAU; fx.p(x + Math.cos(q) * r * 0.7, 0.15, z + Math.sin(q) * r * 0.7, Math.cos(q) * 1.2, 1.6 + Math.random() * 1.6, Math.sin(q) * 1.2, 0.2, 0x8a745a, 0.3, 0.3, 1.1, 0.7 + Math.random() * 0.5, 0, 1.4); } o.shake(0.22); break; }
      case "swallow": { fx.ring(x, z, 1.4, 0.2, 0x8a5ad8, 0.3, 0.7); for (let i = 0; i < Math.min(4, o.fit(4)); i++) { const q = Math.random() * TAU; fx.p(x + Math.cos(q) * 0.9, 0.3 + Math.random(), z + Math.sin(q) * 0.9, -Math.cos(q) * 2.4, -0.4, -Math.sin(q) * 2.4, 0, i & 1 ? 0x2a1840 : 0x140c1c, 0.8, 0.34, 0.12, 0.42, 0, 1); } this.jaw.set(e.id ?? 0, T); break; }
      case "graveend": this.shut.push({ x, y: z, r, t: T }); if (this.shut.length > 14) this.shut.shift(); fx.stain(x, z, r * 1.1, 0x241a12, 0.8, 80); for (let i = 0; i < n(7); i++) { const q = (i / 7) * TAU; fx.p(x + Math.cos(q) * r, 0.2, z + Math.sin(q) * r, -Math.cos(q) * 0.8, 0.8, -Math.sin(q) * 0.8, 0, 0x9a8468, 0.34, 0.35, 1.2, 0.9, 0, 1.6); } o.shake(0.12); break;
      case "stopclock": this.stop = { x, y: z, t: T, T: e.n ?? 4 }; this.wave(x, z, 15, 0.7, 0xffe2a0, T); this.wave(x, z, 10, 0.9, 0xbfe8ff, T); o.shake(0.2); for (let i = 0; i < n(46); i++) { const q = Math.random() * TAU, R = 1.5 + Math.sqrt(Math.random()) * 9; fx.p(x + Math.cos(q) * R, 0.4 + Math.random() * 2.4, z + Math.sin(q) * R, 0, 0, 0, 0, i % 4 ? 0xe8f4ff : 0xffe2a0, 0.75, 0.05, 0.05, (e.n ?? 4) * 1.04, 1, 0); } break;
      case "heldhit": fx.ring(x, z, 0.8, 0.5, 0xffe2a0, 0.25, 0.7); break;
      case "startclock": this.go = { x, y: z, t: T }; this.wave(x, z, 16, 0.6, 0xffd070, T); o.shake(0.35 + Math.min(0.6, (e.n ?? 0) * 0.04)); if (e.n) this.flare(x, z, 0xffdc8a, 26, 0.4); break;
      case "beam": this.wave(x, z, 6, 0.5, 0xffe2a0, T); fx.p(x, 2, z, 0, 0, 0, 0, 0xfff4d0, o.flash ? 0.9 : 0.3, 0.6, 2.6, 0.3); o.shake(0.15); break;
      case "blind": fx.p(x, 1.4, z, 0, 0, 0, 0, 0xfff6d8, 0.95, 0.75, 0.2, 0.3); if (o.fit(3)) fx.burst(x, 1.4, z, 4, 3, 0xffe2a0, { up: 1.5, s0: 0.08, life: 0.5, ang: a, cone: 1.6 }); break;
      case "vanish": this.puff(o, x, z, n(8)); this.puff(o, a, r, n(8)); for (let i = 0; i < 7; i++) { const k = (i + 1) / 8; fx.p(x + (a - x) * k, 1.2 + Math.sin(k * 3.1) * 0.8, z + (r - z) * k, 0, 0.4, 0, 0, i & 1 ? 0xffe08a : 0xb48aff, 0.95, 0.2, 0.02, 0.35 + k * 0.4); } this.wave(a, r, 3.4, 0.5, 0xb48aff, T); break;
      case "double": this.puff(o, x, z, n(5)); break;
      case "cards": {
        this.wave(x, z, r * 1.2, 0.45, 0x9a62ff, T); fx.ring(x, z, 0.3, r, 0xffd060, 0.45, 0.6); fx.p(x, 1.1, z, 0, 0, 0, 0, 0xc8a0ff, o.flash ? 0.6 : 0.2, 0.5, 1.4, 0.16); o.shake(0.25); o.light(x, z, r * 1.2, 0x9a5cff, 0.26, 0.45);
        const N = n(38); for (let i = 0; i < N; i++) { const q = (i / N) * TAU + Math.random() * 0.2, v = r * (1.1 + Math.random() * 1.5); fx.bit(x + Math.cos(q) * 0.3, 0.7 + Math.random() * 0.9, z + Math.sin(q) * 0.3, Math.cos(q) * v, 2.5 + Math.random() * 4, Math.sin(q) * v, 0.2, 0.014, 0.3, [0xfff8ea, 0xfff8ea, 0xd83a62, 0x5a48c8, 0xffd060][i % 5], 3 + Math.random() * 2.5, 0.85); } break; }
      case "pup": fx.burst(x, 0.4, z, n(e.k === "toy" ? 5 : 12), 3, 0xffd070, { up: 2.4, s0: 0.07, life: 0.5 }); fx.ring(x, z, 0.1, 0.9, 0xffc862, 0.3, 0.8); break;
      case "bite": this.jaw.set(e.id ?? 0, T); if (o.fit(3)) fx.burst(x, 0.7, z, 4, 4, 0xfff0c0, { up: 1.5, s0: 0.06, life: 0.25, ang: a, cone: 1.6 }); break;
      case "bark": fx.ring(x, z, 0.3, r, 0xffd070, 0.5, 0.8); fx.ring(x, z, 0.3, r * 0.7, 0xffe8b0, 0.4, 0.6); break;
      case "fetch": fx.burst(x, 0.5, z, 6, 1.6, 0xa8f0c0, { up: 2, s0: 0.06, life: 0.5 }); break;
      case "pupend": for (let i = 0; i < n(5); i++) { const q = Math.random() * TAU; fx.bit(x, 0.35, z, Math.cos(q) * 2.4, 3 + Math.random() * 2, Math.sin(q) * 2.4, 0.09, 0.03, 0.09, [0xe3a645, 0xaeb8bc, 0xd8432e][i % 3], 3 + Math.random() * 2, 0.4); } fx.p(x, 0.4, z, 0, 0.8, 0, 0, 0xb8b0a4, 0.4, 0.25, 0.8, 0.6, 0); break;
    }
  }
  /** a puff of violet smoke with sparks in it */
  private puff(o: Hands, x: number, z: number, n: number) { for (let i = 0; i < n; i++) { const q = (i / n) * TAU, v = 1 + Math.random() * 1.4; o.fx.p(x + Math.cos(q) * 0.3, 0.3 + Math.random() * 1.4, z + Math.sin(q) * 0.3, Math.cos(q) * v, 0.5 + Math.random() * 0.7, Math.sin(q) * v, -0.2, [0x6a4aa8, 0x8a62d0, 0x4a3a86][i % 3], 0.34, 0.25, 0.8, 0.45 + Math.random() * 0.5, 0, 2.4); if (i % 2) o.fx.p(x, 0.6 + Math.random(), z, Math.cos(q) * 3, 1 + Math.random() * 2, Math.sin(q) * 3, 2, 0xffe08a, 0.9, 0.09, 0.02, 0.7, 1, 2); } }

  /** the ones who are people or dogs. Call it between the crowd's begin and end */
  people(s: Sim, al: number, o: Hands, c: Crowd, wear?: string, pad?: Pad) {
    const { T, dt, G } = o, L = (a: number, b: number) => a + (b - a) * al;
    for (const q of s.decoys) { const age = q.T - q.t, near = clamp(1 - q.t / 0.45), sh = 0.3 + 0.1 * Math.sin(T * 13 + q.id) + 0.1 * Math.sin(T * 31 + q.id * 2), k = ease(age / 0.18); c.add(s.cfg.ringer, q.x, 0, q.y, yaw(q.face) + Math.sin(T * 2 + q.id) * 0.12, near > 0 ? "throw" : "idle", near > 0 ? near * 0.3 : T + q.id, { wear, pad, fade: clamp(0.95 - k * 0.95 + sh * (1 - near * 0.6)), flash: near * (o.flash ? 0.5 : 0.15), scale: 0.6 + 0.4 * k + near * 0.05 }); }
    for (const p of s.pups) {
      const toy = p.k === "toy", x = L(p.px, p.x), z = L(p.py, p.y), bit = T - (this.jaw.get(p.id) ?? -9), age = toy ? p.T - p.t : 9, run = clamp((toy ? p.t : 9) / 0.9); let ph = this.ph.get(p.id) ?? (p.id * 0.37) % 1; ph += (dt * Math.max(0.35, p.sp)) / 3.1 * (p.sp > 0.7 ? 1 : 1.6) * (0.35 + 0.65 * run); this.ph.set(p.id, ph);
      const clip = bit < 0.3 ? "strike" : p.sp > 0.7 ? "run" : p.has ? "creep" : "idle"; c.add("button", x, 0, z, yaw(p.face), clip, clip === "strike" ? bit * 1.3 : ph, { far: toy && s.pups.length > 5, scale: (toy ? 0.92 : 1.12) * (0.3 + 0.7 * ease(age / 0.22)), fade: toy && p.t < 0.25 ? 1 - p.t / 0.25 : 0 });
      const fx = Math.cos(p.face) * 0.26, fz = Math.sin(p.face) * 0.26; G.add(x + fx, 0.52, z + fz, 0.2, 0x7af0b0, 0.55); G.add(x, 0.06, z, toy ? 0.55 : 0.7, 0xffb050, 0.24, true); if (toy && p.sp > 4 && o.on(9) && (p.id + Math.floor(T * 7)) % 3 === 0) o.fx.p(x - fx, 0.1, z - fz, 0, 0.5, 0, 0, 0xffc870, 0.7, 0.07, 0.02, 0.3);
    }
    if (this.ph.size > 60) this.ph.clear(); if (this.jaw.size > 80) this.jaw.clear();
  }

  /** what lies on the ground and shines over it. x, z: the player */
  draw(s: Sim, al: number, o: Hands, x: number, z: number, face: number) {
    const { T, G, fx } = o, S = this.sheets, C = (h: number): [number, number, number] => { const c = COL.setHex(h); return [c.r, c.g, c.b]; }, L = (a: number, b: number) => a + (b - a) * al; this.u.uT.value = T % 600;
    // the ghost tram and its rails
    const q = this.line; if (q && T - q.t < q.T + 0.5) { const e = s.express[0], out = clamp((T - q.t - q.T) / 0.5), at = e ? Math.hypot(L(e.px, e.x) - q.x, L(e.py, e.y) - q.y) : q.r + 6 * out, c = Math.cos(q.a), n = Math.sin(q.a); S.put([q.x + (c * q.r) / 2, 0.055, q.y + (n * q.r) / 2, q.r / 2], [RAIL, q.a, 1.35, at], [...C(0x8ff4e6), 0.95 * (1 - out) * ease((T - q.t) / 0.15)]);
      const len = q.r, m = this.tram; if (m) { m.visible = !!e || out < 0.8; m.position.set(q.x + c * (at - 5.6), 0, q.y + n * (at - 5.6)); m.rotation.y = -q.a; this.tu.uA.value.set(q.x, q.y, c, n); this.tu.uL.value = len; }
      if (e) { const ex = q.x + c * at, ez = q.y + n * at, near = o.near(ex, ez); if (at < len - 1) { this.flare(ex + c * 1.5, ez + n * 1.5, 0x9ffce8, 34, 0.16); for (const w of [-0.62, 0.62]) G.add(ex - n * w + c * 0.1, 1.05, ez + c * w + n * 0.1, 0.55, 0xf4fff0, 0.9); for (let i = 1; i < 6; i++) if (at + i * 1.3 < len) G.add(ex + c * i * 1.3, 0.07, ez + n * i * 1.3, 0.8 + i * 0.3, 0xa8fff0, 0.3 * (1 - i / 6.5), true); }
        for (let i = 0; i < 3; i++) if (at - i * 3.4 > 0.5) for (const w of [-2.1, 2.1]) G.add(ex - c * i * 3.4 - n * w, 0.08, ez - n * i * 3.4 + c * w, 1.7, 0x6fe8d8, 0.2, true);
        for (let i = o.many(5 * o.k); i > 0; i--) { const w = (Math.random() - 0.5) * 3, b = at - Math.random() * 9; if (b < 0 || b > len) continue; fx.p(q.x + c * b - n * w, 0.2 + Math.random() * 2.4, q.y + n * b + c * w, c * 5, 0.4, n * 5, 0, i & 1 ? 0xb8fff4 : 0x7fdcd0, 0.4, 0.05 + Math.random() * 0.07, 0.16, 0.5, 1, 1.5); } if (o.on(5)) o.shake(0.22 * near); } } else if (this.tram) this.tram.visible = false;
    // the holes, their roots
    for (const g of s.graves) { const age = g.T - g.t, k = ease(age / 0.32) * ease(g.t / 0.3), wob = 1 + 0.03 * Math.sin(T * 4 + g.id); S.put([g.x, 0.05, g.y, g.r * 2.1 * wob], [PIT, g.id * 1.7, g.r * 2.1 * wob, Math.max(0.02, k)], [...C(0x7a48e0), 1]);  const n = o.low ? 3 : 4; for (let i = 0; i < n; i++) { const h = (i / n) * TAU + g.id * 0.9, R = g.r * 0.72, L_ = 1.15 + 0.55 * Math.abs(Math.sin(g.id * 3.1 + i * 2.7)); this.roots.put([g.x + Math.cos(h) * R, g.y + Math.sin(h) * R, h + 0.6 * Math.sin(T * 0.9 + i * 2 + g.id), (i * 0.37 + g.id * 0.13) % 1], [L_, 0.075, k * (0.9 + 0.1 * Math.sin(T * 2.3 + i)), 0]); }
      if (o.on(5)) { const h = Math.random() * TAU, R = g.r * (0.3 + 0.7 * Math.random()); fx.p(g.x + Math.cos(h) * R, 0.1, g.y + Math.sin(h) * R, 0, 0.9 + Math.random(), 0, -0.1, 0x8a745a, 0.2, 0.2, 0.8, 1.3, 0, 0.6); } if (!this.open.has(g.id)) { this.open.set(g.id, T); if (this.open.size > 40) this.open.clear(); } }
    for (let i = this.shut.length - 1; i >= 0; i--) { const g = this.shut[i], k = (T - g.t) / 0.3; if (k >= 1) { this.shut.splice(i, 1); continue; } S.put([g.x, 0.05, g.y, g.r * 2.1], [PIT, 0, g.r * 2.1, Math.max(0.02, 0.4 * (1 - k))], [...C(0x7a48e0), 1 - k]); }
    // time stands still: the face, its hands, and a mark on everyone a blow waits for
    { const age = T - this.stop.t, W = this.stop.T, off = T - this.go.t; if (s.stopT > 0 || off < 0.35) { const k = clamp(1 - s.stopT / W), out = s.stopT > 0 ? 0 : off / 0.35, R = 9 * (0.55 + 0.45 * ease(age / 0.3)) * (1 + out * 0.5), step = (Math.floor(age * 8) + ease((age * 8) % 1 / 0.35)) / 8 / W; S.put([this.stop.x, 0.06, this.stop.y, R], [CLOCK, 0, /* the long hand goes round once, in ticks */ step * TAU, k], [...C(0xffd884), 0.95 * (1 - out) * ease(age / 0.2)]); }
      if (s.stopT > 0) { let n = 0; const beat = 0.5 + 0.5 * Math.cos(((T * 4) % 1) * TAU); for (const f of s.foes) { const h = f.held; if (!h || n++ > 60) continue; const w = clamp(h.dmg / Math.max(20, f.hp)); G.add(f.x, 1.25, f.y, 0.3 + 0.35 * w, w >= 1 ? 0xffb83a : 0xfff0c0, 0.55 + 0.4 * beat); G.add(f.x, 0.07, f.y, 0.55 + 0.35 * w, 0xffc862, 0.6, true); } } }
    // the light from the harbor
    { const b = s.beam[0]; this.fan.visible = !!b; if (b) { const a = b.pa + angle(b.a - b.pa) * al, k = ease((b.T - b.t) / 0.2) * ease(b.t / 0.2), P = this.fp.array as Float32Array, bx = x, bz = z, lx = bx + Math.sin(yaw(face)) * -0.03 + Math.cos(yaw(face)) * 0.222, lz = bz + Math.cos(yaw(face)) * -0.03 - Math.sin(yaw(face)) * 0.222; let R1 = b.r; this.fu.uK.value = k * 0.82;
        for (let i = 0; i <= RAYS; i++) { const u = i / RAYS, h = a - 0.95 + u * 1.06, c = Math.cos(h), n = Math.sin(h); let r = 0.5; while (r < b.r && s.solid[s.cell(bx + c * r, bz + n * r)] !== 1) r += 0.3; r = Math.min(b.r, r + 0.15); if (i === RAYS - 3) R1 = r; let w = i * 6; P[w++] = lx + c * 0.2; P[w++] = 0.09; P[w++] = lz + n * 0.2; P[w++] = bx + c * r; P[w++] = 0.09; P[w] = bz + n * r; }
        const c = Math.cos(a), n = Math.sin(a); for (let i = 0; i <= RAYS; i++) { const u = (i / RAYS - 0.5) * 2, r = R1; let w = (RAYS + 1 + i) * 6; P[w++] = lx; P[w++] = 1.82 + u * 0.06; P[w++] = lz; P[w++] = bx + c * r; P[w++] = 1.1 + u * 1.15; P[w] = bz + n * r; }
        this.fp.needsUpdate = true; for (let i = 1; i < 5; i++) if (i * 2.6 < R1) G.add(bx + c * i * 2.6, 0.08, bz + n * i * 2.6, 1.1 + i * 0.3, 0xffe0a0, 0.26 * k, true); this.flare(bx + c * Math.min(6, R1 * 0.6), bz + n * Math.min(6, R1 * 0.6), 0xffe6b0, 40 * k, 0.16); if (R1 < b.r - 0.4) G.add(bx + c * R1, 1.2, bz + n * R1, 1.7, 0xfff0c8, 0.7 * k); G.add(lx, 1.82, lz, 0.9, 0xfff2cc, 0.8 * k); } }
    // Hollis carries a lamp at all hours, Bram a small one
    if (s.over !== "down") { const Y = yaw(face), at = (px: number, pz: number): [number, number] => [x + Math.cos(Y) * px + Math.sin(Y) * pz, z - Math.sin(Y) * px + Math.cos(Y) * pz]; if (s.cfg.ringer === "hollis") { const [a, b] = at(0.222, -0.03); G.add(a, 1.82, b, 0.75, 0xffd07a, 0.7); G.add(a, 0.06, b, 2.9, 0xffc870, 0.3, true); } else if (s.cfg.ringer === "bram") { const [a, b] = at(-0.27, 0.335); G.add(a, 0.93, b, 0.42, 0xffb84a, 0.65 + 0.1 * Math.sin(T * 9)); G.add(a, 0.06, b, 1.5, 0xffb04a, 0.26, true); } }
    for (const d of s.decoys) { const k = ease((d.T - d.t) / 0.25), e = clamp(1 - d.t / 0.5); S.put([d.x, 0.055, d.y, 1.15 + e * 0.3], [STAR, T * 0.8, T * 0.5 + d.id, 0], [...C(0xb48aff), (0.75 + 0.25 * e) * k]); G.add(d.x, 1.1, d.y, 1.1, 0x9a6cff, (0.18 + 0.4 * e) * k); if (o.on(8)) fx.p(d.x + (Math.random() - 0.5) * 0.8, 0.3 + Math.random() * 1.6, d.y + (Math.random() - 0.5) * 0.8, 0, 0.6, 0, 0, Math.random() < 0.5 ? 0xffe08a : 0xc8a8ff, 0.9, 0.08, 0.02, 0.6); }
    for (let i = this.waves.length - 1; i >= 0; i--) { const w = this.waves[i], k = (T - w.t) / w.T; if (k >= 1 || k < 0) { this.waves.splice(i, 1); continue; } const r = w.r * (1 - (1 - k) ** 2.4); S.put([w.x, 0.065, w.y, r], [WAVE, 0, r, k], [...C(w.col), 1.1]); }
    S.end(); this.roots.end();
  }
  dispose() { this.sheets.dispose(); this.roots.dispose(); this.fan.removeFromParent(); this.fan.geometry.dispose(); (this.fan.material as THREE.Material).dispose(); if (this.tram) { this.tram.removeFromParent(); (this.tram.material as THREE.Material).dispose(); } }
}
const COL = new THREE.Color(), angle = (d: number) => d - TAU * Math.round(d / TAU);
