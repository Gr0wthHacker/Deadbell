/** How the later ones move: what each adds to, or puts in place of, the common clips. Bones by number as in anim.ts. */
import type { ClipName } from "./anim";
interface P { r: Float32Array; ox: number; oy: number; oz: number; clear(): void; a(b: number, x: number, y?: number, z?: number): void }
export interface Tools { stance: (k?: number) => void; legs: (u: number, amp: number, knee: number, crouch: number) => void; ease: (t: number) => number; bump: (t: number, a: number, b: number, c: number) => number; key: (t: number, ks: [number, number][]) => number }
export type Act = (p: P, c: ClipName, u: number, hip: number, t: Tools) => void;
const HIPS = 0, SPINE = 1, CHEST = 2, NECK = 3, HEAD = 4, ARML = 5, FOREL = 6, HANDL = 7, ARMR = 8, FORER = 9, HANDR = 10, THIGHL = 11, SHINL = 12, FOOTL = 13, THIGHR = 14, SHINR = 15, FOOTR = 16, TAU = Math.PI * 2, sin = Math.sin, cos = Math.cos;
const zero = (p: P, ...b: number[]) => { for (const i of b) p.r[i * 3] = p.r[i * 3 + 1] = p.r[i * 3 + 2] = 0; };

/** set hard: the neck does not turn, the whole body rocks from foot to foot, both hands held out as if still dripping */
const waxer: Act = (p, c, u, hip) => {
  const w = TAU * u; if (c === "walk" || c === "rush") { p.a(HIPS, 0, sin(w) * 0.1, cos(w) * 0.05); p.a(HEAD, 0.05, -sin(w) * 0.05); p.a(HANDL, 0.35); p.a(HANDR, 0.35); }
  if (c === "strike") { const k = sin(Math.PI * Math.min(1, u * 1.3)); p.a(ARML, -0.7 * k, 0, 0.1); p.a(FOREL, 0.3 * k); } // both hands come down at once
};
/** on parade: knees high, chest out, the bell swinging against it */
const wether: Act = (p, c, u, hip, t) => {
  const w = TAU * u; if (c === "walk") { const l = Math.max(0, cos(w)), r = Math.max(0, -cos(w)); p.a(THIGHL, -0.4 * l); p.a(THIGHR, -0.4 * r); p.a(SHINL, 0.3 * l); p.a(SHINR, 0.3 * r); p.a(ARMR, -0.35 * sin(w)); p.a(ARML, 0.35 * sin(w)); p.a(CHEST, 0, 0, sin(w) * 0.05); }
  if (c === "idle") { p.a(CHEST, -0.03, sin(w) * 0.12); p.a(HEAD, 0, sin(w - 0.8) * 0.3); }
  if (c === "scream") { const k = t.key(u, [[0, 0], [0.2, 1], [0.85, 1], [1, 0]]); p.a(ARMR, -2.2 * k, 0, 0.3 * k); p.a(CHEST, 0, sin(u * 40) * 0.14 * k); }
  if (c === "windup") { p.a(HEAD, 0.35 * t.ease(u / 0.8)); } if (c === "strike") p.a(SPINE, 0.2 * t.bump(u, 0, 0.35, 0.9)); // it butts
};
/** leans away from what it pulls. Winding up it whirls the hook over its head, then lets fly and hauls hand over hand */
const tether: Act = (p, c, u, hip, t) => {
  const w = TAU * u, brace = (k: number) => { p.a(THIGHL, -0.55 * k, 0.1, 0.05); p.a(SHINL, 0.22 * k); p.a(FOOTL, 0.3 * k); p.a(THIGHR, 0.1 * k, -0.3 * k, -0.12 * k); p.a(SHINR, 0.62 * k); p.a(FOOTR, -0.5 * k); };
  if (c === "idle") { p.a(SPINE, -0.16); p.a(CHEST, -0.08); p.a(HEAD, 0.14); p.a(HANDR, 0, 0, sin(w * 2) * 0.35); }
  if (c === "windup") { p.clear(); t.stance(0.6); const k = t.ease(u / 0.25), a = u * TAU * 2.5; p.a(SPINE, -0.24 * k, 0.1 * k); p.a(CHEST, -0.2 * k, -0.3 * k); p.a(HEAD, 0.3 * k, 0.2 * k); p.a(ARMR, (-2.75 + 0.3 * cos(a)) * k, 0, 0.32 * sin(a) * k); p.a(FORER, (-0.35 + 0.35 * cos(a + 0.7)) * k, 0, 0.4 * sin(a + 0.7) * k); p.a(HANDR, 0.5 * cos(a + 1.4) * k, 0, 0.7 * sin(a + 1.4) * k); p.a(ARML, -1.1 * k, 0, 0.1); p.a(FOREL, -0.15 * k); brace(0.6 * k); }
  if (c === "strike") { p.clear(); t.stance(0.6); const k = t.key(u, [[0, -0.6], [0.3, 1], [0.7, 0.9], [1, 0]]), g = Math.max(0, k); p.a(SPINE, 0.4 * k, 0.15 * k); p.a(CHEST, 0.3 * k, 0.5 * k); p.a(HEAD, -0.5 * g, -0.4 * k); p.a(ARMR, k < 0 ? 2.6 * k - 0.4 : -1.75 * g - 0.4 * (1 - g), 0, 0.1); p.a(FORER, 0.2 * g); p.a(ARML, 0.5 * g, 0, 0.3 * g); p.a(THIGHR, -0.75 * g); p.a(SHINR, 0.6 * g); p.a(THIGHL, 0.4 * g); p.a(SHINL, 0.15 * g); p.a(FOOTL, -0.4 * g); p.oz = 0.14 * k * hip; }
  if (c === "haul") { // two pulls a cycle, one with each hand
    p.clear(); t.stance(0.5); const a = 0.5 + 0.5 * sin(w), b = 1 - a, j = Math.abs(cos(w)); brace(1); p.a(HIPS, -0.18); p.a(SPINE, -0.34 - 0.08 * j, (a - b) * 0.16); p.a(CHEST, -0.2, (a - b) * 0.3); p.a(NECK, 0.18); p.a(HEAD, 0.34, (b - a) * 0.3); p.a(ARML, -0.72 + 0.85 * a, 0, -0.14); p.a(FOREL, -0.1 - 1.35 * a); p.a(ARMR, -0.72 + 0.85 * b, 0, 0.14); p.a(FORER, -0.1 - 1.35 * b); p.a(HANDL, 0.3); p.a(HANDR, 0.3); p.oz = -0.13 * hip; p.oy -= 0.05 * hip;
  }
};
/** a full boiler on short legs: rocks, keeps its arms clear of the hot side, and near the end cannot hold itself still */
const kettle: Act = (p, c, u, hip, t) => {
  const w = TAU * u; if (c === "walk" || c === "rush") { p.a(CHEST, 0.03 * sin(2 * w), 0, -cos(w) * 0.05); p.a(HEAD, 0, 0, cos(w) * 0.12); }
  if (c === "boil") { p.clear(); t.stance(0.4); const q = sin(w * 2), r = sin(w * 3 + 1); p.a(THIGHL, -0.42, 0.35, 0.16); p.a(THIGHR, -0.42, -0.35, -0.16); p.a(SHINL, 0.75); p.a(SHINR, 0.75); p.a(FOOTL, -0.33); p.a(FOOTR, -0.33); p.a(SPINE, -0.12 + r * 0.05, q * 0.09, r * 0.07); p.a(CHEST, -0.1 + q * 0.05, 0, q * 0.06); p.a(HEAD, -0.45 + r * 0.16, q * 0.3); p.a(ARML, 0.2 + r * 0.16, 0, 0.75 + q * 0.16); p.a(ARMR, 0.2 - q * 0.16, 0, -0.75 + r * 0.16); p.a(FOREL, -0.5 + q * 0.25); p.a(FORER, -0.5 + r * 0.25); p.ox = q * 0.02; }
  if (c === "windup") p.a(HEAD, -0.3 * t.ease(u)); if (c === "strike") { p.a(SPINE, 0.12 * t.bump(u, 0, 0.35, 0.9)); p.a(ARML, -0.6 * t.bump(u, 0, 0.35, 0.9)); }
};
/** from the hips up a man folded over to look for you, from the hips down two poles. To hit, it lifts one and drives it down */
const stilt: Act = (p, c, u, hip, t) => {
  const w = TAU * u; if (c === "walk" || c === "rush") { p.a(SPINE, 0, 0, sin(w) * 0.04); p.a(ARML, -sin(w) * 0.25, 0, 0.22 + 0.12 * cos(w)); p.a(ARMR, sin(w) * 0.25, 0, -0.22 + 0.12 * cos(w)); p.a(HEAD, 0, sin(w * 0.5) * 0.1); }
  if (c === "idle") { p.a(THIGHL, 0, 0, 0.05 + 0.03 * sin(w)); p.a(THIGHR, 0, 0, -0.05 + 0.03 * sin(w)); p.a(ARML, 0, 0, 0.15 + 0.15 * sin(w - 1)); p.a(ARMR, 0, 0, -0.15 + 0.15 * sin(w - 1)); }
  if (c === "over") { // a heron's step, thigh to the chest, arms out like a rope walker
    p.clear(); t.stance(0.5); for (const i of [0, 1]) { const q = w + i * Math.PI, l = Math.max(0, cos(q)), s = sin(q), T = i ? THIGHR : THIGHL, K = i ? SHINR : SHINL, F = i ? FOOTR : FOOTL; p.a(T, -s * 0.42 - 1.05 * l * l - 0.06, 0, (i ? -1 : 1) * 0.05); p.a(K, 1.35 * l * l + 0.1); p.a(F, -0.2 * l); }
    p.a(SPINE, 0.12, 0, cos(w) * 0.07); p.a(HEAD, 0.25); p.a(ARML, -0.1, 0, 1.0 + 0.25 * cos(w)); p.a(ARMR, -0.1, 0, -1.0 + 0.25 * cos(w)); p.a(FOREL, 0.2); p.a(FORER, 0.2); p.ox = cos(w) * 0.02 * hip;
  }
  if (c === "windup" || c === "strike") { p.clear(); t.stance(); const k = c === "windup" ? t.ease(u / 0.8) : 0, d = c === "strike" ? t.key(u, [[0, 1], [0.24, 0], [0.7, 0], [1, 0]]) : k, st = c === "strike" ? t.bump(u, 0.05, 0.28, 1) : 0; p.a(THIGHR, -1.25 * d - 0.42 * st); p.a(SHINR, 1.15 * d + 0.06); p.a(THIGHL, 0.12 * d + 0.22 * st); p.a(SPINE, -0.3 * d + 0.42 * st); p.a(CHEST, -0.1 * d + 0.25 * st); p.a(HEAD, 0.2 * d - 0.35 * st); p.a(ARML, -0.4 * d + 0.4 * st, 0, 0.95 * d + 0.35 * st); p.a(ARMR, -0.4 * d + 0.4 * st, 0, -0.95 * d - 0.35 * st); p.oz = (-0.02 * d + 0.12 * st) * hip; }
  if (c === "sway" || c === "stagger") { p.a(THIGHL, 0, 0, 0.1); p.a(THIGHR, 0, 0, -0.1); p.a(ARML, 0, 0, 0.5); p.a(ARMR, 0, 0, -0.5); }
};
/** two people who want to go two ways, held by thread */
const halves: Act = (p, c, u, hip, t) => {
  const w = TAU * u, q = sin(w * 2 + 0.6); if (c === "walk" || c === "rush") { p.a(SPINE, 0, q * 0.12, sin(w) * 0.12); p.a(CHEST, 0.06 * q, -q * 0.16, sin(w + 0.7) * 0.1); p.a(HEAD, 0, q * 0.25, -sin(w) * 0.18); p.a(ARML, -0.2 * q, 0, 0.3); p.a(ARMR, 0.25 * q, 0, -0.05); }
  if (c === "idle") { p.a(SPINE, 0, 0, sin(w) * 0.08); p.a(HEAD, 0, sin(w * 2) * 0.3, sin(w) * 0.12); p.a(ARML, 0, 0, 0.25 + 0.2 * sin(w)); }
  if (c === "strike") { const k = t.bump(u, 0, 0.35, 0.9); p.a(ARML, -0.8 * k, 0, 0.2 * k); p.a(FOREL, 0.3 * k); }
};
/** one arm, one leg: it hops, and throws the arm about to stay up. side 1 is the left */
const half = (side: 1 | -1): Act => (p, c, u, hip, t) => {
  const w = TAU * u, A = side > 0 ? ARML : ARMR, FA = side > 0 ? FOREL : FORER, B = side > 0 ? ARMR : ARML, FB = side > 0 ? FORER : FOREL, leg = (th: number, kn: number, ft: number, z = 0) => { zero(p, THIGHL, SHINL, FOOTL, THIGHR, SHINR, FOOTR); for (const [T, K, F] of [[THIGHL, SHINL, FOOTL], [THIGHR, SHINR, FOOTR]]) { p.a(T, th, 0, z * side); p.a(K, kn); p.a(F, ft); } };
  p.a(HEAD, 0, 0, side * 0.18);
  if (c === "walk" || c === "rush") { const q = cos(2 * w), g = 0.5 + 0.5 * q, sw = sin(2 * w), R = c === "rush" ? 1.35 : 1; leg((-0.15 - 0.34 * g - 0.3 * sw) * R, (0.2 + 0.75 * g) * R, -0.3 * g + 0.1); p.oy = 0; p.ox = 0; zero(p, HIPS); p.a(HIPS, 0, 0, side * (0.1 + 0.07 * sw)); p.a(SPINE, 0.2 + 0.18 * g, 0, side * 0.12 * sw); p.a(A, -0.75 - 0.55 * sw, 0, side * (0.75 + 0.35 * q)); p.a(FA, -0.25); }
  if (c === "idle" || c === "sway") { leg(-0.16, 0.26 + 0.1 * sin(w * 2), -0.1); p.a(HIPS, 0, 0, side * 0.08 + sin(w * 2) * 0.05); p.a(A, 0, 0, side * (0.6 + 0.3 * sin(w * 2))); }
  if (c === "windup" || c === "strike") { const i = B * 3, j = A * 3, a = FB * 3, b = FA * 3; p.r[j] = p.r[i]; p.r[j + 1] = -p.r[i + 1]; p.r[j + 2] = -p.r[i + 2]; p.r[b] = p.r[a]; leg(c === "windup" ? -0.45 * t.ease(u / 0.8) : -0.1, c === "windup" ? 0.8 * t.ease(u / 0.8) : 0.15, 0); if (c === "strike") p.a(SPINE, 0.22 * t.bump(u, 0, 0.35, 0.9)); }
  if (c === "stagger") { const k = 1 - t.ease(u); leg(-0.7 * k, 1.25 * k, -0.4 * k); p.a(HIPS, 0, 0, side * 0.55 * k); p.a(A, -0.8 * k, 0, side * 1.1 * k); } // torn free, half down, gets its foot under it
};
/** slides rather than walks, the brass that hangs for a head nodding a little ahead of it. It lifts the big cone over a light, and lowers it */
const snuffer: Act = (p, c, u, hip, t) => {
  const w = TAU * u; if (c === "walk") { p.a(ARML, sin(w) * 0.12, 0, 0.1); p.a(HANDL, sin(w * 2) * 0.3); p.a(ARMR, 0.1 + sin(w - 0.6) * 0.1); }
  if (c === "rush") { p.a(SPINE, 0.34); p.a(CHEST, 0.18); p.a(HEAD, -0.42); zero(p, ARML, ARMR); p.a(ARML, 0.75 + sin(w) * 0.1, 0, 0.34); p.a(ARMR, 0.85 - sin(w) * 0.1, 0, -0.3); }
  if (c === "snuff") { p.clear(); t.stance(0.5); const k = t.key(u, [[0, 0], [0.3, 1], [0.62, 1], [0.82, 0.82], [1, 0.8]]), d = t.bump(u, 0.55, 0.85, 1.6); p.a(SPINE, -0.12 * k); p.a(CHEST, -0.16 * k, 0.25 * k); p.a(NECK, -0.2 * k); p.a(HEAD, -0.35 * k); p.a(ARMR, -2.6 * k + 0.35 * d, 0, 0.12 * k); p.a(FORER, -0.05 - 0.4 * d); p.a(HANDR, 0.9 * d); p.a(ARML, -0.5 * k, 0, 0.35 * k); p.a(FOREL, -0.9 * k); p.a(THIGHL, -0.2 * k); p.a(SHINL, 0.15 * k); p.a(THIGHR, 0.14 * k); p.a(FOOTL, 0.12 * k); p.a(FOOTR, 0.2 * k); }
  if (c === "windup") { const k = t.ease(u / 0.8); p.a(ARMR, -0.9 * k); p.a(HEAD, 0.2 * k); }
};
/** wings on the arms and forearms, two small ones on the legs: each circles, and beats its one free wing */
export function moth(p: P, c: ClipName, u: number) {
  const w = TAU * u, fast = c === "rush" || c === "strike", loop = c === "idle" || c === "walk" || c === "rush", n = c === "rush" ? 4 : c === "walk" ? 6 : 8, f = c === "fall" ? 0.3 + 0.7 * Math.max(0, 1 - u * 1.6) : 1, b = sin(w * n), l = sin(w * n - 0.7), up = 0.28;
  if (!loop && c !== "fall") { const q = sin(u * 40); p.a(ARML, 0, 0, up + q * 0.7); p.a(ARMR, 0, 0, -up - q * 0.7); p.a(FOREL, 0, 0, q * 0.25); p.a(FORER, 0, 0, -q * 0.25); }
  else { p.a(ARML, 0, -0.1, up + b * 0.72 * f); p.a(ARMR, 0, 0.1, -up - b * 0.72 * f); p.a(FOREL, 0, 0, (l - b) * 0.24 * f); p.a(FORER, 0, 0, -(l - b) * 0.24 * f); }
  p.a(HIPS, fast ? 0.32 : -0.12 + sin(w) * 0.12, 0, sin(w * 2 + 1) * 0.16); p.oy = loop ? sin(w) * 0.09 - b * 0.03 : 0; p.ox = loop ? sin(w * 2) * 0.05 : 0;
  const o = loop ? w : 0; p.a(THIGHL, sin(o + 1) * 0.25, o, 0.2 * cos(o)); p.a(THIGHR, sin(o) * 0.25, -o - 0.8, 0.2); p.a(SHINL, 0, 0, sin(w * 9) * 0.9); p.a(SHINR, 0, 0, -sin(w * 10) * 0.9);
  if (c === "windup") { p.oy = 0.16 * u; p.oz = -0.12 * u; p.r[0] -= 0.5 * u; } if (c === "strike") { const k = sin(Math.PI * Math.min(1, u * 1.4)); p.oz = 0.42 * k; p.oy = -0.12 * k; }
  if (c === "fall") { p.oy = -1.08 * Math.min(1, u * 1.25) ** 2; p.r[2] += u * 2.4; p.r[1] += u * 5; }
}
export const LATE_ACT: Record<string, Act> = { waxer, wether, tether, kettle, stilt, halves, half_a: half(1), half_b: half(-1), snuffer };
