import * as THREE from "three";
import "./ui/kit.css"; import "./ui/hud.css";
import { GameAudio } from "./audio/audio";
import { LocalProvider, type KV } from "./core/boards";
import { hallBonus } from "./core/guild";
import { loadSave, newSave, NO_HALL, type Save } from "./core/meta";
import { generatedName as randomName } from "./core/names";
import { applyResult, bank, pickOffer, rideHome, startRun, type Run } from "./core/route";
import { DepotScene } from "./render/depot";
import { loadPack } from "./render/pack";
import { loadPeople } from "./render/crowd";
import { QUALITY, View } from "./render/view";
import { playZone, type PlayDeps } from "./play/session";
import { mount, mountHaul, mountRoute, type App, type ScreenId } from "./ui/screens/index";
import { h } from "./ui/screens/dom";

type PlayAuto = NonNullable<PlayDeps["auto"]>;
const KEY = "deadbell.save", mem = new Map<string, string>();
/** Storage can be blocked. Then the game still plays, but forgets when it closes. */
const kv: KV & { ok: boolean } = { ok: true, get(k) { try { return localStorage.getItem(k) ?? mem.get(k) ?? null; } catch { this.ok = false; return mem.get(k) ?? null; } }, set(k, v) { mem.set(k, v); try { localStorage.setItem(k, v); } catch { this.ok = false; } } };
const $ = (id: string) => document.getElementById(id)!;
const canvas = $("view") as HTMLCanvasElement, ui = $("ui"), play = $("play"), toastEl = $("toast"), load = $("load");
const fail = (t: string) => { load.hidden = false; load.replaceChildren(h("h1", null, "Deadbell"), h("p", null, t), h("button", { onclick: () => location.reload() }, "Try again")); };

async function boot() {
  const bar = load.querySelector("i") as HTMLElement; let done = 0; const step = <T,>(p: Promise<T>, w: number) => p.then((v) => { done += w; bar.style.width = `${done}%`; return v; });
  let r: THREE.WebGLRenderer; try { r = new THREE.WebGLRenderer({ canvas, antialias: (devicePixelRatio || 1) < 2.5, powerPreference: "high-performance", stencil: false }); } catch { fail("This browser can't draw 3D. Try another browser, or turn on hardware acceleration."); return; }
  const old = kv.get(KEY), found = old ? loadSave(old) : null; if (old && !found) kv.set(KEY + ".broken", old);
  const seed = (Date.now() ^ (Math.random() * 2 ** 31)) >>> 0, save: Save = found ?? newSave(seed, randomName(seed), Date.now());
  const [kit, people] = await Promise.all([step(loadPack("assets/kit"), 55), step(loadPeople("assets/people"), 30), step(document.fonts?.load("700 20px Bitter").then(() => document.fonts.load("600 16px Barlow")).catch(() => null) ?? Promise.resolve(), 5)]);
  const audio = new GameAudio(); void audio.load("assets/audio");
  const phone = matchMedia("(pointer: coarse)").matches, cores = navigator.hardwareConcurrency || 4, tier = save.settings.quality === "low" ? "low" : save.settings.quality === "high" ? "high" : phone ? (cores >= 8 ? "medium" : cores >= 6 ? "medium" : "low") : "high", q = QUALITY[tier];
  const mk = (w: number, hh: number) => { const c = document.createElement("canvas"); c.width = w; c.height = hh; return c; }, view = new View(r, kit, people, q, { make: mk, tex: (c) => { const t = new THREE.CanvasTexture(c as unknown as HTMLCanvasElement); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t; } }), depot = new DepotScene(r, kit, people, q.low);
  ui.hidden = false; view.resizeTo(); addEventListener("resize", () => view.resizeTo());
  const provider = new LocalProvider(kv); let screen: ScreenId | "sheet" = "home", at: "menu" | "zone" = "menu", showDepot = true, toastT = 0, run: Run | null = null, busy = false;
  const met: string[] = JSON.parse(kv.get("deadbell.met") ?? "[]");
  const app: App = {
    save, provider, guild: null, hall: NO_HALL, now: () => Date.now(),
    go(id, arg) { screen = id; showDepot = id === "home"; ui.classList.toggle("clear", showDepot); mount(ui, app, id, arg); ui.scrollTop = 0; audio.play("uitap", { vol: 0.5 }); if (showDepot) depot.set(app.save, !!app.guild); },
    persist() { kv.set(KEY, JSON.stringify(app.save)); void app.reload().then(() => { if (at === "menu" && screen === "home") mount(ui, app, "home"); }); },
    async reload() { app.guild = await provider.guild(app.save, Date.now()); const m = app.guild?.members.find((x) => x.id === app.save.id) ?? null; app.hall = app.guild && m ? hallBonus(app.guild, m, Date.now()) : NO_HALL; depot.set(app.save, !!app.guild); },
    toast(t) { if (!t) return; toastEl.textContent = t; toastEl.classList.add("show"); clearTimeout(toastT); toastT = window.setTimeout(() => toastEl.classList.remove("show"), 2600); },
    applySettings() { const s = app.save.settings, R = document.documentElement; R.style.setProperty("--t", String(s.text || 1)); R.classList.toggle("still", !s.motion); R.classList.toggle("safe", s.colors === "safe"); audio.volumes.music = s.music; audio.volumes.sfx = s.sfx; },
    play(o, practice) { void ride(o, practice); }, shop: null,
  };
  const store = () => kv.set(KEY, JSON.stringify(app.save));
  const show = (f: () => void) => { showDepot = false; screen = "sheet"; ui.classList.remove("clear"); f(); ui.scrollTop = 0; };
  async function ride(o: Parameters<App["play"]>[0], practice = false) {
    if (at === "zone" || busy) return; busy = true; setTimeout(() => (busy = false), 400); audio.play("uiconfirm"); let r0: Run; try { r0 = startRun(app.save, { ...o, hall: app.hall, now: Date.now() }); } catch (e) { console.error(e); app.toast("That ride isn't ready yet"); return; }
    if (!practice) { const why = await provider.begin(r0, app.save, Date.now()); if (why) { app.toast(why); return; } }
    run = r0; const first = app.save.stats.runs === 0; if (first || r0.stops === 1) void zone(first ? 0 : 0, practice); else route(practice);
  }
  const route = (practice: boolean) => show(() => mountRoute(ui, app, run!, (i) => void zone(i, practice), () => { rideHome(run!); void home(practice); }));
  async function zone(i: number, practice: boolean) {
    if (at === "zone" || !run) return; const cur = run, cfg = pickOffer(cur, i); at = "zone"; ui.hidden = true; play.hidden = false; load.hidden = false; load.className = "between"; load.replaceChildren(h("p", null, "Riding out")); await new Promise((f) => requestAnimationFrame(() => setTimeout(f, 30)));
    const p = playZone(cfg, { root: play, view, audio, set: app.save.settings, teach: app.save.tutorial < 1, met, onMet: (k) => { met.push(k); kv.set("deadbell.met", JSON.stringify(met)); }, onTaught: () => { app.save.tutorial = 1; store(); }, autoQuality: app.save.settings.quality === "auto", saveSettings: store, auto: (window as unknown as { __auto?: PlayAuto }).__auto }); load.hidden = true; const res = await p;
    at = "menu"; play.hidden = true; ui.hidden = false; play.replaceChildren(); audio.music("title"); audio.ambience(""); applyResult(cur, res.result, res.inputs); store(); if (cur.over) await home(practice); else route(practice);
  }
  async function home(practice: boolean) {
    const cur = run!; run = null; let note = ""; try { const s = await provider.submit(cur, app.save, Date.now(), practice); if (s.ok && s.rank) note = `You are number ${s.rank} on the board`; } catch (e) { console.error(e); }
    const haul = bank(app.save, cur, app.hall); app.persist(); show(() => mountHaul(ui, app, cur, haul, () => { app.go("home"); if (note) app.toast(note); })); if (note) app.toast(note);
  }
  app.applySettings!(); await app.reload(); load.hidden = true; app.go("home"); audio.music("title"); const un = () => audio.unlock(); addEventListener("pointerdown", un); addEventListener("keydown", un); document.addEventListener("visibilitychange", () => { if (at === "menu") document.hidden ? audio.suspend() : audio.resume(); });
  if (!kv.ok) app.toast("Storage is off, so progress won't be kept");
  let last = performance.now(); const loop = (t: number) => { requestAnimationFrame(loop); const dt = Math.min(0.1, (t - last) / 1000); last = t; if (at === "menu" && showDepot && !document.hidden) depot.render(dt, innerWidth, innerHeight, !app.save.settings.motion); }; requestAnimationFrame(loop);
  if (import.meta.env.DEV || location.hash === "#debug") Object.assign(window, { app, view, depot, THREE, dbg: () => [at, showDepot, screen] });
}
addEventListener("error", (e) => { if (!load.hidden) fail(`Something broke while starting: ${e.message}`); });
boot().catch((e) => { console.error(e); fail("The game files didn't load. Check the connection and try again."); });
