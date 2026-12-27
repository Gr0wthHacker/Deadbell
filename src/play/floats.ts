/** Numbers that float over the street: one count per crowd, never one per hit. */
import { PARTS, type PartId } from "../core/parts";
import { TRICKS, type TrickId } from "../core/tricks";
import type { Ev, Sim } from "../core/sim";
import type { View } from "../render/view";
import { h } from "../ui/screens/dom";
import { thing } from "./art";

interface F { e: HTMLElement; b: HTMLElement; k: string; x: number; y: number; h: number; n: number; at: number; last: number; life: number; txt: (n: number) => string; min: number; /** rank: the lower one keeps its place when two meet */ rank: number; /** letter height, and picture width, px */ size: number; pic: number; len: number; /** px moved up to clear another */ off: number; o: string; tr: string; px: number; py: number }
const TOUGH = 100, RANK: Record<string, number> = { trick: 0, junk: 5,  hurt: 0, kills: 1, dodge: 2, heal: 3, dmg: 4, loot: 5, armor: 6 }, SIZE: Record<string, number> = { trick: 30, junk: 21,  hurt: 25, kills: 34, dodge: 18, heal: 25, dmg: 23, loot: 19, armor: 18 };
export class Floats {
  el = h("div.floats", { "aria-hidden": "true" }); private list: F[] = []; still = false; /** the text size from the settings */ scale = 1;
  private add(k: string, x: number, y: number, n: number, now: number, o: { near?: number; merge?: number; life?: number; h?: number; min?: number; txt: (n: number) => string; pic?: string }) {
    const near = (o.near ?? 0) ** 2, old = this.list.find((q) => q.k === k && now - q.last < (o.merge ?? 0.5) && (!near || (q.x - x) ** 2 + (q.y - y) ** 2 < near));
    if (old) { old.n += n; old.last = now; const w = 1 / Math.max(2, Math.min(12, old.n)); old.x += (x - old.x) * w; old.y += (y - old.y) * w; if (old.n >= old.min) this.text(old); return; }
    if (this.list.length > 11) { let w = 0; this.list.forEach((q, i) => { if (q.rank > this.list[w].rank) w = i; }); this.list.splice(w, 1)[0].e.remove(); }
    const kind = k.split(":")[0], b = h("b"), e = h("div.fl", { class: `f-${kind}` }, o.pic ? thing(o.pic, 24, o.pic) : null, b), f: F = { e, b, k, x, y, h: o.h ?? 1.5, n, at: now, last: now, life: o.life ?? 0.9, txt: o.txt, min: o.min ?? 0, rank: RANK[kind] ?? 9, size: (SIZE[kind] ?? 20) * this.scale, pic: o.pic ? 26 : 0, len: 0, off: -1, o: "0", tr: "", px: 0, py: 0 }; e.style.opacity = "0"; this.list.push(f); this.el.append(e); if (n >= f.min) this.text(f);
  }
  /** harm is read first: a lesser word at the same spot goes */
  private quit(k: string) { for (let i = this.list.length - 1; i >= 0; i--) if (this.list[i].k === k) this.list.splice(i, 1)[0].e.remove(); }
  private text(f: F) { const t = f.txt(f.n); if (f.b.textContent !== t) f.b.textContent = t; f.len = t.length; if (f.k === "kills") { f.size = Math.round(Math.min(56, (22 + Math.sqrt(f.n) * 6) * this.scale)); f.b.style.fontSize = `${f.size}px`; } }
  events(evs: Ev[], s: Sim, now: number) {
    for (const e of evs) switch (e.t) {
      case "kill": this.add("kills", e.x!, e.y!, 1, now, { near: 5, merge: 0.75, min: 2, life: 1, txt: (n) => `×${n}` }); break;
      case "hit": { if (!e.n || e.n < 1) break; const f = s.foes.find((q) => q.id === e.id); if (!f || f.d.hp < TOUGH) break; /* by kind, since on high lines everyone has a hundred */ this.add(`dmg:${f.id}`, f.x, f.y, e.n, now, { merge: 0.45, life: 0.7, h: f.d.boss ? 2.6 : 1.9, txt: (n) => String(Math.round(n)) }); break; }
      case "clank": this.add("armor", e.x!, e.y!, 0, now, { near: 4, merge: 1.2, life: 0.8, h: 2.1, txt: () => "Armored" }); break;
      case "hurt": this.quit("dodge:t"); this.add("hurt", s.x, s.y, e.n ?? 0, now, { merge: 0.4, life: 0.8, h: 1.9, txt: (n) => `-${Math.max(1, Math.round(n))}` }); break;
      case "heal": this.add("heal", s.x, s.y, e.n ?? 0, now, { merge: 0.6, min: 1, life: 1, h: 2.1, txt: (n) => `+${Math.round(n)}` }); break;
      case "pickup": this.add(`loot:${e.k}`, s.x, s.y, e.n ?? 1, now, { merge: 0.9, life: 1, h: 1.1 + (e.k === "bronze" ? 0.7 : e.k === "meds" ? 1.4 : 0), txt: (n) => `+${n}`, pic: e.k === "find" ? "chest" : e.k }); break;
      case "dodge": this.add("dodge", s.x, s.y, 0, now, { merge: 0.6, life: 0.6, h: 2, txt: () => "Dodged" }); break;
      case "trick": this.add(`trick:${e.k}`, e.x!, e.y!, e.n ?? 0, now, { merge: 0.1, life: 1.5, h: 2.6, txt: (n) => `${TRICKS[e.k as TrickId].name} +${Math.round(n)}` }); break;
      case "junk": this.add(`junk:${e.k}`, s.x, s.y, 1, now, { merge: 0.1, life: 1.4, h: 2.3, txt: () => PARTS[e.k as PartId].name }); break; case "lucky": this.add("armor:l", e.x!, e.y!, 0, now, { near: 3, merge: 0.4, life: 0.7, h: 2.2, txt: () => "Lucky" }); break;
      case "takedown": if (!this.list.some((q) => q.k === "hurt")) this.add("dodge:t", e.x!, e.y!, 0, now, { merge: 0.3, life: 0.7, h: 2, txt: () => "Takedown" }); break;
    }
  }
  private at = 0; private laid: F[] = [];
  frame(now: number, view: View) {
    const dt = Math.max(0, now - this.at), laid = this.laid; this.at = now; laid.length = 0;
    for (let i = this.list.length - 1; i >= 0; i--) { const f = this.list[i]; if (now - f.last > f.life) { f.e.remove(); this.list.splice(i, 1); } }
    // the most telling ones are placed first. A lesser one moves up until it is clear, and is dropped when it would end up far from its spot
    for (let rank = 0; rank < 10; rank++) for (const f of this.list) {
      if (f.rank !== rank || f.n < f.min) continue; const loot = f.pic > 0, a = now - f.last, p = view.project(f.x, f.y, f.h), pop = this.still ? 1 : 1 + 0.45 * Math.exp(-a * 13), up = this.still ? 0 : (now - f.at) * (f.k === "kills" ? 10 : 26); f.px = p.x + (loot ? 34 : 0);
      const y0 = p.y - up, w = f.len * f.size * 0.25 + f.pic / 2 + 3; let y = y0; for (let t = 0; t < 5; t++) { let hit = false; for (const q of laid) if (Math.abs(q.px - f.px) < w + q.len * q.size * 0.25 + q.pic / 2 + 3 && Math.abs(q.py - y) < (q.size + f.size) / 2) { y = q.py - (q.size + f.size) / 2 - 1; hit = true; } if (!hit) break; }
      const want = y0 - y; f.off = f.off < 0 || this.still ? want : f.off + (want - f.off) * Math.min(1, dt * 16); const far = want > 74, o = far ? "0" : Math.min(1, (f.life - a) * 4).toFixed(1); if (!far) { f.py = y; laid.push(f); }
      const tr = `translate(${f.px.toFixed(1)}px,${(y0 - f.off).toFixed(1)}px) scale(${pop.toFixed(2)})`; if (tr !== f.tr && !far) { f.tr = tr; f.e.style.transform = tr; } if (o !== f.o) { f.o = o; f.e.style.opacity = o; }
    }
  }
}
