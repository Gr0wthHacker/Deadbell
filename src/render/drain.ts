/** While Tilda holds the clock the street loses its color and the Ringers keep theirs. How much is gone rides on the exposure, in steps of 16, so no material needs a value of its own and nothing is compiled again.
 *  Import it before the first shader is made. */
import * as THREE from "three";
const STEPS = 60;
{ const C = THREE.ShaderChunk as Record<string, string>, k = "tonemapping_pars_fragment"; if (!C[k].includes("tmKeep")) C[k] = C[k].replace("uniform float toneMappingExposure;", "uniform float toneMappingExposure;\n/** 1: keeps its color */\nfloat tmKeep = 0.0;").replace("color *= toneMappingExposure / 0.6;", `float tmD = floor( toneMappingExposure / 16.0 ) * ${(1 / STEPS).toFixed(6)} * ( 1.0 - tmKeep );\n\tcolor *= mod( toneMappingExposure, 16.0 ) / 0.6;`).replace("color = ACESOutputMat * color;", "color = ACESOutputMat * color;\n\tif ( tmD > 0.0 ) color = mix( color, dot( max( color, 0.0 ), vec3( 0.3, 0.59, 0.11 ) ) * vec3( 0.74, 0.86, 0.98 ), tmD );"); }
/** the exposure to set. gone: 0 all color, 1 none */
export const drained = (exposure: number, gone: number) => exposure + 16 * Math.round(gone * STEPS);
