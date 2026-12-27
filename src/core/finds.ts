import type { BellId, GadgetId, WeaponId } from "./data";

export type Family = "quiet" | "loud" | "bell" | "fire" | "volt" | "grit";
export const FAMILIES: Record<Family, { name: string; chime: string; chimeLine: string }> = {
  quiet: { name: "Quiet", chime: "Held Breath", chimeLine: "Takedowns make no sound and refund the dash" },
  loud: { name: "Loud", chime: "Crescendo", chimeLine: "Each new bell of Stir reloads your bell and gadget" },
  bell: { name: "Bell", chime: "Second Voice", chimeLine: "A smaller bell rings where the first one stops" },
  fire: { name: "Fire", chime: "Wildfire", chimeLine: "Burning Hushed spread fire twice as far" },
  volt: { name: "Volt", chime: "Storm Front", chimeLine: "Every tenth hit calls lightning on the thickest crowd" },
  grit: { name: "Grit", chime: "Last Stand", chimeLine: "Dropping under 30% health stuns everything near, once a zone" },
};

/** Every number a find can change. Starting values are the no-find case. */
export interface Mods {
  dmg: number; rate: number; range: number; noise: number; reload: number; pierce: number; knock: number;
  creep: number; run: number; quietStep: number; takedownR: number; takedownHeal: number; ambush: number;
  dmgPerStir: number; loudPierce: number; blastR: number; blastDmg: number; stirGain: number; loudXp: number;
  bellCd: number; bellTime: number; bellReach: number; bellHurt: number; bellCharges: number; bellThrow: number; bellEnd: number;
  ignite: number; fireTime: number; fireDmg: number; burnBurst: number; fireProof: number;
  chain: number; dashShock: number; hazardVolt: number; voltStun: number; arcJumps: number;
  hp: number; armorStill: number; secondWind: number; resist: number; dashCd: number; lowDmg: number; regen: number;
  gadgets: number; hazardDmg: number; vulnHeld: number; pealHeal: number;
}
export function baseMods(): Mods {
  return {
    dmg: 1, rate: 1, range: 1, noise: 1, reload: 1, pierce: 0, knock: 1,
    creep: 1, run: 1, quietStep: 1, takedownR: 1, takedownHeal: 0, ambush: 1,
    dmgPerStir: 0, loudPierce: 0, blastR: 1, blastDmg: 1, stirGain: 1, loudXp: 0,
    bellCd: 1, bellTime: 1, bellReach: 1, bellHurt: 0, bellCharges: 0, bellThrow: 1, bellEnd: 0,
    ignite: 0, fireTime: 1, fireDmg: 1, burnBurst: 0, fireProof: 0,
    chain: 0, dashShock: 0, hazardVolt: 1, voltStun: 0, arcJumps: 0,
    hp: 0, armorStill: 0, secondWind: 0, resist: 0, dashCd: 1, lowDmg: 0, regen: 0,
    gadgets: 0, hazardDmg: 1, vulnHeld: 0, pealHeal: 0,
  };
}

export interface FindCtx { weapons: WeaponId[]; bell: BellId; gadget: GadgetId | null }
export interface Find {
  id: string; name: string; line: string; fam: Family; max: number; apply: (m: Mods) => void;
  /** only offered when it would do something */
  when?: (c: FindCtx) => boolean;
}
const F = (id: string, fam: Family, name: string, line: string, apply: (m: Mods) => void, max = 2, when?: (c: FindCtx) => boolean): Find =>
  ({ id, fam, name, line, apply, max, when });
const has = (...w: WeaponId[]) => (c: FindCtx) => c.weapons.some((x) => w.includes(x));

export const FINDS: Find[] = [
  // quiet
  F("softsoles", "quiet", "Soft soles", "Footsteps carry 40% less", (m) => { m.quietStep *= 0.6; }),
  F("keenedge", "quiet", "Keen edge", "Takedowns restore 6 health", (m) => { m.takedownHeal += 6; }),
  F("longreach", "quiet", "Long reach", "Takedowns reach 60% further", (m) => { m.takedownR *= 1.6; }, 1),
  F("firstword", "quiet", "First word", "Shots at the unaware hit three times as hard", (m) => { m.ambush = Math.max(m.ambush, 3); }, 1),
  F("wrapped", "quiet", "Wrapped barrel", "Weapons are 30% quieter", (m) => { m.noise *= 0.7; }),
  F("lightstep", "quiet", "Light step", "Creep 20% faster", (m) => { m.creep *= 1.2; }),
  F("lullaby", "quiet", "Lullaby", "Stir builds 20% slower", (m) => { m.stirGain *= 0.8; }),
  // loud
  F("fortissimo", "loud", "Fortissimo", "8% more damage per bell of Stir", (m) => { m.dmgPerStir += 0.08; }),
  F("bigbore", "loud", "Big bore", "25% more damage, 20% louder", (m) => { m.dmg *= 1.25; m.noise *= 1.2; }),
  F("throughline", "loud", "Through line", "Shots pass through one more", (m) => { m.pierce += 1; }, 2, has("nailer", "repeater", "scattergun", "crossbow")),
  F("blastcap", "loud", "Blast caps", "Explosions reach 25% further", (m) => { m.blastR *= 1.25; }),
  F("powder", "loud", "Extra powder", "Explosions hit 40% harder", (m) => { m.blastDmg *= 1.4; }),
  F("encore", "loud", "Encore", "25% more experience at three bells of Stir or higher", (m) => { m.loudXp += 0.25; }),
  F("quickhands", "loud", "Quick hands", "Reload 30% faster", (m) => { m.reload *= 0.7; }),
  // bell
  F("oiled", "bell", "Oiled clapper", "Bells recharge 20% faster", (m) => { m.bellCd *= 0.8; }),
  F("longnote", "bell", "Long note", "Bells ring 30% longer", (m) => { m.bellTime *= 1.3; }),
  F("sharptongue", "bell", "Sharp tongue", "Bells hurt whatever gathers", (m) => { m.bellHurt += 9; }),
  F("bigbronze", "bell", "Big bronze", "Bells reach 25% further", (m) => { m.bellReach *= 1.25; }),
  F("spare", "bell", "Spare bell", "Carry one more bell", (m) => { m.bellCharges += 1; }, 1),
  F("goodarm", "bell", "Good arm", "Throw bells 35% further", (m) => { m.bellThrow *= 1.35; }, 1),
  F("lastring", "bell", "Last ring", "Bells end with a stunning clang", (m) => { m.bellEnd += 1.6; }),
  // fire
  F("tracers", "fire", "Hot tracers", "Shots have a 12% chance to ignite", (m) => { m.ignite += 0.12; }, 2, (c) => c.weapons.some((w) => w !== "burner")),
  F("slowburn", "fire", "Slow burn", "Fire lasts 40% longer", (m) => { m.fireTime *= 1.4; }),
  F("whitehot", "fire", "White hot", "Fire hits 35% harder", (m) => { m.fireDmg *= 1.35; }),
  F("popping", "fire", "Popping", "Burning Hushed burst when they drop", (m) => { m.burnBurst += 18; }),
  F("asbestos", "fire", "Furnace coat", "Fire can't hurt you", (m) => { m.fireProof = 1; }, 1),
  F("firewatch", "fire", "Hazard sense", "Hazards hit 35% harder", (m) => { m.hazardDmg *= 1.35; }),
  F("spares", "fire", "Deep pockets", "Two more uses of your gadget each zone", (m) => { m.gadgets += 2; }, 2, (c) => !!c.gadget),
  // volt
  F("copper", "volt", "Copper jacket", "Shots have a 15% chance to chain", (m) => { m.chain += 0.15; }),
  F("static", "volt", "Static heel", "Dashing leaves a shock behind you", (m) => { m.dashShock += 22; }),
  F("grounded", "volt", "Live wires", "Cables hit twice as hard", (m) => { m.hazardVolt *= 2; }, 1),
  F("seize", "volt", "Seize", "Shocks stun for longer", (m) => { m.voltStun += 0.5; }),
  F("forked", "volt", "Forked", "Lightning jumps two more times", (m) => { m.arcJumps += 2; }, 2, has("arcrod")),
  F("overclock", "volt", "Overclock", "Fire 18% faster", (m) => { m.rate *= 1.18; }),
  F("gather", "volt", "Held charge", "Hushed held by a bell take 25% more damage", (m) => { m.vulnHeld += 0.25; }),
  // grit
  F("thickcoat", "grit", "Thick coat", "25 more health", (m) => { m.hp += 25; }, 3),
  F("rooted", "grit", "Rooted", "Take 35% less damage standing still", (m) => { m.armorStill += 0.35; }, 1),
  F("secondwind", "grit", "Second wind", "Get back up once, with 35 health", (m) => { m.secondWind += 1; }, 1),
  F("scartissue", "grit", "Scar tissue", "Take 12% less damage", (m) => { m.resist += 0.12; }),
  F("restless", "grit", "Restless legs", "Dash recharges 30% faster", (m) => { m.dashCd *= 0.7; }),
  F("cornered", "grit", "Cornered", "40% more damage under half health", (m) => { m.lowDmg += 0.4; }),
  F("applause", "grit", "Applause", "A Ring or better restores 8 health", (m) => { m.pealHeal += 8; }),
];
export const FIND_BY_ID: Record<string, Find> = Object.fromEntries(FINDS.map((f) => [f.id, f]));

export function familyCount(finds: readonly string[], fam: Family): number {
  let n = 0;
  for (const id of finds) if (FIND_BY_ID[id]?.fam === fam) n++;
  return n;
}
export function modsFrom(finds: readonly string[]): Mods {
  const m = baseMods();
  for (const id of finds) FIND_BY_ID[id]?.apply(m);
  return m;
}
