/** A small round sign over each thing that can be set off, and a large one with its name over the one that goes next. */
import type { BiomeId } from "../core/data";
import type { Sim } from "../core/sim";
import type { View } from "../render/view";
import { h } from "../ui/screens/dom";
import { hazard } from "./art";
import { nameOf, toLine, worth, type Spot } from "./targets";

export interface Box { x0: number; y0: number; x1: number; y1: number }
/** what is chosen this frame. by: how the player points at it, if they do. cancel: let go now and nothing goes off */
export interface Choice { list: Spot[]; chosen: Spot | null; by: "" | "mouse" | "drag" | "stick" | "key"; cancel: boolean }
/** a sign to place: its foot at x, y, the size it takes up above that */
export interface Sign { x: number; y: number; w: number; h: number; big: boolean; /** where it stood last */ ox: number; oy: number; /** the thing itself, so that no other sign lies on it */ body?: Box }
const SMALL = 36, BIG = 52, MOST = 6;
/** how high over the ground a sign's foot stands, m */
const TOP: Record<string, number> = { drum: 1.25, car: 1.7, alarm: 1.7, oil: 0.4, crane: 0.5, gas: 1.2, fall: 2.3, hydrant: 1.2 };
const NUDGE = [[0, 0], [22, -4], [-22, -4], [0, -24], [38, -16], [-38, -16], [0, -46], [48, 14], [-48, 14], [30, -56], [-30, -56], [74, -10], [-74, -10], [0, -84], [0, 74], [92, 30], [-92, 30]];
const over = (a: Box, b: Box) => Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0)) * Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0));
/** Finds room for each sign, the first ones first: off the walls (the player, plates and buttons), off each other, close to its thing. null: no room for a small one. */
export function place(signs: Sign[], walls: Box[], W: number, H: number): ({ ox: number; oy: number } | null)[] {
  const laid: Box[] = [...walls]; return signs.map((s) => {
    let best: { ox: number; oy: number } | null = null, bv = 1e9, hit = 0, bb: Box | null = null;
    for (const [ux, uy] of NUDGE) {
      const ox = s.big ? ux * 1.25 : ux, oy = s.big ? uy * 1.25 : uy; let x = s.x + ox, y = s.y + oy; if (s.big) { x = Math.max(s.w / 2 + 4, Math.min(W - s.w / 2 - 4, x)); y = Math.max(s.h + 4, Math.min(H - 6, y)); }
      const b = { x0: x - s.w / 2, x1: x + s.w / 2, y0: y - s.h, y1: y }; let a = 0, soft = 0; for (const w of laid) a += over(b, w); for (const q of signs) if (q !== s && q.body) soft += over(b, q.body); const out = s.w * s.h - over(b, { x0: 2, y0: 2, x1: W - 2, y1: H - 2 }), v = (a + out * 2) * 0.5 + soft * 0.06 + Math.hypot(x - s.x, y - s.y) - (Math.hypot(x - s.x - s.ox, y - s.y - s.oy) < 3 ? 12 : 0);
      if (v < bv) { bv = v; hit = a + out; best = { ox: x - s.x, oy: y - s.y }; bb = b; }
    }
    if (!s.big && hit > s.w * s.h * 0.15) return null; laid.push(bb!); return best;
  });
}
interface M { e: HTMLElement; pic: HTMLElement; n: HTMLElement; name: HTMLElement; stem: HTMLElement; i: number; key: string; tr: string; st: string; ox: number; oy: number; tx: number; ty: number; cls: string }
export class Marks {
  el = h("div.marks", { "aria-hidden": "true" }); private pool: M[] = []; private at: { i: number; x: number; y: number; r: number; line: number[] }[] = []; private big = -1; private was = ""; /** the text size from the settings */ scale = 1;
  constructor(private still: boolean) {}
  /** the sign of the chosen thing, for the hint that points at it */
  get main(): HTMLElement | null { return this.pool.find((m) => m.i === this.big && m.i >= 0)?.e ?? null; }
  /** which thing is drawn within a thumb's width of a place on the glass, the sign over it included */
  hit(x: number, y: number, tight: boolean): number {
    let best = -1, bv = tight ? 26 : 44; for (const q of this.at) { const l = q.line, v = Math.min(Math.max(0, Math.hypot(q.x - x, q.y - y) - q.r * 0.5), toLine(x, y, l[0], l[1], l[2], l[3])); if (v < bv) { bv = v; best = q.i; } } return best;
  }
  private make(): M { const pic = h("span.mp"), n = h("b.mn"), name = h("span.mt"), stem = h("i.ms"), e = h("div.mk", null, stem, h("div.mc", null, pic, n), name); this.el.append(e); return { e, pic, n, name, stem, i: -1, key: "", tr: "", st: "", ox: 0, oy: 0, tx: 0, ty: 0, cls: "" }; }
  frame(s: Sim, view: View, c: Choice | null, walls: Box[], biome: BiomeId, dt: number, calm: boolean) {
    this.at.length = 0; if (!c || !c.list.length) { for (const m of this.pool) if (m.i >= 0) this.drop(m); this.big = -1; this.was = ""; return; }
    const W = view.width, H = view.height, P = (q: Spot, up: number) => view.project(s.x + q.dx, s.y + q.dy, up); const one = c.chosen, seen: { q: Spot; x: number; y: number; body: Box; out: boolean }[] = [];
    for (const q of c.list) {
      const p = P(q, TOP[q.label] ?? 1.2), g = P(q, 0.4), a = view.project(s.x + q.dx - q.ex, s.y + q.dy - q.ey, 0.4), b = view.project(s.x + q.dx + q.ex, s.y + q.dy + q.ey, 0.4), inside = g.x > -10 && g.x < W + 10 && g.y > -10 && g.y < H + 10; if (inside) this.at.push({ i: q.i, x: g.x, y: g.y, r: 0, line: [a.x, a.y, b.x, b.y] }); if (inside || q.i === one?.i) seen.push({ q, x: p.x, y: p.y - 6, out: g.x < 4 || g.x > W - 4 || g.y < 4 || g.y > H - 4, body: { x0: Math.min(a.x, b.x) - 13, x1: Math.max(a.x, b.x) + 13, y0: Math.min(a.y, b.y) - 18, y1: Math.max(a.y, b.y) + 12 } });
    }
    // the chosen one first, then those that catch the most and stand closest
    seen.sort((a, b) => (b.q.i === one?.i ? 99 : 0) - (a.q.i === one?.i ? 99 : 0) || (worth(b.q) ? 9 : 0) + b.q.n - b.q.d * 0.6 - (worth(a.q) ? 9 : 0) - a.q.n + a.q.d * 0.6); seen.length = Math.min(MOST, seen.length);
    const me = view.project(s.x, s.y, 0), head = view.project(s.x, s.y, 1.9), ms = seen.map(({ q }) => this.pool.find((m) => m.i === q.i) ?? null); for (const m of this.pool) if (m.i >= 0 && !ms.includes(m)) this.drop(m);
    const signs = seen.map(({ q, x, y, body }, i): Sign => { let m = ms[i]; if (!m) { m = ms[i] = this.pool.find((v) => v.i < 0) ?? null; if (!m) this.pool.push((m = ms[i] = this.make())); m.i = q.i; m.ox = m.oy = m.tx = m.ty = 0; m.key = ""; } const big = q.i === one?.i && !calm; return { x, y, w: big ? Math.max(BIG, nameOf(q.label, biome).length * 7.4 * this.scale + 16) : SMALL, h: big ? BIG + 18 + (q.near ? 17 : 0) : SMALL, big, ox: m.tx, oy: m.ty, body }; });
    const spot = place(signs, [{ x0: me.x - 19, x1: me.x + 19, y0: head.y - 4, y1: me.y + 6 }, ...walls], W, H), k = this.still ? 1 : 1 - Math.exp(-dt * 14); let fresh: M | null = null;
    seen.forEach(({ q, x, y, out }, i) => {
      const m = ms[i]!, g = signs[i], at = spot[i], cls = `mk show${g.big ? " big" : ""}${worth(q) ? "" : " dim"}${q.near ? " near" : ""}${c.cancel && g.big ? " off" : ""}${out && g.big ? " out" : ""}`; if (!at) { if (m.cls !== "mk") m.e.className = m.cls = "mk"; return; }
      const born = !m.cls.includes("show"); m.tx = at.ox; m.ty = at.oy; m.ox += (at.ox - m.ox) * (born ? 1 : k); m.oy += (at.oy - m.oy) * (born ? 1 : k); const key = `${q.label}:${q.near ? "!" : q.label === "alarm" ? "" : q.n || ""}:${g.big ? 1 : 0}`;
      if (m.key !== key) { const [l0] = m.key.split(":"); m.key = key; if (l0 !== q.label) m.pic.replaceChildren(hazard(q.label)); m.n.textContent = q.label === "alarm" ? "" : q.near && !g.big ? "!" : q.n ? String(q.n) : ""; m.name.replaceChildren(nameOf(q.label, biome), ...(q.near ? [h("em", null, "Too close")] : [])); }
      if (m.cls !== cls) m.e.className = m.cls = cls; const px = x + m.ox, py = y + m.oy, tr = `translate(${px.toFixed(1)}px,${py.toFixed(1)}px)`; if (tr !== m.tr) m.e.style.transform = m.tr = tr;
      const up = g.h - (g.big ? BIG : SMALL) / 2, st = Math.hypot(m.ox, m.oy) > 14 ? `translateY(${-up}px) rotate(${Math.atan2(up - m.oy, -m.ox).toFixed(2)}rad)${out && g.big ? "" : ` scaleX(${(Math.hypot(m.ox, up - m.oy) / 10).toFixed(2)})`}` : ""; // a line from the middle of the sign back to its thing, or a pointer to one out of the picture
      if (st !== m.st) { m.st = st; m.stem.style.transform = st; m.stem.style.display = st ? "block" : ""; }
      const z = g.big ? BIG : SMALL, t = this.at.find((v) => v.i === q.i); if (t) { t.x = px; t.y = py - g.h + z / 2; t.r = z / 2; } if (g.big) fresh = m;
    });
    const id = one ? `${one.i}${one.label}` : ""; this.big = one?.i ?? -1; if (id !== this.was) { this.was = id; const e = (fresh as M | null)?.pic.parentElement; if (e) { e.classList.remove("pop"); void e.offsetWidth; e.classList.add("pop"); } }
  }
  private drop(m: M) { m.i = -1; m.cls = m.e.className = "mk"; }
}
