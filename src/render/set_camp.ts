/** The corner of the platform where people live: fire, seats, bedding, what they own. Placed from the kit (art/kit_camp.py) */
import { FIRE, PY, type Build } from "./stage_sets";

export function camp(b: Build) {
  const { x, z } = FIRE, Y = PY, WARM = 0xffc078;
  // the fire, the kettle over it and the two who always sit there
  b.put("camp_fire", x, Y, z, 0.4).put("camp_tripod", x, Y, z, 1.32);
  b.put("camp_log", x - 0.22, Y, z - 1.16, 0.08).put("camp_crate", x - 1.36, Y, z + 0.12, 1.45);
  b.flat = true; b.put("camp_rug", x - 1.28, Y + 0.036, z - 0.62, 0.72); b.flat = false;
  b.put("camp_sofa", x - 1.62, Y, z - 1.28, 0.74).put("camp_lute", x - 0.86, Y, z - 1.62, 0.5);
  b.put("camp_table", x - 1.28, Y, z + 1.12, 0.3).put("camp_lantern", x - 1.46, Y + 0.465 + 0.35, z + 0.97, 0.4, 0.77); b.lamp(x - 1.28 - 0.18, Y + 0.63, z + 1.12 - 0.15, 0.5, WARM, 0.7, 1.3, Y + 0.03);
  b.put("camp_boots", x - 0.5, Y, z + 0.98, 0.5);
  b.flat = true; b.put("camp_dogbed", x + 0.98, Y + 0.03, z + 0.08, -0.5); b.flat = false;
  // behind them: wireless, wood, washing
  b.put("camp_radio", x - 2.62, Y, z - 1.3, 0.62); b.lamp(x - 2.5, Y + 0.68, z - 1.1, 0.28, WARM, 0.5);
  b.put("camp_wood", x - 2.75, Y, z + 0.62, 1.15);
  const A = [-4.85, -2.05], B = [-2.06, -2.3], r = Math.atan2(-(B[1] - A[1]), B[0] - A[0]);
  b.put("camp_pole", A[0], Y, A[1], 0.2).put("camp_pole", B[0], Y, B[1], Math.PI + r).put("camp_washing", (A[0] + B[0]) / 2, Y + 2.13, (A[1] + B[1]) / 2, r);
  b.put("camp_lantern", A[0] + 0.13, Y + 2.2, A[1]); b.lamp(A[0] + 0.13, Y + 1.93, A[1], 0.6, WARM, 0.75, 1.6, Y + 0.03);
  b.put("camp_herbs", B[0] + 0.62, Y, B[1] + 0.02, 0.05);
  // a bed for whoever has the watch after midnight
  b.put("camp_bunk", x - 4.6, Y, z - 1.35, 0.12);
}
