/** Which models a street can't start without. Whoever else turns up is fetched on the way, and until then someone alike stands in (see Crowd). */
import type { ZoneConfig } from "../core/contract";
import { bossOf, mixOf } from "../core/lines";
import { RINGER_IDS } from "../core/data";
import { LOOK_IDS } from "../core/people";

/** the bodies behind each name in the simulation, where it is not the name itself */
const BODY: Record<string, string[]> = { drifter: ["drifter_a", "drifter_b", "drifter_c"], halves: ["halves", "half_a", "half_b"], carousel: ["carousel", "ridehorse"], cass: ["cass", "button"], nest: [] };
const bodies = (ids: Iterable<string>) => { const L = new Set<string>(); for (const k of ids) for (const b of BODY[k] ?? [k]) L.add(b); return [...L]; };
/** who is at home when it first opens */
export const atHome = (s: { ringer: string; people?: { id: number; look: string }[]; rescued?: number }): string[] => bodies([s.ringer, "survivor_a", "survivor_b", ...(s.people ?? []).map((p) => p.look), ...((s.rescued ?? 0) > 0 ? ["dog"] : [])]);
/** who a street needs from its first second */
export function inStreet(c: ZoneConfig): string[] {
  const z = c.spec, L: string[] = [c.ringer, "drifter", "skitter", ...Object.keys(mixOf(z).w), ...(z.foe ? [z.foe] : []), ...(c.crew ?? []).map((m) => m.look)];
  if (z.job === "boss") L.push(bossOf(z)); if (z.job === "hunt") L.push("marked"); if (z.job === "escort") L.push(...LOOK_IDS); if (z.rules.includes("lasttram")) L.push("sexton"); return bodies(L);
}
/** the order everything else comes in: the common dead, then people, then who is met later. Bosses last, the first line's first */
export const LATER = ["drifter_a", "skitter", "low", "gob", "slab", "blister", "crier", "marked", "wren", "dog", ...LOOK_IDS, ...RINGER_IDS, "button"];
