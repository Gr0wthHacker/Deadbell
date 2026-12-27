/** Street events: one or two surprises in a zone, each a choice between a reward and the crowd it draws. Which ones, where and when come from the zone
 *  seed alone, so everyone on a board meets the same ones. (events.ts next door holds the contests and prizes, not these.) */
import { DT } from "./data";
import { datan2 } from "./dmath";
import { clearance, walk } from "./gen/build";
import { LOW, OPEN, WALL, type Zone } from "./gen/zone";
import { Rng } from "./rng";
import type { Attr, Sim } from "./sim";
import { St } from "./sim";

export type StreetId = "runaway" | "window" | "organ" | "surge" | "crate" | "lights" | "rival" | "toll";
export interface StreetDef { name: string; line: string; win: string; lose: string; score: number; /** seconds of warning, and longest it lasts after that */ warn: number; max: number; /** comes on when the player is this near, m. 0: by the clock alone */ near: number; need: number }
export const STREET: Record<StreetId, StreetDef> = {
  runaway: { name: "Runaway on this street", line: "Lure them onto the marked lane", win: "Clean sweep", lose: "It is gone", score: 160, warn: 7, max: 12, near: 15, need: 6 },
  window: { name: "Someone calls from a window", line: "Reach them, or drown them out with a bell", win: "They got out", lose: "The calling stopped", score: 150, warn: 0, max: 40, near: 20, need: 2.4 },
  organ: { name: "A street organ starts up", line: "They dance to it. Crank it and run", win: "Last dance", lose: "The music stops", score: 140, warn: 0, max: 36, near: 15, need: 2.2 },
  surge: { name: "Power surge", line: "Every hazard on this block is armed", win: "Block cleared", lose: "The power drops", score: 160, warn: 5, max: 15, near: 16, need: 6 },
  crate: { name: "A locked crate", line: "Forcing it is loud. A bell hides the noise", win: "Crate open", lose: "The lock has jammed", score: 120, warn: 0, max: 75, near: 13, need: 5.4 },
  lights: { name: "The lamplighter's trail", line: "Light each lamp in turn", win: "A hidden cache", lose: "The lamps go out", score: 100, warn: 0, max: 60, near: 13, need: 4 },
  rival: { name: "A rival wants that cache", line: "Get there first, or scare them off it", win: "It is yours", lose: "They got away with it", score: 100, warn: 0, max: 60, near: 26, need: 2.6 },
  toll: { name: "A church bell across the river", line: "They all turn to it. Move, or hit them in the back", win: "They never looked back", lose: "The bell is quiet", score: 140, warn: 4, max: 8, near: 0, need: 8 },
};
export const STREET_IDS = Object.keys(STREET) as StreetId[];
export interface StreetE {
  k: StreetId; x: number; y: number; /** earliest start, s */ at: number;
  /** 0 not yet, 1 warning, 2 going, 3 over */ st: 0 | 1 | 2 | 3; /** seconds in this state */ t: number;
  /** work done, or things counted, toward need */ p: number; won: boolean;
  /** runaway: the lane, from where it comes in to where it ends. lights: the lamps, then the cache */ path: { x: number; y: number }[];
  /** runaway: on tram rails */ rail: boolean;
  /** what moves: the runaway or the rival */ mx: number; my: number; px: number; py: number; face: number; sp: number;
  /** rival: 0 running to the cache, 1 forcing it, 2 off with the loot, 3 off without. window: seconds of siege */ mode: number; bad: number;
  cache: number; loot: "" | "meds" | "scrap" | "find"; hush: boolean; attr: number; ids: number[];
}
const d2 = (a: { x: number; y: number }, x: number, y: number) => (a.x - x) * (a.x - x) + (a.y - y) * (a.y - y);
/** kinds that would spoil a boss fight stay out of it */
const BOSS_OK: StreetId[] = ["crate", "lights", "surge"];

/** Picks and places the events of a zone. Uses only the zone, so the same zone always gives the same ones. */
export function placeStreet(z: Zone, g: Rng = new Rng(z.spec.seed ^ 0x2f0b71, "street")): StreetE[] {
  if (z.spec.line < 2) return [];
  const { w, h } = z, n = w * h, clr = clearance(z.solid, w, h), from = walk(z.solid, w, h, Math.floor(z.start.x), Math.floor(z.start.y)), back = walk(z.solid, w, h, Math.floor(z.exit.x), Math.floor(z.exit.y)), whole = from[Math.floor(z.exit.y) * w + Math.floor(z.exit.x)];
  const out: StreetE[] = [], used: { x: number; y: number }[] = [], boss = z.spec.job === "boss";
  const at = (x: number, y: number) => (x < 0 || y < 0 || x >= w || y >= h ? WALL : z.solid[y * w + x]);
  /** floor you can stand on, clear of the job, the tram, loot, hazards and rails */
  const good = (x: number, y: number, clear: number, haz = 4.4) => {
    const i = y * w + x, X = x + 0.5, Y = y + 0.5; if (x < 3 || y < 3 || x > w - 4 || y > h - 4 || clr[i] < clear || from[i] === 65535 || back[i] === 65535 || from[i] < 150) return false;
    if (d2(z.start, X, Y) < 121 || d2(z.exit, X, Y) < 121 || z.rails.some((r) => Math.abs(r.y - Y) < 3)) return false;
    if (z.sites.some((s) => d2(s, X, Y) < (boss ? 196 : 100)) || z.sides.some((s) => d2(s, X, Y) < 25) || z.caches.some((s) => d2(s, X, Y) < 12)) return false;
    if (z.hazards.some((q) => d2(q, X, Y) < (q.k === "crane" ? 49 : haz * haz))) return false;
    return !used.some((s) => d2(s, X, Y) < 200);
  };
  /** the way start, here, tram, compared with going straight home: small means it lies on the way */
  const off = (x: number, y: number) => from[y * w + x] + back[y * w + x] - whole;
  const spot = (ok: (x: number, y: number) => boolean, tries = 700): { x: number; y: number } | null => {
    let b: { x: number; y: number } | null = null, bv = 1e9, got = 0;
    for (let k = 0; k < tries && got < 7; k++) { const x = g.int(3, w - 4), y = g.int(3, h - 4); if (!ok(x, y)) continue; got++; const v = off(x, y); if (v < bv) { bv = v; b = { x: x + 0.5, y: y + 0.5 }; } }
    return b;
  };
  const street = (x: number, y: number) => !z.room[y * w + x], make = (k: StreetId, p: { x: number; y: number }, o: Partial<StreetE> = {}): StreetE => ({ k, x: p.x, y: p.y, at: 0, st: 0, t: 0, p: 0, won: false, path: [], rail: false, mx: p.x, my: p.y, px: p.x, py: p.y, face: 0, sp: 0, mode: 0, bad: 0, cache: -1, loot: "", hush: false, attr: 0, ids: [], ...o });
  const place: Record<StreetId, () => StreetE | null> = {
    runaway: () => {
      const lanes: { y: number; a: number; b: number; rail: boolean }[] = []; for (const r of z.rails) lanes.push({ y: r.y, a: 0, b: w, rail: true });
      if (!lanes.length) for (let y = 5; y < h - 5; y++) for (const side of [0, 1]) { // a street that runs in from the edge, straight enough and wide enough
        let l = 0; for (let k = 0; k < w; k++) { const x = side ? w - 1 - k : k; if (at(x, y) || at(x, y - 1) || at(x, y + 1) || !street(x, y)) break; l++; }
        if (l < 17) continue; const a = side ? w : 0, b = side ? w - l : l;
        if ([...z.sites, z.exit, z.start].every((s) => Math.abs(s.y - y - 0.5) > 4 || s.x < Math.min(a, b) - 5 || s.x > Math.max(a, b) + 5)) lanes.push({ y: y + 0.5, a, b, rail: false });
      }
      if (!lanes.length) return null; const L = g.pick(lanes); if (L.rail && g.chance(0.5)) { L.a = w; L.b = 0; }
      return make("runaway", { x: (L.a + L.b) / 2, y: L.y }, { path: [{ x: L.a, y: L.y }, { x: L.b, y: L.y }], rail: L.rail, mx: L.a, my: L.y, px: L.a, py: L.y, sp: L.b > L.a ? 1 : -1 });
    },
    window: () => { const p = spot((x, y) => street(x, y) && at(x, y - 1) === WALL && at(x - 1, y - 1) === WALL && at(x + 1, y - 1) === WALL && z.room[(y - 1) * w + x] > 0 && !at(x - 1, y) && !at(x + 1, y) && !at(x, y + 1) && !at(x, y + 2) && good(x, y, 1), 4000); return p && make("window", p); },
    organ: () => { const p = spot((x, y) => street(x, y) && good(x, y, 3, 5)); return p && make("organ", p); },
    surge: () => { const p = spot((x, y) => { if (!good(x, y, 2, 2)) return false; let c = 0; for (const q of z.hazards) if (q.k !== "car" && d2(q, x, y) < 81) c++; return c >= 3 || (c >= 2 && z.lamps.some((l) => d2(l, x, y) < 81)); }); return p && make("surge", p); },
    crate: () => { const p = spot((x, y) => good(x, y, 2)); return p && make("crate", p); },
    lights: () => {
      for (let q = 0; q < 14; q++) {
        const a = spot((x, y) => street(x, y) && good(x, y, 2), 200); if (!a) continue; const path = [a];
        for (let k = 0; k < 500 && path.length < 5; k++) {
          const l = path[path.length - 1], x = g.int(3, w - 4), y = g.int(3, h - 4), D = d2(l, x + 0.5, y + 0.5); if (D < 42 || D > 150 || !good(x, y, 2) || path.some((o) => d2(o, x + 0.5, y + 0.5) < 36)) continue;
          if (Math.abs(from[y * w + x] - from[Math.floor(l.y) * w + Math.floor(l.x)]) > 170) continue; path.push({ x: x + 0.5, y: y + 0.5 }); // close on foot, not only on the map
        }
        if (path.length === 5) return make("lights", a, { path });
      }
      return null;
    },
    rival: () => {
      const cs = g.shuffle(z.caches.map((c, i) => ({ c, i })).filter(({ c }) => c.k !== "meds" && !c.sealed && d2(c, z.start.x, z.start.y) > 400 && d2(c, z.exit.x, z.exit.y) > 100 && !z.sites.some((s) => d2(s, c.x, c.y) < 64) && !used.some((s) => d2(s, c.x, c.y) < 200)));
      for (const { c, i } of cs.slice(0, 3)) {
        const f = walk(z.solid, w, h, Math.floor(c.x), Math.floor(c.y));
        for (let k = 0; k < 500; k++) { const x = g.int(3, w - 4), y = g.int(3, h - 4), v = f[y * w + x]; if (v > 250 && v < 340 && !at(x, y) && d2(z.start, x, y) > 144) return make("rival", c, { cache: i, mx: x + 0.5, my: y + 0.5, px: x + 0.5, py: y + 0.5 }); }
      }
      return null;
    },
    toll: () => { let b = z.edges[0], bv = -1; for (const e of z.edges) { const v = d2(e, z.exit.x, z.exit.y); if (v > bv) { bv = v; b = e; } } return b ? make("toll", b) : null; }, // away from the tram, so the way home opens up
  };
  const want = z.spec.job === "endless" ? 4 : boss ? 1 : g.chance(0.6) ? 2 : 1, menu = g.shuffle(STREET_IDS.filter((k) => !boss || BOSS_OK.includes(k)));
  if (menu.includes("runaway") && g.chance(0.3)) { menu.splice(menu.indexOf("runaway"), 1); menu.unshift("runaway"); } // few zones have a lane for one, so those that do lean toward it
  for (const k of menu) {
    if (out.length >= want) break; const e = place[k](); if (!e) continue; e.at = (k === "toll" ? 55 : 12) + out.length * (k === "toll" ? 40 : want > 2 ? 60 : 25) + g.range(0, 22);
    used.push(e, ...(k === "lights" ? e.path : [])); out.push(e);
  }
  void n; return out;
}

/** Runs the events of one zone. The simulation calls step once a tick; pictures and words read list. */
export class Street {
  list: StreetE[]; private field: Uint16Array | null = null; private fk = "";
  constructor(z: Zone, /** the simulation's own copy of the ground */ private solid: Uint8Array) { this.list = placeStreet(z); for (const e of this.list) if (e.k === "organ" || e.k === "crate") solid[Math.floor(e.y) * z.w + Math.floor(e.x)] = LOW; }
  /** the ones a player should know about now */
  get live() { return this.list.filter((e) => e.st === 1 || e.st === 2); }

  step(s: Sim) {
    for (const e of this.list) {
      if (e.st === 3) continue; e.t += DT; const D = STREET[e.k];
      if (e.st === 0) {
        if (s.t < e.at || s.tramAt > 0) continue; // nothing new while the tram is on its way
        const near = !D.near || (e.k === "runaway" ? Math.abs(s.y - e.y) < 9 && s.x > Math.min(e.path[0].x, e.path[1].x) + 2 && s.x < Math.max(e.path[0].x, e.path[1].x) - 2 : d2(e, s.x, s.y) < D.near * D.near);
        if (!near) continue; if (e.k === "rival" && (s.caches[e.cache].open || d2(e, s.x, s.y) < 49)) { e.st = 3; continue; } // too late for a race
        e.st = D.warn ? 1 : 2; e.t = 0; s.emit({ t: "street", k: e.k, x: e.x, y: e.y }); if (e.st === 2) this.go(s, e); else this.warn(s, e); continue;
      }
      if (e.st === 1) { if (e.t < D.warn) { this.warning(s, e); continue; } e.st = 2; e.t = 0; this.go(s, e); s.emit({ t: "streetgo", k: e.k, x: e.x, y: e.y }); }
      this.run(s, e, D); if ((e.st as number) !== 3 && e.t >= D.max) this.end(s, e, e.won);
    }
  }
  private end(s: Sim, e: StreetE, won: boolean) {
    e.st = 3; e.t = 0; e.won = won; const a = e.attr ? s.attrById(e.attr) : null; if (a) a.until = s.t;
    if (won) s.sc.side += STREET[e.k].score * s.mult; s.emit({ t: won ? "streetwon" : "streetlost", k: e.k, x: e.k === "rival" ? e.mx : e.x, y: e.k === "rival" ? e.my : e.y, n: won ? Math.round(STREET[e.k].score * s.mult) : 0 });
  }
  private call(s: Sim, e: StreetE, x: number, y: number, r: number, prio: number, secs: number, stir: number, slow = 1): Attr | null { return s.noise(x, y, r, "alarm", prio, secs, stir, { slow }); }
  /** what a sudden thing can hear: is a bell ringing near it? */
  private bellNear(s: Sim, x: number, y: number, r: number) { return s.bells.some((b) => d2(b, x, y) < r * r); }
  private crowd(s: Sim, x: number, y: number, r: number) { let n = 0; s.near(x, y, r, (f) => { if (f.k !== "nest") n++; }); return n; }
  /** standing beside something and working on it, as at a job site */
  private work(s: Sim, e: StreetE, fade: number) { if (d2(e, s.x, s.y) < 4.41 && s.hurtT > 0.35 && s.dashT <= 0) { if (!e.p) s.emit({ t: "work", x: e.x, y: e.y, k: e.k }); e.p += DT; return true; } e.p = Math.max(0, e.p - DT * fade); return false; }

  private warn(s: Sim, e: StreetE) { if (e.k === "runaway") this.call(s, e, Math.max(2, Math.min(s.w - 2, e.path[0].x)), e.y, 26, 2.3, 7, 0.04); }
  private warning(s: Sim, e: StreetE) { if (Math.floor(e.t / 1.1) !== Math.floor((e.t - DT) / 1.1)) s.emit({ t: "streettick", k: e.k, x: e.k === "runaway" ? e.path[0].x : e.x, y: e.y }); }
  private go(s: Sim, e: StreetE) {
    if (e.k === "organ") e.attr = this.call(s, e, e.x, e.y, 17, 2.9, 40, 0.05, 0.3)?.id ?? 0;
    else if (e.k === "surge") {
      s.zone.lamps.forEach((l, i) => { if (d2(l, e.x, e.y) < 81) s.lampsOn[i] = true; });
      for (const f of s.foes) if (f.st === St.sleep && !f.d.boss && d2(f, e.x, e.y) < 81) { f.st = St.idle; f.t = 1; }
      for (const h of s.haz) if (h.k !== "car" && h.k !== "wall" && d2(h, e.x, e.y) < 100) { if (h.k === "cable") { h.charge = 40; h.st = 0; } e.ids.push(h.i); }
    } else if (e.k === "toll") { // turns everything awake, but wakes nobody
      const a = this.call(s, e, e.x, e.y, 0.1, 2.9, 8, 0); if (!a) return; e.attr = a.id;
      for (const f of s.foes) if (f.st !== St.sleep && f.st !== St.wind && f.k !== "nest" && !f.d.boss && f.k !== "marked" && !(f.st === St.hunt && d2(f, s.x, s.y) < 5.8)) { f.st = St.lure; f.attr = a.id; f.prio = 2.9; f.t = 0; }
    }
  }
  private run(s: Sim, e: StreetE, D: StreetDef) {
    const every = (sec: number) => Math.floor(e.t / sec) !== Math.floor((e.t - DT) / sec);
    switch (e.k) {
      case "runaway": {
        const v = e.rail ? 22 : 17, half = e.rail ? 6.6 : 2.6; e.px = e.mx; e.mx += e.sp * v * DT; if (e.t < DT * 1.5) { e.mx = e.px = e.path[0].x - e.sp * half * 2; }
        s.near(e.mx, e.my, half + 1, (f) => { if (Math.abs(f.y - e.my) > 1.35 + f.d.r * 0.5 || Math.abs(f.x - e.mx) > half) return; if (f.d.boss || f.k === "marked") { if (f.env <= 0) { f.env = 1; s.hurtFoe(f, f.max * 0.15, "hazard", null); f.stun = 1.2; } } else { s.hurtFoe(f, 1e7, "hazard", e.sp > 0 ? 0.3 : 2.8, true); if (f.dead) e.p++; } });
        if (Math.abs(s.y - e.my) < 1.6 && Math.abs(s.x - e.mx) < half && s.iT <= 0) { s.damage(34, null, "runaway", { x: e.mx, y: e.my }); s.iT = 1; }
        const past = (e.mx - e.path[1].x) * e.sp; if (e.rail ? past < half * 2 : past < -half) break;
        if (!e.rail) { const x = e.path[1].x - e.sp * 1.6; let was = s.kills; s.blast(x, e.y, 4.2, 150 * s.cfg.stats.hazard * s.mods.hazardDmg, "car"); e.p += s.kills - was; was = 0; s.fire(x, e.y, 2, 5, 20, true); }
        if (e.p >= D.need) { s.drop("scrap", e.path[1].x - e.sp * 5, e.y + 1, 8); this.end(s, e, true); } else this.end(s, e, false); break;
      }
      case "window": {
        e.hush = this.bellNear(s, e.x, e.y, 16); if (e.hush && e.attr) { const a = s.attrById(e.attr); if (a) a.until = s.t; e.attr = 0; }
        if (!e.hush && every(2.2)) { e.attr = this.call(s, e, e.x, e.y, 17, 2.45, 2.4, 0.004)?.id ?? 0; s.emit({ t: "streettick", k: e.k, x: e.x, y: e.y }); }
        if (s.tick % 6 === 0 && !e.hush && this.crowd(s, e.x, e.y, 1.9) >= 3) e.bad += DT * 6; if (e.bad > 9) { this.end(s, e, false); break; }
        if (this.work(s, e, 0.35) && e.p >= D.need) { this.end(s, e, true); s.openDraft(); } break;
      }
      case "organ": {
        if (every(4)) s.emit({ t: "streettick", k: e.k, x: e.x, y: e.y });
        if (!e.mode) { if (this.work(s, e, 0.35) && e.p >= D.need) { e.mode = 1; e.t = Math.max(e.t, 0); e.bad = 4.5; s.emit({ t: "streetfuse", k: e.k, x: e.x, y: e.y, n: 4.5, r: 5 }); const a = s.attrById(e.attr); if (a) { a.r = 24; a.until = s.t + 5; } } }
        else if ((e.bad -= DT) <= 0) { const was = s.kills; this.clear(s, e); s.blast(e.x, e.y, 5, 190 * s.cfg.stats.hazard * s.mods.hazardDmg, "drum"); const n = s.kills - was; if (n >= 6) { s.drop("bronze", e.x, e.y, 1); s.drop("scrap", e.x, e.y, 8); } this.end(s, e, n >= 6); break; }
        else e.t = Math.min(e.t, D.max - 1);
        if (e.t >= D.max - DT) this.clear(s, e); break;
      }
      case "surge": {
        if (every(5) || e.t < DT * 1.5) this.call(s, e, e.x, e.y, 13, 2.1, 5, 0.01); if (s.tick % 6 === 0) for (const i of e.ids) { const h = s.haz[i]; if (h.k === "cable" || h.st > 0) continue; if (this.crowd(s, h.x, h.y, 1.7) >= 3) { s.hurtHaz(h, 999, 0.1); if (h.k === "crane") s.emit({ t: "cranecut", x: h.x, y: h.y }); } }
        for (const q of s.ev) if (q.t === "kill" && q.r && d2({ x: q.x!, y: q.y! }, e.x, e.y) < 190) e.p++; if (!e.won && e.p >= D.need) { s.drop("bronze", e.x, e.y, 1); this.end(s, e, true); } break;
      }
      case "crate": {
        if (d2(e, s.x, s.y) < 4.41 && s.hurtT > 0.35 && s.dashT <= 0) { // what is done stays done, so you can leave and come back
          const was = e.p; e.p += DT; e.hush = this.bellNear(s, e.x, e.y, 14); if (Math.floor(e.p / 0.9) !== Math.floor(was / 0.9)) { this.call(s, e, e.x, e.y, e.hush ? 4 : 16, 2.2, 1.6, e.hush ? 0 : 0.03); s.emit({ t: "streettick", k: e.k, x: e.x, y: e.y, r: e.hush ? 4 : 16 }); }
          if (e.p >= D.need) { this.clear(s, e); s.drop("bronze", e.x, e.y, 2); s.drop("scrap", e.x, e.y, 12); this.end(s, e, true); }
        } break;
      }
      case "lights": {
        const n = e.p, q = e.path[n]; if (n < 4 && d2(q, s.x, s.y) < 3.8) { e.p++; e.t = Math.max(0, STREET.lights.max - 22); this.call(s, e, q.x, q.y, 7 + n * 3, 2.1, 2.5, 0.015); s.emit({ t: "streettick", k: e.k, x: q.x, y: q.y, n: e.p, r: 7 + n * 3 }); e.x = e.path[Math.min(3, e.p)].x; e.y = e.path[Math.min(3, e.p)].y; }
        if (e.p >= 4) { const c = s.landing(e.path[4].x, e.path[4].y); s.caches.push({ x: c.x, y: c.y, k: "find", open: false, p: 0 }); e.x = c.x; e.y = c.y; this.end(s, e, true); } break;
      }
      case "rival": this.rival(s, e, every); break;
      case "toll": { for (const q of s.ev) if (q.t === "kill") e.p++; if (every(2) || e.t < DT * 1.5) s.emit({ t: "streettick", k: e.k, x: e.x, y: e.y }); if (e.t >= D.max - DT) { if (e.p >= D.need) s.heal(10); this.end(s, e, e.p >= D.need); } break; }
    }
  }
  private clear(s: Sim, e: StreetE) { const c = s.cell(e.x, e.y); if (this.solid[c] === LOW) this.solid[c] = OPEN; }

  /** Runs for the cache, forces it, and is off with it. Shots, a bell at their feet, a crowd or your hand on them make them let go. */
  private rival(s: Sim, e: StreetE, every: (sec: number) => boolean) {
    e.px = e.mx; e.py = e.my; const c = s.caches[e.cache], dp = d2({ x: e.mx, y: e.my }, s.x, s.y);
    const toward = (x: number, y: number, sp: number): boolean => {
      const k = `${Math.floor(x)},${Math.floor(y)},${Math.floor(s.tick / 90)}`; if (!this.field || this.fk !== k) { this.fk = k; this.field = walk(s.solid, s.w, s.h, Math.floor(x), Math.floor(y), this.field ?? undefined); }
      if (d2({ x: e.mx, y: e.my }, x, y) < 0.8) return true; const cx = Math.floor(e.mx), cy = Math.floor(e.my), f = this.field; let bv = f[cy * s.w + cx], gx = x, gy = y;
      for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) { if ((!ox && !oy) || s.sol(cx + ox, cy + oy) || (ox && oy && (s.sol(cx + ox, cy) || s.sol(cx, cy + oy)))) continue; const v = f[(cy + oy) * s.w + cx + ox]; if (v < bv) { bv = v; gx = cx + ox + 0.5; gy = cy + oy + 0.5; } }
      const L = Math.sqrt(d2({ x: gx, y: gy }, e.mx, e.my)) || 1; e.face = datan2(gy - e.my, gx - e.mx); e.sp = sp; const o = { x: e.mx + ((gx - e.mx) / L) * sp * DT, y: e.my + ((gy - e.my) / L) * sp * DT }; s.collide(o, 0.3); e.mx = o.x; e.my = o.y; return false;
    };
    const scared = e.mode < 3 && (dp < 2.2 || (s.lastShot < DT * 1.5 && dp < 81 && s.los(s.x, s.y, e.mx, e.my)) || this.bellNear(s, e.mx, e.my, 4.5) || (s.tick % 6 === 0 && this.crowd(s, e.mx, e.my, 1.2) >= 3));
    if (e.mode < 2 && c.open) { e.mode = 3; e.won = true; e.bad = 2.6; s.emit({ t: "streettick", k: e.k, x: e.mx, y: e.my, n: 3 }); }
    else if (scared && (e.mode === 2 || dp < 400)) {
      if (e.mode === 2) { const o = s.landing(e.mx, e.my); s.caches.push({ x: o.x, y: o.y, k: e.loot || "scrap", open: false, p: 0 }); }
      e.mode = 3; e.won = true; e.bad = 2.6; s.emit({ t: "streettick", k: e.k, x: e.mx, y: e.my, n: 3 });
    }
    if (e.mode === 0) { if (toward(c.x, c.y, 3.9)) { e.mode = 1; e.sp = 0; } }
    else if (e.mode === 1) { e.p += DT; e.face = datan2(c.y - e.my, c.x - e.mx); if (every(0.9)) { this.call(s, e, e.mx, e.my, 12, 2, 1.4, 0.005); s.emit({ t: "streettick", k: e.k, x: e.mx, y: e.my, n: 1 }); } if (e.p >= STREET.rival.need) { c.open = true; e.loot = c.k as StreetE["loot"]; e.mode = 2; s.emit({ t: "streettick", k: e.k, x: e.mx, y: e.my, n: 2 }); } }
    else {
      let b = s.zone.edges[0], bv = -1e9; if (e.ids.length) b = s.zone.edges[e.ids[0]]; else { s.zone.edges.forEach((q, i) => { const v = d2(q, s.x, s.y) - d2(q, e.mx, e.my); if (v > bv) { bv = v; b = q; e.ids[0] = i; } }); } // the way out that leaves you behind
      const gone = toward(b.x, b.y, e.mode === 3 ? 5.2 : 4.1); if (e.mode === 3) { if ((e.bad -= DT) <= 0 || gone) this.end(s, e, true); } else if (gone) this.end(s, e, false);
    }
    if (e.mode !== 3) { if (e.t > STREET.rival.max - 1) this.end(s, e, false); } else e.t = Math.min(e.t, STREET.rival.max - 1);
  }
}
