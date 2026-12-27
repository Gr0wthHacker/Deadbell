/** Words, pointer, map dots and sounds for the street events. */
import { STREET, type StreetE } from "../core/street";
import type { Ev, Sim } from "../core/sim";
import type { View } from "../render/view";
import { h, ic } from "../ui/screens/dom";

/** a line icon for each, on the pointer at the edge */
const ICON: Record<StreetE["k"], string> = { runaway: "tram", window: "escort", organ: "musicbox", surge: "volt", crate: "lock", lights: "stir", rival: "person", toll: "bell" };
const WORK: Partial<Record<StreetE["k"], string>> = { window: "Helping them down", organ: "Cranking the organ", crate: "Forcing the lock" };
type Say = (t: string, s?: string, k?: string, p?: 0 | 1 | 2) => void;

export function streetSay(e: Ev, say: Say): boolean {
  const D = e.k ? STREET[e.k as StreetE["k"]] : null;
  if (e.t === "hurt" && e.k === "runaway") { say("Run over", "Stay off the marked lane", "boss"); return true; } if (!D) return false;
  if (e.t === "street") say(D.name, D.line, "event"); else if (e.t === "streetwon") say(D.win, `Extra work +${e.n}`, "peal"); else if (e.t === "streetlost") say(D.lose, "", "", 0);
  else if (e.t === "streetfuse") say("Run", "It is about to burst", "boss"); else if (e.t === "streetgo" && e.k === "surge") say("Hazards armed", "They go off when a crowd stands close", "stir"); else if (e.t === "streettick" && e.k === "rival" && e.n === 2) say("They have the loot", "Catch them, shoot, or throw a bell at their feet", "stir"); else return false;
  return true;
}
/** the bar under the player while they work on one */
export function streetWork(s: Sim): { p: number; t: string } | null {
  for (const e of s.street.list) { const t = WORK[e.k]; if (t && e.st === 2 && !e.mode && e.p > 0.05 && (e.x - s.x) ** 2 + (e.y - s.y) ** 2 < 7.5) return { p: e.p / STREET[e.k].need, t: e.k === "crate" && e.hush ? "Forcing it under the bell" : t }; } return null;
}
/** where to look: the spot itself, or whoever is running */
const at = (e: StreetE) => (e.k === "rival" ? { x: e.mx, y: e.my } : { x: e.x, y: e.y });
export function streetDots(s: Sim, dot: (x: number, y: number, r: number, c: string) => void) { for (const e of s.street.live) { if (e.k === "runaway") for (let i = 0; i <= 10; i++) dot(e.path[0].x + ((e.path[1].x - e.path[0].x) * i) / 10, e.y, 3, "#ff5a34"); else { const p = at(e); dot(p.x, p.y, 7, "#1b1030"); dot(p.x, p.y, 5, "#c7a6ff"); } } }

/** One pointer at the edge of the picture for the nearest event out of sight, with the seconds it has left. */
export class StreetPointer {
  el: HTMLElement; private ptr: HTMLElement; private pic: HTMLElement; private n: HTMLElement; private k = ""; private txt = "";
  constructor() { this.el = h("div.goal", { "aria-hidden": "true" }, (this.ptr = h("i.ptr")), (this.pic = h("span.gp")), (this.n = h("b"))); }
  frame(s: Sim, view: View, rim: (x: number, y: number) => { x: number; y: number; a: number }, goal: { x: number; y: number } | null) {
    let e: StreetE | null = null, bd = 60 * 60; if (!s.over && !s.draft) for (const q of s.street.live) { if (q.k === "runaway" || (q.k === "surge" && q.st === 2)) continue; const p = at(q), d = (p.x - s.x) ** 2 + (p.y - s.y) ** 2; if (q.k !== "toll" && d < bd) { bd = d; e = q; } }
    const p = e ? view.project(at(e).x, at(e).y, 0.8) : null, out = !!p && (p.x < 26 || p.x > view.width - 26 || p.y < 60 || p.y > view.height - 26); this.el.classList.toggle("show", out); if (!e || !p || !out) return;
    const r = rim(p.x, p.y); if (goal) { const g = rim(goal.x, goal.y); if (Math.hypot(g.x - r.x, g.y - r.y) < 58) r.y += r.y > view.height / 2 ? -62 : 62; } // never on top of the way to the job
    if (this.k !== e.k) { this.k = e.k; this.pic.replaceChildren(ic(ICON[e.k], 26)); } const t = e.k === "rival" ? `${Math.round(Math.sqrt(bd))} m` : `${Math.max(0, Math.ceil(STREET[e.k].max - e.t))} s`; if (t !== this.txt) this.n.textContent = this.txt = t;
    this.el.classList.toggle("up", r.y > view.height * 0.6); this.el.style.transform = `translate(${r.x.toFixed(0)}px,${r.y.toFixed(0)}px)`; this.ptr.style.transform = `rotate(${r.a.toFixed(2)}rad)`;
  }
}

type Play = (n: string, e?: Ev, vol?: number, rate?: number) => void;
export function streetSound(e: Ev, p: Play) {
  if (e.t === "street") p(e.k === "toll" ? "terminusbell" : e.k === "runaway" ? "alarmstart" : e.k === "surge" ? "generator" : e.k === "crate" || e.k === "lights" ? "beacon" : "rally", e.k === "toll" ? undefined : e, 0.8);
  else if (e.t === "streetwon") p("objective"); else if (e.t === "streetlost") p("powerdown", e, 0.5); else if (e.t === "streetfuse") p("fuse", e); else if (e.t === "streetgo") p(e.k === "surge" ? "powerup" : e.k === "toll" ? "bigbell" : "tramhorn", e.k === "toll" ? undefined : e);
  else if (e.t === "streettick") { if (e.k === "window") p("rally", e, 0.7, 1.25); else if (e.k === "crate") p("metal", e, e.r! > 5 ? 1 : 0.35); else if (e.k === "lights") p("chime", e, 0.8, 0.85 + (e.n ?? 1) * 0.12); else if (e.k === "toll") p("terminusbell", undefined, 0.9); else if (e.k === "runaway") p("trambell", e); else if (e.k === "surge") p("zap", e, 0.5); else if (e.k === "rival") p(e.n === 1 ? "metal" : e.n === 2 ? "cacheopen" : "door", e, 0.8); }
}
/** sounds that go on for as long as the thing does */
export function streetLoops(s: Sim, loop: (n: string, id: string, x: number, y: number, vol: number) => void) { for (const e of s.street.list) if (e.st === 2) { if (e.k === "organ") loop("musicbox", "z:organ", e.x, e.y, 1); else if (e.k === "runaway") loop("trampass", "z:runaway", e.mx, e.my, 1); else if (e.k === "surge") loop("cable", "z:surge", e.x, e.y, 0.7); } }
