/** The station itself: roof, columns, lamps, clock, bell, boards. Placed from the kit (art/kit_station.py) */
import { PY, type Build } from "./stage_sets";

/** the last column carries the bell; the others stand every BAY to its left */
const COL = { x: -0.05, z: -2.25 }, BAY = 3.2, BAYS = 4, WARM = [0xffc878, 0xffb055, 0xffd9a0];

export function station(b: Build) {
  // the canopy over the living side
  const { x, z } = COL;
  for (let i = 0; i <= BAYS; i++) b.put("st_col", x - i * BAY, PY, z);
  for (let i = 0; i < BAYS; i++) { b.put("st_bay", x - i * BAY, PY, z); b.flat = true; b.put(i % 2 ? "st_glass_b" : "st_glass_a", x - i * BAY, PY, z); b.flat = false; }
  b.put("st_gable", x, PY, z); b.put("st_clock", x + 0.09, PY + 2.62, z);
  b.lamp(x + 0.65, PY + 2.29, z + 0.12, 0.42, 0xffe2b0, 0.3);
  for (const [lx, lz, h] of [[-1.65, -0.9, 3.2], [-4.85, -0.9, 3.2], [-8.05, -0.9, 3.2], [-11.25, -0.9, 3.2]] as const) { b.flat = true; b.put("st_pendant", lx, PY + h, lz, lx); b.flat = false; b.lamp(lx, PY + h - 0.66, lz, 0.75, 0xffc478, 0.75, 2.6, PY + 0.05); }
  b.put("st_bench", -6.6, PY, -1.75, 0.03).put("st_tub", -8.5, PY, -1.9).put("st_bench", -12, PY, -1.75, -0.04);
  // the open side: lamp, trade counter, name, luggage, the booth, boards
  b.put("st_post", 2.6, PY, -2.2); b.lamp(3.22, PY + 3.12, -2.2, 1.1, 0xffc478, 0.85, 3, PY + 0.05);
  b.put("st_tub", 1.75, PY, -1.95, 0.8).put("st_trade", 2.85, PY, -0.72, 0.18); b.lamp(3.42, PY + 0.9, -0.99, 0.4, 0xffb866, 0.5, 1.2, PY + 0.05);
  b.put("st_name", 3.72, PY, -2.45).put("st_crates", 4.45, PY, -1.4, -0.12).put("st_trolley", 5.6, PY, 0.35, 0.45);
  b.put("st_kiosk", 7.1, PY, -1.55, -0.2); b.lamp(7.05, PY + 1.95, -0.85, 0.9, 0xffb866, 0.4, 2.4, PY + 0.05).put("st_tub", 8.75, PY, -1.2, 2).put("st_notice", 10, PY, -2.0, -0.12).put("st_bench", 11.9, PY, -1.9, -0.05);
  b.put("st_post", 9, PY, -2.4); b.lamp(9.62, PY + 3.12, -2.4, 1.1, 0xffc478, 0.8, 3, PY + 0.05);
  b.string([x + 0.4, PY + 3.3, z - 1], [2.6, PY + 3.55, -2.2], 0.28, 7, WARM).string([2.6, PY + 3.55, -2.2], [7.1, PY + 3.3, -1.55], 0.42, 11, WARM).string([7.1, PY + 3.3, -1.55], [9, PY + 3.55, -2.4], 0.2, 6, WARM);
}
