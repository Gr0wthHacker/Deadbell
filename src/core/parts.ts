/** The weld bench: junk found in the street, and what comes of joining it to a gun, a bell or a gadget. Two guns make one new gun.
 *  Everything here is data and plain sums, so the bench screen, the guide and the simulation all say the same thing. */
import { GADGETS, BELLS, WEAPONS, type BellId, type GadgetId, type Weapon, type WeaponId } from "./data";
import { PAIRS } from "./pairs";
import type { Rng } from "./rng";

export type PartId = "saw" | "battery" | "petrol" | "spring" | "magnet" | "frost" | "nails" | "fireworks" | "pillow" | "dice" | "mirror" | "clock"
  | "chain" | "soap" | "glue" | "paint" | "honey" | "foghorn" | "scope" | "flywheel" | "piggy" | "fangs" | "balloon" | "anvil" | "boomerang" | "disco" | "candle" | "vane" | "ivy" | "domino";
export type PartTier = "plain" | "good" | "rare";
/** the word and the color each tier is shown in, everywhere */
export const TIER: Record<PartTier, { name: string; color: string }> = { plain: { name: "Plain", color: "#b8cbc6" }, good: { name: "Good", color: "#63d98f" }, rare: { name: "Rare", color: "#ffb347" } };
export interface Part { id: PartId; name: string; /** how it starts the name of what it is on */ adj: string; /** on a gun */ gun: string; /** on a bell, each second it rings, and on a gadget when it works */ burst: string; /** the line it starts turning up on */ at: number; /** how strong it is, and how seldom it turns up */ tier: PartTier }
const P = (id: PartId, name: string, adj: string, gun: string, burst: string, at = 1, tier: PartTier = "plain"): Part => ({ id, name, adj, gun, burst, at, tier });
export const PARTS: Record<PartId, Part> = {
  saw: P("saw", "Saw blade", "Toothed", "Every fourth shot also throws a bouncing blade", "Throws blades out in a ring"),
  battery: P("battery", "Car battery", "Sparking", "Hits jump to one more", "Shocks and stuns everything close"),
  petrol: P("petrol", "Petrol can", "Burning", "One hit in three sets them alight", "Leaves a patch of fire"),
  spring: P("spring", "Bed spring", "Bouncing", "Shots bounce off walls twice", "Flings everything away"),
  magnet: P("magnet", "Scrap magnet", "Magnetic", "Shots bend toward them", "Drags them all into one heap", 2),
  frost: P("frost", "Fire extinguisher", "Frosty", "Hits slow them. Every fifth freezes", "Freezes everything close", 2),
  nails: P("nails", "Jar of nails", "Spiky", "One more shot each time, a little weaker", "Sprays nails in a ring"),
  fireworks: P("fireworks", "Fireworks", "Popping", "Whoever drops goes off with a bang", "Sets off three small blasts", 6, "good"),
  pillow: P("pillow", "Pillow", "Muffled", "Half as loud", "Puffs out a cloud that hides sound"),
  dice: P("dice", "Loaded dice", "Lucky", "One hit in eight does triple", "Does what another part does, by luck", 5, "good"),
  mirror: P("mirror", "Traffic mirror", "Twin", "The first hit splits the shot in two", "A second bell rings close by", 5, "good"),
  anvil: P("anvil", "Anvil", "Heavy", "Hits nearly half again as hard, a little slower", "Lands on everything close", 4, "good"),
  glue: P("glue", "Pot of glue", "Sticky", "Whoever is hit wades for three seconds", "Glues everything close to the spot", 3),
  soap: P("soap", "Bar of soap", "Slippery", "Whoever is hit slides a long way", "They all lose their footing", 2),
  scope: P("scope", "Binoculars", "Far-sighted", "Reaches 40% further and hits a little harder", "Shows them up: they take 30% more", 3),
  piggy: P("piggy", "Piggy bank", "Greedy", "One in seven who drop leave scrap", "Shakes scrap out of the crowd", 3),
  chain: P("chain", "Bicycle chain", "Chained", "Hits drag the next one in, off its feet", "Ties them all together", 4),
  paint: P("paint", "Tin of paint", "Painted", "Whoever is hit takes 30% more for five seconds", "Splashes them all: they take 30% more", 6, "good"),
  balloon: P("balloon", "Balloons", "Floating", "One hit in five lifts them off their feet", "Everything close floats for a moment", 4),
  flywheel: P("flywheel", "Flywheel", "Spinning", "Shoots faster the longer you keep going", "Spins them round and round", 9, "good"),
  boomerang: P("boomerang", "Boomerang", "Returning", "Shots turn round and come back", "Two blades go out and come home", 10, "rare"),
  fangs: P("fangs", "Plastic fangs", "Hungry", "Whoever drops gives you a little health", "Takes health from the crowd for you", 7, "good"),
  honey: P("honey", "Jar of honey", "Honeyed", "Every eighth hit calls the others to that spot", "Calls everyone near, even past a wall", 8, "good"),
  ivy: P("ivy", "Pot of ivy", "Thorny", "Thorns grow where they drop", "Grows a patch of thorns", 12, "rare"),
  foghorn: P("foghorn", "Foghorn", "Blaring", "Every sixth shot blows the front row back", "Blows everything off its feet", 8, "good"),
  domino: P("domino", "Box of dominoes", "Toppling", "Whoever drops takes the next one with them", "One falls, and the rest follow", 13, "rare"),
  disco: P("disco", "Disco ball", "Dazzling", "Every sixth shot goes out six ways", "Beams pick out five of them", 14, "rare"),
  candle: P("candle", "Church candle", "Haunted", "Whoever drops sends a spirit after another", "Four spirits go looking", 28, "rare"),
  vane: P("vane", "Weather vane", "Stormy", "Every fifteenth hit calls down lightning", "Lightning finds the thickest crowd", 27, "rare"),
  clock: P("clock", "Alarm clock", "Ticking", "Every twelfth hit leaves a clock that rings, then blows", "Leaves a clock that rings, then blows", 7, "good"),
};
export const PART_IDS = Object.keys(PARTS) as PartId[];
export const TIER_OF = Object.fromEntries(PART_IDS.map((p) => [p, PARTS[p].tier])) as Record<PartId, PartTier>;
/** junk that can turn up on a line */
export const partsAt = (line: number): PartId[] => PART_IDS.filter((p) => PARTS[p].at <= line);

/** What a gun is made of. a gives the body, b what it does on top. */
export interface Build { a: WeaponId; b: WeaponId | null; parts: PartId[]; /** places for junk its metal gives it, see placesAt. One when left out */ slots?: number; /** the item at home this gun is. 0 is a loaner, none is a find */ own?: number; /** a second one from home that went into it */ ate?: number; /** out of the junk press */ made?: boolean }
/** What a player carries that can be welded. */
export interface Kit { builds: Build[]; bell: PartId | null; gadget: PartId | null; parts: PartId[]; guns: Build[]; /** what a hauler carries: it goes straight home */ sack?: { parts: PartId[]; guns: Build[] }; /** your own guns that left the ride early, as they were when they left */ sent?: Build[] }
export const BAG_PARTS = 6, BAG_GUNS = 2;
/** the most junk any gun holds */
export const GUN_PARTS = 3;
/** Places for junk by the metal of a gun at home, 0 is tin: one on tin, two on copper, three from iron on. */
export const placesAt = (tier: number): number => Math.max(1, Math.min(GUN_PARTS, tier + 1));
/** Places for junk on this gun: what its metal gives, and one more for two guns in one. What is on it already always counts. */
export const slotsOf = (b: Build): number => Math.max(b.parts.length, Math.min(GUN_PARTS, (b.slots ?? 1) + (b.b ? 1 : 0)));
export const SLOTS_LINE = "Tin guns hold one piece of junk, copper two, iron three. Two guns in one hold one more";
export const plain = (a: WeaponId): Build => ({ a, b: null, parts: [] });
export const newKit = (weapons: readonly WeaponId[]): Kit => ({ builds: weapons.map(plain), bell: null, gadget: null, parts: [], guns: [] });
export const copyKit = (k: Kit): Kit => ({ builds: k.builds.map(copyBuild), bell: k.bell, gadget: k.gadget, parts: [...k.parts], guns: k.guns.map(copyBuild), ...(k.sack ? { sack: { parts: [...k.sack.parts], guns: k.sack.guns.map(copyBuild) } } : {}), ...(k.sent?.length ? { sent: k.sent.map(copyBuild) } : {}) });
/** Every gun and every piece of loose junk in a kit, wherever it is carried. All of it comes home, so whoever counts one place more adds it here. */
export const gunsIn = (k: Kit): Build[] => [...k.builds, ...k.guns, ...(k.sack?.guns ?? []), ...(k.sent ?? [])];
export const junkIn = (k: Kit): PartId[] => [...k.parts, ...(k.sack?.parts ?? []), ...(k.bell ? [k.bell] : []), ...(k.gadget ? [k.gadget] : [])];
export const copyBuild = (b: Build): Build => ({ a: b.a, b: b.b, parts: [...b.parts], ...(b.slots ? { slots: b.slots } : {}), ...(b.own !== undefined ? { own: b.own } : {}), ...(b.ate ? { ate: b.ate } : {}), ...(b.made ? { made: true } : {}) });
/** the same gun, whoever it belongs to */
/** What is in the bag now and was not there when the last stop was finished: a fall or an early end leaves it behind. saved: the kit as it stood then */
export function unsaved(now: Kit, saved: Kit | null | undefined): { guns: Build[]; parts: PartId[] } {
  const old = saved ? gunsIn(saved) : [], ps = saved ? junkIn(saved) : [];
  const out: Build[] = []; for (const b of gunsIn(now)) { const i = old.findIndex((q) => q.own === b.own && sameGun(q, b)); if (i >= 0) old.splice(i, 1); else if (!(b.own === 0 && !b.b && !b.parts.length)) out.push(b); }
  return { guns: out, parts: junkIn(now).filter((p) => { const i = ps.indexOf(p); if (i < 0) return true; ps.splice(i, 1); return false; }) };
}
export const sameGun = (a: Build, b: Build): boolean => a.a === b.a && a.b === b.b && a.parts.join() === b.parts.join();

/** Two guns in one, by the pair. body: whose shape and trigger it keeps. */
export interface Hybrid { id: string; name: string; line: string; body: WeaponId; with: WeaponId; /** evens the pairs out: damage */ k: number }
const H = (body: WeaponId, w: WeaponId, name: string, line: string, k = 1): Hybrid => ({ id: pairId(body, w), name, line, body, with: w, k });
export const pairId = (a: WeaponId, b: WeaponId) => (a < b ? `${a}+${b}` : `${b}+${a}`);
const TWICE: Partial<Record<WeaponId, number>> = { nailer: 1.03, crossbow: 0.95, repeater: 0.94, scattergun: 1.23, burner: 0.98, arcrod: 0.73, sawcaster: 1.09, thumper: 0.96 };
export const HYBRIDS: Hybrid[] = [
  H("nailer", "sawcaster", "Saw Gun", "Spits small blades that bounce around the room", 1.31),
  H("nailer", "crossbow", "Stitcher", "Quiet nails that go through three", 0.99),
  H("nailer", "repeater", "Riveter", "Nails that reach across the street", 1.26),
  H("nailer", "scattergun", "Porcupine", "A wall of nails, all at once", 1.28),
  H("nailer", "burner", "Hot Rivets", "Glowing nails that set coats alight", 1.36),
  H("nailer", "arcrod", "Live Wire", "Each nail trails a spark to the next one", 1.19),
  H("nailer", "thumper", "Popcorn", "Every nail pops where it lands", 1.33),
  H("crossbow", "repeater", "Long Reach", "One bolt, the whole length of the street", 1.31),
  H("crossbow", "scattergun", "Harrow", "Five bolts in a fan, nearly silent", 1.53),
  H("crossbow", "burner", "Torchbolt", "A burning bolt through three of them", 1.96),
  H("crossbow", "arcrod", "Lightning Rod", "The bolt lands, then the lightning does", 1.39),
  H("sawcaster", "crossbow", "Buzzbolt", "A quiet blade that comes back to your hand", 1.25),
  H("crossbow", "thumper", "Postman", "Delivers a parcel. The parcel explodes", 1.53),
  H("repeater", "scattergun", "Street Sweeper", "Rifle rounds, a handful at a time", 1.17),
  H("repeater", "burner", "Flarelock", "Long shots that light up whoever they hit", 1.25),
  H("repeater", "arcrod", "Telegraph", "Sends the message down the line", 1.05),
  H("repeater", "sawcaster", "Millwheel", "Rifle rounds with teeth", 1.09),
  H("repeater", "thumper", "Door Knocker", "Knocks once. Nobody answers", 1.14),
  H("scattergun", "burner", "Dragon", "A shove of fire at close range", 1.96),
  H("scattergun", "arcrod", "Thundercloud", "Pellets that argue with each other in lightning", 2.06),
  H("scattergun", "sawcaster", "Kitchen Drawer", "Everything sharp, out at once", 2.05),
  H("scattergun", "thumper", "Fireworks Night", "Eight small bangs in a row", 2.29),
  H("burner", "arcrod", "Toaster", "Flame with a current running through it", 1.16),
  H("sawcaster", "burner", "Catherine Wheel", "A burning wheel that lights the street", 1.37),
  H("thumper", "burner", "Stove", "Lobs a fire that stays where it lands", 1.19),
  H("sawcaster", "arcrod", "Dynamo", "A spinning blade that throws sparks", 1.23),
  H("thumper", "arcrod", "Storm in a Can", "Lands, opens, and there is weather", 1.12),
  H("sawcaster", "thumper", "Lawn Care", "A blade with a bang in every bite", 1.48),
  ...(["nailer", "crossbow", "repeater", "scattergun", "burner", "arcrod", "sawcaster", "thumper"] as WeaponId[]).map((w) => H(w, w, `Double ${WEAPONS[w].name}`, "Two of the same, on one trigger", TWICE[w]!)),
];
for (const [b, w, name, line, k] of PAIRS) HYBRIDS.push(H(b, w, name, line, k));
export const HYBRID: Record<string, Hybrid> = Object.fromEntries(HYBRIDS.map((q) => [q.id, q]));
export const hybridOf = (b: Build): Hybrid | null => (b.b ? HYBRID[pairId(b.a, b.b)] : null);

/** the kinds that shoot by the rules in arms.ts */
export type ArmKind = "sweep" | "bash" | "spray" | "wire" | "sentry" | "hook" | "tune" | "roll" | "tar" | "birds" | "drive";
const ARM_KINDS = new Set<string>(["sweep", "bash", "spray", "wire", "sentry", "hook", "tune", "roll", "tar", "birds", "drive"]);
export const isArm = (g: { kind: string }): boolean => ARM_KINDS.has(g.kind);
/** A gun as the simulation shoots it. */
export interface Gun extends Weapon {
  /** the second gun in it */ mate: WeaponId | null;
  /** chance a hit sets them alight, and how hot, 0 the usual */ burn: number; hot: number; /** jumps from whoever is hit, and the share of the damage they carry */ jump: number; jumpK: number;
  /** walls a shot turns back from */ bounce: number; /** blast where a shot lands: radius and share of the damage */ pop: number; popK: number;
  /** slows and freezes */ chill: number; /** how hard shots bend */ home: number; /** a blade every so many shots */ blade: number;
  /** pieces a shot breaks into at its first hit */ split: number; /** chance of a triple hit */ luck: number; /** whoever drops goes off, m */ bang: number; /** a clock every so many hits */ tick: number;
  /** chance a hit trips them */ trip: number; /** a lash all round every so many shots */ lash: number; /** share of a frontal hit it stops */ guard: number; /** whoever is hit into a wall takes this much of it again */ slam: number; /** a wire every so many hits */ snare: number; /** a stitch at someone else with each shot, as a share */ aside: number; /** seconds of wet */ soak: number; /** how much harder it hits after a while on the trigger */ grow: number; /** an iron ball every so many shots */ ball: number; /** a drop of tar every so many hits */ tarry: number; /** a bird every so many shots */ bird: number; /** how much harder it hits from a standstill */ still: number;
  /** leaves fire where a lobbed shot lands */ stove: boolean; /** drags another one in */ yank: number; /** seconds of wading */ glue: number; /** seconds of paint */ paint: number; /** calls others every so many hits */ honey: number; /** a gust every so many shots */ gust: number; /** gets faster while it fires */ spin: number; /** chance of scrap, health and spirits from whoever drops, thorns, and the share handed on */ greed: number; leech: number; haunt: number; thorn: number; topple: number; /** chance to lift */ lift: number; /** comes back */ ret: boolean; /** six ways every so many shots */ fan: number; /** lightning every so many hits */ storm: number; /** how the shot is drawn */ look: "" | "saw" | "bolt";
}
/** What each gun brings to another one. */
const GIVES: Record<WeaponId, (g: Gun) => void> = {
  nailer: (g) => { g.rate *= 1.55; g.mag = Math.round(g.mag * 1.5); },
  crossbow: (g) => { g.pierce += 2; g.noise *= 0.5; g.range *= 1.25; g.dmg *= 1.35; },
  repeater: (g) => { g.range *= 1.45; g.speed *= 1.25; g.dmg *= 1.4; g.spread *= 0.5; g.mag = Math.round(g.mag * 1.3); },
  scattergun: (g) => { g.pellets += 4; g.spread = Math.max(g.spread, 0.3); g.dmg *= 0.46; g.knock += 0.7; g.noise *= 1.15; },
  burner: (g) => { g.burn = 1; g.hot = 34; g.dmg *= 1.3; if (g.kind === "lob") g.stove = true; },
  arcrod: (g) => { g.jump += 2; g.jumpK = 0.6; g.dmg *= 1.1; },
  sawcaster: (g) => { g.bounce += 3; g.pierce += 2; g.dmg *= 1.2; g.look = "saw"; },
  thumper: (g) => { g.pop = Math.max(g.pop, 1.5); g.popK = 0.75; g.knock += 0.5; g.noise *= 1.25; },
  whip: (g) => { g.lash = g.rate > 4 ? 6 : g.rate > 2 ? 4 : 2; g.trip = 0.2; g.dmg *= 1.1; },
  tramdoor: (g) => { g.guard = 0.35; g.slam = 0.6; g.knock += 1; g.dmg *= 1.1; },
  icebox: (g) => { g.chill += 2; g.dmg *= 1.15; },
  wiregun: (g) => { g.snare = g.rate > 4 ? 10 : 5; g.dmg *= 1.15; },
  treadle: (g) => { g.aside = 0.55; g.mag = Math.round(g.mag * 1.2); },
  harpoon: (g) => { g.yank += 2; g.pierce += 1; g.dmg *= 1.2; },
  hose: (g) => { g.soak = 3; g.knock += 0.8; g.dmg *= 1.2; g.mag = Math.round(g.mag * 1.3); },
  gramophone: (g) => { g.grow = 0.9; g.noise *= 1.3; },
  kegler: (g) => { g.ball = g.rate > 4 ? 8 : g.rate > 2 ? 5 : 2; g.knock += 0.6; g.dmg *= 1.1; },
  tarpot: (g) => { g.tarry = g.rate > 4 ? 12 : 6; g.glue += 1.5; g.dmg *= 1.15; },
  flock: (g) => { g.bird = g.rate > 4 ? 8 : g.rate > 2 ? 5 : 2; g.home += 0.06; g.dmg *= 1.1; },
  spiker: (g) => { g.still = 0.6; g.pierce += 2; g.dmg *= 1.1; },
};
const ADDS: Record<PartId, (g: Gun, n: number) => void> = {
  saw: (g, n) => { g.blade = [4, 3, 2][n]; },
  battery: (g) => { g.jump += 1; g.jumpK = Math.max(g.jumpK, 0.5); },
  petrol: (g) => { g.burn = Math.min(1, g.burn + 0.34); },
  spring: (g) => { g.bounce += 2; g.knock += 0.3; },
  magnet: (g) => { g.home += 0.11; g.range *= 1.08; },
  frost: (g) => { g.chill += 1; },
  nails: (g) => { if (g.kind === "shot") { const was = g.pellets; g.pellets += was > 3 ? 3 : 1; g.dmg *= (was * 1.3) / g.pellets; g.spread = Math.max(g.spread, 0.09); } else g.rate *= 1.3; },
  fireworks: (g) => { g.bang = Math.max(1.7, g.bang + 0.5); },
  pillow: (g) => { g.noise *= 0.5; },
  dice: (g) => { g.luck += 0.125; },
  mirror: (g) => { g.split += g.split ? 1 : 2; },
  clock: (g, n) => { g.tick = [12, 8, 5][n]; },
  anvil: (g) => { g.dmg *= 1.45; g.rate *= 0.84; g.knock += 0.9; },
  glue: (g) => { g.glue += 3; },
  soap: (g) => { g.knock += 1.5; },
  scope: (g) => { g.range *= 1.4; g.dmg *= 1.12; g.speed *= 1.15; },
  piggy: (g) => { g.greed += 0.14; },
  chain: (g) => { g.yank += 1; },
  paint: (g) => { g.paint = 5; g.dmg *= 1.04; },
  balloon: (g) => { g.lift += 0.2; },
  flywheel: (g) => { g.spin += 0.6; },
  boomerang: (g) => { g.ret = true; g.pierce += 1; },
  fangs: (g) => { g.leech += 0.7; },
  honey: (g, n) => { g.honey = [8, 6, 4][n]; },
  ivy: (g) => { g.thorn += 1; },
  foghorn: (g, n) => { g.gust = [6, 4, 3][n]; },
  domino: (g) => { g.topple = Math.min(0.9, g.topple + 0.5); },
  disco: (g, n) => { g.fan = [6, 4, 3][n]; },
  candle: (g) => { g.haunt += 1; },
  vane: (g, n) => { g.storm = [15, 10, 7][n]; },
};
/** Two pieces of junk on the same gun that bring something out in each other. The name goes in front of the gun. */
export interface Recipe { id: string; a: PartId; b: PartId; name: string; line: string; add: (g: Gun) => void }
export const recipeId = (a: PartId, b: PartId) => `r:${a < b ? `${a}+${b}` : `${b}+${a}`}`;
const R = (a: PartId, b: PartId, name: string, line: string, add: (g: Gun) => void): Recipe => ({ id: recipeId(a, b), a, b, name, line, add });
/** n more shots at once, and k times the damage between them all */
const more = (g: Gun, n: number, k: number) => { if (g.kind !== "shot") return; g.dmg *= (g.pellets * k) / (g.pellets + n); g.pellets += n; };
export const RECIPES: Recipe[] = [
  R("saw", "spring", "Pinball", "Everything it throws bounces five more times", (g) => { g.bounce += 5; g.dmg *= 1.1; }),
  R("nails", "spring", "Ricochet", "Four more bounces, and a wider spray", (g) => { g.bounce += 4; more(g, 1, 1.15); }),
  R("battery", "petrol", "Plasma", "Every hit burns and jumps", (g) => { g.burn = 1; g.jump += 1; }),
  R("frost", "petrol", "Cold Fusion", "Hot meets cold: every hit cracks in a small blast", (g) => { g.pop = Math.max(g.pop, 1.3); g.popK = Math.max(g.popK, 0.5); }),
  R("nails", "pillow", "Pincushion", "Two more nails, and nobody hears them", (g) => { more(g, 2, 1.3); g.noise *= 0.6; }),
  R("battery", "nails", "Live Pins", "The spark finds two more", (g) => { g.jump += 2; }),
  R("petrol", "saw", "Hellwheel", "Blades every second shot, and all of it burns", (g) => { g.blade = 2; g.burn = 1; }),
  R("anvil", "spring", "Pile Driver", "Hits a fifth harder and drives them back", (g) => { g.dmg *= 1.2; g.knock += 1.5; }),
  R("glue", "nails", "Tacky", "They stick where they stand", (g) => { g.glue += 4; g.lift += 0.1; }),
  R("battery", "frost", "Superconductor", "The spark jumps to three more", (g) => { g.jump += 3; g.jumpK += 0.1; }),
  R("magnet", "nails", "Compass Needle", "Every nail turns to find someone", (g) => { g.home += 0.16; g.dmg *= 1.1; }),
  R("magnet", "saw", "Bloodhound", "Blades every second shot, and they hunt", (g) => { g.blade = 2; g.home += 0.08; }),
  R("fireworks", "petrol", "Bonfire Night", "Whoever drops goes off with twice the bang", (g) => { g.bang += 1.2; g.burn = Math.min(1, g.burn + 0.3); }),
  R("fireworks", "spring", "Jack in the Box", "Bounces, then bangs", (g) => { g.bounce += 2; g.pop = Math.max(g.pop, 1.2); g.popK = Math.max(g.popK, 0.4); }),
  R("dice", "piggy", "Casino", "Twice the luck and twice the scrap", (g) => { g.luck += 0.125; g.greed += 0.16; }),
  R("soap", "spring", "Banana Skin", "They go down and stay down", (g) => { g.lift += 0.25; g.knock += 0.6; }),
  R("pillow", "scope", "Nobody Home", "Half again as hard, and quieter still", (g) => { g.dmg *= 1.45; g.noise *= 0.6; }),
  R("dice", "mirror", "Double or Nothing", "The split shots split again", (g) => { g.split += 1; g.luck += 0.05; }),
  R("battery", "chain", "Jump Leads", "Drags them in and lights them up", (g) => { g.jump += 2; g.yank += 1; }),
  R("anvil", "chain", "Ball and Chain", "Heavy, and it brings a friend", (g) => { g.dmg *= 1.25; g.yank += 2; }),
  R("magnet", "paint", "Target Practice", "Shots go where the paint is", (g) => { g.home += 0.14; g.dmg *= 1.15; }),
  R("anvil", "balloon", "Cartoon Physics", "Up they go, down it comes", (g) => { g.lift += 0.15; g.dmg *= 1.25; }),
  R("battery", "balloon", "Static Cling", "The lifted ones carry the spark", (g) => { g.lift += 0.12; g.jump += 1; }),
  R("clock", "pillow", "Snooze Button", "Twice as many clocks", (g) => { g.tick = Math.max(3, Math.round(g.tick / 2)); }),
  R("clock", "fireworks", "Countdown", "Clocks and bangs, both sooner", (g) => { g.tick = Math.max(3, Math.round(g.tick * 0.6)); g.bang += 0.5; }),
  R("flywheel", "nails", "Sewing Machine", "Winds up a good deal further", (g) => { g.spin += 0.4; g.mag = Math.round(g.mag * 1.3); }),
  R("flywheel", "petrol", "Afterburner", "Fast, and on fire", (g) => { g.spin += 0.4; g.burn = 1; }),
  R("boomerang", "saw", "Yo-yo", "Blades every second shot, there and back", (g) => { g.blade = 2; g.pierce += 2; }),
  R("boomerang", "scope", "Round Trip", "Goes further, comes back harder", (g) => { g.range *= 1.25; g.dmg *= 1.25; }),
  R("dice", "fangs", "Blood Bank", "Drinks deeper, and sometimes much deeper", (g) => { g.leech += 1.1; g.luck += 0.05; }),
  R("glue", "honey", "Sticky Toffee", "They come for it and never leave", (g) => { g.honey = Math.max(3, g.honey - 3); g.glue += 3; }),
  R("honey", "fireworks", "Party Trick", "Calls them over, then goes off", (g) => { g.honey = Math.max(3, g.honey - 2); g.bang += 0.8; }),
  R("frost", "ivy", "Winter Garden", "Freezes sooner, and thorns come up through the ice", (g) => { g.chill += 2; g.thorn += 1; }),
  R("foghorn", "soap", "Slip and Slide", "Every third shot clears the floor", (g) => { g.gust = 3; g.knock += 0.8; }),
  R("dice", "domino", "House of Cards", "The whole row comes down", (g) => { g.topple = 0.85; g.luck += 0.05; }),
  R("disco", "mirror", "Hall of Mirrors", "Six ways, and each one splits", (g) => { g.fan = Math.max(2, g.fan - 2); g.split += 1; }),
  R("disco", "paint", "Rave", "Every third shot fills the room", (g) => { g.fan = 3; g.dmg *= 1.1; }),
  R("candle", "clock", "Witching Hour", "Two spirits for everyone who drops", (g) => { g.haunt += 1; g.tick = Math.max(3, g.tick - 4); }),
  R("candle", "fangs", "Old Castle", "Spirits hunt, and you drink", (g) => { g.haunt += 1; g.leech += 0.5; }),
  R("battery", "vane", "Storm Chaser", "Lightning twice as often", (g) => { g.storm = Math.max(4, Math.round(g.storm / 2)); g.jump += 1; }),
  R("foghorn", "vane", "Weather Report", "Wind, then lightning", (g) => { g.gust = Math.max(3, g.gust - 2); g.storm = Math.max(5, g.storm - 5); }),
  R("magnet", "chain", "Scrapyard", "Pulls in two at a time", (g) => { g.yank += 2; g.home += 0.06; }),
];
export const RECIPE: Record<string, Recipe> = Object.fromEntries(RECIPES.map((q) => [q.id, q]));
/** the recipes in a build, the newest first */
export function recipesIn(parts: readonly PartId[]): Recipe[] { const out: Recipe[] = []; for (let i = parts.length - 1; i > 0; i--) for (let j = i - 1; j >= 0; j--) { const q = RECIPE[recipeId(parts[i], parts[j])]; if (q && !out.includes(q)) out.push(q); } return out; }
/** the second piece of the same junk does half as much, the third a quarter. What comes in whole pieces, like one more nail, stays whole and hits softer */
function less(g: Gun, was: Gun, k: number) { const to = was.dmg * was.pellets, now = g.dmg * g.pellets; g.dmg = (to + (now - to) * k) / g.pellets; for (const f of ["rate", "range", "speed", "noise", "knock", "luck", "bang", "home", "spin", "greed", "leech", "topple", "lift", "glue", "burn"] as const) g[f] = was[f] + (g[f] - was[f]) * k; }
const cache = new Map<string, Gun>();
/** The gun a build makes. The same build always gives the same object. */
export function gunOf(b: Build): Gun { const key = `${b.a}|${b.b ?? ""}|${b.parts.join()}`, old = cache.get(key); if (old) return old; const g = forge(b); if (cache.size > 4000) cache.clear(); cache.set(key, g); return g; }
export const FAST = { rate: 4, range: 10.5, k: 0.35 } as const;
/** the same, made fresh each time */
export function forge(b: Build): Gun {
  const hy = hybridOf(b), body = hy ? hy.body : b.a, w = WEAPONS[body];
  const g: Gun = { ...w, mate: hy ? hy.with : null, burn: 0, hot: 0, jump: 0, jumpK: 0, bounce: 0, pop: 0, popK: 0, chill: 0, home: 0, blade: 0, split: 0, luck: 0, bang: 0, tick: 0, trip: 0, lash: 0, guard: 0, slam: 0, snare: 0, aside: 0, soak: 0, grow: 0, ball: 0, tarry: 0, bird: 0, still: 0, stove: false, yank: 0, glue: 0, paint: 0, honey: 0, gust: 0, spin: 0, greed: 0, leech: 0, haunt: 0, thorn: 0, topple: 0, lift: 0, ret: false, fan: 0, storm: 0, look: body === "crossbow" ? "bolt" : "" };
  if (hy) { if (hy.body === hy.with) { g.rate *= 1.45; g.dmg *= 1.15; g.mag = Math.round(g.mag * 1.6); } else GIVES[hy.with](g); g.dmg *= hy.k; g.name = hy.name; g.line = hy.line; }
  const n: Partial<Record<PartId, number>> = {}; for (const p of b.parts) { const k = n[p] ?? 0, was = k ? { ...g } : null; ADDS[p](g, Math.min(2, k)); if (was) less(g, was, k === 1 ? 0.5 : 0.25); n[p] = k + 1; } for (const q of recipesIn(b.parts)) q.add(g);
  // fast guns pay for a long reach: past the far side of a street the last meters count for less
  if (g.kind === "shot" && g.rate > FAST.rate && g.range > FAST.range) g.range = FAST.range + (g.range - FAST.range) * FAST.k;
  g.name = nameOf(b); return g;
}
/** Such as Frosty Bouncing Saw Gun: the last two different parts, then the gun. */
export function nameOf(b: Build): string {
  const own = recipesIn(b.parts)[0], gun = hybridOf(b)?.name ?? WEAPONS[b.a].name; if (own) return `${own.name} ${gun}`;
  const adj: string[] = []; for (let i = b.parts.length - 1; i >= 0 && adj.length < 2; i--) { const a = PARTS[b.parts[i]].adj; if (!adj.includes(a)) adj.push(a); }
  return [...adj, gun].join(" ");
}
export const bellName = (b: BellId, p: PartId | null) => (p ? `${PARTS[p].adj} ` : "") + BELLS[b].name;
export const gadgetName = (g: GadgetId, p: PartId | null) => (p ? `${PARTS[p].adj} ` : "") + GADGETS[g].name;

// ------------------------------------------------------------------ the bench
/** Places on the bench: 0 and 1 the guns in hand, 2 the bell, 3 the gadget, 4 and 5 spare guns, 6 to 11 junk. In the bag also 12 to 15, guns on the ground beside you. */
export const AT = { hand: 0, bell: 2, gadget: 3, spare: 4, part: 6, ground: 12 } as const;
/** what a piece of junk is worth as scrap */
export const JUNK_SCRAP = 2;
/** what prying a piece off a gun costs in the street, from the scrap of the ride */
export const PRY_COST = 6;
export const isPart = (i: number) => i >= AT.part && i < AT.ground, isGun = (i: number) => i < 2 || i === 4 || i === 5;
export const gunAt = (k: Kit, i: number): Build | null => (i < 2 ? k.builds[i] : i === 4 || i === 5 ? k.guns[i - 4] : null) ?? null;
export interface Weld { ok: boolean; why: string; name: string; line: string; /** a pair of guns, or a recipe, for the field book */ hybrid?: string; recipe?: string; /** junk that comes off again: it was there before, or the new gun has no place for it */ back?: PartId[] }
const no = (why: string): Weld => ({ ok: false, why, name: "", line: "" });
/** What joining two things on the bench would make. Changes nothing. */
export function tryWeld(k: Kit, bell: BellId, gadget: GadgetId | null, i: number, j: number): Weld {
  if (i === j) return no("Pick two things"); if (isPart(i) && !isPart(j)) [i, j] = [j, i];
  if (isPart(i)) return no("Junk needs a gun, a bell or a gadget");
  if (isPart(j)) {
    const p = k.parts[j - AT.part]; if (!p) return no("Nothing there");
    const off = (was: PartId | null) => (was ? { back: [was] } : {});
    if (i === AT.bell) return k.bell === p ? no("It already has one") : { ok: true, why: "", name: bellName(bell, p), line: PARTS[p].burst, ...off(k.bell) };
    if (i === AT.gadget) return !gadget ? no("You carry no gadget") : k.gadget === p ? no("It already has one") : { ok: true, why: "", name: gadgetName(gadget, p), line: PARTS[p].burst, ...off(k.gadget) };
    const b = gunAt(k, i); if (!b) return no("Nothing there"); if (b.parts.length >= slotsOf(b)) return no(`It has no place left for junk. It holds ${["none", "one", "two", "three"][slotsOf(b)]}`);
    const n = { ...b, parts: [...b.parts, p] }, was = recipesIn(b.parts), q = recipesIn(n.parts).find((r) => !was.includes(r)); return { ok: true, why: "", name: nameOf(n), line: q ? q.line : PARTS[p].gun, ...(q ? { recipe: q.id } : {}) };
  }
  if (i > j) [i, j] = [j, i]; // whichever was picked first, the one further up keeps its junk
  const a = gunAt(k, i), b = gunAt(k, j); if (!a || !b) return no("Two guns, or a gun and junk");
  if (a.b || b.b) return no("That is already two guns in one"); const m = merge(a, b), hy = hybridOf(m)!, back = [...a.parts, ...b.parts].slice(m.parts.length);
  return { ok: true, why: "", name: nameOf(m), line: hy.line, hybrid: hy.id, ...(back.length ? { back } : {}) };
}
/** both guns' junk goes along, as far as it fits. tryWeld says what does not */
export function merge(a: Build, b: Build): Build { const hy = HYBRID[pairId(a.a, b.a)]; const slots = Math.max(a.slots ?? 1, b.slots ?? 1), own = a.own || b.own, ate = a.own && b.own ? b.own : 0; return { a: hy.body, b: hy.with, parts: [...a.parts, ...b.parts].slice(0, Math.min(GUN_PARTS, slots + 1)), slots, ...(own ? { own } : {}), ...(ate ? { ate } : {}) }; }
/** Joins two things and takes what was used. Returns what tryWeld said. What comes off again goes in the bag, and back holds only what the bag had no room for. */
export function weld(k: Kit, bell: BellId, gadget: GadgetId | null, i: number, j: number): Weld {
  const w = tryWeld(k, bell, gadget, i, j); if (!w.ok) return w; const back = () => { while (w.back?.length && k.parts.length < BAG_PARTS) k.parts.push(w.back.shift()!); return w; }; if (isPart(i) && !isPart(j)) [i, j] = [j, i];
  if (isPart(j)) { const p = k.parts.splice(j - AT.part, 1)[0]; if (i === AT.bell) k.bell = p; else if (i === AT.gadget) k.gadget = p; else gunAt(k, i)!.parts.push(p); return back(); }
  const lo = Math.min(i, j), hi = Math.max(i, j), m = merge(gunAt(k, lo)!, gunAt(k, hi)!);
  if (hi < 2) { k.builds[0] = m; k.builds.splice(1, 1); if (k.guns.length) k.builds.push(k.guns.shift()!); } else { k.guns.splice(hi - 4, 1); if (lo < 2) k.builds[lo] = m; else k.guns[0] = m; }
  return back();
}
