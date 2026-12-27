/** Everything on screen while a zone is being played. */
import { BELLS, BIOMES, FOES, GADGETS, JOBS, LEVEL_XP, PEALS, RULES, WEAPONS, type FoeId } from "../core/data";
import { FAMILIES, FIND_BY_ID, familyCount } from "../core/finds";
import type { Ev, Sim } from "../core/sim";
import { h, ic, n } from "../ui/screens/dom";
import { B } from "../core/contract";
import type { Controls } from "./input";
import { St } from "../core/sim";
import type { View } from "../render/view";

const STIR_LINE = ["", "They are listening", "They are gathering", "Every street hears you", "The dead are pouring in", "Something old has woken"];
const EVENTS: Record<string, string> = { drop: "Supply drop incoming. Everyone heard it", herd: "A herd is crossing. Stay quiet or steer it", cut: "The lights went out for a while", ally: "Another Ringer is in trouble", dog: "A dog has found you. It knows where things are hidden", trader: "A trader is here. Bring 12 scrap for a find" };
const HINT: Record<string, string> = { drum: "Blow the drum", car: "Blow the car", alarm: "Set off the alarm", oil: "Light the oil", crane: "Drop the crane", gas: "Light the gas" };
const LESSONS: { id: string; touch: string; keys: string; done: (s: Sim, m: Memo) => boolean }[] = [
  { id: "walk", touch: "Drag on the left side to walk", keys: "Walk with W A S D", done: (s, m) => m.walked > 5 },
  { id: "creep", touch: "Drag a little to creep. The dead find you by sound", keys: "Hold Shift to creep. The dead find you by sound", done: (_s, m) => m.crept > 1.6 },
  { id: "shoot", touch: "You shoot on your own. Shots are loud, so more will come", keys: "You shoot on your own. Shots are loud, so more will come", done: (s) => s.kills > 0 },
  { id: "bell", touch: "Tap the bell, or drag it to aim. The crowd goes to the bell", keys: "Press E to throw the bell at the pointer. The crowd goes to the bell", done: (_s, m) => m.bells > 0 },
  { id: "drum", touch: "Bring them to a red drum, then tap Set off", keys: "Bring them to a red drum, then press G", done: (s) => s.hazardKills > 0 },
  { id: "job", touch: "Follow the arrow to the job. Stand still beside it to work", keys: "Follow the arrow to the job. Stand still beside it to work", done: (s) => !s.sites.length || s.sites.some((q) => q.done || q.p > 0.3) },
];
/** what to do about harm that is not a bite, said once in a while */
const HARM: Record<string, [string, string]> = { fire: ["You are in the fire", "Step out of the flames"], shock: ["Live cable", "Stay off the wet ground"], spores: ["Spores", "Walk out of the cloud"], acid: ["Acid", "Keep back when a Blister bursts"], boom: ["Too close to the blast", "Set it off from further away"], tram: ["Hit by a tram", "Stay off the rails when the horn sounds"], crush: ["Under the crane", "Stand clear of the painted box"], spit: ["Hit by spit", "Keep moving when a Gob rears back"] };
interface Memo { walked: number; crept: number; bells: number }
const div = (c: string, ...k: any[]) => h("div." + c, null, ...k);

export class Hud {
  el: HTMLElement; private q: Record<string, HTMLElement> = {}; private memo: Memo = { walked: 0, crept: 0, bells: 0 }; private lesson = -1; private lessonAt = 0; private calls: { t: string; s: string; k: string; at: number }[] = []; private callUntil = 0; private draftEl: HTMLElement | null = null; private map: HTMLCanvasElement; private mapBase: HTMLCanvasElement | null = null; private mapT = 0; private lastHp = 1; private was: Record<string, string> = {}; private big = false; private met = new Set<string>(); private metT = 0; private lx = 0; private ly = 0; private draftKey: unknown = null; private lastScore = 0; private chip = ""; private vigAt = -9; private harmAt: Record<string, number> = {}; private clock = 0; private threats: HTMLElement[] = []; private threatT = 0;
  onPause: () => void = () => {}; onMet: (id: string) => void = () => {}; onLesson: (done: boolean) => void = () => {};
  constructor(root: HTMLElement, private c: Controls, o: { left: boolean; teach: boolean; met: string[]; buttons: number }) {
    const q = this.q, btn = (k: string, cls: string, label: string, ...kids: any[]) => (q[k] = h("button." + cls, { "aria-label": label }, ...kids)); for (const m of o.met) this.met.add(m); if (o.teach) this.lesson = 0;
    const cd = () => { const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"); s.setAttribute("viewBox", "0 0 100 100"); s.setAttribute("class", "cd"); s.innerHTML = '<circle class="tr" cx="50" cy="50" r="46"/><circle class="fg" cx="50" cy="50" r="46" pathLength="100" stroke-dasharray="100 100" transform="rotate(-90 50 50)"/>'; return s; };
    this.map = document.createElement("canvas"); this.map.width = this.map.height = 176;
    this.el = h("div.hud", { class: `${o.left ? "lefty" : ""} ` },
      (q.vig = div("vig")), (q.arrows = div("edge")), (this.threats = Array.from({ length: 4 }, () => h("i.threat", { "aria-hidden": "true" }))),
      div("tl", (q.hpbox = div("hp", (q.hpghost = h("i.ghost")), (q.hpbar = h("i.fill")), (q.hpn = h("b")))), div("xp", (q.xp = h("i")), (q.lv = h("span"))), (q.job = div("job", (q.jobi = h("span.ji")), div("jt", (q.jobt = h("b")), (q.jobs = h("span")))))),
      div("tc", (q.stir = div("stir", Array.from({ length: 5 }, () => h("i", null, ic("bell", 22))))), div("sc", (q.score = h("b", null, "0")), (q.mult = h("span"))), (q.boss = div("boss", (q.bossn = h("b")), div("bar", (q.bossb = h("i")))))),
      div("tr", btn("pause", "pz", "Pause", h("i"), h("i")), (q.mapbox = h("button.map", { "aria-label": "Map" }, this.map))),
      (q.call = div("call", (q.callt = h("b")), (q.calls = h("span")))), (q.peal = div("peal", (q.pealn = h("b")), (q.pealt = h("span")), div("pb", (q.pealb = h("i"))))), (q.tip = div("tip", (q.tipt = h("span")), (q.tips = h("button.skip", null, "Skip")))), (q.work = div("work", (q.workt = h("span")), div("bar", (q.workb = h("i"))))),
      (q.stick = div("stick", h("i.zone"), (q.knob = h("i.knob")))),
      (q.pad = h("div.btns", { style: `--b:${o.buttons}` }, btn("trig", "rb.trig", "Set off", (q.trigt = h("span.tt")), (q.trign = h("b"))), btn("gad", "rb.gad", "Gadget", (q.gadi = h("span.i")), (q.gadn = h("b.n"))), btn("swap", "rb.swap", "Swap weapon", (q.swi = h("span.i")), (q.ammo = h("b.n")), (q.hold = h("em", null, "Hold"))), btn("dash", "rb.dash", "Dash", (q.dcd = cd() as unknown as HTMLElement), h("span.i", null, ic("dash", 30))), btn("bell", "rb.bell", "Throw bell", (q.bcd = cd() as unknown as HTMLElement), (q.belli = h("span.i")), (q.belln = h("b.n"))))));
    root.append(this.el);
    c.bindAim(q.bell, "bell"); c.bindAim(q.gad, "gadget"); c.bindTap(q.dash, () => c.tap(B.dash)); c.bindTap(q.trig, () => c.tap(B.trigger)); c.bindTap(q.pause, () => this.onPause()); c.bindTap(q.mapbox, () => { this.big = !this.big; q.mapbox.classList.toggle("big", this.big); }); c.bindTap(q.tips, () => { this.lesson = -1; this.onLesson(true); });
    c.bindHold(q.swap, () => c.tap(B.swap), () => { c.holdFire = !c.holdFire; this.say(c.holdFire ? "Holding fire" : "Shooting again", c.holdFire ? "Press and hold the weapon to shoot again" : "", ""); });
    c.onStick = (s) => { q.stick.classList.toggle("on", s.on); if (s.on) { q.stick.style.left = `${s.x}px`; q.stick.style.top = `${s.y}px`; q.stick.style.bottom = "auto"; } else { q.stick.style.left = q.stick.style.top = q.stick.style.bottom = ""; } q.knob.style.transform = `translate(${s.dx}px,${s.dy}px)`; };
  }
  private set(k: string, v: string) { if (this.was[k] !== v) { this.was[k] = v; this.q[k].textContent = v; } }
  private sty(k: string, p: string, v: string) { const id = k + p; if (this.was[id] !== v) { this.was[id] = v; this.q[k].style.setProperty(p, v); } }
  private cls(k: string, c: string, on: boolean) { const id = k + "." + c, v = on ? "1" : ""; if (this.was[id] !== v) { this.was[id] = v; this.q[k].classList.toggle(c, on); } }
  private icon(k: string, name: string, s: number) { const id = k + "#"; if (this.was[id] !== name) { this.was[id] = name; this.q[k].replaceChildren(ic(name, s)); } }
  say(t: string, s = "", k = "") { if (this.calls.length > 3) this.calls.splice(1, 1); this.calls.push({ t, s, k, at: 0 }); }
  start(s: Sim) {
    const sp = s.cfg.spec; this.lx = s.x; this.ly = s.y; this.say(BIOMES.find((b) => b.id === sp.biome)!.name, [JOBS[sp.job].brief, ...sp.rules.map((r) => `${RULES[r].name}: ${RULES[r].brief.toLowerCase()}`)].join(". "), "big");
    const z = s.zone, k = 176 / Math.max(z.w, z.h), b = document.createElement("canvas"); b.width = b.height = 176; const g = b.getContext("2d"); if (g) { g.translate((176 - z.w * k) / 2, (176 - z.h * k) / 2); g.fillStyle = "#22383c"; g.fillRect(0, 0, z.w * k, z.h * k); for (let y = 0; y < z.h; y++) for (let x = 0; x < z.w; x++) { const v = z.solid[y * z.w + x]; if (v === 1 || v === 3) { g.fillStyle = "#0c1516"; g.fillRect(x * k, y * k, k + 0.6, k + 0.6); } else if (z.room[y * z.w + x]) { g.fillStyle = "#31494c"; g.fillRect(x * k, y * k, k + 0.6, k + 0.6); } } for (const r of z.rails) { g.fillStyle = "#6d5a40"; g.fillRect(0, r.y * k - 1.5, z.w * k, 3); } } this.mapBase = b;
  }
  events(evs: Ev[], s: Sim) {
    for (const e of evs) switch (e.t) {
      case "stir": this.say(STIR_LINE[e.n!], `Stir ${e.n}. Score times ${[1, 1.25, 1.5, 2, 2.5, 3][e.n!]}`, "stir"); this.cls("stir", "pop", false); requestAnimationFrame(() => this.cls("stir", "pop", true)); break;
      case "event": this.say(EVENTS[e.k!] ?? "", "", "event"); break; case "peal": this.say(e.k === "Ring" ? "Peal of ten" : e.k!, `+${n((PEALS.find((p) => p.n === e.r)?.score ?? 0) * s.mult)}`, "peal"); break;
      case "boss": this.say(FOES[e.k as FoeId]?.name ?? "", FOES[e.k as FoeId]?.line ?? "", "boss"); break; case "bossdown": this.say("It is down", "", "peal"); break;
      case "jobdone": this.say("Job done", "Get to the tram stop and stand by the post", "peal"); break; case "jobfail": this.say("The job is lost", "You can still ride out from the tram stop", "boss"); break;
      case "calltram": this.say("Tram is coming", `Hold the stop for ${Math.round(e.n!)} seconds`, "stir"); break; case "tram": this.say("Get on", "", "peal"); break; case "tramgone": this.say("It left without you", "Call the next one", "boss"); break;
      case "breaker": this.say("Breaker on", "They heard that", ""); break; case "carry": this.say("Battery in hand", "Walk it to the tram. Dash to drop it", ""); break; case "found": this.say(e.k === "ringer" ? "They will fight beside you" : "Follow me", e.k === "ringer" ? "" : "Walk them to the tram stop", ""); break; case "allydown": this.say("We lost one", "", "boss"); break; case "safe": this.say("Safe", "", "peal"); break;
      case "side": this.say(e.k === "radio" ? "Radio on" : "Stash open", e.k === "radio" ? "Every cache is on the map" : "Pick a find", ""); break; case "secondwind": this.say("Second wind", "", "peal"); break; case "laststand": this.say("Last stand", "Everything near is stunned", "peal"); break; case "chime": this.say(`Chime: ${FAMILIES[e.k as keyof typeof FAMILIES]?.chime ?? ""}`, FAMILIES[e.k as keyof typeof FAMILIES]?.chimeLine ?? "", "peal"); break; case "horn": this.say("Tram on the line", "Stay off the rails", "boss"); break;
      case "nestdown": this.say("Growth destroyed", "", ""); break; case "drill": this.say("Drill running", "Keep them off it", ""); break; case "stilled": this.say("The bell is still", "", "peal"); break; case "throw": if (e.k === "bell") this.memo.bells++; break;
      case "hurt": { if (this.clock - this.vigAt > 0.45) { this.vigAt = this.clock; this.cls("vig", "hit", false); requestAnimationFrame(() => this.cls("vig", "hit", true)); } const why = HARM[e.k ?? ""]; if (why && this.clock - (this.harmAt[e.k!] ?? -99) > 14) { this.harmAt[e.k!] = this.clock; this.calls.unshift({ t: why[0], s: why[1], k: "boss", at: 0 }); this.callUntil = Math.min(this.callUntil, this.clock); } if (e.a !== undefined) { const m = h("i.from", { style: `transform:rotate(${e.a}rad)` }); this.q.arrows.append(m); setTimeout(() => m.remove(), 700); } break; }
    }
  }
  frame(s: Sim, now: number, dt: number, tgt: { x: number; y: number; d: number } | null, view: View) {
    const q = this.q; this.clock = now; if (q.arrows.firstChild) { const p = view.project(s.x, s.y, 0.8); q.arrows.style.left = `${p.x}px`; q.arrows.style.top = `${p.y}px`; } this.edges(s, dt, view); const hp = Math.max(0, s.hp / s.maxHp); this.lastHp += (hp - this.lastHp) * Math.min(1, dt * (hp < this.lastHp ? 2.2 : 12)); this.sty("hpbar", "width", `${(hp * 100).toFixed(1)}%`); this.sty("hpghost", "width", `${(this.lastHp * 100).toFixed(1)}%`); this.set("hpn", `${Math.ceil(s.hp)}`); this.cls("hpbox", "low", hp < 0.3); this.cls("vig", "low", hp < 0.3 && hp > 0);
    const a0 = s.level ? LEVEL_XP[s.level - 1] ?? 0 : 0, a1 = LEVEL_XP[s.level] ?? a0 + 1; this.sty("xp", "width", `${Math.min(100, ((s.xp - a0) / (a1 - a0)) * 100).toFixed(1)}%`); this.set("lv", `Level ${s.level + 1}`);
    const st = Math.floor(s.stir), kids = q.stir.children; const sk = `${st}:${Math.round((s.stir - st) * 12)}`; if (this.was.stirv !== sk) { this.was.stirv = sk; for (let i = 0; i < 5; i++) { const e = kids[i] as HTMLElement; e.className = i < st ? "y" : i === st ? "p" : ""; e.style.setProperty("--p", i === st ? String(s.stir - st) : "0"); } q.stir.setAttribute("aria-label", `Stir ${st} of 5`); }
    if (Math.floor(now * 6) !== Math.floor((now - dt) * 6)) { const v = s.score().total; if (v !== this.lastScore) { this.lastScore = v; this.set("score", n(v)); } } this.set("mult", s.mult > 1 ? `×${s.mult}` : "");
    // job line
    const main = s.sites.filter((x) => !x.side), done = main.filter((x) => x.done).length; let t = JOBS[s.job].brief, sub = tgt ? `${Math.round(tgt.d)} m` : ""; const icn = s.exitOpen ? "tram" : s.job;
    if (s.exitOpen) { if (s.tramHere) { t = "Get on the tram"; sub = `Leaves in ${Math.max(0, Math.ceil(s.leaveAt - s.t))}`; } else if (s.tramAt > 0) { t = "Hold the tram stop"; sub = `${Math.max(0, Math.ceil(s.tramAt - s.t))} seconds`; } else t = "Ride home from the tram stop"; }
    else if (s.job === "power") t = `Restart the breakers, ${done} of ${main.length}`; else if (s.job === "nest") t = `Destroy the growths, ${done} of ${main.length}`; else if (s.job === "escort") t = s.allies.some((x) => x.k.startsWith("survivor") && !x.found && !x.dead) ? "Find the survivors" : "Walk them to the tram"; else if (s.job === "gather") { t = "Clear crowds with hazards"; sub = `${Math.min(s.gatherN, s.gatherGoal)} of ${s.gatherGoal}`; } else if (s.job === "vault") { const v = main[0]; t = v?.on ? (v.foe > 0 ? "Drill jammed. Clear them off" : "Protect the drill") : "Start the drill"; if (v?.on) sub = `${Math.floor((v.p / v.need) * 100)}%`; } else if (s.job === "cell") t = s.carry ? "Carry it to the tram stop" : "Get the battery"; else if (s.job === "endless") { t = "Hold out"; sub = `${Math.floor(s.t / 60)}:${String(Math.floor(s.t % 60)).padStart(2, "0")}`; }
    this.set("jobt", t); this.set("jobs", sub); this.icon("jobi", icn, 24); if (this.chip !== t) { this.chip = t; this.cls("job", "new", false); requestAnimationFrame(() => this.cls("job", "new", true)); }
    // buttons
    const bm = s.bellMax(), bp = s.bellCharges >= bm ? 1 : 1 - Math.max(0, s.bellCd) / s.bellCdMax(); this.icon("belli", s.bell, 46); this.set("belln", bm > 1 ? String(s.bellCharges) : ""); this.ring("bcd", bp); this.cls("bell", "off", s.bellCharges < 1); this.ring("dcd", 1 - Math.max(0, s.dashCd) / s.dashCdMax()); this.cls("dash", "off", s.dashCd > 0); if (s.gadget) this.icon("gadi", s.gadget, 32); this.cls("gad", "none", !s.gadget); this.set("gadn", String(s.gadgets)); this.cls("gad", "off", s.gadgets < 1); this.icon("swi", s.weapon.id, 32); this.set("ammo", s.reload > 0 ? "···" : String(s.ammo[s.wi])); this.cls("swap", "holding", this.c.holdFire); this.cls("pad", "carry", s.carry);
    const hn = s.hint && (s.hint.n > 0 || s.hint.label === "alarm") ? s.hint : null; this.cls("trig", "show", !!hn); if (hn) { this.set("trigt", HINT[hn.label] ?? "Set off"); this.set("trign", hn.n ? String(hn.n) : ""); this.cls("trig", "hot", hn.n >= 4); }
    // peal
    this.cls("peal", "show", s.peal >= 4); if (s.peal >= 4) { this.set("pealn", String(s.peal)); this.set("pealt", s.peal >= 50 ? "Full peal" : s.peal >= 25 ? "Chorus" : s.peal >= 10 ? "Ring" : "Peal"); this.sty("pealb", "width", `${Math.min(100, (s.pealT / 3) * 100).toFixed(0)}%`); }
    // standing work
    let w: { p: number; t: string } | null = null; for (const x of s.sites) if (!x.done && x.p > 0.05 && (x.x - s.x) ** 2 + (x.y - s.y) ** 2 < 7.5) { if (x.k === "breaker") w = { p: x.p / x.need, t: "Restarting" }; if (x.k === "stash") w = { p: x.p / x.need, t: "Opening the stash" }; if (x.k === "radio") w = { p: x.p / x.need, t: "Tuning the radio" }; if (x.k === "bigbell") w = { p: x.p / x.need, t: "Holding the bell still" }; if (x.k === "vault" && !x.on) w = { p: x.p / 1.2, t: "Starting the drill" }; } if (!w && s.exitP > 0.05 && s.tramAt < 0) w = { p: s.exitP, t: "Ringing for the tram" }; if (s.trader && s.trader.p > 0) w = { p: s.trader.p / 1.2, t: "Trading 12 scrap" }; this.cls("work", "show", !!w); if (w) { this.set("workt", w.t); this.sty("workb", "width", `${Math.min(100, w.p * 100).toFixed(0)}%`); }
    // boss
    const boss = s.foes.find((f) => (f.d.boss || f.k === "marked") && f.st !== 0 && (f.d.boss || (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 240)); this.cls("boss", "show", !!boss); if (this.was.bossy !== (boss ? "1" : "")) { this.was.bossy = boss ? "1" : ""; this.el.classList.toggle("bossy", !!boss); } if (boss) { this.set("bossn", boss.d.name); this.sty("bossb", "width", `${Math.max(0, (boss.hp / boss.max) * 100).toFixed(1)}%`); }
    // callouts, one at a time
    if (now > this.callUntil) { const c = this.calls.shift(); if (c) { q.call.className = `call show${c.k ? " k-" + c.k : ""}`; q.callt.textContent = c.t; q.calls.textContent = c.s; this.callUntil = now + (c.k === "big" ? 3.4 : c.s ? 2.3 : 1.4) * (this.calls.length > 1 ? 0.7 : 1); } else if (q.call.classList.contains("show")) q.call.classList.remove("show"); }
    // lessons and first meetings
    const mv = Math.hypot(s.x - this.lx, s.y - this.ly); this.lx = s.x; this.ly = s.y; this.memo.walked += mv; if (s.mag === 1) this.memo.crept += dt;
    if (this.lesson >= 0) { const L = LESSONS[this.lesson]; if (L && this.lessonAt === 0 && (this.lesson > 0 || now > 3.4)) { this.lessonAt = now; q.tipt.textContent = this.c.touch ? L.touch : L.keys; q.tip.classList.add("show"); } if (!L) { this.lesson = -1; q.tip.classList.remove("show"); this.onLesson(true); } else if (this.lessonAt && ((L.done(s, this.memo) && now - this.lessonAt > 1.6) || now - this.lessonAt > 28)) { this.lesson++; this.lessonAt = 0; if (this.lesson >= LESSONS.length) { this.lesson = -1; q.tip.classList.remove("show"); this.onLesson(true); } } }
    else if (this.metT <= 0) { for (const f of s.foes) if (f.k !== "drifter" && !this.met.has(f.k) && !f.d.boss && (f.x - s.x) ** 2 + (f.y - s.y) ** 2 < 60) { this.met.add(f.k); this.onMet(f.k); q.tipt.textContent = `${f.d.name}. ${f.d.line}`; q.tip.classList.add("show", "foe"); this.metT = 4.5; break; } if (this.metT <= 0 && q.tip.classList.contains("foe")) q.tip.classList.remove("show", "foe"); } else this.metT -= dt;
    this.mapT -= dt; if (this.mapT <= 0) { this.mapT = 0.15; this.drawMap(s, tgt); }
    if (s.draft !== this.draftKey) { this.draftKey = s.draft; this.draftEl?.remove(); this.draftEl = null; if (s.draft) this.openDraft(s); }
  }
  /** small marks at the edge of the picture for hunters you can't see yet */
  private edges(s: Sim, dt: number, view: View) {
    this.threatT -= dt; if (this.threatT > 0) return; this.threatT = 0.1; const W = view.width, H = view.height, me = view.project(s.x, s.y, 0.8), by = new Map<number, { w: number; big: boolean; x: number; y: number; d: number }>();
    if (!s.over && !s.draft) for (const f of s.foes) {
      const big = !!f.d.boss || f.k === "marked" || f.k === "slab"; if (f.st !== St.hunt && f.st !== St.wind && !(f.d.boss && f.st !== St.sleep)) continue; const d = Math.hypot(f.x - s.x, f.y - s.y); if (d > (f.d.boss ? 60 : 24)) continue; const p = view.project(f.x, f.y, 0.9); if (p.x > -6 && p.x < W + 6 && p.y > -6 && p.y < H + 6) continue;
      const k = Math.round((Math.atan2(f.y - s.y, f.x - s.x) / (Math.PI * 2)) * 10), q = by.get(k) ?? { w: 0, big: false, x: 0, y: 0, d: 99 }; q.w += f.d.boss ? 40 : big ? 6 : f.d.speed > 4 ? 2 : 1; q.big ||= big; if (d < q.d) { q.d = d; q.x = p.x; q.y = p.y; } by.set(k, q);
    }
    const top = [...by.values()].filter((q) => q.w >= 2).sort((a, b) => b.w / b.d - a.w / a.d); const L = 20, R = W - 20, T = 20, B2 = H - 20;
    this.threats.forEach((e, i) => {
      const q = top[i]; if (!q) { if (e.className !== "threat") e.className = "threat"; return; } const dx = q.x - me.x, dy = q.y - me.y, k = Math.min(dx > 0 ? (R - me.x) / dx : dx < 0 ? (L - me.x) / dx : 9, dy > 0 ? (B2 - me.y) / dy : dy < 0 ? (T - me.y) / dy : 9);
      e.className = `threat show${q.big ? " big" : ""}`; e.style.transform = `translate(${(me.x + dx * k).toFixed(0)}px,${(me.y + dy * k).toFixed(0)}px) rotate(${Math.atan2(dy, dx).toFixed(2)}rad) scale(${Math.min(1.5, 0.8 + q.w * 0.05).toFixed(2)})`; e.style.opacity = String(Math.max(0.45, Math.min(1, 1.5 - q.d / 22)));
    });
  }
  private ring(k: string, p: number) { const v = `${Math.round(Math.max(0, Math.min(1, p)) * 100)} 100`; if (this.was[k] !== v) { this.was[k] = v; (this.q[k].lastElementChild as SVGElement).setAttribute("stroke-dasharray", v); } }
  private drawMap(s: Sim, tgt: { x: number; y: number } | null) {
    const g = this.map.getContext("2d"); if (!g || !this.mapBase) return; const z = s.zone, k = 176 / Math.max(z.w, z.h), ox = (176 - z.w * k) / 2, oy = (176 - z.h * k) / 2; g.clearRect(0, 0, 176, 176); g.drawImage(this.mapBase, 0, 0); const dot = (x: number, y: number, r: number, c: string) => { g.fillStyle = c; g.beginPath(); g.arc(ox + x * k, oy + y * k, r, 0, 7); g.fill(); };
    const heat = new Map<number, number>(); for (const f of s.foes) if (f.st >= 2) { const c = Math.floor(f.x / 4) + Math.floor(f.y / 4) * 99; heat.set(c, (heat.get(c) ?? 0) + 1); } for (const [c, v] of heat) if (v > 1) { g.globalAlpha = Math.min(0.75, 0.2 + v * 0.06); dot((c % 99) * 4 + 2, Math.floor(c / 99) * 4 + 2, 5 + Math.min(9, v), "#c5472f"); } g.globalAlpha = 1;
    if (s.revealed) for (const c of s.caches) if (!c.open) dot(c.x, c.y, 3, "#4fa394"); for (const b of s.bells) dot(b.x, b.y, 6, "#ffc46a"); if (s.marker) dot(s.marker.x, s.marker.y, 6, "#8fe0d0"); for (const q of s.sites) if (!q.done && !q.side) dot(q.x, q.y, 6, "#f0b050"); const e = z.exit; g.strokeStyle = s.exitOpen ? "#ffd48a" : "#7f8f8a"; g.lineWidth = 3; g.strokeRect(ox + e.x * k - 5, oy + e.y * k - 5, 10, 10); if (tgt) { g.strokeStyle = "rgba(255,212,138,.5)"; g.lineWidth = 2; g.beginPath(); g.moveTo(ox + s.x * k, oy + s.y * k); g.lineTo(ox + tgt.x * k, oy + tgt.y * k); g.stroke(); } dot(s.x, s.y, 6.5, "#0c1516"); dot(s.x, s.y, 5, "#fff4dc");
  }
  private openDraft(s: Sim) {
    const at = performance.now(), pick = (i: number) => { if (performance.now() - at < 320) return; this.c.pick = i; };
    const card = (o: { kind: string; id: string }, i: number) => { if (o.kind === "weapon") { const w = WEAPONS[o.id as keyof typeof WEAPONS]; return h("button.dc", { onclick: () => pick(i + 1) }, h("div.di", null, ic(w.id, 44)), h("div.dt", null, h("b", null, w.name), h("span", null, w.line), h("small", null, `Weapon. Replaces your ${s.weapon.name}`))); } const f = FIND_BY_ID[o.id], c = familyCount(s.finds, f.fam), F = FAMILIES[f.fam]; return h("button.dc", { class: "f-" + f.fam, onclick: () => pick(i + 1) }, h("div.di", null, ic(f.fam, 44)), h("div.dt", null, h("b", null, f.name), h("span", null, f.line), h("small", null, h("i", { class: c + 1 >= 1 ? "y" : "" }), h("i", { class: c >= 1 ? "y" : "" }), h("i", { class: c >= 2 ? "y" : "" }), c === 2 ? `Completes ${F.chime}` : c > 2 ? `${F.name}. ${F.chime} is active` : `${F.name}, ${c + 1} of 3 for ${F.chime}`))); };
    this.draftEl = h("div.draft", { role: "dialog", "aria-label": "Pick a find" }, h("h2", null, "Pick a find"), s.draft!.map(card), h("div.dr", null, s.rerolls > 0 && h("button", { onclick: () => pick(4) }, ic("replay", 20), `New cards (${s.rerolls})`), h("button", { onclick: () => pick(5) }, ic("health", 20), "Skip and heal 12"))); this.el.append(this.draftEl);
  }
  dispose() { this.el.remove(); }
}
void BELLS; void GADGETS;
