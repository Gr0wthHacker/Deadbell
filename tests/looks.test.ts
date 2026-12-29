import { describe, expect, it } from "vitest";
import { applyChange } from "../src/core/boards";
import { TITLES } from "../src/core/events";
import { addPoints, bought, collectStep, dueSteps, FREE, give, LIMIT, LOOK, LOOKS, onShelf, owns, PACK, PAID, SEASON_ID, seasonOf, setLimit, SHELVES, spentThisMonth, STEP, STEPS, wear, whyNot, wornNow } from "../src/core/looks";
import { loadSave, newSave, NO_HALL, power } from "../src/core/meta";

const NOW = Date.UTC(2027, 0, 5, 12), fresh = () => newSave(5, "Me");
describe("looks", () => {
  it("each is there once, and every row, pack and shelf names one that exists", () => {
    expect(new Set(LOOKS.map((l) => l.id)).size).toBe(LOOKS.length); expect(PAID.length).toBe(STEPS); expect(new Set([...PAID, ...Object.values(FREE), ...PACK]).size).toBe(PAID.length + Object.values(FREE).length + PACK.length);
    for (const id of [...PAID, ...Object.values(FREE), ...PACK]) expect(LOOK[id], id).toBeTruthy(); for (const l of LOOKS) if (l.kind === "outfit") expect(l.id.startsWith((l.tier ? "lord" : l.ringer) + "_"), l.id).toBe(true); for (const l of LOOKS) if (l.kind === "title") expect(TITLES[l.id.slice(6)].name).toBe(l.name);
  });
  it("each can be had one way: bought, or ridden for, or earned, or in the pack", () => { const line = new Set([...PAID, ...Object.values(FREE)]); for (const l of LOOKS) expect([!!l.cents, line.has(l.id), PACK.includes(l.id) && !l.cents, !!l.earn, !!l.deep].filter(Boolean).length, l.id).toBe(1); expect(SHELVES.flatMap((s) => onShelf(s.id)).length).toBe(LOOKS.filter((l) => (l.cents || l.earn) && l.kind !== "pack" && l.kind !== "season").length); });
  it("never change Power", () => { const s = fresh(), p = power(s); for (const l of LOOKS) { give(s, l.id); wear(s, l.id, true); } expect(power(s)).toBe(p); });
  it("are worn only when owned, one in each place, and come off again", () => {
    const s = fresh(); expect(wear(s, "mara_harbor", true)).not.toBe(""); give(s, "supporter"); expect(owns(s, "wren_frost")).toBe(true); expect(wear(s, "mara_harbor", true)).toBe(""); expect(s.cosmetics.outfit).toEqual({ mara: "mara_harbor" }); give(s, "mara_teal"); wear(s, "mara_teal", true); expect(wornNow(s, LOOK.mara_harbor)).toBe(false); wear(s, "mara_harbor", false); expect(s.cosmetics.outfit).toEqual({ mara: "mara_teal" }); wear(s, "mara_teal", false); expect(s.cosmetics.outfit).toEqual({});
    give(s, "bell_ship"); expect(applyChange(s, NO_HALL, "look", ["bell_ship", 1])).toBe(""); expect(s.cosmetics.bell).toBe("bell_ship"); expect(applyChange(s, NO_HALL, "look", ["bell_ship", 0])).toBe(""); expect(s.cosmetics.bell).toBe(""); wear(s, "title:keeper", true); expect(s.cosmetics.title).toBe("keeper");
  });
  it("a save read back drops what it does not own", () => { const s = fresh(); Object.assign(s.cosmetics, { bell: "bell_ship", outfit: { mara: "wren_frost", wren: "wren_frost" }, season: { p: 1e9, free: [1, 2, 99], paid: "x" }, spend: { limit: "no" }, decor: [3] }); s.cosmetics.owned = ["wren_frost", "wren_frost"]; const t = loadSave(JSON.stringify(s))!; expect(t.cosmetics.bell).toBe(""); expect(t.cosmetics.outfit).toEqual({ wren: "wren_frost" }); expect(t.cosmetics.season).toEqual({ p: STEP * STEPS, free: [1], paid: [] }); expect(t.cosmetics.spend).toEqual({ limit: LIMIT, list: [] }); expect(t.cosmetics.owned).toEqual(["wren_frost"]); expect(loadSave(JSON.stringify(t))).toEqual(t); });
});
describe("the season line", () => {
  it("moves with every ride, pays the free row to all and the paid row to those who have it", () => {
    const s = fresh(); addPoints(s, STEP * 3 + 5); expect(dueSteps(s)).toEqual([{ row: "free", n: 1 }, { row: "free", n: 3 }]); expect(collectStep(s, "paid", 1)).not.toBe(""); expect(collectStep(s, "free", 6)).not.toBe(""); expect(collectStep(s, "free", 1)).toBe(""); expect(collectStep(s, "free", 1)).not.toBe(""); expect(owns(s, "title:m_early")).toBe(true);
    bought(s, SEASON_ID, NOW); expect(dueSteps(s).length).toBe(4); expect(applyChange(s, NO_HALL, "step", ["paid", 1])).toBe(""); expect(owns(s, PAID[0])).toBe(true); addPoints(s, 1e6); expect(seasonOf(s).p).toBe(STEP * STEPS); for (const d of dueSteps(s)) expect(collectStep(s, d.row, d.n)).toBe(""); expect(dueSteps(s)).toEqual([]); for (const id of [...PAID, ...Object.values(FREE)]) expect(owns(s, id), id).toBe(true);
  });
});
describe("paying", () => {
  it("keeps to the monthly limit, and never sells a thing twice", () => {
    const s = fresh(); expect(whyNot(s, "bell_ship", NOW)).toBe(""); bought(s, "bell_ship", NOW); expect(whyNot(s, "bell_ship", NOW)).not.toBe(""); expect(spentThisMonth(s, NOW)).toBe(99); setLimit(s, 500); expect(whyNot(s, "supporter", NOW)).toContain("$5.00"); expect(whyNot(s, "supporter", NOW + 40 * 864e5)).toBe(""); setLimit(s, 0); expect(whyNot(s, "bell_glass", NOW)).toContain("switched off"); setLimit(s, null); expect(whyNot(s, "supporter", NOW)).toBe(""); expect(setLimit(s, 7)).not.toBe(""); expect(whyNot(s, "mara_teal", NOW)).not.toBe("");
    for (const id of ["mara_harbor", "wren_frost", "odell_gala", "ash_forge"]) give(s, id); expect(whyNot(s, "supporter", NOW)).toContain("already");
  });
});
