/** All tunable numbers for the game. Distances in meters, times in seconds. */
export const TICK = 30;
export const DT = 1 / TICK;

// ------------------------------------------------------------------ places
export type BiomeId = "oldtown" | "rows" | "port" | "switchyard" | "pinewood" | "galleria";
export const BIOMES: { id: BiomeId; name: string; line: string }[] = [
  { id: "oldtown", name: "Old Town", line: "Crooked streets around a silent square" },
  { id: "rows", name: "The Rows", line: "Yards, fences and unlocked doors" },
  { id: "port", name: "Container Port", line: "Long lanes under the cranes" },
  { id: "switchyard", name: "Switchyard", line: "The trams still run. Mind the rails" },
  { id: "pinewood", name: "Pinewood", line: "Clearings, cabins and tall grass" },
  { id: "galleria", name: "The Galleria", line: "Dark shops off a glass atrium" },
];

// ------------------------------------------------------------------ jobs
export type JobId = "power" | "escort" | "vault" | "cell" | "nest" | "still" | "gather" | "hunt" | "hold" | "lamps" | "cart" | "pit" | "quiet" | "boss" | "endless";
export const JOBS: Record<JobId, { name: string; brief: string; value: number }> = {
  power: { name: "Power up", brief: "Restart three breakers", value: 900 },
  escort: { name: "Bring them in", brief: "Walk two survivors to the tram", value: 1100 },
  vault: { name: "Crack the vault", brief: "Keep the drill running", value: 1100 },
  cell: { name: "Haul the cell", brief: "Carry the battery to the tram", value: 900 },
  nest: { name: "Clear the nest", brief: "Destroy three growths", value: 1000 },
  still: { name: "Still the bell", brief: "Reach the runaway bell and stop it", value: 1000 },
  gather: { name: "Big gather", brief: "Clear a crowd with hazards", value: 1100 },
  hunt: { name: "Hunt", brief: "Bring down the marked one", value: 1200 },
  hold: { name: "Hold the platform", brief: "Keep the marked ground until the horn", value: 1100 },
  lamps: { name: "Light the way", brief: "Relight five lamps", value: 1000 },
  cart: { name: "Push the cart", brief: "Walk the cart to the tram", value: 1100 },
  pit: { name: "Feed the pit", brief: "Lure a crowd onto the trapdoor", value: 1200 },
  quiet: { name: "Not a sound", brief: "Take four keepsakes while they sleep", value: 1000 },
  boss: { name: "End of the line", brief: "Survive what waits at the terminus", value: 2500 },
  endless: { name: "Long Night", brief: "Hold out as long as you can", value: 0 },
};
export const ROUTE_JOBS: JobId[] = ["power", "escort", "vault", "cell", "nest", "still", "gather", "hunt", "hold", "lamps", "cart", "pit", "quiet"];

// ------------------------------------------------------------------ zone rules
export type RuleId = "blackout" | "downpour" | "whiteout" | "spores" | "thinwalls" | "restless" | "fog" | "runners" | "scarce" | "lasttram";
export const RULES: Record<RuleId, { name: string; brief: string; score: number }> = {
  blackout: { name: "Blackout", brief: "Only lamps and your light", score: 0.2 },
  downpour: { name: "Downpour", brief: "Rain hides small sounds. Puddles carry shocks", score: 0.1 },
  whiteout: { name: "Whiteout", brief: "The cold hurts away from fires", score: 0.25 },
  spores: { name: "Spores", brief: "Drifting clouds hurt to breathe", score: 0.15 },
  thinwalls: { name: "Thin walls", brief: "Walls hide no sound", score: 0.15 },
  restless: { name: "Restless", brief: "Stir never settles", score: 0.2 },
  fog: { name: "Heavy fog", brief: "Nobody sees far", score: 0.15 },
  runners: { name: "Runners", brief: "Many Drifters are Skitters", score: 0.25 },
  scarce: { name: "Scarce", brief: "No bandages in caches", score: 0.15 },
  lasttram: { name: "Last tram", brief: "The tram leaves on time, with or without you", score: 0.25 },
};
export const RULE_IDS = Object.keys(RULES) as RuleId[];
export const LAST_TRAM_S = 270;
/** how far a drum reaches, m */
export const DRUM_R = 5.2;

// ------------------------------------------------------------------ player
export const PLAYER = {
  r: 0.36, hp: 100,
  creep: 2.4, run: 4.8, carry: 3.8,
  creepHear: 2, runHear: 7, dashHear: 9,
  dashDist: 4.2, dashTime: 0.2, dashCd: 2.4,
  takedownRange: 1.5,
  bellThrow: 11, pickup: 2.6,
};

// ------------------------------------------------------------------ weapons
export type WeaponId = "nailer" | "crossbow" | "repeater" | "scattergun" | "burner" | "arcrod" | "sawcaster" | "thumper"
  | "whip" | "tramdoor" | "icebox" | "wiregun" | "treadle" | "harpoon" | "hose" | "gramophone" | "kegler" | "tarpot" | "flock" | "spiker";
export interface Weapon {
  id: WeaponId; name: string; line: string; noise: number;
  dmg: number; rate: number; range: number; speed: number; pellets: number; spread: number; pierce: number;
  knock: number; kind: "shot" | "flame" | "arc" | "saw" | "lob" | "sweep" | "bash" | "spray" | "wire" | "sentry" | "hook" | "tune" | "roll" | "tar" | "birds" | "drive"; blast?: number; mag: number; reload: number;
}
export const WEAPONS: Record<WeaponId, Weapon> = {
  nailer: { id: "nailer", name: "Nailer", line: "Fast and light up close", noise: 8, dmg: 9, rate: 6, range: 9, speed: 34, pellets: 1, spread: 0.07, pierce: 0, knock: 0.2, kind: "shot", mag: 28, reload: 1.2 },
  crossbow: { id: "crossbow", name: "Crossbow", line: "Three in a row, nearly silent", noise: 4, dmg: 46, rate: 1.15, range: 14, speed: 30, pellets: 1, spread: 0.01, pierce: 2, knock: 0.6, kind: "shot", mag: 6, reload: 1.6 },
  repeater: { id: "repeater", name: "Repeater", line: "Steady rifle with long reach", noise: 14, dmg: 21, rate: 3.6, range: 15, speed: 42, pellets: 1, spread: 0.03, pierce: 0, knock: 0.4, kind: "shot", mag: 16, reload: 1.5 },
  scattergun: { id: "scattergun", name: "Scattergun", line: "Shoves the front row back", noise: 20, dmg: 14.5, rate: 1.25, range: 8, speed: 30, pellets: 8, spread: 0.42, pierce: 0, knock: 1.6, kind: "shot", mag: 6, reload: 1.9 },
  burner: { id: "burner", name: "Burner", line: "A cone of fire that spreads", noise: 10, dmg: 5, rate: 10, range: 5.6, speed: 12, pellets: 1, spread: 0.24, pierce: 9, knock: 0, kind: "flame", mag: 60, reload: 2 },
  arcrod: { id: "arcrod", name: "Arc Rod", line: "Lightning that jumps", noise: 12, dmg: 24, rate: 1.9, range: 9, speed: 0, pellets: 1, spread: 0, pierce: 3, knock: 0.2, kind: "arc", mag: 12, reload: 1.7 },
  sawcaster: { id: "sawcaster", name: "Sawcaster", line: "A blade that bounces", noise: 11, dmg: 29, rate: 1.05, range: 16, speed: 17, pellets: 1, spread: 0.03, pierce: 99, knock: 0.3, kind: "saw", mag: 5, reload: 1.8 },
  thumper: { id: "thumper", name: "Thumper", line: "Lobs a charge. Loud enough to lure", noise: 24, dmg: 86, rate: 0.75, range: 13, speed: 15, pellets: 1, spread: 0.02, pierce: 0, knock: 2, kind: "lob", blast: 3, mag: 5, reload: 2.4 },
  whip: { id: "whip", name: "Chain Whip", line: "One sweep takes the whole front row", noise: 6, dmg: 32, rate: 1.5, range: 3.6, speed: 0, pellets: 1, spread: 0, pierce: 0, knock: 1.1, kind: "sweep", mag: 14, reload: 1.3 },
  tramdoor: { id: "tramdoor", name: "Tram Door", line: "A shield up front. The shove sends them into things", noise: 9, dmg: 33, rate: 0.95, range: 2.6, speed: 0, pellets: 1, spread: 0, pierce: 0, knock: 3.4, kind: "bash", mag: 8, reload: 1.4 },
  icebox: { id: "icebox", name: "Icebox", line: "Cold spray. Hold it on them until they set", noise: 7, dmg: 5, rate: 10, range: 6.2, speed: 13, pellets: 1, spread: 0.12, pierce: 0, knock: 0, kind: "spray", mag: 50, reload: 1.9 },
  wiregun: { id: "wiregun", name: "Wire Gun", line: "Strings a wire between two walls. Runners get caught", noise: 5, dmg: 36, rate: 0.9, range: 10, speed: 24, pellets: 1, spread: 0.02, pierce: 0, knock: 0.2, kind: "wire", mag: 4, reload: 2 },
  treadle: { id: "treadle", name: "Treadle", line: "An old sewing machine that stitches on its own", noise: 9, dmg: 10.5, rate: 5, range: 9, speed: 30, pellets: 1, spread: 0.02, pierce: 0, knock: 0.3, kind: "sentry", mag: 3, reload: 2.6 },
  harpoon: { id: "harpoon", name: "Harpoon", line: "Reels in whoever it hits, and what is behind them", noise: 10, dmg: 70, rate: 0.95, range: 14, speed: 32, pellets: 1, spread: 0.02, pierce: 2, knock: 0, kind: "hook", mag: 4, reload: 2 },
  hose: { id: "hose", name: "Fire Hose", line: "Washes them back and leaves the street wet", noise: 12, dmg: 3.9, rate: 10, range: 9, speed: 18, pellets: 1, spread: 0.12, pierce: 0, knock: 1.2, kind: "spray", mag: 70, reload: 2.4 },
  gramophone: { id: "gramophone", name: "Gramophone", line: "The longer it plays, the harder it shakes them", noise: 22, dmg: 6.6, rate: 4, range: 8, speed: 0, pellets: 1, spread: 0.02, pierce: 0, knock: 0.1, kind: "tune", mag: 36, reload: 2.2 },
  kegler: { id: "kegler", name: "Kegler", line: "Rolls an iron ball. Rows go down", noise: 16, dmg: 69, rate: 0.72, range: 18, speed: 11, pellets: 1, spread: 0.02, pierce: 0, knock: 2.6, kind: "roll", mag: 3, reload: 2.2 },
  tarpot: { id: "tarpot", name: "Tar Pot", line: "Hot tar where it lands. It slows them, and it burns", noise: 8, dmg: 19, rate: 0.85, range: 11, speed: 14, pellets: 1, spread: 0.02, pierce: 0, knock: 0, kind: "tar", mag: 5, reload: 2.1 },
  flock: { id: "flock", name: "Tin Flock", line: "Wind-up birds that pick their own fights", noise: 6, dmg: 14.5, rate: 1.6, range: 13, speed: 14, pellets: 1, spread: 0.02, pierce: 0, knock: 0.2, kind: "birds", mag: 12, reload: 2 },
  spiker: { id: "spiker", name: "Spike Driver", line: "Stand still to wind it up. Nothing stops the spike", noise: 20, dmg: 168, rate: 0.75, range: 20, speed: 60, pellets: 1, spread: 0.02, pierce: 0, knock: 1.8, kind: "drive", mag: 4, reload: 2 },
};
export const WEAPON_IDS = Object.keys(WEAPONS) as WeaponId[];

// ------------------------------------------------------------------ bells
export type BellId = "hand" | "tin" | "musicbox" | "siren" | "flare";
export interface Bell { id: BellId; name: string; line: string; reach: number; time: number; cd: number; charges: number; stir: number }
export const BELLS: Record<BellId, Bell> = {
  hand: { id: "hand", name: "Hand Bell", line: "Holds a crowd for six seconds", reach: 24, time: 6, cd: 13, charges: 1, stir: 0.05 },
  tin: { id: "tin", name: "Tin Alarm", line: "Two short rings", reach: 18, time: 4, cd: 12, charges: 2, stir: 0.04 },
  musicbox: { id: "musicbox", name: "Music Box", line: "The crowd sways and slows", reach: 14, time: 8, cd: 15, charges: 1, stir: 0.02 },
  siren: { id: "siren", name: "Siren", line: "Calls nearly everything, and wakes the zone", reach: 40, time: 7, cd: 18, charges: 1, stir: 0.5 },
  flare: { id: "flare", name: "Flare Bell", line: "Ends in a burst of flame", reach: 20, time: 5, cd: 16, charges: 1, stir: 0.08 },
};
export const BELL_IDS = Object.keys(BELLS) as BellId[];

// ------------------------------------------------------------------ gadgets
export type GadgetId = "caltrops" | "firebomb" | "smoke" | "barricade" | "mine" | "medkit";
export const GADGETS: Record<GadgetId, { id: GadgetId; name: string; line: string; count: number; throwR: number }> = {
  caltrops: { id: "caltrops", name: "Caltrops", line: "Slow and cut whatever crosses", count: 3, throwR: 7 },
  firebomb: { id: "firebomb", name: "Firebomb", line: "Leaves a burning patch", count: 3, throwR: 9 },
  smoke: { id: "smoke", name: "Smoke jar", line: "Nothing inside can be heard", count: 2, throwR: 7 },
  barricade: { id: "barricade", name: "Barricade", line: "Blocks a gap for 12 seconds", count: 2, throwR: 2 },
  mine: { id: "mine", name: "Trip mine", line: "Waits for a crowd", count: 3, throwR: 2 },
  medkit: { id: "medkit", name: "Medkit", line: "Restores 40 health", count: 1, throwR: 0 },
};
export const GADGET_IDS = Object.keys(GADGETS) as GadgetId[];

// ------------------------------------------------------------------ the Hushed
export type FoeId = "drifter" | "skitter" | "listener" | "blister" | "slab" | "gob" | "crier" | "low" | "echo" | "mender" | "sexton" | "haulback" | "choir" | "lamplighter" | "marked" | "nest"
  | "waxer" | "wether" | "tether" | "kettle" | "stilt" | "moth" | "halves" | "snuffer" | "postmaster" | "carousel" | "diver" | "understudy" | "signalman" | "hush";
export interface Foe {
  id: FoeId; name: string; line: string; hp: number; speed: number; r: number; dmg: number; wind: number; cd: number; reach: number;
  hear: number; sight: number; xp: number; score: number; cost: number; heavy: number; boss?: boolean;
}
export const FOES: Record<FoeId, Foe> = {
  drifter: { id: "drifter", name: "Drifter", line: "Slow, and never alone", hp: 26, speed: 2.35, r: 0.38, dmg: 8, wind: 0.42, cd: 1, reach: 0.95, hear: 1, sight: 5, xp: 3, score: 3, cost: 1, heavy: 1 },
  skitter: { id: "skitter", name: "Skitter", line: "Fast, thin and hungry", hp: 24, speed: 5.1, r: 0.32, dmg: 7, wind: 0.3, cd: 0.9, reach: 0.9, hear: 1.1, sight: 7, xp: 4, score: 5, cost: 1.6, heavy: 0.7 },
  listener: { id: "listener", name: "Listener", line: "Hears three times further, sees nothing", hp: 60, speed: 3.6, r: 0.4, dmg: 18, wind: 0.5, cd: 1.2, reach: 1.15, hear: 3, sight: 0, xp: 8, score: 24, cost: 4, heavy: 1.4 },
  blister: { id: "blister", name: "Blister", line: "Bursts a moment after it drops", hp: 44, speed: 1.5, r: 0.5, dmg: 12, wind: 0.6, cd: 1.4, reach: 1, hear: 1, sight: 5, xp: 6, score: 16, cost: 3, heavy: 1.5 },
  slab: { id: "slab", name: "Slab", line: "Armored in front. Get behind it", hp: 150, speed: 1.65, r: 0.62, dmg: 24, wind: 0.7, cd: 1.7, reach: 1.35, hear: 0.9, sight: 5, xp: 14, score: 45, cost: 6, heavy: 5 },
  gob: { id: "gob", name: "Gob", line: "Spits from range", hp: 40, speed: 1.9, r: 0.42, dmg: 10, wind: 0.6, cd: 2.4, reach: 9, hear: 1, sight: 9, xp: 7, score: 20, cost: 3.5, heavy: 1.2 },
  crier: { id: "crier", name: "Crier", line: "Its scream wakes the zone", hp: 36, speed: 2.1, r: 0.38, dmg: 5, wind: 0.9, cd: 6, reach: 7, hear: 1.2, sight: 8, xp: 9, score: 30, cost: 4, heavy: 1 },
  low: { id: "low", name: "Low", line: "Waits in the grass", hp: 34, speed: 3.4, r: 0.4, dmg: 15, wind: 0.5, cd: 1.2, reach: 1, hear: 0.6, sight: 2.6, xp: 6, score: 16, cost: 2.5, heavy: 1 },
  echo: { id: "echo", name: "Echo", line: "Repeats the last loud sound", hp: 48, speed: 2, r: 0.4, dmg: 8, wind: 0.5, cd: 1.2, reach: 1, hear: 1.6, sight: 5, xp: 9, score: 26, cost: 4, heavy: 1 },
  mender: { id: "mender", name: "Mender", line: "Raises the fallen", hp: 70, speed: 1.8, r: 0.45, dmg: 8, wind: 0.6, cd: 1.4, reach: 1, hear: 1, sight: 5, xp: 12, score: 36, cost: 6, heavy: 1.5 },
  sexton: { id: "sexton", name: "The Sexton", line: "Follows the loudest thing it hears", hp: 2950, speed: 3.1, r: 0.95, dmg: 19, wind: 0.75, cd: 1.8, reach: 2.1, hear: 4, sight: 6, xp: 80, score: 900, cost: 99, heavy: 30, boss: true },
  haulback: { id: "haulback", name: "The Haulback", line: "Charges at every noise", hp: 1350, speed: 1.9, r: 1.1, dmg: 15, wind: 0.9, cd: 2, reach: 2, hear: 3, sight: 7, xp: 80, score: 900, cost: 99, heavy: 60, boss: true },
  choir: { id: "choir", name: "The Choir", line: "Three voices, one song", hp: 1040, speed: 1.5, r: 1.1, dmg: 20, wind: 0.8, cd: 1.8, reach: 2, hear: 3, sight: 8, xp: 80, score: 900, cost: 99, heavy: 40, boss: true },
  lamplighter: { id: "lamplighter", name: "The Lamplighter", line: "Puts out every light", hp: 1320, speed: 2.9, r: 0.8, dmg: 15, wind: 0.55, cd: 1.5, reach: 1.8, hear: 3, sight: 9, xp: 80, score: 900, cost: 99, heavy: 20, boss: true },
  marked: { id: "marked", name: "The Marked", line: "Bigger, angrier, worth it", hp: 1900, speed: 2.7, r: 0.7, dmg: 20, wind: 0.6, cd: 1.5, reach: 1.5, hear: 2, sight: 8, xp: 45, score: 400, cost: 99, heavy: 8 },
  nest: { id: "nest", name: "Growth", line: "Breathing, somehow", hp: 380, speed: 0, r: 0.8, dmg: 0, wind: 1, cd: 9, reach: 0, hear: 0, sight: 0, xp: 15, score: 80, cost: 99, heavy: 999 },
  waxer: { id: "waxer", name: "Waxer", line: "Wax in its ears. No bell will turn it", hp: 46, speed: 2.7, r: 0.42, dmg: 13, wind: 0.5, cd: 1.2, reach: 1.05, hear: 0, sight: 8, xp: 8, score: 22, cost: 3.2, heavy: 1.5 },
  wether: { id: "wether", name: "Bellwether", line: "The ones around it run and keep together. Take it down first", hp: 130, speed: 2.5, r: 0.5, dmg: 12, wind: 0.6, cd: 1.5, reach: 1.1, hear: 1.6, sight: 8, xp: 14, score: 48, cost: 6, heavy: 2 },
  tether: { id: "tether", name: "Tether", line: "Throws a line from across the street, and reels you in", hp: 64, speed: 2.1, r: 0.45, dmg: 9, wind: 0.75, cd: 3, reach: 8, hear: 1, sight: 10, xp: 11, score: 32, cost: 4.5, heavy: 1.6 },
  kettle: { id: "kettle", name: "Kettle", line: "Heats up while it is shot at. Finish it, or leave it alone", hp: 120, speed: 2, r: 0.52, dmg: 14, wind: 0.6, cd: 1.4, reach: 1.2, hear: 1, sight: 6, xp: 12, score: 34, cost: 5, heavy: 2.2 },
  stilt: { id: "stilt", name: "Stilt", line: "Walks over walls, wire and barricades", hp: 90, speed: 2.3, r: 0.4, dmg: 18, wind: 0.7, cd: 1.6, reach: 1.9, hear: 1, sight: 9, xp: 12, score: 36, cost: 5, heavy: 1.2 },
  moth: { id: "moth", name: "Moth", line: "Comes to light and fire, in clouds", hp: 12, speed: 5.6, r: 0.26, dmg: 4, wind: 0.25, cd: 0.8, reach: 0.7, hear: 0.4, sight: 9, xp: 2, score: 3, cost: 0.7, heavy: 0.4 },
  halves: { id: "halves", name: "Halves", line: "Drops as one, gets up as two", hp: 70, speed: 2.4, r: 0.44, dmg: 11, wind: 0.45, cd: 1.1, reach: 1, hear: 1, sight: 6, xp: 9, score: 26, cost: 3.8, heavy: 1.2 },
  snuffer: { id: "snuffer", name: "Snuffer", line: "Puts out a light, and is quick in the dark", hp: 84, speed: 3.4, r: 0.42, dmg: 17, wind: 0.5, cd: 1.2, reach: 1.1, hear: 0.8, sight: 10, xp: 12, score: 38, cost: 5, heavy: 1.3 },
  postmaster: { id: "postmaster", name: "The Postmaster", line: "Leaves parcels. Every one is ticking", hp: 900, speed: 2.3, r: 0.9, dmg: 14, wind: 0.7, cd: 1.8, reach: 1.9, hear: 3, sight: 9, xp: 80, score: 900, cost: 99, heavy: 40, boss: true },
  carousel: { id: "carousel", name: "The Carousel", line: "Four on their horses, and the horses do not stop", hp: 1560, speed: 3.2, r: 1.2, dmg: 24, wind: 0.8, cd: 1.8, reach: 2, hear: 3, sight: 8, xp: 80, score: 900, cost: 99, heavy: 60, boss: true },
  diver: { id: "diver", name: "The Diver", line: "Under the water one moment, under you the next", hp: 880, speed: 2.2, r: 0.95, dmg: 16, wind: 0.7, cd: 1.7, reach: 2, hear: 3, sight: 7, xp: 80, score: 900, cost: 99, heavy: 40, boss: true },
  understudy: { id: "understudy", name: "The Understudy", line: "Has watched you closely, and learned the part", hp: 1170, speed: 3.6, r: 0.6, dmg: 10, wind: 0.5, cd: 1.4, reach: 1.6, hear: 2, sight: 10, xp: 80, score: 900, cost: 99, heavy: 12, boss: true },
  signalman: { id: "signalman", name: "The Signalman", line: "Raises a hand, and a tram comes", hp: 1020, speed: 2, r: 0.9, dmg: 14, wind: 0.8, cd: 1.9, reach: 1.9, hear: 3, sight: 10, xp: 80, score: 900, cost: 99, heavy: 40, boss: true },
  hush: { id: "hush", name: "The Hush", line: "Cannot be seen. Listen, or ring for it", hp: 1130, speed: 2.8, r: 0.9, dmg: 13, wind: 0.7, cd: 1.7, reach: 2, hear: 4, sight: 0, xp: 80, score: 900, cost: 99, heavy: 30, boss: true },
};
/** who waits at the end of a line, in the order they are met */
export const BOSS_IDS: FoeId[] = ["haulback", "choir", "lamplighter", "sexton", "carousel", "signalman", "diver", "postmaster", "understudy", "hush"];
export const FOE_IDS = Object.keys(FOES) as FoeId[];

/** Enemy mixes: which special types a zone leans on. */
export const MIXES: { id: string; name: string; w: Partial<Record<FoeId, number>> }[] = [
  { id: "crowd", name: "Crowds", w: { drifter: 10, skitter: 1.8, blister: 0.6 } },
  { id: "pack", name: "Packs", w: { drifter: 5, skitter: 5, low: 0.7 } },
  { id: "ears", name: "Listeners", w: { drifter: 7, listener: 1.3, echo: 0.8, crier: 0.4 } },
  { id: "burst", name: "Blisters", w: { drifter: 7, blister: 2.2, gob: 0.6 } },
  { id: "wall", name: "Slabs", w: { drifter: 7.5, slab: 1, mender: 0.5 } },
  { id: "spit", name: "Gobs", w: { drifter: 7, gob: 1.7, skitter: 1 } },
  { id: "ambush", name: "Ambush", w: { drifter: 6, low: 2.4, crier: 0.7, skitter: 1 } },
  { id: "chorus", name: "Criers", w: { drifter: 7, crier: 1.2, mender: 0.8, echo: 0.6 } },
  { id: "wax", name: "Waxers", w: { drifter: 7, waxer: 2, skitter: 1, crier: 0.4 } },
  { id: "flock", name: "Bellwethers", w: { drifter: 8, wether: 0.7, skitter: 1.2, blister: 0.5 } },
  { id: "lines", name: "Tethers", w: { drifter: 7, tether: 1.1, skitter: 1, slab: 0.4 } },
  { id: "steam", name: "Kettles", w: { drifter: 7, kettle: 1, blister: 0.7, skitter: 1 } },
  { id: "tall", name: "Stilts", w: { drifter: 7, stilt: 1.1, skitter: 1.2, gob: 0.5 } },
  { id: "wings", name: "Moths", w: { drifter: 7, moth: 1.1, waxer: 0.6, echo: 0.5 } },
  { id: "twos", name: "Halves", w: { drifter: 6, halves: 1.8, skitter: 1, mender: 0.5 } },
  { id: "dim", name: "Snuffers", w: { drifter: 7, snuffer: 1, moth: 0.5, low: 0.8 } },
];
/** Specials are held back until the line is high enough. */
export const FOE_LINE: Partial<Record<FoeId, number>> = { skitter: 1, blister: 1, low: 2, listener: 2, gob: 2, crier: 3, slab: 3, echo: 4, mender: 5, waxer: 5, wether: 7, tether: 9, kettle: 11, stilt: 13, moth: 16, halves: 19, snuffer: 22 };

// ------------------------------------------------------------------ Stir
export const STIR_MULT = [1, 1.25, 1.5, 2, 2.5, 3];
/** Wave budget per second at each bell of Stir. */
export const STIR_WAVE = [2.4, 3, 3.8, 4.8, 6, 7.2];
export const MAX_FOES = 220;

// ------------------------------------------------------------------ Ringers
export type RingerId = "mara" | "wren" | "odell" | "ash" | "juno" | "bram" | "tilda" | "hollis" | "vesper" | "cass";
export const RINGERS: Record<RingerId, { id: RingerId; name: string; line: string; trait: string; weapon: WeaponId; bell: BellId; gadget: GadgetId }> = {
  mara: { id: "mara", name: "Mara", line: "Rang the last bell in Harrow", trait: "Bells recharge 20% faster", weapon: "nailer", bell: "hand", gadget: "firebomb" },
  wren: { id: "wren", name: "Wren", line: "Nobody has heard Wren arrive", trait: "Creeps 25% faster. Takedowns reach 30% further", weapon: "crossbow", bell: "musicbox", gadget: "smoke" },
  odell: { id: "odell", name: "Odell", line: "Used to conduct an orchestra", trait: "8% more damage per bell of Stir", weapon: "scattergun", bell: "hand", gadget: "mine" },
  ash: { id: "ash", name: "Ash", line: "Kept the depot furnace alive", trait: "Fire can't hurt Ash, and burns hotter and longer", weapon: "burner", bell: "flare", gadget: "firebomb" },
  juno: { id: "juno", name: "Juno", line: "Ran messages on skates when the wires went down", trait: "A takedown or a near miss readies the dash", weapon: "repeater", bell: "tin", gadget: "caltrops" },
  bram: { id: "bram", name: "Bram", line: "Dug half the graves in Harrow", trait: "Carries and leads people at full speed. Hits 20% harder up close", weapon: "tramdoor", bell: "hand", gadget: "mine" },
  tilda: { id: "tilda", name: "Tilda", line: "Keeps every clock in the depot, and keeps them right", trait: "One more of every gadget", weapon: "nailer", bell: "tin", gadget: "barricade" },
  hollis: { id: "hollis", name: "Hollis", line: "Kept the harbor light for thirty years", trait: "Hits 12% harder in lamp light and fire light. Sees further in the dark", weapon: "crossbow", bell: "flare", gadget: "smoke" },
  vesper: { id: "vesper", name: "Vesper", line: "Closed the last show at the Majestic", trait: "A dash leaves a double. It draws them in, then bursts into cards", weapon: "whip", bell: "musicbox", gadget: "smoke" },
  cass: { id: "cass", name: "Cass", line: "Never goes anywhere without Button", trait: "Button, a wind-up dog, fetches loot, bites and barks", weapon: "repeater", bell: "hand", gadget: "medkit" },
};
/** What brings each Ringer to the depot: a line, people brought home, side rides won, or the store. */
export type Join = { line: number } | { people: number } | { sides: number } | { cents: number };
export const JOIN: Record<RingerId, Join> = { mara: { line: 1 }, wren: { line: 3 }, odell: { line: 6 }, ash: { line: 10 }, juno: { line: 14 }, bram: { people: 15 }, tilda: { sides: 12 }, hollis: { line: 20 }, vesper: { cents: 499 }, cass: { cents: 499 } };
/** The two that are sold. Neither is stronger than the rest, and each can be ridden once before anything is asked. */
export const SOLD_RINGERS = (Object.keys(JOIN) as RingerId[]).filter((r) => "cents" in JOIN[r]);
export const RINGER_IDS = Object.keys(RINGERS) as RingerId[];

export const PEALS = [
  { n: 50, name: "Full Peal", score: 450 },
  { n: 25, name: "Chorus", score: 150 },
  { n: 10, name: "Ring", score: 40 },
];
export const LEVEL_XP = [112, 322, 630, 1036, 1554, 2184, 2940, 3836, 4886, 6104, 7504, 9100, 10920, 13020, 15400];
