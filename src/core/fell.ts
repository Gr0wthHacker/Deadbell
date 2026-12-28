/** After a fall: what struck last and how close it was. And the box the depot sends ahead after two falls in a row on a line. */
import { jobText } from "./jobs";
import { rollGun, rollPair } from "./loot";
import type { Sim } from "./sim";

/** How much of the stop was done, 0 to 1. Past the job it is the wait for the tram. */
export function near(s: Sim): number {
  if (s.exitOpen) return 0.95; const main = s.sites.filter((q) => !q.side), done = main.filter((q) => q.done).length, p = jobText(s)?.p;
  if (s.job === "boss") { let hp = 0, max = 0; for (const q of main) { const f = s.foes.find((o) => o.id === q.foe); if (f) { hp += Math.max(0, f.hp); max += f.max; } } return max ? 1 - hp / max : done ? 0.95 : 0; }
  if (p !== undefined) return p; if (s.job === "gather") return Math.min(1, s.gatherN / Math.max(1, s.gatherGoal)); if (s.job === "cell") return s.carry ? 0.6 : 0;
  if (s.job === "escort") { const a = s.allies.filter((q) => q.k.startsWith("survivor") && !q.mate); return a.length ? a.reduce((n, q) => n + (q.safe ? 1 : q.found ? 0.5 : 0), 0) / a.length : 0; }
  if (s.job === "hunt") { const f = s.foes.find((q) => q.k === "marked"); return f ? 1 - f.hp / f.max : 0.95; }
  return main.length ? main.reduce((n, q) => n + (q.done ? 1 : Math.min(1, q.p / Math.max(0.1, q.need))), 0) / main.length : 0;
}
export const fell = (s: Sim): { by: string; near: number } => ({ by: s.lastHit, near: Math.round(Math.max(0, Math.min(0.99, near(s))) * 1000) / 1000 });
/** Two things beside the tram, one to take: junk after two falls, a gun or a piece after three. */
export function leaveBox(s: Sim, n: number): void {
  const line = s.cfg.spec.line, [a, b] = rollPair(s.rng, line, "chest", s.kit.builds.flatMap((q) => q.parts)); let x = s.x, y = s.y;
  for (let k = 0; k < 24; k++) { const r = 2.6 + Math.floor(k / 8), t = k % 8, dx = [1, 0, -1, 0, 0.7, -0.7, 0.7, -0.7][t] * r, dy = [0, 1, 0, -1, 0.7, 0.7, -0.7, -0.7][t] * r; if (s.playerField[s.cell(s.x + dx, s.y + dy)] < 65535 && s.los(s.x, s.y, s.x + dx, s.y + dy)) { x = s.x + dx; y = s.y + dy; break; } }
  s.either(x, y, n > 1 ? { gun: rollGun(s.rng, line, new Set(s.kit.builds.map((q) => q.a)), true) } : { part: a }, { part: b });
}
