// @vitest-environment jsdom
/** The boss bar: a notch at every turn, and the name of the new half when it begins. The street: every new attack is drawn, and heard, with sounds that exist. */
import fs from "node:fs";
import { beforeEach, expect, it, vi } from "vitest";
import { BOSS_IDS, type FoeId } from "../src/core/data";
import { St, Sim } from "../src/core/sim";
import { GATES, HALF, NEWT } from "../src/core/turns";
import { GameAudio } from "../src/audio/audio";
import { LANDS, WARNS } from "../src/play/bosssound";
import { Hud } from "../src/play/hud";
import { Controls } from "../src/play/input";
import type { View } from "../src/render/view";
import { setup } from "./play_kit";

HTMLCanvasElement.prototype.getContext = (() => null) as never;
beforeEach(() => { vi.stubGlobal("matchMedia", () => ({ matches: true, addEventListener() {} })); document.body.innerHTML = ""; });
const view = { width: 390, height: 844, project: (x: number, y: number) => ({ x: 195 + (x - 20) * 30, y: 380 + (y - 20) * 26 }) } as unknown as View;

it("shows where the turns are, says what the new half is called, and goes back to its name", () => {
  for (const k of BOSS_IDS) {
    document.body.innerHTML = ""; const c = setup(5, "boss", [], {}, 20); c.spec.boss = k as FoeId; const s = new Sim(c), hud = new Hud(document.body, new Controls(document.createElement("div")), { left: false, teach: false, met: [k], buttons: 1 }); hud.start(s); let now = 0; const frame = (h: Hud, q: Sim, dt = 0.1) => h.frame(q, (now += dt), dt, null, view, null); const f = s.foes.find((q) => q.d.boss)!; f.st = St.hunt; frame(hud, s);
    const marks = [...document.querySelectorAll(".turns u")].map((e) => parseFloat((e as HTMLElement).style.left)); expect(marks, k).toEqual(GATES[k]!.map((q) => q * 100)); expect(document.querySelector(".boss b")!.textContent).toBe(f.d.name);
    s.emit({ t: "phase", x: f.x, y: f.y, id: f.id, k, n: 1 }); hud.events(s.ev, s); frame(hud, s); expect(document.querySelector(".boss b")!.textContent, k).toBe(HALF[k]![0][0]); for (let i = 0; i < 70; i++) frame(hud, s, 0.1); expect(document.querySelector(".boss b")!.textContent, k).toBe(f.d.name);
  }
});
it("every new attack has a warning and a landing of its own to hear, from sounds that are there", () => {
  const bank = JSON.parse(fs.readFileSync("public/assets/audio/sfx.json", "utf8")), a = new GameAudio(); a.setBank(bank); for (const k in NEWT) expect(WARNS[k], k).toBeTruthy(); for (const k in NEWT) if (k !== "big") expect(LANDS[k], k).toBeTruthy(); for (const t of [WARNS, LANDS]) for (const k in t) for (const [n, v, r] of t[k]) { expect(a.resolve(n) || bank.sfx[n], `${k} ${n}`).toBeTruthy(); expect(v).toBeLessThanOrEqual(1); expect(r).toBeGreaterThan(0.45); expect(r).toBeLessThan(2); }
});
