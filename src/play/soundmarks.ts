/** Sounds, made visible: a small mark at the edge of the picture on the side a sound came from that matters, for anyone who plays with the sound off or cannot hear it. Three thin arcs that open toward it and are gone in a second.
 *  What already stands at the edge (hunters, the way to the job) is not said twice. */
import type { View } from "../render/view";
import type { Ev, Sim } from "../core/sim";
import { h } from "../ui/screens/dom";

/** which events mean something by ear, and what color they are: harm, a call, a bell */
export const HEARD: Record<string, "harm" | "call" | "bell"> = { horde: "harm", hordein: "harm", boss: "harm", siege: "harm", twosides: "harm", quietpack: "harm", scream: "harm", chargewarn: "harm", charge: "harm", spit: "harm", line: "harm", darkrun: "harm", snuffed: "harm", rush: "harm", trams: "harm", signal: "harm", foryou: "harm", breath: "harm", gasp: "harm", horn: "harm", streetfuse: "harm", song: "harm",
  alarm: "call", bellhurt: "call", lampweak: "call", cartjam: "call", tripped: "call", street: "call", matebell: "call", spotted: "call", matedown: "call", tram: "call", reach: "call", wave: "call", raise: "call", bigring: "bell", chime: "bell" };
const TONE: Record<string, string> = { blow: "harm", eye: "call", behind: "harm" };
interface M { e: HTMLElement; x: number; y: number; t: number; near: boolean; k: string; a: number }
export class SoundMarks {
  el = h("div.heard", { "aria-hidden": "true" }); on = true; private m: M[] = [];
  constructor() { for (let i = 0; i < 5; i++) { const e = h("i.hm"); e.innerHTML = '<svg viewBox="-24 -24 48 48" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round"><path d="M2-7a10 10 0 0 1 0 14M8-12a17 17 0 0 1 0 24M14-17a24 24 0 0 1 0 34"/></svg>'; this.el.append(e); this.m.push({ e, x: 0, y: 0, t: 0, near: false, k: "", a: 9 }); } }
  hear(x: number, y: number, k: string, near = false) { if (!this.on) return; let q = this.m[0]; for (const v of this.m) { if (v.t > 0 && (v.x - x) ** 2 + (v.y - y) ** 2 < 25) { q = v; break; } if (v.t < q.t) q = v; } q.x = x; q.y = y; q.near = near; q.t = near ? 0.8 : 1.1; q.k = TONE[k] ?? k; q.e.className = `hm hm-${q.k}`; }
  events(evs: Ev[]) { if (this.on) for (const e of evs) { const k = HEARD[e.t]; if (k && e.x !== undefined) this.hear(e.x, e.y!, k); } }
  /** rim: where a line from the player to a spot leaves the picture */
  frame(s: Sim, dt: number, view: View, rim: (x: number, y: number) => { x: number; y: number; a: number }) {
    for (const q of this.m) { if (q.t <= 0) continue; q.t -= dt; const st = q.e.style; if (q.t <= 0 || s.over || s.held || !this.on) { q.t = 0; st.opacity = "0"; continue; }
      const p = view.project(q.x, q.y, 0.6), off = p.x < 8 || p.x > view.width - 8 || p.y < 8 || p.y > view.height - 8; if (q.near) { const me = view.project(s.x, s.y, 0.8), a = Math.atan2(p.y - me.y, p.x - me.x); st.transform = `translate(${(me.x + Math.cos(a) * 58).toFixed(0)}px,${(me.y + Math.sin(a) * 58).toFixed(0)}px) rotate(${a.toFixed(2)}rad)`; } else if (off) { const e = rim(p.x, p.y); st.transform = `translate(${e.x.toFixed(0)}px,${e.y.toFixed(0)}px) rotate(${e.a.toFixed(2)}rad)`; }
      st.opacity = q.near || off ? Math.min(0.85, q.t * 2.2).toFixed(2) : "0"; }
  }
}
