/** How many things to set off a street has, which kinds, and since when. Plain numbers and small functions: build.ts does the placing. */
import type { BiomeId } from "../data";
import type { MoodId } from "../levels";
import type { Rng } from "../rng";
import type { HazardKind, ZoneSpec } from "./zone";

/** Anything but a cracked wall. */
export type Made = Exclude<HazardKind, "wall">;
/** What a player sets off with the trigger. A cable only waits. */
export const isTrigger = (k: HazardKind) => k !== "cable" && k !== "wall";

// ------------------------------------------------------------------ when
/** The stop each kind first turns up at. One at a time, with room to learn it before the next. */
export const ARRIVES: { k: HazardKind; line: number; stop: number }[] = [
  { k: "drum", line: 1, stop: 0 }, { k: "car", line: 1, stop: 0 }, { k: "wall", line: 1, stop: 1 }, { k: "oil", line: 2, stop: 0 }, { k: "hydrant", line: 2, stop: 2 },
  { k: "cable", line: 3, stop: 1 }, { k: "fall", line: 4, stop: 1 }, { k: "gas", line: 5, stop: 2 }, { k: "crane", line: 11, stop: 0 },
];
const STOPS = 4, at = (line: number, stop: number) => (line - 1) * STOPS + Math.max(0, Math.min(STOPS - 1, stop));
/** a stop that doesn't say which it is counts as the second one */
export const stopOf = (s: { stop?: number }) => s.stop ?? 1;
/** The kinds in play at a stop, oldest first. */
export const kindsAt = (line: number, stop: number): HazardKind[] => ARRIVES.filter((a) => at(a.line, a.stop) <= at(line, stop)).map((a) => a.k);
/** The kinds one zone draws from. A boss is no place for a first lesson, so it stays with those of the line before. A street with a character always has its own. */
export function kindsFor(s: ZoneSpec): HazardKind[] {
  const has = s.job === "boss" ? kindsAt(Math.max(1, s.line - 1), 3) : kindsAt(s.line, stopOf(s)), own = OWN[s.mood ?? "plain"];
  return ARRIVES.map((a) => a.k).filter((k) => (has.includes(k) || own?.[k as Made]) && (k !== "crane" || MENU[s.biome].crane)); // no loads to drop but at the port
}

// ------------------------------------------------------------------ what each place has
/** How common each kind is, by place. Cars come from the street plan, so they are not in here. */
export const MENU: Record<BiomeId, Partial<Record<Made, number>>> = {
  oldtown: { drum: 5, cable: 2, gas: 2, oil: 1.4, hydrant: 2, fall: 1.6 }, rows: { drum: 5, cable: 2.4, gas: 1.6, oil: 1.2, hydrant: 1.8, fall: 2.4 }, port: { drum: 4, crane: 3, oil: 2, fall: 2, hydrant: 1 },
  switchyard: { drum: 5, oil: 2, cable: 1.6, fall: 2, hydrant: 1 }, pinewood: { drum: 4.5, oil: 1.6, cable: 1.6, fall: 3.4 }, galleria: { drum: 4, cable: 2.6, gas: 2.2, hydrant: 1.8, fall: 1.4 },
};
/** The one kind a stop teaches: the newest this place has. fresh: it came within the last four stops. */
export function lesson(s: ZoneSpec): { k: Made; fresh: boolean } | null {
  if (s.job === "boss" || (s.line > 9 && s.line !== 11)) return null; // the last one comes with the port
  const now = at(s.line, stopOf(s)), a = ARRIVES.filter((q) => q.k !== "car" && q.k !== "drum" && q.k !== "wall" && MENU[s.biome][q.k] && at(q.line, q.stop) <= now).at(-1);
  return a ? { k: a.k as Made, fresh: now - at(a.line, a.stop) < STOPS } : null;
}

// ------------------------------------------------------------------ how many
const CURVE: [number, number][] = [[1, 10.4], [2, 11.2], [5, 13.2], [10, 16], [20, 19], [30, 19.4]];
const LATER = [-0.8, -0.2, 0.3, 0.8]; // a little more toward the end of a line
/** The plain curve, before the job and the street have their say. */
export function curve(line: number, stop: number): number {
  let v = CURVE[CURVE.length - 1][1]; for (let i = 1; i < CURVE.length; i++) if (line < CURVE[i][0]) { const [a, p] = CURVE[i - 1], [b, q] = CURVE[i]; v = p + ((q - p) * (Math.max(1, line) - a)) / (b - a); break; }
  return line <= 1 && stop <= 0 ? 8 : v + LATER[Math.max(0, Math.min(3, stop))];
}
/** What each character does to the number. */
export const MOOD_N: Record<MoodId, number> = { plain: 1, bare: 0.35, loaded: 1.6, fuel: 1.25, jam: 1.2, live: 1.2, wet: 1.15, loose: 1.15, pipes: 1.15 };
/** Usual side of a map at a line, as in build.ts. */
const side = (s: ZoneSpec) => 70 + Math.min(8, Math.floor(s.line / 4) * 2) + (s.job === "endless" ? 4 : 0);
/** How many hazards a zone should have, cracked walls apart. area: its cells, when known. */
export function target(s: ZoneSpec, area = 0): number {
  const mood = s.mood ?? "plain", c = curve(s.line, stopOf(s)), sway = ((Math.imul(s.seed ^ (s.seed >>> 15), 0x2c1b3c6d) >>> 0) % 1000) / 1000 - 0.5; // same seed, same sway
  let n = c + sway * Math.min(3, c * 0.2);
  if (area) n *= Math.max(0.75, Math.min(1.15, Math.sqrt(area) / side(s)));
  if (s.job === "gather") n = Math.max(14, n * 1.3); else if (s.job === "boss") n = 6 + n * 0.3; else if (s.job === "endless") n = 8 + n * 0.5;
  n *= MOOD_N[mood];
  return Math.round(mood === "bare" ? Math.max(4, n) : Math.min(40, s.job === "gather" ? Math.max(14, n) : n));
}
/** Drums set beside cracked walls, sealed rooms included, out of that number. */
export function wallDrums(s: ZoneSpec, n: number): number {
  const m = s.mood ?? "plain"; return m === "bare" ? 2 : m === "fuel" || m === "plain" || m === "loaded" ? Math.max(2, Math.round(n * (at(s.line, stopOf(s)) < 4 ? 0.4 : 0.18))) : 2;
}

// ------------------------------------------------------------------ which
/** The kinds a street with a character is made of. Together they are about three quarters of it. */
export const OWN: Partial<Record<MoodId, Partial<Record<Made, number>>>> = {
  fuel: { drum: 5, oil: 4 }, jam: { car: 1 }, live: { cable: 5, hydrant: 3 }, wet: { hydrant: 1 }, loose: { fall: 4, crane: 3 }, pipes: { gas: 1 },
};
/** How much of a zone each kind should be. cars: how many the plan has parked. */
export function shares(s: ZoneSpec, cars: number): Partial<Record<Made, number>> {
  const kinds = kindsFor(s), mood = s.mood ?? "plain", own = OWN[mood], out: Partial<Record<Made, number>> = {};
  for (const k of kinds) if (k !== "wall") { const v = k === "car" ? Math.min(3.4, cars * 0.35) : MENU[s.biome][k]; if (v) out[k] = v; }
  const sum = (o: object) => Object.values(o).reduce((a: number, b: number) => a + b, 0) as number;
  if (own) {
    const mine: typeof out = {}; for (const k of Object.keys(own) as Made[]) if (kinds.includes(k)) { mine[k] = own[k]!; delete out[k]; }
    const m = sum(mine), rest = sum(out) || 1; for (const k of Object.keys(out) as Made[]) out[k]! *= m / 3 / rest; return { ...mine, ...out };
  }
  const l = mood === "plain" ? lesson(s) : null; if (l && out[l.k]) { const rest = sum(out) - out[l.k]!; out[l.k] = l.fresh ? rest * 0.62 : Math.max(out[l.k]! * 1.7, rest * 0.25); }
  return out;
}
/** Shares n places out over the kinds, counting what is there already. Adds up to n less those, or less when nothing is wanted. */
export function deal(want: Partial<Record<Made, number>>, n: number, have: Partial<Record<Made, number>>, g: Rng): Partial<Record<Made, number>> {
  const ks = Object.keys(want) as Made[], sum = ks.reduce((a, k) => a + want[k]!, 0), left = Math.max(0, n - Object.values(have).reduce((a, b) => a + b, 0)), out: Partial<Record<Made, number>> = {};
  const need = ks.map((k) => Math.max(0, (want[k]! / sum) * n - (have[k] ?? 0)) * g.range(0.85, 1.15)), all = need.reduce((a, b) => a + b, 0); if (!all) return out;
  const part = need.map((v) => (v / all) * left); let used = 0; ks.forEach((k, i) => { out[k] = Math.floor(part[i]); used += out[k]!; });
  for (const i of ks.map((_, i) => i).sort((a, b) => (part[b] % 1) - (part[a] % 1) || a - b).slice(0, left - used)) out[ks[i]]!++;
  return out;
}

// ------------------------------------------------------------------ in what company
/** Planned pairs near where a crowd gathers. The second stands lo to hi meters from the first. aim: the second points at it. from: the first is there already, a parked car or the drum of a cracked wall. */
export interface Piece { id: string; a: Made; b: Made; lo: number; hi: number; w: number; aim?: boolean; from?: "car" | "wall" }
export const PIECES: Piece[] = [
  { id: "alarm", a: "car", b: "drum", lo: 5.1, hi: 5.8, w: 4, from: "car" }, // the alarm calls them, the drum behind it answers
  { id: "fuse", a: "drum", b: "drum", lo: 4.1, hi: 4.8, w: 1.5, from: "wall" }, // shoot the far one, open the wall
  { id: "string", a: "drum", b: "drum", lo: 3.7, hi: 4.7, w: 1.2 }, // one sets off the next
  { id: "wick", a: "oil", b: "gas", lo: 4, hi: 6, w: 4, aim: true }, // a pipe that lights the slick
  { id: "flare", a: "oil", b: "drum", lo: 3.7, hi: 4.7, w: 1.6 },
  { id: "bath", a: "cable", b: "hydrant", lo: 3.2, hi: 5, w: 3 }, // water carries the current
  { id: "timber", a: "fall", b: "drum", lo: 3.7, hi: 4.7, w: 1.6 }, // a blast brings it down
  { id: "slick", a: "oil", b: "oil", lo: 3.7, hi: 4.8, w: 0.6 }, // the fire runs from one to the other
  { id: "mire", a: "fall", b: "hydrant", lo: 3.7, hi: 5, w: 1.4 }, // slowed by the water, then it lands on them
  { id: "net", a: "fall", b: "cable", lo: 3.2, hi: 5, w: 1 },
  { id: "torch", a: "drum", b: "gas", lo: 4, hi: 6, w: 1.2, aim: true },
];
/** How many of those a zone gets. */
export const pieces = (s: ZoneSpec, n: number) => (s.mood === "bare" ? 1 : Math.max(3, Math.min(6, Math.round(n / 3.6)) + (s.mood === "loaded" ? 2 : 0)));

// ------------------------------------------------------------------ how close
/** Least distance between two of them, so a thumb can tell them apart. drum: one of the two is the drum of a cracked wall, which has to stand where its wall is. */
export function gap(a: HazardKind, b: HazardKind, drum = false): number {
  if (a === "crane" || b === "crane") return 7;
  if (!isTrigger(a) || !isTrigger(b)) return 3;
  return drum ? 4 : a === "car" || b === "car" ? 5 : 3.6;
}
