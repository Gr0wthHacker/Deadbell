/** A stand-in player for balance tests and for the "Par" scores. It only sees what a player could see. */
import { B, type Input } from "./contract";
import { angDiff, datan2, dcos, dsin, TAU } from "./dmath";
import { walk } from "./gen/build";
import type { FoeE, Sim } from "./sim";
import { St } from "./sim";

export interface BotStyle { name: string; quiet: number; greed: number; skill: number }
export const BOTS: BotStyle[] = [
  { name: "careful", quiet: 0.8, greed: 0.3, skill: 0.7 },
  { name: "mixed", quiet: 0.35, greed: 0.6, skill: 0.75 },
  { name: "loud", quiet: 0, greed: 0.8, skill: 0.7 },
  { name: "new", quiet: 0.1, greed: 0.4, skill: 0.3 },
];
export class Bot {
  private field: Uint16Array = new Uint16Array(0); private key = ""; private think = 0; private last: Input = { dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 0 }; private stuck = 0; private sx = 0; private sy = 0; private wig = 0; private r = 12345; private skip = new Set<string>(); private goalT = 0;
  constructor(public st: BotStyle, seed = 1) { this.r = (seed * 7919 + 1) >>> 0; }
  private f() { this.r = (Math.imul(this.r, 1664525) + 1013904223) >>> 0; return this.r / 4294967296; }
  private goal(s: Sim): { x: number; y: number; k: string; stay: number } {
    const e = s.zone.exit, d = (q: { x: number; y: number }) => (q.x - s.x) ** 2 + (q.y - s.y) ** 2, low = s.hp < s.maxHp * 0.55;
    if (s.carry) return { ...e, k: "exit", stay: 1 };
    const caches = s.caches.filter((c) => !c.open && !this.skip.has("c" + c.x)).sort((a, b) => d(a) - d(b));
    const meds = caches.find((c) => c.k === "meds");
    if (low && meds && d(meds) < 900) return { ...meds, k: "c" + meds.x, stay: 0.3 };
    if (s.exitOpen) { const c = caches[0]; if (c && this.st.greed > 0.7 && s.tramAt < 0 && d(c) < 150) return { ...c, k: "c" + c.x, stay: 0.3 }; return { ...e, k: "exit", stay: 1.5 }; }
    if (caches[0] && d(caches[0]) < 60 + 240 * this.st.greed) return { ...caches[0], k: "c" + caches[0].x, stay: 0.3 };
    const side = s.sites.filter((q) => q.side && !q.done && !this.skip.has("s" + q.x)).sort((a, b) => d(a) - d(b))[0];
    if (side && d(side) < 500 * this.st.greed) return { x: side.x, y: side.y, k: "s" + side.x, stay: 1.5 };
    const js = s.sites.filter((q) => !q.side && !q.done);
    if (s.job === "escort") { const a = s.allies.find((q) => q.k.startsWith("survivor") && !q.found && !q.dead); if (a) return { x: a.x, y: a.y, k: "a" + a.id, stay: 0.5 }; return { ...e, k: "exit", stay: 1 }; }
    if (js.length) { js.sort((a, b) => d(a) - d(b)); const q = js[0], far = q.k === "marked" || q.k === "boss" ? 6 : q.k === "nest" ? 5 : 1.4; return { x: q.x, y: q.y, k: "j" + q.k + q.foe + Math.round(q.x / 4) + Math.round(q.y / 4), stay: far }; }
    if (s.job === "gather" || s.job === "endless") { const h = s.haz.filter((q) => (q.k === "drum" && !q.st) || (q.k === "car" && q.st < 3) || (q.k === "cable" && q.charge > 10) || (q.k === "crane" && !q.st) || (q.k === "oil" && !q.st) || (q.k === "gas" && !q.st)).sort((a, b) => d(a) - d(b))[0]; if (h && s.t % 30 < 22) return { x: h.x, y: h.y, k: "h" + h.i, stay: h.k === "car" ? 9 : 7.5 }; }
    if (caches[0]) return { ...caches[0], k: "c" + caches[0].x, stay: 0.3 };
    const g = s.zone.gathers; const q = g[Math.floor(s.t / 14) % Math.max(1, g.length)] ?? e; return { x: q.x, y: q.y, k: "g" + q.x, stay: 2 };
  }
  input(s: Sim): Input {
    if (s.draft) { const n = s.draft.length; return { dir: 0, mag: 0, b: 0, aim: 0, dist: 0, pick: 1 + Math.floor(this.f() * n) }; }
    if (--this.think > 0) return { ...this.last, b: this.last.b & B.hold };
    this.think = this.st.skill > 0.5 ? 4 : 8;
    const g = this.goal(s);
    const mk = g.k + (s.solid === s.solid ? "" : "");
    if (mk !== this.key || s.tick % 240 < 5) { if (mk !== this.key) this.goalT = s.t; this.key = mk; const [cx, cy] = open(s, g.x, g.y); this.field = walk(s.solid, s.w, s.h, cx, cy); }
    if (s.t - this.goalT > 45 && !g.k.startsWith("j") && !g.k.startsWith("a") && g.k !== "exit") this.skip.add(g.k);
    // threats
    let rx = 0, ry = 0, n = 0, close = 0, wind: FoeE | null = null, unaware = 0, nd = 99;
    s.near(s.x, s.y, 9, (f, d2) => {
      if (f.k === "nest") return; const d = Math.sqrt(d2) || 0.1;
      if (f.st === St.hunt || f.st === St.wind) { n++; if (d < nd) nd = d; const w = 1 / (d * d); rx -= ((f.x - s.x) / d) * w; ry -= ((f.y - s.y) / d) * w; if (d < 2.2) close++; if (f.st === St.wind && d < f.d.reach + 1 && f.k !== "gob") wind = f; } else if (f.k !== "low") unaware++;
    });
    for (const q of s.danger) { const d = Math.sqrt((q.x - s.x) ** 2 + (q.y - s.y) ** 2); if (d < q.r + 0.6) { rx += ((s.x - q.x) / (d || 0.1)) * 3; ry += ((s.y - q.y) / (d || 0.1)) * 3; if (q.at - s.t < 0.3) wind = s.foes[0] ?? null; } }
    for (const q of s.fires) { const d = Math.sqrt((q.x - s.x) ** 2 + (q.y - s.y) ** 2); if (d < q.r + 0.5) { rx += ((s.x - q.x) / (d || 0.1)) * 2; ry += ((s.y - q.y) / (d || 0.1)) * 2; } }
    s.zone.rails.forEach((r, i) => { if (Math.abs(r.y - s.y) < 2.2 && s.nextTram[i] - s.t < 2.2) ry += (s.y >= r.y ? 1 : -1) * 4; }); for (const q of s.trams) if (Math.abs(q.y - s.y) < 2.4) ry += (s.y >= q.y ? 1 : -1) * 4;
    let crowd = 0; for (const f of s.foes) if (f.k !== "nest" && (f.x - g.x) ** 2 + (f.y - g.y) ** 2 < 360) crowd++;
    let b = 0; const sk = this.f() < this.st.skill;
    const gd = Math.sqrt((g.x - s.x) ** 2 + (g.y - s.y) ** 2);
    // tools
    if (sk && s.bellCharges > 0 && (n >= 5 || (n >= 3 && s.hp < s.maxHp * 0.6) || (close >= 2) || (s.job === "vault" && s.sites.some((q) => q.k === "vault" && q.foe === 1)) || ((s.job === "gather" || s.job === "endless") && g.k[0] === "h" && gd < 10.5 && gd > 6 && crowd >= 4) || (g.k === "exit" && s.tramAt > 0 && n >= 3) || s.foes.some((f) => f.k === "choir" && f.vuln <= 0 && f.st !== St.sleep && Math.abs(f.x - s.x) < 13) || s.foes.some((f) => f.d.boss && f.st !== St.sleep && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 80))) b |= B.bell;
    if (sk && s.gadget && s.gadgets > 0 && ((s.gadget === "medkit" && s.hp < s.maxHp * 0.5) || (s.gadget !== "medkit" && n >= 5 && nd > 1.6))) b |= B.gadget;
    if (sk && s.hint && s.hint.n >= (s.job === "gather" ? 3 : 4)) { const h = s.haz[s.hint.i], hd = Math.sqrt((h.x - s.x) ** 2 + (h.y - s.y) ** 2); if (hd > (h.k === "car" ? 6.2 : h.k === "gas" ? 1.5 : 5) || s.hint.label === "alarm") b |= B.trigger; }
    if (wind && sk && s.dashCd <= 0 && !s.carry) b |= B.dash;
    if (s.weapons.length > 1 && s.ammo[s.wi] <= 0 && n > 0 && s.ammo[s.wi ^ 1] > 0 && this.f() < 0.5) b |= B.swap;
    // moving
    const cx = Math.floor(s.x), cy = Math.floor(s.y); let bv = this.field[cy * s.w + cx], gx = 0, gy = 0;
    if (gd > g.stay) {
      let px = s.x, py = s.y, ix = cx, iy = cy; for (let k = 0; k < 3; k++) { let ox = 0, oy = 0; for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) { if ((!x && !y) || s.sol(ix + x, iy + y) || (x && y && (s.sol(ix + x, iy) || s.sol(ix, iy + y)))) continue; const v = this.field[(iy + y) * s.w + ix + x]; if (v < bv) { bv = v; ox = x; oy = y; } } if (!ox && !oy) break; ix += ox; iy += oy; px = ix + 0.5; py = iy + 0.5; if (k === 0) { gx = px - s.x; gy = py - s.y; } } gx = px - s.x; gy = py - s.y; if (gd < 1.8 && s.los(s.x, s.y, g.x, g.y)) { gx = g.x - s.x; gy = g.y - s.y; }
      const L = Math.sqrt(gx * gx + gy * gy) || 1; gx /= L; gy /= L;
    }
    // rush the job when calm; keep distance when pressed
    const working = gd < 2.2 && (g.k[0] === "j" || g.k[0] === "s" || g.k === "exit"); let fear = Math.min(1.6, n * 0.14 + close * 0.55) * (s.hp < s.maxHp * 0.4 ? 1.5 : 1) * (0.5 + this.st.skill * 0.7); if (working) fear *= close ? 0.9 : 0.25; if (s.job === "boss" || s.job === "hunt") fear *= 1.1;
    const rl = Math.sqrt(rx * rx + ry * ry); let dx = gx, dy = gy;
    if (rl > 0.001) { dx += (rx / rl) * fear * 1.5; dy += (ry / rl) * fear * 1.5; const side = this.f() < 0.02 ? -1 : 1; if (n > 2 && !working) { dx += (-ry / rl) * 0.5 * side; dy += (rx / rl) * 0.5 * side; } }
    // don't walk into walls or cable puddles
    let L = Math.sqrt(dx * dx + dy * dy); let mag: 0 | 1 | 2 = 0, a = 0;
    if (L > 0.12) {
      a = datan2(dy, dx); let best = -9, ba = a;
      for (let k = 0; k < 16; k++) { const q = (k / 16) * TAU; let v = 1.6 - Math.abs(angDiff(a, q)); for (const r of [0.6, 1.1, 1.7]) { const X = s.x + dcos(q) * r, Y = s.y + dsin(q) * r; if (s.sol(Math.floor(X), Math.floor(Y))) v -= 1.5 / r; for (const h of s.haz) if (h.k === "cable" && h.st === 0 && (h.x - X) ** 2 + (h.y - Y) ** 2 < 6.2) v -= 1; } if (v > best) { best = v; ba = q; } }
      a = ba; mag = n === 0 && this.st.quiet > 0 && unaware > 0 && this.f() < 0.35 + this.st.quiet ? 1 : 2; if (n === 0 && this.st.quiet > 0.6 && s.stir > 1.5) mag = 1;
    }
    if (this.st.quiet > 0.6 && n <= 1 && nd > 3) b |= B.hold;
    // unstick
    if (s.tick - this.stuck > 40) { if (mag && (s.x - this.sx) ** 2 + (s.y - this.sy) ** 2 < 0.25) this.wig = 6; this.stuck = s.tick; this.sx = s.x; this.sy = s.y; }
    if (this.wig > 0) { this.wig--; a = this.f() * TAU; mag = 2; }
    L = 0; this.last = { dir: Math.round((a / TAU) * 64) & 63, mag, b, aim: 0, dist: 0, pick: 0 };
    return this.last;
  }
}
function open(s: Sim, x: number, y: number): [number, number] { const cx = Math.floor(x), cy = Math.floor(y); for (let r = 0; r < 4; r++) for (let oy = -r; oy <= r; oy++) for (let ox = -r; ox <= r; ox++) if (!s.sol(cx + ox, cy + oy)) return [cx + ox, cy + oy]; return [cx, cy]; }
