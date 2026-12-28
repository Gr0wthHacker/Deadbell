/** The eight who come on later lines, and crowds that think. sim.ts calls in here from a few short hooks.
 *  To draw: a foe carries heat (kettle, 0 to 1), up (a stilt over a wall, 0 to 1), pulls (1 while a tether has you on its line, else 0), led (a wether leads it), half (one of two after a split: draw it at about 0.72 size),
 *  down (a stilt that has been tripped lies until s.t passes this), act and actT: kettle act 1 swelling for actT more seconds, moth act 1 circling a light at ox, oy, snuffer act 1 reaching for a lamp. lit: a snuffer in light. rung: a wether whose bell has been hit.
 *  s.late.lines are thrown lines in flight: from sx, sy to x, y. s.late.hooked is the tether that has you: its line runs from the foe to the player.
 *  Events: deaf {id} · led {id} · leadlost {x,y,n} the leader is down and n stand confused · line {x,y,a,r,id} · lineon {id} · lineoff {id} · boil {id,n} · scald {x,y,r,id} · over {id,x,y,a,r: where it comes down} · trip {id} · flutter {x,y,n} · split {x,y,id} · snuffed {x,y} · darkrun {id} ·
 *  siege {x,y,k,id} someone heavy comes for a held corner · twosides {x,y} a pack from the far side · rush {x,y,n} n that had gathered out of sight come at once */
import { DT, FOES, type Foe, type FoeId } from "./data";
import { angDiff, clamp, datan2, dcos, dsin, TAU } from "./dmath";
import { walk } from "./gen/build";
import { OPEN, WALL } from "./gen/zone";
import { St, type FoeE, type Sim } from "./sim";
import { isLit } from "./tolls";

/** what every foe carries for the later ones */
export interface LateBits { late: boolean; heat: number; up: number; pulls: number; led: boolean; ledT: number; ledBy: number; half: boolean; act: number; actT: number; ox: number; oy: number; down: number; lit: boolean; rung: boolean; /** seconds it still hurries */ brisk: number; /** when it may do its own thing again */ rest: number }
export const LATE = new Set<FoeId>(["waxer", "wether", "tether", "kettle", "stilt", "moth", "halves", "snuffer"]);
/** a line on its way. id: whose */
export interface Throw { id: number; x: number; y: number; sx: number; sy: number; vx: number; vy: number; life: number }
interface Light { x: number; y: number; /** how strongly it calls */ w: number; /** its number among the lamps, or -1 */ i: number; n: number }
export interface LateState {
  lines: Throw[]; hooked: number; hookT: number; cut: number; /** when the next line may be thrown */ next: number; had: boolean;
  /** how clever a crowd is here: 0 on the first lines, 1 from about line 20 */ wit: number;
  /** seconds on one spot, and seconds within one block or so */ camp: { x: number; y: number; t: number }; loop: { x: number; y: number; t: number };
  /** the way round to the player's other side, and whether it is worth taking */ side: Uint16Array; skip: Uint8Array; round: boolean; share: number; siegeAt: number; farAt: number; /** how often they have come for someone who stays */ calls: number; /** they gather out of sight and then come at once: how many wait, since when, and until when they run */ wait: number; since: number; rushTo: number; /** hunters in arm's reach of a fight, and when there last were enough of them */ close: number; closeAt: number; /** when a hunting party may next set out, and the dead counted then */ partyAt: number; /** when the heavy ones may next come for someone who is winning */ heavyAt: number; fell: number; hunted: number; /** how loudly the street is being won, 0 to 1: unhurt, and putting them down fast. pace: put down a minute, of late */ bold: number; pace: number; sum: number;
  n: Partial<Record<FoeId, number>>; lights: Light[]; leaders: { id: number; d: number }[];
}
/** numbers of the eight */
export const L8 = {
  led: 7, ledFast: 1.38, dazed: 2, bellR: 16, bellS: 3.4,
  throwV: 13, throwLife: 0.72, gap: 2.8, drag: 2.1, slow: 0.55, hold: 4.5, cuts: 4,
  heat: 0.34, perHit: 0.5, cool: 0.32, cold: 0.9, swell: 0.95, steam: 2.9, scald: 21,
  span: 3.4, lie: 1.7, up: 1.3, moths: 36, half: 0.36, dark: 1.6, shy: 0.55, snuff: 1.1,
  camp: 4.6, campFor: 12, loopR: 14, loopFor: 24,
} as const;
/** no more of these at once: past it, someone plain comes instead. More than six who spit is rain, and nobody steps out of rain */
export const MOST: Partial<Record<FoeId, number>> = { wether: 2, tether: 4, kettle: 6, stilt: 7, moth: L8.moths, snuffer: 5, waxer: 26, halves: 24, gob: 6 };
/** kills a minute from which the street takes notice, and where it has seen enough */
export const BOLD = { from: 60, full: 240, mid: 0.36 } as const;
/** More come for someone who is winning loudly, fewer for someone who is hurt or hard pressed: 1 in the middle of it. How much more is up to the line, see climb.ts */
export const answer = (s: Sim, k = 1): number => Math.max(0.35, 1 + s.cl.nerve * k * (s.late.bold - BOLD.mid));
/** half of a Halves */
const HALF: Foe = { ...FOES.halves, r: 0.32, dmg: 7, speed: 4.3, wind: 0.36, reach: 0.9, xp: 3, score: 8, cost: 1.4, heavy: 0.7 };
const near2 = (a: number, b: number, r: number) => a * a + b * b < r * r;
/** the same share of them always, by number */
const lot = (id: number) => ((Math.imul(id, 2654435761) >>> 8) & 0xffff) / 65536;

export function newLate(s: Sim): LateState {
  const line = s.cfg.spec.line; return { lines: [], hooked: 0, hookT: 0, cut: 0, next: 0, had: false, wit: s.cfg.spec.play ? 0 : clamp((line - 3) / 17, 0, 1), camp: { x: s.x, y: s.y, t: 0 }, loop: { x: s.x, y: s.y, t: 0 }, side: new Uint16Array(s.w * s.h), skip: new Uint8Array(s.w * s.h), round: false, share: 0, siegeAt: 0, farAt: 0, calls: 0, wait: 0, since: 0, rushTo: 0, close: 0, closeAt: 0, partyAt: 24, heavyAt: 30, fell: 0, hunted: 0, bold: BOLD.mid, pace: 0, sum: 0, n: {}, lights: [], leaders: [] };
}
/** how many come when this one is picked: a cloud of moths, one of most, none when there are enough */
export function comes(s: Sim, k: FoeId): number { const most = MOST[k]; if (!most) return 1; const n = s.late.n[k] ?? 0, want = k === "moth" ? 6 : 1; if (n + want > most) return 0; s.late.n[k] = n + want; return want; }

// ------------------------------------------------------------------ once a tick
export function stepLate(s: Sim) {
  const L = s.late; if (s.stopT > 0) return;
  if (s.tick % 6 === 0) scan(s);
  if (L.lines.length) fly(s); if (L.hooked) tow(s);
  if (L.wit > 0) crowds(s);
}
/** who is here, who leads whom, and what shines */
function scan(s: Sim) {
  const L = s.late, n: LateState["n"] = {}; let hunted = 0, wether = false, close = 0;
  for (const f of s.foes) { if (f.dead) continue; if (f.led && (f.ledT -= 0.2) <= 0) f.led = false; if (f.st === St.hunt || f.st === St.wind) { hunted++; if (near2(f.x - s.x, f.y - s.y, 8.5)) close++; } if (!f.late && f.k !== "gob") continue; n[f.k] = (n[f.k] ?? 0) + 1; if (f.k === "wether") wether = true; }
  L.n = n; L.close = close; if (close > 3) L.closeAt = s.t; L.hunted = hunted; L.leaders.length = 0;
  if (wether) for (const w of s.foes) if (w.k === "wether" && !w.dead && w.st !== St.sleep && w.st !== St.idle && w.stun <= 0) {
    let q = 0; s.near(w.x, w.y, L8.led, (f) => { if (f === w || f.d.boss || f.k === "nest" || f.k === "marked" || f.k === "wether" || f.st === St.sleep) return; q++; if (!f.led && s.due("led", 0.5)) s.emit({ t: "led", x: f.x, y: f.y, id: f.id }); f.led = true; f.ledT = 0.9; f.ledBy = w.id; if (f.st === St.idle && w.st === St.hunt) { f.st = St.hunt; f.lost = 0; } }); w.act = q; L.leaders.push({ id: w.id, d: Math.sqrt((w.x - s.x) ** 2 + (w.y - s.y) ** 2) });
  }
  if (!n.moth && !n.snuffer) { L.lights.length = 0; return; } if (s.tick % 12) return;
  L.lights.length = 0; const R = 26 * 26, job = s.jb.lamps?.i;
  s.zone.lamps.forEach((l, i) => { if (s.lampsOn[i] && (l.x - s.x) ** 2 + (l.y - s.y) ** 2 < R) L.lights.push({ x: l.x, y: l.y, w: l.c === 1 ? 0.7 : 1, i: l.c === 1 || job?.includes(i) ? -2 : i, n: 0 }); });
  for (const q of s.fires) L.lights.push({ x: q.x, y: q.y, w: 0.45, i: -1, n: 0 }); for (const b of s.bells) if (b.b === "flare" && !b.small) L.lights.push({ x: b.x, y: b.y, w: 0.35, i: -1, n: 0 });
  if (n.moth) { for (const f of s.foes) if (f.k === "moth" && f.act === 1) for (const l of L.lights) if (near2(l.x - f.ox, l.y - f.oy, 0.3) && near2(l.x - f.x, l.y - f.y, 3)) { l.n++; break; } for (const l of L.lights) if (l.n >= 4 && s.due(`flutter${Math.round(l.x)}`, 2.4)) s.emit({ t: "flutter", x: l.x, y: l.y, n: l.n }); }
}

// ------------------------------------------------------------------ the line
function fly(s: Sim) {
  const L = s.late;
  for (let i = L.lines.length - 1; i >= 0; i--) {
    const q = L.lines[i], f = s.foes.find((o) => o.id === q.id && !o.dead); let gone = !f || (q.life -= DT) <= 0;
    for (let k = 0; k < 2 && !gone; k++) { q.x += q.vx * DT * 0.5; q.y += q.vy * DT * 0.5; if (s.sol(Math.floor(q.x), Math.floor(q.y)) === WALL) gone = true; else if (!L.hooked && s.iT <= 0 && !s.over && near2(q.x - s.x, q.y - s.y, 0.58)) { L.hooked = q.id; L.hookT = 0; L.cut = 0; L.had = s.carry; f!.pulls = 1; f!.st = St.hunt; s.emit({ t: "lineon", x: s.x, y: s.y, id: q.id }); gone = true; } }
    if (gone) { L.lines.splice(i, 1); if (f && L.hooked !== q.id) s.emit({ t: "lineoff", x: q.x, y: q.y, id: q.id }); }
  }
}
/** it has you: slower, and dragged its way until something cuts it */
function tow(s: Sim) {
  const L = s.late, f = s.foes.find((o) => o.id === L.hooked && !o.dead); L.hookT += DT; const d = f ? Math.sqrt((f.x - s.x) ** 2 + (f.y - s.y) ** 2) : 0, dash = s.dashT > 0 || (L.had && !s.carry);
  if (f) for (const q of s.shots) if (!q.foe && q.k !== "lob") { const t = ((q.x - s.x) * (f.x - s.x) + (q.y - s.y) * (f.y - s.y)) / (d * d || 1); if (t > 0.12 && t < 0.95 && near2(q.x - s.x - (f.x - s.x) * t, q.y - s.y - (f.y - s.y) * t, 0.34)) { L.cut++; break; } }
  if (!f || dash || f.stun > 0 || f.frz > 0 || d > 11 || L.hookT > L8.hold || L.cut >= L8.cuts || !s.los(f.x, f.y, s.x, s.y)) { letGo(s, f, dash); return; }
  if (d < 1.7) return; const o = { x: s.x + ((f.x - s.x) / d) * L8.drag * DT, y: s.y + ((f.y - s.y) / d) * L8.drag * DT }; s.collide(o, 0.36); s.x = o.x; s.y = o.y;
}
function letGo(s: Sim, f: FoeE | undefined, dash: boolean) { const L = s.late; s.emit({ t: "lineoff", x: s.x, y: s.y, id: L.hooked }); L.hooked = 0; L.next = Math.max(L.next, s.t + L8.gap); if (f) { f.pulls = 0; f.cd = Math.max(f.cd, f.d.cd); if (dash) f.stun = Math.max(f.stun, 0.9); } }
/** how fast you walk with a line on you */
export const tugged = (s: Sim) => (s.late.hooked ? L8.slow : 1);

// ------------------------------------------------------------------ each of them, each tick
/** What its state makes of its speed. Called for everyone: it has to be cheap. */
export function pace(s: Sim, f: FoeE, d: number): number {
  let k = 1;
  if (f.led) { k = f.k === "drifter" ? L8.ledFast : 1.12; if (d > 4 && d < 14) for (const w of s.late.leaders) if (w.id === f.ledBy && w.d < 16 && d < w.d - 4.5) k *= 0.5; } // nobody gets far ahead of the one with the bell
  if (f.brisk > 0) { k *= 1.6; if (d < 5) f.brisk = 0; }
  if (!f.late) return k;
  if (f.k === "kettle") {
    if (f.act === 1) { f.actT -= DT; return 0; } const was = f.heat, cold = f.ice > 0.05 || f.soak > 0; if (s.tick % 9 === f.id % 9 && f.heat > 0 && s.wet(f.x, f.y)) f.heat -= 0.09;
    f.heat += (cold ? -L8.cold : f.hitT < 1.1 ? L8.heat : f.hitT > 2 ? -L8.cool : 0) * DT + (f.burn > 0 && !cold ? 0.12 * DT : 0); f.heat = clamp(f.heat, 0, 1);
    if (Math.floor(was * 4) !== Math.floor(f.heat * 4) && f.heat > was) s.emit({ t: "boil", x: f.x, y: f.y, id: f.id, n: f.heat });
    if (f.heat >= 1) { f.act = 1; f.actT = L8.swell; f.st = St.hunt; f.vx = f.vy = 0; s.danger.push({ x: f.x, y: f.y, r: L8.steam, at: s.t + L8.swell, dmg: L8.scald, by: f.id, k: "scald" }); s.emit({ t: "telegraph", x: f.x, y: f.y, r: L8.steam, n: L8.swell, id: f.id }); s.emit({ t: "boil", x: f.x, y: f.y, id: f.id, n: 1 }); return 0; }
    return k * (1 + 0.75 * f.heat);
  }
  if (f.k === "snuffer") { if (s.tick % 7 === f.id % 7) f.lit = isLit(s, f); if (f.actT > 0) { f.actT -= DT; return f.actT > 0 && f.act !== 1 ? 0.25 : k; } return k * (f.lit || (s.lastShot < 0.3 && d < 5) ? L8.shy : L8.dark); }
  if (f.k === "tether" && f.st === St.wind && f.act === 1 && f.t > 0.34) { const q = 0.26 + d / 20; f.wa = datan2(s.y + s.vy * q - f.y, s.x + s.vx * q - f.x); } // it aims where you are going, and then it stops aiming: turn, and it misses
  if (f.k === "stilt" && f.act !== 1 && f.up > 0) f.up = Math.max(0, f.up - DT * 4);
  return k;
}
/** the steam is out. Whoever stands in it is burned by the ring itself */
export function scalded(s: Sim, q: { x: number; y: number; r: number; by: number }) { s.emit({ t: "scald", x: q.x, y: q.y, r: q.r, id: q.by }); const f = s.foes.find((o) => o.id === q.by && !o.dead); if (f) { f.act = 0; f.heat = 0; f.stun = Math.max(f.stun, 1.5); f.hp = Math.max(1, f.hp - f.max * 0.35); } }

/** Its own mind, before the usual one: true when it has moved. For anyone awake and not winding up. */
export function ownWay(s: Sim, f: FoeE, sp: number, d: number): boolean {
  if (f.k === "moth") return moth(s, f, sp, d);
  if (f.k === "snuffer") return snuffer(s, f, sp, d);
  if (f.k === "stilt" && (f.st === St.hunt || f.st === St.lure)) return stilt(s, f, sp, d);
  if (f.k === "kettle") return f.act === 1;
  return false;
}
function steer(f: FoeE, tx: number, ty: number, sp: number, k = 0.2) { const dx = tx - f.x, dy = ty - f.y, d = Math.sqrt(dx * dx + dy * dy) || 1; f.vx += ((dx / d) * sp - f.vx) * k; f.vy += ((dy / d) * sp - f.vy) * k; }
/** Lights call. Your own is the flash of your gun. */
function moth(s: Sim, f: FoeE, sp: number, d: number): boolean {
  if (s.tick % 10 === f.id % 10) {
    const flash = s.lastShot < 1.4, dark = s.on("blackout") || s.t < s.cutUntil; let bv = s.veiled || s.inSmoke(s.x, s.y) ? 99 : d < (flash ? 17 : 8) ? d * (flash ? 0.55 : dark ? 0.9 : 1.5) : 99, b: Light | null = null;
    for (const l of s.late.lights) { const v = Math.sqrt((l.x - f.x) ** 2 + (l.y - f.y) ** 2) * l.w; if (v < bv && v < 15) { bv = v; b = l; } }
    if (b) { f.act = 1; f.ox = (b as Light).x; f.oy = (b as Light).y; } else { f.act = 0; if (bv < 99 && f.st !== St.hunt) { f.st = St.hunt; f.lost = 0; } }
  }
  const w = f.wa + s.t * 7 + f.id; if (f.act !== 1) { f.vx += dcos(w) * 0.32; f.vy += dsin(w * 0.8) * 0.32; return false; }
  if (d < 1 && f.cd <= 0) return false; // you walked into the cloud
  const dx = f.ox - f.x, dy = f.oy - f.y, L = Math.sqrt(dx * dx + dy * dy) || 1, turn = f.id & 1 ? 1 : -1, far = L > 1.5 ? 1 : 0.15; f.vx += ((dx / L) * sp * far - (dy / L) * sp * 0.55 * turn * (1.2 - far) - f.vx) * 0.16 + dcos(w) * 0.25; f.vy += ((dy / L) * sp * far + (dx / L) * sp * 0.55 * turn * (1.2 - far) - f.vy) * 0.16 + dsin(w * 0.8) * 0.25;
  return true;
}
function snuffer(s: Sim, f: FoeE, sp: number, d: number): boolean {
  for (const q of s.fires) if (near2(q.x - f.x, q.y - f.y, q.r + 1.6)) { f.act = 0; steer(f, f.x * 2 - q.x, f.y * 2 - q.y, sp * 2, 0.25); return true; }
  if (f.act === 1) { // hand on the lamp
    f.vx *= 0.7; f.vy *= 0.7; if (f.actT > 0) return true; f.act = 0; const l = s.late.lights.find((q) => q.i >= 0 && near2(q.x - f.ox, q.y - f.oy, 0.2)); if (l && s.lampsOn[l.i]) { s.lampsOn[l.i] = false; f.mark++; s.emit({ t: "snuffed", x: l.x, y: l.y, id: f.id }); l.i = -2; l.w = 9; } return true;
  }
  if (f.mark < 3 && d > 2.2 && d < 24) { let b: Light | null = null, bd = 13 * 13; for (const l of s.late.lights) if (l.i >= 0) { const q = (l.x - f.x) ** 2 + (l.y - f.y) ** 2; if (q < bd) { bd = q; b = l; } }
    if (b && s.los(f.x, f.y, (b as Light).x, (b as Light).y)) { const l = b as Light; if (bd < 1.7) { f.act = 1; f.actT = L8.snuff; f.ox = l.x; f.oy = l.y; s.emit({ t: "reach", x: f.x, y: f.y, id: f.id, n: L8.snuff }); } else steer(f, l.x, l.y, f.sp * 0.95); return true; } }
  if (f.st === St.hunt && !f.lit && d > 3 && d < 9 && f.rest < s.t) { f.rest = s.t + 5; f.act = 0; f.actT = 0.42; s.emit({ t: "darkrun", x: f.x, y: f.y, id: f.id }); }
  return false;
}
/** a straight step over whatever is in the way, when it comes down on open ground */
function stilt(s: Sim, f: FoeE, sp: number, d: number): boolean {
  if (f.act === 1) { f.up = Math.min(1, f.up + DT * 5); steer(f, f.ox, f.oy, Math.max(1.7, sp * 0.85), 0.5); if (near2(f.ox - f.x, f.oy - f.y, 0.22)) { f.act = 0; f.x = f.ox; f.y = f.oy; } return true; }
  if (s.tick % 6 !== f.id % 6 || d < 1.6 || d > 24) return false; const dx = (s.x - f.x) / d, dy = (s.y - f.y) / d; let from = -1; const far = Math.min(d + 0.5, 6.5);
  for (let t = 0.5; t < far; t += 0.5) {
    const x = Math.floor(f.x + dx * t), y = Math.floor(f.y + dy * t); if (x < 1 || y < 1 || x >= s.w - 1 || y >= s.h - 1) return false; const c = s.sol(x, y); if (c && from < 0) { if (t > 1.6) return false; from = t; continue; }
    if (from < 0 || c) { if (from >= 0 && t - from > L8.span) return false; continue; }
    if (c !== OPEN || s.playerField[y * s.w + x] === 65535) continue; f.act = 1; f.ox = x + 0.5; f.oy = y + 0.5; s.emit({ t: "over", x: f.x, y: f.y, a: f.ox, r: f.oy, id: f.id }); return true;
  }
  return false;
}
/** legs swept from under it */
export function trip(s: Sim, f: FoeE) { if (f.k !== "stilt" || f.dead || s.t < f.down + L8.up) return; if (f.act === 1) { f.act = 0; f.x = f.ox; f.y = f.oy; } f.up = 0; f.down = s.t + L8.lie; f.stun = Math.max(f.stun, L8.lie); s.emit({ t: "trip", x: f.x, y: f.y, id: f.id }); }

/** While it hunts. True: it has done its own thing this tick. */
export function huntLate(s: Sim, f: FoeE, sp: number, tx: number, ty: number, td: number): boolean {
  const L = s.late;
  if (f.late) {
    if (f.k === "wether") { if (f.act >= 3 && td > 2 && td < 6) { const k = td < 4.5 ? -0.8 : 0; f.vx += (((tx - f.x) / td) * sp * k - f.vx) * 0.12; f.vy += (((ty - f.y) / td) * sp * k - f.vy) * 0.12; return true; } return false; }
    if (f.k === "tether") {
      if (f.pulls) { f.vx *= 0.6; f.vy *= 0.6; return td > 1.6 || f.cd > 0; }
      const sees = s.los(f.x, f.y, tx, ty); if (td < 1.5 && f.cd <= f.d.cd - 1.2) { f.act = 2; f.st = St.wind; f.t = 0.5; f.wa = datan2(ty - f.y, tx - f.x); s.emit({ t: "wind", x: f.x, y: f.y, k: "tether", id: f.id, n: 0 }); return true; }
      if (!f.tgt && sees && td > 2 && td < 9.1 && f.cd <= 0 && !L.hooked && s.t > L.next && Math.abs(tx - f.x) < 5.3 && Math.abs(ty - f.y) < 8.2) { L.next = s.t + L8.gap; f.act = 1; f.st = St.wind; f.t = f.d.wind; f.wa = datan2(ty - f.y, tx - f.x); s.emit({ t: "wind", x: f.x, y: f.y, k: "tether", id: f.id, n: 1 }); return true; }
      if (sees && td < 4.6) { f.vx += ((-(tx - f.x) / td) * sp - f.vx) * 0.14; f.vy += ((-(ty - f.y) / td) * sp - f.vy) * 0.14; return true; } if (sees && td < 6.6) { f.vx *= 0.85; f.vy *= 0.85; return true; } s.follow(f, fieldFor(s, f, td), sp, tx, ty, 1); return true;
    }
    return false;
  }
  if (L.wit <= 0) return false; if (waits(s, f, td)) { f.vx *= 0.8; f.vy *= 0.8; f.lost = 0; return true; }
  // spitters and callers let the others go first
  if (f.k === "gob" && L.hunted > 5 && td > 1) { const keep = 5 + 1.8 * L.wit; if (td < keep && f.cd > 0) { f.vx += ((-(tx - f.x) / td) * sp - f.vx) * 0.15; f.vy += ((-(ty - f.y) / td) * sp - f.vy) * 0.15; return true; } }
  if (f.k === "crier" && L.hunted > 5 && f.cd > 0 && td < 5 + 3 * L.wit && td > 1.5) { f.vx += ((-(tx - f.x) / td) * sp - f.vx) * 0.15; f.vy += ((-(ty - f.y) / td) * sp - f.vy) * 0.15; return true; }
  // you run past, so they swing at where you will be. The wind-up is as long as ever
  if (s.mag === 2 && s.dashT <= 0 && !f.tgt && f.cd <= 0 && td > 1.3 && td < 4.4 && f.d.reach < 2 && f.d.dmg && s.cfg.spec.line >= 5 && lot(f.id * 7 + 3) < 0.25 + 0.6 * L.wit) { const X = tx + s.vx * f.d.wind - f.x, Y = ty + s.vy * f.d.wind - f.y; if (near2(X, Y, f.d.reach * 0.95) && s.los(f.x, f.y, tx, ty)) { f.st = St.wind; f.t = f.d.wind; f.wa = datan2(Y, X); s.emit({ t: "wind", x: f.x, y: f.y, k: f.k, id: f.id }); return true; } }
  // round and round: some stop where they are and wait for you to come by again
  if (s.mag === 2 && L.loop.t > L8.loopFor && L.hunted > 5 && td > 5.5 && td < 17 && f.k === "drifter" && lot(f.id * 3 + 1) < 0.2 + 0.25 * L.wit) { f.vx *= 0.8; f.vy *= 0.8; f.lost = 0; return true; }
  return false;
}
/** The end of a wind-up. True: no ordinary blow. */
export function strikeLate(s: Sim, f: FoeE, tx: number, ty: number): boolean {
  if (f.k !== "tether") { if (f.k === "kettle") f.cd *= 1 - 0.4 * f.heat; return false; }
  if (f.act === 1) { f.act = 0; const c = dcos(f.wa), n = dsin(f.wa); let r = 0.6; while (r < L8.throwV * L8.throwLife && s.sol(Math.floor(f.x + c * r), Math.floor(f.y + n * r)) !== WALL) r += 0.3; s.late.lines.push({ id: f.id, x: f.x + c * 0.4, y: f.y + n * 0.4, sx: f.x, sy: f.y, vx: c * L8.throwV, vy: n * L8.throwV, life: L8.throwLife }); s.emit({ t: "line", x: f.x, y: f.y, a: f.x + c * r, r: f.y + n * r, id: f.id }); return true; }
  f.act = 0; f.cd = 1.6; s.emit({ t: "strike", x: f.x, y: f.y, id: f.id, k: f.k }); if (near2(tx - f.x, ty - f.y, 1.75)) { const al = f.tgt ? s.allies.find((a) => a.id === f.tgt && !a.dead) : null; if (al) { al.hp -= f.d.dmg * s.cfg.foeDmg; al.hurtT = 0; } else s.damage(f.d.dmg, f, f.k); } return true;
}

// ------------------------------------------------------------------ being hit, and going down
export function hitLate(s: Sim, f: FoeE, dmg: number, how: string, knock: number) {
  if (f.k === "kettle" && f.act !== 1 && how !== "bell") f.heat = Math.min(1, f.heat + Math.min(0.2, (L8.perHit * dmg) / f.max) * (how === "fire" ? 1.6 : how === "hazard" ? 0.4 : 1));
  else if (f.k === "stilt" && f.hp > 0 && (how === "blast" || how === "hazard" || knock >= 0.9)) trip(s, f);
  else if (f.k === "tether" && f.pulls && dmg > f.max * 0.22) letGo(s, f, false);
  else if (f.k === "wether" && !f.rung && f.hp > 0 && f.hp < f.max * 0.75) { f.rung = true; s.noise(f.x, f.y, L8.bellR, "bell", 3, L8.bellS, 0, {}); f.st = St.hunt; f.stun = Math.max(f.stun, 0.7); s.emit({ t: "ring", x: f.x, y: f.y, r: L8.bellR, k: "tin", id: 0, n: L8.bellS }); }
}
/** lying down, it takes double */
export const downed = (s: Sim, f: FoeE) => (f.k === "stilt" && f.down > s.t ? 2 : 1);
/** what a death leaves behind */
export function deadLate(s: Sim, f: FoeE, clean: boolean) {
  if (f.k === "halves" && !f.half && !clean && f.burn <= 0 && f.frz <= 0) { s.emit({ t: "split", x: f.x, y: f.y, id: f.id }); const a0 = datan2(f.y - s.y, f.x - s.x); for (const w of [1.35, -1.35]) { const q = s.addFoe("halves", f.x + dcos(a0 + w) * 0.5, f.y + dsin(a0 + w) * 0.5, St.hunt); if (!q) break; s.beside(q, f); q.half = true; q.d = HALF; q.hp = q.max = Math.max(1, Math.round(f.max * L8.half)); q.sp = (HALF.speed * f.sp) / f.d.speed; q.stun = 0.45; q.kx = dcos(a0 + w) * 5; q.ky = dsin(a0 + w) * 5; } }
  else if (f.k === "kettle" && f.act === 1) s.danger = s.danger.filter((q) => q.by !== f.id);
  else if (f.k === "wether") { let n = 0; for (const o of s.foes) if (o.led && o.ledBy === f.id && !o.dead) { o.led = false; o.ledT = 0; o.stun = Math.max(o.stun, L8.dazed); n++; } s.emit({ t: "leadlost", x: f.x, y: f.y, n }); }
}

// ------------------------------------------------------------------ crowds
/** Which way to walk: straight behind the others, or round to the other side. */
export function fieldFor(s: Sim, f: FoeE, d: number, base: Uint16Array = s.playerField): Uint16Array {
  const L = s.late; if (!L.round || d < 3.2 || d > 30 || !(f.led ? f.id % 3 : lot(f.id) < L.share && f.d.cost < 4)) return base; return L.side[s.cell(f.x, f.y)] < 65535 ? L.side : base;
}
/** Staying put is never wrong, only never for long: first the ones asleep nearby come to look, from two sides, then more of them each time, and something heavy for a held corner. Walking on ends it. */
function crowds(s: Sim) {
  const L = s.late, line = s.cfg.spec.line, c = L.camp, o = L.loop;
  if (near2(c.x - s.x, c.y - s.y, L8.camp)) c.t += DT; else { c.x = s.x; c.y = s.y; c.t = 0; }
  o.x += (s.x - o.x) * DT * 0.085; o.y += (s.y - o.y) * DT * 0.085; // the middle of where you have been: round a block it settles inside
  if (near2(o.x - s.x, o.y - s.y, L8.loopR)) o.t += DT; else if (o.t > 0) { o.t -= DT * 3; if (o.t <= 0) { o.t = 0; L.calls = 0; } }
  if (s.tick % 20 === 3) roundabout(s); if (s.tick % 10 === 6) muster(s);
  if (s.tick % 10 === 0) { L.pace += ((s.kills - L.sum) * 180 - L.pace) / 60; L.sum = s.kills; L.bold = s.job === "boss" ? BOLD.mid : clamp((s.hp / s.maxHp - 0.65) / 0.3, 0, 1) * (0.35 + 0.65 * clamp((L.pace - BOLD.from) / (BOLD.full - BOLD.from), 0, 1)); }
  if (line < 4 || s.tick % 10 || s.tramAt > 0 || s.over || s.job === "boss" || s.job === "endless" || s.carry) return;
  const busy = s.jb.hold || s.jb.cart || s.jb.pit || s.sites.some((q) => q.k === "vault" && q.on === 1 && !q.done) ? 2.5 : 1, late = o.t > L8.loopFor * busy && line >= 5, held = c.t > L8.campFor * busy;
  // whoever puts them down fast, and loudly, is worth a detour: a party of those standing about sets out, gathers, and comes
  if (line >= 5 && s.t > L.partyAt) { const n = s.kills - L.fell; L.fell = s.kills; L.partyAt = s.t + 4; if (n >= 1 && L.hunted < 6 && s.quietT < 5 && s.horde.st !== 1 && s.horde.st !== 3 && s.hp > s.maxHp * 0.35) { L.partyAt = s.t + ((15 - 5 * L.wit) * busy) / answer(s, 0.6); call(s, (12 + 18 * L.wit) * answer(s), false); } }
  // someone unhurt who puts them down by the dozen gets the ones that take some thought: two who spit, and some who will not be pushed. The keener the line, the sooner and the more
  if (line >= 5 && s.t > L.heavyAt && L.bold > 0.55 && s.cl.nerve > 0 && s.foes.length < 170 && s.horde.st !== 1) { const keen = clamp(s.cl.nerve / 1.4, 0.8, 1.9); L.heavyAt = s.t + ((busy > 1 ? 32 : 20) - 4 * L.wit) / keen; const e = far(s, s.mag === 2); if (e) { const ks: FoeId[] = ["slab", "gob", "listener"]; if (line >= 11) ks.push("kettle"); if (line >= 13) ks.push("stilt"); if (line >= 9) ks.push("tether"); for (const k of ["gob", "gob", s.rng.pick(ks), s.rng.pick(ks), ...(line >= 9 ? [s.rng.pick(ks)] : []), ...(keen > 1.3 ? [s.rng.pick(ks)] : [])] as FoeId[]) { const f = comes(s, k) ? s.addFoe(k, e.x + s.rng.range(-1, 1), e.y + s.rng.range(-1, 1), St.hunt) : null; if (f) { s.settle(f, e.x, e.y); f.brisk = 8; } } s.emit({ t: "twosides", x: e.x, y: e.y }); } }
  if (!late && !held) return; const more = 1 + 0.4 * Math.min(8, L.calls);
  if (s.t > L.farAt) { L.farAt = s.t + (17 - 6 * L.wit) * busy; L.calls++; call(s, (7 + 8 * L.wit) * more * s.cl.crowd); }
  if (s.t > L.siegeAt && s.foes.length < 200 && ((held && L.hunted > 2 && shut(s)) || L.calls > 2)) { const e = far(s, s.mag === 2); if (e) { L.siegeAt = s.t + ((18 - 6 * L.wit) * busy) / Math.min(2, more); const ks: FoeId[] = ["slab", "slab", "gob"]; if (line >= 11) ks.push("kettle", "kettle"); if (line >= 13) ks.push("stilt"); const k = s.rng.pick(ks), n = k === "gob" ? 2 : 1; for (let i = 0; i < n; i++) { const f = s.addFoe(k, e.x + i * 0.6, e.y, St.hunt); if (!f) break; s.settle(f, e.x, e.y); f.brisk = 9; if (!i) s.emit({ t: "siege", x: f.x, y: f.y, k, id: f.id }); } } }
}
/** They have worked out where you are: some who stood about off screen come, half of them on the other side. Newcomers fill in only when too few are left. */
function call(s: Sim, n: number, fill = true) {
  const a = s.vx || s.vy ? datan2(s.vy, s.vx) : crowdSide(s).a + TAU / 2, from: { f: FoeE; v: number }[] = []; let left = Math.round(n), x = 0, y = 0;
  for (const f of s.foes) if ((f.st === St.idle || f.st === St.sleep || (f.st === St.lure && f.prio < 2)) && !f.dead && !f.d.boss && f.k !== "nest" && f.k !== "marked" && f.k !== "low" && !f.lead) { const dx = f.x - s.x, dy = f.y - s.y, d = Math.sqrt(dx * dx + dy * dy); if (d < 9.5 || d > 42 || s.playerField[s.cell(f.x, f.y)] === 65535) continue; from.push({ f, v: d + Math.abs(angDiff(a, datan2(dy, dx))) * 7 }); }
  from.sort((p, q) => p.v - q.v || p.f.id - q.f.id); for (const q of from) { if (left <= 0) break; left--; q.f.st = St.hunt; q.f.tgt = 0; q.f.lost = -14; q.f.brisk = fill ? 6 : 1.5; x = q.f.x; y = q.f.y; }
  if (fill && left > 1 && s.foes.length < 190) { const e = far(s, s.mag === 2); if (e) { s.spawnPack(left * 1.3, e, true); x = e.x; y = e.y; } } if (fill && (x || y)) s.emit({ t: "twosides", x, y });
}
/** One at a time they are only targets. They stop short, just off screen, until there are enough of them or it has taken too long, and then all of them run. */
export function waits(s: Sim, f: FoeE, d: number): boolean {
  const L = s.late; if (L.wit <= 0 || d < 10.6 || d > 15.5 || f.hitT < 1.2 || f.brisk > 0 || f.tgt || f.d.cost > 6 || f.k === "slab" || s.tramAt > 0) return false;
  if (f.d.cost >= 3 && f.k !== "waxer" && f.k !== "halves") return L.close < 4 && s.t - L.closeAt < 14; // the clever ones let a crowd go first
  return s.t > L.rushTo && lot(f.id * 5 + 2) < 0.3 + 0.65 * L.wit;
}
function muster(s: Sim) {
  const L = s.late; let n = 0; const at: FoeE[] = []; for (const f of s.foes) if ((f.st === St.hunt || (f.st === St.lure && f.prio < 2)) && !f.dead) { if (f.d.cost >= 3 && f.k !== "waxer" && f.k !== "halves") continue; const d2 = (f.x - s.x) ** 2 + (f.y - s.y) ** 2; if (d2 > 90 && d2 < 260 && waits(s, f, Math.sqrt(d2))) { n++; at.push(f); } }
  L.wait = n; if (!n) { L.since = s.t; return; } if (n < 8 + 12 * L.wit && s.t - L.since < 5 + 3 * L.wit) return;
  L.rushTo = s.t + 5; L.since = s.t; for (const f of at) { f.brisk = 4; f.st = St.hunt; f.lost = -3; } if (n > 4) s.emit({ t: "rush", x: at[0].x, y: at[0].y, n });
}
/** a way in on the side they are not on, or ahead of someone running */
function far(s: Sim, ahead: boolean): { x: number; y: number } | null {
  const a = ahead ? datan2(s.vy, s.vx) : crowdSide(s).a + TAU / 2; let b: { x: number; y: number } | null = null, bv = -1e9;
  for (const e of s.zone.edges) { const dx = e.x - s.x, dy = e.y - s.y, d = Math.sqrt(dx * dx + dy * dy); if (d < 12.5 || d > 45) continue; const v = -Math.abs(angDiff(a, datan2(dy, dx))) * 9 - d; if (v > bv) { bv = v; b = e; } } return b;
}
/** walls or cover on most sides */
function shut(s: Sim): boolean { let n = 0; for (let k = 0; k < 12; k++) { const a = (k / 12) * TAU; for (const r of [1, 2, 3]) if (s.sol(Math.floor(s.x + dcos(a) * r), Math.floor(s.y + dsin(a) * r))) { n++; break; } } return n >= 5; }
/** where most of the hunters are, and how much to one side: 1 all of them, 0 all round */
function crowdSide(s: Sim): { a: number; k: number; n: number } { let x = 0, y = 0, n = 0; for (const f of s.foes) if (f.st === St.hunt || f.st === St.wind) { const dx = f.x - s.x, dy = f.y - s.y, d = Math.sqrt(dx * dx + dy * dy) || 1; if (d > 13) continue; x += dx / d; y += dy / d; n++; } return { a: datan2(y, x), k: n ? Math.sqrt(x * x + y * y) / n : 0, n }; }
/** the field that leads to your other side: the ground the queue stands on is shut for it */
function roundabout(s: Sim) {
  const L = s.late, q = crowdSide(s), kite = s.cfg.spec.line >= 5 && s.mag === 2 && L.loop.t > L8.loopFor; L.share = 0.42 * L.wit + (kite ? 0.3 : 0) + (L.n.wether ? 0.05 : 0); L.round = q.n >= 5 && q.k > 0.4; if (!L.round) return;
  let x = s.x, y = s.y; if (s.mag === 2) for (const t of kite ? [2.4, 1.6, 0.8] : [1.1, 0.5]) { const X = s.x + s.vx * t, Y = s.y + s.vy * t; if (!s.sol(Math.floor(X), Math.floor(Y)) && s.playerField[s.cell(clamp(X, 0, s.w - 1), clamp(Y, 0, s.h - 1))] < 200) { x = X; y = Y; break; } } // to where you are going
  const w = s.w, x0 = Math.max(0, Math.floor(s.x - 7)), x1 = Math.min(w - 1, Math.floor(s.x + 7)), y0 = Math.max(0, Math.floor(s.y - 7)), y1 = Math.min(s.h - 1, Math.floor(s.y + 7)), c = dcos(q.a), n = dsin(q.a); L.skip.fill(0);
  for (let b = y0; b <= y1; b++) for (let a = x0; a <= x1; a++) { const dx = a + 0.5 - s.x, dy = b + 0.5 - s.y, on = dx * c + dy * n; if (on > 1.3 && on < 7 && Math.abs(dx * n - dy * c) < 0.7 + on * 0.75) L.skip[b * w + a] = 1; }
  walk(s.solid, w, s.h, Math.floor(x), Math.floor(y), L.side, L.skip);
}
