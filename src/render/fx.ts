/** Sparks, smoke, rings, beams and stains. Each kind is one draw call; the GPU moves them, the CPU only writes births. */
import * as THREE from "three";
import type { Canvasish } from "./ground";

class Pool {
  mesh: THREE.Mesh; private i = 0; private attrs: Record<string, THREE.InstancedBufferAttribute> = {}; private lo = 1e9; private hi = -1; /** when the last one is over: nothing is drawn after that */ private end = 0; private shown = 0;
  constructor(public max: number, base: THREE.BufferGeometry, mat: THREE.Material, layout: Record<string, number>, order: number) {
    const g = new THREE.InstancedBufferGeometry(); g.index = base.index; for (const k in base.attributes) g.setAttribute(k, base.attributes[k]);
    for (const k in layout) { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * layout[k]), layout[k]); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); this.attrs[k] = a; }
    g.instanceCount = max; this.mesh = new THREE.Mesh(g, mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = order; const t = this.attrs.aT; for (let k = 0; k < max; k++) t.setXY(k, -99, 0.01);
  }
  /** claims the next slot and says which one; fill it with w() */
  next(): number { const i = this.i; this.i = (i + 1) % this.max; this.lo = Math.min(this.lo, i); this.hi = Math.max(this.hi, i); return i; }
  w(k: string, i: number, a: number, b: number, c = 0, d = 0) { const t = this.attrs[k], r = t.array as Float32Array, n = t.itemSize, o = i * n; r[o] = a; r[o + 1] = b; if (n > 2) { r[o + 2] = c; r[o + 3] = d; } }
  put(v: Record<string, number[]>) { const i = this.i; this.i = (i + 1) % this.max; for (const k in v) this.attrs[k].set(v[k], i * this.attrs[k].itemSize); this.lo = Math.min(this.lo, i); this.hi = Math.max(this.hi, i); }
  flush(now: number) { if (this.shown < 4) this.shown++; /* the first few frames are drawn empty, so its shader is ready before the first shot */ this.mesh.visible = this.shown < 4 || this.hi >= 0 || now < this.end; if (this.hi < 0) return; { const t = this.attrs.aT.array as Float32Array; for (let i = this.lo; i <= this.hi; i++) this.end = Math.max(this.end, t[i * 2] + t[i * 2 + 1]); } for (const k in this.attrs) { const a = this.attrs[k]; /* three clears the ranges once they are sent, so a frame that was never drawn loses nothing */ if (a.updateRanges.length > 40) { a.clearUpdateRanges(); a.addUpdateRange(0, this.max * a.itemSize); } a.addUpdateRange(this.lo * a.itemSize, (this.hi - this.lo + 1) * a.itemSize); a.needsUpdate = true; } this.lo = 1e9; this.hi = -1; }
  clear() { this.end = 0; this.shown = 0; const t = this.attrs.aT; for (let k = 0; k < this.max; k++) t.setXY(k, -99, 0.01); this.lo = 0; this.hi = this.max - 1; }
}
const quad = () => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
// both sides: what lies flat on the floor is turned over by its shader, and was never drawn while only the front counted
const PRE = { transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor } as const;
const NOISE = /* glsl */ `float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}`;

export class Fx {
  group = new THREE.Group(); private parts: Pool; private rings: Pool; private beams: Pool; private stains: Pool; private bits: Pool | null = null; /** how bright solid scraps are: they are not lit by lamps, so the hour of the day sets it */ lit = { value: 1 }; private c = new THREE.Color(); private time = { value: 0 }; private all: Pool[];
  constructor(scene: THREE.Object3D, k = 1) {
    const time = this.time;
    this.parts = new Pool(Math.floor(1800 * k), quad(), new THREE.ShaderMaterial({ ...PRE, uniforms: { uT: time }, vertexShader: `
      uniform float uT; attribute vec4 aP; attribute vec4 aV; attribute vec4 aC; attribute vec4 aS; attribute vec2 aT; varying vec2 vUv; varying vec4 vC; varying float vK; varying float vAdd; varying float vSeed;
      void main(){ float t=uT-aT.x, k=t/aT.y; vUv=position.xy; vSeed=aP.w; if(k<0.||k>1.){gl_Position=vec4(2.,2.,2.,1.);return;} vK=k; vC=aC; vAdd=aS.w; float dr=aS.z; float q=dr>0.?(1.-exp(-dr*t))/dr:t; vec3 p=aP.xyz+aV.xyz*q; p.y+=-.5*aV.w*t*t; if(p.y<.04)p.y=.04; float s=mix(aS.x,aS.y,sqrt(k)); float a=aP.w*6.28+aP.w*t*1.5; mat2 r=mat2(cos(a),-sin(a),sin(a),cos(a)); vec4 m=viewMatrix*vec4(p,1.); m.xy+=r*position.xy*s; m.z+=s*.85; gl_Position=projectionMatrix*m; }`,
      fragmentShader: NOISE + `varying vec2 vUv; varying vec4 vC; varying float vK; varying float vAdd; varying float vSeed; void main(){ if(vK<=0.&&vC.a==0.)discard; float d=length(vUv); if(d>1.)discard; 
        if(vAdd>1.5){ // flame: a ragged ball that burns away from its edges, pale inside and deep red outside
          float n=n2(vUv*1.7+vSeed*31.+vec2(0.,vK*2.))*.62+n2(vUv*4.1+vSeed*17.)*.38, heat=(1.-d)*1.35+n*1.15-.62-vK*1.02, k=smoothstep(0.,.22,heat)*vC.a; if(k<.01)discard;
          vec3 c=mix(vec3(.42,.035,.004),vC.rgb,smoothstep(.05,.42,heat)); c=mix(c,vec3(1.,.72,.3),smoothstep(.5,1.15,heat)); gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
          gl_FragColor=vec4(gl_FragColor.rgb*k,k*.72); return; }
        float a=smoothstep(1.,.15,d); if(vAdd<.5){a*=.55+.6*n2(vUv*2.2+vSeed*31.);a=clamp(a,0.,1.);} a*=vC.a*(1.-vK)*smoothstep(0.,.06,vK+.02); vec3 c=vC.rgb; if(vAdd>.5)c=mix(c*1.5,c*c,vK); bool lit=vAdd>.5; gl_FragColor=vec4(lit?c*a:c,1.); #include <colorspace_fragment>
      gl_FragColor=lit?vec4(gl_FragColor.rgb,0.):vec4(gl_FragColor.rgb*a,a); }`.replace("; #include", ";\n#include") }), { aP: 4, aV: 4, aC: 4, aS: 4, aT: 2 }, 12);
    this.rings = new Pool(120, quad(), new THREE.ShaderMaterial({ ...PRE, uniforms: { uT: time }, vertexShader: `
      uniform float uT; attribute vec4 aP; attribute vec4 aC; attribute vec4 aS; attribute vec2 aT; varying vec2 vUv; varying vec4 vC; varying float vK; varying float vR; varying float vStyle;
      void main(){ float t=uT-aT.x,k=t/aT.y; vUv=position.xy; if(k<0.||k>1.){gl_Position=vec4(2.,2.,2.,1.);return;} vK=k; vC=aC; vStyle=aS.z; float r=mix(aS.x,aS.y,aS.z>3.5?1.-pow(1.-k,3.):1.-(1.-k)*(1.-k)); if(aS.z>.5&&aS.z<1.5)r=aS.y; vR=r; float c=cos(aS.w),s=sin(aS.w); vec2 q=position.xy; if(aS.z>2.5&&aS.z<3.5){q=vec2(q.x*r,q.y*aS.x);r=1.;} q=mat2(c,s,-s,c)*q; gl_Position=projectionMatrix*viewMatrix*vec4(aP.x+q.x*r,aP.y,aP.z+q.y*r,1.); }`,
      fragmentShader: NOISE + `varying vec2 vUv; varying vec4 vC; varying float vK; varying float vR; varying float vStyle; void main(){ float d=length(vUv),a; if(vStyle>3.5){ /* a wall of air: hard front edge, ragged wake behind it */ if(d>1.)discard; vec2 q=vUv/max(d,.01); float w=clamp(1.3/max(vR,.5),.1,.42), n=n2(q*5.+vR*.35); a=smoothstep(1.-w*(.7+.6*n),1.,d)*smoothstep(1.,1.-.05/max(vR,.5)-.01,d); a=a*a*(.75+.5*n)*clamp(vR*.2,.12,1.)+.025*d; a*=(1.-vK)*(1.-vK); } else if(vStyle<.5){ if(d>1.)discard; float w=.16/max(vR,.2); a=smoothstep(1.-w*2.,1.-w,d)*smoothstep(1.,1.-w*.4,d)+.10*smoothstep(.4,1.,d); a*=(1.-vK)*(1.-vK*.3); } else if(vStyle<1.5){ if(d>1.)discard; float w=.09/vR; a=smoothstep(1.-w*2.,1.-w,d)*.95+.22+.42*step(d,vK); a*=smoothstep(0.,.08,vK); } else if(vStyle<2.5){ if(d>1.)discard; float seg=step(.5,fract(atan(vUv.y,vUv.x)*2.55+vK*3.)); float w=.13/vR; a=smoothstep(1.-w*2.,1.-w,d)*(.35+.65*seg)*(1.-vK*.4)*smoothstep(0.,.1,vK); } else { a=(.25+.5*step(.55,fract(vUv.x*4.-vK*4.+abs(vUv.y))))*smoothstep(0.,.1,vK)*step(-1.,vUv.x); } a*=vC.a; float warn=step(.5,vStyle)*step(vStyle,1.5)+step(2.5,vStyle)*step(vStyle,3.5); /* warnings cover the floor, sound only lights it */ gl_FragColor=vec4(vC.rgb*a,1.);\n#include <colorspace_fragment>\ngl_FragColor.a=a*mix(.6,.8,min(warn,1.));}` }), { aP: 4, aC: 4, aS: 4, aT: 2 }, 6);
    this.beams = new Pool(160, quad(), new THREE.ShaderMaterial({ ...PRE, side: THREE.DoubleSide, uniforms: { uT: time }, vertexShader: `
      uniform float uT; attribute vec4 aP; attribute vec4 aQ; attribute vec4 aC; attribute vec2 aT; varying vec2 vUv; varying vec4 vC; varying float vK; varying float vS; varying float vL;
      void main(){ float t=uT-aT.x,k=t/aT.y; vUv=position.xy; if(k<0.||k>1.){gl_Position=vec4(2.,2.,2.,1.);return;} vK=k; vC=aC; vS=aQ.w; vec3 a=aP.xyz,b=aQ.xyz; vL=length(b-a); float u=position.x*.5+.5; vec4 A=viewMatrix*vec4(a,1.),B=viewMatrix*vec4(b,1.); vec4 m=mix(A,B,u); vec2 d=normalize(B.xy-A.xy+1e-5); m.xy+=vec2(-d.y,d.x)*position.y*aP.w; gl_Position=projectionMatrix*m; }`,
      fragmentShader: NOISE + `uniform float uT; varying vec2 vUv; varying vec4 vC; varying float vK; varying float vS; varying float vL; void main(){ float y=vUv.y,a; if(vS<.5){ a=smoothstep(1.,0.,abs(y))*smoothstep(-1.,.9,vUv.x); a*=1.-vK; } else { float w=(n2(vec2(vUv.x*vL*2.2+vC.r*9.,floor(vK*7.)*5.3))-.5)*1.3; a=smoothstep(.34,0.,abs(y-w*(1.-vUv.x*vUv.x)))+.25*smoothstep(1.,0.,abs(y)); a*=1.-vK*vK; } a*=vC.a; gl_FragColor=vec4(vC.rgb*a,0.);\n#include <colorspace_fragment>\n}` }), { aP: 4, aQ: 4, aC: 4, aT: 2 }, 11);
    this.stains = new Pool(260, quad(), new THREE.ShaderMaterial({ ...PRE, uniforms: { uT: time }, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: `
      uniform float uT; attribute vec4 aP; attribute vec4 aC; attribute vec2 aT; varying vec2 vUv; varying vec4 vC; varying float vK; varying float vSeed;
      void main(){ float t=uT-aT.x,k=t/aT.y; vUv=position.xy; if(k<0.||k>1.){gl_Position=vec4(2.,2.,2.,1.);return;} vK=k; vC=aC; vSeed=fract(aP.x*7.3+aP.z*3.1); float r=aP.w*min(1.,.4+t*4.); gl_Position=projectionMatrix*viewMatrix*vec4(aP.x+position.x*r,aP.y,aP.z+position.y*r,1.); }`,
      fragmentShader: NOISE + `varying vec2 vUv; varying vec4 vC; varying float vK; varying float vSeed; void main(){ float d=length(vUv),n=n2(vUv*3.+vSeed*40.)*.6+n2(vUv*8.+vSeed*17.)*.4; float a,A=vC.a; vec3 c=vC.rgb; if(A>1.){ /* a scorch: burnt through in the middle, soot thrown outward in tongues */ A-=1.; vec2 q=vUv/max(d,.01); float e=.46+.6*n2(q*4.5+vSeed*30.)*(.6+.6*n2(q*13.+vSeed*9.)); a=smoothstep(e,e*.35,d)*(.72+.4*n)*A; } else a=smoothstep(.62,.38,d*.75+n*.45-.06)*A; a*=1.-smoothstep(.8,1.,vK); gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\ngl_FragColor=vec4(gl_FragColor.rgb*a,a);}` }), { aP: 4, aC: 4, aT: 2 }, 2);
    this.all = [this.parts, this.rings, this.beams, this.stains]; this.group.add(this.stains.mesh, this.rings.mesh, this.beams.mesh, this.parts.mesh); scene.add(this.group);
  }
  /** makes room for solid scraps: only the main effects throw any */
  withBits(k: number) {
    // solid scraps: cobbles, splinters, empty shells. They fly, hop once and lie where they fell, all worked out on the GPU from the moment of birth
    const box = new THREE.BoxGeometry(1, 1, 1); box.deleteAttribute("uv");
    this.bits = new Pool(Math.floor(300 * k) + 4, box, new THREE.ShaderMaterial({ uniforms: { uT: this.time, uL: this.lit }, vertexShader: `
      uniform float uT; uniform float uL; attribute vec4 aP; attribute vec4 aV; attribute vec4 aC; attribute vec4 aS; attribute vec2 aT; varying vec3 vC;
      void main(){ float t=uT-aT.x; if(t<0.||t>aT.y){gl_Position=vec4(2.,2.,2.,1.);return;} float g=17., y0=aP.y, m=min(aS.x,min(aS.y,aS.z))*.5, v=aV.y, t1=(v+sqrt(v*v+2.*g*max(.01,y0-m)))/g, v2=(g*t1-v)*.34, t2=2.*v2/g, u=min(t,t1), w=clamp(t-t1,0.,t2);
        vec3 p=vec3(aP.x+aV.x*(u+w*.45),t<t1?y0+v*t-.5*g*t*t:m+v2*w-.5*g*w*w,aP.z+aV.z*(u+w*.45)); float rest=smoothstep(t1,t1+t2+.05,t), a=aV.w*(u+w*.6), b=a*.7*(1.-rest), h=aP.w*6.283+a*.4; vec3 q=position*aS.xyz*(1.-smoothstep(aT.y-.8,aT.y,t)), n=normal;
        float c=cos(b),s=sin(b); q.yz=mat2(c,s,-s,c)*q.yz; n.yz=mat2(c,s,-s,c)*n.yz; c=cos(b*1.3); s=sin(b*1.3); q.xy=mat2(c,s,-s,c)*q.xy; n.xy=mat2(c,s,-s,c)*n.xy; c=cos(h); s=sin(h); q.xz=mat2(c,s,-s,c)*q.xz; n.xz=mat2(c,s,-s,c)*n.xz;
        vC=aC.rgb*mix(uL,1.,aC.a)*(.5+.5*max(0.,n.y)+.22*max(0.,dot(n,vec3(.5,.3,.8)))); gl_Position=projectionMatrix*viewMatrix*vec4(p+q,1.); }`,
      fragmentShader: `varying vec3 vC; void main(){ gl_FragColor=vec4(vC,1.);\n#include <colorspace_fragment>\n}` }), { aP: 4, aV: 4, aC: 4, aS: 4, aT: 2 }, 0);
    this.all.push(this.bits); this.group.add(this.bits.mesh); return this;
  }
  /** the clock new effects start from. Call it before adding any */
  at(t: number) { this.time.value = t; }
  tick(t: number) { this.time.value = t; for (const p of this.all) p.flush(t); }
  clear() { for (const p of this.all) p.clear(); }
  private rgb(h: number) { const c = this.c.setHex(h); return [c.r, c.g, c.b]; }
  /** one particle. add 1 = light, 0 = smoke or matter, 2 = flame */
  p(x: number, y: number, z: number, vx: number, vy: number, vz: number, g: number, col: number, a: number, s0: number, s1: number, life: number, add = 1, drag = 2, delay = 0) { const c = this.c.setHex(col), q = this.parts, i = q.next(); q.w("aP", i, x, y, z, Math.random()); q.w("aV", i, vx, vy, vz, g); q.w("aC", i, c.r, c.g, c.b, a); q.w("aS", i, s0, s1, drag, add); q.w("aT", i, this.time.value + delay, life); }
  burst(x: number, y: number, z: number, n: number, sp: number, col: number, o: { up?: number; g?: number; s0?: number; s1?: number; life?: number; add?: number; a?: number; drag?: number; ang?: number; cone?: number } = {}) {
    for (let i = 0; i < n; i++) { const a = o.ang !== undefined ? o.ang + (Math.random() - 0.5) * (o.cone ?? 1) : Math.random() * 6.283, v = sp * (0.35 + Math.random() * 0.8), u = (o.up ?? 1) * (0.4 + Math.random()); this.p(x, y, z, Math.cos(a) * v, u, Math.sin(a) * v, o.g ?? 5, col, o.a ?? 1, (o.s0 ?? 0.1) * (0.6 + Math.random() * 0.8), (o.s1 ?? 0.02) * (0.6 + Math.random() * 0.8), (o.life ?? 0.5) * (0.6 + Math.random() * 0.8), o.add ?? 1, o.drag ?? 2); }
  }
  /** style 0 spreading ring, 1 warning disc that fills, 2 dashed ring, 3 arrow strip, 4 a wall of air with a hard front */
  ring(x: number, z: number, r0: number, r1: number, col: number, life: number, a = 1, style = 0, rot = 0) { const c = this.rgb(col); this.rings.put({ aP: [x, 0.05 + Math.random() * 0.01, z, 0], aC: [c[0], c[1], c[2], a], aS: [r0, r1, style, rot], aT: [this.time.value, life] }); }
  beam(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, w: number, col: number, life: number, a = 1, jag = 0) { const c = this.rgb(col); this.beams.put({ aP: [x0, y0, z0, w], aQ: [x1, y1, z1, jag], aC: [c[0], c[1], c[2], a], aT: [this.time.value, life] }); }
  stain(x: number, z: number, r: number, col: number, a = 0.7, life = 60) { const c = this.rgb(col); this.stains.put({ aP: [x, 0.02 + Math.random() * 0.012, z, r], aC: [c[0], c[1], c[2], a], aT: [this.time.value, life] }); }
  /** burnt ground that stays, with soot thrown outward */
  scorch(x: number, z: number, r: number, a = 0.8, life = 240) { this.stain(x, z, r, 0x14100d, 1 + a, life); }
  /** one solid scrap. glow 1 = hot, shown at full brightness at any hour */
  bit(x: number, y: number, z: number, vx: number, vy: number, vz: number, sx: number, sy: number, sz: number, col: number, life: number, glow = 0) { const c = this.c.setHex(col), q = this.bits; if (!q) return; const i = q.next(); q.w("aP", i, x, y, z, Math.random()); q.w("aV", i, vx, vy, vz, 6 + Math.random() * 14); q.w("aC", i, c.r, c.g, c.b, glow); q.w("aS", i, sx, sy, sz); q.w("aT", i, this.time.value, life); }
  /** a spray of broken stone, wood or brick */
  rubble(x: number, z: number, n: number, sp: number, col: number, size = 0.16, ang?: number, cone = 1.2) { for (let i = 0; i < n; i++) { const a = ang === undefined ? Math.random() * 6.283 : ang + (Math.random() - 0.5) * cone, v = sp * (0.3 + Math.random() * 0.8), k = size * (0.5 + Math.random()); this.bit(x + Math.cos(a) * 0.4, 0.2 + Math.random() * 0.5, z + Math.sin(a) * 0.4, Math.cos(a) * v, 3 + Math.random() * sp * 0.75, Math.sin(a) * v, k, k * (0.5 + Math.random() * 0.4), k * (0.7 + Math.random() * 0.6), col, 7 + Math.random() * 6); } }
  dispose() { this.group.removeFromParent(); this.group.traverse((o) => { const m = o as THREE.Mesh; m.geometry?.dispose(); (m.material as THREE.Material)?.dispose?.(); }); }
}
/** Soft light sprites and pools on the floor, rewritten each frame. */
export class Glows {
  mesh: THREE.Mesh; /** where the player stands: light is held back there, so people and words stay readable */ near = { value: new THREE.Vector2(-999, -999) }; private n = 0; private p: THREE.InstancedBufferAttribute; private c: THREE.InstancedBufferAttribute; private g: THREE.InstancedBufferGeometry; private col = new THREE.Color();
  constructor(scene: THREE.Object3D, private max = 160) {
    const b = quad(); this.g = new THREE.InstancedBufferGeometry(); this.g.index = b.index; this.g.setAttribute("position", b.attributes.position); this.p = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); this.c = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); this.p.setUsage(THREE.DynamicDrawUsage); this.c.setUsage(THREE.DynamicDrawUsage); this.g.setAttribute("aP", this.p); this.g.setAttribute("aC", this.c);
    this.mesh = new THREE.Mesh(this.g, new THREE.ShaderMaterial({ ...PRE, uniforms: { uMe: this.near }, vertexShader: `attribute vec4 aP; attribute vec4 aC; varying vec2 vUv; varying vec4 vC; varying vec2 vW; void main(){ vUv=position.xy; vC=aC; vW=aP.xz+position.xy*aP.w; if(aC.a<0.){ gl_Position=projectionMatrix*viewMatrix*vec4(aP.x+position.x*aP.w,aP.y,aP.z+position.y*aP.w,1.); } else { vec4 m=viewMatrix*vec4(aP.xyz,1.); m.xy+=position.xy*aP.w; m.z+=.4; gl_Position=projectionMatrix*m; } }`, fragmentShader: `varying vec2 vUv; varying vec4 vC; varying vec2 vW; uniform vec2 uMe; void main(){ float d=length(vUv); if(d>1.)discard; float a=(1.-d)*(1.-d); if(vC.r<0.){ gl_FragColor=vec4(0.,0.,0.,(1.-d*d)*-vC.a); return; } if(vC.a>=0.)a=a*a*1.2+a*.25; a*=vC.a<0.?mix(.34,1.,smoothstep(.8,3.,length(vW-uMe))):1.; gl_FragColor=vec4(vC.rgb*a*abs(vC.a),0.);\n#include <colorspace_fragment>\n gl_FragColor.a=.85*max(gl_FragColor.r,max(gl_FragColor.g,gl_FragColor.b)); /* light on light adds less and less, so many lamps never burn out to white */ }` })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 10; scene.add(this.mesh);
  }
  begin() { this.n = 0; }
  /** a soft dark patch under someone's feet, where real shadows are not drawn */
  shade(x: number, z: number, r: number, a: number) { if (this.n >= this.max) return; this.p.setXYZW(this.n, x, 0.035, z, r); this.c.setXYZW(this.n, -1, 0, 0, -a); this.n++; }
  /** floor: lies flat as a pool of light */
  add(x: number, y: number, z: number, r: number, col: number, a: number, floor = false) { if (this.n >= this.max) return; const c = this.col.setHex(col); this.p.setXYZW(this.n, x, y, z, r); this.c.setXYZW(this.n, c.r, c.g, c.b, floor ? -a : a); this.n++; }
  end() { this.g.instanceCount = this.n; this.mesh.visible = this.n > 0; if (!this.n) return; for (const a of [this.p, this.c]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n * 4); a.needsUpdate = true; } }
}
/** One steady circle on the floor with a line of even width, whatever its size. */
export class Circle {
  private mesh: THREE.Mesh; private u = { uR: { value: 1 }, uC: { value: new THREE.Color() }, uA: { value: 0 }, uT: { value: 0 }, uD: { value: 0 } };
  constructor(scene: THREE.Object3D) {
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ ...PRE, depthTest: false, uniforms: this.u, vertexShader: `varying vec2 vP; uniform float uR; void main(){ vP=position.xz*(uR+.3); gl_Position=projectionMatrix*viewMatrix*vec4(modelMatrix[3].x+vP.x,.06,modelMatrix[3].z+vP.y,1.); }`,
      fragmentShader: `varying vec2 vP; uniform float uR; uniform vec3 uC; uniform float uA; uniform float uT; uniform float uD; void main(){ float d=length(vP), w=.075, a=smoothstep(w,w*.35,abs(d-uR)); if(uD>.5){ float n=floor(uR*3.)*2.; a*=smoothstep(.42,.5,abs(fract(atan(vP.y,vP.x)/6.2832*n+uT*.4)-.5)+.12); } a+=(uD>.5?.07:.035)*smoothstep(uR+.02,uR-.02,d)*smoothstep(uR*.2,uR,d); a*=uA; if(a<.004)discard; gl_FragColor=vec4(uC*a,a*.5);\n#include <colorspace_fragment>\n}` }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.visible = false; scene.add(this.mesh);
  }
  set(x: number, z: number, r: number, col: number, a: number, t: number, dash: boolean) { this.mesh.visible = a > 0.01; this.mesh.position.set(x, 0, z); this.u.uR.value = r; this.u.uC.value.setHex(col); this.u.uA.value = a; this.u.uT.value = t; this.u.uD.value = dash ? 1 : 0; }
  hide() { this.mesh.visible = false; }
}
type Paper = { make: (w: number, h: number) => Canvasish; tex: (c: Canvasish) => THREE.Texture };
/** Small signs over heads, from one painted strip: 0 asleep, 1 ear, 2 after you, 3 drawn to a bell. */
export class Marks {
  private n = 0; private g: THREE.InstancedBufferGeometry; private p: THREE.InstancedBufferAttribute; private k: THREE.InstancedBufferAttribute; private mesh: THREE.Mesh; private max = 70;
  constructor(scene: THREE.Object3D, paper: Paper) {
    const S = 96, cv = paper.make(S * 4, S), c = cv.getContext("2d")!; c.lineCap = c.lineJoin = "round"; const cell = (i: number, f: () => void) => { c.save(); c.translate(i * S, 0); f(); c.restore(); }, line = (w: number, col: string, f: () => void) => { c.lineWidth = w; c.strokeStyle = col; c.beginPath(); f(); c.stroke(); };
    cell(0, () => { const z = () => { c.moveTo(28, 26); c.lineTo(68, 26); c.lineTo(28, 70); c.lineTo(68, 70); }; line(24, "#0b1517", z); line(12, "#bfe4ec", z); });
    cell(1, () => { c.beginPath(); c.arc(48, 48, 42, 0, 7); c.fillStyle = "#2a1702"; c.fill(); c.beginPath(); c.arc(48, 48, 36, 0, 7); c.fillStyle = "#f3b03c"; c.fill(); const e = () => { c.moveTo(34, 44); c.bezierCurveTo(32, 22, 64, 20, 63, 42); c.bezierCurveTo(62, 54, 52, 54, 51, 64); c.bezierCurveTo(50, 74, 38, 74, 37, 64); }; line(8, "#2a1702", e); line(6, "#2a1702", () => { c.moveTo(43, 43); c.bezierCurveTo(43, 34, 54, 34, 53, 43); c.lineTo(48, 50); }); });
    cell(2, () => { const t = () => { c.moveTo(48, 10); c.lineTo(86, 80); c.lineTo(10, 80); c.closePath(); }; c.beginPath(); t(); c.fillStyle = "#e8391c"; line(14, "#2a0601", t); c.fill(); line(4, "#ff9a78", t); line(10, "#fff3dc", () => { c.moveTo(48, 36); c.lineTo(48, 54); }); c.beginPath(); c.arc(48, 69, 5.500, 0, 7); c.fillStyle = "#fff3dc"; c.fill(); });
    cell(3, () => { const b = () => { c.moveTo(18, 70); c.bezierCurveTo(32, 60, 24, 22, 48, 20); c.bezierCurveTo(72, 22, 64, 60, 78, 70); c.closePath(); }; line(12, "#2a1702", b); c.beginPath(); b(); c.fillStyle = "#f3b03c"; c.fill(); c.beginPath(); c.arc(48, 78, 8, 0, 7); c.fillStyle = "#c27a1c"; c.fill(); });
    const map = paper.tex(cv), b = quad(); map.colorSpace = THREE.NoColorSpace; /* painted in screen colors, so they go out untouched */ this.g = new THREE.InstancedBufferGeometry(); this.g.index = b.index; this.g.setAttribute("position", b.attributes.position); this.p = new THREE.InstancedBufferAttribute(new Float32Array(this.max * 4), 4); this.k = new THREE.InstancedBufferAttribute(new Float32Array(this.max * 2), 2); for (const a of [this.p, this.k]) a.setUsage(THREE.DynamicDrawUsage); this.g.setAttribute("aP", this.p); this.g.setAttribute("aK", this.k);
    this.mesh = new THREE.Mesh(this.g, new THREE.ShaderMaterial({ ...PRE, depthTest: false, uniforms: { map: { value: map } }, vertexShader: `attribute vec4 aP; attribute vec2 aK; varying vec2 vUv; varying float vA; void main(){ vUv=vec2((position.x*.5+.5+aK.x)*.25,position.y*.5+.5); vA=aK.y; vec4 m=viewMatrix*vec4(aP.xyz,1.); m.xy+=position.xy*aP.w; gl_Position=projectionMatrix*m; }`, fragmentShader: `uniform sampler2D map; varying vec2 vUv; varying float vA; void main(){ vec4 t=texture2D(map,vUv); float a=t.a*vA; if(a<.02)discard; gl_FragColor=vec4(t.rgb*a,a); }` })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 14; scene.add(this.mesh);
  }
  begin() { this.n = 0; }
  add(cell: number, x: number, y: number, z: number, r: number, a: number) { if (this.n >= this.max) return; this.p.setXYZW(this.n, x, y, z, r); this.k.setXY(this.n, cell, a); this.n++; }
  end() { this.g.instanceCount = this.n; this.mesh.visible = this.n > 0; if (!this.n) return; for (const a of [this.p, this.k]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n * a.itemSize); a.needsUpdate = true; } }
}
