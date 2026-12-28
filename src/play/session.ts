/** Plays one zone from the first step to the tram, and hands back the result and the input record. */
import { AT_SPOT } from "../core/arms";
import { ACT_NONE, hearers, target } from "./guide";
import type { ZoneConfig, ZoneResult } from "../core/contract";
import { twistOf } from "../core/levels";
import { BELLS, DT, GADGETS, PLAYER, type GadgetId } from "../core/data";
import { B, FAR } from "../core/contract";
import { NO_INPUT, readInputs, Recorder } from "../core/replay";
import { Sim, St } from "../core/sim";
import type { Ev } from "../core/sim";
import type { Settings } from "../core/meta";
import type { View } from "../render/view";
import type { GameAudio } from "../audio/audio";
import { h, ic } from "../ui/screens/dom";
import { Controls } from "./input";
import { Hud } from "./hud";
import { refusal } from "./refuse";
import { atRisk, pauseSheet, resultSheet, why } from "./sheets";
import { Sounds } from "./sound";
import { lordSound } from "../render/lordfx";
import type { Choice } from "./marks";
import { area, Picker, spots, type Spot } from "./targets";
import { charge } from "./charge";
import { Reticle } from "./reticle";

/** how high a mouse aims at people, m */
const CHEST = 0.9;
/** what each gadget covers where it lands, m */
const COVER: Record<GadgetId, number> = { firebomb: 2.6, caltrops: 2.3, smoke: 3.6, barricade: 1.4, mine: 3.2, medkit: 1 };
export interface PlayDeps { root: HTMLElement; view: View; audio: GameAudio; set: Settings; teach: boolean; met: string[]; onMet(id: string): void; onTaught(): void; autoQuality: boolean; saveSettings(): void; /** for tests: drives the zone instead of the player */ auto?: (s: Sim) => import("../core/contract").Input; /** shows a kept run again: no controls, a bar with the speed and a way out */ watch?: { title: string; inputs: string } }
export interface Played { result: ZoneResult; inputs: string; left: boolean }
export function playZone(cfg: ZoneConfig, d: PlayDeps, zone?: Sim["zone"]): Promise<Played> {
  return new Promise((done, broke) => {
    const { root, view, audio, set } = d, sim = new Sim(cfg, zone), rec = new Recorder(), pad = h("div.pad"); root.replaceChildren(pad); const ctl = new Controls(pad, () => 58 * (set.buttons || 1)); const hud = new Hud(root, ctl, { left: set.left, teach: d.teach, met: d.met, buttons: set.buttons || 1 }), snd = new Sounds(audio); hud.heard.on = set.seeSounds !== false; snd.foe.onHear = (x, y, k, near) => hud.heard.hear(x, y, k, near);
    hud.onMet = d.watch ? () => {} : d.onMet; hud.onLesson = d.watch ? () => {} : d.onTaught; /* a replay teaches nothing */ ctl.lefty = set.left; ctl.thumb = set.oneThumb; ctl.reach = (w) => (w === "bell" ? PLAYER.bellThrow * sim.mods.bellThrow : Math.max(0.5, sim.gadget ? GADGETS[sim.gadget].throwR : 8)); ctl.instant = (w) => (w === "gadget" ? sim.gadget === "medkit" : sim.canShatter); ctl.range = () => sim.weapon.range * sim.mods.range; ctl.right = () => (sim.gadget && sim.gadget !== "medkit" ? "gadget" : "bell"); ctl.tapped = (w, q) => (w === "gadget" && sim.gadget ? Math.max(q, Math.min(1, sim.clearOf(sim.gadget) / GADGETS[sim.gadget].throwR)) : q);
    // shooting: by hand, or on its own when the switch is on. Touch and mouse each remember their own
    const device = () => { document.documentElement.classList.toggle("keys", !ctl.touch); ctl.auto = ctl.touch ? set.autoTouch : set.autoKeys; }; device(); ctl.onDevice = device;
    ctl.onAuto = (on) => { if (sim.md?.quiet) { ctl.auto = !on; no("autob", ["No guns here", "Creep, and strike from behind"]); return; } if (ctl.touch) set.autoTouch = on; else set.autoKeys = on; d.saveSettings(); hud.auto(on); };
    const closest = (r: number, a: number | null, wide: number) => { let best: number | null = null, bv = 1e9; sim.near(sim.x, sim.y, r, (f, d2) => { const t = Math.atan2(f.y - sim.y, f.x - sim.x); let o = 0; if (a !== null) { o = t - a; o = Math.abs(o - Math.PI * 2 * Math.round(o / (Math.PI * 2))); if (o > wide) return; } const v = Math.sqrt(d2) + o * 14 + (f.st === St.sleep ? 3 : 0); if (v < bv && sim.los(sim.x, sim.y, f.x, f.y)) { bv = v; best = t; } }); return best; };
    ctl.nearest = () => closest(ctl.range(), null, 0) ?? sim.face; ctl.help = (a) => closest(ctl.range(), a, 0.2) ?? a;
    // the switches in Settings, and the device's own wish for less motion
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches; view.shakeOn = !set.shake ? 0 : calm ? 0.25 : 1; view.flashOn = set.flashes; view.lord.calm = set.reduced || !set.motion || calm; view.resizeTo(); root.classList.toggle("soft", !set.flashes);
    try { view.setZone(sim); } catch (e) { ctl.dispose(); hud.dispose(); throw e; } hud.start(sim); snd.start(sim); snd.lord = view.lord.set; if (view.lord.arrived) lordSound(audio, view.lord.set); ctl.onFirst = () => audio.unlock();
    // watching: the record plays instead of the player
    let speed = 1, wait = 0, quit = false; const tape = d.watch ? readInputs(d.watch.inputs) : null, feed = tape ? (): import("../core/contract").Input => { const v = tape.next(); if (v.done) { quit = true; return NO_INPUT; } return v.value; } : d.auto;
    if (d.watch) { root.classList.add("watching"); ctl.enabled = false; const sp = h("button.wsp", { "aria-label": "Speed", onclick: () => { speed = speed === 1 ? 2 : speed === 2 ? 4 : 1; sp.textContent = `${speed}x`; } }, "1x"); root.append(h("div.watchbar", null, ic("replay", 20), h("b", null, d.watch.title), sp, h("button.wst", { onclick: () => { quit = true; } }, "Stop"))); }
    let acc = 0, last = performance.now(), raf = 0, paused = false, over = 0, sheet: HTMLElement | null = null, stop = 0, now = 0, drafting = false, ended = false, bad = 0, lastHit = "", lost = false, showAt = 0; let tgt: ReturnType<typeof target> = null, tT = 0, heard: Set<number> | null = null, heardT = 0, spot: { x: number; y: number } | null = null, aimed: { x: number; y: number; n: number; what: string; off: boolean; bad?: string } | null = null, downs: number[] = [], beatAt = -9, slowFor = 0, mx = 0, my = 0;
    // a held breath on a heavy blow. A second one right behind it is cut short, so a row of drums does not stutter
    const SLOW = 0.55, THAW = 0.7; let heldAt = -9, thaw = 0; const hold = (sec: number) => { if (hud.still) return; const q = now - heldAt < 0.4 ? sec * 0.3 : sec; if (q === sec) heldAt = now; stop = Math.max(stop, q); };
    // a new buzz ends the one before it, so a small one never cuts a big one short
    let buzzT = 0, thud = 0; const buzz = (ms: number | number[]) => { const l = typeof ms === "number" ? ms : ms.reduce((a, b) => a + b, 0), t = performance.now(); if (!set.vibrate || l < buzzT - t) return; buzzT = t + l; try { navigator.vibrate?.(ms); } catch { /* not allowed here */ } };
    const ret = new Reticle(root), shut = () => { if (paused || !(sim.bench || sim.bag || sim.deal)) return false; ctl.order = { pick: 5, aim: 0, dist: 0 }; ctl.call = 0; return true; };
    const stopAll = () => { ended = true; ret.dispose(); cancelAnimationFrame(raf); snd.end(); ctl.dispose(); hud.dispose(); document.removeEventListener("visibilitychange", vis); window.removeEventListener("beforeunload", shutting); window.removeEventListener("resize", size); root.removeEventListener("pointermove", moved); root.removeEventListener("pointerdown", moved); root.removeEventListener("pointerup", second); root.removeEventListener("click", echo, true); view.r.domElement.removeEventListener("webglcontextlost", gone); view.r.domElement.removeEventListener("webglcontextrestored", back); };
    const finish = () => { if (ended || (showAt && performance.now() - showAt < 350)) return; stopAll(); done({ result: sim.result(), inputs: rec.text(), left: sim.over === "left" }); };
    const close = () => { if (lost) return; sheet?.remove(); sheet = null; paused = false; ctl.enabled = true; last = performance.now(); thaw = THAW; audio.resume(); };
    // the browser asks once more before the page closes on something that is not saved yet
    const shutting = (e: BeforeUnloadEvent) => { if (ended || sim.over || d.watch) return; const r = atRisk(sim); if (r.guns.length + r.junk + r.people) { e.preventDefault(); e.returnValue = ""; } };
    const pause = () => {
      if (sim.over || ended || d.watch) return; if (paused) { close(); return; } paused = true; ctl.enabled = false; ctl.release(); snd.hush();
      sheet = pauseSheet(sim, { set, touch: ctl.touch, auto: ctl.auto, ranked: cfg.ranked, resume: close, leave: () => { close(); ctl.quit = true; }, bag: sim.held ? null : () => { close(); ctl.call = 5; }, volume: (k, v) => { set[k] = v; audio.volumes[k] = v; if (k === "sfx" && set.amb === undefined) audio.volumes.amb = v; d.saveSettings(); }, setAuto: (on) => ctl.setAuto(on) }); root.append(sheet); (sheet.querySelector(".main") as HTMLElement)?.focus?.();
    };
    hud.onPause = pause; ctl.onPause = () => { if (d.watch) quit = true; else pause(); }; /* Escape leaves a replay, as Stop does */ ctl.onKeyPick = (k) => { if (paused || d.watch) return; if (sim.draft) { if (k <= sim.draft.length || k === 4 || k === 5) ctl.pick = k; } else if (sim.bench) { if (k === 5 || k === 7) { ctl.order = { pick: 5, aim: 0, dist: 0 }; ctl.call = 0; } } else if (sim.bag) { if (k === 5 || k === 8) { ctl.order = { pick: 5, aim: 0, dist: 0 }; ctl.call = 0; } } else if (sim.deal && k < 7) ctl.order = { pick: k === 6 ? 4 : k === 4 ? 0 : k, aim: 0, dist: 0 }; };
    ctl.sheet = () => sheet ?? (sim.held ? root.querySelector<HTMLElement>(".draft:not(.done)") : null); ctl.onClose = shut; ctl.onGait = () => buzz(8);
    ctl.onOk = () => (sheet?.querySelector(".main") as HTMLElement | null)?.click();
    // a press a moment before its button is ready is kept; one that can't work is answered
    ctl.can = (b) => { if (b === B.dash) return sim.dashCd <= 0 && sim.dashT <= 0 ? "yes" : sim.dashCd < 0.3 ? "soon" : "no"; if (b === B.bell) return sim.bellCharges > 0 || sim.canShatter ? "yes" : sim.bellCdMax() - sim.bellCd < 0.3 ? "soon" : "no"; if (b === B.swap) return sim.carry ? "no" : "yes"; if (b === B.fire) return sim.fireCd <= 0.034 && sim.reload <= 0 ? "yes" : "soon"; return sim.gadget && sim.gadgets > 0 && !sim.carry && (sim.gadget !== "medkit" || sim.hp < sim.maxHp - 1) ? "yes" : "no"; };
    const no = (k: string, why: [string, string] | null = null) => { hud.refuse(k, why); snd.deny(); buzz([10, 30, 10]); }; ctl.onDeny = (b) => no(b === B.dash ? "dash" : b === B.bell ? "bell" : b === B.swap ? "swap" : "gad", b === B.gadget ? refusal(sim, "gadget") : b === B.swap ? refusal(sim, "bench") : null);
    /** the presses the simulation would let pass without a word: they say why instead */
    const answer = () => { const k = ctl.call === 1 ? "toll" : ctl.call === 2 ? "bench" : ctl.pick === 6 ? "reload" : null, why = k && refusal(sim, k); if (!why) return; no(k === "toll" ? "toll" : k === "bench" ? "benchb" : "gun", why); if (k === "reload") ctl.pick = 0; else ctl.call = 0; };
    // while one thumb stays on the stick, browsers send no click for the other one. The cards and plates answer it all the same
    let twin: Element | null = null, twinAt = 0; const second = (e: PointerEvent) => { if (e.isPrimary || e.pointerType !== "touch") return; const b = (e.target as Element | null)?.closest?.(".draft button, .over button, .teach button"), on = document.elementFromPoint?.(e.clientX, e.clientY); if (!b || (on && !b.contains(on))) return; (b as HTMLElement).click(); twin = b; twinAt = performance.now(); }, echo = (e: Event) => { if (e.isTrusted && twin && performance.now() - twinAt < 500 && twin.contains(e.target as Node)) { e.stopImmediatePropagation(); e.preventDefault(); twin = null; } };
    root.addEventListener("pointerup", second); root.addEventListener("click", echo, true);
    // the one thing that goes off next. It is worked out once a frame, so what fires is what was shown
    const picker = new Picker(); let list: Spot[] = [], shown = -1; ctl.onNext = () => { if (list.length) picker.step(list); }; ctl.risky = (i) => !!list.find((q) => q.i === i)?.near; ctl.onRisk = (i) => { picker.mean(i); snd.deny(); buzz([10, 30, 10]); };
    const setoff = (dt: number): Choice | null => {
      view.blow = null; list = sim.held || sim.over || d.watch ? [] : spots(sim); if (sim.held || sim.over || d.watch) { ctl.chosen = null; return null; }
      const p = ctl.point, c = picker.run(list, sim.hint, p, dt), g = ctl.grip, by = g ? (g.mode === "aim" ? "drag" : "") : p?.k === "way" ? "stick" : p?.k === "at" ? "mouse" : ctl.tabbed ? "key" : ""; ctl.chosen = c ? c.i : null; const cancel = g?.mode === "cancel" || (g?.mode === "aim" && !c);
      if (c && c.i !== shown && shown >= 0 && by) snd.pick(); shown = c ? c.i : -1; if (c && !cancel) view.blow = { ...area(sim.haz[c.i], c.label, sim.mods.blastR), px: sim.haz[c.i].x, py: sim.haz[c.i].y, near: c.near, call: c.label === "alarm", dots: by === "drag" || by === "stick" }; return { list, chosen: c, by, cancel };
    };
    const vis = () => { if (document.hidden) { if (!paused && !sim.over) pause(); ctl.release(); audio.suspend(); } else if (!paused) audio.resume(); };
    // a click outside the game, or another window, on a computer. A phone only loses focus when it also hides the page
    ctl.onBlur = () => { if (!ctl.touch && !paused && !sim.over && !d.auto) pause(); }; document.addEventListener("visibilitychange", vis); window.addEventListener("beforeunload", shutting);
    const size = () => { view.resizeTo(); if (paused && !lost) view.again(); };
    // phones may take the graphics card away in the background. Stand still until it is back, then draw the zone again
    const gone = (e: Event) => { e.preventDefault(); lost = true; if (!paused) pause(); }, back = () => { lost = false; try { view.restored(sim); } catch (e) { stopAll(); broke(e); } }; view.r.domElement.addEventListener("webglcontextlost", gone); view.r.domElement.addEventListener("webglcontextrestored", back);
    window.addEventListener("resize", size); const moved = (e: PointerEvent) => { if (e.pointerType !== "mouse") return; if (Math.hypot(e.clientX - mx, e.clientY - my) > 2) { ctl.tabbed = false; ctl.pads = false; } mx = e.clientX; my = e.clientY; ctl.mouse.used = true; onStreet = !!(e.target as Element | null)?.closest?.(".pad"); }; let onStreet = false; root.addEventListener("pointermove", moved); root.addEventListener("pointerdown", moved);
    /** what an event does to the hand and to the clock */
    const feel = (e: Ev) => {
      switch (e.t) {
        case "kill": downs.push(now); while (downs[0] < now - 0.3) downs.shift(); ret.hit(e.r !== 1); if (e.r !== 1 && performance.now() - thud >= 100) { thud = performance.now(); buzz(8); } if (downs.length >= 8 && now - beatAt > 4 && !hud.still) { beatAt = now; slowFor = SLOW; downs = []; snd.drop(); view.punch(0.09); buzz([20, 50, 70]); } break;
        case "hit": if (e.k === "shot" || e.k === "volt") ret.hit(false); break;
        case "blast": case "crash": { const by = Math.hypot(e.x! - sim.x, e.y! - sim.y); hold(by < 11 ? 0.085 : 0.03); buzz(by < 6 ? 70 : by < 13 ? 45 : 20); break; }
        case "fire": if (e.k === "scattergun" || e.k === "thumper" || e.k === "kegler" || e.k === "harpoon" || e.k === "tramdoor") buzz(16); else if (e.k === "spiker") buzz(34); break; case "toll": hold(0.12); buzz([50, 40, 90]); break; case "trick": hold(0.045); buzz([15, 30, 25]); break; case "hordein": buzz([30, 30, 30, 30, 60]); break; case "kick": buzz(15); break;
        case "hurt": if ((e.n ?? 0) > 12) hold(0.05); buzz(Math.min(90, Math.round(20 + 2 * (e.n ?? 5)))); break; case "dodge": hold(0.06); buzz(15); break; case "takedown": hold(0.075); buzz(26); break; case "stir": case "bossdown": buzz([30, 40, 30]); break; case "ring": buzz(20); break;
        case "dash": buzz(12); break; case "swap": case "took": case "putdown": buzz(18); break; case "scrapped": buzz([12, 25, 12]); break; case "throw": if (e.k === "bell") buzz(10); break; case "reloaded": buzz(12); break;
        case "shatter": hold(0.07); buzz(e.n ? [25, 25, 55] : 35); break; case "encore": if (!hud.still && slowFor <= 0) slowFor = SLOW * 0.6; buzz([15, 35, 15, 35, 40]); break;
        case "lastthing": buzz([12, 40, 12]); break; case "lastopen": buzz([20, 30, 45]); break; case "tripped": buzz([40, 30, 15]); break; case "leaddown": hold(0.06); buzz([30, 30, 50]); break; case "doors": buzz(10); break;
      }
    };
    const results = () => { ctl.enabled = false; ctl.release(); showAt = performance.now();
      const r = sim.result(), ok = r.cleared, night = sim.job === "endless" && !sim.md; audio.music("none"); audio.sting(ok || night ? "victory" : "defeat");
      sheet = resultSheet(sim, r, { hurts: hud.hurts, caches: sim.caches.length > 0 && sim.caches.every((c) => c.open || c.sealed), why: why(lastHit), still: hud.still }, finish); root.append(sheet); (sheet.querySelector(".main") as HTMLElement)?.focus?.();
    };
    /** the crosshair of a mouse, and the ring under whoever a gun fires at on its own */
    const sight = (dt: number) => {
      const free = !sim.held && !sim.over && !paused && !d.watch, on = free && !ctl.touch && !ctl.pads && ctl.mouse.used && onStreet; view.prey = free && ctl.auto && !on && !ctl.firing && !sim.carry ? sim.target() : null;
      const w = sim.weapon; let over = false; if (on && !ctl.aim) sim.near(sim.x + ctl.mouse.dx, sim.y + ctl.mouse.dy, 1.4, (f, d2) => { if (d2 < (f.d.r + 0.3) ** 2) over = true; });
      const me = view.project(sim.x, sim.y, CHEST), D = Math.hypot(mx - me.x, my - me.y), m = Math.hypot(ctl.mouse.dx, ctl.mouse.dy); ret.frame({ on, x: mx, y: my, gap: D * Math.tan(Math.min(0.6, w.spread)) + Math.max(0, 0.12 - sim.lastShot) * 60, over, far: m > ctl.range() + 0.4, load: sim.reload > 0 ? 1 - sim.reload / Math.max(0.1, w.reload * sim.mods.reload) : -1, wind: charge(sim), aim: !!ctl.aim, carry: sim.carry }, dt);
    };
    const tick = (at: number) => {
      raf = requestAnimationFrame(tick); const real = Math.max(0, (at - last) / 1000); last = at; ctl.poll(); if (paused || lost) return;
      try { frame(real); bad = 0; } catch (e) { if (!bad++) console.error(e); if (bad > 30) { stopAll(); broke(e); } }
    };
    const frame = (real: number) => {
      let dt = Math.min(0.1, real); now += dt;
      if (d.autoQuality && !sim.held && !sim.over) view.tune(real);
      // the street slides under a mouse that lies still, so look up what it points at every frame
      if (ctl.mouse.used) { const p = view.pick(mx, my, CHEST), g = view.pick(mx, my); ctl.mouse.dx = p.x - sim.x; ctl.mouse.dy = p.y - sim.y; ctl.ground = { dx: g.x - sim.x, dy: g.y - sim.y }; }
      if (stop > 0) { stop -= dt; dt *= 0.12; } else if (slowFor > 0) { const k = 1 - slowFor / SLOW; slowFor -= dt; dt *= 0.24 + 0.76 * Math.max(0, k) ** 3; } /* it drops at once and eases back out */ if (set.slow && !cfg.ranked) dt *= 0.8; if (sim.over === "down") dt *= over < 0.7 ? 0.35 : 1; /* back from a pause: a moment to find your feet */ if (thaw > 0) { dt *= 0.2 + 0.8 * (1 - thaw / THAW); thaw -= real; }
      if (quit) { stopAll(); root.classList.remove("watching"); done({ result: sim.result(), inputs: "", left: true }); return; } dt *= speed;
      acc += sim.held ? 0 : dt;
      if (sim.held) {
        if (!drafting) { drafting = true; wait = 1.1; audio.music("draft"); } if (d.watch) wait -= dt; ctl.call = 0;
        if (feed && (!d.watch || wait <= 0)) { const f = feed(sim); if (f.pick || d.watch) { ctl.order = { pick: f.pick, aim: f.aim, dist: f.dist }; wait = 0.5; } } else if (sim.draft && ctl.pick && ctl.pick < 6) ctl.order = { pick: ctl.pick, aim: 0, dist: 0 };
        if (ctl.quit) { const i = { ...ACT_NONE, b: B.quit }; rec.add(i); sim.step(i); }
        const o = ctl.order; ctl.order = null; if (!sim.over && o && o.pick) { const i = { ...ACT_NONE, ...o }; ctl.pick = 0; ctl.take(); rec.add(i); sim.step(i); hud.events(sim.ev, sim); snd.events(sim.ev, sim); view.consume(sim.ev, sim); if (!sim.held) { drafting = false; ctl.clearPresses(); audio.music(sim.foes.some((f) => f.d.boss && f.st > 0) || sim.job === "boss" ? "boss" : "zone"); acc = 0; } }
      }
      while (acc >= DT && !sim.held) { acc -= DT; if (sim.over) { acc = 0; break; } if (!feed) answer(); const i = feed ? feed(sim) : ctl.take(); if (quit) break; rec.add(i); sim.step(i); const ev = sim.ev; let fell = 0; view.consume(ev, sim); hud.events(ev, sim); snd.events(ev, sim); for (const e of ev) { if (e.t === "hurt") lastHit = e.k ?? ""; feel(e); if (e.t === "kill") fell++; } if (fell > 2) hold(fell > 5 ? 0.07 : 0.045); }
      tT -= dt; if (tT <= 0) { tT = 0.2; tgt = target(sim); view.guide = tgt && tgt.d > 3.4 ? tgt.a : null; }
      // where a throw would land, who would hear it, and how far it can go: from the press until it is let go
      ctl.track(); const a = ctl.aim; view.aim = view.blast = null; aimed = null; view.look = d.watch ? null : ctl.look; view.line = !sim.over && !sim.held && !sim.carry && !d.watch ? ctl.line : null; view.lineR = ctl.range();
      if (a && !sim.over && !sim.held && !(a.what === "gadget" && !sim.gadget)) {
        const bell = a.what === "bell", R = ctl.reach(a.what); heardT -= real; const due = heardT <= 0 || !heard; if (due) heardT = 0.1;
        if (a.mode === "auto" && (due || !spot)) spot = bell ? sim.autoThrow(R) : sim.autoGadget(sim.gadget!);
        const q = Math.max(1, Math.round(a.d * FAR)) / FAR, at = a.mode === "auto" ? spot! : { x: sim.x + a.dx * q * R, y: sim.y + a.dy * q * R }, o = sim.landing(at.x, at.y), ready = (bell ? sim.bellCharges : sim.gadgets) > 0, off = a.mode === "cancel", reach = bell ? BELLS[sim.bell].reach * sim.mods.bellReach * cfg.stats.bellReach * (twistOf(cfg.spec.layout) === "echo" ? 1.4 : 1) : COVER[sim.gadget!] * (sim.gadget === "mine" ? sim.mods.blastR : 1);
        if (due) { if (bell) heard = hearers(sim, o.x, o.y, reach); else { heard = new Set(); for (const f of sim.foes) if ((f.x - o.x) ** 2 + (f.y - o.y) ** 2 < reach * reach) heard.add(f.id); } }
        const hot = !bell && (sim.gadget === "firebomb" || sim.gadget === "mine"), bad = hot && !off ? sim.reachAt(o.x, o.y, reach, sim.gadget === "firebomb" ? "fire" : "blast").bad : ""; if (hot && !off) view.blast = { x: o.x, y: o.y, r: reach, kind: sim.gadget === "firebomb" ? "fire" : "blast", bad: !!bad && (sim.gadget !== "mine" || bad !== "you"), a: ready ? 1 : 0.4 };
        if (!off) view.aim = { x: o.x, y: o.y, r: bell ? 0.9 : reach, reach, arc: true, faint: !ready, heard, bare: hot, bad: !!view.blast?.bad, max: R, still: a.by === "mouse" || (a.by === "keys" && ctl.mouse.used) }; aimed = { x: off ? sim.x : o.x, y: off ? sim.y - 1 : o.y, n: heard!.size, what: a.what, off, bad: view.blast?.bad ? bad : "" };
      } else { heard = null; spot = null; }
      // an explosive gun shows where it lands and all it covers: where you point, or whoever it shoots at on its own
      if (!view.aim && !sim.over && !sim.held && !sim.carry && !d.watch) { const w = sim.weapon; if (w.kind === "lob" || w.pop || AT_SPOT.has(w.kind)) { const p = ctl.shot, hand = p && (p.held || !ctl.auto) ? p : null, f = hand || AT_SPOT.has(w.kind) ? null : ctl.auto ? sim.target() : null, R = ctl.range(), q = hand ? sim.lands(hand.a, (hand.d || 0.75) * R) : f ? sim.lands(Math.atan2(f.y - sim.y, f.x - sim.x), Math.hypot(f.x - sim.x, f.y - sim.y)) : null; if (q) view.blast = { x: q.x, y: q.y, r: q.r, kind: q.k, bad: !!q.bad, a: (sim.reload > 0 ? 0.4 : hand?.held ? 0.95 : 0.7) * (q.k === "pop" ? 0.7 : 1) }; } }
      const go = setoff(dt); if (go?.cancel) aimed = { x: sim.x, y: sim.y - 1, n: 0, what: "set", off: true };
      view.render(sim, sim.held || sim.over ? 1 : acc / DT, dt); hud.frame(sim, now, dt, tgt, view, aimed, go); snd.frame(sim, dt); sight(dt);
      if (sim.over && !sheet) { over += dt; if (d.watch) { if (over > 1.6) { stopAll(); root.classList.remove("watching"); done({ result: sim.result(), inputs: "", left: false }); } } else if (sim.over === "left") finish(); else if (over > (sim.over === "cleared" ? 1.1 : 2)) results(); }
    };
    raf = requestAnimationFrame(tick);
  });
}
