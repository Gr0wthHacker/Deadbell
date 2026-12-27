/** Everything on screen while a zone is being played. */
import { BIOMES, FOES, JOBS, LEVEL_XP, PEALS, RULES, STIR_MULT, type FoeId } from "../core/data";
import { FAMILIES } from "../core/finds";
import type { Ev, Haz, Sim } from "../core/sim";
import { St } from "../core/sim";
import { h, ic, n } from "../ui/screens/dom";
import { B } from "../core/contract";
import type { View } from "../render/view";
import { TRICKS, type TrickId } from "../core/tricks";
import { gunOf, PARTS, tryWeld } from "../core/parts";
import { Bench, gunArt, Table } from "./bench";
import { mouse, hazard, stirBell, thing } from "./art";
import { Draft } from "./draft";
import { Floats } from "./floats";
import type { Controls } from "./input";
import { StreetPointer, streetDots, streetSay, streetWork } from "./eventsui";
import { Teacher, type Memo } from "./lessons";

const STIR_LINE = ["", "They are listening", "They are gathering", "Every street hears you", "The dead are pouring in", "Something old has woken"];
/** what the city offers, told once each when it is first close */
const TELL: [string, Haz["k"], number, string, string][] = [["h_drum", "drum", 4, "Drum", "Shoot it, or dash into it and it rolls"], ["h_wall", "wall", 5, "Cracked wall", "A drum, a car or a mine beside it opens a way through"], ["h_fall", "fall", 5, "It can come down", "It falls on a crowd, then blocks the way"], ["h_hydrant", "hydrant", 5, "Hydrant", "Water slows them, stops fires and carries current"]];
/** each Ringer's signature move */
export const BIG: Record<string, { name: string; line: string; pic: string }> = {
  mara: { name: "The Great Bell", line: "Flings everything away and stuns it", pic: "bell_ship" },
  wren: { name: "Gone", line: "Six seconds unseen. Walk up and take them down", pic: "smoke" },
  odell: { name: "Crescendo", line: "Seven seconds of double speed and no reloading", pic: "musicbox" },
  ash: { name: "Ring of Fire", line: "Fire bursts out and keeps burning around you", pic: "firebomb" },
};
const SIDE = (dx: number, dy: number) => (Math.abs(dx) > Math.abs(dy) * 1.8 ? (dx > 0 ? "the right" : "the left") : Math.abs(dy) > Math.abs(dx) * 1.8 ? (dy > 0 ? "below" : "above") : `${dy > 0 ? "below" : "above"} on the ${dx > 0 ? "right" : "left"}`);
const EVENTS: Record<string, [string, string]> = { drop: ["Supply drop", "Everyone heard it"], herd: ["A herd is crossing", "Stay quiet, or steer it"], cut: ["Lights out", "They come back in a while"], ally: ["A Ringer needs help", "Follow the green pointer"], dog: ["A dog found you", "It sniffs out caches"], trader: ["A trader is here", "Spend scrap from this ride"] };
const HINT: Record<string, string> = { drum: "Blow the drum", car: "Blow the car", alarm: "Car alarm", oil: "Light the oil", crane: "Drop the crane", gas: "Light the gas", hydrant: "Burst the hydrant" };
const FELL: Record<string, string> = { oldtown: "Topple the statue", galleria: "Topple the statue", rows: "Fell the tree", pinewood: "Fell the tree", port: "Drop the light mast", switchyard: "Drop the signal" };
/** what to do about harm that is not a bite, said once in a while */
const HARM: Record<string, [string, string]> = { fire: ["You are in the fire", "Step out of the flames"], shock: ["Live cable", "Stay off the wet ground"], spores: ["Spores", "Walk out of the cloud"], acid: ["Acid", "Keep back when a Blister bursts"], boom: ["Too close to the blast", "Set it off from further away"], tram: ["Hit by a tram", "Stay off the rails when the horn sounds"], crush: ["Under the crane", "Stand clear of the painted box"], spit: ["Hit by spit", "Keep moving when a Gob rears back"] };
const div = (c: string, ...k: any[]) => h("div." + c, null, ...k);
const SVG = "http://www.w3.org/2000/svg", RING = 2 * Math.PI * 46, PIE = 2 * Math.PI * 21;
const circle = (cls: string, r: number, len: number) => { const s = document.createElementNS(SVG, "svg"); s.setAttribute("viewBox", "0 0 100 100"); s.setAttribute("class", cls); s.innerHTML = `<circle class="fg" cx="50" cy="50" r="${r}" fill="none" stroke-dasharray="0 ${len.toFixed(1)}" transform="rotate(-90 50 50)"/>`; return s as unknown as HTMLElement; };
const PEAL_AT = [10, 25, 50];

export class Hud {
  el: HTMLElement; private q: Record<string, HTMLElement> = {}; private memo: Memo = { walked: 0, crept: 0, bells: 0, dashes: 0, sets: 0, hurts: 0, time: 0, fired: 0, autos: 0, touch: false }; private calls: { t: string; s: string; k: string }[] = []; private callUntil = 0; private draft: Draft | null = null; private draftKey: unknown = null;
  private map: HTMLCanvasElement; private mapBase: HTMLCanvasElement | null = null; private mapT = 0; private lastHp = 1; private was: Record<string, string> = {}; private big = false; private met = new Set<string>(); private metT = 0; private lx = 0; private ly = 0; private shown = 0; private chip = ""; private vigAt = -9; private harmAt: Record<string, number> = {}; private clock = 0; private threats: { e: HTMLElement; p: HTMLElement; k: string }[] = []; private threatT = 0; private introT = -1; private digits: HTMLElement[] = []; private pealTop = -9; private exits = false; private sayAt = 0;
  private street = new StreetPointer(); floats = new Floats(); teach: Teacher; hurts = 0; readonly still = document.documentElement.classList.contains("still") || matchMedia("(prefers-reduced-motion: reduce)").matches;
  onPause: () => void = () => {}; onMet: (id: string) => void = () => {}; onLesson: (done: boolean) => void = () => {};
  constructor(root: HTMLElement, private c: Controls, private o: { left: boolean; teach: boolean; met: string[]; buttons: number }) {
    const q = this.q; for (const m of o.met) this.met.add(m); this.floats.still = this.still;
    const PAD: Record<string, string> = { trig: "X", gad: "LB", gun: "RT", swap: "Y", dash: "A", bell: "RB", toll: "L3" }, token = (k: string, cls: string, label: string, kc: string, ...kids: any[]) => (q[k] = h("button.rb." + cls, { "aria-label": label }, ...kids, kc && h("kbd", null, kc), h("kbd.pb", null, PAD[k]))), word = (t: string) => h("em.w", null, t), sweep = (k: string) => (q[k] = circle("cd", 21, PIE));
    this.map = document.createElement("canvas"); this.map.width = this.map.height = 176;
    this.el = h("div.hud", { class: o.left ? "lefty" : "" },
      (q.vig = div("vig", h("i"))), this.floats.el, (q.arrows = div("edge")), (q.goal = h("div.goal", { "aria-hidden": "true" }, h("i.ptr"), (q.goalp = h("span.gp")), (q.goald = h("b"))), (q.errand = h("div.goal.errand", { "aria-hidden": "true" }, h("i.ptr"), (q.errandp = h("span.gp")), (q.errandd = h("b"))))), (this.threats = Array.from({ length: 3 }, () => { const p = h("span.gp"); return { e: h("div.threat", { "aria-hidden": "true" }, h("i.ptr"), p), p, k: "" }; })).map((t) => t.e),
      div("tl", div("me", (q.face = div("face")), (q.lvring = circle("lvr", 46, RING)), (q.lv = h("b.lv"))), div("vit", (q.hpbox = div("hp", div("tr0", (q.hpghost = h("i.ghost")), (q.hpbar = h("i.fill")), (q.chunk = h("i.chunk"))), (q.hpn = h("b")))), (q.stir = h("div.stir", { role: "img" }, Array.from({ length: 5 }, stirBell), (q.mult = h("b.mult"))))), (q.job = div("job", (q.jobi = h("span.ji")), div("jt", (q.jobt = h("b")), (q.jobs = h("span")))))),
      div("tr", (q.mapbox = h("button.map", { "aria-label": "Map" }, this.map)), (q.pause = h("button.pz", { "aria-label": "Pause" }, h("i"), h("i"))), (q.score = h("div.score", { role: "img" }))),
      (q.boss = div("boss", (q.bossp = h("span.bp")), div("bt", (q.bossn = h("b")), div("bb", (q.bossg = h("i.ghost")), (q.bossb = h("i.fill")), h("i.chunk"))))),
      (q.call = h("div.call", { role: "status" }, (q.callt = h("b")), (q.calls = h("span")))), (q.peal = div("peal", (q.pealn = h("b")), (q.pealt = h("span")), div("pb", (q.pealb = h("i"))))), (q.intro = div("intro")),
      (q.tip = div("tip", (q.tipp = h("span.gp")), (q.tipt = h("span.tt")))), (q.work = div("work", (q.workt = h("span")), div("wb", (q.workb = h("i"))))), (q.hear = div("hear", ic("noise", 22), (q.hearn = h("b")), (q.heart = h("span")))),
      (q.stick = div("stick", h("i.zone"), (q.knob = h("i.knob")))),
      (q.pad = h("div.btns", { style: `--b:${o.buttons}` }, token("trig", "trig", "Set off", "G", (q.trigi = h("span.i")), (q.trign = h("b.n")), (q.trigt = h("span.tl2"))), token("gad", "gad", "Gadget", "Q", (q.gadi = h("span.i")), (q.gadn = h("b.n")), word("Gadget")), token("gun", "gun", "Shoot", "", (q.swi = h("span.i")), sweep("scd"), (q.ammo = h("b.n")), h("span.kb", null, mouse()), word("Shoot")), token("swap", "swap", "Swap weapon", "X", (q.oth = h("span.i")), ic("swap", 20), word("Swap")), token("dash", "dash", "Dash", "Space", h("span.i", null, ic("dash", 40)), sweep("dcd"), word("Dash")), token("bell", "bell", "Throw bell", "", (q.belli = h("span.i")), sweep("bcd"), (q.belln = h("b.n")), h("span.kb", null, mouse(true), h("kbd", null, "E")), word("Bell")),
        token("toll", "toll", "Big move", "V", (q.tolli = h("span.i")), (q.tollr = circle("tr2", 46, RING)), word("Big move")),
        (q.benchb = h("button.auto.benchb", { "aria-label": "Weld bench" }, h("kbd", null, "T"), h("kbd.pb", null, "Down"), h("span", null, "Bench"), (q.benchn = h("b")))),
        (q.autob = h("button.auto", { role: "switch", "aria-label": "Auto-fire" }, h("kbd", null, "C"), h("kbd.pb", null, "B"), h("span", null, "Auto-fire"), (q.autov = h("b")))), h("div.more", null, h("span", null, h("kbd", null, "Shift"), "Creep"), h("span", null, h("kbd", null, "R"), "Reload")))));
    this.teach = new Teacher(o.teach, () => c.touch, (id) => (id === "stick" ? q.stick : id === "job" ? q.job : q[id] ?? null)); this.teach.onDone = () => this.onLesson(true); this.el.append(this.teach.el, this.street.el); root.append(this.el);
    for (let i = 0; i < 7; i++) { const d = h("i.dg", null, h("em", null, "0123456789".split("").map((x) => h("u", null, x)))); this.digits.push(d); q.score.append(d); if (i === 0 || i === 3) q.score.append(h("s", null, ",")); }
    c.bindAim(q.bell, "bell"); c.bindAim(q.gad, "gadget"); c.bindTap(q.dash, () => c.tap(B.dash)); c.bindTap(q.trig, () => { this.memo.sets++; c.tap(B.trigger); }); c.bindTap(q.pause, () => this.onPause()); c.bindTap(q.mapbox, () => { this.big = !this.big; q.mapbox.classList.toggle("big", this.big); });
    c.bindFire(q.gun); c.bindTap(q.swap, () => c.tap(B.swap)); c.bindTap(q.autob, () => c.setAuto(!c.auto)); c.bindTap(q.toll, () => { c.call = 1; }); c.bindTap(q.benchb, () => { c.call = 2; });
    c.onStick = (s) => { q.stick.classList.toggle("on", s.on); if (s.on) { q.stick.style.left = `${s.x}px`; q.stick.style.top = `${s.y}px`; q.stick.style.right = q.stick.style.bottom = "auto"; } else q.stick.style.left = q.stick.style.right = q.stick.style.top = q.stick.style.bottom = ""; q.knob.style.transform = `translate(${s.dx}px,${s.dy}px)`; };
  }
  /** the player turned shooting on its own on or off */
  auto(on: boolean) { this.memo.autos++; this.say(on ? "Auto-fire on" : "Auto-fire off", on ? "You shoot whoever comes close" : this.c.touch ? "Hold the gun to shoot. Drag it to aim" : "You only shoot when you press", ""); }
  private set(k: string, v: string) { if (this.was[k] !== v) { this.was[k] = v; this.q[k].textContent = v; } }
  private sty(k: string, p: string, v: string) { const id = k + p; if (this.was[id] !== v) { this.was[id] = v; this.q[k].style.setProperty(p, v); } }
  private cls(k: string, c: string, on: boolean) { const id = k + "." + c, v = on ? "1" : ""; if ((this.was[id] ?? "") !== v) { this.was[id] = v; this.q[k].classList.toggle(c, on); } }
  /** plays a one-off animation again from its start */
  private kick(k: string, c: string) { const e = this.q[k]; e.classList.remove(c); void e.offsetWidth; e.classList.add(c); }
  /** a press that could not work: the button shakes its head */
  deny(k: string) { if (this.clock - this.denyAt < 0.25) return; this.denyAt = this.clock; this.q[k].animate?.(this.still ? [{ opacity: 0.4 }, { opacity: 1 }] : [{ transform: "translateX(-5px)" }, { transform: "translateX(5px)" }, { transform: "translateX(-3px)" }, { transform: "none" }], { duration: 170 }); }
  private desk: Bench | Table | null = null; private deskKey: unknown = null; private weldT = 0; private denyAt = -9; private tellAt = 0;
  private turn(e: HTMLElement, k: string, a: number) { const v = `rotate(${a.toFixed(2)}rad)`; if (this.was[k + "r"] !== v) { this.was[k + "r"] = v; (e.firstElementChild as HTMLElement).style.transform = v; } }
  private put(k: string, name: string, make: () => HTMLElement) { const id = k + "#"; if (this.was[id] !== name) { this.was[id] = name; this.q[k].replaceChildren(make()); } }
  private sweep(k: string, left: number) { const v = `${(Math.max(0, Math.min(1, left)) * PIE).toFixed(1)} ${PIE.toFixed(1)}`; if (this.was[k] !== v) { this.was[k] = v; (this.q[k].firstElementChild as SVGElement).setAttribute("stroke-dasharray", v); } }
  say(t: string, s = "", k = "") { if (this.calls.length > 2) this.calls.splice(1, 1); this.calls.push({ t, s, k }); }

  start(s: Sim) {
    const sp = s.cfg.spec, q = this.q, b0 = BIOMES.find((b) => b.id === sp.biome)!; this.lx = s.x; this.ly = s.y; q.face.replaceChildren(thing("face_" + s.cfg.ringer, 58, "person"));
    q.intro.replaceChildren(h("div.blind", null, h("div.ip", null, thing("place_" + sp.biome, 76, "tram")), h("div.it", null, h("h1", null, b0.name), h("p", null, JOBS[sp.job].brief)), sp.rules.length > 0 && h("div.seals", null, sp.rules.map((r) => h("span", null, ic("noise", 18), h("b", null, RULES[r].name), h("em", null, RULES[r].brief)))))); q.intro.classList.add("show"); this.introT = 0;
    const z = s.zone, k = 176 / Math.max(z.w, z.h), b = document.createElement("canvas"); b.width = b.height = 176; const g = b.getContext("2d"); if (g) { g.translate((176 - z.w * k) / 2, (176 - z.h * k) / 2); g.fillStyle = "#2f4a4c"; g.fillRect(0, 0, z.w * k, z.h * k); for (let y = 0; y < z.h; y++) for (let x = 0; x < z.w; x++) { const v = z.solid[y * z.w + x]; if (v === 1 || v === 3) { g.fillStyle = "#0f1b1b"; g.fillRect(x * k, y * k, k + 0.6, k + 0.6); } else if (z.room[y * z.w + x]) { g.fillStyle = "#4b6460"; g.fillRect(x * k, y * k, k + 0.6, k + 0.6); } } for (const r of z.rails) { g.fillStyle = "#a07a3c"; g.fillRect(0, r.y * k - 1.5, z.w * k, 3); } } this.mapBase = b;
  }
  /** the blind rolls back up at the first thing the player does */
  private intro(dt: number, moved: boolean) { if (this.introT < 0) return; this.introT += dt; if (this.introT > 1.75 || (moved && this.introT > 0.35)) { this.introT = -1; this.q.intro.classList.replace("show", "gone"); setTimeout(() => this.q.intro.remove(), 320); } }

  events(evs: Ev[], s: Sim) {
    this.floats.events(evs, s, this.clock); if (this.desk) this.desk.update(evs);
    for (const e of evs) streetSay(e, (t, sub, k) => this.say(t, sub, k));
    for (const e of evs) switch (e.t) {
      case "stir": this.say(STIR_LINE[e.n!], `Score ×${STIR_MULT[e.n!]}`, "stir"); this.kick("stir", "pop"); break;
      case "event": { const [t, sub] = EVENTS[e.k!] ?? ["", ""]; this.say(t, e.k === "trader" ? `${sub}. You have ${s.scrap}` : sub, "event"); break; }
      case "horde": this.say("A horde is coming", `From ${SIDE(e.x! - s.x, e.y! - s.y)}. Get ready`, "boss"); this.callUntil = Math.min(this.callUntil, this.clock); break; case "hordein": this.say(s.cfg.spec.line > 1 ? "Here they come" : "Here they come", s.cfg.spec.line > 1 ? "Their leader carries a gun" : "", "stir"); break; case "lull": this.say(e.n ? "You broke them" : "The street goes quiet", e.n ? `+${n(e.n)}. A moment to breathe` : "A moment to breathe", e.n ? "peal" : ""); break;
      case "tollready": this.kick("toll", "ready"); this.say(BIG[s.cfg.ringer].name, this.c.touch ? "Your big move is ready" : `Your big move is ready. Press ${this.c.pads ? "the left stick" : "V"}`, "peal"); break; case "toll": this.say(BIG[s.cfg.ringer].name, e.n && e.n > 4 ? `${e.n} at once` : "", "peal"); break;
      case "trick": this.say(TRICKS[e.k as TrickId].name, `+${n(e.n!)}${e.r === 1 ? `. ${TRICKS[e.k as TrickId].line}` : ""}`, "peal"); break; case "gotgun": this.say(e.k!, "In your bag. Weld it or swap it on the bench", "event"); break; case "bagfull": this.say("No room for another gun", "Weld one or take it apart on the bench", ""); break; case "leaddown": this.say("Leader down", "Pick up the gun", "peal"); break; case "peal": this.pealSlam(e.k === "Ring" ? "Ring" : e.k!, (PEALS.find((p) => p.n === e.r)?.score ?? 0) * s.mult); break;
      case "boss": this.say(FOES[e.k as FoeId]?.name ?? "", FOES[e.k as FoeId]?.line ?? "", "boss"); break; case "bossdown": this.say("It is down", "", "peal"); break;
      case "jobdone": this.say("Job done", "Ride home from the tram stop", "peal"); break; case "jobfail": this.say("The job is lost", "You can still ride out from the tram stop", "boss"); break;
      case "calltram": this.say("Tram is coming", `Hold the stop for ${Math.round(e.n!)} seconds`, "stir"); break; case "tram": this.say("Get on", "", "peal"); break; case "tramgone": this.say("It left without you", "Call the next one", "boss"); break;
      case "breaker": this.say("Breaker on", "They heard that", ""); break; case "carry": this.say("Battery in hand", "Dash to drop it", ""); break; case "found": this.say(e.k === "ringer" ? "They will fight beside you" : "Follow me", e.k === "ringer" ? "" : "Walk them to the tram stop", ""); break; case "allydown": this.say("We lost one", "", "boss"); break; case "safe": this.say("Safe", "", "peal"); break;
      case "side": this.say(e.k === "radio" ? "Radio on" : "Stash open", e.k === "radio" ? "Every cache is on the map" : "Pick a find", ""); break; case "secondwind": this.say("Second wind", "", "peal"); break; case "laststand": this.say("Last stand", "Everything near is stunned", "peal"); break; case "chime": this.say(FAMILIES[e.k as keyof typeof FAMILIES]?.chime ?? "", FAMILIES[e.k as keyof typeof FAMILIES]?.chimeLine ?? "", "peal"); break; case "horn": this.say("Tram on the line", "Stay off the rails", "boss"); break;
      case "breach": { const g = this.mapBase?.getContext("2d"), z = s.zone, k = 176 / Math.max(z.w, z.h); if (g) { g.fillStyle = "#8fe0d0"; for (const c of s.haz[e.id!].cells) g.fillRect((c % z.w) * k, Math.floor(c / z.w) * k, k + 0.6, k + 0.6); } this.say("New way through", "", ""); break; }
      case "nestdown": this.say("Growth destroyed", "", ""); break; case "drill": this.say("Drill running", "Keep them off it", ""); break; case "stilled": this.say("The bell is still", "", "peal"); break; case "throw": if (e.k === "bell") this.memo.bells++; break; case "dash": this.memo.dashes++; break;
      case "bellready": this.kick("bell", "ready"); break; case "dashready": this.kick("dash", "ready"); break; case "blast": case "crash": case "whoosh": if (s.hazardKills) this.memo.sets++; break;
      case "hurt": { this.hurts++; this.memo.hurts++; this.kick("hpbox", "bump"); if (this.clock - this.vigAt > 0.45) { this.vigAt = this.clock; this.kick("vig", "hit"); } const why = HARM[e.k ?? ""]; if (why && this.clock - (this.harmAt[e.k!] ?? -99) > 14) { this.harmAt[e.k!] = this.clock; this.calls.unshift({ t: why[0], s: why[1], k: "boss" }); this.callUntil = Math.min(this.callUntil, this.clock); } if (e.a !== undefined) { const m = h("i.from", { style: `transform:rotate(${e.a}rad)` }); this.q.arrows.append(m); setTimeout(() => m.remove(), 700); } break; }
    }
  }
  private pealSlam(name: string, pts: number) { this.pealTop = this.clock; this.was.pealt = ""; this.set("pealt", `${name} +${n(pts)}`); this.kick("peal", "slam"); }

  frame(s: Sim, now: number, dt: number, tgt: { x: number; y: number; d: number } | null, view: View, aim: { x: number; y: number; n: number; what: string; off: boolean } | null) {
    const q = this.q; this.clock = now; this.memo.time += dt; this.memo.touch = this.c.touch; this.cls("pad", "pads", this.c.pads); if (this.c.firing) this.memo.fired += dt; if (q.arrows.firstChild) { const p = view.project(s.x, s.y, 0.8); q.arrows.style.left = `${p.x}px`; q.arrows.style.top = `${p.y}px`; }
    const mv = Math.hypot(s.x - this.lx, s.y - this.ly); this.lx = s.x; this.ly = s.y; this.memo.walked += mv; if (s.mag === 1) this.memo.crept += dt; this.intro(dt, s.mag > 0 || this.memo.bells + this.memo.dashes > 0);
    this.floats.frame(now, view); this.edges(s, dt, view, tgt);
    // you: health, level, Stir
    const hp = Math.max(0, s.hp / s.maxHp); this.lastHp += (hp - this.lastHp) * Math.min(1, dt * (hp < this.lastHp ? 2.2 : 12)); this.sty("hpbar", "width", `${(hp * 100).toFixed(1)}%`); this.sty("hpghost", "width", `${(this.lastHp * 100).toFixed(1)}%`); this.set("hpn", `${Math.ceil(s.hp)}`); this.cls("hpbox", "low", hp < 0.3); this.cls("vig", "low", hp < 0.3 && hp > 0); this.sty("vig", "--beat", hp < 0.15 ? ".62s" : ".95s"); this.sty("chunk", "background-size", `${((25 / s.maxHp) * 100).toFixed(2)}% 100%`);
    const a0 = s.level ? LEVEL_XP[s.level - 1] ?? 0 : 0, a1 = LEVEL_XP[s.level] ?? a0 + 1, xp = `${(Math.min(1, Math.max(0, (s.xp - a0) / (a1 - a0))) * RING).toFixed(1)} ${RING.toFixed(1)}`; if (this.was.xp !== xp) { this.was.xp = xp; (q.lvring.firstElementChild as SVGElement).setAttribute("stroke-dasharray", xp); } if (this.was.lv && this.was.lv !== String(s.level + 1)) this.kick("face", "up"); this.set("lv", String(s.level + 1));
    const st = Math.floor(s.stir), kids = q.stir.children, sk = `${st}:${Math.round((s.stir - st) * 14)}`; if (this.was.stirv !== sk) { this.was.stirv = sk; for (let i = 0; i < 5; i++) { const e = kids[i] as HTMLElement, c = i < st ? "y" : ""; if (e.className !== c) e.className = c; (e.lastElementChild as HTMLElement).style.height = `${i < st ? 100 : i === st ? Math.round((s.stir - st) * 100) : 0}%`; } q.stir.setAttribute("aria-label", `Stir ${st} of 5`); } this.set("mult", `×${s.mult}`); this.cls("mult", "y", s.mult > 1);
    // score: digits roll toward the total
    const total = s.over ? this.shown : s.score().total; if (this.shown !== total) { const d = total - this.shown; this.shown = Math.abs(d) < 2 ? total : this.shown + d * Math.min(1, dt * 7); this.roll(Math.round(this.shown)); } else if (this.was.rolled === undefined) this.roll(Math.round(this.shown));
    this.job(s, tgt); this.buttons(s);
    // peal
    const pe = s.peal >= 4 || now - this.pealTop < 1; this.cls("peal", "show", pe); if (s.peal >= 4) { if (this.was.pealn !== String(s.peal)) { this.set("pealn", String(s.peal)); this.sty("peal", "--s", (Math.min(1, s.peal / 50) ** 0.6).toFixed(2)); this.cls("peal", "hot", s.peal >= 25); } if (now - this.pealTop > 1.1) { const nx = PEAL_AT.find((v) => v > s.peal); this.set("pealt", nx ? `Peal, ${nx - s.peal} to ${nx === 10 ? "Ring" : nx === 25 ? "Chorus" : "Full peal"}` : "Full peal"); } this.sty("pealb", "width", `${Math.min(100, (s.pealT / 3) * 100).toFixed(0)}%`); }
    this.work(s, view);
    // who would hear the throw being aimed
    this.cls("hear", "show", !!aim); if (aim) { const p = view.project(aim.x, aim.y, 0); this.sty("hear", "transform", `translate(${Math.max(76, Math.min(view.width - 76, p.x)).toFixed(0)}px,${Math.max(view.width > view.height ? 66 : this.teach.busy ? 218 : 120, p.y - 46).toFixed(0)}px)`); this.set("hearn", aim.off ? "" : String(aim.n)); this.set("heart", aim.off ? "Let go to keep it" : aim.what === "bell" ? (aim.n === 1 ? "hears it" : "hear it") : "in reach"); this.cls("hear", "none", !aim.n); }
    // boss
    const boss = s.foes.find((f) => (f.d.boss || f.k === "marked") && f.st !== St.sleep && (f.d.boss || (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 240)); this.cls("boss", "show", !!boss); if (this.was.bossy !== (boss ? "1" : "")) { this.was.bossy = boss ? "1" : ""; this.el.classList.toggle("bossy", !!boss); } if (boss) { this.put("bossp", boss.k, () => thing("foe_" + boss.k, 54, "boss")); this.set("bossn", boss.d.name); const w = `${Math.max(0, (boss.hp / boss.max) * 100).toFixed(1)}%`; this.sty("bossb", "width", w); this.sty("bossg", "width", w); this.cls("boss", "stun", boss.stun > 0); }
    // callouts, one at a time, never over the blind
    if (now > this.callUntil && this.introT < 0) { const c = this.calls.shift(); if (c) { q.callt.textContent = c.t; q.calls.textContent = c.s; q.call.className = "call"; void q.call.offsetWidth; q.call.className = `call show${c.k ? " k-" + c.k : ""}`; this.sayAt = now; this.callUntil = now + (c.s ? 2 : 1.2) * (this.calls.length ? 0.7 : 1); } else if (this.sayAt) { this.sayAt = 0; q.call.classList.remove("show"); } }
    // hints and first meetings
    this.teach.frame(s, this.memo, dt, this.introT >= 0 || !!s.held || !!s.over || !!boss); this.el.classList.toggle("teaching", this.teach.busy && !boss);
    if (!this.teach.on && this.metT <= 0 && !s.held && !s.over && now > this.tellAt) for (const [id, k, r, t, line] of TELL) if (!this.met.has(id) && s.haz.some((h) => h.k === k && !h.st && (h.x - s.x) ** 2 + (h.y - s.y) ** 2 < r * r && s.los(s.x, s.y, h.x + (k === "wall" ? Math.sign(s.x - h.x) * 0.8 : 0), h.y + (k === "wall" ? Math.sign(s.y - h.y) * 0.8 : 0)))) {
      this.met.add(id); this.onMet(id); this.tellAt = now + 25; this.put("tipp", id, () => hazard(k)); q.tipt.replaceChildren(h("b", null, t), h("span", null, line)); q.tip.classList.add("show"); this.metT = 5; break; }
    if (!this.teach.on) { if (this.metT <= 0) { for (const f of s.foes) if (f.k !== "drifter" && !this.met.has(f.k) && !f.d.boss && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 60) { this.met.add(f.k); this.onMet(f.k); this.put("tipp", f.k, () => thing("foe_" + f.k, 48, "boss")); q.tipt.replaceChildren(h("b", null, f.d.name), h("span", null, f.d.line)); q.tip.classList.add("show"); this.metT = 4; break; } if (this.metT <= 0) this.cls("tip", "show", false); } else { this.metT -= dt; if (this.metT <= 0) q.tip.classList.remove("show"); } }
    this.mapT -= dt; if (this.mapT <= 0) { this.mapT = 0.15; this.drawMap(s, tgt); }
    if (s.draft !== this.draftKey) { this.draftKey = s.draft; this.draft?.leave(!!s.held); this.draft = null; if (s.draft) { this.draft = new Draft(s, (k) => { this.c.pick = k; }); this.el.append(this.draft.el); } }
    const at = s.draft ? null : s.bench ? s.kit : s.deal; if (at !== this.deskKey) { this.deskKey = at; this.desk?.leave(); this.desk = null; if (at) { const send = (pick: number, aim = 0, dist = 0) => { this.c.order = { pick, aim, dist }; }; this.desk = s.bench ? new Bench(s, send) : new Table(s, send); this.el.append(this.desk.el); } }
  }
  private roll(v: number) {
    const t = String(Math.min(9999999, Math.max(0, v))).padStart(7, "0"), len = String(v).length; if (this.was.rolled === t) return; this.was.rolled = t;
    this.digits.forEach((d, i) => { const on = i >= 7 - len; if (d.hidden === on) d.hidden = !on; (d.firstElementChild as HTMLElement).style.transform = `translateY(-${t[i]}0%)`; }); const c = this.q.score.querySelectorAll("s"); c[0].hidden = len < 7; c[1].hidden = len < 4; this.q.score.setAttribute("aria-label", `Score ${n(v)}`);
  }
  private job(s: Sim, tgt: { d: number } | null) {
    const main = s.sites.filter((x) => !x.side), done = main.filter((x) => x.done).length; let t = JOBS[s.job].brief, sub = tgt ? `${Math.round(tgt.d)} m` : ""; const icn = s.exitOpen ? "tram" : s.job;
    if (s.exitOpen) { if (s.tramHere) { t = "Get on the tram"; sub = `Leaves in ${Math.max(0, Math.ceil(s.leaveAt - s.t))}`; } else if (s.tramAt > 0) { t = "Hold the tram stop"; sub = `${Math.max(0, Math.ceil(s.tramAt - s.t))} seconds`; } else t = "Ride home from the tram stop"; }
    else if (s.job === "power") t = `Breakers ${done} of ${main.length}`; else if (s.job === "nest") t = `Growths ${done} of ${main.length}`; else if (s.job === "escort") t = s.allies.some((x) => x.k.startsWith("survivor") && !x.found && !x.dead) ? "Find the survivors" : "Walk them to the tram"; else if (s.job === "gather") { t = "Clear crowds with hazards"; sub = `${Math.min(s.gatherN, s.gatherGoal)} of ${s.gatherGoal}`; } else if (s.job === "vault") { const v = main[0]; t = v?.on ? (v.foe > 0 ? "Drill jammed. Clear them off" : "Protect the drill") : "Start the drill"; if (v?.on) sub = `${Math.floor((v.p / v.need) * 100)}%`; } else if (s.job === "cell") t = s.carry ? "Carry it to the tram" : "Get the battery"; else if (s.job === "endless") { t = "Hold out"; sub = `${Math.floor(s.t / 60)}:${String(Math.floor(s.t % 60)).padStart(2, "0")}`; }
    this.set("jobt", t); this.set("jobs", sub); this.put("jobi", icn, () => thing(icn === "tram" ? "tab_ride" : "job_" + icn, 42, icn)); if (this.chip !== t) { if (this.chip) this.kick("job", "new"); this.chip = t; } if (this.exits !== s.exitOpen) { this.exits = s.exitOpen; this.cls("job", "home", s.exitOpen); }
  }
  private buttons(s: Sim) {
    const bm = s.bellMax(), full = s.bellCharges >= bm; this.put("belli", s.bell, () => thing(s.bell, 76, s.bell)); this.set("belln", bm > 1 ? String(s.bellCharges) : ""); this.sweep("bcd", full ? 0 : 1 - Math.min(1, s.bellCd / s.bellCdMax())); this.cls("bell", "off", s.bellCharges < 1); this.cls("bell", "lit", s.bellCharges > 0);
    this.sweep("dcd", s.dashCd > 0 ? s.dashCd / s.dashCdMax() : 0); this.cls("dash", "off", s.dashCd > 0); if (s.gadget) this.put("gadi", s.gadget, () => thing(s.gadget!, 50, s.gadget!)); this.cls("gad", "none", !s.gadget); this.set("gadn", String(s.gadgets)); this.cls("gad", "off", s.gadgets < 1);
    const b0 = s.kit.builds[s.wi], b1 = s.kit.builds[s.wi ^ 1]; this.put("swi", s.weapon.name + b0.parts.length, () => gunArt(b0, 54)); const am = s.ammo[s.wi]; this.set("ammo", s.reload > 0 ? "" : String(am)); this.cls("ammo", "few", am <= Math.ceil(s.weapon.mag * 0.25)); this.sweep("scd", s.reload > 0 ? s.reload / (s.weapon.reload * s.mods.reload) : 0); this.cls("gun", "off", s.reload > 0); this.cls("gun", "on", this.c.firing && !s.carry); const two = s.weapons.length > 1; this.cls("swap", "none", !two); if (two) this.put("oth", gunOf(b1).name + b1.parts.length, () => gunArt(b1, 34)); const auto = this.c.auto ? "On" : "Off"; if (this.was.autov !== auto) { this.set("autov", auto); this.cls("autob", "on", this.c.auto); this.q.autob.setAttribute("aria-checked", String(this.c.auto)); } this.cls("pad", "carry", s.carry);
    // the big move fills a ring; the bench lights when something fits
    this.put("tolli", s.cfg.ringer, () => thing(BIG[s.cfg.ringer].pic, 46, "bell")); const tk = s.tollT > 0 ? s.tollT / 7 : s.toll, tv = `${(tk * RING).toFixed(1)} ${RING.toFixed(1)}`; if (this.was.tollr !== tv) { this.was.tollr = tv; (this.q.tollr.firstElementChild as SVGElement).setAttribute("stroke-dasharray", tv); } this.cls("toll", "lit", s.toll >= 1 || s.tollT > 0); this.cls("toll", "off", s.toll < 1 && s.tollT <= 0);
    const junk = s.kit.parts.length + s.kit.guns.length; this.set("benchn", String(junk)); this.cls("benchb", "none", !junk && !this.met.has("t_bench")); if (this.clock > this.weldT) { this.weldT = this.clock + 0.5; let fit = false; for (let i = 0; i < 4 && !fit; i++) for (let j = 4; j < 12 && !fit; j++) if (j < 6 ? j - 4 < s.kit.guns.length : j - 6 < s.kit.parts.length) fit = tryWeld(s.kit, s.bell, s.gadget, i, j).ok; this.cls("benchb", "on", fit); }
    const hn = s.hint && (s.hint.n > 0 || s.hint.label === "alarm") && !s.over ? s.hint : null; this.cls("trig", "show", !!hn); if (hn) { this.put("trigi", hn.label, () => hazard(hn.label)); this.set("trigt", hn.label === "fall" ? FELL[s.cfg.spec.biome] : HINT[hn.label] ?? "Set off"); this.set("trign", hn.n ? String(hn.n) : ""); this.cls("trig", "hot", hn.n >= 4); }
  }
  private work(s: Sim, view: View) {
    let w: { p: number; t: string } | null = null; for (const x of s.sites) if (!x.done && x.p > 0.05 && (x.x - s.x) ** 2 + (x.y - s.y) ** 2 < 7.5) { if (x.k === "breaker") w = { p: x.p / x.need, t: "Restarting" }; if (x.k === "stash") w = { p: x.p / x.need, t: "Opening the stash" }; if (x.k === "radio") w = { p: x.p / x.need, t: "Tuning the radio" }; if (x.k === "bigbell") w = { p: x.p / x.need, t: "Holding the bell still" }; if (x.k === "vault" && !x.on) w = { p: x.p / 1.2, t: "Starting the drill" }; } w ??= streetWork(s); if (!w && s.exitP > 0.05 && s.tramAt < 0) w = { p: s.exitP, t: "Ringing for the tram" }; if (s.trader && s.trader.p > 0 && !s.trader.used) w = { p: s.trader.p / 0.7, t: "Looking over the table" };
    this.cls("work", "show", !!w); if (w) { const p = view.project(s.x, s.y, 0); this.sty("work", "top", `${(p.y + 26).toFixed(0)}px`); this.sty("work", "left", `${p.x.toFixed(0)}px`); this.set("workt", w.t); this.sty("workb", "width", `${Math.min(100, w.p * 100).toFixed(0)}%`); }
  }
  /** where a mark for something out of the picture sits: on the edge, clear of the plates and the buttons */
  private rim(view: View, me: { x: number; y: number }, px: number, py: number, m = 28) {
    const W = view.width, H = view.height, wide = W > H, b = this.o.buttons, L = m + 4, R = W - m - 4, T = wide ? 92 : 168, Bt = H - m, dx = px - me.x, dy = py - me.y, k = Math.min(dx > 0 ? (R - me.x) / dx : dx < 0 ? (L - me.x) / dx : 99, dy > 0 ? (Bt - me.y) / dy : dy < 0 ? (T - me.y) / dy : 99); let x = me.x + dx * k, y = me.y + dy * k; const keys = !this.c.touch, bw = (keys ? 384 : 236) * b, bh = (keys ? 176 : 290) * b, inX = this.o.left ? x < bw : x > W - bw;
    if (y < T) y = T; if (!wide && x > W - 110 && y < 256) y = 256; if (wide && y < 146 && (x > W - 124 || x < 232)) y = 146; if (inX && y > H - bh) { if (Math.abs(dx) > Math.abs(dy)) y = H - bh - m; else x = this.o.left ? bw + m : W - bw - m; } return { x, y, a: Math.atan2(dy, dx) };
  }
  /** hunters you can't see yet, and the way to the job, at the edge of the picture */
  private edges(s: Sim, dt: number, view: View, tgt: { x: number; y: number; d: number } | null) {
    const W = view.width, H = view.height, me = view.project(s.x, s.y, 0.8), out = (p: { x: number; y: number }, m = -4) => p.x < m || p.x > W - m || p.y < m || p.y > H - m, g = this.q.goal;
    const gp = tgt && !s.over && !s.held ? view.project(tgt.x, tgt.y, 0.5) : null, on = !!gp && tgt!.d > 5 && out(gp, 26); this.cls("goal", "show", on);
    if (on) { const e = this.rim(view, me, gp!.x, gp!.y, 34), name = s.exitOpen || s.carry ? "tab_ride" : "job_" + s.job; this.put("goalp", name, () => thing(name, 36, s.exitOpen || s.carry ? "tram" : s.job)); this.set("goald", `${Math.round(tgt!.d)} m`); this.cls("goal", "up", e.y > H * 0.6); this.sty("goal", "transform", `translate(${e.x.toFixed(0)}px,${e.y.toFixed(0)}px)`); this.turn(g, "goal", e.a); }
    this.street.frame(s, view, (x, y) => this.rim(view, me, x, y, 34), on ? gp : null);
    // the way to a trader, a supply drop or a Ringer in trouble, apart from the way to the job
    const mk = !s.over && !s.held ? s.marker : null, mp = mk ? view.project(mk.x, mk.y, 0.8) : null, far = !!mp && out(mp, 26); this.cls("errand", "show", far);
    if (mk && mp && far) { const e = this.rim(view, me, mp.x, mp.y, 34); if (on) { const g0 = this.rim(view, me, gp!.x, gp!.y, 34); if (Math.hypot(g0.x - e.x, g0.y - e.y) < 58) e.y += e.y > H / 2 ? -62 : 62; } this.put("errandp", mk.k, () => (mk.k === "trader" ? thing("scrap", 32, "scrap") : mk.k === "ally" ? thing("face_" + (s.cfg.ringer === "wren" ? "mara" : "wren"), 40, "person") : thing(mk.k === "drop" ? "chest" : "cache_none", 34, "lock"))); this.set("errandd", `${Math.round(Math.hypot(mk.x - s.x, mk.y - s.y))} m`); this.cls("errand", "up", e.y > H * 0.6); this.sty("errand", "transform", `translate(${e.x.toFixed(0)}px,${e.y.toFixed(0)}px)`); this.turn(this.q.errand, "errand", e.a); }
    this.threatT -= dt; if (this.threatT > 0) return; this.threatT = 0.1; const by = new Map<number, { w: number; k: string; kw: number; x: number; y: number; d: number }>();
    if (!s.over && !s.held) for (const f of s.foes) {
      const heavy = f.d.boss ? 40 : f.k === "marked" ? 20 : f.k === "slab" ? 6 : f.k === "crier" || f.k === "gob" ? 3 : f.d.speed > 4 ? 2 : 1; if (f.st !== St.hunt && f.st !== St.wind && !(f.d.boss && f.st !== St.sleep)) continue; const d = Math.hypot(f.x - s.x, f.y - s.y); if (d > (f.d.boss ? 60 : 22)) continue; const p = view.project(f.x, f.y, 0.9); if (!out(p, -6)) continue;
      const k = Math.round((Math.atan2(f.y - s.y, f.x - s.x) / (Math.PI * 2)) * 8), q = by.get(k) ?? { w: 0, k: f.k, kw: 0, x: 0, y: 0, d: 99 }; q.w += heavy; if (heavy > q.kw) { q.kw = heavy; q.k = f.k; } if (d < q.d) { q.d = d; q.x = p.x; q.y = p.y; } by.set(k, q);
    }
    const top = [...by.values()].filter((q) => q.w >= 3).sort((a, b) => b.w / b.d - a.w / a.d); let last = on ? this.rim(view, me, gp!.x, gp!.y, 34) : null;
    this.threats.forEach((t, i) => {
      const q = top[i], c = q ? `threat show${q.kw >= 6 ? " big" : ""}` : "threat"; if (t.e.className !== c) t.e.className = c; if (!q) return; const e = this.rim(view, me, q.x, q.y); if (last && Math.hypot(e.x - last.x, e.y - last.y) < 52) { if (e.y > H / 2) e.y -= 56; else e.y += 56; } last = e;
      if (t.k !== q.k) { t.k = q.k; t.p.replaceChildren(thing("foe_" + q.k, 30, "boss")); } const at = `translate(${e.x.toFixed(0)}px,${e.y.toFixed(0)}px)`, o = Math.max(0.6, Math.min(1, 1.6 - q.d / 22)).toFixed(1); if (this.was["t" + i] !== at) { this.was["t" + i] = at; t.e.style.transform = at; } this.turn(t.e, "t" + i, e.a); if (this.was["o" + i] !== o) { this.was["o" + i] = o; t.e.style.opacity = o; }
    });
  }
  private drawMap(s: Sim, tgt: { x: number; y: number } | null) {
    const g = this.map.getContext("2d"); if (!g || !this.mapBase) return; const z = s.zone, k = 176 / Math.max(z.w, z.h), ox = (176 - z.w * k) / 2, oy = (176 - z.h * k) / 2; g.clearRect(0, 0, 176, 176); g.drawImage(this.mapBase, 0, 0); const dot = (x: number, y: number, r: number, c: string) => { g.fillStyle = c; g.beginPath(); g.arc(ox + x * k, oy + y * k, r, 0, 7); g.fill(); };
    const heat = new Map<number, number>(); for (const f of s.foes) if (f.st >= 2) { const c = Math.floor(f.x / 4) + Math.floor(f.y / 4) * 99; heat.set(c, (heat.get(c) ?? 0) + 1); } for (const [c, v] of heat) if (v > 1) { g.globalAlpha = Math.min(0.8, 0.3 + v * 0.06); dot((c % 99) * 4 + 2, Math.floor(c / 99) * 4 + 2, 5 + Math.min(9, v), "#f0563a"); } g.globalAlpha = 1;
    if (s.revealed) for (const c of s.caches) if (!c.open) dot(c.x, c.y, 4, "#57d0b8"); for (const b of s.bells) dot(b.x, b.y, 7, "#ffc46a"); for (const h of s.haz) if (h.k === "wall" && !h.st) dot(h.x, h.y, 2.6, "#f0903a"); if (s.marker) dot(s.marker.x, s.marker.y, 7, "#8fe0d0"); streetDots(s, dot); if (tgt) { g.strokeStyle = "rgba(255,212,138,.65)"; g.lineWidth = 2.5; g.setLineDash?.([5, 5]); g.beginPath(); g.moveTo(ox + s.x * k, oy + s.y * k); g.lineTo(ox + tgt.x * k, oy + tgt.y * k); g.stroke(); g.setLineDash?.([]); }
    for (const q of s.sites) if (!q.done && !q.side) { dot(q.x, q.y, 9, "#3a1d03"); dot(q.x, q.y, 7, "#ffc04a"); } const e = z.exit; g.fillStyle = s.exitOpen ? "#ffd48a" : "#93a59f"; g.fillRect(ox + e.x * k - 6, oy + e.y * k - 6, 12, 12); g.fillStyle = "#0f1b1b"; g.fillRect(ox + e.x * k - 3, oy + e.y * k - 3, 6, 6);
    const x = ox + s.x * k, y = oy + s.y * k, a = s.face; g.fillStyle = "#fff"; g.strokeStyle = "#0b1213"; g.lineWidth = 3; g.beginPath(); g.moveTo(x + Math.cos(a) * 12, y + Math.sin(a) * 12); g.lineTo(x + Math.cos(a + 2.4) * 9, y + Math.sin(a + 2.4) * 9); g.lineTo(x + Math.cos(a - 2.4) * 9, y + Math.sin(a - 2.4) * 9); g.closePath(); g.stroke(); g.fill();
  }
  dispose() { this.el.remove(); }
}

