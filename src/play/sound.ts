/** Which sound each thing in the zone makes. */
import type { Ev, Sim } from "../core/sim";
import type { GameAudio } from "../audio/audio";
import { S } from "../core/gen/zone";

const BELL: Record<string, string> = { hand: "handbell", tin: "tinalarm", musicbox: "", siren: "", flare: "flarebell" };
export class Sounds {
  private groan = 2; private left = 0; private last = "";
  constructor(private a: GameAudio) {}
  start(s: Sim) { const r = s.cfg.spec; this.a.stopLoops(); this.a.ambience(r.biome, r.rules.includes("downpour") ? "rain" : r.rules.includes("whiteout") ? "blizzard" : r.rules.includes("spores") ? "spores" : ""); this.a.music(r.job === "boss" ? "boss" : "zone"); this.a.setStir(0); }
  private floor(s: Sim, x: number, y: number) { const k = s.zone.surf[s.cell(x, y)]; return k === S.grass || k === S.dirt ? "grass" : k === S.wood ? "wood" : k === S.gravel ? "gravel" : k === S.tile ? "tile" : "stone"; }
  events(evs: Ev[], s: Sim) {
    const a = this.a, p = (n: string, e?: Ev, vol = 1, rate = 1) => a.play(n, e && e.x !== undefined ? { x: e.x, y: e.y, vol, rate } : { vol, rate });
    for (const e of evs) switch (e.t) {
      case "fire": if (e.k !== "burner") p(e.k!, e); else a.play("burner", { x: e.x, y: e.y, vol: 0.5 }); break;
      case "allyfire": p("nailer", e, 0.5); break; case "reload": p("reload", undefined, 0.7); break; case "swap": p("reload", undefined, 0.5, 1.3); break;
      case "step": p(`step_${this.floor(s, e.x!, e.y!)}_${e.n === 2 ? "hard" : "soft"}`, e, e.n === 2 ? 0.55 : 0.3); break;
      case "dash": p("dash"); break; case "dashready": p("dashready", undefined, 0.35); break; case "bellready": p("dashready", undefined, 0.6, 0.75); break;
      case "hit": if (e.k === "shot" || e.k === "blade") p("hitwet", e, 0.5); break; case "clank": p("metal", e, 0.5); break; case "wall": p("hitdry", e, 0.3); break; case "bounce": p("metal", e, 0.4, 1.3); break;
      case "kill": if (e.k === "nest") p("nestdie", e); else if (e.k === "blister") p("blister", e); else p("fall", e, 0.5); break;
      case "takedown": p("takedown", e); break; case "blast": { const d = Math.hypot(e.x! - s.x, e.y! - s.y); p(d > 16 ? "blast_far" : "blast", e); a.duck(0.5, 0.35); break; }
      case "burst": p("flareburst", e); break; case "acid": p("acid", e); break; case "crash": p("cranedrop", e); a.duck(0.5, 0.4); break; case "cranecut": p("cranechain", e); break; case "zap": p("zap", e, 0.6); break; case "arc": break; case "bolt": p("zap", e); break; case "cabledead": p("powerdown", e); break;
      case "alarm": p("alarmstart", e); break; case "horn": p("tramhorn", e); break; case "strike": p("strike", e, 0.7); break; case "wind": if (e.k === "drifter" || e.k === "skitter") p("rush", e, 0.35); break;
      case "ring": { const n = BELL[e.k!]; if (n) p(n, e); break; } case "bellend": p("lastring", e, 0.8); break; case "clang": p("metal", e, 1); break; case "throw": p("bellthrow", e, 0.6); break; case "break": p("bellbreak", e); break;
      case "bigring": p("bigbell", e); break; case "stilled": p("lastring", e); break;
      case "scream": p("crier", e); break; case "spit": p("gob", e); break; case "echo": p("echo", e); break; case "raise": p("mender", e); break; case "nest": p("nestpulse", e, 0.7); break;
      case "boss": p(`${["sexton", "haulback", "lamplighter", "choir"].includes(e.k!) ? e.k : "sexton"}_roar`, undefined, 1); a.music("boss"); break; case "slam": p("bosshit", e); break; case "chargewarn": p("chargewarn", e); break; case "stagger": p("metal", e); break; case "song": p("choir_roar", e, 0.6); break; case "bossdown": p("fall", e); p("peal_full"); a.music("zone"); break; case "charge": p("haulback_roar", e, 0.6); break;
      case "snuff": p("powerdown", e, 0.5); break; case "relight": p("breaker", e, 0.4); break;
      case "gadget": p(e.k === "mine" ? "minearm" : e.k!, e); break; case "caltrops": break;
      case "work": break; case "breaker": p("breaker", e); p("powerup"); break; case "poweron": p("powerup"); break; case "vault": case "side": case "cellhome": case "nestdown": p("objective"); break; case "found": p("rally", e); break; case "safe": p("objective"); break;
      case "jobdone": p("jobdone"); break; case "jobfail": p("uideny"); break; case "cache": p("cacheopen", e); break; case "pickup": p(e.k === "bronze" ? "pickupbronze" : "pickup", undefined, 0.5); break;
      case "calltram": p("trambell"); break; case "tram": p("tramarrive", e); break; case "stir": p(`stir_${e.n}`); break; case "event": p("objective", undefined, 0.7); break; case "landed": p("cranedrop", e, 0.6); break; case "traded": p("buy"); break;
      case "peal": p(e.r === 50 ? "peal_full" : e.r === 25 ? "peal_chorus" : "peal_ring"); break; case "draft": p("levelup"); break; case "picked": p("find"); break; case "chime": p("chime"); break;
      case "heal": if (e.n! > 8) p("medkit", undefined, 0.7); break; case "hurt": p("hurt"); break; case "secondwind": case "laststand": p("rally"); break; case "down": p("playerdown"); break; case "carry": p("pickup"); break; case "dropcell": p("metal", undefined, 0.6); break;
    }
  }
  /** loops follow whatever is still going */
  frame(s: Sim, dt: number) {
    const a = this.a; a.listener(s.x, s.y); a.setStir(s.stir); a.setHidden(!!s.zone.room[s.cell(s.x, s.y)]);
    this.left -= dt; this.groan -= dt; if (this.groan < 0) { let near = null as null | { x: number; y: number }, n = 0; for (const f of s.foes) { const d = (f.x - s.x) ** 2 + (f.y - s.y) ** 2; if (d < 200) { n++; if (!near || Math.random() < 1 / n) near = f; } } if (near) a.play("groan", { x: near.x, y: near.y, vol: 0.55, rate: 0.85 + Math.random() * 0.3 }); this.groan = Math.max(0.5, 3.2 - n * 0.08) * (0.6 + Math.random() * 0.8); }
    if (this.left > 0) return; this.left = 0.12; const want = new Map<string, () => void>(), L = (n: string, id: string, x: number, y: number, vol: number) => want.set(id, () => a.loop(n, id, { x, y, vol })), near = (x: number, y: number, r: number) => (x - s.x) ** 2 + (y - s.y) ** 2 < r * r;
    s.bells.forEach((b) => L(b.b === "musicbox" ? "musicbox" : b.b === "siren" ? "siren" : "bellring", "z:b" + b.x.toFixed(1) + b.y.toFixed(1), b.x, b.y, 0.8)); let f = 0, bd = 400; let fr = null as null | { x: number; y: number }; for (const q of s.fires) { f++; const d = (q.x - s.x) ** 2 + (q.y - s.y) ** 2; if (d < bd) { bd = d; fr = q; } } if (fr) L("fire", "z:fire", fr.x, fr.y, Math.min(0.9, 0.4 + f * 0.08));
    for (const h of s.haz) { if (h.k === "car" && h.st === 1) L("caralarm", "z:h" + h.i, h.x, h.y, 0.6); if (h.k === "gas" && h.st === 1) L("gas", "z:h" + h.i, h.x, h.y, 0.8); if (h.k === "cable" && h.st === 0 && near(h.x, h.y, 11)) L("cable", "z:h" + h.i, h.x, h.y, 0.4); }
    for (const q of s.sites) { if (q.k === "vault" && q.on && !q.done && q.foe < 1) L("drill", "z:vault", q.x, q.y, 0.8); if (q.k === "bigbell" && !q.done) L("bigbellring", "z:big", q.x, q.y, 0.9); } s.trams.forEach((q, i) => L("trampass", "z:t" + i, q.x, q.y, 1)); if (s.tramHere) L("tramidle", "z:tram", s.zone.exit.x, s.zone.exit.y, 0.7); if (s.hp < s.maxHp * 0.28 && !s.over) L("heartbeat", "z:heart", s.x, s.y, 0.8);
    const key = [...want.keys()].sort().join(); if (key !== this.last) { for (const id of this.last.split(",")) if (id && !want.has(id)) a.stopLoop(id, 0.25); this.last = key; } for (const g of want.values()) g();
  }
  /** quiet while the game stands still. The loops start again with the next frame */
  hush() { this.a.stopLoops("", 0.2); this.last = ""; this.left = 0; }
  end() { this.a.stopLoops("", 0.4); this.last = ""; this.a.setHidden(false); }
}
