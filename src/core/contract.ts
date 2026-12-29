/** Shapes shared by the simulation, the lasting progression, the server and the screens. */
import type { BellId, FoeId, GadgetId, RingerId, WeaponId } from "./data";
import type { ZoneSpec } from "./gen/zone";
import type { StreetId } from "./street";
import type { Kit } from "./parts";
import type { TrickId } from "./tricks";
import type { LookId, Mate } from "./people";

/** Lasting growth, already added up. Everything is 1 (or 0) on equal-kit boards. */
export interface Stats {
  dmg: number; hp: number; resist: number; crit: number; critDmg: number;
  bellCd: number; bellTime: number; bellReach: number; gadget: number; hazard: number; run: number; heal: number; luck: number; xp: number;
  /** padded clothes: share taken off blasts, acid bursts and fire, 0 to 0.6, and how much louder a step is. Missing: none */ blast?: number; step?: number;
  /** what the welds on the guns in hand add to Power. The street never reads it: there the gun itself is stronger */ arms?: number;
}
export const FLAT_STATS: Stats = { dmg: 1, hp: 1, resist: 0, crit: 0, critDmg: 1.5, bellCd: 1, bellTime: 1, bellReach: 1, gadget: 0, hazard: 1, run: 1, heal: 1, luck: 0, xp: 1 };

export interface ZoneConfig {
  spec: ZoneSpec;
  ringer: RingerId; weapons: WeaponId[]; bell: BellId; gadget: GadgetId | null;
  /** what is welded to what, and the bag, carried in from earlier stops */ kit?: Kit; /** what is carried comes home: never on equal-kit boards */ keeps?: boolean; /** who rides along, at most three */ crew?: Mate[];
  /** finds carried in from earlier stops */
  finds: string[]; level: number; xp: number; rerolls: number;
  /** health on arrival, 0 to 1 */
  hp: number;
  stats: Stats;
  /** foe health and damage multipliers for this zone level */
  foeHp: number; foeDmg: number;
  ranked: boolean;
  /** falls in a row on this line have earned a box at the first stop: 1 for two pieces of junk to choose from, 2 for a gun or a piece */ help?: number;
  /** weapons the draft may offer */
  pool: WeaponId[]; /** what is left of the boss that hunts on this ride, 0 to 1. Missing: all of it */ hunt?: number;
}
export interface ZoneResult {
  cleared: boolean; died: boolean; seconds: number;
  score: number; parts: { kills: number; peals: number; job: number; side: number; caches: number; tricks: number; time: number; health: number; rules: number };
  kills: number; hazardKills: number; takedowns: number; killsBy: Partial<Record<FoeId, number>>;
  noise: number; stirMax: number; bestPeal: number;
  scrap: number; bronze: number; meds: number; rescued: number; drops: number;
  finds: string[]; level: number; xp: number; rerolls: number; hp: number; weapons: WeaponId[]; bell: BellId; gadget: GadgetId | null;
  /** how far a side ride got, 0 to 1 */ goal?: number; /** street events won. Missing in runs kept from before the field book */ street?: StreetId[];
  kit?: Kit; /** who of the crew was hurt, by id */ crewDown?: number[]; /** faces of the people brought to the tram */ met?: LookId[]; tricks?: Partial<Record<TrickId, number>>; /** pairs of guns joined, see HYBRID */ welds?: string[]; hordes?: number; /** share added to the job for holding the tram doors, in percent */ doors?: number;
  /** bells thrown */ rung?: number; /** after a fall: what struck last, a foe or a cause */ by?: string; /** after a fall: how much of the job or the boss was done, 0 to 1 */ near?: number; /** what is left of the boss that hunts on this ride */ hunter?: number;
}
/** How finely a player aims: steps to a full turn, and steps from the player to the end of a throw or shot. */
export const AIM = 256, FAR = 63;
/** One tick of player input. dir is in 64ths of a turn, aim in steps of AIM, dist 0 (not aimed) to FAR. */
export interface Input {
  dir: number; mag: 0 | 1 | 2;
  /** bit flags, see B */
  b: number; aim: number; dist: number;
  /** draft choice: 0 none, 1-3 pick, 4 reroll, 5 skip. In the street, 6 reloads and 7 is the big move, with aim 1 the bench, or with dist 1 the bag, and with aim 2 or more it sets off thing number aim less 2. aim 254 trades a gun for the one on the ground, dist 0 the one in use, 1 or 2 that hand, 255 puts that one in the bag, or opens a full one. On the bench: 1 joins aim and dist, 2 swaps, 3 takes apart, 4 presses the junk whose bits are set in aim into a gun, 5 leaves. In the bag: 1 aim and dist trade places, 2 puts aim down, 3 scraps it, 4 scraps all junk, 5 closes */
  pick: number;
}
export const B = { bell: 1, dash: 2, gadget: 4, swap: 8, trigger: 16, /** no shooting unless fire is pressed */ hold: 32, quit: 64, /** shoot where aim points */ fire: 128 } as const;
