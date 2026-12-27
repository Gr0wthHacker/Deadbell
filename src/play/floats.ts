/** Numbers that float over the street: one count per crowd, never one per hit. */
import type { Ev, Sim } from "../core/sim";
import type { View } from "../render/view";
import { h } from "../ui/screens/dom";
import { thing } from "./art";

interface F { e: HTMLElement; b: HTMLElement; k: string; x: number; y: number; h: number; n: number; at: number; last: number; life: number; txt: (n: number) => string; min: number }
const TOUGH = 100;
export class Floats {
  el = h("div.floats", { "aria-hidden": "true" }); private list: F[] = []; still = false;
  private add(k: string, x: number, y: number, n: number, now: number, o: { near?: number; merge?: number; life?: number; h?: number; min?: number; txt: (n: number) => string; pic?: string }) {
    const near = (o.near ?? 0) ** 2, old = this.list.find((q) => q.k === k && now - q.last < (o.merge ?? 0.5) && (!near || (q.x - x) ** 2 + (q.y - y) ** 2 < near));
    if (old) { old.n += n; old.last = now; const w = 1 / Math.min(12, old.n); old.x += (x - old.x) * w; old.y += (y - old.y) * w; if (old.n >= old.min) this.text(old); return; }
    // several at one spot stack upward instead of printing over each other
    let up = 0; if (k !== "kills") for (const q of this.list) if (q.k !== "kills" && now - q.last < 0.8 && (q.x - x) ** 2 + (q.y - y) ** 2 < 5) up += 0.62; o = { ...o, h: (o.h ?? 1.5) + Math.min(1.9, up) };
    if (this.list.length > 11) { const q = this.list.shift()!; q.e.remove(); }
    const b = h("b"), e = h("div.fl", { class: `f-${k.split(":")[0]}` }, o.pic ? thing(o.pic, 24, o.pic) : null, b), f: F = { e, b, k, x, y, h: o.h ?? 1.5, n, at: now, last: now, life: o.life ?? 0.9, txt: o.txt, min: o.min ?? 0 }; e.style.opacity = "0"; this.list.push(f); this.el.append(e); if (n >= f.min) this.text(f);
  }
  private text(f: F) { f.b.textContent = f.txt(f.n); if (f.k === "kills") f.b.style.fontSize = `${Math.min(52, 22 + Math.sqrt(f.n) * 6)}px`; }
  events(evs: Ev[], s: Sim, now: number) {
    for (const e of evs) switch (e.t) {
      case "kill": this.add("kills", e.x!, e.y!, 1, now, { near: 5, merge: 0.75, min: 2, life: 1, txt: (n) => `×${n}` }); break;
      case "hit": { if (!e.n || e.n < 1) break; const f = s.foes.find((q) => q.id === e.id); if (!f || f.max < TOUGH) break; this.add(`dmg:${f.id}`, f.x, f.y, e.n, now, { merge: 0.45, life: 0.7, h: f.d.boss ? 2.6 : 1.9, txt: (n) => String(Math.round(n)) }); break; }
      case "clank": this.add("armor", e.x!, e.y!, 0, now, { near: 4, merge: 1.2, life: 0.8, h: 2.1, txt: () => "Armored" }); break;
      case "hurt": this.add("hurt", s.x, s.y, e.n ?? 0, now, { merge: 0.4, life: 0.8, h: 1.9, txt: (n) => `-${Math.max(1, Math.round(n))}` }); break;
      case "heal": this.add("heal", s.x, s.y, e.n ?? 0, now, { merge: 0.6, min: 1, life: 1, h: 2.1, txt: (n) => `+${Math.round(n)}` }); break;
      case "pickup": this.add(`loot:${e.k}`, s.x, s.y, e.n ?? 1, now, { merge: 0.9, life: 1, h: 1.1 + (e.k === "bronze" ? 0.7 : e.k === "meds" ? 1.4 : 0), txt: (n) => `+${n}`, pic: e.k === "find" ? "chest" : e.k }); break;
      case "dodge": this.add("dodge", s.x, s.y, 0, now, { merge: 0.6, life: 0.6, h: 2, txt: () => "Dodged" }); break;
      case "takedown": this.add("dodge", e.x!, e.y!, 0, now, { merge: 0.3, life: 0.7, h: 2, txt: () => "Takedown" }); break;
    }
  }
  frame(now: number, view: View) {
    for (let i = this.list.length - 1; i >= 0; i--) {
      const f = this.list[i], a = now - f.last; if (a > f.life) { f.e.remove(); this.list.splice(i, 1); continue; } if (f.n < f.min) continue;
      const loot = f.k.startsWith("loot"), p = view.project(f.x, f.y, f.h), pop = this.still ? 1 : 1 + 0.45 * Math.exp(-a * 13), up = this.still ? 0 : (now - f.at) * (f.k === "kills" ? 10 : 26);
      f.e.style.transform = `translate(${(p.x + (loot ? 34 : 0)).toFixed(1)}px,${(p.y - up).toFixed(1)}px) scale(${pop.toFixed(2)})`; f.e.style.opacity = Math.min(1, (f.life - a) * 4).toFixed(2);
    }
  }
}
