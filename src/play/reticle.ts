/** The crosshair of a mouse: how wide the gun scatters, whether it is on someone, how the reload goes, and what was hit. */
import "../ui/reticle.css";
import { h } from "../ui/screens/dom";

export interface Sight { on: boolean; x: number; y: number; /** how far shots stray at that distance, px */ gap: number; /** someone stands there */ over: boolean; /** further than the gun carries */ far: boolean; /** share of the reload that is done, or -1 */ load: number; /** how far a gun that builds up has got, 0 to 1, or -1 */ wind?: number; /** a throw is being aimed */ aim: boolean; carry: boolean }
const NS = "http://www.w3.org/2000/svg", ONE = 0.08, KILL = 0.16;
/** four arcs with room between them */
export function arcs(r: number): string { const a = 0.95, p = (t: number) => `${(Math.cos(t) * r).toFixed(1)} ${(Math.sin(t) * r).toFixed(1)}`; return [0, 1, 2, 3].map((i) => { const m = Math.PI / 4 + (i * Math.PI) / 2; return `M${p(m - a / 2)}A${r.toFixed(1)} ${r.toFixed(1)} 0 0 1 ${p(m + a / 2)}`; }).join(""); }
const DIAMOND = "M0 -15L15 0L0 15L-15 0Z", TOLD = "M-7 -7L-14 -14M7 -7L14 -14M-7 7L-14 14M7 7L14 14";
export class Reticle {
  el: HTMLElement; private ring: SVGElement[]; private load: SVGElement; private back: SVGElement; private bar: SVGElement[]; private x: SVGElement[]; private r = 12; private left = 0; private was: Record<string, string> = {}; private shown = false;
  constructor(private root: HTMLElement) {
    const s = document.createElementNS(NS, "svg"), line = (cls: string) => { const e = document.createElementNS(NS, "path"); e.setAttribute("class", cls); s.append(e); return e; }; s.setAttribute("viewBox", "-60 -60 120 120");
    this.back = line("lb"); this.load = line("ld"); this.ring = [line("u r"), line("o r")]; this.x = [line("u x"), line("o x")]; this.bar = [line("wb"), line("wd")]; line("u d").setAttribute("d", "M0 0h.01"); line("o d").setAttribute("d", "M0 0h.01"); for (const e of this.x) e.setAttribute("d", TOLD);
    this.el = h("div.reticle", { "aria-hidden": "true" }, s as unknown as HTMLElement); root.append(this.el);
  }
  private put(k: string, v: string, f: (v: string) => void) { if (this.was[k] !== v) { this.was[k] = v; f(v); } }
  /** a shot told, or killed */
  hit(kill: boolean) { if (kill) { this.left = KILL; this.put("k", "1", () => this.el.classList.add("kill")); } else if (this.left < ONE && this.was.k !== "1") this.left = ONE; }
  frame(q: Sight, dt: number) {
    this.left -= dt; if (this.left <= 0 && this.was.k === "1") this.put("k", "", () => this.el.classList.remove("kill"));
    if (q.on !== this.shown) { this.shown = q.on; this.root.classList.toggle("sighted", q.on); this.el.classList.toggle("show", q.on); } if (!q.on) return;
    this.put("at", `translate(${q.x.toFixed(0)}px,${q.y.toFixed(0)}px)`, (v) => { this.el.style.transform = v; });
    const want = Math.max(9, Math.min(46, 8 + q.gap)); this.r += (want - this.r) * (1 - Math.exp(-dt * (want > this.r ? 40 : 14)));
    this.put("d", q.aim ? DIAMOND : arcs(Math.round(this.r * 2) / 2), (v) => { for (const e of this.ring) e.setAttribute("d", v); });
    this.put("c", `reticle show${q.over && !q.aim ? " over" : ""}${q.far && !q.aim ? " far" : ""}${q.aim ? " aim" : ""}${q.carry ? " idle" : ""}${this.left > 0 ? " told" : ""}${this.was.k === "1" ? " kill" : ""}`, (v) => { this.el.className = v; });
    const w = q.wind ?? -1; this.put("w", w < 0 || q.aim || q.carry ? "" : `${Math.round(this.r)}:${Math.round(w * 40)}`, (v) => { const y = Math.round(this.r) + 15, k = Math.round(w * 40) / 40; this.bar[0].setAttribute("d", v ? `M-17 ${y}H17` : ""); this.bar[1].setAttribute("d", v && k > 0 ? `M-17 ${y}H${(-17 + 34 * k).toFixed(1)}` : ""); this.bar[1].setAttribute("class", k >= 1 ? "wd full" : "wd"); });
    const R = Math.round(this.r) + 7; this.put("l", q.load < 0 || q.aim ? "" : `${R}:${Math.round(q.load * 40)}`, (v) => {
      if (!v) { this.load.setAttribute("d", ""); this.back.setAttribute("d", ""); return; } const a = Math.min(0.9999, Math.max(0.001, q.load)) * Math.PI * 2, c = `M0 ${-R}A${R} ${R} 0 1 1 -0.01 ${-R}`; this.back.setAttribute("d", c);
      this.load.setAttribute("d", `M0 ${-R}A${R} ${R} 0 ${a > Math.PI ? 1 : 0} 1 ${(Math.sin(a) * R).toFixed(1)} ${(-Math.cos(a) * R).toFixed(1)}`);
    });
  }
  dispose() { this.el.remove(); this.root.classList.remove("sighted"); }
}
