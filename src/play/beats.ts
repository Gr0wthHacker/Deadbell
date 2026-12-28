/** When a hand does something you would hear, for each weapon. The hands (render/holds.ts) and the sounds both go by this table, so eye and ear agree.
 *  Nothing here is read by the simulation: a shot always leaves in the tick the trigger goes, and only the body follows. */
import { WEAPONS, type WeaponId } from "../core/data";

export type BeatWhat = /** the empty one comes away, or the lid opens */ "out" | /** a full one goes in */ "in" | /** latch, bolt, lid or lever snaps home */ "close" | /** a handle or a string is pulled round or back */ "crank" | /** something loose or liquid is tipped in */ "pour" | /** a spring is wound */ "wind";
export interface ReloadBeat { /** how far through the reload, 0 to 1 */ at: number; what: BeatWhat }
export interface Beats {
  /** seconds from the trigger to the shot. Always 0 */ fire: 0;
  /** seconds after a shot when the action is worked by hand: lever, pump, string, crank. For the plain rate of fire, see rackAt */ rack?: number;
  reload: ReloadBeat[];
  /** the blow of a gun that is swung or shoved, seconds after the trigger */ swing?: { hit: number };
  /** when a gadget or bell leaves the hand, seconds after the throw */ throw: { let: number };
}
const T = { let: 0.07 }, r = (...q: [number, BeatWhat][]): ReloadBeat[] => q.map(([at, what]) => ({ at, what }));

export const BEATS: Record<WeaponId, Beats> = {
  nailer: { fire: 0, reload: r([0.18, "out"], [0.6, "in"], [0.86, "close"]), throw: T },
  crossbow: { fire: 0, rack: 0.36, reload: r([0.16, "out"], [0.5, "in"], [0.84, "crank"]), throw: T },
  repeater: { fire: 0, rack: 0.1, reload: r([0.16, "out"], [0.36, "in"], [0.52, "in"], [0.68, "in"], [0.88, "close"]), throw: T },
  scattergun: { fire: 0, rack: 0.3, reload: r([0.14, "out"], [0.36, "in"], [0.52, "in"], [0.68, "in"], [0.88, "close"]), throw: T },
  burner: { fire: 0, reload: r([0.18, "out"], [0.56, "in"], [0.74, "crank"], [0.88, "close"]), throw: T },
  arcrod: { fire: 0, reload: r([0.2, "out"], [0.56, "in"], [0.74, "crank"], [0.86, "crank"]), throw: T },
  sawcaster: { fire: 0, rack: 0.4, reload: r([0.16, "out"], [0.54, "in"], [0.72, "crank"], [0.86, "close"]), throw: T },
  thumper: { fire: 0, rack: 0.5, reload: r([0.14, "out"], [0.36, "in"], [0.54, "in"], [0.7, "in"], [0.88, "close"]), throw: T },
  whip: { fire: 0, reload: r([0.24, "crank"], [0.5, "crank"], [0.76, "crank"]), swing: { hit: 0.1 }, throw: T },
  tramdoor: { fire: 0, reload: r([0.28, "out"], [0.62, "crank"], [0.86, "close"]), swing: { hit: 0.09 }, throw: T },
  icebox: { fire: 0, reload: r([0.16, "out"], [0.42, "pour"], [0.86, "close"]), throw: T },
  wiregun: { fire: 0, rack: 0.4, reload: r([0.18, "out"], [0.52, "in"], [0.7, "crank"], [0.86, "crank"]), throw: T },
  treadle: { fire: 0, reload: r([0.14, "out"], [0.4, "in"], [0.6, "wind"], [0.72, "wind"], [0.88, "close"]), throw: T },
  harpoon: { fire: 0, rack: 0.42, reload: r([0.2, "crank"], [0.36, "crank"], [0.62, "in"], [0.88, "close"]), throw: T },
  hose: { fire: 0, reload: r([0.14, "out"], [0.42, "in"], [0.62, "crank"], [0.76, "crank"], [0.88, "crank"]), throw: T },
  gramophone: { fire: 0, reload: r([0.16, "out"], [0.42, "in"], [0.6, "wind"], [0.72, "wind"], [0.86, "wind"]), throw: T },
  kegler: { fire: 0, rack: 0.55, reload: r([0.16, "out"], [0.46, "in"], [0.7, "crank"], [0.88, "close"]), throw: T },
  tarpot: { fire: 0, rack: 0.5, reload: r([0.16, "out"], [0.44, "pour"], [0.86, "close"]), throw: T },
  flock: { fire: 0, reload: r([0.16, "out"], [0.42, "in"], [0.6, "wind"], [0.73, "wind"], [0.88, "close"]), throw: T },
  spiker: { fire: 0, reload: r([0.18, "out"], [0.5, "in"], [0.74, "crank"], [0.88, "close"]), throw: T },
};
/** Seconds after a shot when the action is worked, at this many shots a second, or -1 when it is not. Faster guns are worked faster; past three times as fast nobody could, so it is not shown or heard. */
export const rackAt = (id: WeaponId, rate = WEAPONS[id].rate): number => { const q = BEATS[id].rack; if (q === undefined) return -1; const k = WEAPONS[id].rate / Math.max(0.01, rate); return k < 0.34 ? -1 : q * Math.min(1, k); };
/** The beats passed between two moments of a reload, a and b from 0 to 1 */
export const beatsIn = (id: WeaponId, a: number, b: number): ReloadBeat[] => BEATS[id].reload.filter((q) => q.at > a && q.at <= b);
