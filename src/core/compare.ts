/** What a gun is worth next to another one. One place for it, so the card on the ground, the bag, the bench and the trader all say the same.
 *  The two damage numbers are fitted to what guns really do in the simulation: twelve seconds against one tough foe, and against sixteen walking in. See tests/compare.test.ts. */
import type { Gun } from "./parts";

export type StatId = "damage" | "crowd" | "reach" | "quiet" | "reload";
export interface Rating { /** damage a second to one foe, reloads counted */ damage: number; /** the same to a whole crowd */ crowd: number; /** m */ reach: number; /** how far it is heard, m */ noise: number; /** s */ reload: number; mag: number }
export type Word = "Better" | "Worse" | "About even" | "Different";
export interface Verdict { word: Word; /** why, in a few words */ why: string }
const cache = new WeakMap<Gun, Rating>(), sat = (x: number, most: number) => (x * most) / (x + most);

export function rate(g: Gun): Rating {
  const old = cache.get(g); if (old) return old;
  // shots a second with the reload in it, and the share of a fan of pellets that finds one body
  const spin = 1 + g.spin * 0.8, sps = g.mag / (g.mag / (g.rate * spin) + g.reload), wide = g.pellets > 1 ? Math.min(1, 0.045 / Math.max(0.01, g.spread)) : 1, body = 1 + (g.pellets - 1) * wide;
  const lob = g.kind === "lob", saw = g.kind === "saw", flame = g.kind === "flame", arc = g.kind === "arc", hard = 1 + g.luck * 2, soft = g.paint ? 1.25 : 1, hits = sps * body, shot = g.dmg * hits * hard * soft;
  // fire burns on by itself, so a faster gun does not make it hotter
  const lit = flame ? 6 : 0, burn = g.burn ? Math.min(1, g.burn * hits * 0.9) * (g.hot || 13) * soft : 0, blade = g.blade ? Math.min(2, sps / g.blade) * Math.max(20, Math.min(60, g.dmg * g.pellets) * 0.8) : 0;
  const fan = g.fan ? Math.min(1, sps / g.fan) * Math.max(9, g.dmg * 0.6) : 0, bolts = g.storm ? Math.min(0.38, (hits + 1.5) / g.storm) * 70 : 0, clock = g.tick ? Math.min(0.36, (hits + 1) / g.tick) * 60 : 0, pop = shot * (g.pop ? g.popK : 0), split = g.split ? g.split * 0.5 : 0;
  const damage = (saw ? shot * 2 : shot) * (g.ret && !lob && !arc ? 1.35 : 1) + pop + burn + lit + blade * 0.5 + bolts * 0.4 + clock * 0.4;
  // through them, out in a fan, off the walls, on to the next one, and what goes off around it
  const through = saw || flame || arc ? 0 : sat(g.pierce, 4) * 0.42, spray = g.pellets > 1 ? (g.pellets / body - 1) * 0.75 : 0, wall = g.bounce && !lob ? sat(g.bounce, 5) * 0.12 : 0, on = arc ? sat(g.pierce + g.bounce + g.split, 9) * 0.75 : 0, jump = g.jump ? sat(g.jump, 5) * g.jumpK * 1.05 : 0;
  // a hit far beyond what one of a crowd can take is wasted on it
  const waste = Math.min(1, Math.sqrt(80 / Math.max(1, g.dmg)));
  const mass = (saw ? shot * 6.4 : flame ? shot * 4.6 : lob ? shot * (2 + (g.blast ?? 0) * 1.1) : shot * (1 + through + spray + wall)) + shot * (on + jump + split * 0.8) + pop * (0.6 + g.pop * 0.9);
  const drop = Math.min(2.2, 0.35 + shot / 70), crowd = mass * (lob ? 1 : waste) * (1 + g.home * 0.5) * (g.ret && !lob && !arc ? 1.3 : 1) + burn * 2 + lit * 6 + blade * 1.6 + fan * 5 + bolts * 1.6 + clock * 2.2 + drop * (g.bang ? 42 * g.bang : 0) + drop * (g.haunt * 45 + g.topple * 70) + (g.thorn ? 60 : 0);
  const r = { damage, crowd, reach: g.range, noise: g.noise, reload: g.reload, mag: g.mag }; cache.set(g, r); return r;
}
/** one number for how strong it is, on a log scale: a crowd counts for more, for that is what the street sends */
export const might = (g: Gun): number => { const r = rate(g); return 0.4 * Math.log(r.damage) + 0.6 * Math.log(r.crowd); };
/** the gun a new one should take the place of: strength first, then reach and quiet. The first of two that are the same */
export function weakest(guns: readonly Gun[]): number { const v = guns.map((g) => might(g) + 0.15 * Math.log(g.range) - 0.12 * Math.log(g.noise)); let i = 0; v.forEach((x, n) => { if (x < v[i] - 1e-9) i = n; }); return i; }

const EVEN = 0.18, FAR = 0.7, big = (t: string) => t[0].toUpperCase() + t.slice(1);
/** The new gun next to the one it would replace. Different: it wins on one thing and loses on another in a way that shows in play. Turned round, Better reads Worse. */
export function verdict(a: Gun, b: Gun): Verdict {
  const x = rate(a), y = rate(b), one = Math.log(x.damage / y.damage), many = Math.log(x.crowd / y.crowd), m = 0.4 * one + 0.6 * many, pro: string[] = [], con: string[] = [];
  if (one * many < 0 && Math.min(Math.abs(one), Math.abs(many)) > 0.3) { pro.push(many > 0 ? "better on crowds" : "better one on one"); con.push(many > 0 ? "weaker one on one" : "weaker on crowds"); }
  else if (m > EVEN) pro.push(many < EVEN ? "better one on one" : one < EVEN ? "better on crowds" : m > FAR ? "hits much harder" : "hits harder");
  else if (m < -EVEN) con.push(many > -EVEN ? "weaker one on one" : one > -EVEN ? "weaker on crowds" : m < -FAR ? "much weaker" : "weaker");
  const reach = x.reach / y.reach; if (reach >= 1.35) pro.push("reaches further"); else if (reach <= 1 / 1.35) con.push("short reach");
  const loud = x.noise / y.noise; if (loud >= 1.5 && x.noise >= 9) con.push(x.noise >= 18 ? "loud" : "louder"); else if (loud <= 1 / 1.5 && y.noise >= 9) pro.push(x.noise <= 5.5 ? "nearly silent" : "quieter");
  if (!pro.length && !con.length) return { word: "About even", why: "Much the same in a fight" };
  const both = (q: string[]) => q.slice(0, 2).join(" and "); if (!con.length) return { word: "Better", why: big(both(pro)) }; if (!pro.length) return { word: "Worse", why: big(both(con)) };
  // twice as strong settles it, whatever else it gives up. One that wakes the street has to be three times as strong
  const far = Math.max(x.noise, y.noise) >= 18 && (loud >= 2 || loud <= 0.5) ? FAR * 1.6 : FAR;
  return { word: m > far ? "Better" : m < -far ? "Worse" : "Different", why: big(m < -far ? `${con[0]}, but ${pro[0]}` : `${pro[0]}, but ${con[0]}`) };
}

export interface Stat { id: StatId; name: string; /** the number to print */ value: string; /** 0 to 1, longer is better */ bar: number; /** the bar of the gun it is held against, and the change in words */ was?: number; change?: string; /** better, the same or worse */ side: -1 | 0 | 1; /** how much it differs */ gap: number }
const log = (v: number, lo: number, hi: number) => Math.max(0.04, Math.min(1, Math.log(v / lo) / Math.log(hi / lo)));
/** the five things that decide it, each with a bar, and with a second gun the change against that one */
export function stats(a: Gun, b?: Gun | null): Stat[] {
  const x = rate(a), y = b ? rate(b) : null, S = (id: StatId, name: string, v: (r: Rating) => number, value: (r: Rating) => string, bar: (r: Rating) => number, up: boolean, change: (k: number, d: number) => string): Stat => {
    if (!y) return { id, name, value: value(x), bar: bar(x), side: 0, gap: 0 }; const k = v(x) / v(y), gap = Math.log(k) * (up ? 1 : -1), side = gap > 0.1 ? 1 : gap < -0.1 ? -1 : 0; return { id, name, value: value(x), bar: bar(x), was: bar(y), side, gap: Math.abs(gap), change: side ? change(k, v(x) - v(y)) : "same" };
  }, times = (k: number) => (k >= 2 ? `×${k.toFixed(k < 9.95 ? 1 : 0)}` : `${k > 1 ? "+" : "−"}${Math.round(Math.abs(k - 1) * 100)}%`), N = (v: number) => String(Math.round(v));
  return [S("damage", "Damage", (r) => r.damage, (r) => N(r.damage), (r) => log(r.damage, 9, 280), true, times), S("crowd", "Crowd", (r) => r.crowd, (r) => N(r.crowd), (r) => log(r.crowd, 20, 520), true, times), S("reach", "Reach", (r) => r.reach, (r) => `${N(r.reach)} m`, (r) => Math.max(0.04, Math.min(1, r.reach / 22)), true, (_k, d) => `${d > 0 ? "+" : "−"}${Math.max(1, Math.round(Math.abs(d)))} m`),
    S("quiet", "Quiet", (r) => r.noise, (r) => (r.noise <= 5.5 ? "Silent" : r.noise < 9 ? "Quiet" : r.noise < 18 ? "Heard" : "Loud"), (r) => Math.max(0.04, 1 - r.noise / 28), false, (k) => (k < 1 ? "quieter" : "louder")), S("reload", "Reload", (r) => r.reload, (r) => `${r.reload.toFixed(1)} s`, (r) => Math.max(0.04, Math.min(1, 1 - (r.reload - 0.6) / 2.4)), false, (_k, d) => `${d > 0 ? "+" : "−"}${Math.abs(d).toFixed(1)} s`)];
}
/** the n that differ most, in their usual order */
export function telling(all: Stat[], n: number): Stat[] { const w = (s: Stat) => s.gap * (s.id === "reload" ? 0.5 : 1) + (s.id === "damage" || s.id === "crowd" ? 0.12 : 0), keep = [...all].sort((p, q) => w(q) - w(p)).slice(0, n); return all.filter((s) => keep.includes(s)); }

/** what it is good for, in one plain line */
export function goodFor(g: Gun): string {
  const r = rate(g), k = r.crowd / r.damage, where = r.reach <= 9 ? "up close" : r.reach >= 13 ? "from afar" : "", s = k >= 2.2 ? "Good against crowds" : k <= 1.35 ? "Best on one at a time" : "Good all round";
  return `${s}${where ? (k >= 2.2 ? " " : ", ") + where : ""}${r.noise <= 5.5 ? ". Hardly heard" : r.noise >= 18 ? ". Wakes the street" : ""}`;
}
/** what of its own can still hurt whoever fires it, or nothing. A charge never goes off that close, and small pops never hurt */
export const hurts = (g: Gun): string => (g.tick ? "Blast can hurt you" : g.stove ? "Fire can hurt you" : "");
/** how wide it blows up, m to every side */
export const blastOf = (g: Gun): number => (g.kind === "lob" ? g.blast ?? 0 : g.pop);
/** what it does besides hitting, the strongest first. Two or three words each */
export function powers(g: Gun): string[] {
  const P: [unknown, string][] = [[hurts(g), hurts(g)], [g.kind === "flame" || g.burn, "Burns"], [blastOf(g), `Blast ${blastOf(g).toFixed(1).replace(".0", "")} m`], [g.kind === "arc" || g.jump, `Jumps to ${Math.round(g.kind === "arc" ? g.pierce + g.jump : g.jump)}`], [g.storm, "Lightning"], [g.haunt, "Spirits"], [g.topple, "Topples"], [g.bang, "Bodies burst"], [g.leech, "Heals you"], [g.chill, "Freezes"], [g.fan, "Fires six ways"], [g.blade, "Blades"], [g.split, "Splits"], [g.kind === "shot" && g.pierce, `Goes through ${g.pierce}`],
    [g.kind === "saw" || g.bounce, "Bounces"], [g.home, "Seeks"], [g.tick, "Drops clocks"], [g.thorn, "Thorns"], [g.ret, "Comes back"], [g.luck, "Lucky hits"], [g.spin, "Speeds up"], [g.paint, "Marks them"], [g.glue, "Slows"], [g.yank, "Drags them in"], [g.lift, "Lifts them"], [g.gust, "Blows them back"], [g.honey, "Calls them over"], [g.greed, "Finds scrap"], [g.kind === "lob", "Only knocks up close"], [g.knock >= 1.4, "Shoves back"]];
  return P.filter(([on]) => !!on).map(([, t]) => t);
}
