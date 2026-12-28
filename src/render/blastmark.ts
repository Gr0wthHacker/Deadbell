/** What a blast or a fire will cover, drawn on the ground. When the player would stand in it: red, a thick edge and slanted stripes, so it reads without the color too. */
import * as THREE from "three";

export interface Mark { x: number; y: number; r: number; kind: "blast" | "fire" | "pop" | "acid"; bad: boolean; /** how plain, 0 to 1 */ a: number; /** share of the time left before it goes off by itself, or -1 */ left?: number }
const COL = { blast: 0xffb03a, fire: 0xff7a2a, pop: 0xffe0a0, acid: 0xb8e84a };
class Disc {
  private mesh: THREE.Mesh; private u = { uR: { value: 1 }, uC: { value: new THREE.Color() }, uA: { value: 0 }, uB: { value: 0 }, uT: { value: 0 }, uL: { value: -1 }, uF: { value: 0 } };
  constructor(scene: THREE.Object3D) {
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: this.u,
      vertexShader: `varying vec2 vP; uniform float uR; void main(){ vP=position.xz*(uR+.2); gl_Position=projectionMatrix*viewMatrix*vec4(modelMatrix[3].x+vP.x,.05,modelMatrix[3].z+vP.y,1.); }`,
      fragmentShader: `varying vec2 vP; uniform float uR, uA, uB, uT, uL, uF; uniform vec3 uC; void main(){ float d=length(vP), e=uR-d; if(e<-.12)discard;
        float w=uB>.5?.17:.09, rim=smoothstep(-.02,.02,e)*smoothstep(w+.03,w-.02,e), dark=smoothstep(-.11,-.05,e)*smoothstep(w+.1,w+.03,e);
        float in_=smoothstep(0.,.05,e), fill=in_*(.13+.16*smoothstep(uR*.35,uR,d)); vec3 c=uC;
        if(uF>.5){ float n=sin(vP.x*5.+uT*2.6+sin(vP.y*4.-uT*3.)*1.3)*sin(vP.y*5.5-uT*3.4); fill+=in_*.13*smoothstep(.15,.8,n); }
        if(uB>.5){ float s=abs(fract((vP.x+vP.y)*.95)-.5); fill=in_*(.09+.27*smoothstep(.24,.3,s)); rim*=.85+.15*sin(uT*9.); }
        if(uL>=0.)fill+=in_*.3*smoothstep(uR*(1.-uL)+.05,uR*(1.-uL)-.02,d);
        float a=max(rim,fill), k=dark*(1.-rim)*.45; vec3 q=c*a; float al=clamp(a*(uB>.5?.95:.7)+k,0.,1.)*uA; if(al<.01)discard;
        gl_FragColor=vec4(c*step(.0001,a),1.);\n#include <colorspace_fragment>\ngl_FragColor=vec4(gl_FragColor.rgb*a*uA,al); }` }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.visible = false; scene.add(this.mesh);
  }
  set(m: Mark, t: number) { const u = this.u; u.uR.value = m.r; u.uC.value.setHex(m.bad ? 0xff2a18 : COL[m.kind]); u.uA.value = m.a; u.uB.value = m.bad ? 1 : 0; u.uT.value = t % 1000; u.uL.value = m.left ?? -1; u.uF.value = m.kind === "fire" ? 1 : 0; this.mesh.position.set(m.x, 0, m.y); this.mesh.visible = m.a > 0.01; }
  hide() { this.mesh.visible = false; }
}
/** A handful of them, dealt out again each frame. */
export class BlastMarks {
  private all: Disc[] = []; private n = 0;
  constructor(private scene: THREE.Object3D, private most = 8) {}
  begin() { this.n = 0; }
  add(m: Mark, t: number) { if (this.n >= this.most) return; (this.all[this.n] ??= new Disc(this.scene)).set(m, t); this.n++; }
  end() { for (let i = this.n; i < this.all.length; i++) this.all[i].hide(); }
}
