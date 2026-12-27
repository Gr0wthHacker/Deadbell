/** Street events: the same for everyone, always reachable, each with a start, an end and one prize. */
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { type Input } from "../src/core/contract";
import { ROUTE_JOBS, type JobId } from "../src/core/data";
import { buildZone, walk } from "../src/core/gen/build";
import { NO_INPUT, Recorder, replayZone } from "../src/core/replay";
import { Sim, St } from "../src/core/sim";
import { placeStreet, STREET, STREET_IDS, type StreetE, type StreetId } from "../src/core/street";
import { playLive, setup } from "./play_kit";

const cfgOf = (k: number, job: JobId = ROUTE_JOBS[k % 8]) => setup(7000 + k, job, [], {}, 2 + (k % 14));
const breathe = () => new Promise((r) => setTimeout(r));
/** a zone that has this event, with only that one in it, due at once */
const found = new Map<StreetId, number>();
function stage(k: StreetId, more: (s: Sim) => void = () => {}): { s: Sim; e: StreetE } {
  for (let i = found.get(k) ?? 0; i < 400; i++) {
    const c = cfgOf(i), z = buildZone(c.spec); if (!placeStreet(z).some((e) => e.k === k)) continue; found.set(k, i);
    const s = new Sim(c, z), e = s.street.list.find((q) => q.k === k)!; s.street.list = [e]; e.at = 0; s.events = []; s.foes = []; more(s); return { s, e };
  }
  throw new Error(`no zone with ${k}`);
}
const put = (s: Sim, x: number, y: number) => { const o = s.landing(x, y); s.x = s.px = o.x; s.y = s.py = o.y; };
/** quiet: nobody attacks, waves do not come */
const step = (s: Sim, i: Partial<Input> = {}) => { s.hp = s.maxHp; s.waveB = 0; s.step({ ...NO_INPUT, b: 32, pick: s.held ? 5 : 0, ...i }); return s.ev.filter((e) => e.t.startsWith("street")).map((e) => ({ ...e })); };
/** walks up to it: beside it for the ones you work on, a little way off for the rest */
const approach = (s: Sim, e: StreetE) => { if (e.k === "toll") return; const off = e.k === "surge" ? 12 : e.k === "rival" ? 12 : e.k === "runaway" ? 5 : 6; for (let r = off; r < 25; r++) for (let a = 0; a < 16; a++) { const x = Math.floor(e.x + Math.cos(a) * r), y = Math.floor(e.y + Math.sin(a) * r); if (!s.sol(x, y) && s.playerField[s.cell(x, y)] < 65535 && (e.k !== "runaway" || (Math.abs(y - e.y) > 2.5 && Math.abs(y - e.y) < 8))) { put(s, x + 0.5, y + 0.5); return; } } };
/** out of the rival's way: whichever of these is further */
const dodge = (s: Sim, e: StreetE) => { if (Math.hypot(e.mx - s.x, e.my - s.y) > 6) return; const [a, b] = [s.zone.start, s.zone.exit].sort((p, q) => Math.hypot(q.x - e.mx, q.y - e.my) - Math.hypot(p.x - e.mx, p.y - e.my)); void b; put(s, a.x, a.y); };
const crowd = (s: Sim, x: number, y: number, n: number, st = St.idle) => { for (let i = 0; i < n; i++) { const o = s.landing(x + Math.cos(i * 2.4) * (0.6 + (i % 3) * 0.4), y + Math.sin(i * 2.4) * (0.6 + (i % 3) * 0.4)); s.addFoe("drifter", o.x, o.y, st); } };

describe("where they are", () => {
  it("200 zones: the same every time, on floor you can walk to, away from the job and the tram", async () => {
    const seen = new Set<string>(); let none = 0, bad: string[] = [];
    for (let k = 0; k < 200; k++) {
      if (k % 10 === 0) await breathe(); const z = buildZone(cfgOf(k).spec), l = placeStreet(z); expect(placeStreet(z)).toEqual(l); if (!l.length) none++; expect(l.length).toBeLessThan(3); expect(new Set(l.map((e) => e.k)).size).toBe(l.length);
      const f = walk(z.solid, z.w, z.h, Math.floor(z.start.x), Math.floor(z.start.y)), on = (x: number, y: number) => f[Math.floor(y) * z.w + Math.floor(x)] < 65535;
      for (const e of l) {
        seen.add(e.k); const spots = e.k === "lights" ? e.path : e.k === "rival" ? [{ x: e.x, y: e.y }, { x: e.mx, y: e.my }] : e.k === "runaway" ? (e.rail ? [] : [4, 10, 16].map((q) => ({ x: e.path[0].x + e.sp * q, y: e.y }))) : [{ x: e.x, y: e.y }];
        for (const p of spots) { if (!on(p.x, p.y)) bad.push(`${k} ${e.k} out of reach`); if (e.k !== "toll" && e.k !== "runaway" && e.k !== "rival") { if (Math.hypot(p.x - z.exit.x, p.y - z.exit.y) < 10.9) bad.push(`${k} ${e.k} at the tram`); for (const s of z.sites) if (Math.hypot(p.x - s.x, p.y - s.y) < 9.9) bad.push(`${k} ${e.k} at the job`); } }
      }
    }
    expect(bad).toEqual([]); expect([...seen].sort((a, b) => (a < b ? -1 : 1))).toEqual([...STREET_IDS].sort((a, b) => (a < b ? -1 : 1))); expect(none).toBeLessThan(4);
  });
  it("a crate or an organ in the street closes no way", () => {
    for (let k = 0; k < 60; k++) { const c = cfgOf(k), z = buildZone(c.spec), s = new Sim(c, z), a = walk(z.solid, z.w, z.h, Math.floor(z.start.x), Math.floor(z.start.y)); for (let i = 0; i < a.length; i++) if (a[i] < 65535 && !s.solid[i]) expect(s.playerField[i]).toBeLessThan(65535); }
  });
  it("the first line has none, and a boss gets only the ones that leave the fight alone", () => {
    expect(placeStreet(buildZone(setup(1, "power", [], {}, 1).spec))).toEqual([]); for (let k = 0; k < 20; k++) { const l = placeStreet(buildZone(cfgOf(k, "boss").spec)); expect(l.length).toBeLessThan(2); for (const e of l) expect(["crate", "lights", "surge"]).toContain(e.k); }
  });
  it("uses nothing that differs between devices", () => {
    const src = readFileSync(new URL("../src/core/street.ts", import.meta.url), "utf8").replace(/\/\*[\s\S]*?\*\//g, ""); expect(src.match(/Math\.(?!floor|ceil|round|abs|min|max|sqrt|imul|PI\b)\w+/g) ?? []).toEqual([]); expect(src.match(/\*\*(?!=?\s*2\b)/g) ?? []).toEqual([]); expect(src.match(/\.sort\(\s*\)|\bDate\b/g) ?? []).toEqual([]);
  });
});

describe("each one starts, ends, and pays at most once", () => {
  it.each(STREET_IDS)("%s, left alone", (k) => {
    const { s, e } = stage(k); approach(s, e); const ev: string[] = []; let side = 0;
    for (let i = 0; i < 30 * 95 && e.st !== 3; i++) { side = s.sc.side; ev.push(...step(s).map((q) => q.t)); } void side;
    expect(ev[0]).toBe("street"); expect(ev.filter((t) => t === "street").length).toBe(1); expect(e.st).toBe(3); expect(ev.filter((t) => t === "streetwon" || t === "streetlost").length).toBe(1); const sc = s.sc.side; for (let i = 0; i < 90; i++) expect(step(s)).toEqual([]); expect(s.sc.side).toBe(sc);
    if (k !== "rival") expect(e.won).toBe(false);
  });
  const win = (k: StreetId, s: Sim, e: StreetE, each: () => void = () => {}, secs = 95) => { const ev: string[] = [], side = s.sc.side; for (let i = 0; i < 30 * secs && e.st !== 3; i++) { each(); ev.push(...step(s).map((q) => q.t)); } expect(e.st, k).toBe(3); expect(e.won, k).toBe(true); expect(ev.filter((t) => t === "streetwon").length).toBe(1); const got = s.sc.side - side; expect(got).toBeGreaterThanOrEqual(STREET[k].score); expect(got).toBeLessThanOrEqual(STREET[k].score * 3); for (let i = 0; i < 120; i++) { each(); step(s); } expect(s.sc.side - side).toBe(got); };
  it("window: reach them and get a find", () => { const { s, e } = stage("window"); let cards = 0; win("window", s, e, () => { put(s, e.x, e.y); if (s.draft) cards++; }); expect(cards).toBe(1); });
  it("window: calls draw the dead, and a bell hushes them", () => {
    const { s, e } = stage("window"); approach(s, e); step(s); step(s); const o = s.landing(e.x, e.y + 7), f = s.addFoe("drifter", o.x, o.y, St.idle)!; let lured = 0; for (let i = 0; i < 80; i++) { step(s); if (f.st === St.lure) lured = 1; } expect(lured).toBe(1); expect(e.hush).toBe(false);
    s.bells.push({ id: 1, b: "hand", x: e.x + 4, y: e.y + 4, t: 0, until: s.t + 5, attr: 0, small: false, hurtT: 0, hp: 3 }); step(s); step(s); expect(e.hush).toBe(true); expect(s.attrs.some((a) => a.kind === "alarm")).toBe(false);
  });
  it("window: a crowd at the wall ends it", () => { const { s, e } = stage("window"); approach(s, e); step(s); for (let i = 0; i < 30 * 20 && e.st !== 3; i++) { if (i % 30 === 0) crowd(s, e.x, e.y, 4); step(s); } expect(e.st).toBe(3); expect(e.won).toBe(false); expect(e.t).toBeLessThan(30); });
  it("organ: they dance, and cranking it bursts it", () => {
    const { s, e } = stage("organ"); approach(s, e); step(s); step(s); crowd(s, e.x, e.y + 4, 14); for (let i = 0; i < 150; i++) step(s); expect(s.foes.filter((f) => f.st === St.lure).length).toBeGreaterThan(8);
    win("organ", s, e, () => { if (!e.mode) { put(s, e.x, e.y + 1.2); s.hurtT = 9; } else approach(s, e); }); expect(s.solid[s.cell(e.x, e.y)]).toBe(0);
  });
  it("crate: loud, unless a bell rings", () => {
    const { s, e } = stage("crate"); const r: number[] = []; let n = 0; const side = s.sc.side; for (let i = 0; i < 30 * 12 && e.st !== 3; i++) { put(s, e.x, e.y + 1.2); if (i === 90) s.bells.push({ id: 1, b: "hand", x: e.x + 4, y: e.y, t: 0, until: s.t + 9, attr: 0, small: false, hurtT: 0, hp: 3 }); for (const q of step(s)) if (q.t === "streettick") { r.push(q.r!); n++; } }
    expect(e.won).toBe(true); expect(n).toBeGreaterThan(3); expect(r[0]).toBe(16); expect(r[r.length - 1]).toBe(4); expect(s.sc.side).toBeGreaterThan(side); expect(s.picks.length + s.scrap + s.bronze).toBeGreaterThan(1);
  });
  it("crate: work is kept when you walk away", () => { const { s, e } = stage("crate"); for (let i = 0; i < 60; i++) { put(s, e.x, e.y + 1.2); step(s); } const p = e.p; expect(p).toBeGreaterThan(1); approach(s, e); for (let i = 0; i < 90; i++) step(s); expect(e.p).toBe(p); });
  it("lights: in order only, then a cache you can walk to", () => {
    const { s, e } = stage("lights"), all = s.caches.length; put(s, e.x, e.y + 3); step(s); step(s); const far = e.path[2]; put(s, far.x, far.y); for (let i = 0; i < 20; i++) step(s); expect(e.p).toBe(0);
    win("lights", s, e, () => { const q = e.path[Math.min(3, e.p)]; put(s, q.x, q.y); }); expect(s.caches.length).toBe(all + 1); const c = s.caches[all]; expect(c.k).toBe("find"); expect(s.playerField[s.cell(c.x, c.y)]).toBeLessThan(65535);
  });
  it("runaway: flattens whoever is on the lane", () => { const { s, e } = stage("runaway"); approach(s, e); win("runaway", s, e, () => { if (e.st === 1 && e.t > 6.8 && s.foes.length < 10) for (let i = 0; i < 4; i++) for (const q of [0.4, 0.5, 0.6]) s.addFoe("drifter", e.path[0].x + (e.path[1].x - e.path[0].x) * q + i * 0.5, e.y, St.idle); }); });
  it("surge: wakes the block and arms its hazards", () => {
    const { s, e } = stage("surge"); approach(s, e); const z = s.addFoe("drifter", e.x, e.y, St.sleep)!; for (let i = 0; i < 30 * 9 && e.st !== 2; i++) step(s); expect(e.st).toBe(2); expect(z.st).not.toBe(St.sleep);
    win("surge", s, e, () => { const h = s.haz.find((q) => e.ids.includes(q.i) && (q.k === "cable" ? q.charge > 5 : !q.st)); if (e.st === 2 && h && s.tick % 20 === 0) crowd(s, h.x + (h.k === "gas" ? 1 : 0), h.y, 7); });
  });
  it("rival: takes the cache, and lets go when a bell lands at their feet", () => {
    const { s, e } = stage("rival"), c = s.caches[e.cache]; approach(s, e); step(s); step(s); for (let i = 0; i < 30 * 40 && e.mode < 2; i++) { dodge(s, e); step(s); } expect(e.mode).toBe(2); expect(c.open).toBe(true); const n = s.caches.length;
    s.bells.push({ id: 1, b: "hand", x: e.mx, y: e.my, t: 0, until: s.t + 2, attr: 0, small: false, hurtT: 0, hp: 3 }); win("rival", s, e, () => dodge(s, e)); expect(s.caches.length).toBe(n + 1); expect(s.caches[n].k).toBe(c.k); expect(s.playerField[s.cell(s.caches[n].x, s.caches[n].y)]).toBeLessThan(65535);
  });
  it("rival: gets away if nobody stops them", () => { const { s, e } = stage("rival"); approach(s, e); step(s); step(s); for (let i = 0; i < 30 * 70 && e.st !== 3; i++) { dodge(s, e); step(s); } expect(e.won).toBe(false); expect(e.mode).toBe(2); });
  it("toll: turns the ones awake, not the sleepers", () => {
    const { s, e } = stage("toll"); for (const h of s.haz) h.x = h.y = -50; const o = s.zone.gathers[0]; crowd(s, o.x, o.y, 10); const g1 = [...s.zone.gathers].sort((a, b) => Math.hypot(b.x - s.x, b.y - s.y) - Math.hypot(a.x - s.x, a.y - s.y))[0], z = s.addFoe("drifter", g1.x, g1.y, St.sleep)!; /* well out of earshot of the gun */ for (let i = 0; i < 30 * 8 && e.st !== 2; i++) step(s); const before = s.foes.filter((f) => f !== z).map((f) => Math.hypot(f.x - e.x, f.y - e.y));
    expect(z.st).toBe(St.sleep); expect(s.foes.filter((f) => f !== z).every((f) => f.st === St.lure)).toBe(true); for (let i = 0; i < 120; i++) step(s); const after = s.foes.filter((f) => f !== z).map((f) => Math.hypot(f.x - e.x, f.y - e.y)); if (before[0] > 14) expect(after.filter((v, i) => v < before[i]).length).toBeGreaterThan(6);
  });
});

describe("records", () => {
  it("play back the same with events in them", async () => {
    const kinds = new Set<string>(); for (let k = 0; k < 8; k++) { await breathe(); const c = cfgOf(200 + k), live = playLive(c, k, 70); expect(replayZone(c, live.inputs)).toEqual(live.result); for (const e of new Sim(c).street.list) kinds.add(e.k); } expect(kinds.size).toBeGreaterThan(4);
  }, 120_000);
});
