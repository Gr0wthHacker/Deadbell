/** The five later jobs: hold a platform, relight lamps, push a cart, feed a pit, and take keepsakes in silence. Rules, the line on the play screen and where to go next. */
import { angDiff, datan2, dcos, dsin } from "./dmath";
import { DT } from "./data";
import { walk } from "./gen/build";
import type { FoeE, Sim, SiteE } from "./sim";
import { St } from "./sim";
import { playPoint, playText } from "./modeplay";

interface P { x: number; y: number }
export interface JobState {
  hold?: { /** which ring counts, 0 or 1 */ at: number; /** seconds kept, and how many it takes */ kept: number; need: number; /** Hushed in the ring */ crowd: number; /** the clock runs */ on: boolean; /** the horn has started in this ring */ begun: boolean; side: number; next: number };
  lamps?: { /** number in zone.lamps for each site */ i: number[]; /** until when they shy away from it, and when it can flash again */ shy: number[]; cool: number[]; /** seconds with a crowd against it. It goes out once at most */ bad: number[]; once: boolean[] };
  cart?: { path: P[]; /** meters from the start of the path to each point */ at: number[]; gone: number; best: number; /** meters left at the start */ all: number; /** 0 rolls, 1 broken down, 2 mended */ fix: number; crowd: number; face: number; /** rolling 1, still 0, pushed back -1 */ roll: number };
  pit?: { n: number; goal: number; /** Hushed on it, standing or fallen */ on: number; /** seconds it stays open, then seconds until it is shut */ open: number; shut: number; /** seconds at the lever */ wait: number; got: number; /** when the winch clangs next */ next: number };
  quiet?: { /** taken with nobody hunting close by */ silent: number; /** seconds left to stand still after the floor creaked */ creak: number; paid: boolean };
}
export const RING = 4.5, PIT = 3.4, REACH = 2.6, ROLL = 1.5, BOLD = 12;
const JAM = 5, SHUT = 8, LIT = 6, CLANG = 14, MOTHS = 6, KIND = { hold: "ring", lamps: "lamp", cart: "cart", pit: "pit", quiet: "keep" } as const;
const near2 = (a: P, b: P, r: number) => (a.x - b.x) ** 2 + (a.y - b.y) ** 2 < r * r;
const mine = (s: Sim): SiteE[] => { const k = KIND[s.job as keyof typeof KIND]; return k ? s.sites.filter((q) => q.k === k) : []; };
const hunts = (f: FoeE) => f.st === St.hunt || f.st === St.wind;
const big = (f: FoeE) => !!f.d.boss || f.k === "marked" || f.k === "nest";

/** after the sites are in place */
export function startJob(s: Sim): JobState {
  const q = mine(s), line = s.cfg.spec.line; if (!q.length) return {};
  if (s.job === "hold") return { hold: { at: 0, kept: 0, need: 55, crowd: 0, on: false, begun: false, side: 0, next: 3 } };
  if (s.job === "lamps") { for (const l of q) l.need = 1.4; return { lamps: { i: q.map((l) => s.zone.lamps.findIndex((z) => near2(z, l, 0.2))), shy: q.map(() => -1), cool: q.map(() => -1), bad: q.map(() => 0), once: q.map(() => false) } }; }
  if (s.job === "cart") { q[0].need = 3; const c: NonNullable<JobState["cart"]> = { path: [], at: [], gone: 0, best: 0, all: 0, fix: 0, crowd: 0, face: 0, roll: 0 }; plan(s, c, q[0]); c.all = c.at[c.at.length - 1]; return { cart: c }; }
  if (s.job === "pit") { const l = s.sites.find((z) => z.k === "lever"); if (l) l.need = 0.5; return { pit: { n: 0, goal: 46 + Math.max(0, Math.min(20, line - 5)), on: 0, open: 0, shut: 0, wait: 0, got: 0, next: 0 } }; }
  for (const k of q) k.need = 1.2; return { quiet: { silent: 0, creak: 0, paid: false } };
}
/** how fast trouble gathers: slower for whoever has not fired for a while, slowest for whoever creeps */
export function calm(s: Sim): number { if (s.stir >= 3 || s.quietT <= (s.jb.quiet ? 3 : 4)) return 1; return s.softT > 2 || s.jb.quiet ? 0.35 : 0.65; }
export function stepJob(s: Sim): void {
  if (s.jobDone) { if (s.jb.lamps) shine(s, s.jb.lamps); if (s.jb.pit) gape(s, s.jb.pit); return; }
  if (s.jb.hold) hold(s, s.jb.hold); else if (s.jb.lamps) lamps(s, s.jb.lamps); else if (s.jb.cart) cart(s, s.jb.cart); else if (s.jb.pit) pit(s, s.jb.pit); else if (s.jb.quiet) quiet(s, s.jb.quiet);
}

// ------------------------------------------------------------------ hold the platform
function hold(s: Sim, h: NonNullable<JobState["hold"]>) {
  const rs = mine(s), r = rs[h.at]; if (!r) return; const here = near2(r, s, RING);
  if (!h.begun) { if (!here) return; h.begun = true; h.next = 2.5; s.emit({ t: "holdstart", x: r.x, y: r.y, r: RING, n: h.need - h.kept }); }
  h.crowd = 0; s.near(r.x, r.y, RING, (f, d2) => { if (d2 < RING * RING) h.crowd++; });
  const on = here && h.crowd < JAM; if (on !== h.on) { h.on = on; s.emit({ t: on ? "holdon" : "holdoff", x: r.x, y: r.y, k: here ? "crowd" : "out" }); }
  if (on) { h.kept += DT; r.p = h.kept; } r.on = on ? 1 : 0; r.foe = here && !on ? 1 : -1; r.need = h.need;
  // the horn hums, and they come from a new side each time
  if (s.tick % 180 === 0) s.noise(r.x, r.y, 19, "machine", 2.3, 5, 0.01, {});
  h.next -= DT; if (h.next <= 0) { h.next = 8.5; if (s.foes.length < 130) flank(s, h, r, 6 + Math.min(7, s.cfg.spec.line * 0.4)); }
  if (!h.at && rs[1] && h.kept >= h.need / 2) { // the old ring keeps ringing for a moment, which buys a head start
    r.done = true; h.at = 1; h.begun = h.on = false; stun(s, r, 6, 1.2); s.noise(r.x, r.y, 22, "machine", 2.6, 5, 0, {}); s.emit({ t: "holdmove", x: rs[1].x, y: rs[1].y, r: RING });
  } else if (h.kept >= h.need) { for (const q of rs) q.done = true; stun(s, r, 9, 2.2); s.emit({ t: "holdhorn", x: r.x, y: r.y, r: 9 }); }
}
/** a push from a side they did not come from last time */
function flank(s: Sim, h: NonNullable<JobState["hold"]>, r: P, budget: number) {
  const es = s.zone.edges.filter((e) => !near2(e, s, 13)); if (!es.length) return; const way = (e: P) => datan2(e.y - r.y, e.x - r.x), fresh = es.filter((e) => Math.abs(angDiff(h.side, way(e))) > 1.3);
  const e = s.rng.weighted(fresh.length ? fresh : es, (q) => { const d = (q.x - r.x) ** 2 + (q.y - r.y) ** 2; return d < 700 ? 5 : d < 1700 ? 2 : 0.4; }); h.side = way(e); s.spawnPack(budget, e);
}
function stun(s: Sim, p: P, r: number, secs: number) { s.near(p.x, p.y, r, (f) => { f.stun = Math.max(f.stun, big(f) ? secs * 0.3 : secs); }); }

// ------------------------------------------------------------------ light the way
function lamps(s: Sim, l: NonNullable<JobState["lamps"]>) {
  const qs = mine(s);
  qs.forEach((q, i) => {
    if (!q.done) {
      if (near2(q, s, 2.1) && s.hurtT > 0.35 && s.dashT <= 0) { if (q.p === 0) s.emit({ t: "work", x: q.x, y: q.y, k: q.k }); q.p += DT; } else q.p = Math.max(0, q.p - DT * 0.35);
      if (q.p >= q.need) { q.done = true; l.bad[i] = 0; s.sc.job += 60 * s.mult; flash(s, l, i, q, 7, "lampon", qs.filter((z) => z.done).length); s.noise(q.x, q.y, 16, "machine", 2, 2.5, 0.05, {}); s.beat(4); }
    } else {
      // whoever comes back to one with a crowd behind them sees it flash again
      if (s.t > l.cool[i] && near2(q, s, 2.2)) { let n = 0; s.near(q.x, q.y, 5, (f) => { if (hunts(f)) n++; }); if (n >= 3) flash(s, l, i, q, 4, "lampflare", n); }
      // a crowd gathers at the hum of a lit one, like moths, and six of them against it for six seconds put it out
      if (!l.once[i] && s.t > l.shy[i] + 3 && s.tick % 300 === (i * 60) % 300) s.noise(q.x, q.y, 11, "machine", 1.2, 9, 0, {});
      if (!l.once[i]) { let n = 0; s.near(q.x, q.y, 1.6, () => n++); const was = l.bad[i]; l.bad[i] = n >= MOTHS ? was + DT : Math.max(0, was - DT); if (was < 2 && l.bad[i] >= 2) s.emit({ t: "lampweak", x: q.x, y: q.y }); if (l.bad[i] >= LIT) { q.done = false; q.p = 0; l.once[i] = true; l.shy[i] = -1; s.emit({ t: "lampout", x: q.x, y: q.y }); } }
    }
  });
  if (qs.every((q) => q.done)) { qs.forEach((q, i) => { l.shy[i] = s.t + 6; stun(s, q, 8, 1.5); }); s.emit({ t: "lampsall", x: s.x, y: s.y }); }
  shine(s, l);
}
function flash(s: Sim, l: NonNullable<JobState["lamps"]>, i: number, q: P, secs: number, t: string, n: number) { stun(s, q, 6, 1.3); l.shy[i] = s.t + secs; l.cool[i] = s.t + 20; s.emit({ t, x: q.x, y: q.y, r: 6, n }); }
/** the light itself, and the dead backing away from it */
function shine(s: Sim, l: NonNullable<JobState["lamps"]>) {
  mine(s).forEach((q, i) => {
    if (l.i[i] >= 0) s.lampsOn[l.i[i]] = q.done; if (s.t >= l.shy[i]) return;
    s.near(q.x, q.y, 4.6, (f, d2) => { if (big(f)) return; const d = Math.sqrt(d2) || 0.1, k = f.sp * 0.27; f.kx += ((f.x - q.x) / d) * k; f.ky += ((f.y - q.y) / d) * k; });
  });
}

// ------------------------------------------------------------------ push the cart
/** the way to the tram, clear of live cables where it can be, and eased round the corners */
function plan(s: Sim, c: NonNullable<JobState["cart"]>, q: P) {
  const e = s.zone.exit, w = s.w, skip = new Uint8Array(w * s.h), R = s.on("downpour") ? 4 : 3.1; let any = false;
  for (const h of s.haz) if (h.k === "cable") for (let y = Math.floor(h.y - R); y <= h.y + R; y++) for (let x = Math.floor(h.x - R); x <= h.x + R; x++) if (x >= 0 && y >= 0 && x < w && y < s.h && near2({ x: x + 0.5, y: y + 0.5 }, h, R)) { skip[y * w + x] = 1; any = true; }
  const ex = Math.floor(e.x), ey = Math.floor(e.y), at = s.cell(q.x, q.y); let f = walk(s.solid, w, s.h, ex, ey, undefined, any ? skip : undefined); if (f[at] === 65535) f = walk(s.solid, w, s.h, ex, ey);
  const out: P[] = [{ x: q.x, y: q.y }]; let x = Math.floor(q.x), y = Math.floor(q.y);
  for (let k = 0; k < 900 && f[y * w + x] > 14 && f[y * w + x] < 65535; k++) { // one step down at a time, away from walls where two are as good
    let bx = x, by = y, bv = 1e9;
    for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) { if ((!ox && !oy) || s.sol(x + ox, y + oy) || (ox && oy && (s.sol(x + ox, y) || s.sol(x, y + oy)))) continue; let v = f[(y + oy) * w + x + ox] - (ox && oy ? 2 : 0); if (f[(y + oy) * w + x + ox] >= f[y * w + x]) continue; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (s.sol(x + ox + a, y + oy + b)) v += 3; if (v < bv) { bv = v; bx = x + ox; by = y + oy; } }
    if (bx === x && by === y) break; x = bx; y = by; out.push({ x: x + 0.5, y: y + 0.5 });
  }
  for (let r = 0; r < 3; r++) for (let i = 1; i < out.length - 1; i++) { const a = out[i - 1], b = out[i + 1], m = { x: out[i].x * 0.4 + (a.x + b.x) * 0.3, y: out[i].y * 0.4 + (a.y + b.y) * 0.3 }; if (!s.sol(Math.floor(m.x), Math.floor(m.y))) { s.collide(m, 0.48); if (!s.sol(Math.floor(m.x), Math.floor(m.y))) out[i] = m; } }
  c.path = out; c.at = [0]; for (let i = 1; i < out.length; i++) c.at.push(c.at[i - 1] + Math.sqrt((out[i].x - out[i - 1].x) ** 2 + (out[i].y - out[i - 1].y) ** 2)); c.gone = c.best = 0;
}
/** the point so many meters along */
function along(c: NonNullable<JobState["cart"]>, m: number): P & { a: number } {
  const p = c.path, last = p.length - 1; if (last < 1) return { ...p[0], a: c.face }; let i = 1; while (i < last && c.at[i] < m) i++; const a = p[i - 1], b = p[i], L = c.at[i] - c.at[i - 1] || 1, k = Math.max(0, Math.min(1, (m - c.at[i - 1]) / L)); return { x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k, a: datan2(b.y - a.y, b.x - a.x) };
}
function cart(s: Sim, c: NonNullable<JobState["cart"]>) {
  const q = mine(s)[0]; if (!q) return; const here = near2(q, s, REACH), end = c.at[c.at.length - 1];
  c.crowd = 0; s.near(q.x, q.y, 0.9, () => c.crowd++); const was = c.roll; c.roll = 0; q.foe = c.crowd >= 4 ? 1 : -1;
  if (c.fix === 1) { // it wants a hand for three seconds
    if (here && s.hurtT > 0.35 && s.dashT <= 0 && s.mag < 2) { q.p += DT; if (q.p >= q.need) { c.fix = 2; q.p = 0; s.emit({ t: "cartfixed", x: q.x, y: q.y }); } } else q.p = Math.max(0, q.p - DT * 0.2); return;
  }
  if (c.crowd >= 4) { if (c.gone > c.best - 3 && c.gone > 0) { c.gone = Math.max(0, c.gone - 0.4 * DT); c.roll = -1; } if (was >= 0) s.emit({ t: "cartjam", x: q.x, y: q.y }); c.roll = -1; }
  else if (here && !trainDue(s, c, q)) { c.gone += ROLL * DT; c.best = Math.max(c.best, c.gone); c.roll = 1; if (!q.on) { q.on = 1; s.emit({ t: "cartgo", x: q.x, y: q.y }); s.beat(5); } if (s.tick % 420 === 0 && s.foes.length < 130) s.spawnPack(5 + Math.min(6, s.cfg.spec.line * 0.3)); if (s.tick % 36 === 0) { s.noise(q.x, q.y, 9, "gun", 1.7, 1.5, 0.002, {}); s.emit({ t: "squeak", x: q.x, y: q.y, r: 9 }); } }
  if (!c.roll) return;
  if (s.tick % 10 === 0) { const f = along(c, c.gone + 1); if (s.sol(Math.floor(f.x), Math.floor(f.y)) || s.sol(Math.floor(q.x), Math.floor(q.y))) { const o = s.landing(q.x, q.y); q.x = o.x; q.y = o.y; plan(s, c, q); return; } }
  const p = along(c, c.gone); q.x = p.x; q.y = p.y; c.face += angDiff(c.face, p.a) * 0.15;
  if (c.roll > 0) s.near(q.x, q.y, 0.5, (f) => { if (big(f) || f.d.heavy > 3) return; const v = dcos(p.a) * (f.y - q.y) - dsin(p.a) * (f.x - q.x) >= 0 ? 1 : -1; f.kx += -dsin(p.a) * v * 0.8; f.ky += dcos(p.a) * v * 0.8; }); // nudges a straggler out of the way
  if (c.fix === 0 && end - c.gone <= c.all / 2) { c.fix = 1; q.p = 0; s.beat(8); s.emit({ t: "cartbroke", x: q.x, y: q.y }); }
  else if (c.gone >= end - 0.05 || near2(q, s.zone.exit, 1.6)) { q.done = true; c.roll = 0; s.emit({ t: "carthome", x: q.x, y: q.y }); }
}
/** it waits at the rails while a tram is close */
function trainDue(s: Sim, c: NonNullable<JobState["cart"]>, q: P): boolean {
  if (!s.zone.rails.length) return false; const n = along(c, c.gone + 1.2);
  return s.zone.rails.some((r, i) => Math.abs(q.y - r.y) >= 2 && Math.abs(n.y - r.y) < 2.1 && (s.nextTram[i] - s.t < 3 || s.trams.some((m) => m.rail === i)));
}

// ------------------------------------------------------------------ feed the pit
function pit(s: Sim, p: NonNullable<JobState["pit"]>) {
  const q = mine(s)[0], l = s.sites.find((z) => z.k === "lever"); if (!q || !l) return;
  p.on = 0; s.near(q.x, q.y, PIT, (f, d2) => { if (d2 < PIT * PIT) p.on++; }); for (const c of s.corpses) if (near2(c, q, PIT)) p.on++; q.foe = p.on;
  // while it is shut and someone is there, the winch clangs now and then and draws them onto it
  if (!p.open && !p.shut && s.t > p.next && near2(l, s, 15)) { p.next = s.t + CLANG; s.noise(q.x, q.y, 16, "machine", 2.5, 5, 0.01, { pull: true }); s.noise(q.x, q.y, 34, "machine", 1.55, CLANG, 0, {}); /* the clang turns heads, the hum brings whoever is wandering */ s.emit({ t: "pitclang", x: q.x, y: q.y, r: 16 }); }
  gape(s, p); if (p.open > 0 || p.shut > 0) { l.p = 0; p.wait = 0; } else if (near2(l, s, 1.9)) {
    // it waits for a few to stand there, so that nobody wastes it by standing close
    p.wait += DT; if (p.on >= 4 || (p.on > 0 && p.wait > 3)) l.p += DT; else l.p = 0;
    if (l.p >= l.need) { l.p = 0; p.open = 1; p.got = 0; s.emit({ t: "pitopen", x: q.x, y: q.y, r: PIT }); s.noise(q.x, q.y, 20, "machine", 2.2, 5, 0.05, {}); gape(s, p); }
  } else { l.p = 0; p.wait = 0; }
  if (p.n >= p.goal && p.open <= 0) q.done = l.done = true;
}
/** open for a second, and whoever steps in goes down too. Then it winds shut */
function gape(s: Sim, p: NonNullable<JobState["pit"]>) {
  if (p.open <= 0) { if (p.shut > 0) { p.shut -= DT; if (p.shut <= 0) { p.shut = 0; p.next = s.t + 2.5; s.emit({ t: "pitready", x: mine(s)[0].x, y: mine(s)[0].y }); } } return; }
  const q = mine(s)[0], was = s.kills, first = p.open >= 1; p.open = Math.max(0, p.open - DT);
  s.near(q.x, q.y, PIT, (f, d2) => {
    if (d2 > (PIT - 0.15) ** 2 || f.k === "nest") return;
    if (f.d.boss || f.k === "marked" || f.k === "slab") { if (f.env > 0) return; f.stun = Math.max(f.stun, 1.4); s.hurtFoe(f, f.max * (f.d.boss ? 0.12 : f.k === "slab" ? 0.55 : 0.12), "hazard", null, true); f.env = 1.5; } else s.hurtFoe(f, 1e7, "hazard", null, true);
  });
  const n = s.kills - was + (first ? s.corpses.filter((c) => near2(c, q, PIT) && c.t < s.t - DT / 2).length : 0); p.got += n; p.n += n; // whoever fell on it before goes down as well
  if (first) s.corpses = s.corpses.filter((c) => !near2(c, q, PIT));
  if (near2(q, s, PIT)) { const a = datan2(s.y - q.y, s.x - q.x), o = s.landing(q.x + dcos(a) * (PIT + 0.4), q.y + dsin(a) * (PIT + 0.4)); s.x = o.x; s.y = o.y; if (first) s.damage(8, null, "crush", q); }
  if (p.open <= 0) { p.shut = SHUT; s.corpses = s.corpses.filter((c) => !near2(c, q, PIT)); s.sc.job += 8 * p.got * s.mult; s.emit({ t: "pitdrop", x: q.x, y: q.y, n: p.got, r: p.n }); if (!s.jobDone) s.beat(7); }
}

// ------------------------------------------------------------------ not a sound
function quiet(s: Sim, z: NonNullable<JobState["quiet"]>) {
  const qs = mine(s);
  for (const q of qs) {
    if (q.done) continue; if (!near2(q, s, 1.4) || s.mag > 1 || s.dashT > 0 || s.hurtT < 0.35) { q.p = Math.max(0, q.p - DT * 0.5); continue; }
    const was = q.p; if (!was) s.emit({ t: "work", x: q.x, y: q.y, k: q.k }); q.p += DT;
    if (was < 0.5 && q.p >= 0.5 && s.foes.some((f) => f.st === St.sleep && near2(f, q, 5))) { z.creak = 0.6; s.emit({ t: "creak", x: q.x, y: q.y }); }
    if (q.p < q.need) continue; q.done = true; const clean = !s.foes.some((f) => hunts(f) && near2(f, s, BOLD)), n = qs.filter((k) => k.done).length; z.creak = 0;
    s.sc.job += 80 * s.mult; if (clean) { z.silent++; s.sc.job += 320; s.charge(0.12); } else s.stir = Math.min(5.99, s.stir + 0.3 * s.mods.stirGain); s.emit({ t: "keepsake", x: q.x, y: q.y, n, k: clean ? "silent" : "", r: n - 1 });
  }
  // the floor creaks: a step now wakes the room, standing still does not
  if (z.creak > 0) { z.creak -= DT; if (s.mag) { z.creak = 0; let n = 0; for (const f of s.foes) if (f.st === St.sleep && near2(f, s, 4.5)) { f.st = St.idle; f.t = 0.5; f.face = datan2(s.y - f.y, s.x - f.x); n++; } if (n) s.emit({ t: "woke", x: s.x, y: s.y, n }); } }
  if (!z.paid && qs.every((q) => q.done)) { z.paid = true; const n = Math.max(0, 4 - Math.floor(s.stir)) * 150; s.sc.job += n; s.emit({ t: "quietend", x: s.x, y: s.y, n, r: z.silent }); }
}

// ------------------------------------------------------------------ for the play screen
/** one short line on how the job stands, and how far it is, 0 to 1 */
export function jobText(s: Sim): { t: string; p?: number } | null {
  if (s.md && !s.over) return playText(s, s.md); if (s.exitOpen || s.over) return null; const j = s.jb;
  if (j.hold) { const h = j.hold, n = Math.ceil(h.need - h.kept), p = h.kept / h.need; return { p, t: !h.begun ? (h.at ? "Get to the new ring" : "Get to the marked ring") : h.on ? `Hold on ${n} s` : h.crowd >= JAM ? "Too many in the ring" : "Get back in the ring" }; }
  if (j.lamps) { const q = mine(s), n = q.filter((l) => l.done).length; return { t: `Lamps ${n} of ${q.length}`, p: n / q.length }; }
  if (j.cart) { const c = j.cart, end = c.at[c.at.length - 1], left = Math.max(0, end - c.gone), p = 1 - Math.min(1, left / c.all), q = mine(s)[0]; return { p, t: c.fix === 1 ? "Mend the wheel. Stand by it" : c.crowd >= 4 ? "Clear them off the cart" : !q.on ? "Find the cart" : near2(q, s, REACH) ? `Cart, ${Math.ceil(left)} m to go` : "Stay close to the cart" }; }
  if (j.pit) { const q = j.pit; return { p: Math.min(1, q.n / q.goal), t: q.shut > 0 ? `Shutting. ${Math.min(q.n, q.goal)} of ${q.goal}` : q.on >= 4 ? `${q.on} on the trapdoor. Pull the lever` : `In the pit ${Math.min(q.n, q.goal)} of ${q.goal}` }; }
  if (j.quiet) { const q = mine(s), n = q.filter((k) => k.done).length; return { p: n / q.length, t: j.quiet.creak > 0 ? "Hold still" : `Keepsakes ${n} of ${q.length}` }; }
  return null;
}
/** where the player should go now */
export function jobPoint(s: Sim): P | null {
  if (s.md && !s.md.quiet) return playPoint(s, s.md); if (s.exitOpen) return null; const j = s.jb, q = mine(s); if (!q.length) return null;
  if (j.hold) return q[j.hold.at] ?? null; if (j.pit) return s.sites.find((z) => z.k === "lever") ?? q[0];
  if (j.cart) return j.cart.fix !== 1 && near2(q[0], s, REACH) ? along(j.cart, j.cart.gone + 7) : q[0];
  let best: P | null = null, bd = 1e9; for (const z of q) if (!z.done) { const c = s.landing(z.x, z.y), f = s.playerField[s.cell(c.x, c.y)], d = f < 65535 ? f : 1e6 + (z.x - s.x) ** 2; if (d < bd) { bd = d; best = z; } } return best;
}
