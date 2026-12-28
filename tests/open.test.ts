import { describe, expect, it } from "vitest";
import { openArea } from "../src/ui/open";
const box = (left: number, top: number, right: number, bottom: number) => ({ left, top, right, bottom });
describe("the open part of a screen", () => {
  it("is measured in shares of the window, a little inside its edges", () => { const a = openArea(box(0, 80, 390, 320), 390, 660)!; expect(a[0]).toBeCloseTo(6 / 390); expect(a[1]).toBeCloseTo(86 / 660); expect(a[2]).toBeCloseTo(384 / 390); expect(a[3]).toBeCloseTo(314 / 660); });
  it("never reaches past the window, so feet stay on screen", () => { const a = openArea(box(-40, 120, 460, 900), 390, 660)!; expect(a.every((x) => x > 0 && x < 1)).toBe(true); expect(a[3]).toBeCloseTo(654 / 660); });
  it("does not move when the page is scrolled", () => { expect(openArea(box(0, -120, 390, 120), 390, 660, 200)).toEqual(openArea(box(0, 80, 390, 320), 390, 660)); });
  it("gives up on a part too small to stand in", () => { expect(openArea(box(0, 0, 60, 400), 390, 660)).toBeNull(); expect(openArea(box(0, 0, 390, 80), 390, 660)).toBeNull(); expect(openArea(box(0, 0, 0, 0), 0, 0)).toBeNull(); });
});
