/** How Lord gear shines: runes drawn in code, light that runs along the plates, stone, bark and bronze worked out in the shader, and a cape that moves by itself.
 *  One extra program, used only while someone wears a Lord set. Nothing here is written per frame but a few numbers. */
import * as THREE from "three";
import type { KitMaterialOpts } from "./pack";
import { kitMaterial } from "./pack";

export const LORD_SETS = ["ember", "tide", "thorn", "storm", "dawn", "hollow"] as const;
export type LordSet = (typeof LORD_SETS)[number];
/** hue: the light in the runes. core: its hottest part. ground: the light it throws on the street, kept clear of every color that warns. base, trim, under: metal, edges, cloth beneath */
export interface Tone { hue: number; core: number; ground: number; base: number; trim: number; under: number; cape: number; ring: number }
export const TONES: Record<LordSet, Tone> = {
  ember: { hue: 0xff6a18, core: 0xffd890, ground: 0xc8b4a6, base: 0x2b282c, trim: 0x6a5f60, under: 0x1c1715, cape: 0x2a1614, ring: 0xffb070 },
  tide: { hue: 0x1fd8d6, core: 0xc8fff4, ground: 0x2a9cc0, base: 0x3f7f6c, trim: 0xb98f4e, under: 0x10282c, cape: 0x0e3f4c, ring: 0x35d0c8 },
  thorn: { hue: 0x9ff02c, core: 0xf0ffb0, ground: 0x3f9a68, base: 0x54402c, trim: 0xe0d2aa, under: 0x1e2416, cape: 0x26361a, ring: 0x58c878 },
  storm: { hue: 0x8a66ff, core: 0xe8e0ff, ground: 0x7a6ae8, base: 0x4c5670, trim: 0xb4bed4, under: 0x171a28, cape: 0x1c1c3c, ring: 0x9a86ff },
  dawn: { hue: 0xffc84a, core: 0xfff6d8, ground: 0xf0e4c8, base: 0xf0e8d8, trim: 0xe0a83c, under: 0x5a4630, cape: 0xf4ecdc, ring: 0xffe28a },
  hollow: { hue: 0x9fdcff, core: 0xf4fcff, ground: 0xa4cfe4, base: 0x1d1f26, trim: 0xd8cfb8, under: 0x08090c, cape: 0x101218, ring: 0xbfe8ff },
};
export const setOf = (id: string | undefined): LordSet | "" => { const s = /^(?:lord|gun|bell|tram)_(\w+)$/.exec(id ?? "")?.[1] as LordSet | undefined; return s && LORD_SETS.includes(s) ? s : ""; };
/** What a surface is, beside the KINDs of art/peoplelib.py: the set's own plate, cape, runes, steady light, fire */
export const PLATE = 20, CAPE = 21, RUNE = 22, LIGHT = 23, FIRE = 24, SIDE = 25;

/** Numbers every Lord material reads. still: reduced effects, nothing pulses, runs or flickers. lit: 1, less when many foes are near. cape: how far the hem is pushed back and aside, how hard the wind pulls, how fast the person turns */
export const lordU = { uLive: { value: 1 }, uLit: { value: 1 }, uSway: { value: new THREE.Vector4() }, uNow: { value: 0 }, /** 0 to 1 while someone arrives: light climbs from the feet */ uRise: { value: 1 } };

// ------------------------------------------------------------------ runes
const CW = 32, CH = 48, N = 16;
let runes: THREE.DataTexture | null = null;
/** Sixteen signs for each set, each set with its own hand: staves, waves, barbs, bolts, rays and broken moons. Red is the line, green the light round it */
export function runeTexture(): THREE.DataTexture {
  if (runes) return runes; const W = CW * N, H = CH * 6, d = new Uint8Array(W * H * 2); let q = 9; const R = () => (q = (q * 16807) % 2147483647) / 2147483647, I = (n: number) => Math.floor(R() * n);
  for (let s = 0; s < 6; s++) for (let g = 0; g < N; g++) {
    const L: number[][] = [], line = (x0: number, y0: number, x1: number, y1: number) => L.push([x0, y0, x1, y1]), arc = (x: number, y: number, r: number, a0: number, a1: number) => { const n = 8; for (let i = 0; i < n; i++) { const a = a0 + ((a1 - a0) * i) / n, b = a0 + ((a1 - a0) * (i + 1)) / n; line(x + Math.cos(a) * r, y + Math.sin(a) * r, x + Math.cos(b) * r, y + Math.sin(b) * r); } };
    if (s === 0) { const x = R() < 0.5 ? 9 : 16; line(x, 7, x, 41); for (let i = 0; i < 2 + I(2); i++) { const y = 9 + I(4) * 8, k = R() < 0.5 ? -1 : 1; line(x, y, x === 16 && k < 0 ? 7 : 25, y + (R() < 0.5 ? 8 : -6) * (R() < 0.7 ? 1 : 0)); } if (R() < 0.5) line(25, 10 + I(3) * 6, 25, 36); }
    if (s === 1) { const n = 1 + I(3); for (let i = 0; i < n; i++) { const y = 14 + i * 10; arc(10.500, y, 5.500, Math.PI, Math.PI * 2); arc(21.500, y, 5.500, Math.PI, 0); } if (R() < 0.6) arc(16, 38, 3.5, 0, 6.3); if (n < 3) line(16, 6, 16, 14 + n * 9); }
    if (s === 2) { line(16, 6, 13 + I(6), 42); for (let i = 0; i < 3; i++) { const y = 11 + i * 10 + I(3), k = (i + g) % 2 ? 1 : -1; line(16, y + 5, 16 + k * 9, y - 1); line(16 + k * 9, y - 1, 16 + k * 7, y - 6); } }
    if (s === 3) { const x = [8 + I(5), 22 - I(4), 9 + I(5), 23 - I(5)]; line(x[1], 6, x[0], 20); line(x[0], 20, x[3], 23); line(x[3], 23, x[2], 42); if (R() < 0.6) line(6, 32, 15, 29); if (R() < 0.5) line(20, 38, 27, 33); }
    if (s === 4) { const y = 24, n = 3 + I(4), a0 = R() * 3; arc(16, y, 4.500, 0, 6.3); for (let i = 0; i < n; i++) { const a = a0 + (i / n) * 6.283; line(16 + Math.cos(a) * 7.5, y + Math.sin(a) * 8.5, 16 + Math.cos(a) * 12, y + Math.sin(a) * 16); } }
    if (s === 5) { const a = R() * 6.3; arc(16, 22, 9.500, a, a + 3.6 + R()); arc(16, 22, 4.500, a + 2, a + 4.5); line(16, 34, 16, 42); if (R() < 0.6) line(11, 38, 21, 38); }
    for (let y = 0; y < CH; y++) for (let x = 0; x < CW; x++) { let m = 99; for (const [a, b, c, e] of L) { const ux = c - a, uy = e - b, t = Math.max(0, Math.min(1, ((x + 0.5 - a) * ux + (y + 0.5 - b) * uy) / (ux * ux + uy * uy || 1))), f = Math.hypot(x + 0.5 - a - ux * t, y + 0.5 - b - uy * t); if (f < m) m = f; } const i = ((s * CH + y) * W + g * CW + x) * 2; d[i] = 255 * Math.max(0, Math.min(1, 2.7 - m)); d[i + 1] = 255 * Math.exp(-m / 4.2); }
  }
  const t = new THREE.DataTexture(d, W, H, THREE.RGFormat, THREE.UnsignedByteType); t.wrapS = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return (runes = t);
}
const lin = (h: number) => new THREE.Color(h);
const own = new Map<string, Record<string, THREE.IUniform>>();
/** the numbers of one set, shared by everything of that set */
const setU = (s: LordSet) => { let u = own.get(s); if (!u) own.set(s, (u = { uSet: { value: LORD_SETS.indexOf(s) }, uHue: { value: lin(TONES[s].hue) }, uCore: { value: lin(TONES[s].core) }, uRunes: { value: runeTexture() }, ...lordU })); return u; };

const PARS = /* glsl */ `
uniform int uSet; uniform vec3 uHue; uniform vec3 uCore; uniform sampler2D uRunes; uniform float uLive; uniform float uLit; uniform float uRise; uniform float uNow;
varying vec2 vLuv; flat varying int vLk;
float lGlow = 0.0, lHot = 0.0;
/** a slow swell that starts at the heart and runs outward */
float lWave(float d) { float w = 0.5 + 0.5 * sin(uNow * 2.1 - d * 5.5); return mix(0.8, 0.5 + 0.7 * w * w + 0.12 * sin(uNow * 5.3 + d * 11.0), uLive); }
float lCrack(vec3 p, float w) { return 1.0 - smoothstep(0.0, w, abs(LN(p) - 0.5)); }
/** the plate of each set: adds color to c and light to lGlow */
void lPlate(inout vec3 c, vec3 p, float edge) {
  float big = LN(p * 5.0 + 7.0), fine = LN(p * 46.0);
  if (uSet == 0) { // black iron with a skin of slag, split where it is hottest
    float heat = smoothstep(0.42, 0.72, big), a = (1.0 - smoothstep(0.0, 0.04, abs(LN(p * 14.0) * 0.66 + LN(p * 33.0) * 0.34 - 0.5))) * heat; c *= 0.7 + 0.6 * fine; c = mix(c, c * vec3(1.7, 0.9, 0.7), heat * 0.6); lGlow += a * 1.5 * mix(1.0, 0.65 + 0.5 * sin(uNow * 1.7 + big * 14.0), uLive); lHot += a * a * 0.7;
  } else if (uSet == 1) { // bronze gone green, wet, with light moving over it as it does under water
    float g = smoothstep(0.35, 0.7, LN(p * vec3(11.0, 5.0, 11.0)) * 0.7 + fine * 0.3); c = mix(vec3(0.20, 0.115, 0.045), c, g); c *= 0.8 + 0.35 * fine; float t = uNow * 0.5 * uLive; float k = lCrack(p * 9.0 + vec3(t, -t * 1.6, t * 0.7) + LN(p * 6.0 - t) * 0.8, 0.09); lGlow += k * 0.26;
  } else if (uSet == 2) { // bark in long plates, with sap in the splits
    float g = LN(vec3(p.x * 34.0, p.y * 7.0, p.z * 34.0)), s = lCrack(vec3(p.x * 13.0, p.y * 3.4, p.z * 13.0) + big, 0.05); c *= 0.45 + 1.0 * g; c = mix(c, vec3(0.05, 0.085, 0.02), smoothstep(0.6, 0.75, big) * 0.7); lGlow += s * smoothstep(0.38, 0.6, big) * 0.95; c *= 1.0 - s * 0.6;
  } else if (uSet == 3) { // slate in thin leaves. Now and then a bolt runs through it
    float l = LN(vec3(p.x * 6.0, p.y * 60.0 + p.x * 20.0, p.z * 6.0)); c *= 0.72 + 0.5 * l; float n = floor(uNow * 7.0), on = step(0.55, fract(sin(n * 12.9) * 437.5)) * uLive; float b = lCrack(p * 7.0 + vec3(n * 3.1, n * 1.7, 0.0) + LN(p * 24.0) * 0.45, 0.028); lGlow += b * (0.18 + 1.6 * on); lHot += b * on * 0.8;
  } else if (uSet == 4) { // white enamel with thin gold drawn in it
    float g = lCrack(p * 8.0 + vec3(0.0, LN(p * 5.0) * 1.5, 0.0), 0.022); c = mix(c * (0.94 + 0.1 * big), vec3(0.62, 0.34, 0.06), g * 0.9); lGlow += g * 0.3 + 0.025;
  } else { // black glass over nothing
    c *= 0.6 + 0.7 * fine; float m = LN(p * 6.0 - vec3(0.0, uNow * 0.35 * uLive, 0.0)); lGlow += smoothstep(0.62, 0.9, m) * 0.28;
  }
}
/** signs in a row. uv: x in signs, y across the band */
vec2 lRune(vec2 uv) { float x = uv.x * 0.0625, y = clamp(uv.y, 0.02, 0.98); return texture2D(uRunes, vec2(x, (float(uSet) + 1.0 - y) / 6.0)).rg; }
`;
const LOOK = /* glsl */ `
{
  float hd = length(vRest - vec3(0.0, 1.25, 0.1));
  if (vLk == 20) lPlate(diffuseColor.rgb, vRest, 0.0);
  else if (vLk == 25) { lPlate(diffuseColor.rgb, vRest, 0.0); if (vLuv.y > 0.0 && vLuv.y < 1.0) { vec2 r = lRune(vLuv); lGlow = lGlow * 0.3 + (r.x * 1.5 + r.y * 0.4) * lWave(hd * 3.0); lHot += r.x * 0.35; } }
  else if (vLk == 22) { vec2 r = lRune(vLuv); float run = mix(0.0, smoothstep(0.86, 1.0, sin(uNow * 1.6 - hd * 3.4 + vLuv.x * 0.25)), uLive); diffuseColor.rgb *= 0.55 - 0.35 * r.x; lGlow += (r.x * 1.5 + r.y * 0.34) * (lWave(hd) + run * 0.9); lHot += r.x * (0.28 + run * 0.7); }
  else if (vLk == 23) { float fc = saturate(dot(normalize(vRest - vec3(0.0, vRest.y, 0.0)), vec3(0.0, 0.0, 1.0)) * 0.2 + 0.8), n = LN(vRest * 60.0); lGlow += (0.62 + 0.4 * n) * lWave(hd) * fc; lHot += 0.12 + 0.3 * n; diffuseColor.rgb *= 0.5; }
  else if (vLk == 24) { // fire that climbs and tears away at the top
    float t = uNow * 2.6 * mix(0.25, 1.0, uLive), h = vLuv.y, n = LN(vec3(vRest.x * 26.0, vRest.y * 13.0 - t * 1.7, vRest.z * 26.0)) * 0.65 + LN(vec3(vRest.x * 52.0, vRest.y * 25.0 - t * 3.0, vRest.z * 52.0)) * 0.35; if (n < h * 0.92 - 0.12) discard; float e = smoothstep(0.0, 0.34, n - h * 0.92 + 0.12); diffuseColor.rgb = vec3(0.0); float I = smoothstep(0.22, 0.8, n + 0.02); lGlow += (0.1 + 0.72 * I * I) * (0.4 + 0.6 * e); lHot += I * I * I * e * 0.75; }
  else if (vLk == 21) {
    float u = vLuv.x, v = vLuv.y, side = min(u, 1.0 - u), n = LN(vec3(u * 13.0, v * 5.0, 2.0)), rag = LN(vec3(u * 21.0, v * 2.0, 5.0)) * 0.7 + LN(vec3(u * 60.0, v * 9.0, 1.0)) * 0.3; vec3 c = diffuseColor.rgb; c *= 0.72 + 0.5 * n;
    if (uSet == 0) { float e = v - (0.80 + 0.3 * rag); if (e > 0.0) discard; float burn = smoothstep(-0.16, 0.0, e); c = mix(c, vec3(0.012), smoothstep(-0.4, -0.08, e)); lGlow += burn * burn * (1.0 + 0.7 * sin(uNow * 4.0 * uLive + u * 30.0)) * 1.1 + smoothstep(0.66, 0.8, LN(vec3(u * 50.0, v * 60.0 - uNow * 0.7 * uLive, 3.0))) * 0.5 * v; lHot += burn * burn * burn * 0.7; }
    else if (uSet == 1) { if (v > 0.93 + 0.07 * sin(u * 25.0)) discard; float t = uNow * 0.55 * uLive, w = 1.0 - smoothstep(0.0, 0.07, abs(LN(vec3(u * 7.0 + t * 0.3, v * 9.0 - t, t * 0.6)) - 0.5)); c = mix(c, c * vec3(0.5, 1.5, 1.6), v); lGlow += w * (0.12 + 0.5 * v) + smoothstep(0.86, 0.95, v) * 0.5; }
    else if (uSet == 2) { vec2 g = vec2(u * 11.0 + floor(v * 13.0) * 0.5, v * 13.0), f = fract(g) - vec2(0.5, 0.0); float leaf = length(vec2(f.x * 1.25, f.y * 0.9)); float id = fract(sin(dot(floor(g), vec2(12.98, 78.2))) * 43758.5); if (v > 0.82 && leaf > 0.62 - (v - 0.82) * 1.4) discard; c *= (0.55 + 0.9 * id) * (0.5 + 0.8 * smoothstep(0.85, 0.2, leaf)); float vein = (1.0 - smoothstep(0.0, 0.07, abs(f.x))) * step(f.y, 0.75); lGlow += vein * (0.12 + 0.75 * step(0.72, id)) * (0.3 + v); }
    else if (uSet == 3) { if (v > 0.9 + 0.1 * abs(fract(u * 5.0) - 0.5) * 2.0) discard; float k = floor(uNow * 6.0), on = step(0.5, fract(sin(k * 7.7) * 231.3)) * uLive, x = u + (LN(vec3(v * 6.0, k * 2.3, 1.0)) - 0.5) * 0.55 + (LN(vec3(v * 24.0, k, 4.0)) - 0.5) * 0.12; float b = 1.0 - smoothstep(0.0, 0.016, abs(x - 0.5)), b2 = 1.0 - smoothstep(0.0, 0.011, abs(x + v * 0.25 - 0.68)) * 1.0; lGlow += (b + b2 * step(0.3, v)) * (0.3 + 1.5 * on); lHot += b * on; c = mix(c, c * vec3(1.2, 1.1, 2.0), v); }
    else if (uSet == 4) { float bd = max(smoothstep(0.075, 0.068, side), smoothstep(0.925, 0.93, v)) , in1 = max(smoothstep(0.016, 0.0, abs(side - 0.1)), smoothstep(0.012, 0.0, abs(v - 0.9))); c = mix(c, vec3(0.66, 0.36, 0.07), max(bd, in1)); float ray = pow(abs(cos(atan(u - 0.5, v * 1.7 - 0.62) * 8.0)), 9.0), rr = length(vec2(u - 0.5, (v - 0.36) * 1.5)); float sun = smoothstep(0.012, 0.0, abs(rr - 0.15)) + ray * smoothstep(0.17, 0.2, rr) * smoothstep(0.34, 0.22, rr); c = mix(c, vec3(0.7, 0.4, 0.08), min(1.0, sun)); lGlow += sun * 0.5 + bd * 0.12 + in1 * 0.45; }
    else { float s = LN(vec3(u * 9.0, v * 1.3, 8.0)); if (v > 0.45 + 0.65 * s + 0.1 * rag) discard; float e = smoothstep(0.2, 0.0, 0.45 + 0.65 * s + 0.1 * rag - v); lGlow += e * e * 0.75 + smoothstep(0.7, 0.95, LN(vec3(u * 14.0, v * 7.0 - uNow * 0.5 * uLive, 2.0))) * v * 0.4; }
    float hem = smoothstep(0.03, 0.02, side); if (uSet == 0 || uSet == 3) { c = mix(c, vec3(0.16, 0.15, 0.17), hem * 0.8); } diffuseColor.rgb = c;
    if (v > 0.075 && v < 0.155 && side > 0.06) { vec2 r = lRune(vec2(u * 15.0, (v - 0.075) / 0.08)); lGlow += (r.x + r.y * 0.25) * lWave(hd) * 0.9; }
  }
  // someone arriving: plates light up from the feet to the crown
  if (uRise < 1.0) { float y = vRest.y * 0.48, f = uRise * 1.25; lGlow += (1.0 - smoothstep(0.0, 0.16, abs(y - f))) * 1.6; diffuseColor.rgb *= mix(0.12, 1.0, smoothstep(f + 0.05, f - 0.1, y)); lGlow *= smoothstep(f + 0.17, f, y); }
}
`;
const LIGHTUP = /* glsl */ ` totalEmissiveRadiance += mix(uHue, uCore, min(lHot, 0.85)) * lGlow * mix(0.55, 1.0, uLit) * 1.55;`;

const CLOTH = /* glsl */ `
uniform vec4 uSway; uniform float uNow; uniform float uLive; varying vec2 vLuv; flat varying int vLk;
/** where a point of the cape is moved to. u across, v down. The hem swings with its weight, folds run down it, and the wind pulls ripples through */
vec3 lOff(float u, float v) {
  v = max(v, 0.0);  float w = uSway.z, t = uNow, x = u - 0.5; vec3 o = vec3(0.0); float fold = sin(x * 21.0 + sin(v * 2.6 + t * 0.6) * 0.5) * (0.012 + 0.05 * v) * (1.0 - 0.45 * w);
  float rip = sin(v * 6.5 - t * (2.2 + 7.0 * w) + x * 4.0) * (0.008 + 0.075 * w) * v + sin(v * 11.0 - t * (3.1 + 9.0 * w) - x * 9.0) * (0.003 + 0.028 * w) * v;
  float b = uSway.x * pow(v, 1.25), s = uSway.y * pow(v, 1.4) + uSway.w * x * v * 0.5; o.z -= b; o.z += fold + rip - abs(rip) * 0.3; o.x += s + rip * 0.35; o.y += 0.42 * (b * b + s * s); return o;
}
vec3 lMove(vec3 p) { if (int(aJoint.w + 0.5) != 11) return p; p += lOff(aWeight.w, aMat.w); p.y = max(p.y, 0.035 + 0.03 * aMat.w); return p; }
vec3 lNor(vec3 n) { if (int(aJoint.w + 0.5) != 11) return n; float u = aWeight.w, v = aMat.w, e = 0.03; float fx = (lOff(u + e, v).z - lOff(u - e, v).z) / (2.0 * e * 0.85), fy = -(lOff(u, v + e).z - lOff(u, v - e).z) / (2.0 * e * 1.25), s = n.z < 0.0 ? -1.0 : 1.0; return normalize(n + s * vec3(-fx, -fy, 0.0)); }
`;
/** Adds all of it to the shader of crowd.ts. depth: only the way the cape moves, for shadows */
export function lordCloth(s: THREE.WebGLProgramParametersWithUniforms, set: LordSet, low: boolean, depth = false) {
  Object.assign(s.uniforms, setU(set));
  s.vertexShader = s.vertexShader.replace("vec4 gR0, gR1, gR2;", "vec4 gR0, gR1, gR2;" + CLOTH).replace("vec3(dot(gR0, bp), dot(gR1, bp), dot(gR2, bp))", "lMove(vec3(dot(gR0, bp), dot(gR1, bp), dot(gR2, bp)))").replace("normalize(vec3(dot(gR0.xyz, normal), dot(gR1.xyz, normal), dot(gR2.xyz, normal)))", "lNor(normalize(vec3(dot(gR0.xyz, normal), dot(gR1.xyz, normal), dot(gR2.xyz, normal))))");
  if (depth) return;
  s.vertexShader = s.vertexShader.replace("vKind = int(aJoint.w + 0.5);", "vLk = int(aJoint.w + 0.5); vKind = vLk == 20 || vLk == 22 ? 6 : vLk == 21 ? 2 : vLk > 22 ? 0 : vLk; vLuv = vec2(aWeight.w * (vLk == 21 ? 1.0 : 16.0), aMat.w); vSurf.w = 0.0;");
  const at = s.fragmentShader.lastIndexOf("diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 0.22"); s.fragmentShader = (s.fragmentShader.slice(0, at) + LOOK.replaceAll("LN(", "bNoise(") + s.fragmentShader.slice(at)).replace("#include <clipping_planes_pars_fragment>", "#include <clipping_planes_pars_fragment>\n" + PARS.replaceAll("LN(", "bNoise(")).replace("totalEmissiveRadiance += vCol * vSurf.z * uGlow * (1.0 - vFx.z);", "totalEmissiveRadiance += vCol * vSurf.z * uGlow * (1.0 - vFx.z);" + LIGHTUP + " { float lr = 1.0 - saturate(dot(normal, normalize(vViewPosition))); totalEmissiveRadiance += uHue * lr * lr * lr * 0.4; }"); void low;
}

const KEYS = new Map<string, THREE.MeshStandardMaterial>();
/** The kit's material with the light of one set, for guns, bells and trams. Their meshes carry `rune`: x in signs, y across the band, z what it is (0 plain, then the numbers above) */
export function lordKit(set: LordSet, o: KitMaterialOpts = {}): THREE.MeshStandardMaterial {
  const k = set + (o.key ?? "") + String(o.fade ?? true), hit = KEYS.get(k); if (hit) return hit;
  const m = kitMaterial({ ...o, key: "lord" + (o.key ?? ""), extend: (s) => {
    Object.assign(s.uniforms, setU(set)); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute vec3 rune; varying vec2 vLuv; flat varying int vLk; varying vec3 vRest;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvLuv = rune.xy; vLk = int(rune.z + 0.5); vRest = position * LSCALE;".replace("LSCALE", o.key === "tram" ? "0.5" : "2.2"));
    s.fragmentShader = s.fragmentShader.replace("#include <clipping_planes_pars_fragment>", "#include <clipping_planes_pars_fragment>\nvarying vec3 vRest;\n" + PARS.replaceAll("LN(", "kNoise(")).replace("float roughnessFactor", LOOK.replaceAll("LN(", "kNoise(").replace("vec3(0.0, 1.25, 0.1)", "vec3(0.0)").replace(/if \(uRise < 1\.0\) \{[^\n]*\n/, "\n") + "\nfloat roughnessFactor").replace("totalEmissiveRadiance += vColor.rgb * vMat.z * uGlow;", "totalEmissiveRadiance += vColor.rgb * vMat.z * uGlow;" + LIGHTUP + (o.key === "tram" ? "" : " { float lr = 1.0 - saturate(dot(normal, normalize(vViewPosition))); totalEmissiveRadiance += uHue * lr * lr * lr * 0.35; }"));
    o.extend?.(s);
  } }); KEYS.set(k, m); return m;
}
