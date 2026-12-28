/** What happens in the street on a side ride: junk run, night watch, cave-in, quiet round and boss bell. Called once a tick from sim.ts, the same way every time. */
import { angDiff, datan2 } from "./dmath";
import { DT, type FoeId, type GadgetId } from "./data";
import { walk } from "./gen/build";
import { MODES, type ModeId } from "./modes";
import { bossesBy } from "./lines";
import { newKit, type Build } from "./parts";
import type { FoeE, Sim } from "./sim";
import { St } from "./sim";

interface P { x: number; y: number }
export interface PlayState {
  id: ModeId; /** 0 to 1 */ got: number; /** the end is near: seconds until it is over */ out: number;
  junk?: { left: number; goal: number; /** shots left in each gun that was held, and what it was made of then */ fuel: Map<Build, { left: number; sig: string }>; hands: (Build | null)[]; bare: number; due: number; gunDue: number; was: number };
  watch?: { bell: P; hp: number; max: number; wave: number; /** building, then fighting */ st: "build" | "fight"; t: number; ids: number[]; n: number; from: P[]; sent: number; tray: GadgetId[]; crowd: number; hurtAt: number };
  cave?: { marks: P[]; at: number; /** walking distance to the next lamp, from everywhere, in tenths of a meter */ field: Uint16Array; /** ground further than this is gone */ edge: number; pace: number; /** the street stands still for so long at some lamps */ rest: number; under: boolean };
  quiet?: { alarms: number; /** seconds in someone's sight. Two of them make an alarm */ seen: number; /** seconds since anyone hunted */ calm: number; hot: boolean; woke: Set<number> };
  bosses?: { n: number; wait: number; id: number; order: FoeId[] };
}
export const WAVES = 5, ALARMS = 3, JUNK_S = 180, BOSSES = 3, BELL_R = 1.9;
/** magazines in a found gun on a junk run */
const FUEL = 3, STAND = 10;
const near2 = (a: P, b: P, r: number) => (a.x - b.x) ** 2 + (a.y - b.y) ** 2 < r * r;
const say = (s: Sim, t: string, sub = "", kind = "event") => s.emit({ t: "play", k: `${t}|${sub}|${kind}` });
const sig = (b: Build) => `${b.a}${b.b}${b.parts.length}`;
const free = (s: Sim, x: number, y: number) => { for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if (s.sol(Math.floor(x) + a, Math.floor(y) + b)) return false; return true; };

export function startPlay(s: Sim): PlayState | null {
  const id = s.cfg.spec.play; if (!id) return null; const line = s.cfg.spec.line, p: PlayState = { id, got: 0, out: 0 }; s.events = []; s.street.list.length = 0;
  if (id === "junk") {
    s.kit = newKit(["nailer"]); s.sync(); s.ammo = [s.weapon.mag * FUEL]; s.wi = 0;
    p.junk = { left: JUNK_S, goal: 225, fuel: new Map(), hands: [], bare: 0, due: 7, gunDue: 12, was: 0 }; const b = s.kit.builds[0]; p.junk.fuel.set(b, { left: s.ammo[0], sig: sig(b) }); p.junk.hands = [b];
    s.dropGun(s.x + 1.5, s.y); s.dropPart(s.x - 1.5, s.y); s.dropPart(s.x, s.y + 1.5);
  } else if (id === "watch") {
    const r = s.zone.sites.find((q) => q.k === "ring") ?? s.zone.gathers[0] ?? s.zone.exit, max = 100;
    s.foes = []; const o = s.landing(r.x + 2.6, r.y + 1.6); s.x = s.px = o.x; s.y = s.py = o.y; s.lastLoud = { x: o.x, y: o.y };
    p.watch = { bell: { x: r.x, y: r.y }, hp: max, max, wave: 0, st: "build", t: 20, ids: [], n: 0, from: [], sent: 0, tray: [], crowd: 0, hurtAt: -9 }; stock(s, p.watch);
  } else if (id === "cavein") {
    p.cave = { marks: route(s), at: 0, field: new Uint16Array(s.w * s.h), edge: 0, pace: 36 + Math.min(6, line * 0.3), rest: 0, under: false }; leg(s, p.cave, 130);
  } else if (id === "quiet") { let k = 0; s.foes = s.foes.filter((f) => f.st === St.sleep ? k++ % 4 !== 0 : k++ % 4 === 0); /* most of them are asleep, and few walk about */ p.quiet = { alarms: 0, seen: 0, calm: 9, hot: false, woke: new Set() }; }
  else {
    const all: FoeId[] = s.rng.shuffle(bossesBy(line)), f = s.foes.find((q) => q.d.boss), first = f?.k ?? all[0];
    p.bosses = { n: 0, wait: 0, id: f?.id ?? 0, order: [first, ...all.filter((k) => k !== first)].slice(0, BOSSES) }; if (f) soften(f, 0);
    s.gadget = "medkit"; s.gadgets = 1; s.owed = 2;
  }
  return p;
}
/** the first is lighter than the last */
function soften(f: FoeE, n: number) { f.hp = f.max = Math.round(f.max * [0.42, 0.52, 0.64][Math.min(2, n)]); }

export function stepPlay(s: Sim, p: PlayState): void {
  if (s.over) return; if (s.tick === 20) say(s, MODES[p.id].name, MODES[p.id].goal, "event");
  if (p.out > 0) { p.out -= DT; if (p.out <= 0) win(s, p); return; }
  if (p.junk) junk(s, p, p.junk); else if (p.watch) watch(s, p, p.watch); else if (p.cave) cave(s, p, p.cave); else if (p.quiet) quiet(s, p, p.quiet); else if (p.bosses) bosses(s, p, p.bosses);
}
function win(s: Sim, p: PlayState) { p.got = 1; s.over = "cleared"; s.emit({ t: "aboard" }); }
function lose(s: Sim, t: string) { say(s, t, "", "boss"); s.over = "down"; s.emit({ t: "missed" }); }

// ------------------------------------------------------------------ junk run
function junk(s: Sim, p: PlayState, j: NonNullable<PlayState["junk"]>) {
  j.left -= DT;
  // a gun put down on this street falls to pieces, so nobody fills one by swapping it back and forth
  for (const e of s.ev) if (e.t === "took") { const i = s.picks.findIndex((q) => q.id === e.id); if (i >= 0) s.picks.splice(i, 1); }
  s.kit.builds.forEach((b, i) => {
    const g = s.guns[i], k = sig(b); let f = j.fuel.get(b); if (!g) return;
    if (!f || f.sig !== k) j.fuel.set(b, (f = { left: g.mag * FUEL, sig: k })); else if (j.hands[i] === b) f.left = Math.min(f.left, s.ammo[i]);
    s.ammo[i] = f.left;
  });
  j.hands = [...s.kit.builds]; s.reload = 0;
  const b = s.kit.builds[s.wi], f = b && j.fuel.get(b);
  if (f && f.left <= 0) { // gone. The other one comes up, or one from the bag, or a nailer taped together from what lies about
    s.kit.builds.splice(s.wi, 1); j.fuel.delete(b); s.emit({ t: "fellapart", x: s.x, y: s.y, k: s.weapon.name }); if (s.kit.guns.length) s.kit.builds.push(s.kit.guns.shift()!);
    if (!s.kit.builds.length) { s.kit.builds.push(newKit(["nailer"]).builds[0]); say(s, "Out of guns", "A taped nailer. Grab something better", "boss"); } else say(s, "It fell apart", s.kit.parts.length ? "Weld to fill the next one" : "", "");
    s.wi = 0; s.sync(); s.ammo = s.kit.builds.map((q, i) => j.fuel.get(q)?.left ?? s.guns[i].mag * FUEL); j.hands = [];
  }
  // they carry a lot of junk tonight
  const n = s.kills - j.was; j.was = s.kills; if (n > 0) { const c = s.corpses[s.corpses.length - 1] ?? s; j.due -= n; j.gunDue -= n; if (j.due <= 0) { j.due += 9; s.dropPart(c.x, c.y); } if (j.gunDue <= 0) { j.gunDue += 17; s.dropGun(c.x, c.y); } }
  if (s.tick % 150 === 0 && s.foes.length < 90) s.spawnPack(9 + (JUNK_S - j.left) * 0.05 + Math.min(6, s.cfg.spec.line * 0.3), undefined, true);
  p.got = Math.min(1, s.kills / j.goal); if (s.kills >= j.goal && !p.out) { s.sc.job += Math.round(j.left * 12); say(s, "That is enough of them", "", "peal"); p.out = 1.6; }
  else if (j.left <= 0) lose(s, "Time is up");
}

// ------------------------------------------------------------------ night watch
const TRAY: GadgetId[][] = [["barricade", "barricade", "mine", "caltrops"], ["barricade", "mine", "firebomb"], ["barricade", "barricade", "mine", "caltrops"], ["mine", "mine", "firebomb", "barricade"], ["barricade", "mine", "mine", "firebomb", "caltrops"]];
/** what there is to build with before a wave. What is left over stays */
function stock(s: Sim, w: NonNullable<PlayState["watch"]>) { w.tray.push(...TRAY[Math.min(4, w.wave)]); s.gadget = w.tray[0]; s.gadgets = w.tray.length; w.from = sides(s, w, w.wave < 1 ? 1 : w.wave < 4 ? 2 : 3); }
function sides(s: Sim, w: NonNullable<PlayState["watch"]>, n: number): P[] {
  const way = (q: P) => datan2(q.y - w.bell.y, q.x - w.bell.x), out: P[] = [], es = s.zone.edges.filter((e) => !near2(e, w.bell, 14));
  while (out.length < n && es.length) { const ok = es.filter((e) => out.every((o) => Math.abs(angDiff(way(o), way(e))) > 1.2)); if (!ok.length) break; out.push(s.rng.weighted(ok, (q) => { const d = (q.x - w.bell.x) ** 2 + (q.y - w.bell.y) ** 2; return d < 800 ? 5 : d < 1600 ? 2 : 0.4; })); }
  return out.length ? out : [s.zone.exit];
}
function watch(s: Sim, p: PlayState, w: NonNullable<PlayState["watch"]>) {
  // the tray: one thing after another, on the button that throws gadgets
  while (s.gadgets > w.tray.length) w.tray.unshift(s.gadget ?? "barricade"); // a find or a chime gave one more: of the thing in hand
  if (s.gadgets < w.tray.length) { const k = w.tray.shift(); s.gadgets = w.tray.length; s.gadget = w.tray[0] ?? k ?? null; } for (const q of s.traps) if (q.t < 0.05 && (q.k === "barricade" || q.k === "caltrops")) q.until = s.t + 48;
  if (s.tick % 30 === 0) s.noise(w.bell.x, w.bell.y, 75, "machine", 2.35, 2, 0, { pull: true });
  w.crowd = 0; s.near(w.bell.x, w.bell.y, BELL_R, (f) => { if (f.stun <= 0) w.crowd += f.d.heavy > 2 ? 3 : 1; });
  if (w.crowd) { w.hp -= DT * Math.min(11, w.crowd * 1.3); if (s.t - w.hurtAt > 1.2) { w.hurtAt = s.t; s.emit({ t: "bellhurt", x: w.bell.x, y: w.bell.y, n: w.crowd }); } }
  p.got = Math.min(1, (w.wave + (w.st === "fight" ? 0.5 : 0)) / WAVES);
  if (w.hp <= 0) { w.hp = 0; lose(s, "They pulled the bell down"); return; }
  if (w.st === "build") {
    w.t -= DT; if (w.t < 6 && w.t + DT >= 6) { const e = w.from[0], o = w.from[1]; s.bring(e); s.emit({ t: "horde", x: e.x, y: e.y, n: 6, k: "", ...(o ? { a: o.x, r: o.y } : {}) }); }
    if (w.t <= 0) { w.st = "fight"; w.t = 0; w.sent = 0; w.ids = []; }
    return;
  }
  const size = 17 + w.wave * 8 + Math.min(16, s.cfg.spec.line * 0.9), bursts = 3; w.t += DT;
  if (w.sent < bursts && w.t >= w.sent * 5.5) { const was = new Set(s.foes.map((f) => f.id)); for (const e of w.from) s.spawnPack((size * 1.15) / bursts / w.from.length + 2, e, true); for (const f of s.foes) if (!was.has(f.id)) { w.ids.push(f.id); f.sp *= 1.12; } if (!w.sent) s.emit({ t: "hordein", x: w.from[0].x, y: w.from[0].y, n: w.ids.length }); w.sent++; }
  if (s.tick % 10 === 0) { const live = new Set(s.foes.map((f) => f.id)); w.n = w.ids.reduce((n, i) => n + (live.has(i) ? 1 : 0), 0); }
  if (w.sent >= bursts && w.t > 13 && (w.n <= w.ids.length * 0.12 || w.t > 48)) {
    w.wave++; s.sc.job += 220 * s.mult; if (w.wave >= WAVES) { p.got = 1; s.sc.job += Math.round(w.hp * 8); say(s, "The bell still stands", "", "peal"); p.out = 1.8; return; }
    w.st = "build"; w.t = 13; w.hp = Math.min(w.max, w.hp + 14); s.heal(18); stock(s, w); say(s, `Wave ${w.wave} of ${WAVES} held`, "Build before the next one", "peal");
  }
}

// ------------------------------------------------------------------ cave-in
/** nine lamps, each a good run from the last, and the tram stop after them */
function route(s: Sim): P[] {
  const out: P[] = [], used: P[] = [{ x: s.x, y: s.y }], f = new Uint16Array(s.w * s.h); let at: P = { x: s.x, y: s.y };
  for (let k = 0; k < 9; k++) {
    walk(s.solid, s.w, s.h, Math.floor(at.x), Math.floor(at.y), f); let b: P | null = null, bv = -1e9;
    for (let i = 0; i < 260; i++) {
      const x = s.rng.int(4, s.w - 5), y = s.rng.int(4, s.h - 5), d = f[y * s.w + x]; if (d === 65535 || d < 200 || d > 520 || !free(s, x, y)) continue; if (s.zone.rails.some((r) => Math.abs(r.y - y) < 3)) continue;
      let v = -Math.abs(d - 360) * 0.02; for (const q of used) { const r = (q.x - x) ** 2 + (q.y - y) ** 2; if (r < 500) v -= (500 - r) * 0.02; } if (v > bv) { bv = v; b = { x: x + 0.5, y: y + 0.5 }; }
    }
    if (!b) break; out.push(b); used.push(b); at = b;
  }
  out.push({ x: s.zone.exit.x, y: s.zone.exit.y }); return out;
}
/** a new lamp: everything further from it than you are, and a bit, is still ground */
function leg(s: Sim, c: NonNullable<PlayState["cave"]>, slack: number) {
  const m = c.marks[c.at], o = s.landing(m.x, m.y); walk(s.solid, s.w, s.h, Math.floor(o.x), Math.floor(o.y), c.field); const d = c.field[s.cell(s.x, s.y)]; c.edge = (d < 65535 ? d : 400) + slack;
}
function cave(s: Sim, p: PlayState, c: NonNullable<PlayState["cave"]>) {
  const m = c.marks[c.at], here = c.field[s.cell(s.x, s.y)], last = c.at === c.marks.length - 1; p.got = c.at / c.marks.length;
  if (c.rest > 0) { // a stand by a lamp: the ground holds for a moment, and they catch up
    c.rest -= DT; c.edge = Math.max(95, c.edge - 60 * DT); if (c.rest <= 0) { c.at++; leg(s, c, 125); say(s, "Run", "The next lamp is lit", "event"); }
  } else {
    c.edge = Math.max(55, c.edge - c.pace * (c.under ? 0.55 : 1) * DT); // it eases off for whoever is caught in it
    if (near2(m, s, 2.4)) {
      s.sc.job += 90 * s.mult; s.emit({ t: "caverest", x: m.x, y: m.y, n: c.at + 1 }); s.noise(m.x, m.y, 14, "machine", 2, 2, 0, {}); if (last) { p.got = 1; say(s, "Made it", "", "peal"); p.out = 0.9; return; }
      if (c.at % 3 === 2) { c.rest = STAND; s.heal(14); s.spawnPack(9 + Math.min(9, s.cfg.spec.line * 0.6), undefined, true); say(s, `Stand here for ${STAND} seconds`, "The ground holds by this lamp", "stir"); }
      else { c.at++; leg(s, c, 125); ahead(s, c); }
    }
  }
  const gone = here !== 65535 && here > c.edge; if (gone !== c.under) { c.under = gone; if (gone) say(s, "The ground is going", "Get to the lamp", "boss"); }
  if (gone && s.tick % 12 === 0) s.damage(3 + Math.min(3, (here - c.edge) * 0.02), null, "cave");
  if (s.tick % 10 === 0) for (const f of s.foes) { const d = c.field[s.cell(f.x, f.y)]; if (d !== 65535 && d > c.edge + 30 && !near2(f, s, 5)) f.dead = true; } // the street takes them, and nobody is paid for it
  if (s.tick % 100 === 0 && s.foes.length < 70) s.spawnPack(5 + Math.min(6, s.cfg.spec.line * 0.35));
}
/** some of them stand about on the way to the next lamp */
function ahead(s: Sim, c: NonNullable<PlayState["cave"]>) {
  const d = c.field[s.cell(s.x, s.y)]; if (d === 65535 || d < 150) return; let q = s.cell(s.x, s.y), n = 0; const w = s.w; while (c.field[q] > 0 && d - c.field[q] < Math.max(125, d * 0.55) && n++ < 400) { let b = q; for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) { const k = q + y * w + x; if (k >= 0 && k < c.field.length && c.field[k] < c.field[b]) b = k; } if (b === q) break; q = b; }
  const x = (q % w) + 0.5, y = Math.floor(q / w) + 0.5; if (near2({ x, y }, s, 9)) return; s.spawnPack(6 + Math.min(8, s.cfg.spec.line * 0.45), { x, y });
}

// ------------------------------------------------------------------ quiet round
function quiet(s: Sim, p: PlayState, q: NonNullable<PlayState["quiet"]>) {
  let on = 0; for (const f of s.foes) if ((f.st === St.hunt || f.st === St.wind) && near2(f, s, 16)) { on++; q.woke.add(f.id); }
  q.seen = on ? q.seen + DT : Math.max(0, q.seen - DT * 2);
  if (on) { if (!q.hot && q.seen > 2) { q.hot = true; q.alarms++; s.emit({ t: "alarm1", x: s.x, y: s.y, n: q.alarms }); if (q.alarms >= ALARMS) { lose(s, "Third alarm. The whole street is up"); return; } say(s, `Alarm ${q.alarms} of ${ALARMS}`, "Lose them with a bell, then go on", "boss"); } q.calm = 0; } else { q.calm += DT; if (q.calm > 2.5) q.hot = false; if (q.calm > 2.5) q.seen = 0; }
  const ks = s.sites.filter((k) => k.k === "keep"), n = ks.filter((k) => k.done).length; p.got = n / (ks.length + 1);
  if (n >= ks.length && ks.length) { if (!s.jobDone) { s.jobDone = true; s.exitOpen = true; say(s, "All four. Walk out", "To the tram stop. Nobody has to know", "peal"); } if (near2(s.zone.exit, s, 3) && !q.hot) { s.sc.job += (ALARMS - q.alarms) * 500 + Math.max(0, 6 - q.woke.size) * 80; p.out = 0.6; } }
}

// ------------------------------------------------------------------ boss bell
function bosses(s: Sim, p: PlayState, b: NonNullable<PlayState["bosses"]>) {
  if (s.gadget !== "medkit") { s.gadget = "medkit"; s.gadgets = 0; } s.gadgets = Math.min(1, s.gadgets);
  const f = s.foes.find((q) => q.id === b.id); p.got = (b.n + (f ? 1 - f.hp / f.max : 0)) / BOSSES;
  if (f && !f.dead) { const q = s.sites.find((k) => k.k === "boss"); if (q) { q.x = f.x; q.y = f.y; } return; }
  if (b.wait <= 0) { b.n++; s.sc.job += 500 * s.mult; if (b.n >= BOSSES) { p.got = 1; say(s, "All three are down", "", "peal"); p.out = 2; return; } b.wait = 8; s.openDraft(); say(s, `${BOSSES - b.n} to go`, "The next one is on its way", "peal"); return; }
  b.wait -= DT; if (b.wait > 0) return; b.wait = 0; const es = s.zone.edges.filter((e) => !near2(e, s, 14)), e = es.length ? s.rng.weighted(es, (q) => (near2(q, s, 28) ? 5 : 1)) : s.zone.start; s.bring(e);
  const o = s.landing(e.x, e.y), g = s.addFoe(b.order[b.n], o.x, o.y, St.hunt); if (g) { soften(g, b.n); b.id = g.id; g.b!.met = true; s.emit({ t: "boss", x: g.x, y: g.y, k: g.k, id: g.id }); }
}

// ------------------------------------------------------------------ for the play screen
const clock = (t: number) => { const n = Math.max(0, Math.ceil(t)); return `${Math.floor(n / 60)}:${String(n % 60).padStart(2, "0")}`; };
/** what to do now, a short line under it, and how far along, 0 to 1 */
export function playText(s: Sim, p: PlayState): { t: string; sub: string; p: number } {
  if (p.junk) return { t: `${Math.min(s.kills, p.junk.goal)} of ${p.junk.goal} down`, sub: `${clock(p.junk.left)} left`, p: p.got };
  if (p.watch) { const w = p.watch, hp = `Bell ${Math.ceil((w.hp / w.max) * 100)}%`; return { t: w.st === "build" ? `Wave ${w.wave + 1} in ${Math.ceil(w.t)} s` : w.crowd > 2 ? "Get them off the bell" : `Hold wave ${w.wave + 1} of ${WAVES}`, sub: hp, p: w.hp / w.max }; }
  if (p.cave) { const c = p.cave, m = c.marks[c.at]; return { t: c.rest > 0 ? "Stand by the lamp" : c.at === c.marks.length - 1 ? "Run for the tram" : `Run to lamp ${c.at + 1} of ${c.marks.length - 1}`, sub: c.rest > 0 ? `${Math.ceil(c.rest)} s` : `${Math.round(Math.sqrt((m.x - s.x) ** 2 + (m.y - s.y) ** 2))} m`, p: p.got }; }
  if (p.quiet) { const k = s.sites.filter((q) => q.k === "keep"), n = k.filter((q) => q.done).length; return { t: s.exitOpen ? (p.quiet.hot ? "Lose them first" : "Walk to the tram stop") : (s.jb.quiet?.creak ?? 0) > 0 ? "Hold still" : `Keepsakes ${n} of ${k.length}`, sub: `${ALARMS - p.quiet.alarms} ${ALARMS - p.quiet.alarms === 1 ? "alarm" : "alarms"} left`, p: p.got }; }
  const b = p.bosses!; return { t: b.wait > 0 ? `Next boss in ${Math.ceil(b.wait)} s` : `Boss ${Math.min(BOSSES, b.n + 1)} of ${BOSSES}`, sub: s.gadgets > 0 ? "One heal left" : "No heal left", p: p.got };
}
/** where to go now, or null when it is up to the player */
export function playPoint(s: Sim, p: PlayState): P | null {
  if (p.cave) return p.cave.marks[p.cave.at] ?? null; if (p.watch) return near2(p.watch.bell, s, 9) ? null : p.watch.bell;
  if (p.bosses) return s.foes.find((f) => f.id === p.bosses!.id) ?? null; if (p.junk) { let b: P | null = null, d = 15 * 15; for (const q of s.picks) if (q.k === "gun") { const v = (q.x - s.x) ** 2 + (q.y - s.y) ** 2; if (v < d) { d = v; b = q; } } return b; }
  return s.exitOpen ? s.zone.exit : null;
}
/** Ground at the edge of the cave-in, for drawing: some points of the ring where it stops. */
export function caveRim(s: Sim, c: NonNullable<PlayState["cave"]>, R: number, out: P[] = []): P[] {
  out.length = 0; const x0 = Math.max(1, Math.floor(s.x - R)), x1 = Math.min(s.w - 2, Math.floor(s.x + R)), y0 = Math.max(1, Math.floor(s.y - R * 1.4)), y1 = Math.min(s.h - 2, Math.floor(s.y + R * 1.4));
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const v = c.field[y * s.w + x]; if (v !== 65535 && v > c.edge) out.push({ x: x + 0.5, y: y + 0.5 }); } return out;
}
