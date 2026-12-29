/** The whole game rule set for one zone. No browser features, no clock, no Math.random:
 *  the same ZoneConfig and inputs give the same result on a phone, in a test and on the server. */
import type { Input, ZoneConfig, ZoneResult } from "./contract";
import { AIM, B, FAR } from "./contract";
import {
  BELLS, DRUM_R, DT, FOES, FOE_LINE, GADGETS, JOBS, LAST_TRAM_S, LEVEL_XP, MAX_FOES, PEALS, PLAYER, RULES, STIR_MULT, STIR_WAVE, WEAPON_IDS, WEAPONS,
  type BellId, type Foe, type FoeId, type GadgetId, type RuleId, type WeaponId,
} from "./data";
import { climb, mettle, type Climb } from "./climb";
import { might } from "./compare";
import { mixOf, bossOf } from "./lines";
import { fell, leaveBox } from "./fell";
import { foundSlots, planOf, rollGun, rollPair, rollPart, softAt, type Plan, type Source } from "./loot";
import { oddsOf, PRESS, pull, streetPool } from "./press";
import { bellName, copyBuild, copyKit, gunOf, hybridOf, merge, newKit, PART_IDS, partsAt, RECIPE, plain, weld, AT, BAG_GUNS, BAG_PARTS, gunAt, JUNK_SCRAP, isGun, PRY_COST, PARTS, TIER_OF, type Build, type Gun, type Kit, type PartId } from "./parts";
import { TRICKS, type TrickId } from "./tricks";
import { BELLHOP, GUNNER, HAULER, LOOK_IDS, LOOKOUT, MEDIC, shareAt, type LookId, type Mate, type TradeId } from "./people";
/** where those who ride along keep, from straight behind you: how far round, how far off */
const PLACES: readonly (readonly [number, number])[] = [[0.7, 1.9], [-0.7, 1.9], [0, 2.8]];
import { angDiff, clamp, datan2, dcos, dsin, TAU } from "./dmath";
import { FAMILIES, familyCount, FINDS, FIND_BY_ID, modsFrom, type Family, type Mods } from "./finds";
import { buildZone, walk } from "./gen/build";
import { LOW, OPEN, WALL, type Zone } from "./gen/zone";
import { arm, ARM, armShot, ARM_SHOTS, AT_SPOT, extra, guard, isArm, lift, newArm, ready, shatter, sideshow, soaked, stepArms, type Bird, type Sentry, type Tar, type Wet, type Wire, sip } from "./arms";
import { twistOf, type TwistId } from "./levels";
import { calm, startJob, stepJob, type JobState } from "./jobs";
import { startPlay, stepPlay, type PlayState } from "./modeplay";
import { answer, comes, deadLate, downed, fieldFor, hitLate, huntLate, LATE, newLate, ownWay, pace, scalded, stepLate, strikeLate, trip, tugged, waits, type LateBits, type LateState } from "./late";
import { daze, newNumb, shoved, stepNumb, wade, type NumbBits } from "./numb";
import { Rng } from "./rng";
import { backswing, bossBite, bossBulk, bossStep, bossWeigh, crack, hidden, mute, newBoss, ration, rebound, slack, steady, stepBosses, verse, type BossState, type Horse, type Lane, type Parcel, type Pool, type Print, type Quiet } from "./bosses";
import { clearBoss, type Blow, type Pit } from "./turns";
import { Street } from "./street";
import { deepClimb, deepLuck, ODD, ODDS, type OddId } from "./deep";
import { fallen, felt, gait, huntLeft, startStrange, stepStrange, type Strange } from "./strange";
import { doomed, hitMore, hold, moreGadgets, onDash, onDodge, onTakedown, pocket, ringToll, settleRinger, stepTolls, TRAIT, type Beam, type Decoy, type Express, type Grave, type Held, type Pup } from "./tolls";

export const enum St { sleep, idle, lure, hunt, wind, stun, march }
export interface FoeE extends LateBits, NumbBits {
  id: number; k: FoeId; d: Foe; x: number; y: number; px: number; py: number; vx: number; vy: number; face: number; hp: number; max: number;
  st: St; t: number; cd: number; attr: number; prio: number; lost: number; sp: number; burn: number; burnDps: number; slow: number; stun: number; hitT: number;
  tgt: number; kx: number; ky: number; dead: boolean; hazard: boolean; env: number; ai: number; aiT: number; mark: number; ring: number; /** leads a horde and carries a gun */ lead?: boolean; gun?: Build; /** when a hazard last caught it */ hazT?: number; /** the gun that hit it last, and when */ by: Gun | null; byT: number; /** seconds of paint left */ paint: number; /** hits that chilled it */ cold: number; plated: boolean; vuln: number; sepx: number; sepy: number; wa: number; bossHp?: number; /** how far it has set, seconds frozen solid, wet, and dragged in: see arms.ts */ ice: number; frz: number; soak: number; reel: number; /** blows that wait for the clock to go on */ held?: Held; /** it has got up once. Until when a tough one looks after it, and until when a lamp shows it: see strange.ts */ again?: boolean; kept?: number; shown?: number; /** a boss: its phase and what it is up to, see bosses.ts */ b?: BossState;
}
export interface Ally { id: number; k: LookId | "ringer" | "dog"; x: number; y: number; px: number; py: number; face: number; hp: number; max: number; found: boolean; safe: boolean; dead: boolean; cd: number; sp: number; hurtT: number; /** rides along from home, by trade */ mate?: TradeId; /** which one at home, the place they keep behind you, and what they add beside others of their trade */ pid?: number; at?: number; k2?: number; lv?: number; name?: string; /** what they have given so far */ gave?: number; /** where it stood at the last check, and seconds without getting anywhere */ ax?: number; ay?: number; stuck?: number }
export interface Attr { id: number; kind: "bell" | "gun" | "alarm" | "machine" | "echo" | "drop" | "tram" | "herd" | "scream"; x: number; y: number; r: number; prio: number; until: number; field: Uint16Array; bell: BellId | null; own: number; slow: number }
export interface Shot { id: number; k: "shot" | "flame" | "saw" | "lob" | "spit" | "spray" | "roll" | "tar" | "spike"; w: WeaponId | null; x: number; y: number; px: number; py: number; vx: number; vy: number; life: number; age: number; dmg: number; pierce: number; r: number; hits: number[]; tx: number; ty: number; T: number; back: boolean; foe: boolean; crit: boolean; blast: number; /** the gun it came from, walls it can still turn back from, and whether its first hit has been */ gun: Gun | null; bounce: number; split: boolean; look: string }
export interface Fire { x: number; y: number; r: number; until: number; dps: number; haz: boolean; /** the player stood in it when it was born by their own hand: until then, or until they step out, it leaves them alone */ spare?: number }
/** A spot something would go off at, what it covers, and why it would be bad to stand where the player stands */
export interface Reach { x: number; y: number; r: number; k: "blast" | "fire" | "pop"; /** you: the player is inside. drum, car: it would set that off beside them */ bad: "" | "you" | "drum" | "car" }
export interface Haz { i: number; k: Zone["hazards"][number]["k"]; x: number; y: number; r: number; hp: number; st: number; t: number; charge: number; v: number; uses: number; /** a drum sent rolling */ vx: number; vy: number; /** cells it opens or covers */ cells: number[]; /** set off by another blast */ lit?: boolean; /** Hushed it has caught so far */ n?: number }
/** Something to set off: its number in haz, how many Hushed it would catch, what it does next, how far off it is, and whether it would hurt you too */
export interface Target { i: number; n: number; label: string; d: number; near: boolean }
export interface Thrown { id: number; k: "bell" | GadgetId; bell: BellId; x: number; y: number; tx: number; ty: number; sx: number; sy: number; t: number; T: number; small: boolean }
export interface BellE { id: number; b: BellId; x: number; y: number; t: number; until: number; attr: number; small: boolean; hurtT: number; hp: number }
export interface Trap { id: number; k: "caltrops" | "smoke" | "barricade" | "mine"; x: number; y: number; r: number; until: number; t: number; cells: number[] }
export interface Pick { id: number; k: "scrap" | "bronze" | "meds" | "find" | "part" | "gun"; x: number; y: number; n: number; t: number; /** which junk, or which gun */ part?: PartId; gun?: Build; /** one of two on offer: taking it shuts the other with the same number */ two?: number; /** put down on purpose: junk stays there until the player has walked off */ left?: boolean }
export interface SiteE { k: string; x: number; y: number; done: boolean; p: number; on: number; foe: number; side: boolean; need: number; /** seconds with a crowd against it, and whether it has paid */ bad?: number; paid?: boolean }
export interface DraftOpt { kind: "find" | "weapon" | "bell" | "gadget"; id: string }
/** What a trader has out. Paid in the scrap of this ride. */
export interface Good { kind: "find" | "heal" | "junk" | "gun" | "refill" | "toll"; cost: number; name: string; line: string; gun?: Build; part?: PartId; sold: boolean }
export interface Ev { t: string; /** way and force a body is thrown */ b?: number; p?: number; x?: number; y?: number; a?: number; r?: number; n?: number; k?: string; id?: number }

const PKEYS = ["scrap", "bronze", "meds", "find"] as const;
/** how close a gun on the ground has to be, m */
const REACH = 1.9;
const inside = (a: number, b: number, r: number) => a * a + b * b < r * r;

/** what the player's own things do to the player: a mine and a clock left lying, at the middle. How long a fresh fire spares whoever stood there, s. How long a Blister swells before it bursts, s */
export const OWN = { mine: 14, clock: 9, spare: 1.2, swell: 0.55 } as const;
/** what a spirit and a returning blade are fired from */
const SEEK: Gun = { ...gunOf(plain("nailer")), home: 0.16, knock: 0.4 }, HOME: Gun = { ...gunOf(plain("sawcaster")), ret: true };
/** the last wait: how big the pushes are. And how much of the steady trickle runs between hordes */
const FINALE = 1.6, TRICKLE = 0.7;
export class Sim {
  zone: Zone; w: number; h: number; solid: Uint8Array; rng: Rng;
  tick = 0; t = 0; ev: Ev[] = []; over: "" | "cleared" | "down" | "left" = "";
  // player
  x: number; y: number; px: number; py: number; vx = 0; vy = 0; face = 0; aimA = 0; hp: number; maxHp: number; mag = 0; hold = false; /** shooting by hand this tick, toward fireA */ firing = false; private fireA = 0; private fireD = 0;
  dashT = 0; dashCd = 0; dashA = 0; hurtT = 9; iT = 0; stillT = 0; carry = false; lockT = 0; tdCd = 0; quietT = 0; lastShot = 9; windUsed = 0; standUsed = false;
  /** guns with what is welded to them, and the bag */ kit: Kit; guns: Gun[] = []; /** the bodies of the guns in hand */ weapons: WeaponId[] = []; /** the bench is open, or a trader's table */ bench = false; /** the bag is open */ bag = false; deal: Good[] | null = null; private dealt = false; shotN = 0; /** how far a flywheel has wound up */ wound = 0; /** the way last walked */ walkA = 0; /** who auto-fire is on */ private aimId = 0; /** seconds since the last running step */ softT = 9; /** where the player was last heard further than five meters off */ lastLoud: { x: number; y: number }; /** breakers that have tripped back, survivors lost, and what the street is like */ trips = 0; lost = 0; twist: TwistId | null = null; /** leaders who walk the street from the start */ private den: { id: number; attr: number; at: number }[] = []; private pushes: { at: number; from: number[]; n: number } | null = null; private nearTram = false; private doorT = 0; /** when each kind of extra may next happen, so that fast guns do not drown in them */ private rest: Record<string, number> = {}; sinceJunk = 0; sinceGun = 0; clocks: { x: number; y: number; at: number; attr: number }[] = []; pops: { x: number; y: number; at: number; r: number; dmg: number }[] = []; /** dropped Blisters about to burst */ swells: { x: number; y: number; at: number; r: number; dmg: number; f: FoeE }[] = [];
  /** the signature move: 0 to 1, then how long it still runs */ toll = 0; tollT = 0; tolls = 0; /** what the big moves leave in the street, see tolls.ts. stopT: seconds everyone else still stands still */ graves: Grave[] = []; decoys: Decoy[] = []; express: Express[] = []; beam: Beam[] = []; pups: Pup[] = []; stopT = 0; /** when the last dash began */ dashAt = -9; /** a gun on the ground within reach, while both hands are full */ floor: Pick | null = null; /** after the job: a last box somewhere off the way home, while it stays lit */ last: { x: number; y: number; until: number } | null = null; /** share added to the job score for staying while the tram waits */ doorBonus = 0; /** the bell in the street can be burst now */ get canShatter(): boolean { return this.bellCharges <= 0 && !!this.ripe(); } private carts = 0; tricks: Partial<Record<TrickId, number>> = {}; welds: string[] = []; private quietRun = 0; private burnRun: number[] = [];
  /** hordes: 0 trickle, 1 on their way, 2 here, 3 beaten and quiet */ horde = { st: 0 as 0 | 1 | 2 | 3, t: 0, x: 0, y: 0, n: 0, size: 0, ids: [] as number[], /** the one with the gun */ lead: 0, gun: null as Build | null, /** when they come from both ends */ two: null as { x: number; y: number } | null }; hordes = 0; private hordeB = 0; /** quiet needed before the next one */ private hordeDue = 30;
  wi = 0; ammo: number[]; fireCd = 0; reload = 0; hitN = 0;
  bell: BellId; bellCharges: number; bellCd = 0; gadget: GadgetId | null; gadgets: number;
  finds: string[]; mods: Mods; chimes = new Set<Family>(); level: number; xp: number; rerolls: number; draft: DraftOpt[] | null = null; drafts = 0; /** choices waiting for a quiet moment, and how long they have */ owed = 0; private owedT = 0;
  // world
  foes: FoeE[] = []; allies: Ally[] = []; /** who came along from home. They stay here when they are down */ crew: Ally[] = []; /** what a lookout has seen: for the map */ spots: { x: number; y: number; k: "foe" | "loot" }[] = []; /** seconds a lookout calls a horde ahead of time */ private early = 0; private called = new Set<string>(); private calledT = 0; attrs: Attr[] = []; shots: Shot[] = []; fires: Fire[] = []; haz: Haz[] = []; thrown: Thrown[] = []; bells: BellE[] = []; traps: Trap[] = []; picks: Pick[] = []; sites: SiteE[] = []; caches: { x: number; y: number; k: string; open: boolean; p: number; /** behind a cracked wall that still stands */ sealed?: boolean }[] = [];
  corpses: { x: number; y: number; k: FoeId; t: number }[] = []; spores: { x: number; y: number; vx: number; vy: number }[] = []; lampsOn: boolean[] = []; cutUntil = 0; danger: { x: number; y: number; r: number; at: number; dmg: number; by: number; /** what it is, when it is not a plain blow */ k?: string }[] = [];
  trams: { rail: number; x: number; dir: number; y: number; n: number }[] = []; nextTram: number[] = []; horned: boolean[] = [];
  playerField: Uint16Array; private pfCell = -1; private pfTick = -99; private pool: Uint16Array[] = [];
  /** what the later guns leave in the street, see arms.ts */ wires: Wire[] = []; sentries: Sentry[] = []; tars: Tar[] = []; birds: Bird[] = []; wets: Wet[] = []; arm = newArm(); /** the later ones and how crowds think, see late.ts */ late: LateState;
  /** what the late bosses leave in the street, see bosses.ts */ parcels: Parcel[] = []; horses: Horse[] = []; pools: Pool[] = []; lanes: Lane[] = []; prints: Print[] = []; quiets: Quiet[] = []; /** the attacks a boss has after a turn, see turns.ts */ blows: Blow[] = []; pits: Pit[] = [];
  nid = 1; private head: Int32Array; private next: Int32Array = new Int32Array(MAX_FOES + 40);
  // Stir and score
  stir = 0; stirBell = 0; waveB = 0; packNeed = 6; sextonAt = -1; jobDone = false; jobFail = false; exitOpen = false; exitP = 0; tramAt = -1; tramHere = false; leaveAt = -1; gatherN = 0; gatherGoal = 0; /** Big gather: every hazard is used up, or it has gone on for three and a half minutes, so any kill counts */ spent = false;
  peal = 0; pealT = 0; pealPaid = 0; bestPeal = 0; noiseSum = 0; stirMax = 0; kills = 0; hazardKills = 0; takedowns = 0; killsBy: Partial<Record<FoeId, number>> = {};
  sc = { kills: 0, peals: 0, job: 0, side: 0, caches: 0, tricks: 0 }; scrap = 0; bronze = 0; meds = 0; rescued = 0; drops = 0; revealed = false; /** what took health last, and bells thrown */ lastHit = ""; rung = 0;
  hint: Target | null = null; /** all that a shot could set off from here */ targets: Target[] = []; events: { at: number; k: string }[] = []; note = ""; hasRule: Record<string, boolean> = {}; trader: { x: number; y: number; p: number; used: boolean; goods: Good[]; /** step away before the table opens again */ away: boolean } | null = null;
  /** the strange conditions of the Deep Line, see strange.ts. air: how far sound carries, eyes: how far they see */ strange: Strange | null = null; air = 1; eyes = 1; odd(k: OddId): boolean { return !!this.hasRule[k]; } /** more of them come down there, so each drops scrap less often */ private get thrift(): number { return this.cfg.spec.depth ? 1 / this.cl.crowd : 1; }
  marker: { x: number; y: number; k: "cache" | "drop" | "ally" | "trader" } | null = null; supply: { x: number; y: number; at: number } | null = null;
  /** the surprises of this zone, see street.ts */ street: Street; /** how the five later jobs stand, see jobs.ts */ jb: JobState = {}; /** a side ride and how it stands, see modeplay.ts */ md: PlayState | null = null;

  constructor(public cfg: ZoneConfig, zone?: Zone) {
    const z = (this.zone = zone ?? buildZone(cfg.spec));
    this.w = z.w; this.h = z.h; this.solid = z.solid.slice(); this.rng = new Rng(cfg.spec.seed ^ 0x5bd1e995, "play");
    for (const r of cfg.spec.rules) this.hasRule[r] = true; for (const k of cfg.spec.odds ?? []) this.hasRule[k] = true;
    { const even = cfg.ranked && cfg.stats.dmg === 1 && cfg.stats.hp === 1; this.cl = cfg.spec.depth ? deepClimb(cfg.spec.depth) : climb(cfg.spec.line, even || !!cfg.spec.play); } this.odds = this.outmatch(); this.mercy = cfg.ranked && cfg.stats.dmg === 1 && cfg.stats.hp === 1 ? 0 : 0.5 * clamp((cfg.spec.line - 4) / 8, 0, 1);
    this.x = this.px = z.start.x; this.y = this.py = z.start.y; this.lastLoud = { x: this.x, y: this.y }; this.late = newLate(this); this.twist = twistOf(cfg.spec.layout);
    this.hordeDue = this.twist === "open" ? 26 : this.rng.range(24, 36);
    this.kit = cfg.kit ? copyKit(cfg.kit) : newKit(cfg.weapons.slice(0, 2)); this.sync(); this.bell = cfg.bell; this.gadget = cfg.gadget; this.finds = [...cfg.finds]; this.level = cfg.level; this.xp = cfg.xp; this.rerolls = cfg.rerolls;
    this.mods = modsFrom(this.finds); this.setChimes(true);
    this.maxHp = Math.round((PLAYER.hp + this.mods.hp) * cfg.stats.hp); this.hp = Math.max(1, Math.round(this.maxHp * cfg.hp));
    this.ammo = this.guns.map((w) => w.mag); this.bellCharges = BELLS[this.bell].charges + this.mods.bellCharges;
    this.gadgets = this.gadget ? GADGETS[this.gadget].count + this.mods.gadgets + cfg.stats.gadget + moreGadgets(this) : 0;
    this.head = new Int32Array(this.w * this.h).fill(-1); this.playerField = new Uint16Array(this.w * this.h);
    this.lampsOn = z.lamps.map((l) => l.on || this.on("blackout") === false && l.on);
    for (const f of z.foes) this.addFoe(f.k as FoeId, f.x, f.y, f.sleep ? St.sleep : St.idle);
    z.hazards.forEach((h, i) => this.haz.push({ i, k: h.k, x: h.x, y: h.y, r: h.r, hp: h.k === "car" ? 70 : h.k === "fall" ? 50 : 18, st: 0, t: 0, charge: 40, v: h.tx ?? 0, uses: h.k === "gas" ? 2 : 1, vx: 0, vy: 0, cells: h.cells ?? [] }));
    for (const c of z.caches) this.caches.push({ ...c, k: c.k === "meds" && this.on("scarce") ? "scrap" : c.k, open: false, p: 0 });
    for (const s of z.sites) {
      const e: SiteE = { k: s.k, x: s.x, y: s.y, done: false, p: 0, on: 0, foe: -1, side: false, need: s.k === "breaker" ? 5 : s.k === "vault" ? 45 : s.k === "bigbell" ? 10 : 1 };
      this.sites.push(e);
      if (s.k === "survivor") this.allies.push({ id: this.nid++, k: LOOK_IDS[(z.spec.seed + this.allies.length * 2 + (this.allies.length >> 1)) % LOOK_IDS.length], x: s.x, y: s.y, px: s.x, py: s.y, face: 0, hp: Math.round(70 * cfg.stats.hp), max: Math.round(70 * cfg.stats.hp), found: false, safe: false, dead: false, cd: 0, sp: 0, hurtT: 9 });
      if (s.k === "nest") e.foe = this.addFoe("nest", s.x, s.y, St.idle)!.id;
      if (s.k === "marked") e.foe = this.addFoe("marked", s.x, s.y, St.idle)!.id;
      if (s.k === "boss") { e.foe = this.addFoe(bossOf(cfg.spec), s.x, s.y, St.sleep)!.id; }
    }
    for (const s of z.sides) this.sites.push({ k: s.k, x: s.x, y: s.y, done: false, p: 0, on: 0, foe: -1, side: true, need: s.k === "stash" ? 3.2 : 2.4 });
    this.nextTram = z.rails.map((r) => r.first); this.horned = z.rails.map(() => false);
    if (this.job === "gather") this.gatherGoal = cfg.spec.line < 3 ? [40, 50][Math.max(0, cfg.spec.line - 1)] : 54 + Math.floor(Math.min(30, cfg.spec.line) / 3);
    if (this.on("spores")) for (let i = 0; i < 6; i++) { const a = this.rng.f() * TAU; this.spores.push({ x: this.rng.range(8, this.w - 8), y: this.rng.range(8, this.h - 8), vx: dcos(a) * 0.7, vy: dsin(a) * 0.7 }); }
    if (this.job !== "boss" && !cfg.spec.play) {
      const pool = this.rng.shuffle(["drop", "herd", "cut", "ally", "trader", "dog", "drop", "trader"]); const n = this.job === "endless" ? 8 : 4;
      if (this.first) pool.splice(0, pool.length, "ally", "dog"); // the first ride teaches: no trader and no drop yet
      for (let i = 0; i < Math.min(n, pool.length); i++) this.events.push({ at: (this.first ? 60 : 22) + i * 32 + this.rng.range(-2, 2), k: pool[i] });
    }
    if (this.job === "endless") this.jobDone = false;
    this.street = new Street(z, this.solid); this.refreshField(true); this.scatter(); if (cfg.crew) for (const m of cfg.crew.slice(0, 3)) this.joinMate(m); /* a load stays on the tram when its hauler stays behind */ if (this.kit.sack && !this.kit.sack.parts.length && !this.kit.sack.guns.length && !this.crew.some((a) => a.mate === "hauler")) delete this.kit.sack; if (!cfg.spec.play || cfg.spec.play === "quiet") this.jb = startJob(this); this.md = startPlay(this); if (this.twist === "den") this.settleDen(); settleRinger(this); if (cfg.help) leaveBox(this, cfg.help); this.strange = startStrange(this);
  }
  /** Being outmatched hurts twice: foes above the player's Power hit harder still, foes below it only as hard as they are. 1 at even Power, and always 1 on equal-kit boards. */
  private odds = 1; /** how steep this line is, see climb.ts */ cl: Climb = climb(1);
  /** Far lines hit so hard that one slip used to end the run. Below 40% health, hits there do this much less, so there is time to get away. 0 up to line 10 and on equal-kit boards. */
  private mercy = 0; private acidAt = -9;
  private outmatch() { const c = this.cfg, s = c.stats; if (c.ranked && s.dmg === 1 && s.hp === 1) return 1; const mine = (s.dmg * (1 + s.crit * (s.critDmg - 1)) * s.hp) / (1 - s.resist); const r = Math.sqrt((c.foeHp * c.foeDmg) / mine); return clamp(r > 1 ? (c.spec.depth ? Math.sqrt(r) : r * Math.sqrt(Math.sqrt(r))) : 1, 1, 1.6); } // the deep is always a little too much for everyone, so there it hurts once and a half
  get job() { return this.cfg.spec.job; }
  /** the very first stop of the first line, where everything is gentler */
  private get first() { return this.cfg.spec.line < 2 && this.cfg.spec.stop === 0; }
  get mult() { return STIR_MULT[Math.min(5, Math.floor(this.stir))]; }
  on(r: RuleId): boolean { return !!this.hasRule[r]; }
  /** how much the Hushed make up for good guns */ met = { hp: 1, dmg: 1 };
  get weapon(): Gun { return this.guns[this.wi]; }
  /** a choice is open, so the street stands still */
  get held() { return !!this.draft || this.bench || this.bag || !!this.deal; }
  sync() { this.guns = this.kit.builds.map(gunOf); this.weapons = this.guns.map((g) => g.id); this.met = mettle(this.cfg.spec.line, Math.max(...this.guns.map(might)), this.cl.gear); if (this.wi >= this.guns.length) this.wi = 0; }
  get creeping() { return this.mag === 1; }
  bellCdMax() { return BELLS[this.bell].cd * this.mods.bellCd * this.cfg.stats.bellCd * (this.cfg.ringer === "mara" ? 0.8 : 1); }
  dashCdMax() { return PLAYER.dashCd * this.mods.dashCd; }
  emit(e: Ev) { this.ev.push(e); }

  // ================================================================ step
  step(inp: Input) {
    this.ev.length = 0;
    if (this.over) return;
    if (inp.b & B.quit) { this.over = "left"; this.draft = null; return; }
    if (this.draft) { this.resolveDraft(inp.pick); this.tick++; return; }
    if (this.bench) { this.atBench(inp); this.tick++; return; }
    if (this.bag) { this.inBag(inp); this.tick++; return; }
    if (this.deal) { this.atTable(inp.pick); this.tick++; return; }
    this.tick++; this.t += DT;
    this.px = this.x; this.py = this.y;
    for (const f of this.foes) { f.px = f.x; f.py = f.y; }
    for (const a of this.allies) { a.px = a.x; a.py = a.y; }
    for (const s of this.shots) { s.px = s.x; s.py = s.y; }
    if (this.owed) { this.owedT += DT; if (this.owedT > 8 || !this.pressed(6)) { this.owed--; this.owedT = 0; this.offer(); } }
    this.stepPlayer(inp);
    this.refreshField(false);
    this.hashFoes();
    this.stepAttrs();
    this.stepThrown();
    this.stepBells();
    stepLate(this); this.stepFoes();
    this.stepAllies();
    this.stepShots(); stepArms(this);
    this.stepFires();
    this.stepHazards();
    this.stepTraps(); this.stepClocks(); stepTolls(this); stepBosses(this);
    this.stepSites();
    this.stepEvents(); this.street.step(this); if (this.strange) stepStrange(this, this.strange);
    this.stepStir();
    this.stepPicks();
    this.stepPeal();
    if (this.foes.some((f) => f.dead)) this.foes = this.foes.filter((f) => !f.dead);
    if (this.tick % 5 === 0) this.findHint();
    if (this.solid[this.cell(this.x, this.y)]) this.keepOut(this);
    if (this.hp <= 0 && !this.over) this.down();
    if ((this.over as string) === "cleared") this.sweep();
    if (this.over) { this.draft = null; this.owed = 0; this.bench = this.bag = false; this.deal = null; } // nothing left to choose once the zone has ended
  }

  // ================================================================ grid helpers
  cell(x: number, y: number) { return Math.floor(y) * this.w + Math.floor(x); }
  sol(x: number, y: number) { return x < 0 || y < 0 || x >= this.w || y >= this.h ? WALL : this.solid[y * this.w + x]; }
  /** straight line free of walls */
  los(x0: number, y0: number, x1: number, y1: number): boolean {
    const dx = x1 - x0, dy = y1 - y0, L = Math.sqrt(dx * dx + dy * dy), n = Math.ceil(L * 2.5);
    for (let i = 1; i < n; i++) { const a = i / n; if (this.sol(Math.floor(x0 + dx * a), Math.floor(y0 + dy * a)) === WALL) return false; }
    return true;
  }
  /** push a circle out of blocked cells */
  collide(o: { x: number; y: number }, r: number): boolean {
    let hit = false;
    const cx = Math.floor(o.x), cy = Math.floor(o.y);
    for (let y = cy - 1; y <= cy + 1; y++) for (let x = cx - 1; x <= cx + 1; x++) {
      if (!this.sol(x, y)) continue;
      const nx = clamp(o.x, x, x + 1), ny = clamp(o.y, y, y + 1), dx = o.x - nx, dy = o.y - ny, d2 = dx * dx + dy * dy;
      if (d2 >= r * r) continue;
      hit = true;
      if (d2 > 1e-9) { const d = Math.sqrt(d2), k = (r - d) / d; o.x += dx * k; o.y += dy * k; }
      else { // center inside the cell: leave by the nearest open side
        const l = o.x - x, rr = x + 1 - o.x, u = o.y - y, dn = y + 1 - o.y, m = Math.min(this.sol(x - 1, y) ? 9 : l, this.sol(x + 1, y) ? 9 : rr, this.sol(x, y - 1) ? 9 : u, this.sol(x, y + 1) ? 9 : dn);
        if (m === 9) continue;
        if (m === l) o.x = x - r; else if (m === rr) o.x = x + 1 + r; else if (m === u) o.y = y - r; else o.y = y + 1 + r;
      }
    }
    const lo = r + 0.02; o.x = clamp(o.x, lo, this.w - lo); o.y = clamp(o.y, lo, this.h - lo);
    return hit;
  }
  /** Nobody may end a step inside a wall: back to where they were, or the nearest open floor. */
  private keepOut(o: { x: number; y: number; px: number; py: number }) {
    if (!this.solid[this.cell(o.x, o.y)]) return;
    if (!this.sol(Math.floor(o.px), Math.floor(o.py))) { o.x = o.px; o.y = o.py; return; }
    const q = this.landing(o.x, o.y); o.x = q.x; o.y = q.y;
  }
  /** Puts a new arrival on floor that connects to the player, near where it was meant to be. (x, y) is known to be good. */
  settle(f: FoeE, x: number, y: number) {
    const bad = () => this.sol(Math.floor(f.x), Math.floor(f.y)) !== OPEN || this.playerField[this.cell(f.x, f.y)] === 65535;
    if (bad()) { f.x = x; f.y = y; } this.collide(f, 0.35); if (bad()) { f.x = x; f.y = y; } f.px = f.x; f.py = f.y;
  }
  private refreshField(force: boolean) {
    const c = this.cell(this.x, this.y);
    if (!force && (c === this.pfCell || this.tick - this.pfTick < 5)) return;
    if (this.solid[c]) return;
    this.pfCell = c; this.pfTick = this.tick;
    walk(this.solid, this.w, this.h, Math.floor(this.x), Math.floor(this.y), this.playerField);
  }
  private hashFoes() {
    this.head.fill(-1);
    if (this.next.length < this.foes.length) this.next = new Int32Array(this.foes.length + 60);
    for (let i = 0; i < this.foes.length; i++) { const f = this.foes[i], c = this.cell(f.x, f.y); this.next[i] = this.head[c]; this.head[c] = i; }
  }
  /** calls fn for every living foe whose edge is within r */
  near(x: number, y: number, r: number, fn: (f: FoeE, d2: number) => void) {
    const R = r + 1.2, x0 = Math.max(0, Math.floor(x - R)), x1 = Math.min(this.w - 1, Math.floor(x + R)), y0 = Math.max(0, Math.floor(y - R)), y1 = Math.min(this.h - 1, Math.floor(y + R));
    for (let b = y0; b <= y1; b++) for (let a = x0; a <= x1; a++) for (let i = this.head[b * this.w + a]; i >= 0; i = this.next[i]) {
      const f = this.foes[i]; if (!f || f.dead) continue;
      const dx = f.x - x, dy = f.y - y, d2 = dx * dx + dy * dy, q = r + f.d.r;
      if (d2 < q * q) fn(f, d2);
    }
  }
  inSmoke(x: number, y: number) { for (const t of this.traps) if (t.k === "smoke" && inside(t.x - x, t.y - y, t.r)) return true; return false; }

  // ================================================================ foes in and out
  /** in the Long Night the Hushed keep getting tougher */
  press() { return this.cfg.spec.job === "endless" && !this.md ? 1 + (this.t / 240) * (1 + this.t / 900) : 1; }
  addFoe(k: FoeId, x: number, y: number, st: St): FoeE | null {
    if (this.foes.length >= MAX_FOES && !FOES[k].boss && k !== "marked" && k !== "nest") return null;
    const d = FOES[k], g = this.rng, max = Math.round(d.hp * this.cfg.foeHp * (d.boss ? bossBulk(k, this.cl.hp) : this.cl.hp) * (this.cfg.spec.line < 2 ? 1 : 1.18 + (d.boss ? 0 : clamp((this.cfg.spec.line - 3) * 0.02, 0, 0.12))) * this.press() * this.met.hp * softAt(this.cfg.spec.line, this.cfg.spec.stop) * (d.boss ? 1 + this.cfg.spec.line * 0.005 : 1));
    const f: FoeE = { id: this.nid++, k, d, x, y, px: x, py: y, vx: 0, vy: 0, face: g.f() * TAU, hp: max, max, st, t: g.f() * 3, cd: 0, attr: 0, prio: 0, lost: 0, sp: d.speed * this.cl.quick * g.range(0.88, 1.14), burn: 0, burnDps: 0, slow: 0, ...newNumb(), stun: 0, hitT: 9, tgt: 0, kx: 0, ky: 0, dead: false, hazard: false, env: 0, ai: 0, aiT: g.range(2, 5), mark: 0, ring: 0, by: null, byT: 0, paint: 0, cold: 0, plated: k === "haulback", vuln: 0, sepx: 0, sepy: 0, wa: g.f() * TAU, ice: 0, frz: 0, soak: 0, reel: 0, late: LATE.has(k), heat: 0, up: 0, pulls: 0, led: false, ledT: 0, ledBy: 0, half: false, act: 0, actT: 0, ox: 0, oy: 0, down: -9, lit: false, rung: false, brisk: 0, rest: 0 };
    if (d.boss) f.b = newBoss(this, f); this.foes.push(f); return f;
  }
  /** what plates, songs, dark and paint make of a blow */
  weigh(f: FoeE, how: string, ang: number | null, haz: boolean): number {
    let m = 1;
    if (ang !== null && (f.k === "slab") && how === "shot") { const d = Math.abs(angDiff(f.face, ang + 3.141592653589793)); if (d < 1.25) { m *= 0.18; this.emit({ t: "clank", x: f.x, y: f.y }); } }
    if (f.k === "haulback" && f.plated) m *= how === "hazard" ? 0.6 : f.b?.hard ? 0.45 : 0.3;
    if (f.k === "choir" && f.vuln <= 0) m *= 0.1;
    if (f.k === "lamplighter" && f.vuln <= 0) m *= 0.4;
    if (f.k === "sexton" && f.stun > 0) m *= 2;
    if (f.st === St.lure && f.prio >= 3 && this.mods.vulnHeld) m *= 1 + this.mods.vulnHeld;
    if (f.b) m *= bossWeigh(this, f, how); if (f.d.boss && haz) m *= 0.5; // hazards help with bosses, but never finish the job alone
    if (f.paint > 0) m *= 1.3; if (this.strange) m *= felt(this, f, how, haz); return m * downed(this, f);
  }
  hurtFoe(f: FoeE, dmg: number, how: "shot" | "fire" | "volt" | "blast" | "hazard" | "blade" | "take" | "bell", ang: number | null, haz = false, knock = 0) {
    if (f.dead) return; if (f.frz > 0 && !this.arm.icing && how !== "take") { dmg += shatter(this, f); if (f.dead) return; } const m = this.weigh(f, how, ang, haz) * hitMore(this, f); dmg *= m; if (this.stopT > 0 && hold(this, f, dmg, how, ang, haz, knock)) return; this.land(f, dmg, how, ang, haz, knock, m);
  }
  /** the blow itself, once all that softens or hardens it is counted */
  land(f: FoeE, dmg: number, how: Held["how"], ang: number | null, haz: boolean, knock: number, m = 1) {
    if (f.b) dmg = ration(this, f, dmg); f.hp -= dmg; f.hitT = 0;
    if (haz) { f.env = 0.5; f.hazT = this.t; }
    if (knock && ang !== null && !f.d.boss) { const k = (knock * f.give) / f.d.heavy; shoved(f, knock); f.kx += dcos(ang) * k * 6; f.ky += dsin(ang) * k * 6; }
    if (f.st === St.sleep || f.st === St.idle || f.st === St.march) { if (how !== "bell" && f.k !== "nest" && !haz) { f.st = St.hunt; f.lost = 0; f.tgt = 0; } else if (f.st === St.sleep) f.st = St.idle; }
    if (m > 0.5) this.emit({ t: "hit", x: f.x, y: f.y, id: f.id, k: how, n: dmg });
    if (f.late) hitLate(this, f, dmg, how, knock);
    if (f.hp <= 0) this.killFoe(f, haz || how === "hazard", how, ang, knock);
  }
  private killFoe(f: FoeE, haz: boolean, how: string, ang: number | null, knock: number) {
    f.dead = true; this.kills++; this.killsBy[f.k] = (this.killsBy[f.k] ?? 0) + 1;
    const env = haz || how === "blast" || how === "fire" || f.env > 0;
    if (env) this.hazardKills++;
    const real = haz || (how === "fire" && this.t - (f.hazT ?? -9) < 2.5); // the street did it: a blast, its fire, live water, a fall or a tram
    if (this.job === "gather" && (real || this.spent)) this.gatherN++;
    this.sc.kills += f.d.score * this.mult * 0.7; this.peal++; this.pealT = 1.1;
    this.addXp(f.d.xp * (this.stir >= 3 ? 1 + this.mods.loudXp : 1));
    this.emit({ t: "kill", x: f.x, y: f.y, k: f.k, id: f.id, a: f.face, r: env ? 1 : 0, n: f.burn > 0 ? 1 : 0, ...(ang !== null ? { b: ang, p: Math.min(3, 0.5 + knock * 1.05) } : {}) });
    this.charge((f.d.cost > 20 ? 0.25 : f.d.cost / 125) * (real ? 2 : 1)); if (how === "fire") { this.burnRun.push(this.t); while (this.burnRun[0] < this.t - 2.5) this.burnRun.shift(); if (this.burnRun.length >= 9) { this.burnRun = []; this.trick("fry", f.x, f.y); } }
    if (f.by && this.t - f.byT < 0.7) this.parting(f, f.by);
    if (f.k !== "nest" && !f.d.boss) { this.corpses.push({ x: f.x, y: f.y, k: f.k, t: this.t }); if (this.corpses.length > 60) this.corpses.shift(); }
    if (f.k === "blister") { this.swells.push({ x: f.x, y: f.y, at: this.t + OWN.swell, r: 2.6, dmg: 46 * this.cfg.foeHp, f }); this.emit({ t: "swell", x: f.x, y: f.y, r: 2.6, n: OWN.swell }); }
    if (f.late) deadLate(this, f, env || how === "take"); if (this.strange) fallen(this, this.strange, f);
    if (f.burn > 0 && this.mods.burnBurst) this.near(f.x, f.y, 1.7, (o) => { if (o !== f) this.hurtFoe(o, this.mods.burnBurst * this.cfg.stats.dmg, "fire", null); });
    if (f.d.boss) { this.drop("bronze", f.x, f.y, 4); this.drop("scrap", f.x, f.y, 16); this.drops++; clearBoss(this, f); this.emit({ t: "bossdown", x: f.x, y: f.y, k: f.k }); this.sc.peals += 0; }
    else if (f.k === "marked") { this.drop("bronze", f.x, f.y, 2); this.drop("scrap", f.x, f.y, 8); }
    else if (this.rng.f() < 0.075 * (1 + this.cfg.stats.luck) * this.thrift) this.drop("scrap", f.x, f.y, 2);
    // junk and guns: by luck, and never too long without
    this.sinceJunk++; this.sinceGun++; const rich = f.d.xp >= 6 ? 4 : 1, luck = 1 + this.cfg.stats.luck;
    if (f.lead) { this.either(f.x, f.y, { gun: f.gun ?? this.rollGun(true) }, { part: this.rollPart("lead") }); this.near(f.x, f.y, 8, (o) => { if (o !== f) o.stun = Math.max(o.stun, o.d.boss || o.k === "marked" ? 0.5 : 2); }); this.sc.kills += 60 * this.mult; this.emit({ t: "leaddown", x: f.x, y: f.y }); }
    else if (f.k === "marked" || f.d.boss) { this.either(f.x, f.y, { gun: this.rollGun(true) }, { part: this.rollPart("lead") }); if (f.d.boss) this.dropPart(f.x, f.y); }
    else if (this.more() && (this.sinceJunk > this.plan.every || this.rng.f() < 0.0015 * rich * luck)) this.dropPart(f.x, f.y); else if (this.more(true) && this.sinceGun > 25 && this.rng.f() < this.plan.gunKill * rich * luck) this.dropGun(f.x, f.y);
  }
  /** something falls here, beside what already lies there: junk and guns never on top of each other, and never behind a wall */
  drop(k: Pick["k"], x: number, y: number, n: number) {
    const a = this.rng.f() * TAU, big = k === "part" || k === "gun", at = { x, y }; let far = -1;
    for (let i = 0; i < 25; i++) {
      const r = i ? 0.9 + Math.floor((i - 1) / 8) * 0.6 : 0.6, w = a + (i ? ((i - 1) % 8) * (TAU / 8) : 0), o = { x: x + dcos(w) * r, y: y + dsin(w) * r }; this.collide(o, 0.3); if (this.sol(Math.floor(o.x), Math.floor(o.y)) || this.playerField[this.cell(o.x, o.y)] === 65535 || !this.los(x, y, o.x, o.y)) continue;
      let d = 9; for (const q of this.picks) { const two = q.k === "part" || q.k === "gun"; if (big || two) d = Math.min(d, Math.sqrt((q.x - o.x) ** 2 + (q.y - o.y) ** 2) / (big && two ? 1.1 : 0.6)); } if (d > far) { far = d; at.x = o.x; at.y = o.y; } if (d >= 1) break;
    }
    if (far < 0) { const o = this.landing(x, y); at.x = o.x; at.y = o.y; } this.picks.push({ id: this.nid++, k, x: at.x, y: at.y, n, t: 0 });
  }
  /** what the gun that did it makes of whoever drops */
  private parting(f: FoeE, w: Gun) {
    f.by = null; const dm = this.cfg.stats.dmg; if (w.greed && this.rng.f() < w.greed) this.drop("scrap", f.x, f.y, 1); if (w.leech) this.heal(sip(this, w.leech)); if (w.bang) this.pop(f.x, f.y, w.bang, 24 * dm, "bang");
    if (w.thorn && this.traps.length < 14) this.traps.push({ id: this.nid++, k: "caltrops", x: f.x, y: f.y, r: 0.9 + 0.3 * w.thorn, until: this.t + 5, t: 0, cells: [] });
    for (let i = 0; i < w.haunt && this.shots.length < 150; i++) this.spirit(f.x, f.y);
    if (w.topple) { let o: FoeE | null = null, bd = 99; this.near(f.x, f.y, 3, (q, d2) => { if (q !== f && d2 < bd) { bd = d2; o = q; } }); const q = o as FoeE | null; if (q) { q.by = w; q.byT = this.t; this.emit({ t: "arc", x: f.x, y: f.y, a: q.x, r: q.y }); this.hurtFoe(q, Math.min(f.max, 90 * dm) * w.topple, "blade", datan2(q.y - f.y, q.x - f.x), false, 0.8); } }
  }
  /** a pale light that goes looking for someone */
  private spirit(x: number, y: number) { const a = this.rng.f() * TAU; this.shots.push({ id: this.nid++, k: "shot", w: null, x, y, px: x, py: y, vx: dcos(a) * 9, vy: dsin(a) * 9, life: 1.5, age: 0, dmg: 42 * this.cfg.stats.dmg, pierce: 0, r: 0.3, hits: [], tx: 0, ty: 0, T: 0, back: false, foe: false, crit: false, blast: 0, gun: SEEK, bounce: 2, split: true, look: "ghost" }); }
  /** the junk that can turn up here: every kind on the equal-kit boards */
  private get junk(): PartId[] { return this.cfg.ranked ? PART_IDS : partsAt(this.cfg.spec.line); }
  /** how much lands here, see loot.ts, and how much has */
  private get plan(): Plan { return (this.planned ??= planOf(this.cfg.spec.line)); } private planned?: Plan; /** is there room for one more piece, or one more gun */ private more(gun = false): boolean { const on = this.job === "endless" ? Math.floor(this.t / 150) : 0; return gun ? this.gunN < this.plan.guns + (on >> 1) : this.junkN < this.plan.most + on; } private junkN = 0; private gunN = 0; private leads = 0;
  private rollPart(from: Source): PartId { const d = this.cfg.spec.depth; if (d && from !== "lead" && this.rng.f() < deepLuck(d)) from = from === "street" ? "chest" : "lead"; return rollPart(this.rng, this.cfg.spec.line, from, this.cfg.ranked && !d); }
  /** a gun someone left behind. fine: a leader's, a boss's or the last one */
  private rollGun(fine = false): Build { const d = this.cfg.spec.depth, b = rollGun(this.rng, this.cfg.spec.line, new Set(this.kit.builds.map((b) => b.a)), fine || (!!d && this.rng.f() < deepLuck(d)), this.cfg.ranked && !d); if (d && !b.parts.length && this.rng.f() < deepLuck(d) * 1.2) b.parts.push(this.rollPart("street")); return b; }
  dropPart(x: number, y: number, part?: PartId) { this.sinceJunk = 0; if (!part) this.junkN++; this.drop("part", x, y, 1); this.picks[this.picks.length - 1].part = part ?? this.rollPart("street"); }
  dropGun(x: number, y: number, gun?: Build) { this.sinceGun = 0; this.gunN++; this.drop("gun", x, y, 1); this.picks[this.picks.length - 1].gun = gun ?? this.rollGun(); }
  /** Two things side by side, one to take. They lie left and right of the way you came, both in the open, and where there is no room for two only the first falls. */
  either(x: number, y: number, a: { gun?: Build; part?: PartId }, b: { gun?: Build; part?: PartId }) {
    const way = datan2(y - this.y, x - this.x) + TAU / 4, two = this.nid++, put = (q: { gun?: Build; part?: PartId }, X: number, Y: number, n?: number) => this.picks.push({ id: this.nid++, k: q.gun ? "gun" : "part", x: X, y: Y, n: 1, t: 0, ...q, ...(n ? { two: n } : {}) });
    for (const t of [0, 0.5, -0.5, 1, -1]) { const cx = dcos(way + t) * 1.75, cy = dsin(way + t) * 1.75, ok = (X: number, Y: number) => this.playerField[this.cell(X, Y)] < 65535 && this.los(x, y, X, Y); if (!ok(x + cx, y + cy) || !ok(x - cx, y - cy)) continue; put(a, x + cx, y + cy, two); put(b, x - cx, y - cy, two); this.emit({ t: "either", x, y, k: a.gun || b.gun ? "gun" : "part" }); return; }
    const o = this.landing(x, y); this.collide(o, 0.3); put(a, o.x, o.y);
  }
  /** one of two has been taken: the other goes for scrap */
  private shut(q: Pick) { if (!q.two) return; const n = q.two; delete q.two; for (const o of this.picks) if (o.two === n && o !== q) { this.scrap += JUNK_SCRAP; this.emit({ t: "shut", x: o.x, y: o.y, n: JUNK_SCRAP }); } this.picks = this.picks.filter((o) => o.two !== n); if (this.floor && !this.picks.includes(this.floor)) this.floor = null; }
  /** a piece or two of junk lying about, now and then a gun, and scrap, most of it indoors, so that a look around pays */
  private scatter() {
    const g = this.rng, z = this.zone, rich = this.twist === "rich", want = (this.job === "boss" ? 6 : this.first ? 5 : 10) * (rich ? 2 : 1); let guns = g.f() < this.plan.gunLie * (rich ? 2 : 1) ? 1 : 0, junk = Math.max(this.first ? 1 : 0, this.plan.lie) * (rich ? 2 : 1); const spots: { x: number; y: number }[] = [];
    for (let t = 0; t < 900 && spots.length < want + guns; t++) {
      const x = g.int(3, this.w - 4), y = g.int(3, this.h - 4), c = y * this.w + x; if (this.solid[c] !== OPEN || this.playerField[c] === 65535 || (t < 600 && !z.room[c] && g.f() < 0.62)) continue;
      if (inside(x - this.x, y - this.y, spots.length ? 9 : 5) || spots.some((q) => inside(q.x - x, q.y - y, rich ? 6 : 9)) || this.haz.some((h) => inside(h.x - x, h.y - y, 1.6))) continue; spots.push({ x: x + 0.5, y: y + 0.5 });
    }
    for (const q of spots) { const p: Pick = { id: this.nid++, k: "part", x: q.x, y: q.y, n: 1, t: 1 }; if (guns && inside(q.x - this.x, q.y - this.y, 40) && spots.indexOf(q) > 1) { guns--; this.gunN++; p.k = "gun"; p.gun = this.rollGun(); } else if (junk > 0 && (this.first || spots.indexOf(q) > 0)) { junk--; this.junkN++; p.part = this.rollPart("street"); } else { p.k = "scrap"; p.n = g.int(1, 3); } this.picks.push(p); }
  }
  addXp(n: number) {
    this.xp += n;
    const need = LEVEL_XP[this.level] ?? LEVEL_XP[LEVEL_XP.length - 1] + (this.level - LEVEL_XP.length + 1) * 2520;
    if (this.xp >= need && !this.draft && this.hp > 0 && !this.over) { this.level++; this.openDraft(); }
  }

  // ================================================================ draft
  /** a choice never lands in the middle of a fight: it waits for room to breathe, 8 seconds at most. Two at once: the second waits its turn */
  openDraft() { if (this.draft || this.owed || this.pressed(6)) this.owed++; else this.offer(); }
  /** is anyone hunting this close? */
  pressed(r: number) { for (const f of this.foes) if ((f.st === St.hunt || f.st === St.wind) && !f.dead && f.k !== "nest" && inside(f.x - this.x, f.y - this.y, r)) return true; return false; }
  private offer() {
    const g = this.rng, ctx = { weapons: this.weapons, bell: this.bell, gadget: this.gadget }, out: DraftOpt[] = [];
    const ok = FINDS.filter((f) => this.finds.filter((i) => i === f.id).length < f.max && (!f.when || f.when(ctx)) && !(f.id === "spares" && this.md?.bosses)); // one heal is all there is on the boss bell
    const fams = (id: Family) => familyCount(this.finds, id);
    while (out.length < 3 && ok.length) {
      const f = g.weighted(ok, (q) => 1 + Math.min(2, fams(q.fam)) * 0.55); // lean gently toward what the player is building
      ok.splice(ok.indexOf(f), 1);
      if (out.length === 2 && out.every((o) => FIND_BY_ID[o.id].fam === f.fam)) continue;
      out.push({ kind: "find", id: f.id });
    }
    const wp = this.md?.quiet || (this.tramHere && !this.gunRoom) ? [] : this.cfg.pool.filter((w) => !this.weapons.includes(w)); // on the step of the tram nobody trades a gun for one: the old one would stay behind for good
    if (wp.length && out.length === 3 && g.f() < 0.2) out[2] = { kind: "weapon", id: g.pick(wp) };
    if (!out.length) { this.heal(12); return; } // everything has been found
    this.draft = out; this.drafts++; this.emit({ t: "draft", n: this.level });
  }
  private resolveDraft(p: number) { this.choose(p); if (!this.draft && this.owed > 0) { this.owed--; this.owedT = 0; this.offer(); } }
  private choose(p: number) {
    if (!this.draft || !p) return;
    if (p === 4) { if (this.rerolls > 0) { this.rerolls--; this.draft = null; this.offer(); } return; }
    if (p === 5) { this.draft = null; this.heal(12); return; }
    const o = this.draft[p - 1]; if (!o) return;
    this.draft = null;
    if (o.kind === "find") this.takeFind(o.id);
    else if (o.kind === "weapon") this.takeGun({ ...plain(o.id as WeaponId), slots: foundSlots(this.cfg.spec.line) });
    this.emit({ t: "picked", k: o.id });
  }
  /** is there a place for one more gun, on you or on whoever carries for you */
  private get gunRoom(): boolean { const k = this.kit; return k.builds.length < 2 || k.guns.length < BAG_GUNS || (!!k.sack && k.sack.guns.length < this.load.guns); }
  /** a new gun goes in the bag, then to a hauler. With no room anywhere it takes the place of the one in hand, which lies at your feet */
  private takeGun(b: Build) {
    if (this.kit.builds.length < 2) { this.kit.builds.push(b); this.ammo.push(gunOf(b).mag); } else if (this.kit.guns.length < BAG_GUNS) this.kit.guns.push(b); else if (this.gunRoom) { this.kit.sack!.guns.push(b); this.emit({ t: "stowed", x: this.x, y: this.y, k: gunOf(b).name, n: 0 }); }
    else { const old = this.kit.builds[this.wi]; this.kit.builds[this.wi] = b; this.ammo[this.wi] = gunOf(b).mag; this.reload = 0; this.drop("gun", this.x, this.y, 1); const q = this.picks[this.picks.length - 1]; q.gun = old; q.left = true; this.emit({ t: "leftgun", x: this.x, y: this.y, k: gunOf(old).name }); } this.sync();
  }
  takeFind(id: string) {
    this.finds.push(id); const old = this.mods; this.mods = modsFrom(this.finds);
    const nm = Math.round((PLAYER.hp + this.mods.hp) * this.cfg.stats.hp); if (nm > this.maxHp) { this.hp += nm - this.maxHp; this.maxHp = nm; }
    if (this.mods.bellCharges > old.bellCharges) this.bellCharges++;
    if (this.mods.gadgets > old.gadgets) this.gadgets += this.mods.gadgets - old.gadgets;
    this.setChimes(false);
  }
  private setChimes(quiet: boolean) {
    for (const f of Object.keys(FAMILIES) as Family[]) if (!this.chimes.has(f) && familyCount(this.finds, f) >= 3) { this.chimes.add(f); if (!quiet) this.emit({ t: "chime", k: f }); }
  }
  heal(n: number) { const v = Math.min(this.maxHp - this.hp, n * this.cfg.stats.heal * this.cl.mend * (this.maxHp / 100)); if (v > 0) { this.hp += v; this.emit({ t: "heal", n: v, x: this.x, y: this.y }); } }

  // ================================================================ noise
  /** A sound in the world. prio: 1 step, 2 gun, 2.5 machine, 3 bell. Returns the attractor, if one was made. */
  noise(x: number, y: number, r: number, kind: Attr["kind"], prio: number, secs: number, stirAdd: number, opt: { bell?: BellId; own?: number; slow?: number; byPlayer?: boolean; pull?: boolean } = {}): Attr | null {
    if (kind !== "bell" && kind !== "tram" && this.inSmoke(x, y)) return null;
    if (this.on("downpour") && r < 9) r *= 0.6; if (kind !== "tram") r *= this.air; if (this.strange && this.odd("loudest") && r >= ODD.loudest.over) { r *= ODD.loudest.reach; if (kind === "gun" && !opt.byPlayer && r >= ODD.loudest.blast * ODD.loudest.reach) { kind = "alarm"; prio = 2.6; secs = ODD.loudest.hold; } } // a blast has a place of its own then, and they go there
    if (kind === "machine" && !opt.pull) prio = Math.min(prio, 2.3); // the job is loud, but whoever hunts you keeps hunting you
    if (opt.byPlayer) { if (this.twist === "echo") r *= 1.25; this.noiseSum += r; if (r > 5) { this.quietT = 0; this.lastLoud = { x, y }; } }
    this.stir = Math.min(5.99, this.stir + stirAdd * this.mods.stirGain);
    let a: Attr | undefined;
    if (kind === "gun") { // one shared marker for wherever the player was last loud
      a = this.attrs.find((q) => q.kind === "gun");
      if (a) { a.until = Math.max(a.until, this.t + secs); if ((r > 5 || r < 1) && !inside(a.x - x, a.y - y, 2.5) && this.tick - a.own > 9) { a.x = x; a.y = y; a.own = this.tick; this.fillField(a.field, x, y); } a.r = r; }
    }
    if (!a) {
      a = { id: this.nid++, kind, x, y, r, prio, until: this.t + secs, field: this.pool.pop() ?? new Uint16Array(this.w * this.h), bell: opt.bell ?? null, own: kind === "gun" ? this.tick : opt.own ?? 0, slow: opt.slow ?? 1 };
      this.fillField(a.field, x, y); this.attrs.push(a);
    }
    this.alert(a, x, y, r, prio);
    if (r >= 12 && kind !== "echo") for (const f of this.foes) if (f.k === "echo" && !f.dead && f.cd <= 0 && inside(f.x - x, f.y - y, r * 1.6)) { f.ai = 1; f.aiT = 1.4; f.cd = 7; }
    return a;
  }
  private alert(a: Attr, x: number, y: number, r: number, prio: number) {
    for (const f of this.foes) {
      if (f.dead || f.k === "nest" || f.stun > 0) continue;
      const deaf = f.k === "waxer", R = r * (f.st === St.sleep ? 0.6 : 1) * (f.d.hear > 1 ? Math.min(1.7, 0.7 + f.d.hear * 0.3) : f.d.hear), dx = f.x - x, dy = f.y - y, d2 = dx * dx + dy * dy;
      if (deaf && prio >= 2.9 && d2 < r * r && this.due("deaf", 0.7)) this.emit({ t: "deaf", x: f.x, y: f.y, id: f.id });
      if (d2 > R * R) continue;
      if (d2 > R * R * 0.4225 && !this.on("thinwalls") && !this.los(x, y, f.x, f.y)) continue;
      if (f.st === St.wind) continue;
      if (f.st === St.hunt && inside(f.x - this.x, f.y - this.y, 2.4) && f.tgt === 0 && prio < 9) continue; // too close to be distracted
      if (f.st === St.hunt && prio < 2.4) continue;
      if (f.st === St.lure && f.prio > prio) continue;
      if (f.d.boss && f.k !== "sexton" && prio < 3) { f.ai = f.ai || 1; f.mark = a.id; continue; }
      f.st = St.lure; f.attr = a.id; f.prio = prio; f.t = 0;
    }
  }
  fillField(out: Uint16Array, x: number, y: number) {
    let cx = Math.floor(x), cy = Math.floor(y);
    if (this.sol(cx, cy)) { // nearest open cell
      let bd = 1e9, bx = cx, by = cy;
      for (let oy = -3; oy <= 3; oy++) for (let ox = -3; ox <= 3; ox++) if (!this.sol(cx + ox, cy + oy)) { const d = (cx + ox + 0.5 - x) ** 2 + (cy + oy + 0.5 - y) ** 2; if (d < bd) { bd = d; bx = cx + ox; by = cy + oy; } }
      cx = bx; cy = by;
    }
    walk(this.solid, this.w, this.h, cx, cy, out);
  }
  attrById(id: number) { for (const a of this.attrs) if (a.id === id) return a; return null; }
  private stepAttrs() {
    for (let i = this.attrs.length - 1; i >= 0; i--) { const a = this.attrs[i]; if (this.t > a.until) { this.pool.push(a.field); this.attrs.splice(i, 1); } else if (a.prio >= 2.25 && a.kind !== "herd" && this.tick % 15 === 0) this.alert(a, a.x, a.y, a.r, a.prio); }
  }

  // ================================================================ player
  private stepPlayer(inp: Input) {
    const m = this.mods, s = this.cfg.stats;
    this.hurtT += DT; this.lastShot += DT; this.quietT += DT; this.softT += DT; this.tdCd -= DT; this.lockT -= DT;
    if (this.dashCd > 0) { this.dashCd -= DT; if (this.dashCd <= 0) this.emit({ t: "dashready" }); }
    this.hold = (inp.b & B.hold) !== 0; this.firing = (inp.b & B.fire) !== 0 && !this.carry;
    // one tick carries one aim, so a throw in the middle of a burst leaves the gun where it was
    if (this.firing && !(inp.b & (B.bell | B.gadget)) && inp.pick !== 7) { this.fireA = ((inp.aim % AIM) / AIM) * TAU; this.fireD = inp.dist / FAR; }
    const ang = ((inp.dir & 63) / 64) * TAU; this.mag = inp.mag;
    if (inp.mag) this.face = this.walkA = ang;
    if ((inp.b & B.dash) && this.dashCd <= 0 && this.dashT <= 0) {
      if (this.carry) { this.dropCell(); }
      else {
        this.dashT = PLAYER.dashTime; this.dashA = inp.mag ? ang : this.wayOut(); this.dashCd = this.dashCdMax(); this.iT = PLAYER.dashTime + 0.12; this.dashAt = this.t; onDash(this);
        this.noise(this.x, this.y, PLAYER.dashHear * m.quietStep, "gun", 1.5, 1.5, 0.004, { byPlayer: true }); this.emit({ t: "dash", x: this.x, y: this.y, a: this.dashA });
        if (m.dashShock) { this.near(this.x, this.y, 2.2, (f) => { this.hurtFoe(f, m.dashShock * s.dmg, "volt", null); f.stun = Math.max(f.stun, 0.6 + m.voltStun); }); this.emit({ t: "zap", x: this.x, y: this.y, r: 2.2 }); }
      }
    }
    if (inp.b & B.swap && this.weapons.length > 1 && !this.carry) { this.wi ^= 1; this.reload = 0; this.fireCd = 0.18; this.emit({ t: "swap", k: this.weapons[this.wi] }); if (this.ammo[this.wi] <= 0) this.startReload(); }
    let sp = 0;
    if (this.dashT > 0) {
      this.kick(); this.dashT -= DT; sp = PLAYER.dashDist / PLAYER.dashTime; this.vx = dcos(this.dashA) * sp; this.vy = dsin(this.dashA) * sp;
      this.near(this.x, this.y, 0.7, (f) => { trip(this, f); if (f.d.heavy < 3) { const a = datan2(f.y - this.y, f.x - this.x); f.kx += dcos(a) * 5; f.ky += dsin(a) * 5; } });
    } else {
      if (inp.mag) sp = this.carry ? (this.cfg.ringer === "bram" ? PLAYER.run * m.run * s.run : PLAYER.carry) * (inp.mag === 1 ? 0.6 : 1) : inp.mag === 1 ? PLAYER.creep * m.creep * (this.cfg.ringer === "wren" ? 1.25 : 1) : PLAYER.run * m.run * s.run * (this.frenzy ? 1.18 : 1);
      if (this.lockT > 0) sp *= 0.25; sp *= tugged(this);
      const tx = dcos(ang) * sp, ty = dsin(ang) * sp, k = sp ? 0.55 : 0.34;
      this.vx += (tx - this.vx) * k; this.vy += (ty - this.vy) * k;
    }
    const o = { x: this.x + this.vx * DT * 0.5, y: this.y + this.vy * DT * 0.5 };
    this.collide(o, PLAYER.r); o.x += this.vx * DT * 0.5; o.y += this.vy * DT * 0.5; this.collide(o, PLAYER.r);
    this.x = o.x; this.y = o.y; this.iT -= DT;
    this.stillT = inp.mag || this.dashT > 0 ? 0 : this.stillT + DT;
    // footsteps
    if (inp.mag && this.tick % (inp.mag === 2 ? 9 : 14) === 0) {
      const r = (inp.mag === 2 ? PLAYER.runHear : PLAYER.creepHear) * m.quietStep * (this.cfg.stats.step ?? 1) * (this.twist === "echo" ? 1.25 : 1);
      if (inp.mag === 2) { this.softT = 0; if (r > 5) this.lastLoud = { x: this.x, y: this.y }; this.noiseSum += r * 0.3; if (!this.inSmoke(this.x, this.y)) this.stir = Math.min(5.99, this.stir + 0.0012 * m.stirGain); }
      this.emit({ t: "step", x: this.x, y: this.y, r, n: inp.mag });
    }
    if (this.mods.regen) this.heal(this.mods.regen * DT);
    // rules that hurt
    if (this.on("whiteout") && this.tick % 15 === 0) { let warm = false; this.zone.lamps.forEach((l, i) => { if (l.c === 1 && this.lampsOn[i] && inside(l.x - this.x, l.y - this.y, 6.5)) warm = true; }); for (const f of this.fires) if (inside(f.x - this.x, f.y - this.y, 6)) warm = true; if (!warm) this.damage(this.zone.room[this.cell(this.x, this.y)] ? 0.08 : 0.2, null, "cold"); }
    for (const c of this.spores) if (this.tick % 15 === 0 && inside(c.x - this.x, c.y - this.y, 4)) this.damage(2.2, null, "spores", c);
    // tools
    const best = this.bellMax(); if (this.bellCharges < best) { this.bellCd += DT; if (this.bellCd >= this.bellCdMax()) { this.bellCd = 0; this.bellCharges++; this.emit({ t: "bellready" }); } } else this.bellCd = 0;
    if (inp.b & B.bell) { if (this.bellCharges > 0) this.throwBell(inp); else this.shatter(); }
    if ((inp.b & B.gadget) && this.gadget && this.gadgets > 0 && !this.carry) this.useGadget(inp);
    if (inp.b & B.trigger) this.pullTrigger();
    if (inp.pick === 7) { if (inp.aim > 253) this.grab(inp.aim === 255, inp.dist); else if (inp.aim > 1) this.pullTrigger(inp.aim - 2); else if (inp.aim === 1) { if (inp.dist === 1) this.openBag(); else if (!this.carry) { this.bench = true; this.emit({ t: "bench" }); } } else this.ring(inp); }
    if (this.tollT > 0) { this.tollT -= DT; if (this.tollT <= 0) this.emit({ t: "tollend", x: this.x, y: this.y }); }
    if (inp.pick === 6 && !this.carry && this.ammo[this.wi] < this.weapon.mag) this.startReload();
    if (!this.carry) { this.takedown(); this.stepGun(); } else if (this.tick % 12 === 0) this.noiseSum += 1;
  }
  bellMax() { return BELLS[this.bell].charges + this.mods.bellCharges; }
  damage(n: number, by: FoeE | null, how: string, from: { x: number; y: number } | null = by) {
    if (this.hp <= 0 || this.over || (this.md && this.md.out > 0)) return; // a side ride that is won stays won
    if (by && this.iT > 0) { this.emit({ t: "dodge", x: this.x, y: this.y }); onDodge(this); return; }
    if (how === "fire" && (this.mods.fireProof || this.cfg.ringer === "ash")) return;
    if (this.odd("thinskin")) n *= ODD.thinskin.you; let v = n * (by || how === "acid" || how === "spit" ? this.cfg.foeDmg * (by?.b ? bossBite(this.cl.dmg) * (by.b.hard ? 0.72 : 1) : this.cl.dmg) * this.bite() * this.odds * this.met.dmg * Math.min(3, 0.75 + 0.25 * this.press()) : how === "cold" || how === "spores" || how === "fire" ? this.maxHp / 100 : this.maxHp / 100);
    if (from) v *= guard(this, from, how);
    if (how === "acid") { if (this.t - this.acidAt < 0.4) v *= 0.3; else this.acidAt = this.t; } // wet is wet: several that burst together are not several times as bad
    if (by && this.mercy && this.hp < this.maxHp * 0.4) v *= 1 - this.mercy;
    v *= (1 - Math.min(0.6, this.mods.resist)) * (1 - this.cfg.stats.resist) * (this.stillT > 0.5 ? 1 - this.mods.armorStill : 1) * (how === "boom" || how === "acid" || how === "fire" ? 1 - Math.min(0.6, this.cfg.stats.blast ?? 0) : 1);
    this.hp -= v; this.lastHit = by ? by.k : how; if (how !== "cold" && v > 0.015 * this.maxHp) { this.hurtT = 0; this.iT = Math.max(this.iT, by ? 0.5 : 0); this.emit({ t: "hurt", x: from ? from.x : this.x, y: from ? from.y : this.y, n: v, k: how, a: from ? datan2(from.y - this.y, from.x - this.x) : undefined }); }
    if (this.hp < this.maxHp * 0.3 && this.hp > 0 && this.chimes.has("grit") && !this.standUsed) { this.standUsed = true; this.near(this.x, this.y, 6, (f) => { f.stun = Math.max(f.stun, 3); }); this.emit({ t: "laststand", x: this.x, y: this.y, r: 6 }); }
    if (this.hp <= 0 && this.mods.secondWind > this.windUsed) { this.windUsed++; this.hp = this.maxHp * 0.35; this.iT = 2; this.near(this.x, this.y, 4, (f) => { f.stun = Math.max(f.stun, 1.6); const a = datan2(f.y - this.y, f.x - this.x); f.kx += dcos(a) * 9 / f.d.heavy; f.ky += dsin(a) * 9 / f.d.heavy; }); this.emit({ t: "secondwind", x: this.x, y: this.y }); }
  }
  private down() { this.hp = 0; this.over = "down"; this.emit({ t: "down", x: this.x, y: this.y }); }

  /** the player is where this one cannot see them */
  behind(f: FoeE) { return Math.abs(angDiff(f.face, datan2(this.y - f.y, this.x - f.x))) >= 1.15; }
  /** a dash with no direction held: away from whoever is close, or on along the last steps, never toward where a shot went */
  private wayOut(): number { let bd = 9, a = this.walkA; for (const f of this.foes) if ((f.st === St.hunt || f.st === St.wind) && f.k !== "nest") { const d = (f.x - this.x) ** 2 + (f.y - this.y) ** 2; if (d < bd) { bd = d; a = datan2(this.y - f.y, this.x - f.x); } } return a; }
  private takedown() {
    if (this.tdCd > 0 || this.dashT > 0 || (this.mag === 2 && !this.veiled)) return;
    const R = PLAYER.takedownRange * this.mods.takedownR * (this.cfg.ringer === "wren" ? 1.3 : 1) * (this.veiled ? 1.35 : 1);
    let best: FoeE | null = null, bd = 99;
    this.near(this.x, this.y, R - 0.35, (f, d2) => { if ((f.st === St.sleep || f.st === St.idle || (f.st === St.lure && (f.prio >= 2.4 || this.behind(f))) || f.st === St.march || this.veiled || (f.k === "waxer" && this.behind(f))) && f.k !== "nest" && !(this.stopT > 0 && doomed(f)) && d2 < bd && this.los(this.x, this.y, f.x, f.y)) { best = f; bd = d2; } });
    if (!best) return;
    const f = best as FoeE; this.tdCd = this.veiled ? 0.2 : 0.55; this.lockT = this.veiled ? 0 : 0.22; this.takedowns++; this.charge(0.012); if (++this.quietRun === 5) { this.quietRun = 0; this.trick("ghost", f.x, f.y); } this.aimA = datan2(f.y - this.y, f.x - this.x); this.face = this.aimA;
    this.emit({ t: "takedown", x: f.x, y: f.y, a: this.aimA });
    const big = f.d.boss || f.k === "slab" || f.k === "marked";
    this.hurtFoe(f, big ? this.weapon.dmg * 8 * this.cfg.stats.dmg : 1e7, "take", null);
    if (this.mods.takedownHeal) this.heal(this.mods.takedownHeal);
    onTakedown(this); if (this.chimes.has("quiet")) this.dashCd = 0; else this.noise(this.x, this.y, 2.5, "gun", 1.2, 0.6, 0, { byPlayer: true });
  }

  // ---------------------------------------------------------------- guns
  private startReload() { if (this.reload <= 0 && !this.md?.junk) { this.reload = this.weapon.reload * this.mods.reload; this.emit({ t: "reload", n: this.reload }); } }
  dmgMul(f?: FoeE): number {
    const m = this.mods;
    let k = m.dmg * this.cfg.stats.dmg * (1 + (m.dmgPerStir + (this.cfg.ringer === "odell" ? 0.08 : 0)) * Math.floor(this.stir));
    if (this.hp < this.maxHp / 2) k *= 1 + m.lowDmg;
    if (f && (f.st === St.sleep || f.st === St.idle || f.st === St.march) && m.ambush > 1) k *= m.ambush;
    return k;
  }
  target(): FoeE | null {
    const w = this.weapon, R = w.range * this.mods.range; let best: FoeE | null = null, bv = 1e9;
    this.near(this.x, this.y, R, (f, d2) => {
      const d = Math.sqrt(d2);
      if (f.act === 1 && f.k === "moth" && d > 3) return; const aware = f.st === St.hunt || f.st === St.wind || (f.stun > 0 && f.st !== St.sleep) || (f.d.boss && f.st !== St.sleep) || f.k === "nest" || (f.k === "marked" && f.st !== St.idle);
      if (f.b && hidden(f)) return; if (this.stopT > 0 && doomed(f)) return; if (!aware && d > (f.st === St.lure ? 5 : f.k === "low" ? 0 : 4)) return;
      if (!aware && this.mag <= 1 && (d < 2.4 || f.st !== St.lure || f.prio < 2.4)) return; // leave it for a takedown: standing or creeping, the gun wakes nobody
      let v = d - (f.k === "crier" || f.k === "mender" ? 2 : 0) - (f.pulls ? 4 : 0) - (f.k === "wether" ? 1.5 : 0) - (f.k === "stilt" && f.stun > 0 ? 1.5 : 0) - (f.st === St.wind ? 1.5 : 0) + (f.k === "nest" ? 4 : 0) + (f.k === "blister" && d < 3 ? 6 : 0) + (f.k === "choir" && f.vuln <= 0 ? 6 : 0) - (f.id === this.aimId ? (w.id === "icebox" && w.kind === "spray" && f.frz <= 0 ? 6 : 1.5) : 0) + (f.frz > 0 && w.id === "icebox" && w.kind === "spray" ? 5 : 0) + (Math.abs(f.x - this.x) > 6.5 ? 4 : 0) + (f.k === "slab" && Math.abs(angDiff(f.face, datan2(this.y - f.y, this.x - f.x))) < 1.25 ? 5 : 0);
      if (v < bv && this.los(this.x, this.y, f.x, f.y)) { v += 0; bv = v; best = f; }
    });
    return best;
  }
  private stepGun() {
    if (this.md?.quiet) return; // no guns on a quiet round
    const w = this.weapon, m = this.mods;
    this.fireCd -= DT;
    if (this.reload > 0) { this.reload -= DT; if (this.reload <= 0) { this.ammo[this.wi] = w.mag; this.emit({ t: "reloaded", k: w.id }); } else { if (this.firing && this.due("dry", 0.25)) this.emit({ t: "dryfire", x: this.x, y: this.y }); return; } }
    if (this.ammo[this.wi] <= 0) { this.startReload(); return; }
    if (this.fireCd > 0 || this.lockT > 0) return;
    if (this.firing) { this.fireByHand(); return; }
    const f = this.hold ? null : this.target();
    this.aimId = f ? f.id : 0;
    if (!f) { if (this.ammo[this.wi] < w.mag * 0.5 && this.lastShot > 2.2) this.startReload(); return; }
    // lead the target a little
    const d = Math.sqrt((f.x - this.x) ** 2 + (f.y - this.y) ** 2), lead = w.speed > 0 ? d / w.speed : 0;
    this.aimA = datan2(f.y + f.vy * lead - this.y, f.x + f.vx * lead - this.x);
    this.shoot(this.aimA, f, d);
    void m;
  }
  /** Whoever stands on the line of a hand-aimed shot, with a little help: the nearest foe the line passes close to. */
  inLine(a: number, wide = 0.4): FoeE | null {
    const R = this.weapon.range * this.mods.range, c = dcos(a), n = dsin(a); let best: FoeE | null = null, bv = 1e9;
    this.near(this.x, this.y, R, (f) => {
      const dx = f.x - this.x, dy = f.y - this.y, on = dx * c + dy * n, off = Math.abs(dy * c - dx * n); if (f.b && hidden(f)) return; if (on < 0 || off > f.d.r + wide) return;
      const v = on * 0.2 + off * 2; if (v < bv && this.los(this.x, this.y, f.x, f.y)) { bv = v; best = f; }
    });
    return best;
  }
  private fireByHand() {
    const w = this.weapon, R = w.range * this.mods.range, f = this.inLine(this.fireA, w.kind === "arc" ? 1.1 : 0.4); let a = this.fireA, d = this.fireD > 0 ? this.fireD * R : R * 0.75;
    if (f && w.kind !== "lob" && !(AT_SPOT.has(w.kind) && this.fireD > 0)) { const D = Math.sqrt((f.x - this.x) ** 2 + (f.y - this.y) ** 2), lead = w.speed > 0 ? D / w.speed : 0; a = datan2(f.y + f.vy * lead - this.y, f.x + f.vx * lead - this.x); d = D; }
    this.aimA = a; if (!this.mag) this.face = a; this.shoot(a, f, d);
  }
  private shoot(a: number, f: FoeE | null, d: number) {
    const w = this.weapon, m = this.mods, g = this.rng; if (isArm(w) && !ready(this, w, a, f, d)) return; const k = this.dmgMul(f ?? undefined) * lift(this, w);
    if (w.spin) this.wound = this.lastShot < 0.35 ? Math.min(1, this.wound + 1 / (w.rate * 2.2)) : 0; this.fireCd = 1 / (w.rate * m.rate * (this.frenzy ? 2 : 1) * (1 + w.spin * this.wound)); if (!this.frenzy) this.ammo[this.wi]--; this.lastShot = 0; this.shotN++;
    const loud = w.noise * m.noise;
    this.noise(this.x, this.y, loud, "gun", 2, 3, (loud * loud) * 0.0000325 * (w.rate > 4 ? 0.62 : 1), { byPlayer: true });
    this.emit({ t: "fire", x: this.x, y: this.y, a, k: w.id, r: loud });
    const mx = this.x + dcos(a) * 0.55, my = this.y + dsin(a) * 0.55;
    const crit = g.f() < this.cfg.stats.crit; const dm = w.dmg * k * (crit ? this.cfg.stats.critDmg : 1);
    if (w.blade && this.shotN % w.blade === 0 && this.due("blade", 0.5)) this.blade(mx, my, a + g.range(-0.12, 0.12), Math.max(20 * k, Math.min(60, w.dmg * w.pellets) * 0.8 * k), w);
    if (w.gust && this.shotN % w.gust === 0 && this.due("gust", 0.8)) { this.near(this.x, this.y, 5, (q) => { const b = datan2(q.y - this.y, q.x - this.x); if (Math.abs(angDiff(a, b)) < 0.7) { q.kx += (dcos(b) * 13 * q.give) / q.d.heavy; q.ky += (dsin(b) * 13 * q.give) / q.d.heavy; shoved(q, 2.2); } }); this.emit({ t: "gust", x: this.x, y: this.y, a, r: 5 }); }
    if (w.fan && this.shotN % w.fan === 0 && this.due("fan", 1)) for (let i = 0; i < 6; i++) { const b = a + ((i + 0.5) / 6) * TAU; this.shots.push({ id: this.nid++, k: "shot", w: null, x: mx, y: my, px: mx, py: my, vx: dcos(b) * 26, vy: dsin(b) * 26, life: 0.4, age: 0, dmg: Math.max(9 * k, dm * 0.6), pierce: 2, r: 0.2, hits: [], tx: 0, ty: 0, T: 0, back: false, foe: false, crit: false, blast: 0, gun: w.split ? w : null, bounce: w.bounce, split: false, look: "light" }); }
    sideshow(this, w, a, f, dm); if (isArm(w)) { arm(this, w, a, f, d, dm, crit); return; }
    if (w.kind === "arc") { if (f) { this.arc(f, dm, w.pierce + m.arcJumps + w.bounce + w.split, this.x, this.y, w); this.extras(f, dm, w, a, null); } else { const D = w.range * m.range * 0.8; this.emit({ t: "arc", x: this.x, y: this.y, a: this.x + dcos(a) * D, r: this.y + dsin(a) * D }); } return; }
    for (let i = 0; i < w.pellets; i++) {
      const b = a + g.range(-w.spread, w.spread);
      const s: Shot = { id: this.nid++, k: w.kind === "flame" ? "flame" : w.kind === "saw" ? "saw" : w.kind === "lob" ? "lob" : "shot", w: w.id, x: mx, y: my, px: mx, py: my, vx: dcos(b) * w.speed, vy: dsin(b) * w.speed, life: w.kind === "saw" ? 2.6 : (w.range * m.range) / w.speed, age: 0, dmg: dm, pierce: w.pierce + (w.kind === "shot" ? m.pierce : 0), r: w.kind === "flame" ? 0.45 : w.kind === "saw" ? 0.42 : 0.14, hits: [], tx: 0, ty: 0, T: 0, back: false, foe: false, crit, blast: w.blast ?? 0, gun: w, bounce: w.bounce, split: false, look: w.look };
      if (s.k === "lob") { const D = this.lobD(d), near = D < this.ownR(w); s.tx = this.x + dcos(b) * D; s.ty = this.y + dsin(b) * D; s.T = near ? Math.max(0.1, D / 26) : Math.max(0.35, D / w.speed); s.life = s.T; s.vx = (s.tx - mx) / s.T; s.vy = (s.ty - my) / s.T; }
      this.shots.push(s);
    }
  }
  /** how far off a lobbed charge comes down when it is meant for d */
  private lobD(d: number) { return clamp(d, 0.9, this.weapon.range); }
  /** a charge that lands nearer than this would catch whoever fired it, so it does not go off. 0 for a gun that lobs nothing */
  ownR(w: Gun = this.weapon) { return w.kind !== "lob" ? 0 : Math.max((w.blast ?? 0) * this.mods.blastR, w.stove ? 2.3 : 0) + 0.3; }
  /** where a shot toward a, d meters out, would go off, or null for a gun that makes no blast. Small pops never hurt you, so they are never bad */
  lands(a: number, d: number): Reach | null {
    const w = this.weapon; if (w.kind === "lob") { const D = this.lobD(d); return this.reachAt(this.x + dcos(a) * D, this.y + dsin(a) * D, (w.blast ?? 0) * this.mods.blastR, "blast"); }
    if (AT_SPOT.has(w.kind)) { const tar = w.kind === "tar", D = clamp(d, 0.9, w.kind === "sentry" ? 3 : w.range * this.mods.range); return this.reachAt(this.x + dcos(a) * D, this.y + dsin(a) * D, tar ? ARM.tarR : 0.6, tar && w.burn ? "fire" : "pop"); }
    if (!w.pop) return null; const f = this.inLine(a), D = f ? Math.sqrt((f.x - this.x) ** 2 + (f.y - this.y) ** 2) : 0; return f && D ? this.reachAt(f.x, f.y, w.pop * this.mods.blastR, "pop") : null;
  }
  /** what a blast or a fire at a spot covers, and whether the player would stand in it, or beside a drum or car it sets off */
  reachAt(x: number, y: number, r: number, k: Reach["k"]): Reach {
    let bad: Reach["bad"] = k !== "pop" && inside(x - this.x, y - this.y, r + 0.3) ? "you" : "";
    if (!bad) for (const h of this.haz) if ((h.k === "drum" ? h.st === 0 : h.k === "car" && (h.st === 1 || h.st === 2) && k === "blast") && inside(h.x - x, h.y - y, r + (h.k === "car" ? 1.6 : 0.4)) && inside(h.x - this.x, h.y - this.y, (h.k === "car" ? 5.5 : DRUM_R) * this.mods.blastR + 0.2)) bad = h.k as "drum" | "car";
    return { x, y, r, k, bad };
  }
  /** Fired point blank: the charge has no room to go off, so it hits like a thrown brick and shoves whoever is there out of arm's reach. */
  private thud(s: Shot, w: Gun | null) {
    const a = datan2(s.ty - this.y, s.tx - this.x); let f: FoeE | null = null, bd = 99; this.near(s.x, s.y, 1, (q, d2) => { if (d2 < bd) { bd = d2; f = q; } }); const hit = f as FoeE | null; this.emit({ t: "thud", x: s.x, y: s.y, a, r: 2, n: hit ? 1 : 0 });
    this.near(s.x, s.y, 2, (q) => { const own = q === hit, b = own ? a : datan2(q.y - this.y, q.x - this.x), v = (own ? 21 : 16) / q.d.heavy; if (!q.d.boss && q.k !== "nest") { q.kx += dcos(b) * v; q.ky += dsin(b) * v; q.stun = Math.max(q.stun, own ? 0.7 : 0.4); } if (w) { q.by = w; q.byT = this.t; } this.hurtFoe(q, s.dmg * (own ? 1.25 : 0.5), "blade", b); });
    if (hit && w) { this.hitN++; this.extras(hit, s.dmg * 0.6, w, a, null); }
  }
  due(k: string, secs: number) { if ((this.rest[k] ?? 0) > this.t) return false; this.rest[k] = this.t + secs; return true; }
  /** a thrown blade that comes off walls */
  blade(x: number, y: number, a: number, dmg: number, gun: Gun | null) { if (this.shots.length > 160) return; this.shots.push({ id: this.nid++, k: "shot", w: null, x, y, px: x, py: y, vx: dcos(a) * 16, vy: dsin(a) * 16, life: 1.15, age: 0, dmg, pierce: 4, r: 0.32, hits: [], tx: 0, ty: 0, T: 0, back: false, foe: false, crit: false, blast: 0, gun: null, bounce: 3, split: true, look: "saw" }); void gun; }
  /** what welded junk and a second gun do to whoever is hit */
  extras(f: FoeE, dm: number, w: Gun, a: number, s: Shot | null) {
    extra(this, f, dm, w, a);
    if (w.burn && (w.burn >= 1 || this.rng.f() < w.burn) && !f.dead) this.ignite(f, w.hot || 13);
    if (w.jump) { let o: FoeE | null = null, bd = 99; this.near(f.x, f.y, 3.6, (q, d2) => { if (q !== f && d2 < bd) { bd = d2; o = q; } }); if (o) this.arc(o, dm * w.jumpK, w.jump - 1, f.x, f.y); }
    if (w.pop) this.pop(f.x, f.y, w.pop, dm * w.popK, "pop");
    if (w.chill && !f.dead) { f.slow = Math.max(f.slow, 1.3); f.cold++; if (f.cold >= 6 - w.chill && f.cd < 90) { f.cold = 0; daze(f, f.d.boss ? 0.25 : 1.1); this.emit({ t: "frost", x: f.x, y: f.y, r: 0.7 }); } }
    if (w.glue) f.slow = Math.max(f.slow, w.glue); if (w.paint) f.paint = w.paint; if (w.lift && !f.d.boss && this.rng.f() < w.lift && daze(f, 0.9)) { this.emit({ t: "lifted", x: f.x, y: f.y }); }
    if (w.yank) { let left = w.yank; this.near(f.x, f.y, 4.6, (q) => { if (left <= 0 || q === f || q.d.boss) return; left--; daze(q, 0.45); const a = datan2(f.y - q.y, f.x - q.x); q.kx += (dcos(a) * 8) / q.d.heavy; q.ky += (dsin(a) * 8) / q.d.heavy; }); }
    if (w.honey && this.hitN % w.honey === 0) this.noise(f.x, f.y, 9, "bell", 2.7, 1.6, 0, {}); if (w.storm && this.hitN % w.storm === 0 && this.due("storm", 2.6)) this.strike();
    if (w.tick && this.hitN % w.tick === 0 && this.clocks.length < 3 && this.due("clock", 2.8)) this.clock(f.x, f.y);
    if (s && w.split && !s.split && this.shots.length < 160) { s.split = true; for (let i = 0; i < w.split; i++) { const q = a + (i % 2 ? -1 : 1) * (0.42 + 0.3 * (i >> 1)), v = Math.max(12, w.speed * 0.8); this.shots.push({ ...s, id: this.nid++, k: s.k === "lob" ? "lob" : "shot", r: Math.min(0.42, s.r), px: s.x, py: s.y, vx: dcos(q) * v, vy: dsin(q) * v, life: Math.max(0.3, (w.range * 0.6) / v), age: 0, dmg: s.dmg * 0.5, hits: [f.id], split: true, look: s.k === "saw" ? "saw" : s.look }); } }
  }
  /** a small bang that can set things off. Only a clock left ticking hurts the player */
  pop(x: number, y: number, r: number, dmg: number, k: "pop" | "bang" | "clock" | "fireworks") {
    const R = r * this.mods.blastR; this.emit({ t: "pop", x, y, r: R, k }); this.noise(x, y, 11, "gun", 2, 1.2, 0.002, {}); this.near(x, y, R, (f, d2) => { this.hurtFoe(f, dmg * this.mods.blastDmg * (1 - 0.4 * Math.min(1, Math.sqrt(d2) / R)), "blast", datan2(f.y - y, f.x - x), false, 1.3); }); for (const h of this.haz) if (inside(h.x - x, h.y - y, R + 0.3)) this.hurtHaz(h, k === "pop" ? 6 : 20, 0.05);
    if (k === "clock" && this.iT <= 0 && inside(x - this.x, y - this.y, R)) this.damage(OWN.clock * (1 - 0.6 * (Math.sqrt((x - this.x) ** 2 + (y - this.y) ** 2) / R)), null, "boom", { x, y });
  }
  private clock(x: number, y: number) { const a = this.noise(x, y, 11, "bell", 3, 2.6, 0, {}); this.clocks.push({ x, y, at: this.t + 2.6, attr: a?.id ?? 0 }); this.emit({ t: "clock", x, y, n: 2.6 }); }
  private stepClocks() {
    for (let i = this.swells.length - 1; i >= 0; i--) { const q = this.swells[i]; if (this.t < q.at) continue; this.swells.splice(i, 1); this.blast(q.x, q.y, q.r, q.dmg, "acid"); }
    for (let i = this.clocks.length - 1; i >= 0; i--) { const q = this.clocks[i]; if (this.t < q.at) continue; this.clocks.splice(i, 1); this.pop(q.x, q.y, 2.5, 48 * this.cfg.stats.dmg, "clock"); }
    for (let i = this.pops.length - 1; i >= 0; i--) { const q = this.pops[i]; if (this.t < q.at) continue; this.pops.splice(i, 1); this.pop(q.x, q.y, q.r, q.dmg, "fireworks"); }
  }
  /** What a piece of junk does to the street around a point: on a bell once a second, on a gadget when it works. k: how strong. */
  burst(p: PartId, x: number, y: number, k: number) {
    const dm = this.cfg.stats.dmg * k, g = this.rng, fling = (R: number, v: number) => this.near(x, y, R, (f) => { const a = datan2(f.y - y, f.x - x); f.kx += (dcos(a) * v) / f.d.heavy; f.ky += (dsin(a) * v) / f.d.heavy; });
    this.emit({ t: "partburst", x, y, k: p, r: 3, n: k });
    switch (p) {
      case "saw": { const a = g.f() * TAU, n = k > 0.7 ? 6 : 3; for (let i = 0; i < n; i++) this.blade(x, y, a + (i / n) * TAU, 24 * this.cfg.stats.dmg, null); break; }
      case "nails": { const a = g.f() * TAU, n = k > 0.7 ? 14 : 8; for (let i = 0; i < n; i++) { const q = a + (i / n) * TAU; this.shots.push({ id: this.nid++, k: "shot", w: "nailer", x, y, px: x, py: y, vx: dcos(q) * 24, vy: dsin(q) * 24, life: 0.24, age: 0, dmg: 13 * this.cfg.stats.dmg, pierce: 1, r: 0.14, hits: [], tx: 0, ty: 0, T: 0, back: false, foe: false, crit: false, blast: 0, gun: null, bounce: 0, split: true, look: "" }); } break; }
      case "battery": this.near(x, y, 3, (f) => { this.hurtFoe(f, 20 * dm, "volt", null); f.stun = Math.max(f.stun, 0.5 * k + this.mods.voltStun); }); this.emit({ t: "zap", x, y, r: 3 }); break;
      case "petrol": if (k > 0.7 || this.fires.length < 24) this.fire(x + g.range(-0.8, 0.8), y + g.range(-0.8, 0.8), 1.7 + k * 0.6, 1.6 + 2.5 * k, 20 * this.cfg.stats.dmg); break;
      case "spring": fling(3.4, 13 * k + 3); this.near(x, y, 3.4, (f) => this.hurtFoe(f, 9 * dm, "blast", datan2(f.y - y, f.x - x), false, 1.2)); break;
      case "magnet": this.near(x, y, 6.5, (f) => { if (f.d.boss) return; const dx = x - f.x, dy = y - f.y, d = Math.sqrt(dx * dx + dy * dy) || 1, v = Math.min(9, d * 3) * (0.5 + 0.5 * k); f.kx += ((dx / d) * v) / f.d.heavy; f.ky += ((dy / d) * v) / f.d.heavy; f.slow = Math.max(f.slow, 0.6); }); break;
      case "frost": this.near(x, y, 3.1, (f) => { f.slow = Math.max(f.slow, 2.4); f.stun = Math.max(f.stun, (f.d.boss ? 0.3 : 0.9) * k); }); this.emit({ t: "frost", x, y, r: 3.1 }); break;
      case "fireworks": for (let i = 0; i < (k > 0.7 ? 4 : 1); i++) { const a = g.f() * TAU, d = g.range(0.4, 2.4); this.pops.push({ x: x + dcos(a) * d, y: y + dsin(a) * d, at: this.t + 0.12 + i * 0.14, r: 1.8, dmg: 42 * this.cfg.stats.dmg }); } break;
      case "pillow": this.traps = this.traps.filter((q) => q.k !== "smoke" || !inside(q.x - x, q.y - y, 1) || q.r > 3); this.traps.push({ id: this.nid++, k: "smoke", x, y, r: 2.6, until: this.t + (k > 0.7 ? 5 : 1.6), t: 0, cells: [] }); break;
      case "clock": if (this.clocks.length < 4) this.clock(x, y); break;
      case "mirror": if (k > 0.7) { const o = this.landing(x + g.range(-5, 5), y + g.range(-5, 5)); this.ringBell(o.x, o.y, "hand", true); } break;
      case "dice": this.burst(g.pick(this.junk.filter((q) => q !== "dice" && q !== "mirror")), x, y, k); break;
      case "anvil": this.near(x, y, 2.7, (f) => { this.hurtFoe(f, 62 * dm, "blast", datan2(f.y - y, f.x - x), false, 1.2); f.stun = Math.max(f.stun, 0.4 * k); }); this.emit({ t: "slam", x, y, r: 2.7 }); break;
      case "glue": this.near(x, y, 3.6, (f) => { f.slow = Math.max(f.slow, 5); f.vx *= 0.2; f.vy *= 0.2; }); break;
      case "soap": this.near(x, y, 3.6, (f) => { const a = g.f() * TAU; f.kx += (dcos(a) * 9) / f.d.heavy; f.ky += (dsin(a) * 9) / f.d.heavy; f.stun = Math.max(f.stun, (f.d.boss ? 0.2 : 0.8) * k); }); break;
      case "scope": case "paint": this.near(x, y, 5, (f) => { f.paint = 6; }); break;
      case "piggy": { let n = 0; this.near(x, y, 4, () => n++); if (n >= 3 && (k > 0.7 || g.f() < 0.4)) this.drop("scrap", x, y, k > 0.7 ? 1 + Math.min(4, n >> 2) : 1); break; }
      case "chain": this.near(x, y, 4.5, (f) => { if (f.d.boss) return; f.slow = Math.max(f.slow, 2.5); const a = datan2(y - f.y, x - f.x); f.kx += (dcos(a) * 5) / f.d.heavy; f.ky += (dsin(a) * 5) / f.d.heavy; }); this.near(x, y, 4.5, (f) => this.hurtFoe(f, 8 * dm, "blade", null)); break;
      case "balloon": this.near(x, y, 3.4, (f) => { f.stun = Math.max(f.stun, (f.d.boss ? 0.3 : 1.5) * k); this.emit({ t: "lifted", x: f.x, y: f.y }); }); break;
      case "flywheel": this.near(x, y, 3.8, (f) => { const a = datan2(f.y - y, f.x - x) + 1.5; f.kx += (dcos(a) * 9) / f.d.heavy; f.ky += (dsin(a) * 9) / f.d.heavy; this.hurtFoe(f, 11 * dm, "blade", a, false, 0.8); }); break;
      case "boomerang": { const a = g.f() * TAU; for (let i = 0; i < 2; i++) { this.blade(x, y, a + i * 3.141592653589793, 34 * this.cfg.stats.dmg, null); this.shots[this.shots.length - 1].gun = HOME; } break; }
      case "fangs": { let n = 0; this.near(x, y, 4, (f) => { n++; this.hurtFoe(f, 9 * dm, "bell", null); }); if (n) this.heal(Math.min(9, n * 0.8) * k); break; }
      case "honey": this.noise(x, y, 15, "bell", 3, 2, 0, {}); break;
      case "ivy": this.traps.push({ id: this.nid++, k: "caltrops", x, y, r: 2.6, until: this.t + (k > 0.7 ? 9 : 2), t: 0, cells: [] }); break;
      case "foghorn": fling(5, 15 * k + 4); this.near(x, y, 5, (f) => { f.stun = Math.max(f.stun, 0.3 * k); }); this.emit({ t: "gust", x, y, r: 5 }); break;
      case "domino": { let f: FoeE | null = null, bd = 99; this.near(x, y, 4, (q, d2) => { if (d2 < bd) { bd = d2; f = q; } }); if (f) this.arc(f, 34 * dm, 6, x, y); break; }
      case "disco": { let n = 5; this.near(x, y, 8, (f) => { if (n-- <= 0) return; this.emit({ t: "arc", x, y, a: f.x, r: f.y }); this.hurtFoe(f, 30 * dm, "volt", null); f.stun = Math.max(f.stun, 0.5 * k); }); break; }
      case "candle": for (let i = 0; i < (k > 0.7 ? 4 : 2); i++) this.spirit(x, y); break;
      case "vane": if (k > 0.7 || g.f() < 0.4) this.strike(); break;
    }
  }

  // ---------------------------------------------------------------- the signature move, and tricks
  get veiled() { return this.tollT > 0 && this.cfg.ringer === "wren"; }
  get frenzy() { return this.tollT > 0 && this.cfg.ringer === "odell"; }
  charge(n: number) { if (this.tollT > 0) return; const was = this.toll; this.toll = Math.min(1, this.toll + n * (this.chimes.has("loud") ? 1.15 : 1)); if (was < 1 && this.toll >= 1) this.emit({ t: "tollready" }); }
  /** the big one: every Ringer has their own */
  private ring(inp: Input) {
    if (this.toll < 1 || this.carry) return; this.toll = 0; this.tolls++; const x = this.x, y = this.y; let r = 9; const n = this.count(() => { r = ringToll(this, inp); });
    this.iT = Math.max(this.iT, 0.8); this.emit({ t: "toll", x, y, r, k: this.cfg.ringer, n });
  }
  /** kills that happen while fn runs */
  private count(fn: () => void): number { const was = this.kills; fn(); return this.kills - was; }
  /** a clever kill: points, less for each repeat, and a push toward the signature move */
  trick(id: TrickId, x: number, y: number) {
    const n = (this.tricks[id] = (this.tricks[id] ?? 0) + 1), pts = Math.round((TRICKS[id].score / Math.min(2, n)) * this.mult); this.sc.tricks += pts; this.charge(n === 1 ? 0.14 : 0.07); this.addXp(n === 1 ? 14 : 5); this.emit({ t: "trick", x, y, k: id, n: pts, r: n });
  }

  // ---------------------------------------------------------------- the bench and the trader's table
  /** pick: 1 join aim and dist, 2 swap spare gun aim into hand dist, 3 take a spare apart, 4 press the junk at the places in aim into a gun, 5 done, 6 pry piece dist off gun aim */
  private atBench(inp: Input) {
    const k = this.kit, i = inp.aim, j = inp.dist; if (!inp.pick) return; const was = [...this.guns];
    if (inp.pick === 5) { this.bench = false; this.emit({ t: "benchend" }); return; }
    if (inp.pick === 1) { const w = weld(k, this.bell, this.gadget, i, j); if (!w.ok) return; const made = w.hybrid ?? w.recipe; if (made) { if (!this.welds.includes(made)) this.welds.push(made); this.trick("weld", this.x, this.y); } this.emit({ t: "weld", k: w.name, x: this.x, y: this.y, n: made ? 1 : 0, r: w.recipe ? 1 : 0 }); if (w.back?.length) this.stow(w.back); }
    else if (inp.pick === 2) { const a = k.guns[i - AT.spare], b = k.builds[j]; if (!a || j > 1) return; if (b) { k.guns[i - AT.spare] = b; k.builds[j] = a; } else { k.guns.splice(i - AT.spare, 1); k.builds.push(a); } this.emit({ t: "swap", k: gunOf(a).id }); }
    else if (inp.pick === 6) { const g = isGun(i) ? gunAt(k, i) : null, p = g?.parts[j]; if (!g || !p || this.scrap < PRY_COST) return; g.parts.splice(j, 1); this.scrap -= PRY_COST; if (k.parts.length < BAG_PARTS) k.parts.push(p); else this.dropPart(this.x, this.y, p); this.emit({ t: "pried", k: PARTS[p].name, x: this.x, y: this.y, n: PRY_COST }); }
    else if (inp.pick === 3) { const a = k.guns[i - AT.spare]; if (!a) return; k.guns.splice(i - AT.spare, 1); if (a.own) { this.sendHome(a); this.sync(); return; } this.stow(a.parts); this.scrap += a.b ? 14 : 7; this.emit({ t: "apart", n: a.b ? 14 : 7 }); }
    else if (inp.pick === 4) { // the junk press: aim says which pieces, one bit each. Nothing goes in without a place for what comes out
      if (k.guns.length >= BAG_GUNS && k.builds.length > 1) return; const at = k.parts.map((_, n) => n).filter((n) => (inp.aim >> n) & 1); if (at.length !== PRESS) return; const got = pull(this.rng, this.pressOdds(at)), b: Build = { ...plain(got.w), parts: got.part ? [got.part] : [], slots: foundSlots(this.cfg.spec.line), made: true };
      k.parts = k.parts.filter((_, n) => !at.includes(n)); if (k.builds.length < 2) k.builds.push(b); else k.guns.push(b); this.emit({ t: "pressed", k: gunOf(b).name, x: this.x, y: this.y, n: k.builds.includes(b) ? k.builds.indexOf(b) : AT.spare + k.guns.length - 1, r: got.ahead ? 1 : 0 });
    }
    this.sync(); this.ammo = this.guns.map((g, n) => (was[n] === g ? this.ammo[n] ?? g.mag : g.mag)); if (was[this.wi] !== this.guns[this.wi]) this.reload = 0;
  }
  /** junk off a gun: into the bag, and what does not fit lies at your feet */
  private stow(ps: readonly PartId[]) { for (const p of ps) if (this.kit.parts.length < BAG_PARTS) this.kit.parts.push(p); else this.dropPart(this.x, this.y, p); }
  /** no room for another piece of junk, on you or on whoever carries for you */
  get stuffed(): boolean { const k = this.kit; return k.parts.length >= BAG_PARTS && !(k.sack && k.sack.parts.length < this.load.junk); }
  /** what the haulers along can carry, all told */ get load(): { junk: number; guns: number } { let junk = 0, guns = 0; for (const a of this.crew) if (a.mate === "hauler" && !a.dead) { junk += Math.round(HAULER.junk(a.lv ?? 1) * (a.k2 ?? 1)); guns += HAULER.guns; } return { junk, guns }; }
  /** who has what your bag had no room for */ get porter(): string { return this.crew.find((a) => a.mate === "hauler" && !a.dead)?.name ?? "Your hauler"; }
  /** what the press would make of the junk at these places */
  pressOdds(at: readonly number[]) { const k = this.kit; return oddsOf(at.map((n) => k.parts[n]), streetPool(this.cfg.spec.line, this.cfg.pool, this.cfg.ranked), new Set([...k.builds, ...k.guns].flatMap((b) => (b.b ? [b.a, b.b] : [b.a])))); }
  /** A gun from home is never scrapped in the street: it goes back as it is, with what was welded to it on the way, and pays nothing. */
  private sendHome(b: Build) { (this.kit.sent ??= []).push(b); this.emit({ t: "senthome", k: gunOf(b).name, x: this.x, y: this.y }); }
  // ---------------------------------------------------------------- the bag
  private openBag() { this.bag = true; this.emit({ t: "bag" }); }
  /** the gun at a place: the bench's numbers, and from AT.ground on the guns lying within reach */
  gunIn(i: number): Build | null { return i >= AT.ground ? this.ground()[i - AT.ground]?.gun ?? null : gunAt(this.kit, i); }
  /** guns within reach on the street, the one on offer first. Nothing while the arms are full */
  ground(): Pick[] { if (this.carry) return []; const near = this.picks.filter((q) => q.k === "gun" && q.t > 0.35 && inside(q.x - this.x, q.y - this.y, REACH + (q === this.floor ? 0.4 : 0))).sort((a, b) => a.id - b.id), f = this.floor, i = f ? near.indexOf(f) : -1; if (i > 0) { near.splice(i, 1); near.unshift(f!); } return near.slice(0, 4); }
  /** pick: 1 the gun at aim and the one at dist trade places, or it moves to an empty one. 2 puts what is at aim on the ground. 3 scraps it. 4 scraps all the junk. 5 closes. There is always a gun left in hand */
  private inBag(inp: Input) {
    const k = this.kit, i = inp.aim, j = inp.dist, was = [...this.guns], had = [...this.ammo], held = was[this.wi]; if (!inp.pick) return;
    if (inp.pick === 5) { this.bag = false; this.emit({ t: "bagend" }); return; }
    if (inp.pick === 4) { const n = k.parts.length; if (!n) return; k.parts.length = 0; this.scrap += n * JUNK_SCRAP; this.emit({ t: "scrapped", n: n * JUNK_SCRAP, k: "junk" }); return; }
    if (i >= AT.part && i < AT.ground) {
      const p = k.parts[i - AT.part]; if (!p || (inp.pick !== 2 && inp.pick !== 3)) return; k.parts.splice(i - AT.part, 1);
      if (inp.pick === 3) { this.scrap += JUNK_SCRAP; this.emit({ t: "scrapped", n: JUNK_SCRAP, k: "junk" }); } else { this.dropPart(this.x, this.y, p); this.picks[this.picks.length - 1].left = true; this.emit({ t: "putdown", k: PARTS[p].name, x: this.x, y: this.y }); } return;
    }
    const a = this.gunIn(i); if (!a || (inp.pick === 1 && (i === j || (i >= AT.ground && j >= AT.ground)))) return; const lone = k.builds.length < 2 && !k.guns.length;
    const set = (n: number, b: Build | null) => { if (n >= AT.ground) { const q = this.ground()[n - AT.ground]; this.shut(q); if (b) q.gun = b; else { this.picks.splice(this.picks.indexOf(q), 1); if (this.floor === q) this.floor = null; } } else { const l = n < 2 ? k.builds : k.guns, o = n < 2 ? n : n - AT.spare; if (b) l[Math.min(o, l.length)] = b; else l.splice(o, 1); } };
    if (inp.pick === 1) {
      if (j > 1 && j !== AT.spare && j !== AT.spare + 1 && !(j >= AT.ground && this.gunIn(j))) return; const b = this.gunIn(j); if (!b && i < 2 && k.builds.length < 2) return;
      // into an empty place: it goes there first and leaves the old one after
      if (b) { set(i, b); set(j, a); } else { set(i, null); set(j, a); } this.emit({ t: "swap", k: gunOf(a).id });
    } else if (inp.pick === 2 || inp.pick === 3) {
      if (i >= AT.ground || (i < 2 && lone)) return; set(i, null); if (!k.builds.length) k.builds.push(k.guns.shift()!);
      if (inp.pick === 3 && a.own) this.sendHome(a); else if (inp.pick === 3) { const n = a.b ? 14 : 7; this.stow(a.parts); this.scrap += n; this.emit({ t: "scrapped", n, k: gunOf(a).name }); }
      else { this.drop("gun", this.x, this.y, 1); const q = this.picks[this.picks.length - 1]; q.gun = a; q.t = 1; this.emit({ t: "putdown", k: gunOf(a).name, x: this.x, y: this.y }); }
    } else return;
    this.sync(); const old = this.guns.map((g) => was.indexOf(g)); this.ammo = this.guns.map((g, n) => (old[n] >= 0 ? had[old[n]] ?? g.mag : g.mag)); if (held !== this.guns[this.wi]) { const n = this.guns.indexOf(held); if (n >= 0) this.wi = n; else this.reload = 0; } this.offerFloor();
  }
  private stock(): Good[] {
    const g = this.rng, all: Good[] = [{ kind: "heal", cost: 12, name: "Bandages", line: "Restores 45 health", sold: false }, { kind: "refill", cost: 10, name: "Bell and gadget refill", line: "Both full again", sold: false }, { kind: "toll", cost: 18, name: "A tuning fork", line: "Your big move is ready at once", sold: false }];
    const p = this.rollPart("chest"), junk: Good = { kind: "junk", cost: { plain: 16, good: 26, rare: 40 }[TIER_OF[p]], name: PARTS[p].name, line: PARTS[p].gun, part: p, sold: false }, b = this.rollGun(true), gun: Good = { kind: "gun", cost: (b.b ? 48 : 32) + b.parts.length * 8, name: gunOf(b).name, line: gunOf(b).line, gun: b, sold: false };
    return [{ kind: "find", cost: 26, name: "A find of your choice", line: "Pick one of three", sold: false }, gun, junk, g.pick(all)];
  }
  /** would it do anything now: nobody pays for bandages when nothing hurts */
  wants(k: Good["kind"]): boolean { return k === "heal" ? this.hp < this.maxHp - 1 : k === "refill" ? this.bellCharges < this.bellMax() || (!!this.gadget && this.gadgets < pocket(this)) : k === "toll" ? this.toll < 1 && this.tollT <= 0 : true; }
  /** pick: 1 to 4 buys, 5 leaves */
  private atTable(p: number) {
    const d = this.deal!; if (!p) return; if (p === 5 || !this.trader) { this.deal = null; if (this.trader) this.trader.away = true; this.emit({ t: "dealend" }); return; } const q = d[p - 1]; if (!q || q.sold) return; if (this.scrap < q.cost || !this.wants(q.kind)) { this.emit({ t: this.scrap < q.cost ? "short" : "noneed", k: q.kind, n: Math.max(0, q.cost - this.scrap) }); return; }
    this.scrap -= q.cost; q.sold = true; this.emit({ t: "traded", x: this.trader.x, y: this.trader.y, k: q.kind, n: q.cost });
    if (q.kind === "find") this.openDraft(); else if (q.kind === "heal") this.heal(45); else if (q.kind === "junk") this.dropPart(this.x, this.y, q.part); else if (q.kind === "gun") this.takeGun(q.gun!); else if (q.kind === "refill") { this.bellCharges = this.bellMax(); if (this.gadget) this.gadgets = Math.max(this.gadgets, pocket(this)); } else this.charge(1);
    if (d.every((o) => o.sold)) { this.trader.used = true; this.deal = null; this.emit({ t: "dealend" }); }
  }
  onHit(f: FoeE, dm: number, a: number, how: "shot" | "blade", w: Gun | null, s: Shot) {
    const m = this.mods; if (w?.luck && this.rng.f() < w.luck) { dm *= 3; this.emit({ t: "lucky", x: f.x, y: f.y }); } if (w && w !== SEEK) { f.by = w; f.byT = this.t; }
    this.hurtFoe(f, dm, how, a, false, (w ? w.knock : 0.2) * m.knock); if (w) this.extras(f, dm, w, a, s);
    this.hitN++;
    if (m.ignite && this.rng.f() < m.ignite) this.ignite(f);
    if (m.chain && this.rng.f() < m.chain) { let o: FoeE | null = null, bd = 99; this.near(f.x, f.y, 3.4, (q, d2) => { if (q !== f && d2 < bd) { bd = d2; o = q; } }); if (o) this.arc(o, dm * 0.7, 1, f.x, f.y); }
    if (this.chimes.has("volt") && this.hitN % 10 === 0) this.strike();
  }
  private strike() {
    let best: FoeE | null = null, bn = 0;
    for (const f of this.foes) { if (f.dead || !inside(f.x - this.x, f.y - this.y, 16)) continue; let n = 0; this.near(f.x, f.y, 2, () => n++); if (n > bn) { bn = n; best = f; } }
    if (!best) return; const b = best as FoeE;
    this.emit({ t: "bolt", x: b.x, y: b.y }); this.near(b.x, b.y, 2, (f) => { this.hurtFoe(f, 34 * this.cfg.stats.dmg, "volt", null); f.stun = Math.max(f.stun, 0.4 + this.mods.voltStun); });
  }
  arc(f: FoeE, dmg: number, jumps: number, sx: number, sy: number, by: Gun | null = null) {
    const seen = new Set<number>(); let cur: FoeE | null = f, x = sx, y = sy;
    for (let j = 0; cur && j <= jumps; j++) {
      seen.add(cur.id); const c: FoeE = cur;
      this.emit({ t: "arc", x, y, a: c.x, r: c.y }); x = c.x; y = c.y;
      if (by) { c.by = by; c.byT = this.t; } const wet = c.soak > 0 || this.wet(c.x, c.y); this.hurtFoe(c, dmg * (wet ? 1.5 : 1), "volt", null); daze(c, 0.22 + this.mods.voltStun);
      dmg *= 0.86; let nx: FoeE | null = null, bd = 1e9; const R = wet ? 5.4 : 3.6;
      this.near(x, y, R, (q, d2) => { if (!seen.has(q.id) && d2 < bd) { bd = d2; nx = q; } });
      cur = nx;
    }
    this.hitN++;
  }
  wet(x: number, y: number) { if (soaked(this, x, y)) return true; if (this.on("downpour") && !this.zone.room[this.cell(x, y)]) return true; for (const h of this.haz) if ((h.k === "cable" && inside(h.x - x, h.y - y, 2.6)) || (h.k === "hydrant" && h.st > 0 && inside(h.x - x, h.y - y, this.soak(h)))) return true; return false; }
  /** how far the water of a burst hydrant has spread, m */
  soak(h: Haz) { return h.k !== "hydrant" || !h.st ? 0 : h.t < 3 ? 1.4 + h.t * 1.1 : h.t > 34 ? Math.max(0, 4.7 - (h.t - 34) * 0.6) : 4.7; }
  ignite(f: FoeE, dps = 13, secs = 3) { const k = this.mods.fireDmg * this.cfg.stats.dmg * (this.cfg.ringer === "ash" ? 1.06 : 1); f.burn = Math.max(f.burn, secs * this.mods.fireTime); f.burnDps = Math.max(f.burnDps, dps * k); }

  // ---------------------------------------------------------------- bells and gadgets
  /** Where a tapped bell goes when the player does not aim: a hazard with room around it, or open floor away from the crowd. */
  autoThrow(R: number): { x: number; y: number } {
    let bx = this.x, by = this.y, bv = -1e9, cx = 0, cy = 0, cn = 0;
    this.near(this.x, this.y, 12, (f) => { if (f.st === St.hunt || f.st === St.wind) { cx += f.x; cy += f.y; cn++; } });
    const away = cn ? datan2(this.y - cy / cn, this.x - cx / cn) : this.face + 3.141592653589793;
    const test = (x: number, y: number, bonus: number) => {
      if (this.sol(Math.floor(x), Math.floor(y))) return;
      const d = Math.sqrt((x - this.x) ** 2 + (y - this.y) ** 2); if (d > R || d < 3.5) return;
      const pf = this.playerField[this.cell(x, y)]; if (pf === 65535) return;
      const a = datan2(y - this.y, x - this.x), side = Math.abs(angDiff(away, a)); // best is past or beside the crowd, not along the way out
      const v = bonus + Math.min(d, 9) * 0.35 + side * 0.9; if (v > bv) { bv = v; bx = x; by = y; }
    };
    for (const h of this.haz) if ((h.k === "drum" && !h.st) || (h.k === "car" && h.st < 3) || (h.k === "cable" && h.charge > 8) || (h.k === "oil" && !h.st) || ((h.k === "crane" || h.k === "fall" || h.k === "hydrant") && !h.st)) { const d = Math.sqrt((h.x - this.x) ** 2 + (h.y - this.y) ** 2); const safe = h.k === "drum" ? 5.9 : h.k === "car" ? 6.5 : 4; if (d > safe) for (let k = 0; k < 4; k++) test(h.x + [1.1, -1.1, 0, 0][k] * (h.k === "car" ? 2 : 1), h.y + [0, 0, 1.1, -1.1][k] * (h.k === "car" ? 2 : 1), 5); }
    for (let i = 0; i < 16; i++) for (const q of [0.55, 0.8, 1]) test(this.x + dcos((i / 16) * TAU) * R * q, this.y + dsin((i / 16) * TAU) * R * q, 0);
    return { x: bx, y: by };
  }
  private throwBell(inp: Input) {
    const R = PLAYER.bellThrow * this.mods.bellThrow; let tx: number, ty: number;
    if (inp.dist > 0) { const a = (inp.aim / AIM) * TAU, d = Math.min(R, (inp.dist / FAR) * R); tx = this.x + dcos(a) * d; ty = this.y + dsin(a) * d; } else { const p = this.autoThrow(R); tx = p.x; ty = p.y; }
    const o = this.landing(tx, ty); const D = Math.sqrt((o.x - this.x) ** 2 + (o.y - this.y) ** 2);
    this.bellCharges--; this.thrown.push({ id: this.nid++, k: "bell", bell: this.bell, x: this.x, y: this.y, sx: this.x, sy: this.y, tx: o.x, ty: o.y, t: 0, T: 0.3 + D * 0.035, small: false });
    this.emit({ t: "throw", x: this.x, y: this.y, a: datan2(o.y - this.y, o.x - this.x), k: "bell" });
  }
  /** nearest open floor to a point */
  landing(x: number, y: number): { x: number; y: number } {
    x = clamp(x, 1.2, this.w - 1.2); y = clamp(y, 1.2, this.h - 1.2);
    if (!this.sol(Math.floor(x), Math.floor(y)) && this.playerField[this.cell(x, y)] < 65535) return { x, y };
    let bd = 1e9, bx = this.x, by = this.y;
    for (let oy = -5; oy <= 5; oy++) for (let ox = -5; ox <= 5; ox++) { const cx = Math.floor(x) + ox, cy = Math.floor(y) + oy; if (this.sol(cx, cy) || this.playerField[cy * this.w + cx] === 65535) continue; const d = (cx + 0.5 - x) ** 2 + (cy + 0.5 - y) ** 2; if (d < bd) { bd = d; bx = cx + 0.5; by = cy + 0.5; } }
    return { x: bx, y: by };
  }
  /** Where a tapped gadget goes: smoke at your feet, anything else on the thickest group in reach. */
  autoGadget(k: GadgetId): { x: number; y: number } {
    const G = GADGETS[k];
    let f: FoeE | null = null, bv = 0; if (k !== "smoke") this.near(this.x, this.y, G.throwR + 1, (q) => { let n = 0; this.near(q.x, q.y, 1.8, () => n++); if (n > bv) { bv = n; f = q; } });
    const q = f as FoeE | null; const a = q ? datan2(q.y - this.y, q.x - this.x) : this.face; let d = q ? Math.min(G.throwR, Math.sqrt((q.x - this.x) ** 2 + (q.y - this.y) ** 2)) : k === "smoke" ? 0.1 : G.throwR * 0.6; d = Math.max(d, this.clearOf(k));
    return { x: this.x + dcos(a) * d, y: this.y + dsin(a) * d };
  }
  /** the nearest a tapped throw comes down, so that you never set yourself alight, m */
  clearOf(k: GadgetId): number { return k === "firebomb" ? 2.6 + 0.4 : 0; }
  private useGadget(inp: Input) {
    const k = this.gadget!, G = GADGETS[k];
    if (k === "medkit") { if (this.hp >= this.maxHp - 1) { this.emit({ t: "noneed", k, n: 0 }); return; } this.gadgets--; this.heal(40); this.emit({ t: "gadget", k, x: this.x, y: this.y }); if (this.kit.gadget) this.burst(this.kit.gadget, this.x, this.y, 1); return; }
    this.gadgets--;
    let tx: number, ty: number;
    if (inp.dist > 0) { const a = (inp.aim / AIM) * TAU, d = Math.min(G.throwR, (inp.dist / FAR) * G.throwR); tx = this.x + dcos(a) * d; ty = this.y + dsin(a) * d; }
    else { const p = this.autoGadget(k); tx = p.x; ty = p.y; }
    const o = this.landing(tx, ty), D = Math.sqrt((o.x - this.x) ** 2 + (o.y - this.y) ** 2);
    this.thrown.push({ id: this.nid++, k, bell: "hand", x: this.x, y: this.y, sx: this.x, sy: this.y, tx: o.x, ty: o.y, t: 0, T: 0.18 + D * 0.035, small: false }); this.emit({ t: "throw", x: this.x, y: this.y, a: datan2(o.y - this.y, o.x - this.x), k });
  }
  private stepThrown() {
    for (let i = this.thrown.length - 1; i >= 0; i--) {
      const q = this.thrown[i]; q.t += DT; const k = Math.min(1, q.t / q.T); q.x = q.sx + (q.tx - q.sx) * k; q.y = q.sy + (q.ty - q.sy) * k;
      if (k < 1) continue; this.thrown.splice(i, 1);
      if (q.k === "bell") this.ringBell(q.tx, q.ty, q.bell, q.small); else this.placeGadget(q.k, q.tx, q.ty);
    }
  }
  /** the player's own bell that has rung for a second, if any */
  private ripe(): BellE | null { for (const q of this.bells) if (!q.small && q.t >= 1 && q.hp > 0 && this.t < q.until) return q; return null; }
  /** pressed again with no charge left, a ringing bell bursts. It costs four seconds of recharge */
  private shatter() {
    const q = this.bellCharges > 0 ? null : this.ripe(); if (!q) return; let n = 0; this.emit({ t: "shatter", x: q.x, y: q.y, r: 3.5, n: 0 }); const e = this.ev[this.ev.length - 1];
    this.near(q.x, q.y, 3.5, (f) => { n++; this.hurtFoe(f, 90 * this.cfg.stats.dmg, "bell", datan2(f.y - q.y, f.x - q.x), false, 1.4); f.stun = Math.max(f.stun, f.d.boss ? 0.3 : 1); }); e.n = n; q.until = this.t; this.bellCd -= 4;
  }
  private ringBell(x: number, y: number, b: BellId, small: boolean) {
    if (mute(this, x, y)) { if (!small) this.bellCd = Math.max(this.bellCd, this.bellCdMax() * 0.5); return; } const B0 = BELLS[b], s = this.cfg.stats, r = (this.twist === "echo" ? 1.4 : 1) * B0.reach * this.mods.bellReach * s.bellReach * (small ? 0.6 : 1), secs = B0.time * this.mods.bellTime * s.bellTime * (small ? 0.6 : 1);
    const a = this.noise(x, y, r, "bell", 3, secs, small ? 0 : B0.stir, { bell: b, slow: b === "musicbox" ? 0.4 : 1 });
    if (!small) this.rung++; this.bells.push({ id: this.nid++, b, x, y, t: 0, until: this.t + secs, attr: a?.id ?? 0, small, hurtT: 0, hp: 3 }); this.emit({ t: "ring", x, y, r: r * this.air, k: b, id: this.nid - 1, n: secs });
  }
  private stepBells() {
    for (let i = this.bells.length - 1; i >= 0; i--) {
      const q = this.bells[i]; q.t += DT; q.hurtT += DT; const junk = q.small ? null : this.kit.bell; if (junk && Math.floor(q.t / 1.1) !== Math.floor((q.t - DT) / 1.1)) this.burst(junk, q.x, q.y, 0.5);
      if (this.mods.bellHurt && q.hurtT >= 0.5) { q.hurtT = 0; this.near(q.x, q.y, 2.6, (f) => this.hurtFoe(f, this.mods.bellHurt * this.cfg.stats.dmg, "bell", null)); }
      if (this.t < q.until && q.hp > 0) continue;
      this.bells.splice(i, 1); const a = this.attrById(q.attr); if (a) a.until = this.t;
      if (junk) this.burst(junk, q.x, q.y, 1); this.emit({ t: "bellend", x: q.x, y: q.y, id: q.id, n: q.hp > 0 ? 0 : 1 });
      if (this.mods.bellEnd) { this.near(q.x, q.y, 3.4, (f) => { f.stun = Math.max(f.stun, this.mods.bellEnd); }); this.emit({ t: "clang", x: q.x, y: q.y, r: 3.4 }); }
      if (q.b === "flare") { this.fire(q.x, q.y, 2.7, 4, 30 * this.cfg.stats.dmg); this.near(q.x, q.y, 2.9, (f) => this.hurtFoe(f, 38 * this.cfg.stats.dmg * this.mods.fireDmg, "fire", null)); this.emit({ t: "burst", x: q.x, y: q.y, r: 2.8 }); }
      if (!q.small && this.chimes.has("bell") && q.hp > 0) this.ringBell(q.x, q.y, q.b === "siren" ? "hand" : q.b, true);
    }
  }
  private placeGadget(k: GadgetId, x: number, y: number) {
    const dm = this.cfg.stats.dmg, junk = this.kit.gadget;
    this.emit({ t: "gadget", k, x, y }); if (junk && k !== "mine") this.burst(junk, x, y, 1);
    if (k === "firebomb") { this.fire(x, y, 2.6, 6, 26 * dm); this.near(x, y, 2.6, (f) => { this.hurtFoe(f, 24 * dm * this.mods.fireDmg, "fire", null); this.ignite(f); }); this.noise(x, y, 10, "gun", 2, 1.5, 0.02, {}); }
    else if (k === "caltrops") this.traps.push({ id: this.nid++, k, x, y, r: 2.3, until: this.t + 14, t: 0, cells: [] });
    else if (k === "smoke") this.traps.push({ id: this.nid++, k, x, y, r: 3.6, until: this.t + 9, t: 0, cells: [] });
    else if (k === "mine") this.traps.push({ id: this.nid++, k, x, y, r: 2.2, until: this.t + 90, t: -0.8, cells: [] });
    else if (k === "barricade") {
      const horiz = Math.abs(x - this.x) < Math.abs(y - this.y), cells: number[] = [];
      for (const o of [0, 1, -1]) { const cx = Math.floor(x) + (horiz ? o : 0), cy = Math.floor(y) + (horiz ? 0 : o); if (this.sol(cx, cy) || (Math.floor(this.x) === cx && Math.floor(this.y) === cy)) continue; const c = cy * this.w + cx; this.solid[c] = LOW; cells.push(c); }
      this.traps.push({ id: this.nid++, k, x: Math.floor(x) + 0.5, y: Math.floor(y) + 0.5, r: horiz ? 0 : 1, until: this.t + 12, t: 0, cells }); this.refreshField(true); for (const a of this.attrs) this.fillField(a.field, a.x, a.y);
    }
  }
  private stepTraps() {
    for (let i = this.traps.length - 1; i >= 0; i--) {
      const q = this.traps[i]; q.t += DT; let end = this.t >= q.until; if (this.kit.gadget && this.gadget === q.k && q.k !== "mine" && q.t > 1 && Math.floor(q.t / 1.6) !== Math.floor((q.t - DT) / 1.6)) this.burst(this.kit.gadget, q.x, q.y, 0.5);
      if (q.k === "caltrops") this.near(q.x, q.y, q.r - 0.3, (f) => { f.slow = Math.max(f.slow, 0.3); if (this.tick % 15 === 0) this.hurtFoe(f, 6 * this.cfg.stats.dmg, "blade", null); });
      if (q.k === "mine" && q.t > 0) { let n = 0; this.near(q.x, q.y, 1.4, (f) => { n += f.d.boss ? 5 : f.d.cost; }); if (n >= 3 || (n > 0 && q.t > 3 && n >= 2)) { end = true; this.blast(q.x, q.y, 3.2, 95 * this.cfg.stats.dmg, "mine"); if (this.kit.gadget) this.burst(this.kit.gadget, q.x, q.y, 1); } }
      if (end) { this.traps.splice(i, 1); if (q.k === "barricade") { for (const c of q.cells) if (this.solid[c] === LOW) this.solid[c] = OPEN; this.refreshField(true); this.emit({ t: "break", x: q.x, y: q.y }); } }
    }
  }

  // ================================================================ blasts, fire, hazards
  blast(x: number, y: number, r: number, dmg: number, by: "drum" | "car" | "mine" | "thumper" | "acid") {
    const haz = by === "drum" || by === "car", R = by === "acid" ? r : r * this.mods.blastR; if (by !== "acid") dmg *= this.mods.blastDmg;
    this.emit({ t: by === "acid" ? "acid" : "blast", x, y, r: R, k: by });
    if (by !== "acid") this.noise(x, y, 28, "gun", 2, 2.5, 0.045, {});
    const got = this.count(() => this.near(x, y, R, (f, d2) => { const d = Math.sqrt(d2); this.hurtFoe(f, dmg * (1 - 0.5 * Math.min(1, d / R)), haz ? "hazard" : "blast", datan2(f.y - y, f.x - x), haz, 2.4 - Math.min(1, d / R)); }));
    if (by !== "acid") { if (got >= 7) this.trick("house", x, y); if (got >= 7 && this.due("encore", 10)) { this.bellCharges = Math.max(this.bellCharges, Math.min(this.bellMax(), this.bellCharges + 1)); this.charge(0.2); this.emit({ t: "encore", x, y, n: got }); } if (got >= 5 && this.bells.some((q) => inside(q.x - x, q.y - y, 3.8))) this.trick("dinner", x, y); if (by === "car" && got >= 6) this.trick("alarm", x, y); }
    const pd = Math.sqrt((this.x - x) ** 2 + (this.y - y) ** 2); if (pd < R + 0.2 && this.iT <= 0) this.damage((by === "acid" ? 15 : by === "drum" || by === "car" ? 26 : by === "mine" ? OWN.mine : 0) * (1 - 0.6 * (pd / R)), null, by === "acid" ? "acid" : "boom", { x, y });
    for (const a of this.allies) if (!a.dead && inside(a.x - x, a.y - y, R * 0.8)) a.hp -= 14;
    if (by === "acid") return;
    for (const h of this.haz) if (h.k === "wall" && !h.st && inside(h.x - x, h.y - y, R + 0.4)) this.breach(h);
    for (const h of this.haz) { const d = Math.sqrt((h.x - x) ** 2 + (h.y - y) ** 2); if (d < R + (h.k === "car" ? 1.6 : 0.4)) { const was = h.st; this.hurtHaz(h, 60, 0.12 + d * 0.03); if (was !== h.st && (h.k !== "car" || h.st === 3)) h.lit = true; } }
  }
  fire(x: number, y: number, r: number, secs: number, dps: number, haz = false) { this.fires.push({ x, y, r, until: this.t + secs * this.mods.fireTime * (this.cfg.ringer === "ash" ? 1.1 : 1), dps: dps * this.mods.fireDmg, haz, ...(!haz && inside(x - this.x, y - this.y, r) ? { spare: this.t + OWN.spare } : {}) }); this.emit({ t: "fire+", x, y, r, n: this.fires[this.fires.length - 1].until - this.t }); }
  private stepFires() {
    for (let i = this.fires.length - 1; i >= 0; i--) {
      const q = this.fires[i]; if (this.t >= q.until) { this.fires.splice(i, 1); continue; }
      if (this.tick % 6 === i % 6) { this.near(q.x, q.y, q.r - 0.3, (f) => { this.hurtFoe(f, q.dps * 0.2, "fire", null, q.haz); if (!f.dead) this.ignite(f, 9, 2); }); if (!inside(q.x - this.x, q.y - this.y, q.r)) q.spare = 0; else if (!(q.spare && this.t < q.spare)) this.damage(1.9, null, "fire", q); for (const h of this.haz) if (h.k !== "crane" && h.k !== "cable" && h.k !== "wall" && h.k !== "hydrant" && inside(h.x - q.x, h.y - q.y, q.r + (h.k === "oil" ? 2 : 0.3))) this.hurtHaz(h, h.k === "oil" ? 99 : 4, 0); }
    }
    if (this.tick % 15 === 0) for (const f of this.foes) if (f.burn > 0 && !f.dead && this.rng.f() < 0.2) { const R = this.chimes.has("fire") ? 2.2 : 1.05; this.near(f.x, f.y, R, (o) => { if (o !== f && o.burn <= 0 && this.rng.f() < 0.5) this.ignite(o); }); }
  }
  hurtHaz(h: Haz, dmg: number, delay: number) {
    if (h.k === "cable" || h.k === "wall" || (h.k !== "car" && h.st > 0)) return;
    if (h.k === "car") {
      if (h.st >= 3) return;
      h.hp -= dmg; if (h.st === 0 && h.hp < 60) { h.st = 1; h.t = 0; this.noise(h.x, h.y, 30, "alarm", 2.9, 10, 0.12, {}); this.emit({ t: "alarm", x: h.x, y: h.y, id: h.i }); this.hordeB += 8; }
      if (h.hp <= 0) { h.st = 3; h.t = delay; } return;
    }
    h.hp -= dmg; if (h.hp <= 0) { h.st = 1; h.t = delay; }
  }
  /** a blast opens a cracked wall for good: a way through for everyone, and for sound */
  breach(h: Haz) {
    h.st = 1; for (const c of h.cells) this.solid[c] = OPEN; const room = this.zone.sealed.find((q) => q.wall === h.i); if (room) for (const c of this.caches) if (c.sealed && c.x > room.x && c.x < room.x + room.w && c.y > room.y && c.y < room.y + room.h) c.sealed = false; this.noise(h.x, h.y, 16, "gun", 2, 1.5, 0.01, {}); this.emit({ t: "breach", x: h.x, y: h.y, a: h.r, id: h.i });
    if (this.count(() => this.near(h.x, h.y, 2.1, (f) => { this.hurtFoe(f, (f.st === St.sleep ? 60 : 200) * this.hz(), "hazard", null, true); f.stun = Math.max(f.stun, 1); })) >= 2) this.trick("knock", h.x, h.y); this.regrid();
  }
  /** something tall comes down along its line, kills whoever stands there and stays as cover */
  private topple(h: Haz) {
    h.st = 2; const dx = dcos(h.r), dy = dsin(h.r), len = h.cells.length + 0.6, k = this.hz(), under = (q: { x: number; y: number }, r: number) => { const a = q.x - h.x, b = q.y - h.y, on = a * dx + b * dy; return on > 0 && on < len + r && Math.abs(a * dy - b * dx) < 1.15 + r; };
    this.emit({ t: "crash", x: h.x + dx * len * 0.6, y: h.y + dy * len * 0.6, k: "fall", id: h.i }); this.noise(h.x + dx * 3, h.y + dy * 3, 22, "gun", 2, 2, 0.03, {});
    if (this.count(() => { for (const f of this.foes) if (!f.dead && under(f, f.d.r)) this.hurtFoe(f, 620 * k, "hazard", h.r, true, 1.4); }) >= 3) this.trick("timber", h.x + dx * 2, h.y + dy * 2); if (under(this, 0) && this.iT <= 0) this.damage(34, null, "crush", h);
    for (const o of this.haz) if (o !== h && under(o, 0.3)) this.hurtHaz(o, 60, 0.05); for (const c of h.cells) if (!this.solid[c]) this.solid[c] = LOW; this.unbury();
  }
  /** whatever lies in a cell that has just filled ends up beside it, so nothing a player needs is ever buried */
  private unbury() {
    const out = (q: { x: number; y: number }) => { if (this.sol(Math.floor(q.x), Math.floor(q.y))) { const o = this.landing(q.x, q.y); q.x = o.x; q.y = o.y; } };
    out(this); this.refreshField(true); for (const f of this.foes) if (f.k !== "nest") out(f); for (const a of this.allies) out(a); for (const q of this.picks) out(q); for (const q of this.caches) out(q); for (const q of this.sites) if (q.k === "cell" || q.k === "cart" || q.k === "keep") out(q); if (this.trader) out(this.trader); this.regrid();
  }
  /** something that stands in the way has come or gone */ refit() { this.regrid(); }
  private regrid() { this.refreshField(true); for (const a of this.attrs) this.fillField(a.field, a.x, a.y); }
  /** a dash into a drum sends it rolling */
  private kick() {
    for (const h of this.haz) if (h.k === "drum" && !h.st && !h.vx && !h.vy) {
      const dx = h.x - this.x, dy = h.y - this.y; if (dx * dx + dy * dy > 1.9 || dx * dcos(this.dashA) + dy * dsin(this.dashA) < 0.2) continue;
      h.vx = dcos(this.dashA) * 10.5; h.vy = dsin(this.dashA) * 10.5; h.t = 0; h.n = 0; this.solid[this.cell(h.x, h.y)] = OPEN; this.emit({ t: "kick", x: h.x, y: h.y, a: this.dashA, id: h.i }); this.noise(h.x, h.y, 9, "gun", 1.6, 1, 0, { byPlayer: true }); this.dashT = Math.min(this.dashT, 0.04);
    }
  }
  private roll(h: Haz) {
    const sp = Math.sqrt(h.vx * h.vx + h.vy * h.vy); h.t += DT; h.vx *= 0.972; h.vy *= 0.972; const nx = h.x + h.vx * DT, ny = h.y + h.vy * DT, stop = this.sol(Math.floor(nx + (h.vx / sp) * 0.3), Math.floor(ny + (h.vy / sp) * 0.3)) !== OPEN;
    if (!stop) { h.x = nx; h.y = ny; }
    let hit = false; this.near(h.x, h.y, 0.35, (f) => { if (f.stun > 0.3 || f.k === "nest") return; hit = true; h.n = (h.n ?? 0) + 1; if (h.n === 5) this.trick("strike", h.x, h.y); this.hurtFoe(f, 16 * this.hz(), "hazard", datan2(h.vy, h.vx), true, 1.6); f.stun = Math.max(f.stun, 0.6); }); if (hit) { h.vx *= 0.86; h.vy *= 0.86; }
    for (const q of this.trams) if (Math.abs(h.y - q.y) < 1.5 && Math.abs(h.x - q.x) < 6.6) this.hurtHaz(h, 999, 0);
    if (!stop && sp > 1.3) return; if (stop) this.emit({ t: "clunk", x: h.x, y: h.y });
    h.vx = h.vy = 0; const c = this.cell(h.x, h.y), me = this.cell(this.x, this.y) === c; if (h.st === 0 && this.solid[c] === OPEN && !me) { h.x = Math.floor(h.x) + 0.5; h.y = Math.floor(h.y) + 0.5; this.solid[c] = LOW; this.unbury(); }
  }
  /** water slows them, puts fires out, and carries the current of a cable that touches it */
  private flood(h: Haz, k: number) {
    h.t += DT; const R = this.soak(h); if (R <= 0) { h.st = 2; return; }
    if (this.tick % 5 === 0) { const live = this.haz.find((c) => c.k === "cable" && c.st === 0 && inside(c.x - h.x, c.y - h.y, R + 2.4)); let n = 0;
      this.near(h.x, h.y, R - 0.2, (f) => { f.slow = Math.max(f.slow, 0.5); f.burn = 0; if (live && this.tick % 15 === 0 && live.charge > 0) { live.charge -= f.d.boss ? 3 : 0.8; n++; const was = this.kills; this.hurtFoe(f, 27 * k * this.mods.hazardVolt, "volt", null, true); f.stun = Math.max(f.stun, 0.34 + this.mods.voltStun); if (this.kills > was) { h.n = (h.n ?? 0) + 1; if (h.n === 3) this.trick("bath", h.x, h.y); } } });
      if (live && this.tick % 15 === 0) { if (inside(h.x - this.x, h.y - this.y, R - 0.2)) { this.damage(6, null, "shock", h); n++; } if (n) this.emit({ t: "zap", x: h.x, y: h.y, r: R }); if (live.charge <= 0) { live.st = 1; this.emit({ t: "cabledead", x: live.x, y: live.y }); } }
      for (const q of this.fires) if (inside(q.x - h.x, q.y - h.y, R)) q.until = Math.min(q.until, this.t + 0.4);
      if (h.t < 9) this.near(h.x, h.y, 1.3, (f) => { if (f.d.heavy < 3) { const a = datan2(f.y - h.y, f.x - h.x); f.kx += dcos(a) * 6; f.ky += dsin(a) * 6; } }); }
  }
  private set(h: Haz, fn: () => void) { const n = this.count(fn); if (h.lit && n >= 2) { this.trick("chain", h.x, h.y); this.hordeB += 8; } }
  hz() { return this.cfg.stats.hazard * this.mods.hazardDmg; }
  private stepHazards() {
    const k = this.hz();
    for (const h of this.haz) {
      if (h.vx || h.vy) { this.roll(h); if (h.st === 1) { h.vx = h.vy = 0; } }
      if (h.k === "fall" && h.st === 1) { h.t -= DT; if (h.t < -0.8) this.topple(h); }
      else if (h.k === "hydrant" && h.st === 1) this.flood(h, k);
      else if (h.k === "drum" && h.st === 1) { h.t -= DT; if (h.t <= 0) { h.st = 2; const c = this.cell(h.x, h.y); if (!this.haz.some((q) => q.k === "fall" && q.st === 2 && q.cells.includes(c))) this.solid[c] = OPEN; this.set(h, () => this.blast(h.x, h.y, DRUM_R, 170 * k, "drum")); this.fire(h.x, h.y, 2, 4, 24 * k, true); } }
      else if (h.k === "car") { if (h.st === 1) { h.t += DT; if (h.t > 10) h.st = 2; } else if (h.st === 3) { h.t -= DT; if (h.t <= 0) { h.st = 4; const a = this.attrs.find((q) => q.kind === "alarm" && inside(q.x - h.x, q.y - h.y, 1)); if (a) a.until = this.t; this.set(h, () => this.blast(h.x, h.y, 5.5, 210 * k, "car")); this.fire(h.x, h.y, 2.4, 6, 24 * k, true); } } }
      else if (h.k === "cable") {
        const R = this.on("downpour") ? 3.4 : 2.5; if (h.charge < 40) h.charge = Math.min(40, h.charge + DT * 1.3);
        if (h.st === 1 && h.charge > 14) h.st = 0;
        if (h.st === 0 && this.tick % 15 === h.i % 15) { let n = 0; this.near(h.x, h.y, R - 0.2, (f) => { if (h.charge <= 0) return; h.charge -= f.d.boss ? 3 : 1; n++; this.hurtFoe(f, 27 * k * this.mods.hazardVolt, "volt", null, true); f.stun = Math.max(f.stun, 0.34 + this.mods.voltStun); }); if (inside(h.x - this.x, h.y - this.y, R - 0.2)) { this.damage(6, null, "shock", h); n++; } if (n) this.emit({ t: "zap", x: h.x, y: h.y, r: R }); if (h.charge <= 0) { h.st = 1; this.emit({ t: "cabledead", x: h.x, y: h.y }); } }
      } else if (h.k === "oil" && h.st === 1) { h.st = 2; this.fire(h.x, h.y, 3, 8, 46 * k, true); this.emit({ t: "whoosh", x: h.x, y: h.y, r: 3 }); this.noise(h.x, h.y, 14, "gun", 2, 1.5, 0.02, {}); }
      else if (h.k === "crane" && h.st === 1) { h.t -= DT; if (h.t < -0.85) { h.st = 2; this.emit({ t: "crash", x: h.x, y: h.y }); this.noise(h.x, h.y, 26, "gun", 2, 2, 0.05, {});
        if (this.count(() => { for (const f of this.foes) if (Math.abs(f.x - h.x) < 3.2 + f.d.r && Math.abs(f.y - h.y) < 1.7 + f.d.r) this.hurtFoe(f, 900 * k, "hazard", null, true); }) >= 4) this.trick("crane", h.x, h.y);
        if (Math.abs(this.x - h.x) < 3.2 && Math.abs(this.y - h.y) < 1.7 && this.iT <= 0) this.damage(60, null, "crush", h);
        for (let y = -1; y <= 1; y++) for (let x = -3; x <= 2; x++) { const cx = Math.floor(h.x) + x, cy = Math.floor(h.y) + y; if (!this.sol(cx, cy)) this.solid[cy * this.w + cx] = WALL; }
        this.unbury(); } }
      else if (h.k === "gas" && h.st === 1) {
        h.t += DT; if (h.t > 6) { h.uses--; h.st = h.uses > 0 ? 0 : 2; h.hp = 18; h.t = 0; this.emit({ t: "gasend", x: h.x, y: h.y, id: h.i }); }
        else if (this.tick % 5 === 0) { const dx = dcos(h.r), dy = dsin(h.r); for (let s = 0.8; s < 7.5; s += 1) { const gx = h.x + dx * s, gy = h.y + dy * s; if (this.sol(Math.floor(gx), Math.floor(gy)) === WALL) break; this.near(gx, gy, 0.8, (f) => { this.hurtFoe(f, 14 * k, "fire", null, true); if (!f.dead) this.ignite(f); }); if (inside(gx - this.x, gy - this.y, 1)) this.damage(1.6, null, "fire", h); for (const o of this.haz) if (o !== h && o.k !== "car" && o.k !== "hydrant" && inside(o.x - gx, o.y - gy, 1.2)) this.hurtHaz(o, 6, 0); } }
      }
    }
    // trams on the live rails
    this.zone.rails.forEach((r, i) => {
      if (!this.horned[i] && this.t > this.nextTram[i] - 3) { this.horned[i] = true; this.emit({ t: "horn", x: r.dir > 0 ? 0 : this.w, y: r.y, n: i }); }
      if (this.t > this.nextTram[i]) { this.nextTram[i] += r.every; this.horned[i] = false; this.trams.push({ rail: i, x: r.dir > 0 ? -14 : this.w + 14, dir: r.dir, y: r.y, n: 0 }); }
    });
    for (let i = this.trams.length - 1; i >= 0; i--) {
      const q = this.trams[i]; q.x += q.dir * 22 * DT;
      if (q.x < -16 || q.x > this.w + 16) { this.trams.splice(i, 1); continue; }
      for (const f of this.foes) if (!f.dead && Math.abs(f.y - q.y) < 1.45 + f.d.r * 0.5 && Math.abs(f.x - q.x) < 6.6) { if (f.d.boss) { if (f.env <= 0) { f.env = 1; if (f.b) { f.b.room += f.max * 0.1; f.b.hold = 1.5; } this.hurtFoe(f, f.max * 0.24, "hazard", null, false); f.stun = 1.5; } } else { this.hurtFoe(f, 1e7, "hazard", q.dir > 0 ? 0.3 : 2.8, true, 2.4); if (++q.n === 6) this.trick("doors", f.x, f.y); } }
      if (Math.abs(this.y - q.y) < 1.7 && Math.abs(this.x - q.x) < 6.5 && this.iT <= 0) { this.damage(55, null, "tram", q); this.iT = 1; const s = this.y < q.y ? -1 : 1; this.y += s * 1.2; const o = { x: this.x, y: this.y }; this.collide(o, PLAYER.r); this.x = o.x; this.y = o.y; }
      for (const a of this.allies) if (!a.dead && a.found && Math.abs(a.y - q.y) < 1.5 && Math.abs(a.x - q.x) < 6.5) { a.y += (a.y < q.y ? -1 : 1) * 1.6; a.hp -= 1.5; this.collide(a, 0.35); this.keepOut(a); }
    }
  }
  /** everything one shot could set off from here, and which of it would catch the most Hushed */
  private findHint() {
    this.hint = null; this.targets = []; if (this.carry) return; let bv = -1;
    const R = Math.max(10, this.weapon.range * this.mods.range);
    for (const h of this.haz) {
      if (h.k === "cable" || h.k === "wall" || (h.k === "car" ? h.st >= 3 : h.st > 0)) continue;
      const d = Math.sqrt((h.x - this.x) ** 2 + (h.y - this.y) ** 2); if (d > R || !this.los(this.x, this.y, h.x, h.y)) continue;
      const r = h.k === "drum" ? DRUM_R : h.k === "car" ? 5.5 : h.k === "oil" ? 3 : 3; let n = 0;
      if (h.k === "gas") { const dx = dcos(h.r), dy = dsin(h.r); this.near(h.x + dx * 3.6, h.y + dy * 3.6, 3.4, (f) => { const a = f.x - h.x, b = f.y - h.y; if (Math.abs(a * dy - b * dx) < 1.2 && a * dx + b * dy > 0) n++; }); } else if (h.k === "fall") { const dx = dcos(h.r), dy = dsin(h.r), L = h.cells.length + 0.6; this.near(h.x + dx * L * 0.5, h.y + dy * L * 0.5, L * 0.5 + 1, (f) => { const a = f.x - h.x, b = f.y - h.y, on = a * dx + b * dy; if (on > 0 && on < L && Math.abs(a * dy - b * dx) < 1.2) n++; }); } else this.near(h.x, h.y, r * (h.k === "drum" || h.k === "car" ? this.mods.blastR : 1), () => n++);
      const alarm = h.k === "car" && h.st === 0, danger = !alarm && d < r + 0.3 && h.k !== "gas" && h.k !== "fall" && h.k !== "hydrant" ? 6 : 0; if (h.k === "hydrant") n >>= 1; const v = alarm ? 0.4 + Math.min(3, n) * 0.3 - d * 0.05 : n * 2 - danger - d * 0.05; // an alarm catches nobody, so it never stands in front of something that would
      const q = { i: h.i, n, label: alarm ? "alarm" : h.k, d, near: danger > 0 }; this.targets.push(q); if (v > bv) { bv = v; this.hint = q; }
    }
  }
  /** sets off one thing: the one the player pointed at, or the best one */
  private pullTrigger(i = this.hint ? this.hint.i : -1) {
    if (!this.targets.some((q) => q.i === i)) return; const h = this.haz[i]; if (h.k === "car" ? h.st >= 3 : h.st > 0) return; const a = datan2(h.y - this.y, h.x - this.x); this.aimA = a; this.lastShot = 0;
    const w = this.weapon, loud = w.noise * this.mods.noise; this.emit({ t: "fire", x: this.x, y: this.y, a, k: w.kind === "flame" || w.kind === "lob" || isArm(w) ? "nailer" : w.id, r: loud, n: 1 }); this.noise(this.x, this.y, loud, "gun", 2, 2, 0.004, { byPlayer: true });
    const d = Math.sqrt((h.x - this.x) ** 2 + (h.y - this.y) ** 2) / 45;
    if (h.k === "car") { if (h.st === 0) this.hurtHaz(h, 20, 0); else { h.hp = 0; h.st = 3; h.t = d; } } else this.hurtHaz(h, 999, d);
    if (h.k === "crane" || h.k === "fall") this.emit({ t: "cranecut", x: h.x, y: h.y });
    this.hint = null; this.targets = this.targets.filter((q) => q.i !== i); this.fireCd = Math.max(this.fireCd, 0.25);
  }

  // ================================================================ shots in flight
  /** a lobbed charge has landed: what is welded to the gun happens there */
  private landed(s: Shot, w: Gun) {
    if (w.stove) this.fire(s.x, s.y, 2.3, 5, 28 * this.cfg.stats.dmg); if (w.look === "saw" || w.bounce > 2) for (let i = 0; i < 5; i++) this.blade(s.x, s.y, (i / 5) * TAU + s.age, 22 * this.cfg.stats.dmg, null);
    let f: FoeE | null = null, bd = 99; this.near(s.x, s.y, 4.5, (q, d2) => { q.by = w; q.byT = this.t; extra(this, q, s.dmg * 0.3, w, datan2(q.y - s.y, q.x - s.x)); if (w.glue) q.slow = Math.max(q.slow, w.glue); if (w.paint) q.paint = w.paint; if (w.chill) { q.slow = Math.max(q.slow, 2); q.stun = Math.max(q.stun, q.d.boss ? 0.3 : 0.7); } if (d2 < bd) { bd = d2; f = q; } }); if (w.chill) this.emit({ t: "frost", x: s.x, y: s.y, r: 3 }); this.hitN += 3; const q = f as FoeE | null;
    if (q && w.jump) this.arc(q, s.dmg * w.jumpK, w.jump + 3, s.x, s.y); if (q && w.burn && !w.stove) this.ignite(q); if (w.tick && this.shotN % 3 === 0 && this.clocks.length < 4) this.clock(s.x, s.y);
    if (s.bounce > 0) { const a = datan2(s.vy, s.vx), o = this.landing(s.x + dcos(a) * 3, s.y + dsin(a) * 3); this.shots.push({ ...s, id: this.nid++, px: s.x, py: s.y, tx: o.x, ty: o.y, T: 0.32, life: 0.32, age: 0, vx: (o.x - s.x) / 0.32, vy: (o.y - s.y) / 0.32, dmg: s.dmg * 0.7, bounce: s.bounce - 1, hits: [] }); }
    if (w.split && !s.split) for (let i = 0; i < w.split; i++) { const o = this.landing(s.x + this.rng.range(-3.4, 3.4), s.y + this.rng.range(-3.4, 3.4)); this.pops.push({ x: o.x, y: o.y, at: this.t + 0.2 + i * 0.12, r: 2, dmg: s.dmg * 0.55 }); }
  }
  private bend(s: Shot, k: number) {
    const v = Math.sqrt(s.vx * s.vx + s.vy * s.vy), a = datan2(s.vy, s.vx); let t = 0, bd = 99; this.near(s.x + dcos(a) * 2.6, s.y + dsin(a) * 2.6, 3.2, (f, d2) => { if (s.hits.includes(f.id)) return; const o = angDiff(a, datan2(f.y - s.y, f.x - s.x)); if (Math.abs(o) < 1.3 && d2 + Math.abs(o) * 4 < bd) { bd = d2 + Math.abs(o) * 4; t = o; } });
    if (bd < 99) { const q = a + clamp(t, -k * 2, k * 2); s.vx = dcos(q) * v; s.vy = dsin(q) * v; }
  }
  private stepShots() {
    for (let i = this.shots.length - 1; i >= 0; i--) {
      const s = this.shots[i]; if (s.foe && this.stopT > 0) continue; s.age += DT; s.life -= DT; let gone = false; if (s.gun?.home && !s.foe && s.k !== "lob") this.bend(s, s.gun.home);
      if (ARM_SHOTS.has(s.k)) gone = armShot(this, s);
      else if (s.k === "lob") { s.x += s.vx * DT; s.y += s.vy * DT; if (s.life <= 0) { s.x = s.tx; s.y = s.ty; } if (s.life <= 0 && inside(s.x - this.x, s.y - this.y, this.ownR(s.gun ?? undefined))) { gone = true; this.thud(s, s.gun); } else if (s.life <= 0) { const g = s.gun; if (g) this.near(s.x, s.y, s.blast * this.mods.blastR, (f) => { f.by = g; f.byT = this.t; }); this.blast(s.x, s.y, s.blast, s.dmg, "thumper"); gone = true; if (s.gun) this.landed(s, s.gun); } }
      else {
        const sp = Math.sqrt(s.vx * s.vx + s.vy * s.vy) * DT, n = Math.max(1, Math.ceil(sp / 0.45));
        for (let q = 0; q < n && !gone; q++) {
          s.x += (s.vx * DT) / n; s.y += (s.vy * DT) / n;
          const c = this.sol(Math.floor(s.x), Math.floor(s.y));
          if (c === WALL) {
            if (s.k === "saw") { const ox = s.x - (s.vx * DT) / n, oy = s.y - (s.vy * DT) / n; if (this.sol(Math.floor(s.x), Math.floor(oy)) === WALL) s.vx = -s.vx; if (this.sol(Math.floor(ox), Math.floor(s.y)) === WALL) s.vy = -s.vy; s.x = ox; s.y = oy; s.hits.length = 0; this.emit({ t: "bounce", x: s.x, y: s.y }); }
            else if (s.bounce > 0) { s.bounce--; const ox = s.x - (s.vx * DT) / n, oy = s.y - (s.vy * DT) / n; let turned = false; if (this.sol(Math.floor(s.x), Math.floor(oy)) === WALL) { s.vx = -s.vx; turned = true; } if (this.sol(Math.floor(ox), Math.floor(s.y)) === WALL) { s.vy = -s.vy; turned = true; } if (!turned) { s.vx = -s.vx; s.vy = -s.vy; } s.x = ox; s.y = oy; s.hits.length = 0; s.life = Math.max(s.life, 0.28); this.emit({ t: "bounce", x: s.x, y: s.y }); }
            else { gone = true; this.emit({ t: "wall", x: s.x, y: s.y, k: s.k }); break; }
          }
          if (s.foe) { if (inside(s.x - this.x, s.y - this.y, 0.5) && this.iT <= 0) { this.damage(s.dmg, null, "spit", { x: s.x - s.vx * 0.2, y: s.y - s.vy * 0.2 }); gone = true; } for (const a of this.allies) if (!gone && a.found && !a.dead && inside(s.x - a.x, s.y - a.y, 0.45)) { a.hp -= s.dmg * this.cfg.foeDmg; a.hurtT = 0; gone = true; } continue; }
          const ang = datan2(s.vy, s.vx);
          this.near(s.x, s.y, s.r, (f) => {
            if (gone || s.hits.includes(f.id)) return; s.hits.push(f.id);
            if (s.k === "flame") { this.hurtFoe(f, s.dmg * this.mods.fireDmg, "fire", ang); if (!f.dead) this.ignite(f); if (s.gun) { f.by = s.gun; f.byT = this.t; this.hitN++; if (this.rng.f() < 0.22) this.extras(f, s.dmg * 2.2, s.gun, ang, null); } }
            else { this.onHit(f, s.dmg, ang, s.k === "saw" || s.look === "saw" ? "blade" : "shot", s.gun, s); if (s.k === "shot" && --s.pierce < 0) gone = true; }
          });
          if (!gone) for (const h of this.haz) if (h.k !== "cable" && h.k !== "crane" && h.k !== "wall" && inside(h.x - s.x, h.y - s.y, h.k === "car" ? 1.2 : h.k === "oil" ? 2.4 : 0.55)) { if (h.k === "oil") { if (s.k === "flame") this.hurtHaz(h, 99, 0); } else if (h.k !== "gas" || s.k !== "saw") { if (!s.hits.includes(-1 - h.i)) { s.hits.push(-1 - h.i); if (h.k !== "car" || h.st > 0) this.hurtHaz(h, s.dmg / this.cfg.stats.dmg, 0); } if (s.k === "shot") gone = true; } }
        }
        if (s.k === "saw") { if (s.life < 1.5 && !s.back) { s.back = true; s.hits.length = 0; } if (s.back) { const a = datan2(this.y - s.y, this.x - s.x); s.vx += (dcos(a) * 17 - s.vx) * 0.12; s.vy += (dsin(a) * 17 - s.vy) * 0.12; if (inside(this.x - s.x, this.y - s.y, 0.7)) gone = true; } if (this.tick % 10 === 0) s.hits.length = 0; }
        if (s.k === "flame") s.r = 0.4 + s.age * 1.3;
        if (s.life <= 0) { if (s.gun?.ret && !s.back && s.k === "shot") { s.back = true; s.vx = -s.vx; s.vy = -s.vy; s.life = s.age; s.hits.length = 0; } else gone = true; }
      }
      if (gone) { this.shots[i] = this.shots[this.shots.length - 1]; this.shots.pop(); }
    }
  }

  // ================================================================ foes
  sense(f: FoeE, d: number, dx: number, dy: number): boolean {
    const deaf = f.k === "waxer", keen = !deaf && f.st === St.lure && f.prio < 2 && this.quietT < 3 && !this.on("fog"); // whoever follows the shots is looking for you
    if (this.veiled) return false; if (this.inSmoke(this.x, this.y)) return d < 1.4;
    const st = this.mods.quietStep * (this.cfg.stats.step ?? 1), step = this.mag === 2 || this.dashT > 0 ? PLAYER.runHear * st : this.mag === 1 ? PLAYER.creepHear * st : 0.9;
    const soft = this.mag <= 1 && this.dashT <= 0, back = soft && this.behind(f), hr = step * f.d.hear * (this.twist === "echo" ? 1.25 : 1) * (this.on("downpour") ? 0.6 : 1) * this.air * (f.st === St.sleep ? (soft ? 0.4 : 0.6) : back ? 0.4 : 1); // a careful step behind someone goes unheard
    if (keen && d < 14) return true; if (d > Math.max(hr, f.d.sight * this.eyes)) return false;
    const see = this.los(f.x, f.y, this.x, this.y);
    if (d < hr * (see || this.on("thinwalls") ? 1 : 0.65)) return true;
    if (!see || f.st === St.sleep) return false;
    let s = f.d.sight * this.eyes * (this.on("fog") ? 0.7 : 1) * (this.on("blackout") || this.t < this.cutUntil ? 0.7 : 1);
    if (this.mag <= 1 && this.dashT <= 0) s *= this.zone.tall[this.cell(this.x, this.y)] ? 0.25 : 0.62;
    if (d > s) return false;
    if (d < (soft || deaf ? 0.7 : 1.5)) return true;
    return Math.abs(angDiff(f.face, datan2(dy, dx))) < 1.15;
  }
  follow(f: FoeE, field: Uint16Array, sp: number, tx: number, ty: number, close: number) {
    const dx = tx - f.x, dy = ty - f.y, d2 = dx * dx + dy * dy;
    let ax: number, ay: number;
    if (d2 < 9 && this.los(f.x, f.y, tx, ty) && this.clearWay(f.x, f.y, tx, ty)) { const d = Math.sqrt(d2) || 1; if (d < close) { f.vx *= 0.6; f.vy *= 0.6; return; } ax = dx / d; ay = dy / d; }
    else {
      const cx = Math.floor(f.x), cy = Math.floor(f.y); let bv = field[cy * this.w + cx], bx = 0, by = 0;
      if (bv === 0) { const d = Math.sqrt(d2) || 1; ax = dx / d; ay = dy / d; }
      else {
        for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) { if (!ox && !oy) continue; if (this.sol(cx + ox, cy + oy)) continue; if (ox && oy && (this.sol(cx + ox, cy) || this.sol(cx, cy + oy))) continue; const v = field[(cy + oy) * this.w + cx + ox] + ((f.id * 7 + ox * 3 + oy) & 3); if (v < bv) { bv = v; bx = ox; by = oy; } }
        if (!bx && !by) { const d = Math.sqrt(d2) || 1; ax = dx / d; ay = dy / d; } else { const gx = cx + bx + 0.5 - f.x, gy = cy + by + 0.5 - f.y, d = Math.sqrt(gx * gx + gy * gy) || 1; ax = gx / d; ay = gy / d; }
      }
    }
    f.vx += (ax * sp - f.vx) * 0.22; f.vy += (ay * sp - f.vy) * 0.22;
  }
  private clearWay(x0: number, y0: number, x1: number, y1: number) { const n = 6; for (let i = 1; i < n; i++) if (this.sol(Math.floor(x0 + ((x1 - x0) * i) / n), Math.floor(y0 + ((y1 - y0) * i) / n))) return false; return true; }
  private stepFoes() {
    if (this.stopT > 0) return; const fs = this.foes;
    for (let i = 0; i < fs.length; i++) {
      const f = fs[i]; if (f.dead) continue;
      f.hitT += DT; f.cd -= DT; f.env -= DT; f.paint -= DT; f.vuln -= DT; if (f.slow > 0) f.slow -= DT; stepNumb(f);
      if (f.burn > 0) { f.burn -= DT; if (this.tick % 10 === f.id % 10) { this.hurtFoe(f, f.burnDps / 3, "fire", null); if (f.dead) continue; } }
      if (f.b) steady(f); if (f.stun > 0) { f.stun -= DT; f.vx *= 0.7; f.vy *= 0.7; if (f.st === St.wind) f.st = St.hunt; this.moveFoe(f); continue; }
      if (f.k === "nest") { this.stepNest(f); continue; }
      if (f.d.boss) { this.stepBoss(f); this.moveFoe(f); continue; }
      const dx = this.x - f.x, dy = this.y - f.y, d = Math.sqrt(dx * dx + dy * dy);
      let sp = f.sp * wade(f, 0.5) * (f.late || f.led || f.brisk > 0 ? pace(this, f, d) : 1); if (this.strange) sp *= gait(this, f, dx, dy, d);
      if (f.st !== St.hunt && f.st !== St.wind && this.tick % 4 === f.id % 4 && d < 26) {
        const lured = f.st === St.lure && f.prio >= 2.4;
        if ((!lured || d < 1.5) && this.sense(f, d, dx, dy)) { if (f.st === St.sleep || f.st === St.idle) { this.quietRun = 0; this.emit({ t: "notice", x: f.x, y: f.y, k: f.k, id: f.id }); } f.st = St.hunt; f.lost = 0; f.tgt = 0; if (f.k === "crier" && f.cd <= 0) { f.st = St.wind; f.t = f.d.wind; this.emit({ t: "wind", x: f.x, y: f.y, k: f.k, id: f.id }); } }
        else if (!lured) for (const a of this.allies) if (a.found && !a.mate && !a.dead && !a.safe && inside(a.x - f.x, a.y - f.y, f.d.sight + 1) && this.los(f.x, f.y, a.x, a.y)) { f.st = St.hunt; f.lost = 0; f.tgt = a.id; break; }
      }
      if (f.k === "echo" && f.ai === 1) { f.aiT -= DT; if (f.aiT <= 0) { f.ai = 0; this.noise(f.x, f.y, 17, "echo", 3.1, 2.6, 0.02, {}); this.emit({ t: "echo", x: f.x, y: f.y, r: 17 }); } }
      if (f.k === "mender" && f.cd <= 0 && this.corpses.length) { const c = this.corpses.find((q) => this.t - q.t < 14 && this.t - q.t > 1 && inside(q.x - f.x, q.y - f.y, 6)); if (c) { this.corpses.splice(this.corpses.indexOf(c), 1); const n = this.addFoe(c.k === "mender" ? "drifter" : c.k, c.x, c.y, St.hunt); if (n) { n.hp *= 0.5; n.stun = 0.8; } f.cd = 3.2; f.stun = 0.5; this.emit({ t: "raise", x: c.x, y: c.y, id: f.id }); } }
      if (f.late && f.st !== St.sleep && f.st !== St.wind && ownWay(this, f, sp, d)) { this.moveFoe(f); continue; }
      switch (f.st) {
        case St.sleep: f.vx = f.vy = 0; break;
        case St.idle: {
          f.t -= DT; if (f.t <= 0) { f.t = this.rng.range(1.5, 5); f.wa = this.rng.f() < 0.45 ? -99 : this.rng.f() * TAU; }
          const s = f.wa === -99 ? 0 : sp * 0.35; f.vx += (dcos(f.wa) * s - f.vx) * 0.1; f.vy += (dsin(f.wa) * s - f.vy) * 0.1; break;
        }
        case St.march: case St.lure: {
          const a = this.attrById(f.attr);
          if (!a) { f.st = St.idle; f.t = this.rng.range(0.6, 2.4); f.prio = 0; break; }
          const near = inside(a.x - f.x, a.y - f.y, 3.4);
          if (a.kind === "gun" && waits(this, f, d)) { f.vx *= 0.8; f.vy *= 0.8; break; } if (a.slow < 1 && near) sp *= a.slow;
          if (a.kind === "gun" && inside(a.x - f.x, a.y - f.y, 1.6)) { f.st = St.idle; f.t = 1; f.prio = 0; break; }
          this.follow(f, a.kind === "gun" && inside(a.x - this.x, a.y - this.y, 6) ? fieldFor(this, f, d, a.field) : a.field, sp * (f.prio >= 2.9 ? 1.12 : 1), a.x, a.y, 0.6 + (f.id % 5) * 0.12);
          if (a.kind === "machine" && near && a.own) { /* jams are counted by the site */ }
          break;
        }
        case St.hunt: {
          let tx = this.x, ty = this.y, td = d, ally: Ally | null = null; if (this.crew.length && !f.tgt && d > 2.6 && this.tick % 12 === f.id % 12) for (const pal of this.crew) if (!pal.dead && inside(pal.x - f.x, pal.y - f.y, 1.7)) { f.tgt = pal.id; break; } // whoever is after you may turn on them on the way
          if (f.tgt) { ally = this.allies.find((a) => a.id === f.tgt && !a.dead && !a.safe) ?? null; if (!ally) f.tgt = 0; else { tx = ally.x; ty = ally.y; td = Math.sqrt((tx - f.x) ** 2 + (ty - f.y) ** 2); if (d < td - 1.5) { f.tgt = 0; ally = null; tx = this.x; ty = this.y; td = d; } } }
          if (this.tick % 6 === f.id % 6) { const deaf = f.k === "waxer"; if ((!deaf && this.quietT < 3 && d < 18 && !ally) || (td < 9 && ((ally && !ally.mate) || this.sense(f, d, dx, dy) || (d < 7 && this.los(f.x, f.y, tx, ty) && !this.inSmoke(this.x, this.y))))) f.lost = 0; else f.lost += DT * 6; if (f.lost > (deaf ? 1.5 : d > 14 ? 2.5 : 5)) { f.st = St.idle; f.t = 1; f.lost = 0; break; } }
          if (huntLate(this, f, sp, tx, ty, td)) break;
          const ranged = f.k === "gob"; const reach = ranged ? f.d.reach : f.d.reach + PLAYER.r;
          if (td < reach && f.cd <= 0 && (!ranged || (td > 1.5 && this.los(f.x, f.y, tx, ty)))) { f.st = St.wind; f.t = f.d.wind; f.wa = datan2(ty - f.y, tx - f.x); this.emit({ t: "wind", x: f.x, y: f.y, k: f.k, id: f.id }); break; }
          if (ranged && td < 5 && td > 1) { f.vx += ((-(tx - f.x) / td) * sp * 0.8 - f.vx) * 0.15; f.vy += ((-(ty - f.y) / td) * sp * 0.8 - f.vy) * 0.15; } else if (f.k === "low" && td > 1.5 && td < 4.5) this.follow(f, this.playerField, sp * 1.5, tx, ty, 0.5);
          else this.follow(f, ally ? this.playerField : fieldFor(this, f, d), sp, tx, ty, f.d.r + PLAYER.r + 0.1);
          break;
        }
        case St.wind: {
          f.vx *= 0.95; f.vy *= 0.95; f.t -= DT; f.face += angDiff(f.face, f.wa) * 0.3;
          if (f.t > 0) break;
          f.st = St.hunt; f.cd = f.d.cd;
          if (f.k === "crier") { this.stir = Math.min(5.99, this.stir + 0.5 * this.mods.stirGain); this.noise(f.x, f.y, 26, "scream", 2.3, 6, 0, {}); this.emit({ t: "scream", x: f.x, y: f.y, r: 26, id: f.id }); break; }
          const al = f.tgt ? this.allies.find((a) => a.id === f.tgt && !a.dead) : null, tx = al ? al.x : this.x, ty = al ? al.y : this.y;
          if (f.k === "gob") { const a = datan2(ty - f.y, tx - f.x); this.shots.push({ id: this.nid++, k: "spit", w: null, x: f.x + dcos(a) * 0.5, y: f.y + dsin(a) * 0.5, px: f.x, py: f.y, vx: dcos(a) * 9.5, vy: dsin(a) * 9.5, life: 1.3, age: 0, dmg: f.d.dmg, pierce: 0, r: 0.25, hits: [], tx: 0, ty: 0, T: 0, back: false, foe: true, crit: false, blast: 0, gun: null, bounce: 0, split: true, look: "" }); this.emit({ t: "spit", x: f.x, y: f.y, id: f.id }); break; }
          if (f.late && strikeLate(this, f, tx, ty)) break; this.emit({ t: "strike", x: f.x, y: f.y, id: f.id, k: f.k });
          if (inside(tx - f.x, ty - f.y, f.d.reach * 1.18 + PLAYER.r)) { if (al) { al.hp -= f.d.dmg * this.cfg.foeDmg; al.hurtT = 0; } else this.damage(f.d.dmg, f, f.k); }
          break;
        }
      }
      this.moveFoe(f);
    }
  }
  private moveFoe(f: FoeE) {
    if (f.k === "nest") return;
    if (f.st !== St.sleep) {
      // keep a little space from neighbors
      const px = f.x - this.x, py = f.y - this.y;
      if (px * px + py * py < 196 || ((this.tick + f.id) & 1) === 0) { // out of sight, every other step will do
        let sx = 0, sy = 0, n = 0; const fs = this.foes, head = this.head, next = this.next, w = this.w, fx = f.x, fy = f.y, fr = f.d.r, fh = f.d.heavy, cx = Math.floor(fx), cy = Math.floor(fy), x0 = cx > 0 ? cx - 1 : 0, x1 = cx < w - 1 ? cx + 1 : cx, y1 = cy < this.h - 1 ? cy + 1 : cy;
        for (let y = cy > 0 ? cy - 1 : 0; y <= y1; y++) for (let x = x0; x <= x1; x++) for (let i = head[y * w + x]; i >= 0 && n < 14; i = next[i]) {
          const o = fs[i], dx = fx - o.x, dy = fy - o.y, d2 = dx * dx + dy * dy; if (d2 > 4.4 || o === f || o.dead) continue;
          const R = (fr + o.d.r) * 0.95; if (d2 >= R * R) continue;
          n++; const d = Math.sqrt(d2) || 0.01, k = ((R - d) * (o.d.heavy >= fh ? 0.55 : 0.25)) / d; sx += dx * k; sy += dy * k;
        }
        f.x += clamp(sx, -0.12, 0.12); f.y += clamp(sy, -0.12, 0.12);
      }
      const pd = Math.sqrt((f.x - this.x) ** 2 + (f.y - this.y) ** 2), pr = f.d.r + PLAYER.r; if (pd < pr && this.dashT <= 0) { const k = (pr - pd) / (pd || 1); f.x += (f.x - this.x) * k; f.y += (f.y - this.y) * k; }
    }
    let mx = (f.vx + f.kx) * DT, my = (f.vy + f.ky) * DT; const m2 = mx * mx + my * my; if (m2 > 0.36) { const k = 0.6 / Math.sqrt(m2); mx *= k; my *= k; } // never far enough to skip a wall
    f.x += mx; f.y += my; f.kx *= 0.82; f.ky *= 0.82;
    if (f.act === 1 && f.k === "stilt") { f.x = clamp(f.x, 1, this.w - 1.01); f.y = clamp(f.y, 1, this.h - 1.01); f.face += angDiff(f.face, datan2(f.vy, f.vx)) * 0.2; return; } // over the wall, not through it
    const hit = this.collide(f, Math.min(0.46, f.d.r)); if (hit && f.st === St.idle) f.wa = this.rng.f() * TAU;
    if (hit) this.keepOut(f);
    const v2 = f.vx * f.vx + f.vy * f.vy; if (v2 > 0.05 && f.st !== St.wind) f.face += angDiff(f.face, datan2(f.vy, f.vx)) * (f.k === "slab" ? 0.055 : 0.2);
    else if (f.st === St.hunt) f.face += angDiff(f.face, datan2(this.y - f.y, this.x - f.x)) * 0.15;
  }
  beside(q: FoeE, f: FoeE) { const o = this.landing(f.x, f.y); this.settle(q, o.x, o.y); }
  private stepNest(f: FoeE) {
    f.vx = f.vy = 0; const d2 = (f.x - this.x) ** 2 + (f.y - this.y) ** 2;
    if ((f.hitT < 0.2 || d2 < 49) && f.cd <= 0) { f.cd = 7.5; const n = 2 + (this.cfg.spec.line > 8 ? 1 : 0); for (let i = 0; i < n; i++) { const a = this.rng.f() * TAU; const q = this.addFoe(this.rng.f() < 0.25 ? "skitter" : "drifter", f.x + dcos(a) * 1.3, f.y + dsin(a) * 1.3, St.hunt); if (q) this.beside(q, f); } this.emit({ t: "nest", x: f.x, y: f.y, id: f.id }); }
  }

  // ---------------------------------------------------------------- bosses
  slam(f: FoeE, x: number, y: number, r: number, wait: number, dmg: number) { this.danger.push({ x, y, r, at: this.t + wait, dmg, by: f.id }); this.emit({ t: "telegraph", x, y, r, n: wait, id: f.id }); }
  /** the same, with the longer notice of the lower lines */
  private warn(f: FoeE, x: number, y: number, r: number, wait: number, dmg: number) { this.slam(f, x, y, r, wait * slack(this), dmg); }
  private stepBoss(f: FoeE) {
    const dx = this.x - f.x, dy = this.y - f.y, d = Math.sqrt(dx * dx + dy * dy); let sp = f.sp * wade(f, 0.6);
    if (f.st === St.sleep && d >= 11 && f.hitT >= 0.1) return; if (!f.b!.met) { f.b!.met = true; f.st = St.hunt; f.cd = 1.2; this.emit({ t: "boss", x: f.x, y: f.y, k: f.k, id: f.id }); this.noise(f.x, f.y, 24, "scream", 2, 3, 0.3, {}); return; }
    const rage = f.hp < f.max * 0.4 ? 1.25 : 1; sp *= rage; f.aiT -= DT * rage;
    const bell = this.attrs.filter((a) => a.prio >= 2.9 && a.kind !== "echo").sort((a, b) => (a.x - f.x) ** 2 + (a.y - f.y) ** 2 - (b.x - f.x) ** 2 - (b.y - f.y) ** 2)[0];
    if (f.st === St.wind) { f.vx *= 0.6; f.vy *= 0.6; f.t -= DT / slack(this); f.face += angDiff(f.face, f.wa) * 0.25; if (f.t <= 0) { f.st = St.hunt; f.cd = f.d.cd / rage; if (f.k === "haulback" && f.ai === 2) { f.ai = 3; f.aiT = 1.5; this.emit({ t: "charge", x: f.x, y: f.y, id: f.id }); } } return; }
    if (bossStep(this, f, d, sp, rage)) return;
    if (f.k === "sexton") {
      const b = bell ? this.bells.find((q) => q.attr === bell.id) : null;
      if (bell) { this.follow(f, bell.field, sp * 1.15, bell.x, bell.y, 1.3); if (inside(bell.x - f.x, bell.y - f.y, 2) && f.cd <= 0) { if (b) { b.hp = 0; } bell.until = this.t + 0.7; f.st = St.wind; f.t = 0.7; f.wa = datan2(bell.y - f.y, bell.x - f.x); this.warn(f, bell.x, bell.y, 2.6, 0.7, 18); crack(this, f, bell.x, bell.y); f.mark = 7; } }
      else { this.follow(f, this.playerField, sp * (this.quietT > 2 ? 0.5 : 1), this.x, this.y, 1.4); if (d < f.d.reach + 0.4 && f.cd <= 0) { f.st = St.wind; f.t = f.d.wind; f.wa = datan2(dy, dx); this.warn(f, f.x + dcos(f.wa) * 1.5, f.y + dsin(f.wa) * 1.5, 2.3, f.d.wind, f.d.dmg); this.emit({ t: "wind", id: f.id, k: f.k, x: f.x, y: f.y }); } }
      if (f.mark === 7 && f.st !== St.wind) { f.mark = 0; f.stun = f.b!.hold = 2.6; this.emit({ t: "stagger", x: f.x, y: f.y, id: f.id }); }
      return;
    }
    if (f.k === "haulback") {
      if (f.ai === 3) { // charging
        f.aiT -= DT; const s = 11.5 * rage; f.vx = dcos(f.wa) * s; f.vy = dsin(f.wa) * s; f.face = f.wa;
        this.near(f.x, f.y, 0.7, (o) => { if (o !== f && !o.d.boss && o.env <= 0) { o.env = 0.4; this.hurtFoe(o, 60 * this.cfg.foeHp, "hazard", f.wa, true, 4); } });
        if (d < 1.7 && this.iT <= 0) { this.damage(f.d.dmg, f, f.k); }
        for (const h of this.haz) { if ((h.k === "drum" || h.k === "car") && inside(h.x - f.x, h.y - f.y, 2)) { this.hurtHaz(h, 999, 0); f.plated = false; } else if (h.k === "wall" && !h.st && inside(h.x - f.x, h.y - f.y, 1.9)) this.breach(h); }
        const ax = Math.floor(f.x + dcos(f.wa) * 0.95), ay = Math.floor(f.y + dsin(f.wa) * 0.95);
        if (this.sol(ax, ay) || f.aiT <= 0) { const wall = this.sol(ax, ay) > 0; f.ai = 0; f.aiT = 3; f.vx = f.vy = 0; if (wall && rebound(this, f)) return; if (wall) { f.stun = f.b!.hold = f.b!.hard ? 5 : 3; f.aiT = f.stun; f.plated = false; this.emit({ t: "crash", x: f.x, y: f.y }); this.emit({ t: "stagger", x: f.x, y: f.y, id: f.id }); } }
        return;
      }
      if (f.stun <= 0 && !f.plated && f.aiT < 1.5) f.plated = true;
      const tgt = bell ?? (this.lastShot < 1 || (this.mag === 2 && d < 13) ? { x: this.x, y: this.y } : null);
      if (tgt && f.aiT <= 0 && this.los(f.x, f.y, tgt.x, tgt.y)) { f.ai = 2; f.st = St.wind; f.t = 0.85 / rage; f.wa = datan2(tgt.y - f.y, tgt.x - f.x); this.emit({ t: "chargewarn", x: f.x, y: f.y, a: f.wa, id: f.id, n: f.t * slack(this) }); return; }
      if (bell) this.follow(f, bell.field, sp, bell.x, bell.y, 1.4); else this.follow(f, this.playerField, sp, this.x, this.y, 1.5);
      if (d < f.d.reach + 0.3 && f.cd <= 0) { f.st = St.wind; f.t = 0.8; f.wa = datan2(dy, dx); this.warn(f, f.x + dcos(f.wa) * 1.6, f.y + dsin(f.wa) * 1.6, 2.2, 0.8, 18); }
      return;
    }
    if (f.k === "choir") {
      if (bell && inside(bell.x - f.x, bell.y - f.y, 15)) f.vuln = 0.3;
      this.follow(f, this.playerField, sp * (f.vuln > 0 ? 0.5 : 1), this.x, this.y, 5);
      if (f.aiT <= 0) { f.aiT = 9; this.emit({ t: "song", x: f.x, y: f.y, r: 12, id: f.id }); for (let i = 0; i < 3 + (rage > 1 ? 2 : 0); i++) { const a = (i / 5) * TAU + this.t; const q = this.addFoe(i % 4 === 3 ? "skitter" : "drifter", f.x + dcos(a) * 2.4, f.y + dsin(a) * 2.4, St.hunt); if (q) this.beside(q, f); } }
      if (f.cd <= 0 && d < 15) { f.cd = 2.6 / rage; if (!verse(this, f)) for (let i = 0; i < 3; i++) { const lead = i * 0.35; this.warn(f, this.x + this.vx * lead + this.rng.range(-0.6, 0.6) * i, this.y + this.vy * lead + this.rng.range(-0.6, 0.6) * i, 1.7, 0.95 + i * 0.22, 10); } this.emit({ t: "wind", id: f.id, k: f.k, x: f.x, y: f.y }); }
      return;
    }
    // the Lamplighter: strong in the dark, exposed in light
    let lit = false; this.zone.lamps.forEach((l, i) => { if (this.lampsOn[i] && inside(l.x - f.x, l.y - f.y, 5.5)) lit = true; }); for (const q of this.fires) if (inside(q.x - f.x, q.y - f.y, q.r + 2)) lit = true;
    if (f.burn > 0) lit = true; if (lit) f.vuln = 0.3;
    if (f.aiT <= 0) { f.aiT = 5; let n = 0; this.zone.lamps.forEach((l, i) => { if (this.lampsOn[i] && inside(l.x - f.x, l.y - f.y, 9)) { this.lampsOn[i] = false; n++; } }); if (n) { this.emit({ t: "snuff", x: f.x, y: f.y, r: 9 }); f.stun = 0.5; } }
    if (bell && f.id % 2 === 0 && d > 5) this.follow(f, bell.field, sp, bell.x, bell.y, 1.2); else this.follow(f, this.playerField, sp * (lit ? 0.7 : 1), this.x, this.y, 1.2);
    if (d < 4.2 && f.cd <= 0) { f.st = St.wind; f.t = f.d.wind; f.wa = datan2(dy, dx); for (let k = 1; k <= 3; k++) this.warn(f, f.x + dcos(f.wa) * k * 1.35, f.y + dsin(f.wa) * k * 1.35, 0.95, f.d.wind + k * 0.05, f.d.dmg); backswing(this, f); this.emit({ t: "wind", id: f.id, k: f.k, x: f.x, y: f.y }); }
  }

  // ================================================================ friends
  private stepAllies() {
    for (const a of this.allies) {
      if (a.dead || a.safe) continue; a.hurtT += DT; a.cd -= DT;
      const d = Math.sqrt((a.x - this.x) ** 2 + (a.y - this.y) ** 2);
      if (!a.found) { if (d < 2.2) { a.found = true; this.emit({ t: "found", x: a.x, y: a.y, k: a.k }); if (a.k !== "ringer") this.beat(9); this.noise(a.x, a.y, 9, "gun", 1.6, 2, 0.02, {}); if (a.k === "ringer") this.sc.side += 150 * this.mult; } else continue; }
      const sp = a.k === "dog" ? 5.4 : a.mate ? (d > 4 ? 5.9 : 4.9) : a.k === "ringer" ? 4.5 : this.cfg.ringer === "bram" ? TRAIT.bram.lead : 3.7;
      if (a.mate && d < 3.4 && this.takePlace(a, d)) { /* close by, and in nobody's way */ } else if (d > 2.1) {
        const cx = Math.floor(a.x), cy = Math.floor(a.y); let bv = this.playerField[cy * this.w + cx], bx = 0, by = 0;
        for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) { if ((!ox && !oy) || this.sol(cx + ox, cy + oy) || (ox && oy && (this.sol(cx + ox, cy) || this.sol(cx, cy + oy)))) continue; const v = this.playerField[(cy + oy) * this.w + cx + ox]; if (v < bv) { bv = v; bx = ox; by = oy; } }
        const gx = bx || by ? cx + bx + 0.5 - a.x : this.x - a.x, gy = bx || by ? cy + by + 0.5 - a.y : this.y - a.y, L = Math.sqrt(gx * gx + gy * gy) || 1, s = sp * (d < 3.2 ? 0.6 : 1); a.x += (gx / L) * s * DT; a.y += (gy / L) * s * DT; a.face += angDiff(a.face, datan2(gy, gx)) * 0.25; a.sp = s; this.collide(a, 0.34);
      } else a.sp *= 0.7;
      if (this.tick % 30 === 0) this.keepUp(a, d);
      for (const o of this.allies) if (o !== a && !o.dead && inside(o.x - a.x, o.y - a.y, 0.8)) { const q = o.x - a.x || (o.id > a.id ? 0.01 : -0.01), p = o.y - a.y; a.x -= q > 0 ? 0.025 : -0.025; if (a.mate && Math.abs(p) > 0.05) a.y -= p > 0 ? 0.025 : -0.025; }
      this.keepOut(a);
      if (a.k.startsWith("survivor") && !a.mate && this.tick % 24 === 0 && a.sp > 1) this.noise(a.x, a.y, 5.5, "gun", 1.4, 1.2, 0.0008, {});
      if (a.k === "ringer" && a.cd <= 0) { let f: FoeE | null = null, bd = 99; this.near(a.x, a.y, 9, (q, d2) => { if (d2 < bd && (q.st === St.hunt || q.st === St.wind) && this.los(a.x, a.y, q.x, q.y)) { bd = d2; f = q; } }); if (f) { const q = f as FoeE; a.cd = 0.55; a.face = datan2(q.y - a.y, q.x - a.x); this.emit({ t: "allyfire", x: a.x, y: a.y, a: a.face, r: Math.sqrt(bd) }); this.hurtFoe(q, 17 * this.cfg.stats.dmg, "shot", a.face, false, 0.3); } }
      if (a.k === "dog" && this.tick % 30 === 0) { let c: { x: number; y: number } | null = null, bd = 1e9; for (const q of this.caches) if (!q.open && !q.sealed) { const D = (q.x - this.x) ** 2 + (q.y - this.y) ** 2; if (D < bd) { bd = D; c = q; } } this.marker = c ? { x: (c as { x: number; y: number }).x, y: (c as { x: number; y: number }).y, k: "cache" } : null; }
      if (a.hp <= 0 && a.k !== "dog") { a.dead = true; if (a.mate) this.mateFalls(a); else this.emit({ t: "allydown", x: a.x, y: a.y, k: a.k }); }
      else if (a.mate) this.stepMate(a);
    }
  }

  /** Someone from home gets on. They make no sound of their own and nobody quiet takes notice of them. */
  private joinMate(m: Mate) {
    const i = this.crew.length, w = this.face + Math.PI + PLACES[i][0], o = this.landing(this.x + dcos(w) * PLACES[i][1] * 0.8, this.y + dsin(w) * PLACES[i][1] * 0.8), hp = Math.round((80 + m.lv * 5) * this.cfg.stats.hp), same = this.crew.filter((q) => q.mate === m.trade).length, k2 = shareAt(same);
    const a: Ally = { id: this.nid++, k: m.look, x: o.x, y: o.y, px: o.x, py: o.y, face: 0, hp, max: hp, found: true, safe: false, dead: false, cd: 3 + i * 0.35, sp: 0, hurtT: 9, mate: m.trade, lv: m.lv, name: m.name, gave: 0, pid: m.id, at: i, k2 }; this.crew.push(a); this.allies.push(a);
    if (m.trade === "lookout") this.early += LOOKOUT.warn(m.lv) * k2; if (m.trade === "hauler") this.kit.sack ??= { parts: [], guns: [] };
  }
  private mateFalls(a: Ally) {
    this.emit({ t: "matedown", x: a.x, y: a.y, k: a.name, id: a.id }); if (a.mate === "lookout") { this.early = 0; let n = 0; for (const q of this.crew) if (q.mate === "lookout" && !q.dead) this.early += LOOKOUT.warn(q.lv ?? 1) * shareAt(n++); if (!n) this.spots = []; }
    const s = this.kit.sack; if (a.mate !== "hauler" || !s) return; const left = this.load; // what nobody else can carry lies in the street
    for (const p of s.parts.splice(left.junk)) { this.drop("part", a.x, a.y, 1); this.picks[this.picks.length - 1].part = p; } for (const b of s.guns.splice(left.guns)) { this.drop("gun", a.x, a.y, 1); this.picks[this.picks.length - 1].gun = b; } if (!left.guns) delete this.kit.sack;
  }
  /** Keeps someone who rides along behind you and out of the way of your shots: a place each, held loosely. False when the place is walled off. */
  private takePlace(a: Ally, d: number): boolean {
    const P = PLACES[a.at ?? 0], w = this.face + Math.PI + P[0], tx = this.x + dcos(w) * P[1], ty = this.y + dsin(w) * P[1], gx = tx - a.x, gy = ty - a.y, L = Math.sqrt(gx * gx + gy * gy) || 1;
    const off = angDiff(this.face, datan2(a.y - this.y, a.x - this.x)), front = Math.abs(off) < 0.75; if (this.sol(Math.floor(tx), Math.floor(ty))) return d < 2.1 && !front;
    if (!front && L < (a.sp > 0.5 ? 0.45 : 1.7)) { a.sp *= 0.7; return true; }
    let vx = gx / L, vy = gy / L; if (front || d < 1) { const s = off >= 0 ? 1 : -1, q = this.face + s * (Math.PI / 2 + 0.35); vx = dcos(q); vy = dsin(q); } // round you, never across you
    const v = front ? 4.6 : L > 1.5 ? 4.2 : 2.6; a.x += vx * v * DT; a.y += vy * v * DT; a.face += angDiff(a.face, datan2(vy, vx)) * 0.25; a.sp = v; this.collide(a, 0.34); return true;
  }
  private stepMate(a: Ally) {
    const lv = a.lv ?? 1, k2 = a.k2 ?? 1; if (a.hurtT > 6 && a.hp < a.max && this.tick % 30 === 0) a.hp = Math.min(a.max, a.hp + a.max * 0.015);
    if (this.over || a.cd > 0) return;
    if (a.mate === "gunner") {
      let f: FoeE | null = null, bd = 99; this.near(a.x, a.y, GUNNER.reach, (q, d2) => { if (d2 < bd && (q.st === St.hunt || q.st === St.wind) && this.los(a.x, a.y, q.x, q.y)) { bd = d2; f = q; } }); const q = f as FoeE | null; if (!q) { a.cd = 0.2; return; }
      a.cd = GUNNER.every; a.face = datan2(q.y - a.y, q.x - a.x); this.emit({ t: "allyfire", x: a.x, y: a.y, a: a.face, r: Math.sqrt(bd) }); this.hurtFoe(q, GUNNER.hit(lv) * k2 * this.cfg.stats.dmg, "shot", a.face, false, 0.2);
    } else if (a.mate === "medic") {
      a.cd = 0.5; if (this.hurtT < MEDIC.calm || this.hp >= this.maxHp - 1 || this.hp <= 0 || (a.gave ?? 0) >= MEDIC.most(lv) * k2 || !inside(a.x - this.x, a.y - this.y, 6) || this.pressed(7)) return;
      a.cd = MEDIC.every; a.gave = (a.gave ?? 0) + MEDIC.heal; this.heal(MEDIC.heal);
    } else if (a.mate === "lookout") { a.cd = 0.5; this.lookAround(LOOKOUT.sight(lv)); }
    else if (a.mate === "bellhop") {
      a.cd = 0.5; if (this.bells.length || this.tramHere) return; let n = 0, cx = 0, cy = 0; this.near(this.x, this.y, BELLHOP.reach, (q) => { if ((q.st === St.hunt || q.st === St.wind) && !q.d.boss) { n++; cx += q.x; cy += q.y; } }); if (n < BELLHOP.crowd) return;
      // behind the crowd, so that it turns round
      const w = datan2(cy / n - this.y, cx / n - this.x), o = this.landing(this.x + dcos(w) * BELLHOP.away, this.y + dsin(w) * BELLHOP.away); if (inside(o.x - this.x, o.y - this.y, 5)) return;
      a.cd = BELLHOP.every(lv) / k2; a.face = datan2(o.y - a.y, o.x - a.x); a.gave = (a.gave ?? 0) + 1; this.thrown.push({ id: this.nid++, k: "bell", bell: "hand", x: a.x, y: a.y, sx: a.x, sy: a.y, tx: o.x, ty: o.y, t: 0, T: 0.55, small: true }); this.emit({ t: "matebell", x: a.x, y: a.y, k: a.name });
    } else a.cd = 1;
  }
  /** What a lookout sees goes on the map. Now and then they point out one good thing you have not been to: a gun first, then a box. */
  private lookAround(R: number) {
    this.spots = []; let best: { x: number; y: number } | null = null, bv = 1e9, key = "", kind = ""; const at = (x: number, y: number) => inside(x - this.x, y - this.y, R), want = (x: number, y: number, id: string, k: string, w: number) => { const v = Math.sqrt((x - this.x) ** 2 + (y - this.y) ** 2) + w; if (v < bv && !this.called.has(id)) { bv = v; best = { x, y }; key = id; kind = k; } };
    for (const f of this.foes) if (!f.dead && f.k !== "nest" && this.spots.length < 60 && at(f.x, f.y)) this.spots.push({ x: f.x, y: f.y, k: "foe" });
    for (const c of this.caches) if (!c.open && !c.sealed && at(c.x, c.y)) { this.spots.push({ x: c.x, y: c.y, k: "loot" }); want(c.x, c.y, `c${Math.floor(c.x)}.${Math.floor(c.y)}`, "cache", 12); }
    for (const q of this.picks) if ((q.k === "gun" || q.k === "part") && at(q.x, q.y)) { this.spots.push({ x: q.x, y: q.y, k: "loot" }); if (q.k === "gun") want(q.x, q.y, `g${q.id}`, "gun", 0); }
    if (this.marker || !best || this.t < this.calledT || this.pressed(9)) return; const b = best as { x: number; y: number }; this.called.add(key); this.calledT = this.t + 25;
    if (inside(b.x - this.x, b.y - this.y, 6)) return; this.marker = { x: b.x, y: b.y, k: "cache" }; this.emit({ t: "spotted", x: b.x, y: b.y, k: kind });
  }

  /** A friend who gets nowhere for two seconds is set straight on its cell; after six, out of sight, it catches up. */
  private keepUp(a: Ally, d: number) {
    const lost = this.playerField[this.cell(a.x, a.y)] === 65535, still = inside(a.x - (a.ax ?? -99), a.y - (a.ay ?? -99), 0.6);
    a.stuck = d > 3.6 && (still || lost) ? (a.stuck ?? 0) + 1 : 0; a.ax = a.x; a.ay = a.y;
    if (a.stuck >= 2 && !lost) { a.x = Math.floor(a.x) + 0.5; a.y = Math.floor(a.y) + 0.5; }
    if (a.stuck < 6 || (a.stuck < 12 && Math.abs(a.x - this.x) < 7 && Math.abs(a.y - this.y) < 10)) return;
    let bx = this.x, by = this.y, bv = -1; const cx = Math.floor(this.x), cy = Math.floor(this.y); // the open cell close by that is most behind the player
    for (let oy = -3; oy <= 3; oy++) for (let ox = -3; ox <= 3; ox++) { if (this.sol(cx + ox, cy + oy) || this.playerField[(cy + oy) * this.w + cx + ox] > 45) continue; const v = 5 - ox * dcos(this.face) - oy * dsin(this.face); if (v > bv) { bv = v; bx = cx + ox + 0.5; by = cy + oy + 0.5; } }
    a.x = a.px = bx; a.y = a.py = by; a.stuck = 0; this.emit({ t: "rejoin", x: bx, y: by, k: a.k });
  }

  // ================================================================ jobs
  private dropCell() { this.carry = false; const c = this.sites.find((s) => s.k === "cell"); if (c) { c.x = this.x; c.y = this.y; c.on = this.t + 1.2; } this.emit({ t: "dropcell", x: this.x, y: this.y }); }
  private finishJob(full: boolean) {
    if (this.jobDone) return; this.jobDone = true; this.jobFail = !full; this.exitOpen = true;
    if (full) this.sc.job += JOBS[this.job].value * this.mult; if (this.lost) this.sc.job *= Math.max(0.2, 1 - 0.4 * this.lost); this.emit({ t: full ? "jobdone" : "jobfail" });
    if (full && this.job !== "boss" && this.job !== "endless" && !this.first && this.rng.f() < 0.6) this.tempt();
  }
  /** a breaker with five of them against it for six seconds trips back. Twice a zone at most, and never once the job is done */
  private strain(s: SiteE) {
    if (this.trips > 1) return; let n = 0; this.near(s.x, s.y, 1.5, () => n++); s.bad = n >= 5 ? (s.bad ?? 0) + DT : Math.max(0, (s.bad ?? 0) - DT);
    if (s.bad > 6) { s.done = false; s.p = s.bad = 0; this.trips++; this.emit({ t: "tripped", x: s.x, y: s.y, k: s.k }); }
  }
  /** one last thing: a box lights up well off the way home, for a little while */
  private tempt() {
    const e = this.zone.exit, dx = e.x - this.x, dy = e.y - this.y, L2 = dx * dx + dy * dy || 1; let b: { x: number; y: number } | null = null, bv = -1e9;
    for (let k = 0; k < 500; k++) {
      const x = this.rng.int(3, this.w - 4), y = this.rng.int(3, this.h - 4), c = y * this.w + x, f = this.playerField[c]; if (this.solid[c] || f > 750) continue;
      const t = clamp(((x + 0.5 - this.x) * dx + (y + 0.5 - this.y) * dy) / L2, 0, 1), d = Math.sqrt((x + 0.5 - this.x - dx * t) ** 2 + (y + 0.5 - this.y - dy * t) ** 2); if (d < 15 || d > 30) continue;
      const v = (this.zone.room[c] ? 60 : 0) - f * 0.2; if (v > bv) { bv = v; b = { x: x + 0.5, y: y + 0.5 }; }
    }
    if (b) { this.last = { x: b.x, y: b.y, until: this.t + 35 }; this.emit({ t: "lastthing", x: b.x, y: b.y, n: 35 }); }
  }
  /** the tram is on its way, so they come from every side: three pushes, each from somewhere new */
  private stepFinale() {
    const l = this.last;
    if (l && this.t > l.until) { this.last = null; this.emit({ t: "lastgone", x: l.x, y: l.y }); }
    else if (l && inside(l.x - this.x, l.y - this.y, 1.6) && !this.carry) {
      this.last = null; const [a, b] = rollPair(this.rng, this.cfg.spec.line, "lead", this.kit.builds.flatMap((q) => q.parts), this.cfg.ranked); this.either(l.x, l.y, this.more(true) ? { gun: this.rollGun(true) } : { part: a }, { part: b }); this.emit({ t: "lastopen", x: l.x, y: l.y });
      const e = this.edge(15); if (e) for (let left = this.hordeSize(Math.floor(this.stir)) * 0.5; left > 0; left -= 14) this.spawnPack(Math.min(14, left), e, true);
    }
    const p = this.pushes; if (!p || this.tramAt < 0) return; const line = this.cfg.spec.line, wait = this.tramAt - p.at, k = Math.min(1, wait / 24), due = [2, 9, 16][p.n];
    if (due !== undefined && this.t > p.at + due * k) {
      p.n++; const e = this.zone.exit, es = this.zone.edges.filter((q) => !inside(q.x - this.x, q.y - this.y, 12.5) && !inside(q.x - e.x, q.y - e.y, 9)), way = (q: { x: number; y: number }) => datan2(q.y - e.y, q.x - e.x), fresh = es.filter((q) => p.from.every((a) => Math.abs(angDiff(a, way(q))) > 1)), from = fresh.length ? fresh : es; if (!from.length) return;
      const q = this.rng.weighted(from, (o) => { const d = (o.x - e.x) ** 2 + (o.y - e.y) ** 2; return d < 700 ? 6 : d < 1500 ? 2 : 0.3; }); p.from.push(way(q)); for (let left = (FINALE * (line < 2 ? 14 : 20 + Math.min(24, line * 1.5))) / 3; left > 0; left -= 14) this.spawnPack(Math.min(14, left), q, true);
    }
    if (this.tramHere) { // it waits, and whoever holds the doors is paid for it
      const x = this.x - this.zone.exit.x, y = this.y - this.zone.exit.y; if (inside(x, y, 12)) this.nearTram = true; if (!this.nearTram || inside(x, y, 3) || this.doorBonus >= 0.6) return;
      this.doorT += DT; if (this.doorT >= 3) { this.doorT = 0; this.doorBonus = Math.min(0.6, this.doorBonus + 0.12); this.spawnPack(10, undefined, true); this.emit({ t: "doors", x: this.zone.exit.x, y: this.zone.exit.y, n: Math.round(this.doorBonus * 100) }); }
    }
  }
  private stepSites() {
    let left = 0, total = 0; stepJob(this); if (this.md) stepPlay(this, this.md);
    for (const s of this.sites) {
      if (!s.side) total++;
      const d2 = (s.x - this.x) ** 2 + (s.y - this.y) ** 2, close = d2 < 2.1 * 2.1;
      if (s.done) { if (s.k === "breaker" && !this.jobDone) this.strain(s); continue; } if (!s.side) left++;
      const work = (rate = 1) => { if (close && this.hurtT > 0.35 && this.dashT <= 0) { if (s.p === 0) this.emit({ t: "work", x: s.x, y: s.y, k: s.k }); s.p += DT * rate; } else s.p = Math.max(0, s.p - DT * 0.35); return s.p >= s.need; };
      switch (s.k) {
        case "breaker": if (work()) { s.done = true; s.on = this.t + 8; this.noise(s.x, s.y, 24, "machine", 2.5, 8, 0.16, {}); this.emit({ t: "breaker", x: s.x, y: s.y }); this.beat(9); this.hordeB += 8; s.bad = 0; if (!s.paid) { s.paid = true; this.sc.job += 100 * this.mult; } } break;
        case "stash": if (work()) { s.done = true; this.sc.side += 120 * this.mult; this.drop("bronze", s.x, s.y + 1, 2); this.openDraft(); this.emit({ t: "side", x: s.x, y: s.y, k: s.k }); } break;
        case "radio": if (work()) { s.done = true; this.revealed = true; this.sc.side += 140 * this.mult; this.drop("scrap", s.x, s.y + 1, 8); this.noise(s.x, s.y, 18, "machine", 2.4, 4, 0.1, {}); this.emit({ t: "side", x: s.x, y: s.y, k: s.k }); } break;
        case "vault": {
          if (!s.on) { if (close && this.stillT > 0.05) { s.p += DT; if (s.p > 1.2) { s.on = 1; s.p = 0; this.noise(s.x, s.y, 26, "machine", 2.5, 70, 0.2, { own: 1 }); this.emit({ t: "drill", x: s.x, y: s.y }); } } else s.p = 0; break; }
          let n = 0; this.near(s.x, s.y, 1.9, () => n++); s.foe = n >= 4 ? 1 : 0; // jammed by a crowd
          if (!s.foe && d2 < 15 * 15) s.p += DT; const a = this.attrs.find((q) => q.kind === "machine"); if (a) a.until = this.t + 1; if (this.tick % 30 === 0) this.stir = Math.min(5.99, this.stir + 0.012 * this.mods.stirGain);
          if (this.tick % 330 === 0) this.beat(7); if (s.p >= s.need) { s.done = true; if (a) a.until = this.t; this.drop("bronze", s.x, s.y + 1.2, 3); this.drop("scrap", s.x, s.y + 1.2, 12); this.emit({ t: "vault", x: s.x, y: s.y }); }
          break;
        }
        case "bigbell": {
          const cyc = this.t % 12, ringing = cyc < 7.5; if (cyc < DT) { this.noise(s.x, s.y, 60, "machine", 2.6, 7.4, 0.1, {}); this.emit({ t: "bigring", x: s.x, y: s.y, r: 60 }); } s.on = ringing ? 1 : 0;
          if (d2 < 2.6 * 2.6 && this.hurtT > 0.35) { if (s.p === 0) this.emit({ t: "work", x: s.x, y: s.y, k: s.k }); s.p += DT; } else s.p = Math.max(0, s.p - DT * 0.35);
          if (s.p >= s.need) { s.done = true; const a = this.attrs.find((q) => q.kind === "machine"); if (a) a.until = this.t; this.beat(10); this.emit({ t: "stilled", x: s.x, y: s.y }); } break;
        }
        case "cell": {
          if (this.carry) { s.x = this.x; s.y = this.y; if (inside(this.x - this.zone.exit.x, this.y - this.zone.exit.y, 3)) { this.carry = false; s.done = true; this.emit({ t: "cellhome", x: this.x, y: this.y }); } else if (this.tick % 30 === 0) this.noise(this.x, this.y, 7, "gun", 1.6, 1.4, 0.005, {}); }
          else if (d2 < 1.3 * 1.3 && this.t > s.on) { this.carry = true; if (!this.gatherN++) this.beat(3); /* only the first lift draws a crowd, so putting it down to fight is never punished */ this.emit({ t: "carry", x: this.x, y: this.y }); } break;
        }
        case "survivor": { const i = this.sites.filter((q) => q.k === "survivor").indexOf(s), a = this.allies.filter((q) => q.k.startsWith("survivor") && !q.mate)[i]; if (!a || a.dead) { s.done = true; this.lost++; } else if (a.found && inside(a.x - this.zone.exit.x, a.y - this.zone.exit.y, 5.2)) { s.done = true; a.safe = true; this.rescued++; this.sc.job += 200 * this.mult; this.emit({ t: "safe", x: a.x, y: a.y }); } break; }
        case "nest": case "marked": case "boss": { const f = this.foes.find((q) => q.id === s.foe); if (!f || f.dead) { s.done = true; if (s.k === "nest") this.emit({ t: "nestdown", x: s.x, y: s.y }); } else if (f.k === "hush" && hidden(f) && f.st !== St.sleep) { const q = this.prints[this.prints.length - 1]; if (q) { s.x = q.x; s.y = q.y; } } else { s.x = f.x; s.y = f.y; } break; }
      }
    }
    if (!this.jobDone && this.job !== "endless" && !this.md) {
      if (this.job === "gather" && !this.spent && this.tick % 30 === 0 && (this.t > 210 || this.haz.every((h) => h.k === "cable" || h.k === "wall" || h.k === "hydrant" || (h.k === "car" ? h.st > 3 : h.k === "gas" ? h.st > 1 : h.st > 0)))) { this.spent = true; this.emit({ t: "spent" }); }
      if (this.job === "gather") { if (this.gatherN >= this.gatherGoal) this.finishJob(true); }
      else if (total && !this.sites.some((s) => !s.side && !s.done)) this.finishJob(this.job !== "escort" || this.rescued > 0);
    }
    // caches
    for (const c of this.caches) if (!c.open && inside(c.x - this.x, c.y - this.y, 1.35)) {
      c.p += DT; if (c.p < 0.4) continue; c.open = true; this.sc.caches += 40 * this.mult; this.emit({ t: "cache", x: c.x, y: c.y, k: c.k });
      const P = this.plan, big = c.sealed === false || c.k === "find", all = this.cfg.ranked, held = [...this.kit.parts, ...this.kit.builds.flatMap((b) => b.parts)];
      if (this.more() && (big || this.rng.f() < P.crate)) { const [a, b] = rollPair(this.rng, this.cfg.spec.line, big ? "chest" : "street", held, all); this.sinceJunk = 0; this.junkN++; if (big) this.either(c.x, c.y, { part: a }, { part: b }); else this.drop("part", c.x, c.y, 1), (this.picks[this.picks.length - 1].part = a); }
      if (this.more(true) && big && this.rng.f() < (c.sealed === false ? P.gunWall : P.gunChest)) this.dropGun(c.x, c.y);
      if (c.k === "meds") { this.heal(24); this.meds += 2; } else if (c.k === "find") { this.openDraft(); this.drop("bronze", c.x, c.y, 1); } else { this.drop("scrap", c.x, c.y, this.rng.int(5, 8)); if (this.rng.f() < 0.4) this.drop("bronze", c.x, c.y, 1); }
    }
    this.stepFinale();
    // the tram home
    if (this.exitOpen && this.job !== "endless" && !this.md) {
      const e = this.zone.exit, at = inside(e.x - this.x, e.y - this.y, 3);
      if (this.tramAt < 0) { if (at) { this.exitP += DT; if (this.exitP > 1) { this.tramAt = this.t + (this.on("lasttram") ? 13.5 : this.job === "cell" ? 18 : 24) /* a fresh cell brings the tram sooner */; this.pushes = { at: this.t, from: [], n: 0 }; this.noise(e.x, e.y, 34, "tram", 2.3, this.tramAt - this.t, 0.4, {}); this.beat(12); this.emit({ t: "calltram", x: e.x, y: e.y, n: this.tramAt - this.t }); } } else this.exitP = Math.max(0, this.exitP - DT); }
      else if (this.t >= this.tramAt) { if (!this.tramHere) { this.tramHere = true; this.leaveAt = this.t + 17; this.nearTram = false; this.doorT = 0; this.emit({ t: "tram", x: e.x, y: e.y }); } if (at && this.owed) { this.owed--; this.owedT = 0; this.offer(); return; } if (at) { this.over = "cleared"; this.sc.job *= 1 + this.doorBonus; this.emit({ t: "aboard" }); } else if (this.t > this.leaveAt) { this.tramHere = false; this.tramAt = -1; this.exitP = 0; this.doorBonus = 0; this.pushes = null; this.emit({ t: "tramgone" }); } }
    }
    if (this.on("lasttram") && this.t > LAST_TRAM_S && this.over === "" && !(this.tramAt > 0)) { this.over = "down"; this.emit({ t: "missed" }); }
  }

  // ================================================================ Stir, waves, events
  private stepStir() {
    const endless = this.job === "endless";
    let floor = endless && !this.md ? Math.min(5, this.t / 95) : 0;
    this.stir += DT * (endless ? 0.006 : 0.013) * this.mods.stirGain;
    if (this.quietT > 4 && !this.on("restless")) this.stir = Math.max(Math.floor(this.stir) + 0.001, this.stir - DT * 0.02);
    if (this.stir < floor) this.stir = floor; if (this.stir > 5.99) this.stir = 5.99;
    const b = Math.min(5, Math.floor(this.stir));
    while (this.stirBell < b) { this.stirBell++; this.emit({ t: "stir", n: this.stirBell }); if (this.job !== "boss" && (!this.md || this.md.junk)) this.spawnPack(this.cfg.spec.line < 2 ? 5 : this.cfg.spec.line < 3 ? 7 : 10); if (this.chimes.has("loud")) { this.bellCharges = Math.max(this.bellCharges, this.bellMax()); this.gadgets = Math.max(this.gadgets, pocket(this)); } if (this.stirBell === 5 && this.job !== "boss" && !this.md && this.sextonAt < 0) this.sextonAt = this.t + 5; }
    this.stirMax = Math.max(this.stirMax, this.stir);
    if (this.sextonAt > 0 && this.t > this.sextonAt) { this.sextonAt = -2; const e = this.edge(20); if (e) { const f = this.addFoe("sexton", e.x, e.y, St.hunt); if (f) { f.hp = f.max = Math.round(f.max * 0.7); f.b!.met = true; this.emit({ t: "boss", x: e.x, y: e.y, k: "sexton", id: f.id }); } } }
    const extra = endless && !this.md ? 0.8 + this.t / 500 : this.tramAt > 0 ? 1.6 : 1;
    const trickle = this.stepHorde(b, extra) * calm(this) * TRICKLE * (this.twist === "full" ? 0.4 : 1) * (this.first && this.t < 25 ? 0.35 : 1); this.stepDen();
    this.waveB += trickle * this.cl.crowd * STIR_WAVE[b] * DT * (1 + Math.min(0.5, this.cfg.spec.line * 0.02)) * extra * answer(this) * (this.foes.length > 120 ? 0.45 : 1);
    if (this.waveB >= this.packNeed) { this.spawnPack(this.packNeed); this.waveB = 0; this.packNeed = this.rng.range(8, 13 + b * 2.6); if (b >= 4) this.spawnPack(this.packNeed * 0.5); }
    // things that land after a warning
    for (let i = this.danger.length - 1; i >= 0; i--) { const q = this.danger[i]; if (!q || this.t < q.at) continue; /* one that lands can end another */ this.danger.splice(i, 1); if (q.k === "scald") scalded(this, q); else this.emit({ t: "slam", x: q.x, y: q.y, r: q.r }); if (inside(q.x - this.x, q.y - this.y, q.r + 0.15)) { const f = this.foes.find((o) => o.id === q.by) ?? null; if (this.iT <= 0) this.damage(q.dmg, f, q.k ?? "slam", f ?? q); else this.emit({ t: "dodge", x: this.x, y: this.y }); } if (this.count(() => this.near(q.x, q.y, q.r, (f) => { if (f.id !== q.by && !f.d.boss) this.hurtFoe(f, 40 * this.cfg.foeHp, "hazard", datan2(f.y - q.y, f.x - q.x), true, 2); })) >= 3) this.trick("goal", q.x, q.y); }
    for (const c of this.spores) { c.x += c.vx * DT; c.y += c.vy * DT; if (c.x < 3 || c.x > this.w - 3) c.vx = -c.vx; if (c.y < 3 || c.y > this.h - 3) c.vy = -c.vy; }
    // walking near a dark lamp lights it again
    if (this.tick % 10 === 0) this.zone.lamps.forEach((l, i) => { if (!this.lampsOn[i] && inside(l.x - this.x, l.y - this.y, 1.7) && this.t > this.cutUntil && !this.jb.lamps?.i.includes(i)) { this.lampsOn[i] = true; this.emit({ t: "relight", x: l.x, y: l.y }); } });
  }
  /** Fights come in waves with a breath between them: a trickle, a horde with a warning and a side it comes from, then quiet. Returns how much of the trickle runs. */
  private stepHorde(b: number, extra: number): number {
    const h = this.horde; h.t += DT; if (this.md) return this.md.junk ? 1 : this.md.quiet ? 0.25 : this.md.bosses ? 0.5 : 0; if (this.over) return 1; if (this.job === "boss") return this.foes.some((f) => f.b?.met) ? 0.34 : 1;
    if (h.st === 0) {
      this.hordeB += DT * calm(this) * (0.8 + 0.12 * b) * (this.job === "endless" ? 1.3 : 1);
      if (this.first && !this.hordes ? this.t < 75 && !this.sites.some((q) => !q.side && q.done) : this.hordeB < this.hordeDue - this.early) return 1; if (this.tramAt > 0 || this.foes.length > 150 || this.carry) return 1; const e = this.edge(17, true); if (!e) return 1; this.refuel(e);
      this.hordeB = 0; this.hordeDue = this.twist === "open" ? this.rng.range(25, 31) : this.rng.range(24, 48); h.st = 1; h.t = 0; h.x = e.x; h.y = e.y; h.gun = this.leads < this.plan.leads && this.more(true) && this.rng.f() < this.plan.lead ? this.rollGun(true) : null; if (h.gun) { this.leads++; this.gunN++; } h.two = null;
      if (this.twist === "ends") { const way = datan2(e.y - this.y, e.x - this.x); let bv = 1.6; for (const q of this.zone.edges) if (!inside(q.x - this.x, q.y - this.y, 14)) { const v = Math.abs(angDiff(way, datan2(q.y - this.y, q.x - this.x))) - Math.sqrt((q.x - this.x) ** 2 + (q.y - this.y) ** 2) * 0.02; if (v > bv) { bv = v; h.two = q; } } }
      this.emit({ t: "horde", x: e.x, y: e.y, n: 6, k: h.gun ? gunOf(h.gun).name : "", ...(h.two ? { a: h.two.x, r: h.two.y } : {}) }); return 0.3;
    }
    if (h.st === 1) {
      if (h.t < 6 + this.early) return 0.3; h.st = 2; h.t = 0; this.hordes++; const line = this.cfg.spec.line, size = this.hordeSize(b), first = this.nid; let k = 0; for (let left = size * extra; left > 0; left -= 14) this.spawnPack(Math.min(14, left), h.two && k++ % 2 ? h.two : h);
      if (b >= 3) this.spawnPack(size * 0.35); const pack = this.foes.filter((f) => f.id >= first); h.lead = 0; if (h.gun && pack.length) { const f = pack.find((q) => q.k === "drifter" || q.k === "skitter") ?? pack[0]; this.crown(f, h.gun); h.lead = f.id; }
      for (const f of pack) if (f.k === "drifter") { f.sp *= 1.15; if (line > 2 && this.rng.f() < 0.25 + b * 0.06) f.sp *= 1.3; } // some of them run
      h.ids = pack.map((f) => f.id); h.size = h.ids.length; this.emit({ t: "hordein", x: h.x, y: h.y, n: h.size }); return 0.2;
    }
    if (h.st === 2) {
      let led = h.lead > 0; if (this.tick % 10 === 0) { const live = new Set<number>(); for (const f of this.foes) live.add(f.id); h.n = 0; for (const i of h.ids) if (live.has(i)) h.n++; if (h.lead && !live.has(h.lead)) h.lead = -1; led = h.lead > 0; } const won = h.t > 2 && h.n <= h.size * (led || !h.lead ? 0.35 : 0.55); if (!won && h.t < 40) return 0.25;
      h.st = 3; h.t = 0; h.ids = []; if (won) { this.sc.side += 90 * this.mult; this.heal(15); this.charge(0.12); this.drop("scrap", this.x, this.y, 12); if (this.more() && this.rng.f() < this.plan.horde) this.dropPart(this.x, this.y); } this.emit({ t: "lull", x: this.x, y: this.y, n: won ? 90 * this.mult : 0 }); return 0;
    }
    if (h.t > 7) { h.st = 0; h.t = 0; } return 0;
  }
  private hordeSize(b: number) { const line = this.cfg.spec.line; return ((line < 2 ? 16 : 34) + Math.min(34, line * 1.8) + b * 8 + Math.min(18, (this.hordes + 1) * 3)) * 1.3 * this.cl.crowd * answer(this) * (this.twist === "open" ? 1.3 : this.twist === "ends" ? 0.8 : 1) * (0.5 + 0.5 * calm(this)); }
  /** makes one of them a leader, with a gun to drop */
  private crown(f: FoeE, gun: Build) { f.lead = true; f.gun = gun; f.hp = f.max = Math.round(f.max * 5); f.sp *= 1.1; }
  /** two leaders with a few of their own walk from place to place, and go back to it when they lose you */
  private settleDen() {
    const gs = this.zone.gathers.filter((q) => !inside(q.x - this.x, q.y - this.y, 18) && this.playerField[this.cell(q.x, q.y)] < 65535 && !this.sol(Math.floor(q.x), Math.floor(q.y))); if (!gs.length) return;
    for (let i = 0; i < 2; i++) { const p = gs[(i * (gs.length >> 1)) % gs.length], a: Attr = { id: this.nid++, kind: "herd", x: p.x, y: p.y, r: 0, prio: 1, until: 1e9, field: new Uint16Array(this.w * this.h), bell: null, own: 0, slow: 1 }; this.fillField(a.field, p.x, p.y); this.attrs.push(a); for (let k = 0; k < 6; k++) { const f = this.addFoe("drifter", p.x + this.rng.range(-1.5, 1.5), p.y + this.rng.range(-1.5, 1.5), St.march); if (!f) break; this.settle(f, p.x, p.y); f.attr = a.id; f.prio = 1; f.sp *= 1.1; if (!k) this.crown(f, this.rollGun(true)); this.den.push({ id: f.id, attr: a.id, at: 0 }); } }
  }
  private stepDen() {
    if (!this.den.length || this.tick % 30) return; const by = new Map<number, FoeE>(); for (const f of this.foes) by.set(f.id, f); this.den = this.den.filter((q) => by.has(q.id));
    for (const q of this.den) { const f = by.get(q.id)!, a = this.attrById(q.attr); if (!a) continue; if (f.st === St.idle && f.t < 1) { f.st = St.march; f.attr = a.id; f.prio = 1; } if (f.lead && inside(f.x - a.x, f.y - a.y, 3) && this.t > q.at) { q.at = this.t + 14; const o = this.rng.pick(this.zone.gathers); if (!this.sol(Math.floor(o.x), Math.floor(o.y))) { a.x = o.x; a.y = o.y; this.fillField(a.field, a.x, a.y); } } }
  }
  /** A horde with nothing left to use is only a chase. When most things close by are spent, two drums are thrown off a passing cart on the side it comes from. Up to three times a stop, never on a street that is bare on purpose. */
  bring(e: { x: number; y: number }) { this.carts = 0; this.refuel(e); }
  private refuel(e: { x: number; y: number }) {
    const feed = this.job === "gather"; if ((this.cfg.spec.line < 2 && !feed) || this.cfg.spec.mood === "bare" || this.carts > (feed ? 5 : 2)) return; let live = 0; for (const h of this.haz) if (h.k !== "wall" && h.k !== "cable" && (h.k === "car" ? h.st < 3 : h.st === 0) && inside(h.x - this.x, h.y - this.y, 17)) live++; if (live > 2) return;
    const z = this.zone, a0 = datan2(e.y - this.y, e.x - this.x); let made = 0; this.carts++;
    for (let k = 0; k < 40 && made < 2; k++) { const a = a0 + this.rng.range(-0.8, 0.8), d = this.rng.range(6, 10.5), x = Math.floor(this.x + dcos(a) * d), y = Math.floor(this.y + dsin(a) * d); let ok = this.los(this.x, this.y, x + 0.5, y + 0.5) && !this.haz.some((h) => inside(h.x - x - 0.5, h.y - y - 0.5, 3.6)); for (let q = 0; q < 9 && ok; q++) { const u = x - 1 + (q % 3), v = y - 1 + ((q / 3) | 0); if (u < 1 || v < 1 || u >= z.w - 1 || v >= z.h - 1 || this.solid[v * z.w + u]) ok = false; }
      if (!ok || z.rails.some((r) => Math.abs(r.y - y) < 2)) continue; this.haz.push({ i: this.haz.length, k: "drum", x: x + 0.5, y: y + 0.5, r: 0, hp: 18, st: 0, t: 0, charge: 40, v: 0, uses: 1, vx: 0, vy: 0, cells: [] }); this.solid[y * z.w + x] = 2; made++; this.emit({ t: "cart", x: x + 0.5, y: y + 0.5, n: made }); }
    if (made) this.refreshField(true);
  }
  /** What welded guns, big moves and more finds give, the Hushed get back: they bite harder and take a little more. Less on the first line. */
  private bite() { return this.cfg.spec.line < 2 ? 1.15 : this.cfg.ranked ? 1.7 : 1.5; }
  edge(min: number, past = false): { x: number; y: number } | null {
    const es = this.zone.edges.filter((e) => !inside(e.x - this.x, e.y - this.y, min)); if (!es.length) return null;
    return this.rng.weighted(es, (e) => { const d = Math.sqrt((e.x - this.x) ** 2 + (e.y - this.y) ** 2); let k = d < 20 ? 7 : d < 26 ? 4 : d < 40 ? 1.6 : 0.4;
      if (past) for (const h of this.haz) if (h.k !== "wall" && (h.k === "car" ? h.st < 3 : h.st === 0)) { const a = h.x - this.x, b = h.y - this.y, l = a * a + b * b; if (l < 324 && l > 9 && a * (e.x - this.x) + b * (e.y - this.y) > 0.55 * d * Math.sqrt(l)) k += 2; } // past something the player can set off
      return k; });
  }
  /** a push of Hushed when something important happens */
  beat(n: number) { const k = this.cl.crowd * (n + Math.min(7, this.cfg.spec.line * 0.5)) * calm(this); this.spawnPack(k * 0.6); this.spawnPack(k * 0.6); }
  /** sure: they know where to go. Otherwise, after four quiet seconds, they look where you were last heard */
  spawnPack(budget: number, at?: { x: number; y: number }, sure = false) {
    const lost = !sure && this.quietT > 4 && !inside(this.lastLoud.x - this.x, this.lastLoud.y - this.y, 5), to = lost ? this.lastLoud : { x: this.x, y: this.y };
    const e = at ?? this.edge(12.5); if (!e) return; const mix = mixOf(this.cfg.spec), line = this.cfg.spec.line, b = Math.floor(this.stir);
    const ids = (Object.keys(mix.w) as FoeId[]).filter((f) => (FOE_LINE[f] ?? 0) <= line && f !== "low" && (b >= 1 || f === "drifter" || f === "blister"));
    if (b >= 1 && line >= 1 && !ids.includes("skitter")) ids.push("skitter"); const few = this.odd("oddones"); if (few) { budget *= ODD.oddones.budget; for (const q of Object.keys(FOE_LINE) as FoeId[]) if (q !== "low" && !ids.includes(q)) ids.push(q); }
    let gun = this.attrs.find((a) => a.kind === "gun"); if (!gun) { gun = this.noise(to.x, to.y, 0.1, "gun", 1.5, 14, 0) ?? undefined; } else { gun.until = Math.max(gun.until, this.t + 14); if (!inside(gun.x - to.x, gun.y - to.y, lost ? 2 : 6)) { gun.x = to.x; gun.y = to.y; this.fillField(gun.field, gun.x, gun.y); } }
    if (lost && this.due("quiet", 12)) this.emit({ t: "quietpack", x: to.x, y: to.y });
    for (let k = 0; k < 30 && budget > 0; k++) { let f = this.rng.weighted(ids, (q) => (mix.w[q] ?? 0.8) * (q === "drifter" ? (few ? ODD.oddones.plain : 1) : this.cl.odd * answer(this))); if (this.on("runners") && f === "drifter" && this.rng.f() < 0.34) f = "skitter"; const n = comes(this, f); if (!n) f = few ? (this.rng.f() < 0.7 ? "skitter" : "blister") : "drifter"; for (let j = 0; j < Math.max(1, n); j++) { budget -= FOES[f].cost; const q = this.addFoe(f, e.x + this.rng.range(-1.4, 1.4), e.y + this.rng.range(-1.4, 1.4), St.lure); if (!q) break; this.settle(q, e.x, e.y); if (gun) { q.attr = gun.id; q.prio = 1.5; } else q.st = St.hunt; } }
    this.emit({ t: "wave", x: e.x, y: e.y });
  }
  private spotNear(min: number, max: number): { x: number; y: number } | null { const g = this.zone.gathers.filter((q) => !inside(q.x - this.x, q.y - this.y, min) && inside(q.x - this.x, q.y - this.y, max) && !this.sol(Math.floor(q.x), Math.floor(q.y))); return g.length ? this.rng.pick(g) : this.zone.gathers[0] ?? null; }
  private stepEvents() {
    if (this.events.length && this.t > this.events[0].at && this.tramAt < 0) {
      const k = this.events.shift()!.k, p = this.spotNear(12, 34); if (!p && k !== "cut") return;
      if (k === "drop") { this.supply = { x: p!.x, y: p!.y, at: this.t + 6 }; this.noise(p!.x, p!.y, 26, "drop", 2.45, 10, 0.1, {}); this.marker = { x: p!.x, y: p!.y, k: "drop" }; }
      else if (k === "herd") {
        const a = this.edge(20), es = this.zone.edges; if (!a) return; let b = es[0], bd = 0; for (const e of es) { const d = (e.x - a.x) ** 2 + (e.y - a.y) ** 2; if (d > bd) { bd = d; b = e; } }
        const at: Attr = { id: this.nid++, kind: "herd", x: b.x, y: b.y, r: 0, prio: 1, until: this.t + 60, field: this.pool.pop() ?? new Uint16Array(this.w * this.h), bell: null, own: 0, slow: 1 }; this.fillField(at.field, b.x, b.y); this.attrs.push(at);
        for (let i = 0; i < 26; i++) { const q = this.addFoe("drifter", a.x + this.rng.range(-2, 2), a.y + this.rng.range(-2, 2), St.march); if (q) { q.attr = at.id; q.prio = 1; q.sp *= 1.1; this.settle(q, a.x, a.y); } }
      } else if (k === "cut") { this.cutUntil = this.t + 40; this.lampsOn = this.lampsOn.map((v, i) => (this.zone.lamps[i].c === 1 ? v : false)); }
      else if (k === "ally") { const o = this.landing(p!.x, p!.y); this.allies.push({ id: this.nid++, k: "ringer", x: o.x, y: o.y, px: o.x, py: o.y, face: 0, hp: Math.round(90 * this.cfg.stats.hp), max: Math.round(90 * this.cfg.stats.hp), found: false, safe: false, dead: false, cd: 0, sp: 0, hurtT: 9 }); for (let i = 0; i < 6; i++) { const a = (i / 6) * TAU, q = this.addFoe("drifter", o.x + dcos(a) * 4, o.y + dsin(a) * 4, St.idle); if (q) this.settle(q, o.x, o.y); } this.marker = { x: o.x, y: o.y, k: "ally" }; }
      else if (k === "dog") { const o = this.landing(this.x + 4, this.y + 4); this.allies.push({ id: this.nid++, k: "dog", x: o.x, y: o.y, px: o.x, py: o.y, face: 0, hp: 9999, max: 9999, found: true, safe: false, dead: false, cd: 0, sp: 0, hurtT: 9 }); }
      else if (k === "trader") { const o = this.landing(p!.x, p!.y); this.trader = { x: o.x, y: o.y, p: 0, used: false, goods: this.stock(), away: false }; this.marker = { x: o.x, y: o.y, k: "trader" }; }
      this.emit({ t: "event", k, x: p?.x, y: p?.y });
    }
    if (this.supply && this.t > this.supply.at) { const s = this.supply; this.supply = null; const o = this.landing(s.x, s.y); s.x = o.x; s.y = o.y; this.caches.push({ x: s.x, y: s.y, k: "find", open: false, p: 0 }); this.drop("scrap", s.x, s.y, 10); this.drop("bronze", s.x, s.y, 1); this.emit({ t: "landed", x: s.x, y: s.y }); }
    if (this.trader && !this.trader.used) { const q = this.trader; if (inside(q.x - this.x, q.y - this.y, 2)) { if (!q.away && this.hurtT > 0.6 && !this.carry) { q.p += DT; if (q.p > 0.7) { q.p = 0; this.deal = q.goods; this.emit({ t: "deal" }); } } } else { q.p = 0; if (!inside(q.x - this.x, q.y - this.y, 3)) q.away = false; } }
    if (this.cutUntil && this.t > this.cutUntil) { this.cutUntil = 0; this.lampsOn = this.zone.lamps.map((l, i) => l.on || this.lampsOn[i]); this.emit({ t: "poweron" }); }
    if (this.marker && this.tick % 15 === 0 && inside(this.marker.x - this.x, this.marker.y - this.y, 3)) this.marker = null;
  }
  private fullT = 0; /** the gun asked for with Next, while it is in reach */ private want = 0;
  private stepPicks() {
    const R = PLAYER.pickup;
    for (let i = this.picks.length - 1; i >= 0; i--) {
      const q = this.picks[i]; q.t += DT; const dx = this.x - q.x, dy = this.y - q.y, d2 = dx * dx + dy * dy; if (q.left && d2 > R * R) q.left = false; if (q.t < 0.35 || d2 > R * R || q.left) continue;
      if (q.k === "gun" || (q.two && d2 > 0.7 * 0.7)) continue; // it stays on the ground until the player says what to do with it
      if (q.k === "part" && this.stuffed) { if (d2 < 1 && this.t > this.fullT) { this.emit({ t: "bagfull", x: q.x, y: q.y, k: q.part }); } if (d2 < 1) this.fullT = this.t + 4; continue; } // no room: it stays where it is, in view
      const d = Math.sqrt(d2) || 0.01; if (d > 0.5 && !q.two) { const s = Math.min(d, 9 * DT); q.x += (dx / d) * s; q.y += (dy / d) * s; continue; }
      this.picks.splice(i, 1); if (q.two) { this.shut(q); i = Math.min(i, this.picks.length); } this.take(q);
    }
    void PKEYS; this.offerFloor();
  }
  /** one thing off the ground is yours. Junk needs a place: see stuffed */
  private take(q: Pick) {
    if (q.k === "scrap") this.scrap += q.n; else if (q.k === "bronze") this.bronze += q.n; else if (q.k === "meds") this.meds += q.n;
    else if (q.k === "part") { if (this.kit.parts.length < BAG_PARTS) { this.kit.parts.push(q.part!); this.emit({ t: "junk", x: q.x, y: q.y, k: q.part, n: this.kit.parts.length }); } else { this.kit.sack!.parts.push(q.part!); this.emit({ t: "stowed", x: q.x, y: q.y, k: "junk", n: this.kit.sack!.parts.length }); } return; }
    this.emit({ t: "pickup", x: q.x, y: q.y, k: q.k, n: q.n });
  }
  /** The stop is over the moment the tram takes you. What was already on its way into your hands comes along: whatever lies within reach, and what Button has in its mouth */
  private sweep() {
    const R = PLAYER.pickup; for (const q of [...this.picks]) { if (q.k === "gun" || q.two || q.left || (q.k === "part" && this.stuffed) || !(inside(q.x - this.x, q.y - this.y, R) || this.pups.some((p) => p.has && p.want === q.id))) continue; this.picks.splice(this.picks.indexOf(q), 1); this.take(q); }
  }
  /** the kit as it goes on from here. Your own guns always come home, so one still lying in a finished street is sent after you, welds and all */
  private carried(): Kit { const k = copyKit(this.kit); if (this.over === "cleared") for (const q of this.picks) if (q.gun?.own) (k.sent ??= []).push(copyBuild(q.gun)); return k; }
  /** which gun on the ground is on offer: the nearest. The one already on offer keeps its place until another is clearly closer, so two side by side don't flicker */
  private offerFloor() {
    const was = this.floor; this.floor = null; let fd = 99; if (this.carry) return; if (this.want) { const q = this.picks.find((o) => o.id === this.want); if (q && q.t > 0.35 && inside(q.x - this.x, q.y - this.y, REACH + 0.4)) { this.floor = q; return; } this.want = 0; } for (const q of this.picks) if (q.k === "gun" && q.t > 0.35) { const d = Math.sqrt((q.x - this.x) ** 2 + (q.y - this.y) ** 2) - (q === was ? 0.4 : 0); if (d < fd && d < REACH) { fd = d; this.floor = q; } }
  }
  /** the next gun within reach, in the order they fell, round and round */
  private nextGun() { const l = this.picks.filter((q) => q.k === "gun" && q.t > 0.35 && inside(q.x - this.x, q.y - this.y, REACH)).sort((a, b) => a.id - b.id), i = this.floor ? l.indexOf(this.floor) : -1; if (l.length < 2 || this.carry) return; this.want = l[(i + 1) % l.length].id; this.offerFloor(); }
  /** the gun on the ground: into the hand, with the old one left in its place, or into the bag. hand: 0 the gun in use, 1 or 2 that hand, 3 none: show the next one. A full bag opens, to make room */
  private grab(bag: boolean, hand: number) {
    if (hand === 3) { this.nextGun(); return; }
    const q = this.floor, k = this.kit; if (!q || this.carry) return; const g = copyBuild(q.gun!), name = gunOf(g).name;
    if (bag && k.guns.length >= BAG_GUNS && k.sack && k.sack.guns.length < this.load.guns) { this.shut(q); this.want = 0; k.sack.guns.push(g); this.picks.splice(this.picks.indexOf(q), 1); this.floor = null; this.emit({ t: "stowed", x: q.x, y: q.y, k: name, n: 0 }); return; }
    if (bag && k.guns.length >= BAG_GUNS) { this.openBag(); return; } this.shut(q); this.want = 0;
    if (bag || k.builds.length < 2) { if (bag) k.guns.push(g); else { k.builds.push(g); this.ammo.push(gunOf(g).mag); this.wi = k.builds.length - 1; this.reload = 0; this.fireCd = 0.18; } this.picks.splice(this.picks.indexOf(q), 1); this.emit({ t: "gotgun", x: q.x, y: q.y, k: name, n: bag ? 1 : 0 }); }
    else { const i = hand === 1 || hand === 2 ? hand - 1 : this.wi, old = k.builds[i]; k.builds[i] = g; q.gun = copyBuild(old); q.t = 0; this.wi = i; this.ammo[i] = gunOf(g).mag; this.reload = 0; this.fireCd = 0.18; this.emit({ t: "took", x: q.x, y: q.y, k: name, n: i, id: q.id }); }
    this.floor = null; this.sync();
  }
  private stepPeal() {
    if (!this.peal) return; this.pealT -= DT;
    for (const p of PEALS) if (this.peal >= p.n && this.pealPaid < p.n) { const prev = PEALS.find((q) => q.n === this.pealPaid)?.score ?? 0; this.sc.peals += (p.score - prev) * this.mult; this.pealPaid = p.n; if (this.mods.pealHeal) this.heal(this.mods.pealHeal); this.emit({ t: "peal", k: p.name, n: this.peal, r: p.n }); break; }
    this.bestPeal = Math.max(this.bestPeal, this.peal);
    if (this.pealT <= 0) { this.peal = 0; this.pealPaid = 0; }
  }

  // ================================================================ result
  score(): { total: number; parts: ZoneResult["parts"] } {
    const ok = this.over === "cleared", end = this.job === "endless";
    const time = ok ? Math.max(0, Math.round((300 - this.t) * 3)) : end ? Math.round(this.t * 6) : 0, health = ok ? Math.round((this.hp / this.maxHp) * 300) : 0;
    const p = { kills: Math.round(this.sc.kills), peals: Math.round(this.sc.peals), job: Math.round(this.sc.job), side: Math.round(this.sc.side), caches: Math.round(this.sc.caches), tricks: Math.round(this.sc.tricks), time, health, rules: 0 };
    const sub = p.kills + p.peals + p.job + p.side + p.caches + p.tricks + p.time + p.health; let k = 0; for (const r of this.cfg.spec.rules) k += RULES[r].score; for (const o of this.cfg.spec.odds ?? []) k += ODDS[o].score; p.rules = Math.round(sub * k);
    return { total: sub + p.rules, parts: p };
  }
  result(): ZoneResult {
    const s = this.score();
    return { cleared: this.over === "cleared", died: this.over === "down", ...(this.crew.some((a) => a.dead) ? { crewDown: this.crew.filter((a) => a.dead).map((a) => a.pid!) } : {}), ...(this.rescued && this.allies.some((a) => a.safe && !a.mate) ? { met: this.allies.filter((a) => a.safe && !a.mate && a.k !== "ringer" && a.k !== "dog").map((a) => a.k as LookId) } : {}), seconds: Math.round(this.t * 10) / 10, score: s.total, parts: s.parts, kills: this.kills, hazardKills: this.hazardKills, takedowns: this.takedowns, killsBy: { ...this.killsBy }, doors: Math.round(this.doorBonus * 100), noise: Math.round(this.noiseSum), stirMax: Math.round(this.stirMax * 100) / 100, bestPeal: this.bestPeal, scrap: this.scrap, bronze: this.bronze, meds: this.meds, rescued: this.rescued, drops: this.drops, finds: [...this.finds], level: this.level, xp: Math.round(this.xp), rerolls: this.rerolls, hp: clamp(this.hp / this.maxHp, 0, 1), ...(this.md?.junk ? { weapons: [...this.cfg.weapons], ...(this.cfg.kit ? { kit: copyKit(this.cfg.kit) } : {}) } : { weapons: [...this.weapons], kit: this.carried() }), ...(this.md ? { goal: Math.round(this.md.got * 1000) / 1000 } : {}), tricks: { ...this.tricks }, welds: [...this.welds], hordes: this.hordes, rung: this.rung, ...(this.over === "down" && !this.md ? fell(this) : {}), ...(this.strange && this.odd("hunter") ? { hunter: huntLeft(this, this.strange) } : {}), bell: this.bell, gadget: this.md ? this.cfg.gadget : this.gadget, street: this.street.list.filter((e) => e.won).map((e) => e.k) };
  }
  /** a fingerprint of the whole state, for repeatability tests */
  hash(): number {
    let h = 2166136261 >>> 0; const f = new Float64Array(1), u = new Uint32Array(f.buffer); const add = (v: number) => { f[0] = v; h = Math.imul(h ^ u[0], 16777619) >>> 0; h = Math.imul(h ^ u[1], 16777619) >>> 0; };
    add(this.x); add(this.y); add(this.hp); add(this.stir); add(this.foes.length); for (const q of this.foes) { add(q.x); add(q.y); add(q.hp); } add(this.sc.kills); add(this.xp); add(this.lastLoud.x); add(this.lastLoud.y); add(this.quietT); add(this.softT); add(this.walkA); add(this.aimId); add(this.hordeB); add(this.hordeDue); add(this.horde.st); add(this.horde.t); add(this.horde.lead); add(this.trips); add(this.lost); add(this.owed); add(this.owedT); add(this.doorBonus); add(this.doorT); add(this.last ? this.last.until : 0); add(this.pushes ? this.pushes.n : -1); add(this.bellCd); add(this.bells.length); add(this.den.length); add(this.rng.mark); return h;
  }
}
void FOES; void LOW;
