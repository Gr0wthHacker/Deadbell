/** Who the ten are: how each one plays, what brings them to the depot, and the one free ride with the two that are sold. */
import { JOIN, RINGER_IDS, RINGERS, SOLD_RINGERS, type RingerId } from "./data";
import type { ModeState } from "./modes";

export interface Play { /** one line on how it feels to ride as them */ like: string; /** their big move */ big: string; bigLine: string; /** a find or a room whose picture stands in for the big move */ pic: string; /** 1 easy to pick up, 3 takes practice */ hard: 1 | 2 | 3; /** what a level brings, every ten levels */ grow: string }
export const PLAYS: Record<RingerId, Play> = {
  mara: { like: "Ring often, and shoot them in the back", big: "The Great Bell", bigLine: "Flings everything away and stuns it", pic: "room_belltower", hard: 1, grow: "Bells recharge faster" },
  wren: { like: "Creep up behind them, one by one", big: "Gone", bigLine: "Six seconds unseen. Walk up and take them down", pic: "find_lightstep", hard: 2, grow: "More critical hits" },
  odell: { like: "Get loud, then hit harder the louder it is", big: "Crescendo", bigLine: "Seven seconds of double speed and no reloading", pic: "find_fortissimo", hard: 2, grow: "More damage" },
  ash: { like: "Set the street alight and stand in it", big: "Ring of Fire", bigLine: "Fire bursts out and keeps burning around you", pic: "find_whitehot", hard: 1, grow: "Hazards hit harder" },
  juno: { like: "Dash, strike, dash again", big: "Express", bigLine: "A ghost tram takes everyone on the line you aim at", pic: "tram_ghost", hard: 3, grow: "Runs faster" },
  bram: { like: "Get in close and look after people", big: "Open Ground", bigLine: "Holes open in a ring. Small ones go under, big ones get stuck", pic: "find_rooted", hard: 1, grow: "Takes less damage" },
  tilda: { like: "The right gadget at the right second", big: "Stop the Clock", bigLine: "Four seconds where only you move, then every hit lands at once", pic: "find_overclock", hard: 2, grow: "Hazards hit harder" },
  hollis: { like: "Fight by the lamps, or bring your own fire", big: "Harbor Light", bigLine: "A beam sweeps round twice. It blinds them and burns them", pic: "job_lamps", hard: 1, grow: "Bells reach further" },
  vesper: { like: "Let them chase the wrong one", big: "Final Trick", bigLine: "You slip away. Three doubles draw a crowd each, then burst", pic: "find_encore", hard: 3, grow: "Bells ring longer" },
  cass: { like: "Button fetches while you fight", big: "Everyone Out", bigLine: "A dozen wind-up dogs chase the crowd for seven seconds", pic: "find_restless", hard: 1, grow: "Healing works better" },
};
/** the eight that playing brings */
export const EARNED: RingerId[] = RINGER_IDS.filter((r) => !SOLD_RINGERS.includes(r));
export const HARD = ["", "Easy to pick up", "Takes a ride or two", "Takes practice"] as const;
export const EVEN = "Different, not stronger. In tests on the same streets both score about the same as the rest";
export const EVEN_BOARD = "Everyone rides as the same Ringer with the same kit, so there is nothing to own";

export interface Joins { ringersOwned: RingerId[]; lineOpen: number; rescued: number; nextPerson?: number; modes?: ModeState; tried?: RingerId[]; trial?: RingerId | null }
/** people brought home over time, those since moved on included */
export const peopleHome = (s: Joins) => Math.max(s.rescued, (s.nextPerson ?? 1) - 1);
/** side rides won over time, all five kinds */
export const sidesWon = (s: Joins) => Object.values(s.modes?.best ?? {}).reduce((n, b) => n + (b?.wins ?? 0), 0);
export const isSold = (id: RingerId) => SOLD_RINGERS.includes(id);
export interface Way { /** what has been done and what it takes. Nothing for the two that are sold */ have: number; of: number; /** what it takes, "Joins at line 14" */ text: string; /** how far along, "9 of 15 people home" */ now: string; cents?: number }
/** What brings this one to the depot, and how far along that is. */
export function wayTo(s: Joins, id: RingerId): Way {
  const j = JOIN[id];
  if ("line" in j) return { have: Math.min(j.line, s.lineOpen), of: j.line, text: `Joins at line ${j.line}`, now: `You are on line ${Math.min(30, s.lineOpen)}` };
  if ("people" in j) { const have = Math.min(j.people, peopleHome(s)); return { have, of: j.people, text: `Joins when ${j.people} people are home`, now: `${have} of ${j.people} people home` }; }
  if ("sides" in j) { const have = Math.min(j.sides, sidesWon(s)); return { have, of: j.sides, text: `Joins after ${j.sides} side rides won`, now: `${have} of ${j.sides} side rides won` }; }
  return { have: 0, of: 0, text: "Sold in the store", now: "Not on sale yet", cents: j.cents };
}
/** has this one been earned? */
export const earned = (s: Joins, id: RingerId) => { if (isSold(id)) return false; const w = wayTo(s, id); return w.have >= w.of; };
/** Lets in everyone who has been earned. Returns who is new. */
export function welcome(s: Joins): RingerId[] { const out = RINGER_IDS.filter((id) => !s.ringersOwned.includes(id) && earned(s, id)); s.ringersOwned.push(...out); return out; }
/** Who can ride at all at this line, for tests and tools */
export const ridersAt = (line: number): RingerId[] => RINGER_IDS.filter((r) => { const j = JOIN[r]; return "line" in j ? j.line <= line : line >= 14 && !isSold(r); });

// ------------------------------------------------------------------ one free ride with each of the two
/** may this one be tried? Once each, on a line ride, and only while they are not yours */
export const canTry = (s: Joins, id: RingerId) => isSold(id) && !s.ringersOwned.includes(id) && !(s.tried ?? []).includes(id);
export function setTrial(s: Joins, id: RingerId): string { if (s.ringersOwned.includes(id)) return `${RINGERS[id].name} already lives here`; if (!isSold(id)) return wayTo(s, id).text; if (!canTry(s, id)) return "That free ride is used"; s.trial = id; return ""; }
/** who rides on the next line ride */
export const nextRider = (s: Joins & { ringer: RingerId }): RingerId => (s.trial && canTry(s, s.trial) ? s.trial : s.ringer);
/** the free ride is over, however it went */
export function usedTrial(s: Joins, id: RingerId): void { if (!(s.tried ??= []).includes(id)) s.tried.push(id); if (s.trial === id) s.trial = null; }
export function readTried(v: unknown): RingerId[] { return Array.isArray(v) ? SOLD_RINGERS.filter((r) => v.includes(r)) : []; }
export const priceOf = (cents: number) => `$${(cents / 100).toFixed(2)}`;
