import type { ZoneConfig, ZoneResult } from "../src/core/contract";
/** A stand-in for a played zone. The input text decides what happened, so the server tests can edit it. */
export function fakeZone(c: ZoneConfig, input = "win"): ZoneResult {
  const cleared = !input.startsWith("lose"), n = Number(/\d+/.exec(input)?.[0] ?? 0);
  return { cleared, died: !cleared, seconds: 200, score: 5000 + n, parts: { kills: 0, peals: 0, job: 0, side: 0, caches: 0, tricks: 0, time: 0, health: 0, rules: 0 }, kills: 120, hazardKills: 60, takedowns: 5, killsBy: {}, noise: 800 - Math.min(700, n), stirMax: 2, bestPeal: 26, scrap: 40, bronze: 5, meds: 2, rescued: 1, drops: 1, finds: [...c.finds, "softsoles"], level: c.level + 2, xp: 30, rerolls: c.rerolls, hp: cleared ? 0.6 : 0, weapons: c.weapons, bell: c.bell, gadget: c.gadget };
}
export const replay = (r: { configs: ZoneConfig[]; inputs: string[] }) => r.configs.map((c, i) => fakeZone(c, r.inputs[i]));
