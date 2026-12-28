/** Every level in the game: 30 street plans over six places, and the characters a street's hazards can have. Names, words and where each opens. The plans are drawn in gen/.
 *  Four streets are open from the start. After that every line opens the one it begins on (lines.ts), and nothing turns up before its line. */
import type { BiomeId } from "./data";

export interface Layout { id: string; biome: BiomeId; name: string; /** one line for the route card */ line: string; /** the line it opens on */ at: number }
const L = (biome: BiomeId, id: string, at: number, name: string, line: string): Layout => ({ id, biome, name, line, at });
export const LAYOUTS: Layout[] = [
  L("oldtown", "square", 1, "The Square", "Crooked streets around a silent square"),
  L("oldtown", "canal", 1, "Canal Street", "Four bridges, and water between them"),
  L("oldtown", "market", 3, "Market Halls", "Stalls in rows under a long roof"),
  L("oldtown", "cathedral", 7, "Cathedral Close", "One great building, and a ring of alleys"),
  L("oldtown", "ramparts", 18, "The Ramparts", "A wall inside a wall. Mind the gates"),
  L("rows", "yards", 1, "Back Yards", "Yards, fences and unlocked doors"),
  L("rows", "crescent", 26, "Rose Crescent", "Curved terraces around a green"),
  L("rows", "allotments", 2, "The Allotments", "Sheds, hedges and very narrow paths"),
  L("rows", "school", 15, "St Hild's School", "Classrooms around a yard"),
  L("rows", "towers", 12, "The Towers", "Tall blocks, wide lawns, nowhere to hide"),
  L("port", "stacks", 27, "The Stacks", "Long lanes under the cranes"),
  L("port", "fishmarket", 21, "Fish Market", "Wet floors and open sheds by the water"),
  L("port", "tankfarm", 24, "Tank Farm", "Round tanks, pipes, and a smell of fuel"),
  L("port", "drydock", 11, "Dry Dock", "A great pit, and a walk around it"),
  L("port", "ferry", 17, "The Night Ferry", "Aboard. Two gangways and a car deck"),
  L("switchyard", "yard", 4, "The Yard", "The trams still run. Mind the rails"),
  L("switchyard", "station", 25, "Central Station", "One hall, six platforms, no trains"),
  L("switchyard", "roundhouse", 9, "The Roundhouse", "Everything turns around the table"),
  L("switchyard", "sheds", 13, "Carriage Sheds", "Long dark sheds with doors at both ends"),
  L("switchyard", "viaduct", 20, "Under the Viaduct", "A long walk below the arches"),
  L("pinewood", "clearings", 1, "The Clearings", "Clearings, cabins and tall grass"),
  L("pinewood", "lake", 23, "Black Lake", "One path around the water, one across it"),
  L("pinewood", "sawmill", 5, "The Sawmill", "Log piles, sheds and a mill race"),
  L("pinewood", "fairground", 8, "The Fairground", "Tents and rides, and the lights are off"),
  L("pinewood", "quarry", 14, "The Quarry", "Ledges down to a flooded floor"),
  L("galleria", "atrium", 28, "The Atrium", "Dark shops off a glass atrium"),
  L("galleria", "cinema", 6, "The Picture House", "Six dark halls off one lobby"),
  L("galleria", "garage", 10, "Parking Level 3", "Pillars, ramps and other people's cars"),
  L("galleria", "museum", 19, "City Museum", "Big rooms in a ring, with things in cases"),
  L("galleria", "hotel", 16, "The Grand Hotel", "Two corridors and a great many doors"),
];
export const LAYOUT: Record<string, Layout> = Object.fromEntries(LAYOUTS.map((l) => [l.id, l]));
/** the first plan of each place, used when a stop names none */
export const FIRST: Record<BiomeId, string> = { oldtown: "square", rows: "yards", port: "stacks", switchyard: "yard", pinewood: "clearings", galleria: "atrium" };
/** the first line with a street in this place */
export const placeAt = (biome: BiomeId): number => Math.min(...LAYOUTS.filter((l) => l.biome === biome).map((l) => l.at));
export const layoutsAt = (biome: BiomeId, line: number): Layout[] => LAYOUTS.filter((l) => l.biome === biome && l.at <= line);

/** What a street has to work with. Most stops are plain. */
export type MoodId = "plain" | "bare" | "loaded" | "fuel" | "jam" | "live" | "wet" | "loose" | "pipes";
export interface Mood { id: MoodId; name: string; line: string; at: number }
const M = (id: MoodId, name: string, line: string, at: number): Mood => ({ id, name, line, at });
export const MOODS: Record<MoodId, Mood> = {
  plain: M("plain", "", "", 1),
  bare: M("bare", "Picked clean", "Hardly anything here to set off", 12),
  loaded: M("loaded", "Loaded street", "Something to set off on every corner", 8),
  fuel: M("fuel", "Fuel dump", "Drums and oil, everywhere", 4),
  jam: M("jam", "Traffic jam", "Parked cars, and every alarm works", 10),
  live: M("live", "Live wires", "Cables are down, and there is water about", 21),
  wet: M("wet", "Burst mains", "Hydrants on every street", 17),
  loose: M("loose", "Coming down", "Trees, loads and masonry, one shot from falling", 14),
  pipes: M("pipes", "Gas leak", "Pipes hiss at every turn", 24),
};
export const MOOD_IDS = Object.keys(MOODS) as MoodId[];

/** What makes a street play its own way, on top of its shape. Two easy streets have none. */
export type TwistId = "full" | "open" | "ends" | "echo" | "rich" | "den";
export const TWISTS: Record<TwistId, { name: string; line: string }> = {
  full: { name: "Full house", line: "Far more of them asleep. Few come from outside" },
  open: { name: "Nowhere to hide", line: "Few asleep. Hordes come sooner and bigger" },
  ends: { name: "Both ends", line: "Hordes come from two sides at once" },
  echo: { name: "It echoes", line: "Every sound carries further, bells most of all" },
  rich: { name: "Untouched", line: "Twice the finds, and more of them guarding it" },
  den: { name: "A pack lives here", line: "Leaders walk the street, each with a gun to drop" },
};
const TWIST: Record<string, TwistId> = {
  school: "full", cathedral: "full", hotel: "full", cinema: "full", museum: "full", crescent: "open", towers: "open", stacks: "open", clearings: "open", fairground: "open",
  canal: "ends", ramparts: "ends", ferry: "ends", sheds: "ends", viaduct: "ends", station: "echo", roundhouse: "echo", drydock: "echo", quarry: "echo",
  market: "rich", fishmarket: "rich", tankfarm: "rich", atrium: "rich", allotments: "den", yard: "den", sawmill: "den", lake: "den", garage: "den",
};
export const twistOf = (layout: string | undefined): TwistId | null => (layout && TWIST[layout]) || null;
