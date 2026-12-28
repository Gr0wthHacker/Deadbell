/** All game sound. Works from public/assets/audio/sfx.json, which maps every name to a slice of a file.
 *  Every method is safe to call where there is no Web Audio (tests, the server) and before unlock().
 *
 *  The mixer:  music, place sound -> duck -> dull (badly hurt) --\
 *              effects ------------------> dull ------------------> dip -> master -> glue -> soft ceiling -> out
 *              echo (space.ts) ----------> dull ------------------/        /
 *              menus, warnings ------------------------------------------/     a warning pulls dip down for a moment, so it always cuts through
 *
 *  For src/audio/score.ts (music and bells): set `audio.score = new Score(audio)`. Everything in ScoreHook is optional.
 *    ready(port)      once sound is running, and again after it came back. Port has the context, the places to plug into, and slice(name) for any sound in sfx.json
 *    mode(mode)       the game asks for "title", "zone", "boss", "draft", "none" or "mus_x". Return true and the engine plays no track of its own (and fades what it was playing)
 *    sting(which)     "victory" or "defeat". Return true to play it yourself
 *    level(state)     stir, hunt, hush, hidden and thin have changed. Called at most a few times a second
 *    frame(sim, dt)   from play/sound.ts once a frame while a street is played. Never while paused
 *    bell(e)          a bell is struck in the street: what it is, where, how loud. Return true to play it yourself. Both hand bells and the big one come this way
 *  Port: plug music into `music` (music volume, duck, hurt, dip), an echo of it into `send` (same volume, rings in the street or the room), and bells into `bells` (effects volume) with `ring` for their echo.
 *  audio.notes(n) asks for n more voices of the 32 that may sound at once: false means leave the faint ones out. audio.took(end) says one of yours lasts until `end` (context time). */
import { dullAt, Space, tapFor, wetAt } from "./space";

type Slice = [file: string, start: number, dur: number, loop: number];
interface Bank { cal: number; sfx: Record<string, Slice>; amb: Record<string, Slice>; music: Record<string, Slice> }
export type MusicMode = "title" | "depot" | "zone" | "boss" | "draft" | "none" | `mus_${string}`;
/** wet: level of the echo, instead of the rule's. warn: goes out with the warnings. low: treble ends here, Hz. dip: false for a warning that others need not step back for */
export interface PlayOpts { x?: number; y?: number; vol?: number; rate?: number; pan?: number; delay?: number; wet?: number; warn?: boolean; low?: number; dip?: boolean }
export interface LoopOpts { vol?: number; x?: number; y?: number; rate?: number; fade?: number; pan?: number }

export type Bus = "sfx" | "ui" | "warn" | "amb";
interface Rule { max: number; gap: number; near: number; far: number; vary: number; wet: number; bus: Bus; pri: number }
/** How many of a sound may play at once, the least time between two, how far it carries (full level, silent), how much it varies, how much of it rings on, where it goes in the mixer, and how hard it holds on to its voice. */
const RULE: Rule = { max: 4, gap: 0.03, near: 4, far: 30, vary: 0.05, wet: 0.22, bus: "sfx", pri: 1 };
const RULES: [RegExp, Partial<Rule>][] = [
  [/^(handbell|tinalarm|flarebell|lastring|peal|level|find|chime|objective|jobdone|newbest|stir|rally)/, { max: 3, vary: 0, near: 8, far: 45, wet: 0.5, pri: 2 }],
  [/^(bigbell|terminusbell|tramhorn|trampass|tramarrive)/, { max: 2, vary: 0, near: 12, far: 80, wet: 0.7, pri: 2 }],
  [/^(blast|cranedrop|flareburst|crier|.*_roar)/, { max: 4, gap: 0.05, near: 9, far: 60, wet: 0.6, pri: 2 }],
  [/^blast_far/, { max: 2, near: 40, far: 90, wet: 0.8 }],
  [/^(repeater|scattergun|thumper)/, { max: 5, near: 7, far: 45, vary: 0.03, wet: 0.3, pri: 1.4 }],
  [/^(spiker|kegler|pins|tramdoor|harpoon|iceshatter)/, { max: 4, gap: 0.05, near: 7, far: 45, vary: 0.04, wet: 0.34, pri: 1.4 }],
  [/^(nailer|crossbow|whip|wiregun|sawcaster|arcrod|tarpot|flock|burner)/, { max: 5, near: 6, far: 34, vary: 0.035, wet: 0.2, pri: 1.3 }],
  [/^(rl|rk)_/, { max: 4, gap: 0, near: 3, far: 14, vary: 0.02, wet: 0.08, pri: 1.2 }],
  [/^wl_/, { max: 3, gap: 0.05, near: 5, far: 24, vary: 0.05, wet: 0.16 }],
  [/^(stitch|peck|chirp|freeze)/, { max: 4, gap: 0.045, near: 4, far: 22, vary: 0.06, wet: 0.12 }],
  [/^(shellac|hosejet|icespray|spikeready)/, { max: 2, vary: 0 }],
  [/^groan/, { max: 3, gap: 0.35, near: 3, far: 20, vary: 0.14, wet: 0.3, pri: 0.8 }],
  [/^(rush|strike)/, { max: 3, gap: 0.15, near: 3, far: 14, vary: 0.1, wet: 0.14, pri: 0.7 }],
  [/^hit/, { max: 4, gap: 0.035, near: 4, far: 24, vary: 0.12, wet: 0.1, pri: 0.9 }],
  [/^fall/, { max: 3, gap: 0.05, near: 4, far: 22, vary: 0.12, wet: 0.14, pri: 0.8 }],
  [/^(sexton_|slab|lowrise)/, { max: 3, gap: 0.12, near: 6, far: 34, vary: 0.06, wet: 0.3, pri: 1.5 }],
  [/^(waxer|wether|tether|kettle|stilt|halves|snuffer)/, { max: 3, gap: 0.1, near: 5, far: 30, vary: 0.06, pri: 1.3 }], [/^moth/, { max: 4, gap: 0.09, near: 3, far: 16, vary: 0.14 }],
  [/^id_/, { max: 1, gap: 0.3, near: 5, far: 23, vary: 0.09, wet: 0.24, pri: 0.9 }],
  [/^al_/, { max: 2, gap: 0.2, near: 5, far: 30, vary: 0.06, wet: 0.3, pri: 1.5 }],
  [/^wu_/, { max: 3, gap: 0.07, near: 7, far: 32, vary: 0.03, wet: 0.16, bus: "warn", pri: 4 }], // about to strike
  [/^(chargewarn|spikeready|wn_)/, { max: 3, gap: 0.07, near: 9, far: 60, vary: 0, wet: 0.2, bus: "warn", pri: 4 }],
  [/^sp_/, { max: 2, gap: 0.4, near: 7, far: 60, vary: 0.08, wet: 0.7, pri: 0.6, bus: "amb" }], [/^rain_/, { wet: 0, vary: 0, bus: "amb" }], [/^crowd/, { wet: 0.2, vary: 0 }], // the place itself: a wire, a sign, a gull
  [/^step/, { max: 3, gap: 0.08, near: 3, far: 12, vary: 0.08, wet: 0.045, pri: 0.7 }],
  [/^pickup/, { max: 3, gap: 0.05, vary: 0.04, wet: 0.08 }],
  [/^(pk_|bn_)/, { max: 3, gap: 0.03, vary: 0, wet: 0.16, pri: 2 }],
  [/^(ui|buy|upgrade|powerup|dashready|countdown|dry)/, { max: 3, vary: 0, wet: 0, bus: "ui", pri: 2 }],
  [/^(dash|bellthrow|reload)/, { wet: 0.08 }],
  [/^(hurt|playerdown)/, { max: 1, gap: 0.25, vary: 0.05, wet: 0.06, pri: 4 }],
];
const RULED = new Map<string, Rule>();
export function ruleFor(name: string): Rule {
  let r = RULED.get(name); if (r) return r; r = RULE;
  for (const [re, o] of RULES) if (re.test(name)) r = { ...r, ...o };
  RULED.set(name, r); return r;
}
/** the most that may sound at once, loops not counted */
export const VOICES = 26;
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

/** one slot of the pool. gain is null when it is someone else's (score.ts) */
interface Voice { name: string; src: AudioScheduledSourceNode | null; gain: GainNode | null; end: number; level: number; score: number }
interface Loop { src: AudioBufferSourceNode; gain: GainNode; pan: StereoPannerNode | null; lp: BiquadFilterNode | null; send: GainNode | null; o: LoopOpts; rule: Rule }
export interface Port { ctx: AudioContext; music: AudioNode; send: AudioNode; bells: AudioNode; ring: AudioNode; /** level, side and echo of a spot in the street */ place(name: string, x: number, y: number): [level: number, pan: number, wet: number]; /** a slice of a decoded file, or null while it loads */ slice(name: string): { buf: AudioBuffer; start: number; dur: number; loop: boolean } | null }
export interface MusicState { stir: number; hunt: number; hush: boolean; hidden: boolean; thin: number; hurt: boolean }
export interface BellHit { k: string; x?: number; y?: number; vol: number; rate: number; delay?: number }
/** samples score.ts rings itself, in tune with the music, whoever asks for them */
const CAST = /^(handbell|tinalarm|flarebell|bigbell|trambell|terminusbell|lastring|peal_(ring|chorus|full))$/;
export interface ScoreHook { ready?(p: Port): void; mode?(m: MusicMode, place: string): boolean; /** seconds since the boss music began, or -1 */ songTime?(): number; /** the boss has lost its n-th part */ phase?(n: number): void; /** one note of a live player or a bell, in the music */ note?(who: string, midi: number, vol: number, delay: number): void; sting?(w: "victory" | "defeat"): boolean; level?(s: MusicState): void; frame?(sim: unknown, dt: number): void; bell?(e: BellHit): boolean; /** it rings this kind of street bell itself, for as long as it lies there */ rings?(kind: string): boolean }
/** straight up to 0.7, then it bends over and ends at 0.955. The input is halved on the way in, so it can take twice full level */
function ceiling(): Float32Array<ArrayBuffer> { const n = 2049, d = new Float32Array(n); for (let i = 0; i < n; i++) { const x = ((i / (n - 1)) * 2 - 1) * 2, a = Math.abs(x); d[i] = Math.sign(x) * (a < 0.7 ? a : 0.7 + 0.255 * Math.tanh((a - 0.7) / 0.255)); } return d; }
interface Track { name: string; src: AudioBufferSourceNode; gain: GainNode }

const LAYERS = ["zone_drone", "zone_pulse", "zone_perc", "zone_full"];
const SETS: Record<string, string[]> = { title: ["title"], depot: ["title"], zone: LAYERS, boss: ["boss"], draft: ["draft"], none: [] };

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
  /** the pool of what sounds now. Slots are used again */
  private pool: Voice[] = Array.from({ length: VOICES + 6 }, () => ({ name: "", src: null, gain: null, end: 0, level: 0, score: 0 }));
  private loops = new Map<string, Loop>();
  private wanted = new Map<string, { name: string; o: LoopOpts }>();
  private tracks: Track[] = [];
  private mode: MusicMode = "none";
  private modeToken = 0;
  private place = "";
  private stir = 0;
  private hidden = false;
  private lx = 0;
  private ly = 0; private px = 0; private py = 0;
  private out!: { master: GainNode; music: GainNode; duck: GainNode; dip: GainNode; sfx: GainNode; amb: GainNode; ui: GainNode; warn: GainNode; echo: GainNode; song: GainNode };
  private vol = { master: 1, music: 0.7, sfx: 1, amb: 1 };
  /** the rooms and echoes */ space: Space | null = null;
  /** music and bells, when score.ts is there */ score: ScoreHook | null = null;
  /** is there a wall between the player and this spot? play/sound.ts knows */ wall: ((x: number, y: number) => boolean) | null = null;

  /** Set any of these at any time, from 0 to 1. */
  readonly volumes: { master: number; music: number; sfx: number; amb: number };

  constructor() {
    const set = (k: "master" | "music" | "sfx" | "amb", v: number) => { this.vol[k] = Math.min(1, Math.max(0, v)); this.applyVolumes(); };
    const vol = this.vol;
    this.volumes = {
      get master() { return vol.master; }, set master(v) { set("master", v); },
      get music() { return vol.music; }, set music(v) { set("music", v); },
      get sfx() { return vol.sfx; }, set sfx(v) { set("sfx", v); },
      get amb() { return vol.amb; }, set amb(v) { set("amb", v); },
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
    const comp = (this.comp = c.createDynamicsCompressor()); this.ease();
    // a ceiling that bends instead of breaking: nothing leaves above -0.4 dB
    let last: AudioNode = comp; if (typeof c.createWaveShaper === "function") { const half = mk(c.destination), w = c.createWaveShaper(); half.disconnect(); half.gain.value = 0.5; w.curve = ceiling(); comp.connect(half); half.connect(w); last = w; } last.connect(c.destination);
    const master = mk(comp), dip = mk(master), soft = (to: AudioNode) => { if (typeof c.createBiquadFilter !== "function") return null; const f = c.createBiquadFilter(); f.type = "lowpass"; f.frequency.value = 20000; f.Q.value = 0.3; f.connect(to); return f; };
    // these go dull when the player is badly hurt: music and place sound a lot, the street some. Warnings and menus never
    this.dull = soft(dip); this.dull2 = soft(dip); const duck = mk(this.dull ?? dip), world: AudioNode = this.dull2 ?? dip;
    this.out = { master, dip, duck, music: mk(duck), amb: mk(duck), sfx: mk(world), ui: mk(master), warn: mk(master), echo: c.createGain(), song: c.createGain() };
    this.space = new Space(c, this.out.echo, world); this.out.song.connect(this.space.input); this.space.go("");
    this.ctx = c;
    // a phone call or another app can stop and start sound without asking, so follow what the browser says
    c.onstatechange = () => { if (c.state === "running") { if (this.away) c.suspend().catch(() => {}); else this.restart(); } };
    // on an iPhone: keep to the mute switch, and leave the player's own music on
    try { const n = (globalThis.navigator as unknown as { audioSession?: { type: string } } | undefined)?.audioSession; if (n) n.type = "ambient"; } catch { /* not there */ }
    this.applyVolumes();
  }

  private comp: DynamicsCompressorNode | null = null; private gentle = false; private dull: BiquadFilterNode | null = null; private dull2: BiquadFilterNode | null = null; private hurt = false; private thin = 1; private away = false; private ends: number[] = [];
  /** badly hurt: music and place sound go dull, so the heartbeat and the dead stand out */
  setHurt(on: boolean): void { if (on === this.hurt) return; this.hurt = on; const c = this.ctx; if (c) { this.dull?.frequency.setTargetAtTime(on ? 750 : 20000, c.currentTime, on ? 0.25 : 0.5); this.dull2?.frequency.setTargetAtTime(on ? 2600 : 20000, c.currentTime, on ? 0.25 : 0.4); } this.tell(); }
  /** "Reduce loud sounds": blasts and guns come down to the rest */
  get reduceLoud(): boolean { return this.gentle; } set reduceLoud(on: boolean) { if (on === this.gentle) return; this.gentle = on; this.ease(); this.applyVolumes(); }
  private ease(): void { const k = this.comp; if (!k) return; const g = this.gentle; k.threshold.value = g ? -34 : -15; k.knee.value = g ? 12 : 12; k.ratio.value = g ? 9 : 4; k.attack.value = g ? 0.002 : 0.005; k.release.value = g ? 0.22 : 0.17; }

  private applyVolumes(): void {
    const c = this.ctx;
    if (!c) return;
    const t = c.currentTime, v = this.vol;
    const cv = (x: number) => x * x; // so the middle of a slider sounds like the middle
    this.out.master.gain.setTargetAtTime(cv(v.master) * (this.gentle ? 0.42 : 1), t, 0.03);
    this.out.music.gain.setTargetAtTime(cv(v.music) * 1.15, t, 0.03);
    this.out.sfx.gain.setTargetAtTime(cv(v.sfx), t, 0.03);
    this.out.amb.gain.setTargetAtTime(cv(v.amb) * 1.5, t, 0.03);
    this.out.ui.gain.setTargetAtTime(cv(v.sfx), t, 0.03); this.out.warn.gain.setTargetAtTime(cv(v.sfx) * 1.12, t, 0.03);
    this.out.echo.gain.setTargetAtTime(cv(v.sfx), t, 0.03); this.out.song.gain.setTargetAtTime(cv(v.music) * 1.15, t, 0.03);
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
    await Promise.all([...new Set(Object.values(this.bank!.sfx).map((q) => q[0]))].filter((f) => !/^(bosses|rain)/.test(f)).map((f) => this.buffer(f)));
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
  /** have the file with this sound ready before it is needed */
  want(name: string): void { const n = this.resolve(name); if (n && this.ctx) void this.buffer(this.bank!.sfx[n][0]); }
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
        const long = file.startsWith("mus_") || file.startsWith("amb_"), small = long || ((globalThis.navigator as { deviceMemory?: number } | undefined)?.deviceMemory ?? 8) <= 4 || !/^(sfx\d|loops|guns|gunloops)\.mp3$/.test(file);
        let dec: BaseAudioContext = this.ctx;
        // most files are stored at 32 kHz, so decoding them at that rate loses nothing and saves a third of the memory
        const Off = (globalThis as unknown as { OfflineAudioContext?: typeof OfflineAudioContext }).OfflineAudioContext;
        if (small && Off) { try { dec = new Off(2, 1, 32000); } catch { /* keep the main one */ } }
        const b = await new Promise<AudioBuffer | null>((ok) => {
          try { const q = dec.decodeAudioData(data, ok, () => ok(null)); if (q && typeof q.then === "function") q.then(ok, () => ok(null)); } catch { ok(null); }
        });
        if (!b) return null;
        if (!long) this.shift.set(file, this.findShift(b));
        this.ready.set(file, b);
        return b;
      })();
      this.bufs.set(file, p);
      p.then((b) => { if (!b) setTimeout(() => this.bufs.delete(file), 15000); }); // another try later, not at once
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

  // where the last asked sound is, for the player: level, side, how far of how far it carries, how wet, behind a wall
  private sLv = 1; private sPan = 0; private sFar = 0; private sWet = 0; private sShut = false;
  private spatial(o: { x?: number; y?: number; wet?: number }, r: Rule): void {
    const wet = o.wet ?? r.wet; this.sShut = false;
    if (o.x === undefined || o.y === undefined) { this.sLv = 1; this.sPan = 0; this.sFar = 0; this.sWet = wet * 0.5; return; }
    const dx = o.x - this.lx, dy = o.y - this.ly, d = Math.sqrt(dx * dx + dy * dy);
    this.sLv = falloff(d, r.near, r.far); this.sPan = Math.max(-0.85, Math.min(0.85, dx / 14)); this.sFar = d / r.far; this.sWet = wet * wetAt(d, r.near, r.far);
    if (r.bus === "sfx" && d > 2.5 && d < 40 && this.sLv + this.sWet > 0.04 && this.wall?.(o.x, o.y)) { this.sShut = true; this.sLv *= 0.72; this.sWet *= 1.15; }
  }
  private get bright(): number { const f = dullAt(this.sFar); return this.sShut ? Math.min(f, 1250) : f; }

  /** A free slot for a sound that matters this much, taken from the least of the others when all are in use. null: leave it out. */
  private slot(name: string, level: number, pri: number, max: number, now: number): Voice | null {
    const score = level * pri; let free: Voice | null = null, busy = 0, same = 0, weak: Voice | null = null, twin: Voice | null = null;
    for (const v of this.pool) { if (v.end <= now) { free ??= v; continue; } busy++; if (v.gain && (!weak || v.score < weak.score)) weak = v; if (v.name === name) { same++; if (!twin || v.level < twin.level || (v.level === twin.level && v.end < twin.end)) twin = v; } }
    if (same >= max) { if (!twin || twin.level > level * 1.3) return null; this.hushVoice(twin, now); return twin; }
    if (busy >= VOICES - 6 && score < 0.25) return null; // in a thick fight the faint ones are left out, so the loud ones stay clear
    if (busy >= VOICES || !free) { if (!weak || weak.score >= score) return null; this.hushVoice(weak, now); return weak; }
    return free;
  }
  private hushVoice(v: Voice, now: number): void { if (v.gain) { v.gain.gain.cancelScheduledValues(now); v.gain.gain.setTargetAtTime(0, now, 0.012); } try { v.src?.stop(now + 0.06); } catch { /* already over */ } }
  /** how many sound now */
  get busy(): number { const t = this.ctx?.currentTime ?? 0; let n = 0; for (const v of this.pool) if (v.end > t) n++; return n; }
  notes(n: number): boolean { return this.busy + n <= VOICES; }
  took(end: number): void { const t = this.ctx?.currentTime ?? 0; for (const v of this.pool) if (v.end <= t) { v.name = "~score"; v.src = null; v.gain = null; v.end = end; v.level = v.score = 9; return; } }

  /** from the source to the mixer: treble, level, side, and a tap of the echo */
  private wire(src: AudioNode, gain: GainNode, bus: Bus, pan: number, low: number, wet: number, level: number): () => void {
    const c = this.ctx!; let f: BiquadFilterNode | null = null; if (low < 15000 && typeof c.createBiquadFilter === "function") { f = c.createBiquadFilter(); f.type = "lowpass"; f.frequency.value = low; f.Q.value = 0.4; src.connect(f); f.connect(gain); } else src.connect(gain);
    const p = pan ? this.panner(pan) : null, end: AudioNode = p ?? gain; if (p) gain.connect(p); end.connect(this.out[bus]);
    const k = level > 0 ? tapFor(wet / level) : -1; if (k >= 0 && this.space) end.connect(this.space.taps[k]);
    return () => { f?.disconnect(); gain.disconnect(); p?.disconnect(); };
  }

  private dipT = 0;
  /** A warning is heard: everything else steps back about 4 dB for a moment. */
  private step(sec = 0.3): void { const t = this.ctx!.currentTime; if (t < this.dipT) return; this.dipT = t + sec * 0.6; const g = this.out.dip.gain; g.cancelScheduledValues(t); g.setTargetAtTime(0.6, t, 0.018); g.setTargetAtTime(1, t + sec, 0.12); }

  play(name: string, o: PlayOpts = {}): void {
    const c = this.ctx;
    if (!c || c.state !== "running" || !this.bank) return;
    if (this.score?.bell && CAST.test(name) && !this.inBell) { this.inBell = true; this.bell(name, o); this.inBell = false; return; }
    const nm = this.resolve(name);
    if (!nm) return;
    const sl = this.bank.sfx[nm], file = sl[0], start = sl[1], dur = sl[2], buf = this.ready.get(file);
    if (!buf) { void this.buffer(file); return; } // a file nobody asked for yet: heard from the next time on
    const rule = ruleFor(name), now = c.currentTime;
    if (now - (this.lastAt.get(name) ?? -9) < rule.gap && !o.delay) return;
    this.spatial(o, rule);
    const sway = rule.vary ? 1 - Math.random() * Math.min(0.16, rule.vary * 2.4) : 1; // no two quite alike
    const level = (o.vol ?? 1) * this.sLv * sway, wet = (o.vol ?? 1) * this.sWet * sway, heard = Math.max(level, wet * 0.8);
    if (heard < 0.012) return;
    const bus: Bus = o.warn ? "warn" : rule.bus; if (bus === "warn") this.sFar *= 0.5; /* walls and air never hide a warning */ const v = this.slot(name, heard, o.warn ? 4 : rule.pri, rule.max, now); if (!v) return;
    this.lastAt.set(name, now); if (rule.bus === "ui") this.uiAt = now;
    const rate = (o.rate ?? 1) * (1 + (Math.random() * 2 - 1) * rule.vary), at = now + (o.delay ?? 0), src = c.createBufferSource(), gain = c.createGain(), lv = Math.max(level, wet * 0.3);
    src.buffer = buf; src.playbackRate.value = rate; gain.gain.value = lv;
    const off = this.wire(src, gain, bus, o.pan ?? this.sPan, Math.min(o.low ?? 20000, this.bright), wet, lv);
    src.start(at, Math.max(0, start + (this.shift.get(file) ?? 0)), dur + 0.02);
    src.onended = off; v.name = name; v.src = src; v.gain = gain; v.end = at + dur / rate; v.level = heard; v.score = heard * (o.warn ? 4 : rule.pri);
    if (bus === "warn" && level > 0.12 && o.dip !== false) this.step(Math.min(0.45, dur / rate));
  }

  private uiAt = -9;
  /** a press in the menus, unless the screen has just made a sound of its own for it */
  tap(name: string, vol = 0.7): void { if (this.ctx && this.ctx.currentTime - this.uiAt > 0.07) this.play(name, { vol }); }

  /** A made sound: a tone that slides from one pitch to another and dies away. For weight under a blast, and for notes that must be exactly in tune. */
  tone(o: { f0: number; f1?: number; dur: number; vol: number; type?: OscillatorType; delay?: number; attack?: number; x?: number; y?: number; far?: number; wet?: number; bus?: Bus }): void {
    const c = this.ctx; if (!c || c.state !== "running" || typeof c.createOscillator !== "function") return;
    this.made.far = o.far ?? 45; this.spatial(o, this.made); const deep = o.f0 < 160 && o.vol >= 0.35 && (o.type ?? "sine") === "sine", v = o.vol * this.sLv * (deep ? 0.8 : 1), now = c.currentTime, t = now + (o.delay ?? 0); if (v < 0.01) return; const q = this.slot("~tone", v, 1.6, 12, now); if (!q) return;
    const s = c.createOscillator(), g = c.createGain(), a = o.attack ?? 0.005; s.type = deep ? "triangle" : o.type ?? "sine"; /* a deep one gets a little edge, or a phone plays nothing of it */ s.frequency.setValueAtTime(o.f0, t); if (o.f1) s.frequency.exponentialRampToValueAtTime(o.f1, t + o.dur * 0.8);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(0.0008, t + o.dur);
    s.onended = this.wire(s, g, o.bus ?? "sfx", this.sPan, 20000, o.vol * this.sWet, v); s.start(t); s.stop(t + o.dur + 0.03); q.name = "~tone"; q.src = s; q.gain = g; q.end = t + o.dur; q.level = v; q.score = v * 1.6;
  }
  private made: Rule = { ...RULE, near: 8, wet: 0.24 }; private airy: AudioBuffer | null = null; private low: { gain: GainNode; f: BiquadFilterNode; pan: StereoPannerNode | null; src: AudioBufferSourceNode } | null = null;
  private noise(): AudioBuffer | null {
    const c = this.ctx!; if (this.airy || typeof c.createBuffer !== "function") return this.airy; const n = Math.floor(c.sampleRate * 2.2), b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); let q = 0; for (let i = 0; i < n; i++) { q = (q + (Math.random() * 2 - 1) * 0.06) / 1.012; d[i] = q * 2.4; } const e = Math.floor(n * 0.08); for (let i = 0; i < e; i++) d[i] = d[i] * (i / e) + d[n - e + i] * (1 - i / e); return (this.airy = b); // the end is folded into the start, so the loop has no seam
  }
  /** A breath of dull noise: the push of air after a blast, a swirl, a roar far away. f0 to f1 is how bright it is. */
  gust(o: { f0: number; f1: number; dur: number; vol: number; delay?: number; attack?: number; x?: number; y?: number; far?: number; wet?: number; bus?: Bus }): void {
    const c = this.ctx; if (!c || c.state !== "running") return; const b = this.noise(); if (!b) return;
    this.made.far = o.far ?? 45; this.spatial(o, this.made); const v = o.vol * this.sLv, now = c.currentTime, t = now + (o.delay ?? 0); if (v < 0.01) return; const q = this.slot("~gust", v * 0.8, 1.4, 9, now); if (!q) return;
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; s.loop = true; f.type = "lowpass"; f.Q.value = 0.8; f.frequency.setValueAtTime(o.f0, t); f.frequency.exponentialRampToValueAtTime(o.f1, t + o.dur); s.connect(f);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + (o.attack ?? 0.01)); g.gain.exponentialRampToValueAtTime(0.0008, t + o.dur); const off = this.wire(f, g, o.bus ?? "sfx", this.sPan, 20000, o.vol * this.sWet, v);
    s.onended = () => { f.disconnect(); off(); }; s.start(t, Math.random()); s.stop(t + o.dur + 0.03); q.name = "~gust"; q.src = s; q.gain = g; q.end = t + o.dur; q.level = v; q.score = v * 1.4;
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
    const src = c.createBufferSource(), gain = c.createGain(), pan = this.panner(), lp = o.x !== undefined && typeof c.createBiquadFilter === "function" ? c.createBiquadFilter() : null, rule = /ring|siren/.test(name) ? { ...ruleFor(name), near: 6, far: 48, wet: 0.5 } : ruleFor(name), send = rule.wet > 0.05 && this.space ? c.createGain() : null;
    const st = s[1] + (this.shift.get(s[0]) ?? 0);
    src.buffer = buf; src.loop = true; src.loopStart = st; src.loopEnd = st + s[2];
    src.playbackRate.value = o.rate ?? 1;
    gain.gain.value = 0;
    if (lp) { lp.type = "lowpass"; lp.frequency.value = 16000; lp.Q.value = 0.4; src.connect(lp); lp.connect(gain); } else src.connect(gain);
    const end: AudioNode = pan ?? gain; if (pan) gain.connect(pan); end.connect(this.out[/heart/.test(name) ? "warn" : rule.bus]); if (send) { send.gain.value = 0; (lp ?? src).connect(send); send.connect(this.out.echo); }
    src.start(c.currentTime, st + Math.random() * s[2] * (/ring|siren|musicbox|alarm|heart|beacon/.test(name) ? 0 : 1));
    const l: Loop = { src, gain, pan, lp, send, o: { ...o }, rule };
    this.loops.set(id, l);
    this.placeLoop(l, o.fade ?? 0.04);
  }

  private placeLoop(l: Loop, tc: number): void {
    const t = this.ctx!.currentTime, v = l.o.vol ?? 1; this.spatial(l.o, l.rule);
    l.gain.gain.setTargetAtTime(v * this.sLv, t, tc); l.send?.gain.setTargetAtTime(v * this.sWet, t, tc); l.lp?.frequency.setTargetAtTime(Math.min(16000, this.bright), t, 0.12);
    l.pan?.pan.setTargetAtTime(l.o.pan ?? this.sPan, t, 0.08);
    if (l.o.rate !== undefined) l.src.playbackRate.setTargetAtTime(l.o.rate, t, 0.08);
  }

  private killLoop(id: string, sec: number): void {
    const l = this.loops.get(id), c = this.ctx;
    if (!l || !c) return;
    this.loops.delete(id);
    l.gain.gain.cancelScheduledValues(c.currentTime);
    l.gain.gain.setTargetAtTime(0, c.currentTime, sec / 3);
    try { l.src.stop(c.currentTime + sec * 1.6); } catch { /* already over */ }
    l.send?.gain.setTargetAtTime(0, c.currentTime, sec / 3); l.src.onended = () => { l.lp?.disconnect(); l.gain.disconnect(); l.pan?.disconnect(); l.send?.disconnect(); };
  }

  stopLoop(id: string, sec = 0.15): void { this.wanted.delete(id); this.killLoop(id, sec); }
  stopLoops(prefix = "", sec = 0.15): void { for (const id of [...this.wanted.keys()]) if (id.startsWith(prefix)) this.stopLoop(id, sec); }

  /** Where the player's ears are, in zone meters. Call once a frame. */
  listener(x: number, y: number): void {
    const far = (x - this.px) ** 2 + (y - this.py) ** 2 > 0.04; this.lx = x; this.ly = y; if (!far) return; this.px = x; this.py = y; // loops follow in small steps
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
  songTime(): number { if (this.score?.songTime && this.plug) return this.played ? -1 : this.score.songTime(); const c = this.ctx; return c && this.mode === "boss" && !this.played && this.tracks.length === 1 && this.tracks[0].name === "boss" ? c.currentTime - this.songAt : -1; }
  private played: MusicMode | null = null;
  /** The soundtrack player: one track instead of the usual music, until null. */
  tune(track: string | null): void { const t = (track || null) as MusicMode | null; if (t === this.played) return; this.played = t; void this.startMusic(); }

  private async startMusic(): Promise<void> {
    const tok = ++this.modeToken, c = this.ctx, mode: MusicMode = this.played ?? this.mode;
    if (!c || !this.bank || c.state !== "running") return;
    if (this.score?.mode?.(mode, this.place)) { if (this.tracks.length) this.dropTracks(1.2); this.tell(); return; }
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

  private state: MusicState = { stir: 0, hunt: -1, hush: false, hidden: false, thin: 1, hurt: false };
  private tell(): void { if (!this.score?.level) return; const q = this.state; q.stir = this.stir; q.hunt = this.hunt; q.hush = this.hush; q.hidden = this.hidden; q.thin = this.thin; q.hurt = this.hurt; this.score.level(q); }
  private port: Port | null = null;
  /** what score.ts plugs into. null until sound may run */
  get plug(): Port | null {
    const c = this.ctx; if (!c || c.state !== "running" || !this.bank) return null;
    return (this.port ??= { ctx: c, music: this.out.music, send: this.out.song, bells: this.out.sfx, ring: this.out.echo, place: (n, x, y) => { this.spatial({ x, y }, ruleFor(n)); return [this.sLv, this.sPan, this.sWet]; }, slice: (n) => { const b = this.bank!, q = b.sfx[n] ?? b.music[n] ?? b.amb[n], buf = q && this.ready.get(q[0]); if (q && !buf) void this.buffer(q[0]); return buf ? { buf, start: q[1] + (this.shift.get(q[0]) ?? 0), dur: q[2], loop: !!q[3] } : null; } });
  }
  /** A bell is struck. score.ts plays it if it can, else the sample does. */
  bell(k: string, o: PlayOpts = {}): void { const h = this.hitB; h.k = k; h.x = o.x; h.y = o.y; h.vol = o.vol ?? 1; h.rate = o.rate ?? 1; h.delay = o.delay ?? 0; if (this.plug && this.score?.bell?.(h)) return; this.play(k, o); }
  private inBell = false; private hitB: BellHit = { k: "", vol: 1, rate: 1 };

  private relevel(tc: number): void {
    this.tell();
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
  setHidden(h: boolean): void { if (h !== this.hidden) { this.hidden = h; this.space?.inside(h); this.relevel(h ? 0.8 : 0.35); } }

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
    this.place = place; this.weatherOn = weather; this.roofed = false; this.space?.go(place); if (weather === "rain" && this.bank && this.ctx) void this.buffer("rain.mp3");
    void this.startBeds();
  }
  private roofed = false;
  /** under a roof the rain outside is only heard through it */
  shelter(on: boolean): void { if (on === this.roofed) return; this.roofed = on; const b = this.beds.get(this.weatherOn), c = this.ctx; if (b && c) b.gain.gain.setTargetAtTime(on ? 0.22 : 1, c.currentTime, 0.25); }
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
      gain.gain.setValueAtTime(0, c.currentTime); gain.gain.setTargetAtTime(this.roofed && n === this.weatherOn ? 0.22 : 1, c.currentTime, 0.9);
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
    this.dropTracks(0.5); if (this.score?.sting?.(which)) return;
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
    const p = this.plug; if (p) this.score?.ready?.(p);
    // the mode or place may have changed while sound was off, so always check, even when something is loaded
    if (this.mode !== "none") void this.startMusic(); else if (this.tracks.length && SETS.zone.concat("title", "boss", "draft").includes(this.tracks[0].name)) this.dropTracks(0.5);
    void this.startBeds();
    for (const [id, w] of [...this.wanted]) if (!this.loops.has(id)) { this.wanted.delete(id); this.loop(w.name, id, w.o); }
  }

  suspend(): void { this.away = true; if (this.ctx?.state === "running") this.ctx.suspend().catch(() => {}); }
  resume(): void { this.away = false; const c = this.ctx; if (c) c.resume().then(() => this.restart()).catch(() => {}); }
}
