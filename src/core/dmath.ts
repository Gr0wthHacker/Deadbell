/** Math that gives bit-identical results on every device. Only uses + - * / sqrt floor,
 *  which IEEE 754 defines exactly; Math.sin, Math.pow and friends may differ between engines. */
export const TAU = 6.283185307179586;
export const PI = 3.141592653589793;

export function dsin(a: number): number {
  a = a - TAU * Math.floor(a / TAU + 0.5); // to [-pi, pi]
  if (a > PI / 2) a = PI - a;
  else if (a < -PI / 2) a = -PI - a;
  const x = a * a;
  return a * (1 + x * (-0.16666666666666666 + x * (0.008333333333333333 + x * (-0.0001984126984126984 + x * (0.0000027557319223985893 - x * 2.505210838544172e-8)))));
}
export function dcos(a: number): number {
  return dsin(a + PI / 2);
}
export function datan2(y: number, x: number): number {
  const ax = x < 0 ? -x : x, ay = y < 0 ? -y : y;
  if (ax === 0 && ay === 0) return 0;
  const swap = ay > ax;
  const t = swap ? ax / ay : ay / ax;
  const s = t * t;
  let r = t * (0.9998660 + s * (-0.3302995 + s * (0.1801410 + s * (-0.0851330 + s * 0.0208351))));
  if (swap) r = PI / 2 - r;
  if (x < 0) r = PI - r;
  return y < 0 ? -r : r;
}
export function len(x: number, y: number): number {
  return Math.sqrt(x * x + y * y);
}
export function angDiff(a: number, b: number): number {
  let d = b - a;
  d -= TAU * Math.floor(d / TAU + 0.5);
  return d;
}
export function clamp(v: number, a: number, b: number): number {
  return v < a ? a : v > b ? b : v;
}
/** Base to a whole-number power. */
export function ipow(b: number, n: number): number {
  let r = 1;
  for (let i = 0; i < n; i++) r *= b;
  return r;
}
