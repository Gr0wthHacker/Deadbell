/** Sizes of the ten Ringers over their own clothes, in meters, standing at rest and facing +z. For whatever is fitted on them: padding, armor, capes, crowns.
 *  Joints come from the mesh itself (people.json); these are the outsides. All widths and depths are half sizes from the middle. */
export type Wdz = [w: number, d: number, z: number];
export interface Body {
  /** top of everything, hat included */ h: number;
  /** out to the outside of the sleeve at the shoulder */ shoulder: number; /** thickness of the upper arm with its sleeve */ arm: number; /** of the forearm */ fore: number;
  /** half width, half depth, how far forward its middle sits */ chest: Wdz; belly: Wdz; waist: Wdz;
  /** radius round the collar */ neck: number;
  /** the head with hair: half width, half depth, how far forward, and the heights of its middle and its top without a hat */ head: { w: number; d: number; z: number; y: number; top: number };
  /** size of the boots, 1 is a small foot */ boot: number;
  /** what the back carries reaches this far behind the middle. 0: nothing */ back: number;
}
export const BODIES: Record<string, Body> = {
  mara: { h: 1.87, shoulder: 0.255, arm: 0.074, fore: 0.06, chest: [0.196, 0.158, 0], belly: [0.176, 0.142, 0], waist: [0.176, 0.146, 0], neck: 0.128, head: { w: 0.125, d: 0.14, z: 0.03, y: 1.66, top: 1.8 }, boot: 1.12, back: 0.33 },
  wren: { h: 1.75, shoulder: 0.225, arm: 0.064, fore: 0.052, chest: [0.182, 0.146, 0], belly: [0.158, 0.134, 0], waist: [0.152, 0.13, 0], neck: 0.13, head: { w: 0.12, d: 0.14, z: 0.03, y: 1.586, top: 1.74 }, boot: 1.0, back: 0.26 },
  odell: { h: 2.06, shoulder: 0.34, arm: 0.09, fore: 0.075, chest: [0.242, 0.188, 0.016], belly: [0.236, 0.2, 0.016], waist: [0.236, 0.196, 0.016], neck: 0.14, head: { w: 0.13, d: 0.145, z: 0.04, y: 1.788, top: 1.935 }, boot: 1.22, back: 0 },
  ash: { h: 1.9, shoulder: 0.27, arm: 0.082, fore: 0.07, chest: [0.212, 0.164, 0.008], belly: [0.206, 0.166, 0.008], waist: [0.21, 0.172, 0.008], neck: 0.14, head: { w: 0.12, d: 0.135, z: 0.03, y: 1.675, top: 1.83 }, boot: 1.18, back: 0.31 },
  juno: { h: 1.88, shoulder: 0.225, arm: 0.072, fore: 0.06, chest: [0.19, 0.152, 0], belly: [0.172, 0.14, 0], waist: [0.176, 0.144, 0], neck: 0.128, head: { w: 0.12, d: 0.135, z: 0.03, y: 1.61, top: 1.77 }, boot: 1.06, back: 0 },
  bram: { h: 2.17, shoulder: 0.44, arm: 0.108, fore: 0.09, chest: [0.33, 0.24, 0.012], belly: [0.322, 0.262, 0.012], waist: [0.322, 0.262, 0.012], neck: 0.18, head: { w: 0.14, d: 0.155, z: 0.044, y: 1.9, top: 2.045 }, boot: 1.42, back: 0.32 },
  tilda: { h: 1.63, shoulder: 0.205, arm: 0.066, fore: 0.052, chest: [0.176, 0.146, 0.006], belly: [0.184, 0.156, 0.006], waist: [0.182, 0.156, 0.006], neck: 0.115, head: { w: 0.115, d: 0.13, z: 0.03, y: 1.36, top: 1.5 }, boot: 0.94, back: 0.24 },
  hollis: { h: 2.08, shoulder: 0.29, arm: 0.074, fore: 0.06, chest: [0.215, 0.165, 0.004], belly: [0.2, 0.158, 0.004], waist: [0.2, 0.16, 0.002], neck: 0.14, head: { w: 0.125, d: 0.14, z: 0.04, y: 1.88, top: 2.03 }, boot: 1.2, back: 0.3 },
  vesper: { h: 2.28, shoulder: 0.245, arm: 0.066, fore: 0.052, chest: [0.188, 0.142, 0.002], belly: [0.17, 0.14, 0.002], waist: [0.17, 0.142, 0.002], neck: 0.12, head: { w: 0.115, d: 0.132, z: 0.04, y: 1.76, top: 1.9 }, boot: 1.02, back: 0 },
  cass: { h: 1.81, shoulder: 0.265, arm: 0.082, fore: 0.07, chest: [0.206, 0.158, 0.004], belly: [0.198, 0.16, 0.008], waist: [0.194, 0.158, 0.006], neck: 0.13, head: { w: 0.12, d: 0.135, z: 0.04, y: 1.61, top: 1.8 }, boot: 1.2, back: 0 },
};
/** The body of a Ringer, Mara's for a name that has none */
export const bodyOf = (who: string): Body => BODIES[who] ?? BODIES.mara;
