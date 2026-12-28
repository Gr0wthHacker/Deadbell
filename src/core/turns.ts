/** Where a boss fight turns, and the one new thing each boss does after it. bosses.ts calls in: turned() when a share of its health is gone, newHalf() when it thinks, stepBlows() once a tick, clearBoss() when it falls or turns.
 *  A turn: it stops for TURN.secs, everything it had under way is gone, the crowd is thrown back and stands. Then the new attack comes first, and after that beside the old ones.
 *  s.blows are the new attacks on the ground: each has its exact shape and `left`, the seconds until it lands, never less than WARN. s.pits are open graves. A blow reads the same for the player, the drawing and the stand-in players, through inBlow().
 *  Events, with x, y: blow {k, id: of the blow, n: seconds, r, a}, blowland {k, id, r, a, n: 1 if the player was in it}, blowhit {k}, blowend {k, id}. Boss answers: snag {k: wall, drum, car} the hook is stuck, hush4 {id} a bell broke the song, pit {r, id}, pitend {id}, pitfall {id} it went into its own grave, bagged {id} its own light fell on it, heard, unheard {id}. */
import { PARCEL, WARN, clear, free, leave, mark, open, puddle, slack, type BossState } from "./bosses";
import { DT, PLAYER, type FoeId } from "./data";
import { angDiff, datan2, dcos, dsin, TAU } from "./dmath";
import { St, type FoeE, type Sim } from "./sim";

interface P { x: number; y: number }
export type BlowK = "hook" | "note" | "gas" | "dig" | "gallop" | "quarter" | "gush" | "tide" | "bag" | "sweep" | "listen" | "dark";
/** An attack on its way. disc: r. band: from (x, y) along a for r, r0 to each side. ring: between r0 and r. slice: r, wide to each side of a. flood: all of r but the holes */
export interface Blow { id: number; k: BlowK; shape: "disc" | "band" | "ring" | "slice" | "flood"; x: number; y: number; a: number; r: number; r0: number; wide: number; /** seconds until it lands, and what that began at */ left: number; n: number; dmg: number; by: number; /** where a flood does not reach */ holes: { x: number; y: number; r: number }[]; /** seconds it stays once it has landed, how fast it turns then, and how far something on it has run */ live: number; spin: number; at: number; /** seconds until it may hurt again, and whether it has */ cd: number; hit: boolean; /** the horse on it */ who: number }
/** An open grave. until: when it falls shut, from: when it opened */
export interface Pit { id: number; x: number; y: number; r: number; from: number; until: number; by: number }

/** secs: how long it stands there. push: how far the crowd gives way */
export const TURN = { secs: 1.6, push: 9 } as const;
/** the shares of its health where a fight turns: once for the first four, twice for the rest */
export const GATES: Partial<Record<FoeId, readonly number[]>> = { haulback: [0.5], choir: [0.5], lamplighter: [0.5], sexton: [0.5], postmaster: [0.68, 0.34], carousel: [0.64, 0.32], diver: [0.68, 0.34], understudy: [0.67, 0.34], signalman: [0.68, 0.34], hush: [0.66, 0.33] };
/** each new half: what it is called, and what to do about it */
export const HALF: Partial<Record<FoeId, readonly (readonly [string, string])[]>> = {
  haulback: [["It throws a hook", "Step aside, and the hook sticks fast"]],
  choir: [["The long note", "Stand close to it, or ring a bell"]],
  lamplighter: [["It lights the gas", "Step off the line. Its own fire shows it up"]],
  sexton: [["It opens graves", "Step back, and let it fall in"]],
  postmaster: [["The bag comes open", "It throws parcels now. Find the gap"], ["The big one", "Dash it back at him, or get far away"]],
  carousel: [["A horse breaks loose", "Step aside. Trip it and the ring opens"], ["The floor lights up", "Stand in a dark quarter, then cross over"]],
  diver: [["The puddles blow", "Keep off the water"], ["High tide", "Run to a dry spot"]],
  understudy: [["It knows your big move", "Watch the ground, then hit it as it bows"], ["The lights come down", "One follows you. Lead it onto them"]],
  signalman: [["The red lamp turns", "Run ahead of it, or get behind him"], ["The rails bend", "Two trams at once. Watch where they turn"]],
  hush: [["It listens", "Stand still until it gives up"], ["The dark comes in", "Get to a light, or ring a bell"]],
};
/** meters, seconds and harm of the new attacks. dmg is before the line and the boss count */
export const NEWT = {
  hook: { len: 9.5, half: 0.85, wait: 1.05, dmg: 11, stuck: 2.4, drum: 3.4 }, note: { near: 3.1, far: 8.5, wait: 1.45, dmg: 12, broken: 2.6 }, gas: { len: 9, half: 0.8, wait: 1.05, dmg: 13, burn: 4.6 }, dig: { r: 1.25, wait: 1.1, dmg: 13, stay: 9, fall: 3 },
  big: { r: 4.4, fuse: 4.6, dmg: 19 }, gallop: { len: 11, half: 0.95, wait: 1.15, v: 15, dmg: 17 }, quarter: { r: 8, wait: 1.2, next: 1, dmg: 15 }, gush: { more: 0.45, wait: 1.15, dmg: 7 }, tide: { r: 9.5, dry: 1.8, wait: 2.4, dmg: 11 },
  bag: { r: 1.9, wait: 3.1, lock: 0.85, v: 3.7, dmg: 15 }, sweep: { r: 9, wide: 0.4, wait: 1.05, secs: 2.8, turn: 1.45, dmg: 12 }, listen: { r: 3, wait: 1, secs: 1.5, dmg: 15 }, dark: { r: 10, lamp: 3, own: 2.6, spot: 1.9, wait: 2.3, dmg: 17 },
} as const;
const in2 = (a: P, b: P, r: number) => (a.x - b.x) ** 2 + (a.y - b.y) ** 2 < r * r, far = (a: P, b: P) => Math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2), way = (a: P, b: P) => datan2(b.y - a.y, b.x - a.x);

/** is a spot in it, with room to spare. ahead: seconds of turning to count as well */
export function inBlow(q: Blow, x: number, y: number, more = 0, ahead = 0): boolean {
  const dx = x - q.x, dy = y - q.y, d = Math.sqrt(dx * dx + dy * dy);
  switch (q.shape) {
    case "disc": return d < q.r + more;
    case "band": { const on = dx * dcos(q.a) + dy * dsin(q.a); return on > -more && on < q.r + more && Math.abs(dy * dcos(q.a) - dx * dsin(q.a)) < q.r0 + more; }
    case "ring": return d < q.r + more && d > q.r0 - more;
    case "slice": { const t = (q.spin * ahead) / 2, w = q.wide + Math.abs(t) + more / Math.max(0.6, d); return d < q.r + more && Math.abs(angDiff(q.a + t, datan2(dy, dx))) < w; }
    default: return d < q.r + more && !q.holes.some((h) => (h.x - x) ** 2 + (h.y - y) ** 2 < Math.max(0.1, h.r - more) ** 2);
  }
}
/** a mark the way the rest of the street has it: the crowd in it is hit too */
function blow(s: Sim, f: FoeE, k: BlowK, shape: Blow["shape"], o: Partial<Blow> & { left: number }): Blow {
  const q: Blow = { id: s.nid++, k, shape, x: f.x, y: f.y, a: 0, r: 1, r0: 0, wide: 0, n: 0, dmg: 0, by: f.id, holes: [], live: 0, spin: 0, at: 0, cd: 0, hit: false, who: 0, ...o }; q.left = q.n = Math.max(WARN, q.left * slack(s)); s.blows.push(q); s.emit({ t: "blow", x: q.x, y: q.y, a: q.a, r: q.r, k, id: q.id, n: q.n }); return q;
}
/** everything of its own that is still under way is gone */
export function clearBoss(s: Sim, f: FoeE) {
  const own = (q: { by: number }) => q.by === f.id; s.danger = s.danger.filter((q) => !own(q)); for (const q of s.blows) if (own(q)) s.emit({ t: "blowend", x: q.x, y: q.y, k: q.k, id: q.id }); s.blows = s.blows.filter((q) => !own(q)); for (const q of s.pits) if (own(q)) s.emit({ t: "pitend", x: q.x, y: q.y, id: q.id }); s.pits = s.pits.filter((q) => !own(q));
  for (const q of s.parcels) if (own(q)) s.emit({ t: "parcelend", x: q.x, y: q.y, id: q.id }); s.parcels = s.parcels.filter((q) => !own(q)); s.lanes = s.lanes.filter((l) => { if (l.own !== f.id || l.at >= 0) return true; s.emit({ t: "laneend", x: l.x, y: l.y, id: l.id }); return false; }); for (const h of s.horses) if (h.by === f.id) { h.out = 0; h.lean = 0; }
}
/** the turn itself: it stops where it stands, and the street with it */
export function turned(s: Sim, f: FoeE, b: BossState) {
  clearBoss(s, f); b.mode = "turn"; b.t = TURN.secs; b.nw = 0; b.nn = 0; if (f.k === "haulback") { f.ai = 0; f.plated = true; f.aiT = TURN.secs + 2; } if (f.k === "sexton") f.mark = 0; for (const h of s.horses) if (h.by === f.id && h.down) { h.down = false; h.hp = 0.8; } if (f.k === "carousel") s.emit({ t: "remount", x: f.x, y: f.y, id: f.id });
  s.near(f.x, f.y, TURN.push, (o) => { if (o.d.boss || o.k === "nest" || o.k === "marked") return; const a = way(f, o); o.kx += (dcos(a) * 9) / o.d.heavy; o.ky += (dsin(a) * 9) / o.d.heavy; o.stun = Math.max(o.stun, TURN.secs); });
}

/** Runs the turn and the new attack. Returns true while that is all it does. */
export function newHalf(s: Sim, f: FoeE, b: BossState, d: number): boolean {
  if (!b.phase) return false; if (b.mode === "turn" || b.mode === "new") {
    f.vx *= 0.7; f.vy *= 0.7; if (f.k === "choir" && b.mode === "new" && s.bells.some((q) => q.t < 0.4 && in2(q, f, 15)) && s.blows.some((q) => q.by === f.id)) { clearBoss(s, f); b.mode = "walk"; f.vuln = NEWT.note.broken; f.stun = b.hold = NEWT.note.broken; s.emit({ t: "hush4", x: f.x, y: f.y, id: f.id }); s.emit({ t: "stagger", x: f.x, y: f.y, id: f.id, n: f.stun, k: f.k }); return true; }
    if (b.t > 0) return true; if (b.mode === "turn") b.nw = 0.2; else if (f.cd < 0.7) f.cd = 0.7; b.mode = "walk"; if (f.k === "hush" && b.nw > 0 && b.nw < 0.3) b.seen = 0; return true;
  }
  // the first time it does nothing else until it has shown what is new, unless you keep out of its sight for long
  b.nw -= DT; const late = b.phase > 1, k = pickNew(f.k, late, b.nn), owed = !b.nn && k !== "" && b.nw > -7; if (!k) { if (f.k === "signalman") { b.nn = 1; b.nw = 11; } return false; }
  if (owed) { f.cd = Math.max(f.cd, 0.6); b.cd = Math.max(b.cd, 0.6); b.cd2 = Math.max(b.cd2, 0.6); b.cd4 = Math.max(b.cd4, 0.6); if (f.k === "haulback") f.aiT = Math.max(f.aiT, 0.6); }
  if (b.nw > 0 || f.st === St.sleep || f.ai === 3 || (b.mode !== "walk" && b.mode !== "stalk" && b.mode !== "down") || b.under || (!owed && f.k !== "lamplighter" && f.k !== "choir" && f.vuln > 0) || d > 11) return false;
  if (!begin(s, f, b, d, k)) { b.nw = Math.min(b.nw, 0); if (!owed) b.nw = 0.4; return false; } b.mode = "new"; b.nn++; b.nw = (f.k === "signalman" && late ? 15 : f.k === "carousel" || f.k === "hush" ? 9.5 : f.k === "haulback" ? 6 : 8.5) + b.t; f.vx *= 0.4; f.vy *= 0.4; return true;
}
/** the last half leads with its own, then deals both */
function pickNew(k: FoeId, late: boolean, n: number): BlowK | "big" | "" {
  const two = late && n % 2 === 0; switch (k) { case "haulback": return "hook"; case "choir": return "note"; case "lamplighter": return "gas"; case "sexton": return "dig"; case "postmaster": return late ? "big" : ""; case "carousel": return two ? "quarter" : "gallop"; case "diver": return two ? "tide" : "gush"; case "understudy": return late ? "bag" : ""; case "signalman": return late && !n ? "" : "sweep"; case "hush": return two ? "dark" : "listen"; default: return ""; }
}
/** spots within a few steps that can be walked to, none beside another */
function spots(s: Sim, n: number, lo: number, hi: number, gap: number): P[] {
  const o: P[] = [], w = s.rng.f() * TAU; for (let i = 0; i < 24 && o.length < n; i++) { const a = w + i * 2.4, d = lo + ((hi - lo) * (i % 4)) / 3, x = s.x + dcos(a) * d, y = s.y + dsin(a) * d; if (!free(s, x, y) || s.playerField[s.cell(x, y)] > d * 10 + 14 || o.some((q) => in2(q, { x, y }, gap))) continue; o.push({ x, y }); } if (!o.length) o.push({ x: s.x, y: s.y }); return o;
}
function begin(s: Sim, f: FoeE, b: BossState, d: number, k: BlowK | "big"): boolean {
  const a = way(f, s), sees = s.los(f.x, f.y, s.x, s.y); let q: Blow; if (f.k !== "hush") f.wa = f.face = a;
  switch (k) {
    case "hook": { const T = NEWT.hook; if (!sees || d < 2.4 || d > T.len) return false; q = blow(s, f, k, "band", { a, r: Math.max(2, clear(s, f.x, f.y, a, T.len)), r0: T.half, left: T.wait, dmg: T.dmg }); b.t = q.left; f.aiT = Math.max(f.aiT, q.left + 1.4); break; }
    case "note": { const T = NEWT.note; if (!sees || d > T.far) return false; q = blow(s, f, k, "ring", { r: T.far, r0: T.near, left: T.wait, dmg: T.dmg }); b.t = q.left + 0.1; break; }
    case "gas": { const T = NEWT.gas; if (!sees || d > T.len) return false; q = blow(s, f, k, "band", { a, r: Math.max(2, clear(s, f.x, f.y, a, T.len)), r0: T.half, left: T.wait, dmg: T.dmg }); b.t = q.left + 0.1; break; }
    case "dig": { const T = NEWT.dig; if (d > 9) return false; let n = 0; for (const i of [0, 1, -1]) { const x = s.x + dcos(a + TAU / 4) * i * 2.7, y = s.y + dsin(a + TAU / 4) * i * 2.7; if (!free(s, x, y)) continue; q = blow(s, f, k, "disc", { x, y, r: T.r, left: T.wait, dmg: T.dmg }); b.t = q.left; n++; } if (!n) return false; break; }
    case "big": { const T = NEWT.big; if (d < 2.4) return false; while (s.parcels.length >= PARCEL.most) s.emit({ t: "parcelend", ...pt(s.parcels[0]), id: s.parcels.shift()!.id }); const p = leave(s, f, s.x - dcos(a) * 1.2, s.y - dsin(a) * 1.2, T.fuse * slack(s), false, 1); if (!p) return false; p.big = true; p.r = T.r; p.dmg = T.dmg; s.emit({ t: "blow", x: p.x, y: p.y, r: p.r, k: "big", id: p.id, n: p.left }); b.t = 0.6; b.cd2 = Math.max(b.cd2, T.fuse + 1); b.cd = Math.max(b.cd, 3); break; }
    case "gallop": { const T = NEWT.gallop; if (!sees) return false; let h: Sim["horses"][number] | null = null, bv = 1e9; for (const o of s.horses) if (o.by === f.id && !o.down && far(o, s) < bv) { bv = far(o, s); h = o; } const r = clear(s, f.x, f.y, a, T.len); if (!h || r < 4.5) return false; q = blow(s, f, k, "band", { a, r, r0: T.half, left: T.wait, dmg: T.dmg, who: h.id, live: 9 }); h.out = q.id; h.lean = 0; b.t = q.left + (2 * r) / T.v; b.cd = Math.max(b.cd, b.t + 0.1); break; }
    case "quarter": { const T = NEWT.quarter; for (let i = 0; i < 4; i++) { q = blow(s, f, k, "slice", { a: a + (i * TAU) / 4, r: T.r, wide: TAU / 8, left: T.wait + (i % 2) * T.next, dmg: T.dmg }); b.t = Math.max(i ? b.t : 0, q.left); } b.cd = Math.max(b.cd, b.t + 0.2); b.cd2 = Math.max(b.cd2, b.t + 1.2); break; }
    case "gush": { const T = NEWT.gush; if (!s.pools.some((p) => p.ice <= 0 && in2(p, s, 5))) puddle(s, f, s.x, s.y, 2.2); const wet = s.pools.filter((p) => p.ice <= 0); for (const p of wet) q = blow(s, f, k, "disc", { x: p.x, y: p.y, r: Math.min(3.2, Math.min(p.want, p.r + 0.4 * T.wait) + T.more), left: T.wait, dmg: T.dmg }); b.t = q!.left; b.cd = Math.max(b.cd, b.t + 1.5); break; }
    case "tide": { const T = NEWT.tide; q = blow(s, f, k, "flood", { x: s.x, y: s.y, r: T.r, left: T.wait, dmg: T.dmg, holes: spots(s, 3, 3, 4.6, 3.8).map((o) => ({ ...o, r: T.dry })) }); b.t = q.left + 0.1; b.cd2 = Math.max(b.cd2, 3.5); break; }
    case "bag": { const T = NEWT.bag; q = blow(s, f, k, "disc", { x: s.x + dcos(a) * 1.6, y: s.y + dsin(a) * 1.6, r: T.r, left: T.wait, dmg: T.dmg }); b.t = 0.7; b.cd = Math.max(b.cd, q.left * 0.35); b.cd2 = Math.max(b.cd2, q.left + 2); b.cd4 = Math.max(b.cd4, q.left + 2); break; }
    case "sweep": { const T = NEWT.sweep; if (!sees || d > T.r - 1) return false; const dir = s.rng.f() < 0.5 ? 1 : -1; q = blow(s, f, k, "slice", { a: a - dir * 1.35, r: T.r, wide: T.wide, left: T.wait, dmg: T.dmg, live: T.secs, spin: dir * T.turn }); b.t = q.left + T.secs; b.cd2 = Math.max(b.cd2, b.t + 1.2); break; }
    case "listen": { const T = NEWT.listen; q = blow(s, f, k, "disc", { x: s.x, y: s.y, r: T.r, left: T.wait, dmg: 0, live: T.secs }); b.t = q.left + T.secs + 0.2; s.near(s.x, s.y, 12, (o) => { if (!o.d.boss && o.k !== "nest") o.stun = Math.max(o.stun, b.t); }); break; }
    default: { const T = NEWT.dark; q = blow(s, f, "dark", "flood", { x: s.x, y: s.y, r: T.r, left: T.wait, dmg: T.dmg, holes: spots(s, 1, 3, 4.2, 3).map((o) => ({ ...o, r: T.spot })) }); b.t = q.left + 0.1; }
  }
  return true;
}
const pt = (q: P) => ({ x: q.x, y: q.y });

// ------------------------------------------------------------------ once a tick
export function stepBlows(s: Sim, owner: (id: number) => FoeE | null) {
  for (const q of [...s.blows]) {
    const f = owner(q.by); if (!s.blows.includes(q)) continue; if (!f) { drop(s, q, true); continue; }
    if (q.left > 0) {
      if (q.k === "bag" && q.left > NEWT.bag.lock) { const d = far(q, s), v = Math.min(d, NEWT.bag.v * DT); if (d > 0.05) { q.x += ((s.x - q.x) / d) * v; q.y += ((s.y - q.y) / d) * v; } }
      if (q.k === "dark") lights(s, q); q.left -= DT; if (q.k === "sweep") f.face = f.wa = q.a; if (q.left > 0) continue; q.left = 0; land(s, f, q); if (!q.live) drop(s, q); continue;
    }
    q.live -= DT; q.cd -= DT; switch (q.k) {
      case "hook": { const d = far(s, f); if (d > 2.2 && s.dashT <= 0) shove(s, ((f.x - s.x) / d) * 11 * DT, ((f.y - s.y) / d) * 11 * DT); break; }
      case "sweep": { q.a += q.spin * DT; f.face = f.wa = q.a; f.vuln = Math.max(f.vuln, 0.15); if (q.cd <= 0 && s.iT <= 0 && inBlow(q, s.x, s.y) && s.los(f.x, f.y, s.x, s.y)) { q.cd = 1; hit(s, f, q); } break; }
      case "gallop": { q.at += NEWT.gallop.v * DT; const h = s.horses.find((o) => o.id === q.who); if (!h || h.down || q.at >= q.r * 2 - 2.6) { if (h) h.out = 0; q.live = 0; break; } const o = outAt(q); if (q.cd <= 0 && in2(o, s, 1.25)) { q.cd = 0.6; if (s.iT > 0) s.emit({ t: "dodge", x: s.x, y: s.y }); else hit(s, f, q); } s.near(o.x, o.y, 0.8, (e) => { if (!e.d.boss && e.env <= 0) { e.env = 0.4; s.hurtFoe(e, 60 * s.cfg.foeHp, "hazard", q.a, true, 3); } }); break; }
      case "listen": { const v = s.vx * s.vx + s.vy * s.vy; if (NEWT.listen.secs - q.live > 0.2 && (v > 0.8 || s.dashT > 0)) { q.live = 0; const b = f.b!; s.emit({ t: "heard", x: s.x, y: s.y, id: f.id }); mark(s, f, s.x, s.y, 2, 0.8, NEWT.listen.dmg); mark(s, f, s.x + s.vx * 0.7, s.y + s.vy * 0.7, 1.7, 1.25, NEWT.listen.dmg); b.mode = "lunge"; b.t = 0.86 * slack(s); const a = way(f, s), w = Math.min(10, far(f, s) * 3); f.vx = dcos(a) * w; f.vy = dsin(a) * w; } else if (q.live <= 0) { s.emit({ t: "unheard", x: f.x, y: f.y, id: f.id }); bare(s, f, 2.8); } break; }
    }
    if (q.live <= 0) drop(s, q);
  }
  for (let i = s.pits.length - 1; i >= 0; i--) {
    const p = s.pits[i], f = owner(p.by); if (!f || s.t > p.until) { s.pits.splice(i, 1); s.emit({ t: "pitend", x: p.x, y: p.y, id: p.id }); continue; } if (s.t - p.from < 0.3) continue;
    if (s.iT <= 0 && in2(p, s, p.r - 0.2)) { s.damage(6, f, "slam", p); s.emit({ t: "blowhit", x: s.x, y: s.y, k: "pit" }); }
    if (f.k === "sexton" && f.stun <= 0 && f.b!.mode === "walk" && in2(p, f, p.r)) { s.pits.splice(i, 1); f.st = St.hunt; f.mark = 0; f.stun = f.b!.hold = NEWT.dig.fall * (f.b!.hard ? 0.65 : 1); f.vx = f.vy = 0; s.emit({ t: "pitfall", x: p.x, y: p.y, r: p.r, id: f.id }); s.emit({ t: "stagger", x: f.x, y: f.y, id: f.id, n: f.stun, k: f.k }); }
  }
}
function drop(s: Sim, q: Blow, cut = false) { const i = s.blows.indexOf(q); if (i >= 0) s.blows.splice(i, 1); if (q.who) for (const h of s.horses) if (h.out === q.id) h.out = 0; if (cut || q.k === "gallop" || q.k === "sweep") s.emit({ t: "blowend", x: q.x, y: q.y, k: q.k, id: q.id }); }
/** moves the player, and never into a wall */
function shove(s: Sim, dx: number, dy: number) { const o = { x: s.x + dx, y: s.y + dy }; s.collide(o, PLAYER.r); if (!s.sol(Math.floor(o.x), Math.floor(o.y))) { s.x = o.x; s.y = o.y; } }
function hit(s: Sim, f: FoeE, q: Blow) { q.hit = true; s.damage(q.dmg, f, "slam", q.shape === "flood" || q.shape === "disc" ? q : f); s.emit({ t: "blowhit", x: s.x, y: s.y, k: q.k }); }
/** where a horse that broke loose is: out along its line, and back */
export function outAt(q: Blow): { x: number; y: number; a: number } { const back = q.at > q.r, d = back ? 2 * q.r - q.at : Math.max(q.at, Math.min(2.8, q.r)); return { x: q.x + dcos(q.a) * d, y: q.y + dsin(q.a) * d, a: back ? q.a + TAU / 2 : q.a }; }
/** light the player makes or keeps lit counts as well as the spot it left */
function lights(s: Sim, q: Blow) { const T = NEWT.dark; q.holes.length = 1; s.zone.lamps.forEach((l, i) => { if (s.lampsOn[i] && in2(l, q, q.r + 2)) q.holes.push({ x: l.x, y: l.y, r: T.lamp }); }); for (const o of s.fires) if (in2(o, q, q.r)) q.holes.push({ x: o.x, y: o.y, r: o.r + 1.4 }); for (const o of s.bells) if (in2(o, q, q.r)) q.holes.push({ x: o.x, y: o.y, r: T.own }); }
/** the Hush with nothing around it */
function bare(s: Sim, f: FoeE, secs: number) { const b = f.b!; b.seen = Math.max(b.seen, secs); b.cd4 = Math.max(b.cd4, secs + 2); b.cd = Math.max(b.cd, 1.6); open(s, f, secs, false); }

function land(s: Sim, f: FoeE, q: Blow) {
  const b = f.b!, in_ = q.dmg > 0 && q.k !== "sweep" && q.k !== "gallop" && inBlow(q, s.x, s.y, q.shape === "flood" ? 0 : 0.1) && (q.k !== "note" || s.los(q.x, q.y, s.x, s.y)); if (in_) { if (s.iT > 0) s.emit({ t: "dodge", x: s.x, y: s.y }); else hit(s, f, q); }
  s.emit({ t: "blowland", x: q.x, y: q.y, r: q.r, a: q.a, k: q.k, id: q.id, n: q.hit ? 1 : 0 });
  if (q.shape !== "flood" && q.dmg > 0 && q.k !== "sweep" && q.k !== "gallop") s.near(q.x, q.y, q.r, (e) => { if (e.d.boss || e.k === "nest" || !inBlow(q, e.x, e.y)) return; if (q.k === "note") e.stun = Math.max(e.stun, 1); else s.hurtFoe(e, 40 * s.cfg.foeHp, "hazard", way(q, e), true, 2); }); else if (q.shape === "flood") s.near(q.x, q.y, q.r, (e) => { if (!e.d.boss && e.k !== "nest" && inBlow(q, e.x, e.y)) e.stun = Math.max(e.stun, 1.2); });
  switch (q.k) {
    case "hook": {
      // what stands on the line comes back with the hook; and one that found nobody is stuck in the wall
      const T = NEWT.hook, h = s.haz.find((o) => (o.k === "drum" ? o.st === 0 : o.k === "car" && o.st < 3) && inBlow(q, o.x, o.y, o.k === "car" ? 1.1 : 0.4)); if (h) { if (h.k === "drum") { h.x = f.x + dcos(q.a) * 0.8; h.y = f.y + dsin(q.a) * 0.8; } s.hurtHaz(h, 999, 0.35); } if (q.hit) { q.live = 0.45; break; }
      f.plated = false; f.stun = b.hold = h ? T.drum : T.stuck; f.aiT = f.stun; s.emit({ t: "snag", x: q.x + dcos(q.a) * q.r, y: q.y + dsin(q.a) * q.r, k: h ? h.k : "wall", id: f.id }); s.emit({ t: "stagger", x: f.x, y: f.y, id: f.id, n: f.stun, k: f.k }); break;
    }
    case "gas": for (let d = 2.3; d < q.r; d += 1.7) { const x = q.x + dcos(q.a) * d, y = q.y + dsin(q.a) * d; if (!s.sol(Math.floor(x), Math.floor(y))) s.fire(x, y, 1, NEWT.gas.burn * (b.hard ? 0.6 : 1), 2); } break;
    case "dig": { s.pits.push({ id: s.nid++, x: q.x, y: q.y, r: q.r, from: s.t, until: s.t + NEWT.dig.stay, by: f.id }); s.emit({ t: "pit", x: q.x, y: q.y, r: q.r, id: s.nid - 1, n: NEWT.dig.stay }); if (s.pits.length > 6) { const p = s.pits.shift()!; s.emit({ t: "pitend", x: p.x, y: p.y, id: p.id }); } break; }
    case "tide": f.vuln = Math.max(f.vuln, 2.6); s.emit({ t: "openup", x: f.x, y: f.y, id: f.id, n: 2.6, k: f.k }); break;
    case "bag": if (in2(q, f, q.r + 0.7)) { s.emit({ t: "bagged", x: f.x, y: f.y, id: f.id }); s.hurtFoe(f, f.max * 0.03, "hazard", null, false); if (!f.dead) open(s, f, 4.2); } break;
    case "dark": bare(s, f, 2.6); break;
  }
}
