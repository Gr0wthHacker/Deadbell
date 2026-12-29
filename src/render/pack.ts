import { supply, type Supply } from "./bytes";
import * as THREE from "three";

/** Model packs: see assets.md for the byte layout. */
interface MeshInfo {
  v: number; nv: number; i: number; ni: number; min: [number, number, number]; max: [number, number, number];
  skin?: boolean; joints?: [number, number, number][]; h?: number;
}
export interface PackJson { meshes: Record<string, MeshInfo>; parts?: Record<string, { f: string; n: string[] }> }

export class Pack {
  private cache = new Map<string, THREE.BufferGeometry>();
  constructor(public json: PackJson, private buf: ArrayBuffer, /** there when the file comes in parts */ public supply?: Supply) {}
  /** a model was asked for before it came, so whatever was built without it has to be built again */ missed = false;
  get names(): string[] { return Object.keys(this.json.meshes); }
  has(name: string): boolean { if (!(name in this.json.meshes)) return false; if (!this.supply || this.supply.has(name)) return true; this.missed = true; return false; }
  info(name: string): MeshInfo {
    const m = this.json.meshes[name];
    if (!m) throw new Error(`No model called "${name}"`);
    return m;
  }
  /** Size of the model in meters. */
  size(name: string): THREE.Vector3 {
    const m = this.info(name);
    return new THREE.Vector3(m.max[0] - m.min[0], m.max[1] - m.min[1], m.max[2] - m.min[2]);
  }
  /** Shared geometry for a model. Do not change it in place; clone first. */
  geometry(name: string): THREE.BufferGeometry {
    const hit = this.cache.get(name);
    if (hit) return hit;
    const m = this.info(name), n = m.nv; if (this.supply && !this.supply.has(name)) throw new Error(`"${name}" has not come yet`);
    const q = new Uint16Array(this.buf, m.v, n * 4);
    const pos = new Float32Array(n * 3);
    const sx = (m.max[0] - m.min[0]) / 65535, sy = (m.max[1] - m.min[1]) / 65535, sz = (m.max[2] - m.min[2]) / 65535;
    for (let i = 0; i < n; i++) {
      pos[i * 3] = m.min[0] + q[i * 4] * sx;
      pos[i * 3 + 1] = m.min[1] + q[i * 4 + 1] * sy;
      pos[i * 3 + 2] = m.min[2] + q[i * 4 + 2] * sz;
    }
    let o = m.v + n * 8;
    const g = new THREE.BufferGeometry();
    g.name = name;
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("normal", new THREE.BufferAttribute(new Int8Array(this.buf, o, n * 4), 4, true)); o += n * 4;
    g.setAttribute("color", new THREE.BufferAttribute(new Uint8Array(this.buf, o, n * 4), 4, true)); o += n * 4;
    g.setAttribute("mat", new THREE.BufferAttribute(new Uint8Array(this.buf, o, n * 4), 4, true)); o += n * 4;
    if (m.skin) {
      g.setAttribute("skinIndex", new THREE.BufferAttribute(new Uint8Array(this.buf, o, n * 4), 4)); o += n * 4;
      g.setAttribute("skinWeight", new THREE.BufferAttribute(new Uint8Array(this.buf, o, n * 4), 4, true));
    }
    g.setIndex(new THREE.BufferAttribute(new Uint16Array(this.buf, m.i, m.ni), 1));
    g.boundingBox = new THREE.Box3(new THREE.Vector3(...m.min), new THREE.Vector3(...m.max));
    g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere());
    this.cache.set(name, g);
    return g;
  }
}

export function parsePack(json: PackJson, buf: ArrayBuffer): Pack { return new Pack(json, buf); }

/** Loads `${base}.json` and its models, for example loadPack("assets/kit"). first: the ones to wait for, all of them if not given */
export async function loadPack(base: string, first?: Iterable<string>): Promise<Pack> { const q = await supply<PackJson>(base, first); return new Pack(q.json, q.bin, q.supply); }

/** One set of values shared by every kit material. Update once a frame. */
export const kitUniforms = {
  uPlayer: { value: new THREE.Vector3() },
  uCam: { value: new THREE.Vector3(0, 20, 14) },
  /** 1 turns on see-through for whatever stands between camera and player */
  uFade: { value: 0 },
  uFadeR: { value: 2.1 },
  /** strength of everything that glows (windows, lamps, screens) */
  uGlow: { value: 1.6 },
};

export interface KitMaterialOpts {
  /** strength of surface grain, default 1 */
  grain?: number;
  /** let this material turn see-through in front of the player, default true */
  fade?: boolean;
  side?: THREE.Side;
  transparent?: boolean; opacity?: number;
  /** extra shader edits, run after the kit's own (instanced skinning, wind, hit flash) */
  extend?: (shader: THREE.WebGLProgramParametersWithUniforms) => void;
  /** needed with extend so three can tell the programs apart */
  key?: string;
}

const VERT_PARS = /* glsl */ `
attribute vec4 mat;
varying vec4 vMat;
varying vec3 vWPos;
varying vec3 vWNor;
`;
const VERT_COLOR = /* glsl */ `
vMat = mat;
vColor = vec4( pow( color.rgb, vec3( 2.2 ) ), 1.0 );
#ifdef USE_INSTANCING_COLOR
  vColor.rgb *= mix( vec3( 1.0 ), instanceColor.rgb, mat.w );
#endif
`;
const VERT_WORLD = /* glsl */ `
#include <project_vertex>
{
  vec4 kp = vec4( transformed, 1.0 );
  vec3 kn = objectNormal;
  #ifdef USE_INSTANCING
    kp = instanceMatrix * kp;
    kn = mat3( instanceMatrix ) * kn;
  #endif
  vWPos = ( modelMatrix * kp ).xyz;
  vWNor = mat3( modelMatrix ) * kn;
}
`;
const FRAG_PARS = /* glsl */ `
varying vec4 vMat;
varying vec3 vWPos;
varying vec3 vWNor;
uniform vec3 uPlayer;
uniform vec3 uCam;
uniform float uFade;
uniform float uFadeR;
uniform float uGlow;
float kHash( vec3 p ) { p = fract( p * vec3( 0.1031, 0.1030, 0.0973 ) ); p += dot( p, p.yxz + 33.33 ); return fract( ( p.x + p.y ) * p.z ); }
float kNoise( vec3 p ) {
  vec3 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f );
  return mix( mix( mix( kHash( i ), kHash( i + vec3( 1, 0, 0 ) ), f.x ), mix( kHash( i + vec3( 0, 1, 0 ) ), kHash( i + vec3( 1, 1, 0 ) ), f.x ), f.y ),
              mix( mix( kHash( i + vec3( 0, 0, 1 ) ), kHash( i + vec3( 1, 0, 1 ) ), f.x ), mix( kHash( i + vec3( 0, 1, 1 ) ), kHash( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z );
}
float kBayer( vec2 p ) {
  ivec2 q = ivec2( mod( p, 4.0 ) );
  int b = q.x + q.y * 4;
  float m[16] = float[16]( 0., 8., 2., 10., 12., 4., 14., 6., 3., 11., 1., 9., 15., 7., 13., 5. );
  return ( m[ b ] + 0.5 ) / 16.0;
}
`;
const FRAG_FADE = /* glsl */ `
#ifdef KIT_FADE
if ( uFade > 0.0 ) {
  vec3 ax = uCam - uPlayer;
  float L = length( ax ); ax /= L;
  vec3 rel = vWPos - uPlayer - vec3( 0.0, 0.7, 0.0 );
  float t = dot( rel, ax );
  float d = length( rel - ax * t );
  float hide = smoothstep( 0.5, 1.1, t ) * ( 1.0 - smoothstep( uFadeR * 0.65, uFadeR * 1.25, d ) ) * smoothstep( uPlayer.y + 0.5, uPlayer.y + 0.8, vWPos.y )
    * smoothstep( -0.1, 0.4, vWPos.z - uPlayer.z ); // the camera looks from the south, so what is north of the player never hides them
  if ( hide * uFade * 0.86 > kBayer( gl_FragCoord.xy ) ) discard;
}
#endif
`;
const FRAG_GRAIN = /* glsl */ `
#include <color_fragment>
#ifdef KIT_GRAIN
{
  float g = kNoise( vWPos * 9.0 ) * 0.55 + kNoise( vWPos * 31.0 ) * 0.45;
  float big = kNoise( vWPos * 1.3 );
  diffuseColor.rgb *= 1.0 + ( ( g - 0.5 ) * 0.22 + ( big - 0.5 ) * 0.16 ) * KIT_GRAIN * ( 1.0 - vMat.z );
}
#endif
`;

/** Standard lit material that reads surface values from the model itself. */
export function kitMaterial(o: KitMaterialOpts = {}): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 1, side: o.side ?? THREE.FrontSide, transparent: !!o.transparent, opacity: o.opacity ?? 1 });
  const grain = o.grain ?? 1, fade = o.fade ?? true;
  m.defines = { ...(m.defines ?? {}) };
  if (grain > 0) m.defines.KIT_GRAIN = grain.toFixed(3);
  if (fade) m.defines.KIT_FADE = 1;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, kitUniforms);
    s.vertexShader = s.vertexShader
      .replace("#include <common>", `#include <common>\n${VERT_PARS}`)
      .replace("#include <color_vertex>", VERT_COLOR)
      .replace("#include <project_vertex>", VERT_WORLD);
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", `#include <common>\n${FRAG_PARS}`)
      .replace("#include <clipping_planes_fragment>", `#include <clipping_planes_fragment>\n${FRAG_FADE}`)
      .replace("#include <color_fragment>", FRAG_GRAIN)
      .replace("#include <roughnessmap_fragment>", "float roughnessFactor = roughness * clamp( vMat.x, 0.08, 1.0 );")
      .replace("#include <metalnessmap_fragment>", "float metalnessFactor = metalness * vMat.y;")
      .replace("#include <emissivemap_fragment>", "totalEmissiveRadiance += vColor.rgb * vMat.z * uGlow;");
    o.extend?.(s);
  };
  m.customProgramCacheKey = () => `kit|${grain}|${fade}|${o.key ?? ""}`;
  return m;
}
