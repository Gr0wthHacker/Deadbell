/** What makes the platform at home a real place: worn flagstones with puddles that mirror the lamps, soft dark where things touch the ground,
    a night for metal and glass to reflect, a lit tram to look into, light in the air under the lamps, mist and leaves. */
import * as THREE from "three";
import { FIRE, hash, PY, type Lamp } from "./stage_sets";

/** the floor in meters: left, right, by the tracks, behind the camera */
export const FLOOR = { x0: -28, x1: 13, z0: -2.34, z1: 14 };
const FW = FLOOR.x1 - FLOOR.x0, FD = FLOOR.z1 - FLOOR.z0;
/** the width of the piece of paving that repeats, in meters: 8 stones by 12 rows */
const TILE = 4.8;
/** how many people can darken the floor under them */
const FEET = 7;

const NOISE = /* glsl */ `
float hs(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.y*7.13+p.x*3.7); }
float vn(vec2 p,vec2 per){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); vec2 a=mod(i,per),b=mod(i+1.,per); return mix(mix(hs(a),hs(vec2(b.x,a.y)),f.x),mix(hs(vec2(a.x,b.y)),hs(b),f.x),f.y); }
float fb(vec2 p,vec2 per){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*vn(p,per); p=p*2.; per*=2.; a*=.5; } return s/.9375; }`;
/** flagstones laid row by row. x: how high, y: 0 in a joint and 1 on a stone, zw: which stone */
const STONES = /* glsl */ `
vec4 stone(vec2 uv,out vec2 q,out float edge){ vec2 p=uv*vec2(8.,12.); float row=floor(p.y),r=mod(row,12.); float x=p.x+mod(row,2.)*.5+(hs(vec2(r,3.))-.5)*.34; float c=floor(x); vec2 id=vec2(mod(c,8.),r),f=vec2(x-c,p.y-row),s=vec2(.6,.4);
  if(hs(id+17.)>.74){ float k=.34+.3*hs(id+5.); if(f.x<k){ f.x/=k; s.x*=k; } else { f.x=(f.x-k)/(1.-k); s.x*=1.-k; id.x+=.5; } }
  vec2 m=(f-.5)*s; float rag=(fb(uv*vec2(60.),vec2(60.))-.5)*.012+smoothstep(.58,.8,fb(uv*vec2(24.),vec2(24.)))*.009; vec2 b=abs(m)-s*.5+.0045+.004*hs(id+2.)+.022; edge=-(length(max(b,0.))+min(max(b.x,b.y),0.)-.022)-rag;
  float on=smoothstep(-.001,.007,edge),bev=smoothstep(.0,.03,edge); q=f; float fine=fb(uv*vec2(110.),vec2(110.)),mid=fb(uv*vec2(26.),vec2(26.)); vec2 t=vec2(hs(id+9.),hs(id+31.))-.5;
  float crack=0.; if(hs(id+41.)>.8){ float a=hs(id+43.)*3.14; float l=dot(m,vec2(cos(a),sin(a)))+(fb(uv*vec2(34.),vec2(34.))-.5)*.16; crack=smoothstep(.0045,.0,abs(l)); }
  float h=on*(.6+(hs(id)-.5)*.2+dot(f-.5,t)*.34)+bev*.12+(mid-.5)*.2*on+(fine-.5)*.14-smoothstep(.6,.82,fine)*.12*on-crack*.35; return vec4(h,on*(1.-crack*.8),id); }`;
const TINT = NOISE + STONES + /* glsl */ `varying vec2 vU; void main(){ vec2 q; float e; vec4 s=stone(vU,q,e); vec2 id=s.zw; float a=hs(id+3.),b=hs(id+11.),fine=fb(vU*vec2(110.),vec2(110.)),mid=fb(vU*vec2(18.),vec2(18.)),big=fb(vU*vec2(5.),vec2(5.));
  vec3 c=a<.3?vec3(.41,.42,.43):a<.55?vec3(.47,.44,.39):a<.78?vec3(.35,.37,.40):a<.92?vec3(.40,.42,.38):vec3(.50,.42,.36); c*=.8+.34*b; c*=.8+.4*mid; c*=.86+.28*fine; c=mix(c,vec3(.30,.27,.22),smoothstep(.5,.8,big)*.4);
  c=mix(c,c*1.2+.03,smoothstep(.03,.008,e)*smoothstep(-.004,.004,e)*.55); c*=1.-.55*smoothstep(.62,.76,fb(vU*vec2(9.)+3.,vec2(9.)))*.6; c=mix(c,vec3(.56,.55,.5),smoothstep(.66,.72,fb(vU*vec2(30.)+7.,vec2(30.)))*.22);
  float mo=smoothstep(.46,.66,fb(vU*vec2(12.)+5.,vec2(12.))); vec3 soil=mix(vec3(.15,.13,.11),mix(vec3(.20,.25,.12),vec3(.30,.34,.15),fine),mo); c=mix(soil,c,s.y); c=mix(c,mix(vec3(.24,.29,.15),vec3(.33,.37,.19),fine),mo*smoothstep(.035,.0,e)*.7);
  float ro=mix(.96,.74-.16*smoothstep(.4,.7,mid)+.2*(fine-.5),s.y); gl_FragColor=vec4(c,ro); }`;
const RELIEF = NOISE + STONES + /* glsl */ `varying vec2 vU; uniform float px; void main(){ vec2 q; float e; float h=stone(vU,q,e).x,x=stone(vU+vec2(px,0.),q,e).x,y=stone(vU+vec2(0.,px),q,e).x; vec2 g=vec2(h-x,h-y)*(.011/(px*${TILE.toFixed(1)})); g/=1.+length(g)*.6; gl_FragColor=vec4(g*.35+.5,clamp(h,0.,1.),1.); }`;
/** the whole floor from above. r: how open to the sky, g: how deep water stands, b: dirt, a: how damp */
const PLAN = NOISE + /* glsl */ `varying vec2 vU; uniform sampler2D tH; void main(){ vec2 P=vec2(${FLOOR.x0.toFixed(2)},${FLOOR.z0.toFixed(2)})+vU*vec2(${FW.toFixed(2)},${FD.toFixed(2)}); float near=0.,far=0.,n=0.; for(int i=0;i<40;i++){ float r=sqrt((float(i)+.5)/40.),a=float(i)*2.39996+hs(P*40.)*1.; vec2 o=vec2(cos(a),sin(a))*r; near+=texture2D(tH,vU+o*.085/vec2(${FW.toFixed(2)},${FD.toFixed(2)})).r; far+=texture2D(tH,vU+o*.42/vec2(${FW.toFixed(2)},${FD.toFixed(2)})).r; n++; }
  float ao=(1.-.62*smoothstep(0.,.9,near/n))*(1.-.62*smoothstep(0.,1.,far/n)); vec2 W=vec2(999.); float a=fb(P*.62+vec2(4.2,1.7),W),b=fb(P*2.3+9.,W); float w=a*.8+b*.2; w+=.10*smoothstep(1.1,.2,distance(P,vec2(1.75,.75)))+.12*smoothstep(1.5,.2,distance(P*vec2(1.,1.5),vec2(3.9,3.6)))+.09*smoothstep(1.2,.1,distance(P*vec2(1.,1.4),vec2(-1.3,2.6)))+.05*smoothstep(-1.2,-2.2,P.y);
  float hero=smoothstep(.75,.3,distance(P,vec2(0.,1.5))),fire=smoothstep(1.7,.8,distance(P,vec2(${FIRE.x.toFixed(2)},${FIRE.z.toFixed(2)}))); w-=hero*.3+fire*.4; gl_FragColor=vec4(ao,clamp((w-.36)*2.2,0.,1.),fb(P*.8+30.,W),clamp((w-.3)*2.4,0.,1.)); }`;
/** the lowest thing over each spot of the floor: 1 where it stands on it, 0 a meter up */
const LOW_V = `varying float vH; void main(){ vec4 w=modelMatrix*vec4(position,1.); vH=(w.y-${(PY + 0.012).toFixed(3)}); gl_Position=vec4((w.x-(${FLOOR.x0.toFixed(2)}))/${FW.toFixed(2)}*2.-1.,(w.z-(${FLOOR.z0.toFixed(2)}))/${FD.toFixed(2)}*2.-1.,vH*2.-1.,1.); }`;
const LOW_F = "varying float vH; void main(){ gl_FragColor=vec4(vec3(1.-smoothstep(.0,.95,vH)),1.); }";
const FLAT_V = "varying vec2 vU; void main(){ vU=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }";

/** Draws a shader over a whole target, once. Everything about the renderer is put back */
class Press {
  private cam = new THREE.Camera(); private q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); private s = new THREE.Scene(); constructor(private r: THREE.WebGLRenderer) { this.q.frustumCulled = false; this.s.add(this.q); }
  paint(to: THREE.WebGLRenderTarget, frag: string, uniforms: Record<string, THREE.IUniform> = {}) { const m = new THREE.ShaderMaterial({ vertexShader: FLAT_V, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false }); this.q.material = m; this.draw(to, this.s, this.cam); m.dispose(); }
  draw(to: THREE.WebGLRenderTarget, s: THREE.Object3D, cam: THREE.Camera) { const r = this.r, was = r.getRenderTarget(), auto = r.shadowMap.autoUpdate, col = r.getClearColor(new THREE.Color()), a = r.getClearAlpha(); r.shadowMap.autoUpdate = false; r.setRenderTarget(to); r.setClearColor(0, 1); r.clear(); r.render(s, cam); r.setRenderTarget(was); r.setClearColor(col, a); r.shadowMap.autoUpdate = auto; }
  dispose() { this.q.geometry.dispose(); }
}

/** how the floor looks: one material for every quality. mirror: puddles show what stands over them. env: polished and wet stone catches the night around it */
class Floor {
  mesh: THREE.Mesh; u = { tA: { value: null as THREE.Texture | null }, tB: { value: null as THREE.Texture | null }, tM: { value: null as THREE.Texture | null }, tR: { value: null as THREE.Texture | null }, uRM: { value: new THREE.Matrix4() }, uHas: { value: 0 }, uWet: { value: 0 }, uRain: { value: 0 }, uFeet: { value: Array.from({ length: FEET }, () => new THREE.Vector4(0, 0, 0, 0)) }, uSky: { value: new THREE.Color() }, uT: { value: 0 } };
  constructor(mirror: boolean, env: boolean) {
    const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 0 }); m.defines = { ...(m.defines ?? {}), ...(mirror ? { MIRROR: 1 } : {}), ...(env ? {} : { PLAIN: 1 }) };
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.u);
      s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vP;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvP=(modelMatrix*vec4(position,1.)).xyz;");
      s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
varying vec3 vP; uniform sampler2D tA,tB,tM,tR; uniform mat4 uRM; uniform float uHas,uWet,uRain,uT; uniform vec4 uFeet[${FEET}]; uniform vec3 uSky; float gPud,gOpen,gDamp,gRough; vec2 gRip,gSlope;
float hs(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.y*7.13+p.x*3.7); }
vec2 rings(vec2 p,float t){ vec2 i=floor(p),g=vec2(0.); for(int k=0;k<2;k++){ vec2 c=i+vec2(float(k)*.5); vec2 id=floor(p+float(k)*.5); float a=hs(id+float(k)*13.),age=fract(t*(.7+.4*a)+a*7.); vec2 o=fract(p+float(k)*.5)-.5-(vec2(hs(id+3.),hs(id+8.))-.5)*.5; float d=length(o),r=age*.42; g+=normalize(o+1e-4)*sin((d-r)*70.)*smoothstep(.07,.0,abs(d-r))*(1.-age); } return g; }`)
        .replace("#include <map_fragment>", `{ vec2 uv=vP.xz/${TILE.toFixed(1)}; vec4 a=texture2D(tA,uv),b4=texture2D(tB,uv),m=texture2D(tM,(vP.xz-vec2(${FLOOR.x0.toFixed(2)},${FLOOR.z0.toFixed(2)}))/vec2(${FW.toFixed(2)},${FD.toFixed(2)})); float h=b4.b; gRough=a.a; gSlope=(b4.rg-.5)/.35; vec3 c=a.rgb*a.rgb; c*=(.26+.28*m.b)*vec3(.90,1.02,1.03); c=mix(c,c*vec3(.74,.70,.60),smoothstep(.5,.75,m.b)*.7);
  float ln=smoothstep(.012,.0,abs(vP.z-(-2.12))-.055),worn=smoothstep(.30,.62,a.r+h*.35+(m.b-.5)*.5-.12); c=mix(c,vec3(.52,.33,.055)*(.55+.9*a.g),ln*worn*.92);
  gOpen=m.r; for(int i=0;i<${FEET};i++){ vec4 f=uFeet[i]; if(f.w<=0.)break; float d=length((vP.xz-f.xy)/f.z); gOpen*=1.-f.w*smoothstep(1.,.12,d); }
  float level=m.g*1.25+uWet*.5*m.a+uWet*.1; gPud=smoothstep(.0,.16,level-h*.62-.02)*smoothstep(.06,.2,level); gDamp=clamp(m.a*(.75+.6*uWet)+uWet*.35-h*.12,0.,1.); c*=mix(1.,.5,gDamp); c=mix(c,c*vec3(.42,.45,.46),gPud); c*=mix(.16,1.,gOpen); diffuseColor.rgb*=c; diffuseColor.a=1.; gRip=vec2(0.); if(uRain>.5&&gPud>.02) gRip=rings(vP.xz*4.5,uT); }`)
        .replace("#include <roughnessmap_fragment>", `float roughnessFactor=mix(mix(gRough,.34,gDamp*.8),.05,gPud);`)
        .replace("#include <normal_fragment_maps>", `{ vec2 g=gSlope; g*=1.-gPud*.985; g+=gRip*.10*gPud; vec3 n=normalize(vec3(g.x,1.,g.y)); normal=normalize((viewMatrix*vec4(n,0.)).xyz); }`)
        .replace("#include <aomap_fragment>", "reflectedLight.indirectDiffuse*=gOpen; reflectedLight.indirectSpecular*=mix(gOpen*gOpen,1.,.25)*(1.-gPud*(uHas>.5?.9:0.));")
        .replace("#include <opaque_fragment>", `{ vec3 V=normalize(vViewPosition),U=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz); float F=pow(1.-clamp(dot(V,U),0.,1.),4.)*1.15+.05;
#ifdef MIRROR
  if(uHas>.5){ vec2 g=gSlope; vec4 q=uRM*vec4(vP,1.); vec2 at=q.xy/q.w+g*mix(.05,.0035,gPud)+gRip*.012; float k=max(gPud,gDamp*gDamp*.26)*mix(.5,1.,gOpen); vec3 e=textureLod(tR,at,mix(3.4,.7,gPud)).rgb; outgoingLight+=min(e,vec3(3.))*F*k*1.35; }
#endif
#ifdef PLAIN
  outgoingLight+=uSky*F*(gPud*1.1+gDamp*.25)*gOpen;
#endif
}
#include <opaque_fragment>`);
    }; m.customProgramCacheKey = () => `flags|${mirror}|${env}`;
    const g = new THREE.PlaneGeometry(FW, FD).rotateX(-Math.PI / 2).translate((FLOOR.x0 + FLOOR.x1) / 2, PY + 0.004, (FLOOR.z0 + FLOOR.z1) / 2); this.mesh = new THREE.Mesh(g, m); this.mesh.receiveShadow = true; this.mesh.renderOrder = 2;
  }
}

const AIR = { transparent: true, depthWrite: false } as const;
const TONE = "\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n";
/** The panes of a tram, seen into: far side, ceiling lamps, benches, straps and a few people riding. Local to the tram, so it goes with it */
export class Panes {
  mat: THREE.ShaderMaterial; geo: THREE.BufferGeometry; readonly tint = { value: new THREE.Color(0xffbe78) }; readonly on = { value: 1 };
  constructor(sky: { top: THREE.IUniform; mid: THREE.IUniform; low: THREE.IUniform }) {
    const P: number[] = [], N: number[] = [], W: number[] = [], I: number[] = [], quad = (a: number[], b: number[], c: number[], d: number[], n: number[]) => { const o = P.length / 3; P.push(...a, ...b, ...c, ...d); for (let i = 0; i < 4; i++) N.push(...n); W.push(0, 0, 1, 0, 1, 1, 0, 1); I.push(o, o + 1, o + 2, o, o + 2, o + 3); };
    const step = 9.4 / 9, w = step - 0.186; for (const s of [1, -1]) { const side = (x: number, y0: number, y1: number, ww: number, z: number) => { const a = x - (s * ww) / 2, b = x + (s * ww) / 2; quad([a, y0, z * s], [b, y0, z * s], [b, y1, z * s], [a, y1, z * s], [0, 0, s]); }; for (let i = 0; i < 9; i++) if (i !== 4) side(-4.7 + step * (i + 0.5), 1.603, 2.357, w, 1.0985); for (const d of [-0.36, 0.36]) side(d, 1.31, 2.24, 0.44, 1.2345); }
    quad([5.7005, 1.63, 0.48], [5.7005, 1.63, -0.48], [5.7005, 2.39, -0.48], [5.7005, 2.39, 0.48], [1, 0, 0]);
    const g = (this.geo = new THREE.BufferGeometry()); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(W, 2)); g.setIndex(I);
    this.mat = new THREE.ShaderMaterial({ fog: true, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uC: this.tint, uOn: this.on, sT: sky.top, sM: sky.mid, sL: sky.low }, vertexShader: "#include <common>\n#include <fog_pars_vertex>\nvarying vec3 vL,vE,vN,vD; varying vec2 vU; void main(){ vL=position; vU=uv; vN=normal; vE=(inverse(modelMatrix)*vec4(cameraPosition,1.)).xyz; vD=position; vec4 mvPosition=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*mvPosition;\n#include <fog_vertex>\n}",
      fragmentShader: NOISE + `\n#include <common>\n#include <fog_pars_fragment>\nvarying vec3 vL,vE,vN; varying vec2 vU; uniform vec3 uC,sT,sM,sL; uniform float uOn;
      float rb(vec2 p,vec2 b,float r){ vec2 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
      void main(){ vec3 d=normalize(vL-vE),o=vL; vec3 lo=vec3(-5.5,.82,-1.06),hi=vec3(5.5,2.66,1.06); vec3 t3=(mix(lo,hi,step(0.,d))-o)/d; float t=min(t3.x,min(t3.y,t3.z)); vec3 p=o+d*t; float st=${step.toFixed(4)}; vec3 c; float lampX=abs(fract(p.x/(st*2.)+.5)-.5)*st*2.;
        vec3 cream=vec3(.80,.68,.48),wood=vec3(.34,.17,.075);
        if(t==t3.y&&d.y>0.){ c=cream*.62*(.8+.2*step(.06,abs(fract(p.x/.34)-.5))); c+=vec3(3.2,2.7,1.9)*smoothstep(.17,.13,length(vec2(lampX,p.z))); c*=.6+1.6*exp(-lampX*2.4); }
        else if(t==t3.y){ c=wood*.7*(.75+.4*hs(floor(vec2(p.x*9.,p.z*3.)))); }
        else if(t==t3.z){ float wx=abs(fract((p.x+4.7)/st)-.5)*st; float win=smoothstep(.0,.02,-rb(vec2(wx,p.y-1.98),vec2(st*.5-.12,.37),.05)); c=p.y<1.5?wood*(.8+.35*vn(vec2(p.x*2.,p.y*26.),vec2(999.))):cream*.8; c=mix(c,mix(sL,sM,.4)*.6+uC*.05,win); c*=.65+.75*smoothstep(.9,2.5,p.y)*exp(-lampX*.9); }
        else c=wood*.8+cream*.12*step(1.5,p.y);
        #define AT(Z) (o+d*((Z)-o.z)/d.z)
        bool inz=abs(d.z)>.02; float far=t; if(inz){ for(int k=0;k<2;k++){ float Z=vN.z>=0.?(k==0?-.62:.52):(k==0?.62:-.52); if(abs(vN.x)>.5) Z=k==0?-.62:.62; float tt=(Z-o.z)/d.z; if(tt<=0.||tt>=t) continue; vec3 q=AT(Z); float cell=floor((q.x+4.7)/st),fx=(fract((q.x+4.7)/st)-.5)*st; float r=hs(vec2(cell,float(k)*7.+3.));
            float back=rb(vec2(fx,q.y-1.36),vec2(.43,.34),.09); float rider=1.; if(r>.52&&abs(cell-4.)>.5){ float hx=fx+(r-.75)*.3; float hy=2.02+(fract(r*17.)-.5)*.12; rider=min(length(vec2(hx,(q.y-hy)*.84))-.098,rb(vec2(hx,q.y-1.60),vec2(.2,.29),.15)); if(fract(r*31.)>.5) rider=min(rider,rb(vec2(hx,q.y-hy-.075),vec2(.15,.035),.03)); }
            if(rider<.012){ float rim=smoothstep(-.03,.0,rider); vec3 coat=mix(vec3(.075,.085,.09),vec3(.13,.075,.05),fract(r*53.)); c=mix(c,coat+uC*.34*rim*smoothstep(1.4,2.2,q.y),smoothstep(.012,-.004,rider)); }
            if(back<.01){ vec3 s=mix(vec3(.16,.28,.24),vec3(.13,.23,.20),step(.5,fract(q.x*7.)))*(.55+.7*smoothstep(1.1,1.7,q.y)); s=mix(s,vec3(.62,.42,.2),smoothstep(.012,.0,abs(back+.018))); c=mix(c,s,smoothstep(.01,-.004,back)); } }
          float Z=vN.z>=0.?.2:-.2,tt=(Z-o.z)/d.z; if(tt>0.&&tt<t){ vec3 q=AT(Z); float s=(fract(q.x/.42)-.5)*.42; float strap=max(abs(s)-.012,abs(q.y-2.46)-.1),ring=abs(length(vec2(s,q.y-2.31))-.05)-.011,bar=abs(q.y-2.56)-.012; c=mix(c,vec3(.10,.07,.05),smoothstep(.006,-.002,min(min(strap,ring),bar))*.9); } }
        c*=uC*1.5*mix(.12,1.,uOn); vec2 e=min(vU,1.-vU); float grime=smoothstep(.0,.2,min(e.x*.9,e.y*.8)+(vn(vL.xy*9.,vec2(999.))-.5)*.12),streak=vn(vec2(vL.x*26.+vL.z*26.,vL.y*2.2),vec2(999.)); c*=.42+.58*grime; c*=.84+.2*streak; c+=uC*.045*(1.-grime)*uOn;
        vec3 R=reflect(d,normalize(vN)); float F=.05+.95*pow(1.-abs(dot(d,normalize(vN))),4.); vec3 sky=mix(sL,sM,smoothstep(0.,.3,R.y)); float roof=smoothstep(.02,.0,R.y-.12-.1*vn(vec2(R.x*9.,0.),vec2(999.))); sky=mix(sky,sky*.28,roof); c=mix(c,sky*1.15,clamp(F*.85+.05,0.,.7)); c+=sky*.10*smoothstep(.6,.75,fract((vL.x+vL.z)*.35+vL.y*.42))*smoothstep(.95,.8,fract((vL.x+vL.z)*.35+vL.y*.42));
        gl_FragColor=vec4(c,1.);` + TONE + "#include <fog_fragment>\n}" });
  }
  mesh() { const m = new THREE.Mesh(this.geo, this.mat); m.renderOrder = 1; return m; }
  dispose() { this.geo.dispose(); this.mat.dispose(); }
}

/** light hanging in the air under the big lamps */
class Beams {
  mesh: THREE.Mesh; private at = ""; k = { value: 1 };
  constructor(time: THREE.IUniform) { this.mesh = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.ShaderMaterial({ ...AIR, blending: THREE.AdditiveBlending, uniforms: { uT: time, uK: this.k }, vertexShader: "attribute vec4 aL; attribute vec3 aC; attribute float aB; varying vec2 vU; varying vec3 vC; varying float vD; varying vec2 vX; void main(){ vU=position.xy; vC=aC; vec3 c=cameraPosition-aL.xyz; vec2 s=normalize(vec2(c.z,-c.x)); float w=mix(aL.w*.5,.13,position.y); vX=vec2(position.x*w,w); vec4 m=viewMatrix*vec4(aL.x+s.x*position.x*w,mix(aB,aL.y,position.y),aL.z+s.y*position.x*w,1.); vD=-m.z; gl_Position=projectionMatrix*m; }",
    fragmentShader: NOISE + "varying vec2 vU; varying vec3 vC; varying float vD; varying vec2 vX; uniform float uT,uK; void main(){ float x=min(1.,abs(vX.x)/vX.y),y=vU.y; float a=(1.-x*x)*(1.-x*x)*pow(y,2.2)*(1.-smoothstep(.96,1.,y)*.6); a*=.75+.5*vn(vec2(vX.x*1.4+vC.r*9.,y*3.-uT*.12),vec2(999.)); a*=smoothstep(1.,3.,vD); gl_FragColor=vec4(vC*a*uK*.13,1.);\n#include <colorspace_fragment>\n}" })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 3; }
  set(lamps: Lamp[]) {
    const L = lamps.filter((l) => (l.floor ?? 0) >= 2.2 && l.y - (l.fy ?? 0) > 2 && l.z > -30), key = L.map((l) => `${l.x.toFixed(1)},${l.z.toFixed(1)}`).join(); if (key === this.at) return; this.at = key; const P: number[] = [], A: number[] = [], C: number[] = [], B: number[] = [], I: number[] = [], c = new THREE.Color();
    for (const l of L.slice(0, 28)) { const o = P.length / 3; c.setHex(l.c); for (const [x, y] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { P.push(x, y, 0); A.push(l.x, l.y - 0.05, l.z, l.floor! * 0.8); C.push(c.r, c.g, c.b); B.push(l.fy ?? 0); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("aL", new THREE.Float32BufferAttribute(A, 4)); g.setAttribute("aC", new THREE.Float32BufferAttribute(C, 3)); g.setAttribute("aB", new THREE.Float32BufferAttribute(B, 1)); g.setIndex(I); this.mesh.geometry.dispose(); this.mesh.geometry = g; this.mesh.visible = L.length > 0;
  }
}
/** low mist between the tram and the houses, in three layers drawn as one */
function mist(time: THREE.IUniform, col: THREE.IUniform, k: THREE.IUniform): THREE.Mesh {
  const P: number[] = [], U: number[] = [], I: number[] = []; for (const [z, h, s] of [[-21, 5.2, 0.9], [-12.6, 3.6, 0.75], [-6.9, 2.0, 0.55]]) { const o = P.length / 3; for (const [x, y] of [[-34, 0], [30, 0], [30, 1], [-34, 1]]) { P.push(x, y * h - 0.2, z); U.push(x, y, s); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("aU", new THREE.Float32BufferAttribute(U, 3)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ ...AIR, side: THREE.DoubleSide, uniforms: { uT: time, uC: col, uK: k }, vertexShader: "attribute vec3 aU; varying vec3 vU; void main(){ vU=aU; gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }", fragmentShader: NOISE + "varying vec3 vU; uniform float uT,uK; uniform vec3 uC; void main(){ vec2 p=vec2(vU.x*.16+uT*.02*(1.+vU.z)+vU.z*17.,vU.y*1.3-uT*.012); float n=vn(p,vec2(999.))*.6+vn(p*2.3+uT*.015,vec2(999.))*.4; float a=smoothstep(.22,.85,n+(.55-vU.y)*.5)*smoothstep(0.,.12,vU.y)*pow(1.-vU.y,1.3); gl_FragColor=vec4(uC*1.25+vec3(.05,.035,.015),a*vU.z*uK);" + TONE + "}" })); m.frustumCulled = false; m.renderOrder = 2; return m;
}
/** a few leaves on the wind over the platform */
function leaves(time: THREE.IUniform): THREE.Mesh {
  const g = new THREE.InstancedBufferGeometry(), n = 16, s = new Float32Array(n * 4); g.setAttribute("position", new THREE.Float32BufferAttribute([-0.5, 0, 0, 0, 0.06, -0.22, 0.12, 0.06, 0.2, 0.55, 0.02, 0], 3)); g.setIndex([0, 2, 1, 1, 2, 3]); for (let i = 0; i < n; i++) s.set([hash(i), hash(i + 0.31), hash(i + 0.62), hash(i + 0.93)], i * 4); g.setAttribute("aS", new THREE.InstancedBufferAttribute(s, 4)); g.instanceCount = n;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uT: time }, vertexShader: `attribute vec4 aS; varying vec3 vC; void main(){ float t=uT*(.05+.03*aS.x)+aS.y; float k=fract(t); vec3 c=vec3(mix(-9.,8.,fract(k+aS.z*.37)),0.,mix(-2.6,3.4,aS.z)); float h=2.6*pow(1.-k,1.4)*(.4+aS.w); c.y=${(PY + 0.02).toFixed(2)}+h+.12*sin(uT*1.7+aS.x*20.)*step(.05,h); c.z+=sin(uT*.8+aS.w*30.)*.35*min(1.,h); float a=uT*(1.4+2.*aS.w)*min(1.,h*2.)+aS.x*6.28,b=(uT*(2.+aS.z*2.)+aS.y*9.)*min(1.,h*3.); vec3 p=position*(.075+.045*aS.y); p.yz=mat2(cos(b),sin(b),-sin(b),cos(b))*p.yz; p.xz=mat2(cos(a),sin(a),-sin(a),cos(a))*p.xz; float e=smoothstep(0.,.04,k)*smoothstep(1.,.96,k); vec3 w=c+p*e; float fire=1./(1.+dot(w-vec3(${FIRE.x},1.2,${FIRE.z}),w-vec3(${FIRE.x},1.2,${FIRE.z}))*.5); vC=mix(vec3(.23,.10,.03),vec3(.30,.20,.05),aS.w)*(vec3(.28,.34,.42)+vec3(2.2,1.,.4)*fire); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`.replace("attribute vec4 aS;", "attribute vec4 aS; uniform float uT;"), fragmentShader: "varying vec3 vC; void main(){ gl_FragColor=vec4(vC,1.);" + TONE + "}" })); m.frustumCulled = false; return m;
}

export interface Tones { top: THREE.IUniform<THREE.Color>; mid: THREE.IUniform<THREE.Color>; low: THREE.IUniform<THREE.Color> }
/** a small night, or evening, that shiny things reflect: sky, dark ground, warm lamps overhead, the fire and a row of lit windows */
function around(sky: Tones, warm: number, sun: number): THREE.Scene {
  const s = new THREE.Scene(), m = new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { t: { value: sky.top.value.clone() }, m: { value: sky.mid.value.clone() }, l: { value: sky.low.value.clone() }, w: { value: warm }, u: { value: sun } }, vertexShader: "varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }", fragmentShader: `varying vec3 vD; uniform vec3 t,m,l; uniform float w,u; float lamp(vec3 d,vec3 a,float r){ return smoothstep(r,r*.55,acos(clamp(dot(d,normalize(a)),-1.,1.))); }
    void main(){ vec3 d=normalize(vD); vec3 c=mix(l,m,smoothstep(0.,.25,d.y)); c=mix(c,t,smoothstep(.2,.7,d.y))*1.5; c=mix(vec3(.055,.045,.04)+vec3(.09,.045,.015)*w,c,smoothstep(-.06,.05,d.y)); vec3 L=vec3(0.); L+=vec3(9.,5.6,2.6)*lamp(d,vec3(-.9,.10,-.7),.17); L+=vec3(16.,11.5,6.8)*(lamp(d,vec3(.8,1.3,-.9),.09)+lamp(d,vec3(.6,1.,1.4),.12)+lamp(d,vec3(-1.4,1.2,.2),.08)+lamp(d,vec3(1.6,.8,.3),.07));
      if(d.z<0.){ vec2 q=d.xy/-d.z; float win=step(abs(fract(q.x*2.)-.5),.36)*smoothstep(.02,.0,abs(q.y-.28)-.12)*step(q.x,.2)*step(-2.6,q.x); L+=vec3(3.4,2.1,1.)*win; } for(int i=0;i<9;i++){ float a=-1.6+float(i)*.4; L+=vec3(10.,6.6,3.2)*lamp(d,vec3(a,.72-.12*sin(float(i)*.8),-.95),.028); }
      c+=L*w; c+=u*vec3(9.,5.,2.2)*lamp(d,vec3(.42,.12,-.9),.2); c+=vec3(1.6,2.,2.6)*(1.-u)*lamp(d,vec3(-.33,.6,-.9),.07); gl_FragColor=vec4(c,1.); }` })); s.add(m); return s;
}

/** Puts it all together and keeps it going. The stage owns one, and calls frame() before it draws the picture */
export class Home {
  readonly group = new THREE.Group(); readonly panes: Panes; private floor: Floor; private press: Press; private rt: { a: THREE.WebGLRenderTarget; b: THREE.WebGLRenderTarget; m: THREE.WebGLRenderTarget; r: THREE.WebGLRenderTarget | null } | null = null; private beams: Beams; private fogK = { value: 0.55 }; private fogC = { value: new THREE.Color() }; private mirror = new THREE.PerspectiveCamera(); private pm: THREE.PMREMGenerator | null = null; private env: THREE.WebGLRenderTarget | null = null; private envFor = ""; private old = 99; private stale = true; private drift: THREE.Mesh; private fog: THREE.Mesh; private solid: THREE.Object3D[] = []; private flat = false; private turn = false;
  /** where people stand, for the dark under them */
  private feet = 0;
  constructor(private r: THREE.WebGLRenderer, private scene: THREE.Scene, private low: boolean, private time: THREE.IUniform<number>, private sky: Tones) {
    this.press = new Press(r); this.floor = new Floor(!low, !low); this.floor.u.uT = time; this.floor.mesh.visible = false; this.panes = new Panes(sky); this.beams = new Beams(time); this.fog = mist(time, this.fogC, this.fogK); this.drift = leaves(time); this.group.add(this.floor.mesh, this.beams.mesh, this.fog, this.drift);
  }
  /** what stands on the platform, for the dark where it touches. Call again when more has come */
  stand(...o: (THREE.Object3D | null)[]) { this.solid = o.filter((x): x is THREE.Object3D => !!x); this.flat = false; this.stale = true; }
  lamps(l: Lamp[]) { this.beams.set(l); }
  begin() { this.feet = 0; }
  foot(x: number, z: number, r = 0.46, a = 0.8) { if (this.feet < FEET) this.floor.u.uFeet.value[this.feet++].set(x, z, r, a); }
  /** something in the picture has changed for good, so the puddles have to be drawn again */
  touch() { this.stale = true; }
  private bake(fine: boolean) {
    const r = this.r, n = fine ? 2048 : this.low ? 512 : 1024, o: THREE.RenderTargetOptions = { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: Math.min(this.low ? 2 : fine ? 8 : 3, r.capabilities.getMaxAnisotropy()) };
    const a = new THREE.WebGLRenderTarget(n, n, o), b = new THREE.WebGLRenderTarget(n, n, o); this.press.paint(a, TINT); this.press.paint(b, RELIEF, { px: { value: 1 / Math.min(n, 1024) } });
    this.rt = { a, b, m: new THREE.WebGLRenderTarget(this.low ? 1024 : 2048, this.low ? 384 : 768, { depthBuffer: false, minFilter: THREE.LinearFilter }), r: null }; const u = this.floor.u; u.tA.value = a.texture; u.tB.value = b.texture; u.tM.value = this.rt.m.texture; this.floor.mesh.visible = true;
  }
  /** the dark under and beside things, found by looking up from the floor */
  private plan() {
    const m = this.rt!.m, h = new THREE.WebGLRenderTarget(m.width, m.height, { minFilter: THREE.LinearFilter }), s = new THREE.Scene(), mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: LOW_V, fragmentShader: LOW_F }); for (const x of this.solid) { const q = x as THREE.Mesh, k = new THREE.Mesh(q.geometry, mat); x.updateWorldMatrix(true, false); k.matrixAutoUpdate = false; k.matrix.copy(x.matrixWorld); k.frustumCulled = false; s.add(k); } this.press.draw(h, s, new THREE.Camera()); this.press.paint(m, PLAN, { tH: { value: h.texture } }); h.dispose(); mat.dispose(); this.flat = true;
  }
  /** mood: how warm the lamps are and how much sun there is. Shiny things look right in any view, so this runs in all of them */
  private night(mood: string, warm: number, sun: number, k: number) {
    if (this.low) return; if (mood !== this.envFor) { this.envFor = mood; this.pm ??= new THREE.PMREMGenerator(this.r); const s = around(this.sky, warm, sun), was = this.env, auto = this.r.shadowMap.autoUpdate; this.r.shadowMap.autoUpdate = false; this.env = this.pm.fromScene(s, 0.02, 0.1, 60); this.r.shadowMap.autoUpdate = auto; const m = s.children[0] as THREE.Mesh; m.geometry.dispose(); (m.material as THREE.Material).dispose(); this.scene.environment = this.env.texture; was?.dispose(); this.stale = true; } this.scene.environmentIntensity = k;
  }
  frame(o: { cam: THREE.PerspectiveCamera; town: boolean; moving: boolean; dt: number; w: number; h: number; mood: string; warm: number; sun: number; env: number; rain: boolean; /** seen from high up, where standing water is only a dark patch */ high: boolean; motion: boolean; fine: boolean; /** the device is struggling */ spare: boolean; ready: boolean; fog: THREE.Color; mist: number; beams: number; hide: THREE.Object3D[] }) {
    this.night(o.mood, o.warm, o.sun, o.env); if (!o.town) return; const u = this.floor.u; if (!this.rt) this.bake(o.fine); if (!this.flat) this.plan();
    u.uWet.value += ((o.high ? -0.75 : o.rain ? 1 : 0) - u.uWet.value) * (o.motion ? Math.min(1, o.dt * 2) : 1); u.uRain.value = o.rain && o.motion ? 1 : 0; for (let i = this.feet; i < FEET; i++) u.uFeet.value[i].w = 0; (u.uSky.value as THREE.Color).copy(this.sky.low.value).lerp(this.sky.mid.value, 0.4).lerp(new THREE.Color(0.1, 0.1, 0.1), 0.35); this.fogC.value.copy(o.fog); this.fogK.value = o.mist; this.beams.k.value = o.beams; this.drift.visible = o.motion && !o.rain; this.fog.visible = this.beams.mesh.visible = !o.spare;
    if (this.low) return; if (!o.ready) return; /* the first picture makes the shadows that this one needs */ this.old += o.dt; const live = o.fine && o.motion && !o.spare; if (live && (this.turn = !this.turn) && !o.moving && this.floor.u.uHas.value) return; /* every other picture is enough for still water */ if (!live && (o.moving || (!this.stale && !(o.motion && this.old > 6)))) return; this.stale = false; this.old = 0; this.look(o.cam, o.w, o.h, o.fine, o.hide);
  }
  /** the platform upside down, as still water shows it */
  private look(cam: THREE.PerspectiveCamera, w: number, h: number, fine: boolean, hide: THREE.Object3D[]) {
    const T = this.rt!, W = Math.round(Math.min(fine ? 768 : 384, w)), H = Math.max(2, Math.round((W * h) / w)); if (!T.r) T.r = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); else if (T.r.width !== W || T.r.height !== H) T.r.setSize(W, H);
    const v = this.mirror, y = PY + 0.004, P = new THREE.Vector3().setFromMatrixPosition(cam.matrixWorld), F = new THREE.Vector3(0, 0, -1).transformDirection(cam.matrixWorld), U = new THREE.Vector3(0, 1, 0).transformDirection(cam.matrixWorld); v.position.set(P.x, 2 * y - P.y, P.z); v.up.set(U.x, -U.y, U.z); v.lookAt(v.position.x + F.x, v.position.y - F.y, v.position.z + F.z); v.far = cam.far; v.near = cam.near; v.updateMatrixWorld(); v.projectionMatrix.copy(cam.projectionMatrix); v.projectionMatrix.elements[8] *= -1; /* left and right change places in a mirror, and so does how far the picture sits to one side */
    this.floor.u.uRM.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse);
    { const n = new THREE.Plane().setFromNormalAndCoplanarPoint(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, y - 0.01, 0)).applyMatrix4(v.matrixWorldInverse), c = new THREE.Vector4(n.normal.x, n.normal.y, n.normal.z, n.constant), m = v.projectionMatrix.elements, q = new THREE.Vector4((Math.sign(c.x) + m[8]) / m[0], (Math.sign(c.y) + m[9]) / m[5], -1, (1 + m[10]) / m[14]); c.multiplyScalar(2 / c.dot(q)); m[2] = c.x; m[6] = c.y; m[10] = c.z + 1; m[14] = c.w; v.projectionMatrixInverse.copy(v.projectionMatrix).invert(); } // nothing under the floor may show
    const off = [this.floor.mesh, this.fog, this.drift, ...hide].map((x) => [x, x.visible] as const); for (const [x] of off) x.visible = false; this.press.draw(T.r, this.scene, v); for (const [x, on] of off) x.visible = on; this.floor.u.tR.value = T.r.texture; this.floor.u.uHas.value = 1;
  }
  dispose() { if (this.rt) for (const t of [this.rt.a, this.rt.b, this.rt.m, this.rt.r]) t?.dispose(); this.env?.dispose(); this.pm?.dispose(); this.panes.dispose(); this.press.dispose(); }
}
