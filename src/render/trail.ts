/** What a trail leaves where the player steps: embers, moths, petals, chalk prints or leaves. One draw call, a few small pieces, drawn under every ring and warning. */
import * as THREE from "three";

interface Kind { k: number; /** pieces a step */ n: number; life: number; cols: number[]; /** meters between steps that leave something */ gap: number }
export const TRAILS: Record<string, Kind> = {
  trail_ember: { k: 0, n: 3, life: 1.0, cols: [0xff8a3a, 0xffb84a, 0xff6a24], gap: 0.62 },
  trail_moth: { k: 1, n: 1, life: 1.7, cols: [0xf4ecd4, 0xd8d0b8, 0xe8d8b0], gap: 0.95 },
  trail_petal: { k: 2, n: 2, life: 2.0, cols: [0xf0a0b4, 0xe08aa0, 0xf8c8d0], gap: 0.7 },
  trail_chalk: { k: 3, n: 1, life: 2.2, cols: [0xf0ecdc], gap: 0.66 },
  trail_leaf: { k: 4, n: 2, life: 1.9, cols: [0xb8782c, 0xa85a24, 0xc89a3c], gap: 0.72 },
};
const MAX = 48;
export class Trail {
  mesh: THREE.Mesh; id = ""; /** share of the usual number of pieces: 0 is off */ k = 1; private i = 0; private end = -1; /** the first frames are drawn empty, so its shader is ready before the first step */ private warm = 0; private left = 0; private foot = 1; private x = NaN; private z = NaN; private dirty = false; private c = new THREE.Color(); private a: Record<"aP" | "aD" | "aC" | "aT", THREE.InstancedBufferAttribute>; private u = { uT: { value: 0 }, uK: { value: 0 }, uL: { value: 1 }, uB: { value: 1 } };
  /** floor: the height of the ground. big: size of the pieces */
  constructor(parent: THREE.Object3D, private floor = 0, private big = 1) {
    const g = new THREE.InstancedBufferGeometry(), b = new THREE.PlaneGeometry(2, 2, 6, 2); g.index = b.index; g.setAttribute("position", b.getAttribute("position")); const at = (n: number) => { const q = new THREE.InstancedBufferAttribute(new Float32Array(MAX * n), n); q.setUsage(THREE.DynamicDrawUsage); return q; };
    this.a = { aP: at(4), aD: at(4), aC: at(3), aT: at(2) }; for (const k in this.a) g.setAttribute(k, this.a[k as "aP"]); for (let i = 0; i < MAX; i++) this.a.aT.setXY(i, -99, 1); g.instanceCount = MAX; 
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: this.u,
      // aP: place and a number of its own. aD: the way it goes, which foot, and how high it starts
      vertexShader: `uniform float uT,uK,uB; attribute vec4 aP; attribute vec4 aD; attribute vec3 aC; attribute vec2 aT; varying vec2 vU; varying vec3 vC; varying float vA; varying float vN;
        mat2 r2(float a){ float c=cos(a),s=sin(a); return mat2(c,s,-s,c); }
        void main(){ float t=uT-aT.x,k=t/aT.y; if(k<0.||k>1.){ gl_Position=vec4(2.,2.,2.,1.); return; } float s=aP.w,q=s*6.283; vU=position.xy; vC=aC; vN=s; vA=1.-smoothstep(.7,1.,k); vec3 p=aP.xyz,v=vec3(0.); vec2 d=aD.xy,n=vec2(-d.y,d.x);
          if(uK<.5){ // embers: a small light that climbs and goes out
            p.y+=.06+(.25+.5*s)*(1.-exp(-t*2.2)); p.xz+=n*sin(t*5.+q)*.05-d*t*.12; float z=.034*uB*(1.-.6*k)*(.7+.5*s); vA=(1.-k)*(1.-k)*(.8+.2*sin(t*31.+q)); vec4 m=modelViewMatrix*vec4(p,1.); m.xy+=position.xy*z*1.6; gl_Position=projectionMatrix*m; return; }
          if(uK<1.5){ // moths: up from the ground in a loose curl
            float f=sin(t*(24.+6.*s)+q)*.8+.2,x=position.x; v=vec3(x*cos(f),abs(x)*sin(f),position.y*.8)*.082*uB; v.xz=r2(q+t*2.2)*v.xz; p.y+=.12+.75*k+.05*sin(t*9.+q); p.xz+=vec2(cos(q+t*2.6),sin(q+t*2.6))*.22*sqrt(k)-d*.3*k; vA=smoothstep(0.,.12,k)*(1.-smoothstep(.62,1.,k)); }
          else if(uK<2.5){ // petals: rock down from hip height, then lie there
            float h=aD.w,T=.85+.25*s,e=min(1.,t/T); v=vec3(position.x,position.x*position.x*.2-position.y*position.y*.1,position.y*1.25)*.052*uB; float w=(1.-e)*(1.-.0); v.yz=r2(w*(4.+3.*s)+.1)*v.yz; v.xy=r2(sin(t*4.5+q)*.9*w)*v.xy; v.xz=r2(q)*v.xz; p.y+=max(.012,h*(1.-e*e)); p.xz+=n*sin(t*3.6+q)*.13*(1.-w)-d*.22*e; }
          else if(uK<3.5){ v=vec3(position.x*.085,0.,position.y*.15)*uB; v.xz=vec2(v.z*d.x+v.x*n.x*aD.z,v.z*d.y+v.x*n.y*aD.z); p.y+=.016; vA=smoothstep(0.,.05,k)*(1.-k)*(1.-k*.4); }
          else { // leaves: one turn in the air, then flat again
            float e=min(1.,t/.62),o=sin(e*3.1416); v=vec3(position.x*.6,position.y*position.y*.16,position.y)*.085*uB; v.yz=r2(e*6.283*(s>.5?1.:-1.))*v.yz; v.xz=r2(q+e*2.4)*v.xz; p.y+=.014+o*(.16+.16*s); p.xz+=(n*(s-.5)*.5-d*.28)*(1.-(1.-e)*(1.-e)); }
          gl_Position=projectionMatrix*modelViewMatrix*vec4(p+v,1.); }`,
      fragmentShader: `uniform float uK,uL; varying vec2 vU; varying vec3 vC; varying float vA; varying float vN; float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
        void main(){ vec2 u=vU; float a=0.; vec3 c=vC*uL; if(uK<.5){ float d=length(u); a=smoothstep(1.,.0,d); a=a*a*a*1.1+smoothstep(.36,.2,d); gl_FragColor=vec4(mix(vC,vec3(1.,.93,.72),smoothstep(.34,.1,d))*a*vA,a*vA*.15); 
          #include <colorspace_fragment>
          return; }
          float w=.06; if(uK<1.5){ vec2 q=vec2(abs(u.x),u.y); vec2 w1=mat2(.84,-.54,.54,.84)*(q-vec2(.5,.36)); float e=min(length(w1/vec2(.56,.36)),length((q-vec2(.34,-.36))/vec2(.33,.4)))-1.,b=length(q/vec2(.09,.6))-1.; a=smoothstep(w,-w,e); float m=smoothstep(.2,.1,length(q-vec2(.56,.36))); c=mix(c,c*.5,m*.7+smoothstep(-.2,0.,e)*.3); if(b<0.){ a=1.; c=vC*uL*.42; } }
          else if(uK<2.5){ float r=.5+.32*u.y; float e=length(vec2(u.x/(.55+.3*u.y),u.y/.92))-1.+.3*smoothstep(.26,0.,abs(u.x))*smoothstep(.6,1.,u.y); a=smoothstep(w,-w,e); c*=.82+.3*(u.y*.5+.5); c=mix(c,c*vec3(1.,.62,.7),smoothstep(0.,-1.,u.y)*.6+.0*r); }
          else if(uK<3.5){ float f=length((u-vec2(-.06,.3))/vec2(.66-.1*u.y,.66))-1.,g=length((u-vec2(.02,-.68))/vec2(.5,.29))-1.; a=smoothstep(.1,-.12,min(f,g)); a*=.5+.5*smoothstep(.2,.62,h(floor(u*vec2(9.,15.))+vN)); if(f<0.)a*=.55+.45*smoothstep(.1,.32,abs(fract(u.y*3.2)-.5)); a*=.62; }
          else { float r=.86*(1.-u.y*u.y)*(1.-.32*u.y); float e=abs(u.x)-r+.07*sin(u.y*17.); a=smoothstep(.07,-.05,e); c*=1.-.34*smoothstep(.1,.02,abs(u.x))-.16*smoothstep(.14,.04,abs(fract(u.y*2.6-abs(u.x)*.9)-.5)); c*=.9+.25*step(0.,u.x); }
          a*=vA; if(a<.01)discard; gl_FragColor=vec4(c*a,a);
          #include <colorspace_fragment>
        }` })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 1; parent.add(this.mesh);
  }
  set(id: string | undefined) { const v = id && TRAILS[id] ? id : ""; if (v === this.id) return; this.id = v; this.clear(); if (v) { this.u.uK.value = TRAILS[v].k; this.u.uB.value = TRAILS[v].k === 3 ? 1 + (this.big - 1) * 0.3 : this.big; this.warm = 3; } }
  /** draws it empty for a few frames, after the graphics card forgot it */
  ready() { if (this.id) this.warm = 3; }
  clear() { for (let i = 0; i < MAX; i++) this.a.aT.setXY(i, -99, 1); this.a.aT.needsUpdate = true; this.end = -1; this.x = NaN; }
  /** what one step leaves: dir is the way the player walks, side which foot */
  step(x: number, z: number, dir: number, t: number, side: number) {
    const q = TRAILS[this.id]; if (!q || this.k <= 0) return; const dx = Math.cos(dir), dz = Math.sin(dir), n = q.n > 1 ? Math.max(1, Math.round(q.n * this.k)) : 1; for (let j = 0; j < n; j++) { const i = this.i, s = Math.random(), r = q.k === 3 ? 0 : 0.1, h = 0.55 + Math.random() * 0.5, o = side * (q.k === 2 ? 0.24 : 0.11), L = q.life * (q.k === 3 ? 1 : 0.8 + s * 0.4); this.i = (i + 1) % MAX;
      this.a.aP.setXYZW(i, x - dz * o + (Math.random() - 0.5) * r * 2, this.floor, z + dx * o + (Math.random() - 0.5) * r * 2, s); this.a.aD.setXYZW(i, dx, dz, side, h); const c = this.c.setHex(q.cols[Math.floor(Math.random() * q.cols.length)]); this.a.aC.setXYZ(i, c.r, c.g, c.b); this.a.aT.setXY(i, t + (q.k === 3 ? 0 : j * 0.05), L); this.end = Math.max(this.end, t + L + 0.1); } this.dirty = true;
  }
  /** call each frame with where the player is. on: false while standing, dashing or out of sight */
  walk(x: number, z: number, t: number, on: boolean) {
    if (!this.id) return; const dx = x - this.x, dz = z - this.z, d = Math.hypot(dx, dz); if (!(d < 2)) { this.x = x; this.z = z; return; } if (d < 1e-4) return; this.left -= d; if (this.left <= 0) { this.left = TRAILS[this.id].gap; this.foot = -this.foot; if (on) this.step(x - (dx / d) * 0.12, z - (dz / d) * 0.12, Math.atan2(dz, dx), t, this.foot); } this.x = x; this.z = z;
  }
  /** lit: how bright the hour is, 0 to 1 */
  tick(t: number, lit = 1) { this.u.uT.value = t; this.u.uL.value = lit; this.mesh.visible = t < this.end || this.warm > 0; if (this.warm) this.warm--; if (this.dirty) { for (const k in this.a) this.a[k as "aP"].needsUpdate = true; this.dirty = false; } }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); (this.mesh.material as THREE.Material).dispose(); }
}
