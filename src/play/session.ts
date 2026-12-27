/** Plays one zone from the first step to the tram, and hands back the result and the input record. */
import { ACT_NONE, target } from "./guide";
import type { ZoneConfig, ZoneResult } from "../core/contract";
import { DT, JOBS } from "../core/data";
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

export function playZone(cfg: ZoneConfig, d: PlayDeps, zone?: Sim["zone"]): Promise<Played> {
  return new Promise((done) => {
    const { root, view, audio, set } = d, sim = new Sim(cfg, zone), rec = new Recorder(), pad = h("div.pad"); root.replaceChildren(pad); const ctl = new Controls(pad, () => 58 * (set.buttons || 1)); const hud = new Hud(root, ctl, { left: set.left, teach: d.teach, met: d.met, buttons: set.buttons || 1 }), snd = new Sounds(audio);
    hud.onMet = d.onMet; hud.onLesson = d.onTaught; view.shakeOn = set.shake ? 1 : 0; view.setZone(sim); hud.start(sim); snd.start(sim); document.documentElement.classList.toggle("keys", !matchMedia("(pointer: coarse)").matches); ctl.onFirst = () => audio.unlock();
    let acc = 0, last = performance.now(), raf = 0, paused = false, over = 0, sheet: HTMLElement | null = null, stop = 0, now = 0, drafting = false, slowFrames = 0, frames = 0, warm = 0, ended = false; let tgt: ReturnType<typeof target> = null, tT = 0;
    const buzz = (ms: number | number[]) => { if (set.vibrate) try { navigator.vibrate?.(ms); } catch { /* not allowed here */ } };
    const finish = () => { if (ended) return; ended = true; cancelAnimationFrame(raf); snd.end(); ctl.dispose(); hud.dispose(); document.removeEventListener("visibilitychange", vis); window.removeEventListener("resize", size); done({ result: sim.result(), inputs: rec.text(), left: sim.over === "left" }); };
    const close = () => { sheet?.remove(); sheet = null; paused = false; ctl.enabled = true; last = performance.now(); audio.resume(); };
    const pause = () => {
      if (sim.over || ended) return; if (paused) { close(); return; } paused = true; ctl.enabled = false; let sure = false; const vol = (k: "music" | "sfx", t: string) => h("label", null, h("span", { style: "width:64px" }, t), h("input", { type: "range", min: "0", max: "1", step: "0.05", value: String(set[k]), oninput: (e: Event) => { set[k] = Number((e.target as HTMLInputElement).value); audio.volumes[k] = set[k]; d.saveSettings(); } }));
      const quit = h("button.side.danger", { onclick: () => { if (!sure) { sure = true; quit.textContent = cfg.ranked ? "Leave? This try is used up" : "Leave? This zone counts as lost"; return; } close(); ctl.quit = true; } }, "Leave the zone");
      sheet = h("div.over", null, h("div.sheet.scr", { style: "padding:18px 16px;min-height:0" }, h("h1", null, "Paused"), h("p.muted", null, JOBS[sim.job].brief), h("button.main", { onclick: close }, "Carry on"), sim.finds.length ? h("div.chips", null, [...new Set(sim.finds)].map((f) => h("span", { class: "f-" + FIND_BY_ID[f].fam, title: FIND_BY_ID[f].line }, `${FIND_BY_ID[f].name}${sim.finds.filter((q) => q === f).length > 1 ? " ×" + sim.finds.filter((q) => q === f).length : ""}`)), [...sim.chimes].map((c) => h("span", { class: "f-" + c, style: "background:#3a2c14" }, `${FAMILIES[c].chime}: ${FAMILIES[c].chimeLine}`))) : h("p.small.muted", { style: "margin-top:12px" }, "No finds yet. They come with each level and in blue caches"),
        vol("music", "Music"), vol("sfx", "Sounds"), h("label", null, h("input", { type: "checkbox", style: "flex:none;width:22px;height:22px", checked: ctl.holdFire, onchange: (e: Event) => { ctl.holdFire = (e.target as HTMLInputElement).checked; } }), "Hold fire"), h("p.small.muted", null, ctl.touch ? "Bell and gadget: tap to throw at the best spot, or drag to aim. Weapon: tap to swap, press and hold to hold fire." : "Move WASD, creep Shift, dash Space, bell E, gadget F, swap X, set off G, hold fire C."), quit)); root.append(sheet); (sheet.querySelector(".main") as HTMLElement)?.focus?.();
    };
    hud.onPause = pause; ctl.onPause = pause; ctl.onKeyPick = (k) => { if (sim.draft && (k <= sim.draft.length || k > 3)) ctl.pick = k; };
    const vis = () => { if (document.hidden) { if (!paused && !sim.over) pause(); audio.suspend(); } else if (!sheet) audio.resume(); }; document.addEventListener("visibilitychange", vis);
    const size = () => view.resizeTo(); window.addEventListener("resize", size); pad.addEventListener("pointermove", (e) => { if (e.pointerType !== "mouse") return; const p = view.pick(e.clientX, e.clientY); ctl.mouse = { dx: p.x - sim.x, dy: p.y - sim.y, used: true }; });
    const results = () => {
      const r = sim.result(), ok = r.cleared, night = sim.job === "endless"; audio.music("none"); audio.sting(ok || night ? "victory" : "defeat");
      sheet = h("div.over", null, h("div.sheet.scr", { style: "padding:18px 16px;min-height:0" }, h("h1", null, ok ? "On the tram" : night ? "The night took you" : sim.on("lasttram") && sim.hp > 0 ? "The last tram left" : "You went down"), h("div.total", null, n(r.score)), PARTS.filter(([k]) => r.parts[k] > 0).map(([k, t]) => h("div.line", null, h("span", null, t), h("b", null, n(r.parts[k])))), h("div.line", null, h("span", null, "Killed by the city, not you"), h("b", null, `${r.hazardKills} of ${r.kills}`)), r.bestPeal > 1 && h("div.line", null, h("span", null, "Longest peal"), h("b", null, String(r.bestPeal))), h("div.line", null, h("span", null, "Time"), h("b", null, `${Math.floor(r.seconds / 60)}:${String(Math.floor(r.seconds % 60)).padStart(2, "0")}`)), h("button.main", { onclick: finish }, ic("next", 20), "Continue"))); root.append(sheet); (sheet.querySelector(".main") as HTMLElement)?.focus?.();
    };
    const tick = (at: number) => {
      raf = requestAnimationFrame(tick); let dt = Math.min(0.1, (at - last) / 1000); last = at; if (paused) return; now += dt; ctl.poll();
      if (d.autoQuality && !sim.draft) { if (warm < 90) warm++; else { frames++; if (dt > 0.024) slowFrames++; if (frames > 150) { if (slowFrames > 75) view.slower(); frames = slowFrames = 0; } } }
      if (stop > 0) { stop -= dt; dt *= 0.12; } if (set.slow) dt *= 0.8; if (sim.over === "down") dt *= over < 0.7 ? 0.35 : 1;
      acc += sim.draft ? 0 : dt;
      if (sim.draft) { if (!drafting) { drafting = true; audio.music("draft"); } if (d.auto) ctl.pick = d.auto(sim).pick; if (ctl.pick) { const i = { ...ACT_NONE, pick: ctl.pick }; ctl.pick = 0; ctl.take(); rec.add(i); sim.step(i); hud.events(sim.ev, sim); snd.events(sim.ev, sim); view.consume(sim.ev, sim); if (!sim.draft) { drafting = false; audio.music(sim.foes.some((f) => f.d.boss && f.st > 0) || sim.job === "boss" ? "boss" : "zone"); acc = 0; } } }
      while (acc >= DT && !sim.draft) { acc -= DT; if (sim.over) { acc = 0; break; } const i = d.auto ? d.auto(sim) : ctl.take(); rec.add(i); sim.step(i); const ev = sim.ev; view.consume(ev, sim); hud.events(ev, sim); snd.events(ev, sim); for (const e of ev) { if (e.t === "blast" || e.t === "crash") { if (set.flashes) stop = Math.max(stop, 0.06); buzz(45); } else if (e.t === "hurt") buzz(30); else if (e.t === "takedown") { stop = Math.max(stop, 0.05); buzz(18); } else if (e.t === "stir" || e.t === "bossdown") buzz([30, 40, 30]); else if (e.t === "ring") buzz(20); } }
      tT -= dt; if (tT <= 0) { tT = 0.2; tgt = target(sim); view.guide = tgt && tgt.d > 3.4 ? tgt.a : null; }
      const a = ctl.aim; if (a?.live) { const R = a.what === "bell" ? 11 * sim.mods.bellThrow : 8, o = sim.landing(sim.x + a.dx * a.d * R, sim.y + a.dy * a.d * R); view.aim = { x: o.x, y: o.y, r: a.what === "bell" ? 1.1 : 1.8 }; } else view.aim = null;
      view.render(sim, sim.draft || sim.over ? 1 : acc / DT, dt); hud.frame(sim, now, dt, tgt); snd.frame(sim, dt);
      if (sim.over && !sheet) { over += dt; if (sim.over === "left") finish(); else if (over > (sim.over === "cleared" ? 1.1 : 2)) results(); }
    };
    raf = requestAnimationFrame(tick);
  });
}
