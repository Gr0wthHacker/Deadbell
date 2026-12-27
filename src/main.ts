import * as THREE from "three";
import "./ui/kit.css"; import "./ui/look.css"; import "./ui/look-ride.css"; import "./ui/look-gear.css"; import "./ui/look-guild.css"; import "./ui/hud.css";
import { GameAudio } from "./audio/audio";
import { LocalProvider, type KV } from "./core/boards";
import { hallBonus } from "./core/guild";
import { loadSave, newSave, NO_HALL, type Save } from "./core/meta";
import { generatedName as randomName } from "./core/names";
import { applyResult, bank, dayKey, MODE_NAME, pickOffer, rideHome, runScore, startRun, weekKey, type Run } from "./core/route";
import { DepotScene } from "./render/depot";
import { loadPack } from "./render/pack";
import { loadPeople } from "./render/crowd";
import { QUALITY, View } from "./render/view";
import { playZone, type PlayDeps } from "./play/session";
import { mount, mountHaul, mountRoute, type App, type ScreenId } from "./ui/screens/index";
import { h, ic, n, screen as sheetScreen } from "./ui/screens/dom";

type PlayAuto = NonNullable<PlayDeps["auto"]>;
const KEY = "deadbell.save", RUN = "deadbell.run", mem = new Map<string, string>();
/** Storage can be blocked. Then the game still plays, but forgets when it closes. */
const kv: KV & { ok: boolean } = { ok: true, get(k) { const m = mem.get(k); if (m !== undefined) return m; try { return localStorage.getItem(k); } catch { this.ok = false; return null; } }, set(k, v) { mem.set(k, v); try { localStorage.setItem(k, v); } catch { this.ok = false; } } };
const $ = (id: string) => document.getElementById(id)!;
const canvas = $("view") as HTMLCanvasElement, ui = $("ui"), play = $("play"), toastEl = $("toast"), load = $("load");
const fail = (t: string) => { load.hidden = false; load.className = ""; load.replaceChildren(h("h1", null, "Deadbell"), h("p", null, t), h("button", { onclick: () => location.reload() }, "Try again")); };

/** A run in progress, kept after every stop so a closed tab costs one stop at most. */
interface Kept { v: 1; who: string; practice: boolean; /** times this stop has been started */ starts: number; run: Run }
function readRun(who: string): Kept | null { try { const k = JSON.parse(kv.get(RUN) || "null") as Kept | null; return k && k.v === 1 && k.who === who && k.run?.v === 1 && Array.isArray(k.run.played) && Array.isArray(k.run.offers) && (k.run.over || k.run.offers.length > 0) ? { ...k, run: { ...k.run, current: null } } : null; } catch { return null; } }
/** Safari says 4 cores for every iPhone, so it can't be judged by that */
const APPLE = /iP(hone|ad|od)/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && (navigator.maxTouchPoints ?? 0) > 1);

async function boot() {
  const bar = load.querySelector("i") as HTMLElement; let done = 0; const step = <T,>(p: Promise<T>, w: number) => p.then((v) => { done += w; bar.style.width = `${done}%`; return v; });
  const old = kv.get(KEY), found = old ? loadSave(old) : null; if (old && !found) kv.set(KEY + ".broken", old);
  const seed = (Date.now() ^ (Math.random() * 2 ** 31)) >>> 0, save: Save = found ?? newSave(seed, randomName(seed), Date.now());
  const phone = matchMedia("(pointer: coarse)").matches, cores = navigator.hardwareConcurrency || 4, set0 = save.settings.quality, tier = set0 === "low" || set0 === "high" ? set0 : phone ? (APPLE || cores >= 6 ? "medium" : "low") : cores >= 4 ? "high" : "medium", q = QUALITY[tier];
  let r: THREE.WebGLRenderer; try { r = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance", stencil: false }); } catch { fail("This browser can't draw 3D. Try another browser, or turn on hardware acceleration."); return; }
  const [kit, people] = await Promise.all([step(loadPack("assets/kit"), 55), step(loadPeople("assets/people"), 30), step(document.fonts?.load("700 20px Bitter").then(() => document.fonts.load("600 16px Barlow")).catch(() => null) ?? Promise.resolve(), 5)]);
  const audio = new GameAudio(); void audio.load("assets/audio");
  const mk = (w: number, hh: number) => { const c = document.createElement("canvas"); c.width = w; c.height = hh; return c; }, view = new View(r, kit, people, q, { make: mk, tex: (c) => { const t = new THREE.CanvasTexture(c as unknown as HTMLCanvasElement); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; /* once it is on the graphics card the canvas can go: phones allow very little canvas memory */ t.onUpdate = () => { c.width = c.height = 1; }; return t; } }), depot = new DepotScene(r, kit, people, q.low);
  ui.hidden = false; view.resizeTo();
  { const fit = () => view.resizeTo(), turned = () => { fit(); setTimeout(() => dispatchEvent(new Event("resize")), 350); }; addEventListener("resize", fit); addEventListener("orientationchange", turned); window.visualViewport?.addEventListener("resize", fit); document.addEventListener("gesturestart", (e) => e.preventDefault()); }
  { let t = 0; const wait = () => { t = window.setTimeout(() => (document.hidden ? wait() : fail("This device stopped drawing the game. Your run is kept from the last stop.")), 9000); }; canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); clearTimeout(t); wait(); }); canvas.addEventListener("webglcontextrestored", () => clearTimeout(t)); }
  const provider = new LocalProvider(kv); let screen: ScreenId | "sheet" = "home", at: "menu" | "zone" = "menu", showDepot = true, toastT = 0, run: Run | null = null, busy = false, shown = set0;
  let met: string[] = []; try { const m = JSON.parse(kv.get("deadbell.met") ?? "[]"); if (Array.isArray(m)) met = m.filter((x) => typeof x === "string"); } catch { /* start the list again */ }
  const app: App = {
    save, provider, guild: null, hall: NO_HALL, now: () => Date.now(),
    go(id, arg) { screen = id; showDepot = id === "home"; ui.classList.toggle("clear", showDepot); mount(ui, app, id, arg); ui.scrollTop = 0; audio.play("uitap", { vol: 0.5 }); if (showDepot) depot.set(app.save, !!app.guild); },
    persist() { kv.set(KEY, JSON.stringify(app.save)); void app.reload().then(() => { if (at === "menu" && screen === "home") mount(ui, app, "home"); }); },
    async reload() { app.guild = await provider.guild(app.save, Date.now()); const m = app.guild?.members.find((x) => x.id === app.save.id) ?? null; app.hall = app.guild && m ? hallBonus(app.guild, m, Date.now()) : NO_HALL; depot.set(app.save, !!app.guild); },
    toast(t) { if (!t) return; toastEl.textContent = t; toastEl.classList.add("show"); clearTimeout(toastT); toastT = window.setTimeout(() => toastEl.classList.remove("show"), 2600); },
    applySettings() { const s = app.save.settings, R = document.documentElement; R.style.setProperty("--t", String(s.text || 1)); R.classList.toggle("still", !s.motion); R.classList.toggle("safe", s.colors === "safe"); audio.volumes.music = s.music; audio.volumes.sfx = s.sfx; if (s.quality !== shown) { shown = s.quality; app.toast("The new detail starts the next time you open the game"); } },
    play(o, practice) { void ride(o, practice); }, shop: null,
  };
  const store = () => kv.set(KEY, JSON.stringify(app.save));
  let kept = ""; const keep = (cur: Run, practice: boolean, starts = 0) => { if (!starts) kept = JSON.stringify(cur); kv.set(RUN, `{"v":1,"who":${JSON.stringify(app.save.id)},"practice":${practice},"starts":${starts},"run":${kept}}`); }, drop = () => { kept = ""; kv.set(RUN, ""); };
  let starts = 0;
  const show = (f: () => void) => { showDepot = false; screen = "sheet"; ui.classList.remove("clear"); f(); ui.scrollTop = 0; };
  async function ride(o: Parameters<App["play"]>[0], practice = false) {
    if (at === "zone" || busy || run) return; busy = true; audio.play("uiconfirm");
    try {
      const r0 = startRun(app.save, { ...o, hall: app.hall, now: Date.now() }); if (!practice) { const why = await provider.begin(r0, app.save, Date.now()); if (why) { app.toast(why); return; } }
      run = r0; starts = 0; const first = app.save.stats.runs === 0; if (r0.board && !practice) keep(r0, practice); if (first || r0.stops === 1) void zone(0, practice); else route(practice);
    } catch (e) { console.error(e); app.toast("That ride isn't ready yet"); } finally { busy = false; }
  }
  const route = (practice: boolean) => show(() => mountRoute(ui, app, run!, (i) => void zone(i, practice), () => { if (run && rideHome(run)) void home(practice); }));
  async function zone(i: number, practice: boolean) {
    if (at === "zone" || !run || run.over) return; const cur = run; if (cur.played.length || cur.board) { if (!kept) keep(cur, practice); keep(cur, practice, ++starts); }
    const cfg = pickOffer(cur, i); at = "zone"; ui.hidden = true; play.hidden = false; load.hidden = false; load.className = "between"; load.replaceChildren(h("p", null, "Riding out")); await new Promise((f) => requestAnimationFrame(() => setTimeout(f, 30)));
    const over = () => { at = "menu"; view.leave(); play.hidden = true; ui.hidden = false; play.replaceChildren(); audio.music("title"); audio.ambience(""); };
    try {
      const p = playZone(cfg, { root: play, view, audio, set: app.save.settings, teach: app.save.tutorial < 1, met, onMet: (k) => { met.push(k); kv.set("deadbell.met", JSON.stringify(met)); }, onTaught: () => { app.save.tutorial = 1; store(); }, autoQuality: app.save.settings.quality === "auto", saveSettings: store, auto: (window as unknown as { __auto?: PlayAuto }).__auto }); load.hidden = true; const res = await p;
      over(); applyResult(cur, res.result, res.inputs); starts = 0; store(); keep(cur, practice); if (cur.over) await home(practice); else route(practice);
    } catch (e) { console.error(e); over(); fail("Something broke in that zone. Your run is kept from the last stop."); }
  }
  /** finishes the run: ranks it, pays it out once, then forgets it */
  async function home(practice: boolean) {
    const cur = run; if (!cur) return; run = null; let note = ""; try { const s = await provider.submit(cur, app.save, Date.now(), practice); if (s.ok && s.rank) note = `You are number ${s.rank} on the board`; } catch (e) { console.error(e); }
    const haul = bank(app.save, cur, app.hall); app.persist(); drop(); show(() => mountHaul(ui, app, cur, haul, () => { app.go("home"); if (note) app.toast(note); })); if (note) app.toast(note);
  }
  /** a run was cut short last time: go on with it, or take home what it earned */
  function welcome(k: Kept): boolean {
    const r = k.run, now = Date.now(), limited = r.board !== null && r.board !== "deep", stale = limited && !r.key.startsWith(r.mode === "daily" ? dayKey(now) : weekKey(now)), practice = k.practice || stale, spent = !practice && r.board !== null && k.starts > 1; if (!r.played.length && (!r.board || stale || spent)) { drop(); return false; }
    run = r; starts = k.starts; kept = JSON.stringify(r); if (r.over) { void home(practice); return true; }
    const name = r.mode === "line" ? `line ${r.level}` : r.mode === "deep" ? `depth ${r.level - 30}` : `the ${MODE_NAME[r.mode]}`, take = () => { if (!run) return; if (!r.played.length) { run = null; drop(); app.go("home"); return; } r.over = "home"; void home(practice); };
    show(() => sheetScreen(ui, app, { title: "You left part way", sub: `${r.stops > 1 ? `Stop ${r.stop + 1} of ${r.stops}. ` : ""}${n(runScore(r))} points so far` },
      h("div.panel", null, h("p", null, spent ? "This ranked stop was already started twice, so the run ends here. What it earned is yours." : stale ? "The board this run was for has closed. You can still finish it for the gear." : k.starts ? "The stop you were in starts over. Everything from the stops before it is safe." : "Everything from the stops so far is safe."),
        !spent && h("button.main", { style: "margin-top:14px", onclick: () => { if (!run) return; if (r.stops === 1) void zone(0, practice); else route(practice); } }, ic("tram"), `Carry on with ${name}`)),
      h("div.pair", null, h("button.side", { onclick: take }, ic("depot", 20), r.played.length ? "Take it home now" : "Let it go")))); return true;
  }
  app.applySettings!(); await app.reload(); load.hidden = true; { const k = readRun(app.save.id); if (!k || !welcome(k)) app.go("home"); } audio.music("title"); const un = () => audio.unlock(); addEventListener("pagehide", store); addEventListener("touchend", un); addEventListener("pointerdown", un); addEventListener("keydown", un); document.addEventListener("visibilitychange", () => { if (at === "menu") document.hidden ? audio.suspend() : audio.resume(); });
  if (!kv.ok) app.toast("Storage is off, so progress won't be kept");
  let last = performance.now(); const loop = (t: number) => { requestAnimationFrame(loop); const dt = Math.min(0.1, (t - last) / 1000); last = t; if (at === "menu" && showDepot && !document.hidden) depot.render(dt, innerWidth, innerHeight, !app.save.settings.motion); }; requestAnimationFrame(loop);
  if (import.meta.env.DEV || location.hash === "#debug") Object.assign(window, { app, view, depot, THREE, dbg: () => [at, showDepot, screen] });
}
addEventListener("error", (e) => { if (!load.hidden) fail(`Something broke while starting: ${e.message}`); });
boot().catch((e) => { console.error(e); fail("The game files didn't load. Check the connection and try again."); });
