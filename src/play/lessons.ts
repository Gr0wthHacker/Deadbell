/** First-ride teaching: one short hint at a time, with a hand or key that points at the real control. It never stops play. */
import type { Sim } from "../core/sim";
import { St } from "../core/sim";
import { BAG_GUNS } from "../core/parts";
import { h } from "../ui/screens/dom";
import { hand, key, mouse } from "./art";

export interface Memo { walked: number; crept: number; bells: number; dashes: number; sets: number; hurts: number; time: number; /** seconds of shooting by hand */ fired: number; /** times auto-fire was switched */ autos: number; /** times the bench was opened, and big moves made */ benched: number; tolls: number; /** guns traded with the ground */ swaps: number; /** times the bag was opened */ bagged?: number; touch: boolean; /** auto-fire is on */ auto?: boolean; /** bells burst on purpose */ bursts?: number; /** gadgets used */ thrown?: number; /** the bell button bursts the ringing bell right now */ canBurst?: boolean; /** when a pack last went to search the wrong place, s of play */ hush?: number }
interface Lesson { id: string; touch: string; /** what a thumb is told while auto-fire is on */ auto?: string; /** nothing to press: it is read, then it goes */ read?: number; /** comes up for players who are past the first ride too */ any?: boolean; keys: string; k: string[]; mouse?: "left" | "right"; /** which part of the screen the hand points at */ at: string; move?: "drag" | "nudge"; /** seconds after which it comes up even if its moment never did */ by: number; when(s: Sim, m: Memo): boolean; done(s: Sim, m: Memo): boolean }
const count = (s: Sim, r: number, ok: (st: St) => boolean) => { let n = 0; for (const f of s.foes) if (ok(f.st) && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < r * r) n++; return n; };
const awake = (st: St) => st === St.hunt || st === St.wind || st === St.lure;
export const LESSONS: Lesson[] = [
  { id: "walk", touch: "Drag here to walk", keys: "Walk", k: ["W", "A", "S", "D"], at: "stick", move: "drag", by: 0, when: () => true, done: (_s, m) => m.walked > 4 },
  { id: "shoot", touch: "Hold the gun and drag to shoot that way. Shots are loud", auto: "Your gun fires by itself. Hold it and drag to choose where. Shots are loud", keys: "Point and hold to shoot. Shots are loud", k: [], mouse: "left", at: "gun", move: "drag", by: 14, when: (s) => count(s, 8, awake) > 0, done: (_s, m) => m.fired > 0.25 },
  { id: "quiet", touch: "To stay quiet, turn auto-fire off. You shoot only when you press", keys: "", k: [], at: "autob", by: 45, when: (s, m) => m.time > 16 && calm(s), done: (_s, m) => !m.touch || m.autos > 0 || m.auto === false },
  { id: "bell", touch: "Press the bell, drag to aim, let go. The crowd walks to it", keys: "Hold to aim the bell, let go to throw. The crowd walks to it", k: ["E"], at: "bell", move: "drag", by: 24, when: (s) => s.bellCharges > 0 && count(s, 13, awake) >= 4, done: (_s, m) => m.bells > 0 },
  { id: "gadget", touch: "Press the gadget, drag to aim, let go. Red stripes mean you would stand in it", keys: "Hold to aim the gadget, let go to throw. Red stripes mean you would stand in it", k: ["Q"], mouse: "right", at: "gad", move: "drag", by: 9999, when: (s) => !!s.gadget && s.gadget !== "medkit" && s.gadgets > 0 && count(s, 9, awake) >= 5, done: (_s, m) => (m.thrown ?? 0) > 0 },
  { id: "dash", touch: "Dash away before they grab you", keys: "Dash away before they grab you", k: ["Space"], at: "dash", by: 48, when: (s, m) => m.hurts > 0 || count(s, 2, (q) => q === St.wind) > 0, done: (_s, m) => m.dashes > 0 },
  { id: "drum", touch: "Tap the thing itself to set it off. Stand back first", keys: "Point at it and set it off. Stand back first", k: ["G"], at: "mark", by: 999, when: (s, m) => !!s.hint && s.hint.n >= 1 && (s.hint.label !== "alarm" || m.time > 40), done: (_s, m) => m.sets > 0 },
  { id: "job", touch: "Follow the arrow. Stand beside the job to do it", keys: "Follow the arrow. Stand beside the job to do it", k: [], at: "job", by: 34, when: (s, m) => m.time > 9 && count(s, 9, awake) === 0, done: (s) => !s.sites.length || s.sites.some((q) => !q.side && (q.done || q.p > 0.3 || q.on > 0)) },
  { id: "creep", touch: "Push the stick only a little to creep. They won't hear you", keys: "Hold to creep. They won't hear you", k: ["Shift"], at: "stick", move: "nudge", by: 40, when: (s, m) => m.walked > 12 && count(s, 10, (q) => q === St.sleep || q === St.idle) > 1 && calm(s), done: (_s, m) => m.crept > 1.2 },
  { id: "bench", touch: "Open the bench and join what you found to your gun", keys: "Open the bench and join what you found to your gun", k: ["T"], at: "benchb", by: 9999, when: (s, m) => !(s.cfg?.spec.line < 2 && s.cfg.spec.stop === 0) && m.time > 20 && s.kit.parts.length > 0 && count(s, 9, awake) === 0, done: (_s, m) => m.benched > 0 },
  { id: "swapgun", touch: "The card says if it is better. Pick which gun it replaces, then Swap", keys: "The card says if it is better. 1 or 2 picks which gun it replaces, then swap", k: ["F"], at: "floorgun", by: 9999, when: (s) => !!s.floor && count(s, 7, awake) === 0, done: (_s, m) => m.swaps > 0 },
  { id: "bag", touch: "Your bag is full. Open it to compare, drop or scrap", keys: "Your bag is full. Open it to compare, drop or scrap", k: ["I"], at: "bagb", by: 9999, any: true, when: (s, m) => m.time > 12 && s.kit.guns.length >= BAG_GUNS && count(s, 9, awake) === 0, done: (_s, m) => (m.bagged ?? 0) > 0 },
  { id: "big", touch: "The ring is full. Press it for your big move", keys: "The ring is full. Use your big move", k: ["V"], at: "toll", by: 9999, when: (s) => s.toll >= 1 && count(s, 8, awake) >= 4, done: (_s, m) => m.tolls > 0 },
  { id: "shatter", touch: "No bells left. Press again to burst the one that's ringing", keys: "No bells left. Press again to burst the one that's ringing", k: ["E"], at: "bell", by: 9999, any: true, when: (_s, m) => !!m.canBurst, done: (_s, m) => (m.bursts ?? 0) > 0 },
  { id: "hush", touch: "Quiet now. They search where they last heard you", keys: "Quiet now. They search where they last heard you", k: [], at: "", by: 9999, any: true, read: 4.5, when: (_s, m) => m.hush !== undefined && m.time - m.hush < 5, done: () => false },
];
/** the first ones, which the names of enemies and things wait for */
const early = (l: Lesson) => l.by < 900;
/** nobody near is after you, and the tram isn't being held */
const calm = (s: Sim) => count(s, 11, awake) === 0 && !(s.tramAt > 0), QUIETLY = ["quiet", "creep", "hush", "job"];
export class Teacher {
  el: HTMLElement; private text: HTMLElement; private keys: HTMLElement; private hand: HTMLElement; private left: { l: Lesson; shown: number; cut: number }[]; private cur: { l: Lesson; shown: number; cut: number } | null = null; private cut = false; private at = 0; private gap = 0.6; private first: boolean; private target: HTMLElement | null = null; onDone: () => void = () => {};
  constructor(on: boolean, private touch: () => boolean, private spot: (id: string) => HTMLElement | null, private known: { has(id: string): boolean } = new Set<string>(), private learned: (id: string) => void = () => {}) {
    this.first = on; this.left = LESSONS.filter((l) => (on || l.any) && !known.has("l_" + l.id)).map((l) => ({ l, shown: 0, cut: 0 }));
    this.el = h("div.teach", null, h("div.tp", null, (this.keys = h("span.tk")), (this.text = h("span.tt")), h("button.skip", { onclick: () => this.end(), "aria-label": "Skip the hints" }, "Skip")), (this.hand = h("i.tapper", { "aria-hidden": "true" }, h("i.pulse"), hand())));
  }
  get busy() { return !!this.cur; }
  /** still on the first ones, so nothing else is explained yet */
  get on() { return this.left.some((q) => early(q.l)); }
  private learn(l: Lesson) { this.learned("l_" + l.id); }
  private over() { if (this.first && !this.left.length) { this.first = false; this.onDone(); } }
  private end() { for (const q of this.left) this.learn(q.l); this.left = []; this.hide(); this.over(); }
  /** the hand stays with a thing while the street moves under it */
  private follow() { const e = this.spot("mark"); if (e !== this.target) { this.target?.classList.remove("taught"); this.target = e; e?.classList.add("taught"); } const r = e?.getBoundingClientRect(); if (r) { this.hand.style.left = `${r.left + r.width / 2}px`; this.hand.style.top = `${r.top + (r.height ? r.height / 2 : -40)}px`; } }
  private hide() { this.cur = null; this.target?.classList.remove("taught"); this.target = null; this.el.classList.remove("show"); }
  frame(s: Sim, m: Memo, dt: number, quiet: boolean) {
    if (!this.left.length) { this.over(); return; } if (!quiet || !this.cur) this.at += dt;
    if (this.cur) {
      const c = this.cur, ok = c.l.done(s, m) || (!!c.l.read && this.at > c.l.read); if (quiet || (QUIETLY.includes(c.l.id) && !calm(s))) { // cut short twice, and it isn't said again
        this.el.classList.remove("show"); this.target?.classList.remove("taught"); if (!this.cut) { this.cut = true; if (++c.cut >= 2) { this.left.splice(this.left.indexOf(c), 1); this.learn(c.l); this.hide(); this.gap = 5; this.at = 0; this.cut = false; this.over(); } } return; } if (this.cut) { this.cut = false; this.target?.classList.add("taught"); this.at = Math.min(this.at, 4); } this.el.classList.add("show"); if (c.l.at === "mark" && this.touch()) this.follow();
      if ((ok && this.at > 1.3) || this.at > 11 || (this.at > 3 && ((c.l.id === "drum" && !s.hint) || (c.l.id === "shatter" && !m.canBurst) || (c.l.id === "swapgun" && !s.floor)))) { if (ok || ++c.shown >= 2) { this.left.splice(this.left.indexOf(c), 1); this.learn(c.l); } this.hide(); this.gap = ok ? 0.9 : 5; this.at = 0; this.over(); }
      return;
    }
    // things done without being told are not taught
    this.left = this.left.filter((q) => { if (!q.l.done(s, m)) return true; if (q.l.id === "quiet" ? m.autos > 0 : q.l.id !== "job" || s.sites.length) this.learn(q.l); return false; }); if (!this.left.length) { this.over(); return; } if (quiet || this.at < this.gap) return;
    const q = this.left.find((v) => v.l.when(s, m)) ?? this.left.find((v) => m.time > v.l.by * (1 + v.shown) && (calm(s) || !QUIETLY.includes(v.l.id))); if (!q) return; this.cur = q; this.at = 0;
    const t = this.touch(), l = q.l; this.text.textContent = t ? (m.auto && l.auto) || l.touch : l.keys; this.keys.replaceChildren(...(t ? [] : l.k.map(key)), ...(!t && l.mouse ? [mouse(l.mouse === "right")] : [])); this.el.classList.add("show");
    this.target = this.spot(l.at); this.target?.classList.add("taught"); const r = this.target?.getBoundingClientRect(), on = t && !!r && (r.width > 0 || l.at === "stick" || l.at === "mark"); this.hand.className = `tapper${on ? " on" : ""} ${l.move ?? "tap"}`;
    if (on) { this.hand.style.left = `${r!.left + r!.width / 2}px`; this.hand.style.top = `${r!.top + r!.height / 2}px`; }
  }
}
