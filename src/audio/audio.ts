/** All game sound. Works from public/assets/audio/sfx.json, which maps every name to a slice of a file.
 *  Every method is safe to call where there is no Web Audio (tests, the server) and before unlock(). */

type Slice = [file: string, start: number, dur: number, loop: number];
interface Bank { cal: number; sfx: Record<string, Slice>; amb: Record<string, Slice>; music: Record<string, Slice> }
export type MusicMode = "title" | "zone" | "boss" | "draft" | "none" | `mus_${string}`;
export interface PlayOpts { x?: number; y?: number; vol?: number; rate?: number; pan?: number; delay?: number }
export interface LoopOpts { vol?: number; x?: number; y?: number; rate?: number; fade?: number }

interface Rule { max: number; gap: number; near: number; far: number; vary: number }
/** How many of a sound may play at once, the least time between two, and how far it carries (full level, silent). */
const RULE: Rule = { max: 4, gap: 0.03, near: 4, far: 30, vary: 0.05 };
const RULES: [RegExp, Partial<Rule>][] = [
  [/^(handbell|tinalarm|flarebell|lastring|peal|level|find|chime|objective|jobdone|newbest|stir|rally)/, { max: 3, vary: 0, near: 8, far: 45 }],
  [/^(bigbell|terminusbell|tramhorn|trampass|tramarrive)/, { max: 2, vary: 0, near: 12, far: 80 }],
  [/^(blast|cranedrop|flareburst|crier|.*_roar|chargewarn)/, { max: 4, gap: 0.05, near: 9, far: 60 }],
  [/^blast_far/, { max: 2, near: 40, far: 90 }],
  [/^(repeater|scattergun|thumper)/, { max: 5, near: 7, far: 45, vary: 0.03 }],
  [/^(spiker|kegler|pins|tramdoor|harpoon|iceshatter)/, { max: 4, gap: 0.05, near: 7, far: 45, vary: 0.04 }],
  [/^(stitch|peck|chirp|freeze)/, { max: 4, gap: 0.045, near: 4, far: 22, vary: 0.06 }],
  [/^(shellac|hosejet|icespray|spikeready)/, { max: 2, vary: 0 }],
  [/^groan/, { max: 4, gap: 0.35, near: 3, far: 20, vary: 0.14 }],
  [/^(rush|strike)/, { max: 4, gap: 0.09, near: 3, far: 18, vary: 0.1 }],
  [/^hit/, { max: 5, gap: 0.035, near: 4, far: 24, vary: 0.12 }],
  [/^fall/, { max: 4, gap: 0.05, near: 4, far: 22, vary: 0.12 }],
  [/^(sexton_|slab|lowrise)/, { max: 3, gap: 0.12, near: 6, far: 34, vary: 0.06 }],
  [/^(waxer|wether|tether|kettle|stilt|halves|snuffer)/, { max: 3, gap: 0.1, near: 5, far: 30, vary: 0.06 }], [/^moth/, { max: 4, gap: 0.09, near: 3, far: 16, vary: 0.14 }],
  [/^step/, { max: 3, gap: 0.08, near: 3, far: 12, vary: 0.08 }],
  [/^pickup/, { max: 3, gap: 0.05, vary: 0.04 }],
  [/^(ui|buy|upgrade|powerup|dashready|countdown)/, { max: 3, vary: 0 }],
  [/^hurt/, { max: 1, gap: 0.25, vary: 0.05 }],
];
export function ruleFor(name: string): Rule {
  let r = RULE;
  for (const [re, o] of RULES) if (re.test(name)) r = { ...r, ...o };
  return r;
}
/** Level at a distance: full when near, easing to nothing at far. */
export function falloff(d: number, near: number, far: number): number {
  if (d <= near) return 1;
  if (d >= far) return 0;
  const k = 1 - (d - near) / (far - near);
  return k * k;
}
/** Level of each zone layer at a Stir value: drone, pulse, percussion, full. */
export function layerGains(stir: number, hidden: boolean): [number, number, number, number] {
  const ramp = (a: number, b: number) => Math.min(1, Math.max(0, (stir - a) / (b - a)));
  const g: [number, number, number, number] = [1 - 0.3 * ramp(3, 5), 0.85 * ramp(0.35, 1.2), 0.9 * ramp(1.6, 2.6), 0.95 * ramp(3.1, 4.2)];
  if (hidden) { g[1] *= 0.45; g[2] *= 0.25; g[3] *= 0.3; }
  return g;
}

interface Voice { src: AudioBufferSourceNode; gain: GainNode; end: number; level: number }
interface Loop { src: AudioBufferSourceNode; gain: GainNode; pan: StereoPannerNode | null; o: LoopOpts; rule: Rule }
interface Track { name: string; src: AudioBufferSourceNode; gain: GainNode }

const LAYERS = ["zone_drone", "zone_pulse", "zone_perc", "zone_full"];
const SETS: Record<string, string[]> = { title: ["title"], zone: LAYERS, boss: ["boss"], draft: ["draft"], none: [] };

export class GameAudio {
  private ctx: AudioContext | null = null;
  private bank: Bank | null = null;
  private base = "";
  private raw = new Map<string, Promise<ArrayBuffer | null>>();
  private bufs = new Map<string, Promise<AudioBuffer | null>>();
  private ready = new Map<string, AudioBuffer>();
  private shift = new Map<string, number>();
  private variants = new Map<string, string[]>();
  private lastVar = new Map<string, number>();
  private lastAt = new Map<string, number>();
  private voices = new Map<string, Voice[]>();
  private loops = new Map<string, Loop>();
  private wanted = new Map<string, { name: string; o: LoopOpts }>();
  private tracks: Track[] = [];
  private mode: MusicMode = "none";
  private modeToken = 0;
  private place = "";
  private stir = 0;
  private hidden = false;
  private lx = 0;
  private ly = 0;
  private out!: { master: GainNode; music: GainNode; duck: GainNode; sfx: GainNode; amb: GainNode };
  private vol = { master: 1, music: 0.7, sfx: 1 };

  /** Set any of these at any time, from 0 to 1. */
  readonly volumes: { master: number; music: number; sfx: number };

  constructor() {
    const set = (k: "master" | "music" | "sfx", v: number) => { this.vol[k] = Math.min(1, Math.max(0, v)); this.applyVolumes(); };
    const vol = this.vol;
    this.volumes = {
      get master() { return vol.master; }, set master(v) { set("master", v); },
      get music() { return vol.music; }, set music(v) { set("music", v); },
      get sfx() { return vol.sfx; }, set sfx(v) { set("sfx", v); },
    };
  }

  get available(): boolean { return this.ctx !== null; }
  get unlocked(): boolean { return this.ctx?.state === "running"; }

  /** Call from a tap or key press. Safe to call every time. */
  unlock(): void {
    this.open(); this.away = false;
    const c = this.ctx;
    if (!c || c.state === "running") return;
    c.resume().then(() => { this.restart(); }).catch(() => {});
  }

  private open(): void {
    if (this.ctx) return;
    const g = globalThis as unknown as { AudioContext?: typeof AudioContext; webkitAudioContext?: typeof AudioContext };
    const C = g.AudioContext ?? g.webkitAudioContext;
    if (!C) return;
    let c: AudioContext;
    try { c = new C({ latencyHint: "interactive" }); } catch { return; }
    const mk = (to: AudioNode) => { const n = c.createGain(); n.connect(to); return n; };
    const comp = c.createDynamicsCompressor();
    comp.threshold.value = -14; comp.knee.value = 10; comp.ratio.value = 5; comp.attack.value = 0.004; comp.release.value = 0.16;
    comp.connect(c.destination);
    const master = mk(comp), duck = mk(master);
    this.out = { master, duck, music: mk(duck), amb: mk(duck), sfx: mk(master) };
    // music and place sound pass through this on the way out, so they can go dull when the player is badly hurt
    if (typeof c.createBiquadFilter === "function") { const f = c.createBiquadFilter(); f.type = "lowpass"; f.frequency.value = 20000; f.Q.value = 0.3; duck.disconnect(); duck.connect(f); f.connect(master); this.dull = f; }
    this.ctx = c;
    // a phone call or another app can stop and start sound without asking, so follow what the browser says
    c.onstatechange = () => { if (c.state === "running") { if (this.away) c.suspend().catch(() => {}); else this.restart(); } };
    // on an iPhone: keep to the mute switch, and leave the player's own music on
    try { const n = (globalThis.navigator as unknown as { audioSession?: { type: string } } | undefined)?.audioSession; if (n) n.type = "ambient"; } catch { /* not there */ }
    this.applyVolumes();
  }

  private dull: BiquadFilterNode | null = null; private hurt = false; private thin = 1; private away = false; private ends: number[] = [];
  /** badly hurt: music and place sound go dull, so the heartbeat and the dead stand out */
  setHurt(on: boolean): void { if (on === this.hurt) return; this.hurt = on; if (this.ctx && this.dull) this.dull.frequency.setTargetAtTime(on ? 750 : 20000, this.ctx.currentTime, on ? 0.25 : 0.5); }

  private applyVolumes(): void {
    const c = this.ctx;
    if (!c) return;
    const t = c.currentTime, v = this.vol;
    const cv = (x: number) => x * x; // so the middle of a slider sounds like the middle
    this.out.master.gain.setTargetAtTime(cv(v.master), t, 0.03);
    this.out.music.gain.setTargetAtTime(cv(v.music) * 1.15, t, 0.03);
    this.out.sfx.gain.setTargetAtTime(cv(v.sfx), t, 0.03);
    this.out.amb.gain.setTargetAtTime(cv(v.sfx) * 1.5, t, 0.03);
  }

  /** Loads the map and the effect files. Music and place sound load when first asked for. */
  async load(base: string): Promise<void> {
    this.base = base.endsWith("/") || base === "" ? base : base + "/";
    this.open();
    if (typeof fetch !== "function") return;
    try {
      const r = await fetch(this.base + "sfx.json");
      if (!r.ok) return;
      this.setBank(await r.json() as Bank);
    } catch { return; }
    if (!this.ctx) return;
    await Promise.all(["sfx1.mp3", "sfx2.mp3", "loops.mp3", "guns.mp3", "gunloops.mp3", "foes8.mp3"].map((f) => this.buffer(f)));
    this.restart();
  }

  /** Also used by the tests. */
  setBank(b: Bank): void {
    this.bank = b;
    this.variants.clear();
    for (const n of Object.keys(b.sfx)) {
      const m = /^(.*)_(\d+)$/.exec(n);
      if (m && !/^stir_/.test(n)) { const a = this.variants.get(m[1]) ?? []; a.push(n); this.variants.set(m[1], a); }
    }
  }
  has(name: string): boolean { return !!this.bank && (name in this.bank.sfx || this.variants.has(name)); }

  /** "nailer" picks one of nailer_1..3, never the same twice running. */
  resolve(name: string): string | null {
    if (!this.bank) return null;
    if (name in this.bank.sfx) return name;
    const v = this.variants.get(name);
    if (!v) return null;
    let i = Math.floor(Math.random() * v.length);
    if (v.length > 1 && i === this.lastVar.get(name)) i = (i + 1) % v.length;
    this.lastVar.set(name, i);
    return v[i];
  }

  private fetchRaw(file: string): Promise<ArrayBuffer | null> {
    let p = this.raw.get(file);
    if (!p) {
      p = fetch(this.base + file).then((r) => (r.ok ? r.arrayBuffer() : null)).catch(() => null);
      this.raw.set(file, p);
    }
    return p;
  }

  private buffer(file: string): Promise<AudioBuffer | null> {
    let p = this.bufs.get(file);
    if (!p) {
      p = (async () => {
        const data = await this.fetchRaw(file);
        this.raw.delete(file);
        if (!data || !this.ctx) return null;
        const long = file.startsWith("mus_") || file.startsWith("amb_");
        let dec: BaseAudioContext = this.ctx;
        // music decodes at 32 kHz, which is how it is stored and saves a quarter of the memory
        const Off = (globalThis as unknown as { OfflineAudioContext?: typeof OfflineAudioContext }).OfflineAudioContext;
        if (long && Off) { try { dec = new Off(2, 1, 32000); } catch { /* keep the main one */ } }
        const b = await new Promise<AudioBuffer | null>((ok) => {
          try { const q = dec.decodeAudioData(data, ok, () => ok(null)); if (q && typeof q.then === "function") q.then(ok, () => ok(null)); } catch { ok(null); }
        });
        if (!b) return null;
        if (!long) this.shift.set(file, this.findShift(b));
        this.ready.set(file, b);
        return b;
      })();
      this.bufs.set(file, p);
      p.then((b) => { if (!b) this.bufs.delete(file); }); // allow another try later
    }
    return p;
  }

  /** Some browsers keep the MP3 encoder's lead-in and some cut it. A click near the start of each file says which. */
  private findShift(b: AudioBuffer): number {
    const d = b.getChannelData(0), n = Math.min(d.length, Math.floor(b.sampleRate * 0.17));
    let best = 0, at = 0;
    for (let i = 0; i < n; i++) { const a = Math.abs(d[i]); if (a > best) { best = a; at = i; } }
    const s = at / b.sampleRate - (this.bank?.cal ?? 0.1);
    return best > 0.2 && Math.abs(s) < 0.07 ? s : 0;
  }

  private panner(x?: number): StereoPannerNode | null {
    if (!this.ctx || typeof this.ctx.createStereoPanner !== "function") return null;
    const p = this.ctx.createStereoPanner();
    p.pan.value = Math.max(-1, Math.min(1, x ?? 0));
    return p;
  }

  private spatial(o: { x?: number; y?: number }, r: Rule): [level: number, pan: number, far: number] {
    if (o.x === undefined || o.y === undefined) return [1, 0, 0];
    const dx = o.x - this.lx, dy = o.y - this.ly, d = Math.sqrt(dx * dx + dy * dy);
    return [falloff(d, r.near, r.far), Math.max(-0.85, Math.min(0.85, dx / 14)), d / r.far];
  }

  play(name: string, o: PlayOpts = {}): void {
    const c = this.ctx;
    if (!c || c.state !== "running" || !this.bank) return;
    const nm = this.resolve(name);
    if (!nm) return;
    const [file, start, dur] = this.bank.sfx[nm];
    const buf = this.ready.get(file);
    if (!buf) return;
    const rule = ruleFor(name), now = c.currentTime;
    const [lv, pn, far] = this.spatial(o, rule);
    const level = (o.vol ?? 1) * lv;
    if (level < 0.012) return;
    if (now - (this.lastAt.get(name) ?? -9) < rule.gap) return;
    // in a thick fight the faint ones are left out, so the loud ones stay clear
    let busy = 0; for (const t of this.ends) if (t > now) this.ends[busy++] = t; this.ends.length = busy; if (busy >= 40 ? level < 0.7 : busy >= 24 && level < 0.28) return;
    const act = (this.voices.get(name) ?? []).filter((v) => v.end > now);
    if (act.length >= rule.max) {
      // the quietest gives way, unless the new one is quieter still
      let q = act[0];
      for (const v of act) if (v.level < q.level || (v.level === q.level && v.end < q.end)) q = v;
      if (q.level > level * 1.3) { this.voices.set(name, act); return; }
      q.gain.gain.cancelScheduledValues(now); q.gain.gain.setTargetAtTime(0, now, 0.012);
      try { q.src.stop(now + 0.06); } catch { /* already over */ }
      act.splice(act.indexOf(q), 1);
    }
    this.lastAt.set(name, now);
    const rate = (o.rate ?? 1) * (1 + (Math.random() * 2 - 1) * rule.vary);
    const at = now + (o.delay ?? 0);
    const src = c.createBufferSource(), gain = c.createGain();
    src.buffer = buf; src.playbackRate.value = rate;
    gain.gain.value = level;
    let node: AudioNode = src;
    if (far > 0.35) { // air takes the top off distant sound
      const lp = c.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 14000 * (1 - far) + 900; lp.Q.value = 0.4;
      node.connect(lp); node = lp;
    }
    const p = this.panner(o.pan ?? pn);
    node.connect(gain);
    if (p) { gain.connect(p); p.connect(this.out.sfx); } else gain.connect(this.out.sfx);
    src.start(at, Math.max(0, start + (this.shift.get(file) ?? 0)), dur + 0.02);
    const v: Voice = { src, gain, end: at + dur / rate, level };
    src.onended = () => { gain.disconnect(); p?.disconnect(); };
    act.push(v); this.voices.set(name, act); this.ends.push(v.end);
  }

  /** A made sound: a tone that slides from one pitch to another and dies away. For weight under a blast, and for notes that must be exactly in tune. */
  tone(o: { f0: number; f1?: number; dur: number; vol: number; type?: OscillatorType; delay?: number; attack?: number; x?: number; y?: number; far?: number }): void {
    const c = this.ctx; if (!c || c.state !== "running" || typeof c.createOscillator !== "function") return;
    const [lv, pn] = this.spatial(o, { ...RULE, near: 8, far: o.far ?? 45 }), v = o.vol * lv, t = c.currentTime + (o.delay ?? 0); if (v < 0.01 || this.made >= 14) return; this.made++;
    const s = c.createOscillator(), g = c.createGain(), p = this.panner(pn), a = o.attack ?? 0.005; s.type = o.type ?? "sine"; s.frequency.setValueAtTime(o.f0, t); if (o.f1) s.frequency.exponentialRampToValueAtTime(o.f1, t + o.dur * 0.8);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(0.0008, t + o.dur); s.connect(g); if (p) { g.connect(p); p.connect(this.out.sfx); } else g.connect(this.out.sfx);
    s.start(t); s.stop(t + o.dur + 0.03); s.onended = () => { this.made--; g.disconnect(); p?.disconnect(); };
  }
  private made = 0; private air: AudioBuffer | null = null; private low: { gain: GainNode; f: BiquadFilterNode; pan: StereoPannerNode | null; src: AudioBufferSourceNode } | null = null;
  private noise(): AudioBuffer | null {
    const c = this.ctx!; if (this.air || typeof c.createBuffer !== "function") return this.air; const n = Math.floor(c.sampleRate * 2.2), b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); let q = 0; for (let i = 0; i < n; i++) { q = (q + (Math.random() * 2 - 1) * 0.06) / 1.012; d[i] = q * 2.4; } const e = Math.floor(n * 0.08); for (let i = 0; i < e; i++) d[i] = d[i] * (i / e) + d[n - e + i] * (1 - i / e); return (this.air = b); // the end is folded into the start, so the loop has no seam
  }
  /** A breath of dull noise: the push of air after a blast, a swirl, a roar far away. f0 to f1 is how bright it is. */
  gust(o: { f0: number; f1: number; dur: number; vol: number; delay?: number; attack?: number; x?: number; y?: number; far?: number }): void {
    const c = this.ctx; if (!c || c.state !== "running" || this.made >= 14) return; const b = this.noise(); if (!b) return;
    const [lv, pn] = this.spatial(o, { ...RULE, near: 8, far: o.far ?? 45 }), v = o.vol * lv, t = c.currentTime + (o.delay ?? 0); if (v < 0.01) return; this.made++;
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), p = this.panner(pn); s.buffer = b; s.loop = true; f.type = "lowpass"; f.Q.value = 0.8; f.frequency.setValueAtTime(o.f0, t); f.frequency.exponentialRampToValueAtTime(o.f1, t + o.dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + (o.attack ?? 0.01)); g.gain.exponentialRampToValueAtTime(0.0008, t + o.dur); s.connect(f); f.connect(g); if (p) { g.connect(p); p.connect(this.out.sfx); } else g.connect(this.out.sfx);
    s.start(t, Math.random()); s.stop(t + o.dur + 0.03); s.onended = () => { this.made--; f.disconnect(); g.disconnect(); p?.disconnect(); };
  }
  /** The rumble of many feet, from 0 to 1, and which side it comes from, -1 to 1. Call it a few times a second. */
  rumble(v: number, side = 0): void {
    const c = this.ctx; if (!c || c.state !== "running") return; if (!this.low) { if (v < 0.02) return; const b = this.noise(); if (!b) return; const src = c.createBufferSource(), f = c.createBiquadFilter(), gain = c.createGain(), pan = this.panner(0); src.buffer = b; src.loop = true; f.type = "lowpass"; f.frequency.value = 90; f.Q.value = 1.1; gain.gain.value = 0; src.connect(f); f.connect(gain); if (pan) { gain.connect(pan); pan.connect(this.out.sfx); } else gain.connect(this.out.sfx); src.start(); this.low = { gain, f, pan, src }; }
    const q = this.low, t = c.currentTime; v = Math.min(1, Math.max(0, v)); q.gain.gain.setTargetAtTime(v * 0.85, t, 0.35); q.f.frequency.setTargetAtTime(70 + v * 130, t, 0.35); q.pan?.pan.setTargetAtTime(Math.max(-0.7, Math.min(0.7, side)), t, 0.3);
  }

  /** Starts a named loop under an id, or moves and re-levels it if that id is already running. */
  loop(name: string, id: string, o: LoopOpts = {}): void {
    const old = this.wanted.get(id);
    this.wanted.set(id, { name, o: { ...(old?.name === name ? old.o : {}), ...o } });
    const c = this.ctx, live = this.loops.get(id);
    if (!c || !this.bank) return;
    if (live && old?.name === name) { live.o = { ...live.o, ...o }; this.placeLoop(live, 0.08); return; }
    if (live) this.killLoop(id, 0.08);
    if (c.state !== "running") return;
    const s = this.bank.sfx[name];
    const buf = s && this.ready.get(s[0]);
    if (!s || !buf || !s[3]) return;
    const src = c.createBufferSource(), gain = c.createGain(), pan = this.panner();
    const st = s[1] + (this.shift.get(s[0]) ?? 0);
    src.buffer = buf; src.loop = true; src.loopStart = st; src.loopEnd = st + s[2];
    src.playbackRate.value = o.rate ?? 1;
    gain.gain.value = 0;
    src.connect(gain);
    if (pan) { gain.connect(pan); pan.connect(this.out.sfx); } else gain.connect(this.out.sfx);
    src.start(c.currentTime, st + Math.random() * s[2] * (/ring|siren|musicbox|alarm|heart|beacon/.test(name) ? 0 : 1));
    const l: Loop = { src, gain, pan, o: { ...o }, rule: ruleFor(name) };
    if (/ring|siren/.test(name)) l.rule = { ...l.rule, near: 6, far: 48 };
    this.loops.set(id, l);
    this.placeLoop(l, o.fade ?? 0.04);
  }

  private placeLoop(l: Loop, tc: number): void {
    const t = this.ctx!.currentTime, [lv, pn] = this.spatial(l.o, l.rule);
    l.gain.gain.setTargetAtTime((l.o.vol ?? 1) * lv, t, tc);
    l.pan?.pan.setTargetAtTime(pn, t, 0.08);
    if (l.o.rate !== undefined) l.src.playbackRate.setTargetAtTime(l.o.rate, t, 0.08);
  }

  private killLoop(id: string, sec: number): void {
    const l = this.loops.get(id), c = this.ctx;
    if (!l || !c) return;
    this.loops.delete(id);
    l.gain.gain.cancelScheduledValues(c.currentTime);
    l.gain.gain.setTargetAtTime(0, c.currentTime, sec / 3);
    try { l.src.stop(c.currentTime + sec * 1.6); } catch { /* already over */ }
    l.src.onended = () => { l.gain.disconnect(); l.pan?.disconnect(); };
  }

  stopLoop(id: string, sec = 0.15): void { this.wanted.delete(id); this.killLoop(id, sec); }
  stopLoops(prefix = "", sec = 0.15): void { for (const id of [...this.wanted.keys()]) if (id.startsWith(prefix)) this.stopLoop(id, sec); }

  /** Where the player's ears are, in zone meters. Call once a frame. */
  listener(x: number, y: number): void {
    if (this.lx === x && this.ly === y) return;
    this.lx = x; this.ly = y;
    if (this.ctx) for (const l of this.loops.values()) if (l.o.x !== undefined) this.placeLoop(l, 0.06);
  }

  // ---------------------------------------------------------------- music and place sound
  music(mode: MusicMode): void {
    if (mode === this.mode && (this.tracks.length || mode === "none")) return;
    this.mode = mode;
    void this.startMusic();
  }

  private songAt = 0;
  /** seconds since the boss music began, or -1 while it does not play. For parts that are laid over it */
  songTime(): number { const c = this.ctx; return c && this.mode === "boss" && !this.played && this.tracks.length === 1 && this.tracks[0].name === "boss" ? c.currentTime - this.songAt : -1; }
  private played: MusicMode | null = null;
  /** The soundtrack player: one track instead of the usual music, until null. */
  tune(track: string | null): void { const t = (track || null) as MusicMode | null; if (t === this.played) return; this.played = t; void this.startMusic(); }

  private async startMusic(): Promise<void> {
    const tok = ++this.modeToken, c = this.ctx, mode: MusicMode = this.played ?? this.mode;
    if (!c || !this.bank || c.state !== "running") return;
    const names = SETS[mode] ?? [mode.slice(4)].filter((n) => this.bank!.music[n]);
    if (this.tracks.length === names.length && this.tracks.every((t, i) => t.name === names[i])) return;
    const bufs = await Promise.all(names.map((n) => this.buffer(this.bank!.music[n][0])));
    if (tok !== this.modeToken) return;
    this.dropTracks(mode === "draft" ? 0.5 : 1.4);
    const at = (this.songAt = c.currentTime + 0.08);
    const g = this.trackLevels();
    names.forEach((n, i) => {
      const b = bufs[i];
      if (!b) return;
      const [, start, dur] = this.bank!.music[n];
      const src = c.createBufferSource(), gain = c.createGain();
      src.buffer = b; src.loop = true; src.loopStart = start; src.loopEnd = start + dur;
      gain.gain.setValueAtTime(0, c.currentTime);
      gain.gain.setTargetAtTime(g[i], at, mode === "boss" ? 0.12 : 0.6);
      src.connect(gain); gain.connect(this.out.music);
      src.start(at, start); // all layers start on the same sample
      this.tracks.push({ name: n, src, gain });
    });
    this.release();
  }

  private dropTracks(sec: number): void {
    const t = this.ctx!.currentTime;
    for (const k of this.tracks) {
      k.gain.gain.cancelScheduledValues(t); k.gain.gain.setTargetAtTime(0, t, sec / 3);
      try { k.src.stop(t + sec * 1.7); } catch { /* already over */ }
      k.src.onended = () => k.gain.disconnect();
    }
    this.tracks = [];
  }

  /** Decoded music is large. Keep the set in use, and the zone layers while a draft screen is up. */
  private release(): void {
    const keep = new Set([...SETS[this.mode], ...(this.mode === "draft" ? LAYERS : [])].map((n) => `mus_${n}.mp3`));
    if (this.place) keep.add(`amb_${this.place}.mp3`);
    if (this.weatherOn) keep.add(`amb_${this.weatherOn}.mp3`);
    for (const f of [...this.ready.keys()]) if (/^(mus|amb)_/.test(f) && !keep.has(f)) { this.ready.delete(f); this.bufs.delete(f); }
  }

  private hunt = -1; private hush = false;
  /** The drums follow the chase: how many are after the player close by, from 0 to 1. quiet: the player makes no sound and nobody is on them, so the drums stop and the rest draws back. */
  setHunt(v: number, quiet: boolean): void { v = Math.round(Math.max(0, Math.min(1, v)) * 12) / 12; if (v === this.hunt && quiet === this.hush) return; const up = v > this.hunt && !quiet; this.hunt = v; this.hush = quiet; this.relevel(up ? 0.35 : 1.3); }
  /** back to following Stir alone */
  freeHunt(): void { this.hunt = -1; this.hush = false; }
  private trackLevels(): number[] { if (this.mode !== "zone") return [1]; const g = layerGains(this.stir, this.hidden), k = this.thin; if (this.hunt >= 0) { g[2] = this.hush ? 0 : 0.95 * Math.sqrt(this.hunt) * (this.hidden ? 0.45 : 1); if (this.hush) { g[1] *= 0.55; g[3] *= 0.45; } } return [g[0] * (0.6 + 0.4 * k), g[1] * k, g[2] * k, g[3] * k]; }
  /** the crowd is beaten: the upper layers fall away and creep back over some seconds */
  breathe(sec: number): void { this.thin = 0.12; this.relevel(0.5); clearTimeout(this.thinT); this.thinT = setTimeout(() => { this.thin = 1; this.relevel(2.2); }, sec * 1000); }
  /** at once back to full, when the next crowd comes */
  wake(): void { if (this.thin === 1) return; clearTimeout(this.thinT); this.thin = 1; this.relevel(0.3); }
  private thinT: ReturnType<typeof setTimeout> | undefined;

  private relevel(tc: number): void {
    if (!this.ctx || this.mode !== "zone") return;
    const g = this.trackLevels();
    this.tracks.forEach((k, i) => k.gain.gain.setTargetAtTime(g[i], this.ctx!.currentTime, tc));
  }

  setStir(v: number): void {
    v = Math.max(0, Math.min(5, v));
    if (Math.abs(v - this.stir) < 0.04 && v !== 0 && v !== 5) return;
    if (v === this.stir) return;
    this.stir = v; this.relevel(1.1);
  }
  setHidden(h: boolean): void { if (h !== this.hidden) { this.hidden = h; this.relevel(h ? 0.8 : 0.35); } }

  /** Pull music and place sound down by `amount` (0 to 1) for a moment. */
  duck(amount: number, sec: number): void {
    const c = this.ctx;
    if (!c) return;
    const g = this.out.duck.gain, t = c.currentTime;
    g.cancelScheduledValues(t);
    g.setTargetAtTime(1 - Math.min(1, Math.max(0, amount)), t, 0.03);
    g.setTargetAtTime(1, t + sec, 0.35);
  }

  private beds = new Map<string, { src: AudioBufferSourceNode; gain: GainNode }>();
  private weatherOn = "";
  /** Background for a place type ("oldtown", "rows", "port", ...) and weather ("rain", "blizzard", "spores"). "" for none. */
  ambience(place: string, weather = ""): void {
    this.place = place; this.weatherOn = weather;
    void this.startBeds();
  }
  private async startBeds(): Promise<void> {
    const c = this.ctx;
    if (!c || !this.bank || c.state !== "running") return;
    const want = [this.place, this.weatherOn].filter((n) => n && n in this.bank!.amb);
    for (const [n, b] of [...this.beds]) if (!want.includes(n)) {
      this.beds.delete(n);
      b.gain.gain.setTargetAtTime(0, c.currentTime, 0.4);
      try { b.src.stop(c.currentTime + 2); } catch { /* already over */ }
    }
    for (const n of want) {
      if (this.beds.has(n)) continue;
      const [file, start, dur] = this.bank.amb[n];
      const buf = await this.buffer(file);
      if (!buf || this.beds.has(n) || (n !== this.place && n !== this.weatherOn)) continue;
      const src = c.createBufferSource(), gain = c.createGain();
      src.buffer = buf; src.loop = true; src.loopStart = start; src.loopEnd = start + dur;
      gain.gain.setValueAtTime(0, c.currentTime); gain.gain.setTargetAtTime(1, c.currentTime, 0.9);
      src.connect(gain); gain.connect(this.out.amb);
      src.start(0, start + Math.random() * dur);
      this.beds.set(n, { src, gain });
    }
    this.release();
  }

  /** One of the two endings. Music stops for it. */
  sting(which: "victory" | "defeat"): void {
    const c = this.ctx;
    this.mode = "none"; const tok = ++this.modeToken;
    if (!c || !this.bank || c.state !== "running") return;
    this.dropTracks(0.5);
    void this.buffer(this.bank.music[which][0]).then((b) => {
      if (!b || tok !== this.modeToken) return;
      const s = c.createBufferSource(), g = c.createGain();
      s.buffer = b; s.connect(g); g.connect(this.out.music); s.start();
      this.tracks = [{ name: which, src: s, gain: g }];
      s.onended = () => { g.disconnect(); if (this.tracks[0]?.src === s) this.tracks = []; };
    });
  }

  /** Bring back whatever should be sounding, once the browser lets sound start. */
  private restart(): void {
    if (!this.ctx || this.ctx.state !== "running" || !this.bank) return;
    // the mode or place may have changed while sound was off, so always check, even when something is loaded
    if (this.mode !== "none") void this.startMusic(); else if (this.tracks.length && SETS.zone.concat("title", "boss", "draft").includes(this.tracks[0].name)) this.dropTracks(0.5);
    void this.startBeds();
    for (const [id, w] of [...this.wanted]) if (!this.loops.has(id)) { this.wanted.delete(id); this.loop(w.name, id, w.o); }
  }

  suspend(): void { this.away = true; if (this.ctx?.state === "running") this.ctx.suspend().catch(() => {}); }
  resume(): void { this.away = false; const c = this.ctx; if (c) c.resume().then(() => this.restart()).catch(() => {}); }
}
