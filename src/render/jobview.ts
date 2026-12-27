/** How the five later jobs look in the street: the ring, the lamps, the cart, the trapdoor and its lever, the keepsakes. Rules are in core/jobs.ts. */
import { PIT, REACH, RING } from "../core/jobs";
import type { Sim } from "../core/sim";

interface Bits { d(name: string, cap: number): { add(...a: number[]): void }; G: { add(...a: any[]): void }; /* its shade, where it has one, darkens the hole */ /* the effects of fx.ts */ fx: any; /* seconds */ T: number; low: boolean }
/** Keepsakes: small things worth carrying home. Model, size, height off the floor. */
const KEEP: [string, number, number][] = [["bell_musicbox", 1.5, 0.35], ["radio_set", 0.62, 0.3], ["trophy", 0.5, 0.25], ["bell_hand", 1.5, 0.35]];
const HALF = Math.PI / 2;
const last = new Map<string, number>();
/** true once every so many seconds for each key, for rings and sparks */
function now(o: Bits, key: string, secs: number): boolean { const t = last.get(key) ?? -99; if (o.T >= t && o.T - t < secs) return false; last.set(key, o.T); return true; }

/** Call once a frame, before the moving models and the glows are closed. */
export function drawJob(o: Bits, s: Sim): void {
  const j = s.jb, { G, fx, T } = o, by = (k: string) => s.sites.filter((q) => q.k === k), seen = (q: { x: number; y: number }) => (q.x - s.x) ** 2 + (q.y - s.y) ** 2 < 700;
  if (j.hold) {
    const h = j.hold, q = by("ring")[h.at]; if (!q || q.done || !seen(q)) return; const bad = h.begun && !h.on, col = bad ? 0xff5a3a : h.begun ? 0x7fe08a : 0xffc46a, n = o.low ? 12 : 20, full = (h.kept / h.need) * n;
    for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2 - HALF, on = i < full; G.add(q.x + Math.cos(a) * RING, 0.07, q.y + Math.sin(a) * RING, on ? 0.62 : 0.4, on ? 0xffe0a0 : col, on ? 0.95 : 0.55 + Math.sin(T * 4 + i) * 0.12, true); } // the ring fills like a clock
    G.add(q.x, 0.06, q.y, RING + 1, col, 0.16, true); o.d("bell_siren", 30).add(q.x, 0.05, q.y, T * (h.on ? 1.6 : 0.2), 1.9); G.add(q.x, 0.9, q.y, 0.8, col, h.on ? 0.55 + Math.sin(T * 9) * 0.25 : 0.3);
    if (now(o, "ring", h.on ? 1.5 : 0.8)) fx.ring(q.x, q.y, bad ? RING : 0.4, bad ? RING - 0.6 : RING, col, bad ? 0.5 : 0.9, 0.7, bad ? 0 : 2);
  } else if (j.lamps) by("lamp").forEach((q, i) => {
    const l = j.lamps!; if (!seen(q)) return; // the post and its light are drawn with the other street lamps
    if (!q.done) { G.add(q.x, 0.9, q.y, 0.7, 0xffb03a, 0.35 + Math.sin(T * 5 + i) * 0.22); if (q.p > 0) { G.add(q.x + 0.4, 3.3, q.y, 0.5 + (q.p / q.need) * 0.7, 0xffc478, (q.p / q.need) * (0.6 + Math.random() * 0.4)); if (now(o, "spark", 0.12)) fx.burst(q.x, 1, q.y, 2, 3, 0xffe0a0, { s0: 0.05, up: 1.6, life: 0.3 }); } else if (now(o, "lamp" + i, 1.2)) fx.ring(q.x, q.y, 0, 2.1, 0xffdf9a, 0.95, 0.6, 2); return; }
    const shy = l.shy[i] - s.t; if (shy > 0) { const k = Math.min(1, shy / 2); G.add(q.x, 0.06, q.y, 5.4, 0xffd89a, 0.42 * k, true); G.add(q.x + 0.4, 3.4, q.y, 1.9, 0xfff0c8, 0.8 * k); if (now(o, "lit" + i, 0.9)) fx.ring(q.x, q.y, 3.6, 4.7, 0xffe6b0, 0.8, 0.5 * k); }
    else if (l.bad[i] > 1) { G.add(q.x + 0.4, 3.4, q.y, 1.2, 0xff7a3a, Math.random() * 0.9); if (now(o, "weak" + i, 0.7)) fx.ring(q.x, q.y, 2.2, 1.4, 0xff6a3a, 0.6, 0.7); } // about to go out
    else if (!l.once[i] || s.t > l.cool[i]) G.add(q.x, 0.06, q.y, 2.2, 0xffd89a, s.t > l.cool[i] ? 0.2 : 0.08, true);
  });
  else if (j.cart) {
    const c = j.cart, q = by("cart")[0]; if (!q) return; const jolt = c.roll > 0 ? Math.sin(T * 17) * 0.02 : 0, tilt = c.fix === 1 && !q.done ? 0.17 : jolt; o.d("handcart", 2).add(q.x, 0, q.y, HALF - c.face, 1.15, 0, tilt); o.d("cell", 30).add(q.x, 0.62, q.y, HALF - c.face, 0.8); G.add(q.x, 1, q.y, 1.1, 0x6fd8ff, 0.4);
    if (q.done || !seen(q)) return; const near = (q.x - s.x) ** 2 + (q.y - s.y) ** 2 < REACH * REACH, bad = c.crowd >= 4, col = bad ? 0xff5a3a : c.fix === 1 ? 0xffb03a : near ? 0x7fe08a : 0xffc46a;
    if (now(o, "cart", 1)) fx.ring(q.x, q.y, REACH - 0.25, REACH, col, 0.9, near && !bad ? 0.35 : 0.7); if (c.fix === 1 && near && now(o, "spark", 0.15)) fx.burst(q.x, 0.4, q.y, 2, 3, 0xffd080, { s0: 0.05, up: 1.6, life: 0.3 });
    // the way ahead, as marks on the ground
    for (let i = 0, m = Math.ceil((c.gone + 1.4) / 1.6) * 1.6, k = 1; k < c.at.length && i < (o.low ? 5 : 9); k++) while (c.at[k] >= m && i < 9) { const L = c.at[k] - c.at[k - 1] || 1, f = (m - c.at[k - 1]) / L, a = c.path[k - 1], b = c.path[k]; G.add(a.x + (b.x - a.x) * f, 0.07, a.y + (b.y - a.y) * f, 0.3, 0xffd27a, 0.7 - i * 0.065, true); i++; m += 1.6; }
  } else if (j.pit) {
    const p = j.pit, q = by("pit")[0], l = by("lever")[0]; if (!q || !l) return;
    // two halves of planks that fall open round their outer edge, and the hole under them
    const k = p.open > 0 ? Math.min(1, (1 - p.open) * 8) : p.shut > 0 ? p.shut / 8 : 0, w = PIT * 0.94, lit = p.on >= 4, col = p.open > 0 || p.shut > 0 ? 0x8a5a3a : lit ? 0xff7a3a : 0xffc46a, n = o.low ? 12 : 18;
    (G as any).shade?.(q.x, q.y, PIT * 1.12, 0.62); // a dark rim, so the boards stand out from the street
    if (k > 0.03) for (let i = 0; i < 3; i++) (G as any).shade?.(q.x, q.y, PIT * (0.98 - i * 0.12) * Math.sqrt(k), 0.95);
    const planks = o.d("pallet", 48); for (const side of [-1, 1]) for (let r = -3; r <= 3; r++) for (const c of [0.54, 1.62, 2.7]) { const Z = r * 0.93; if (c * c + Z * Z > PIT * PIT * 0.98) continue; planks.add(q.x + side * (c + k * (w - c) * 0.86), 0.09, q.y + Z, 0, 1, 0, -side * k * 1.3); }
    for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2; G.add(q.x + Math.cos(a) * PIT, 0.07, q.y + Math.sin(a) * PIT, 0.42, i / n < p.n / p.goal ? 0xffe0a0 : col, i / n < p.n / p.goal ? 1 : 0.6 + (lit ? Math.sin(T * 8) * 0.25 : 0), true); }
    const pull = p.open > 0 ? 1 : l.p / l.need; o.d("signal", 2).add(l.x, 0, l.y, 0, 0.42, 0, 0.5 - pull * 1); G.add(l.x, 1.3, l.y, 0.8, p.shut > 0 ? 0x8a5a3a : lit ? 0x7fe08a : 0xffb03a, lit ? 0.7 + Math.sin(T * 8) * 0.25 : 0.4);
    if (!s.jobDone && !p.shut && !p.open && now(o, "lever", lit ? 0.5 : 1.1)) fx.ring(l.x, l.y, 0, 1.9, lit ? 0x9af0a4 : 0xffdf9a, 0.8, 0.65, 2);
  } else if (j.quiet) by("keep").forEach((q, i) => {
    if (q.done) return; const [n, z, y] = KEEP[i % KEEP.length], up = y + Math.sin(T * 2 + i) * 0.05 + (q.p / q.need) * 0.5; o.d(n, 30).add(q.x, up, q.y, T * 0.8 + i, z); G.add(q.x, 0.06, q.y, 1.4, 0xc8b0ff, 0.38 + Math.sin(T * 3 + i) * 0.1, true); G.add(q.x, up + 0.2, q.y, 0.7, 0xe0d0ff, 0.4);
    if (q.p > 0 && now(o, "keep", 0.4)) fx.ring(q.x, q.y, 1.3, 0.2, 0xd8c4ff, 0.6, 0.6); if (j.quiet!.creak > 0 && now(o, "creak", 0.2)) fx.ring(s.x, s.y, 0.4, 4.5, 0xff8a5a, 0.4, 0.5);
  });
}
