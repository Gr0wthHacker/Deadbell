import * as THREE from "three";
import "./ui/kit.css"; import "./ui/look.css"; import "./ui/look-ride.css"; import "./ui/look-gear.css"; import "./ui/look-guild.css"; import "./ui/hud.css";
import { GameAudio } from "./audio/audio";
import { LocalProvider, type KV, type Submitted } from "./core/boards";
import { hallBonus } from "./core/guild";
import { loadSave, newSave, NO_HALL, type Save } from "./core/meta";
import { generatedName as randomName } from "./core/names";
import { applyResult, bank, dayKey, liftRun, MODE_NAME, pickOffer, rideHome, runScore, startRun, weekKey, type Run } from "./core/route";
import { Stage, type StageView } from "./render/stage";
import { loadPack } from "./render/pack";
import { loadPeople } from "./render/crowd";
import { dress, worn } from "./render/outfits";
import { QUALITY, View } from "./render/view";
import { playZone, type PlayDeps } from "./play/session";
import { mount, mountHaul, mountRoute, type App, type ScreenId } from "./ui/screens/index";
import type { Resume } from "./ui/screens/play";
import { h, ic, n, screen as sheetScreen } from "./ui/screens/dom";

type PlayAuto = NonNullable<PlayDeps["auto"]>;
const KEY = "deadbell.save", RUN = "deadbell.run", mem = new Map<string, string>();
/** Another tab has written newer progress. This one must not write over it. */
let elsewhere = false;
/** Storage can be blocked. Then the game still plays, but forgets when it closes. */
const kv: KV & { ok: boolean } = { ok: true, get(k) { const m = mem.get(k); if (m !== undefined) return m; try { return localStorage.getItem(k); } catch { this.ok = false; return null; } }, set(k, v) { mem.set(k, v); if (elsewhere) return; try { localStorage.setItem(k, v); } catch { try { /* full: kept replays go before progress does */ localStorage.removeItem("deadbell.boards.runs"); localStorage.setItem(k, v); } catch { this.ok = false; } } } };
const $ = (id: string) => document.getElementById(id)!;
const canvas = $("view") as HTMLCanvasElement, ui = $("ui"), play = $("play"), toastEl = $("toast"), load = $("load");
const fail = (t: string, again = "Try again") => { load.hidden = false; load.className = ""; load.replaceChildren(h("h1", null, "Deadbell"), h("p", null, t), h("button", { onclick: () => location.reload() }, again)); };

/** A run in progress, kept after every stop so a closed tab costs one stop at most. */
interface Kept { v: 1; who: string; practice: boolean; /** times this stop has been started */ starts: number; run: Run }
function readRun(who: string): Kept | null { try { const k = JSON.parse(kv.get(RUN) || "null") as Kept | null; return k && k.v === 1 && k.who === who && k.run?.v === 1 && Array.isArray(k.run.played) && Array.isArray(k.run.offers) && (k.run.over || k.run.offers.length > 0) ? { ...k, run: liftRun({ ...k.run, current: null }) } : null; } catch { return null; } }
/** Safari says 4 cores for every iPhone, so it can't be judged by that */
const APPLE = /iP(hone|ad|od)/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && (navigator.maxTouchPoints ?? 0) > 1);

async function boot() {
  const bar = load.querySelector("i") as HTMLElement; let done = 0; const step = <T,>(p: Promise<T>, w: number) => p.then((v) => { done += w; bar.style.width = `${done}%`; return v; });
  const old = kv.get(KEY); let found: Save | null = null; try { found = old ? loadSave(old) : null; } catch (e) { console.error(e); } if (old && !found) kv.set(KEY + ".broken", old);
  const seed = (Date.now() ^ (Math.random() * 2 ** 31)) >>> 0, save: Save = found ?? newSave(seed, randomName(seed), Date.now());
  const phone = matchMedia("(pointer: coarse)").matches, cores = navigator.hardwareConcurrency || 4, set0 = save.settings.quality, tier = set0 === "low" || set0 === "high" ? set0 : phone ? (APPLE || cores >= 6 ? "medium" : "low") : cores >= 4 ? "high" : "medium", q = QUALITY[tier];
  let r: THREE.WebGLRenderer; try { r = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance", stencil: false }); } catch { fail("This browser can't draw 3D. Try another browser, or turn on hardware acceleration."); return; }
  const [kit, people] = await Promise.all([step(loadPack("assets/kit"), 55), step(loadPeople("assets/people").then((p) => dress(p, worn(save))), 30), step(document.fonts?.load("700 20px Bitter").then(() => document.fonts.load("600 16px Barlow")).catch(() => null) ?? Promise.resolve(), 5)]);
  const audio = new GameAudio(); void audio.load("assets/audio");
  const mk = (w: number, hh: number) => { const c = document.createElement("canvas"); c.width = w; c.height = hh; return c; }, view = new View(r, kit, people, q, { make: mk, tex: (c) => { const t = new THREE.CanvasTexture(c as unknown as HTMLCanvasElement); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; /* once it is on the graphics card the canvas can go: phones allow very little canvas memory */ t.onUpdate = () => { c.width = c.height = 1; }; return t; } }), stage = new Stage(r, kit, people, q.low);
  ui.hidden = false; view.resizeTo();
  { const fit = () => view.resizeTo(), turned = () => { fit(); setTimeout(() => dispatchEvent(new Event("resize")), 350); }; addEventListener("resize", fit); addEventListener("orientationchange", turned); window.visualViewport?.addEventListener("resize", fit); document.addEventListener("gesturestart", (e) => e.preventDefault()); }
  { let t = 0; const wait = () => { t = window.setTimeout(() => (document.hidden ? wait() : fail("This device stopped drawing the game. Your run is kept from the last stop.")), 9000); }; canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); clearTimeout(t); wait(); }); canvas.addEventListener("webglcontextrestored", () => clearTimeout(t)); }
  const provider = new LocalProvider(kv); let screen: ScreenId | "sheet" = "home", at: "menu" | "zone" = "menu", clear = false, toastT = 0, run: Run | null = null, busy = false, shown = set0;
  let met: string[] = []; try { const m = JSON.parse(kv.get("deadbell.met") ?? "[]"); if (Array.isArray(m)) met = m.filter((x) => typeof x === "string"); } catch { /* start the list again */ }
  // ---- the 3D set shows through any screen marked "see" or "home". The default view for each screen; the screen itself may ask for another
  const VIEW: Partial<Record<ScreenId, StageView>> = { home: "home", gear: "gear", item: "gear", ringers: "ringers", depot: "depot", guild: "guild" }, calm = matchMedia("(prefers-reduced-motion: reduce)");
  const see = () => { const el = ui.firstElementChild as HTMLElement | null; clear = !!el && (el.classList.contains("see") || el.classList.contains("home")); ui.classList.toggle("clear", clear); if (clear && el) { const b = el.getBoundingClientRect(), wide = innerWidth > innerHeight; stage.column = wide && b.right > innerWidth * 0.62; stage.setLeft(wide && !stage.column ? b.right : 430); } };
  new MutationObserver(see).observe(ui, { childList: true }); addEventListener("resize", see);
  { // a drag or tap on an empty part of such a screen belongs to the set. Up and down still scrolls
    let id = -1, x = 0, y = 0, x0 = 0, y0 = 0, t0 = 0, far = false; const SOLID = "button,a,input,select,textarea,label,[role=button],.panel,.rows,.top,.nav,.purse,.base,[class*='fr-'],[data-solid]", empty = (e: Event) => { const el = e.target as Element | null; return clear && !!el?.closest && ui.contains(el) && !el.closest(SOLID); };
    ui.addEventListener("pointerdown", (e) => { if (e.isPrimary === false || !empty(e)) return; id = e.pointerId; x = x0 = e.clientX; y = y0 = e.clientY; t0 = e.timeStamp; far = false; });
    addEventListener("pointermove", (e) => { if (e.pointerId !== id) return; if (!far && Math.hypot(e.clientX - x0, e.clientY - y0) > 8) far = true; if (far) stage.spin(e.clientX - x); x = e.clientX; y = e.clientY; });
    addEventListener("pointerup", (e) => { if (e.pointerId !== id) return; id = -1; if (!far && e.timeStamp - t0 < 600) stage.pick(x, y); }); addEventListener("pointercancel", (e) => { if (e.pointerId === id) id = -1; });
  }
  /** Guild weeks, contests and the boards turn at midnight UTC. Screens drawn on an older day are drawn again. */
  let today = dayKey(Date.now()), told = false, owner = save.id, shownArg: unknown; const TIMED: string[] = ["home", "lines", "guild", "events", "war", "raid", "boards"];
  const newDay = () => { const d = dayKey(Date.now()); if (d === today) return; today = d; const id = screen, was = ui.firstChild; void app.reload().then(() => { if (at === "menu" && screen === id && ui.firstChild === was && id !== "sheet" && TIMED.includes(id)) { const y = ui.scrollTop; mount(ui, app, id, shownArg); see(); ui.scrollTop = y; } }); };
  setInterval(() => { if (at === "menu" && !document.hidden) newDay(); }, 20000);
  const app: App & { resume?: Resume | null } = {
    save, provider, guild: null, hall: NO_HALL, now: () => Date.now(),
    go(id, arg) { screen = id; shownArg = arg; stage.onPick = null; stage.set(app.save, app.guild); const v = VIEW[id]; if (v) stage.view(v); mount(ui, app, id, arg); see(); ui.scrollTop = 0; audio.play("uitap", { vol: 0.5 }); newDay(); },
    persist() {
      if (app.save.id !== owner) { /* a save from another device: its runs, boards and guild are not the ones kept here */ owner = app.save.id; run = null; app.resume = null; drop(); for (const k of ["deadbell.boards", "deadbell.boards.runs", "deadbell.boards.first"]) kv.set(k, ""); store(); location.reload(); return; }
      store(); if (!kv.ok && !told) { told = true; app.toast("This device can't store more, so progress won't be kept"); } stage.set(app.save, app.guild); void app.reload().then(() => { if (at === "menu" && screen === "home") mount(ui, app, "home"); }); },
    async reload() { app.guild = await provider.guild(app.save, Date.now()); const m = app.guild?.members.find((x) => x.id === app.save.id) ?? null; app.hall = app.guild && m ? hallBonus(app.guild, m, Date.now()) : NO_HALL; stage.set(app.save, app.guild); },
    toast(t) { if (!t) return; toastEl.textContent = t; toastEl.classList.add("show"); clearTimeout(toastT); toastT = window.setTimeout(() => toastEl.classList.remove("show"), 2600); },
    applySettings() { const s = app.save.settings, R = document.documentElement; R.style.setProperty("--t", String(s.text || 1)); R.classList.toggle("still", !s.motion); R.classList.toggle("safe", s.colors === "safe"); audio.volumes.music = s.music; audio.volumes.sfx = s.sfx; stage.motion = s.motion && !calm.matches; if (s.quality !== shown) { shown = s.quality; app.toast("The new detail starts the next time you open the game"); } },
    play(o, practice) { void ride(o, practice); }, stage, shop: null,
    watch(b, key, row) { void watch(b, key, row); },
  };
  const store = () => kv.set(KEY, JSON.stringify(app.save));
  let kept = ""; const keep = (cur: Run, practice: boolean, starts = 0) => { if (!starts) kept = JSON.stringify(cur); kv.set(RUN, `{"v":1,"who":${JSON.stringify(app.save.id)},"practice":${practice},"starts":${starts},"run":${kept}}`); }, drop = () => { kept = ""; kv.set(RUN, ""); };
  let starts = 0;
  /** nothing is used up yet: these can be put off before the first stop */
  const notYet = (r: Run) => !r.played.length && (r.board === null || r.board === "deep");
  const show = (f: () => void) => { screen = "sheet"; stage.onPick = null; f(); see(); ui.scrollTop = 0; };
  async function ride(o: Parameters<App["play"]>[0], practice = false) {
    if (elsewhere) return; if (app.resume) { app.go("home"); app.toast("You have a run on the way. Carry on or take it home first"); return; }
    if (at === "zone" || busy || run) return; busy = true; audio.play("uiconfirm");
    try {
      const r0 = startRun(app.save, { ...o, hall: app.hall, now: Date.now() }); if (!practice) { const why = await provider.begin(r0, app.save, Date.now()); if (why) { app.toast(why); return; } }
      run = r0; starts = 0; const first = app.save.stats.runs === 0; if (r0.board && !practice) keep(r0, practice); if (first || r0.stops === 1) void zone(0, practice); else route(practice);
    } catch (e) { console.error(e); app.toast("That ride isn't ready yet"); } finally { busy = false; }
  }
  const route = (practice: boolean) => show(() => mountRoute(ui, app, run!, (i) => void zone(i, practice), () => { if (!run) return; if (!run.stop && notYet(run)) { run = null; drop(); app.go("home"); } else if (rideHome(run)) void home(practice); }));
  async function zone(i: number, practice: boolean) {
    if (at === "zone" || !run || run.over) return; const cur = run; if (cur.played.length || cur.board) { if (!kept) keep(cur, practice); keep(cur, practice, ++starts); }
    const cfg = pickOffer(cur, i); at = "zone"; ui.hidden = true; play.hidden = false; load.hidden = false; load.className = "between"; load.replaceChildren(h("p", null, "Riding out")); await new Promise((f) => requestAnimationFrame(() => setTimeout(f, 30)));
    const over = () => { at = "menu"; view.leave(); play.hidden = true; ui.hidden = false; play.replaceChildren(); audio.music("title"); audio.ambience(""); };
    try {
      const p = playZone(cfg, { root: play, view, audio, set: app.save.settings, teach: app.save.tutorial < 1, met, onMet: (k) => { met.push(k); kv.set("deadbell.met", JSON.stringify(met)); }, onTaught: () => { app.save.tutorial = 1; store(); }, autoQuality: app.save.settings.quality === "auto", saveSettings: store, auto: (window as unknown as { __auto?: PlayAuto }).__auto }); load.hidden = true; const res = await p;
      over(); applyResult(cur, res.result, res.inputs); starts = 0; store(); keep(cur, practice); if (cur.over) await home(practice); else route(practice);
    } catch (e) { console.error(e); over(); fail("Something broke in that zone. Your run is kept from the last stop."); }
  }
  /** shows a kept run again, stop by stop. It changes nothing in the save */
  async function watch(...[b, key, row]: Parameters<NonNullable<App["watch"]>>) {
    if (at === "zone" || busy || (run && !app.resume)) return; busy = true; const back = screen === "sheet" ? "boards" : screen; let p; try { p = await provider.replay(b, key, row); } catch (e) { console.error(e); } if (!p || !p.configs.length) { busy = false; app.toast("That run can't be watched any more"); return; }
    at = "zone"; ui.hidden = true; play.hidden = false;
    try { for (let i = 0; i < p.configs.length; i++) { load.hidden = false; load.className = "between"; load.replaceChildren(h("p", null, `Stop ${i + 1} of ${p.configs.length}`)); await new Promise((f) => requestAnimationFrame(() => setTimeout(f, 30))); const z = playZone(p.configs[i], { root: play, view, audio, set: app.save.settings, teach: false, met, onMet() {}, onTaught() {}, autoQuality: app.save.settings.quality === "auto", saveSettings: store, watch: { title: p.configs.length > 1 ? `Watching stop ${i + 1} of ${p.configs.length}` : "Watching", inputs: p.inputs[i] } }); load.hidden = true; if ((await z).left) break; } } catch (e) { console.error(e); app.toast("That run stopped playing"); }
    load.hidden = true; at = "menu"; view.leave(); play.hidden = true; play.classList.remove("watching"); ui.hidden = false; play.replaceChildren(); audio.music("title"); audio.ambience(""); busy = false; app.go(back as ScreenId, b);
  }
  /** finishes the run: ranks it, pays it out once, then forgets it */
  async function home(practice: boolean) {
    const cur = run; if (!cur) return; run = null; let note = "", prize: Submitted["prize"]; try { const s = await provider.submit(cur, app.save, Date.now(), practice); prize = s.prize; if (!s.ok) note = s.why; else if (s.rank && provider.online) note = `You are number ${s.rank} on the board`; else if (s.best) note = "That is your best on this board"; } catch (e) { console.error(e); }
    const before = JSON.stringify(app.save); let haul; try { haul = bank(app.save, cur, app.hall); } catch (e) { /* a damaged record must not come back at every start */ console.error(e); Object.assign(app.save, JSON.parse(before)); app.persist(); drop(); app.go("home"); app.toast("That run could not be read, so it is gone"); return; }
    app.persist(); drop(); show(() => mountHaul(ui, app, cur, haul, () => { app.go("home"); if (note) app.toast(note); }, prize)); if (note) app.toast(note);
  }
  /** a run was cut short last time: go on with it, or take home what it earned */
  function welcome(k: Kept): boolean {
    const r = k.run, now = Date.now(), limited = r.board !== null && r.board !== "deep", stale = limited && !r.key.startsWith(r.mode === "daily" ? dayKey(now) : weekKey(now)), practice = k.practice || stale, spent = !practice && r.board !== null && k.starts > 1; if (!r.played.length && !r.over && (!r.board || stale || spent)) { drop(); if (r.board && !k.practice) app.toast(spent ? "Your last ranked ride was started twice, so that try is used up" : "Your last ranked ride ended when its board closed"); return false; }
    run = r; starts = k.starts; kept = JSON.stringify(r); if (r.over) { void home(practice); return true; }
    const name = r.mode === "line" ? `line ${r.level}` : r.mode === "deep" ? `depth ${r.level - 30}` : `the ${MODE_NAME[r.mode]}`, take = () => { if (!run) return; if (!r.played.length) { run = null; drop(); app.go("home"); return; } r.over = "home"; void home(practice); };
    const on = () => { if (!run) return; app.resume = null; if (r.stops === 1) void zone(0, practice); else route(practice); }, off = () => { app.resume = null; take(); }, where = `${r.stops > 1 ? `Stop ${r.stop + 1} of ${r.stops}, ` : ""}${n(runScore(r))} points so far`;
    // a ranked stop can only be started twice, so that run ends here. Any other waits behind the big button at home
    if (spent) show(() => sheetScreen(ui, app, { title: "This run ends here", sub: where }, h("div.panel", null, h("p", null, "This ranked stop was already started twice. What the run earned is yours.")), h("button.main", { onclick: take }, ic("depot", 20), "Take it home")));
    else { app.resume = { title: `Carry on with ${name}`, sub: stale ? "That board has closed, but what you earned still counts" : where, go: on, drop: off, dropText: r.played.length ? "Take it home now" : "Let it go" }; app.go("home"); }
    return true;
  }
  app.applySettings!(); await app.reload(); load.hidden = true; { const k = readRun(app.save.id); if (!k || !welcome(k)) app.go("home"); } audio.music("title"); const un = () => audio.unlock(); addEventListener("pagehide", store); addEventListener("storage", (e) => { if ((e.key === KEY || e.key === RUN) && e.newValue !== null && !elsewhere) { elsewhere = true; audio.suspend(); fail("Deadbell is open in another tab. Your progress is safe there.", "Play here"); } }); addEventListener("touchend", un); addEventListener("pointerdown", un); addEventListener("keydown", un); document.addEventListener("visibilitychange", () => { if (at === "menu" && !document.hidden) newDay(); if (at === "menu") document.hidden ? audio.suspend() : audio.resume(); });
  if (!kv.ok) { told = true; app.toast("Storage is off, so progress won't be kept"); } else if (old && !found) app.toast("Your save could not be read. A new one was started, and the old one is kept aside");
  let last = performance.now(); const loop = (t: number) => { requestAnimationFrame(loop); const dt = Math.min(0.1, (t - last) / 1000); last = t; if (at === "menu" && clear && !document.hidden) stage.render(dt, innerWidth, innerHeight); }; requestAnimationFrame(loop);
  if (import.meta.env.DEV || location.hash === "#debug") Object.assign(window, { app, view, stage, THREE, dbg: () => [at, clear, screen] });
}
addEventListener("error", (e) => { if (!load.hidden) fail(`Something broke while starting: ${e.message}`); });
boot().catch((e) => { console.error(e); fail("The game files didn't load. Check the connection and try again."); });
