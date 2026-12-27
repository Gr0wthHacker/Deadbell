/** Plays one zone from the first step to the tram, and hands back the result and the input record. */
import { ACT_NONE, target } from "./guide";
import type { ZoneConfig, ZoneResult } from "../core/contract";
import { DT, FOES, JOBS } from "../core/data";
import { FAMILIES, FIND_BY_ID } from "../core/finds";
import { Recorder } from "../core/replay";
import { Sim } from "../core/sim";
import type { Settings } from "../core/meta";
import type { View } from "../render/view";
import type { GameAudio } from "../audio/audio";
import { h, ic, n } from "../ui/screens/dom";
import { Controls } from "./input";
import { Hud } from "./hud";
import { Sounds } from "./sound";

export interface PlayDeps { root: HTMLElement; view: View; audio: GameAudio; set: Settings; teach: boolean; met: string[]; onMet(id: string): void; onTaught(): void; autoQuality: boolean; saveSettings(): void; /** for tests: drives the zone instead of the player */ auto?: (s: Sim) => import("../core/contract").Input }
export interface Played { result: ZoneResult; inputs: string; left: boolean }
const PARTS: [keyof ZoneResult["parts"], string][] = [["kills", "Hushed put down"], ["peals", "Peals"], ["job", "Job"], ["side", "Extra work"], ["caches", "Caches"], ["time", "Time to spare"], ["health", "Health left"], ["rules", "Zone rule"]];

const OTHER: Record<string, string> = { fire: "Fire", shock: "A live cable", crush: "A falling crane load", tram: "A passing tram", boom: "A blast you stood too near", acid: "Acid from a Blister", spit: "Spit", spores: "Spores", cold: "The cold", slam: "A ground slam" };
const WHY = (k: string) => FOES[k as keyof typeof FOES]?.name ?? OTHER[k] ?? "";
export function playZone(cfg: ZoneConfig, d: PlayDeps, zone?: Sim["zone"]): Promise<Played> {
  return new Promise((done, broke) => {
    const { root, view, audio, set } = d, sim = new Sim(cfg, zone), rec = new Recorder(), pad = h("div.pad"); root.replaceChildren(pad); const ctl = new Controls(pad, () => 58 * (set.buttons || 1)); const hud = new Hud(root, ctl, { left: set.left, teach: d.teach, met: d.met, buttons: set.buttons || 1 }), snd = new Sounds(audio);
    hud.onMet = d.onMet; hud.onLesson = d.onTaught; ctl.lefty = set.left; ctl.thumb = set.oneThumb; ctl.reach = (w) => (w === "bell" ? 11 * sim.mods.bellThrow : 8);
    // the switches in Settings, and the device's own wish for less motion
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches; view.shakeOn = !set.shake ? 0 : calm ? 0.25 : 1; view.flashOn = set.flashes; view.resizeTo(); root.classList.toggle("soft", !set.flashes);
    try { view.setZone(sim); } catch (e) { ctl.dispose(); hud.dispose(); throw e; } hud.start(sim); snd.start(sim); document.documentElement.classList.toggle("keys", !matchMedia("(pointer: coarse)").matches); ctl.onFirst = () => audio.unlock();
    let acc = 0, last = performance.now(), raf = 0, paused = false, over = 0, sheet: HTMLElement | null = null, stop = 0, now = 0, drafting = false, ended = false, bad = 0, lastHit = "", lost = false, showAt = 0; let tgt: ReturnType<typeof target> = null, tT = 0;
    const buzz = (ms: number | number[]) => { if (set.vibrate) try { navigator.vibrate?.(ms); } catch { /* not allowed here */ } };
    const stopAll = () => { ended = true; cancelAnimationFrame(raf); snd.end(); ctl.dispose(); hud.dispose(); document.removeEventListener("visibilitychange", vis); window.removeEventListener("resize", size); view.r.domElement.removeEventListener("webglcontextlost", gone); view.r.domElement.removeEventListener("webglcontextrestored", back); };
    const finish = () => { if (ended || (showAt && performance.now() - showAt < 350)) return; stopAll(); done({ result: sim.result(), inputs: rec.text(), left: sim.over === "left" }); };
    const close = () => { if (lost) return; sheet?.remove(); sheet = null; paused = false; ctl.enabled = true; last = performance.now(); audio.resume(); };
    const pause = () => {
      if (sim.over || ended) return; if (paused) { close(); return; } paused = true; ctl.enabled = false; ctl.release(); snd.hush(); let sure = false; const vol = (k: "music" | "sfx", t: string) => h("label", null, h("span", { style: "width:64px" }, t), h("input", { type: "range", min: "0", max: "1", step: "0.05", value: String(set[k]), oninput: (e: Event) => { set[k] = Number((e.target as HTMLInputElement).value); audio.volumes[k] = set[k]; d.saveSettings(); } }));
      const quit = h("button.side.danger", { onclick: () => { if (!sure) { sure = true; quit.textContent = cfg.ranked ? "Leave? This try is used up" : "Leave? This zone counts as lost"; return; } close(); ctl.quit = true; } }, "Leave the zone");
      sheet = h("div.over", null, h("div.sheet.scr", { style: "padding:18px 16px;min-height:0" }, h("h1", null, "Paused"), h("p.muted", null, JOBS[sim.job].brief), h("button.main", { onclick: close }, "Carry on"), sim.finds.length ? h("div.chips", null, [...new Set(sim.finds)].map((f) => h("span", { class: "f-" + FIND_BY_ID[f].fam, title: FIND_BY_ID[f].line }, `${FIND_BY_ID[f].name}${sim.finds.filter((q) => q === f).length > 1 ? " ×" + sim.finds.filter((q) => q === f).length : ""}`)), [...sim.chimes].map((c) => h("span", { class: "f-" + c, style: "background:#3a2c14" }, `${FAMILIES[c].chime}: ${FAMILIES[c].chimeLine}`))) : h("p.small.muted", { style: "margin-top:12px" }, "No finds yet. They come with each level and in blue caches"),
        vol("music", "Music"), vol("sfx", "Sounds"), h("label", null, h("input", { type: "checkbox", style: "flex:none;width:22px;height:22px", checked: ctl.holdFire, onchange: (e: Event) => { ctl.holdFire = (e.target as HTMLInputElement).checked; } }), "Hold fire"), h("p.small.muted", null, ctl.touch ? "Bell and gadget: tap to throw at the best spot, or drag to aim. Weapon: tap to swap, press and hold to hold fire." : "Move WASD, creep Shift, dash Space, bell E or click, gadget F, swap X, set off G, hold fire C."), quit)); root.append(sheet); (sheet.querySelector(".main") as HTMLElement)?.focus?.();
    };
    hud.onPause = pause; ctl.onPause = pause; ctl.onKeyPick = (k) => { if (sim.draft && (k <= sim.draft.length || k > 3)) ctl.pick = k; };
    const vis = () => { if (document.hidden) { if (!paused && !sim.over) pause(); ctl.release(); audio.suspend(); } else if (!paused) audio.resume(); };
    // a click outside the game, or another window, on a computer. A phone only loses focus when it also hides the page
    ctl.onBlur = () => { if (!ctl.touch && !paused && !sim.over && !d.auto) pause(); }; document.addEventListener("visibilitychange", vis);
    const size = () => { view.resizeTo(); if (paused && !lost) view.again(); };
    // phones may take the graphics card away in the background. Stand still until it is back, then draw the zone again
    const gone = (e: Event) => { e.preventDefault(); lost = true; if (!paused) pause(); }, back = () => { lost = false; try { view.restored(sim); } catch (e) { stopAll(); broke(e); } }; view.r.domElement.addEventListener("webglcontextlost", gone); view.r.domElement.addEventListener("webglcontextrestored", back);
    window.addEventListener("resize", size); pad.addEventListener("pointermove", (e) => { if (e.pointerType !== "mouse") return; const p = view.pick(e.clientX, e.clientY); ctl.mouse = { dx: p.x - sim.x, dy: p.y - sim.y, used: true }; });
    const results = () => { ctl.enabled = false; ctl.release(); showAt = performance.now();
      const r = sim.result(), ok = r.cleared, night = sim.job === "endless"; audio.music("none"); audio.sting(ok || night ? "victory" : "defeat");
      sheet = h("div.over", null, h("div.sheet.scr", { style: "padding:18px 16px;min-height:0" }, h("h1", null, ok ? "On the tram" : night ? "The night took you" : sim.on("lasttram") && sim.hp > 0 ? "The last tram left" : "You went down"), !ok && sim.hp <= 0 && !!WHY(lastHit) && h("p.muted", null, `Last hit: ${WHY(lastHit)}`), h("div.total", null, n(r.score)), PARTS.filter(([k]) => r.parts[k] > 0).map(([k, t]) => h("div.line", null, h("span", null, t), h("b", null, n(r.parts[k])))), h("div.line", null, h("span", null, "Killed by the city, not you"), h("b", null, `${r.hazardKills} of ${r.kills}`)), r.bestPeal > 1 && h("div.line", null, h("span", null, "Longest peal"), h("b", null, String(r.bestPeal))), h("div.line", null, h("span", null, "Time"), h("b", null, `${Math.floor(r.seconds / 60)}:${String(Math.floor(r.seconds % 60)).padStart(2, "0")}`)), h("button.main", { onclick: finish }, ic("next", 20), "Continue"))); root.append(sheet); (sheet.querySelector(".main") as HTMLElement)?.focus?.();
    };
    const tick = (at: number) => {
      raf = requestAnimationFrame(tick); const real = Math.max(0, (at - last) / 1000); last = at; ctl.poll(); if (paused || lost) return;
      try { frame(real); bad = 0; } catch (e) { if (!bad++) console.error(e); if (bad > 30) { stopAll(); broke(e); } }
    };
    const frame = (real: number) => {
      let dt = Math.min(0.1, real); now += dt;
      if (d.autoQuality && !sim.draft && !sim.over) view.tune(real);
      if (stop > 0) { stop -= dt; dt *= 0.12; } if (set.slow && !cfg.ranked) dt *= 0.8; if (sim.over === "down") dt *= over < 0.7 ? 0.35 : 1;
      acc += sim.draft ? 0 : dt;
      if (sim.draft) { if (!drafting) { drafting = true; audio.music("draft"); } if (d.auto) ctl.pick = d.auto(sim).pick; if (ctl.pick) { const i = { ...ACT_NONE, pick: ctl.pick }; ctl.pick = 0; ctl.take(); rec.add(i); sim.step(i); hud.events(sim.ev, sim); snd.events(sim.ev, sim); view.consume(sim.ev, sim); if (!sim.draft) { drafting = false; audio.music(sim.foes.some((f) => f.d.boss && f.st > 0) || sim.job === "boss" ? "boss" : "zone"); acc = 0; } } }
      while (acc >= DT && !sim.draft) { acc -= DT; if (sim.over) { acc = 0; break; } const i = d.auto ? d.auto(sim) : ctl.take(); rec.add(i); sim.step(i); const ev = sim.ev; view.consume(ev, sim); hud.events(ev, sim); snd.events(ev, sim); for (const e of ev) { if (e.t === "hurt") lastHit = e.k ?? ""; if (e.t === "blast" || e.t === "crash") { if (set.flashes) stop = Math.max(stop, 0.06); buzz(45); } else if (e.t === "hurt") buzz(30); else if (e.t === "takedown") { stop = Math.max(stop, 0.05); buzz(18); } else if (e.t === "stir" || e.t === "bossdown") buzz([30, 40, 30]); else if (e.t === "ring") buzz(20); } }
      tT -= dt; if (tT <= 0) { tT = 0.2; tgt = target(sim); view.guide = tgt && tgt.d > 3.4 ? tgt.a : null; }
      // where a throw would land: while dragging a button, holding a gamepad stick over, or faintly under the mouse
      const pa = ctl.padAim, m = ctl.mouse, a = ctl.aim?.live ? ctl.aim : pa ? { what: "bell" as const, ...pa } : null; view.aim = null;
      if (!sim.over && !sim.draft) { if (a) { const R = ctl.reach(a.what), q = Math.max(1, Math.round(a.d * 15)) / 15, o = sim.landing(sim.x + a.dx * q * R, sim.y + a.dy * q * R); view.aim = { x: o.x, y: o.y, r: a.what === "bell" ? 1.1 : 1.8, faint: (a.what === "bell" ? sim.bellCharges : sim.gadgets) < 1 }; } else if (m.used && !ctl.touch && sim.bellCharges > 0) { const R = ctl.reach("bell"), l = Math.hypot(m.dx, m.dy) || 1, q = Math.min(R, l) / l, o = sim.landing(sim.x + m.dx * q, sim.y + m.dy * q); view.aim = { x: o.x, y: o.y, r: 0.8, faint: true }; } }
      view.render(sim, sim.draft || sim.over ? 1 : acc / DT, dt); hud.frame(sim, now, dt, tgt, view); snd.frame(sim, dt);
      if (sim.over && !sheet) { over += dt; if (sim.over === "left") finish(); else if (over > (sim.over === "cleared" ? 1.1 : 2)) results(); }
    };
    raf = requestAnimationFrame(tick);
  });
}
