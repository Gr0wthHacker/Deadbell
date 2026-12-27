// @vitest-environment jsdom
/** A kept run, shown again by the real zone player, ends in the same place. */
import { expect, it, vi } from "vitest";
import { LocalProvider, type KV } from "../src/core/boards";
import { Bot, BOTS } from "../src/core/bot";
import { newSave } from "../src/core/meta";
import { replayZone } from "../src/core/replay";
import { applyResult, pickOffer, startRun } from "../src/core/route";
import { playZone, type PlayDeps } from "../src/play/session";

const NOW = Date.UTC(2026, 11, 28, 12);
/** Stands in for the picture and the sound: takes any call, answers nothing. */
const deaf = (): any => new Proxy(function () {}, { get: (_t, k) => (k === Symbol.toPrimitive ? () => 0 : k === "then" ? undefined : k === "domElement" ? document.createElement("canvas") : deaf()), apply: () => ({ x: 0, y: 0, on: false }), set: () => true });
/** Runs frames as fast as they come, with a clock of its own. */
function frames() {
  let at = 1000, q: FrameRequestCallback[] = [];
  vi.stubGlobal("requestAnimationFrame", (f: FrameRequestCallback) => (q.push(f), q.length)); vi.stubGlobal("cancelAnimationFrame", () => {}); vi.stubGlobal("matchMedia", () => ({ matches: false, addEventListener() {} }));
  vi.spyOn(performance, "now").mockImplementation(() => at);
  return async <T,>(p: Promise<T>, each: () => void, max = 60000): Promise<T> => { let out: { v: T } | null = null; p.then((v) => { out = { v }; }); for (let i = 0; i < max && !out; i++) { at += 100; const now = q; q = []; for (const f of now) f(at); each(); if (i % 20 === 0) await new Promise((r) => setTimeout(r, 0)); else await Promise.resolve(); } if (!out) throw new Error("the zone never ended"); return (out as { v: T }).v; };
}
HTMLCanvasElement.prototype.getContext = (() => null) as never; // no pictures here
it("a recorded daily run plays back to the same result, resumed or not", async () => {
  const m = new Map<string, string>(), kv: KV = { get: (k) => m.get(k) ?? null, set: (k, v) => void m.set(k, v) }, s = newSave(1, "Me"), p = new LocalProvider(kv), run = startRun(s, { mode: "daily", now: NOW }), pump = frames(), root = document.createElement("div"); document.body.append(root);
  expect(await p.begin(run, s, NOW)).toBe("");
  const deps = (o: Partial<PlayDeps>): PlayDeps => ({ root, view: deaf(), audio: deaf(), set: s.settings, teach: false, met: [], onMet() {}, onTaught() {}, autoQuality: false, saveSettings() {}, ...o });
  const bot = new Bot(BOTS[1], 7), live = await pump(playZone(pickOffer(run, 0), deps({ auto: (z) => bot.input(z) })), () => (root.querySelector(".tally .main") as HTMLElement | null)?.click());
  applyResult(run, live.result, live.inputs); if (!run.over) run.over = "home";
  const later = new LocalProvider(kv); expect((await later.submit(run, s, NOW)).best).toBe(true); // the page was opened again in between
  const v = await later.board("daily", s, NOW), tape = (await later.replay("daily", v.key, s.id))!; expect(v.you!.replay).toBe(true); expect(replayZone(tape.configs[0], tape.inputs[0])).toEqual(live.result);
  root.replaceChildren(); let quick = false; const seen = await pump(playZone(tape.configs[0], deps({ watch: { title: "Watching", inputs: tape.inputs[0] } })), () => { if (!quick) { quick = true; (root.querySelector(".wsp") as HTMLElement).click(); } });
  expect(seen.left).toBe(false); expect(seen.result).toEqual(live.result); vi.unstubAllGlobals(); vi.restoreAllMocks();
}, 120000);
