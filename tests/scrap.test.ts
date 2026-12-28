import { describe, expect, it } from "vitest";
import { moveSave } from "../server/move";
import { applyChange, LocalProvider } from "../src/core/boards";
import { bought, buyScrap, EARN, give, LOOK, LOOKS, LORDS, owns, PACK, scrapFor, SCRAP_PRICE, SEASON_ID, wear, whyNotScrap } from "../src/core/looks";
import { loadSave, newSave, NO_HALL, power, type Save } from "../src/core/meta";
import { simulate } from "../tools/power_sim";
import { firstAt, lineAt, payNear, rides, SHARE } from "../tools/scrap";

const NOW = Date.UTC(2027, 0, 5, 12), fresh = (scrap = 0): Save => { const s = newSave(5, "Me"); s.scrap = scrap; return s; };
describe("looks for scrap", () => {
  it("cost 10,000 for Lord gear and 5,000 for the rest, and people, the pack, the season and what is earned have no price", () => {
    expect(SCRAP_PRICE).toEqual({ plain: 5000, lord: 10000 }); for (const l of LOOKS) expect([l.id, scrapFor(l)]).toEqual([l.id, !l.cents || l.kind === "pack" || l.kind === "season" ? 0 : l.tier === "lord" ? 10000 : 5000]);
    const s = fresh(1e6); for (const id of ["supporter", SEASON_ID, "mara_teal", "title:keeper", "plate_gold", "vesper", "cass", "", "nope", "__proto__"]) { expect(buyScrap(s, id), id).not.toBe(""); expect(s.scrap).toBe(1e6); } expect(s.cosmetics.owned).toEqual([]);
  });
  it("sets that are earned can't be bought, and say how they are earned", () => {
    const s = fresh(1e6), sets = LORDS.filter((x) => LOOK[`lord_${x}`].earn); expect(sets.length).toBe(2);
    for (const x of sets) for (const k of ["lord", "gun", "bell", "tram"]) { const why = whyNotScrap(s, `${k}_${x}`); expect(why).toContain(EARN[LOOK[`lord_${x}`].earn!].text); expect(buyScrap(s, `${k}_${x}`)).toBe(why); } expect(s.scrap).toBe(1e6);
  });
  it("takes the scrap once, never below zero, and hands the look over", () => {
    const s = fresh(4999), p = power(s); expect(whyNotScrap(s, "bell_ship")).toBe("Needs 1 more scrap"); expect(buyScrap(s, "bell_ship")).not.toBe(""); expect(s.scrap).toBe(4999); expect(owns(s, "bell_ship")).toBe(false);
    s.scrap = 15001; expect(applyChange(s, NO_HALL, "buyLook", ["lord_ember"])).toBe(""); expect(s.scrap).toBe(5001); expect(applyChange(s, NO_HALL, "buyLook", ["lord_ember"])).toBe("You already have it"); expect(s.scrap).toBe(5001); expect(applyChange(s, NO_HALL, "buyLook", ["bell_ship"])).toBe(""); expect(s.scrap).toBe(1); expect(applyChange(s, NO_HALL, "buyLook", ["bell_glass"])).toContain("4,999 more");
    expect(s.cosmetics.scrap).toEqual(["lord_ember", "bell_ship"]); expect(s.cosmetics.spend!.list).toEqual([]); expect(wear(s, "lord_ember@wren", true)).toBe(""); expect(s.cosmetics.outfit.wren).toBe("lord_ember"); expect(power(s)).toBe(p); for (const x of [undefined, 7, NaN]) expect(applyChange(s, NO_HALL, "buyLook", [x as never])).not.toBe("");
  });
  it("what the pack or money already gave is not sold again", () => { const s = fresh(1e5); give(s, "supporter"); for (const id of PACK) expect(buyScrap(s, id)).toBe("You already have it"); bought(s, "bell_ship", NOW); expect(buyScrap(s, "bell_ship")).toBe("You already have it"); expect(s.scrap).toBe(1e5); });
  it("the phone keeps it, and old or odd saves load", async () => {
    const m = new Map<string, string>(), p = new LocalProvider({ get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }), s = fresh(6000); expect(await p.change(s, NO_HALL, "buyLook", "tram_night")).toBe(""); const t = loadSave(JSON.stringify(s))!; expect(t.scrap).toBe(1000); expect(owns(t, "tram_night")).toBe(true); expect(t.cosmetics.scrap).toEqual(["tram_night"]);
    const old = JSON.parse(JSON.stringify(s)); delete old.cosmetics.scrap; expect(loadSave(JSON.stringify(old))!.cosmetics.scrap).toEqual([]); old.cosmetics.scrap = ["tram_night", "tram_night", "bell_ship", "supporter", 5, null]; expect(loadSave(JSON.stringify(old))!.cosmetics.scrap).toEqual(["tram_night"]); old.cosmetics.scrap = "x"; expect(loadSave(JSON.stringify(old))!.cosmetics.scrap).toEqual([]);
  });
});
describe("moving to an online record", () => {
  const played = (days: number) => { const s = simulate("regular", 45, 0, 18, days).save; s.created = NOW - days * 864e5; return s; };
  it("looks bought with scrap come along, and are worn", () => {
    const s = played(20); s.scrap += 15000; expect(buyScrap(s, "lord_tide")).toBe(""); expect(buyScrap(s, "bell_gong")).toBe(""); wear(s, "lord_tide@mara", true); wear(s, "bell_gong", true); const r = moveSave(s, newSave(77, "Own"), NOW)!;
    expect(r.trimmed).toBe(false); expect(r.save.cosmetics.owned.filter((x) => !LOOK[x].earn)).toEqual(["lord_tide", "bell_gong"]); expect(r.save.cosmetics.scrap).toEqual(["lord_tide", "bell_gong"]); expect(r.save.cosmetics.outfit).toEqual({ mara: "lord_tide" }); expect(r.save.cosmetics.bell).toBe("bell_gong"); expect(r.save.scrap).toBe(s.scrap);
  });
  it("a look nobody paid for stays behind, and so does one the rides could not have paid for", () => {
    const s = played(20); give(s, "lord_ember"); give(s, "supporter"); wear(s, "lord_ember@mara", true); const r = moveSave(s, newSave(77, "Own"), NOW)!; expect(r.save.cosmetics.owned).toEqual([]); expect(r.save.cosmetics.outfit).toEqual({});
    const t = newSave(6, "New", NOW - 864e5); t.stats.runs = 3; for (const l of LOOKS) if (scrapFor(l)) { give(t, l.id); (t.cosmetics.scrap ??= []).push(l.id); } t.scrap = 1e9; const q = moveSave(t, newSave(77, "Own"), NOW)!; expect(q.trimmed).toBe(true); expect(q.save.cosmetics.owned.length).toBeLessThan(3); expect(q.save.scrap).toBeLessThan(5000);
  });
  it("a Lord set that was earned is earned there too", () => { const s = played(20); s.stats.bestNight = 800; expect(moveSave(s, newSave(77, "Own"), NOW)!.save.cosmetics.owned.filter((x) => x.endsWith("_hollow")).length).toBe(4); });
  it("points on the season line and the free looks from it come along, the paid row does not", () => { const s = played(20); s.cosmetics.season!.free = [1, 3]; s.cosmetics.season!.paid = [1]; give(s, "plate_tin"); give(s, "mara_teal"); wear(s, "plate_tin", true); const r = moveSave(s, newSave(77, "Own"), NOW)!; expect(r.save.cosmetics.season).toEqual({ p: s.cosmetics.season!.p, free: [1, 3], paid: [] }); expect(r.save.cosmetics.owned).toEqual(["title:m_early", "plate_tin"]); expect(r.save.cosmetics.plate).toBe("plate_tin"); });
});
it("a look is a goal of some rides, and saving for it doesn't stop the climb", () => {
  // as many players as tools/scrap.ts looks at: four see too few rides near line 5 to tell
  const seeds = Array.from({ length: 12 }, (_, i) => 11 + i * 37), save = seeds.map((s) => rides(s, SHARE, 60)), climb = seeds.map((s) => rides(s, 0, 60, null)), at = (line: number) => SCRAP_PRICE.plain / payNear(save, line) / SHARE;
  expect(at(15)).toBeGreaterThan(14); expect(at(15)).toBeLessThan(26); expect(at(20)).toBeGreaterThan(10); expect(at(5)).toBeGreaterThan(28); expect(at(30)).toBeGreaterThan(5);
  const k = firstAt(save, SCRAP_PRICE.plain); expect(k[k.length >> 1]).toBeGreaterThan(24); expect(k[k.length >> 1]).toBeLessThan(41); for (const r of [40, 100]) expect(lineAt(save, r)).toBeGreaterThan(lineAt(climb, r) - 0.6);
}, 60000);
