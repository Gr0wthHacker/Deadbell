/** Everything far off behind home: sky, moon, clouds, the town on the skyline, hills, trees, boundary wall and wires. */
import * as THREE from "three";
import { hash, type Build } from "./stage_sets";

type P3 = [number, number, number];
const U = "uniform vec3 top,mid,low; uniform float stars,sun,uT;\n";
/** what the sky and the skyline share: noise, the dither that keeps slow gradients from banding, and the color of the air in a direction */
const AIR = `
float h2(vec2 p){ p=fract(p*vec2(.1031,.1127)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*7.13+p.y); }
float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float grit(vec2 p){ return (fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))))-.5)/170.; }
const vec3 SUN=vec3(.4224,.0603,-.9051);
vec3 air(vec3 d){
  float y=max(d.y,0.); vec3 c=mix(low,mid,1.-exp(-y*7.5)); c=mix(c,top,smoothstep(.06,.7,y));
  float a=atan(d.x,-d.z), town=(exp(-pow(a+.52,2.)*2.6)+.55*exp(-pow(a-.45,2.)*5.))*step(abs(cameraPosition.x),34.)*step(cameraPosition.y,20.); // seen from the platform only
   float night=clamp(stars*1.6,0.,1.)*(1.-sun);
  c+=vec3(.36,.17,.055)*town*exp(-y*11.)*night*.62;
  float s=max(dot(d,SUN),0.); c+=sun*(pow(s,10.)*.34*vec3(1.,.5,.2)+pow(s,60.)*.4*vec3(1.,.72,.4)); return c; }
`;
/** the sky dome. top, mid, low are its colors, stars 0 to 1, sun 0 to 1, uT seconds */
export function skyMaterial(u: Record<string, THREE.IUniform>): THREE.ShaderMaterial {
  skyIs = u;
  return new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: u,
    // the moon keeps to the open part of the picture: right of whoever stands in front, and farther right on a phone held sideways, where the buttons are in the middle
    vertexShader: "varying vec3 vD; flat out vec3 vM; void main(){ vD=position; float w=projectionMatrix[1][1]/projectionMatrix[0][0], a=mix(-.302,.13,smoothstep(1.95,2.1,w)); vM=normalize(vec3(sin(a),.152,-cos(a))); vec4 p=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.); gl_Position=p.xyww; }",
    fragmentShader: `${U}varying vec3 vD; flat in vec3 vM;${AIR}
vec3 field(vec2 g,float px,float some,float big){ // one layer of stars: a cell holds one or none. px: one pixel in cells
  vec2 id=floor(g); float r=h2(id); if(r>some) return vec3(0.); float q=h2(id+17.3), b=q*q*q; vec2 o=vec2(h2(id+5.1),h2(id+9.7))*.7+.15;
  float s=max(px*.62,big*(.35+.65*b)), l=length(fract(g)-o); float k=smoothstep(s*1.5,s*.35,l)*min(1.,big*(.35+.65*b)/s*1.4); float tw=q>.8?.72+.28*sin(uT*(1.4+r*40.)+r*400.):1.;
  return k*(.16+.95*b)*tw*mix(vec3(.72,.84,1.),vec3(1.,.88,.72),step(.7,h2(id+31.))); }
void main(){
  vec3 d=normalize(vD); float y=d.y; vec3 c=air(d); float a=atan(d.x,-d.z), m=dot(d,vM), px=max(fwidth(y),.0004), clear=smoothstep(.015,.13,y);
  // clouds lie on a flat ceiling, so they shorten toward the horizon. Lit where they thin out on the side of the light
  vec2 p=d.xz/(max(y,0.)+.16)*1.15+vec2(uT*.006,uT*.002); vec2 to=normalize(mix(vM.xz,SUN.xz,sun)-d.xz*.6)*.16;
  float f=ns(p)*.54+ns(p*2.3+4.7)*.3+ns(p*5.3+uT*.01)*.16, g=ns(p+to)*.54+ns((p+to)*2.3+4.7)*.3;
  float wisp=ns(vec2(p.x*1.1+p.y*.7,p.y*4.6)*.8+9.)*.62+ns(vec2(p.x*3.+p.y,p.y*10.)*.9)*.38;
  float dull=1.-clamp(stars+sun,0.,1.), cl=smoothstep(mix(.5,.3,dull),mix(.74,.66,dull),f), rim=clamp((f-g-.05)*3.2+.45,0.,1.), veil=smoothstep(.52,.86,wisp)*(1.-cl);
  float band=.0; if(stars>.02&&clear>0.){ float w=dot(d,vec3(.7809,.3417,-.5230)); band=exp(-w*w*26.)*(.35+.65*ns(vec2(a*9.,y*14.)))*stars*clear*(1.-cl);
    vec2 q=vec2(a,y); vec3 s=field(q*150.,px*150.,.34+band*.4,.085)*.8+field(q*52.+3.,px*52.,.2,.05)*1.5; c+=s*stars*clear*(1.-cl)*(1.-veil*.6); c+=band*vec3(.05,.066,.085); }
  // the moon: seas, a few craters, a soft edge, and the light it leaves in the air
  float mo=stars*(1.-sun), face=smoothstep(.99972,.99977,m); vec2 e=(d.xy-vM.xy)*46.;
  if(mo>.02){ if(face>0.){ float sea=smoothstep(.34,.7,ns(e*1.6+vec2(5.2,1.4))), cr=0.; vec2 o[4]=vec2[4](vec2(.34,.5),vec2(-.52,-.34),vec2(.12,-.62),vec2(-.2,.22)); for(int i=0;i<4;i++){ float l=length(e-o[i])/(.09+.035*float(i)); cr+=smoothstep(1.5,.9,l)*(.07*smoothstep(.5,1.,l)-.045)*(1.-.5*step(2.5,float(i))); }
      vec3 lum=vec3(.95,.9,.77)*(.9-.3*sea+cr*1.3)*(1.-.24*dot(e,e)); c=mix(c,lum,face*min(1.,mo*2.2)); }
    c+=mo*(1.-face*.92)*(pow(max(m,0.),3000.)*.2*vec3(.85,.92,1.)+pow(max(m,0.),240.)*.13*vec3(.6,.78,1.)+pow(max(m,0.),24.)*.05*vec3(.45,.68,1.)); }
  float near=pow(max(mix(m,dot(d,SUN),sun),0.),18.), lift=smoothstep(.0,.08,y);
  vec3 body=mix(mix(mid,top,.35),mid,.4)*mix(.86,1.12,dull), edge=mix(vec3(.30,.42,.50)*(.34+1.5*near),vec3(1.,.62,.36)*(.7+.5*near),sun); edge=mix(edge,low*1.12,dull*(1.-sun));
  c=mix(c,mix(body,edge,rim*mix(.75,.6,dull)),cl*lift*mix(.88,.8,sun)); c+=lift*cl*(1.-cl)*4.*near*mo*.16*vec3(.8,.9,1.); c=mix(c,mix(c*1.05,edge,.55),veil*lift*.42);
  float u=dot(d,SUN); c+=sun*smoothstep(.9992,.9996,u)*vec3(1.,.8,.5)*(1.-cl*.8);
  gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\ngl_FragColor.rgb+=grit(gl_FragCoord.xy);\n}` });
}
let skyIs: Record<string, THREE.IUniform> | null = null;

// ---------------------------------------------------------------- the skyline
/** the way from the platform by angle, left of north is positive */
const dir = (a: number): [number, number] => [-Math.sin(a), -Math.cos(a)], EYE = 5, bump = (a: number, c: number, w: number) => Math.exp(-(((a - c) / w) ** 2)), clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
/** how steep the land rises that way. It dips where the moon stands */
const rise = (a: number) => 0.022 + 0.165 * bump(a, 0.8, 0.27) + 0.1 * bump(a, 1.35, 0.3) + 0.075 * bump(a, 0.1, 0.1) + 0.1 * bump(a, -0.52, 0.22) + 0.06 * bump(a, -1.05, 0.3);
const land = (a: number, r: number) => 1.6 + clamp((r - 74) / 90, 0, 1.3) ** 1.15 * rise(a) * 165 + Math.sin(a * 21 + r * 0.05) * 0.5;
/** Shapes with their light already on them. haze: how much air lies before them, 0 to 1 */
class Far {
  P: number[] = []; C: number[] = []; K: number[] = []; haze = 0.5;
  private v(p: P3, c: number, s: number, lit: number, al: number) { this.P.push(...p); this.C.push((c >> 16) & 255, (c >> 8) & 255, c & 255); this.K.push(clamp(s * 0.5) * 255, this.haze * 255, lit * 255, al * 255); }
  tri(a: P3, b: P3, c: P3, col: number, s = 1, lit = 0) { for (const p of [a, b, c]) this.v(p, col, s, lit, 1); }
  quad(a: P3, b: P3, c: P3, d: P3, col: number, s = 1, lit = 0) { this.tri(a, b, c, col, s, lit); this.tri(a, c, d, col, s, lit); }
  /** soft: how much of it shows at each corner */
  soft(a: P3, b: P3, c: P3, d: P3, col: number, al: [number, number, number, number]) { const q = [a, b, c, d]; for (const i of [0, 1, 2, 0, 2, 3]) this.v(q[i], col, 1, 0, al[i]); }
  /** a spot on the land that way, and its own axes: right, up and toward the platform */
  spot(a: number, r: number, turn = 0, sink = 0) { const [dx, dz] = dir(a), x = dx * r, z = EYE + dz * r, y = land(a, r) - sink, c = Math.cos(turn), s = Math.sin(turn), fx = -dx * c - dz * s, fz = -dz * c + dx * s; return (u: number, v: number, w: number): P3 => [x + fz * u + fx * w, y + v, z - fx * u + fz * w]; }
  /** a round body from rings [radius, height] */
  round(at: (u: number, v: number, w: number) => P3, rings: [number, number][], col: number, n = 8, u0 = 0) { for (let k = 0; k + 1 < rings.length; k++) for (let i = 0; i < n; i++) { const p = (q: number, [r, h]: [number, number]) => { const t = (q / n) * Math.PI - Math.PI / 2; return at(u0 + Math.sin(t) * r, h, Math.cos(t) * r); }, m = (i + 0.5) / n; this.quad(p(i, rings[k]), p(i + 1, rings[k]), p(i + 1, rings[k + 1]), p(i, rings[k + 1]), col, 0.62 + 0.75 * (1 - m) ** 2 + 0.25 * m ** 4); } }
  slab(at: (u: number, v: number, w: number) => P3, u0: number, u1: number, v0: number, v1: number, w: number, col: number, s = 1, lit = 0) { this.quad(at(u0, v0, w), at(u1, v0, w), at(u1, v1, w), at(u0, v1, w), col, s, lit); }
}
const WALLS = [0x8d8478, 0x9a7a68, 0x7d8084, 0xa39a86, 0x86695c, 0x92908a], ROOFS = [0x53606e, 0x6b4c46, 0x4b5866, 0x5d5650];
/** One house: two walls and two roof slopes that can be seen, chimney, windows. Some have lost part of the roof */
function house(f: Far, a: number, r: number, w: number, d: number, h: number, seed: number, lights: number) {
  const H = (k: number) => hash(seed * 7.3 + k), turn = (H(1) - 0.5) * 1.5 + (H(2) < 0.3 ? 1.4 : 0), at = f.spot(a, r, turn, 1.5), side = Math.sin(turn) > 0 ? -1 : 1, wall = WALLS[Math.floor(H(3) * 6)], roof = ROOFS[Math.floor(H(4) * 4)], rh = w * (0.42 + H(5) * 0.3), W = w / 2, D = d / 2, moon = side < 0 ? 1.18 : 0.72, broke = H(6) < 0.17;
  f.quad(at(-W, 0, D), at(W, 0, D), at(W, h, D), at(-W, h, D), wall, 0.78); if (broke) { f.tri(at(-W, h, D), at(-W * 0.2, h, D), at(-W * 0.3, h + rh * 0.6, D), wall, 0.8); f.tri(at(W * 0.1, h, D), at(W, h, D), at(W * 0.35, h + rh * 0.42, D), wall, 0.75); } else f.tri(at(-W, h, D), at(W, h, D), at(0, h + rh, D), wall, 0.8);
  f.quad(at(side * W, 0, D), at(side * W, 0, -D), at(side * W, h, -D), at(side * W, h, D), wall, moon * 0.86);
  const o = 0.35, slope = (z0: number, z1: number, s: number, k: number) => f.quad(at(s * (W + o), h - 0.3, z0), at(s * (W + o), h - 0.3, z1), at(0, h + rh, z1), at(0, h + rh, z0), roof, k); for (const s of [-1, 1]) if (broke) { slope(-D * 0.1, -D - o, s, s === side ? moon * 1.1 : 0.9); for (let i = 0; i < 3; i++) { const z = D - i * D * 0.35; f.quad(at(s * W, h, z), at(s * W, h, z - 0.18), at(0, h + rh, z - 0.18), at(0, h + rh, z), 0x4a3f38, 0.8); } } else slope(D + o, -D - o, s, s === side ? moon * 1.16 : 0.95);
  if (H(7) < 0.75) { const x = side * W * 0.35, z = -D * (H(8) - 0.3), t = h + rh + 0.9; for (const [p, q, s] of [[-0.35, 0.35, 0.8]] as const) f.quad(at(x + p, h + rh * 0.4, z + 0.35), at(x + q, h + rh * 0.4, z + 0.35), at(x + q, t, z + 0.35), at(x + p, t, z + 0.35), 0x7a5a4c, s); f.quad(at(x + side * 0.35, h + rh * 0.4, z + 0.35), at(x + side * 0.35, h + rh * 0.4, z - 0.35), at(x + side * 0.35, t, z - 0.35), at(x + side * 0.35, t, z + 0.35), 0x7a5a4c, moon); }
  if (!broke && H(9) < 0.6) f.slab(at, -0.42, 0.42, h + rh * 0.1, h + rh * 0.1 + 1.1, D + 0.06, H(10) < lights * 2 ? 0xffb765 : 0x2b3038, 0.8, H(10) < lights * 2 ? 0.8 : 0);
  if (!broke && w > 7) for (const z of [D * 0.3, -D * 0.5]) { const s = side, y = h + rh * 0.36, x = s * W * 0.62, on = H(z + 70) < lights * 2.4; f.quad(at(x + s * 0.5, y - 0.7, z + 0.7), at(x + s * 0.5, y - 0.7, z - 0.7), at(x + s * 0.5, y + 0.8, z - 0.7), at(x + s * 0.5, y + 0.8, z + 0.7), wall, moon); f.tri(at(x + s * 0.5, y + 0.8, z + 0.9), at(x + s * 0.5, y + 0.8, z - 0.9), at(x + s * 0.5, y + 1.6, z), roof, moon); f.quad(at(x + s * 0.56, y - 0.35, z + 0.35), at(x + s * 0.56, y - 0.35, z - 0.35), at(x + s * 0.56, y + 0.6, z - 0.35), at(x + s * 0.56, y + 0.6, z + 0.35), on ? 0xffb765 : 0x2b3038, 0.8, on ? 0.9 : 0); }
  const n = Math.max(2, Math.round(w / 1.9)), rows = Math.max(1, Math.floor((h - 1.4) / 2.4)); for (let k = 0; k < rows; k++) for (let i = 0; i < n; i++) { const on = !broke && H(20 + k * 9 + i) < lights, y = 1.9 + k * 2.4, x = -W + (i + 0.5) * (w / n); if (!on && H(60 + k * 9 + i) > 0.42) continue; f.slab(at, x - 0.36, x + 0.36, y, y + 1.15, D + 0.06, on ? 0xffb765 : 0x2b3038, 0.8, on ? 0.55 + 0.45 * H(i + 90) : 0); }
}
function skyline(): THREE.Mesh {
  const f = new Far(), H = hash, hz = (r: number) => clamp(0.3 + (r - 80) / 170, 0, 0.86);
  // land: farther strips first, each rougher along the top than the last
  for (const [r, c, amp, k] of [[205, 0x6a7a80, 9, 0.88], [176, 0x5d6d70, 5, 0.78]] as const) { f.haze = k; const n = 90, y = (i: number) => { const a = 1.7 - (i / n) * 3.2; return land(a, 158) * (r / 158) * 0.86 + amp * (0.7 + 0.8 * Math.sin(a * 5 + r) * Math.sin(a * 11.3 + 2) + 0.5 * (H(i + r) - 0.5)); }; for (let i = 0; i < n; i++) { const p = (j: number, h: number): P3 => { const [x, z] = dir(1.7 - (j / n) * 3.2); return [x * r, h, EYE + z * r]; }; f.quad(p(i, -6), p(i + 1, -6), p(i + 1, y(i + 1)), p(i, y(i)), c, 0.95 + 0.25 * (y(i) - y(i + 1)) / amp); } }
  { const n = 64, R = [72, 88, 104, 120, 138, 158]; for (let j = R.length - 2; j >= 0; j--) for (let i = 0; i < n; i++) { const A = (q: number) => 1.75 - (q / n) * 3.4, p = (q: number, r: number): P3 => { const [x, z] = dir(A(q)); return [x * r, land(A(q), r) - (r === 72 ? 4 : 0), EYE + z * r]; }; f.haze = hz((R[j] + R[j + 1]) / 2); f.quad(p(i, R[j]), p(i + 1, R[j]), p(i + 1, R[j + 1]), p(i, R[j + 1]), H(i * 3 + j) < 0.5 ? 0x566456 : 0x5c6250, 0.72 + H(i + j * 31) * 0.24); } }
  // the town: rows of houses up the slopes, woods where nobody built
  const built = (a: number) => 0.92 * bump(a, 0.62, 0.42) + 0.8 * bump(a, -0.45, 0.36) + 0.35, GAP: [number, number][] = [[0.14, 0.035], [0.405, 0.03], [-0.36, 0.045]]; let q = 0;
  for (const r of [152, 134, 118, 103, 90, 80]) { f.haze = hz(r); for (let a = 1.6 - H(r) * 0.05; a > -1.35; ) { q++; const w = 5.2 + H(q * 1.3) * 4.4, step = (w * (0.86 + H(q + 3) * 0.5)) / r; if (GAP.some(([c, g]) => Math.abs(a - c) < g + 2.4 / r) && r < 119) { a -= step; continue; } if (H(q * 2.1) < built(a)) house(f, a, r + (H(q + 8) - 0.5) * 7, w, 5 + H(q + 4) * 4, 3.6 + H(q * 0.7) ** 2 * 6.4, q, r > 125 ? 0.1 : 0.16); else for (let k = 0; k < 3; k++) wood(f, a - (k / 3) * step, r + (H(q + k) - 0.5) * 9, q * 3 + k); a -= step; } for (let k = 0; k < 26; k++) { q++; const a = 1.6 - H(q * 3.7) * 2.95; wood(f, a, r - 5, q); } }
  const BR = 0x7c5b4e, ST = 0x8b8a86, IR = 0x4c565c;
  { // the tall tower: stages, openings where light stands, a steep roof
    f.haze = 0.47; const at0 = f.spot(0.405, 104, 0.5, 2), at = (u: number, v: number, w: number) => at0(u * 0.78, v * 0.78, w * 0.78), box = (w: number, y0: number, y1: number, c: number) => { f.quad(at(-w, y0, w), at(w, y0, w), at(w, y1, w), at(-w, y1, w), c, 0.8); f.quad(at(-w, y0, w), at(-w, y0, -w), at(-w, y1, -w), at(-w, y1, w), c, 1.12); }; box(2.6, 0, 12, ST); box(2.85, 11.6, 12.3, ST); box(2.3, 12.3, 17, ST); box(2.6, 16.8, 17.5, ST); for (const x of [-0.9, 0.9]) f.slab(at, x - 0.5, x + 0.5, 13.4, 16, 2.36, 0xffb765, 0.7, x < 0 ? 0.75 : 0.25); f.slab(at, -0.45, 0.45, 7.2, 9, 2.66, 0x2b3038, 0.7);
    for (const [u, w, s] of [[-1, 1, 0.85], [1, 1, 0.7]] as const) f.tri(at(-2.5, 17.5, 2.5 * w), at(2.5, 17.5, 2.5 * w), at(0, 27, 0), 0x53606e, s * (u < 0 ? 1 : 1)); f.tri(at(-2.5, 17.5, 2.5), at(-2.5, 17.5, -2.5), at(0, 27, 0), 0x53606e, 1.3); f.round((x, y, z) => at(x, y + 27, z), [[0.05, -0.4], [0.4, 0.1], [0.05, 0.6]], 0xb99a5a, 4); }
  { // gasometer: a drum half full inside its frame of columns
    f.haze = 0.5; const at = f.spot(0.14, 106, 0, 1.5), R = 7.6; f.round(at, [[R - 0.6, 0], [R - 0.6, 8.4], [R - 2, 9.6], [0.2, 10.2]], 0x6f7f80, 9); const N = 12; for (let i = 0; i < N; i++) { const t = (i / N) * 6.283 + 0.2, x = Math.sin(t) * R, z = Math.cos(t) * R, t2 = ((i + 1) / N) * 6.283 + 0.2, x2 = Math.sin(t2) * R, z2 = Math.cos(t2) * R; f.quad(at(x - 0.17, 0, z), at(x + 0.17, 0, z), at(x + 0.17, 14, z), at(x - 0.17, 14, z), IR, 0.9); for (const y of [7, 13.7]) f.quad(at(x, y, z), at(x2, y, z2), at(x2, y + 0.36, z2), at(x, y + 0.36, z), IR, 1); f.quad(at(x, 7, z), at(x + 0.12, 7, z), at(x2 + 0.12, 13.7, z2), at(x2, 13.7, z2), IR, 0.8); } }
  { // works on the right-hand hill: three stacks over sheds with saw-tooth roofs, a little smoke
    f.haze = 0.46; const at = f.spot(-0.36, 104, 0.15, 2); for (let i = 0; i < 4; i++) { const x = -9 + i * 5; f.quad(at(x, 0, 3), at(x + 5, 0, 3), at(x + 5, 5, 3), at(x, 5, 3), BR, 0.8); f.tri(at(x, 5, 3), at(x + 5, 5, 3), at(x, 7.6, 3), BR, 0.84); f.quad(at(x, 7.6, 3), at(x + 5, 5, 3), at(x + 5, 5, -6), at(x, 7.6, -6), 0x55606a, 1.1); if (i !== 2) for (const k of [0.9, 2.3, 3.7]) f.slab(at, x + k - 0.4, x + k + 0.5, 2, 3.8, 3.06, i === 1 ? 0xffa552 : 0x2b3038, 0.8, i === 1 ? 0.8 : 0); }
    for (const [x, h, w, s] of [[-6.5, 14.5, 0.85, 1], [-1.5, 17.5, 0.95, 0], [6.5, 12, 0.8, 1]] as const) { f.round((u, v, z) => at(u + x, v, z - 4), [[w, 0], [w * 0.72, h - 1.4], [w * 0.95, h - 1.1], [w * 0.95, h - 0.5], [w * 0.7, h - 0.3], [w * 0.66, h]], BR, 5); if (s) smoke(f, (u, v, z) => at(u + x, v + h, z - 4), x); } }
  { f.haze = 0.55; const at = f.spot(0.93, 112, 0.2, 2); for (const [x, h] of [[-3, 14], [3, 18]] as const) f.round((u, v, z) => at(u + x, v, z), [[1, 0], [0.66, h - 1], [0.9, h - 0.8], [0.72, h]], BR, 5); smoke(f, (u, v, z) => at(u + 3, v + 18, z), 4); }
  for (const [a, r, k] of [[0.57, 100, 0.95], [-0.7, 92, 1.1]] as const) { // water towers on legs
    f.haze = hz(r); const at0 = f.spot(a, r, 0.3, 1), at = (u: number, v: number, w: number) => at0(u * k, v * k, w * k); for (const x of [-2, 2]) for (const z of [-1.4, 1.4]) f.quad(at(x * 1.15 - 0.16, 0, z), at(x * 1.15 + 0.16, 0, z), at(x * 0.85 + 0.14, 8.4, z), at(x * 0.85 - 0.14, 8.4, z), IR, 0.85); for (const [y0, y1] of [[1, 4.6], [4.6, 8.2]]) for (const s of [-1, 1]) f.quad(at(-2 * s, y0, 1.4), at(-2 * s, y0 + 0.2, 1.4), at(2 * s, y1 + 0.2, 1.4), at(2 * s, y1, 1.4), IR, 0.8); f.round(at, [[0.5, 7.6], [2.7, 8.6], [2.8, 12.2], [3.1, 12.3], [0.1, 14.4]], 0x7b6a58, 7); }
  { // the viaduct over the valley
    f.haze = 0.5; const N = 9, a0 = 0.44, a1 = 0.18, y = land(0.44, 122) + 1.2, at = (i: number, h: number): P3 => { const a = a0 + ((a1 - a0) * i) / N, [x, z] = dir(a); return [x * 121, h, EYE + z * 121]; }, low = -2; for (let i = 0; i < N; i++) { const w = 0.17, c = 0x7d6c62, sp = y - 1.3; f.quad(at(i - w, low), at(i + w, low), at(i + w, y), at(i - w, y), c, 0.86); f.quad(at(i - w - 0.02, sp - 2), at(i - w + 0.06, sp - 2), at(i - w + 0.06, low), at(i - w - 0.02, low), c, 1.2); for (let k = 0; k < 6; k++) { const t0 = (k / 6) * Math.PI, t1 = ((k + 1) / 6) * Math.PI, p = (t: number): [number, number] => [i + 0.5 - Math.cos(t) * (0.5 - w), sp - 1.8 + Math.sin(t) * 1.8]; const [x0, h0] = p(t0), [x1, h1] = p(t1); f.quad(at(x0, h0), at(x1, h1), at(x1, y), at(x0, y), c, 0.84); } f.quad(at(i - 0.02, y), at(i + 1.02, y), at(i + 1.02, y + 0.7), at(i - 0.02, y + 0.7), 0x968a7e, 1.12); } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(f.P), 3)); g.setAttribute("tone", new THREE.BufferAttribute(new Uint8Array(f.C), 3, true)); g.setAttribute("look", new THREE.BufferAttribute(new Uint8Array(f.K), 4, true));
  const u = skyIs ?? { top: { value: new THREE.Color(0x0b1a2c) }, mid: { value: new THREE.Color(0x1d3b50) }, low: { value: new THREE.Color(0x47707a) }, stars: { value: 1 }, sun: { value: 0 }, uT: { value: 0 } };
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, fog: false, uniforms: u, vertexShader: `attribute vec3 tone; attribute vec4 look; varying vec3 vT; varying vec4 vL; varying vec3 vP; ${U} void main(){ vT=pow(tone,vec3(2.2)); vL=look; vec3 p=position; if(look.w<.999){ float k=p.y*.21; p.x+=(sin(uT*.35+k)+.5*sin(uT*.61+k*2.3))*(1.-look.w)*1.3; } vP=p; gl_Position=cameraPosition.y>20.?vec4(0.,0.,2.,1.):projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: `${U}varying vec3 vT; varying vec4 vL; varying vec3 vP;${AIR}
void main(){ vec3 d=normalize(vP-cameraPosition), far=air(vec3(d.x,max(d.y,.012),d.z)); vec3 near=mix(top,mid,.42)*(1.+.5*sun); float hz=clamp(vL.y*.92+.42*smoothstep(.07,-.01,d.y),0.,.97), lamps=clamp(stars*2.6,.12,1.);
  vec3 c=mix(near*(vT*2.2+.1)*pow(vL.x*2.1,1.35),far,hz); if(vL.z>0.) c=mix(c,vec3(1.,.55,.2)*(.55+.75*vL.z),lamps*(1.-hz*.45)*vL.z); float al=vL.w; if(al<.999) { c=far*1.05+vec3(.035,.045,.055); al*=al*.62; }
  gl_FragColor=vec4(c,al);\n#include <colorspace_fragment>\ngl_FragColor.rgb+=grit(gl_FragCoord.xy);\n}` })); m.renderOrder = -4; m.frustumCulled = false; m.matrixAutoUpdate = false; m.name = "skyline"; return m;
}
/** a tree far off: a ragged spire or a round crown on a stem */
function wood(f: Far, a: number, r: number, seed: number) { const H = (k: number) => hash(seed * 3.1 + k), at = f.spot(a, r, 0, 0.8), h = 4.5 + H(1) * 5; if (H(2) < 0.62) { const w = h * (0.15 + H(3) * 0.07); for (let k = 0; k < 3; k++) { const y = h * (0.1 + k * 0.26), q = w * (1 - k * 0.26), t = Math.min(h, y + h * 0.48), j = (H(k + 5) - 0.5) * w * 0.5; f.tri(at(-q, y - h * 0.03, 0), at(q + j, y - h * 0.05, 0), at(j * 0.3, t, 0), 0x3f5348, 0.72 + k * 0.1); f.tri(at(-q, y - h * 0.03, 0.05), at(-q * 0.35, y + h * 0.02, 0.05), at(j * 0.3, t, 0.05), 0x55695a, 1.05); } } else { const lump = (u: number, y: number, w: number, n: number, z: number, m: number) => { const c = at(u, y, z), p = (i: number): P3 => { const t = (i / n) * 6.283, q = (i % 2 ? 0.8 : 1.02) * (0.86 + 0.3 * H((i % n) + m)); return at(u + Math.sin(t) * w * q, y + Math.cos(t) * w * 0.92 * q, z); }; for (let k = 0; k < n; k++) f.tri(c, p(k), p(k + 1), 0x515a45, 0.7 + 0.36 * Math.max(0, -Math.sin((k / n) * 6.283 - 0.6))); }; lump(0, h * 0.62, h * 0.3, 11, 0, 11); lump(-h * 0.2, h * 0.5, h * 0.19, 7, 0.1, 31); lump(h * 0.21, h * 0.53, h * 0.17, 7, 0.1, 47); f.quad(at(-0.14, -0.4, 0), at(0.14, -0.4, 0), at(0.1, h * 0.4, 0), at(-0.1, h * 0.4, 0), 0x453d36, 0.7); } }
/** a thin plume that leans with the wind and spreads as it rises */
function smoke(f: Far, at: (u: number, v: number, w: number) => P3, seed: number) { const n = 8, L = 15, x = (k: number) => (k / n) ** 1.5 * 9 + Math.sin(k * 1.3 + seed) * 0.5, w = (k: number) => 0.55 + (k / n) * 3.4, al = (k: number) => 0.9 * (1 - k / n) ** 0.8 * Math.min(1, 0.7 + k); for (let k = 0; k < n; k++) for (const s of [-1, 1]) f.soft(at(x(k), (k / n) * L, 0), at(x(k + 1), ((k + 1) / n) * L, 0), at(x(k + 1) + s * w(k + 1), ((k + 1) / n) * L, 0), at(x(k) + s * w(k), (k / n) * L, 0), 0xffffff, [al(k), al(k + 1), 0, 0]); }

// ---------------------------------------------------------------- trees
/** Grown from code, so they cost no download. Leaves carry normals that point out of the crown, which keeps their light soft */
class Grow {
  P: number[] = []; N: number[] = []; C: number[] = []; I: number[] = []; private s = 1; constructor(private seed: number) {}
  r() { return hash(this.seed * 13.7 + this.s++ * 1.9); }
  v(p: P3, n: P3, c: P3): number { const l = Math.hypot(...n) || 1; this.P.push(...p); this.N.push((n[0] / l) * 127, (n[1] / l) * 127, (n[2] / l) * 127, 0); this.C.push(clamp(c[0], 0, 255), clamp(c[1], 0, 255), clamp(c[2], 0, 255), 255); return this.P.length / 3 - 1; }
  /** a tapering limb along points [x, y, z, radius] */
  limb(pts: [number, number, number, number][], n: number, c: P3) {
    const at = new THREE.Vector3(), u = new THREE.Vector3(), w = new THREE.Vector3(), ref = new THREE.Vector3(); let last = -1;
    pts.forEach((p, k) => { const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)]; at.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(); u.crossVectors(at, Math.abs(at.y) < 0.9 ? ref.set(0, 1, 0) : ref.set(1, 0, 0)).normalize(); w.crossVectors(at, u); const o = this.P.length / 3, bark = 0.82 + 0.3 * this.r(); for (let i = 0; i < n; i++) { const t = (i / n) * 6.283, x = u.x * Math.cos(t) + w.x * Math.sin(t), y = u.y * Math.cos(t) + w.y * Math.sin(t), z = u.z * Math.cos(t) + w.z * Math.sin(t), q = bark * (i % 2 ? 0.88 : 1.08) * (0.72 + 0.28 * Math.min(1, p[1] / 1.2)); this.v([p[0] + x * p[3], p[1] + y * p[3], p[2] + z * p[3]], [x, y, z], [c[0] * q, c[1] * q, c[2] * q]); } if (last >= 0) for (let i = 0; i < n; i++) { const j = (i + 1) % n; this.I.push(last + i, o + i, last + j, last + j, o + i, o + j); } last = o; });
  }
  geo(rough = 0.95) { const n = this.P.length / 3, g = new THREE.BufferGeometry(), M = new Uint8Array(n * 4); for (let i = 0; i < n; i++) M[i * 4] = rough * 255; g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(this.P), 3)); g.setAttribute("normal", new THREE.BufferAttribute(new Int8Array(this.N), 4, true)); g.setAttribute("color", new THREE.BufferAttribute(new Uint8Array(this.C), 4, true)); g.setAttribute("mat", new THREE.BufferAttribute(M, 4, true)); g.setIndex(this.I); return g; }
}
const BARK: P3 = [84, 71, 60];
/** a conifer: whorls of boughs that droop, each a ridge with two ragged sides hanging from it. full: 0 to 1, how closely they stand */
function fir(seed: number, h: number, R: number, full: number): THREE.BufferGeometry {
  const t = new Grow(seed), lean = (t.r() - 0.5) * 0.4, rows = Math.round(10 + full * 2); t.limb([[0, -0.3, 0, R * 0.14], [lean * 0.2, h * 0.3, 0, R * 0.085], [lean, h * 0.97, 0, 0.015]], 6, BARK);
  for (let i = 0; i < rows; i++) { const f = i / (rows - 1), y0 = h * (0.09 + 0.87 * f ** 0.9), r = R * ((1 - f) ** 0.85 * 0.96 + 0.06) * (1 + 0.15 * Math.sin(i * 2.4 + seed)), n = Math.max(3, Math.round((4.4 + full * 1) * (1 - f * 0.2))), a0 = t.r() * 6; for (let j = 0; j < n; j++) { if (t.r() > 0.72 + full * 0.28 + f) continue; const a = a0 + ((j + 0.5 * t.r()) / n) * 6.283, L = r * (0.72 + 0.46 * t.r()), c = Math.cos(a), s = Math.sin(a), w = Math.max(0.12, L * (0.26 + 0.1 * t.r())), drop = L * (0.62 - 0.34 * f) * (0.7 + 0.7 * t.r()), y = y0 + (t.r() - 0.5) * h * 0.075, g = 0.8 + 0.36 * t.r(), P = (k: number, q: number, hang: number): P3 => [lean * f + c * L * k - s * q, y + 0.13 * L * Math.sin(k * 2.2) - drop * k * k - hang, s * L * k + c * q];
      const finger = (o: number, turn: number, len: number, wide: number) => { // starts part of the way along the bough and leans off to one side
        const c2 = Math.cos(a + turn), s2 = Math.sin(a + turn), b = P(o, 0, 0), sag = len * (0.3 + 0.3 * (1 - f)), Q = (k: number, q: number, hang: number): P3 => [b[0] + c2 * len * k - s2 * q, b[1] + 0.06 * len * k - sag * k * k - hang, b[2] + s2 * len * k + c2 * q];
        const V = (k: number, q: number, hang: number, dn: boolean) => { const e = o + (1 - o) * k * 0.95, m = (0.4 + 0.6 * e) * g * (dn ? 0.55 : 1) * (0.8 + 0.25 * f); return t.v(Q(k, q, hang + (dn ? 0.012 : 0)), [c2 * 0.7 - s2 * q, dn ? -0.5 : 0.62, s2 * 0.7 + c2 * q], [72 * m, 104 * m, 86 * m]); };
        for (const dn of [false, true]) { const r0 = V(0, 0, 0, dn), r1 = V(0.55, 0, 0, dn), r2 = V(1, 0, 0, dn); for (const q of [1, -1]) { const j1 = 0.75 + 0.6 * t.r(), e0 = V(0.34, q * wide * j1, wide * 0.9, dn), e1 = V(0.74, q * wide * 0.72 * j1, wide * 0.8, dn); for (const [x, y1, z] of [[r0, r1, e0], [r1, e1, e0], [r1, r2, e1]]) if (q > 0 !== dn) t.I.push(x, z, y1); else t.I.push(x, y1, z); } } };
      if (L < 0.75) finger(0.05, 0, L, w * 0.8); else { finger(0.06, 0, L * 0.94, w * 0.5); if (L > 1.05 || t.r() < 0.5) finger(0.3, 0.42 + 0.2 * t.r(), L * 0.55, w * 0.42); if (L > 1.05) finger(0.36, -0.42 - 0.2 * t.r(), L * 0.5, w * 0.42); } } }
  return t.geo();
}
/** a broad tree. leaves: how many sprays hang on it, none in the cold months */
function broad(seed: number, h: number, R: number, leaves: number, tone: P3): THREE.BufferGeometry {
  const t = new Grow(seed), tips: P3[] = [], inner: P3[] = []; t.limb([[0, -0.3, 0, 0.36], [0.02, 0.25, 0, 0.24], [0.06, h * 0.32, 0.03, 0.17], [-0.05, h * 0.58, 0.05, 0.1], [0.08, h * 0.88, -0.03, 0.015]], 7, BARK); tips.push([0.08, h * 0.88, 0], [0, h * 0.74, 0]);
  for (let i = 0; i < 7; i++) { const a = i * 2.4 + t.r(), y0 = h * (0.27 + 0.075 * i), L = R * (1 - 0.085 * i) * (0.85 + 0.3 * t.r()), c = Math.cos(a), s = Math.sin(a), k = (0.5 + 0.09 * i) * (0.9 + 0.3 * t.r()), p: [number, number, number, number][] = [[0.04, y0, 0.02, 0.1 - i * 0.007], [c * L * 0.4, y0 + L * 0.24 * k, s * L * 0.4, 0.065], [c * L * 0.74 - s * 0.15, y0 + L * 0.66 * k, s * L * 0.74 + c * 0.15, 0.035], [c * L, y0 + L * 1.02 * k, s * L, 0.008]]; t.limb(p, 5, BARK); tips.push([p[3][0], p[3][1], p[3][2]]); inner.push([p[2][0], p[2][1], p[2][2]]);
    for (let j = 0; j < 4; j++) { const b = p[1 + (j >> 1)], e = p[2 + (j >> 1)], q = 0.2 + 0.6 * t.r(), x = b[0] + (e[0] - b[0]) * q, y = b[1] + (e[1] - b[1]) * q, z = b[2] + (e[2] - b[2]) * q, d = a + (j % 2 ? 1 : -1) * (0.5 + 0.6 * t.r()), l = L * (0.36 + 0.22 * t.r()), end: P3 = [x + Math.cos(d) * l, y + l * (0.45 + 0.5 * t.r()), z + Math.sin(d) * l]; t.limb([[x, y, z, 0.03], [(x + end[0]) / 2, (y + end[1]) / 2 - 0.05, (z + end[2]) / 2, 0.018], [...end, 0.005]], 3, BARK); tips.push(end); if (!leaves) for (let m = 0; m < 3; m++) { const u = 0.3 + 0.3 * m, X = x + (end[0] - x) * u, Y = y + (end[1] - y) * u, Z = z + (end[2] - z) * u, v = d + (m % 2 ? 0.9 : -0.9) + (t.r() - 0.5), g = l * (0.4 + 0.3 * t.r()); t.limb([[X, Y, Z, 0.013], [X + Math.cos(v) * g, Y + g * (0.4 + 0.7 * t.r()), Z + Math.sin(v) * g, 0.003]], 3, BARK); } } }
  const mid: P3 = [0, h * 0.6, 0]; for (let i = 0; i < leaves; i++) { const p = tips[i % tips.length], u = t.r() * 6.283, v = t.r() * 1.9 - 0.75, rr = R * 0.34 * (0.35 + 0.75 * t.r()), c: P3 = [p[0] + Math.cos(u) * rr, p[1] + v * rr * 0.75, p[2] + Math.sin(u) * rr], o: P3 = [c[0] - mid[0], (c[1] - mid[1]) * 1.1 + 0.35, c[2] - mid[2]], ol = Math.hypot(...o), deep = clamp(ol / (R * 1.15)), g = (0.42 + 0.62 * deep) * (0.8 + 0.4 * t.r()) * (0.78 + 0.3 * clamp((c[1] - h * 0.35) / (h * 0.5))), col: P3 = [tone[0] * g * (1 + 0.35 * (t.r() - 0.4)), tone[1] * g, tone[2] * g], s = 0.17 + 0.13 * t.r(), a1 = t.r() * 6.283, e1: P3 = [Math.cos(a1), (t.r() - 0.5) * 0.9, Math.sin(a1)], a2 = a1 + 1.2 + t.r(), e2: P3 = [Math.cos(a2) * 0.6, 0.5 + 0.5 * t.r(), Math.sin(a2) * 0.6], K = (x: number, y: number): P3 => [c[0] + (e1[0] * x + e2[0] * y) * s, c[1] + (e1[1] * x + e2[1] * y) * s, c[2] + (e1[2] * x + e2[2] * y) * s]; const q = [K(-1.05, -0.15), K(0.1, -0.55), K(1.1, 0.15), K(-0.1, 0.55)].map((x) => t.v(x, o, col)); for (const [x, y, z] of [[0, 1, 2], [0, 2, 3]]) t.I.push(q[x], q[y], q[z], q[x], q[z], q[y]); }
  return t.geo();
}
/** height of the yard's own ground at the sides and past the wall */
const lie = (x: number, z: number) => { const e = Math.max(Math.abs(x) - 12.5, -z - 41); return z > -7 || e < 4 ? 0 : Math.min(3.4, (e - 4) * 0.16) * Math.min(1, (-7 - z) / 4); };
/** three wires between two poles, sagging, thin enough to be one flat strip each way */
function wires(b: Build, x0: number, x1: number, z: number, r = 0.012) { const g = new Grow(3), n = 9; for (const [y, w] of [[7.06, -0.62], [7.06, 0.62], [6.62, -0.62], [6.62, 0.3]]) g.limb(Array.from({ length: n + 1 }, (_, i) => { const k = i / n; return [x0 + 0.13 + (x1 - x0) * k, y - 0.62 * 4 * k * (1 - k) * (1 + w * 0.12), z + w, r]; }), 3, [40, 44, 46]); b.geo(g.geo(0.8), 0, 0, 0); }

let line: THREE.Mesh | null = null;
/** trees, wall, wires and the dark town behind it all. Too far off for shadows. The town is a mesh of its own, since it is lit and hazed by the sky: it hangs on the mesh this builds */
export function backdrop(b: Build, guild: boolean) {
  b.at(); const firs = [fir(1, 8.8, 1.9, 1), fir(2, 7.6, 1.45, 0.45), fir(3, 9.8, 1.75, 0.75)], elm = broad(4, 6.6, 2.3, 215, [126, 112, 62]), rust = broad(5, 5.8, 2.1, 190, [142, 92, 56]), bare = broad(6, 6.8, 2.3, 0, BARK), T = { a: firs[0], b: firs[1], c: firs[2], e: elm, r: rust, o: bare };
  for (const [k, x, z, s] of [["c", -17.6, -6.6, 1.05], ["b", -20.4, -8.6, 1.1], ["a", -23.6, -7.4, 1.2], ["o", -15.6, -11.4, 1], ["a", -19, -14, 1.05], ["e", -16.6, -20.6, 1.1], ["c", -21.4, -20, 1.15], ["b", -17.4, -27, 1.2], ["r", -16.2, -34, 1.1], ["a", -20.6, -34.6, 1.25], ["o", 15.9, -8.4, 1.05], ["c", 19.4, -7.6, 1.1], ["b", 22.6, -10.4, 1.2], ["e", 17, -14.8, 1.15], ["a", 21, -19, 1.2], ["r", 16.6, -25, 1.05], ["c", 20.2, -29, 1.15], ["o", 16.4, -36.6, 1.1], ["b", 20.8, -39, 1.2], ["o", -9.4, -49.4, 1.05], ["c", -14.2, -52, 1.2], ["e", 8.4, -50.6, 1.1], ["a", 13.4, -53, 1.25]] as [keyof typeof T, number, number, number][]) b.geo(T[k], x, lie(x, z) - 0.1, z, x * 1.7 + z, s);
  for (const g of Object.values(T)) spare.push(g);
  // the boundary, one bay lost to a fallen tree and mended with boards
  for (let i = -7; i <= 7; i++) { const x = i * 4 + 2; if (guild && Math.abs(x) < 8) continue; b.put("far_wall", x, lie(x, -46.4), -46.4, 0, 1); }
  for (const x of [-23, -8.6, 13.4, 30]) b.put("far_pole", x, 0, -9.9, 0.03 * Math.sin(x)); wires(b, -23, -8.6, -9.9); wires(b, -8.6, 13.4, -9.9); wires(b, 13.4, 30, -9.9); wires(b, -45, -23, -9.9);
  b.put("far_gantry", 8.9, 0, -6.35); b.lamp(9.32, 4.7, -7.8, 0.42, 0x58e08a, 0.6).lamp(9.32, 5.2, -4.9, 0.42, 0xff5038, 0.6);
  if (guild) { b.put("guildhall", 0, 0.1, -49.5, 0, 1.15); b.lamp(0, 11.3, -48, 2.2, 0xffb45a, 0.6).lamp(-4, 2.4, -44, 2.4, 0xffc478, 0.5, 5).lamp(4, 2.4, -44, 2.4, 0xffc478, 0.5, 5); }
  const make = b.mesh.bind(b); b.mesh = (...a) => { const m = make(...a); for (const g of spare.splice(0)) g.dispose(); if (m) { if (line && (line.material as THREE.ShaderMaterial).uniforms !== skyIs) line = null; m.add((line ??= skyline())); } return m; };
}
const spare: THREE.BufferGeometry[] = [];
