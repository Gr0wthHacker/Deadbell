/** What a gun is worth next to another one. One place for it, so the card on the ground, the bag, the bench and the trader all say the same.
 *  The two damage numbers are fitted to what guns really do in the simulation: twelve seconds against one tough foe, and against sixteen walking in. See tests/compare.test.ts. */
import type { WeaponId } from "./data";
import { isArm, type ArmKind, type Gun } from "./parts";

export type StatId = "damage" | "crowd" | "reach" | "quiet" | "reload";
export interface Rating { /** damage a second to one foe, reloads counted */ damage: number; /** the same to a whole crowd */ crowd: number; /** m */ reach: number; /** how far it is heard, m */ noise: number; /** s */ reload: number; mag: number; /** what it is worth beside damage: pushing back, freezing, stopping blows. On the scale of might() */ hold: number; /** and what a minute in a crowd says of its kind that no sum of damage does: reach, a machine that works alone, having to come close */ worth: number }
export type Word = "Better" | "Worse" | "About even" | "Different";
export interface Verdict { word: Word; /** why, in a few words */ why: string }
const cache = new WeakMap<Gun, Rating>(), sat = (x: number, most: number) => (x * most) / (x + most);

/** What the later kinds of gun do with a point of damage a second, on one foe and on a crowd, and how many one shot catches in a crowd. Measured with tools/fitpairs.ts */
const ARMS: Record<ArmKind, [one: number, many: number, n: number]> = { sweep: [0.95, 4.9, 4.5], bash: [1.6, 5.4, 4], spray: [0.86, 2.7, 3], wire: [0.75, 4.5, 3.5], sentry: [1, 1.2, 1], hook: [1.3, 2.3, 2], tune: [2.45, 11, 5], roll: [1.7, 6, 4], tar: [2, 16, 4], birds: [2.8, 2.7, 1], drive: [1.4, 2.1, 2.5] };
/** worth beside damage */
const HOLD: Partial<Record<string, number>> = { hose: 0.4, tramdoor: 0.35, icebox: 0.2, wiregun: 0.12 };
/** What a minute in a crowd says of each gun beside its damage, on the scale of might(): reach, quiet, a machine that works alone, having to come close or stand still. Measured with tools/builds.ts */
const WORTH: Partial<Record<WeaponId, number>> = { nailer: 0.31, crossbow: -0.04, repeater: -0.03, scattergun: 0.11, burner: -0.71, arcrod: -0.19, sawcaster: -0.50, thumper: -0.88, whip: -0.61, tramdoor: -0.88, icebox: -0.31, wiregun: -0.07, treadle: -0.45, harpoon: -0.52, hose: -0.41, gramophone: -0.68, kegler: -0.83, tarpot: -0.43, flock: 0.20, spiker: -1.00 };
/** the same for two guns in one: as the body, and as what is joined to it */
const PAIRED: Partial<Record<WeaponId, [number, number]>> = { nailer: [-0.36, -0.01], crossbow: [-0.30, -0.00], repeater: [-0.20, -0.08], scattergun: [-0.60, 0.04], burner: [0.11, -0.36], arcrod: [0.03, -0.03], sawcaster: [-0.14, -0.14], thumper: [0.01, -0.31], whip: [-0.05, -0.20], tramdoor: [-0.23, -0.09], icebox: [-0.15, -0.11], wiregun: [-0.36, 0.03], treadle: [0.73, -0.25], harpoon: [-0.10, -0.09], hose: [-0.23, -0.07], gramophone: [0.06, -0.57], kegler: [-0.25, -0.21], tarpot: [-0.25, -0.06], flock: [-0.14, 0.02], spiker: [0.07, -0.42] };
const worthOf = (g: Gun) => { const id = g.id, m = g.mate; return m ? (WORTH[id] ?? 0) + (PAIRED[id]?.[0] ?? 0) + (PAIRED[m]?.[1] ?? 0) : WORTH[id] ?? 0; };
const holdOf = (g: Gun) => (HOLD[g.id] ?? 0) + (g.guard && g.kind !== "bash" ? 0.08 : 0) + (g.chill ? Math.min(0.1, g.chill * 0.04) : 0);
/** what a second gun of the later kinds adds beside the shots: to one, and to a crowd */
function beside(g: Gun, sps: number, hits: number): [number, number] {
  const full = Math.min(60, g.dmg * g.pellets), k = (x: number, one: number, many: number) => { a += x * one; b += x * many; }; let a = 0, b = 0;
  if (g.lash) k(Math.min(1.4, sps / g.lash) * Math.max(16, full * 0.6), 0.4, 2.6); if (g.ball) k(Math.min(0.9, sps / g.ball) * Math.max(22, full * 0.9), 0.6, 3); if (g.bird) k(Math.min(1.1, sps / g.bird) * Math.max(13, full * 0.4), 1.6, 1.8);
  if (g.snare) k(Math.min(0.6, hits / g.snare) * Math.max(18, Math.min(50, g.dmg)), 0.7, 3); if (g.tarry) k(Math.min(0.5, hits / g.tarry) * Math.max(8, g.dmg * 0.3), 2.5, 12); if (g.aside) k(Math.min(5, sps) * g.dmg * Math.min(3, g.pellets) * g.aside, 0, 1); if (g.slam && g.kind !== "bash") k(Math.min(60, Math.max(12, g.dmg)) * Math.min(3, hits) * g.slam, 0.05, 0.5);
  return [a, b];
}
/** the later kinds */
function rateArm(g: Gun): Rating {
  // a swing that would fell them twice over still fells them once
  const most = (x: number) => (g.kind === "sweep" || g.kind === "bash" || g.kind === "tune" ? x * Math.min(1, (190 / Math.max(1, x)) ** 0.35) : x);
  const [one, many, n] = ARMS[g.kind as ArmKind], hard = 1 + g.luck * 2, soft = g.paint ? 1.25 : 1, spin = 1 + g.spin * 0.6, machine = g.kind === "sentry", slow = g.kind === "drive" ? 0.8 : 1;
  const sps = machine ? g.rate * spin * 1.7 : (g.mag / (g.mag / (g.rate * spin) + g.reload)) * slow, whole = g.kind === "roll" || g.kind === "birds" || g.kind === "spray" || g.kind === "tar" || g.kind === "drive", p = whole ? g.pellets : 1 + sat(g.pellets - 1, 5) * (machine ? 0.5 : 0.75);
  const plus = g.kind === "sweep" || g.kind === "spray" || g.kind === "tune" || g.kind === "bash" ? 1 + sat(g.pierce, 4) * 0.08 : 1, dps = g.dmg * (machine && g.mate ? 0.55 : 1) * p * sps * hard * soft * plus * (1 + g.grow * 0.5) * (1 + g.still * (g.kind === "drive" ? 0.9 : 0.3)), wide = Math.sqrt(g.range / RANGE[g.kind as ArmKind]);
  const more = g.kind === "birds" ? 1 + sat(g.pierce, 3) * 0.3 : g.kind === "wire" || g.kind === "hook" || g.kind === "sentry" ? 1 + sat(Math.max(0, g.pierce - (g.kind === "hook" ? 2 : 0)), 4) * 0.12 : 1, back = g.ret ? (g.kind === "sweep" || g.kind === "bash" ? 1.3 : g.kind === "roll" || g.kind === "spray" ? 1.2 : 1.1) : 1;
  const a = dps * one * back * (machine && g.knock > 0.9 ? 0.5 : 1), b = most(dps * many * more * back * wide * (1 - g.grow * 0.2)), hits1 = Math.min(6, sps * (machine ? 1 : 1)), hitsN = Math.min(9, sps * n), per = g.kind === "spray" ? 0.5 : 1; // a spray carries its extras on every fifth drop, a little stronger
  const burn = g.burn ? Math.min(1, g.burn * hits1 * 0.9) * (g.hot || 13) * soft : 0, blade = (g.blade ? Math.min(2, (machine ? 0.9 : sps) / g.blade) : 0) * Math.max(20, Math.min(60, g.dmg * g.pellets) * 0.8), spare = g.bounce && g.kind !== "roll" && g.kind !== "wire" ? Math.min(1.1, machine ? (g.rate * 1.7) / 12 : sps / Math.max(2, 5 - g.bounce)) * Math.max(16, Math.min(80, g.dmg * 0.8)) : 0;
  const fan = g.fan ? Math.min(1, (machine ? 0.9 : sps) / g.fan) * Math.max(9, g.dmg * 0.6) : 0, bolts = g.storm ? Math.min(0.38, (hitsN + 1) / g.storm) * 70 : 0, clock = g.tick ? Math.min(0.36, (hitsN + 1) / g.tick) * 60 : 0, pop = a * (g.pop ? g.popK : 0) * per, [s1, sN] = beside(g, machine ? 0.9 : sps, hitsN), drop = Math.min(2.4, 0.35 + b / 90);
  const damage = a + pop * (machine || g.kind === "tune" ? 0.2 : 0.7) + burn + blade * 0.5 + spare * 0.7 + bolts * 0.4 + clock * 0.4 + s1;
  const crowd = b * (1 + g.home * 0.5) + (g.jump ? b * sat(g.jump, 5) * g.jumpK * 0.68 * per : 0) + (g.pop ? b * g.popK * (0.4 + g.pop * 0.55) * per : 0) + (g.split ? dps * g.split * 0.4 : 0) + burn * Math.min(4, 1.2 + n * 0.5) + blade * 1.6 + spare * 2.2 + fan * 5 + bolts * 1.6 + clock * 2.2 + sN + (g.kind === "roll" ? b * sat(g.bounce, 4) * 0.12 : 0) + drop * (g.bang ? 42 * g.bang : 0) + drop * (g.haunt * 45 + g.topple * 70) + (g.thorn ? 60 : 0);
  return { damage, crowd, reach: g.range, noise: g.noise, reload: g.reload, mag: g.mag, hold: holdOf(g), worth: worthOf(g) };
}
const RANGE: Record<ArmKind, number> = { sweep: 3.6, bash: 2.6, spray: 7.5, wire: 10, sentry: 9, hook: 14, tune: 8, roll: 18, tar: 11, birds: 13, drive: 20 };

export function rate(g: Gun): Rating {
  const old = cache.get(g); if (old) return old; if (isArm(g)) { const r = rateArm(g); cache.set(g, r); return r; }
  // shots a second with the reload in it, and the share of a fan of pellets that finds one body
  const spin = 1 + g.spin * 0.8, sps = g.mag / (g.mag / (g.rate * spin) + g.reload), wide = g.pellets > 1 ? Math.min(1, 0.045 / Math.max(0.01, g.spread)) : 1, body = 1 + (g.pellets - 1) * wide;
  const lob = g.kind === "lob", saw = g.kind === "saw", flame = g.kind === "flame", arc = g.kind === "arc", hard = 1 + g.luck * 2, soft = g.paint ? 1.25 : 1, hits = sps * body, shot = g.dmg * hits * hard * soft;
  // fire burns on by itself, so a faster gun does not make it hotter
  const lit = flame ? 6 : 0, burn = g.burn ? Math.min(1, g.burn * hits * 0.9) * (g.hot || 13) * soft : 0, blade = g.blade ? Math.min(2, sps / g.blade) * Math.max(20, Math.min(60, g.dmg * g.pellets) * 0.8) : 0;
  const fan = g.fan ? Math.min(1, sps / g.fan) * Math.max(9, g.dmg * 0.6) : 0, bolts = g.storm ? Math.min(0.38, (hits + 1.5) / g.storm) * 70 : 0, clock = g.tick ? Math.min(0.36, (hits + 1) / g.tick) * 60 : 0, pop = shot * (g.pop ? g.popK : 0), split = g.split ? g.split * 0.5 : 0;
  const [s1, sN] = beside(g, sps, hits), held = (1 + g.grow * 0.5) * (1 + g.still * 0.3), damage = (saw ? shot * 2 : shot) * held * (g.ret && !lob && !arc ? 1.35 : 1) + pop + burn + lit + blade * 0.5 + bolts * 0.4 + clock * 0.4 + s1;
  // through them, out in a fan, off the walls, on to the next one, and what goes off around it
  const through = saw || flame || arc ? 0 : sat(g.pierce, 4) * 0.42, spray = g.pellets > 1 ? (g.pellets / body - 1) * 0.75 : 0, wall = g.bounce && !lob ? sat(g.bounce, 5) * 0.12 : 0, on = arc ? sat(g.pierce + g.bounce + g.split, 9) * 0.75 : 0, jump = g.jump ? sat(g.jump, 5) * g.jumpK * 1.05 : 0;
  // a hit far beyond what one of a crowd can take is wasted on it
  const waste = Math.min(1, Math.sqrt(80 / Math.max(1, g.dmg)));
  const mass = (saw ? shot * 6.4 : flame ? shot * 4.6 : lob ? shot * (2 + (g.blast ?? 0) * 1.1) : shot * (1 + through + spray + wall)) + shot * (on + jump + split * 0.8) + pop * (0.6 + g.pop * 0.9);
  const drop = Math.min(2.2, 0.35 + shot / 70), crowd = sN + mass * held * (lob ? 1 : waste) * (1 + g.home * 0.5) * (g.ret && !lob && !arc ? 1.3 : 1) + burn * 2 + lit * 6 + blade * 1.6 + fan * 5 + bolts * 1.6 + clock * 2.2 + drop * (g.bang ? 42 * g.bang : 0) + drop * (g.haunt * 45 + g.topple * 70) + (g.thorn ? 60 : 0);
  const r = { damage, crowd, reach: g.range, noise: g.noise, reload: g.reload, mag: g.mag, hold: holdOf(g), worth: worthOf(g) }; cache.set(g, r); return r;
}
/** one number for how strong it is, on a log scale: a crowd counts for more, for that is what the street sends */
export const might = (g: Gun): number => { const r = rate(g); return 0.4 * Math.log(r.damage) + 0.6 * Math.log(r.crowd) + r.hold + r.worth; };
/** the gun a new one should take the place of: strength first, then reach and quiet. The first of two that are the same */
export function weakest(guns: readonly Gun[]): number { const v = guns.map((g) => might(g) + 0.15 * Math.log(g.range) - 0.12 * Math.log(g.noise)); let i = 0; v.forEach((x, n) => { if (x < v[i] - 1e-9) i = n; }); return i; }

const EVEN = 0.18, FAR = 0.7, big = (t: string) => t[0].toUpperCase() + t.slice(1);
/** The new gun next to the one it would replace. Different: it wins on one thing and loses on another in a way that shows in play. Turned round, Better reads Worse. */
export function verdict(a: Gun, b: Gun): Verdict {
  const x = rate(a), y = rate(b), one = Math.log(x.damage / y.damage), many = Math.log(x.crowd / y.crowd), m = 0.4 * one + 0.6 * many + x.hold - y.hold + x.worth - y.worth, pro: string[] = [], con: string[] = [];
  if (one * many < 0 && Math.min(Math.abs(one), Math.abs(many)) > 0.3) { pro.push(many > 0 ? "better on crowds" : "better one on one"); con.push(many > 0 ? "weaker one on one" : "weaker on crowds"); }
  // much the same damage, and yet one keeps its owner alive longer: a machine that works alone, or a gun that wants you close
  else if (Math.abs(m) > EVEN && (m > 0 ? Math.max(one, many) < EVEN : Math.min(one, many) > -EVEN)) (m > 0 ? pro : con).push(m > 0 ? "easier to stay alive with" : x.reach < y.reach * 0.75 ? "keeps you close to them" : "harder to stay alive with");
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
  const r = rate(g), k = r.crowd / r.damage, where = g.kind === "sentry" ? "" : r.reach <= 9 ? "up close" : r.reach >= 13 ? "from afar" : "", s = k >= 2.2 ? "Good against crowds" : k <= 1.35 ? "Best on one at a time" : "Good all round";
  return `${s}${where ? (k >= 2.2 ? " " : ", ") + where : ""}${r.noise <= 5.5 ? ". Hardly heard" : r.noise >= 18 ? ". Wakes the street" : ""}${r.hold >= 0.3 ? ". Keeps them off you" : ""}`;
}
/** what of its own can still hurt whoever fires it, or nothing. A charge never goes off that close, and small pops never hurt */
export const hurts = (g: Gun): string => (g.tick ? "Blast can hurt you" : g.stove || (g.kind === "tar" && g.burn) ? "Fire can hurt you" : "");
/** how wide it blows up, m to every side */
export const blastOf = (g: Gun): number => (g.kind === "lob" ? g.blast ?? 0 : g.pop);
/** what is special about each later kind */
const KNACK: Record<ArmKind, (g: Gun) => string[]> = { sweep: () => ["Trips them"], bash: () => ["Stops blows from the front", "Slams them into things"], spray: (g) => (g.id === "hose" ? ["Washes them back", "Wets them"] : ["Freezes them solid"]), wire: (g) => [`A wire catches ${5 + Math.min(4, g.pierce)}`], sentry: () => ["Works on its own"], hook: () => ["Reels them in"], tune: () => ["Builds up"], roll: () => ["Rolls through a row"], tar: (g) => (g.burn ? ["Slows"] : ["Slows", "Burns once lit"]), birds: () => ["Birds pick their own fights"], drive: () => ["Winds up while you stand", "Goes through everyone"] };
/** what it does besides hitting, the strongest first. Two or three words each */
export function powers(g: Gun): string[] {
  const P: [unknown, string][] = [[hurts(g), hurts(g)], ...(isArm(g) ? KNACK[g.kind as ArmKind](g).map((t): [unknown, string] => [1, t]) : []), [g.guard && g.kind !== "bash", "Stops some blows"], [g.ball, "Rolls balls"], [g.bird, "Lets birds go"], [g.snare, "Strings wires"], [g.aside, "Hits a second one"], [g.lash, "Lashes close ones"], [g.tarry, "Drips tar"], [g.grow, "Builds up"], [g.still, "Harder from a standstill"], [g.soak, "Wets them"], [g.slam && g.kind !== "bash", "Slams them into things"], [g.kind === "flame" || g.burn, "Burns"], [blastOf(g), `Blast ${blastOf(g).toFixed(1).replace(".0", "")} m`], [g.kind === "arc" || g.jump, `Jumps to ${Math.round(g.kind === "arc" ? g.pierce + g.jump : g.jump)}`], [g.storm, "Lightning"], [g.haunt, "Spirits"], [g.topple, "Topples"], [g.bang, "Bodies burst"], [g.leech, "Heals you"], [g.chill, "Freezes"], [g.fan, "Fires six ways"], [g.blade, "Blades"], [g.split, "Splits"], [g.kind === "shot" && g.pierce, `Goes through ${g.pierce}`],
    [g.kind === "saw" || g.bounce, "Bounces"], [g.home, "Seeks"], [g.tick, "Drops clocks"], [g.thorn, "Thorns"], [g.ret, "Comes back"], [g.luck, "Lucky hits"], [g.spin, "Speeds up"], [g.paint, "Marks them"], [g.glue, "Slows"], [g.yank, "Drags them in"], [g.lift, "Lifts them"], [g.gust, "Blows them back"], [g.honey, "Calls them over"], [g.greed, "Finds scrap"], [g.kind === "lob", "Only knocks up close"], [g.knock >= 1.4, "Shoves back"]];
  return [...new Set(P.filter(([on]) => !!on).map(([, t]) => t))];
}
