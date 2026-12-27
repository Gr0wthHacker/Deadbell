import type { Stats } from "../src/core/contract";
import { computeStats, foeDmg, foeHp, newSave, powerOf, recommendedPower } from "../src/core/meta";

/** Stats of a character whose Power is ratio times what the line asks for, split the way the line's foes grow. */
export function statsAt(line: number, ratio: number): Stats {
  const base = { ...computeStats(newSave(1, "b")) }, rec = recommendedPower(line), t = { ...base, dmg: base.dmg * foeHp(line), hp: base.hp * foeDmg(line), hazard: base.hazard * foeHp(line) };
  const k = (rec * ratio) / powerOf(t); return { ...t, dmg: t.dmg * k, hp: t.hp * k, hazard: t.hazard * k };
}
