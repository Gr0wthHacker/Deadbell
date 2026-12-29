/** A stand-in player for balance tests and for the "Par" scores. It only sees what a player could see. */
import { AIM, B, FAR, type Input } from "./contract";
import { GADGETS } from "./data";
import { angDiff, datan2, dcos, dsin, TAU } from "./dmath";
import { walk } from "./gen/build";
import type { FoeE, Sim } from "./sim";
import { St } from "./sim";
import { tryWeld } from "./parts";
import { PRESS } from "./press";
import { jobPoint, PIT, RING } from "./jobs";
import { bossTip } from "./bossbot";
import { hidden } from "./bosses";

export interface BotStyle { name: string; quiet: number; greed: number; skill: number }
export const BOTS: BotStyle[] = [
  { name: "careful", quiet: 0.8, greed: 0.3, skill: 0.7 },
  { name: "mixed", quiet: 0.35, greed: 0.6, skill: 0.75 },
  { name: "loud", quiet: 0, greed: 0.8, skill: 0.7 },
  { name: "new", quiet: 0.1, greed: 0.4, skill: 0.3 },
];
/** creeps the whole way, holds fire, and shoots only with its back to the wall. For checking that a silent run can be finished */
export const GHOST: BotStyle = { name: "ghost", quiet: 1, greed: 0, skill: 0.95 };
/** The bench, the trader's table and the big move, for both kinds of stand-in: weld what fits when it is quiet, buy what is affordable, let go when the crowd is thick. */
function benchwork(s: Sim, care: number, f: () => number): Input | null {
  const o = (pick: number, aim = 0, dist = 0): Input => ({ dir: 0, mag: 0, b: 0, aim, dist, pick }), k = s.kit;
  if (s.draft) return null; // a find comes first, also when both open in one tick: the street takes no other answer until it is picked
  if (s.deal) { const c = s.deal.findIndex((q) => !q.sold && q.cost <= s.scrap && (q.kind !== "heal" || s.hp < s.maxHp * 0.6)); return o(c >= 0 && f() < 0.6 ? c + 1 : 5); }
  if (s.bag) return o(5);
  if (s.bench) {
    const can = (i: number, j: number) => tryWeld(k, s.bell, s.gadget, i, j).ok;
    for (let g = 4; g < 4 + k.guns.length; g++) for (const h of [s.wi, s.wi ^ 1]) if (h < k.builds.length && can(h, g)) return o(1, h, g);
    if (k.parts.length) { const j = 6 + Math.floor(f() * k.parts.length), at = [s.wi, s.wi ^ 1, 2, 3].filter((i) => can(i, j) && !(i === 2 && k.bell) && !(i === 3 && k.gadget)); // what is on a bell stays on it, or the two pieces would trade places for ever
      if (at.length) return o(1, at[Math.floor(f() * at.length)], j); if (k.parts.length >= PRESS && k.guns.length < 2) return o(4, (1 << PRESS) - 1); }
    return o(5);
  }
  if (s.draft || s.carry) return null; let n = 0, near = 0; for (const q of s.foes) if (q.st === St.hunt || q.st === St.wind) { const d = (q.x - s.x) ** 2 + (q.y - s.y) ** 2; if (d < 81) n++; if (d < 160) near++; }
  if (s.toll >= 1 && (n >= 9 || (n >= 4 && s.hp < s.maxHp * 0.4)) && f() < 0.05 + 0.2 * care) return o(7);
  if (s.floor && s.tick % 15 === 0) { if (k.builds.length < 2) return o(7, 254); if (k.guns.length < 2) return o(7, 255); if (s.floor.gun!.b && !k.builds[s.wi].b && f() < care) return o(7, 254); }
  if (!near && s.tick % 90 === 0 && f() < care && (k.parts.length >= 2 || k.guns.length)) { const j = k.parts.length ? 6 : 4; if (k.builds[s.wi].parts.length < 3 || !k.bell || (s.gadget && !k.gadget) || k.parts.length >= 3 || k.guns.some((g) => !g.b)) { void j; return o(7, 1); } }
  return null;
}
/** What the gun in hand asks of whoever holds it: stand while a spike winds up, and leave a sewing machine to its work and take the other gun. nd: how near the closest one is */
function handy(s: Sim, hunted: number, nd: number): { stand: boolean; swap: boolean } {
  const w = s.weapon, o = s.guns[s.wi ^ 1], out = { stand: false, swap: false }; if (!w || s.carry) return out; const far = s.weapon.range * 0.75;
  if (w.kind === "drive") out.stand = hunted > 0 && s.arm.wind < 1 && s.reload <= 0 && nd > 2.4 && nd < far && !s.danger.some((q) => (q.x - s.x) ** 2 + (q.y - s.y) ** 2 < (q.r + 0.6) ** 2);
  else if (w.still) out.stand = hunted > 0 && s.stillT < 0.7 && nd > 3.2 && nd < far && hunted < 5;
  if (o && s.reload <= 0) { const near = s.sentries.filter((q) => (q.x - s.x) ** 2 + (q.y - s.y) ** 2 < 60).length; if (w.kind === "sentry" && o.kind !== "sentry" && near && s.ammo[s.wi ^ 1] > 0) out.swap = true; else if (o.kind === "sentry" && w.kind !== "sentry" && hunted > 3 && !near && s.ammo[s.wi ^ 1] > 0) out.swap = true; }
  return out;
}
interface Goal { x: number; y: number; k: string; stay: number; /** how far from the spot is still good */ roam?: number; /** busy here: no wandering off for loot */ busy?: boolean; /** go softly */ soft?: boolean; /** where a bell would help */ bell?: { x: number; y: number } }
/** What a person who has read the job would do next, for the five later jobs. */
function laterGoal(s: Sim, hunted: number): Goal | null {
  const p = jobPoint(s), j = s.jb; if (!p || s.jobDone) return null; const d = (q: { x: number; y: number }) => Math.sqrt((q.x - s.x) ** 2 + (q.y - s.y) ** 2), k = `j${s.job}${Math.round(p.x / 3)},${Math.round(p.y / 3)}`;
  if (j.hold) return { ...p, k, stay: RING * 0.6, roam: RING - 0.7, busy: j.hold.begun };
  if (j.cart) { const c = s.sites.find((q) => q.k === "cart")!; return { x: c.x, y: c.y, k: `jcart${Math.round(c.x / 4)},${Math.round(c.y / 4)}`, stay: j.cart.fix === 1 ? 1.6 : 1.8, roam: 2.3, busy: d(c) < 9 && c.on > 0 }; }
  if (j.lamps) { // back to a lit one with a crowd behind you
    if (hunted >= 5 || (hunted >= 3 && s.hp < s.maxHp * 0.45)) { const ls = s.sites.filter((q) => q.k === "lamp"); let b: Goal | null = null, bd = 13; ls.forEach((q, i) => { if (q.done && (s.t > j.lamps!.cool[i] || s.t < j.lamps!.shy[i] - 1.5) && d(q) < bd) { bd = d(q); b = { x: q.x, y: q.y, k: `jlit${i}`, stay: 1.7, roam: 2, busy: true }; } }); if (b) return b; }
    return { ...p, k, stay: 1.6, roam: 1.9, busy: d(p) < 5 };
  }
  if (j.pit) {
    const q = s.sites.find((z) => z.k === "pit")!, bell = s.bells.find((b) => (b.x - q.x) ** 2 + (b.y - q.y) ** 2 < PIT * PIT), full = j.pit.on >= 9 || (j.pit.on >= 4 && (!bell ? j.pit.next - s.t < 9.6 && j.pit.next - s.t > 1 : bell.until - s.t < 1.4)) || (j.pit.on >= 4 && s.hp < s.maxHp * 0.5); let about = 0; for (const f of s.foes) if (f.k !== "nest" && (f.x - q.x) ** 2 + (f.y - q.y) ** 2 < 330) about++;
    const near = d(p) < 14; return { ...p, k, stay: full ? 1.3 : 2.8, roam: full ? 1.6 : 3.6, busy: near && about >= 4, bell: near && j.pit.shut < 2.5 && !j.pit.open && !bell && about >= 5 && d(q) > 4.6 && d(q) < 11 * s.mods.bellThrow ? { x: q.x, y: q.y } : undefined };
  }
  return { ...p, k, stay: 0.7, roam: 1.1, busy: d(p) < 9, soft: !hunted && d(p) < 11 };
}
/** What a person who has read the ticket would do on a side ride. */
function playGoal(s: Sim, hunted: number): Goal | null {
  const m = s.md; if (!m || m.out > 0) return null; const d = (q: { x: number; y: number }) => (q.x - s.x) ** 2 + (q.y - s.y) ** 2;
  if (m.cave) { const q = m.cave.marks[m.cave.at]; return { x: q.x, y: q.y, k: `pcave${m.cave.at}`, stay: m.cave.rest > 0 ? 3 : 1, roam: m.cave.rest > 0 ? 4.5 : undefined, busy: true }; }
  if (m.watch) { const w = m.watch, o = w.from[Math.floor(s.t / 4) % w.from.length], L = Math.sqrt((o.x - w.bell.x) ** 2 + (o.y - w.bell.y) ** 2) || 1, k = w.st === "build" && w.t < 14 ? 4 : w.crowd > 2 ? 2.5 : 1.5, q = s.landing(w.bell.x + ((o.x - w.bell.x) / L) * k, w.bell.y + ((o.y - w.bell.y) / L) * k); return { x: q.x, y: q.y, k: "pwatch", stay: 2.5, roam: 5, busy: true }; }
  if (m.quiet) { const q = s.exitOpen ? s.zone.exit : jobPoint(s); return q ? { x: q.x, y: q.y, k: `jquiet${Math.round(q.x / 3)},${Math.round(q.y / 3)}`, stay: 0.7, roam: 1.1, busy: true, soft: !hunted } : null; }
  if (m.junk) { let b: Goal | null = null, bd = 260; for (const q of s.picks) if (q.k === "gun" && s.kit.guns.length + s.kit.builds.length < 4) { const v = d(q); if (v < bd) { bd = v; b = { x: q.x, y: q.y, k: `p${q.id}`, stay: 0.8 }; } } return b; }
  return null;
}
/** building before a wave: something from the tray, a few steps out on a side they will come from */
function buildAt(s: Sim, f: () => number): Input | null {
  const w = s.md?.watch; if (!w || w.st !== "build" || w.t > 12 || !w.tray.length || s.tick % 24 || f() < 0.35) return null; const e = w.from[Math.floor(f() * w.from.length)], a = datan2(e.y - w.bell.y, e.x - w.bell.x), D = 4.5 + f() * 3, o = s.landing(w.bell.x + dcos(a) * D, w.bell.y + dsin(a) * D), G = GADGETS[s.gadget!].throwR;
  return { dir: 0, mag: 0, b: B.gadget, aim: Math.round((datan2(o.y - s.y, o.x - s.x) / TAU) * AIM + AIM * 2) % AIM, dist: Math.max(1, Math.min(FAR, Math.round((Math.sqrt((o.x - s.x) ** 2 + (o.y - s.y) ** 2) / G) * FAR))), pick: 0 };
}
/** turns a spot into the aim and distance of a throw */
function throwAt(s: Sim, o: Input, q: { x: number; y: number }) { const D = Math.sqrt((q.x - s.x) ** 2 + (q.y - s.y) ** 2); o.aim = Math.round((datan2(q.y - s.y, q.x - s.x) / TAU) * AIM + AIM * 2) % AIM; o.dist = Math.max(1, Math.min(FAR, Math.round((D / (11 * s.mods.bellThrow)) * FAR))); }
export class Bot {
  private field: Uint16Array = new Uint16Array(0); private key = ""; private think = 0; private last: Input = { dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 }; private stuck = 0; private sx = 0; private sy = 0; private wig = 0; private r = 12345; private skip = new Set<string>(); private goalT = 0;
  constructor(public st: BotStyle, seed = 1) { this.r = (seed * 7919 + 1) >>> 0; }
  private f() { this.r = (Math.imul(this.r, 1664525) + 1013904223) >>> 0; return this.r / 4294967296; }
  private goal(s: Sim, hunted = 0): Goal {
    const e = s.zone.exit, d = (q: { x: number; y: number }) => (q.x - s.x) ** 2 + (q.y - s.y) ** 2, low = s.hp < s.maxHp * 0.55;
    if (s.carry) return { ...e, k: "exit", stay: 1 };
    const caches = s.caches.filter((c) => !c.open && !c.sealed && !this.skip.has("c" + c.x)).sort((a, b) => d(a) - d(b));
    const meds = caches.find((c) => c.k === "meds");
    if (low && meds && d(meds) < 900) return { ...meds, k: "c" + meds.x, stay: 0.3 };
    if (s.last && s.tramAt < 0 && s.hp > s.maxHp * 0.55 && Math.sqrt(d(s.last)) * 1.5 < (s.last.until - s.t) * 4.2) return { x: s.last.x, y: s.last.y, k: "l" + s.last.x, stay: 0.4 };
    if (s.exitOpen) { const c = caches[0]; if (c && this.st.greed > 0.7 && s.tramAt < 0 && d(c) < 150) return { ...c, k: "c" + c.x, stay: 0.3 }; return { ...e, k: "exit", stay: 1.5 }; }
    const later = laterGoal(s, hunted); if (later && (later.busy || s.t > 170)) return later;
    if (caches[0] && d(caches[0]) < 60 + 240 * this.st.greed) return { ...caches[0], k: "c" + caches[0].x, stay: 0.3 };
    const side = s.sites.filter((q) => q.side && !q.done && !this.skip.has("s" + q.x)).sort((a, b) => d(a) - d(b))[0];
    if (side && d(side) < 500 * this.st.greed) return { x: side.x, y: side.y, k: "s" + side.x, stay: 1.5 };
    if (later) return later; const js = s.sites.filter((q) => !q.side && !q.done);
    if (s.job === "escort") { const a = s.allies.find((q) => q.k.startsWith("survivor") && !q.found && !q.dead); if (a) return { x: a.x, y: a.y, k: "a" + a.id, stay: 0.5 }; return { ...e, k: "exit", stay: 1 }; }
    if (js.length) { js.sort((a, b) => d(a) - d(b)); const q = js[0], far = q.k === "marked" || q.k === "boss" ? 6 : q.k === "nest" ? 5 : 1.4; return { x: q.x, y: q.y, k: "j" + q.k + q.foe + Math.round(q.x / 4) + Math.round(q.y / 4), stay: far }; }
    if (s.job === "gather" || s.job === "endless") { const h = s.haz.filter((q) => (q.k === "drum" && !q.st) || (q.k === "car" && q.st < 3) || (q.k === "cable" && q.charge > 10) || (q.k === "crane" && !q.st) || (q.k === "oil" && !q.st) || ((q.k === "gas" || q.k === "fall") && !q.st)).sort((a, b) => d(a) - d(b))[0]; if (h && s.t % 30 < 22) return { x: h.x, y: h.y, k: "h" + h.i, stay: h.k === "car" ? 9 : 7.5 }; }
    if (caches[0]) return { ...caches[0], k: "c" + caches[0].x, stay: 0.3 };
    const g = s.zone.gathers; const q = g[Math.floor(s.t / 14) % Math.max(1, g.length)] ?? e; return { x: q.x, y: q.y, k: "g" + q.x, stay: 2 };
  }
  input(s: Sim): Input {
    const q = benchwork(s, this.st.skill, () => this.f()); if (q) return q;
    if (s.draft) { const n = s.draft.length; return { dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 1 + Math.floor(this.f() * n) }; }
    if (--this.think > 0) return { ...this.last, b: this.last.b & B.hold };
    this.think = this.st.skill > 0.5 ? 4 : 8;
    let after = 0; s.near(s.x, s.y, 8, (f) => { if (f.st === St.hunt || f.st === St.wind) after++; }); const g = this.goal(s, after);
    const mk = g.k + (s.solid === s.solid ? "" : "");
    if (mk !== this.key || s.tick % 240 < 5) { if (mk !== this.key) this.goalT = s.t; this.key = mk; const [cx, cy] = open(s, g.x, g.y); this.field = walk(s.solid, s.w, s.h, cx, cy); }
    if (s.t - this.goalT > 45 && !g.k.startsWith("j") && !g.k.startsWith("a") && g.k !== "exit") this.skip.add(g.k);
    // threats
    let rx = 0, ry = 0, n = 0, close = 0, wind: FoeE | null = null, unaware = 0, nd = 99, wary = 0;
    s.near(s.x, s.y, 9, (f, d2) => {
      if (f.k === "nest") return; const d = Math.sqrt(d2) || 0.1;
      if (f.st === St.hunt || f.st === St.wind) { n++; if (d < nd) nd = d; const w = 1 / (d * d); rx -= ((f.x - s.x) / d) * w; ry -= ((f.y - s.y) / d) * w; if (d < 2.2) close++; if (f.st === St.wind && d < f.d.reach + 1 && f.k !== "gob") wind = f; } else { if (f.k !== "low") unaware++; if (this.st.quiet >= 1 && d < 5.5 && f.st !== St.sleep && Math.abs(angDiff(f.face, datan2(s.y - f.y, s.x - f.x))) < 1.4) { rx -= ((f.x - s.x) / d) * 0.12; ry -= ((f.y - s.y) / d) * 0.12; wary = 1; } }
    });
    for (const q of s.danger) { const d = Math.sqrt((q.x - s.x) ** 2 + (q.y - s.y) ** 2); if (d < q.r + 0.6) { rx += ((s.x - q.x) / (d || 0.1)) * 3; ry += ((s.y - q.y) / (d || 0.1)) * 3; if (q.at - s.t < 0.3) wind = s.foes[0] ?? null; } }
    for (const q of s.fires) { const d = Math.sqrt((q.x - s.x) ** 2 + (q.y - s.y) ** 2); if (d < q.r + 0.5) { rx += ((s.x - q.x) / (d || 0.1)) * 2; ry += ((s.y - q.y) / (d || 0.1)) * 2; } }
    s.zone.rails.forEach((r, i) => { if (Math.abs(r.y - s.y) < 2.2 && s.nextTram[i] - s.t < 2.2) ry += (s.y >= r.y ? 1 : -1) * 4; }); for (const q of s.trams) if (Math.abs(q.y - s.y) < 2.4) ry += (s.y >= q.y ? 1 : -1) * 4;
    let crowd = 0; for (const f of s.foes) if (f.k !== "nest" && (f.x - g.x) ** 2 + (f.y - g.y) ** 2 < 360) crowd++;
    let b = 0, to: { x: number; y: number } | null = null; const sk = this.f() < this.st.skill;
    const gd = Math.sqrt((g.x - s.x) ** 2 + (g.y - s.y) ** 2);
    // tools
    if (sk && s.bellCharges > 0 && (n >= 5 || (n >= 3 && s.hp < s.maxHp * 0.6) || (close >= 2) || (s.job === "vault" && s.sites.some((q) => q.k === "vault" && q.foe === 1)) || ((s.job === "gather" || s.job === "endless") && g.k[0] === "h" && gd < 10.5 && gd > 6 && crowd >= 4) || (g.k === "exit" && s.tramAt > 0 && n >= 3) || s.foes.some((f) => f.k === "choir" && f.vuln <= 0 && f.st !== St.sleep && Math.abs(f.x - s.x) < 13) || s.foes.some((f) => f.d.boss && f.st !== St.sleep && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 80))) b |= B.bell;
    if (g.bell && sk && s.bellCharges > 0) { b |= B.bell; to = g.bell; }
    if (sk && s.canShatter) for (const q of s.bells) if (!q.small && q.t > 1.6) { let m = 0; s.near(q.x, q.y, 3.4, () => m++); if (m >= 6) b |= B.bell; else b &= ~B.bell; }
    if (sk && s.gadget && s.gadgets > 0 && ((s.gadget === "medkit" && s.hp < s.maxHp * 0.5) || (s.gadget !== "medkit" && n >= 5 && nd > 1.6))) b |= B.gadget;
    if (sk && s.hint && s.hint.n >= (s.job === "gather" ? 3 : 4)) { const h = s.haz[s.hint.i], hd = Math.sqrt((h.x - s.x) ** 2 + (h.y - s.y) ** 2); if (hd > (h.k === "car" ? 6.2 : h.k === "gas" || h.k === "fall" || h.k === "hydrant" ? 1.5 : 5.7) || s.hint.label === "alarm") b |= B.trigger; }
    if (wind && sk && s.dashCd <= 0 && !s.carry) b |= B.dash;
    if (s.weapons.length > 1 && s.ammo[s.wi] <= 0 && n > 0 && s.ammo[s.wi ^ 1] > 0 && this.f() < 0.5) b |= B.swap;
    // moving
    const cx = Math.floor(s.x), cy = Math.floor(s.y); let bv = this.field[cy * s.w + cx], gx = 0, gy = 0;
    if (gd > g.stay) {
      let px = s.x, py = s.y, ix = cx, iy = cy; for (let k = 0; k < 3; k++) { let ox = 0, oy = 0; for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) { if ((!x && !y) || s.sol(ix + x, iy + y) || (x && y && (s.sol(ix + x, iy) || s.sol(ix, iy + y)))) continue; const v = this.field[(iy + y) * s.w + ix + x]; if (v < bv) { bv = v; ox = x; oy = y; } } if (!ox && !oy) break; ix += ox; iy += oy; px = ix + 0.5; py = iy + 0.5; if (k === 0) { gx = px - s.x; gy = py - s.y; } } gx = px - s.x; gy = py - s.y; if (gd < 1.8 && s.los(s.x, s.y, g.x, g.y)) { gx = g.x - s.x; gy = g.y - s.y; }
      const L = Math.sqrt(gx * gx + gy * gy) || 1; gx /= L; gy /= L;
    }
    // rush the job when calm; keep distance when pressed
    const working = gd < 2.2 && (g.k[0] === "j" || g.k[0] === "s" || g.k === "exit"); let fear = Math.min(1.6, n * 0.14 + close * 0.55) * (s.hp < s.maxHp * 0.4 ? 1.5 : 1) * (0.5 + this.st.skill * 0.7); if (working) fear *= close ? 0.9 : 0.25; if (s.job === "boss" || s.job === "hunt") fear *= 1.1; if (g.roam && gd < g.roam - 0.4 && close < 4) fear *= 0.6; if (wary && !n && !working) fear = 0.55;
    const rl = Math.sqrt(rx * rx + ry * ry); let dx = gx, dy = gy;
    if (rl > 0.001) { dx += (rx / rl) * fear * 1.5; dy += (ry / rl) * fear * 1.5; const side = this.f() < 0.02 ? -1 : 1; if (n > 2 && !working) { dx += (-ry / rl) * 0.5 * side; dy += (rx / rl) * 0.5 * side; } }
    // don't walk into walls or cable puddles
    let L = Math.sqrt(dx * dx + dy * dy); let mag: 0 | 1 | 2 = 0, a = 0;
    if (L > 0.12) {
      a = datan2(dy, dx); let best = -9, ba = a;
      for (let k = 0; k < 16; k++) { const q = (k / 16) * TAU; let v = 1.6 - Math.abs(angDiff(a, q)); for (const r of [0.6, 1.1, 1.7]) { const X = s.x + dcos(q) * r, Y = s.y + dsin(q) * r; if (s.sol(Math.floor(X), Math.floor(Y))) v -= 1.5 / r; for (const h of s.haz) if (h.k === "cable" && h.st === 0 && (h.x - X) ** 2 + (h.y - Y) ** 2 < 6.2) v -= 1; } if (v > best) { best = v; ba = q; } }
      a = ba; mag = n === 0 && this.st.quiet > 0 && unaware > 0 && this.f() < 0.35 + this.st.quiet ? 1 : 2; if (n === 0 && this.st.quiet > 0.6 && s.stir > 1.5) mag = 1; if (g.soft) mag = 1; if (this.st.quiet >= 1) mag = close || n > 2 ? 2 : 1;
    }
    if ((this.st.quiet >= 1 && n < 6 && (nd > 1.6 || !close)) || (this.st.quiet > 0.6 && n <= 1 && nd > 3) || g.soft || (s.jb.pit && g.busy && nd > 4)) b |= B.hold; if (g.soft && gd <= g.stay) mag = 0;
    // unstick
    if (s.tick - this.stuck > 40) { if (mag && (s.x - this.sx) ** 2 + (s.y - this.sy) ** 2 < 0.25) this.wig = 6; this.stuck = s.tick; this.sx = s.x; this.sy = s.y; }
    if (this.wig > 0) { this.wig--; a = this.f() * TAU; mag = 2; }
    { const q = handy(s, n, nd); if (q.stand && this.st.skill > 0.5) mag = 0; if (q.swap && this.f() < 0.5) b |= B.swap; }
    L = 0; this.last = { dir: Math.round((a / TAU) * 64) & 63, mag, b, aim: 0, dist: 0, pick: 0 }; if (to) throwAt(s, this.last, to);
    return this.last;
  }
}
function open(s: Sim, x: number, y: number): [number, number] { const cx = Math.floor(x), cy = Math.floor(y); for (let r = 0; r < 4; r++) for (let oy = -r; oy <= r; oy++) for (let ox = -r; ox <= r; ox++) if (!s.sol(cx + ox, cy + oy)) return [cx + ox, cy + oy]; return [cx, cy]; }

// ------------------------------------------------------------------ stand-ins for real people
/** How a person plays. Every number is a human limit, not a cheat: they see one phone screen, late, and not all of it. */
export interface HumanStyle {
  name: "novice" | "average" | "good" | "ace";
  /** seconds between something happening and acting on it */
  react: [number, number];
  /** ticks between changes of course */
  think: [number, number];
  /** share of the dead on screen that go unnoticed for a moment */
  miss: number;
  /** aim of the thumb, in radians either way */
  wobble: number;
  /** seconds of movement planned ahead */
  look: number;
  /** chance to dodge a wind-up at all, and chance the dodge comes late */
  dodge: number; late: number;
  /** chance a bell lands somewhere useless; crowd that makes them reach for it */
  badBell: number; bellAt: number;
  /** chance to use a tool on the moment it would help */
  tools: number;
  /** how far they stray for caches and scrap, 0 to 1 */
  greed: number;
  /** how early they back off, 0 to 1 */
  care: number;
  /** how often they set off the wrong way before finding their bearings */
  lost: number;
}
export const HUMANS: Record<HumanStyle["name"], HumanStyle> = {
  novice: { name: "novice", react: [0.32, 0.42], think: [9, 14], miss: 0.3, wobble: 0.42, look: 0.45, dodge: 0.3, late: 0.45, badBell: 0.4, bellAt: 8, tools: 0.25, greed: 0.75, care: 0.5, lost: 0.4 },
  average: { name: "average", react: [0.27, 0.35], think: [6, 10], miss: 0.16, wobble: 0.24, look: 0.7, dodge: 0.55, late: 0.3, badBell: 0.22, bellAt: 6, tools: 0.55, greed: 0.6, care: 0.7, lost: 0.35 },
  good: { name: "good", react: [0.2, 0.26], think: [4, 7], miss: 0.05, wobble: 0.08, look: 1, dodge: 0.95, late: 0.08, badBell: 0.05, bellAt: 5, tools: 0.95, greed: 0.6, care: 0.8, lost: 0.15 },
  /** someone who has finished a dozen lines in an evening and knows every trick */
  ace: { name: "ace", react: [0.17, 0.22], think: [3, 5], miss: 0.02, wobble: 0.05, look: 1, dodge: 1, late: 0.04, badBell: 0.02, bellAt: 4, tools: 1, greed: 0.65, care: 0.85, lost: 0.05 },
};
/** can a body walk straight there? */
function roomy(s: Sim, x: number, y: number): boolean { const dx = x - s.x, dy = y - s.y, L = Math.sqrt(dx * dx + dy * dy) || 1, nx = (-dy / L) * 0.3, ny = (dx / L) * 0.3; for (let t = 0.4; t < L; t += 0.4) { const X = s.x + (dx / L) * t, Y = s.y + (dy / L) * t; if (s.sol(Math.floor(X + nx), Math.floor(Y + ny)) || s.sol(Math.floor(X - nx), Math.floor(Y - ny))) return false; } return true; }
const gdExit = (s: Sim) => Math.sqrt((s.zone.exit.x - s.x) ** 2 + (s.zone.exit.y - s.y) ** 2);
/** Half the ground a phone shows, in meters. */
export const VIEW = { x: 5.6, y: 8.6 };
interface Seen { id: number; x: number; y: number; vx: number; vy: number; sp: number; reach: number; r: number; st: St; big: boolean; ranged: boolean; foe: boolean; k: FoeE["k"]; /** what its body shows: heat, or a trick under way */ heat: number; act: number; left: number; hp: number }
const WANTED = new Set(["bigbore", "overclock", "thickcoat", "secondwind", "scartissue", "oiled", "spare", "fortissimo", "sharptongue", "copper", "whitehot", "quickhands", "applause", "longnote", "firewatch"]);

/** Plays like a person: reacts late, overlooks things, wobbles, and wanders off for loot. The same seed always plays the same way. */
export class HumanBot {
  private r: number; private snaps: { tick: number; seen: Seen[] }[] = []; private warned = new Map<string, number>();
  private field: Uint16Array = new Uint16Array(0); private key = ""; private fieldAt = 0; private goalAt = 0; private g: Goal | null = null; private soft = false; private bellTo: { x: number; y: number } | null = null; private nextGoal = 0;
  private next = 0; /** a dash aimed on purpose, and fire held on purpose until then */ private through = -1; private quiet = 0; private out: Input = { dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 }; private a = 0; private dashAt = -1; private bellAt = -1; private toolAt = -1; private trigAt = -1; private dropAt = -1; private recall = 90; private lostTo = 0; private lostA = 0; private nearest = 1e9; private gainAt = 0; private woundSeen = new Map<number, number>();
  private skip = new Set<string>(); private stuckAt = 0; private sx = 0; private sy = 0; private wig = 0; private seed: number; private hp = 1;
  constructor(public st: HumanStyle, seed = 1) { this.seed = (seed * 7919 + 17) >>> 0; this.r = this.seed; }
  private f() { this.r = (Math.imul(this.r, 1664525) + 1013904223) >>> 0; return (this.r >>> 4) / 268435456; }
  private rng(a: number, b: number) { return a + (b - a) * this.f(); }

  /** have they a boss's trick in mind right now? Comes and goes every few seconds */
  private sharp(s: Sim): boolean { const h = (Math.imul(Math.floor(s.t / 5) * 613 + this.seed, 2654435761) >>> 8) / 16777216; return h < 0.1 + this.st.tools * 0.9; }
  private look(s: Sim) {
    const seen: Seen[] = [];
    for (const f of s.foes) {
      if (Math.abs(f.x - s.x) > VIEW.x || Math.abs(f.y - s.y) > VIEW.y || (f.b && hidden(f))) continue;
      // attention: some of a crowd slips by for a second or so. Bosses do not.
      const big = !!f.d.boss || f.k === "marked";
      if (!big) { const h = (Math.imul(f.id * 31 + Math.floor(s.t / 1.3) * 977 + this.seed, 2654435761) >>> 8) / 16777216; if (h < this.st.miss) continue; }
      seen.push({ id: f.id, x: f.x, y: f.y, vx: f.vx, vy: f.vy, sp: f.sp, reach: f.k === "tether" ? 1.2 : f.d.reach, r: f.d.r, st: f.st, big, ranged: f.k === "gob", foe: f.k !== "nest", k: f.k, heat: f.heat, act: f.act, left: f.t, hp: f.hp / f.max });
    }
    this.snaps.push({ tick: s.tick, seen }); if (this.snaps.length > 6) this.snaps.shift();
  }
  private goal(s: Sim, hunted: number): Goal {
    const e = s.zone.exit, d = (q: { x: number; y: number }) => (q.x - s.x) ** 2 + (q.y - s.y) ** 2, low = s.hp < s.maxHp * 0.5, greed = this.st.greed;
    const ok = (k: string) => !this.skip.has(k); const play = playGoal(s, hunted); if (play) return play;
    if (s.carry) return { ...e, k: "exit", stay: 1 };
    let cache: { x: number; y: number; k: string } | null = null, med: { x: number; y: number } | null = null, cd = 1e9, md = 1e9;
    for (const c of s.caches) { if (c.open || c.sealed || !ok("c" + c.x)) continue; const q = d(c); if (q < cd) { cd = q; cache = c; } if (c.k === "meds" && q < md) { md = q; med = c; } }
    if (low && med && md < 400) return { x: med.x, y: med.y, k: "c" + med.x, stay: 0.4 };
    if (s.last && s.tramAt < 0 && s.hp > s.maxHp * (0.75 - 0.3 * greed) && Math.sqrt(d(s.last)) * 1.5 < (s.last.until - s.t) * 4.2) return { x: s.last.x, y: s.last.y, k: "l" + s.last.x, stay: 0.4 };
    if (s.tramAt >= 0) return { ...e, k: "exit", stay: s.tramAt - s.t < 5 ? 1.2 : 2.6 };
    const later = laterGoal(s, hunted); if (later && (later.busy || s.t > 170)) return later;
    // scrap on the ground is hard to walk past
    if (hunted < 5) { let p: { x: number; y: number; id: number } | null = null, pd = (3 + 5 * greed) ** 2; for (const q of s.picks) { if ((q.k === "gun" && s.kit.guns.length > 1) || (q.k === "part" && (s.stuffed || (q.two && s.kit.parts.length > 5)))) continue; const v = d(q); if (v < pd && v > 1 && ok("p" + q.id)) { pd = v; p = q; } } if (p) return { x: p.x, y: p.y, k: "p" + p.id, stay: 0.4 }; }
    if (s.exitOpen) return cache && cd < 90 * greed ? { x: cache.x, y: cache.y, k: "c" + cache.x, stay: 0.4 } : { ...e, k: "exit", stay: 1.2 };
    if (cache && cd < 40 + 420 * greed) return { x: cache.x, y: cache.y, k: "c" + cache.x, stay: 0.4 };
    let side: { x: number; y: number } | null = null, sd = 520 * greed; for (const q of s.sites) if (q.side && !q.done && ok("s" + q.x)) { const v = d(q); if (v < sd) { sd = v; side = q; } }
    if (side) return { x: side.x, y: side.y, k: "s" + side.x, stay: 1.2 };
    if (later) return later;
    if (s.job === "escort") {
      const a = s.allies.filter((q) => q.k.startsWith("survivor") && !q.mate && !q.dead && !q.safe), lost = a.find((q) => !q.found) ?? a.find((q) => d(q) > 60);
      return lost ? { x: lost.x, y: lost.y, k: "a" + lost.id, stay: 1 } : { ...e, k: "exit", stay: 1.5 };
    }
    let js: (typeof s.sites)[number] | null = null, jd = 1e9; for (const q of s.sites) if (!q.side && !q.done) { const v = d(q); if (v < jd) { jd = v; js = q; } }
    const reach = Math.min(8, s.weapon.range * 0.72); if (js && js.k === "cell" && hunted > 2) return { x: js.x, y: js.y, k: "jcell", stay: 4 };
    if (js) return { x: js.x, y: js.y, k: "j" + js.k + js.foe + Math.round(js.x / 3) + "," + Math.round(js.y / 3), stay: js.k === "marked" || js.k === "boss" ? reach : js.k === "nest" ? Math.min(6, reach) : js.k === "vault" && js.on ? 4 : js.k === "cell" ? 0.6 : 1.2 };
    if (s.job === "gather" || s.job === "endless") {
      let h: (typeof s.haz)[number] | null = null, hd = 1e9; for (const q of s.haz) if (q.k !== "wall" && q.k !== "hydrant" && ((q.k === "car" ? q.st < 3 : q.k === "cable" ? q.charge > 12 : !q.st)) && ok("h" + q.i)) { const v = d(q); if (v < hd) { hd = v; h = q; } }
      if (h && (s.job === "gather" ? s.quietT < 25 : s.t % 40 < 24)) return { x: h.x, y: h.y, k: "h" + h.i, stay: h.k === "car" ? 8.5 : 7 }; // nobody comes to a quiet street: go and find them
    }
    if (cache) return { x: cache.x, y: cache.y, k: "c" + cache.x, stay: 0.4 };
    const gs = s.zone.gathers, q = gs[Math.floor(s.t / 16) % Math.max(1, gs.length)] ?? e; return { x: q.x, y: q.y, k: "g" + q.x, stay: 2.5 };
  }
  input(s: Sim): Input {
    const st = this.st, o = this.out;
    const q = benchwork(s, st.tools, () => this.f()) ?? (s.held ? null : buildAt(s, () => this.f())); if (q) return q;
    if (s.draft) {
      let pick = 1 + Math.floor(this.f() * s.draft.length); const good = s.draft.findIndex((q) => WANTED.has(q.id)); if (good >= 0 && this.f() < st.care) pick = good + 1;
      return { dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick };
    }
    if (s.tick % 3 === 0) this.look(s);
    o.b = this.soft || s.tick < this.quiet ? B.hold : 0; o.aim = 0; o.dist = 0;
    if (s.tick >= this.next) this.plan(s);
    // fingers: things decided a moment ago
    if (this.dashAt >= 0 && s.tick >= this.dashAt) { this.dashAt = -1; if (s.dashCd <= 0 && !s.carry) { o.b |= B.dash; if (this.through >= 0) { o.dir = Math.round((this.through / TAU) * 64) & 63; o.mag = 2; } } this.through = -1; }
    if (this.bellAt >= 0 && s.tick >= this.bellAt) {
      this.bellAt = -1; if (s.canShatter) o.b |= B.bell; else if (s.bellCharges > 0) { o.b |= B.bell; if (this.f() < st.badBell) { o.aim = Math.floor(this.f() * 64) * 4; o.dist = Math.round((3 + Math.floor(this.f() * 6)) * 4.2); } else if (this.bellTo) throwAt(s, o, this.bellTo); } this.bellTo = null;
    }
    if (this.dropAt >= 0 && s.tick >= this.dropAt) { this.dropAt = -1; if (s.carry) { o.b |= B.dash; this.nextGoal = 0; } }
    if (this.toolAt >= 0 && s.tick >= this.toolAt) { this.toolAt = -1; o.b |= B.gadget; }
    if (this.trigAt >= 0 && s.tick >= this.trigAt) { this.trigAt = -1; if (s.hint) o.b |= B.trigger; }
    return o;
  }
  private plan(s: Sim) {
    const st = this.st, lag = this.rng(st.react[0], st.react[1]);
    this.next = s.tick + Math.floor(this.rng(st.think[0], st.think[1] + 1));
    let snap = this.snaps[0]; for (const q of this.snaps) if (q.tick <= s.tick - lag * 30) snap = q; if (!snap) return;
    const age = (s.tick - snap.tick) / 30, seen = snap.seen;
    // what the player believes is around, moved on by how long ago they saw it
    let hunted = 0, close = 0, calm = 0, nd = 99, deaf = 0, moths = 0, hot = false, dim = false; const knows = this.f() < st.tools, P: { x: number; y: number; e: number; sp: number; w: number }[] = [];
    for (const f of seen) {
      if (!f.foe) continue;
      const guess = 0.35 + 0.6 * st.care, x = f.x + f.vx * age * guess, y = f.y + f.vy * age * guess, d = Math.sqrt((x - s.x) ** 2 + (y - s.y) ** 2) - f.r, on = f.st === St.hunt || f.st === St.wind;
      if (on) { hunted++; if (d < 2.2) close++; if (d < nd) nd = d; if (f.k === "waxer") deaf++; else if (f.k === "moth") moths++; else if (f.k === "snuffer") dim = true; else if (f.k === "kettle" && f.heat > 0.45 && f.hp > 0.3) hot = true; } else if (f.st !== St.lure) calm++;
      P.push({ x, y, e: f.reach + f.r * 0.5 + (f.big ? 1.1 : 0.35), sp: on ? f.sp : f.st === St.lure ? f.sp * 0.4 : 0.2, w: (f.ranged ? 0.25 : 1) * (on ? 1 : 0.45) * (f.big ? 2.2 : 1) });
      // a wind-up they noticed
      if (f.k === "tether" && f.act === 1) { if (f.st === St.wind && !this.woundSeen.has(f.id)) { this.woundSeen.set(f.id, s.tick); if (this.f() < st.dodge * (0.4 + 0.6 * st.tools) && s.dashCd <= 0.4 && this.dashAt < 0) this.dashAt = s.tick + Math.max(0, Math.round((f.left - age) * 30) + (this.f() < st.late ? 6 : 2)); } continue; }
      if (f.k === "stilt" && f.st === St.wind && d < 2.6 && knows && s.dashCd <= 0 && this.dashAt < 0 && !this.woundSeen.has(f.id)) { this.woundSeen.set(f.id, s.tick); this.dashAt = s.tick; this.through = (datan2(y - s.y, x - s.x) + TAU) % TAU; continue; } // between its legs
      if (f.st === St.wind && !f.ranged && d < f.reach + 0.9 + 0.7 * st.tools && !this.woundSeen.has(f.id)) { this.woundSeen.set(f.id, s.tick); if (this.f() < st.dodge && s.dashCd <= 0 && this.dashAt < 0) this.dashAt = s.tick + (this.f() < st.late ? 5 + Math.floor(this.f() * 8) : 0); }
    }
    for (const [k, v] of this.woundSeen) if (s.tick - v > 40) this.woundSeen.delete(k);
    const hurt = s.hp < this.hp - s.maxHp * 0.04; this.hp = s.hp; const low = s.hp < s.maxHp * 0.4;
    if (s.late.hooked && s.late.hookT > lag && s.dashCd <= 0 && this.dashAt < 0 && this.f() < 0.2 + 0.7 * st.tools) this.dashAt = s.tick + 1; // cut the line
    if (knows && ((hot && hunted < 6) || (moths >= 4 && moths > hunted * 0.6)) && close < 2) this.quiet = s.tick + 14; // let it cool, or let the lamps have them
    if (close >= 4 && hurt && s.dashCd <= 0 && this.dashAt < 0 && this.f() < st.dodge) this.dashAt = s.tick + 2;

    // put the cell down to fight; most people hang on too long
    if (s.carry && this.dropAt < 0 && (gdExit(s) > 5 || close >= 4) && (close >= 2 || (hurt && hunted > 1)) && this.f() < 0.25 + st.care * 0.5) this.dropAt = s.tick + Math.floor(this.rng(3, 12));
    if (!this.g || s.tick >= this.nextGoal || (this.g.k[0] === "c" && s.caches.some((c) => c.open && "c" + c.x === this.g!.k))) { this.g = this.goal(s, hunted); this.nextGoal = s.tick + 14 + Math.floor(this.f() * 14); }
    // a boss they have met before: what works on it, when they think of it
    const boss = s.foes.find((f) => f.b && f.st !== St.sleep && Math.abs(f.x - s.x) < VIEW.x * 2 && Math.abs(f.y - s.y) < VIEW.y * 1.6), tip = boss ? bossTip(s, boss, this.sharp(s)) : null; let g = this.g; if (tip?.go) g = { ...tip.go, k: `ptip${Math.round(tip.go.x)},${Math.round(tip.go.y)}` }; else if (tip?.lost && g.k.startsWith("jboss")) g = { ...g, stay: 5 };
    if (g.k !== this.key || s.tick - this.fieldAt > 300) { if (g.k !== this.key) { this.goalAt = this.gainAt = s.t; this.nearest = 1e9; if (g.k[0] !== "p" && !s.md && this.f() < st.lost) { this.lostTo = s.t + this.rng(1, 3.5); this.lostA = this.f() * TAU; } } this.key = g.k; this.fieldAt = s.tick; const [cx, cy] = open(s, g.x, g.y); this.field = walk(s.solid, s.w, s.h, cx, cy, this.field.length ? this.field : undefined);
      if ("cps".includes(g.k[0]) && this.field[Math.floor(s.y) * s.w + Math.floor(s.x)] > 150 + 22 * Math.sqrt((g.x - s.x) ** 2 + (g.y - s.y) ** 2)) { this.skip.add(g.k); this.nextGoal = 0; } } // the long way round: leave it
    if (s.t > this.recall) { this.recall = s.t + 90; this.skip.clear(); }
    if (s.t - this.goalAt > 28 && !"ja".includes(g.k[0]) && g.k !== "exit") this.skip.add(g.k);
    const gd = Math.sqrt((g.x - s.x) ** 2 + (g.y - s.y) ** 2), fire = g.k.startsWith("jboss") || g.k.startsWith("jmarked");

    // the way to the goal, three steps down the field
    let gx = 0, gy = 0; const cx = Math.floor(s.x), cy = Math.floor(s.y), away = fire && gd < g.stay * 0.6;
    if (gd > g.stay) {
      let ix = cx, iy = cy, bv = this.field[cy * s.w + cx];
      for (let k = 0; k < 3; k++) { let ox = 0, oy = 0; for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) { if ((!x && !y) || s.sol(ix + x, iy + y) || (x && y && (s.sol(ix + x, iy) || s.sol(ix, iy + y)))) continue; const v = this.field[(iy + y) * s.w + ix + x]; if (v < bv) { bv = v; ox = x; oy = y; } } if ((!ox && !oy) || (k && !roomy(s, ix + ox + 0.5, iy + oy + 0.5))) break; ix += ox; iy += oy; }
      gx = ix + 0.5 - s.x; gy = iy + 0.5 - s.y; if (gd < 2 && s.los(s.x, s.y, g.x, g.y)) { gx = g.x - s.x; gy = g.y - s.y; } const L = Math.sqrt(gx * gx + gy * gy) || 1; gx /= L; gy /= L;
    } else if (away) { gx = (s.x - g.x) / (gd || 1); gy = (s.y - g.y) / (gd || 1); }

    if (s.t < this.lostTo && gd > 9) { gx = dcos(this.lostA) * 0.8; gy = dsin(this.lostA) * 0.8; }
    // no closer for a while: grit your teeth and go through
    const left = this.field[cy * s.w + cx]; if (left < this.nearest - 5 || hunted > 2 || gd <= g.stay) { this.nearest = Math.min(left, this.nearest); this.gainAt = s.t; } const push = s.t - this.gainAt > 4; if (s.t - this.gainAt > 7) this.gainAt = s.t;

    // circles on the ground, fire, live cable, rails: seen, but not at once
    const bad: { x: number; y: number; r: number; w: number }[] = [];
    for (const q of s.danger) { const k = `${q.x.toFixed(1)},${q.at.toFixed(1)}`; if (!this.warned.has(k)) this.warned.set(k, s.t); if (s.t - this.warned.get(k)! < lag) continue; bad.push({ x: q.x, y: q.y, r: q.r + 0.5, w: 5 }); if ((q.x - s.x) ** 2 + (q.y - s.y) ** 2 < q.r * q.r && q.at - s.t < 0.35 && s.dashCd <= 0 && this.dashAt < 0 && this.f() < st.dodge) this.dashAt = s.tick; }
    if (this.warned.size > 60) this.warned.clear(); if (tip) bad.push(...tip.bad);
    for (const q of s.fires) if ((q.x - s.x) ** 2 + (q.y - s.y) ** 2 < 40) bad.push({ x: q.x, y: q.y, r: q.r + 0.3, w: push ? 0.2 : 2.5 * (0.4 + st.care) });
    for (const h of s.haz) if (h.k === "cable" && h.st === 0 && (h.x - s.x) ** 2 + (h.y - s.y) ** 2 < 40) bad.push({ x: h.x, y: h.y, r: s.on("downpour") ? 3.5 : 2.6, w: push ? 0.1 : 2 * (0.4 + st.care) });
    if (hunted > 1 && st.care > 0.6) for (const h of s.haz) if (((h.k === "drum" && h.st < 2) || (h.k === "car" && h.st < 4)) && (h.x - s.x) ** 2 + (h.y - s.y) ** 2 < 49) bad.push({ x: h.x, y: h.y, r: h.k === "car" ? 5.7 : 4.7, w: 0.55 * st.care * st.care });
    for (const h of s.haz) if (h.k === "gas" && h.st === 1 && (h.x - s.x) ** 2 + (h.y - s.y) ** 2 < 150) for (let q = 1; q < 8; q += 1.6) bad.push({ x: h.x + dcos(h.r) * q, y: h.y + dsin(h.r) * q, r: 1.5, w: 2 * (0.4 + st.care) });
    for (const c of s.spores) if ((c.x - s.x) ** 2 + (c.y - s.y) ** 2 < 64) bad.push({ x: c.x, y: c.y, r: 4.1, w: 1.2 * st.care });
    if (knows && (dim || moths > 3)) s.zone.lamps.forEach((l, i) => { if (s.lampsOn[i] && (l.x - s.x) ** 2 + (l.y - s.y) ** 2 < 64) bad.push({ x: l.x, y: l.y, r: 5, w: dim ? -0.9 : 0.6 }); }); // light is good against one, and bad against the other

    // weigh sixteen ways to go, and standing still
    const run = 4.8 * s.mods.run * s.cfg.stats.run * (s.carry ? 0.75 : 1), T = [0.22, st.look * 0.55, st.look], fear = (0.55 + st.care * 0.6) * (low ? 1.5 : 1), works = gd <= g.stay && !fire, haste = s.md?.cave && !s.md.cave.rest ? 1.9 : 1; // no time to be careful
    let best = -1e9, ba = -1;
    const straight = gd > g.stay && (gx || gy) ? datan2(gy, gx) : 0, n = gd > g.stay ? 17 : 16; // the seventeenth way is the path itself, which is known to be open
    for (let k = -1; k < n; k++) {
      const q = k === 16 ? straight : (k / 16) * TAU, ux = k < 0 ? 0 : dcos(q), uy = k < 0 ? 0 : dsin(q); let v = k < 0 ? (works ? 1.5 : gx || gy ? -0.5 : 0.15) : (ux * gx + uy * gy) * 1.25 * haste - (works ? 0.7 : 0) + (this.a >= 0 ? 0.22 * (1 - Math.abs(angDiff(this.a, q)) / 1.6) : 0);
      if (works && k >= 0) { const X = s.x + ux * 1.2, Y = s.y + uy * 1.2; const R = g.roam ? g.roam * g.roam : 3.2; if ((X - g.x) ** 2 + (Y - g.y) ** 2 < R) v += g.roam && g.roam > 3 ? 0.65 : 0.5; }
      let stop = 0;
      for (const t of T) {
        const X = s.x + ux * run * t, Y = s.y + uy * run * t;
        if (k === 16 && !stop && t !== T[0] && s.sol(Math.floor(X), Math.floor(Y))) stop = 1;
        if (k >= 0 && k < 16 && !stop && (s.sol(Math.floor(X), Math.floor(Y)) || (t === T[2] && s.sol(Math.floor(s.x + ux * run * t * 0.78), Math.floor(s.y + uy * run * t * 0.78))))) { stop = 1; v -= t === T[0] ? 2.6 : t === T[1] ? 1.3 : 0.45; }
        if (stop) continue; let c = 0;
        for (const p of P) { const D = Math.sqrt((p.x - X) ** 2 + (p.y - Y) ** 2) - p.sp * t * 0.75; if (D < p.e + 0.9) c += p.w * Math.min(1.6, (p.e + 0.9 - D) * 0.8); }
        v -= (c < 4 ? c : 4 + (c - 4) * 0.3) * fear * (t === T[0] ? 0.9 : 0.6);
        for (const p of bad) { const D = (p.x - X) ** 2 + (p.y - Y) ** 2; if (D < p.r * p.r) v -= p.w * (1 - 0.6 * Math.sqrt(D) / p.r); }
        s.zone.rails.forEach((r, i) => { if (Math.abs(r.y - Y) < 2 && (s.nextTram[i] - s.t < 2.6 - lag || s.trams.some((m) => m.rail === i))) v -= 3 * (0.35 + st.care * 0.65); });
      }
      if (v > best) { best = v; ba = k; }
    }
    let mag: 0 | 1 | 2 = ba < 0 ? 0 : 2; if (ba >= 0) this.a = (ba === 16 ? straight : (ba / 16) * TAU) + this.rng(-st.wobble, st.wobble);
    if (mag && !hunted && calm && st.care > 0.6 && s.stir < 2 && this.f() < 0.3 * st.care) mag = 1; this.soft = (!!g.soft && !hunted) || (!!s.jb.pit && !!g.busy && nd > 4 && st.care > 0.6); if (g.soft && !hunted && mag) mag = 1; if (s.md?.quiet && mag && !hunted) mag = 1;
    if (s.tick - this.stuckAt > 45) { if (mag && (s.x - this.sx) ** 2 + (s.y - this.sy) ** 2 < 0.3) this.wig = 2; this.stuckAt = s.tick; this.sx = s.x; this.sy = s.y; }
    if (this.wig > 0) { this.wig--; this.a = this.f() * TAU; mag = 2; }

    // tools
    const lure = (s.job === "gather" || s.job === "endless") && g.k[0] === "h" && gd < 10 && gd > 5 && calm + hunted >= 5;
    if (s.bellCharges > 0 && this.bellAt < 0 && (hunted - (knows ? deaf : 0) >= (s.md?.quiet ? 1 : st.bellAt) || (hunted >= 3 && low) || (hurt && close >= 3) || lure || (fire && hunted >= 1 && gd < 9) || (s.job === "vault" && s.sites.some((q) => q.k === "vault" && q.foe === 1))) && this.f() < 0.25 + st.tools * 0.5) this.bellAt = s.tick + Math.floor(this.rng(2, 9));
    if (s.canShatter && this.bellAt < 0) { let n = 0; for (const q of s.bells) if (!q.small) for (const f of seen) if ((f.x - q.x) ** 2 + (f.y - q.y) ** 2 < 11) n++; if (n >= 5 && this.f() < st.tools * 0.25) this.bellAt = s.tick + Math.floor(this.rng(2, 9)); } // a full bell is worth breaking
    const jam = (s.jb.hold?.begun && s.jb.hold.crowd >= 4) || (s.jb.cart && s.jb.cart.crowd >= 3); if (s.bellCharges > 0 && this.bellAt < 0 && (g.bell || jam) && this.f() < 0.2 + st.tools * 0.5) { this.bellAt = s.tick + Math.floor(this.rng(2, 9)); this.bellTo = g.bell ?? null; }
    if (s.gadget && s.gadgets > 0 && this.toolAt < 0 && (s.gadget === "medkit" ? s.hp < s.maxHp * 0.5 : hunted >= 5 && nd > 1.2) && this.f() < st.tools * 0.5) this.toolAt = s.tick + Math.floor(this.rng(2, 9));
    if (s.hint && this.trigAt < 0 && s.hint.n >= (st.care > 0.8 ? 4 : 3)) { const h = s.haz[s.hint.i], hd = Math.sqrt((h.x - s.x) ** 2 + (h.y - s.y) ** 2), safe = (h.k === "car" ? 6.1 : h.k === "gas" || h.k === "hydrant" ? 1.2 : h.k === "fall" ? 2.4 : 5.6) - (this.f() < st.badBell * 0.5 ? 1.5 : 0); if ((hd > safe || s.hint.label === "alarm") && this.f() < st.tools * 0.6) this.trigAt = s.tick + Math.floor(this.rng(2, 8)); }
    if (s.weapons.length > 1 && s.ammo[s.wi] <= 0 && hunted > 1 && s.ammo[s.wi ^ 1] > 0 && this.f() < st.tools * 0.4) this.out.b |= B.swap;
    { const q = handy(s, hunted, nd); if (q.stand && this.f() < 0.35 + st.care * 0.6) mag = 0; if (q.swap && this.f() < 0.2 + st.tools * 0.5) this.out.b |= B.swap; }
    if (tip) { if (tip.swap && this.f() < 0.35) this.out.b |= B.swap; if (tip.bell && s.bellCharges > 0 && this.bellAt < 0 && this.f() < 0.15 + st.tools * 0.4) { this.bellAt = s.tick + Math.floor(this.rng(2, 9)); this.bellTo = tip.bell; } if (tip.dash !== undefined && this.dashAt < 0 && s.dashCd <= 0 && (!tip.out || this.f() < st.dodge * 0.6)) { this.a = tip.dash + this.rng(-st.wobble, st.wobble); mag = 2; this.dashAt = s.tick; } if (tip.still && this.f() < 0.4 + st.care * 0.6) { mag = 0; this.dashAt = -1; } }
    this.out.dir = Math.round((this.a / TAU) * 64) & 63; this.out.mag = mag; this.out.pick = 0;
  }
}
