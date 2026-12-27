/** Clever kills with names. Each pays points, less for every repeat in the same zone, and charges the signature move. */
export type TrickId = "house" | "chain" | "dinner" | "alarm" | "strike" | "timber" | "crane" | "doors" | "bath" | "knock" | "goal" | "fry" | "ghost" | "weld";
export interface Trick { id: TrickId; name: string; line: string; score: number }
const T = (id: TrickId, name: string, line: string, score: number): Trick => ({ id, name, line, score });
export const TRICKS: Record<TrickId, Trick> = {
  house: T("house", "Full house", "One blast brings down seven", 255),
  chain: T("chain", "Chain reaction", "One blast sets off another, and that one kills two", 290),
  dinner: T("dinner", "Dinner bell", "Blow up five of them around a ringing bell", 255),
  alarm: T("alarm", "False alarm", "A car takes six of them with it", 255),
  strike: T("strike", "Strike", "One rolling drum knocks down five", 320),
  timber: T("timber", "Timber", "Something tall falls on three", 320),
  crane: T("crane", "Special delivery", "A crane load lands on four", 350),
  doors: T("doors", "Mind the doors", "One tram takes six", 350),
  bath: T("bath", "Bath time", "Burst a hydrant beside a live cable and shock three", 415),
  knock: T("knock", "Knock knock", "Two are standing behind a wall when it opens", 320),
  goal: T("goal", "Own goal", "A boss flattens three of its own", 385),
  fry: T("fry", "Flash fry", "Nine burn down in a moment", 225),
  ghost: T("ghost", "Not a sound", "Five takedowns before anyone notices", 350),
  weld: T("weld", "Mad science", "Join two guns, or find a junk recipe", 190),
};
export const TRICK_IDS = Object.keys(TRICKS) as TrickId[];
