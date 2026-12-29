/** What the strange conditions of the Deep Line do in the street. deep.ts names them and holds their numbers; sim.ts calls in here at the few places where they bite.
 *  Everything is counted from the tick and the zone's own chance, so a ride plays back the same. Events: strange {k} when a condition does something worth hearing: rise, unrise, lit, unlit, rearm, hunter, astray, farbell, dazed. */
import { LAND_HP, landmarkAt, ODD, ODDS, type OddId } from "./deep";
import { DT } from "./data";
import { angDiff, datan2 } from "./dmath";
import { LOW, OPEN } from "./gen/zone";
import type { FoeE, Haz, Sim } from "./sim";
import { St } from "./sim";
import { GATES } from "./turns";

export interface Strange {
  /** who gets up again, and when */ up: { x: number; y: number; k: FoeE["k"]; at: number }[]; /** lamps a kill has lit, and until when */ lit: { i: number; until: number }[]; /** things set off, and when they are ready again */ back: Map<number, number>;
  /** who hunts: its number, or 0 before it comes and -1 once it is down */ hunter: number; /** its health when it came */ whole: number; /** where the tram may stop, and where it was last going to */ stops: { x: number; y: number; ry: number; dir: 1 | -1 }[]; sent: boolean; called: boolean;
  /** the next procession, and the next stroke of the far bell */ parade: number; toll: number; running: number;
}
const in2 = (a: { x: number; y: number }, x: number, y: number, r: number) => (a.x - x) ** 2 + (a.y - y) ** 2 < r * r;
const has = (s: Sim, k: OddId) => s.odd(k), tell = (s: Sim, k: string, x = s.x, y = s.y, n = 0) => s.emit({ t: "strange", k, x, y, n }), say = (s: Sim, t: string, sub = "", kind = "event") => s.emit({ t: "play", k: `${t}|${sub}|${kind}` });
/** a plain one of the crowd: no boss, no growth, not the marked one */
const plain = (f: FoeE) => !f.d.boss && f.k !== "nest" && f.k !== "marked";
const bellBy = (s: Sim, x: number, y: number, r: number) => s.bells.some((b) => b.hp > 0 && in2(b, x, y, r));

export function startStrange(s: Sim): Strange | null {
  const z = s.cfg.spec; if (!z.depth) return null;
  const o: Strange = { up: [], lit: [], back: new Map(), hunter: 0, whole: 0, stops: [], sent: false, called: false, parade: ODD.parade.first, toll: ODD.farbell.first, running: 0 };
  if (has(s, "spark")) { s.hasRule.blackout = true; s.lampsOn = s.lampsOn.map((v, i) => v && s.zone.lamps[i].c === 1); } // fires burn on, or a cold street would have nothing warm in it
  if (has(s, "thinair")) { s.air = ODD.thinair.hear; s.eyes = ODD.thinair.see; }
  const land = landmarkAt(z.depth), site = s.sites.find((q) => q.k === "boss"), first = site && s.foes.find((f) => f.id === site.foe);
  if (z.job === "boss" && land && site && first) {
    const k = land.both ? LAND_HP.both : LAND_HP.pair; first.hp = first.max = Math.round(first.max * k); first.b!.full = first.max;
    if (land.both) first.b!.phase = (GATES[first.k] ?? []).length; // it has turned already, so all it knows comes from the start
    if (land.pair) { const p = s.landing(site.x + 4.5, site.y + 1.5), f = s.addFoe(land.pair, p.x, p.y, St.sleep)!; f.hp = f.max = Math.round(f.max * k); f.b!.full = f.max; s.settle(f, first.x, first.y); s.sites.push({ k: "boss", x: f.x, y: f.y, done: false, p: 0, on: 0, foe: f.id, side: false, need: 1 }); }
  }
  return o;
}

/** once a tick, after everything else has moved */
export function stepStrange(s: Sim, o: Strange) {
  if (s.over) return; const said = s.cfg.spec.odds?.[Math.floor((s.tick - 130) / 135)]; if (said && s.tick >= 130 && (s.tick - 130) % 135 === 0) say(s, ODDS[said].name, ODDS[said].line, "stir"); // one after the other, once the street has been named
  if (o.up.length) rise(s, o); if (has(s, "spark")) lamps(s, o); if (has(s, "rearm") && s.tick % 6 === 0) rearm(s, o); if (has(s, "hunter")) hunter(s, o); if (has(s, "loudest") && s.tick % 9 === 0) loudest(s);
  if (has(s, "astray")) astray(s, o); if (has(s, "leak")) s.hp = Math.max(Math.min(s.hp, s.maxHp * ODD.leak.floor), s.hp - s.maxHp * ODD.leak.drain * DT);
  if (has(s, "parade") && s.t > o.parade) { o.parade += ODD.parade.every; if (s.tramAt < 0 && s.foes.length < 150) s.events.unshift({ at: s.t, k: "herd" }); }
  if (has(s, "farbell")) farbell(s, o); if (has(s, "ward") && s.tick % 6 === 0) ward(s);
}

// ------------------------------------------------------------------ they get up once
function rise(s: Sim, o: Strange) {
  for (let i = o.up.length - 1; i >= 0; i--) {
    const q = o.up[i]; if (bellBy(s, q.x, q.y, ODD.rise.bell)) { o.up.splice(i, 1); tell(s, "unrise", q.x, q.y); continue; } if (s.t < q.at) continue; o.up.splice(i, 1); if (s.foes.length > ODD.rise.room) continue;
    const f = s.addFoe(q.k, q.x, q.y, St.hunt); if (!f) continue; f.again = true; f.hp = Math.max(1, Math.round(f.max * ODD.rise.hp)); f.stun = 0.7; s.settle(f, q.x, q.y); const c = s.corpses.findIndex((b) => b.k === q.k && in2(b, q.x, q.y, 0.6)); if (c >= 0) s.corpses.splice(c, 1); s.emit({ t: "raise", x: f.x, y: f.y, id: f.id }); tell(s, "rise", f.x, f.y);
  }
}
/** someone has fallen */
export function fallen(s: Sim, o: Strange, f: FoeE) {
  if (f.id === o.hunter) { o.hunter = -1; say(s, "It will not follow you again", "", "peal"); }
  if (!plain(f)) return; if (has(s, "leak") && s.hp > 0) s.hp = Math.min(s.maxHp, s.hp + s.maxHp * ODD.leak.give);
  if (has(s, "rise") && !f.again && f.k !== "moth" && f.k !== "blister" && !bellBy(s, f.x, f.y, ODD.rise.bell)) o.up.push({ x: f.x, y: f.y, k: f.k, at: s.t + ODD.rise.wait });
  if (has(s, "ashes") && s.fires.length < ODD.ashes.most) s.fire(f.x, f.y, ODD.ashes.r, ODD.ashes.secs, ODD.ashes.dps * s.cfg.stats.dmg);
  if (has(s, "spark")) { let b = -1, bd: number = ODD.spark.find ** 2; s.zone.lamps.forEach((l, i) => { const d = (l.x - f.x) ** 2 + (l.y - f.y) ** 2; if (!s.lampsOn[i] && d < bd && !s.jb.lamps?.i.includes(i)) { bd = d; b = i; } }); if (b >= 0) { s.lampsOn[b] = true; o.lit.push({ i: b, until: s.t + ODD.spark.secs }); const l = s.zone.lamps[b]; s.emit({ t: "relight", x: l.x, y: l.y }); tell(s, "lit", l.x, l.y); } }
}

// ------------------------------------------------------------------ every lamp is out
function lamps(s: Sim, o: Strange) {
  if (o.lit.length) o.lit = o.lit.filter((q) => { if (s.t < q.until && s.lampsOn[q.i]) return true; s.lampsOn[q.i] = false; const l = s.zone.lamps[q.i]; tell(s, "unlit", l.x, l.y); return false; });
  if (s.tick % 6 === 0) s.zone.lamps.forEach((l, i) => { if (s.lampsOn[i]) s.near(l.x, l.y, ODD.spark.near, (f) => { f.shown = s.t + 0.25; }); });
}

// ------------------------------------------------------------------ wound up again
const spent = (h: Haz) => (h.k === "drum" || h.k === "oil" || h.k === "gas" || h.k === "hydrant" ? h.st === 2 : h.k === "car" && h.st === 4);
function rearm(s: Sim, o: Strange) {
  for (const h of s.haz) {
    if (!spent(h)) continue; const at = o.back.get(h.i); if (at === undefined) { o.back.set(h.i, s.t + ODD.rearm.secs); continue; } if (s.t < at) continue;
    if (h.k === "drum") { const c = s.cell(h.x, h.y); let free = s.solid[c] === OPEN && !in2(h, s.x, s.y, ODD.rearm.clear) && !s.allies.some((a) => !a.dead && in2(h, a.x, a.y, ODD.rearm.clear)); if (free) s.near(h.x, h.y, 0.6, () => { free = false; }); if (!free) continue; s.solid[c] = LOW; h.vx = h.vy = 0; h.n = 0; s.refit(); } // it stands in the way again, so nobody may be there
    h.st = 0; h.t = 0; h.hp = h.k === "car" ? 70 : 18; h.lit = false; if (h.k === "gas") h.uses = 2; o.back.delete(h.i); s.spent = false; tell(s, "rearm", h.x, h.y, h.i);
  }
}

// ------------------------------------------------------------------ company
function hunter(s: Sim, o: Strange) {
  const left = s.cfg.hunt ?? 1, k = s.cfg.spec.hunter; if (o.hunter || !k || left <= 0 || s.job === "boss" || s.t < ODD.hunter.at || s.tramAt > 0) return;
  const e = s.edge(18); if (!e) return; const f = s.addFoe(k, e.x, e.y, St.hunt); if (!f) return; s.settle(f, e.x, e.y); o.whole = f.max = Math.round(f.max * ODD.hunter.hp); f.hp = Math.max(1, Math.round(o.whole * left)); f.b!.full = f.max; f.b!.met = true; o.hunter = f.id;
  s.emit({ t: "boss", x: e.x, y: e.y, k, id: f.id }); tell(s, "hunter", e.x, e.y);
}
/** what is left of whoever hunts, 0 to 1. Carried to the next stop */
export function huntLeft(s: Sim, o: Strange): number { if (o.hunter < 0) return 0; const f = o.hunter ? s.foes.find((q) => q.id === o.hunter) : null; return f ? Math.max(0.01, Math.round((f.hp / o.whole) * 1000) / 1000) : s.cfg.hunt ?? 1; }

// ------------------------------------------------------------------ the loudest thing
function loudest(s: Sim) {
  let a: Sim["attrs"][number] | null = null; for (const q of s.attrs) if (q.kind !== "herd" && q.kind !== "echo" && q.kind !== "tram" && q.r >= ODD.loudest.over && s.t < q.until && (!a || q.r > a.r)) a = q; if (!a || in2(a, s.x, s.y, 4)) return; const at = a;
  for (const f of s.foes) if (f.st === St.hunt && plain(f) && f.k !== "waxer" && f.stun <= 0 && !in2(f, s.x, s.y, ODD.loudest.free) && in2(f, at.x, at.y, at.r)) { f.st = St.lure; f.attr = at.id; f.prio = 2.6; f.t = 0; }
}

// ------------------------------------------------------------------ the tram goes astray
function astray(s: Sim, o: Strange) {
  if (!s.exitOpen) return; if (s.tramAt > 0) o.called = true; if (o.sent && !(o.called && s.tramAt < 0)) return;
  if (!o.stops.length) { const e = s.zone.exit, q = s.zone.stops, base = q?.exit ?? { x: e.x, y: e.y, ry: e.y - 3.7, dir: 1 as const }; o.stops.push({ ...base, x: e.x, y: e.y }); if (q?.start) o.stops.push({ ...q.start }); // along the same rails there is always somewhere else
    for (const x of [s.w - e.x, e.x < s.w / 2 ? e.x + 26 : e.x - 26, 12, s.w - 12]) { const p = s.landing(x, e.y); if (Math.abs(p.y - e.y) < 1.6 && p.x > 7 && p.x < s.w - 7 && o.stops.every((t) => !in2(t, p.x, p.y, 16)) && s.playerField[s.cell(p.x, p.y)] < 65535) o.stops.push({ ...base, x: p.x, y: p.y }); } }
  const now = s.zone.exit, else_ = o.stops.filter((q) => !in2(q, now.x, now.y, 6)); o.sent = true; o.called = false; if (!else_.length) return; const t = s.rng.pick(else_);
  s.zone = { ...s.zone, exit: { x: t.x, y: t.y }, ...(s.zone.stops ? { stops: { ...s.zone.stops, exit: t } } : {}) }; tell(s, "astray", t.x, t.y); say(s, "The tram stops somewhere else", "Follow the arrow", "stir");
}

// ------------------------------------------------------------------ a far bell
function farbell(s: Sim, o: Strange) {
  if (o.running && s.t >= o.running) { o.running = 0; for (const f of s.foes) if (plain(f) && f.st !== St.sleep) f.stun = Math.max(f.stun, ODD.farbell.daze); tell(s, "dazed"); say(s, "They stand dazed", `For ${ODD.farbell.daze} seconds`, "peal"); }
  if (s.t < o.toll) return; o.toll += ODD.farbell.every; o.running = s.t + ODD.farbell.run; tell(s, "farbell", s.w / 2, 0, ODD.farbell.run); say(s, "A far bell tolls", `They run for ${ODD.farbell.run} seconds`, "boss");
}

// ------------------------------------------------------------------ looked after
function ward(s: Sim) { for (const q of s.foes) if (!q.dead && plain(q) && q.d.cost >= ODD.ward.cost && q.k !== "moth") s.near(q.x, q.y, ODD.ward.r, (f) => { if (f.d.cost < ODD.ward.cost) f.kept = s.t + 0.25; }); }

// ------------------------------------------------------------------ where they bite
/** how much of a blow someone feels */
export function felt(s: Sim, f: FoeE, how: string, haz: boolean): number {
  let m = 1; if (has(s, "thinskin")) m *= f.d.boss ? 1 + (ODD.thinskin.them - 1) / 2 : ODD.thinskin.them; if ((f.shown ?? 0) > s.t) m *= ODD.spark.more;
  if ((f.kept ?? 0) > s.t && !haz && (how === "shot" || how === "blade" || how === "volt")) { m *= ODD.ward.through; if (s.due("ward", 0.25)) s.emit({ t: "clank", x: f.x, y: f.y }); } return m;
}
/** how fast someone goes */
export function gait(s: Sim, f: FoeE, dx: number, dy: number, d: number): number {
  let k = 1; if (s.strange!.running && f.st !== St.sleep) k *= ODD.farbell.quick;
  if (has(s, "faced") && d < ODD.faced.r && (f.st === St.hunt || f.st === St.lure || f.st === St.march)) { const a = Math.abs(angDiff(s.lastShot < 0.6 ? s.aimA : s.face, datan2(-dy, -dx))); k *= a < ODD.faced.front ? ODD.faced.slow : a > ODD.faced.back ? ODD.faced.quick : 1; } return k;
}
