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
  mara: { h: 1.8, shoulder: 0.255, arm: 0.074, fore: 0.06, chest: [0.196, 0.158, 0], belly: [0.176, 0.142, 0], waist: [0.176, 0.146, 0], neck: 0.128, head: { w: 0.121, d: 0.130, z: 0.016, y: 1.644, top: 1.791 }, boot: 1.12, back: 0.33 },
  wren: { h: 1.73, shoulder: 0.225, arm: 0.064, fore: 0.052, chest: [0.182, 0.146, 0], belly: [0.158, 0.134, 0], waist: [0.152, 0.13, 0], neck: 0.13, head: { w: 0.110, d: 0.121, z: 0.030, y: 1.570, top: 1.721 }, boot: 1.0, back: 0.26 },
  odell: { h: 2.04, shoulder: 0.34, arm: 0.09, fore: 0.075, chest: [0.242, 0.188, 0.016], belly: [0.236, 0.2, 0.016], waist: [0.236, 0.196, 0.016], neck: 0.14, head: { w: 0.110, d: 0.128, z: 0.030, y: 1.772, top: 1.932 }, boot: 1.22, back: 0 },
  ash: { h: 1.83, shoulder: 0.27, arm: 0.082, fore: 0.07, chest: [0.212, 0.164, 0.008], belly: [0.206, 0.166, 0.008], waist: [0.21, 0.172, 0.008], neck: 0.14, head: { w: 0.110, d: 0.122, z: 0.024, y: 1.659, top: 1.825 }, boot: 1.18, back: 0.31 },
  juno: { h: 1.78, shoulder: 0.225, arm: 0.072, fore: 0.06, chest: [0.19, 0.152, 0], belly: [0.172, 0.14, 0], waist: [0.176, 0.144, 0], neck: 0.128, head: { w: 0.110, d: 0.116, z: 0.028, y: 1.594, top: 1.759 }, boot: 1.06, back: 0 },
  bram: { h: 2.09, shoulder: 0.44, arm: 0.108, fore: 0.09, chest: [0.33, 0.24, 0.012], belly: [0.322, 0.262, 0.012], waist: [0.322, 0.262, 0.012], neck: 0.18, head: { w: 0.140, d: 0.149, z: 0.019, y: 1.884, top: 2.036 }, boot: 1.42, back: 0.32 },
  tilda: { h: 1.55, shoulder: 0.205, arm: 0.066, fore: 0.052, chest: [0.176, 0.146, 0.006], belly: [0.184, 0.156, 0.006], waist: [0.182, 0.156, 0.006], neck: 0.115, head: { w: 0.110, d: 0.125, z: 0.021, y: 1.344, top: 1.476 }, boot: 0.94, back: 0.24 },
  hollis: { h: 2.02, shoulder: 0.29, arm: 0.074, fore: 0.06, chest: [0.215, 0.165, 0.004], belly: [0.2, 0.158, 0.004], waist: [0.2, 0.16, 0.002], neck: 0.14, head: { w: 0.110, d: 0.123, z: 0.028, y: 1.864, top: 2.014 }, boot: 1.2, back: 0.3 },
  vesper: { h: 2.09, shoulder: 0.245, arm: 0.066, fore: 0.052, chest: [0.188, 0.142, 0.002], belly: [0.17, 0.14, 0.002], waist: [0.17, 0.142, 0.002], neck: 0.12, head: { w: 0.110, d: 0.128, z: 0.016, y: 1.744, top: 1.896 }, boot: 1.02, back: 0 },
  cass: { h: 1.77, shoulder: 0.265, arm: 0.082, fore: 0.07, chest: [0.206, 0.158, 0.004], belly: [0.198, 0.16, 0.008], waist: [0.194, 0.158, 0.006], neck: 0.13, head: { w: 0.110, d: 0.119, z: 0.025, y: 1.594, top: 1.758 }, boot: 1.2, back: 0 },
};
/** The body of a Ringer, Mara's for a name that has none */
export const bodyOf = (who: string): Body => BODIES[who] ?? BODIES.mara;
