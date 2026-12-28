/** Why a press can't do anything right now, in words. Null when it can. */
import type { Sim } from "../core/sim";

export type Ask = "toll" | "bench" | "reload" | "gadget";
export function refusal(s: Sim, k: Ask): [string, string] | null {
  if (s.held || s.over) return null; const full: [string, string] = ["Your hands are full", "Dash to drop the battery"];
  if (k === "toll") return s.tollT > 0 ? null : s.toll < 1 ? ["Your big move is not ready", "Its ring fills as you fight"] : s.carry ? full : null;
  if (k === "bench" /* and changing guns */) return s.carry ? full : null;
  if (k === "reload") return s.md?.quiet ? ["No guns here", "Creep, and strike from behind"] : s.carry ? full : s.md?.junk ? ["No reloading here", "Weld junk to it to fill it again"] : null;
  if (!s.gadget) return ["You carry no gadget", ""]; if (s.carry) return full; if (s.gadgets < 1) return ["No more of these", "You get more at the next stop"];
  return s.gadget === "medkit" && s.hp >= s.maxHp - 1 ? ["You are at full health", "Keep it for later"] : null;
}
