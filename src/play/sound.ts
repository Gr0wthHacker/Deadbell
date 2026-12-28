/** Which sound each thing in the zone makes. */
import { St, type Ev, type Sim } from "../core/sim";
import type { GameAudio } from "../audio/audio";
import { inKey } from "../audio/score";
import { S } from "../core/gen/zone";
import { streetLoops, streetSound } from "./eventsui";
import { TollSound } from "./tollsound";
import { LateSound } from "./latesound";
import { BossSound } from "./bosssound";
import { GunSound } from "./gunsound";
import { FoeSound } from "./foesound";
import { StreetSound } from "./streetsound";
import { PARTS, type PartId } from "../core/parts";

const BELL: Record<string, string> = { hand: "handbell", tin: "tinalarm", musicbox: "", siren: "", flare: "flarebell" };
/** struck bells: score.ts tunes them, or the samples ring */
const BELLS = new Set(["trambell", "terminusbell", "lastring", "peal_ring", "peal_chorus", "peal_full", "bigbell"]);
/** the air of Lord gear in a dash and at the end of a peal: what stirs, how bright, and its notes in half steps from D */
const LORD: Record<string, [f0: number, f1: number, notes: number[], type: OscillatorType]> = { ember: [600, 2600, [0, 7, 12], "sawtooth"], tide: [2200, 420, [5, 9, 14], "sine"], thorn: [2800, 900, [0, 3, 7], "triangle"], storm: [6500, 1800, [0, 1, 12], "sawtooth"], dawn: [900, 3600, [0, 4, 7, 11], "triangle"], hollow: [420, 900, [-2, 5, 6], "sine"] };
/** five notes that fit the chord the music is on, so a run of kills climbs like a tune */
const note = inKey;
export class Sounds {
  private chain = 0; private chainAt = -9; private lately = -9; private run = 0; private odell = 0; private rumT = 0;
  private huntT = 0; private stomp = 0; private left = 0; private last = ""; private record = -9; private key = 0; private chat = 0;
  private tolls: TollSound; private late: LateSound; private boss: BossSound; private gun: GunSound; readonly foe: FoeSound; private street: StreetSound; /** the Lord set the player wears, or "" */ lord = "";
  constructor(private a: GameAudio) { this.tolls = new TollSound(a); this.late = new LateSound(a); this.boss = new BossSound(a); this.gun = new GunSound(a); this.foe = new FoeSound(a); this.street = new StreetSound(a); }
  start(s: Sim) { const r = s.cfg.spec; this.a.stopLoops(); this.a.ambience(r.biome, r.rules.includes("downpour") ? "rain" : r.rules.includes("whiteout") ? "blizzard" : r.rules.includes("spores") ? "spores" : ""); this.a.music(r.job === "boss" ? "boss" : "zone"); this.a.setStir(0); this.a.wake(); if (r.job === "boss" || s.md) this.a.want("pm_note"); this.street.start(); this.foe.stop(); this.gun.stop(); this.a.wall = (x, y) => !s.los(s.x, s.y, x, y); }
  private floor(s: Sim, x: number, y: number) { const k = s.zone.surf[s.cell(x, y)]; return k === S.grass || k === S.dirt ? "grass" : k === S.wood ? "wood" : k === S.gravel ? "gravel" : k === S.tile ? "tile" : "stone"; }
  events(evs: Ev[], s: Sim) {
    const a = this.a, p = (n: string, e?: Ev, vol = 1, rate = 1) => { const o = e && e.x !== undefined ? { x: e.x, y: e.y, vol, rate } : { vol, rate }; if (BELLS.has(n)) a.bell(n, o); else a.play(n, o); };
    let fell = 0, struck = 0; for (const e of evs) if (!this.tolls.event(e, s) && !this.boss.event(e, s) && !this.late.event(e, s)) switch (e.t) {
      case "fire": this.gun.fire(e, s); if (s.t < this.odell) a.tone({ f0: note(this.run++ % 10) * 0.5, dur: 0.12, vol: 0.12, type: "triangle" }); break;
      case "allyfire": p("nailer", e, 0.5); break; case "reload": break; case "swap": this.gun.swap(s); break;
      case "step": p(`step_${this.floor(s, e.x!, e.y!)}_${e.n === 2 ? "hard" : "soft"}`, e, e.n === 2 ? 0.55 : 0.3); break;
      case "dash": p("dash"); if (this.lord) this.regalia(0.16, false); break; case "dashready": p("dashready", undefined, 0.35); break; case "bellready": p("dashready", undefined, 0.6, 0.75); break;
      case "hit": if (e.k === "blade") { const w = s.weapon?.kind; if (w === "spray") break; if (s.shots.some((q) => q.k === "roll" && (q.x - e.x!) ** 2 + (q.y - e.y!) ** 2 < 2.5)) p("pins", e, 0.85); if (w === "tune") { p("hitwet", e, 0.22, 1.3); break; } } if (e.k === "shot" || e.k === "blade" || e.k === "volt" || e.k === "flame") { const big = (e.n ?? 0) > 30; this.gun.hit(e, s); if (big && !struck++) a.tone({ f0: 230, f1: 70, dur: 0.08, vol: 0.11, x: e.x, y: e.y }); } break; case "clank": p("metal", e, 0.5); break; case "wall": if (e.k === "spray") break; if (e.k === "spike") { p("spikestuck", e); break; } if (e.k === "roll") { p("hitdry", e, 1, 0.55); p("metal", e, 0.35, 0.6); break; } p("hitdry", e, 0.3); break; case "bounce": p("sawbounce", e, 0.5); break;
      case "kill": if (e.k === "nest") p("nestdie", e); else if (e.k === "blister") p("blister", e); else p("fall", e, 0.5);
        { // quick kills climb a scale. Many in one moment roll out as a run instead of one lump
          const b = e as Ev & { p?: number }; if (s.t - this.chainAt > 1.1) this.chain = 0; this.chainAt = s.t; const i = Math.min(14, this.chain++); if (i > 0 && fell < 6) a.tone({ f0: note(i), dur: 0.16 + i * 0.008, vol: 0.075 + i * 0.006, type: "triangle", delay: fell * 0.045 }); if ((b.p ?? 0) > 1.9 && fell < 3) p("fall", { ...e, t: "land" }, 0.7, 0.75); fell++; }
        break;
      case "takedown": p("takedown", e); a.tone({ f0: 180, f1: 45, dur: 0.16, vol: 0.55 }); a.gust({ f0: 5200, f1: 700, dur: 0.12, vol: 0.3 }); a.duck(0.35, 0.12); break; case "blast": { const d = Math.hypot(e.x! - s.x, e.y! - s.y); p(d > 16 ? "blast_far" : "blast", e); a.duck(0.6, 0.4); if (s.t - this.lately > 0.12) { this.lately = s.t; const big = e.k === "drum" || e.k === "car"; a.tone({ f0: big ? 110 : 130, f1: 27, dur: big ? 0.75 : 0.45, vol: big ? 0.95 : 0.7, x: e.x, y: e.y, far: 60 }); a.gust({ f0: 1500, f1: 90, dur: big ? 1.3 : 0.8, vol: big ? 0.6 : 0.4, delay: 0.05, x: e.x, y: e.y, far: 60 }); if (d < 9) { p("hitdry", e, 0.5, 0.7); a.play("metal", { x: e.x, y: e.y, vol: 0.3, rate: 0.7, delay: 0.5 }); } } break; }
      case "thud": p("hitdry", e, 1, 0.62); if (e.n) p("hitwet", e, 0.6, 0.7); a.tone({ f0: 210, f1: 58, dur: 0.13, vol: 0.6, x: e.x, y: e.y }); break; case "swell": a.gust({ f0: 700, f1: 2600, dur: e.n ?? 0.5, vol: 0.3 }); break;
      case "burst": p("flareburst", e); break; case "acid": p("acid", e); break; case "crash": p("cranedrop", e); a.duck(0.5, 0.4); a.tone({ f0: 95, f1: 26, dur: 0.6, vol: 0.9, x: e.x, y: e.y, far: 50 }); break; case "cranecut": p("cranechain", e); break; case "breach": p("cranedrop", e, 0.8, 1.25); p("hitdry", e, 0.8, 0.6); break; case "kick": p("metal", e, 1, 0.7); a.tone({ f0: 160, f1: 60, dur: 0.12, vol: 0.4 }); break; case "clunk": p("metal", e, 0.5, 0.8); break; case "zap": p("zap", e, 0.6); break; case "arc": break; case "bolt": p("zap", e); break; case "cabledead": p("powerdown", e); break;
      case "alarm": p("alarmstart", e); break; case "horn": p("tramhorn", e); break; case "strike": p("strike", e, 0.7); break; // every kind of attack is heard coming, the heavier the louder
      case "wind": if (e.k === "spiker") { const i = Math.floor((e.n ?? 0) * 9); if (i > this.key) { if (i >= 9) p("spikeready", undefined, 0.8); else a.play("spiketick", { vol: 0.35 + i * 0.05, rate: 0.85 + i * 0.07 }); } this.key = i; break; } if (e.k) this.foe.wind(e, s); break;
      case "telegraph": p("chargewarn", e, 0.6, 1.25); break; case "notice": this.foe.notice(e, s); break; case "dodge": p("dash", undefined, 0.45, 1.4); break; case "whoosh": p("flareburst", e); break; case "allydown": p("playerdown", e, 0.6); break; case "tramgone": case "missed": p("uideny"); break;
      case "ring": { const n = BELL[e.k!]; if (n) a.bell(n, { x: e.x, y: e.y }); p("bellland", e, 0.6); a.duck(0.25, 0.2); break; } case "bellend": p("lastring", e, 0.8); break; case "clang": p("metal", e, 1); break; case "throw": p("bellthrow", e, 0.6); a.gust({ f0: 700, f1: 2600, dur: 0.22, vol: 0.2, attack: 0.08 }); break; case "break": p("bellbreak", e); break;
      case "bigring": a.bell("bigbell", { x: e.x, y: e.y }); break; case "stilled": p("lastring", e); break;
      case "scream": p("crier", e); break; case "spit": p("gob", e); break; case "echo": p("echo", e); break; case "raise": p("mender", e); break; case "nest": p("nestpulse", e, 0.7); break;
      case "boss": p(`${["sexton", "haulback", "lamplighter", "choir"].includes(e.k!) ? e.k : "sexton"}_roar`, undefined, 1); a.music("boss"); break; case "slam": p("bosshit", e); break; case "chargewarn": p("chargewarn", e); break; case "stagger": p("metal", e); break; case "song": p("choir_roar", e, 0.6); break; case "bossdown": p("fall", e); p("peal_full"); a.music("zone"); break; case "charge": p("haulback_roar", e, 0.6); break;
      case "snuff": p("powerdown", e, 0.5); break; case "relight": p("breaker", e, 0.4); break;
      case "gadget": p(e.k === "mine" ? "minearm" : e.k!, e); break; case "caltrops": break;
      case "holdstart": a.bell("bigbell", { x: e.x, y: e.y, vol: 0.7 }); break; case "holdon": p("uiconfirm", undefined, 0.5); break; case "holdoff": p("uideny", undefined, 0.7); break; case "holdmove": p("trambell", e); break; case "holdhorn": p("tramhorn", e); a.duck(0.4, 0.4); break;
      case "lampon": p("breaker", e); p("powerup", undefined, 0.6); break; case "lampflare": p("flareburst", e, 0.4, 1.3); break; case "lampweak": p("zap", e, 0.4); break; case "lampout": p("powerdown", e); break; case "lampsall": p("powerup"); break;
      case "cartgo": p("cranechain", e, 0.7); break; case "squeak": p("cranechain", e, 0.12, 1.7); break; case "cartjam": p("metal", e); break; case "cartbroke": p("bellbreak", e, 0.8); break; case "cartfixed": p("uiconfirm"); break; case "carthome": p("objective"); break;
      case "pitclang": p("bellbreak", e, 0.6, 0.7); break; case "pitopen": p("cranedrop", e); a.duck(0.5, 0.4); break; case "pitdrop": if (e.n) { p("blast_far", e, Math.min(1, 0.4 + e.n * 0.04)); a.tone({ f0: 140, f1: 30, dur: 0.9, vol: 0.5, x: e.x, y: e.y, far: 50 }); } break; case "pitready": p("metal", e, 0.5); break;
      case "creak": p("step_wood_hard", undefined, 1, 0.6); break; case "woke": p("groan", undefined, 1); break; case "keepsake": p("find"); break; case "quietend": if (e.n) p("levelup"); break;
      case "work": break; case "breaker": p("breaker", e); p("powerup"); break; case "poweron": p("powerup"); break; case "vault": case "side": case "cellhome": case "nestdown": p("objective"); break; case "found": p("rally", e); break; case "safe": p("objective"); break;
      case "jobdone": p("jobdone"); break; case "jobfail": p("uideny"); break; case "cache": p("cacheopen", e); break; case "pickup": p(e.k === "bronze" ? "pk_bronze" : e.k === "meds" ? "pk_meds" : e.k === "find" ? "find" : "pk_scrap", undefined, 0.8); break;
      case "calltram": p("trambell"); break; case "tram": p("tramarrive", e); break; case "stir": p(`stir_${e.n}`); break; case "event": p("objective", undefined, 0.7); break; case "landed": p("cranedrop", e, 0.6); break; case "traded": p("buy"); break;
      case "peal": p(e.r === 50 ? "peal_full" : e.r === 25 ? "peal_chorus" : "peal_ring"); if (this.lord) this.regalia(0.3, true); break; case "draft": p("levelup"); break; case "picked": p("find"); break; case "chime": p("chime"); break;
      case "heal": if (e.n! > 8) p("medkit", undefined, 0.7); break; case "hurt": p("hurt"); break; case "secondwind": case "laststand": p("rally"); break; case "down": p("playerdown"); break; case "carry": p("pickup"); break; case "dropcell": p("metal", undefined, 0.6); break;
      case "toll": this.toll(e, s); break; case "tollend": this.odell = 0; p("lastring", undefined, 0.5); break;
      case "horde": { // a roar a long way off, then drums that close in until they arrive
        const n = Math.min(12, e.n ?? 5), d = Math.max(1, Math.hypot(e.x! - s.x, e.y! - s.y)), at = { x: s.x + ((e.x! - s.x) / d) * 12, y: s.y + ((e.y! - s.y) / d) * 12 }; a.wake(); a.gust({ f0: 180, f1: 620, dur: 2.6, vol: 0.75, attack: 0.9, ...at }); a.play("wn_horde", { pan: Math.max(-0.7, Math.min(0.7, (at.x - s.x) / 11)), wet: 0.4, vol: 1.7 }); a.play("crier", { ...at, vol: 0.3, rate: 0.55 }); a.play("haulback_roar", { ...at, vol: 0.35, rate: 0.7, delay: 0.3 }); this.drumT = 0; this.drums = s.t + n; this.drumFrom = s.t; this.drumAt = at; break; }
      case "hordein": this.drums = 0; a.wake(); a.duck(0.4, 0.3); a.tone({ f0: 90, f1: 28, dur: 0.9, vol: 0.9 }); p("rush", e, 1, 0.7); p("groan", e, 1, 0.75); break;
      case "cart": a.tone({ f0: 120, f1: 44, dur: 0.24, vol: 0.6, delay: 0.32, x: e.x, y: e.y }); a.play("metal", { x: e.x, y: e.y, vol: 0.8, rate: 0.65, delay: 0.32 }); break; case "lull": this.drums = 0; a.breathe(8); if (!a.score) a.bell("terminusbell", { vol: 0.35, rate: 0.75, delay: 0.5 }); break;
      case "junk": p(`pk_${PARTS[e.k as PartId]?.tier ?? "plain"}`); break; case "gotgun": p("pk_gun"); break; case "took": p("pk_gun", undefined, 0.8, 1.1); a.tone({ f0: note(5), dur: 0.16, vol: 0.16 }); a.tone({ f0: note(9), dur: 0.26, vol: 0.16, delay: 0.07 }); break; case "bagfull": p("uideny"); break;
      case "bench": p("bn_open"); break; case "benchend": case "bagend": case "dealend": p("bn_close", undefined, 0.8); break; case "pried": p("bn_pry"); break; case "bag": p("uiopen"); break; case "putdown": p("pk_scrap", undefined, 0.8, 0.8); break; case "scrapped": p("bn_scrap"); break; case "weld": p("bn_weld"); if (e.n) a.play("bn_made", { delay: 0.62 }); else a.play("pk_good", { delay: 0.66 }); break; case "apart": p("bn_apart"); break;
      case "pop": a.tone({ f0: 150, f1: 42, dur: 0.16, vol: e.k === "pop" ? 0.22 : 0.42, x: e.x, y: e.y, far: 26 }); a.gust({ f0: 2600, f1: 500, dur: 0.12, vol: e.k === "pop" ? 0.12 : 0.26 }); break; case "frost": if (e.r === 0.7) p("freeze", e); a.gust({ f0: 8000, f1: 5200, dur: 0.22, vol: (e.r ?? 1) > 2 ? 0.3 : 0.12 }); break; case "clock": p("metal", e, 0.4, 1.8); break; case "gust": a.gust({ f0: 900, f1: 260, dur: 0.35, vol: 0.4 }); break; case "leaddown": p("dashready", undefined, 0.8, 0.8); a.tone({ f0: note(0), dur: 0.5, vol: 0.25 }); break; case "tollready": p("dashready", undefined, 0.9, 0.8); a.tone({ f0: note(2), dur: 0.9, vol: 0.2 }); a.tone({ f0: note(6), dur: 0.9, vol: 0.16, delay: 0.12 }); break; case "deal": p("cacheopen", undefined, 0.6); break;
      case "trick": { const up = Math.min(4, Math.floor((e.n ?? 50) / 60)); for (let i = 0; i < 4; i++) a.tone({ f0: note(3 + up + i * 2), dur: 0.3 + i * 0.06, vol: 0.16, type: "triangle", delay: 0.06 + i * 0.065 }); a.play("dashready", { vol: 0.5, rate: 1.2, delay: 0.3 }); break; }
      case "shatter": if (e.k === "ice") { p("iceshatter", e); a.tone({ f0: 190, f1: 60, dur: 0.12, vol: 0.3, x: e.x, y: e.y }); break; } p("bellbreak", e, 1, 0.9); p("glass", e, 0.9); a.play("glass", { x: e.x, y: e.y, vol: 0.5, rate: 1.35, delay: 0.09 }); a.bell("handbell", { x: e.x, y: e.y, vol: 0.8, rate: 1.25 }); a.duck(0.45, 0.3); a.tone({ f0: 1175, f1: 1150, dur: 1.4, vol: 0.2, x: e.x, y: e.y, far: 50 }); a.tone({ f0: 1760, f1: 1730, dur: 0.9, vol: 0.11, x: e.x, y: e.y, far: 50 }); a.tone({ f0: 150, f1: 40, dur: 0.35, vol: 0.6, x: e.x, y: e.y, far: 50 }); break;
      case "encore": a.duck(0.4, 0.5); for (let i = 0; i < 5; i++) a.tone({ f0: note(2 + i * 2), dur: 0.5 + i * 0.1, vol: 0.17, type: "triangle", delay: 0.1 + i * 0.09 }); a.play("chime", { vol: 0.8, delay: 0.15 }); a.play("dashready", { vol: 0.6, rate: 0.75, delay: 0.6 }); break;
      case "doors": this.doorN = e.n ?? 0; if (this.doorT <= 0) this.doorT = 0.01; break;
      case "lastthing": a.play("find", { vol: 0.6 }); for (let i = 0; i < 3; i++) a.tone({ f0: note(8 + i * 2), dur: 0.7, vol: 0.09, delay: 0.15 + i * 0.12 }); break; case "lastopen": p("cacheopen", e); p("find", undefined, 0.9); break; case "lastgone": a.tone({ f0: note(5), f1: note(1), dur: 0.7, vol: 0.12, type: "triangle" }); break;
      case "tripped": p("powerdown", e); p("zap", e, 0.5); break;
      case "quietpack": { const at = { x: e.x, y: e.y }; a.play("groan", { ...at, vol: 0.6, rate: 0.72 }); for (let i = 0; i < 5; i++) a.gust({ f0: 520, f1: 260, dur: 0.24, vol: 0.2 - i * 0.02, attack: 0.07, delay: 0.25 + i * 0.3, ...at, far: 40 }); break; }
      case "reloaded": a.tone({ f0: 320, f1: 190, dur: 0.05, vol: 0.16, type: "triangle" }); break; case "dryfire": this.gun.dry(s); break;
      // what had no sound of its own before
      case "aboard": p("door"); a.bell("trambell", { vol: 0.9, delay: 0.25 }); break; case "either": p("pk_plain", e, 0.8); a.tone({ f0: note(5), dur: 0.3, vol: 0.12, type: "triangle", delay: 0.1 }); a.tone({ f0: note(6), dur: 0.3, vol: 0.12, type: "triangle", delay: 0.22 }); break; case "shut": p("bn_scrap", e, 0.5, 0.8); break;
      case "stowed": p("pk_plain", undefined, 0.7); break; case "senthome": p("uiconfirm"); break; case "spotted": p("rally", undefined, 0.45, 1.3); break; case "rejoin": p("dash", e, 0.4, 1.2); break; case "matedown": p("playerdown", e, 0.7); break; case "matebell": p("bellthrow", e, 0.7); break;
      case "lucky": a.play("wl_dice", { x: e.x, y: e.y, vol: 0.8 }); a.tone({ f0: note(9), dur: 0.2, vol: 0.12, type: "triangle", x: e.x, y: e.y }); break; case "lifted": a.play("wl_balloon", { x: e.x, y: e.y, vol: 0.8 }); break; case "partburst": a.play(`wl_${e.k}`, { x: e.x, y: e.y, vol: 1.5, rate: 0.85 }); a.tone({ f0: 150, f1: 42, dur: 0.22, vol: 0.45, x: e.x, y: e.y }); break;
      case "wave": p("al_drifter", e, 0.8, 0.85); break; case "drill": p("breaker", e, 0.8); break; case "gasend": p("powerdown", e, 0.35, 1.4); break; case "spent": p("uideny", undefined, 0.8); break; case "fling": p("bellthrow", e, 0.9, 0.7); break;
      case "bellhurt": p("metal", e, 0.8, 0.55); a.tone({ f0: 98, f1: 92, dur: 0.6, vol: 0.2, x: e.x, y: e.y }); break; case "caverest": p("objective", undefined, 0.6); break; case "fellapart": p("bn_apart"); p("metal", undefined, 0.6, 0.8); break; case "play": if (e.k?.endsWith("boss")) p("uideny", undefined, 0.6); else p("uiconfirm", undefined, 0.7); break;
      case "nearmiss": p("bellthrow", e, 0.8, 1.3); break; case "rush": p("wn_behind", e, 0.9, 0.85); p("al_skitter", e, 0.7, 0.8); break;
      // the odd guns
      case "slamwall": p("hitdry", e, 0.8, 0.75); a.tone({ f0: 160, f1: 52, dur: 0.12, vol: 0.32, x: e.x, y: e.y }); break; case "guard": p("metal", e, 0.7, 1.25); a.tone({ f0: 240, f1: 120, dur: 0.07, vol: 0.25 }); break;
      case "wire": p("wiretwang", e, 0.45, 1.2); break; case "wirehit": p("wiretwang", e, 0.95); break; case "wireend": p("wiretwang", e, 0.35, 1.7); break;
      case "sentry": p("treadle", e); break; case "stitch": p("stitch", e, 0.75); break; case "sentryend": p("metal", e, e.n ? 1 : 0.6, 0.75); break;
      case "hook": if (s.foes.some((f) => f.reel > 0)) { p("hitwet", { ...e, x: e.a, y: e.r }, 0.9, 0.8); a.play("reel", { vol: 0.8, delay: 0.08 }); } break; case "reel": if (e.n) p("hitdry", e, 0.8, 0.7); break;
      case "tarred": p("tarplop", e); break; case "peck": p("peck", e, 0.8); break; case "birdend": p("metal", e, 0.2, 1.9); break; case "wet": case "sweep": case "bash": case "tune": case "tarend": break;
      default: streetSound(e, p);
    }
  }
  /** the bell of the waiting tram: seconds to the next stroke, and how much has been earned by staying */ private doorT = 0; private doorN = 0; private drums = 0; private drumT = 0; private drumFrom = 0; private drumAt = { x: 0, y: 0 };
  /** the sound of each Ringer's great move */
  private toll(e: Ev, s: Sim) {
    const a = this.a, at = { x: e.x, y: e.y }; a.duck(0.7, 0.6); a.wake();
    if (e.k === "wren") { a.gust({ f0: 300, f1: 3600, dur: 0.8, vol: 0.6, attack: 0.5 }); a.tone({ f0: 620, f1: 150, dur: 0.7, vol: 0.2 }); a.play("smoke", { ...at, vol: 0.8 }); return; }
    a.tone({ f0: 130, f1: 26, dur: 1, vol: 1 }); if (e.k === "odell") { this.odell = s.t + 7; this.run = 0; [0, 3, 5].forEach((n, i) => a.tone({ f0: note(n) * 0.5, dur: 1, vol: 0.24, type: "sawtooth", delay: i * 0.012, attack: 0.02 })); a.play("tramhorn", { vol: 0.3, rate: 1.5 }); a.play("rally", { vol: 0.8 }); }
    else if (e.k === "ash") { a.play("flareburst", { ...at, vol: 1, rate: 0.75 }); a.play("firebomb", { ...at, vol: 1, rate: 0.8 }); a.gust({ f0: 500, f1: 2400, dur: 1.1, vol: 0.8, attack: 0.15 }); }
    else { a.bell("bigbell", { vol: 1, rate: 0.9 }); a.bell("handbell", { vol: 0.7, rate: 0.6 }); a.tone({ f0: 98, dur: 2.6, vol: 0.4 }); a.gust({ f0: 1800, f1: 110, dur: 1.2, vol: 0.5, delay: 0.04 }); }
  }
  /** the moment time slows: everything drops away under one falling note */
  drop() { const a = this.a; a.duck(0.75, 0.35); a.tone({ f0: 150, f1: 29, dur: 0.85, vol: 1 }); a.gust({ f0: 3200, f1: 120, dur: 0.6, vol: 0.35 }); }
  /** loops follow whatever is still going */
  frame(s: Sim, dt: number) {
    this.tolls.frame(s); this.late.frame(s, dt); this.boss.frame(s, dt); const a = this.a; a.score?.frame?.(s, dt); a.listener(s.x, s.y); a.setStir(s.stir); a.setHidden(!!s.zone.room[s.cell(s.x, s.y)]); a.setHurt(s.hp < s.maxHp * 0.28 && s.hp > 0 && !s.over);
    this.stomp -= dt; if (this.stomp < 0 && !s.over) for (const f of s.foes) if ((f.d.boss || f.k === "marked") && f.st > 0 && f.stun <= 0) { const v = f.vx * f.vx + f.vy * f.vy; if (v > 0.4) { a.play("sexton_step", { x: f.x, y: f.y, vol: 0.75, rate: f.d.boss ? 1 : 1.25 }); this.stomp = Math.max(0.24, Math.min(0.7, 1.5 / Math.sqrt(v))); break; } }
    this.left -= dt; this.gun.frame(s); this.foe.frame(s, dt); this.street.frame(s, dt);
    if (s.t < this.drums && !s.over) { this.drumT -= dt; if (this.drumT <= 0) { const k = 1 - (this.drums - s.t) / Math.max(0.5, this.drums - this.drumFrom), q = this.drumAt; a.tone({ f0: 84, f1: 40, dur: 0.3, vol: 0.3 + 0.5 * k, ...q }); a.tone({ f0: 84, f1: 44, dur: 0.22, vol: 0.18 + 0.35 * k, delay: 0.17, ...q }); this.drumT = 0.95 - 0.42 * k; } }
    // the driver rings for you, quicker and quicker the longer you stay
    if (s.tramHere && s.doorBonus > 0 && !s.over) { this.doorT -= dt; if (this.doorT <= 0) { const k = Math.min(1, Math.max(this.doorN / 100, s.doorBonus) * 1.6); a.bell("trambell", { x: s.zone.exit.x, y: s.zone.exit.y, vol: 0.45 + 0.35 * k, rate: 1 + 0.12 * k }); this.doorT = 1.5 - 1.15 * k; } } else this.doorT = 0;
    // the drums: how many are on you, and silence once you have shaken them
    this.huntT -= dt; if (this.huntT <= 0) { this.huntT = 0.3; let n = 0, on = false; if (!s.over && !s.held) for (const f of s.foes) if ((f.st === St.hunt || f.st === St.wind) && f.stun <= 0) { const d2 = (f.x - s.x) ** 2 + (f.y - s.y) ** 2; if (d2 < 196) n += (f.d.boss ? 6 : f.k === "slab" || f.k === "marked" ? 2 : 1) * (d2 < 64 ? 1 : 0.6); if (d2 < 30) on = true; } a.setHunt(Math.max(s.t < this.drums ? 0.5 : 0, Math.min(1, n / 14)), !on && n < 3 && s.mag <= 1 && s.quietT > 2.5 && s.t >= this.drums); }
    // the tread of a crowd that is after you: you feel its size before you count it
    this.rumT -= dt; if (this.rumT <= 0) { this.rumT = 0.25; let n = 0, sx = 0; if (!s.over && !s.draft) for (const f of s.foes) if (f.st > 1 && f.stun <= 0 && f.vx * f.vx + f.vy * f.vy > 0.6) { const d2 = (f.x - s.x) ** 2 + (f.y - s.y) ** 2; if (d2 < 420) { const w = 1 - d2 / 420; n += w; sx += w * (f.x - s.x); } } const v = Math.min(1, Math.max(0, (n - 7) / 48)); a.rumble(v * 0.8, n ? sx / n / 12 : 0); }
    if (this.left > 0) return; this.left = 0.12; const want = new Map<string, () => void>(), L = (n: string, id: string, x: number, y: number, vol: number) => want.set(id, () => a.loop(n, id, { x, y, vol })), near = (x: number, y: number, r: number) => (x - s.x) ** 2 + (y - s.y) ** 2 < r * r;
    s.bells.forEach((b) => (b.b === "siren" || !a.score?.rings?.(b.b)) && L(b.b === "musicbox" ? "musicbox" : b.b === "siren" ? "siren" : "bellring", "z:b" + b.x.toFixed(1) + b.y.toFixed(1), b.x, b.y, 0.8)); let f = 0, bd = 400; let fr = null as null | { x: number; y: number }; for (const q of s.fires) { f++; const d = (q.x - s.x) ** 2 + (q.y - s.y) ** 2; if (d < bd) { bd = d; fr = q; } } if (fr) L("fire", "z:fire", fr.x, fr.y, Math.min(0.9, 0.4 + f * 0.08)); if (this.gun.burning) L("burner", "z:burn", s.x, s.y, 1.1);
    for (const h of s.haz) { if (h.k === "car" && h.st === 1) L("caralarm", "z:h" + h.i, h.x, h.y, 0.6); if (h.k === "hydrant" && h.st === 1 && h.t < 11) L("gas", "z:h" + h.i, h.x, h.y, 0.45); if (h.k === "gas" && h.st === 1) L("gas", "z:h" + h.i, h.x, h.y, 0.8); if (h.k === "cable" && h.st === 0 && near(h.x, h.y, 11)) L("cable", "z:h" + h.i, h.x, h.y, 0.4); }
    for (const q of s.sites) { if (q.k === "vault" && q.on && !q.done && q.foe < 1) L("drill", "z:vault", q.x, q.y, 0.8); if (q.k === "bigbell" && !q.done) L("bigbellring", "z:big", q.x, q.y, 0.9); } { let ball: { x: number; y: number } | null = null, wet = false, cold = false; for (const q of s.shots) if (q.k === "roll") ball ??= q; else if (q.k === "spray") { if (q.w === "hose") wet = true; else cold = true; } if (wet) L("hosejet", "z:hose", s.x, s.y, 0.85); if (cold) L("icespray", "z:ice", s.x, s.y, 1.35); if (ball) L("ballroll", "z:ball", ball.x, ball.y, 0.9); if (s.arm.tuneT < 0.4) L("shellac", "z:shellac", s.x, s.y, 0.65 + 0.65 * s.arm.tune); // the odd guns that run on
      this.chat -= 0.12; if (s.birds.length && this.chat <= 0) { const b = s.birds[Math.floor(Math.random() * s.birds.length)]; a.play("chirp", { x: b.x, y: b.y, vol: 0.55, rate: 0.9 + Math.random() * 0.3 }); this.chat = 0.35 + Math.random() * 0.8; } }
    streetLoops(s, L); s.trams.forEach((q, i) => L("trampass", "z:t" + i, q.x, q.y, 1)); if (s.tramHere) L("tramidle", "z:tram", s.zone.exit.x, s.zone.exit.y, 0.7); if (s.hp < s.maxHp * 0.28 && !s.over) L("heartbeat", "z:heart", s.x, s.y, 0.8);
    const key = [...want.keys()].sort().join(); if (key !== this.last) { for (const id of this.last.split(",")) if (id && !want.has(id)) a.stopLoop(id, 0.25); this.last = key; } for (const g of want.values()) g();
  }
  /** what Lord gear adds: a stir of its own air and, when it is a great moment, its chord */
  private regalia(vol: number, chord: boolean) { const q = LORD[this.lord]; if (!q) return; const a = this.a; a.gust({ f0: q[0], f1: q[1], dur: 0.32, vol, wet: 0.4 }); if (chord) q[2].forEach((n, i) => a.tone({ f0: 293.66 * 2 ** (n / 12), dur: 1.1 - i * 0.1, vol: q[3] === "sawtooth" ? 0.035 : 0.075, type: q[3], delay: 0.12 + i * 0.07, attack: 0.02, wet: 0.6 })); }
  /** another thing is chosen to go off */
  pick() { this.a.tone({ f0: 740, f1: 620, dur: 0.045, vol: 0.07, type: "triangle" }); }
  /** a press that could not work */
  deny() { this.a.play("uideny", { vol: 0.45 }); }
  /** quiet while the game stands still. The loops start again with the next frame */
  hush() { this.a.rumble(0); this.rumT = 0; this.a.stopLoops("", 0.2); this.last = ""; this.left = 0; this.foe.stop(); this.gun.stop(); }
  end() { this.a.freeHunt(); this.a.rumble(0); this.a.wake(); this.a.stopLoops("", 0.4); this.last = ""; this.a.setHidden(false); this.a.setHurt(false); this.foe.stop(); this.gun.stop(); this.a.shelter(false); this.a.wall = null; }
}
