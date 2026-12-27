/** The ring at the player's feet: rounds left as a thin arc that sweeps white while the gun loads, and red wedges toward whoever is about to strike. */
import * as THREE from "three";

export const WEDGES = 6; const R = 1.6;
export class Gauge {
  private mesh: THREE.Mesh; /** angle and strength of each wedge. Above 1: that one just hit */ readonly w = Array.from({ length: WEDGES }, () => new THREE.Vector2()); private u = { uAmmo: { value: 1 }, uLoad: { value: -1 }, uA: { value: 0 }, uW: { value: this.w } };
  constructor(scene: THREE.Object3D) {
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: this.u,
      vertexShader: `varying vec2 vP; void main(){ vP=position.xz*${R.toFixed(2)}; gl_Position=projectionMatrix*viewMatrix*vec4(modelMatrix[3].x+vP.x,.055,modelMatrix[3].z+vP.y,1.); }`,
      fragmentShader: `varying vec2 vP; uniform float uAmmo; uniform float uLoad; uniform float uA; uniform vec2 uW[${WEDGES}];
        void over(inout vec4 c, vec3 rgb, float a){ c=vec4(mix(c.rgb,rgb,a),a+c.a*(1.-a)); }
        void main(){ float d=length(vP), g=atan(vP.y,vP.x), t=fract((g+1.5708)/6.28319); vec4 c=vec4(0.); bool ld=uLoad>=0.;
          if(uA>.01){ float e=abs(d-.72); over(c,vec3(.02,.03,.03),smoothstep(.075,.045,e)*.5*uA); float on=ld?step(t,uLoad):step(t,uAmmo); over(c,ld?vec3(1.):(uAmmo<.26?vec3(1.,.42,.08):vec3(1.,.8,.46)),smoothstep(.044,.022,e)*(on*.95)*uA); }
          for(int i=0;i<${WEDGES};i++){ float s=uW[i].y; if(s<=0.)continue; float q=g-uW[i].x; q=abs(q-6.28319*floor(q/6.28319+.5))*d; float k=min(s,1.), r0=.87, r1=1.16+.3*k, h=(r1-d)/(r1-r0), w=.36*h; float a=smoothstep(w+.05,w+.02,q)*step(r0-.03,d)*step(d,r1+.02), b=smoothstep(w,w-.03,q)*step(r0,d)*step(d,r1-.03); over(c,vec3(.12,0.,0.),a*.8*(.4+.6*k)); over(c,mix(vec3(1.,.06,.015),vec3(1.,.75,.6),step(1.01,s)*.12),b*(.45+.55*k)); }
          if(c.a<.01)discard; float a=c.a; gl_FragColor=vec4(c.rgb/max(a,.01)*1.,1.);\n#include <colorspace_fragment>\ngl_FragColor=vec4(gl_FragColor.rgb*a,a); }` }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.visible = false; scene.add(this.mesh);
  }
  /** a: how plain the arc of rounds is. load: share of the reload that is done, or -1 */
  set(x: number, z: number, ammo: number, load: number, a: number) { this.u.uAmmo.value = ammo; this.u.uLoad.value = load; this.u.uA.value = a; this.mesh.position.set(x, 0, z); this.mesh.visible = a > 0.01 || this.w[0].y > 0; }
  hide() { this.mesh.visible = false; }
}
