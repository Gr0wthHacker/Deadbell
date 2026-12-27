/** Which sound each thing in the zone makes. */
import { St, type Ev, type Sim } from "../core/sim";
import type { GameAudio } from "../audio/audio";
import { S } from "../core/gen/zone";
import { streetLoops, streetSound } from "./eventsui";

const BELL: Record<string, string> = { hand: "handbell", tin: "tinalarm", musicbox: "", siren: "", flare: "flarebell" };
/** weight under each shot: pitch it starts and ends at, length, level */
const THUD: Record<string, [number, number, number, number]> = { nailer: [190, 90, 0.05, 0.1], repeater: [170, 62, 0.09, 0.26], scattergun: [150, 38, 0.24, 0.7], thumper: [120, 34, 0.3, 0.75], crossbow: [210, 90, 0.06, 0.16], sawcaster: [140, 60, 0.12, 0.3], arcrod: [90, 48, 0.14, 0.3] };
/** five notes that always fit together, so a run of kills climbs like a tune */
const STEP = [0, 2, 4, 7, 9];
const note = (i: number) => 392 * 2 ** ((STEP[i % 5] + 12 * Math.floor(i / 5)) / 12);
export class Sounds {
  private chain = 0; private chainAt = -9; private lately = -9; private run = 0; private odell = 0; private rumT = 0;
  private huntT = 0; private groan = 2; private stomp = 0; private left = 0; private last = "";
  constructor(private a: GameAudio) {}
  start(s: Sim) { const r = s.cfg.spec; this.a.stopLoops(); this.a.ambience(r.biome, r.rules.includes("downpour") ? "rain" : r.rules.includes("whiteout") ? "blizzard" : r.rules.includes("spores") ? "spores" : ""); this.a.music(r.job === "boss" ? "boss" : "zone"); this.a.setStir(0); this.a.wake(); }
  private floor(s: Sim, x: number, y: number) { const k = s.zone.surf[s.cell(x, y)]; return k === S.grass || k === S.dirt ? "grass" : k === S.wood ? "wood" : k === S.gravel ? "gravel" : k === S.tile ? "tile" : "stone"; }
  events(evs: Ev[], s: Sim) {
    const a = this.a, p = (n: string, e?: Ev, vol = 1, rate = 1) => a.play(n, e && e.x !== undefined ? { x: e.x, y: e.y, vol, rate } : { vol, rate });
    let fell = 0, struck = 0; for (const e of evs) switch (e.t) {
      case "fire": { const q = THUD[e.k!]; if (q) a.tone({ f0: q[0], f1: q[1], dur: q[2], vol: q[3] }); if (e.k === "scattergun" || e.k === "thumper") { a.duck(0.22, 0.08); a.gust({ f0: 2600, f1: 240, dur: 0.34, vol: 0.3 }); } if (s.t < this.odell) a.tone({ f0: note(this.run++ % 10) * 0.5, dur: 0.12, vol: 0.12, type: "triangle" }); } if (e.k !== "burner") p(e.k!, e); else a.play("burner", { x: e.x, y: e.y, vol: 0.5 }); break;
      case "allyfire": p("nailer", e, 0.5); break; case "reload": p("reload", undefined, 0.7); break; case "swap": p("reload", undefined, 0.5, 1.3); break;
      case "step": p(`step_${this.floor(s, e.x!, e.y!)}_${e.n === 2 ? "hard" : "soft"}`, e, e.n === 2 ? 0.55 : 0.3); break;
      case "dash": p("dash"); break; case "dashready": p("dashready", undefined, 0.35); break; case "bellready": p("dashready", undefined, 0.6, 0.75); break;
      case "hit": if (e.k === "shot" || e.k === "blade") { const big = (e.n ?? 0) > 30; p("hitwet", e, big ? 0.8 : 0.5, big ? 0.82 : 1); if (big && !struck++) a.tone({ f0: 230, f1: 70, dur: 0.08, vol: 0.3, x: e.x, y: e.y }); } break; case "clank": p("metal", e, 0.5); break; case "wall": p("hitdry", e, 0.3); break; case "bounce": p("sawbounce", e, 0.5); break;
      case "kill": if (e.k === "nest") p("nestdie", e); else if (e.k === "blister") p("blister", e); else p("fall", e, 0.5);
        { // quick kills climb a scale. Many in one moment roll out as a run instead of one lump
          const b = e as Ev & { p?: number }; if (s.t - this.chainAt > 1.1) this.chain = 0; this.chainAt = s.t; const i = Math.min(14, this.chain++); if (i > 0 && fell < 6) a.tone({ f0: note(i), dur: 0.16 + i * 0.008, vol: 0.075 + i * 0.006, type: "triangle", delay: fell * 0.045 }); if ((b.p ?? 0) > 1.9 && fell < 3) p("fall", { ...e, t: "land" }, 0.7, 0.75); fell++; }
        break;
      case "takedown": p("takedown", e); a.tone({ f0: 180, f1: 45, dur: 0.16, vol: 0.55 }); a.gust({ f0: 5200, f1: 700, dur: 0.12, vol: 0.3 }); a.duck(0.35, 0.12); break; case "blast": { const d = Math.hypot(e.x! - s.x, e.y! - s.y); p(d > 16 ? "blast_far" : "blast", e); a.duck(0.6, 0.4); if (s.t - this.lately > 0.12) { this.lately = s.t; const big = e.k === "drum" || e.k === "car"; a.tone({ f0: big ? 110 : 130, f1: 27, dur: big ? 0.75 : 0.45, vol: big ? 0.95 : 0.7, x: e.x, y: e.y, far: 60 }); a.gust({ f0: 1500, f1: 90, dur: big ? 1.3 : 0.8, vol: big ? 0.6 : 0.4, delay: 0.05, x: e.x, y: e.y, far: 60 }); if (d < 9) { p("hitdry", e, 0.5, 0.7); a.play("metal", { x: e.x, y: e.y, vol: 0.3, rate: 0.7, delay: 0.5 }); } } break; }
      case "burst": p("flareburst", e); break; case "acid": p("acid", e); break; case "crash": p("cranedrop", e); a.duck(0.5, 0.4); a.tone({ f0: 95, f1: 26, dur: 0.6, vol: 0.9, x: e.x, y: e.y, far: 50 }); break; case "cranecut": p("cranechain", e); break; case "breach": p("cranedrop", e, 0.8, 1.25); p("hitdry", e, 0.8, 0.6); break; case "kick": p("metal", e, 1, 0.7); a.tone({ f0: 160, f1: 60, dur: 0.12, vol: 0.4 }); break; case "clunk": p("metal", e, 0.5, 0.8); break; case "zap": p("zap", e, 0.6); break; case "arc": break; case "bolt": p("zap", e); break; case "cabledead": p("powerdown", e); break;
      case "alarm": p("alarmstart", e); break; case "horn": p("tramhorn", e); break; case "strike": p("strike", e, 0.7); break; // every kind of attack is heard coming, the heavier the louder
      case "wind": if (e.k === "slab") p("slab", e, 0.8); else if (e.k === "low") p("lowrise", e, 0.8); else if (e.k === "gob") p("groan", e, 0.7, 1.35); else if (e.k === "listener" || e.k === "marked") p("rush", e, 0.8, 0.72); else if (!["sexton", "choir", "lamplighter", "haulback"].includes(e.k!)) p("rush", e, 0.35); break;
      case "telegraph": p("chargewarn", e, 0.6, 1.25); break; case "notice": p("groan", e, 0.6, 1.2); break; case "dodge": p("dash", undefined, 0.45, 1.4); break; case "whoosh": p("flareburst", e); break; case "allydown": p("playerdown", e, 0.6); break; case "tramgone": case "missed": p("uideny"); break;
      case "ring": { const n = BELL[e.k!]; if (n) p(n, e); p("bellland", e, 0.6); a.tone({ f0: 196, f1: 190, dur: 0.9, vol: 0.16, x: e.x, y: e.y }); a.duck(0.25, 0.2); break; } case "bellend": p("lastring", e, 0.8); break; case "clang": p("metal", e, 1); break; case "throw": p("bellthrow", e, 0.6); a.gust({ f0: 700, f1: 2600, dur: 0.22, vol: 0.2, attack: 0.08 }); break; case "break": p("bellbreak", e); break;
      case "bigring": p("bigbell", e); break; case "stilled": p("lastring", e); break;
      case "scream": p("crier", e); break; case "spit": p("gob", e); break; case "echo": p("echo", e); break; case "raise": p("mender", e); break; case "nest": p("nestpulse", e, 0.7); break;
      case "boss": p(`${["sexton", "haulback", "lamplighter", "choir"].includes(e.k!) ? e.k : "sexton"}_roar`, undefined, 1); a.music("boss"); break; case "slam": p("bosshit", e); break; case "chargewarn": p("chargewarn", e); break; case "stagger": p("metal", e); break; case "song": p("choir_roar", e, 0.6); break; case "bossdown": p("fall", e); p("peal_full"); a.music("zone"); break; case "charge": p("haulback_roar", e, 0.6); break;
      case "snuff": p("powerdown", e, 0.5); break; case "relight": p("breaker", e, 0.4); break;
      case "gadget": p(e.k === "mine" ? "minearm" : e.k!, e); break; case "caltrops": break;
      case "holdstart": p("bigbell", e, 0.7); break; case "holdon": p("uiconfirm", undefined, 0.35); break; case "holdoff": p("dry", undefined, 0.6); break; case "holdmove": p("trambell", e); break; case "holdhorn": p("tramhorn", e); a.duck(0.4, 0.4); break;
      case "lampon": p("breaker", e); p("powerup", undefined, 0.6); break; case "lampflare": p("flareburst", e, 0.4, 1.3); break; case "lampweak": p("zap", e, 0.4); break; case "lampout": p("powerdown", e); break; case "lampsall": p("powerup"); break;
      case "cartgo": p("cranechain", e, 0.7); break; case "squeak": p("cranechain", e, 0.12, 1.7); break; case "cartjam": p("metal", e); break; case "cartbroke": p("bellbreak", e, 0.8); break; case "cartfixed": p("uiconfirm"); break; case "carthome": p("objective"); break;
      case "pitclang": p("bellbreak", e, 0.6, 0.7); break; case "pitopen": p("cranedrop", e); a.duck(0.5, 0.4); break; case "pitdrop": if (e.n) { p("blast_far", e, Math.min(1, 0.4 + e.n * 0.04)); a.tone({ f0: 140, f1: 30, dur: 0.9, vol: 0.5, x: e.x, y: e.y, far: 50 }); } break; case "pitready": p("metal", e, 0.5); break;
      case "creak": p("step_wood_hard", undefined, 1, 0.6); break; case "woke": p("groan", undefined, 1); break; case "keepsake": p("find"); break; case "quietend": if (e.n) p("levelup"); break;
      case "work": break; case "breaker": p("breaker", e); p("powerup"); break; case "poweron": p("powerup"); break; case "vault": case "side": case "cellhome": case "nestdown": p("objective"); break; case "found": p("rally", e); break; case "safe": p("objective"); break;
      case "jobdone": p("jobdone"); break; case "jobfail": p("uideny"); break; case "cache": p("cacheopen", e); break; case "pickup": p(e.k === "bronze" ? "pickupbronze" : "pickup", undefined, 0.5); break;
      case "calltram": p("trambell"); break; case "tram": p("tramarrive", e); break; case "stir": p(`stir_${e.n}`); break; case "event": p("objective", undefined, 0.7); break; case "landed": p("cranedrop", e, 0.6); break; case "traded": p("buy"); break;
      case "peal": p(e.r === 50 ? "peal_full" : e.r === 25 ? "peal_chorus" : "peal_ring"); break; case "draft": p("levelup"); break; case "picked": p("find"); break; case "chime": p("chime"); break;
      case "heal": if (e.n! > 8) p("medkit", undefined, 0.7); break; case "hurt": p("hurt"); break; case "secondwind": case "laststand": p("rally"); break; case "down": p("playerdown"); break; case "carry": p("pickup"); break; case "dropcell": p("metal", undefined, 0.6); break;
      case "toll": this.toll(e, s); break; case "tollend": this.odell = 0; p("lastring", undefined, 0.5); break;
      case "horde": { // a roar a long way off, then drums that close in until they arrive
        const n = Math.min(12, e.n ?? 5), d = Math.max(1, Math.hypot(e.x! - s.x, e.y! - s.y)), at = { x: s.x + ((e.x! - s.x) / d) * 12, y: s.y + ((e.y! - s.y) / d) * 12 }; a.wake(); a.gust({ f0: 180, f1: 620, dur: 2.6, vol: 0.75, attack: 0.9, ...at }); a.play("crier", { ...at, vol: 0.35, rate: 0.55 }); a.play("haulback_roar", { ...at, vol: 0.35, rate: 0.7, delay: 0.3 }); this.drumT = 0; this.drums = s.t + n; this.drumFrom = s.t; this.drumAt = at; break; }
      case "hordein": this.drums = 0; a.wake(); a.duck(0.4, 0.3); a.tone({ f0: 90, f1: 28, dur: 0.9, vol: 0.9 }); p("rush", e, 1, 0.7); p("groan", e, 1, 0.75); break;
      case "cart": a.tone({ f0: 120, f1: 44, dur: 0.24, vol: 0.6, delay: 0.32, x: e.x, y: e.y }); a.play("metal", { x: e.x, y: e.y, vol: 0.8, rate: 0.65, delay: 0.32 }); break; case "lull": this.drums = 0; a.breathe(8); a.play("terminusbell", { vol: 0.35, rate: 0.75, delay: 0.5 }); a.tone({ f0: 98, dur: 3.2, vol: 0.28, delay: 0.5, attack: 0.02 }); a.tone({ f0: 147, dur: 2.6, vol: 0.12, delay: 0.52, attack: 0.02 }); break;
      case "junk": p("pickup", undefined, 0.7, 0.8); a.tone({ f0: note(4 + (e.n ?? 1)), dur: 0.18, vol: 0.14, type: "triangle" }); break; case "gotgun": p("cacheopen", undefined, 0.8, 1.2); a.tone({ f0: note(3), dur: 0.2, vol: 0.18 }); a.tone({ f0: note(7), dur: 0.35, vol: 0.18, delay: 0.1 }); break; case "took": p("cacheopen", undefined, 0.6, 1.5); a.tone({ f0: note(5), dur: 0.16, vol: 0.16 }); a.tone({ f0: note(9), dur: 0.26, vol: 0.16, delay: 0.07 }); break; case "bagfull": p("uideny"); break;
      case "bench": p("metal", undefined, 0.5, 0.9); break; case "weld": a.gust({ f0: 7000, f1: 2400, dur: 0.5, vol: 0.45 }); a.gust({ f0: 5000, f1: 6000, dur: 0.25, vol: 0.25, delay: 0.35 }); p("metal", undefined, 0.9, 1.3); for (let i = 0; i < (e.n ? 4 : 2); i++) a.tone({ f0: note(5 + i * 2), dur: 0.35, vol: 0.18, type: "triangle", delay: 0.42 + i * 0.09 }); break; case "apart": p("metal", undefined, 0.8, 0.6); break;
      case "pop": a.tone({ f0: 150, f1: 42, dur: 0.16, vol: e.k === "pop" ? 0.22 : 0.42, x: e.x, y: e.y, far: 26 }); a.gust({ f0: 2600, f1: 500, dur: 0.12, vol: e.k === "pop" ? 0.12 : 0.26 }); break; case "frost": a.gust({ f0: 8000, f1: 5200, dur: 0.22, vol: (e.r ?? 1) > 2 ? 0.3 : 0.12 }); break; case "clock": p("metal", e, 0.4, 1.8); break; case "gust": a.gust({ f0: 900, f1: 260, dur: 0.35, vol: 0.4 }); break; case "leaddown": p("dashready", undefined, 0.8, 0.8); a.tone({ f0: note(0), dur: 0.5, vol: 0.25 }); break; case "tollready": p("dashready", undefined, 0.9, 0.8); a.tone({ f0: note(2), dur: 0.9, vol: 0.2 }); a.tone({ f0: note(6), dur: 0.9, vol: 0.16, delay: 0.12 }); break; case "deal": p("cacheopen", undefined, 0.6); break;
      case "trick": { const up = Math.min(4, Math.floor((e.n ?? 50) / 60)); for (let i = 0; i < 4; i++) a.tone({ f0: note(3 + up + i * 2), dur: 0.3 + i * 0.06, vol: 0.16, type: "triangle", delay: 0.06 + i * 0.065 }); a.play("dashready", { vol: 0.5, rate: 1.2, delay: 0.3 }); break; }
      case "shatter": p("bellbreak", e, 1, 0.9); p("glass", e, 0.9); a.play("glass", { x: e.x, y: e.y, vol: 0.5, rate: 1.35, delay: 0.09 }); p("handbell", e, 0.8, 1.25); a.duck(0.45, 0.3); a.tone({ f0: 1175, f1: 1150, dur: 1.4, vol: 0.2, x: e.x, y: e.y, far: 50 }); a.tone({ f0: 1760, f1: 1730, dur: 0.9, vol: 0.11, x: e.x, y: e.y, far: 50 }); a.tone({ f0: 150, f1: 40, dur: 0.35, vol: 0.6, x: e.x, y: e.y, far: 50 }); break;
      case "encore": a.duck(0.4, 0.5); for (let i = 0; i < 5; i++) a.tone({ f0: note(2 + i * 2), dur: 0.5 + i * 0.1, vol: 0.17, type: "triangle", delay: 0.1 + i * 0.09 }); a.play("chime", { vol: 0.8, delay: 0.15 }); a.play("dashready", { vol: 0.6, rate: 0.75, delay: 0.6 }); break;
      case "doors": this.doorN = e.n ?? 0; if (this.doorT <= 0) this.doorT = 0.01; break;
      case "lastthing": a.play("find", { vol: 0.6 }); for (let i = 0; i < 3; i++) a.tone({ f0: note(8 + i * 2), dur: 0.7, vol: 0.09, delay: 0.15 + i * 0.12 }); break; case "lastopen": p("cacheopen", e); p("find", undefined, 0.9); break; case "lastgone": a.tone({ f0: note(5), f1: note(1), dur: 0.7, vol: 0.12, type: "triangle" }); break;
      case "tripped": p("powerdown", e); p("zap", e, 0.5); break;
      case "quietpack": { const at = { x: e.x, y: e.y }; a.play("groan", { ...at, vol: 0.6, rate: 0.72 }); for (let i = 0; i < 5; i++) a.gust({ f0: 520, f1: 260, dur: 0.24, vol: 0.2 - i * 0.02, attack: 0.07, delay: 0.25 + i * 0.3, ...at, far: 40 }); break; }
      case "reloaded": p("dry", undefined, 0.5, 0.72); a.tone({ f0: 320, f1: 190, dur: 0.05, vol: 0.2, type: "triangle", delay: 0.05 }); break; case "dryfire": p("dry", undefined, 0.6); break;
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
    else { a.play("bigbell", { vol: 1, rate: 0.9 }); a.play("handbell", { vol: 0.7, rate: 0.6 }); a.tone({ f0: 98, dur: 2.6, vol: 0.4 }); a.gust({ f0: 1800, f1: 110, dur: 1.2, vol: 0.5, delay: 0.04 }); }
  }
  /** the moment time slows: everything drops away under one falling note */
  drop() { const a = this.a; a.duck(0.75, 0.35); a.tone({ f0: 150, f1: 29, dur: 0.85, vol: 1 }); a.gust({ f0: 3200, f1: 120, dur: 0.6, vol: 0.35 }); }
  /** loops follow whatever is still going */
  frame(s: Sim, dt: number) {
    const a = this.a; a.listener(s.x, s.y); a.setStir(s.stir); a.setHidden(!!s.zone.room[s.cell(s.x, s.y)]); a.setHurt(s.hp < s.maxHp * 0.28 && s.hp > 0 && !s.over);
    this.stomp -= dt; if (this.stomp < 0 && !s.over) for (const f of s.foes) if ((f.d.boss || f.k === "marked") && f.st > 0 && f.stun <= 0) { const v = f.vx * f.vx + f.vy * f.vy; if (v > 0.4) { a.play("sexton_step", { x: f.x, y: f.y, vol: 0.75, rate: f.d.boss ? 1 : 1.25 }); this.stomp = Math.max(0.24, Math.min(0.7, 1.5 / Math.sqrt(v))); break; } }
    this.left -= dt; this.groan -= dt; if (this.groan < 0) { let near = null as null | { x: number; y: number }, n = 0; for (const f of s.foes) { const d = (f.x - s.x) ** 2 + (f.y - s.y) ** 2; if (d < 200) { n++; if (!near || Math.random() < 1 / n) near = f; } } if (near) a.play("groan", { x: near.x, y: near.y, vol: 0.55, rate: 0.85 + Math.random() * 0.3 }); this.groan = Math.max(0.5, 3.2 - n * 0.08) * (0.6 + Math.random() * 0.8); }
    if (s.t < this.drums && !s.over) { this.drumT -= dt; if (this.drumT <= 0) { const k = 1 - (this.drums - s.t) / Math.max(0.5, this.drums - this.drumFrom), q = this.drumAt; a.tone({ f0: 84, f1: 40, dur: 0.3, vol: 0.3 + 0.5 * k, ...q }); a.tone({ f0: 84, f1: 44, dur: 0.22, vol: 0.18 + 0.35 * k, delay: 0.17, ...q }); this.drumT = 0.95 - 0.42 * k; } }
    // the driver rings for you, quicker and quicker the longer you stay
    if (s.tramHere && s.doorBonus > 0 && !s.over) { this.doorT -= dt; if (this.doorT <= 0) { const k = Math.min(1, Math.max(this.doorN / 100, s.doorBonus) * 1.6); a.play("trambell", { x: s.zone.exit.x, y: s.zone.exit.y, vol: 0.45 + 0.35 * k, rate: 1 + 0.12 * k }); this.doorT = 1.5 - 1.15 * k; } } else this.doorT = 0;
    // the drums: how many are on you, and silence once you have shaken them
    this.huntT -= dt; if (this.huntT <= 0) { this.huntT = 0.3; let n = 0, on = false; if (!s.over && !s.held) for (const f of s.foes) if ((f.st === St.hunt || f.st === St.wind) && f.stun <= 0) { const d2 = (f.x - s.x) ** 2 + (f.y - s.y) ** 2; if (d2 < 196) n += (f.d.boss ? 6 : f.k === "slab" || f.k === "marked" ? 2 : 1) * (d2 < 64 ? 1 : 0.6); if (d2 < 30) on = true; } a.setHunt(Math.max(s.t < this.drums ? 0.5 : 0, Math.min(1, n / 14)), !on && n < 3 && s.mag <= 1 && s.quietT > 2.5 && s.t >= this.drums); }
    // the tread of a crowd that is after you: you feel its size before you count it
    this.rumT -= dt; if (this.rumT <= 0) { this.rumT = 0.25; let n = 0, sx = 0; if (!s.over && !s.draft) for (const f of s.foes) if (f.st > 1 && f.stun <= 0 && f.vx * f.vx + f.vy * f.vy > 0.6) { const d2 = (f.x - s.x) ** 2 + (f.y - s.y) ** 2; if (d2 < 420) { const w = 1 - d2 / 420; n += w; sx += w * (f.x - s.x); } } const v = Math.min(1, Math.max(0, (n - 7) / 48)); a.rumble(v * 0.8, n ? sx / n / 12 : 0); }
    if (this.left > 0) return; this.left = 0.12; const want = new Map<string, () => void>(), L = (n: string, id: string, x: number, y: number, vol: number) => want.set(id, () => a.loop(n, id, { x, y, vol })), near = (x: number, y: number, r: number) => (x - s.x) ** 2 + (y - s.y) ** 2 < r * r;
    s.bells.forEach((b) => L(b.b === "musicbox" ? "musicbox" : b.b === "siren" ? "siren" : "bellring", "z:b" + b.x.toFixed(1) + b.y.toFixed(1), b.x, b.y, 0.8)); let f = 0, bd = 400; let fr = null as null | { x: number; y: number }; for (const q of s.fires) { f++; const d = (q.x - s.x) ** 2 + (q.y - s.y) ** 2; if (d < bd) { bd = d; fr = q; } } if (fr) L("fire", "z:fire", fr.x, fr.y, Math.min(0.9, 0.4 + f * 0.08));
    for (const h of s.haz) { if (h.k === "car" && h.st === 1) L("caralarm", "z:h" + h.i, h.x, h.y, 0.6); if (h.k === "hydrant" && h.st === 1 && h.t < 11) L("gas", "z:h" + h.i, h.x, h.y, 0.45); if (h.k === "gas" && h.st === 1) L("gas", "z:h" + h.i, h.x, h.y, 0.8); if (h.k === "cable" && h.st === 0 && near(h.x, h.y, 11)) L("cable", "z:h" + h.i, h.x, h.y, 0.4); }
    for (const q of s.sites) { if (q.k === "vault" && q.on && !q.done && q.foe < 1) L("drill", "z:vault", q.x, q.y, 0.8); if (q.k === "bigbell" && !q.done) L("bigbellring", "z:big", q.x, q.y, 0.9); } streetLoops(s, L); s.trams.forEach((q, i) => L("trampass", "z:t" + i, q.x, q.y, 1)); if (s.tramHere) L("tramidle", "z:tram", s.zone.exit.x, s.zone.exit.y, 0.7); if (s.hp < s.maxHp * 0.28 && !s.over) L("heartbeat", "z:heart", s.x, s.y, 0.8);
    const key = [...want.keys()].sort().join(); if (key !== this.last) { for (const id of this.last.split(",")) if (id && !want.has(id)) a.stopLoop(id, 0.25); this.last = key; } for (const g of want.values()) g();
  }
  /** another thing is chosen to go off */
  pick() { this.a.tone({ f0: 740, f1: 620, dur: 0.045, vol: 0.07, type: "triangle" }); }
  /** a press that could not work */
  deny() { this.a.play("uideny", { vol: 0.45 }); }
  /** quiet while the game stands still. The loops start again with the next frame */
  hush() { this.a.rumble(0); this.rumT = 0; this.a.stopLoops("", 0.2); this.last = ""; this.left = 0; }
  end() { this.a.freeHunt(); this.a.rumble(0); this.a.wake(); this.a.stopLoops("", 0.4); this.last = ""; this.a.setHidden(false); this.a.setHurt(false); }
}
