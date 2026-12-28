/** The bag: what goes where, never an empty hand, nothing lost, and the run replays the same. */
import { describe, expect, it } from "vitest";
import { B, type Input } from "../src/core/contract";
import { AT, gunOf, plain, type Build, type PartId } from "../src/core/parts";
import { NO_INPUT, Recorder, replayZone } from "../src/core/replay";
import { Sim } from "../src/core/sim";
import { setup } from "./play_kit";

const OPEN: Input = { ...NO_INPUT, pick: 7, aim: 1, dist: 1 }, act = (pick: number, aim = 0, dist = 0): Input => ({ ...NO_INPUT, pick, aim, dist });
const rig = (hands: Build[], guns: Build[] = [], parts: PartId[] = [], floor: Build[] = []) => { const s = new Sim(setup(77, "power", [], {}, 3)); s.kit.builds.splice(0, 9, ...hands); s.kit.guns.splice(0, 9, ...guns); s.kit.parts.splice(0, 9, ...parts); (s as any).sync(); s.ammo = hands.map((b) => gunOf(b).mag); s.foes.length = 0; s.picks.length = 0; floor.forEach((gun, i) => s.picks.push({ id: 900 + i, k: "gun", gun, x: s.x + 0.5, y: s.y + 0.1 * i, n: 1, t: 1 })); s.step(NO_INPUT); s.step(OPEN); return s; };
const names = (s: Sim) => [s.kit.builds.map((b) => b.a).join(), s.kit.guns.map((b) => b.a).join(), s.ground().map((q) => q.gun!.a).join()];

describe("the bag", () => {
  it("stops the street while it is open", () => { const s = rig([plain("nailer"), plain("crossbow")]), t = s.t; expect(s.held).toBe(true); s.step({ ...NO_INPUT, dir: 5, mag: 2, b: B.fire }); expect(s.t).toBe(t); s.step(act(5)); expect(s.held).toBe(false); s.step(NO_INPUT); expect(s.t).toBeGreaterThan(t); });
  it("makes room with one press: the new gun in, a bag gun out", () => { const s = rig([plain("nailer"), plain("crossbow")], [plain("scattergun"), plain("burner")], [], [plain("thumper")]); s.step(act(1, AT.spare + 1, AT.ground)); expect(names(s)).toEqual(["nailer,crossbow", "scattergun,thumper", "burner"]); s.step(act(1, AT.spare + 1, AT.ground)); expect(names(s)[2]).toBe("thumper"); });
  it("trades hand and bag, and keeps what is left in the other gun", () => { const s = rig([plain("nailer"), plain("crossbow")], [plain("scattergun")]); s.ammo[1] = 2; s.step(act(1, AT.spare, 0)); expect(names(s)).toEqual(["scattergun,crossbow", "nailer", ""]); expect(s.ammo).toEqual([6, 2]); });
  it("puts away and takes in hand, and holds on to the gun in use", () => { const s = rig([plain("nailer"), plain("crossbow")]); s.wi = 1; s.ammo[1] = 3; s.step(act(1, 0, AT.spare)); expect(names(s)).toEqual(["crossbow", "nailer", ""]); expect(s.weapon.id).toBe("crossbow"); expect(s.ammo).toEqual([3]); s.step(act(1, AT.spare, 1)); expect(names(s)).toEqual(["crossbow,nailer", "", ""]); });
  it("never leaves the player without a gun", () => {
    const s = rig([plain("nailer")]); for (const i of [act(2, 0), act(3, 0), act(1, 0, AT.spare), act(1, 0, 1)]) { s.step(i); expect(names(s)).toEqual(["nailer", "", ""]); } expect(s.scrap).toBe(0);
    const q = rig([plain("nailer")], [plain("burner")]); q.step(act(2, 0)); expect(names(q)).toEqual(["burner", "", "nailer"]); q.step(act(3, 0)); expect(q.kit.builds.length).toBe(1);
  });
  it("drops a gun at your feet, where it can be taken up again", () => { const s = rig([plain("nailer"), plain("crossbow")], [plain("burner")]); s.step(act(2, AT.spare)); expect(names(s)).toEqual(["nailer,crossbow", "", "burner"]); s.step(act(5)); for (let i = 0; i < 30; i++) s.step(NO_INPUT); expect(s.floor?.gun?.a).toBe("burner"); s.step({ ...NO_INPUT, pick: 7, aim: 255 }); expect(names(s)[1]).toBe("burner"); });
  it("scraps guns and junk for what the bench gives", () => { const s = rig([plain("nailer"), plain("crossbow")], [{ a: "nailer", b: "sawcaster", parts: ["saw"] }, plain("burner")], ["dice", "soap"]); s.step(act(3, AT.spare)); expect(s.scrap).toBe(14); expect(s.kit.parts).toEqual(["dice", "soap", "saw"]); s.step(act(3, AT.spare)); expect(s.scrap).toBe(21); s.step(act(3, AT.part + 1)); expect(s.scrap).toBe(23); expect(s.kit.parts).toEqual(["dice", "saw"]); s.step(act(4)); expect(s.scrap).toBe(27); expect(s.kit.parts).toEqual([]); });
  it("leaves dropped junk alone until the player has walked off", () => { const s = rig([plain("nailer"), plain("crossbow")], [], ["dice"]); s.step(act(2, AT.part)); s.step(act(5)); for (let i = 0; i < 60; i++) s.step(NO_INPUT); expect(s.kit.parts).toEqual([]); const q = s.picks.find((p) => p.part === "dice")!; q.x += 5; s.step(NO_INPUT); q.x -= 5; for (let i = 0; i < 60; i++) s.step(NO_INPUT); expect(s.kit.parts).toEqual(["dice"]); });
  it("takes no notice of nonsense", () => { const s = rig([plain("nailer"), plain("crossbow")], [plain("burner")], ["dice"], [plain("thumper")]), was = JSON.stringify([s.kit, names(s)]); for (let p = 1; p < 8; p++) for (const a of [2, 3, 5, 11, 13, 15, 40, 255]) for (const d of [2, 3, 11, 14, 63]) if (p !== 5 && p !== 4) s.step(act(p, a, d)); expect(JSON.stringify([s.kit, names(s)])).toBe(was); });
  it("plays back exactly", () => {
    const cfg = setup(31, "power", [], { kit: { builds: [plain("nailer"), plain("crossbow")], bell: null, gadget: null, parts: ["saw", "dice", "soap"], guns: [plain("burner"), plain("thumper")] } }, 3), s = new Sim(cfg), rec = new Recorder(), go = (i: Input) => { rec.add(i); s.step(i); };
    for (let i = 0; i < 40; i++) go({ ...NO_INPUT, dir: 8, mag: 1 }); go(OPEN); go(act(2, AT.spare)); go(act(1, AT.ground, 0)); go(act(3, AT.part)); go(act(4)); go(act(5)); for (let i = 0; i < 40; i++) go({ ...NO_INPUT, b: B.fire, aim: 9, dist: 20 }); go({ ...NO_INPUT, pick: 7, aim: 254, dist: 2 }); for (let i = 0; i < 20; i++) go(NO_INPUT); go({ ...NO_INPUT, b: B.quit });
    expect(s.scrap).toBeGreaterThanOrEqual(6); expect(replayZone(cfg, rec.text())).toEqual(s.result());
  });
});
