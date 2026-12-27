/** Plays one zone from the first step to the tram, and hands back the result and the input record. */
import { ACT_NONE, hearers, target } from "./guide";
import type { ZoneConfig, ZoneResult } from "../core/contract";
import { BELLS, DT } from "../core/data";
import { B } from "../core/contract";
import { NO_INPUT, readInputs, Recorder } from "../core/replay";
import { Sim } from "../core/sim";
import type { Settings } from "../core/meta";
import type { View } from "../render/view";
import type { GameAudio } from "../audio/audio";
import { h, ic } from "../ui/screens/dom";
import { Controls } from "./input";
import { Hud } from "./hud";
import { pauseSheet, resultSheet, why } from "./sheets";
import { Sounds } from "./sound";

export interface PlayDeps { root: HTMLElement; view: View; audio: GameAudio; set: Settings; teach: boolean; met: string[]; onMet(id: string): void; onTaught(): void; autoQuality: boolean; saveSettings(): void; /** for tests: drives the zone instead of the player */ auto?: (s: Sim) => import("../core/contract").Input; /** shows a kept run again: no controls, a bar with the speed and a way out */ watch?: { title: string; inputs: string } }
export interface Played { result: ZoneResult; inputs: string; left: boolean }
export function playZone(cfg: ZoneConfig, d: PlayDeps, zone?: Sim["zone"]): Promise<Played> {
  return new Promise((done, broke) => {
    const { root, view, audio, set } = d, sim = new Sim(cfg, zone), rec = new Recorder(), pad = h("div.pad"); root.replaceChildren(pad); const ctl = new Controls(pad, () => 58 * (set.buttons || 1)); const hud = new Hud(root, ctl, { left: set.left, teach: d.teach, met: d.met, buttons: set.buttons || 1 }), snd = new Sounds(audio);
    hud.onMet = d.onMet; hud.onLesson = d.onTaught; ctl.lefty = set.left; ctl.thumb = set.oneThumb; ctl.reach = (w) => (w === "bell" ? 11 * sim.mods.bellThrow : 8);
    // the switches in Settings, and the device's own wish for less motion
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches; view.shakeOn = !set.shake ? 0 : calm ? 0.25 : 1; view.flashOn = set.flashes; view.resizeTo(); root.classList.toggle("soft", !set.flashes);
    try { view.setZone(sim); } catch (e) { ctl.dispose(); hud.dispose(); throw e; } hud.start(sim); snd.start(sim); document.documentElement.classList.toggle("keys", !matchMedia("(pointer: coarse)").matches); ctl.onFirst = () => audio.unlock();
    // watching: the record plays instead of the player
    let speed = 1, wait = 0, quit = false; const tape = d.watch ? readInputs(d.watch.inputs) : null, feed = tape ? (): import("../core/contract").Input => { const v = tape.next(); if (v.done) { quit = true; return NO_INPUT; } return v.value; } : d.auto;
    if (d.watch) { root.classList.add("watching"); ctl.enabled = false; const sp = h("button.wsp", { "aria-label": "Speed", onclick: () => { speed = speed === 1 ? 2 : speed === 2 ? 4 : 1; sp.textContent = `${speed}x`; } }, "1x"); root.append(h("div.watchbar", null, ic("replay", 20), h("b", null, d.watch.title), sp, h("button.wst", { onclick: () => { quit = true; } }, "Stop"))); }
    let acc = 0, last = performance.now(), raf = 0, paused = false, over = 0, sheet: HTMLElement | null = null, stop = 0, now = 0, drafting = false, ended = false, bad = 0, lastHit = "", lost = false, showAt = 0; let tgt: ReturnType<typeof target> = null, tT = 0, heard: Set<number> | null = null, heardT = 0, aimed: { x: number; y: number; n: number; what: string } | null = null, downs: number[] = [], beatAt = -9, slowFor = 0, mx = 0, my = 0;
    const buzz = (ms: number | number[]) => { if (set.vibrate) try { navigator.vibrate?.(ms); } catch { /* not allowed here */ } };
    const stopAll = () => { ended = true; cancelAnimationFrame(raf); snd.end(); ctl.dispose(); hud.dispose(); document.removeEventListener("visibilitychange", vis); window.removeEventListener("resize", size); root.removeEventListener("pointerup", second); root.removeEventListener("click", echo, true); view.r.domElement.removeEventListener("webglcontextlost", gone); view.r.domElement.removeEventListener("webglcontextrestored", back); };
    const finish = () => { if (ended || (showAt && performance.now() - showAt < 350)) return; stopAll(); done({ result: sim.result(), inputs: rec.text(), left: sim.over === "left" }); };
    const close = () => { if (lost) return; sheet?.remove(); sheet = null; paused = false; ctl.enabled = true; last = performance.now(); audio.resume(); };
    const pause = () => {
      if (sim.over || ended || d.watch) return; if (paused) { close(); return; } paused = true; ctl.enabled = false; ctl.release(); snd.hush();
      sheet = pauseSheet(sim, { set, touch: ctl.touch, hold: ctl.holdFire, ranked: cfg.ranked, resume: close, leave: () => { close(); ctl.quit = true; }, volume: (k, v) => { set[k] = v; audio.volumes[k] = v; d.saveSettings(); }, holdFire: (on) => { ctl.holdFire = on; } }); root.append(sheet); (sheet.querySelector(".main") as HTMLElement)?.focus?.();
    };
    hud.onPause = pause; ctl.onPause = pause; ctl.onKeyPick = (k) => { if (sim.draft && !paused && (k <= sim.draft.length || k > 3)) ctl.pick = k; };
    ctl.onOk = () => (sheet?.querySelector(".main") as HTMLElement | null)?.click();
    // a press a moment before its button is ready is kept; one that can't work is answered
    ctl.can = (b) => { if (b === B.dash) return sim.dashCd <= 0 && sim.dashT <= 0 ? "yes" : sim.dashCd < 0.3 ? "soon" : "no"; if (b === B.bell) return sim.bellCharges > 0 ? "yes" : sim.bellCdMax() - sim.bellCd < 0.3 ? "soon" : "no"; return sim.gadget && sim.gadgets > 0 && !sim.carry && (sim.gadget !== "medkit" || sim.hp < sim.maxHp - 1) ? "yes" : "no"; };
    ctl.onDeny = (b) => { hud.deny(b === B.dash ? "dash" : b === B.bell ? "bell" : "gad"); snd.deny(); };
    // while one thumb stays on the stick, browsers send no click for the other one. The cards and plates answer it all the same
    let twin: Element | null = null, twinAt = 0; const second = (e: PointerEvent) => { if (e.isPrimary || e.pointerType !== "touch") return; const b = (e.target as Element | null)?.closest?.(".draft button, .over button"), on = document.elementFromPoint?.(e.clientX, e.clientY); if (!b || (on && !b.contains(on))) return; (b as HTMLElement).click(); twin = b; twinAt = performance.now(); }, echo = (e: Event) => { if (e.isTrusted && twin && performance.now() - twinAt < 500 && twin.contains(e.target as Node)) { e.stopImmediatePropagation(); e.preventDefault(); twin = null; } };
    root.addEventListener("pointerup", second); root.addEventListener("click", echo, true);
    const vis = () => { if (document.hidden) { if (!paused && !sim.over) pause(); ctl.release(); audio.suspend(); } else if (!paused) audio.resume(); };
    // a click outside the game, or another window, on a computer. A phone only loses focus when it also hides the page
    ctl.onBlur = () => { if (!ctl.touch && !paused && !sim.over && !d.auto) pause(); }; document.addEventListener("visibilitychange", vis);
    const size = () => { view.resizeTo(); if (paused && !lost) view.again(); };
    // phones may take the graphics card away in the background. Stand still until it is back, then draw the zone again
    const gone = (e: Event) => { e.preventDefault(); lost = true; if (!paused) pause(); }, back = () => { lost = false; try { view.restored(sim); } catch (e) { stopAll(); broke(e); } }; view.r.domElement.addEventListener("webglcontextlost", gone); view.r.domElement.addEventListener("webglcontextrestored", back);
    window.addEventListener("resize", size); pad.addEventListener("pointermove", (e) => { if (e.pointerType !== "mouse") return; mx = e.clientX; my = e.clientY; ctl.mouse.used = true; });
    const results = () => { ctl.enabled = false; ctl.release(); showAt = performance.now();
      const r = sim.result(), ok = r.cleared, night = sim.job === "endless"; audio.music("none"); audio.sting(ok || night ? "victory" : "defeat");
      sheet = resultSheet(sim, r, { hurts: hud.hurts, caches: sim.caches.length > 0 && sim.caches.every((c) => c.open), why: why(lastHit), still: hud.still }, finish); root.append(sheet); (sheet.querySelector(".main") as HTMLElement)?.focus?.();
    };
    const tick = (at: number) => {
      raf = requestAnimationFrame(tick); const real = Math.max(0, (at - last) / 1000); last = at; ctl.poll(); if (paused || lost) return;
      try { frame(real); bad = 0; } catch (e) { if (!bad++) console.error(e); if (bad > 30) { stopAll(); broke(e); } }
    };
    const frame = (real: number) => {
      let dt = Math.min(0.1, real); now += dt;
      if (d.autoQuality && !sim.draft && !sim.over) view.tune(real);
      // the street slides under a mouse that lies still, so look up what it points at every frame
      if (ctl.mouse.used) { const p = view.pick(mx, my); ctl.mouse.dx = p.x - sim.x; ctl.mouse.dy = p.y - sim.y; }
      if (stop > 0) { stop -= dt; dt *= 0.12; } else if (slowFor > 0) { slowFor -= dt; dt *= 0.3; } if (set.slow && !cfg.ranked) dt *= 0.8; if (sim.over === "down") dt *= over < 0.7 ? 0.35 : 1;
      if (quit) { stopAll(); root.classList.remove("watching"); done({ result: sim.result(), inputs: "", left: true }); return; } dt *= speed;
      acc += sim.draft ? 0 : dt;
      if (sim.draft) { if (!drafting) { drafting = true; wait = 1.1; audio.music("draft"); } if (d.watch) wait -= dt; if (feed && (!d.watch || wait <= 0)) { ctl.pick = feed(sim).pick; wait = 0.5; } if (ctl.pick) { const i = { ...ACT_NONE, pick: ctl.pick }; ctl.pick = 0; ctl.take(); rec.add(i); sim.step(i); hud.events(sim.ev, sim); snd.events(sim.ev, sim); view.consume(sim.ev, sim); if (!sim.draft) { drafting = false; audio.music(sim.foes.some((f) => f.d.boss && f.st > 0) || sim.job === "boss" ? "boss" : "zone"); acc = 0; } } }
      while (acc >= DT && !sim.draft) { acc -= DT; if (sim.over) { acc = 0; break; } const i = feed ? feed(sim) : ctl.take(); if (quit) break; rec.add(i); sim.step(i); const ev = sim.ev; view.consume(ev, sim); hud.events(ev, sim); snd.events(ev, sim); for (const e of ev) { if (e.t === "hurt") lastHit = e.k ?? ""; if (e.t === "kill") { downs.push(now); while (downs[0] < now - 0.3) downs.shift(); if (downs.length >= 8 && now - beatAt > 4 && !hud.still) { beatAt = now; slowFor = 0.3; downs = []; } } if (e.t === "blast" || e.t === "crash") { if (set.flashes) stop = Math.max(stop, 0.06); buzz(45); } else if (e.t === "hurt") buzz(30); else if (e.t === "takedown") { stop = Math.max(stop, 0.05); buzz(18); } else if (e.t === "stir" || e.t === "bossdown") buzz([30, 40, 30]); else if (e.t === "ring") buzz(20); } }
      tT -= dt; if (tT <= 0) { tT = 0.2; tgt = target(sim); view.guide = tgt && tgt.d > 3.4 ? tgt.a : null; }
      // where a throw would land: while dragging a button, holding a gamepad stick over, or faintly under the mouse
      const pa = ctl.padAim, m = ctl.mouse, a = ctl.aim?.live ? ctl.aim : pa ? { what: "bell" as const, ...pa } : null; view.aim = null; aimed = null;
      if (!sim.over && !sim.draft) {
        if (a) {
          const R = ctl.reach(a.what), q = Math.max(1, Math.round(a.d * 15)) / 15, o = sim.landing(sim.x + a.dx * q * R, sim.y + a.dy * q * R), bell = a.what === "bell", ready = (bell ? sim.bellCharges : sim.gadgets) > 0, reach = bell ? BELLS[sim.bell].reach * sim.mods.bellReach * cfg.stats.bellReach : sim.gadget === "barricade" ? 1.4 : 3;
          heardT -= real; if (heardT <= 0 || !heard) { heardT = 0.1; if (bell) heard = hearers(sim, o.x, o.y, reach); else { heard = new Set(); for (const f of sim.foes) if ((f.x - o.x) ** 2 + (f.y - o.y) ** 2 < reach * reach) heard.add(f.id); } }
          view.aim = { x: o.x, y: o.y, r: bell ? 0.9 : reach, reach, arc: true, faint: !ready, heard }; aimed = { x: o.x, y: o.y, n: heard.size, what: a.what };
        } else { heard = null; if (m.used && !ctl.touch && sim.bellCharges > 0) { const R = ctl.reach("bell"), l = Math.hypot(m.dx, m.dy) || 1, q = Math.min(R, l) / l, o = sim.landing(sim.x + m.dx * q, sim.y + m.dy * q); view.aim = { x: o.x, y: o.y, r: 0.8, faint: true }; } }
      }
      view.render(sim, sim.draft || sim.over ? 1 : acc / DT, dt); hud.frame(sim, now, dt, tgt, view, aimed); snd.frame(sim, dt);
      if (sim.over && !sheet) { over += dt; if (d.watch) { if (over > 1.6) { stopAll(); root.classList.remove("watching"); done({ result: sim.result(), inputs: "", left: false }); } } else if (sim.over === "left") finish(); else if (over > (sim.over === "cleared" ? 1.1 : 2)) results(); }
    };
    raf = requestAnimationFrame(tick);
  });
}
