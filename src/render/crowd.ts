/** Draws every character. One draw call per character mesh, skinned on the GPU from the bone texture. */
import "./drain";
import { supply, type Supply } from "./bytes";
import * as THREE from "three";
import { LOOK_IDS } from "../core/people";
import { dressAs, wearKey, type Wear } from "./dress";
import type { Pad } from "./padded";
import { lordCloth, setOf, type LordSet } from "./lordmat";
import { bake, BONES, CLIPS, frameAt, OTHER, PER_ROW, type Baked, type ClipName } from "./anim";
import { Rig } from "./holds";

/** supply: there when the file comes in parts. Without it everyone is here */
export interface PeoplePack { json: { meshes: Record<string, PeopleMesh> }; bin: ArrayBuffer; supply?: Supply }
export interface PeopleMesh { v: number; nv: number; i: number; ni: number; min: number[]; max: number[]; joints?: number[][]; h?: number; skin?: boolean }

/** first: whom to wait for, everyone if not given */
export function loadPeople(base: string, first?: Iterable<string>): Promise<PeoplePack> { return supply(base, first); }

/** The fine mesh of a Ringer: about four times the triangles, in a file of its own that is fetched when someone first sees them */
export interface Fine { m: PeopleMesh; bin: ArrayBuffer }
const fines = new Map<string, Fine>(), asked = new Map<string, Promise<void>>();
export const FINE = new Set(["mara", "wren", "odell", "ash", "juno", "bram", "tilda", "hollis", "vesper", "cass"]);
/** Fetches it once, whoever asks. If it does not come, the light mesh stays, and it is asked for again after a while */
export function loadFine(name: string, base = "assets/hd/"): Promise<void> {
  if (!FINE.has(name) || fines.has(name)) return Promise.resolve(); const hit = asked.get(name); if (hit) return hit;
  const p = loadPeople(base + name).then((q) => { const m = q.json.meshes?.[name]; if (m) fines.set(name, { m, bin: q.bin }); }).catch(() => { setTimeout(() => asked.delete(name), 20000); }); asked.set(name, p); return p;
}

export interface AddOpts {
  /** crossfade: blend 0 shows the main clip, 1 shows clipB */
  clipB?: ClipName; timeB?: number; blend?: number;
  /** upper body plays this clip while the legs keep the main one. twist turns the torso against the legs, radians */
  upper?: ClipName; timeU?: number; upperW?: number; twist?: number;
  /** whose body this is, any whole number from 1 up. It sets build, skin tone, dirt and pace. Without it they come from scale, which play gives each foe for life */
  id?: number;
  scale?: number; tint?: number; flash?: number; burn?: number; /** 0 cold to 1 glowing: heats whatever takes a tint, and the light in it */ hot?: number;
  /** always the lighter mesh */
  far?: boolean;
  /** 0 solid to 1 gone */
  fade?: number;
  /** tips the whole body about its feet, forward is positive, radians */
  pitch?: number;
  /** the outfit this Ringer wears, from outfits.ts. One that does not exist or is someone else's gives the usual look */
  wear?: string;
  /** padded clothes over whatever they wear, Ringers only */
  pad?: Pad;
  /** what someone who rides along does: townspeople carry the things of that trade */
  trade?: string;
  /** posed by rig() in this row, not by the clip */
  posed?: number;
  /** how broken a late boss is, 0 on: parts of its mesh come off, or are swapped, by number (T and AT in art/cast_bosses2.py) */
  stage?: number;
  /** above 0 flattens and widens, below 0 stretches */
  squash?: number;
}

const VERT_PARS = /* glsl */ `
uniform highp sampler2D uBones; uniform highp sampler2D uPosed;
attribute vec4 aMat; attribute vec4 aJoint; attribute vec4 aWeight;
attribute vec4 iPos; attribute vec4 iAnim; attribute vec4 iUpper; attribute vec4 iFx; attribute vec4 iTint;
varying vec4 vSurf; varying vec3 vFx; varying vec3 vTintC; varying vec3 vRest;
/** every one of the Hushed is a little taller, thinner or wider. iTint.w is its own number, 0 for everyone else */
vec3 bBuild() { float s = iTint.w; if (s <= 0.0) return vec3(1.0); float w = 0.93 + 0.15 * fract(s * 7.31); return vec3(w, 0.96 + 0.085 * fract(s * 3.77), w); }
void bRows(float fr, float b, out vec4 a, out vec4 c, out vec4 d) {
  // below 0: someone who is posed anew every frame, not taken from a clip
  if (fr < -0.5) { int u = int(b + 0.5) * 3, v = int(-fr - 0.5); a = texelFetch(uPosed, ivec2(u, v), 0); c = texelFetch(uPosed, ivec2(u + 1, v), 0); d = texelFetch(uPosed, ivec2(u + 2, v), 0); return; }
  int f = int(fr + 0.5); int y = f / ${PER_ROW}; int x = (f - y * ${PER_ROW}) * ${BONES * 3} + int(b + 0.5) * 3;
  a = texelFetch(uBones, ivec2(x, y), 0); c = texelFetch(uBones, ivec2(x + 1, y), 0); d = texelFetch(uBones, ivec2(x + 2, y), 0);
}
void bSkin(out vec4 R0, out vec4 R1, out vec4 R2) {
  R0 = R1 = R2 = vec4(0.0);
  for (int k = 0; k < 3; k++) {
    float w = aWeight[k]; if (w <= 0.0) continue;
    float b = floor(aJoint[k] + 0.5);
    vec4 a, c, d; bRows(iAnim.x, b, a, c, d);
    if (iAnim.z > 0.001) { vec4 a2, c2, d2; bRows(iAnim.y, b, a2, c2, d2); a = mix(a, a2, iAnim.z); c = mix(c, c2, iAnim.z); d = mix(d, d2, iAnim.z); }
    if (iUpper.y > 0.001 && b > 0.5 && b < 10.5) {
      vec4 a2, c2, d2; bRows(iUpper.x, b, a2, c2, d2);
      float t = iUpper.z * (b < 1.5 ? 0.5 : 1.0), cs = cos(t), sn = sin(t);
      vec4 ar = cs * a2 + sn * d2; d2 = -sn * a2 + cs * d2;
      a = mix(a, ar, iUpper.y); c = mix(c, c2, iUpper.y); d = mix(d, d2, iUpper.y);
    }
    R0 += w * a; R1 += w * c; R2 += w * d;
  }
}
vec4 gR0, gR1, gR2;
vec3 bPitch(vec3 p) { if (iUpper.w == 0.0) return p; float c = cos(iUpper.w), s = sin(iUpper.w); return vec3(p.x, c * p.y - s * p.z, s * p.y + c * p.z); }
vec3 bTurn(vec3 p) { float c = cos(iPos.w), s = sin(iPos.w); return vec3(c * p.x + s * p.z, p.y, -s * p.x + c * p.z); }
`;
const VERT_NORMAL = /* glsl */ `
bSkin(gR0, gR1, gR2);
vec3 objectNormal = bTurn(bPitch(normalize(vec3(dot(gR0.xyz, normal), dot(gR1.xyz, normal), dot(gR2.xyz, normal)))));
`;
const VERT_POS = /* glsl */ `
#ifndef HAS_SKIN_ROWS
bSkin(gR0, gR1, gR2);
#endif
vec4 bp = vec4(position, 1.0);
vec3 transformed = bTurn(bPitch(vec3(dot(gR0, bp), dot(gR1, bp), dot(gR2, bp)) * iAnim.w * bBuild() * vec3(1.0 + iFx.w * 0.6, 1.0 - iFx.w, 1.0 + iFx.w * 0.6))) + iPos.xyz;
vSurf = aMat; if (iTint.w < 0.0) { float sg = floor(-iTint.w - 0.5), pt = floor(aMat.w * 10.0 + 0.3); if (pt > 0.5 && pt < 4.5 ? sg >= pt : pt > 4.5 && pt < 8.5 && sg != pt - 5.0) transformed = iPos.xyz; if (pt < 8.5) vSurf.w = 0.0; } vFx = iFx.xyz; vTintC = iTint.rgb; vRest = position;
`;
/** color per body, worked out once a vertex: shade by the ground, skin tone, cloth hue and dirt of the Hushed, light on heads and shoulders */
const VERT_LOOK = /* glsl */ `
vKind = int(aJoint.w + 0.5);
vCol = pow(aCol.rgb, vec3(2.2));
{
  float bh = max(0.0, transformed.y - iPos.y), s = iTint.w, dull = 1.0 - aMat.z;
  if (s > 0.0) {
    vec3 hue = 0.5 + 0.5 * cos(6.2832 * (fract(s * 5.13) + vec3(0.0, 0.33, 0.67)));
    if (vKind == 1 || vKind == 8) { float t = fract(s * 2.39); vCol *= mix(vec3(1.0), (t < 0.34 ? vec3(1.12, 1.1, 1.12) : t < 0.67 ? vec3(0.8, 0.98, 1.3) : vec3(0.92, 1.18, 0.82)) * (0.64 + 0.3 * fract(s * 9.7)), dull); }
    else if (vKind == 2 || vKind == 3) vCol *= mix(vec3(1.0), (0.62 + 0.76 * hue) * (0.8 + 0.5 * fract(s * 4.57)), 0.74 * dull);
    float d = (0.12 + 0.5 * fract(s * 6.91)) * smoothstep(0.95, 0.05, position.y) * dull;
    vCol = mix(vCol, vec3(0.055, 0.045, 0.034), d);
  }
  vCol *= mix(1.0, 0.62 + 0.38 * smoothstep(-0.03, 0.42, bh), dull);
  // a faint flash lights only the edges, so people stay readable without turning gray
  if (iFx.x > 0.0) { float e = 1.0 - max(0.0, dot(objectNormal, normalize(cameraPosition - transformed))); vFx.x = iFx.x * mix(0.05 + 1.2 * e * e * e, 1.0, smoothstep(0.18, 0.32, iFx.x)); }
  vTop = uRim * smoothstep(0.35, 1.0, objectNormal.y) * smoothstep(0.35, 1.25, bh) * dull * step(-0.5, iFx.x); // below that the stage draws a dark shape
}
`;
const FRAG_PARS = /* glsl */ `
uniform float uTime; uniform vec3 uRim; uniform float uGlow;
varying vec4 vSurf; varying vec3 vFx; varying vec3 vTintC; varying vec3 vRest;
float bHash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float bNoise(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(bHash(i), bHash(i + vec3(1,0,0)), f.x), mix(bHash(i + vec3(0,1,0)), bHash(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(bHash(i + vec3(0,0,1)), bHash(i + vec3(1,0,1)), f.x), mix(bHash(i + vec3(0,1,1)), bHash(i + vec3(1,1,1)), f.x), f.y), f.z); }
`;
/** Kind 11, an eye. The first two numbers of the material say where on the ball a point sits, so the iris is as sharp as the screen, whatever the mesh */
const FRAG_EYE = /* glsl */ `
const float IR = 0.60;
vec3 bEye(vec3 iris, out float wet) {
  vec2 q = (vSurf.xy - 0.5) * 2.0; float r = length(q), a = atan(q.y, q.x), e = max(fwidth(r), 0.004), t = clamp(r / IR, 0.0, 1.0);
  float ray = bNoise(vec3(cos(a) * 9.0, sin(a) * 9.0, r * 3.0)) * 0.6 + bNoise(vec3(cos(a) * 21.0, sin(a) * 21.0, r * 5.0 + 4.0)) * 0.4;
  vec3 c = iris * (0.5 + 0.85 * ray) * mix(0.75, 1.5, smoothstep(0.5, -0.5, q.y / IR)) * (1.0 + 0.55 * smoothstep(0.62, 0.42, t) * step(0.3, t)); c = mix(c, iris * 0.16, smoothstep(0.74, 1.0, t));
  c = mix(vec3(0.008, 0.006, 0.006), c, smoothstep(0.215 - e, 0.215 + e, r));
  vec3 w = mix(vec3(0.80, 0.77, 0.74), vec3(0.62, 0.40, 0.35), smoothstep(0.72, 1.0, r) * 0.75);
  c = mix(c, w, smoothstep(IR - 0.02 - e, IR + 0.02 + e, r)); wet = 1.0;
  return c * mix(0.30, 1.0, smoothstep(0.60, 0.16, q.y)) * mix(0.72, 1.0, smoothstep(1.0, 0.7, abs(q.x))); // the lid shades the top
}
/** the two lights every living eye holds */
float bGleam(vec3 N, vec3 V) { vec3 R = reflect(-V, N); return smoothstep(0.955, 0.972, dot(R, normalize(vec3(-0.36, 0.52, 0.78)))) + 0.14 * smoothstep(0.95, 0.99, dot(R, normalize(vec3(0.42, -0.34, 0.84)))); }
`;
/** Kind 10, the sheet the Hush wears. Seen, it is moth-eaten lace. Unseen (vFx.z), only its edge and a few slow ripples are left, in dots, as if the air were bent there */
const FRAG_VEIL = /* glsl */ `
float vGhost = 0.0;
bool bVeil(vec3 N, vec3 V, bool shade) {
  vec3 p = vRest; float px = max(length(dFdx(p)), length(dFdy(p))), a = atan(p.x, p.z + 0.02), n = bNoise(p * vec3(5.0, 4.0, 5.0) + 7.0) * 0.6 + bNoise(p * 13.0) * 0.4;
  if (n > 0.675 && !(p.z > 0.0 && abs(p.x) < 0.22 && p.y > 1.7)) return true; // moths
  if (p.y < 0.5 && bNoise(p * vec3(16.0, 3.0, 16.0)) > 0.5 + p.y) return true;
  float s = 1.0 - smoothstep(0.014, 0.034, px), mesh = px > 0.0065 ? 3.0 : 6.0; // from the street it is a coarser net
  if (!shade && s > 0.0 && !(p.z > 0.1 && length((p.xy - vec2(0.03, 2.08)) * vec2(1.35, 1.0)) < 0.26)) { // net, with a flower in every other square
    vec2 q = vec2(a * 5.0927, p.y * 7.0), c = fract(q) - 0.5, d = fract(q * mesh + vec2(0.0, 0.5 * step(0.5, fract(q.x * mesh * 0.5)))) - 0.5; float r = length(c), t = atan(c.y, c.x), fl = step(0.5, fract((floor(q.x) + floor(q.y)) * 0.5)), leaf = abs(r - 0.3 * (0.72 + 0.28 * cos(t * 6.0)));
    float solid = max(fl * max(smoothstep(0.07, 0.03, leaf), smoothstep(0.1, 0.06, r)), smoothstep(0.06, 0.03, abs(abs(c.y) - 0.47))); if (length(d) < 0.3 * s && solid < 0.5) return true;
  }
  if (vFx.z <= 0.0) return false;
  float rim = 1.0 - abs(dot(N, V)), w = sin(p.y * 15.0 - uTime * 2.6 + 5.0 * bNoise(p * 2.6 + vec3(0.0, uTime * 0.35, 0.0))), k = 0.85 * smoothstep(0.52, 0.92, rim) + 0.42 * smoothstep(0.9, 1.0, w) + 0.05; vGhost = vFx.z;
  k = mix(1.0, k, smoothstep(0.0, 0.7, vFx.z)) * (1.0 - smoothstep(0.92, 1.0, vFx.z)); return fract(52.9829 * fract(dot(gl_FragCoord.xy, vec2(0.06711, 0.00584)))) > k;
}
`;
/** What a surface is made of, by number: KIND in art/peoplelib.py. All of it is drawn in rest space, and fades out before it gets finer than the pixels. */
const FRAG_KIND = /* glsl */ `
flat varying int vKind; varying vec3 vTop; uniform vec3 uFlesh;
vec3 kAlong = vec3(0.0, 1.0, 0.0);
float kH = 0.0, kFine = 0.0, kRough = 0.0, kSoft = 0.0; vec3 kGlow = vec3(0.0);
float kSee(float per, float px) { return 1.0 - smoothstep(0.22, 0.5, px / per); }
/** sets kH, the height of the surface in meters, and returns what the color is multiplied by */
vec3 kColor(float bn) {
  vec3 p = vRest; float px = max(length(dFdx(p)), length(dFdy(p))), m = bn - 0.5; vec3 c = vec3(1.0);
  if (vKind == 2) { // rumples, then a felted nap. No woven grid: the threads of any grid beat against the pixels
    float s = kSee(0.0075, px), g = s > 0.0 ? bNoise(p * 270.0) - 0.5 : 0.0, v = bNoise(p * vec3(9.0, 5.0, 9.0) + 3.0) - 0.5;
    c *= 1.0 + m * 0.05 + v * 0.06 + g * 0.07 * s; kH = bn * 0.0010 * kSee(0.03, px) + g * 0.00008 * s; kSoft = 0.34;
  } else if (vKind == 3) { // ribs, each one a soft roll
    float s = kSee(0.017, px), y = p.y * 58.8 + m * 0.5, w = 0.5 - 0.5 * cos(6.2832 * y), g = px < 0.0016 ? bNoise(p * 240.0) - 0.5 : 0.0;
    c *= 1.0 + m * 0.12 + g * 0.1; if (s > 0.0) { kH = (w * 0.0009 + g * 0.0003) * s; c *= 1.0 + (w - 0.5) * 0.11 * s; } kSoft = 0.5;
  } else if (vKind == 4) { // a fine grain and a broad polish
    float s = kSee(0.009, px), g = s > 0.0 ? bNoise(p * 230.0) - 0.5 : 0.0, wear = bNoise(p * 8.0 + 5.0) - 0.5;
    kH = g * 0.00032 * s; kRough = g * 0.14 * s - 0.1 - wear * 0.16; c *= 1.0 + m * 0.07 + wear * 0.16 + g * 0.08 * s;
  } else if (vKind == 5) { // strands. The locks carry their own light and dark
    float s = kSee(0.009, px), g = s > 0.0 ? bNoise(vec3(p.x * 210.0, p.y * 11.0, p.z * 210.0)) - 0.5 : 0.0;
    kFine = g * s; kH = g * 0.0006 * s; c *= 1.0 + g * 0.26 * s; kSoft = 0.12; kRough = -0.06;
  } else if (vKind == 12) { // combed hair: vSurf.x runs 0, 1, 0, 1 from one column of the mesh to the next, vSurf.y from root to tip
    float q = vSurf.x * 6.0 + p.y * 9.0 + (p.x - p.z) * 7.0, fw = fwidth(q), s = 1.0 - smoothstep(0.35, 1.1, fw), g = bNoise(vec3(q, vSurf.y * 2.4, 3.0)) - 0.5, f = bNoise(vec3(q * 3.1, vSurf.y * 3.0, 9.0)) - 0.5, t = 1.0 - smoothstep(0.12, 0.4, fw);
    kFine = g * s + f * 0.6 * t; kH = g * 0.0005 * s + f * 0.00016 * t; c *= 1.0 + g * 0.42 * s + f * 0.26 * t; kSoft = 0.10;
    vec3 V = -vViewPosition, sx = dFdx(V), sy = dFdy(V), N = normalize(vNormal), G = dFdx(vSurf.x) * cross(sy, N) + dFdy(vSurf.x) * cross(N, sx); kAlong = dot(G, G) > 1e-18 ? normalize(cross(N, G)) : normalize(viewMatrix[1].xyz);
  } else if (vKind == 7) {
    float s = kSee(0.012, px), g = s > 0.0 ? bNoise(vec3(p.x * 130.0, p.y * 34.0, p.z * 130.0) + m * 3.0) - 0.5 : 0.0, b = bNoise(vec3(p.x * 46.0, p.y * 7.0, p.z * 46.0)) - 0.5;
    kFine = g * s + b * 0.5; kH = g * 0.0018 * s; c *= 1.0 + kFine * 0.55; kSoft = 0.7; kRough = -0.12;
  } else if (vKind == 1) {
    float s = kSee(0.005, px); c *= mix(vec3(1.0), vec3(1.05, 0.98, 0.96), m * 0.5); if (s > 0.0) { float g = bNoise(p * 520.0) - 0.5; kH = g * 0.000025 * s; kRough = g * 0.10 * s; }
  } else if (vKind == 8) {
    float g = bNoise(p * 62.0); kH = (g + bn * 1.6) * 0.0032 * kSee(0.02, px); kRough = -2.0; c *= mix(vec3(0.72, 0.6, 0.66), vec3(1.2, 1.02, 0.96), g * 0.6 + bn * 0.4);
  } else if (vKind == 6) { c *= 1.0 + m * 0.22; kRough = m * 0.2; }
  else if (vKind == 9) kRough = -2.0;
  return c;
}
/** tilts the normal by the slope of kH on the screen */
vec3 kBump(vec3 N, vec3 V, float face) {
  vec3 sx = dFdx(V), sy = dFdy(V), r1 = cross(sy, N), r2 = cross(N, sx); float det = dot(sx, r1) * face;
  return normalize(abs(det) * N - sign(det) * (dFdx(kH) * r1 + dFdy(kH) * r2));
}
/** light that the plain material has no word for: fuzz, hair shine, warm shadow edges, a made up room in metal and glass */
vec3 kLight(vec3 N, vec3 V, vec3 col, float rim) {
  vec3 o = vec3(0.0), sky = vec3(0.6), sun = vec3(0.0), L = vec3(0.0, 1.0, 0.0);
#if NUM_HEMI_LIGHTS > 0
  sky = hemisphereLights[0].skyColor;
#endif
#if NUM_DIR_LIGHTS > 0
  sun = directionalLights[0].color; L = directionalLights[0].direction;
#endif
  if (vKind == 6 || vKind == 9) {
    vec3 R = inverseTransformDirection(reflect(-V, N), viewMatrix); float u = R.y + (vRest.x + vRest.z) * 0.1;
    float e = 0.08 + 0.36 * smoothstep(-0.12, 0.16, u) + 1.1 * smoothstep(0.42, 0.52, u) * smoothstep(0.86, 0.74, u) - 0.28 * smoothstep(0.1, 0.0, abs(u + 0.05));
    if (vKind == 6) o += mix(col * 1.15, vec3(1.0), 0.03 + rim * rim * rim * 0.4) * e * (sky * 0.42 + sun * 0.1);
    else o += (0.06 + 0.8 * rim * rim * rim) * e * (sky + sun * 0.2);
  } else if (vKind == 5) {
    vec3 T = normalize(viewMatrix[1].xyz + N * (kFine * 0.14 - 0.1)); float h = dot(T, normalize(L + V)), k = sqrt(max(0.0, 1.0 - h * h)); k *= k; k *= k; k *= k; k *= k;
    o += (col * 1.6 + 0.02) * sun * k * k * saturate(dot(N, L) * 0.7 + 0.4) * 0.26;
  } else if (vKind == 12) { // two bands of light across the strands: a pale one, and a deeper one in the hair's own color a little lower
    vec3 H = normalize(L + V), H2 = normalize(normalize(viewMatrix[1].xyz * 0.8 + vec3(0.25, 0.0, 0.75)) + V); float a = dot(normalize(kAlong + N * (kFine * 0.30 - 0.10)), H), b = dot(normalize(kAlong + N * (kFine * 0.40 + 0.16)), H), e = dot(normalize(kAlong + N * (kFine * 0.34)), H2), w = saturate(dot(N, L) * 0.7 + 0.35);
    o += sun * w * (pow(max(0.0, 1.0 - a * a), 60.0) * (0.045 + col * 0.35) + pow(max(0.0, 1.0 - b * b), 18.0) * col * 0.42) * 0.55 + sky * pow(max(0.0, 1.0 - e * e), 34.0) * (0.03 + col * 0.45) * 0.35;
  } else if (vKind == 1 || vKind == 8) {
    float d = dot(N, L), w = saturate((d + 0.42) / 1.42) - saturate(d); o += col * sun * uFlesh * w * 0.24 + col * sky * uFlesh * rim * rim * 0.16;
  }
  return o + col * sky * kSoft * rim * rim * rim;
}
`;

/** wraps one mesh's instance buffers */
class Batch {
  n = 0; /** throws the shadow of a full body with the points of the light one: from above nobody can tell, and it is a tenth of the work */ shade: THREE.Mesh | null = null; /** for outfits: when it was last drawn, and the name it was made from */ used = 0; lo: Batch | null = null; mesh: THREE.Mesh; geo: THREE.InstancedBufferGeometry; cap: number;
  pos: Float32Array; anim: Float32Array; upper: Float32Array; fx: Float32Array; tint: Float32Array;
  attrs: THREE.InstancedBufferAttribute[];
  constructor(geo: THREE.InstancedBufferGeometry, mat: THREE.Material, depth: THREE.Material, dist: THREE.Material, cap: number) {
    this.geo = geo; this.cap = cap;
    this.pos = new Float32Array(cap * 4); this.anim = new Float32Array(cap * 4); this.upper = new Float32Array(cap * 4); this.fx = new Float32Array(cap * 4); this.tint = new Float32Array(cap * 4);
    this.attrs = [["iPos", this.pos, 4], ["iAnim", this.anim, 4], ["iUpper", this.upper, 4], ["iFx", this.fx, 4], ["iTint", this.tint, 4]].map(([k, a, s]) => {
      const at = new THREE.InstancedBufferAttribute(a as Float32Array, s as number); at.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(k as string, at); return at;
    });
    geo.instanceCount = 0;
    this.mesh = new THREE.Mesh(geo, mat);
    this.mesh.customDepthMaterial = depth; this.mesh.customDistanceMaterial = dist;
    this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.frustumCulled = false; this.mesh.visible = false;
  }
}

export interface CrowdOptions {
  /** cheaper lighting for slow phones */
  low?: boolean; half?: boolean;
  /** Ringers near by are drawn from their fine mesh as soon as it has come */
  fine?: boolean;
  /** the lighter meshes cast no shadow */
  flatFar?: boolean;
  /** extra shader work added by the scene, such as fog of war */
  onCompile?: (s: THREE.WebGLProgramParametersWithUniforms) => void;
  /** whoever is not here yet is drawn as someone alike. Without it they are left out until they come */
  stand?: boolean;
  /** meshes that can only appear a few times (Ringers, bosses) */
  few?: string[];
}
const RINGERS = ["mara", "wren", "odell", "ash", "juno", "bram", "tilda", "hollis", "vesper", "cass"];
const FEW = [...RINGERS, "button", ...LOOK_IDS, "sexton", "haulback", "choir", "lamplighter", "marked", "dog", ...["postmaster", "carousel", "ridehorse", "diver", "understudy", "signalman", "hush"]];
/** late bosses whose meshes have parts that come and go */
const STAGED = new Set(["postmaster", "diver", "understudy", "signalman", "hush", "carousel", "ridehorse"]);
const WARM = new Set<string>([...RINGERS, "button", ...LOOK_IDS, "dog"]);

export class Crowd {
  baked: Baked; private batches = new Map<string, Batch>(); private order: Batch[] = [];
  private uTime = { value: 0 }; private joints: Record<string, number[][]> = {}; private grips: Record<string, THREE.Matrix4[]> = {};
  group = new THREE.Group();
  /** common foes further than this from the focus point use their lighter mesh. 0 = always lighter */
  lodDist = 8; focusX = 0; focusZ = 0;
  private c = new THREE.Color(); private turn = 0; /** meshes of worn outfits, by id. null: there is no such outfit */ private worn = new Map<string, Batch | null>(); private flatFar = false; /** kinds that come in numbers: each one of them is a little different */ private many = new Set<string>();

  constructor(scene: THREE.Object3D, private pack: PeoplePack, max = 220, opts: CrowdOptions = {}) {
    this.opts = opts; this.max = max; this.flatFar = !!opts.flatFar; this.few = new Set(opts.few ?? FEW);
    this.baked = moves(pack.json, opts.half ?? true);
    for (const k in pack.json.meshes) { const m = pack.json.meshes[k]; if (k.endsWith("_lo") || !m.joints) continue; this.joints[k] = m.joints; if (!WARM.has(k) && !this.few.has(k)) this.many.add(k); }
    if (opts.low) this.lodDist = opts.fine ? 2.5 : 0;
    scene.add(this.group);
  }

  /** one material for the living and one for the dead, so the card changes hands less often */ private cloths: THREE.Material[][] = [];
  private cloth(warm: boolean) { return (this.cloths[warm ? 1 : 0] ??= this.materials(warm, this.opts)); }
  private max = 0; private few = new Set<string>();
  /** The mesh of someone, built the first time it is asked for. None while their part of the file is still on its way */
  private body(k: string): Batch | undefined {
    const hit = this.batches.get(k); if (hit || !this.joints[k]) return hit; const S = this.pack.supply; if (S && !S.has(k)) { S.need([k]).catch(() => {}); return undefined; }
    const m = this.pack.json.meshes[k], mats = this.cloth(WARM.has(k)), b = new Batch(geometry(m, this.pack.bin), mats[0], mats[1], mats[2], this.few.has(k) ? 12 : this.max); b.mesh.name = k; this.batches.set(k, b); this.order.push(b); this.group.add(b.mesh);
    const l = this.pack.json.meshes[k + "_lo"]; if (l) { b.lo = new Batch(geometry(l, this.pack.bin), mats[0], mats[1], mats[2], this.max); b.lo.mesh.name = k + "_lo"; if (this.opts.flatFar) { b.lo.mesh.castShadow = false; this.shadeOf(b, l); } this.order.push(b.lo); this.group.add(b.lo.mesh); }
    return b;
  }
  /** false: no shadows are drawn, so none are asked for */ shadows = true;
  private shadeOf(b: Batch, l: PeopleMesh) {
    const g = geometry(l, this.pack.bin); ["iPos", "iAnim", "iUpper", "iFx", "iTint"].forEach((k, i) => g.setAttribute(k, b.attrs[i])); g.instanceCount = 0;
    const m = new THREE.Mesh(g, b.mesh.material as THREE.Material); m.customDepthMaterial = b.mesh.customDepthMaterial; m.customDistanceMaterial = b.mesh.customDistanceMaterial; m.castShadow = true; m.frustumCulled = false; m.visible = false; m.name = b.mesh.name + "_shade";
    m.onBeforeShadow = () => { g.instanceCount = b.geo.instanceCount; }; m.onAfterShadow = () => { g.instanceCount = 0; }; /* nothing of it in the picture itself */ b.mesh.castShadow = false; b.shade = m; this.group.add(m);
  }
  /** someone alike who is here already, for a street that can't wait */
  private likeness(k: string): string | null { const L = RINGERS.includes(k) ? RINGERS : (LOOK_IDS as readonly string[]).includes(k) ? LOOK_IDS : k === "dog" || k === "button" ? [] : ["drifter_a", "drifter_b", "drifter_c"]; return L.find((q) => q !== k && this.pack.supply!.has(q)) ?? null; }

  /** bones of those who are posed every frame, one row each */
  private posedData = new Float32Array(POSED * BONES * 12); private posed = Object.assign(new THREE.DataTexture(this.posedData, BONES * 3, POSED, THREE.RGBAFormat, THREE.FloatType), { needsUpdate: true }); private rigs = new Map<string, Rig>(); private stirred = false;
  /** The body of one Ringer in row 0 to 3, to be posed with step() and then drawn by add() with posed: row. Null for a mesh without bones */
  rig(row: number, name: string): Rig | null { const k = row + name, hit = this.rigs.get(k); if (hit) return hit; const J = this.joints[name]; if (!J || row >= POSED) return null; const q = new Rig(J, name); this.rigs.set(k, q); return q; }
  /** sends a posed body on its way: call after step(), before end() */
  posing(row: number, q: Rig) { this.posedData.set(q.rows, row * BONES * 12); this.stirred = true; }

  private lordMat = new Map<string, THREE.Material[]>(); private opts: CrowdOptions = {};
  private materials(warm: boolean, opts: CrowdOptions, lord?: LordSet): THREE.Material[] {
    const uniforms = { uBones: { value: this.baked.tex }, uPosed: { value: this.posed }, uTime: this.uTime, uRim: { value: new THREE.Color(warm ? 0xffd2a0 : 0x82aab8).multiplyScalar(warm ? 0.26 : 0.52) }, uFlesh: { value: new THREE.Color(warm ? 0xffa088 : 0x8fc4b0) }, uGlow: { value: 1.15 }, uKeep: { value: warm ? 1 : 0 } };
    const low = !!opts.low, main: THREE.Material = low ? new THREE.MeshLambertMaterial() : new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 });
    main.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, uniforms);
      s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n#define HAS_SKIN_ROWS\nattribute vec4 aCol; varying vec3 vCol; flat varying int vKind; varying vec3 vTop; uniform vec3 uRim;\n" + VERT_PARS)
        .replace("#include <beginnormal_vertex>", VERT_NORMAL)
        .replace("#include <begin_vertex>", VERT_POS + VERT_LOOK);
      s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vCol; uniform float uKeep;\n" + FRAG_PARS + (low ? "varying vec3 vTop; flat varying int vKind;\n" : ""))
        .replace("#include <clipping_planes_pars_fragment>", "#include <clipping_planes_pars_fragment>\n" + (low ? "" : FRAG_KIND) + FRAG_VEIL + FRAG_EYE)
        .replace("#include <color_fragment>", `
#ifdef TONE_MAPPING
  tmKeep = uKeep;
#endif
  ${low ? "float bn = vFx.z > 0.0 ? bNoise(vRest * 26.0) : 0.5;" : "float bn = bNoise(vRest * 26.0);"}
  if (vKind == 10) { if (bVeil(normalize(vNormal), normalize(vViewPosition), false)) discard; } else if (vFx.z > 0.0 && bn * 0.7 + bHash(floor(vRest * 90.0)) * 0.3 < vFx.z * 1.02) discard;
  float wet = 0.0; diffuseColor.rgb = vKind == 11 ? bEye(vCol, wet) : vCol * mix(vec3(1.0), vTintC, vSurf.w);${low ? "" : "\n  if (vKind > 0) diffuseColor.rgb *= mix(kColor(bn), vec3(1.0), vSurf.z);"}
  diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 0.22, vFx.y * 0.8);
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.0, 0.94, 0.86), vFx.x * 0.75);`)
        .replace("#include <roughnessmap_fragment>", "float roughnessFactor = vKind == 11 ? 0.12 : vKind == 12 ? 0.62 : kRough < -1.0 ? 0.16 : clamp(vSurf.x + kRough, 0.12, 1.0);")
        .replace("#include <metalnessmap_fragment>", "float metalnessFactor = vKind > 10 ? 0.0 : vSurf.y;")
        .replace("#include <normal_fragment_maps>", low ? "" : "if (vKind > 0) normal = kBump(normal, -vViewPosition, faceDirection);")
        .replace("#include <emissivemap_fragment>", `
  totalEmissiveRadiance += vCol * mix(vec3(1.0), vTintC * vTintC, vSurf.w) * vSurf.z * uGlow * (1.0 - vFx.z); if (vGhost > 0.0) { diffuseColor.rgb *= 1.0 - 0.6 * vGhost; totalEmissiveRadiance += vec3(0.32, 0.5, 0.62) * vGhost * 0.55; }
  totalEmissiveRadiance += vec3(1.0, 0.9, 0.74) * vFx.x * 0.16;
  if (vFx.y > 0.0) { float fl = bNoise(vec3(vRest.x * 15.0, vRest.y * 7.0 - uTime * 6.0, vRest.z * 15.0)) * 0.75 + (1.0 - saturate(vRest.y * 0.55)) * 0.3; totalEmissiveRadiance += vFx.y * mix(vec3(0.75, 0.07, 0.0), vec3(1.0, 0.42, 0.05), smoothstep(0.6, 0.95, fl)) * smoothstep(0.42, 0.85, fl) * 1.4; }
  { vec3 rv = normalize(vViewPosition); if (wet > 0.0 && vFx.x > -0.5) totalEmissiveRadiance += diffuseColor.rgb * 0.16 + bGleam(normal, rv) * 0.9; float rf = wet > 0.0 ? 0.0 : 1.0 - min(1.0, abs(dot(normal, rv))); /* cloth folded inside out by a stride must not shine */ totalEmissiveRadiance += uRim * rf * rf * rf * (0.35 + 0.65 * saturate(normal.y)) + vTop * (diffuseColor.rgb * 0.75 + 0.048);${low ? "" : " if (vKind > 0 && vFx.x > -0.5) totalEmissiveRadiance += kLight(normal, rv, diffuseColor.rgb, rf) * (1.0 - vSurf.z);"} }`);
      if (lord) lordCloth(s, lord, low); opts.onCompile?.(s);
    };
    main.customProgramCacheKey = () => "crowd" + (opts.low ? "L" : "S") + (opts.onCompile ? "x" : "") + (lord ? "lord" : "");
    const shadow = (m: THREE.Material) => {
      m.onBeforeCompile = (s) => {
        Object.assign(s.uniforms, uniforms);
        s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + VERT_PARS).replace("#include <begin_vertex>", VERT_POS);
        s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + FRAG_PARS).replace("#include <map_fragment>", "if (vFx.z > 0.0 && bNoise(vRest * 26.0) * 0.7 + bHash(floor(vRest * 90.0)) * 0.3 < vFx.z * 1.02) discard;"); if (lord) lordCloth(s, lord, low, true);
      };
      m.customProgramCacheKey = () => "crowdshadow" + (lord ? "lord" : "");
      return m;
    };
    return [main, shadow(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking })), shadow(new THREE.MeshDistanceMaterial())];
  }

  private sharp = new Set<string>();
  /** puts the fine mesh of a Ringer in place of the light one, which stays for when they are far away. What they wear is cut again from the new mesh */
  private sharpen(name: string) {
    const f = fines.get(name), b = this.body(name); if (!f || !b) { void loadFine(name); return; } this.sharp.add(name);
    const m = b.mesh, q = new Batch(geometry(f.m, f.bin), m.material as THREE.Material, m.customDepthMaterial!, m.customDistanceMaterial!, b.cap); q.mesh.name = name; m.name = name + "_lo"; q.lo = b; this.batches.set(name, q); this.order.push(q); this.group.add(q.mesh);
    for (const [id, w] of [...this.worn]) if (id.startsWith(name)) { if (w) this.letGo(w); this.worn.delete(id); }
  }
  private letGo(b: Batch) { for (const q of [b, b.lo]) if (q) { q.mesh.removeFromParent(); q.geo.dispose(); this.order.splice(this.order.indexOf(q), 1); } }

  /** everyone who is here */
  names() { const S = this.pack.supply; return Object.keys(this.joints).filter((k) => !S || S.has(k)); }
  has(name: string) { return name in this.joints; }
  height(name: string) { return this.joints[name]?.[4][1] ?? 1.6; }
  /** seconds one pass of a clip takes for this mesh */
  dur(name: string, clip: ClipName) { return this.baked.tracks[name]?.[clip]?.dur ?? CLIPS[clip].dur; }

  /** The mesh of someone with other clothes on. Built the first time it is asked for: a few milliseconds, no new shader. Past KEEP of them, those not drawn for a while are let go. */
  private outfit(name: string, w: Wear): Batch | null {
    const k = wearKey(w); if (!k) return null; const id = w.wear?.startsWith(name + "_") ? k : name + k, hit = this.worn.get(id); if (hit !== undefined) return hit;
    const base = this.body(name); if (!base) return null; let b: Batch | null = null;
    try {
      const set = w.wear?.startsWith("lord_") ? setOf(w.wear) : ""; if (set && !this.lordMat.has(set)) this.lordMat.set(set, this.materials(true, this.opts, set)); const f = this.sharp.has(name) ? fines.get(name) : undefined, make = (lo: boolean, like: Batch) => { const d = f && !lo ? dressAs({ json: { meshes: { [name]: f.m } }, bin: f.bin }, name, w) : dressAs(this.pack, name, w, (lo && !f) || (!!set && !!this.opts.low)); if (!d) return null; const m = like.mesh, L = set ? this.lordMat.get(set)! : [m.material as THREE.Material, m.customDepthMaterial!, m.customDistanceMaterial!], q = new Batch(geometry(d.m, d.bin), L[0], L[1], L[2], 12); q.mesh.name = id; q.mesh.castShadow = m.castShadow; this.order.push(q); this.group.add(q.mesh); return q; };
      b = make(false, base); if (b && base.lo) b.lo = make(true, base.lo);
    } catch (e) { console.error("outfit", id, e); }
    this.worn.set(id, b); if (b) { b.used = this.turn; this.tidy(); } return b;
  }
  private tidy() { const L = [...this.worn].filter(([, b]) => b && b.used < this.turn - 120).sort((a, b) => a[1]!.used - b[1]!.used); let n = [...this.worn.values()].filter(Boolean).length; for (const [id, b] of L) { if (n-- <= KEEP) break; this.letGo(b!); this.worn.delete(id); } }
  /** makes an outfit's mesh ahead of time. True when this Ringer can wear it */
  ready(name: string, id: string | undefined, pad?: Pad, trade?: string): boolean { return !!this.outfit(name, { wear: id, pad, trade }); }
  /** how many outfits are held in memory */
  get outfits(): number { let n = 0; for (const b of this.worn.values()) if (b) n++; return n; }

  begin(time = 0) { this.uTime.value = time; this.turn++; for (const b of this.order) b.n = 0; }
  add(name: string, x: number, y: number, z: number, yaw: number, clip: ClipName, time: number, o?: AddOpts) {
    if (this.opts.fine && FINE.has(name) && !this.sharp.has(name) && !o?.far && (x - this.focusX) ** 2 + (z - this.focusZ) ** 2 < this.lodDist * this.lodDist) this.sharpen(name);
    let b = this.batches.get(name) ?? this.body(name); if (!b) { const q = this.opts.stand && this.joints[name] && this.likeness(name); if (q) this.add(q, x, y, z, yaw, clip, time, o && { ...o, wear: undefined, posed: undefined, stage: undefined }); return; } if (o && (o.wear || o.pad || o.trade)) { const w = this.outfit(name, o); if (w) { b = w; b.used = this.turn; } }
    if (b.lo) { const dx = x - this.focusX, dz = z - this.focusZ; if (o?.far || dx * dx + dz * dz >= this.lodDist * this.lodDist) b = b.lo; }
    if (b.n >= b.cap) return;
    const t = this.baked.tracks[name], k = b.n++ * 4, own = this.many.has(name) ? seed(o) : STAGED.has(name) ? -1 - (o?.stage ?? 0) : 0;
    b.pos[k] = x; b.pos[k + 1] = y; b.pos[k + 2] = z; b.pos[k + 3] = yaw;
    b.anim[k] = frameAt(t[clip]!, own > 0 && t[clip]!.loop ? time * (0.92 + 0.16 * own) + own * 7 : time); b.anim[k + 1] = 0; b.anim[k + 2] = 0; b.anim[k + 3] = 1;
    b.upper[k + 1] = b.upper[k + 3] = 0; b.fx[k] = b.fx[k + 1] = b.fx[k + 2] = b.fx[k + 3] = 0; b.tint[k] = b.tint[k + 1] = b.tint[k + 2] = 1; b.tint[k + 3] = own;
    if (!o) return; if (o.posed !== undefined) b.anim[k] = -1 - o.posed;
    if (o.clipB && o.blend) { b.anim[k + 1] = frameAt(t[o.clipB]!, o.timeB ?? 0); b.anim[k + 2] = o.blend; }
    if (o.scale) b.anim[k + 3] = o.scale;
    if (o.upper) { b.upper[k] = frameAt(t[o.upper]!, o.timeU ?? 0); b.upper[k + 1] = o.upperW ?? 1; b.upper[k + 2] = o.twist ?? 0; }
    if (o.flash) b.fx[k] = o.flash; if (o.burn) b.fx[k + 1] = o.burn; if (o.fade) b.fx[k + 2] = o.fade; if (o.pitch) b.upper[k + 3] = o.pitch; if (o.squash) b.fx[k + 3] = o.squash;
    if (o.tint !== undefined) { const c = this.c.setHex(o.tint); b.tint[k] = c.r; b.tint[k + 1] = c.g; b.tint[k + 2] = c.b; }
    if (o.hot !== undefined) { const h = o.hot; b.tint[k] = 0.6 + 0.5 * h + 1.9 * h * h; b.tint[k + 1] = 0.6 + 0.2 * h + 0.3 * h * h; b.tint[k + 2] = 0.6 - 0.25 * h - 0.2 * h * h; }
  }
  end() {
    if (this.stirred) { this.posed.needsUpdate = true; this.stirred = false; }
    for (const b of this.order) {
      b.geo.instanceCount = b.n; b.mesh.visible = b.n > 0; if (b.shade) b.shade.visible = this.shadows && b.n > 0; if (!b.n) continue;
      for (const a of b.attrs) upTo(a, b.n);
    }
  }

  /** Where a held object goes, in the character's own space (before yaw and position).
   *  In the aim clip it is level and points straight ahead. Otherwise its +Z points along the forearm and +Y is the back of the hand when the arm is raised.
   *  twist must match the twist given to add() when the clip is played as an upper body clip. */
  handMatrix(name: string, clip: ClipName, time: number, bone = 10, out = new THREE.Matrix4(), twist = 0): THREE.Matrix4 {
    const t = this.baked.tracks[name]?.[clip]; if (!t) return out.identity();
    const d = this.baked.data, o = (frameAt(t, time) * BONES + bone) * 12;
    out.set(d[o], d[o + 1], d[o + 2], d[o + 3], d[o + 4], d[o + 5], d[o + 6], d[o + 7], d[o + 8], d[o + 9], d[o + 10], d[o + 11], 0, 0, 0, 1);
    out.multiply(this.grip(name, bone));
    if (OTHER[clip]) { const e = out.elements, x = e[12], y = e[13], z = e[14]; out.makeTranslation(x, y, z); } // held level, pointing dead ahead
    return twist ? out.premultiply(TW.makeRotationY(twist)) : out;
  }
  private grip(name: string, bone: number): THREE.Matrix4 {
    const g = (this.grips[name] ??= []); if (g[bone]) return g[bone];
    const J = this.joints[name], h = new THREE.Vector3(...(J[bone] as [number, number, number])), e = new THREE.Vector3(...(J[Math.max(0, bone - 1)] as [number, number, number]));
    const z = h.clone().sub(e).normalize(), y = new THREE.Vector3(0, 0, 1).addScaledVector(z, -z.z).normalize(), x = y.clone().cross(z);
    return (g[bone] = new THREE.Matrix4().makeBasis(x, y, z).setPosition(h.addScaledVector(z, 0.06)));
  }
  dispose() { for (const b of this.order) { b.geo.dispose(); (b.mesh.material as THREE.Material).dispose(); } for (const L of this.lordMat.values()) for (const m of L) m.dispose(); this.baked.tex.dispose(); this.posed.dispose(); this.group.removeFromParent(); }
}
/** sends the first n of these to the card. The note of how many is kept, since this runs for everyone in every frame */
const notes = new WeakMap<THREE.BufferAttribute, { start: number; count: number }>();
function upTo(a: THREE.BufferAttribute, n: number) { let q = notes.get(a); if (!q) notes.set(a, (q = { start: 0, count: 0 })); q.count = n * a.itemSize; a.updateRanges.length = 0; a.updateRanges.push(q); a.needsUpdate = true; }
/** a number above 0 and up to 1 that stays with one of the Hushed for as long as it is drawn */
const seed = (o?: AddOpts) => { const n = o?.id ?? Math.round((o?.scale ?? 1) * 100), v = Math.sin(n * 12.9898) * 43758.5453; return 0.001 + 0.999 * (v - Math.floor(v)); };
const /** rows for posed bodies */ POSED = 4, TW = new THREE.Matrix4(), /** outfits kept at once by one crowd */ KEEP = 6;

/** every crowd plays the same clips, so they are worked out once */
const played = new WeakMap<object, Map<boolean, Baked>>();
function moves(json: PeoplePack["json"], half: boolean): Baked {
  let hit = played.get(json.meshes); if (!hit) played.set(json.meshes, (hit = new Map())); let b = hit.get(half); if (b) return b;
  const defs: Record<string, { joints: number[][]; lie: number }> = {}; for (const k in json.meshes) { const m = json.meshes[k]; if (!k.endsWith("_lo") && m.joints) defs[k] = { joints: m.joints, lie: Math.min(0.6, Math.max(0.12, (m.max[2] - m.min[2]) * 0.3)) }; }
  hit.set(half, (b = bake(defs, half))); return b;
}
/** the points of a mesh, shared by every crowd that draws it: one copy in memory and one on the graphics card */
const cut = new WeakMap<PeopleMesh, THREE.BufferGeometry>();
function geometry(m: PeopleMesh, bin: ArrayBuffer): THREE.InstancedBufferGeometry {
  let b = cut.get(m); if (!b) cut.set(m, (b = points(m, bin))); const g = new THREE.InstancedBufferGeometry(); for (const k in b.attributes) g.setAttribute(k, b.attributes[k]); g.setIndex(b.index); return g;
}
function points(m: PeopleMesh, bin: ArrayBuffer): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry(), n = m.nv;
  const q = new Uint16Array(bin, m.v, n * 4), p = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) for (let a = 0; a < 3; a++) p[i * 3 + a] = m.min[a] + (q[i * 4 + a] / 65535) * (m.max[a] - m.min[a]);
  let o = m.v + n * 8;
  const next = () => { const r = o; o += n * 4; return r; };
  g.setAttribute("position", new THREE.BufferAttribute(p, 3));
  g.setAttribute("normal", new THREE.BufferAttribute(new Int8Array(bin, next(), n * 4), 4, true));
  g.setAttribute("aCol", new THREE.BufferAttribute(new Uint8Array(bin, next(), n * 4), 4, true));
  g.setAttribute("aMat", new THREE.BufferAttribute(new Uint8Array(bin, next(), n * 4), 4, true));
  g.setAttribute("aJoint", new THREE.BufferAttribute(new Uint8Array(bin, next(), n * 4), 4, false));
  g.setAttribute("aWeight", new THREE.BufferAttribute(new Uint8Array(bin, next(), n * 4), 4, true));
  g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin, m.i, m.ni), 1));
  return g;
}
